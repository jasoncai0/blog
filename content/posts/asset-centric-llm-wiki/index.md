---
title: "围绕资产的 LLM Wiki 系统是怎么工作的：写入期编译消歧与 L0/L1/L2 渐进式检索"
date: 2026-12-14T15:25:00+08:00
summary: "把多形态业务资产收进物化路径权限树与冷热分离表：写入期靠 Outbox 三段短事务把远程模型调用隔离在数据库锁外，完成事实抽取、双向建边与下游陈旧级联；查询期按 L0 目录、L1 要点、L2 全文三级预算批量深潜，单次渐进检索恒定 6 条 SQL，并把推理产物写回同一棵树。"
tags: ["architecture", "context-engineering", "rag", "lineage"]
---

把原始文档切块塞进向量库，会让 Agent 在每次提问时重复做跨文档拼图，还会把已作废的旧版参数和现行规范一起召回。围绕资产的 LLM Wiki 系统（下称 AssetWiki）把重活前移到写入期：原始资产入库后只读不改，后台编译器对照存量目录提取结构化事实、物化 `L0 / L1 / L2` 三级视图与显式双向图谱边；查询期再沿物化路径权限树按 Token 预算批量展开，并把高价值生成方案写回同一棵树。

这套机制已用 Java 21、Spring Boot 3.4、MyBatis 与 MySQL 9.3 落地为独立服务（48 个源文件、4 组真实 MySQL 集成测试）。下文按数据读写顺序拆解四个问题：为什么放弃切片向量库与纯文件 Wiki 而采用冷热分离的关系型资产树；内容入库后怎么在事务锁外被解析成三级粒度与冲突级联边；查询期怎么在固定 SQL 条数与预算上限内完成检索；以及产物回写与 Lint 巡检怎么阻止知识库腐化。

## 为什么把知识挂在统一资产与权限树上

企业 Agent 消费的输入带有目录归属、角色权限和上下游血缘，把目录拓扑、子树鉴权与三级编译视图收进同一套关系表，才能同时守住上下文成本与多角色隔离边界。

2026 年社区广泛讨论的本地文件型 LLM Wiki（Andrej Karpathy 整理的 `raw/` 只读原件目录 + `schema.md` 编译规则文件 + Agent 持续维护的 `wiki/` 双向链接笔记与 `log.md` 变更账本），解决了传统 RAG 每次提问从零拼碎片、知识不复利的缺陷。但把它直接搬进多角色协作的业务环境（包含品牌视觉规范、IP 角色设定、保密产品配方与外部联名素材包）时，纯文件系统在行级权限隔离、并发写锁与反向血缘查询上会遇到硬瓶颈：

| 对比维度 | 传统切片向量 RAG | 本地文件型 LLM Wiki (Karpathy 路线) | AssetWiki 关系型资产权限树 |
| :--- | :--- | :--- | :--- |
| 入库期工作 | 固定窗口切块 + 算 Embedding | Agent 读 `raw/` 编译 Markdown 与 `[[wikilink]]` | Outbox 异步编译 `L0/L1/L2` 三级列 + 关系边表 |
| 新旧规范冲突 | 无法提前感知，新旧切片同库召回致幻 | 编译期靠 Agent 改写笔记，无并发版本锁 | 编译期产 `CONTRADICTS` 边并级联标下游 `STALE` |
| 多角色权限边界 | Chunk 脱离目录树，细粒度子树鉴权难对齐 | 依赖操作系统目录权限，无多租户子树隔离 | 物化路径左前缀匹配 + 位掩码继承，L0 层直接过滤 |
| 反向血缘与检索成本 | 每次提问全库近似最近邻扫描，无显式血缘 | 查反向链接需扫描全盘 Markdown 文件 | 双向联合索引单次 `UNION`，SQL 条数恒为 `O(1)` |
| 问答结论留存 | 用完即弃，下次同类提问重新拼碎片 | 靠人工或命令行脚本追加回 `wiki/` 目录 | 同链路事务写回 `AGENT_ARTIFACT` 并挂 `DERIVED_FROM` |

把「编译优先」落到关系库时，最容易踩的坑是用一张带 `MEDIUMTEXT` 和 `JSON` 列的大宽表存所有字段。AssetWiki 在表结构上立了三条硬边界：

1. **主表与大文本物理拆表以保护缓冲池。** `asset_node` 只保留物化路径 `materialized_path`（如 `/1/2/5/`）、类型与编译状态 `TINYINT` 枚举、提取出的主色值 `primary_color_hex`、512 字节以内的单句目录摘要 `l0_summary`，以及写入期预先算好的 `token_estimate_l0 / l1 / l2` 三个整型预估列；`TEXT` 级的 `l1_outline` 与 `MEDIUMTEXT` 级的 `l2_compiled_md` 拆进一对一从表 `asset_node_content`，不可变原文独立存进 `asset_raw_source`。高频的 L0 目录扫描只读紧凑窄行，不会把几十 KB 的编译正文页带进 InnoDB Buffer Pool。
2. **显式关系边表替代文本正则与 JSON 数组。** 编译判定出的引用、衍生、冲突与替代关系全部物化为 `asset_wiki_link` 行记录，分别在 `(tenant_id, deleted_at, source_node_id)` 与 `(tenant_id, deleted_at, target_node_id)` 上建联合索引，彻底避开 `JSON_CONTAINS` 全表扫描与前导 `%like` 模糊匹配。
3. **物化路径左前缀承载三层继承鉴权。** 服务端过滤器绑定租户与角色后，`PermissionTreeGuard` 按 `node.materializedPath.startsWith(grantPathPrefix)` 计算有效权限位掩码（`1=发现 L0/L1`、`2=读 L2 与原文`、`4=写入库`、`8=巡检管理`）。实测同一租户 8 个种子节点（3 个空间目录 + 5 个业务资产）下，拥有根路径 `/` 权限的品牌主理人可见全部 8 个节点；仅授权 `/1/3/` 子目录的外包视觉设计师在 L0 目录查询时直接收敛为 4 个节点（1 个开放目录 + 3 个公开素材），内部核心区的保密配方连标题都不会暴露。

{{< fig "diagrams/01-storage-anatomy.svg" "单节点在四张关系表中的冷热物理拆分：左区按物化路径前缀继承权限位掩码，中区将 L0 窄目录、L1/L2 编译文本与只读原文物理隔离，右区以双索引边表承载双向血缘" >}}

## 内容是怎么被解析的：事务外编译与冲突级联

内容解析在 AssetWiki 里是一次在数据库事务锁之外执行的「结构化事实抽取 + 存量实体对齐 + 同类参数消歧」，请求入库与后台编译共拆成三段毫秒级本地短事务，把耗时的远程模型调用彻底隔离在数据库锁外。

一次 DeepSeek JSON 生成通常耗时 2 秒到 6 秒；如果放在 `@Transactional` 方法内同步等待，几十个并发入库就会占满 HikariCP 连接池并拖垮整库。系统把请求线程的入库短事务（`Tx-Ingest`）与后台消费者的两段短事务（`Tx-Claim` 抢占、`Tx-ApplyCompile` 归并）解耦成五步流水线：

1. **入库短事务只落只读原文与本地待处理消息。** `AssetIngestTxService.ingestRawAssetTx` 先查 `(tenant_id, idempotency_key)` 唯一索引拦截重复提交，接着向 `asset_raw_source` 写入 SHA-256 校验值与不可变原文，将目标 `asset_node` 乐观锁更新为 `PENDING_COMPILE`，并在同一本地事务内向 `outbox_event` 插入一条状态为 `0` 的编译事件（`event_status` 枚举：`0=待处理`、`1=处理中`、`2=已完成`、`3=重试耗尽失败`）及 `asset_wiki_log` 审计行，提交耗时小于 10 毫秒。
2. **后台消费者抢占消息后在事务外装载对等目录。** `OutboxCompileService` 先跑一段持锁小于 5 毫秒的 `Tx-Claim` 短事务（`WHERE id = ? AND event_status = 0 AND version = ?` 将状态置为 `1`），提交后立即释放事务连接；随后在无事务状态下执行 4 条固定读 SQL：按主键读取当前 `asset_node` 与只读 `asset_raw_source` 各 1 条，再批量读取租户存量 L0 目录与候选对等节点的 `l1_outline` 核心事实清单（不拉 L2 大字段）各 1 条，组装成 `WikiCompileContext`。当前 `selectTenantCatalogKeyset(tenantId, 0, 200)` 只取按 id 升序的前 200 个节点（跳过目录节点），没有按同父目录或同 `asset_type` 预过滤；节点规模超过 200 后，同类型规范可能落在窗口外，扩展候选查询时需要补上同父目录与同类型优先过滤。
3. **固定 Schema 前缀驱动模型单次产出三级视图与四类边。** 大模型推理服务按首段连续完全一致的 Token 序列复用服务端 KV 缓存；`DeepSeekLlmProvider` 把定义编译契约的 `STATIC_WIKI_SCHEMA_PROMPT` 固定放在 `system` 首条消息，使连续编译请求稳定命中 DeepSeek 的 `prompt_cache_hit_tokens`。模型单次返回严格 JSON：120 字以内的 `l0Summary`、提取出的 `primaryColorHex`（如 `#00C896`）、3 至 5 条可核验约束组成的 `l1Outline`、带 `[[slug]]` 双向锚点的 `l2CompiledMd`，以及类型属于 `REFERENCES`、`DERIVED_FROM`、`CONTRADICTS`、`SUPERSEDES` 之一的边列表。未配置外部 API Key 时，`LlmProviderRouter` 自动回退至本地确定性解析器，按正则色值提取与 `[[slug]]` 词法匹配执行同构编译。
4. **同类资产参数矛盾自动触发下游血缘陈旧级联。** 当新入库的《品牌视觉规范 v2》提取出主色 `#00C896`，而存量同为 `BRAND_SPEC` 类型的《品牌视觉规范 v1》主色为 `#0044CC` 时，解析器产出指向 v1 的 `CONTRADICTS` 边与冲突说明。在落库短事务 `Tx-ApplyCompile` 中，系统把 v2 状态置为 `CONFLICT_DETECTED` 并生成高优 `FACT_CONTRADICTION` 告警单；同时用 1 条 `UNION` 边查询找出所有反向引用了 v1 的下游节点（如《2026 春季主力瓶标素材包》），通过单条批量 `UPDATE ... WHERE id IN (...)` 把这些下游素材统一降级为 `STALE`（上游规范已变待重编），同步批量插入 `UPSTREAM_STALE` 告警单。
5. **乐观锁防并发覆写并在提交后失效目录缓存。** `Tx-ApplyCompile` 更新节点时强制校验 `WHERE tenant_id = ? AND id = ? AND version = ?` 并将 `event_status` 推进为 `2`；若编译期间该节点又收到了更新版原文，`version` 已递增，旧编译结果直接中止回滚而不覆盖新状态。`L0CatalogCache` 的淘汰动作注册在 `TransactionSynchronization.afterCommit` 回调上，数据库提交成功后才删缓存，防止并发读把旧目录重新回填。

```text
# 后台消费者阶段 1：短事务抢占（持锁 < 5ms）
tx.begin()
claimed = outbox.claimStatus0To1(event.id, event.version)
tx.commit()
if not claimed: return

# 后台消费者阶段 2：无事务锁读上下文并调用远程模型（耗时 2s ~ 6s，0 DB 锁）
node, raw = db.readNodeAndRawById(event.aggregateId, event.payloadRefId)
peers = db.batchReadCatalogL0AndPeerL1(event.tenantId, node.assetType)
compiled = llmRouter.compileWithStaticSchemaPrefix(node, raw, peers)

# 后台消费者阶段 3：乐观锁原子归并 + 反向血缘级联标 STALE + 提交后删缓存
tx.begin()
db.updateNodeWithOptimisticVersion(node.id, node.version, compiled) # version 失配即回滚
db.upsertSeparatedContentAndBatchReplaceLinks(node.id, compiled)
if compiled.hasContradictsOrSupersedes():
    dependents = db.findIncomingReferencers(compiled.conflictedTargetIds)
    db.batchMarkNodesStaleAndInsertLintIssues(dependents)
outbox.markDoneStatus2(event.id)
tx.afterCommit(() -> l0Cache.evictTenant(event.tenantId))
tx.commit()
```

这段伪代码说明耗时 2 秒到 6 秒的 `compileWithStaticSchemaPrefix` 完全悬空在后台两段本地短事务之外，而阶段 3 首行的 `node.version` 乐观锁守住了并发重入库时的版本单调性不变式。

{{< fig "diagrams/02-parse-compile-sequence.svg" "内容入库解析与冲突级联时序：请求线程 Tx-Ingest 短事务落原文与待处理消息，后台线程在事务锁外调 DeepSeek 解析三级视图，再由 Tx-ApplyCompile 乐观锁写回并沿反向边把下游春季瓶标级联标为 STALE" >}}

## 主色冲突是怎么判出来的：#11 与 #5 的完整链路

同租户、同 `asset_type` 的两条品牌规范在编译期比较主色字段。两边主色都有值且不相等时，新节点向存量节点写一条 `CONTRADICTS` 边；存量节点保持原状态，新节点转为 `CONFLICT_DETECTED`。

本文的节点 ID 来自一次已经执行过多次入库演练的本地演示库，全新 seed 重新演练时编号会不同。演示库里，`#5 brand-spec-v1` 位于 `/1/2/5/`，`asset_type=2`（`BRAND_SPEC`），主色 `#0044CC`，状态 `ACTIVE_VERIFIED`；`#11 brand-spec-v2` 位于 `/1/3/11/`，同一类型，主色 `#00C896`。注入 v2 的原文写了“全面替代旧版 [[brand-spec-v1]] 的深海星蓝”。

{{< fig "diagrams/05-color-conflict-11-5.svg" "同租户同类型的两条品牌规范在主色字段上比较，命中后写出 #11 指向 #5 的 CONTRADICTS 边，并把 #5 的下游引用标为 STALE" >}}

冲突经过四步产生：

1. **摄入阶段把新节点的事实字段写进只读记录。** `#11` 的原文入库时按请求记为 `asset_type=2`（`BRAND_SPEC`），编译器从原文提取第一个十六进制色值 `#00C896`，并向 Outbox 投递编译事件。
2. **编译阶段装载同租户候选目录。** `OutboxCompileService.compileClaimedEvent` 调用 `selectTenantCatalogKeyset(tenantId, 0, 200)`，把前 200 个节点的 `slug`、标题、类型与主色装进 peer 摘要，`#5` 的 `#0044CC` 因此进入比较列表。
3. **判定条件命中时追加边草稿并直接跳过普通关联。** `DeterministicLlmProvider.compileAsset` 检查四个条件：`extractedHex` 非空、`peer.primaryColorHex` 非空、两个值忽略大小写后不相等、`context.assetType().equals(peer.assetType())`。对 `#11` 来说，`#5` 四条全部满足，解析器写出 `relationNote="主色定义冲突: #00C896 vs #0044CC"`，并把 `targetSlug=brand-spec-v1`、`linkType=CONTRADICTS` 的边草稿放进结果。随后代码执行 `continue`，所以这条边不会同时落成 `SUPERSEDES`，即使 v2 的标题和正文都带“替代旧版”。
4. **归并事务写状态、边与问题单，再沿入边标陈旧。** `applyCompiledResultTx` 把 `#11` 置为 `CONFLICT_DETECTED`，软删旧出边后插入 `source=11, target=5, link_type=3`；同一事务写一条 `FACT_CONTRADICTION` 问题单，`primary_node_id=11`、`related_node_id=5`、`severity=1`。接着按 `#5` 的入边找出除 `#11` 外的下游节点，当前库中是 `#6`、`#7`、`#8`、`#10`，把它们统一置为 `STALE`，并各写一条 `UPSTREAM_STALE` 问题单。

当前实现把同类型参数矛盾放在版本升级之前：新旧规范主色不一致时，系统不自动认定新版生效，而是保留 `CONTRADICTS` 边和告警。下游节点被标为 `STALE` 表示它依赖的 `#5` 需要确认；排查时先查 `#5` 的冲突边与 `FACT_CONTRADICTION` 问题单，再查下游自己的 `UPSTREAM_STALE` 单。

这条链路有两个边界：

1. **比对不依赖正文里的 Wikilink。** 正文没有出现 `[[brand-spec-v1]]`，只要同类型存量节点的主色不同，同样会生成 `CONTRADICTS`。命中冲突后代码直接 `continue`，正文里的这个 Wikilink 不会额外落成 `REFERENCES` 边。
2. **方向固定为新节点指向旧节点，旧节点不降级。** 冲突落在 `#11` 上，`#5` 仍保持 `ACTIVE_VERIFIED`。下游 `STALE` 由 `#5` 的入边触发，与正文里的普通引用分别记账。

上述四条比对条件对应本地确定性解析器 `DeterministicLlmProvider`；配置 API Key 后，`DeepSeekLlmProvider` 通过编译契约提示词要求模型在关键参数冲突时返回 `CONTRADICTS` 边，落库与下游传播仍走同一个 `applyCompiledResultTx`。

当前实现只取租户目录前 200 个候选节点，主色只取原文里的第一个十六进制值；节点规模超过这个窗口或原文含多个色值时，判定结果受遍历范围与提取规则约束。

## 节点 #6 为什么显示“上游变更待重编”

节点 `#6` 是《星河气泡水保密风味配方档案 (内部绝密)》，`slug=secret-formula-2026`，`asset_type=4`（`PRODUCT`）。它的原文只有一句视觉关联：“关联视觉：量产装遵循 [[brand-spec-v1]] 深海星蓝主色调。” 编译后它在 `asset_wiki_link` 里有一条 `source=6, target=5, link_type=1 (REFERENCES)` 的边，状态原本是 `ACTIVE_VERIFIED`。`#11` 与 `#5` 的主色冲突之后，`#6` 变成 `STALE`。

`#6` 的状态由 `applyCompiledResultTx` 的冲突目标集合触发。`#11` 产出 `CONTRADICTS(11→5)` 后，`#5` 被放进 `conflictedOrSupersededTargetIds`；随后按这个集合查询有效边，查询最多取 500 条，筛出 `target` 是 `#5`、`source` 不是 `#11` 且 `source` 不在目标集合里的节点。`#6` 正好符合，所以被批量更新为 `compile_status=3`，同时新增一条 `UPSTREAM_STALE` 问题单：`primary_node_id=6`、`related_node_id=11`、`severity=2`。这一步不改 `#6` 的原文、L0、L1、L2，也不删除 `6→5` 的 `REFERENCES` 边。边数超过 500 条时，后面的直接引用者会落在这一批之外。

{{< fig "diagrams/06-upstream-stale-node6.svg" "节点 #6 引用 #5 的边在 #11 与 #5 主色冲突后被一跳传播命中：节点被标为 STALE 并生成 UPSTREAM_STALE 问题单，后续消解问题单和重新入库产生不同结果" >}}

这条链路有三个容易混的点：

1. **`#6` 自己没有冲突边。** 冲突边是 `#11→#5`，`#6` 只是 `#5` 的入边来源。因此 `#6` 不会被置为 `CONFLICT_DETECTED`，也没有新的 `CONTRADICTS` 边。
2. **标记只走一跳。** 代码只查直接指向冲突或替代目标的边，不递归查 `#6` 的入边。另一个只引用 `#6` 的节点不会在这次传递里被置为 `STALE`，它只有在直接指向冲突目标时才会被命中。
3. **问题单和节点状态分开维护。** `resolveIssue` 只把 `asset_lint_issue.issue_status` 改成 `2`，不会改 `asset_node.compile_status`。消解 `#6` 的 `UPSTREAM_STALE` 问题单后，节点仍是 `STALE`，需要重新编译才会转出去。

当前代码里没有扫描 `STALE` 节点并自动投递编译事件的定时任务，Outbox 也不为陈旧标记创建事件，`STALE` 只是节点上的等待状态。重编入口是再次对同一个 `slug` 调用入库：`ingestRawAssetTx` 按 slug 找到 `#6`，校验写权限，插入新原始资料，`markPendingCompileWithVersion` 把状态改回 `PENDING_COMPILE`，再写一条 `COMPILE_ASSET` Outbox 事件。后台消费者编译后，`applyCompiledResultTx` 按新原文更新节点与正文、替换出边，再关闭 `#6` 的旧问题单。调用时必须换新的幂等键，否则会被原有幂等记录直接返回，不会产生新事件。

重编译只处理 `#6` 自己的原文和关系，不会自动把 `[[brand-spec-v1]]` 换成 `[[brand-spec-v2]]`。如果原文没改，按本地确定性解析器，`#6` 是 `PRODUCT` 且原文没有十六进制色值，自身不会触发主色冲突，会回到 `ACTIVE_VERIFIED`。同一次重编还会关闭旧的 `UPSTREAM_STALE` 单，并且不会因为 `#6` 自身重编产生新的陈旧单；结果就是节点恢复 `ACTIVE_VERIFIED`、告警消失、`6→5` 边仍在，但内容还是 v1。排查时先确认应该采用哪一版规范，再更新原文并重新入库。只消解问题单，或只重编而不改内容，都不等于 `#6` 已经跟上 `#11`。

检索侧也不按 `STALE` 过滤节点。`progressiveQuery` 仍可能把 `#6` 的 L1 或 L2 装进预算内上下文，并在切片中标出 `STALE`；`ACTIVE_VERIFIED` 有 15 分状态加分，`STALE` 没有加分，但相关度足够时仍会入选。`progressiveQuery` 还会读取租户前 50 条开放问题单，按 `primary_node_id` 或 `related_node_id` 命中 Top-5 后放进 `governanceAlerts`；问题单关闭后，由问题单带来的这条告警会消失，但节点状态不会跟着改变。`CONTRADICTS` 边自身的告警从 `relatedLinks` 读取，不随问题单状态关闭。

## 内容是怎么被检索的：三级渐进加载与恒定 SQL 预算

检索期放弃把全部文档切块做近似最近邻召回，改为按 `Discovery (L0) -> Activation (L1) -> Execution (L2)` 三阶段在 `tokenBudget` 预算内批量深潜，所有循环外部化为单次 `IN` 查询，单次检索执行的 SQL 条数严格恒定为 `O(1)`。

系统对外同时提供两类调用形态：一类是通过 REST 或 `/mcp` JSON-RPC 暴露的三个单步原子操作（`discover`、`activate`、`execute`），供外部 Agent 自主逐层探索；另一类是服务端一站式编排接口 `POST /api/v1/wiki/query`（对应 MCP 工具 `wiki_progressive_query`），在一次调用内串联完三级收窄：

1. **L0 目录定向（Discovery）用窄表与缓存滤掉八成背景噪音。** `L0CatalogCache` 以 `tenantId:principalKey` 为键，把角色权限快照 `GrantSnapshot` 与可见 `asset_node` 窄行列表一起缓存，并叠加 `300s ± 30s` 随机抖动 TTL。缓存命中时执行 `0` 条 SQL；未命中时，全空间角色按主键 Keyset 游标（`WHERE tenant_id = ? AND deleted_at = 0 AND id > ? ORDER BY id ASC LIMIT 200`）单页扫描，子目录角色对去重收敛后的授权路径做左前缀匹配 `UNION` 查询（`materialized_path LIKE '/1/3/%'`），固定执行 `2` 条 SQL（1 查 `asset_acl` + 1 查 `asset_node`）。实测 8 个种子节点（3 个目录节点共 36 tokens + 5 个业务资产全量 L2 共 1289 tokens = 总计 1325 tokens）下，L0 目录仅 240 tokens，首步省掉 81.9% 上下文开销。在 `query` 编排中，引擎综合问题双字切分（Bigram）重合度、Slug 词元与资产类型先验分排出前 5 名业务节点；对处于 `CONFLICT_DETECTED` 状态的节点额外加 18 分，目的是把发生争议的新版规范连同它的冲突告警单一起推到台前显式拦截，避免模型在只看到旧版规范的情况下静默沿用旧色值。
2. **L1 批量激活（Activation）物理跳过大文本列并拉出一跳图谱。** 单步 `activate` 接口接收最多 50 个候选节点 ID，依次执行 `4` 条固定语句：第 1 条查 `asset_acl` 权限项，第 2 条按 `id IN (...)` 批量取 `asset_node` 校验子树访问权，第 3 条查 `asset_node_content` 但显式只投影 `l1_outline` 等元数据列（在磁盘与网络 IO 层物理跳过 `MEDIUMTEXT` 类型的 `l2_compiled_md`），第 4 条用 `source_node_id IN (...) UNION target_node_id IN (...)` 同时命中出边与入边两个联合索引取出双向一跳边。在 MySQL 9.3 上用 `datasource-proxy` 实测，传入 1 个节点与传入 50 个节点执行的 SQL 均为 `4` 条。
3. **L2 预算门控深潜（Execution）先在内存定配额再单次批量取全文。** 单步 `execute` 接口用于人工或 Agent 查看单节点完整编译页与原件（查 ACL、节点、L2 全文、双向边共 `4` 条 SQL，带 `includeRaw=true` 读只读原文时为 `5` 条 SQL）。而在一站式 `query` 编排中，引擎绝不在 `for` 循环里逐个调主键查询：它先根据 `asset_node` 上预存的 `token_estimate_l2` 在内存里预筛出同时满足「排名前 2」「具备 `PermBit.READ_L2_RAW` 权限」「预算余量 `>= estL2 + 80`」的节点 ID 列表，循环外用 `1` 条 `selectFullByNodeIds` 批量 `IN` 语句一次性取回 L2 正文，装配时再按实测 Token 数二次复核余额（若预估偏小超出剩余预算则自动退回使用已加载的 L1 要点）。整条 `query` 检索阶段固定执行 `6` 条读 SQL（1 查 ACL + 1 查可见 L0 + 1 批量查 Top-5 L1 + 1 用 `UNION` 查双向边 + 1 查租户未消解 `asset_lint_issue` + 1 批量 `IN` 查 Top-2 L2 正文）。实测在 `tokenBudget = 1400` 下对 5 个业务资产（全量 L2 共 1289 tokens）提问，前 2 名晋升 L2（587 tokens）、后 3 名维持 L1（271 tokens），实注 858 tokens；当业务资产扩至 50 个（全量 L2 约 13500 tokens）时，读库 SQL 依然是 `6` 条，注入总量封顶在 1400 tokens 以内，节省超过 89% 的上下文成本。

```text
ranked = scoreAndSortVisibleL0(question, visibleNodes)    # 冲突节点连同告警一并上浮显式提示
topIds = ranked.take(5).ids()
l1Map  = db.selectL1OutlineByNodeIds(tenantId, topIds)    # 物理跳过 MEDIUMTEXT l2_compiled_md
alerts = mergeOpenLintIssuesAndContradictEdges(tenantId, topIds)

# 先在内存按预估列圈定 L2 名单，循环外 1 条批量 IN 取回，严禁循环内查库
l2Ids  = planTop2L2TargetsWithinBudget(ranked.take(5), guard, tokenBudget)
l2Map  = db.selectFullL2ByNodeIds(tenantId, l2Ids)        # 单次批量 IN 查询

remaining = tokenBudget
for node in ranked.take(5):
    if l2Map.has(node.id) and remaining >= tokens(l2Map.get(node.id)):
        remaining -= tokens(l2Map.get(node.id))
        slices.add("L2", node, l2Map.get(node.id))
    elif remaining >= tokens(l1Map.get(node.id)):
        remaining -= tokens(l1Map.get(node.id))
        slices.add("L1", node, l1Map.get(node.id))
answer = llmRouter.answerOutsideTx(question, slices, alerts)
```

这段伪代码说明 L2 深潜名单的计算与数据库 IO 完全分离，`db.selectFullL2ByNodeIds` 在循环外一次往返完成，二次实测 `remaining >= tokens(...)` 守卫则兜住了预估 Token 偏小时绝不越过 `tokenBudget` 硬上限的不变式。

{{< fig "diagrams/03-progressive-query-sequence.svg" "三级渐进检索与产物回写时序：先扫可见 L0 目录打分取 Top-5，批量拉取 L1 要点与冲突告警，循环外单次批量取 Top-2 节点 L2 全文，事务外调 DeepSeek 生成方案后再回写为 AGENT_ARTIFACT" >}}

下表汇总了 `AssetWikiRedlineIntegrationTest` 在真实 MySQL 9.3 上分别向空间灌入 1 个与 50 个业务资产节点时，由 `datasource-proxy` 实测断言的 SQL 条数：

| 调用接口与测试条件 | 存量 1 资产实测 SQL | 存量 50 资产实测 SQL | 关键 SQL 组成与索引特征 | 上下文注入规模 |
| :--- | :--- | :--- | :--- | :--- |
| `discover` (L0 缓存命中) | 0 条 | 0 条 | 直接返回内存 `GrantSnapshot + L0` 快照 | 仅目录元数据与单句摘要 |
| `discover` (L0 缓存未命中) | 2 条 | 2 条 | 1 查 `asset_acl` + 1 查 `asset_node` 窄表 | 8 节点实测 240 tok（省 81.9%） |
| `activate` (批量激活全部业务节点) | 4 条 (传 1 个 ID) | 4 条 (传 50 个 ID) | 1 查 ACL + 1 查节点 + 1 投影 `l1_outline` + 1 `UNION` 边 | 仅加载每节点 3~5 条核心事实 |
| `execute` (单节点深潜，`includeRaw=true`) | 5 条 | 5 条 | 1 查 ACL + 1 查节点 + 1 查 L2 + 1 查边 + 1 查 `raw_source` | 单节点完整编译页与只读原件 |
| `query` (一站式渐进检索，不回写) | 6 条 | 6 条 | ACL + L0 + Top-5 L1 + 双向边 + Lint 单 + 批量 `IN` 取 L2 | 严格卡在 `tokenBudget` 上限内 |

## 产物复利回写与 Lint 巡检闭环

问答结束如果直接丢弃推理结果，下次遇到同类任务还得重新下钻；把经过上下文约束与冲突提示校验的产出写回资产树，再配合周期性 Lint 图谱巡检，知识库才会形成正反馈复利。

当检索请求开启 `commitAsArtifact = true`（或显式调用 `POST /api/v1/wiki/artifacts`）时，`commitArtifactTx` 先校验目标目录 `WRITE_INGEST` 权限与 `(tenant_id, operation_code, idempotency_key)` 幂等唯一键，再把模型输出写为一个类型为 `AGENT_ARTIFACT` 的新节点，并将三层视图拆开填充：`l0_summary` 截取正文首条非标题结论（控制在 120 字内），`l1_outline` 组装产物标题、上游引用 Slug 清单与核心摘要三行结构化索引，`l2_compiled_md` 保存完整方案正文。随后事务直接利用 `uk_tenant_slug_del (tenant_id, slug, deleted_at)` 联合唯一索引执行 1 条 `WHERE tenant_id = ? AND deleted_at = 0 AND slug IN (...)` 精确查出上游节点 ID，批量插入 `DERIVED_FROM` 血缘边并在 `afterCommit` 淘汰 L0 缓存。下一轮同类任务在 L0 或 L1 阶段即可用几十个 Token 命中该产物；若需对回写产物再做跨资产参数核验，也可将其投递进同一条 `outbox_event` 编译队列复检。

为防止长期运行后出现无人引用的废稿或指向已归档节点的死链，`WikiLintService.runFullLintScan` 用 2 条有界批量查询把租户内的活跃节点与活跃边读入应用内存做一次图遍历，并汇总四类劣化信号。其中断链与孤儿节点由巡检批量刷新问题单，事实冲突与上游陈旧单在编译、归并事务内生成：

1. **编译期参数比对拦截同类型事实冲突（`FACT_CONTRADICTION`）。** 新旧同类型规范的关键参数出现矛盾时（当前确定性解析器比对主色），归并事务立即落下冲突边与问题单，检索时把冲突双方与差异说明置顶送入提示词告警栏。
2. **反向引用边追踪下游陈旧资产（`UPSTREAM_STALE`）。** 上游品牌规范或角色设定发生冲突或被 `SUPERSEDES` 替代时，编译归并事务顺着入边索引批量把依赖它的海报、包装素材降级为 `STALE` 并写 `UPSTREAM_STALE` 单；Lint 巡检在健康报告中汇总这些未消解单，提示优先重编译相关资产。
3. **图遍历巡检识别指向归档节点的断链（`BROKEN_LINK`）。** 扫描发现 `asset_wiki_link` 的 `target_node_id` 已被软删除归档（`deleted_at > 0`）时批量生成警告单，提示清理悬挂引用。
4. **零出入边度数检测清理孤儿资产（`ORPHAN_ASSET`）。** 非目录节点既无正向出边、也无反向被引用入边（如演示库中遗留的旧版展架尺寸备忘）时自动标出，交由空间主理人补齐关联或归档下线。

{{< fig "diagrams/04-lifecycle-feedback-loop.svg" "节点编译状态机与双闭环治理：编译产物在验证、冲突、陈旧与归档间按确定条件迁移，高价值问答回写为 AGENT_ARTIFACT 重新汇入 L0 目录，Lint 巡检用 2 条批量 SQL 兜底断链与孤儿节点" >}}

## 线上排障与方案边界

这套以关系库和异步编译为核心的架构在换取强权限隔离、恒定 SQL 条数与显式冲突血缘的同时，也有明确的排障顺序与适用边界：

1. **新资产入库后长期停在 `PENDING_COMPILE` 先查 `outbox_event`。** 执行 `SELECT id, event_status, retry_count, next_retry_at, error_msg FROM outbox_event WHERE aggregate_id = ?`：若 `event_status = 3`（重试耗尽失败）且 `error_msg` 提示 `DeepSeek API rejected` 或连接超时，检查 `DEEPSEEK_API_KEY` 与外网连通性，修复后执行 `UPDATE outbox_event SET event_status = 0, retry_count = 0 WHERE id = ?` 即可无损重放，只读表 `asset_raw_source` 始终保留完整原始输入。
2. **接口日志 `sqlCount` 随节点数上涨时先打印 `SqlCountHolder` 拦截列表。** 正常情况下 `AuthContextFilter` 记录的 `sqlCount` 在 `discover` 为 `0` 或 `2`、在 `activate` 恒为 `4`、在 `query`（不回写）恒为 `6`；一旦随数据量增长，直接在集成测试里读取 `SqlCountHolder.getQueries()`，检查是否有新增代码在 `for` 循环内调用了单行查询 Mapper。
3. **角色切换后仍看到旧目录或新回写产物未展示时核查 `afterCommit` 淘汰。** 所有写 `asset_node` 或 `asset_acl` 的事务方法都必须调用 `l0CatalogCache.invalidateTenantAfterCommit(tenantId)`；若绕过应用直接在 MySQL 客户端手工改了表数据，请求 `discover` 时传 `bypassCache=true` 即可强制穿透刷新。
4. **接入真实大模型编译前需对齐写入频率与异步可见窗口。** 单次远程 JSON 编译耗时约 2 秒到 6 秒，适合分钟级或秒级更新的品牌资产、设计规范、产品档案与技术文档；每秒上万条的实时埋点流水应先进 ClickHouse 聚合，再把阶段性结论作为摘要资产入库。
5. **跨千级节点的无字面重合提问需在 L0 层挂载短摘要向量粗排。** 当前 L0 目录定向使用单页 200 节点的双字切分与词元打分，在几百个资产的中型团队空间内零外部依赖即可跑通；当单租户可见节点超过上千个且提问与标题完全属于跨语言或纯同义词映射时，可在 `asset_node` 旁挂一张仅索引 `l0_summary` 短向量的粗排表召回 Top-30，再无缝衔接现有的 L1 批量激活与 L2 预算深潜链路。

在本机验证整套工程（位于工作区 `asset-llm-wiki` 目录）只需确保本机 MySQL 8.0+ / 9.x 已创建 `asset_llm_wiki` 与 `asset_llm_wiki_test` 两个空库，先执行 `mvn test` 跑通 1 节点与 50 节点恒定 `2 / 4 / 6` 条 SQL 断言及冲突级联集成测试（约 8 秒），再执行 `mvn spring-boot:run`（可选配环境变量 `DEEPSEEK_API_KEY`）并打开 `http://127.0.0.1:18080`，即可在控制台实时切换角色权限视角、一键注入 v2 规范触发色值冲突并核对每次交互顶栏显示的真实 SQL 条数。
