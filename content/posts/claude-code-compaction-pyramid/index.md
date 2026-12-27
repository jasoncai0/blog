---
title: "Claude Code 深挖（二）：五层上下文压缩金字塔与 Auto-Compact 分通道恢复"
date: 2026-12-27T12:15:00+08:00
summary: "拆解 Claude Code 为什么放弃滑动窗口、定期摘要与历史向量召回，转而用从轻到重的五层压缩金字塔（50KB 磁盘落盘、Snip 远古裁剪、60 分钟 Micro-Compact、读时投影 Collapse 与 Auto-Compact 互斥）配合 33K 双层固定缓冲、三明治禁工具摘要 Prompt 及四通道状态恢复，保住百轮长任务的信息结构。"
tags: ["context-engineering", "harness", "architecture", "inference"]
---

很多人以为模型上下文窗口卷到 200K 甚至 1M Token，Agent 的上下文管理就可以退化成「往里全塞」。真正在生产环境跑过几小时编码任务的人都知道，1M 窗口救不了失控的编码循环：开局 System Prompt、40 多个工具 Schema 与 `CLAUDE.md` 就要先吃掉近 10K 固定底噪；每调一次工具都会留下 `tool_use` 与 `tool_result` 两条记录，且几千 Token 的文件内容会在后续第 2 轮到第 50 轮里按几何级数重复计费；更致命的是注意力机制固有的 **Lost in the Middle** 效应与平方级首字延迟（TTFT）劣化：序列拉长到十几万 Token 后，模型对中段读过的接口约束和排错教训视而不见，响应还会慢到十几秒才吐出第一个字。

本文是 [Claude Code 面试 25 题（总纲）](/posts/claude-code-interview-25.html) 的第 2 篇源码深挖子篇，彻底扒开 Claude Code 的五层上下文压缩金字塔与 `Auto-Compact` 分通道恢复源码。关于底层 Attention 平方复杂度、KV Cache 与位置编码外推原理，可对照姊妹篇 [大模型面试 23 题](/posts/llm-interview-23.html)。

## 为什么滑动窗口、定期摘要与向量召回全在编码场景翻车

开源 Agent 框架处理超长对话通常不出三种套路，但放到强时序、强状态耦合的软件工程任务里，每一种都会直接打断执行逻辑：

| 常见上下文方案 | 核心做法 | 在编码 Agent 场景下的致命失效点 |
|---|---|---|
| **滑动窗口截断** | 超出 N 轮或阈值后，从头部直接砍掉最老的消息 | **砍丢全局契约与前置依据**：第 1 轮交代的「严禁动迁移目录」和第 5 轮 `Read` 进来的核心配置被一刀切掉，后续引用变成无源之水 |
| **每 N 轮定期摘要** | 每隔 10 轮或 50K Token 固定调小模型把片段压成一段话 | **机械切碎关键现场**：第 10 轮恰好卡在定位并发 bug 的节骨眼，粗粒度自然语言摘要会把行号、报错栈与中途改过的需求全部压糊 |
| **向量数据库召回历史** | 把历史消息切片算 Embedding 落库，每轮按当前问题召回 Top-K | **打乱时序、切裂配对、漏检低相似度决策**：按余弦相似度召回会把「先做 A 再做 B」倒置；把成对的 `tool_use` 与 `tool_result` 切散引发 API 400；藏在简短回复里的架构拍板因相似度低直接落选 |

看清这三套方案的病根，就能理解 Claude Code 的核心取舍：**它不搞历史片段的向量检索，也不做保留最近 20 轮的局部缝补，而是先靠四层极低成本的确定性减负挡住 90% 的膨胀，真逼近物理边界时再用「全量重写语义 + 独立通道原样恢复状态」完成接力。**

## 从轻到重的五层压缩金字塔与 L4/L5 互斥短路

压缩必然伴随信息折损与缓存破坏。Claude Code 把压缩拆成医院分诊式的五层金字塔，按「信息损失从小到大、API 成本从零到高」依次拦截：

{{< fig "diagrams/01-five-layer-compaction-pyramid.svg" "五层上下文压缩金字塔（从零 API 开销的大结果落盘到全量重写），以及右侧 33K 双层固定缓冲拆分与 L4 Collapse / L5 Auto-Compact 互斥短路开关" >}}

### 第 1 层：`maybePersistLargeToolResult` 大结果落盘（零信息损失、零 API 开销）

模型调一次 `Read` 读了 10MB 日志，或者一次性并发读了 3 个超大生成文件，单条消息就能吃掉大半个窗口。在工具结果进入 `messages` 数组之前，`maybePersistLargeToolResult` 先做第一道体积拦截：

- **单工具阈值（约 50KB）**：单个 `tool_result` 超过约 50KB 时，完整输出直接持久化写入本地磁盘临时文件，消息上下文里只保留前 **2KB 预览摘要**与落盘文件路径。
- **单消息总量阈值（200KB）**：同一回合所有并发工具返回结果加总若超过 200KB，系统从大到小挑出占大头的结果转存磁盘，直到整条消息体积压回 200KB 以内。

这一层之所以排在塔底，是因为它**既不花一分钱 API Token，也没有真正丢掉任何字节**：模型看完 2KB 预览如果确实需要深查某几行，随时可以带 `offset` 和 `limit` 重新 `Read` 落盘文件。

### 第 2 层：`HISTORY_SNIP` 砍除失效远古探索（顺风车标记、防双压联动）

长会话开局那几轮试探性的目录浏览或早已推翻的旧方案讨论，留着只会摊薄注意力。开启 `HISTORY_SNIP` 特性后，`snipCompactIfNeeded` 会把失效的远古消息整段移除，并在切口处 `yield` 一条 `boundaryMessage` 明确告知模型「此位置之前的早期历史已清理」。

这里有两个容易被忽略的源码细节：
1. **搭顺风车标记，不另发摘要请求**：到底删哪几条远古消息并跳过死板轮数硬切，改在模型正常回答的回合里给历史消息打上轻量 ID 标签，让模型顺手调用内置 snip 标记出已无价值的早期消息，本地再执行物理剔除。它比纯本地截断聪明，又省去了独立调一次摘要 API 的延迟与账单。
2. **回传 `snipTokensFreed` 阻断重复压缩**：

```ts
if (feature('HISTORY_SNIP')) {
  const snipResult = snipModule.snipCompactIfNeeded(messagesForQuery)
  messagesForQuery = snipResult.messages
  snipTokensFreed = snipResult.tokensFreed
  if (snipResult.boundaryMessage) yield snipResult.boundaryMessage
}
```

`snipTokensFreed` 会直接向下传递给第 5 层 `Auto-Compact` 的阈值判定器，从当前估算用量里扣掉刚刚腾出的空间，避免「Snip 已经腾够了地方，Auto-Compact 却看着旧账单又把全盘重写一遍」。

### 第 3 层：`Micro-Compact` 时间衰减与可复现白名单（零 API 开销）

当用户离开工位吃了个饭，距离上一次 API 调用已经超过**约 60 分钟**时，Anthropic 服务端的 Prompt Cache 大概率已经自然过期失效。既然前缀缓存已经没了，修改历史消息里的旧工具输出就不会额外损失缓存命中费：`Micro-Compact` 借这个窗口期顺手给历史消息「抽脂」。

但裁剪极其讲究，只动**结果可随时重新获取**的工具，严禁触碰**不可复现的推理产物**：

```ts
const COMPACTABLE_TOOLS = new Set([
  FILE_READ_TOOL_NAME,    // 文件可重读（且 1 小时前读的旧内容可能已过时）
  ...SHELL_TOOL_NAMES,    // 命令可重跑
  GREP_TOOL_NAME,         // 关键字可重搜
  GLOB_TOOL_NAME,         // 文件树可重扫
  WEB_SEARCH_TOOL_NAME,   // 网页可重查
  FILE_EDIT_TOOL_NAME,    // 编辑回执可清理
  FILE_WRITE_TOOL_NAME,   // 写入回执可清理
])
// 注意：AgentTool（子代理调研结论）与 TaskTool（任务状态）绝不在集合内！
```

收集完所有命中 `COMPACTABLE_TOOLS` 的历史块后，系统保留**最近 5 个**（`Math.max(1, config.keepRecent)`）不动，将其余老旧输出全部替换为一行轻量占位符 `TIME_BASED_MC_CLEARED_MESSAGE = '[Old tool result content cleared]'`。子代理跑了几十轮才浓缩出的 `AgentTool` 报告一旦清掉无法重演，因此永久豁免。此外，`Micro-Compact` 还在第 5 层 `Auto-Compact` 启动前充当**前置瘦身器**，先把海量工具输出清成占位符再送进摘要器，防止摘要请求本身撑爆窗口。

### 第 4 层 `CONTEXT_COLLAPSE` 读时投影 vs 第 5 层 `Auto-Compact` 的互斥真相

前 3 层都是直接改写内存消息链的「写时压缩」；内部灰度的第 4 层 `CONTEXT_COLLAPSE` 则借鉴了数据库的物化视图思路，做成**读时投影（Read-Time Projection）**：REPL 本地完整保留一字未动的原始消息历史，仅在每次发往 API 的最后一刻调用 `contextCollapse.applyCollapsesIfNeeded(...)` 动态算出一个分段折叠视图（窗口达 **90%** 常规折叠旧段，达 **95%** 紧急深度折叠）。

翻源码时最容易踩的认知误区，是以为第 4 层和第 5 层会顺序叠加执行。实际上**两者通过特性开关严格互斥（二选一）**：一旦启用 `CONTEXT_COLLAPSE`，`Auto-Compact` 的触发判定会被直接短路关闭。原因在阈值水位线上：`Context Collapse` 卡在 90% 启动、95% 兜底，而 `Auto-Compact` 的触发线（约 93%）刚好夹在两者正中间；如果同时开启，`Auto-Compact` 会在 93% 抢先杀出把整段对话一锅端成全量摘要，让 95% 的细粒度读时投影永远没有出场机会。在对外公开发行的客户端版本中，`CONTEXT_COLLAPSE` 灰度代码被裁剪剥离，由第 5 层 `Auto-Compact` 独自挑起终极兜底大梁。

## Auto-Compact 触发数学：33K 双层固定缓冲与两大防烧钱守卫

为什么 Claude Code 不用业界最流行的「达到窗口 80% 触发压缩」？算一笔扩展账就明白了：200K 窗口留 20% 是 40K；等模型升到 1M 窗口，按 80% 算会白白空出 200K 不用就提前压缩，而摘要任务本身所需的输出空间根本不会随窗口变大而增长。

因此，`autoCompact` 采用**距离物理窗口顶部的固定绝对值缓冲**，而且是两层缓冲叠算：

```ts
// 第 1 层预留：基于线上大规模统计，摘要输出长度的 p99.99 分位为 17,387 tokens
const MAX_OUTPUT_TOKENS_FOR_SUMMARY = 20_000

// 第 2 层缓冲：在扣除摘要输出槽位后的有效窗口上，再退后 13,000 tokens 提前触发
export const AUTOCOMPACT_BUFFER_TOKENS = 13_000

export function getAutoCompactThreshold(model: string): number {
  // effectiveContextWindow = 原始物理窗口 - MAX_OUTPUT_TOKENS_FOR_SUMMARY (20,000)
  const effectiveContextWindow = getEffectiveContextWindowSize(model)
  return effectiveContextWindow - AUTOCOMPACT_BUFFER_TOKENS
}
```

把两层加起来看才不会算错账：
- **第一层 `20,000` Token** 是给摘要器自己写输出留的物理槽位，依据是 Anthropic 对线上真实压缩摘要长度做分位统计得出的 **`p99.99 = 17,387 tokens`**，向上取整到 20K 确保万分之九千九百九十九的极端长摘要都不会在生成中途被截断。
- **第二层 `13,000` Token** 是在 `effectiveContextWindow` 基础上额外留出的安全提前量，应对单轮工具输出突增与 Token 估算误差。
- 落到 200K 物理窗口上，有效窗口为 `180K`，实际触发线落在 **`200K - 20K - 13K = 167K`**（距物理上限约 **33K**，约占 83.5%，加上系统开销逼近 90%+ 水位）。

在自动触发入口处，源码还焊死了两道带血泪教训的安全阀：
1. **连续 3 次失败熔断器（Circuit Breaker）**：源码注释记录过一起真实线上事故：早期曾有 1000 多个异常长会话因压缩请求失败后每轮无限重试压缩，把 API 账单当烟花烧。现在 `Auto-Compact` 连续失败满 **3 次**当场熔断停跳，不再重试。
2. **`querySource` 递归守卫**：压缩任务本身也是拉起一次模型查询，为了防止「压缩子查询因为输入太长又触发它自己的 Auto-Compact」陷入无限套娃，入口处用三行代码直接封死：

```ts
if (querySource === 'session_memory' || querySource === 'compact') {
  return false
}
```

## 200 行三明治摘要 Prompt 与四通道状态恢复

直觉上的会话压缩往往是「保留最近 20 轮原文 + 把前 180 轮压成摘要」。Claude Code 反其道而行：**一旦触发 `Auto-Compact`，全部 200 轮历史消息一刀切全部送进摘要器重写，一条旧消息原文都不留；压完后整条对话历史被重组为干净的四段式结构。**

{{< fig "diagrams/02-autocompact-four-channel-restore.svg" "Auto-Compact 全量重写与四通道恢复泳道：Micro-Compact 抽脂、三明治禁工具 9 节摘要、三大缓存清空，以及按信息半衰期分流的四通道状态重建" >}}

### 前后包夹禁工具指令与 `<analysis>` + 9 节 `<summary>` 契约

打开长达 200 多行的压缩 Prompt，首尾各重复了一遍措辞严厉的「三明治防呆警告」：

```text
CRITICAL: Respond with TEXT ONLY. Do NOT call any tools.
- Do NOT use Read, Bash, Grep, Glob, Edit, Write, or ANY other tool.
- Tool calls will be REJECTED and will waste your only turn.
```

这是早期调试 Sonnet 4.6 踩出来的实坑：编码模型看到历史里提了一嘴「刚才改过 `auth.ts` 但测试还没过」，极易犯职业病顺手发一个 `Read` 或 `Bash` 工具调用，直接作废掉摘要器唯一的单轮机会。前后双包夹把模型的工具调用惯性彻底按死。

为了兼顾推理深度与上下文洁净度，Prompt 强制模型先在 `<analysis>` 标签内打草稿梳理脉络，再在 `<summary>` 标签内按 **9 个固定章节**输出正文；压缩完成后，客户端用正则把 `<analysis>...</analysis>` 整个剥离扔掉，只把 `<summary>` 注入新会话：

1. `Primary Request and Intent`（核心诉求与总体意图）
2. `Key Technical Concepts`（关键技术栈与架构概念）
3. `Files and Code Sections`（涉及的核心文件与代码片段摘要）
4. `Errors and fixes`（已踩过的报错与修复方案，防重蹈覆辙）
5. `Problem Solving`（已收敛的排障路径）
6. **`All user messages`（全量枚举所有非 `tool_result` 的真实用户发言）**
7. `Pending Tasks`（尚未完成的待办项）
8. **`Current Work`（最细颗粒度的当前断点现场）**
9. `Optional Next Step`（紧接着的下一步动作）

这 9 节里最见功力的是**第 6 节**和**第 8 节**。第 6 节严禁概括，要求**逐条枚举**用户的每一次真实输入：因为人类在第 35 轮随口补的一句「对了，别动老版兼容接口」或第 120 轮的「换方案 B」，是任务航向的唯一真值，漏一条后面全白干。第 8 节要求把断点颗粒度压到具体文件名、函数名与正在改的行（例如「刚定位到 `auth.ts` 的 `refreshToken` 中 cookie 过期判断反了，正准备改写第 84 行」），杜绝压缩后模型醒来一脸茫然重新全局 `Grep`。

此外，摘要请求**不降级使用廉价小模型，而是直接复用当前主会话的同一个模型（如 Opus）**。一方面小模型摘要漏细节会导致主代理返工烧掉更多 Token；另一方面使用同一模型能直接命中主会话现成的 System Prompt 前缀缓存（省 90% 输入成本），账面上反而比跨模型冷启动更划算。

### 按信息半衰期分流：`buildPostCompactMessages` 四通道重建

为什么一条近期对话原文都不留，压缩后模型却能准确接上刚改到一半的代码？因为 Claude Code 承认不同信息的「半衰期」不同，把语义、活跃状态、永久规范和运行配置拆进了四条互不干扰的恢复通道：

```ts
export const POST_COMPACT_MAX_TOKENS_PER_FILE = 5_000
export const POST_COMPACT_TOKEN_BUDGET = 50_000
export const POST_COMPACT_MAX_FILES_TO_RESTORE = 5

export function buildPostCompactMessages(result: CompactionResult): Message[] {
  return [
    result.boundaryMarker,      // 1. 压缩边界审计标记（触发方式、压缩前 token、末条消息 ID）
    ...result.summaryMessages,  // 2. 包装后的 9 节结构化摘要 + transcript 本地回查路径
    ...result.attachments,      // 3. 并发恢复的状态附件（最近 5 个文件、激活 Skill、计划、后台子任务）
    ...result.hookResults,      // 4. 压缩生命周期 Hook 注入结果
  ]
}
```

整套压缩接力流水线按五步闭环，每类信息各归其位：

| 信息类别 | 半衰期与容错特性 | 压缩后恢复通道与定量预算约束 |
|---|---|---|
| **历史讨论与排障脉络** | 语义级，允许高倍率浓缩 | 进 9 节 `<summary>`；头部包裹「本会话自上下文耗尽处延续」声明，尾部附本地 transcript 路径供必要时翻底牌回查 |
| **最近编辑/读取的代码** | 字符级敏感，差一行都接不上 | 走 `attachments` 文件通道：按最近活跃度重读最多 **5 个文件**，单文件上限 **5K Token**，文件总预算 **50K Token** |
| **已激活 Skill 与后台子代理** | 状态级，丢了即失联 | 走 `attachments` 状态通道：保留已加载 Skill（约 25K 预算）、当前 `.claude/plans/` 计划与后台异步 `LocalAgentTask` 进度 |
| **`CLAUDE.md` 永久项目规范** | 会话常驻，不应挤占摘要空间 | **不进摘要也不进附件**：清空 `readFileState`、`loadedNestedMemoryPaths` 与 `getUserContext` 三大缓存，逼下一轮自动从磁盘重读最新内容 |
| **工具表与 MCP 环境配置** | 随会话动态变化 | 完全不参与压缩，直接调用 `buildEffectiveSystemPrompt` 按当前最新工具池、权限与 MCP 连接状态重建 |

最后一个贴合实战的细节是 **`suppressFollowUpQuestions` 开关**（在 2.1.321 二进制中同样清晰可见）：当用户主动敲 `/compact` 时，既允许附加 `customInstructions` 指定保留重点，也允许模型在压缩后反问确认；但当长任务跑到一半自动触发 `Auto-Compact` 时，系统强制打开 `suppressFollowUpQuestions`，严禁摘要器在 `Current Work` 或结尾生成「请问您希望先做 A 还是 B？」之类的确认问题，保证长跑流水线在无人工值守时不会因为一次自动压缩而原地挂起等待输入。

单次会话内部的短期窗口靠这五层金字塔兜住了；那跨会话的用户偏好、踩坑教训与上万 Token 的系统提示词缓存又是怎么管理的？请看下一篇：[Claude Code 深挖（三）：无向量库双层记忆、缓存分割线与多端乐观锁](/posts/claude-code-memory-and-prompt-architecture.html)。
