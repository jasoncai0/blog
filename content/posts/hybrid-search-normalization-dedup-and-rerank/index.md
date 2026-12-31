---
title: "混合搜索（向量 + ES 倒排）的归一化、去重与重排架构调研"
date: "2026-12-31T10:22:00+08:00"
summary: "梳理向量检索与 Elasticsearch 倒排索引混合搜索时的三级去重、异构分值归一化（RRF / DBSF / 饱和函数 / Min-Max）、多阶段排序漏斗（粗排融合 → Cross-Encoder / LTR 精排 → 业务重排）以及 ES、OpenSearch、Milvus、Qdrant、Vespa 等主流方案的选型架构。"
tags: ["rag", "architecture", "ann"]
slug: "hybrid-search-normalization-dedup-and-rerank"
---

> 核心结论：生产环境不要把 BM25 和向量分硬凑成一个公式一步到位，而是拆成 **「双路召回 → 三级去重 → 粗排融合（RRF 或 DBSF+加权）→ 语义精排（Cross-Encoder / LTR）→ 业务重排」** 的多阶段漏斗。冷启动用 **RRF（`k=60`）+ Cross-Encoder（Top-50 进精排）**，有标注集再切 **归一化加权 / LTR**。

---

## 一、端到端总体架构与交互时序

### 1. 多阶段排序漏斗架构

{{< fig "diagrams/01-hybrid-ranking-funnel.svg" "混合搜索端到端多阶段排序漏斗架构（Recall → Fusion → Rerank → Post-Process）" >}}

### 2. 双引擎解耦架构时序交互（含典型延迟预算）

当企业已有存量 ES、额外引入向量库与独立 Rerank 服务时，推荐由搜索网关（Search Orchestrator）并发编排，端到端 P99 控制在 **120–180 ms** 内（超时触发降级回退到粗排结果）：

{{< fig "diagrams/02-dual-engine-sequence.svg" "双引擎解耦架构时序交互与典型延迟预算" >}}

---

## 二、怎么进行去重与归一化？

### 1. 去重：按粒度分三级处理

实战中「去重」不只是消除重复 ID，而要分三层解决不同问题：

| 层级 | 时机 | 去重对象 | 工程做法与注意点 |
| :--- | :--- | :--- | :--- |
| **L1 主键去重（融合前）** | 召回后、融合前 | 同一 `doc_id` / `chunk_id` 被两路同时召回 | 用哈希表按主键归并，**保留两路的原始分与原始排名**（`{bm25_score, bm25_rank, vec_score, vec_rank}`），绝不能简单丢弃第二路，因为双路共现本身是极强的相关信号。 |
| **L2 父文档折叠（粗排后/精排前）** | 粗排截断前或精排后 | 同一篇长文档的多个 Chunk 挤占 Top-K | 按 `parent_doc_id` 分组，常见策略：**MaxP**（取该文档最高分 Chunk 代表整篇）、**Top-M 限额**（每篇文档最多留 2 个 Chunk）、或 **Small-to-Big**（将命中的相邻 Chunk 合并或回查父段落再送精排）。 |
| **L3 语义近似去重（精排后）** | 精排后、输出前 | 不同文档但内容高度雷同（镜像页、版本拷贝、转载） | 方法 1：离线算 SimHash / MinHash，在线按汉明距离过滤；方法 2：利用已有 Chunk 向量，对已选集合做 **余弦相似度阈值过滤（如 ≥ 0.95 丢弃）** 或 **MMR（Maximal Marginal Relevance）** 兼顾相关性与多样性。 |

### 2. 归一化：为什么不能直接相加，以及怎么选

BM25 分值无上界（`[0, +∞)`，受词频、IDF、文档长度影响，呈严重长尾分布）；向量余弦相似度有界（`[-1, 1]` 或 `[0, 1]`，且在高维空间往往集中在 `0.65 ~ 0.90` 的窄区间）；L2 距离则是越小越相关。直接相加会导致 BM25 完全淹没向量分。

{{< fig "diagrams/03-dedup-and-normalization-flow.svg" "异构分值归一化与三级去重数据流对比" >}}

各归一化方法对比：

| 方法 | 公式 / 做法 | 优点 | 典型坑点与规避 |
| :--- | :--- | :--- | :--- |
| **Min-Max** | `s_norm = (s - s_min) / (s_max - s_min)` | 直观，映射到 `[0, 1]`，ES/OpenSearch 原生支持 | 1. 仅返回 1 条结果时 `s_max = s_min` 除零，需特判；<br>2. 一条异常高分 BM25 会把其余文档压缩到接近 0；<br>3. 跨查询不可比（毫无相关的查询最高分也被拉成 1.0）。 |
| **DBSF（分布归一化）** | 以上下界 `[μ - 3σ, μ + 3σ]` 做 Min-Max，再截断至 `[0, 1]` | **Qdrant 原生采用**，对离群极值不敏感，无需调参 | 候选集太小（如 `< 10` 条）时 `μ, σ` 估计不稳，需降级为 Min-Max 或 RRF。 |
| **饱和函数 / 理论边界** | Cosine: `(s + 1) / 2`；BM25: `s / (s + c)` 或 `(2 / π) · atan(s / c)`（`c` 取离线统计的 BM25 中位数） | **单调保序且跨查询可比**，不受单次召回列表长度和极值干扰，支持设绝对阈值 | 需要离线抽样一批典型 Query 统计 BM25 分数分布来定常数 `c`。 |
| **Z-Score + Sigmoid** | `z = (s - μ) / σ`，再经 `1 / (1 + exp(-z))` 映射 | 标准化均值方差，压缩极值 | 同样依赖候选集样本量（建议 `≥ 30`）。 |
| **L2 Norm** | `s_norm = s_i / sqrt(Σ s_j²)` | OpenSearch 内置，计算极快 | 受返回条数 `N` 影响，`N` 越大单条归一化分越小。 |

> **工程高频坑：单路缺失值怎么填？**
> 文档 `d` 只在 BM25 命中 Top-100、没进向量 Top-100 时，若在 Score 融合里直接给向量路补 `0`，而向量路里其他文档归一化后都在 `0.5 ~ 1.0`，就会把单路精准命中的文档狠狠压下去。
> **正确做法**：
> 1. 粗排用 RRF（缺失路贡献为 0，数学上天然平滑）；
> 2. 若用 Score 融合，缺失路填该路候选集的最小归一化分（或 `0.9 * min_norm`），或对「精确字段命中（如 ID、型号、错误码）」单独设规则加权/保送进精排池。

---

## 三、怎么以合适的方式进行排序？

不要指望单一公式同时解决「召回率」「语义相关性」和「业务规则」。业界成熟的排序架构分三层：

### 1. Stage 1：粗排融合（目标：高召回，把好结果送进 Top-50/100）

**方案 A：RRF（Reciprocal Rank Fusion）—— 冷启动与通用场景首选**

```text
RRF(d) = Σ  w_m / (k + r_m(d))     （m ∈ 命中该文档的召回路）
```

- `r_m(d)` 是文档 `d` 在第 `m` 路召回中的名次（从 1 开始）；未命中该路则不计入求和。
- `k` 是平滑常数，业内默认 **`60`**（增大 `k` 会弱化头部名次差距，减小 `k` 更偏重 Top-1~5）。
- `w_m` 是可选的路权重（默认全为 1；业务偏向精确关键词时可设 `w_bm25 = 1.2, w_vec = 1.0`）。
- **核心优势**：免归一化、零训练、对分数分布漂移完全免疫、双路同时命中的文档天然排到前面。
- **核心短板**：丢弃了分值差距信息（第 1 名比第 2 名高 10 倍，和只高 0.01，在 RRF 里贡献几乎一样）。

**方案 B：归一化 + 凸组合（Convex Combination / Weighted Linear）—— 有评估集后的进阶选择**

```text
Score(d) = α · S_vec_norm(d) + (1 - α) · S_bm25_norm(d),   α ∈ [0, 1]
```

- **静态 `α`**：基于离线标注集（Golden Query-Doc 集），网格搜索 `α ∈ {0.1, 0.2, ..., 0.9}`，以 `Recall@50` / `NDCG@10` / `MRR@10` 最优为准。一般自然语言问答 `α ≈ 0.6 ~ 0.75`，代码/日志/商品型号检索 `α ≈ 0.3 ~ 0.5`。
- **动态 `α`（Query-Dependent）**：上线前加轻量规则或分类器——检测到纯编号/错误码/引号短语/专有名词时，自动下调 `α`（偏向 BM25，甚至 `α = 0.2`）；检测到长句自然语言提问时，上调 `α`（偏向向量，如 `α = 0.75`）。

### 2. Stage 2：语义精排（目标：高精度，把最相关结果顶到 Top-5/10）

粗排只解决「进池子」，真正拉高 `NDCG@5` 和 RAG 回答准确率的核心是 **Stage 2 Rerank**。

| 精排范式 | 代表模型 / 算法 | 原理与精度 | 延迟（50 条候选） | 适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| **Cross-Encoder（主流）** | **Qwen3-Reranker (0.6B/4B/8B)**、**BGE-Reranker-v2-m3**、Jina Reranker v2、**Cohere Rerank 3.5** | 将 `[Query, Doc]` 拼接送入 Transformer 做全交叉注意力打分，细粒度语义理解最强 | GPU 自建（vLLM/TEI）：40–100 ms；云 API：100–300 ms | 几乎所有 RAG、知识库、企业搜索的标配精排。 |
| **Late Interaction（折中）** | **ColBERT v2** / BGE-M3 Multi-Vector | 离线存每个 Token 的向量，在线做 MaxSim 矩阵匹配，兼顾细粒度匹配与低延迟 | 10–30 ms | 对延迟极度敏感（`< 50` ms）或候选集很大（200+）的场景；代价是索引存储体积膨胀 5–10 倍。 |
| **传统 LTR（多特征融合）** | **LightGBM / XGBoost (LambdaMART)** | 输入特征：BM25 分、向量分、Cross-Encoder 分、点击率、文档权威度、发布时间、类目匹配度 | `< 5` ms（树模型推理极快） | 电商、资讯、UGC 平台等**强依赖行为信号与业务特征**的搜索系统（把 Cross-Encoder 当作其中一维特征）。 |
| **Listwise LLM Rerank** | RankGPT / RankZephyr / Qwen 列表重排 | 一次把多条候选塞进 LLM Prompt 做整体排序，能感知文档间对比 | 300–1500 ms | 离线评估、深度研究型 Agent（对延迟不敏感、追求极限 Top-K 质量）。 |

> **精排候选量黄金法则（Retrieve Wide, Rerank Narrow）**
> Cross-Encoder 计算量与候选数 `N` 成正比。生产中建议粗排输出 **Top-50（最多 Top-100）** 送入精排，精排后再截断 **Top-5 ~ Top-10** 给下游。超过 100 条通常边际收益极低但延迟翻倍。

### 3. Stage 3：业务重排与后处理（Post-Rerank）

精排拿到纯语义相关性分后，最后一公里做确定性业务兜底：

1. **精确匹配保底（Exact Match Pinning/Boost）**：当用户搜精确错误码、文档编号、完整标题且 ES 精确命中时，给予显式加分或置顶，避免语义模型把字面精确命中的结果排掉。
2. **时效衰减（Time Decay）**：新闻、工单、版本文档可乘以时间衰减因子 `exp(-λ · Δt)`。
3. **多样性打散（MMR）**：用 `λ · Rel(d) - (1 - λ) · max Sim(d, d')`（`d'` 遍历已选集合）选出兼顾相关性与覆盖面的 Top-K，避免返回 5 条意思一模一样的片段浪费 LLM 上下文。
4. **低分截断（Score Thresholding）**：对 Cross-Encoder 归一化概率（Sigmoid 后落入 `(0, 1)`）设下限（如 `< 0.2` 丢弃），没查到相关内容时宁可返回空，防止 RAG 产生幻觉。

---

## 四、业内主流方案横向对比

目前业内落地混合检索与重排主要分为 **三大流派**：

| 流派 | 代表系统 | 融合能力 | 精排（Rerank）集成方式 | 优势与局限 |
| :--- | :--- | :--- | :--- | :--- |
| **1. 搜索引擎原生一体派** | **Elasticsearch (8.x/9.x)** | 原生 `retriever` 树：支持 **`rrf`** 与 **`linear`**（内置 `minmax` / `l2_norm` 归一化 + 子路权重） | 原生 `text_similarity_reranker` retriever，支持 Cohere、Vertex AI、Elastic Rerank（本地 ML 节点或 Inference API） | 运维一套集群，过滤与倒排能力最强；向量规模超亿级时内存与成本高于专用向量库。 |
| | **OpenSearch** | `hybrid` 查询 + Search Pipeline：`normalization-processor`（`min_max`/`l2`/`z_score`）与 `score-ranker-processor`（`rrf`） | Search Pipeline 挂载 `rerank-processor` + ML Connector 调外部或内置模型 | 开源免费（Apache 2.0），Pipeline 可插拔扩展灵活；配置较繁琐。 |
| | **Vespa** | 原生张量与混合查询，支持自定义表达式任意组合 BM25 与 HNSW | 原生三阶段排序架构：`first-phase` → `second-phase`（支持 ONNX Cross-Encoder / GBDT）→ `global-phase` | 大规模高并发混合排序性能天花板；学习曲线和运维门槛最高。 |
| **2. 向量库原生混合派** | **Milvus (2.4+)** | 单 Collection 支持 Dense + Sparse（内置 BM25 或 BGE-M3/SPLADE）多向量列，内置 `RRFRanker`、`WeightedRanker` | 应用层调用独立 Rerank 服务，或结合生态函数 | 亿级向量性能与成本极优；但复杂全文检索语法（短语、通配、复杂聚合）不如 ES 强。 |
| | **Qdrant** | Query API 原生 `prefetch` 多路召回，支持 **`RRF`** 与 **`DBSF`** | 应用层或外部 Rerank 服务 | Rust 编写、延迟极低，DBSF 开箱抗异常值；全文倒排能力不如 ES 完备。 |
| | **Weaviate** | 原生 `hybrid` 查询，支持 `relativeScoreFusion`（归一化加权，默认）和 `rankedFusion`（RRF） | 模块化挂载 `reranker-cohere` / `reranker-transformers` | RAG 开箱体验好；复杂企业搜索定制能力弱于 ES/Vespa。 |
| **3. 双引擎解耦派（企业存量常见）** | **存量 ES + Milvus/Qdrant + 自研 Search Gateway + vLLM/TEI Rerank** | 网关层并发调 ES 与向量库，内存做 L1/L2 去重与 RRF/DBSF 融合 | 网关调独立 GPU 部署的 **Qwen3-Reranker / BGE-Reranker-v2-m3**（支持超时降级） | 各组件独立扩缩容、不绑定云厂商商业授权（如 ES RRF 曾有白金版限制）；需维护数据双写一致性（常用 CDC / Kafka 同步）。 |

---

## 五、架构选型决策树与落地路线

{{< fig "diagrams/04-architecture-decision-tree.svg" "混合搜索底座、融合算法与精排服务选型决策树" >}}

### 建议的渐进式落地步骤

1. **阶段 1：跑通基线（1–2 天）**
   - 双路并行召回（ES BM25 Top-100 + 向量 Top-100），硬过滤条件下推到两路。
   - L1 按 `doc_id` 归并 + **RRF（`k=60`）** 融合，取 Top-50。
   - 接入开源 **BGE-Reranker-v2-m3** 或 **Qwen3-Reranker-0.6B**（或 Cohere API）做精排，取 Top-10，并加上超时熔断降级。
2. **阶段 2：建立评测与去重兜底（2–3 天）**
   - 沉淀 100–300 条覆盖「精确词查询 + 语义模糊查询 + 长尾问句」的评测集，跑出 `Recall@50`、`MRR@10`、`NDCG@10`。
   - 补齐 **L2 父文档折叠**、**L3 MMR/相似度去重**、**精确命中置顶**和**低分截断**。
3. **阶段 3：精细调优（3–5 天）**
   - 用评测集对比 **RRF vs DBSF + 凸组合**，并引入基于 Query 意图的动态 `α`。
   - 若业务含点击、时效、权威度等强非文本信号，引入 LightGBM（LambdaMART）做最终 LTR 融合。
