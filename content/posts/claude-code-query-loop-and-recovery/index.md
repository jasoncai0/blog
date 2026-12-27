---
title: "Claude Code 深挖（一）：主循环 queryLoop、流式并发执行器与异常自愈状态机"
date: 2026-12-27T12:10:00+08:00
summary: "基于 Claude Code 客户端源码与 2.1.321 二进制符号，拆解四层客户端解耦、Tool-Use Loop 替代 ReAct 的工程账、四层异步生成器流式管道、StreamingToolExecutor 读写栅栏并发调度，以及不可变 State 驱动的孤立 tool_use 修补、8K→64K 静默升档续写与 413 被动压缩三条自愈回路。"
tags: ["harness", "architecture", "concurrency", "agent"]
---

一个能在本地终端连续跑几十轮的编程 Agent，核心难点从来不在正常路径的「调模型、跑工具、塞回结果」。翻开 Claude Code 约 51 万行客户端 TypeScript 源码，主循环所在的核心文件有 1729 行，其中正常调度骨架不到 200 行，剩下约 80% 的代码全在兜底异常：用户中途按下 `Ctrl+C` 留下了未配对的工具调用、模型单次输出撞上 8K 上限被腰斩、消息滚雪球撞上 HTTP 413 `prompt_too_long`、多个工具在同一回合并发读写文件引发竞态。

本文是 [Claude Code 面试 25 题（总纲）](/posts/claude-code-interview-25.html) 的第 1 篇源码深挖子篇，聚焦敲下回车后引擎层到底怎么运转。若想了解更外层的输入排队与 `InboxPoller` 投递边界，可对照站内 [四层地基：Claude Code 里那些模型看不见的决定](/posts/claude-code-harness-layers.html)；通用 Agent 循环与控制权移交理论可参看姊妹篇 [Agent 面试 30 题](/posts/agent-interview-30.html)。

## 四层客户端解耦与 Tool-Use Loop 的工程账

51 万行客户端源码要同时接管模型推理、40 多个本地与远程工具、五层上下文压缩、双层记忆、MCP 通信与终端 UI，如果把业务逻辑写进主循环，每加一个工具都要动一次调度核心。Claude Code 在架构上切成了职责互不越界的四层：

1. **引擎调度层（Engine）**：只做三件事：把用户输入、系统指令与历史对话拼成请求发给模型；根据返回分发工具调用；判定继续下一轮还是终止循环。引擎层零业务逻辑，完全不知道怎么读文件、怎么跑 ripgrep 或怎么改代码。
2. **工具能力层（Tools）**：承载 40 多个具体工具，并在 TypeScript 类型系统层面强制每个工具在定义期声明三项安全契约属性：`isReadOnly`（是否只读）、`isDestructive`（是否具破坏性需额外确认）、`isConcurrencySafe`（能否与其他工具并发执行）。漏写任何一项直接编译失败，从源头杜绝「裸奔工具」混入运行时。
3. **共享服务层（Services）**：向主循环和所有子代理提供统一底座，包含大模型 API 流式客户端、五层上下文压缩管线与 MCP 协议客户端。
4. **安全与治理层（Safety & Governance）**：横切罩在全系统之上，由四部分组成：按「可逆性（`reversibility`）× 影响范围（`blast radius`）」二维矩阵判定放行或弹窗的权限系统；在工具执行前后挂载自定义拦截脚本的 Hooks 系统；对 Shell 命令做 AST 语法树级解析（识别变量拼接、子命令替换、路径逃逸与命令注入，而非脆弱的关键词黑名单正则）的 Bash 安全模块；以及防止单次批准 `git push` 后权限无限蔓延的作用域锁。

### 为什么彻底弃用显式 ReAct，改走原生 Tool-Use Loop

2022 年 GPT-3.5 时代兴起的 ReAct（`Thought → Action → Observation`）要求模型每轮先在回复正文里写出一段显式思考文本，再由客户端用正则或字符串切分提取工具名和参数，最后靠检测 `Final Answer` 字样结束循环。放到动辄循环 50 轮的编程场景里，这套范式有三笔算不过来的坏账：

- **复利 Token 税**：每轮几百字的 `Thought` 文本进入 `messages` 历史后，会在后续第 2 轮到第 50 轮的每一次请求里被反复重传、重复计费，单次复杂任务白烧数万 Token。
- **格式解析脆弱**：模型输出哪怕多一个换行或少一个括号，应用层的正则提取器就会崩掉，进而不得不写一堆重试与格式修复胶水代码。
- **用弱模型拐杖绑架强模型**：显式 `Thought` 本质是在模型内部推理能力不足时，靠外部文本自回归强行拉长思考链。

Claude Code 面对的是支持 **Extended Thinking** 的 Opus / Sonnet 底座，因此直接把循环压平为最朴素的 **Tool-Use Loop**：深度推理全部发生在模型内部的 Extended Thinking 阶段，不污染外部应用上下文；模型每次只返回 API 原生结构化的 `tool_use` 内容块或 `end_turn` 停止信号。客户端连一行意图解析代码都不需要，只看返回里有没有 `tool_use` 块即可运转。

| 对比维度 | 传统文本 ReAct 范式 | Claude Code Tool-Use Loop |
|---|---|---|
| **推理发生位置** | 显式输出 `Thought` 文本并永久写入 `messages` 历史 | 模型内部 Extended Thinking，不占应用层上下文窗口 |
| **动作提取方式** | 正则表达式或自定义分隔符解析纯文本 | Messages API 原生结构化 `tool_use` JSON 块 |
| **终止条件判定** | 字符串匹配 `Final Answer` 等约定词 | 检查本轮流式响应是否不含 `tool_use`（原生 `end_turn`） |
| **50 轮累计开销** | 数万思考 Token 随轮次滚雪球重复计费 | 零外部格式胶水开销，上下文只留有效动作与结果 |
| **模式扩展机制** | 需额外编排多层状态机（如独立 Planner 框架） | 「工具即模式」：靠 `EnterPlanMode` / `ExitPlanMode` 切权限 |

最后一行提到的 **Plan Mode（规划模式）** 是「引擎层零业务侵入」的典型样本。按下两下 `Shift+Tab` 或模型遇到跨多文件复杂任务自主进入规划模式时，底层并没有切换到另一套 Planner 框架，依然在跑同一个 `queryLoop`。系统只是通过调用 `EnterPlanMode` 工具把当前工具池降级为只读（仅放行 `Read`、`Grep`、`Glob`，剥夺文件修改与命令执行权），引导模型将方案写入 `.claude/plans/` 目录；为了防止长对话里模型走神手痒改代码，系统每满 5 轮自动塞入一条 `<system-reminder>` 只读提醒，直到调用 `ExitPlanMode` 经人工审批通过后才恢复写权限。

## 四层异步生成器管道与 `StreamingToolExecutor` 流式并发

从终端敲下回车到屏幕上逐字跳出回复、后台同时读盘搜代码，整条执行链之所以没有「干等几十秒突然蹦出一大坨字」的卡顿感，靠的是两项核心机制串接：全链路异步生成器（`async function*`）与流式工具并发执行器（`StreamingToolExecutor`）。

{{< fig "diagrams/01-generator-and-streaming-executor.svg" "四层 yield* 异步生成器事件冒泡管道，以及 StreamingToolExecutor 将模型吐字耗时与只读工具 I/O 叠合、遇写工具立栅栏串行的调度时间线" >}}

### `ask → QueryEngine → query → queryLoop` 四级职责切分

一句话进入客户端后，会依次穿过四层 `async function*` 异步生成器，每一层都用 `yield*` 把下一层产出的流式事件原封不动向上接力冒泡：

```ts
// 第 1 层：SDK 单次脚本入口，薄封装
export async function* ask(params: AskParams) {
  const engine = new QueryEngine(params.config)
  yield* engine.submitMessage(params.prompt)
}

// 第 2 层：跨轮会话账本，管历史、缓存与进循环前的装配
class QueryEngine {
  async *submitMessage(prompt: string) {
    // 解析 /斜杠命令、拼装 System Prompt、异步启动 startRelevantMemoryPrefetch
    yield* query({ messages: this.messages, systemPrompt, tools, ... })
  }
}

// 第 3 层：会话级生命周期包装层，隔离收尾清理事件与循环核心
export async function* query(params: QueryParams) {
  const terminal = yield* queryLoop(params, consumedCommandUuids)
  // 触发会话级遥测、stopHook 与后台清理，不污染 queryLoop
  return terminal
}

// 第 4 层：1729 行主循环心脏
async function* queryLoop(params: QueryParams, consumedCommandUuids: string[]) {
  // while (true) 核心状态机
}
```

拆成四层各有独立职责。`ask` 服务无状态单次脚本调用；`QueryEngine` 持有跨轮持久化的消息历史、`readFileState` 文件读取缓存与权限拒绝记录；`query` 把对话结束后的 `stopHook`、后台记忆抽取与遥测清理从循环逻辑里剥出去；最内层的 `queryLoop` 只专心转圈。全链路放弃返回 `Promise` 的普通 `async` 函数而改用 `async function*`，让最内层 `for await` 收到的每一个 token 分片和工具进度事件都能毫秒级直达终端 UI。

### 模型还在吐字，后台工具已经跑完一半

朴素的 Agent 实现通常按「两段串行」写：先等模型把整条回复和全部 `tool_use` 块完整流完，再拉起循环或 `Promise.all` 执行工具。模型在花 6 秒生成 3 个 `Read` 调用和过渡说明文字时，本地磁盘和网络完全闲置。

Claude Code 在 `queryLoop` 内部塞入了一个 `StreamingToolExecutor`（2.1.321 二进制中对应 `createStreamingToolExecutor`）：在 `for await (const event of streamAPI(...))` 流式监听期间，每当流解析器闭合完**单个** `tool_use` JSON 块，主循环不等后续内容流完，当场调用 `addTool` 把它投递进后台执行池：

```ts
// 位于 queryLoop 单轮迭代内部
let needsFollowUp = false

for await (const chunk of streamAPI(messagesForQuery)) {
  yield chunk                                         // 文字块即时冒泡到终端渲染
  if (isCompleteToolUseBlock(chunk)) {
    streamingToolExecutor.addTool(chunk, assistantMsg) // 流未结束，工具已在后台起跑
    needsFollowUp = true
  }
}

if (!needsFollowUp) {
  return { reason: 'completed' }                      // 无 tool_use，本轮自然收敛
}

// 流结束后，一次性收齐后台已跑完或仍在收尾的工具结果
const toolResults = await streamingToolExecutor.getRemainingResults()
```

模型在吐出第 1 个 `Read("a.ts")` 后继续吐第 2 个 `Read("b.ts")` 和第 3 个 `Grep("auth")` 的那几秒钟里，前两个工具可能已经在后台读完磁盘躺进结果队列了，流一结束 `getRemainingResults()` 几乎零等待返回。

### 并发安全边界与 fail-closed 栅栏

边吐边跑一旦失控就会酿成写冲突：如果模型同一回合先调 `Read("config.ts")`、再调 `Edit("config.ts")`、又调 `Bash("npm test")`，三个工具同时开跑会导致测试读到改了一半的文件，甚至两个 `Edit` 互相覆盖。

`StreamingToolExecutor` 的调度规则直接读取工具层的编译期契约（`isReadOnly` / `isConcurrencySafe(input)`）：

- **连续只读安全批次**：`Read`、`Grep`、`Glob` 等只读调用互不改外部状态，一轮吐出 10 个可以全部并行起跑。
- **非安全写工具栅栏（Barrier）**：一旦队列遇到 `Edit`、`Write`、`Bash` 等会改变文件系统或进程状态的工具，执行器立刻立起栅栏：先等待前面已起跑的所有并发只读任务全部落定，再以独占锁串行执行该写操作，跑完后才允许后续批次推进。
- **Fail-closed 默认兜底**：如果第三方或新增工具漏标了并发安全属性，框架一律按 `false`（会修改状态）处理，强制退回串行锁。宁可损失并发吞吐，绝不放过一次并发踩踏。

工具全部跑完后，所有返回值按 Anthropic Messages API 协议封装成带对应 `tool_use_id` 的 `tool_result` 内容块，挂在一条 `role: 'user'` 的消息下追加进历史：在模型的视角里，工具执行反馈属于外部环境给它的新输入。

## 显式不可变 `State` 与三条异常自愈回路

为什么很多人手搓的 Agent 跑十几轮就会陷入无限重试死循环，或者被用户按一次 `Ctrl+C` 后整个会话直接报 400 废掉？根源往往是用零散的闭包变量（如 `let retry = 0`）拼凑循环状态，遇到异常直接 `throw new Error`。

{{< fig "diagrams/02-query-loop-recovery-state-machine.svg" "显式 State 状态对象驱动的三条核心异常自愈回路（孤立 tool_use 假结果配对、8K→64K 静默升档与 3 次 nudge 续写、413 单次被动压缩）及 17 类退出码归宿" >}}

### 拒绝闭包黑盒：跨轮不可变 `State` 对象

`queryLoop` 把所有影响循环走向的跨轮计数器与防重入标志全部摊平在一个显式的 `State` 类型里，每轮开头只读解构，每轮末尾构造新对象写回（在 2.1.321 二进制中还能看到 `serverErrorCutRetryCount`、`reactiveCompactDeeperPass`、`thinkingOnlyNudged` 等细分恢复位）：

```ts
type State = {
  messages: Message[]                   // 累积的完整对话消息链
  toolUseContext: ToolUseContext        // 工具运行上下文（缓存、权限、AbortSignal）
  turnCount: number                     // 当前迭代轮次（受 maxTurns 硬上限约束）
  maxOutputTokensRecoveryCount: number  // 输出截断已触发 nudge 续写的次数（上限 3）
  hasAttemptedReactiveCompact: boolean  // 当前轮是否已尝试过 413 被动压缩（防死循环）
}
```

把状态摊在明处解决的是可观测性与复位确定性：当一轮正常推进到下一轮时，`turnCount + 1`、`hasAttemptedReactiveCompact` 重置为 `false`；而同一轮内部的异常重试只翻转对应的单次标志位，绝不会出现某个深层闭包变量忘复位导致的「鬼打墙」。

### 自愈回路一：`yieldMissingToolResultBlocks` 抢救孤立 `tool_use`

Anthropic Messages API 有一条铁律：**历史消息中的每一个 `assistant` `tool_use` 块，紧随其后的 `user` 消息里必须存在 `tool_use_id` 完全匹配的 `tool_result` 块**。只要缺一个配对，下一轮发往 API 的请求会当场被 HTTP 400 拒收（报工具调用 ID 不匹配），整段长会话直接报废。

在三种高频异常现场，孤立 `tool_use` 几乎必然发生：
1. 模型刚流式吐完 `tool_use` 块，网络闪断或客户端异常，工具压根没启动；
2. 工具执行到一半，用户按下 `Ctrl+C` 触发 `AbortSignal` 中断（进入 `aborted_tools` 分支）；
3. 主模型服务端过载触发客户端 fallback 降级切换到备用模型，前一个模型刚吐出的 `tool_use` 失去执行上下文。

Claude Code 的兜底策略非常务实：「先认错占坑，保住协议不断链」。主循环退出或重入前会扫描未闭合的工具调用，执行 `yieldMissingToolResultBlocks`，为每个孤儿 `tool_use` 合成一条显式标记失败的假 `tool_result` 塞回消息链：

```ts
// 为孤立 tool_use 合成协议合法的错误占位结果
yield createUserMessage({
  content: [{
    type: 'tool_result',
    tool_use_id: orphanToolUse.id,
    is_error: true,
    content: 'Tool execution was aborted or failed before completion.',
  }],
})
```

这样既满足了 API 死板的成对校验（这也是在终端按 `Ctrl+C` 打断工具后下一句提问依然能直接续接的原因），又通过 `is_error: true` 明确告知下一轮模型「上一步动作没做成」，让模型自行决定重试还是换方案。

### 自愈回路二：8K→64K 静默升档与最多 3 次 `nudge` 断点续写

单次回复的最大输出长度（`max_tokens`）在常规场景下默认设为 32K，但在部分控费特性开关下会被压到 8K。当模型一次性重写大文件或输出长方案撞上 `stop_reason === 'max_output_tokens'` 时，弹窗报错或直接展示半截残缺代码都会毁掉体验。

`queryLoop` 对此设计了两段式无感恢复：

- **第一段：静默升档重试（8K → 64K）**。如果当前请求受控费档位限制在 8K 触发了截断，主循环不向用户抛任何错误，直接把请求上限悄悄拉满到 **64K** 原地重发当前轮。用户体感只是「这一轮稍微多想了几秒」，拿到的直接是完整输出。
- **第二段：注入 `nudge` 指令断点续写（硬限 3 次）**。如果已经在 64K 顶格档位仍然截断，说明单次产出确实超出了物理上限。主循环会把 `state.maxOutputTokensRecoveryCount` 加 1，并在下一轮消息末尾塞入一条措辞极严厉的轻推（nudge）指令：

```text
Output token limit hit. Resume directly — no apology, no recap of what you were doing.
Pick up mid-thought/mid-code from the exact truncation point and break remaining work into smaller pieces.
```

为什么专门禁止模型道歉和回顾（`no apology, no recap`）？因为大模型看到报错提醒的默认惯性是先写两段「抱歉刚才输出超长了，让我回顾一下前面的架构再继续……」，这不仅破坏代码块的语法衔接，还会白白吃掉续写轮次的宝贵输出预算。一旦连续续写满 **3 次**（`maxOutputTokensRecoveryCount >= 3`）仍未收敛，主循环立刻止损退出，返回结构化退出码 `max_output_tokens_recovery`。

### 自愈回路三：413 `prompt_too_long` 单次被动压缩防重入

除了每次发请求前按阈值主动检查的五层压缩（详见[深挖（二）：五层上下文压缩金字塔](/posts/claude-code-compaction-pyramid.html)），有时单轮突然塞入超大附件或 Token 估算偏差，会导致请求直接被 API 以 HTTP 413 `prompt_too_long` 打回。

此时 `queryLoop` 检查 `state.hasAttemptedReactiveCompact`：
- 若为 `false`，先将其置为 `true`，紧急拉起一次被动全量压缩重写历史，随后用瘦身后的消息重试本轮；
- 若压缩后重发依然返回 413，由于 `hasAttemptedReactiveCompact` 已为 `true`，主循环拒绝二次压缩，直接以 `reason: 'prompt_too_long'` 干净退出，彻底封死「413 → 烧钱调摘要压缩 → 还是塞不下再 413 → 再烧钱压缩」的死循环。

### 17 类结构化退出 `reason` 的四象限归宿

所有正常与异常路径最终都不靠抛未捕获异常收场，而是汇聚为源码中定义的 **17 种结构化退出 `reason`** 返回给外层 `query` 做清理与遥测。按工程性质可归为四类：

| 退出象限 | 代表性 `reason` 枚举 | 触发条件与清理动作 |
|---|---|---|
| **正常收敛** | `completed` | 本轮流式响应不含任何 `tool_use`（`!needsFollowUp`），任务自然闭环 |
| **预算与治理拦截** | `max_turns` / `stop_hook_prevented` | 达到调用方设定的 `maxTurns` 上限强行止损；或用户配置的 `Stop Hook`（如提交前 lint 未过）返回拦截码阻止结束 |
| **用户主动中断** | `aborted_streaming` / `aborted_tools` | 流式吐字中途或后台工具执行中途捕获 `Ctrl+C` `AbortSignal`，取消子进程并调用 `yieldMissingToolResultBlocks` 补齐配对 |
| **物理上限不可恢复** | `prompt_too_long` / `max_output_tokens_recovery` / `image_error` | 单轮被动压缩后仍超窗口；64K 档位连续 3 次 `nudge` 续写仍截断；或输入多模态图片格式非法 |

## 自建 Agent 主循环的四条工程自检清单

把这套 1729 行主循环迁回自己的 Agent 项目时，可以直接按以下四条红线做架构自检：

1. **先查协议闭环，再谈花哨编排**：任一工具超时、进程被杀、用户中断或模型 fallback 后，历史消息链里是否会残留未配对的 `tool_use`？必须在 `finally` 或中断分支补齐 `is_error: true` 的占位 `tool_result`。
2. **用流式重叠榨干空闲等待，但默认串行加锁**：流式解析出单个只读工具即可提前并发投递 I/O，但工具注册表必须强制区分读写属性，缺省一律 fail-closed 走独占串行栅栏。
3. **每个自愈动作都必须配齐「显式计数器 + 熔断上限」**：无论是输出截断 `nudge` 续写（上限 3 次）还是 413 被动压缩（单轮上限 1 次），恢复计数必须放进单轮可快照的 `State` 对象，严禁无界 `while` 重试。
4. **把模式切换做成工具而非新循环**：类似只读规划、安全审查等阶段切换，优先通过工具动态收放权限池与注入周期性 `<system-reminder>` 实现，保持底层 `while (true)` 引擎纯粹单一。

下一篇我们拆开主循环每轮开头那道 `maybeCompact` 闸门，看 Claude Code 如何在不依赖向量检索的前提下，靠五层压缩金字塔与四通道恢复扛住上百轮长任务：[Claude Code 深挖（二）：五层上下文压缩金字塔与 Auto-Compact 分通道恢复](/posts/claude-code-compaction-pyramid.html)。
