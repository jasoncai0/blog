---
title: "AssetWiki OS 系统架构、核心数据流与 18 表数据模型拆解"
date: 2026-12-23T12:20:00+08:00
summary: "基于 asset-llm-wiki 当前 V1–V5 实现，梳理分层架构、五大业务域、Outbox 事务外编译时序、双路径渐进数据流，以及以 asset_node 为中心的 18 张表数据模型与正交状态机。"
tags: ["architecture", "agent", "context-engineering", "lineage"]
---

`asset-llm-wiki`（AssetWiki OS）用一个 Spring Boot 3.4 + MyBatis + MySQL 8 + Caffeine 单体，完整实现了编译优先（Compilation-First）的资产型 LLM Wiki：在不引入外部图数据库、向量库和消息队列的前提下，把多租户权限树、三级渐进上下文加载（L0 目录索引 / L1 结构化大纲 / L2 完整编译正文）、事务外 Outbox 编译、品牌鉴定式召回、冲突裁决与防知识腐化闭环收口到 18 张关系表里。系统面向品牌规范、IP 角色、产品档案与创意素材等企业视觉资产，编译器会自动提取品牌主色（`primary_color_hex`）等结构化事实并检测跨版本冲突。

站内此前两篇分别讨论了[资产 Wiki 改造蓝图](/posts/asset-llm-wiki.html)和[防知识腐化五道防线](/posts/asset-llm-wiki-anti-knowledge-rot.html)。这篇基于仓库当前 V1–V5 已落地源码，给出一份可直接对照代码排查和二次开发的架构与数据模型总览。文中涉及的表结构、SQL 常量条数、权重乘数与调度周期均来自当前代码实现与集成测试断言。

## 总体架构设计与工程红线

系统采用严格的分层单体架构，外部同时暴露 REST（`/api/v1/wiki`）和 MCP JSON-RPC 2.0（`/mcp`）两套协议，但两者下沉复用同一套 Service 与服务端三层权限守卫，没有独立网关或旁路查询通道。

{{< fig "diagrams/01-system-architecture.svg" "AssetWiki OS 分层拓扑：REST 与 MCP 双协议经统一权限与防火墙守卫进入五大业务域，事务外调用 LLM，底层收口至 Caffeine 与 MySQL 18 表" >}}

整个实现围绕五条硬约束展开，每一条都在代码和集成测试里落了门禁：

1. **常量级 SQL，杜绝 N+1。** 所有批量读取（L1 激活、Peer 上下文加载、多跳传播、品牌归属解析）都走 `IN` 批量查询或 `UNION` 双索引查询。`DataSourceProxyConfig` 用 `datasource-proxy` 包裹数据源，`AuthContextFilter` 在每次请求结束记录 `sqlCount`，测试直接断言 1 个节点与 50 个节点的 SQL 条数一致。
2. **事务内零远程调用。** 数据库 `@Transactional` 方法收口在 `AssetIngestTxService` 与 `TransactionTemplate` 短事务块中，只执行本地 MySQL SQL。LLM HTTP 调用（`DeepSeekLlmProvider`）全部放在 `OutboxCompileService` 和 `ProgressiveWikiService` 的事务外编排层。
3. **先写库，提交后再删缓存。** `L0CatalogCache` 采用 Cache-Aside 模式，所有写路径都通过 `TransactionSynchronization.afterCommit()` 在事务提交成功后失效租户缓存，防止未提交脏读把旧数据重新写回缓存。
4. **冷热大文本与高频热度物理拆表。** 目录下钻只扫轻量主表 `asset_node`；`TEXT/MEDIUMTEXT` 拆到 `asset_node_content` 和 `asset_raw_source`；读访问计数拆到 `asset_node_usage_stat` 并由内存 `LongAdder` 每 60 秒批量刷盘，避免读流量触发主表乐观锁冲突。
5. **零业务 JSON 列与无物理外键。** 18 张表全部显式列化业务字段，枚举用 `TINYINT` 编码，软删除 `deleted_at`（0 为有效，毫秒时间戳为已删）参与唯一索引，确保软删后同一 `slug` 或关系边可重建。

## 模块划分：五大业务域与接入守卫

代码按职责切分为接入守卫、五大核心业务域和两个基础设施适配层，类与职责一一对应。

| 模块层级 | 核心类 | 职责与关键边界 |
|---|---|---|
| 接入与横切守卫 | `AssetWikiController`、`McpJsonRpcController`、`AuthContextFilter`、`DataSourceProxyConfig` | 暴露 REST 接口与 12 个 MCP 工具；解析身份写入 `PrincipalContext`；生成 `X-Trace-Id`；全程统计请求 SQL 条数（`/api/v1/wiki/sql-last` 可预览最近 50 条） |
| 权限与消费防线 | `PermissionTreeGuard`、`FreshnessFirewall` | 服务端三层鉴权（租户隔离 → 物化路径前缀继承 → `PermBit` 4 位掩码）；在线读侧按 `STRICT_FRESH / WARN_STALE / INCLUDE_ALL` 过滤并计算权威/新鲜度权重 |
| A. 渐进式读写域 | `ProgressiveWikiService`、`L0CatalogCache`、`UsageStatBuffer` | L0 目录发现（Caffeine 300s ± 30s 抖动缓存）、L1 批量激活（上限 50 节点、固定 4 条 SQL）、L2 按主键下钻、Token 预算内问答与产物回写 |
| B. 入库与编译域 | `AssetIngestTxService`、`OutboxCompileService`、`CompileGroundingValidator` | 幂等写入不可变原文与 Outbox 事件；1.5 秒定时轮询或入库携带 `compileImmediately=true` 时同步触发事务外编译；校验 LLM 输出色值与目标 `slug` 防幻觉；乐观锁落库 |
| C. 品牌鉴定召回域 | `BrandAnchorService`、`AssetIdentifyService`、`AssetSearchService`、`AliasNormalizer` | 在既有资产树上挂品牌锚点（不复制移动节点）；通过别名探针消歧返回 `LOCKED / AMBIGUOUS / UNRESOLVED` 与 90-token 品牌卡；在 `scope` 硬边界内检索（候选上限 2000，预算上限 1500 tokens） |
| D. 冲突与血缘域 | `AssetConflictService`、`StalePropagationService`、`WikiLinkService` | 读取冲突对比上下文并执行 4 种解冲突策略（`SUPERSEDE_PEER` 替代旧版、`KEEP_PEER_ARCHIVE_CURRENT` 归档当前、`COEXIST_EXEMPT` 豁免并存、`EDIT_RAW_AND_RECOMPILE` 修订重编）；有界 5 跳 BFS 血缘级联标 `STALE` 并限速入队自愈；维护手动关系边（`user:*` 跨重编保留） |
| E. 生命周期与巡检域 | `NodeLifecycleService`、`KnowledgeRotPatrolService`、`WikiLintService` | 人工复核（`/verify`）、草稿晋升（`/promote`）、有效期配置；每 15 分钟抢占分布式租约全量 Keyset 分页巡检，计算 0–100 健康分快照 |
| 基础设施适配 | `LlmProviderRouter`、`DeepSeekLlmProvider`、`DeterministicLlmProvider` | 路由 `deepseek` 与 `deterministic` 引擎；未配 Key 且 `strictRemote=false` 时自动降级离线引擎；DeepSeek 内置固定 Schema 前缀（亲和 Prompt Cache）、SSRF 地址校验与指数退避重试 |

MCP 端点 `/mcp` 不是独立服务，而是把上述五大域的 12 个核心操作（`wiki_discover_tree`、`wiki_activate_nodes`、`wiki_execute_read`、`wiki_ingest_raw`、`wiki_progressive_query`、`wiki_run_lint`、`wiki_resolve_conflict`、`wiki_agent_consistency_run`、`wiki_identify_asset`、`wiki_search_assets`、`wiki_health_overview`、`wiki_verify_node`）直接包装为 JSON-RPC 2.0 `tools/call`，并在响应里附带 `_telemetry.sqlCount`。

## 核心交互时序：入库与 Outbox 事务外编译

一次新资产入库（`POST /api/v1/wiki/ingest`）被拆成「本地落盘短事务 → 事务外 LLM 编译与校验 → 乐观锁回写短事务」三段，数据库连接绝不在等待 LLM 响应期间被占用。

{{< fig "diagrams/02-ingest-compile-sequence.svg" "入库与 Outbox 编译时序：两段短事务严格包裹本地 SQL，中间在事务外完成 Peer 净化、LLM 编译与 Grounding 校色" >}}

整个编译链路的关键执行主干如下：

```text
# 阶段 1：短事务 #1（AssetIngestTxService.ingestRawAssetTx）
if raw_source exists by (tenantId, idempotencyKey): return cached_result
check PermBit.WRITE_INGEST on parentPath
insert/lock asset_node (status=PENDING_COMPILE), insert asset_raw_source, insert outbox_event
on afterCommit: evict L0CatalogCache(tenantId)

# 阶段 2：事务外编排（OutboxCompileService.drainPendingBatch）
if not tryClaimOutboxTx(outboxId, version): skip  # 乐观锁防多实例重复消费
peers = loadTenantL0AndL1In2Sqls() -> filterOut(DRAFT_ARTIFACT, EXPIRED, SUPERSEDED, QUARANTINED)
rawResult = llmProvider.compileAsset(rawText, peers)  # 事务外 HTTP 调用
validated = groundingValidator.fixColorAndDropHallucinatedEdges(rawText, rawResult)

# 阶段 3：短事务 #2（AssetIngestTxService.applyCompiledResultTx）
update asset_node with optimistic version + fact_fingerprint; upsert asset_node_content
softDelete compiler:* edges -> batchInsert validated edges  # user:* 手动边保留
if contradiction or fact_fingerprint changed:
    stalePropagation.bfsUpTo5Hops(maxNodes=500) -> mark STALE + enqueue RECOMPILE_STALE
mark outbox DONE; on afterCommit: evict L0CatalogCache(tenantId)
```

这段主干说明了三个防线如何协同生效：第 9 行在把租户内已有存量资产（Peer）喂给编译器做跨文档比对前先做净化，物理剔除未晋升草稿和过期/已替代节点，防止旧错误污染新编译；第 11 行在入库前用原文正则校验品牌主色并丢弃不存在 `slug` 的幻觉边；第 16–17 行只在「事实指纹（`primary_color_hex + 归一化 l1_outline` 的 SHA-256）发生实质变化」或检出冲突时才触发下游 BFS 传播，避免无关润色引发全图级联重编。

手动重编（`POST /api/v1/wiki/nodes/{id}/recompile`）复用同一条 Outbox 通道，但不新增 `asset_raw_source` 版本，直接引用 `latest_raw_id` 重新置为 `PENDING_COMPILE` 并投递事件。若 LLM 调用超时或落库遇乐观锁冲突，`markOutboxFailureTx` 按 `5s × 2^retry` 指数退避，超过 `maxRetries=3` 标记 `FAILED`，原文完好保留，后续可直接调 `/recompile` 重新入队恢复。

## 基本数据流：品牌鉴定缩圈、三级渐进披露与回写闭环

读侧提供两条互补的数据流：面对多品牌模糊指称时走「品牌鉴定 → 子树检索」缩圈；面对明确任务或全局探索时走「L0 → L1 → L2」三级渐进披露。两条路径最终都经过 `FreshnessFirewall` 过滤加权，并把访问热度写入无锁内存缓冲。

{{< fig "diagrams/03-progressive-read-dataflow.svg" "双路径渐进数据流：品牌鉴定先锁定 scope 与 90-token 品牌卡，三级披露按预算逐层加载大文本，回写经上游健康门禁落入隔离草稿层" >}}

读侧与写回闭环包含四个关键机制：

1. **品牌鉴定先缩圈再检索。** `AssetIdentifyService.identify` 用 `AliasNormalizer` 切出探针查 `asset_alias`（权重阈值 ≥ 0.75）。命中唯一品牌或高权重人工精确匹配时返回 `LOCKED`、≤ 90 token 的品牌卡以及硬边界 `asset://brand/{nodeId}`；同名多品牌返回 `AMBIGUOUS` 要求澄清；未命中返回 `UNRESOLVED`，由调用方显式降级到 `asset://tenant` 宽召回。
2. **三级披露把大文本推迟到最后一步。** `discoverTree`（L0）命中 Caffeine 时 0 SQL、未命中 2 SQL；`activateNodes`（L1）无论传 1 个还是 50 个节点，固定执行 4 条 SQL（查 ACL、批量查节点、批量只查 `l1_outline` 不读 `MEDIUMTEXT`、`UNION` 查 1 跳双向边）；`progressiveQuery` 先在内存里按相关度与预算选出 Top 1–2 个节点，再在循环外用单条 `IN` SQL 批量取 L2 全文。
3. **腐化防火墙统一控制准入与排序权重。** `FreshnessFirewall` 在 `STRICT_FRESH` 和 `WARN_STALE` 策略下硬过滤已替代（`SUPERSEDED`）和已隔离（`QUARANTINED`）节点；`STRICT_FRESH` 额外拦截已过期和冲突节点。排序乘数上，`CANONICAL` 加权 `1.15`，`DRAFT_ARTIFACT` 降权 `0.70`，`STALE` 降权 `0.50`，`CONFLICT_DETECTED` 降权 `0.30`，`EXPIRED` 降权 `0.20`。
4. **回写门禁与隔离草稿阻断回声室。** 当 `progressiveQuery` 开启 `commitAsArtifact=true` 或直接调 `POST /api/v1/wiki/artifacts` 时，`commitArtifactTx` 先单条 `IN` 校验所有 `derivedFromSlugs` 上游节点。上游存在冲突、过期或隔离资产时默认抛 `UPSTREAM_UNHEALTHY` 拒绝落库；正常产物一律以 `AuthorityTier.DRAFT_ARTIFACT` 落库并建立 `DERIVED_FROM` 溯源边，既不参与后续编译 Peer 上下文，也必须经人工 `POST /nodes/{id}/promote` 校验上游全绿后才能晋升为 `VERIFIED_DERIVED`。

## 全部 18 张物理表与核心数据模型

从 Flyway `V1` 到 `V5`，系统共演化出 18 张物理表，按业务内聚分为 4 组，全部以 `asset_node.id` 为逻辑枢纽，无物理外键。

{{< fig "diagrams/04-core-er-model.svg" "18 张物理表实体关系全景：以 asset_node 为中心辐射核心内容与图谱边、权限与异步发件箱、品牌召回域及治理巡检域" >}}

| 所属域 | 表名（版本） | 定位与关键字段 |
|---|---|---|
| 核心资产与内容（4 张） | `asset_node` (V1+V5) | 目录树与三态主表：`materialized_path`、`asset_type`、正交三态、`fact_fingerprint`、有效期与 Token 预估 |
| 核心资产与内容 | `asset_node_content` (V1+V5) | 与主表 1:1 大文本拆表：`l1_outline` (`TEXT`)、`l2_compiled_md` (`MEDIUMTEXT`)、`compiled_raw_id`、`prompt_version` |
| 核心资产与内容 | `asset_raw_source` (V1) | 1:N 不可变原文表：`idempotency_key` 唯一键、`content_sha256`、`raw_text` (`MEDIUMTEXT`) |
| 核心资产与内容 | `asset_wiki_link` (V1) | 有向关系图谱边：`source_node_id`、`target_node_id`、`link_type` (1–4)、`created_by` 区分 `user:*` 与 `compiler:*` |
| 权限与异步幂等（3 张） | `asset_acl` (V1) | 子树权限继承：`subject_type` (USER/ROLE)、`grant_path_prefix`、`perm_mask` (1/2/4/8) |
| 权限与异步幂等 | `outbox_event` (V1) | 事务发件箱：`event_type` (`COMPILE_ASSET` / `RECOMPILE_STALE`)、`aggregate_id`、`event_status`、`next_retry_at`、`version` |
| 权限与异步幂等 | `idempotency_record` (V1) | 通用写接口幂等锁：`(tenant_id, operation_code, idempotency_key)` 唯一约束，防产物回写重入 |
| 品牌鉴定召回（6 张） | `asset_brand` (V4) | 品牌实体锚点（PK=`node_id`）：指向资产树节点，`parent_brand_node_id` 支持母子品牌链并防环 |
| 品牌鉴定召回 | `asset_brand_profile` (V4) | 品牌身份卡（PK=`node_id`）：`card_text`（≤ 90 tokens）、`source_hash` 与向量同步元信息 |
| 品牌鉴定召回 | `asset_alias` (V4) | 别名词典：`normalized_alias`、`alias_type` (MANUAL/SEED/LLM/MINED)、`weight`；同名多品牌天然进入 `AMBIGUOUS` |
| 品牌鉴定召回 | `asset_embedding` (V4) | 向量派生预留表：`embedding_kind` (BRAND_CARD/ASSET_L1)、`vector` (`BLOB` float32) |
| 品牌鉴定召回 | `asset_resolution_log`、`asset_resolution_candidate` (V4) | 指称解析审计日志与 Top 5 候选得分明细（显式列化，无 JSON） |
| 治理与防腐巡检（5 张） | `asset_lint_issue` (V1+V5) | 9 类健康工单：`root_cause_node_id`、`propagation_hop` (0–5)、`sla_deadline_at`（冲突超 7 天自动隔离） |
| 治理与防腐巡检 | `asset_wiki_log` (V1) | 只追加演进审计流水账（对应 `log.md`），记录入库、编译、回写、巡检、建边与解冲突 7 类动作 |
| 治理与防腐巡检 | `asset_node_usage_stat` (V5) | 与主表 1:1 热度表：`hit_count_total`、`hit_count_30d`、`last_accessed_at`，供识别 30 天零访问僵尸草稿 |
| 治理与防腐巡检 | `asset_health_snapshot` (V5) | 租户知识健康度快照：`health_score` (0–100) 与新鲜/陈旧/冲突/过期/隔离/漂移分项计数 |
| 治理与防腐巡检 | `patrol_lease` (V5) | 轻量分布式租约表：`lease_key`、`owner_instance`、`lease_until`、`version`，保证多实例定时巡检不重复跑 |

## 核心模型深拆：asset_node、冷热拆表与有向关系边

在 18 张表里，真正决定系统查询性能、权限模型与治理上限的是四个核心模型：`asset_node`、`asset_node_content`、`asset_wiki_link` 和 `asset_acl`。

### 1. asset_node：物化路径树 + 正交三维状态机

`asset_node` 同时承担「统一资产树」和「L0 索引目录」两个角色，用 `materialized_path`（如 `/1/12/45/`）替代递归 CTE，配合复合索引 `idx_tenant_path_del(tenant_id, deleted_at, materialized_path)`，一次前缀匹配就能拉出任意子目录或品牌的整棵子树。

在 V5 之后，除入库即固定的 7 类静态资产形态 `asset_type`（`1:SPACE`、`2:BRAND_SPEC`、`3:CHARACTER`、`4:PRODUCT`、`5:MATERIAL`、`6:WIKI_CONCEPT`、`7:AGENT_ARTIFACT`，其中 `SPACE` 不参与编译和关系边）外，节点运行时状态被显式拆成三个正交维度，避免把「编译失败」「权限高低」和「规范过期」混在一个字段里：

| 状态维度 | 字段名 | 枚举值 | 写入方与核心语义 |
|---|---|---|---|
| 编译技术态 | `compile_status` | `1:PENDING_COMPILE` `2:ACTIVE_VERIFIED` `3:STALE` `4:CONFLICT_DETECTED` | Outbox 编译器、BFS 传播与解冲突服务维护 |
| 权威分层 | `authority_tier` | `1:CANONICAL` `2:VERIFIED_DERIVED` `3:DRAFT_ARTIFACT` `4:SUPERSEDED_ARCHIVE` | 品牌规范默认 `CANONICAL`；Agent 回写强制落 `DRAFT_ARTIFACT`，需人工 `/promote` 晋升 |
| 正交新鲜度 | `freshness_status` | `1:FRESH` `2:DUE_FOR_REVIEW` `3:EXPIRED` `4:SUPERSEDED` `5:QUARANTINED` | 巡检与解冲突维护；冲突超 SLA（默认 7 天）自动转 `QUARANTINED` |

这三套状态通过唯一键 `uk_tenant_slug_del(tenant_id, slug, deleted_at)` 与乐观锁 `version` 协同：任何并发修改（入库追加原文、编译落库、人工复核、解冲突）都必须携带 `expectedVersion`，更新影响行数为 0 时立刻抛 `CONFLICT_VERSION`，由调用方刷新或 Outbox 重试。

### 2. 冷热物理拆表：为什么拆成四张 1:1 / 1:N 表

围绕同一个 `node_id`，系统刻意把数据拆成四张表：`asset_node`（L0 元数据与三态）、`asset_node_content`（L1 大纲与 L2 `MEDIUMTEXT`）、`asset_raw_source`（不可变历史原文）和 `asset_node_usage_stat`（访问热度）。

这样拆表解决三个实际性能问题：

1. **L0 列表扫描零大对象 IO。** 目录发现和范围检索的候选扫描只读 `asset_node`，InnoDB 缓冲池能装下远多于混合宽表的目录行。
2. **L1 激活只投影 `l1_outline`。** `AssetNodeContentMapper.selectL1OutlineByNodeIds` 明确列出非 `MEDIUMTEXT` 字段，即使 L2 正文达到几十 KB，激活层也不会把它从溢出页拉进内存。
3. **读流量不争抢主表行锁。** `UsageStatBuffer` 在读路径只更新内存 `ConcurrentHashMap<Key, LongAdder>`，每 60 秒批量 `UPSERT` 到 `asset_node_usage_stat`，既不增加读接口 SQL 数，也不会让 `asset_node.version` 抖动。

### 3. asset_wiki_link：有向关系图谱与边主权隔离

关系表 `asset_wiki_link` 定义了 4 类有向语义边（`1:REFERENCES`、`2:DERIVED_FROM`、`3:CONTRADICTS`、`4:SUPERSEDES`），并在索引和写入主权上做了两项关键设计：

1. **双索引 + UNION 替代 OR。** 表上分别建了 `idx_link_tenant_source(tenant_id, deleted_at, source_node_id)` 和 `idx_link_tenant_target(tenant_id, deleted_at, target_node_id)`。查一组节点的 1 跳双向边时用 `UNION` 合并两条走索引的查询，避免 `WHERE source_node_id IN (...) OR target_node_id IN (...)` 退化为全表扫描。
2. **人工边与编译器边物理隔离。** 手动添加的边（包括入库时声明的 `initialLinks`）写入 `created_by = 'user:<id>'`，编译器解析的边写入 `created_by = 'compiler:<provider>'`。节点重编时只软删 `compiler:*` 出边，人工维护的关系图谱不会被下次重编冲掉。解冲突时，`SUPERSEDE_PEER` 会软删 `CONTRADICTS` 边、写入 `SUPERSEDES` 边、将旧节点标为 `SUPERSEDED + SUPERSEDED_ARCHIVE`，并可选把下游 `REFERENCES` 边批量迁移到新版节点。

### 4. asset_acl：前缀折叠与四位权限掩码

`asset_acl` 通过 `(subject_type, subject_id, grant_path_prefix, perm_mask)` 表达子树授权。`PermissionTreeGuard.loadSnapshot` 加载当前用户及其所有角色的授权后，会按路径长度排序并折叠被父前缀覆盖的子前缀（已有 `/1/2/` 时丢弃 `/1/2/5/`），减少后续 SQL 里的 `LIKE` 条件数。

四个权限位严格对应读写边界：`1 = DISCOVER_L0_L1`（看目录与大纲）、`2 = READ_L2_RAW`（看完整编译正文与不可变原文）、`4 = WRITE_INGEST`（入库、重编、回写与解冲突）、`8 = ADMIN_LINT`（全量巡检、自愈与品牌锚点登记）。即使在 `progressiveQuery` 里命中了高相关度节点，如果当前身份缺少 `READ_L2_RAW` 位，代码也只注入 L1 大纲而不会越权下钻 L2。

## 演进边界与排障入口

当前实现已经通过四组真实 MySQL 集成测试（`AssetWikiRedlineIntegrationTest`、`BrandRecallIntegrationTest`、`BrandRecallEndToEndTest`、`AntiKnowledgeRotIntegrationTest`），但在向大规模生产演进时有两个已知边界需要心里有数：

1. **单机缓存与向量通道占位。** `L0CatalogCache` 当前是进程内 Caffeine，多实例部署时需要替换为 Redis 或广播失效；`asset_embedding` 表结构已在 V4 就位，但 `AssetIdentifyService` 一期只启用了别名/字面通道，向量召回尚未接入。
2. **健康巡检与旧 Lint 入口并存。** `KnowledgeRotPatrolService` 已实现全量 Keyset 分页巡检（消除截断盲区）和 `0–100` 健康分快照（40% 新鲜度 + 25% 权威占比 + 20% 编译同步率 + 15% 高危工单扣分），但 `WikiLintService.runFullLintScan` 仍保留 500 节点 / 1000 边的轻量扫描上限，大租户巡检应统一走 `/api/v1/wiki/health/patrol`。

线上或本地排查问题时，按顺序查四个位置最快定位根因：

1. **怀疑出现 N+1 或慢查询。** 直接看服务端请求日志里的 `sqlCount`、MCP 响应的 `_telemetry.sqlCount`，或调用 `GET /api/v1/wiki/sql-last` 检查本次请求实际执行的 SQL 列表。
2. **入库后节点长期停在 `PENDING_COMPILE`。** 查 `outbox_event` 表的 `event_status`、`retry_count` 和 `error_msg`，再调 `GET /api/v1/wiki/providers` 确认 DeepSeek Key 或 `strictRemote` 配置。
3. **搜索或问答搜不到已知资产。** 依次核对三层门槛：调用身份对目标路径是否具备 `DISCOVER_L0_L1`、节点是否已被标为 `SUPERSEDED / QUARANTINED`（在 `WARN_STALE` 下默认硬过滤）、以及 `scope` 是否误锁到了其他品牌子树。
4. **产物回写被拒（`UPSTREAM_UNHEALTHY`）。** 检查请求 `derivedFromSlugs` 中是否有处于 `CONFLICT_DETECTED`、`EXPIRED` 或 `QUARANTINED` 的上游节点，先通过 `/nodes/{id}/resolve-conflict` 或 `/nodes/{id}/verify` 修复上游，再重新回写。
