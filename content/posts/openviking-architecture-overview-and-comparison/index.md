---
title: "OpenViking 全景架构深挖与 asset-llm-wiki 深度对比（系列总纲）"
date: 2026-12-26T22:05:00+08:00
summary: "基于 volcengine/OpenViking HEAD c8b5f84 源码，梳理三语言四层全景架构、提供四篇模块深挖子篇跳转目录，并从存储范式、摄入编译、检索引擎、记忆演化与防腐治理六个维度深度对比 asset-llm-wiki。"
tags: ["architecture", "context-engineering", "memory", "agent"]
---

OpenViking（`volcengine/OpenViking`，本文全部结论核对自 `HEAD c8b5f84`）已经从早期的「Python 单体 + 递归目录检索」演进为 **Server-First 三语言混合上下文数据库**（Python 编排控制面 + Rust `ragfs`/`ov_cli`/`ov_svr` + C++ ABI3 原生向量与 LevelDB 引擎）。把它和基于 Java + MySQL 8 的 [asset-llm-wiki（AssetWiki OS）](/posts/asset-llm-wiki-system-architecture.html) 放在一起对照，能看清两种截然不同的工程取舍：OpenViking 用文件系统范式、多模态解析和 ReAct 记忆演化追求**通用 Agent 上下文底座的广度**，`asset-llm-wiki` 则用单库 ACID 事务、正交三态与 5 跳血缘防火墙换取**企业资产强一致治理与低运维成本**。

本系列按「1 篇总纲 + 4 篇模块深挖」的总分结构编排。总纲负责建立全局心智模型、纠偏旧版文档里的三处过时假设并完成跨系统对比；具体子模块数据结构、源码级时序/泳道图和工程踩坑点分别下沉到下方四篇子文档。

## 本系列目录与阅读导航

按自底向上或按关注模块跳读，每篇子文档都包含源码路径、子组件设计、SVG 架构/时序/泳道图和真实踩坑清单：

| 篇目 | 覆盖源码目录与核心主题 | 适合解决什么问题 |
|---|---|---|
| **总纲（本篇）** | 全局三语言分层 + OpenViking vs `asset-llm-wiki` 六维对比 | 快速建立全景边界，决定选型与借鉴方向 |
| [深挖（一）：VFS 与解析摄入管线](/posts/openviking-vfs-and-ingestion-pipeline.html) | `viking_fs`、`crates/ragfs`、`parse`、`queuefs`；`viking://` 三域、OKF Frontmatter、事件驱动自底向上 DAG 摘要 | 设计虚拟文件系统、多模态解析与宽目录防雪崩刷新 |
| [深挖（二）：检索引擎与 C++ 原生向量索引](/posts/openviking-hierarchical-retrieval-and-vector-engine.html) | `retrieve`、`context_assembler`、`src/index`、`src/store`；单次全局召回 + `DirIndex` 下推、ABI3 SIMD Flat 引擎 | 理解为何移除递归检索、如何做 Dense+Sparse/时间衰减与原生标量过滤 |
| [深挖（三）：会话提交与自进化记忆引擎](/posts/openviking-session-and-memory-evolution.html) | `session`、`compressor_v3`、`ExtractLoop`、`StreamingMemoryUpdater`；两阶段提交、ReAct `StrPatch` 与 Skill 演化 | 设计多轮会话压缩、受限 DSL 补丁合并与跨会话记忆冲突治理 |
| [深挖（四）：控制面、隐私加密与踩坑实录](/posts/openviking-server-control-plane-and-pitfalls.html) | `server`、`auth`、`privacy`、`crypto`、`concurrency`、`observability`；角色拆分、三级锁、`OVE1` 加密 | 规划多租户隔离、隐私脱敏、信封加密与跨语言生产排障 |

## 三处关键源码纠偏（别再套用旧版认知）

核对 `c8b5f84` 主干源码后，有三处广泛流传的早期架构描述已经过时，阅读子篇前先统一基线：

1. **检索已不再做 heap 递归目录树下钻。** 当前 `HierarchicalRetriever` 对每条 `TypedQuery` 只执行**一次全局向量/BM25 召回**，通过 C++ 标量 `DirIndex` 前缀树直接下推路径前缀与深度过滤；L0/L1/L2 多桶预算装配独立到了 `context_assembler`，且原生 C++ 引擎（`src/index/`）**仅支持 Flat 暴力扫描**，不支持 HNSW。
2. **记忆演化已升级为 V3 ReAct Patch-Merge 引擎。** 旧版两段式 `MemoryExtractor` → `MemoryDeduplicator` 已被 `SessionCompressorV3` + 3 轮 ReAct `ExtractLoop` + 受限 Python DSL `StrPatch` 取代；全部 9 类内置记忆（含 `trajectories`/`experiences`）均落在 `viking://user/{user_space}/memories/...`，`viking://agent/` 仅存 `skills`/`tools` 资产。
3. **运行形态已彻底收敛为 Server-First。** `LocalClient` 已移除，客户端统一为 HTTP SDK（`openviking-sdk`）与 Rust CLI（`crates/ov_cli`）；`crates/ov_svr` 不是独立 HTTP Server，而是 Volcengine SigV4 签名与 HTTP 原语的 PyO3 加速层。

## OpenViking 三语言四层全景架构

OpenViking 把计算密集与系统级能力下沉到 Rust 和 C++，把 LLM 编排与多模态工作流留在 Python Asyncio，整套系统按职责切分为四层，正好对应四篇深挖子篇。

{{< fig "diagrams/01-openviking-layered-panorama.svg" "OpenViking 三语言四层全景架构：Python 编排控制面、三大业务引擎，下沉对接 Rust ragfs 存储栈与 C++ ABI3 原生向量/LevelDB 引擎" >}}

这套三语言分层的收益很直观：Python 侧保持了极快的 Prompt、解析器和业务迭代速度；Rust `ragfs` 接管了多存储挂载、路径锁、信封加密和正则隐私扫描；C++ ABI3 扩展通过多 SIMD 变体（`AVX512 > AVX2 > SSE3 / NEON`）和 CRoaring Bitmap 保证了无外部依赖时的本地检索吞吐。代价也同样直接：单次文件读写需要穿过 Python 线程池 → PyO3 → Rust Tokio `block_on`，多处路径常量和锁契约必须在 Python 与 Rust 间人工保持同步。

## OpenViking vs asset-llm-wiki 六维深度对比

`asset-llm-wiki` 当前（V6）是一套基于 Spring Boot 3.4 + MyBatis + MySQL 8（19 张物理表）+ Caffeine 的企业资产型 LLM Wiki。两者共享「写时预编译 + L0/L1/L2 分层披露」的核心思路，但在六个关键架构决策上走向了不同方向。

{{< fig "diagrams/02-openviking-vs-asset-llm-wiki.svg" "OpenViking 与 asset-llm-wiki 六大架构分叉点对照：存储范式、编译管线、检索装配、记忆演化、防腐治理与隐私运维的取舍差异" >}}

| 对比维度 | OpenViking（`c8b5f84`） | `asset-llm-wiki`（V6） | 核心差异与取舍 |
|---|---|---|---|
| **产品定位** | 通用 Agent 上下文数据库（资源 + 会话记忆 + Skill） | 垂直企业资产知识库（品牌规范 / IP / 素材 / 产物血缘） | 前者重广度与多模态覆盖；后者重结构化规范一致性 |
| **存储与事务** | Rust `ragfs`（文件树）+ C++ LevelDB/VectorDB 双引擎；无跨引擎 2PC | MySQL 8 单库 19 张表 + 物化路径；本地 ACID 短事务 + 乐观锁 | OpenViking 依赖事后一致性修复；`asset-llm-wiki` 强一致且零 N+1 |
| **L0/L1/L2 落盘** | 目录下物理落盘 `.abstract.md` / `.overview.md`（OKF Frontmatter）+ 原文 | 主表 `asset_node`(L0) + `asset_node_content`(L1/L2) + `asset_raw_source` 冷热拆表 | 文件系统对外部工具友好；关系拆表对批量 SQL 与权限过滤更友好 |
| **摄入与编译** | 10+ 格式多模态解析 + 事件驱动自底向上 DAG 摘要 + 宽目录采样 | 仅 Markdown/文本；Outbox 事务外编译（`locked_until` 僵死回收）+ 4 类事实 Grounding | OpenViking 赢在多模态与目录汇聚；`asset-llm-wiki` 赢在确定性事实校验 |
| **检索与装配** | `IntentAnalyzer` 拆解 + C++ SIMD Dense/Sparse + Rerank + 1600 tok `ContextAssembler` | Aho-Corasick 品牌消歧（90-token 卡 + scope）+ L0/L1/L2 常量 SQL + 本地 128 维向量兜底 | OpenViking 召回与跨轮去重更强；`asset-llm-wiki` 在多品牌硬边界消歧更稳 |
| **记忆与自进化** | 两阶段提交 + Working Memory v2 + ReAct `StrPatch` + 9 类记忆 + Skill/Experience 演化 | 仅单轮问答回写 `AGENT_ARTIFACT`（强制 `DRAFT_ARTIFACT` 隔离） | OpenViking 有完整的会话记忆引擎；`asset-llm-wiki` 尚缺多轮会话与补丁更新 |
| **冲突与防腐化** | 依赖 LLM 二次 PatchMerge 裁决 + 7 天半衰期事件衰减；无下游血缘标旧 | 正交三态 + 4 种解冲突策略 + 5 跳 BFS 级联 `STALE` + 7 天 SLA 隔离 + 消费侧防火墙 | `asset-llm-wiki` 在企业知识防腐化与确定性血缘治理上明显更深 |
| **安全隐私与运维** | `AuthPlugin` 三模式 + `DataAccessScope` + `PrivacySanitizer` + `OVE1` 信封加密；三语言运维重 | 预设身份头（支持 fail-closed 开关）+ 4 位掩码 ACL + 独立 `AclGrantCache`；单栈极简运维 | OpenViking 生产安全隐私完备；`asset-llm-wiki` 运维门槛低但缺加密脱敏 |

## 给工程选型与演进的四个直接判断

基于上述对比，如果团队要在两套路线间做技术选型或架构演进，可以直接按四个边界裁决：

1. **通用多模态个人/团队 Agent 底座优先借鉴 OpenViking。** 它在多模态解析、事件驱动自底向上目录摘要、意图拆解 + Rerank + 跨轮冷却装配以及 ReAct `StrPatch` 长期记忆演化上已经跑通完整闭环。
2. **强规范、强血缘、低运维成本的企业业务库优先守住 `asset-llm-wiki` 的关系底座。** 单库 ACID 事务、乐观锁、正交三态、5 跳 BFS 级联标旧与 `FreshnessFirewall` 避免了双写漂移与三语言跨进程排障噩梦。
3. **两者的能力天然互补，不需要推倒重来。** `asset-llm-wiki` 最值得吸收的不是把 MySQL 换成 Rust VFS，而是把 OpenViking 的四项高层机制引入现有 Java 单体：多模态解析前处理、`IntentAnalyzer` + 外部 Embedding/Rerank + `ContextAssembler` 预算装配、带 `StrPatch` 增量修订的轻量 Session/Memory 引擎，以及生产级 `PrivacySanitizer` + API Key/KMS 安全基线。
4. **落地时要主动绕开 OpenViking 源码里已经暴露的典型坑。** 包括 `ls()` 默认上限 1000 引发的内部截断、本地向量文件锁阻断多 Worker 扩容、LevelDB 强同步 `sync=true` 的写放大，以及进程内合批器在多副本下失效导致的并发冲突。

接下来请按需进入各子篇源码拆解：[（一）VFS 与摄入管线](/posts/openviking-vfs-and-ingestion-pipeline.html)、[（二）检索与 C++ 向量引擎](/posts/openviking-hierarchical-retrieval-and-vector-engine.html)、[（三）会话提交与自进化记忆](/posts/openviking-session-and-memory-evolution.html)、[（四）控制面、隐私加密与踩坑实录](/posts/openviking-server-control-plane-and-pitfalls.html)。
