---
title: "OpenViking 深挖（二）：意图分析、标量下推检索与 C++ ABI3 原生向量引擎"
date: 2026-12-26T22:02:00+08:00
summary: "基于 OpenViking HEAD c8b5f84 源码，纠偏旧版递归检索假设，深挖单次全局召回 + C++ DirIndex 标量下推、Dense+Sparse 与时间衰减融合公式、ABI3 原生 Flat 引擎内存布局及 6 处底层 C++ 踩坑点。"
tags: ["rag", "ann", "embedding", "architecture"]
---

OpenViking 当前主干（HEAD `c8b5f84`）已经彻底抛弃早期的优先队列递归目录树下钻检索，改为每条 `TypedQuery` 执行单次全局向量/关键词召回，由 C++ `DirIndex` 前缀树在底层完成目录范围标量下推，再把多桶 L0/L1/L2 上下文预算装配剥离给独立的 `context_assembler` 模块。同时，其自带的 C++ ABI3 原生向量引擎目前仅支持 `"flat"` 暴力扫描（`BruteforceSearch`），不支持 HNSW。本文是 [OpenViking 全景架构与对比系列](/posts/openviking-architecture-overview-and-comparison.html) 第 2 篇。

## 一、架构纠偏：主干代码与旧版认知的四处差异

直接对照 HEAD `c8b5f84` 的 `openviking/retrieve/` 与 `src/index/` 目录，可以确认以下四项与早期文档或外部拆解不符的事实：

- **递归目录树下钻与父子分数传播已移除**：`HierarchicalRetriever` 虽保留了历史类名，但 `openviking/retrieve/hierarchical_retriever.py` 已无 heap 递归遍历目录树逻辑，也不存在父节点向子节点传播的 `alpha`/`beta` 权重衰减；每条 `TypedQuery` 只触发一次全局 `search_in_tenant` 或 `search_by_keywords_in_tenant`。
- **目录范围约束全部下推至 C++ 标量索引**：调用方传入的 `target_directories` 与 `scope_dsl` 会编译为过滤条件，在 C++ 层的 `DirIndex` 前缀树上直接合并叶节点 Bitmap，一次定位候选偏移集合，省去多轮目录逐级往返。
- **上下文装配与跨轮冷却独立成子包**：`openviking/retrieve/` 下已不存在 `retrieval_trace.py`；L0（`.abstract.md`）/ L1（`.overview.md`）/ L2 正文的多桶配额裁剪（默认 `DEFAULT_MAX_TOKENS = 1600`）与 `RecallLedger` 跨轮冷却防重复逻辑全部收拢在 `openviking/retrieve/context_assembler/`。
- **原生向量引擎仅开放 Flat 暴力检索**：`IndexManagerImpl::init_from_json` 与 `load_from_path`（`src/index/detail/index_manager_impl.cpp`）显式校验 `vector_index_type == "flat"`，传入 `"hnsw"` 或其他类型会直接抛出 `std::runtime_error`。

## 二、检索全链路：五层调用链拆解

一次完整的语义检索请求自上而下穿过五个职责清晰的层次，Python 负责意图规划、异步并发控制与预算装配，C++ 负责标量位图求交、向量扫描与时间衰减重排。

{{< fig "diagrams/01-retrieval-pipeline-sequence.svg" "OpenViking 检索全链路五层调用时序与标量下推路径（HEAD c8b5f84）" >}}

### 1. 接入与装配层：`SearchService` + `context_assembler`

`SearchService` 承接 HTTP/SDK 的 `find` 与 `search` 请求。在 `mode="context"` 路径下，检索结果进入 `openviking/retrieve/context_assembler/` 管线：

- **多桶配额与单条上限控制**：`budget.py` 以 `max_tokens=1600` 为默认预算，按 `per_entry_cap = max(1, max_tokens // max(1, candidate_count) * 2)` 限制单条上下文膨胀，优先填充高分条目的 L0/L1，再按余量展开 L2 正文。
- **跨轮召回冷却账本**：`ledger.py` 中的 `RecallLedger` 记录同一会话最近轮次已注入的 URI，避免多轮对话反复塞入相同的记忆或文档切片。

### 2. 规划与精排层：`IntentAnalyzer` + `HierarchicalRetriever` + `rerank_scoring`

会话检索先经 `IntentAnalyzer`（`openviking/retrieve/intent_analyzer.py`）将上下文压缩摘要（上限 `MAX_COMPRESSION_SUMMARY_CHARS = 30000` 字符，超长截断并附 `...(truncated)`）与最近 `max_recent_messages = 5` 条消息拼装为规划 Prompt，输出多条带 `context_type` 与 `priority` 的 `TypedQuery`。`QUERY_PLANNER_PROMPT_BY_MODEL` 按模型名精确路由紧凑 Prompt，原生支持 SFT 微调模型（`ov_intent_analysis_sft:v4_q8` / `v7_q8`）与 RL 模型（`ov_intent_analysis_rl`）。

随后 `HierarchicalRetriever.retrieve` 根据 `mode` 决定是否精排：`THINKING` 模式（配置了 Reranker 时的默认值）按 `RERANK_CANDIDATE_MULTIPLIER = 2` 放大召回数量 `search_limit = limit * 2`，召回后按 URI 去重保留最高分，再交由 `rerank_scoring.py` 在 `asyncio.to_thread` 中批量调用精排模型；`QUICK` 模式或图片查询则跳过精排直接返回向量分。

### 3. 模型抽象层：`EmbedderBase` / `RerankBase` / `VLMBase`

模型调用层为异步高并发做了细粒度限流：`EmbedderBase`（`openviking/models/embedder/base.py`）按当前运行的 `asyncio` event loop 各自维护独立的 `asyncio.Semaphore(10)`，避免跨事件循环复用信号量报错，同时防止多条 `TypedQuery` 并发展开时打满上游模型接口。

### 4. 存储代理层：`VikingVectorIndexBackend` + `LocalCollection`

`VikingDBManagerProxy` 绑定当前请求的 `RequestContext` 完成租户隔离，下传至 `VikingVectorIndexBackend` 与 `LocalCollection`（`openviking/storage/vectordb/collection/local_collection.py`）。本地集合并发保护采用两道防线：

- **`_IndexMutationBarrier` 无锁代际屏障**：追踪索引结构变更代际，协调查询与异步索引重建/落盘之间的可见性。
- **写者优先读写锁**：保证高频读查询不会饿死批量写入或标量索引重建，读请求在写者排队时主动让路。

### 5. 原生引擎层：C++ ABI3（`src/index/` + `src/store/`）

最终检索穿过 `src/abi3_engine_backend.cpp` 释放 GIL，进入 `IndexManagerImpl::search()`，持 `std::shared_lock<std::shared_mutex>` 执行标量位图计算、Flat 向量召回与可选的时间衰减重排。

## 三、核心打分、时间衰减与降级阈值公式

检索链路中有三处直接决定召回排序和空结果率的数学与阈值逻辑，全部集中在 `bruteforce.h`、`index_manager_impl.cpp` 与 `hierarchical_retriever.py`。

### 1. Dense + Sparse 线性融合与 Cosine 仿射夹紧

在 `BruteforceSearch::compute_score`（`src/index/detail/vector/common/bruteforce.h`）中，若开启稀疏检索且 `search_with_sparse_logit_alpha`（记为 $\alpha > 0$），单条记录的融合得分按线性插值计算（L2 距离下先做 $1 - d$ 翻转）：

$$
\text{score} = \text{dense\_score} \cdot (1 - \alpha) + \text{sparse\_score} \cdot \alpha
$$

对于纯 Dense 内积且已做向量归一化（`distance_type == "ip"`、`normalize_vector == true` 且未启用稀疏融合）的场景，排序结束后在出堆阶段对原始余弦相似度 `top` 做仿射映射并夹紧到 $[0, 1]$，避免量化误差在堆排序期间改变 Top-K 顺序：

$$
\text{score}_{\text{cosine}} = \operatorname{clamp}\!\left(\frac{\text{top} + 1}{2},\; 0,\; 1\right)
$$

### 2. 事件时间衰减双路查询与 7 天半衰期

当请求携带 `events_time_decay_protection` 时，`VikingVectorIndexBackend` 不会对所有记录统一衰减，而是把查询并发拆分为 **event** 与 **non-event** 两路：仅 event 路透传时间衰减参数，non-event 路按原始语义分召回，最后在 Python 层合并。

在 C++ `IndexManagerImpl::perform_vector_recall` 中，启用衰减时先把粗召回窗口放大 3 倍并封顶 10 万条：

$$
\text{recall\_topk} = \min(\text{topk} \times 3,\; 100000)
$$

随后查 `RangedMap` 获取每条记录的 `updated_at_ms`，对超出保护期 `protection` 的时间差按 7 天半衰期做指数衰减（默认 `decay = 0.5`、`scale_ms = 7d`）：

$$
\text{fused} = \text{origin\_score} \cdot \exp\!\left(\frac{\ln 0.5}{7\text{d}} \cdot \max\!\left(0,\; \lvert \text{origin} - \text{updated} \rvert - \text{protection}\right)\right)
$$

重排后截取前 `topk` 条，并将 `origin_score` 与 `addition_score`（即 `time_score`）写入 `extra_json` 回传给上层观测。

### 3. Rerank 降级阈值隔离

向量相似度（典型区间 $0.3\text{–}0.7$）与 Cross-Encoder 精排分（常集中在 $0.0\text{–}1.0$ 两极）量纲不同。`rerank_scores` 在模型超时、返回长度不匹配或单条文档为空时，会对对应条目保留原始向量分并标记 `reranked[i] = False`。

`HierarchicalRetriever._resolve_threshold` 据此实现阈值隔离：

$$
\tau(t_{\text{custom}},\, r_i) = \begin{cases} t_{\text{custom}}, & \text{if } t_{\text{custom}} \neq \text{None} \\ \tau_{\text{rerank}}, & \text{if } t_{\text{custom}} = \text{None} \land r_i = \text{True} \\ 0.0, & \text{otherwise} \end{cases}
$$

当调用方未指定自定义 `score_threshold` 时，配置中的 `rerank_threshold` 只作用于真正由精排模型产出的分数；一旦降级回退向量分，有效阈值自动归 `0.0`，防止高精排阈值把整批向量候选误杀成空结果。

## 四、C++ ABI3 原生向量引擎与存储内部实现

OpenViking 把向量检索、标量过滤与持久化 KV 打包为 CPython Limited API（`#define Py_LIMITED_API 0x030A0000`）扩展，一次编译可跨 Python 3.10+ 小版本复用。

{{< fig "diagrams/02-cpp-abi3-memory-layout.svg" "C++ ABI3 原生向量引擎内存槽位、DirIndex 前缀树、CRoaring Bitmap 与 LevelDB 存储剖面" >}}

### 1. `BruteforceSearch` 连续内存布局与 SIMD 多变体

`BruteforceSearch`（`src/index/detail/vector/common/bruteforce.h`）将所有点紧凑排布在一块 `std::malloc` 分配的连续缓冲区 `data_buffer_` 中，单个槽位大小固定为 `element_byte_size_ = vector_byte_size_ + 8 + 4`：

- **槽位字段顺序**：依次存放 `[encoded_vector (FP32 或 INT8) | uint64_t label (8B) | uint32_t logical_offset (4B)]`，扫描时顺序访问缓存行，同时维护 `label_map_`（`label → idx`）与 `offset_map_`（`logical_offset → idx`）两张哈希表。
- **Swap-with-Last 原地压缩删除**：`remove_point` 将末尾槽位 `idx_last` 整块 `memcpy` 到被删槽位 `idx_to_remove`，同步修正两张哈希表与 `SparseDataHolder`（CSR 稀疏行索引），保持数组无空洞；但每个新插入点分配的 `logical_offset` 来自单调递增计数器 `next_logical_offset_++`，删除后永不复用。
- **SIMD 多变体运行时探测**：构建系统产出多套 `.abi3.so` 变体，启动时由 `abi3_x86_caps.cpp` 探测 CPU 指令集，x86 平台按 `AVX512 > AVX2 > SSE3` 优先级加载，ARM 平台走 `NEON` 内核。

### 2. `ScalarIndex`：`DirIndex` 前缀树、CRoaring 与 cuVS GPU 路由

标量过滤层位于 `src/index/detail/scalar/`，核心由三种结构协同完成：

- **双态 `Bitmap` 自动升级**：`bitmap.h` 定义 `kSetThreshold = 32`，小基数集合用 `std::set<uint32_t>` 节省内存，元素数超过 32 时调用 `to_roaring()` 自动升级为 `roaring::Roaring`（CRoaring Bitmap），支撑高基数交并差运算。
- **`DirIndex` 前缀树目录索引**：`dir_index.h` 将 URI 按路径段拆分为 `TrieNode`，叶节点持非所有权指针 `leaf_bitmap_` 指向对应目录的 `Bitmap`（同规范路径冲突另存 `leaf_bitmap_collisions_`）。目录前缀查询直接遍历子树收集叶节点指针，再经 `FastUnion` 合并为最终过滤位图。
- **cuVS GPU 路由与令牌缓存**：`IndexManagerImpl::evaluate_filter_for_routing` 计算候选数并按阈值决定走 CPU 原生扫描还是 cuVS GPU；命中原生路径时把位图存入 `filter_token_cache_`（容量 `kFilterTokenCacheCapacity = 32` 的 LRU 缓存）并返回 `native_filter_token`，二次调用 `search_with_filter_token` 免去重复解析 DSL。

### 3. `PersistStore`（LevelDB）与 `PyCapsule` 无 GIL 边界

行数据持久化由 `src/store/persist_store.cpp` 与 `bytes_row.cpp` 承担：`BytesRow` 按 Schema 将定长字段（整数/浮点/布尔）连续排布以支持偏移直读，变长字段（字符串/字节串）通过偏移表索引紧跟其后，再通过 `leveldb::WriteBatch` 批量落盘至 LevelDB。

Python 与 C++ 之间通过 `PyCapsule` 传递裸对象句柄（`openviking.vectordb.IndexEngine`、`KVStore`、`Schema`、`BytesRow`），所有重计算与磁盘 IO 均包裹在模板函数 `call_without_gil` 中，利用 `PyEval_SaveThread` / `PyEval_RestoreThread` 释放 GIL，保证异步服务线程不被底层扫描阻塞。

## 五、6 处底层 C++ 工程踩坑点

通读 `src/store/` 与 `src/index/` 实现，可以定位到 6 处在大规模数据或高频写入场景下会直接暴露的性能与稳定性隐患。

| 编号 | 所在位置 | 现象与触发条件 | 实际影响 |
|---|---|---|---|
| ① | `src/store/persist_store.cpp` `clear_data()` | `db_->NewIterator(...)` 后未调用 `delete it;` | 每次清空集合泄漏 1 个 LevelDB Iterator 及其底层 Snapshot，阻碍旧 SSTable 压缩回收 |
| ② | `src/store/persist_store.cpp` 全部写方法 | `put_data`/`delete_data`/`clear_data`/`exec_op` 硬编码 `write_options.sync = true` | 每次写操作强制触发磁盘 `fsync`，高频小批量写入时 IOPS 成为硬瓶颈 |
| ③ | `src/index/detail/vector/common/bruteforce.h` | 仅支持 Flat 扫描；2× `realloc` 持独占写锁；`save()` 按 `capacity_` 全量写盘 | 扩容阻塞全部并发读；磁盘文件包含尾部未使用的预留空槽，触发 2 倍空间放大 |
| ④ | `src/index/detail/index_manager_impl.cpp` `get_state()` | 未获取 `rw_mutex_` 直接读 `manager_meta_->update_timestamp`，且漏填 `data_count` | 多线程并发写时存在 C++ 数据竞争（UB），上层状态接口拿不到实时向量数 |
| ⑤ | `bruteforce.h` + `index_manager_impl.cpp` `set_filter_layout()` | `next_logical_offset_` 单调递增不回收；逆向表要求 `inverse_span ≤ 4 × valid_offset_count` | 频繁删除再插入拉大偏移跨度超过 4 倍有效行数后，cuVS GPU 逆向投影自动失效退化 |
| ⑥ | `viking_vector_index_backend.py` + `perform_vector_recall()` | 开启时间衰减触发 event/non-event 双路并发查询；C++ 粗召回固定截断在 `min(topk×3, 100000)` | 查询计算量翻倍；若近期新事件原始向量分排在 `topk×3` 之外，会被粗召回提前截断导致召回偏差 |

### 存储与并发层的三处隐患（①②④）

- **LevelDB 迭代器与同步写盘放大**：`PersistStore::clear_data()`（第 102–116 行）与相邻的 `seek_range()` 形成鲜明对照——后者末尾写了 `delete it;`，`seek_range_page()` 改用了 `std::unique_ptr<leveldb::Iterator>`，唯独 `clear_data()` 漏掉释放。若业务反复重建集合，被钉住的 Snapshot 会持续阻止 LevelDB 后台 Compaction。同时四个写入口无条件开启 `write_options.sync = true`，未提供异步刷盘或组提交开关，在 SSD/云盘环境下单次写入延迟会被 `fsync` 锁死在毫秒级。
- **状态查询的无锁竞争与字段缺失**：`IndexManagerImpl::get_state()`（第 782–785 行）仅有两行代码，既未加 `std::shared_lock<std::shared_mutex>`，也未把 `vector_index_->get_data_num()` 写入 `state_result.data_count`。当并发 `add_data` 更新 `uint64_t update_timestamp` 时构成未定义行为。

### 向量索引与衰减召回的三处隐患（③⑤⑥）

- **Flat 扩容停顿与持久化空洞**：`BruteforceSearch::add_point` 满容时触发 `resize_buffer(current_count_ * 2 + 1)`，在 `IndexManagerImpl::add_data` 的独占写锁内执行 `std::realloc`，大表扩容期间会阻塞全部读查询；持久化 `save()` 直接写出 `capacity_ * element_byte_size_` 字节而非 `current_count_` 有效字节，刚完成 2 倍扩容后落盘会多写近一倍无效尾部内存。
- **单调偏移量击穿 cuVS 逆向投影**：`set_filter_layout()` 为加速 GPU 过滤构建稠密逆向表 `filter_layout_rows_by_offset_`，当 `max_offset - min_offset + 1 > 4 * valid_offset_count` 时直接放弃构建（`kFilterLayoutInverseMaxSpanFactor = 4`）。由于 `next_logical_offset_` 永不回收，持续更新删除的集合必然跨过 4 倍阈值，导致过滤投影退化。
- **事件时间衰减的成本与截断偏差**：开启 `events_time_decay_protection` 既带来 Python 层的双倍查询扇出，又在 C++ 层受限于 `topk * 3` 粗召回窗口。当历史旧事件数量庞大且语义分略高于近期事件时，近期事件在应用指数加权前就被 `topk * 3` 截断，无法进入最终重排列表。

上一篇：[OpenViking 深挖（一）：VFS 与摄入管线](/posts/openviking-vfs-and-ingestion-pipeline.html) ｜ 下一篇：[OpenViking 深挖（三）：会话提交与自进化记忆引擎](/posts/openviking-session-and-memory-evolution.html)
