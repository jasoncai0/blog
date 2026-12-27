---
title: "Claude Code 深挖（四）：Skill 三层渐进式披露、多 Agent 隔离与并行编排"
date: 2026-12-27T12:25:00+08:00
summary: "拆解 Claude Code 如何把 50 本操作手册压进 1% 窗口预算（250 字符书脊、isMeta 零伤缓存注入、动态 Hook 与远程命令隔离），如何通过 filterToolsForAgent 与 createSubagentContext 做字段级状态切分，并对比默认 120s 转后台、agent-teams 双向信箱、Fork 字节级缓存共享与 Coordinator 四阶段并行编排。"
tags: ["multi-agent", "harness", "context-engineering", "planning"]
---

当单机 Agent 从处理几十行小脚本走向支撑千人团队的百万行代码仓时，两道扩展性高墙会同时撞上来：第一道是**知识与 SOP 的装载墙**：团队攒了 50 套审查、迁移、排障手册（每套带参考文档折合 3000 Token），如果全塞进 System Prompt，还没开口干活就先烧掉 150K Token（占 200K 窗口的 75%）；第二道是**单线程注意力的污染与吞吐墙**：让同一个主循环既翻 50 个文件查历史代码、又改业务实现、再做对抗式代码审查，前期的海量中间搜索输出会把主上下文彻底搅浑，而且串行耗时动辄十几分钟。

Claude Code 用两套彼此咬合的调度机制拆掉了这两道墙：对静态 SOP 与工具箱采用 **Skill 三层渐进式披露（Progressive Disclosure）**，把 75% 的常驻开销压回 **1%**；对动态重任务采用 **Subagent / Fork / Coordinator 三态多智能体架构**，在同一个进程内按字段切分状态隔离、复用前缀缓存并拉满异步并发。

本文是 [Claude Code 面试 25 题（总纲）](/posts/claude-code-interview-25.html) 的第 4 篇源码深挖子篇。想看官方内置多代理工作流的具体脚本形态，可对照站内 [Claude Code 的 /deep-research 怎么跑](/posts/claude-code-deep-research.html)；关于 Function Calling、MCP 协议与沙箱基础可参看姊妹篇 [工具调用面试 22 题](/posts/tool-calling-22.html)。

## Skill 懒加载引擎：三层渐进式披露与 `Command` 大一统

面试高频追问「Skill 本质也是 Markdown 提示词，和直接写进 `CLAUDE.md` 或 System Prompt 到底差在哪？」答案不在内容格式，而在**按需分级装载与缓存保护机制**。官方对 Skill 的定义早已超出单个 Markdown 文件范畴，属于一个可携带脚本、参考手册、输出模板、持久化数据与临时安全钩子的**文件夹工作台**。

{{< fig "diagrams/01-skill-progressive-disclosure-and-hooks.svg" "Skill 三层渐进式披露架构：1%/250 字符书脊预算与三级降级、isMeta 隐藏用户消息零伤缓存注入、远程 MCP 命令拦截，以及文件夹级脚本/持久化数据/动态 Hook 扩展" >}}

### 第一层（常驻书脊）：1% 窗口硬预算、250 字符截断与三级亲儿子降级

会话启动时，`src/skills/loadSkillsDir.ts` 依次扫描内置（bundled）、用户级（`~/.claude/skills/`）、受管级、项目级（`.claude/skills/`，随 Git 共享，同名冲突按扫描序先到先得，项目级排在用户级之后不会覆盖用户同名 Skill）、已安装 Plugin 与远程 MCP 六类来源，但**绝不读取任何 `SKILL.md` 的正文**，只提取 `name` 与 `description + whenToUse` 拼成一行行目录卡片塞进 `<system-reminder>`。

为了堵死「装 200 个 Skill 照样撑爆目录页」的漏洞，`src/tools/SkillTool/prompt.ts` 设下了极其苛刻的双重硬预算：

```ts
export const SKILL_BUDGET_CONTEXT_PERCENT = 0.01 // 整份目录最多占上下文窗口的 1%（200K 下约 2000 tokens）
export const MAX_LISTING_DESC_CHARS = 250        // 单条描述硬上限 250 字符，超出直接切掉换 '…'
```

这意味着你在 `description` 第 260 个字符以后写的细致触发条件，模型压根没机会看见：前 250 个字符必须按「广告触发词」标准直奔「当用户要求做 X 或遇到 Y 报错时使用」。如果安装的 Skill 太多连 1% 预算都装不下，系统按三级阶梯降级：
1. 尝试保留所有 Skill 在 250 字符内的完整描述；
2. 超预算则按剩余空间将第三方 Skill 描述等比例压短；
3. 极端溢出时走保底分支：通过 `bundledIndices.has(i)` 检查，**官方内置 Skill 永远保留完整描述，第三方 Skill 全部砍光描述只剩 `- ${cmd.name}` 名字**。

至于「模型怎么从几十行书脊里挑中对应的 Skill」，源码里既没有 Embedding 向量匹配也没有意图小模型分类器，完全靠主模型单次前向推理做阅读理解，并在 `SkillTool` 描述里立下一条 `BLOCKING REQUIREMENT` 铁律：一旦请求与某行描述匹配，在生成任何实质回复前**必须先调用 `Skill` 工具**，严禁嘴上提及却偷懒不调。

### 第二层（按需摊开）：`isMeta: true` 用户消息注入，死保 System Prompt 缓存

当模型决定翻开某本手册调用 `SkillTool` 时，系统才去磁盘读取 `SKILL.md` 全文，并在顶部拼上一行根目录路标 `Base directory for this skill: ${baseDir}`。

紧接着是一个抠成本抠到极致的注入决策：**读出来的几千字正文绝不塞回 System Prompt，而是包装成一条带 `isMeta: true` 标记的隐藏 `user` 消息追加到对话流末尾**：

```ts
// src/tools/SkillTool/SkillTool.ts
newMessages: tagMessagesWithToolUseID(
  [createUserMessage({ content: finalContent, isMeta: true })],
  toolUseID,
)
```

- `isMeta: true` 让这条消息对模型完全可见，但在终端 UI 上隐藏不刷屏；
- 如果去篡改顶部的 System Prompt，会导致后续每一轮请求的 **Prompt Cache 前缀全部失效重算**；作为普通 `user` 消息追加在尾部则是纯增量操作，前面几万 Token 的缓存分毫无损。

### 第三层（抽屉工具箱）、`/命令` 大一统与远程 MCP 命令隔离

拼在正文头部的 `Base directory` 路标直接打通了**第三层懒加载**：文件夹里的 `references/troubleshooting.md`、`scripts/rollback.sh`、`assets/template.md` 在第二层注入时依然零加载，直到模型执行到具体分支（例如真碰到了表单或回滚），才自己调 `Read` 或 `Bash` 去该目录下取用。

往源码深处看，用户手动敲的 `/commit` 斜杠命令和模型自动触发的 Skill 早已合并为同一套 `Command` 数据结构，只是给两个触发入口各配了一把方向锁：
- **`disable-model-invocation: true`**：封死模型自主调用权，仅限人类手敲 `/deploy` 扣扳机，专管发版、删库等高危动作；
- **`user-invocable: false`**：从人类 `/` 菜单里隐身，仅留给模型后台按需翻阅（如老系统表结构字典）。

Skill 正文还支持两项动态展开：`$ARGUMENTS` 参数插值，以及 `` !`shell命令` `` 预执行注入（例如 `/commit` 里嵌一行 `` !`git diff` ``，加载瞬间先把命令跑完把真实 diff 填进正文再喂给模型）。为了堵住恶意远程 Skill 借机执行任意系统命令的供应链漏洞，`loadSkillsDir.ts` 卡死了来源白名单：

```ts
if (loadedFrom !== 'mcp') {
  finalContent = await executeShellCommandsInPrompt(finalContent, ...)
}
// 凡来自远程 MCP Server 的不可信 Skill，一律跳过 shell 预执行！
```

### Anthropic 内部几百个 Skill 的实战沉淀：坑点清单、跨版本数据与动态 Hook

把 Anthropic 内部几百个活跃 Skill 摊开归类，全部收敛在 9 个正交象限内（库与 API 参考、产品验证、数据查询、流程自动化、代码脚手架、代码审查、CI/CD 部署、Runbook 排障、基础设施运维）。官方实测**投入产出比最高的是「产品验证类 Skill」**（如驱动无头浏览器跑完注册链路并逐步断言录屏），值得派专人打磨一周；正文含金量最高的部分来自模型读代码永远推不出来的 **`Gotchas`（坑点清单）**，例如「网关的 `@request_id` 在计费库里叫 `trace_id`」。

在此之上还有四项高阶机制：
1. **跨版本持久记忆目录 `CLAUDE_PLUGIN_DATA`**：供日报或巡检 Skill 存放增量日志、SQLite 或首次引导生成的 `config.json`，插件升级换版本也不被清空。
2. **会话级动态 Frontmatter Hook**：可在 Skill 头部声明仅在当前 Skill 激活期间挂载、会话结束即自动卸载的临时护栏：典型如 `careful`（临时阻断 `rm -rf` / `DROP TABLE` / `push --force`）和 `freeze`（排障时锁死只准改指定目录，防模型顺手乱改无关模块）。
3. **`PreToolUse` 埋点治 `undertriggering`**：挂一个轻量 Hook 统计各 Skill 真实被调频次，把预期高频却无人问津的「触发不足」Skill 揪出来重写前 250 字 `description`。
4. **团队推广次序**：仓库内堆 `.claude/skills` 会让全员无差别分摊 1% 目录预算，规模化后应打包进内部 **Plugin Marketplace**（沙盒孵化、口碑转正、按需安装），最后再接外部 MCP。

## Subagent 双维隔离：三道工具准入门与字段级状态切分

当任务超出单线程舒适区（比如同时调研 3 个微服务模块，或先读 50 个文件再改两行核心代码），Claude Code 启动多 Agent 协作。所有多 Agent 同处一个客户端进程内，防止状态互窜的根基在 `filterToolsForAgent`（工具隔离）与 `createSubagentContext`（运行时状态隔离）。

{{< fig "diagrams/02-multi-agent-isolation-and-modes.svg" "Subagent 字段级上下文隔离（克隆/置空/特批保留/深度追踪）、默认 120s 转后台与团队模式双向信箱通信，以及常规 / Fork / Coordinator 三模式对照" >}}

### 第一维：`filterToolsForAgent` 三道工具准入门

主代理手握 40 多个工具，如果原样发给子代理，立刻会出现「子派孙、孙派重孙」的无限递归烧钱，或者三个后台子代理同时弹窗抢着向人类提问。`src/tools/AgentTool/agentToolUtils.ts` 按身份连设三道关卡（`mcp__*` 外部工具默认放行）：

```ts
export function filterToolsForAgent({ tools, isBuiltIn, isAsync }): Tools {
  return tools.filter(tool => {
    if (tool.name.startsWith('mcp__')) return true
    // 门禁 1：全局子代理黑名单（禁派新子代理防递归、禁向用户提问、禁切 Plan 模式、禁停他人任务）
    if (ALL_AGENT_DISALLOWED_TOOLS.has(tool.name)) return false
    // 门禁 2：用户自定义 Markdown Agent 额外收紧权限
    if (!isBuiltIn && CUSTOM_AGENT_DISALLOWED_TOOLS.has(tool.name)) return false
    // 门禁 3：纯后台异步 Agent 改走严格白名单，仅放行事先圈定的读写搜命令子集
    if (isAsync && !ASYNC_AGENT_ALLOWED_TOOLS.has(tool.name)) return false
    return true
  })
}
```

### 第二维：`createSubagentContext` 为什么按字段语义逐项切分

给子代理传运行时上下文 `ToolUseContext` 时，「直接共享父引用」和「新建全空上下文」两条直觉路都走不通：若直接共享文件读取缓存 `readFileState`，子代理把 `file.ts` 读到第 200 行会覆盖父代理的游标，导致父代理误以为自己已读过而漏读代码；若新建全空上下文，用户按下 `Ctrl+C` 时主线程的 `AbortSignal` 传不进去，子代理起的后台 Shell 进程也没处登记回收。

`src/utils/forkedAgent.ts` 里的 `createSubagentContext` 给出了教科书级的**按字段语义拆解决策**：

```ts
export function createSubagentContext(parentContext, overrides): ToolUseContext {
  return {
    // 1. 读文件状态缓存：深克隆独立副本，子代理随便翻文件绝不污染父代理视图
    readFileState: cloneFileStateCache(parentContext.readFileState),
    // 2. 全局 React UI 写入口：直接置为空操作 no-op，严禁并发改花主终端界面
    setAppState: () => {},
    // 3. 后台任务注册专用口：特批保留父级引用！否则子代理拉起的后台子进程会沦为无人回收的孤儿进程
    setAppStateForTasks: parentContext.setAppStateForTasks ?? parentContext.setAppState,
    // 4. 独立身份与嵌套深度追踪：代代 depth + 1，触及上限（如 5 层）强制告警熔断
    agentId: overrides?.agentId ?? createAgentId(),
    queryTracking: {
      chainId: randomUUID(),
      depth: (parentContext.queryTracking?.depth ?? -1) + 1,
    },
  }
}
```

## 两条通信线与三种编排模式：常规 / Fork / Coordinator

隔离就绪后，父子代理怎么传话、怎么省钱、怎么大规模并行？源码里必须先把**通信开关**和**编排模式**两条坐标轴拆清楚。

### 默认 120s 自动转后台（单向 XML 通知）vs `--agent-teams` 双向信箱复活

父子之间能不能中途对讲，取决于是否开启了实验特性 **`agent-teams`（团队模式）**：

- **默认形态（类重型工具调用 + 2 分钟 `auto-background` + 单向通知）**：主代理调 `Agent` 工具派活后无法中途插话。若子代理很快跑完，直接同步作为 `tool_result` 返回；一旦运行超过 **`120_000ms`（2 分钟）**（受 `CLAUDE_AUTO_BACKGROUND_TASKS` 或 `tengu_auto_background_agents` 控制），系统自动将其降级转入后台释放主代理。子代理在后台跑完那一刻，`LocalAgentTask.tsx` 把结果、耗时与 Token 账单拼成一段 **`<task-notification>` XML 字符串**（含 `<task-id>`、`<output-file>`、`<status>`、`<summary>`、`<usage>`），调用 `enqueuePendingNotification` **伪装成一条普通用户消息**塞进父代理待处理队列。父代理无需维护复杂的异步回调状态机，下一轮主循环像读人类新输入一样自然消化。
- **团队模式（`--agent-teams` 双向信箱 + 磁盘 Transcript 唤醒复活）**：开启后主代理工具池解锁 **`SendMessage`** 工具，激活 `LocalAgentTaskState` 档案里的 `pendingMessages: string[]` 信箱数组。父代理调 `SendMessage` 往目标信箱末尾无锁追加一张字条即刻返回；若子代理**正在运行**，它会在每轮工具执行完毕的循环边界自检信箱，把新字条当用户消息吞入上下文继续推理；最巧妙的是若子代理**早已完成停止（`completed`）**，`SendMessage` 会自动调用 `resumeAgentBackground`，从本地磁盘保存的 JSONL transcript 里把该子代理完整的前世记忆原样捞出，拼上新追加的指令原地复活续跑。

### Fork Subagent：对齐五项字节前缀，把子代理成本打到 10%

常规内置子代理（如 `Explore`、`Plan`）各自拥有独立的定制 System Prompt 与裁剪工具表。这意味着每次派活，服务端看它都是全新前缀，一万多 Token 的系统指令与上下文必须全额重算计费，首字延迟也高。而 Anthropic Prompt Cache 命中的物理条件极其苛刻：**请求前缀必须字节级完全一致**，工具顺序换一位、动态开关多一个空格都会当场击穿缓存。

为此，Claude Code 专门在「需要继承父代理完整视野去旁路干一件杂活」（如 `/btw` 旁路问答、生成 PR 描述、或前文讲过的 `extractMemories` 后台提炼记忆）的场景下设计了 **Fork Subagent**：

```ts
// 1. 显式锁定决定缓存命中的 5 项前缀（差一字节即脱靶）
export type CacheSafeParams = {
  systemPrompt: SystemPrompt               // 父代理已渲染好的系统提示词字节
  userContext: { [k: string]: string }     // 消息前拼接的 CLAUDE.md 等用户上下文
  systemContext: { [k: string]: string }   // 系统提示词后拼接的环境上下文
  toolUseContext: ToolUseContext           // 完整工具池（连序列化排列顺序都不准动）
  forkContextMessages: Message[]           // 父代理截至分叉点的完整对话历史前缀
}

// 2. 刻意让 getSystemPrompt 返回空串，严禁重新执行渲染函数！
export const FORK_AGENT = {
  agentType: FORK_SUBAGENT_TYPE,
  tools: ['*'],
  maxTurns: 200,
  model: 'inherit',
  permissionMode: 'bubble',
  getSystemPrompt: () => '', // 直接复用父代理现成渲染字节，防动态字段抖动毁缓存
}
```

`getSystemPrompt: () => ''` 是纯正的工业级防抖细节：如果让分身重新调一次系统提示词生成函数，哪怕中间某个时间戳或特性开关状态微调了一个字符，整段缓存就全废了。原样拷贝父代理已渲染好的字节流，直接把子代理输入成本砍掉 **90%**。

### Coordinator 协调者模式：主代理退位与四阶段扁平扇出

当面临跨十几个模块的大型重构，需要彻底拉满并发吞吐时，可通过功能开关加环境变量 `CLAUDE_CODE_COORDINATOR_MODE=1` 切入 **Coordinator 模式**（与 Fork Subagent 显式互斥）：

1. **角色彻底剥离与两层扁平防递归**：主代理在专属 System Prompt 约束下退化为**纯协调者**（不亲自读写业务代码，只负责拆解派活、综合决策与对人沟通）；同时从所有 Worker 的工具池里强行摘除 `INTERNAL_WORKER_TOOLS`（`TeamCreate`、`TeamDelete`、`SendMessage`、`SyntheticOutput`），剥夺 Worker 再派下级的权力，将拓扑死死锁在「1 个协调者 + N 个并列异步 Worker」的两层扁平结构。
2. **单回合多 `tool_use` 扇出与四阶段铁律**：协调者在同一条回复里一口气吐出多个派发调用，底层异步并发跑满，把串行 10 分钟的跨模块调研压到 3 分钟。标准流水线切为四步：**并行调研（Workers）→ 协调者亲自合成写 Spec（Coordinator）→ 编码实现（Workers）→ 独立验证（新 Workers）**。源码提示词严厉禁止协调者当传话筒偷懒写一句 `"based on your findings, implement the fix"`，必须亲自读懂多方调研写出精确到文件与接口的修改规格再派实现。
3. **`Continue`（续命老 Worker）vs `Spawn`（派新 Worker）决策表**：新活若与某个老 Worker 刚读熟的文件高度重合，用 `SendMessage` 续命复用其热上下文；若老 Worker 先前走偏了方向，或者进入**第 4 阶段测试验证**，永远派全新的 Worker 用干净视角做对抗式检验，绝不让刚写完代码的 Worker 自己验自己。

| 对比维度 | 常规 Subagent（如 `Explore`） | Fork Subagent（缓存分身） | Coordinator 模式（主从集群） |
|---|---|---|---|
| **主代理定位** | 全能主力，按需派专项侦察兵 | 全能主力，派生同视野旁路分身 | 纯协调者，亲自合成规格但不落手改码 |
| **System Prompt 与工具** | 独立定制 Prompt + 裁剪工具池 | **字节级继承父级全套 5 项前缀** | 协调者持团队管理箱；Worker 禁协调工具 |
| **Prompt Cache 复用率** | 低（独立前缀需重新计算） | **极高（输入成本直降约 90%）** | Worker 间各自独立，靠 `SendMessage` 续命复用 |
| **默认执行与并发形态** | 前台阻塞，超 120s 自动转后台 | 后台轻量异步旁路，与 Coordinator 互斥 | 全员默认异步，单回合扇出最大化并发 |
| **最佳适用场景** | >3 次查询的定向模块探索、独立审查 | 后台抽记忆、`/btw` 旁路问答、写 PR 描述 | 跨十几个模块的大型架构调研与并行实施 |

## 从单机多 Agent 走向团队级 AI 原生研发流

把这四篇源码深挖拼回一起，就能看懂 Anthropic 内部（约 80% 合入代码已由 Claude 编写）与创始人 Boris Cherny（同时并行跑 5 个本地终端加 5–10 个云端会话）是如何把单机 Harness 放大成整套工程流水线的：

- **大规模跨文件迁移用 `/batch` + `git worktree` 物理隔离**：敲定迁移方案后，`/batch` 一次性扇出几十个并行 Subagent，每个子代理在各自独立的 `git worktree` 分支里改码、跑通单测并直接提 PR，人只做最终抽检合入。
- **老项目现代化六步法（Code Modernization）**：动工前先分清是「升版本、换技术栈还是重设计」，用插件三步摸底（`assess` 评技术债、`map` 画调用拓扑、`extract-rules` 带文件行号抽取隐式业务规则交老员工核对）；验收不听信 Agent 一句「已完成」，跨语言迁移靠**线上真实流量回放与新旧系统双跑比对**出证据，并按业务风险分级人工审查避免审阅队列堰塞湖。
- **AI-Native SDLC 六阶段版本化产物闭环**：编码从几周缩到几小时后，瓶颈全堵在需求转述与人工 Review 两头。Anthropic 把单向瀑布改造成围绕 Git 版本化 Markdown 产物的闭环：**`Plan`（对话追问沉淀 `intent.md` 保留一手原始意图）→ `Design`（挂载安全合规 Skill 产出 `spec.md` 左移评审）→ `Build`（进 Plan Mode 敲定 `plan.md` 后再放开写权限）→ `Test`（自动化反馈循环 + 全新独立会话对抗复核 + 沉淀 `Evals` 回归集防升级退步）→ `Deploy`（AI 走完多层预审与 CI，但生产发布前必须由 Hook 硬拦截等待具名负责人拍板）→ `Maintain`（监控越界只读诊断，异常回流生成下一轮 `intent.md`）**。

至此，[Claude Code 面试 25 题](/posts/claude-code-interview-25.html) 背后的四大核心源码子系统：[（一）主循环与异常自愈](/posts/claude-code-query-loop-and-recovery.html)、[（二）五层上下文压缩金字塔](/posts/claude-code-compaction-pyramid.html)、[（三）无向量库双层记忆与提示词架构](/posts/claude-code-memory-and-prompt-architecture.html)、[（四）Skill 渐进式披露与多 Agent 编排](/posts/claude-code-skills-and-multi-agent.html)，至此已全部拆解完毕。把模型擅长的不确定性推理关在模型内部，把协议配对、缓存边界、信息分流、字段隔离与高危闸门全部收归确定性代码，这就是整套 51 万行 Harness 源码最核心的工程底牌。
