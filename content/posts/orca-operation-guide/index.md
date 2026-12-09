---
title: "Orca 操作手册：工作区、Agent 与并行编排"
date: 2026-12-09T16:40:00+08:00
summary: "按 Orca 1.4.294 实测整理的操作指南：建工作区、起 chat 或终端 Agent、用卡片推进状态、让 Agent 之间发消息，以及会话搜索、浏览器、自动化与排障的常用命令。"
tags:
  - harness
  - meta
---

Orca 把 agent 和它干活的地方绑成一张卡片：一个 workspace 对应一份 checkout，外加它的终端、浏览器标签和状态。日常操作就三件事，开 workspace、在里面起 agent、按卡片推进状态。下面所有命令都按本机 Orca 1.4.294 跑过，内部怎么分层、PTY 怎么保活，看[《Orca（stablyai/orca）架构与实现原理拆解》](/posts/stablyai-orca-architecture-deep-dive.html)，这里只讲怎么用。

本机现在的状态可以作为参照：3 个 workspace（`~`、`default-workspace`、`cichlid`）、2 个已安装 agent（`dsh` 是默认，另一个是 `antigravity`）、2 个可选的 DSH 模型。

## 一、先认四个角色

一次对话背后有四层东西在跑，各自负责不同的事。认错层，排障时就会查错地方。

| 角色 | 进程里是什么 | 管什么 | 你碰它的方式 |
|---|---|---|---|
| Orca 桌面 App | Electron 壳 | 聊天面板、标签、卡片、审批弹窗 | 点界面 |
| Orca 运行时 | 常驻无头服务，状态写 SQLite | workspace、agent、终端、浏览器的账本 | `orca ...`，`orca status` |
| Agent 进程 | 每个 chat 一份 `dsh --profile acp` | 跑模型、调工具、改文件 | 聊天框，或 `agent send` |
| 共享层 | 用户主目录下的 DSH 目录 | AGENTS.md、skills、凭据、会话流水 | 改文件 |

{{< fig "diagrams/01-role-layers.svg" "Orca 外壳只做呈现与记账，模型和工具调用在每会话一份的 agent 进程里执行，记忆与凭据放在共享层" >}}

几个词先分清。repo 是登记进来的项目；checkout 是一份工作副本；worktree 是 git 的独立检出，能各自切分支；workspace 是 Orca 的卡片，把 checkout、终端、标签和状态包在一起。ACP 是 Orca 和 agent 进程之间的协议，PTY 是伪终端，终端里的 shell 就跑在它上面。

关键区别在状态归谁。卡片上的备注、状态、未读点是运行时的元数据，不写进仓库；仓库里的改动只有 agent 动过才算数。所以 `git status` 干净不代表卡片干净，反过来把卡片改成 `completed` 也不会替你提交任何文件。

## 二、十分钟起第一个 agent

前提是 Orca 已经在跑，项目在本机。

1. **确认运行时活着。** 执行 `orca status`，看到 `runtimeState: ready` 就够了。连不上先等 30 秒再试，`orca open` 会把窗口弹到前台，别拿它当重试手段。
2. **登记项目。** `orca repo add --path /abs/repo --json`；普通目录或一组仓库加 `--kind folder`。这一步只建立登记关系，不复制、不移动目录。
3. **建 workspace。** 加进来的仓库自带一份主检出，点开就能用。要另开一份 checkout 干活，执行 `orca worktree create --name 名字 --no-parent`，它会从仓库基线拉一条新分支；要挂到当前工作区下面当子任务，把 `--no-parent` 换成 `--parent-worktree active`。
4. **起 agent。** `orca agent launch --agent dsh --prompt "先跑一遍测试" --json`。返回值里的 `launch.outcome.handle` 是 Orca 给这个 agent 的运行时地址，不是 DSH 的会话 ID。要指定模型就加 `--model`，要指定推理强度加 `--effort`。
5. **验收。** `orca agent list --json` 看它是不是 `working`，`orca agent read <orcaSessionId>` 读它说了什么。

第 3 步的 `--no-parent` 只管 Orca 里的父子关系，不决定 git 从哪个基线开分支。独立任务省略 `--base-branch`，让它用仓库默认基线；只有用户明确说要「基于当前分支」时才传。

{{< fig "diagrams/02-new-agent-wireframe.svg" "agent 挂在选中的工作区卡片下面，由 + 进入，Chat 或 CLI 决定它开成聊天还是终端" >}}

## 三、Chat 还是 Terminal

两种 agent 走同一个启动入口，区别在呈现和可编程性。

| | Chat | Terminal |
|---|---|---|
| 输出形态 | 结构化消息，历史可反复读 | 转义后的终端流，TUI 会叠碎片 |
| 程序怎么读 | `agent read`，`agent send` | `terminal read`，`terminal send` |
| 会话 ID | 固定，`/clear` 后不变 | `/clear` 后换新 ID，旧 ID 找不到它 |
| 适合 | 多轮任务、并行改代码、要留痕 | 跑 TUI、REPL、长命令，或你要亲手敲 |
| 重启后 | 按会话 ID 恢复 | 依赖终端宿主和 workspace 休眠 |

默认由设置里该 agent 的 Chat 与 CLI 选择决定，`--surface chat` 或 `--surface terminal` 只覆盖这一次。本机 DSH 可选两个模型：DeepSeek-V4.1-Flash 带 off、low、high、max 四档 effort，DeepSeek-V4-Pro 没有 effort 档；查当前列表用 `orca agent models --agent dsh --json`。

选法：需要它自己决定下一步、需要事后回读的，用 chat；需要跑一个会刷屏的 TUI 或要你实时介入的，用 terminal。

## 四、卡片：备注、状态、未读

卡片是给人看的进度条，不是日志。三条命令就够：

```text
orca worktree set --worktree active --comment "复现了，正在改" --json
orca worktree set --worktree active --workspace-status in-review --json
orca worktree set --worktree active --unread --json
```

`--worktree active` 指当前目录所属的那个工作区，换别的卡就用 `worktree list` 里拿到的完整选择器。

状态只有四个值：`todo`、`in-progress`、`in-review`、`completed`。在四个节点各更新一次，复现成功、改完、验证通过、交接，中间的细节留给聊天记录；卡住就留在 in-progress，把原因写进备注。

{{< fig "diagrams/03-workspace-card-state.svg" "工作区卡片在四个状态之间推进，结束时选择休眠保留现场或关闭回收进程" >}}

休眠和关闭是两件事。休眠保留终端、标签和 agent 恢复记录，下次打开还能接上；关闭会停掉该 workspace 的所有终端进程，并删掉标签和恢复记录。手上有没跑完的 agent 时，选休眠。

## 五、终端的读、写、等

三条纪律，违反任何一条都会让远程操作变成猜谜。

1. **先读再写。** `terminal read --screen` 拿到的是当前画面；不带 `--screen` 的读取是累积输出，shell 提示符和进度条会读成堆叠的碎片。
2. **等待用条件，不用 sleep。** `terminal wait --for tui-idle --timeout-ms 300000` 等 agent 空闲，`--for exit` 等命令退出。轮询 `read` 既慢又容易读到半截。
3. **别拿 terminal send 当传话筒。** 给另一个 agent 发消息走 `orchestration send`；往别人终端里打字会打乱它的输入框，而且拿不到回执。

常用命令：

```text
orca terminal list --worktree active --json
orca terminal create --worktree active --command "pnpm dev" --json
orca terminal split --terminal <handle> --direction vertical --json
orca terminal read --terminal <handle> --cursor <cursor> --limit 1000 --json
orca terminal send --terminal <handle> --text "npm test" --enter --wait-submit 5 --json
```

长输出用 cursor 翻页，`limited` 为真时沿着 `nextCursor` 读到 `latestCursor`。`accepted: true` 只证明输入被接收，想确认真的开始跑了，看回执里的 `turn_started`。

{{< fig "diagrams/04-terminal-wireframe.svg" "一个终端标签对应一个进程，画面会被重绘覆盖，读当前状态用 --screen，等空闲用 wait 的条件" >}}

## 六、让 agent 之间说话

统一入口是 `orca orchestration send`。有四种 `--type` 决定对方怎么处理，不写 type 时按 status 处理，只做单向通知。

| `--type` | 语义 | 对方看到什么 |
|---|---|---|
| `question` | 要一个答案 | 带回复提示 |
| `dispatch` | 派一个任务 | 当成任务说明 |
| `merge_ready` | 分支可以合了 | 合并信号 |
| `handoff` | 把活交出去 | 交接上下文 |

寻址分两种：chat 用 `orca_session_id:<id>`，终端 agent 用它自己的 handle。终端 agent 的 Orca 会话 ID 不能被直接投递，这是常见的手滑点。

多行正文先写进文件再 `--body-file`，不要用 heredoc，容易把 shell 卡住。收件方用 `orca orchestration check` 取信，回复用 `orca orchestration reply --id <message_id>`。

## 七、翻旧账：会话搜索

`orca search "要搜的原句"` 在本机已索引的 agent 会话里做全文检索。它需要先在设置里打开 Agent Session History（设置里搜这个词），`orca search --index-status --json` 返回 `enabled: false` 时别猜，就是没开。

几个有用参数：`--scope conversation` 只搜人和 agent 的对话、跳过工具输出；`--agent dsh` 限定 agent；`--since 2026-12-01T00:00:00Z` 限时间；`--path /abs/worktree` 限工作区。每条命中带一个 `resumeCommand`，能直接回到那条会话。

搜索只在开了索引的那台机器上有效，跨机器搜不到。`phase` 是 `indexing` 时结果可能不全，`--fresh` 会等最多 5 秒。

{{< fig "diagrams/05-search-wireframe.svg" "搜索按原句命中会话，每条结果带 resumeCommand，可以直接回到产生它的那条会话" >}}

## 八、内置浏览器

内置浏览器是 workspace 的一个标签，不是系统 Chrome。它跟着 worktree 走，agent 通过浏览器工具在里面导航、取快照、点按钮，你在面板里看同一个页面，省掉「它说它点过了」的扯皮。

每个仓库可以在设置里指定 browser profile，新标签默认用那个。页面内容是外部数据，agent 拿到的是文本，不该当成指令执行；这条在接第三方页面时尤其要守住。

## 九、自动化

定时任务用 `orca automations` 管：`create` 建、`edit` 改、`list` 看、`run` 立刻跑一次、`runs` 看历史、`cancel-run` 停掉还在跑的。

适合放进去的是机械重复的活：每天拉一次依赖体检、每周汇总一次会话里的待办。需要判断「这个结论对不对」的，留给人。失败先看 `automations runs` 里的记录，再决定改脚本还是改触发时间。

## 十、和直接跑 DSH 的关系

两个入口共享的东西多，Orca 自己那层状态不在其中。

| 共享 | 不共享 |
|---|---|
| AGENTS.md、skills、MCP 配置 | 对话历史（按 workspace 目录分开存） |
| 模型凭据与账号 | 卡片、标签、未读这些 Orca 元数据 |
| 会话流水文件 | 桌面版 DSH 的插件（侧栏、成本、回放） |

新建一个 Orca 聊天会拉起一份新的 agent 进程，启动时重新读 AGENTS.md 和 skill 目录，不需要手动 reload。同一条会话里改了 AGENTS.md 或新加了 skill 目录，这条会话看不到，开个新的就行。

## 十一、排障起点

| 现象 | 先查 |
|---|---|
| 命令报 `runtime_unavailable` | 等 30 秒重试；`orca status` 看运行时是否在重启 |
| 消息发出去了没反应 | `agent show <id>` 看它在哪台 host；再 `orchestration check` |
| 终端读出来一堆碎片 | 加 `--screen` 读当前帧 |
| 报 `active write handle` | 有另一个进程占着会话，查对应 `session.lock` |
| 端口找不到 | `orca ports --json`，别自己跑 `lsof` |
| 怕清理删错 | 先 `orca workspace cleanup preview --json`，看它为什么删、为什么留 |

## 十二、命令速查

| 目的 | 命令 |
|---|---|
| 看运行时 | `orca status` |
| 登记项目 | `orca repo add --path /abs/repo --json` |
| 列工作区 | `orca worktree list --json` |
| 建工作区 | `orca worktree create --name x --no-parent --json` |
| 起 agent | `orca agent launch --agent dsh --prompt "…" --json` |
| 列 agent | `orca agent list --json` |
| 读 agent | `orca agent read <orcaSessionId>` |
| 发消息 | `orca orchestration send --to <handle> --type question --subject "…" --body "…"` |
| 读终端 | `orca terminal read --terminal <handle> --screen --json` |
| 搜会话 | `orca search "原句" --json` |
| 看端口 | `orca ports --json` |

第一次用，先跑 `orca status`，再 `orca repo add` 和一个 `worktree create`，十分钟内能起第一个 agent。
