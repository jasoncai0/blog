---
title: "AssetWiki OS 防知识腐化架构设计：五道防线与自治愈闭环"
date: 2026-12-22T18:00:00+08:00
summary: "拆解编译优先 LLM Wiki 在长期运行中的 5 类腐化源与 7 个工程盲区，给出不引入外部图库与 MQ 的五道防线设计：正交生命周期、权威分层、有界 5 跳 BFS 传播、消费侧防火墙与分页巡检大盘。"
tags: ["architecture", "agent", "memory", "lineage"]
---

编译优先的 LLM Wiki 解决的是「检索太贵、上下文膨胀」的问题，但系统跑过三个月后，真正的瓶颈会变成知识腐化：过期规范继续被当成现行事实、上游改版后下游间接依赖静默失效、Agent 把错误产物回写进库并污染后续编译。这篇把 `asset-llm-wiki`（AssetWiki OS）的防知识腐化机制完整落到数据模型、状态机、读写门禁与定时巡检，全程基于现有 MySQL + Outbox + Caffeine，不引入外部图数据库或消息队列。

## 知识腐化的 5 个源头与现状盲区

在 `asset-llm-wiki` 现有实现里，不可变原文（`asset_raw_source`）、编译期冲突检测与单跳 `STALE` 标记已经跑通，但对照真实运行链路，仍存在 5 类腐化源头和 7 个具体代码盲区。

1. **外部业务与时间漂移。** 品牌改版、产品下架、季节性活动规范过期后，当前 `asset_node` 缺少有效期与复核周期字段，过期资产依然保持 `ACTIVE_VERIFIED`。
2. **上游变更传导断层。** 当前 `AssetIngestTxService.applyCompiledResultTx` 只在产生 `CONTRADICTS` 或 `SUPERSEDES` 时对 1 跳直接下游标 `STALE`。普通上游更新不触发传播，2 跳及以上的间接依赖（如「规范 → 模版 → 瓶标 → 海报」）完全无感。
3. **Agent 回写自污染。** 当前 `commitArtifactTx` 把 Agent 回写的 `AGENT_ARTIFACT` 直接置为 `ACTIVE_VERIFIED`，且 `OutboxCompileService` 构造编译 `peerSummaries` 时将它与 `BRAND_SPEC` 平权注入。一次基于冲突资产的错误回写，会在后续编译中被反复放大。
4. **派生层与编译漂移。** `asset_node_content` 未记录 `compiled_raw_id`、`compiled_raw_sha256`、`compiler_model` 和 `prompt_version`。切换模型、升级 Prompt 或编译失败重试耗尽后，系统无法批量识别哪些编译页已经与最新原文脱节。
5. **消费侧放行与巡检截断。** `AssetSearchService` 和 `ProgressiveWikiService` 仅按词面打分，不剔除已被 `SUPERSEDES` 替代的旧规范，也不降权 `STALE` 节点；同时 `WikiLintService` 依赖手动触发，且硬编码 `limit=500`（节点）与 `limit=1000`（边），超过上限静默漏检。

## 五道防线总体架构

解决这 5 类腐化源，不能只靠事后人工跑一遍 Lint，必须沿资产从「摄入 → 编译 → 传播 → 消费 → 巡检」的完整链路布设五道防线，并用 Outbox 形成自治愈闭环。

{{< fig "diagrams/01-five-defenses.svg" "AssetWiki OS 沿资产全链路布设五道防线，把源头拦截、多跳传播、消费隔离与分页巡检连成自治愈闭环" >}}

整个设计受限于四条后端红线：所有在线读写路径保持 O(1) 固定批量 SQL（禁止循环查库）、禁止 3 表以上 Join、零业务 JSON 列（所有治理字段显式列化）、数据库事务内禁止任何 LLM 或外部远程调用。

## 防线 1：正交生命周期与权威分层

不修改现有 `compile_status`（`PENDING_COMPILE / ACTIVE_VERIFIED / STALE / CONFLICT_DETECTED`）的语义，而是在 `asset_node` 上叠加两个正交维度：`freshness_status`（新鲜度状态）与 `authority_tier`（权威分层）。

为什么不把过期、隔离直接塞进 `compile_status`？因为一个节点完全可能「技术上编译成功（`ACTIVE_VERIFIED`）」，但「业务上已过活动有效期（`EXPIRED`）」或「已被新版规范替代（`SUPERSEDED`）」。拆成正交维度后，编译状态机和知识新鲜度治理互不干扰，现有前端和老测试零破坏。

{{< fig "diagrams/02-lifecycle-state.svg" "freshness_status 独立管理新鲜度流转，与右侧四级 authority_tier 共同决定节点能否进入编译上下文与在线检索" >}}

四个权威层级划清了真相源与衍生品的边界：

1. **CANONICAL（1，权威事实源）。** 核心品牌规范、主角色设定、主产品档案，在编译与检索中享有最高权重。
2. **VERIFIED_DERIVED（2，已核验派生资产）。** 普通素材、概念页，以及经人工确认晋升的 Agent 产物。
3. **DRAFT_ARTIFACT（3，隔离草稿层）。** Agent 自动回写的默认落点，物理不进入编译 `peerSummaries`，在在线检索中降权并标注草稿标记。
4. **SUPERSEDED_ARCHIVE（4，历史归档层）。** 已被 `SUPERSEDES` 替代或自然归档的旧版本，仅保留审计溯源，默认从检索与编译上下文剔除。

## 防线 2：写入门禁与编译期 Grounding 校验

把腐化挡在入库和编译阶段，成本远低于事后排查。防线 2 在三个关键节点加门禁：

1. **Agent 回写上游健康检查。** `commitArtifactTx` 在短事务内单条批量 `IN` 查询 `derivedFromSlugs` 对应的上游节点。只要任一上游处于 `CONFLICT_DETECTED`、`EXPIRED` 或 `QUARANTINED`，默认拒绝写入并返回 `UPSTREAM_UNHEALTHY`；仅当调用方显式传 `allowQuarantinedDraft=true` 时才允许落库，并强制标为 `DRAFT_ARTIFACT` + `QUARANTINED`。
2. **编译 Peer 上下文净化。** `OutboxCompileService` 加载同租户参考资产时，硬过滤 `authority_tier >= 3` 以及 `freshness_status` 为过期、已替代或隔离的节点，优先注入 `CANONICAL` 节点，切断回声室正反馈。
3. **事务外 Grounding 校验与事实指纹。** LLM 返回编译结果后、落库事务前，纯内存校验原文 HEX 色值是否被幻觉改写、提取的关系边目标 `slug` 是否真实存在；同时计算 `fact_fingerprint = SHA256(primary_color_hex + "|" + normalize(l1_outline))`，并把 `compiled_raw_id`、`compiled_raw_sha256`、`compiler_model`、`prompt_version` 落盘到 `asset_node_content`。

## 防线 3 与防线 4：有界多跳传播与消费侧防火墙

防线 3 解决写侧「上游变了、下游不知道」，防线 4 解决读侧「腐化资产混进 LLM 上下文」。两者一写一读配合，避免单侧疏漏。

{{< fig "diagrams/03-bfs-and-firewall.svg" "写侧靠事实指纹与 5 跳有界 BFS 精准传导并限速自愈，读侧靠策略防火墙与内存聚合热度采集阻断腐化消费" >}}

写侧有界多跳 BFS 的主干逻辑如下：

```text
if new_fingerprint == old_fingerprint and not has_conflict:
    return  # 纯排版微调，不触发级联震荡

frontier = {root_node_id}
visited  = {root_node_id}
impacted = []  # 记录 (node_id, hop)

for hop in 1..5:
    if frontier.is_empty() or impacted.size() >= 500:
        break
    # 每跳仅发 1 条批量 IN SQL，查 REFERENCES / DERIVED_FROM 入边
    edges = link_mapper.selectIncomingByTargetIds(tenant_id, frontier, 500)
    next_frontier = set()
    for edge in edges:
        if edge.source_node_id not in visited:
            visited.add(edge.source_node_id)
            next_frontier.add(edge.source_node_id)
            impacted.add((edge.source_node_id, hop))
    frontier = next_frontier

batch_mark_stale_and_issues(impacted, root_node_id)
enqueue_auto_heal_with_cooldown(impacted, cooldown=30m, quota=20/min)
```

这段伪代码明确了三个边界：第一，指纹不变直接退出，避免格式微调引发全库重编；第二，最多 5 跳且每跳单条批量 SQL，`visited` 集合免疫图环；第三，自动自愈只针对存在 `latest_raw_id` 且无冲突的下游节点，叠加 30 分钟单节点冷却与每分钟 20 次租户配额，防止上游高频修改打爆 LLM 预算。

读侧防火墙提供三档 `freshnessPolicy`：

| 策略 | 适用场景 | 过滤与排序行为 |
| --- | --- | --- |
| `STRICT_FRESH` | 生产 Agent 推理（MCP 推荐） | 硬过滤 `EXPIRED`、`SUPERSEDED`、`QUARANTINED`、`CONFLICT_DETECTED`；`DRAFT_ARTIFACT` 仅无权威命中时兜底 |
| `WARN_STALE` | 控制台与旧客户端默认（向后兼容） | 硬过滤 `SUPERSEDED` 与 `QUARANTINED`；保留 `STALE`/`EXPIRED` 但乘以 0.5/0.3 降权并附告警与新版 ID |
| `INCLUDE_ALL` | 管理员审计与历史回溯 | 不做新鲜度过滤，按原始相关度排序 |

为了识别「长期没人看的僵尸草稿」，读侧在 L1 激活与 L2 执行读时只递增内存 `ConcurrentHashMap<Long, LongAdder>`，后台每 60 秒批量 `UPSERT` 到独立表 `asset_node_usage_stat`，在线读路径零写放大。

## 防线 5：定时全量分页巡检与健康度大盘

后台新增 `KnowledgeRotPatrolService`（默认每 15 分钟巡航一次），用 `patrol_lease` 轻量租约表防多实例重复扫库，并按 `WHERE tenant_id = ? AND deleted_at = 0 AND id > ? ORDER BY id LIMIT 500` 全量 keyset 分页，彻底消除旧版 500 节点截断盲区。

巡检单次覆盖四类检查，并在 `LintIssueType` 新增 4 种工单类型：

1. **时效与复核扫描（`EXPIRED_ASSET` / `REVIEW_OVERDUE`）。** `valid_until < now` 自动转 `EXPIRED`；`next_review_at < now` 自动转 `DUE_FOR_REVIEW`。
2. **编译漂移扫描（`COMPILER_DRIFT`）。** 比对 `asset_node.latest_raw_id != content.compiled_raw_id` 或 `content.prompt_version < active_prompt_version`，定位脱节节点。
3. **冲突滞留 SLA 升级。** 处于 `CONFLICT_DETECTED` 超过 7 天未人工消解的节点，自动升格为 `QUARANTINED` 退出在线推理。
4. **僵尸草稿回收（`ZOMBIE_ARTIFACT`）。** `DRAFT_ARTIFACT` 超过 30 天零访问且未晋升，标记僵尸告警并支持自动冷归档。

每次巡检结束，按新鲜率（40%）、权威覆盖率（25%）、编译一致率（20%）与高危工单扣分（15%）计算 0–100 综合健康分，写入 `asset_health_snapshot` 表，供控制台展示趋势曲线。

## 数据模型变更与分阶段实施

数据库变更通过 Flyway `V5__anti_knowledge_rot.sql` 按 expand-contract 落地，不改 V1–V4 历史脚本：

| 变更对象 | 新增内容 | 用途 |
| --- | --- | --- |
| `asset_node` | `authority_tier`、`freshness_status`、`fact_fingerprint`、`superseded_by_node_id`、`valid_from/until`、`review_interval_days`、`last_verified_at`、`next_review_at`、`last_auto_recompiled_at` | 承载正交生命周期、指纹与重定向指针 |
| `asset_node_content` | `compiled_raw_id`、`compiled_raw_sha256`、`compiler_model`、`prompt_version` | 追踪编译版本与原文漂移 |
| `asset_lint_issue` | `root_cause_node_id`、`propagation_hop`、`sla_deadline_at` | 级联震源溯源与 SLA 计时 |
| `asset_node_usage_stat` | `node_id`、`tenant_id`、`hit_count_total`、`hit_count_30d`、`last_accessed_at` | 独立拆表存访问热度，不触发主表乐观锁冲突 |
| `asset_health_snapshot` | 综合健康分及 8 项状态分布计数 | 租户知识健康度历史趋势 |
| `patrol_lease` | `lease_key`、`owner_instance`、`lease_until`、`version` | 定时巡检多实例互斥租约 |

实施拆成三个独立可验证阶段，每阶段均用真实 MySQL 与 `datasource-proxy` 验证 SQL 条数恒定：

1. **Phase 1（3 小时）。** 落地 `V5` 迁移、权威分层与正交状态、回写健康门禁、编译 Peer 净化、事实指纹与 5 跳 BFS 传播。
2. **Phase 2（2 小时）。** 落地检索与渐进加载防火墙、`/verify` 与 `/promote` 接口、异步内存热度落盘。
3. **Phase 3（3 小时）。** 落地定时全量分页巡检、冲突超 SLA 自动隔离、限速自愈与健康度快照接口。

完整工程细则见仓库规格文档 `docs/superpowers/specs/2026-12-22-anti-knowledge-rot-design.md`。
