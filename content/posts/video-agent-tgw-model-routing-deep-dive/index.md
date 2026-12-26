---
title: "ReaTV TGW 模型调度深挖：多模态能力矩阵、虚假 200 水位反馈与两阶段积分账本"
date: "2026-12-26T21:51:00+08:00"
summary: "承接 ReaTV Agent Platform 总篇，深挖 Agent Platform 层 TGW 模型调度的四大核心子组件设计：统一多模态异构计费与硬软约束分离的 Capability & Price Registry、基于 e2e_wait_p90 与在途并发比做 AIMD 自适应降权的 Multi-Signal Dynamic Scorer、收口多厂商私有异步协议与 60s 对账的 Vendor Async Adapter Pool、以及支持实出秒数退差额与审核拒解冻的 Two-Phase Credit Ledger，并拆解五个真实生产大坑与排障速查表。"
description: "ReaTV TGW 模型调度层工程深挖：Capability & Price Registry 异构计费归一化、Multi-Signal Dynamic Scorer 虚假 200 排队检测与 AIMD 降权、Vendor Async Adapter Pool 异步幂等与 CAS 去重、Two-Phase Credit Ledger 两阶段积分账本，以及五大生产大坑规避方案与上线前验收清单。"
tags: ["architecture", "inference", "billing", "concurrency"]
slug: "video-agent-tgw-model-routing-deep-dive"
---

<style>
.lab-embed { margin: 22px 0 26px; }
.lab-embed iframe {
  width: 100%;
  border: 1px solid var(--rule);
  border-radius: 6px;
  background: var(--paper);
  display: block;
}
.lab-embed.lab-tgw iframe { height: 500px; }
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
  .lab-embed.lab-tgw iframe { height: 740px; }
}
</style>

本文是 ReaTV Agent Platform 系列专题的第三篇子文，承接父文档 [三端共用的多模态视频 Agent 平台架构](/posts/video-agent-platform-architecture.html)，专门拆解 Agent Platform 层中承担业务选型、异构异步任务编排与积分结算的 TGW 模型调度层。先明确公开事实与工程还原边界：顶层「TGW 模型调度（按任务与配置匹配模型）」「AgentKit 模型网关」「EgressService」三者分层定位来自火山引擎 FORCE 2026 大会公开架构图；下文展开的四大内部子组件结构、异构计费单位归一化模型、AIMD 动态水位反馈回路、两阶段积分账本状态机与五个生产故障规避方案，是按多模态视频聚合平台的工程约束还原的完整落地设计。

在纯文本大模型网关里，路由层通常只关心 OpenAI 协议兼容、Token 单价和 HTTP 429 熔断。但影视创作平台同时接入文本推理、文生图、图生视频、首尾帧控制、音画同步与海外专线模型，各家视频厂商的接口形态、控制参数、排队机制与计费单位全不对齐。把业务语义路由塞进底层推理网关，或者照搬同步 HTTP 熔断逻辑，都会在晚高峰同时引爆出片延迟雪崩、废片率飙升与积分账本对不上账。

## 1. 系统定位与四大核心子组件设计

TGW 位于 Canda 编排系统之下、AgentKit 模型网关与 EgressService 之上。它不直接保管外部厂商的原始 AK/SK（密钥收敛在 KMS 与 AgentKit），也不承担字节流转存（落盘与抽帧审核归统一对象访问链路）。TGW 只做四件事：把业务意图翻译成合法候选模型集合、按实时水位与成本动态排主备、收口数十种厂商私有异步协议并保证终态幂等、在提交与终态之间守住积分账本平衡。

{{< fig "diagrams/01-tgw-module-architecture.svg" "TGW 模型调度层内部四大核心子组件与上下游双分支边界：同步推理走 AgentKit，私有异步视频生成经 EgressService 直连厂商并由入口网关验签回流。" >}}

四个核心子组件的职责切分与数据契约如下：

1. **Capability & Price Registry 统一异构计费单位与硬软约束。** 多模态模型的计费维度完全不同：LLM 按输入输出 Token 计费，文生图按「张 × 分辨率」计费，视频生成按「秒 × 分辨率 × 是否开启原生音频」计费。注册中心为每个模型维护一张版本化能力与定价表，同时把上游 Canda 传入的 `TaskSpec` 拆分为 `hard_constraints`（硬约束：如 `first_last_frame_control`、`duration_sec=10`、`character_ref`）与 `soft_preferences`（软偏好：如画风倾向、优先国产节点、偏好更低单价）。注册中心显式声明每个模型的参数映射规则，禁止适配器在切备时私自丢弃任何硬约束字段。
2. **Multi-Signal Dynamic Scorer 用三阶段漏斗算出实时主备顺序。** 阶段 A 执行硬约束零容忍过滤，但凡缺少任意一项硬约束直接剔除，如果候选集为空则立即返回 `NO_ELIGIBLE_MODEL` 拒单。阶段 B 根据用户的 `user_tier`（Free / Pro / Studio）与 AB 实验桶号计算质量与单价的基础加权分。阶段 C 引入 5 分钟滑动窗口的端到端出片耗时 `e2e_wait_p90` 与在途并发占空比 `in_flight / cap`，触发 AIMD 自适应降权，最终输出有序主备表 `[Primary, Backup_1, ...]`。
3. **Vendor Async Adapter Pool 收口私有异步协议并守住提交幂等。** 字节 Seedance、阿里 Wan、快手可灵、MiniMax 与海外视频模型各自拥有独立的 Submit 字段、轮询路径、状态枚举与 Webhook 验签方式。适配池把它们归一化为 `SUBMITTING -> PENDING -> FINISHING -> COMPLETED / FAILED_REFUNDED` 五态机，在任务表通过唯一索引 `uk(task_key)` 阻断上游重试引发的重复下单。对于提交瞬间因网络抖动卡在 `SUBMITTING` 超过 60 秒的悬挂单，后台对账器携带 `client_idempotency_key` 主动向厂商查单，查到已受理就补记 `vendor_task_id` 转 `PENDING`，查无此单则直接关闭并触发解冻。
4. **Two-Phase Credit Ledger 用冻结、实结与解冻闭环多模态计费。** 异步视频的最终消耗在提交时刻并不确定，用户请求 5 秒 1080p 视频可能因为厂商对齐帧率实际产出 4 秒，也可能在转存后被内容安全抽帧拦截。账本把一次计费拆成两阶段：请求出网前先执行 `Reserve` 按最大请求规格冻结积分；终态时由 CAS 胜出协程按实际有效产出执行 `Settle`（实扣 4 秒并自动退回 1 秒差额），若生成失败或审核拒绝则执行 `Release` 全额原子解冻，每条流水绑定 `uk(task_key + phase)` 确保并发与重放零双扣。

下表汇总四大子组件的存储依赖、核心指标与故障退化边界：

| 子组件 | 核心存储与缓存 | 关键运行指标 | 故障时的硬边界 |
|---|---|---|---|
| Capability & Price Registry | 配置中心 + 本地只读快照缓存 | 能力表版本一致率、硬约束拦截率 | 配置拉取失败沿用最近合法快照，绝不降级为空约束放行 |
| Multi-Signal Dynamic Scorer | Redis 滑动窗口 + 进程内权重表 | `e2e_wait_p90`、`in_flight/cap`、AIMD 降权次数 | Redis 不可用时退化为静态基础权重，硬约束过滤仍本地强执行 |
| Vendor Async Adapter Pool | MySQL 任务表（`uk(task_key)`）+ 延迟队列 | `SUBMITTING` 悬挂对账数、Webhook 到达率、CAS 冲突率 | Webhook 丢失由指数退避轮询兜底，轮询与回调互不重复触发转存 |
| Two-Phase Credit Ledger | MySQL 账本主表 + 流水表（`uk(task_key+phase)`） | 冻结超时挂账率、Settle 退差额笔数、T+1 平账率 | 预扣失败直接阻断提交，严禁无预扣直接调外部高价视频 API |

## 2. 虚假 HTTP 200 水位检测与 AIMD 动态降权

传统 API 网关的熔断器依赖 HTTP 5xx、429 限流码或建连超时。这套机制在同步 LLM 推理上表现良好，但在商业视频异步 API 上几乎完全失效。晚高峰算力紧张时，绝大多数视频厂商的接入网关仍然在 200 毫秒内秒回 `HTTP 200 OK` 并下发 `vendor_task_id`，然后把任务塞进后台长达 20 分钟的深队列。站在传统网关视角，上游成功率是 100%、平均响应耗时 200 毫秒，监控一片全绿，新流量继续往拥堵厂商猛灌。

{{< fig "diagrams/02-fake200-feedback-loop.svg" "左栏展示虚假 HTTP 200 排队黑洞为何让传统熔断失明；右栏展示 TGW 联合 e2e_wait_p90 与在途并发比的 AIMD 乘性降权与加性恢复闭环。" >}}

要治住虚假 200 排队黑洞，不能只看慢信号（任务真正完成时的端到端耗时 `e2e_wait_p90`），因为当队列瞬间堵死时，最早一批任务要等 10 到 20 分钟才完结，慢信号天然存在滞后。TGW 采用「快慢双信号联合判定 + AIMD 控制」：

1. **快信号前置预警压住积压初期。** TGW 按 `(vendor, model_id, resolution)` 维护当前处于 `PENDING` 状态的在途任务数 `in_flight` 与该厂商合同并发配额 `cap`。当出片速度突然掉下来但进单速度不变，`in_flight / cap` 在 2 分钟内就会突破 `0.85`，早于 `e2e_wait_p90` 触发降权。
2. **慢信号刻画真实排队深度。** 每个任务进入终态时，Adapter 将 `finished_at - submitted_at` 回灌给 Scorer 的 5 分钟滑动窗口，计算 `e2e_wait_p90`。当 `e2e_wait_p90 > 2.2 × target_p90`（例如平峰 95 秒涨到超过 210 秒）即判定进入拥塞态。
3. **乘性降权快速泄洪并留出 5% 探针。** 一旦快慢信号任一越线，控制循环每 10 秒执行一次乘性减半 `w = max(0.05, w * 0.5)`，3 个周期内就能把 87.5% 的流量切往同硬约束备选模型。之所以设 `0.05` 下限而不是归零，是为了保留 5% 的金丝雀探针持续测量该厂商队列何时排空，防止降权后彻底失明无法自愈。
4. **加性线性恢复防止惊群二次打爆。** 当 5% 探针样本证实 `e2e_wait_p90` 与 `in_flight / cap` 连续两个周期回落到阈值以下，控制器每隔 30 秒线性回升 `w = min(w_base, w + 0.1)`，避免流量在 1 秒内全量打回刚恢复的厂商引起二次排队雪崩。

下面这段伪代码给出了硬约束过滤、会员档位打分与 AIMD 拥塞降权的核心路径：

```text
function route_candidates(spec, user_tier, metrics):
  eligible = [m for m in registry.list(spec.task_type) if m.supports_all(spec.hard_constraints)]
  if not eligible:
    raise RouteError("NO_ELIGIBLE_MODEL")          # 严禁隐式丢弃硬约束

  scored = []
  for m in eligible:
    stat = metrics.window_5m(m.vendor, m.id, spec.resolution)
    congested = (stat.e2e_wait_p90 > 2.2 * m.target_p90) or (stat.in_flight / m.cap > 0.85)
    aimd_w = max(0.05, m.cur_w * 0.5) if congested else min(m.base_w, m.cur_w + 0.1)
    base_score = tier_weight(user_tier, m.quality_score, m.unit_price(spec))
    scored.append((base_score * aimd_w, m))

  return [m for _, m in sorted(scored, reverse=True)]
```

下方交互面板可以直观验证这套机制：勾选不同硬约束组合、切换会员档位，并把主模型 Seedance v2 Pro 拨到「虚假 200 黑洞 1200s」，观察 AIMD 系数、综合得分与主备顺序的实时重排；切到第二个标签页可逐条查阅五个生产大坑的排雷细节。

<div class="lab-embed lab-tgw">
<iframe src="/lab/video-agent-tgw-model-routing-deep-dive/explorer.html" title="TGW 多模态模型调度与五大生产雷区交互实验室" loading="lazy"></iframe>
<div class="lab-link"><a href="/lab/video-agent-tgw-model-routing-deep-dive/explorer.html" target="_blank" rel="noopener">在新窗口打开 TGW 交互实验室 ↗</a></div>
</div>

## 3. 异步终态 CAS 收敛与两阶段积分账本

多模态异步任务一旦发往外部厂商，TGW 面临两个天然并发与不一致源：一是厂商 Webhook 推送与后台指数退避轮询并发抵达，二是预扣额度与最终有效产出不一致。如果不把状态机跃迁与积分结算绑定在同一条原子门禁后，高并发下必然出现同一段视频被重复下载转存两份、同一笔任务被扣两次积分，或者审核拦截后用户冻结额度永久挂账。

{{< fig "diagrams/03-async-ledger-sequence.svg" "两阶段积分账本（Reserve / Settle / Release）与 Webhook · 指数退避轮询并发 CAS 去重的完整五泳道时序。" >}}

这套状态机与账本协同的落地代码压缩在 16 行核心流程里，关键在数据库行的原子 CAS 与两阶段账本唯一键：

```text
function on_vendor_terminal(task_id, vendor_res):
  rows = db.exec(
    "UPDATE tgw_tasks SET status='FINISHING' WHERE id=? AND status='PENDING'", task_id
  )
  if rows == 0:
    return                                         # 并发竞争落败者直接静默丢弃

  if vendor_res.ok:
    asset = object_svc.transfer_and_audit(task_id, vendor_res.tmp_url)
    if asset.audit_passed:
      actual = ledger.calc_cost(task_id, actual_sec=vendor_res.actual_sec)
      ledger.settle(task_id, actual_credits=actual, uk=f"{task_id}:settle")
      db.mark_completed(task_id, asset.uri)
      return canda.wake_barrier(task_id, asset.uri)

  ledger.release_all(task_id, uk=f"{task_id}:release")
  db.mark_failed_refunded(task_id, reason=vendor_res.err or "AUDIT_REJECTED")
```

有三个工程细节决定了这套代码在线上能不能扛住极端抖动：

1. **数据库原子 CAS 替代分布式内存锁。** Redis 锁在主从切换或 GC 停顿期间存在锁漂移风险，而 `UPDATE tgw_tasks SET status='FINISHING' WHERE id=? AND status='PENDING'` 直接利用关系型数据库行锁实现强一致单胜出，Webhook 与轮询同毫秒抵达时严格只有一条协程继续往下走。
2. **FINISHING 态配超时巡检防进程崩溃卡死。** 如果胜出协程把状态改到 `FINISHING` 后、在拉流转存 `TOS` 途中 Pod 被 OOM 杀掉，任务会停在中间态。后台巡检器每分钟扫描停留在 `FINISHING` 超过 5 分钟的任务，因 `transfer_and_audit` 与 `ledger.settle` 均以 `task_id` 做幂等键，直接重入收尾即可安全自愈。
3. **先审后结与每日冻结对账消除长期挂账。** 必须等统一对象访问链路完成 `TOS` 落盘与抽帧内容安全审核后，才调用 `ledger.settle`；审核拦截直接走 `ledger.release_all`。同时每日 T+1 扫描创建时间超过 24 小时仍处于冻结未结状态的账本流水，自动对账并告警。

## 4. TGW 层五个特有生产大坑剖析

以下五个故障均源于多模态异步视频生成的介质特征与商业 API 现实行为，按「必然触发条件 / 规避实现 / 设计原因」逐一拆解。

### 坑 1：商业视频 API 晚高峰「虚假 HTTP 200 排队黑洞」

1. **必然触发条件。** 晚间创作高峰或热点营销活动期间，视频厂商推理集群算力打满，但厂商接入网关采用异步队列收单，仍以 200 毫秒延迟稳定返回 HTTP 200 与 `vendor_task_id`，任务在后台积压 15 到 25 分钟才真正进入 GPU 渲染。
2. **规避实现。** 在 Multi-Signal Dynamic Scorer 中废弃单一 HTTP 成功率熔断，按 `(vendor, model_id, resolution)` 统计 5 分钟滑动窗口的 `e2e_wait_p90` 与在途并发比 `in_flight / cap`；任一指标越线立即执行 AIMD 乘性减半降权至 5% 探针水位，流量迅速切给同能力备选模型，待探针回落后再每 30 秒加性恢复。
3. **设计原因。** 视频 API 的 HTTP 200 只证明「消息进队列成功」，不代表「推理节点健康」。单靠超时失败率会滞后 20 分钟才触发切备，必须用端到端出片延迟叠加在途占空比形成前置感知闭环。

### 坑 2：主模型拥堵 Failover 切备时的参数隐式静默降级

1. **必然触发条件。** 主模型（如支持首尾帧控制与 10 秒视频的 Seedance v2 Pro）因拥塞触发自动切备，路由层按静态优先级切往备选模型，而备选模型不支持 `last_frame_url` 或上限仅 5 秒；若 Adapter 为提高接口通过率把不支持的参数静默丢弃或截断时长，任务会正常返回一段完全脱离剧本尾帧锚点的废片。
2. **规避实现。** 在 Capability & Price Registry 中强制区分 `hard_constraints` 与 `soft_preferences`，要求 Failover 候选集必须在通过全部硬约束的模型子集内重排；同时在 Adapter 参数映射层开启严格校验，遇到未声明支持的硬约束字段直接抛出协议错误阻断出网，宁可显式返回 `NO_ELIGIBLE_MODEL` 或告知前端排队预估，也绝不产出废片。
3. **设计原因。** 影视分镜的相邻镜头依靠首尾帧保持人物站位、朝向与 180 度轴线连贯。隐式降级表面上保住了 API 成功率报表，实际上白白消耗了创作者积分与 2 分钟等待时间，破坏了整条剪辑时间线的可用性。

### 坑 3：Webhook 与指数退避轮询并发抵达引发重复转存与双扣

1. **必然触发条件。** 为防止公网 Webhook 丢包，TGW 必须同时运行指数退避轮询器；当任务完成瞬间，厂商 Webhook 回调与轮询线程在几十毫秒内同时读到 `SUCCEEDED`，若业务代码用「先查状态是否为 PENDING，再转存与扣费」的读改写模式，两条并发协程都会通过检查，造成同一段视频在 `TOS` 里写入两份资产并触发两次积分实扣。
2. **规避实现。** 彻底禁止应用层先查后改，统一收口到数据库原子 CAS 语句 `UPDATE tgw_tasks SET status='FINISHING' WHERE id=? AND status='PENDING'`，仅 `rows_affected=1` 的唯一胜出协程执行转存、审核与结算；同时在账本流水表建立 `uk(task_key + phase)` 唯一索引作为最后一道资金防线。
3. **设计原因。** 在公网异步回调架构下，Webhook 与轮询竞态并发抵达是高并发下的必然现象，不能指望错开轮询间隔去碰运气，必须依靠数据库行级原子状态跃迁与资金表唯一约束实现双层幂等。

### 坑 4：预扣 5 秒实出 4 秒与审核拒导致的计费差额与账本不平

1. **必然触发条件。** 创作者发起 5 秒 1080p 生视频请求，系统按 5 秒规格直接扣掉 50 积分；但部分厂商模型因帧率对齐或镜头收敛实际仅交付 4 秒成片，或者视频转存 `TOS` 抽帧送审时触发内容安全拦截。若采用单阶段直接扣款加零散异步退款，极易因退款消息丢失或状态分支遗漏导致多扣费与长期财务挂账。
2. **规避实现。** 落地 Two-Phase Credit Ledger 两阶段账本：提交前执行 `Reserve` 冻结 50 积分；过审后按厂商返回的实际有效时长 `actual_sec=4` 执行 `Settle`，在单个数据库事务内完成实扣 40 积分并退回 10 积分差额；任何厂商失败、超时取消或内容审核拒统一进入 `Release` 原子解冻全部 50 积分，辅以每日 T+1 冻结超时对账任务兜底。
3. **设计原因。** 异步生成任务的真实履约结果在提交前不可预知，两阶段账本把「额度占坑」与「最终确认」拆开，让成功退差额与失败全额退费都成为状态机终态的确定性动作，彻底消除人工补单与对账黑洞。

### 坑 5：高峰排队超 30 分钟导致输入预签名 URL 过期报 403

1. **必然触发条件。** 对象存储默认的临时预签名 URL 有效期通常设为 15 到 30 分钟；创作者发起图生视频或首尾帧任务时，Canda 拦截器把首尾帧 `asset://` 解引为 15 分钟有效期的预签名 URL 传给 TGW。晚高峰任务在厂商队列排队超过 30 分钟后，真正调度到 GPU 推理节点准备拉取首尾帧参考图时，`TOS` 直接返回 HTTP 403 签名过期，导致排队半小时的任务在最后一步全军覆没。
2. **规避实现。** 建立 Canda 与 TGW 双重 TTL 门禁：Canda 工具拦截器解引异步媒体任务入参时强制签发 `ttl_sec >= 7200`（2 小时）的只读预签名 URL；TGW 在调用外部厂商 Submit 前解析入参 URL 的过期时间戳，发现剩余有效期低于 3600 秒立即拒绝提交并要求上游重签。
3. **设计原因。** 绝大多数商业视频厂商的网关在 Submit 阶段只校验 URL 语法并不落盘缓存输入图片，直到任务排到实际 GPU 节点才发起 HTTP GET 下载。把常规同步下载的短 TTL 沿用到异步长队列，在晚高峰必然触发大面积 403 失败。

## 5. 上线前验收与线上排障速查表

在 TGW 新接入一款视频模型或变更调度策略上线前，按以下清单逐项验证与排障：

| 检查维度 | 上线前必跑验收动作 | 线上异常症状与排障入口 |
|---|---|---|
| 能力矩阵与硬约束 | 构造缺失 `last_frame_url` 的 Mock 备选模型，注入主模型拥塞，断言返回 `NO_ELIGIBLE_MODEL` 且无静默裁剪 | 线上出现首尾帧不连贯废片：查 `tgw_tasks.routed_model` 与 `Capability Registry` 映射日志，核对是否绕过硬约束校验 |
| 虚假 200 与 AIMD | 压测工具模拟主厂商秒回 HTTP 200 但回调延迟 300s，断言 30s 内主权重乘性减半并切备，保留 5% 探针 | 监控显示 HTTP 成功率 100% 但用户端出片超 10 分钟：查 Redis 滑动窗口 `e2e_wait_p90` 与 `in_flight/cap` 是否漏上报 |
| 提交幂等与 60s 对账 | 注入 Submit 响应超时但厂商已受理故障，断言 60s 后对账器补记 `vendor_task_id` 转 `PENDING` 且无重复扣费 | 出现重复扣费或厂商侧出现双单：查 `tgw_tasks` 的 `uk(task_key)` 约束与 `SUBMITTING` 对账日志，确认 `client_idempotency_key` 已透传 |
| 并发 CAS 与两阶段账本 | 同一 `task_id` 并发回放 Webhook 与轮询完成事件 20 次，断言 `TOS` 仅写入 1 次、账本仅 1 条 `Settle` 流水且 4s 退回 1s 差额 | 用户投诉审核拒未退积分或余额冻结未解：查账本表停留超 24h 的 `RESERVED` 流水，核对 `FINISHING` 巡检与 `Release` 回调日志 |
| 预签名 URL 有效期 | 传入剩余有效期 900s 的测试预签名 URL 调用 TGW，断言提交前被 TTL 门禁拦截并触发重签 | 晚高峰厂商报错拉图 403 或 `download_image_failed`：抽查失败任务入参 URL 的 `X-Tos-Expires` 与排队时长差值，确认 Canda 解引 `ttl >= 7200s` |
