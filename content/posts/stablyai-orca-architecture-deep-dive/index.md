---
title: "Orca（stablyai/orca）架构与实现原理拆解"
date: 2026-12-07T17:45:00+08:00
summary: "拆解 stablyai/orca 如何用 Electron 壳、无头 Node 24 运行时 orcad、Rust 终端宿主、SQLite 多 Agent 编排与 Cloudflare DO 零明文中继，把 30+ CLI Agent 组装成跨端并行开发平台。"
tags:
  - architecture
  - agent
  - multi-agent
  - harness
---

`stablyai/orca` 把一个面向多 Agent 并行开发的 IDE 拆成了五层故障域：Electron 只留作桌面呈现壳，核心运行时下沉为零 Electron 依赖的 Node 24 服务 `orcad`，PTY 生命周期托管给独立 Rust 进程 `orca-terminal-host`，多 Agent 协作状态全部落进本地 SQLite，跨端穿透则交给分面的 Cloudflare Durable Objects 与 E2EE v2 端到端加密。这套结构回答了一个具体工程问题：当 30 多种外部 CLI Agent 同时跑在本地、SSH 远端和云 VM 里，桌面重启、手机弱网、插件越权和主线程卡顿怎么才能互不拖垮。

本次拆解直接核验自 `stablyai/orca` 主干源码（版本 `1.4.214`，commit `94227116`，截至 2026-12-06）。仓库包含 39,102 个 TypeScript / TSX 源文件（33,915 个 `.ts`、5,187 个 `.tsx`）、80 个 Swift 文件与 27 个 Rust 文件；按顶层目录计（含测试与资源文件），`src/main` 为 16,005 个、`src/renderer` 为 13,639 个、`src/shared` 为 5,093 个、`mobile` 为 4,043 个。下文所有路径、常量、协议字段与表结构均来自源码实证，推断与边界条件会在对应段落标明。

## 一、整体分层：为什么桌面 IDE 要拆成五个独立边界

把所有后台运行时、终端和插件面板挤在同一个 Electron 桌面应用里在早期开发最快，但在多 Agent 并行场景下会立刻撞上四堵墙：Electron 主进程崩溃或升级会把所有活跃 PTY 和正在改代码的 Agent 一起杀掉；无头 Linux 服务器和云 VM 装不了桌面环境；SQLite 同步扫描、文件监听和历史解析会把主线程事件循环与 4 GB V8 指针压缩堆撑爆；第三方插件一旦共享主渲染进程会话，就能绕过 CSP 通过 DNS 预取或 WebRTC 外联外泄工作区数据。

Orca 的解法是按故障域和运行环境切出五层边界，让每一层都能独立重启、独立部署或被静态门禁硬约束。

{{< fig "diagrams/01-system-architecture.svg" "Orca 按故障域拆分为 Electron 桌面壳、零 Electron 的 Node 24 运行时 orcad、Rust 原生宿主、30+ 外部 Agent 工作负载与云端 DO 中继五层边界" >}}

这套分层里最关键的五个设计落点，按对系统稳定性的影响排序如下：

1. **无头运行时 `orcad` 强约束零 Electron 依赖。** `src/main/orcad/` 和 `src/main/runtime/` 运行在纯 Node 24 上，CI 里的 `config/scripts/static-analysis/process-boundaries/check-runtime-electron-ratchet.mjs` 会用 `esbuild` 扫描全依赖图，只要 `orca-runtime.ts`、`runtime-rpc.ts`、`orcad/main.ts`、`cli/index.ts` 或 11 条结构化聊天通道出现任意传递引用 `electron`，构建立刻失败，基线固定为 0。
2. **35 个以上独立 Worker 把重活迁出主事件循环。** `config/build-plugins/main-build-entry-points.ts` 注册了超过 35 个独立入口：`bots-db-worker-entry`、`orchestration-reader-entry`、`journal-sql-worker-entry` 接管所有 SQLite 读写；`utility-worker-host-entry` 把聊天读取线程迁出主进程 V8 堆笼；`parcel-watcher-process-entry` 隔离原生文件监听崩溃；`main-thread-hang-watchdog-entry` 甚至专门用来捕获 macOS AppKit 主线程死锁。
3. **Electron 侧的 `BackendSupervisor` 按需启停 `utilityProcess`。** `src/main/backend-desktop/backend-supervisor.ts` 不在应用启动时预热统计与用量后台，只在首次收到 `BACKEND_PORT_REQUEST` 或控制调用时通过 `utilityProcess.fork` 拉起，空闲后定时回收，实测在未打开用量面板时省下约 28 MiB 物理内存。
4. **一套 `OrcaRuntimeRpcServer` 同时服务所有端。** `src/main/runtime/rpc/server/runtime-rpc.ts` 对本机 CLI 暴露 Unix Socket 或 Windows Named Pipe（`src/cli/runtime/connection/transport.ts`），对 Web、配对桌面和移动端暴露 WebSocket，所有调用方共享 `src/shared/rpc-contract/` 下的同一套参数与响应契约。
5. **多端布局冲突靠 `layout-owner` 明确单写者权威。** `src/main/layout-owner/host-layout-owner.ts` 区分 `window`（由桌面窗口持有分屏状态）与 `main`（由宿主进程统一持有）两种布局所有权模式，且 `orcad` 启动时显式清理继承自桌面启动器的 `ORCA_LAYOUT_OWNER` 环境变量，避免桌面窗口、Web 端和手机端同时改写分屏布局导致彼此覆盖。

## 二、无头运行时与终端保活：宿主机重启后 PTY 怎么不断

终端不死靠两件事同时成立：一是 PTY 进程树不挂在 Node 或 Electron 进程下，由更稳定的独立 Rust 进程 `orca-terminal-host` 托管；二是 Node 侧守护进程升级或重连时，Unix Socket 路径交接不能出现空窗期，也不能让退出中的旧进程误删新进程的套接字。

先看最容易踩坑的 Unix Socket 交接问题。Orca 在 `src/main/daemon/AGENTS.md` 里记录了真实事故：Node 的 `net.Server.close()` 会在关闭时直接 `unlink` 自己绑定过的路径且不做归属检查，如果旧 Daemon 正在退出而新 Daemon 刚占上规范路径，旧进程顺手就把新进程的 Socket 删掉了，用户看到的现象是终端还能敲字却永远不执行。他们前后迭代 7 轮、修掉 23 个同类缺陷后，把交接协议定死为两条铁律：只有正在发布自己的 Daemon 能修改规范路径，且任何角色绝不删除非自己创建的路径名。

```text
# 规范路径交接主干（src/main/daemon/AGENTS.md / daemon-endpoint-ownership.ts）
tmp_path = ".p" + random_hex()      # 避开旧版会按时间清理的 .b<hex> 前缀
bind_socket(tmp_path)

if link(tmp_path, canonical_path) == OK:
    unlink(tmp_path)
    return OWNED                    # 无竞争者，原子发布完成

# EEXIST：已有占坑者，必须亲自证明其已死
probe = connect(canonical_path)
if probe != REFUSED and probe != MISSING:
    unlink(tmp_path)
    return DECLINE                  # timeout / EPERM 不能当成已死

assert stat(canonical_path) 未换手
assert connect(canonical_path) 仍为 REFUSED/MISSING
rename(tmp_path, canonical_path)    # 单次系统调用覆盖，实测 ~14,500 次探针零空窗
assert verify_self_owns(canonical_path)
```

这段协议最关键的一行是 `probe != REFUSED and probe != MISSING` 立即退让：把超时或 `EPERM` 误判为「旧进程已死」会直接覆盖健康宿主，而不用 `unlink` 再 `link` 改用单次 `rename` 则消除了切换瞬间路径消失的竞态；旧 Daemon 退出时只留死节点不删路径，交给下一任原子覆盖。

再看终端层本身。`native/orca-terminal-host` 用 Rust 封装了 `unix_pty.rs` 与 `windows_conpty.rs`，同级还配了一个同样用 Rust 写的跨平台文件系统监听侧车 `native/orca-sidecar`（macOS 走浅层 `kqueue` + 路径缓存，Linux 走 `inotify`，Windows 走独立 watcher）。把 PTY 宿主抽成 Rust 独立进程而不是全堆在 Node 的 `node-pty` 里，一方面让高频输出脱离 JS 垃圾回收抖动，另一方面把进程树与 `orcad` 生命周期彻底解耦。

{{< fig "diagrams/02-terminal-survival-wire.svg" "orca-terminal-host 用定长二进制帧将控制 JSON 与原始 PTY 字节流合路，并在 Daemon 断连期间以每 PTY 4 MiB 缓冲与 300 秒退出暂存保活会话" >}}

`native/orca-terminal-host/src/wire.rs` 与 `server.rs` 里有三处很实在的工程细节：

1. **二进制帧头随数据捎带前台进程组 `fg_pgid`。** 每帧格式为 `[u32 BE payload_len][u8 kind][payload]`，单帧上限 16 MiB。其中 `EVT_DATA`（`0x82`）在载荷前 8 字节紧跟 `pty_id`（`u32 BE`）和 `fg_pgid`（`i32 BE`），再放原始字节流；既省掉了 JSON 转义和 Base64 体积膨胀，又让上层无需高频轮询就能实时感知终端前台是否切换到了子进程。
2. **写入指令带代次围栏 `CMD_FENCED_WRITE`（`0x03`）。** 除普通写入 `CMD_WRITE`（`0x02`）外，协议专门提供带代次校验的写入帧，防止多客户端并发向同一终端发指令或旧控制者重连时串写到新会话里。
3. **断连缓冲保事件、弃旧数据，退出摘要保留 300 秒。** `OutboundHub` 在 `active` 控制者断开后自动切入缓冲态，`SessionReconnectBuffer` 按单个 PTY 维护上限 4 MiB（`MAX_RECONNECT_BUFFER_BYTES`）的队列，超限时只淘汰最老的 `Data` 帧并累加 `dropped_bytes`，绝不丢弃 `HostEvent` 控制事件；如果子进程恰好在 Daemon 重启窗口内退出，`exited_unacked` 会把退出码和信号保留 300 秒（`UNACKED_EXIT_ORPHAN_TTL`），等新 `controller_epoch` 带着 `claim_controller` 接管后一并回放。

## 三、30+ CLI Agent 接入：双通道状态观测与 Chat/终端互通

Orca 宣称「只要能在终端里跑的 CLI Agent 都能接入」，目前内置适配了 Claude Code、Codex、OpenCode、Grok、Cursor、Gemini、Antigravity、DeepSeek Harness 等 30 余款工具。面对协议完全不统一的外部 Agent，Orca 没有强推单一 SDK，而是搭了三层组合机制：双通道状态观测、统一结构化协议路由（ACP + JSONL-RPC）、以及基于宿主事实的会话领养（Adoption）。

先看状态观测。界面左侧列表需要实时显示每个工作区里的 Agent 是在运行、等审批、等回答还是已经完成。`src/main/agent-hooks/README.md` 明确记录了双通道设计及优先级规则：

| 维度 | 托管集成（Managed Hook Server） | 终端内协议（OSC 7501 Program Status） |
|---|---|---|
| 接入方式 | 往各 Agent 安装脚本 / 插件 / 扩展，向本机回环 Hook Server 发 HTTP POST | Agent 直接把转义序列写进 PTY 字节流，Orca 应答 `OSC 7501 ; ?` 探针后被动解析 |
| 携带字段 | 状态、用户 Prompt、工具名与入参、助手回复、`providerSessionId`、模型、子 Agent | 5 种状态、阻塞类型（`permission`/`question`/`auth`）、单行进度文本、子记录 |
| 零安装可用性 | 否，需要提前安装或远端下发 | 是，未装 Hook、关掉 Hook 或全新 SSH 主机开箱可用 |
| 同步拦截能力 | 仅 Claude Code（POSIX）支持 `PreToolUse` 同步等待（最长 8s，Orca 6s 内返回 `deny` 或 `updatedInput`，故障默认放行 `{}`） | 不支持拦截，仅观测 |
| 优先级裁决 | 默认胜出（`hook-precedence.ts`）；若某状态静默超 2 分钟且程序已离开该状态，则退让给 OSC 7501 | 作为兜底接管主状态，同时始终以 `programStatus` 附加切面随行展示 |

这套双通道有一个容易忽略的实测细节：没有 Hook 或 OSC 7501 时，旧版宿主依赖解析终端窗口标题里的 `⠂` / `✳` 状态符号来判断 Agent 活跃度；而一旦 Orca 应答了 Claude Code 的 `OSC 7501 ; ?` 探针，Claude Code 就会停止在窗口标题里绘制这些符号。因此对于远端 Orca 宿主，客户端只有在宿主声明支持 `terminal.program-status.v1` 能力时才应答探针，否则会误伤旧宿主的标题状态解析器。

再看「Chat UI 与原始 CLI 终端自由切换不丢上下文」的底层机制。它不是把终端屏幕用正则硬解析成气泡，而是分两条路协同：

1. **结构化会话走统一能力注册表与协议适配。** `src/main/native-chat/agent-session-wire/providers/structured-agent-registry.ts` 规定每个支持原生 Chat UI 的 Agent 必须在注册时校验声明的能力（`fork`、`compact`、`rewind`、`threadGoal`）与适配器方法一一对应，缺失即启动报错，且运行时只允许收窄能力不允许拓宽；底层传输按 Agent 类型走 `src/main/acp/`（Agent Client Protocol 适配层，含 `grok`、`opencode`、`hermes`、`kimi`、`kiro`、`qwen-code` 等方言）或 `src/main/jsonl-rpc/peer.ts`（带写队列上限和超长单行降级处理的增量 NDJSON 传输）。
2. **对话持久化进独立 SQLite Journal。** `src/main/native-chat/agent-session-journal/` 把消息行（`journal_rows`）、排队输入（`queued_messages`）和按代次索引的结果快照（`journal_outcomes`）写入独立数据库，所有读写在 `journal-sql-worker-entry` 里完成。
3. **从终端切进 Chat UI 靠宿主侧会话领养（Adoption）与单写者互斥。** 会话领养指原生 Chat UI 接管一条已在 CLI 里跑起来的外部会话。执行切换时，`src/main/native-chat/conversation-adoption/structured-agent-session-history-adoption.ts` 会拿到 Hook 上报的 `providerSessionId`，由宿主机按预设顺序在已知账号目录下定位原始 transcript，绝不信任渲染端、移动端或 CLI 传来的本地路径（防止调用方指定任意凭证目录或读取无关文件）；如果候选账号目录全未命中，则直接报 `agent_session_identity_required` 拒绝创建，避免静默开出一个同名空对话。同时源码注释专门指出，Codex 这类 CLI 不会对线程文件加锁，多写者并发追加会静默分叉，因此 Orca 在宿主侧强制执行 `findConflictingStructuredAdoption` 检查：只要同一 `providerSessionId` 已被另一活跃会话持有头部写权，领养请求直接按与 PTY 一致的错误词表拒绝为 `agent_session_conflict`。

## 四、多 Agent 编排与 Bots：SQLite 驱动的 DAG、邮箱与 Markdown 记忆

Orca 把「单任务多 Worker 并行拆解」和「Slack / Linear / GitHub 触发的常驻 Bot」落在了同一套底层原语上：隔离工作区（Worktree 或 Folder Workspace）+ `orca` CLI 控制面 + SQLite 持久化状态机 + 异步邮箱投递。之所以把编排状态全部落进本地 SQLite 而不是留在 Coordinator 内存对象里，是因为多 Agent 任务动辄跑几十分钟甚至跨夜，宿主机重启、Worker 崩溃、人工审批延迟几小时都是常态，只有把状态表、派发记录和投递回执写盘，重启后才能按精确水位恢复。

翻看 `src/main/runtime/orchestration/db/schema/` 可以直观感受到这套状态机的演进深度：数据库迁移脚本已经迭代到 `migrate-v55.ts`。核心表位于 `create-core-tables-sql.ts` 与 `create-graph-tables-sql.ts`，包括：

1. **`runs` 表**：记录编排目标 `objective`、`coordinator_handle`、结构化会话根 ID `coordinator_orca_session_id` 以及用于防陈旧消费的 `consumer_generation`。
2. **`tasks` 与图依赖表**：`create-graph-tables-sql.ts` 维护任务 DAG 节点、前后置边以及 `pending`、`ready`、`dispatched`、`blocked`、`failed` 等状态计数。
3. **`messages` 表**：承担 Coordinator、Worker 和人工之间的全部信令，类型严格限定为 9 种：`status`、`dispatch`、`worker_done`、`merge_ready`、`escalation`、`handoff`、`decision_gate`、`question`、`heartbeat`，并附带 `delivery_contract` 与单调自增 `sequence`。
4. **`deliveries` 表**：记录每一批投递到某个邮箱句柄的 `message_ids`、消费代次 `consumer_generation` 以及三态状态机 `outstanding` → `acknowledged` / `fenced`（消费代次变更时旧投递自动置为 `fenced` 失效），确保客户端重试或重新绑定后不会重复执行过期指令。

{{< fig "diagrams/03-orchestration-bots-sequence.svg" "Coordinator 以 2 秒周期轮询 SQLite DAG 状态，拉起隔离 Worktree Worker 执行，遇分叉通过 decision_gate 挂起任务并经人工裁决与 Mailbox 恢复闭环" >}}

`src/main/runtime/orchestration/coordinator/coordinator.ts` 里的主循环非常克制，默认每 `2000 ms` 执行一次 `tick()`，默认最大并发 Worker 数为 `4`（`MAX_CONCURRENT_DEFAULT`），同时通过 `NESTED_WORKER_MAX_DEPTH_DEFAULT` 限制 Worker 递归派生子 Worker 的深度：

```text
# Coordinator 编排收敛主干（src/main/runtime/orchestration/coordinator/coordinator.ts）
run = db.createCoordinatorRun(spec, coordinatorHandle, pollIntervalMs=2000)
decompose()                                # 拆解任务 DAG 写入 tasks 表

while not stopped:
    reconcile_worker_lifecycle()           # 核对在跑 Worker 存活与心跳
    triage_escalations_and_gates()         # 有未决 gate 时把任务重标为 blocked
    dispatch_ready_tasks(maxConcurrent=4)  # 为就绪任务分配可用 Worktree/终端
    if evaluateDagConvergence():           # 检查是否所有可执行分支已终结
        break
    sleep(pollIntervalMs)

counts = db.countTasksByStatus()
all_done = (counts.pending == 0 and counts.ready == 0
            and counts.dispatched == 0 and counts.blocked == 0)
final_status = "failed" if (stopped or counts.failed > 0 or not all_done) else "completed"
db.updateCoordinatorRun(run.id, final_status)
```

这段逻辑的收敛边界写在最后四行：无论主循环是收敛退出还是被手动 `stopped`，只要 `tasks` 表里还有任意 `pending`、`ready`、`dispatched` 或 `blocked` 状态的任务，整次 Run 都会被判为 `failed`，不会把半成品静默标成成功。此外 `src/main/runtime/orchestration/federation/` 还把这套邮箱与询问机制扩到了跨主机配对场景，使本机 Coordinator 可以把子任务派给远端配对服务器上的 Worker。

Orca Bots 则是把上述能力再包上一层常驻身份与外部触发器。看 `src/main/bots/bot-controller.ts` 的实现，它没有发明一套黑盒向量记忆库，而是做了三件极透明的事：

1. **每个 Bot 对应隐藏 `Bots` 项目组里的一个普通 Folder Workspace。** 创建、删除、清理终端和文件系统路径校验全部复用现有 Folder Workspace 控制器，并用串行队列 `tail` 保证并发创建绝不会写重同一个主目录。
2. **人格与记忆直接落盘为纯 Markdown 文件。** `roster()` 实时读取 Bot 主目录下的 `SOUL.md`，用户改完立即生效；`BotMemoryRecord` 跟踪每轮对话前后 `MEMORY.md` 的快照，支持回合结束比对恢复，用户在界面点「Forget」时直接改写这份 Markdown 文件。
3. **外部事件和人工接管共用同一条会话。** 当 Slack、Linear、GitHub PR 或定时 Automation 触发 Bot 干活后，Bot 如果遇到不确定决策，就把任务推入 `Needs you` 队列；用户打开对应标签页直接接着同一个工作区和会话介入，修完再交回给 Bot 继续跑。

在多执行环境抽象上，Orca 把 Git Worktree、普通文件夹工作区（`AGENTS.md` 明确提醒不要假设所有工作区都是 Git Worktree）、SSH 远端机、Windows WSL Guest（`src/wsl-guest/` 独立打包，负责把 WSL 内部的 Agent Hook 与浏览器网络请求中继回宿主机）以及按工作区创建的临时云 VM（`src/main/ephemeral-vm/`，支持休眠、恢复配对与失败回滚清理）统一收口在 `src/shared/execution-host/` 下，上层编排与 UI 对不同执行目标保持一致的操作模型。

## 五、跨端与云中继：Cloudflare Durable Objects 拆面与 E2EE v2 握手

要让手机 App、Web 浏览器和外部 Webhook 穿透家庭宽带或公司内网连上本地电脑，同时又保证云端运营商看不到代码、终端输出和对话内容，Orca 在 `cloud/` 下搭建了一套以 Cloudflare Workers + Durable Objects（DO）为核心的中继与唤醒体系。

先看中继层的架构拆解。`cloud/apps/relay-edge/src/` 没有把一个宿主机的控制连接和手机数据连接塞进同一个 Durable Object，而是硬拆成了控制面和数据面两类对象：

1. **`HostRelay` DO（控制面，每宿主机 1 个实例）**：持有桌面宿主机常驻的 WebSocket 控制通道，启用 Cloudflare WebSocket Hibernation API 降低空载计费，同时负责维护会话 `generation`、`resume secret`、孤儿宽限期，以及验证手机配对凭证（`verifyCredential`）和执行边缘路由调度器（Director）下发的 `adminAssign` / `adminExport` / `adminDrain` 节点迁移指令。所有管理操作都在执行前先落盘令牌 `jti` 防重放，即使并发重复请求也会返回 409。
2. **`SpliceRelay` DO（数据面，按 `<relayHostId>.<slot>` 建复用池）**：专门承载手机端 WebSocket 与宿主机临时拨号的数据 WebSocket 之间的帧拼接转发。源码注释直白说明了为什么要拆对象池：一来复用槽位避免每次手机重连都付出新建 DO 的冷启动成本；二来把故障半径锁死在单槽位内，即使某台弱网或恶意洪泛的手机耗尽或触发当前 `SpliceRelay` 重置，也绝不会影响 `HostRelay` 上的宿主机控制连接或其他在线设备。
3. **`connector-wake`（`cloud/apps/connector-wake/`）与 `push`（`cloud/apps/push/`）**：这是另一套独立于手机数据中继的唤醒网络。宿主机额外连一条休眠 WebSocket 到 `ConnectorHost` DO（`/v1/connector/wake`）；当 Slack/GitHub/Linear Webhook 到达云端连接器时，管理端调 `POST /__admin/wake` 把待唤醒的宿主机列表批量推给对应 DO（因为同一次共享或组织事件可能关联多台宿主机，单次并发扇出上限设为 `WAKE_FANOUT = 50`），避免桌面端高频空轮询；而当 Agent 需要人工审批时，宿主机经 `push` 服务发 APNs / FCM 推送叫醒手机。

{{< fig "diagrams/04-relay-e2ee-sequence.svg" "Mobile 与宿主机经无状态 Edge、HostRelay 控制面和 SpliceRelay 槽位池完成建连，并通过 Early Header 捎带与本地 HKDF-SHA256 派生实现云端零明文通信" >}}

再看端到端加密（E2EE v2）的密码学落地，源码位于 `src/shared/remote-runtime/e2ee/mobile-e2ee-v2-contract.ts` 与 `paired-e2ee-v2-key-schedule.ts`：

1. **握手首帧捎带减少建连 RTT。** 手机发起 WebSocket Upgrade 时，允许在请求头里直接带上 `RELAY_PHONE_AUTH_HEADER` 和 `RELAY_PHONE_E2EE_HELLO_HEADER`（内含 32 字节临时公钥 `clientPublicKeyB64`、32 字节随机数 `clientNonceB64`、支持套件 `xsalsa20-poly1305` / `aes-256-gcm` 以及绑定 `transport` 和 `relayHostId` 的 `context`）。`SpliceRelay` 收到后立即回 `101` 升级成功，异步调 `HostRelay` 验权（30 秒预算）并经控制面通知宿主机拨号数据通道，宿主机拨号时同样把 `e2ee_ready`（含宿主机 32 字节临时公钥 `desktopPublicKeyB64`、32 字节 `desktopNonceB64` 与选定加密套件）捎带在请求头里回传。
2. **完整 Transcript 绑定 + HKDF-SHA256 派生双向独立密钥。** 双方用 `encodeMobileE2EEV2Transcript` 将域分隔符 `orca-mobile-e2ee/v2/transcript`、双方临时公钥、双边随机数、协商能力与 `context.relayHostId` 按规范二进制编码后取 SHA-256，再用 `SHA-256("orca-mobile-e2ee/v2/salt\0" || clientNonce || desktopNonce)` 作盐，以双方密钥协商共享密钥为输入经 HKDF-SHA256 展开 96 字节：前 32 字节为 `mobileToDesktopKey`，中间 32 字节为 `desktopToMobileKey`，后 32 字节为 `sessionId`。这套派生故意采用纯 JS 的 `@noble/hashes` 实现，确保局域网非 HTTPS 浏览器（没有 `crypto.subtle`）以及移动端 React Native Hermes 引擎能算出完全一致的密钥。
3. **固定身份公钥锁存防协议降级。** `src/shared/remote-runtime/e2ee/node/remote-runtime-e2ee-v2-host-latch.ts` 会把首次完成 E2EE v2 认证的宿主机长期配对公钥（`hostPublicKeyB64`，区别于每次会话的临时公钥）写入 `remote-runtime-e2ee-v2-hosts.json`（上限 512 台，桌面端与 CLI 共读），此后除非宿主机在已锚定公钥的信道里显式自证旧版本，客户端绝不允许被中间人降级回旧握手协议。

## 六、插件双模沙箱与四万文件仓库的棘轮治理

把外部生态引进一个掌握本机 Shell 和代码库的 IDE，最难的两件事分别是「限制第三方插件的能力边界」和「限制仓库自身在高频协作下的架构腐化」。Orca 在这两点上都走了偏硬核的工程路线。

### 插件双模沙箱：会话级断网 + 无构建步骤 TSX

传统 Electron 插件面板常用 `srcdoc` iframe 配 CSP，但 `docs/reference/plugin-isolated-frames.md` 指出了一个实测绕过漏洞：仅靠 CSP 挡不住 `<link rel="dns-prefetch">` 系统 DNS 预取，也挡不住嵌套 frame 里的 `RTCPeerConnection` 外联。Orca 桌面端因此把每个插件面板放进独立的 Electron `<webview>` 来宾进程，做到了五重物理封堵：

1. **按插件隔离 Partition 与自定义协议。** 每个插件独享 `persist:orca-plugin-<sha256前16位>` 分区与 `orca-plugin-frame://<key>/` 协议，单进程单存储，卸载即清空分区缓存与存储。
2. **会话级三层断网而非仅靠 CSP。** `webRequest.onBeforeRequest` 拦截除自身协议、`data:`、`blob:`、`devtools:` 外的一切请求；`setProxy` 绑定一个带 `<-loopback>` 规则的黑洞代理丢弃所有 preconnect 和 TURN-over-TCP；`will-attach-webview` 注入 `--blink-settings=dnsPrefetchingEnabled=false`（源码明确备注团队实测 `X-DNS-Prefetch-Control: off` 与应用级开关均无效，只有这条 Blink 参数能彻底关闭 DNS 预取）。
3. **用户手势防伪造与外链显式授权。** 预加载脚本在隔离世界读取 `userActivation` 后随消息传给宿主，页面脚本无法伪造点击激活；`orca.shell.openExternal` 首次打开外部域名必须弹窗让用户确认；`orca.files.saveAs` 拒绝一切可执行文件、脚本和 `.iso`/`.img`/`.vhd` 磁盘镜像，并按平台打上 Windows `Zone.Identifier`（`ZoneId=3`）或 macOS `com.apple.quarantine` 下载隔离标记。
4. **声明式组件模式（`ui: "components"`）免除 HTML/CSS 与构建步骤。** `docs/reference/plugin-declarative-ui.md` 定义了基于原子状态 `atom` / `derived` 与受控 JSX 组件目录（不允许原生 `<div>`）的写法。主进程用惰性启动的 Sucrase Worker 线程实时把 `.tsx`/`.ts` 转为 JS（单次转译超 2 秒直接杀掉 Worker 隔离超时），按源文件 SHA-256 缓存，开发时改代码热重载且保留具名 `memory` atom 里的草稿状态。

### 内嵌浏览器与原生 GUI 控制

内嵌浏览器（`src/main/browser/`）与原生 GUI 控制（`native/computer-use-macos/`）站在插件沙箱的另一端，解决 Agent 操控可视化界面的问题：内置浏览器把人类点选元素的 Design Mode（`element-grab`）与 Agent 驱动的 `agent-browser` 统一落到底层 CDP 通道上，复用同一套会话分区、Cookie 策略与网络隧道；当目标不是网页而是本地原生桌面软件时，再回退到 Swift/Windows/Linux 原生 `computer-use` 模块通过系统无障碍树（Accessibility API）操作后台窗口。

### 37 条棘轮门禁：如何守住近四万文件仓库的架构不变式

在 `package.json` 里可以看到 37 条 `check:*-ratchet` 脚本，由 `config/scripts/static-analysis/ratchet-runner/run-ratchets.mjs` 按机器并行度统一调度（优先拉起重型扫描避免长尾）。所谓「棘轮（Ratchet）」就是允许历史债务被记录在基线里，但不允许新增任何一处违规，且债务一旦减少基线随之收紧。

把这 37 条棘轮按保护的架构不变式归类，能看出 Orca 团队踩过哪些最痛的坑：

| 门禁类别 | 代表性脚本 | 守住的架构不变式 |
|---|---|---|
| 进程边界隔离 | `check:runtime-electron-ratchet`、`check:daemon-protocol-crossing`、`check:legacy-relay-fence-ratchet` | 保证 `orcad` / CLI / 结构化聊天通道零 `electron` 依赖，防止协议跨层穿透 |
| 主线程防卡顿 | `check-main-blocking-api-ratchet`、`check-main-sync-fs-ratchet`、`check-daemon-blocking-call-ratchet`、`check:zod-prefer-lazy-ratchet` | 禁止主进程和 Daemon 新增同步文件 IO、同步子进程调用或冷启动期急切构造大型 Zod Schema |
| 渲染层防雪崩重绘 | `check:whole-hot-map-selector-ratchet`、`check:whole-workspace-map-walk-ratchet`、`check:agent-status-map-ratchet`、`check:host-list-render-ratchet` | 禁止组件直接订阅高频变动的大 Map 整表（如全量工作区或 Agent 状态表），避免一个终端心跳触发整屏重渲染 |
| 生命周期与状态权威 | `check:unproven-pty-retirement-ratchet`、`check:layout-writer-ratchets`、`check:terminal-parking-ownership-ratchet` | 防止未确认退出就回收 PTY、防止非权威路径私改布局状态 |
| 静态质量与防脆测 | `lint:ast-grep-gates`、`check:flaky-test-pattern-ratchet`、`test:perf:contracts` | 用 `ast-grep` 与性能契约测试拦住隐式依赖时序的脆弱测试和性能回退 |

配套 `AGENTS.md` 里还写了一条反直觉的仓库规则「Tests are the exception」：不鼓励给 UI 按钮文案或 IPC 胶水代码写一堆 mock 单测，只要求为回归代价极高的边界（解析器/编解码、安全边界、持久化迁移、并发状态机、跨平台路径）提交调用真实代码的硬断言测试，其余改动用真实 CLI、CDP 截图或组件 Fixture 证明跑通。

## 七、架构取舍与排查起点

这套架构换来了跨端统一、强隔离和低主线程卡顿，但也付出了三项清晰可量化的工程代价：

1. **进程与协议跳转链路明显变长。** 一次手机端向终端发按键的动作，要穿过 Mobile E2EE → Cloudflare `SpliceRelay` → 宿主机 `orcad` RPC → `orca-terminal-host` 二进制帧 → 操作系统 PTY；任何一跳出现版本错配或超时，排查难度远高于单体应用，因此仓库里存在大量代次（`generation` / `epoch`）与防重放、防降级状态机代码。
2. **多运行时构建与分发复杂度陡增。** 仓库同时维护 Electron、纯 Node 24（`orcad`）、Node 18 兼容层（CLI 与 WSL Guest）、Rust 原生二进制（`orca-terminal-host` / `orca-sidecar`）、Swift/Windows 原生组件、Cloudflare Workers 和 Expo Mobile，需要上百个 `config/scripts/` 构建与校验脚本兜底。
3. **跨主机 Hook 拦截能力仍不对称。** 如 `src/main/agent-hooks/README.md` 坦承，目前只有本机 POSIX 下的 Claude Code 支持 `PreToolUse` 同步阻塞决策；SSH 和 WSL 里的 Agent 是由对端中继本地应答后只转发状态，因此无法同步拦截工具调用。

如果你基于 Orca 做二次开发，或在实际运行中遇到故障，按现象直接对照以下第一排查落点：

| 故障现象 | 优先检查路径与原因 | 验证 / 定位动作 |
|---|---|---|
| 终端能输入但命令无响应，或重启后会话丢失 | 检查 `src/main/daemon/AGENTS.md` 对应的规范 Socket 归属与 `orca-terminal-host` 进程存活 | 核对 Socket 目录下是否存在 `.p<hex>` 残留、旧 Daemon 是否异常 `unlink` 规范路径，以及 `exited_unacked` 是否超过 300s 窗口 |
| 左侧 Agent 状态不更新或卡在旧状态 | 检查 `src/main/agent-hooks/` 回环 Hook Server 是否收到 POST，以及 `OSC 7501` 探针是否被应答 | 查看 Hook 静默是否超过 2 分钟触发回退；对远端宿主确认是否声明了 `terminal.program-status.v1` |
| 从终端切换进 Chat UI 报错拒绝 | 命中 `agent_session_conflict` 或 `agent_session_identity_required` | 检查是否另有活跃会话持有同一 `providerSessionId`（防 Codex 并发写分叉），或宿主机候选账号目录下缺少对应 transcript |
| 手机端经云中继连不上或反复断开 | 区分 `HostRelay` 控制面离线、单槽位 `SpliceRelay` 限流重置，还是 E2EE v2 公钥锁存冲突 | 核对 `remote-runtime-e2ee-v2-hosts.json` 锁存记录、检查宿主机控制 WS 与 `connector-wake` 状态 |
| 多 Agent 编排任务停滞不收敛 | `Coordinator` 存在 `blocked` 状态的未决 `decision_gate` 或 `deliveries` 处于 `outstanding` | 查 Orchestration SQLite 的 `messages` / `deliveries` 表，确认是否有待人工审批的 Gate 未确认 |

如果要把 Orca 的经验迁移到你自己的 Agent IDE 或 Harness 项目里，最值得先抄的两块是「用 `esbuild` 依赖图棘轮把无头运行时与桌面 UI 彻底切开」和「用独立进程 + 4 MiB 断连缓冲托管 PTY 生命周期」，这两条在项目早期投入半天就能立住边界，后面再补多端中继和插件沙箱时不需要推倒重写。
