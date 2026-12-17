---
title: "DSH 编队插件：开关、工具注入与一次认领"
date: "2026-12-17T16:00:00+08:00"
summary: "编队在 0.3.0 里拆成三个包：任务服务、工具插件和 Web UI。开关写一条 team/mode，工具插件监听会话事件，按 Agent 装卸 4 个任务工具和 team:policy；一次 claim 在每根串行事务里校验，revision 拦住拿着旧视图的调用方。"
description: "从插件装配看 DSH Agent Teams：三个包的职责边界，一次开关如何变成工具，一次 claim 如何写成一条 revision。"
tags: ["multi-agent", "architecture", "harness"]
slug: "dsh-agent-team-plugin"
---

> 源码版本：DeepSeek Harness `0.3.0-rc.2`，按安装包解包后的 `src/` 核对。任务板、依赖图和写范围的完整设计见 [Agent Teams：共享任务板与委派策略](/posts/dsh-agent-team.html)；那篇依据 `0.2.2-rc.1`。
> 这是《一个 Agent Harness 的解剖》的番外。系列目录：[《一个 Agent Harness 的解剖》](/posts/dsh-architecture-anatomy.html)。

在根会话里打开编队，下一次请求里会多出 4 个 `team_task_*` 工具，以及一段 `team:policy` 提示词。

触发这件事的是 Web UI 的一次远程调用，以及 Host 里一个监听会话事件的插件。模型只看到结果。

上一篇文章拆了任务板为什么要存完整快照，以及 claim 的原子性从哪里来。这篇看 0.3.0 的插件装配：三个包如何分工，开关如何变成工具，一次 claim 如何写成 rev2。

## 1. 三个包，三种责任

`dsh-agent-team` 是领域服务。`TeamService` 提供开关、任务读写和投影注册；任务状态由 `TeamTaskBoard` 与 `TeamJournal` 管。`TeamService` 的 inject 列表里没有工具注册表，也没有 UI，它只认 `agents`、`sessions`、`sessionPersistence`、`sessionProjections` 和 `subagents`（`packages/team/agent-team/src/index.ts:47`）。

`dsh-tool-agent-team` 是模型侧。它注册 `team_task_create`、`team_task_list`、`team_task_get`、`team_task_update` 四个工具和一个 `team:policy` prompt 段，自己不留任务状态。每个 Agent 的工具表由 `AgentToolRegistry` 按当前模式装卸（`packages/team/tool-agent-team/src/index.ts:101`）。

`dsh-client-ui-agent-team` 是浏览器侧。模型菜单里的开关、Session 面板的共享任务活动都在这里；它读 `agentTeam` 投影，唯一的写入口是 remote `agentTeams.setEnabled`（`packages/client/ui-agent-team/src/client/mount.ts:34`）。

Team 的身份就是根 Session id：projection 初始化时直接写 `TeamId(rootId)`，根日志里的 `team/mode` 与 `team/task` 是唯一的共享状态。历史 `team/member` 与 `team/message/*` 事件留在旧日志里，当前投影不校验、不保留；成员、寻址和收件箱由 subagent runtime 负责（`packages/team/agent-team/src/projection.ts:104`）。

普通 Session fork 要单独看。fork 会领一棵新树，继承前缀里的事件（包括 `team/mode`）不参与新根的选择；只有新根显式保存的 `team/mode` 或 `defaultEnabled` 初始化才会启用编队（`packages/team/agent-team/src/projection.ts:66`）。

{{< fig "diagrams/01-plugin-architecture.svg" "三个包各管一段：任务服务与任务板在 Host，工具按 Agent 装卸，Web UI 只读投影。任务事实只有一条写入路径。" >}}

图里任务事实只有一条写入路径：工具插件 → `TeamService` → `TeamTaskBoard` / `TeamJournal` → 根日志。浏览器不直接读日志，它订阅 `agentTeam` 投影；工具插件也不自己存任务，每次调用都回 `TeamService`。

投影把 `team/task` 快照和 `team/mode` 合成为 `{ enabled, tasks, failure? }`，并过滤 `deleted`；版本是 7（`packages/team/agent-team/src/projection.ts:207`）。

## 2. 一次开关如何变成工具

`TeamService.setEnabled(agent, enabled, signal)` 先找根：调用者不是根时直接报 `TEAM_LEAD_REQUIRED`。选择变化时，它向根日志追加一条 `team/mode`，然后 `await ctx.sessions.flush(root.session)`（`packages/team/agent-team/src/index.ts:112`）。事件先 append，再确认 flush；flush 失败会返回错误，但事件已经 append 到会话，重试同一个选择不会重复追加。

真正把选择传播到工具的是一个插件。它监听 `agent/created`、`subagent/start`、`agent/disposed`，以及全局 `session/event` 里的 `team/mode`。每次触发后，它调用 `sync(agent)` 或 `syncAll()`，把相关 Agent 的工具表设成四个任务工具或空表（`packages/team/tool-agent-team/src/index.ts:120`）。

`enabled(agent)` 也走 `ctx.agentTeams.isEnabled(agent)`：先 `rootOf`，再读根的投影。找不到活根的后代会被当作未启用，插件只吞这一种 `UNAUTHORIZED`，其他错误原样抛出。

`team:policy` 不在工具表里。它在 system prompt 组装时求值：启用就返回同一段策略文本，关闭就返回空串（`packages/team/tool-agent-team/src/index.ts:130`）。Lead 和 reviewer 看到同一段策略，新成员在 `subagent/start` 后拿到同一组工具；每个成员没有自己的开关。

{{< fig "diagrams/02-mode-tool-injection.svg" "一次开关的完整路径：setEnabled 追加 team/mode 并 flush，工具插件在会话事件上重算每个 Agent 的工具表，新成员在 subagent/start 后得到同样的工具与策略。" >}}

关闭不会删除事件，只追加 `{ enabled: false }`，任务和 subagent 都保留。工具表立即清空，当前步骤里还没开始的调用以 `UNKNOWN_TOOL` 失败；策略段在下一次组装时返回空串；已经开始的调用按它开始时被准入的模式跑完，之后开始的任务操作在事务入口检查当前模式，失败时报 `TEAM_DISABLED`。撤下的是模型侧的动作入口，任务事实留在根日志里，重新打开后任务板还是原样。

## 3. 一次认领如何写成一条 revision

`team_task_create` 生成 `task-N`，`revision=1`，状态 `pending`，`blockedBy` 和 `writeScopes` 来自请求，owner 为空（`packages/team/agent-team/src/task-board.ts:56`）。写之前会检查依赖引用和环，依赖任务必须是一个未删除的任务（`packages/team/agent-team/src/task-graph.ts`）。

Lead 创建完任务后还得通知成员。任务变化不会结束 `wait_agent`，也不会往收件箱塞消息或启动空闲 Agent；需要谁动手，就 `send_message`（`packages/team/tool-agent-team/README.md`）。成员随后用 `team_task_list` 或 `team_task_get` 拿到当前 `revision`，再调 `team_task_update`。

claim 的校验分三层：状态必须是 `pending`，所有 `blockedBy` 必须已 `completed`，调用者还要有权限。成员可以认领任务，`release` 和 `complete` 只允许当前 owner，`reassign` 只允许 Lead（`packages/team/agent-team/src/task-board.ts:118`）。

每个根有一条串行事务队列。`TeamJournal.transact(root.id, ...)` 把读状态、校验、append、flush 串在一起，不同根互不等待（`packages/team/agent-team/src/journal.ts:45`）。事务先比对 `current.revision !== expectedRevision`，再校验状态与权限；不等就报 `TEAM_TASK_STALE_REVISION`，错误里带当前 revision（`packages/team/agent-team/src/task-board.ts:132`）。

队列已经阻止并发写者交错，revision 拦的是另一类情况：模型拿着上一轮读到的旧任务视图，在新的请求里继续 complete。这个调用在事务里才发现当前已经是 rev3，就失败并要求先 get。

持久化也有一个中间态。`appendAndFlush` 先 `root.session.append('team/task', { version: 2, ... })`，再 `ctx.sessions.flush(root.session)`；`flush` 返回 false（没有持久化监听器参与）或抛错时，抛 `TEAM_TASK_PERSISTENCE_UNCONFIRMED`。任务已经可见，但持久性没有确认，调用方应先读任务再决定是否重试（`packages/team/agent-team/src/journal.ts:63`）。

`team/task` 事件带完整任务快照，没有增量 diff。每次变更 revision 加一；投影按顺序回放，revision 必须从 1 开始连续增长，否则进入 failure 状态。浏览器看到的完整任务板是投影过滤掉 `deleted` 之后的结果。

{{< fig "diagrams/03-claim-sequence.svg" "一次认领与完成的时序：claim 先写 rev2，complete 携带 expected_revision=2；若根日志已经被改到 rev3，事务返回 TEAM_TASK_STALE_REVISION，模型需要先 get 再重试。" >}}

工具结果里，owner 的 id 会被替换为名字：`tool-agent-team` 在返回视图前用 `ctx.subagents.resolveName` 查名字，模型拿到的 owner 字段通常是 `reviewer`；`ownerId` 被省略，查不到名字时才回落到 id（`packages/team/tool-agent-team/src/index.ts:101`）。

## 4. 边界与代价

编队的共享面很窄：根日志里的模式与任务快照，加上共享工作区。它不共享对话历史，也没有跨进程的协调。任务板在一个 DSH Host 进程里生效，进程之外的并发写入不在保证范围；`writeScopes` 只做提示，文件系统不检查它。

没有 lease、没有超时、也没有自动回收 owner。成员被 interrupt、disposed 或进程退出，任务仍记着它的 id；要把任务交出去，Lead 只能 `release` 或 `reassign`。`reassign` 的目标必须是仍在树里的 continuable 后代或根，不能凭空造一个成员。

新建根默认关闭。`defaultEnabled: true` 只影响新建根（包括普通 fork），初始化时写成 `team/mode`；恢复会话不会补默认值，已有选择优先。旧根日志里只有历史任务板、没有 `team/mode` 选择时，这个根仍然启用，免得升级后任务突然消失。投影记录 `failure` 后，任务读写会报 `TEAM_STATE_CORRUPT`。

任务板最多保留 256 个未删除任务，`deleted` 是墓碑，列表和浏览器视图都过滤掉它；删除前还要检查有没有未删除任务依赖它。任务数量到上限时，创建返回 `TEAM_TASK_LIMIT`，旧任务不受影响。

## 5. 源码索引

| 文件 | 看什么 |
|---|---|
| `packages/team/agent-team/src/index.ts` | `TeamService`；`inject` 47，`isEnabled` 94，`setEnabled` 112，任务入口 128 / 159 |
| `packages/team/agent-team/src/journal.ts` | 每根串行队列与 flush；33 / 45 / 63 |
| `packages/team/agent-team/src/task-board.ts` | 创建 56，update 118，revision 132，owner 授权 138 |
| `packages/team/agent-team/src/projection.ts` | 继承前缀 66，状态回放 104，任务板定义 207 |
| `packages/team/tool-agent-team/src/index.ts` | 同步 101 / 120，事件监听 122–129，prompt 段 130，工具注册 137 起 |
| `packages/client/ui-agent-team/src/client/mount.ts` | 注册 34，`setEnabled` remote 43，活动面板 73 |
| `packages/team/agent-team/src/task-graph.ts` | 依赖图校验 |
| `packages/team/tool-agent-team/README.md` | 策略文本、唤醒边界与关闭语义 |

三个包共享的只有 `ctx.agentTeams` 这层服务和一条根日志。开关、工具、策略和面板都围绕这条日志重算；任务板背后的归属与收敛，仍然要 Lead 用 `release` / `reassign` 和 `send_message` 自己处理。
