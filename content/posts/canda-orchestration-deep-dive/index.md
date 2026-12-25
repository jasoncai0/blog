---
title: "Canda 编排层实现细节与六个工程大坑：事件重放、DAG 编译、栅栏代数与游标扇出"
date: "2026-12-25T17:20:00+08:00"
summary: "承接 LibTV 三平面架构，深入拆解 Canda 编排层内部的五段确定性管线，逐一剖析多模态视频 Agent 编排最容易踩的六个生产大坑（挂起期插话幽灵回写、非确定性重放重调 LLM、跨端 SSE 丢帧、DAG 跑半路炸裂、滑动窗口击穿 Prefix Cache、事务内远程 IO 拖垮连接池），给出具体规避实现与背后设计取舍。"
description: "Canda 编排层工程实现深挖：五段内部执行管线、turn_epoch 栅栏代数与逻辑废止、Memoized Event Replay 记忆化重放、T1 前置 DAG 静态编译器、固定步长分段归档保 Prefix KV Cache、事务内零远程调用与 Outbox 边界、Redis Stream 游标推流扇出。"
tags: ["harness", "architecture", "event-sourcing", "concurrency"]
slug: "canda-orchestration-deep-dive"
---

<style>
.lab-embed { margin: 22px 0 26px; }
.lab-embed iframe {
  width: 100%;
  height: 360px;
  border: 1px solid var(--rule);
  border-radius: 6px;
  background: var(--paper);
  display: block;
}
.lab-embed .lab-link {
  margin-top: 6px;
  text-align: right;
  font-family: var(--mono);
  font-size: 12px;
}
.lab-embed .lab-link a {
  color: var(--accent);
  text-decoration: none;
  border-bottom: 1px solid rgba(191, 69, 32, 0.35);
}
@media (max-width: 720px) {
  .lab-embed iframe { height: 600px; }
}
</style>

多模态视频 Agent 编排层（Canda）的工程成败，取决于能不能把大模型的非确定性采样、分钟级外部视频生成等待以及跨端实时协同，全部隔离在纯确定性状态机边界之外。编排内核本身只要混进一点点隐式随机性或长连接持有，在线上高并发压测时就会演变成画布幽灵回写、重复扣推理与生视频费用，或者数据库连接池雪崩。

前文[三端共用的多模态视频 Agent 平台架构](/posts/libtv-video-agent-platform-architecture.html)已经给出了平台层与 AI Infra 层的三平面拓扑，以及 T1/T2 挂起唤醒的持久化表结构。这里继续往下钻一层，专门拆解 Canda 编排层的内部五段管线和六个最容易踩中的工程大坑；同样先声明边界：顶层 Canda 定位源自火山引擎 FORCE 大会公开的 LibTV 架构图，下文内部五段管线切分、栅栏代数协议、静态编译规则与游标扇出方案，是基于多模态生产约束还原的工程实现。

## 1. Canda 内部五段管线：把随机性锁在事件边界外

要把一个动辄跨越 10 到 30 分钟、横跨 Web、App 与桌面三端的视频创作会话跑稳，Canda 内部不能写成一个巨大的 `while True` 推理循环，而要拆成职责单一的五段顺序管线。所有非确定性输入（LLM 输出、AB 分桶抽样、外部回调到达时刻、2 小时预签名 URL）全部在进入状态机前先落事件或剥离到事务外。

{{< fig "diagrams/01-canda-five-stage-pipeline.svg" "Canda 内部五段执行管线与六大高频雷区落点：上方非确定性隔离墙锁住随机源，下方三类持久存储承接状态、屏障与游标流。" >}}

五段管线按执行顺序各司其职：

1. **指令接入与收敛层（Intake & Coalescing）。** 承接 Web、App、桌面三端发来的创作指令、画布操作与取消信号，校验客户端请求幂等键，维护单调递增的回合栅栏代数 `turn_epoch`，并完成会话单写者租约抢占。
2. **确定性重放与水合层（Deterministic Replay）。** 从 `agent_event` 与最近一次分段归档基线重建会话内存态，把历史消息与 `PlanDecided` 决策精确水合回来，确保任意 Worker 宕机重启后不重跑已完成步骤。
3. **混合规划静态编译层（Micro-DAG Compiler）。** 把 `PlanAndThink` 吐出的工具调用编译为带 `$step_x.output_uri` 依赖占位符的微型有向无环图（DAG），在写库前本地跑完拓扑判环、类型匹配、权限树 URI 校验与配额预检。
4. **事务与 Outbox 边界层（Transaction & Interceptor）。** 在本地短事务 T1 内原子写入 `StepScheduled` 事件、汇聚屏障与 `outbox_dispatch`（仅存 `asset://` 句柄，严禁任何远程调用），提交瞬间销毁执行协程；真正的 L2 预签名解引与 TGW 提交由独立 Outbox Relay 在事务外完成。
5. **游标事件扇出层（Cursor Stream Fan-out）。** 计算引擎不持有任何前端 HTTP 长连接，所有增量事件带单调 `cursor_id` 写入 24 小时 Redis Stream 热日志并异步归档冷表，供三端按游标断线补拉或跨设备接管。

下方交互排雷面板把六个生产大坑直接挂到了这五段管线上，点击顶部雷区标签可逐个对照「踩坑现象 / 规避实现 / 设计原因」：

<div class="lab-embed">
<iframe src="/lab/canda-orchestration/pitfall-explorer.html" title="Canda 编排层五段管线与六大雷区交互面板" loading="lazy"></iframe>
<div class="lab-link"><a href="/lab/canda-orchestration/pitfall-explorer.html" target="_blank" rel="noopener">在新窗口打开 Canda 排雷面板 ↗</a></div>
</div>

## 2. 并发与状态机雷区：挂起期插话、非确定性重放与事务雪崩

状态机与并发控制层的三个坑，共同特征是开发期单人低并发根本测不出来，一上生产多端并发和节点滚动重启就会立刻爆发数据错乱或全站雪崩。

### 坑 1：挂起等待期间用户插话或取消，旧回调造成幽灵回写

视频生成任务往往挂起 90 到 180 秒。如果用户提交了一段「晴天街景」生视频后，在第 40 秒打开手机 App 插话「算了，把第 2 镜改成雨夜」，或者直接点取消重来，系统会立刻进入新回合。此时若直接覆盖会话状态，1 分钟后旧厂商的晴天视频 Webhook 回调抵达，T2 事务把旧产物推进画布，就会直接冲掉用户刚改好的雨夜分镜。

{{< fig "diagrams/02-epoch-fencing-sequence.svg" "挂起期用户插话与 turn_epoch 逻辑废止时序：active_epoch 递增后旧回调在 T2 栅栏处被拦截，仅归入 7 天废片桶而不污染主轨。" >}}

规避方式是给每次用户回合引入单调递增的栅栏代数 `turn_epoch`。用户插话或取消时，本地事务将 `agent_session.active_epoch` 递增为 `2` 并把旧 `session_barrier` 标为 `SUPERSEDED`；旧任务迟到回调进入 T2 事务时，先做 `task.turn_epoch == session.active_epoch` 校验，不匹配则直接跳过屏障扣减与会话唤醒，旧产物只归入 TOS 7 天废片桶（或仅挂载到历史版本抽屉，绝不写回画布主轨）。

这么设计的原因在于外部可控性边界：绝大多数第三方视频生成 API 一旦进入 GPU 推理队列就无法原子取消，即便提供 Cancel 接口也存在网络超时与竞态。把废止权收归编排层内部，用单调递增的 `turn_epoch` 做逻辑写栅栏，比依赖不可靠的外部取消接口确定得多。

### 坑 2：事件重放混入非确定性调用，宕机重启后重调 LLM 吐出另一套分镜

采用事件溯源恢复崩溃会话时，一个高频错误是只记了最终资产结果，没把 `PlanAndThink` 的决策输出、当轮命中的 Prompt 版本与 AB 分桶结果写进事件流。一旦 Worker 在 T1 提交前宕机，接管节点重放时会重新调一次大模型或重抽实验桶；新一次推理可能吐出完全不同的 4 个分镜，不仅重复扣掉昂贵的推理 Token，还会让前端已经展示的草稿节点与后端计划彻底错位。

规避方式是严格执行记忆化事件重放（Memoized Event Replay）：把一切非确定性产出（`StrategyPinned` 锁定的 Prompt 版本与 `ab_bucket`、`PlanDecided` 完整 DAG JSON、`ToolResultRecorded` 查询结果）全部带唯一序列号 `seq` 落入 `agent_event`。恢复水合阶段按 `seq` 查表，命中即直接回填内存，绝不发起二次 LLM 请求或重算分流。

这么设计的原因是底层推理的固有漂移：即使把 `temperature` 设为 `0`，推理集群动态批处理中的浮点累加顺序仍会导致输出微小漂移。只有把所有随机源封在事件边界外，编排引擎自身才能退化为可精确复现的纯确定性状态机。

### 坑 6：把 L2 预签名解引、风控或推流放进 DB 事务，引发连接池雪崩

为了减少代码层级，开发时很容易在挂起事务 T1 内顺手调用对象存储计算 2 小时预签名 URL，或在唤醒事务 T2 内调用内容安全风控、往 Redis 发推流消息。正常情况下这些 RPC 耗时 20 毫秒看不出异常；一旦对象存储或风控接口抖动 3 秒，DB 事务持锁时间拉长 150 倍，几百个并发会话瞬间打满数据库连接池，拖垮整站所有读写请求。

规避方式是死守「事务内零远程调用」红线：T1 事务只做纯本地 DB 写入，往 `outbox_dispatch` 仅落 `asset://` 逻辑句柄，提交后由独立 Outbox Relay 在事务外批量解引 L2 预签名地址发往 TGW；视频转存与抽帧审核全部前置在 T2 事务之前跑完，T2 事务只做 `mark_terminal_once`、`remaining - 1` 与状态推进，Redis Stream 推流统一挂在 `afterCommit` 异步投递。

下面这段伪代码展示 `turn_epoch` 栅栏拦截、记忆化事件重放与 T2 零远程调用边界的配合：

```text
# 恢复水合：命中已落盘事件只读不算，杜绝二次调 LLM
def hydrate_and_plan(sid, epoch):
  pinned = events.find(sid, epoch, "StrategyPinned") or record_strategy(sid, epoch)
  decided = events.find(sid, epoch, "PlanDecided")
  if decided is not None:
    return decided.dag                   # 重放直接复用原计划，不重调模型
  dag = llm.plan_and_think(assemble_context(sid, pinned))
  events.append_once(sid, epoch, "PlanDecided", dag)
  return dag

# T2 唤醒事务：校验 turn_epoch 栅栏 + 事务内零远程 IO
with db.tx():
  sess = session.select_for_update(sid)
  if task.turn_epoch != sess.active_epoch:
    return ROUTE_TO_TRASH_BUCKET         # 迟到旧回调逻辑废止，不覆盖主轨
  if barrier.mark_terminal_once(task.key, task.status) and barrier.dec(task.bid) == 0:
    session.cas_update(sid, sess.ver, status="RESUMABLE", ver=sess.ver + 1)
after_commit(lambda: stream_bus.publish(sid, task.terminal_event))
```

关键在第 5 行的 `decided is not None` 短路保护，以及第 14 行的 `task.turn_epoch != sess.active_epoch` 写栅栏与第 18 行的 `after_commit` 异步推流，把大模型非确定性、迟到回调与外部网络抖动全部挡在了核心状态机之外。

## 3. 编译与成本雷区：DAG 静态预检与分段归档保 Prefix Cache

编排层除了管正确性，还直接决定多模态产品的单分钟成片成本。以下两个坑不会让系统立刻报错，却会在后台悄悄烧掉数倍的 Token 预算与 GPU 算力。

### 坑 4：DAG 占位符与参数未做静态编译，跑完第 1 步后第 2 步全炸

当 `PlanAndThink` 规划出两步有依赖的 DAG（Step 1 生成分镜首帧，Step 2 引用 `$step_1.output_uri` 生成 5 秒视频）时，大模型经常犯三类低级错误：把占位符字段名幻觉成 `$step_1.video_url`、把时长填成目标厂商不支持的 `7` 秒、或者在多镜互引时拼出循环依赖。如果 Canda 不提前拦截就直接派发，系统会花 30 秒和积分跑完 Step 1，推进到 Step 2 才报参数校验失败，产出一堆无法衔接的半成品废片。

规避方式是在 T1 落盘前内嵌一道零成本的本地 DAG 静态编译器（Static Plan Validator），串行过四项检查：

1. **Kahn 算法拓扑判环。** 检测 DAG 依赖图是否存在环路，防止整批计划进入无法收敛的死锁。
2. **占位符路径与输出 Schema 强匹配。** 验证每个 `$step_x.field` 引用的上游步骤号存在且字段类型与下游工具入参一致。
3. **权限树 URI 批量存在性校验。** 一次性批量校验计划里所有已有 `asset://` 均归属当前租户权限树，拦截模型拼错或臆造的资产 ID。
4. **TGW 能力矩阵与积分余额预检。** 本地对照缓存的模型能力矩阵核查画幅、时长、首尾帧支持度，并粗算整批预估积分是否超出用户余额。

四道检查均在毫秒级纯内存加单次批量 RPC 内完成；任一项不通过，直接把结构化错误码与非法字段名回灌给 `PlanAndThink` 在进程内秒级自修正（上限 2 次，超过则转人工澄清）。下面这段伪代码给出静态编译与自修正主干：

```text
for attempt in range(3):
  errs = []
  errs += check_acyclic_kahn(dag.steps)
  errs += check_placeholder_schemas(dag.steps, tool_registry)
  errs += assets.batch_validate_uris(tenant, dag.existing_uris())
  errs += tgw.preflight_caps_and_credits(dag.steps, user.tier, user.balance)
  if not errs:
    return dag                           # 四道预检全过，才允许进入 T1 落盘
  if attempt == 2:
    return ASK_USER_CLARIFY(errs)
  dag = llm.repair_plan(dag, structured_errors=errs)
```

关键在第 8 行把一切可静态判定的错误挡在 T1 落盘之前：多模态生成属于慢且贵的外部副作用，把报错前移到毫秒级零成本编译期，能直接砍掉绝大部分无效算力损耗。

### 坑 5：每轮滑动裁剪历史或原地改目录，省了 Token 却击穿 Prefix Cache

长会话做到第 10 轮以后，为了压低输入长度，很多实现会采用滑动窗口（每轮删掉最早 1 轮对话）或者每生成一张图就往 System Prompt 顶部的资产目录插一行。表面上每轮输入少了 500 Tokens，但因为消息列表前缀字节每轮都在改动，大模型 Prefix KV Cache 命中率直接从 85% 跌到 0%，导致实际首字延迟（TTFT）翻倍、单会话输入账单反涨 3 倍。

| 上下文压缩策略 | 前缀字节稳定性 | Prefix Cache 命中率 | 首字延迟（TTFT） | 综合输入成本表现 |
|---|---|---|---|---|
| 每轮滑动窗口裁剪 + 头部目录原地更新 | 每轮顶部均变化 | 接近 0% | 随轮次线性升高 | 按全价 Input 计费，多轮成本最高 |
| 固定步长分段归档（满 8 轮折叠）+ 末尾 `<l0_delta>` | 连续 7 轮零改动 | 稳定 80%–90% | 保持低位平稳 | 命中 Cached Input（原价 1/5–1/10），综合最省 |

规避方式是采用固定步长分段归档（Epoch Compaction）：Block 3 开头冻结会话启动基线 `base_l0`，历史消息严格只追加（Append-Only），每满 8 轮或累计满 32k Tokens 才一次性把前段草稿折叠为已确认的 `asset://` 摘要作为新基线；会话期间跨成员新增的素材统一压进末尾 Block 4 的 `<l0_delta>`。在大模型缓存输入单价大幅低于非缓存输入的计价体系下，前缀稳定性比绝对 Token 长度更值钱。

## 4. 跨端推流雷区：游标事件总线与断线续传

### 坑 3：SSE 直连透传导致手机锁屏丢帧、桌面发起后 App 看不到进度

在纯 Web 单端对话产品里，后端习惯直接把模型网关的 SSE 流透传写进当前 HTTP 响应。把这套写法搬到三端视频创作平台，会立刻遇到三类体验断裂：手机 App 切后台锁屏 30 秒被系统断网，切回来时已输出一半的思考过程和分镜草稿全部消失；Web 端误点刷新，界面变回空白且看不到后台正在跑的 4 路生图进度；用户在桌面端发起批量生成后，拿起手机想看实时进度，由于 HTTP 流绑死在桌面端连接上，手机端完全收不到任何中间事件。

{{< fig "diagrams/03-cursor-stream-fanout.svg" "计算流与游标推流解耦架构：Canda 异步写入带单调 cursor_id 的 Redis Stream 热日志，三端按游标断线补拉并支持多端同时订阅。" >}}

规避方式是把计算流与推送流物理分离：

1. **Canda 只写单调游标事件流，不碰前端连接。** 执行引擎在 `afterCommit` 后异步把 `token_delta`、`plan_dag_created`、`step_progress`、`asset_ready` 带单调递增 `cursor_id` 写入 Redis Stream（`stream:session:{sid}`，热保留 24 小时），同步异步归档至冷事件表 `agent_event`。
2. **三端按游标订阅并支持任意断点补拉。** 前端统一通过 `GET /sessions/{id}/stream?after_cursor=<N>` 接入独立推流网关；页面刷新、App 后台唤醒或换设备打开同一项目时，客户端带上本地最后收到的 `cursor_id`，推流网关先从 Redis Stream（超 24 小时回源冷表）一次性补齐离线期间错过的全部进度卡片，再自动切回 `XREAD BLOCK` 实时推送。
3. **同一会话允许多端并发只读订阅。** Web、App、桌面三端同时打开同一个团队项目时，各自维护独立消费游标，互不抢占也互不挤掉连接。

这么设计的原因是视频创作的长周期与多端接力属性：当单个任务跨度从 3 秒拉长到 30 分钟，推送就必须从「绑定单次 HTTP 请求的瞬时流」升级为「可回放、可多端共享的游标日志」。

## 5. 上线前核查清单与排障速查

把 Canda 编排层六个大坑收敛为上线前验收项与线上排障首查表，发布前逐条核对即可避开绝大多数长会话故障：

| 雷区编号与现象 | 上线前必查验收点 | 线上异常首查指标 | 定位与修复动作 |
|---|---|---|---|
| 坑 1：旧视频覆盖新画布 | 模拟挂起 10 秒后插话改需求，验证旧回调抵达时 `active_epoch` 拦截生效 | `barrier_epoch_mismatch_dropped_total` 计数与画布轨道写入日志 | 检查 T2 事务是否严格校验 `task.turn_epoch == sess.active_epoch`，迟到产物强制落废片桶 |
| 坑 2：重启后重调 LLM | 在 T1 前强杀 Worker 进程，断言新节点接管后大模型调用次数仍为 1 | 同一 `session_id + epoch` 下的 `PlanDecided` 写入次数与模型调用比 | 补齐 `StrategyPinned` 与 `PlanDecided` 唯一键落盘，水合阶段命中即短路返回 |
| 坑 3：锁屏或刷新丢进度 | 推流中途断网 30 秒再带旧 `cursor_id` 重连，校验思考文本与节点零缺帧 | Redis Stream 写入延迟与 `after_cursor` 补拉命中率 | 剥离 Canda 对 HTTP Response 的直接引用，超 24 小时会话回源 `agent_event` 冷表补齐 |
| 坑 4：DAG 跑完前步后步报错 | 构造环路、错误占位符与非法时长用例，断言均在进入 T1 前被静态拦截 | `dag_preflight_reject_total` 与外部厂商 400 参数错误率 | 把厂商能力边界同步至本地缓存矩阵，未通过四道预检一律进程内打回 LLM 自修正 |
| 坑 5：多轮对话成本突增 | 连续跑 10 轮对比相邻请求前缀字节，确认第 2–7 轮缓存命中率高于 80% | `AgentKit` 的 `cached_tokens / prompt_tokens` 命中率曲线 | 废除逐轮滑动裁剪，改为满 8 轮分段归档，把跨成员新增目录统一移入 Block 4 `<l0_delta>` |
| 坑 6：下游抖动拖垮 DB | 故障注入让对象存储延迟 5 秒，断言 Canda 的 DB 连接池活跃数无爬升 | DB 长事务占比（>100 ms）与连接池等待队列长度 | 审计 T1/T2 事务块内调用清单，把 L2 预签名解引移入 Outbox Relay，推流移入 `afterCommit` |
