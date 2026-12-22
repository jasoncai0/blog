---
title: "Tempo 整体架构拆解：单进程本地个人助手的系统分层、数据流与可观测闭环"
date: 2026-12-22T13:10:00+08:00
summary: "拆解时伴（Tempo）约 1.45 万行 TypeScript/JS 的本地单进程架构：双端口工作台、文字与语音双入口、对话引擎与任务引擎双轨协同、SQLite + sqlite-vec 统一存储、可插拔多模态供应商与 47 用例隔离评测闭环。"
tags:
  - architecture
  - agent
  - harness
  - evaluation
---

时伴（Tempo）是一个运行在本机回环地址上的个人日程与邮件助手，全仓前端加服务端约 1.45 万行 TypeScript 与原生 JavaScript，不依赖 Docker、Redis 或任何外部数据库服务。整套系统把复杂度压在一个 Node.js 单进程核、一份 WAL 模式的 SQLite 文件和一个独立评测端口里，用最少的基础设施跑通多轮 Agent、本地向量检索、实时语音交互和 47 个端到端回归用例。

前一篇 [Tempo 日程 Agent 的推理循环、上下文压缩与分代记忆架构](/posts/tempo-agent-reasoning-context-memory.html) 已经展开过模型内部的 ReAct 边界、KV-Cache 前缀编排与记忆四维机制；这篇站在系统全景视角，说明 Tempo 各个子系统如何分层装配、一条请求如何端到端流转，以及为什么放弃微服务和外置数据库。

## 为什么采用单进程核与双端口隔离

把应用主核收拢进单个 Node.js 进程（`server/main.ts`），同时把交互工作台与评测后台拆在两个本地端口（`127.0.0.1:4317` 与 `127.0.0.1:4318`），核心取舍是把本机部署成本降到一条 `node --env-file=.env server/main.ts` 命令，同时确保评测流量物理隔离、不污染用户主库。

{{< fig "diagrams/01-system-topology.svg" "Tempo 整体系统拓扑：浏览器与语音入口通过回环端口接入 Node.js 单进程核，双引擎复用共享工具层与单文件 SQLite，评测后台独立监听 4318 端口" >}}

这套拓扑由五个清晰的边界构成：

1. **交互与入口层（`public/` + `fn-hotkey.ts`）。** 浏览器工作台全部用原生 JS 实现（无打包构建步骤），承载多会话对话、月视图日历、广义任务列表和三栏执行记录面板。语音采集通过 `AudioWorklet` 输出 PCM 流，macOS 下还支持 `fn-hotkey.ts` 监听 Fn 键按住说话、松开发送。
2. **HTTP / SSE 网关（`http.ts`、`tempo-api.ts`、`voice.ts`）。** 仅绑定 `127.0.0.1` 并做同源校验。所有状态变更通过 `http.publish()` 经由 `/api/events` SSE 通道广播增量快照，前端不需要轮询数据库。
3. **双轨业务引擎（对话态 + 工作台态）。** 主对话引擎（`engine.ts`）管多轮聊天、澄清卡、邮件审批状态机与记忆；广义任务引擎（`tempo-service.ts`）管日历面板 CRUD、乐观锁更新、定时提醒与知识库检索。两者共同复用 `server/tempo-tools.ts` 里的只读过滤与空档计算逻辑。
4. **可插拔 Provider 注册表（`server/tempo-providers.ts`）。** 统一封装 LLM（DeepSeek / OpenAI / 火山方舟）、Embedding（默认本地 Ollama 或兼容接口）、STT、TTS 四类外部能力，并在启动时统一包一层 `traced*Provider` 拦截器；所有 API Key 只读服务端 `.env`，绝不进入浏览器。
5. **独立评测端口（`eval-main.ts`，`:4318`）。** 评测服务单独起端口并自带 `/eval` 界面，每跑一个 Case 就用 `mkdtemp` 建一份临时 SQLite，彻底隔断评测数据与日常使用数据。

启动时的依赖装配遵循「先抢端口、再开单库、包追踪器、挂调度器」的顺序，避免重复启动时误覆盖已有实例的审批状态：

```text
function startDemo():
  await listen(server, 4317, '127.0.0.1')   # 同步等待占住端口，阻止双实例并发抢库
  db = openSQLite('data/viki.sqlite', WAL)
  tracer = createTracer(openTraceStore(db))
  providers = wrapTraced(createProviderRegistry(env), tracer)

  tempo = openTempoStore(db, vectorDim)
  engine = createEngine(db, providers.llm, tracer, tempo.calendar)
  tempoService = createTempoService(tempo, providers, tracer)
  scheduler = tempoService.scheduler(interval=15s, calendar=engine)
  workspaceDrafts = createWorkspaceDrafts('~/Documents/时伴工作区', db, tempo)

  http = createDemoHttp(engine, tempoService, voice, runtime)
  engine.onEmit(() => { http.publish(); workspaceDrafts.schedule() })
  scheduler.start()
  startEvaluationServer(4318)               # 独立端口；若已运行则复用，不共享业务库
```

这段启动主干有两个关键不变式：第一行 `await listen` 确认绑定 `4317` 后再打开 SQLite（保留了早期项目代号 `viki.sqlite`），防止重复启动把正在运行的审批状态冲掉；`engine.onEmit` 把 SSE 推送与工作区 Markdown 单向防抖导出挂在同一回调上，保证界面草稿与磁盘文件一致。

## 为什么把主对话与广义任务拆成双引擎

Tempo 内部存在两套表面相似的引擎：`engine.ts`（主对话）和 `tempo-service.ts`（工作台与 `/api/tempo/assistant`）。没有把它们硬合并成一个大引擎，是因为两者的**写权限模型完全不同**。

| 维度 | 主对话引擎（`server/engine.ts`） | 广义任务引擎（`server/tempo-service.ts`） |
|---|---|---|
| 典型入口 | 全局对话与语音（`POST /api/message`） | 日历月视图、任务面板与面板内任务助手（`/api/tempo/assistant`） |
| 工具权限 | LLM 工具层仅只读感知 + 按域提案（`propose_*`），落库全收口在引擎确定性代码 | 完整任务/日程 CRUD（11 个工具，不含外发邮件权限） |
| 并发与冲突控制 | `calendarGuard` 区间去重/冲突卡 + 邮件版本审批 | `expectedRevision` 乐观锁 + `409` 冲突空档建议 |
| 状态归属 | 消息、澄清卡、邮件任务按会话隔离 | 日历、广义任务、文档向量跨会话全局共享 |
| 共享底层 | `server/tempo-tools.ts`（`runSharedFindFreeSlots`、`filterSharedCalendarEvents`、`filterSharedTasks`） | 复用同一份 `server/tempo-tools.ts` 与 `server/tempo-store.ts` |

这样拆分解决了两个实际问题：

1. **口语对话不承担直接删改与外发风险。** 全局对话入口同时覆盖日程、记忆与外部发邮件，且自然语言常带指代省略和模糊时间，因此 LLM 工具层只允许提交结构化提案，由 `engine.ts` 的确定性代码决定是写入、挂起澄清卡还是进入发送审批；而工作台与 `/api/tempo/assistant` 限定在任务/日程域内，无邮件外发权限，配合 `expectedRevision` 乐观锁即可直接做 CRUD。
2. **共享只读逻辑消除口径漂移。** 早期两层各自写过一套空档计算与日程过滤代码，出现过聊天查出的空档与面板不一致的问题。将 `find_free_slots`（兼容 `{date, period}` 与 `{from, to}` 双模式）、`list_calendar` 和 `list_tasks` 的底层过滤统一抽进 `server/tempo-tools.ts` 后，两层共用同一套时间算术，行为不再分叉。

## 一条请求如何端到端流转

无论用户是按住 Fn 键说话还是在输入框敲字，请求最终都汇入同一条「持久化 → 只读推理 → 确定性门禁 → 落库推送」流水线。

{{< fig "diagrams/02-request-sequence.svg" "一次请求的端到端时序：语音流先经火山 SAUC 2.0 转写，进入 ReAct 只读查询后分流为路线 A 直出或提案门禁落库，最后经 SSE 推送界面并按需合成语音" >}}

关键节点按执行顺序展开：

1. **可选语音转写（`voice.ts` → `tempo-providers.ts`）。** 浏览器通过 `voice-worklet.js` 采集音频，服务端将 24kHz PCM 重采样为 16kHz，经零依赖 WebSocket 客户端直连火山语音 SAUC 2.0（`volc.seedasr.sauc.duration`）实时转写为文本。未配置语音密钥时入口自动关闭，文字链路完全不受影响。
2. **落盘建 Trace 并进入只读 ReAct。** `POST /api/message` 先将用户发言写入 SQLite `messages` 表并在 `trace.ts` 开启本轮根 Span，再调用 `intent-agent.ts` 的 6 轮只读 ReAct 循环。循环内模型可调用 7 个只读感知工具，或调用 `load_skill` 按需把 `calendar / mail / memory` 领域 SOP 加载进 tool message，不膨胀静态 System Prompt。
3. **路线 A 直出与写提案分流。** 查日程、问忙闲、闲聊等纯只读请求直接输出自然语言 `content` 结束循环，交给 `reviewReply`（由决策模型对照真实日程、任务和记忆快照做一次语义核验）防幻觉复核；只有涉及写状态或状态机流转时，模型才调用 `propose_calendar`、`propose_mail` 或 `propose_memory`。
4. **确定性门禁与事务写库。** 提案回到 `engine.ts` 后，由确定性代码执行过期时间拦截、同槽冲突检测（命中重叠则挂起 `question` 确认卡而非静默覆盖）或邮件发送前审批。落库后同步触发 `tempo-indexer.ts` 增量更新向量索引，并防抖刷新 `~/Documents/时伴工作区` 下的 Markdown 草稿。
5. **SSE 推送与可选语音播报。** `emit()` 触发 `/api/events` 推送最新状态快照，前端实时刷新对话流、月历格子和三栏 Trace 树；若开启语音播报，浏览器再调 `/api/voice/speech` 经火山 Seed-TTS 2.0 合成音频播放。

## 单文件 SQLite 与 47 用例隔离评测闭环

个人本机助手最怕两件事：一是装机要拉起 Postgres + Qdrant + Jaeger 三套容器，二是改完一行提示词后不知道有没有把旧场景改坏。Tempo 用单文件 SQLite 承接全部持久化，用独立端口的隔离夹具承接全量回归。

{{< fig "diagrams/03-storage-eval-loop.svg" "单文件 SQLite 逻辑分区与隔离评测闭环：主库五区统一托管事务、向量与 Trace，评测服务为每个 Case 创建临时库验证真实落库与调用链" >}}

存储与质量闭环围绕四项工程约定运作：

1. **单库五区 + WAL 并发。** `data/viki.sqlite` 开启 `PRAGMA journal_mode=WAL`、`foreign_keys=ON` 和 `busy_timeout=3000`，在同一文件里划分会话状态机、日程提醒、`sqlite-vec` 向量表、分代记忆版本链、Trace Span 五个逻辑区。定时提醒调度器每 15 秒扫描一次，既支持站内通知也支持 macOS 原生弹窗。
2. **全链路失败降级不中断主流程。** 四个外部 Provider 任一缺密钥或超时都有确定的降级路径：LLM 失败记录 `model.unavailable` 并回退规则路由，不触发未授权写操作；Embedding 不可用时 `vector-store.ts` 自动回退 SQLite 关键词检索；STT/TTS 未配置时仅隐藏语音按钮。
3. **三栏可观测替代盲调 Prompt。** `server/trace.ts` 把每一轮用户发言、ReAct 循环迭代、工具入参/出参、LLM 与语音耗时全部写入 `trace_spans` 表。排查 Badcase 时直接打开工作台右侧三栏 Trace，就能看到模型到底调了哪个工具、拿到了什么快照、在哪个门禁被拦下。
4. **47 用例双模式门禁。** `server/eval-cases.ts` 覆盖 chat、task、tools、memory 四类共 47 个端到端用例。`baseline` 模式使用确定性模型替身在数秒内校验状态机回归；`live` 模式注入真实 `deepseek-chat`，每个 Case 独立 `mkdtemp` 建临时库并支持时钟快进（如跨天冲突、35 天情景记忆过期）。当前基线（build `e569c21e80c3`）实测单元测试 `296 pass / 0 fail / 4 skip`，47 用例 `live` 评测 `47/47 passed`、`0 criticalFailure`、`score 100`，总耗时 `1m36s`。

## 排查故障先查哪里与当前架构边界

在线上或本地使用遇到异常时，按三个顺序定位最快：

1. **模型答非所问或漏查日程。** 先打开工作台三栏 Trace，看该轮 ReAct 是否调用了 `list_calendar` / `list_memories`，以及工具返回快照是否为空；若工具返回正常但回复被改写，检查 `reviewReply` 是否误判。
2. **启动报错或端口占用。** 检查 `127.0.0.1:4317` 与 `127.0.0.1:4318` 是否已有旧进程；由于 `main.ts` 先占端口再开库，端口冲突不会损坏 SQLite 文件。
3. **语音或向量检索不生效。** 请求 `GET /api/health` 与 `/api/tempo/runtime` 查看 `providers` 可用状态；未配 `VOLC_*` 或本地 Ollama 未启动时，系统会自动降级而非崩溃。

这套架构目前保留了三处明确边界，也是下一阶段的演进方向：

1. **主对话暂未开放自然语言改期与取消。** 目前改删日程只在日历面板提供显式入口；常规发散场景实测显示，用户在聊天里说「把明天的会改到后天」或「取消明天的会」时容易触发误新增或误提示，下一步需在 `propose_calendar` 补齐 `update / delete` 及目标消歧卡。
2. **单轮意图仍为单终态提案。** 当用户一句话同时要求「发邮件 + 日历占坑」时，并行发出的第二个提案会被吞掉，后续需支持多意图顺序队列或明确回退提示。
3. **主对话与广义提醒尚未打通。** 聊天里说「5 点提醒我交报销单」目前会折衷写成 15 分钟日历事件而非调用 `create_reminder`，需要把提醒工具接入主对话提案层。
