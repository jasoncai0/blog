---
title: "资产库的鉴定式召回：先找品牌，再按 scope 展开"
date: 2026-12-17T15:40:00+08:00
summary: "品牌数量增长后，把子牌目录全量注入上下文会吃掉大半个窗口。asset-llm-wiki 的做法是把品牌解析拆成离线品牌卡/别名/向量与在线鉴定门禁：查询先锁定一个品牌，再用 scope 只搜该品牌下的少量资产。"
description: "解释资产库如何避免品牌目录注入上下文：品牌锚点、别名与向量通道、原始分数门禁、token 预算与 ACL 预过滤的完整链路。"
tags: ["architecture", "context-engineering", "rag", "agent"]
---

品牌资产库的上下文成本，不应该随品牌数量线性增长。做法是把「展开目录」换成「鉴定品牌」：模型先拿用户指称找到品牌，只收一张约 90 token 的品牌卡；确定品牌后，再用 `asset://brand/{nodeId}` 这个 scope 搜品牌内资产。目录始终留在库里，不常驻上下文。

现有 Wiki 把一个资产节点编译成三层：L0 是一句摘要，L1 是结构化要点，L2 是原文。单次检索只带 L0/L1，L2 仍需显式调用 `wiki_execute_read`。scope 是本次检索的范围 URI：`asset://tenant`、`asset://brand/{nodeId}` 或 `asset://node/{nodeId}`；它由调用方在后续调用里原样传回，不写入系统提示。

这套方案落在现有渐进层之上，不改 Wiki 的编译契约。P1 已落地别名鉴定和 scope 搜索；P2 接 embedding、Outbox 消费和存量回填；P3 做评测与向量门禁校准。下面按「问题 → 类目怎么构造 → 离线建什么 → 在线怎么走 → 上下文怎么省」拆开。

## 目录全量注入会吃掉多少上下文

按设计估算，1000 个品牌、每个品牌 10 token 的 L0，就是约 10k token。这还没计算品牌下的产品、规范和物料。把整棵子树展进系统提示，模型每轮都在读与当前任务无关的目录；目录一旦变化，前缀缓存也会失效。

真正需要进入上下文的是当前问题的答案材料。品牌目录只是索引，索引不该和正文一起反复注入。

## 固定业务域类目不适合做召回主键

把品牌挂到电商、广告、影视这类业务域下面，看起来能分层折叠，但要处理四个问题：

1. 一个品牌可能同时服务电商、广告和影视，单一类目挂载会错分。
2. 租户的数据天然倾斜，某个类目下可能挤了几百个品牌，折叠目录并没有减少定位成本。
3. 用户通常直接说品牌名或产品名，不会先说「我在电商域」。
4. 类目树需要持续人工维护，租户越多，维护越贵。

{{< fig "diagrams/03-brand-anchor.svg" "固定业务域 facet 只做过滤；品牌锚点沿 materialized_path 归属，子牌用独立锚点覆盖父牌" >}}

所以类目拆成两层：

- **固定 facet** 只负责过滤和统计，值来自已有字段 `asset_type`、`compile_status`、`primary_color_hex`，不新造人工类目树。
- **动态品牌层** 负责定位。`asset_brand` 表把某个节点登记为品牌锚点，`parent_brand_node_id` 表达父子牌。一个节点归属于它沿 `materialized_path` 向上遇到的第一个 ACTIVE 锚点；子牌是另一个锚点，因此子牌资产覆盖父牌。

锚点通常是 SPACE，也可以是 `BRAND_SPEC` 或任何承载品牌的容器节点。设计不按 `asset_type` 猜品牌：本仓库种子里的根 SPACE 是「星河饮品品牌资产空间」，子节点里的 `BRAND_SPEC` 只是一份视觉规范，二者不是同一个概念。

品牌卡就是这个动态类目的描述。它由固定模板生成，不包含时间戳、随机 ID 或用户 query，所以同一输入每次返回的文本稳定。一个品牌下的资产超过约 200 个时，只在检索展示时按资产向量临时分组，不持久化成新的类目树。

## 方案总览

在线解析和离线索引是两条链：

{{< fig "diagrams/01-architecture.svg" "在线解析层负责鉴定品牌和按 scope 取数；离线 Outbox 负责构建品牌卡、别名和向量；两者复用现有资产树与权限" >}}

在线侧只有两个入口：

- `wiki_identify_asset`：输入指称，输出 LOCKED、AMBIGUOUS 或 UNRESOLVED。
- `wiki_search_assets`：输入 query、scope 和 tokenBudget，输出少量资产的 L0/L1。

离线侧设计上复用现有 Outbox（P2 落地）。资产编译成功后写 `INDEX_ASSET` 事件，消费者在事务外调用 embedding，再用短事务写品牌卡、别名和向量。embedding 调用不放在数据库事务里。

## 离线索引建什么

**品牌锚点与别名。** 注册品牌时写 `asset_brand`，并根据 `canonical_name`、`title`、`slug` 自动生成 SEED 别名，再接受手动别名。SEED 类型里标准名权重 0.95、标题 0.90、slug 0.75，手动别名 1.00。规范化只影响匹配键：NFKC、小写、去括号注释、去标点、折叠空白；规范化后为空、命中停用词或不足 2 字的别名丢弃，原展示文本不变。

**品牌卡。** `asset_brand_profile` 保存卡片正文。设计模板固定为品牌名、别名、L0 说明和品牌规范的 L1 要点；P1 先落品牌名、别名和 L0，品牌规范要点由 P2 的 BrandCardBuilder 补上。生成时截断到 90 token，来源材料没变时 `source_hash` 相同，跳过重建。

**资产向量。** 输入是 `title + slug + l0_summary + l1_outline`，按配置截断到约 512 token；不嵌入 L2 原文，也不嵌入 raw 原文。资产按最近的品牌锚点归属，没有锚点的资产仍建向量，只用于租户级兜底搜索。

**增量与回填。** 内容 hash 未变就跳过向量化。上线已有租户时，先登记品牌锚点，再按 `id` keyset 每页 500 条发 `INDEX_ASSET` 事件；重复回填通过租户、节点和节点版本幂等，不重复计费。品牌还没索引完时，别名通道立即可用，不阻塞注册。

P1 已经建好 V4 的表结构：`asset_brand`、`asset_brand_profile`、`asset_alias`、`asset_embedding`、`asset_resolution_log` 和 `asset_resolution_candidate`。真正的 embedding 消费者和向量门禁属于 P2，P1 的 `identify` 只跑别名通道。

## 在线鉴定：一条别名强信号，一条向量补充

{{< fig "diagrams/02-interaction.svg" "一次鉴定先查别名、可选查向量，门禁决定锁定或弃权；锁定后 search 只加载 scope 内预算允许的 L0/L1" >}}

**第一步，规范化并扫描别名。** 服务把 query 规范化，生成最多 400 个 probe：2–8 字的连续子串、长度至少 2 的词项，以及不超过 128 字的整体。所有 probe 放进同一次 `IN` 查询读 `asset_alias`。别名表按 `tenant_id`、`normalized_alias`、状态和软删除建索引；probe 数量只改变 `IN` 列表长度，不改变 SQL 次数。后续取品牌、节点、权限、卡片和标题也是固定次数的批量查询，SQL 条数不随候选数增长。同一个别名被多个品牌拥有时，两个品牌都进候选，后续自然进入 AMBIGUOUS。

**第二步，先过租户和 ACL。** 候选节点批量加载后，用现有 `PermissionTreeGuard` 的授权快照过滤。未授权节点不能出现在候选、证据或卡片里。这一步在别名查询和向量检索两侧都要做。

**第三步，向量通道可选。** 配置了 embedding provider 时，把 query 向量化一次，超时 400ms；失败就跳过向量通道，不影响别名结果。品牌卡向量和资产向量分别检索，资产向量按品牌聚合。向量索引必须先按 `allowedPathPrefixes` 过滤，再算 topK，不能先全局召回再删未授权结果。

**第四步，融合和门禁。** 多通道结果用 RRF 合并，RRF 只用于排序。锁不锁由原始分数决定：别名权重、cosine、top1 与 top2 的 margin。P1 只有别名通道，门禁规则是：

```text
按品牌去重，别名命中权重下限 0.75：
  无候选                                  → UNRESOLVED
  唯一候选                                → LOCKED
  多个候选，且有 MANUAL 全等 weight ≥ 0.99
    且 top1 - top2 ≥ 0.30                 → LOCKED
  其余多个候选                            → AMBIGUOUS，返回 2–3 张候选卡
```

两个候选分支按这个顺序判断：唯一候选先锁定，不再计算次高分；只有多个候选才比较 `MANUAL` 全等与分差。margin 是原始分数的绝对差，不是比值。唯一候选不看 margin，所以同一租户里同名或高度重叠的别名必须都登记到别名表，否则会错锁。置信度只用于展示和日志，不能绕过门禁。

向量规则的 cosine 阈值必须用评测集按模型校准，没校准前默认关闭。

LOCKED 时返回一张品牌卡、命中的别名证据和 `scope=asset://brand/{nodeId}`，不返回该品牌的资产列表。AMBIGUOUS 返回候选卡，让 Agent 或用户选。UNRESOLVED 不猜，`next` 给出租户级范围 `asset://tenant` 或提示澄清。

锁定后的搜索只在这个 scope 内发生：

1. 校验 scope 属于当前租户且节点未删除。
2. 把 scope 路径和权限前缀求交，得到可见候选。
3. 候选上限 2000，按词面或向量打分，取前 `limit` 个（默认 5，上限 10）。
4. 批量读 L0/L1，按 `tokenBudget` 截断；默认 800，上限 1500，截断时标 `truncated=true`。
5. L2 不自动读取，仍走 `wiki_execute_read`。

## 上下文预算怎么守住

| 输出 | 预算 | 说明 |
| --- | --- | --- |
| 品牌卡 | 90 token | 固定模板，无时间戳、无随机字段 |
| identify LOCKED | 上限 300，典型 150–300 | 卡 + scope + 证据 |
| identify AMBIGUOUS | 上限 350，典型 200–350 | 最多 3 张候选卡 |
| search | 默认 800，上限 1500；1–3 个资产典型 200–500 | 超预算截断并标 `truncated` |

预算列是本次输出的硬上限，不表示每次都会用满。按典型输出相加，identify 约 150–350 token，search 约 200–500 token，所以一次 `identify + search` 通常在 400–800 token 之间。

两个实现约束比数字更重要。第一，工具结果只追加到当轮 Tool Result，不改写系统提示、历史消息或旧工具结果。第二，scope 不写进系统提示，由调用方在后续调用里原样回传。这样目录变化只影响当前请求，不重写前缀缓存里的历史。

它买到的是当前品牌下少量命中资产的 L0/L1，而不是整个品牌目录。

## 权限、租户和失败边界

- 所有查询都带 `tenant_id`，租户从 `PrincipalContext.required()` 取，不接受客户端传入的租户。
- 租户 200 的查询不会看到租户 100 的别名、品牌卡或向量。
- 没有 embedding 配置或调用超时时，只走别名通道，不伪造向量分。
- 品牌没有锚点、索引还没建完或向量库不可用时，降级为别名/关键词，不返回 500。
- 查询日志只存 hash 和脱敏摘要，不默认存原文；日志写入走异步队列，不能拖慢请求。
- 写别名需要目标节点的 `WRITE_INGEST`，登记品牌锚点和重建索引需要 `ADMIN_LINT`。

## 已经落地了什么，还缺什么

P1 已实现的内容：

- Flyway V4 六张表与索引。
- `BrandAnchorService`、`AliasNormalizer`、`AssetIdentifyService`、`AssetSearchService`。
- REST 接口和两个 MCP 工具 `wiki_identify_asset`、`wiki_search_assets`。
- `BrandRecallIntegrationTest` 四个真实 MySQL 用例：锁定与品牌内搜索隔离、共享别名进入 AMBIGUOUS、跨租户与 tokenBudget、1 个品牌和 20 个品牌时 identify 的 SQL 条数相同。`AliasNormalizerTest`、`AssetIdentifyServiceTest` 和 `BrandRecallEndToEndTest`（REST + MCP）补上规范化、权重门禁和接口端到端校验，全量 23 个测试通过。

还没做的是 P2/P3：真正的 `EmbeddingProvider`、品牌卡 builder 的 Outbox 消费者、资产向量、存量回填命令、向量门禁校准和评测集。当前代码里没有 embedding 依赖；在接入真实服务并拿到标注数据前，向量锁定规则保持关闭。

接下来要确认四件事：生产品牌能否映射到 `asset_node.id`、embedding 用哪个模型与端点、每租户向量规模是否在 20000 以内、有没有已标注的「查询 → 品牌」样本。前两项决定链路能不能跑，后两项决定阈值能不能安全打开。

先把品牌主数据映射成锚点，再接真实 embedding 服务校准门禁。等长尾品牌也能稳定进 top3，并且错锁率压到 2% 以下，再把向量锁定打开。
