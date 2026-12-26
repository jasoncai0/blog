---
title: "OpenViking 深挖（三）：两阶段会话提交、ReAct Patch-Merge 记忆引擎与 Skill 自进化"
date: 2026-12-26T22:03:00+08:00
summary: "基于 OpenViking HEAD c8b5f84 源码，拆解 V3 会话压缩与记忆演化引擎：两阶段归档租约、Working Memory v2、ReAct ExtractLoop 与受限 Python DSL StrPatch、9 类内置记忆 Schema、流式窗口合批及 5 处工程踩坑点。"
tags: ["memory", "agent", "context-engineering", "architecture"]
---

OpenViking（HEAD `c8b5f84`）已经把早期「提取器 + 去重器」的两段式记忆管线彻底重构为两阶段异步会话提交、`SessionCompressorV3`、ReAct Patch-Merge（`ExtractLoop`）以及 Experience/Skill 双分支自进化引擎。下文基于 `openviking/session/` 与 `openviking/retrieve/memory_lifecycle.py` 源码，逐层拆解它的归档租约、工作记忆守卫、受限 Python DSL 补丁、流式窗口合批和 5 处生产踩坑点。本文是 [OpenViking 全景架构与对比系列](/posts/openviking-architecture-overview-and-comparison.html) 第 3 篇。

## 架构演进纠偏：从两段式提取到 V3 ReAct Patch-Merge

早期文档和社区分析常把 OpenViking 的记忆写入概括为 `MemoryExtractor` 抽事实、`MemoryDeduplicator` 做语义去重。在当前主干 `c8b5f84` 中，这套两段式结构已被 **`SessionCompressorV3` + ReAct Patch-Merge 引擎（`ExtractLoop`）** 取代：模型先预读已有记忆卡片，再通过受限 Python DSL 直接发出创建、行级补丁（`StrPatch`）、删除、替换和双向链接操作，把「提取」与「合并」合二为一。

长期记忆的 Schema 与命名空间也在 V3 中完全收口，全部内置模板存放在 `openviking/system_assets/memory/memory_templates/builtin/`，共 9 类 YAML 定义：

- **7 类默认启用 Schema**：`profile`（单例用户画像）、`preferences`（稳定偏好与常驻指令）、`entities`（第三方人/组织/对象卡）、`events`（`add_only` 原子事件）、`cases`（可训练/可评估案例）、`trajectories`（任务多步执行轨迹）与 `experiences`（可复用执行策略）。
- **2 类默认禁用 Schema**：`skills` 与 `tools`，用于记录技能和工具调用经验，需显式开启。
- **2 类历史 Schema 已退役**：早期的 `soul` 与 `identity` 已从默认注册表移除，不再参与在线提取。
- **三类 URI 命名空间严格隔离**：全部长期记忆统一落在 `viking://user/{user_space}/memories/...`，其中 `Self` 空间使用 `{user_id}`，`Peer` 空间使用 `{user_id}/peers/{peer_id}`；`viking://agent/` 只保存 `skills` 与 `tools` 资产，不存放任何长期记忆。

## 两阶段会话提交与并发分支时序

为了不让耗时的 LLM 记忆提取阻塞用户继续发消息，OpenViking 在 `openviking/session/session.py` 中把一次会话提交拆成「同步快速归档（Phase 1）」和「异步队列消费（Phase 2）」两个阶段。

{{< fig "diagrams/01-session-two-phase-sequence.svg" "两阶段会话提交、Working Memory v2 与 ReAct Patch-Merge 记忆演化时序" >}}

### Phase 1：持锁切分、租约发布与立即放锁

`Session.commit_async()` 负责同步阶段的持久化与入队，整个临界区严格受 `_SESSION_PHASE1_LOCK_TIMEOUT_SECONDS = 30.0` 约束：

1. **持 Session 锁切分窗口**：获取 30s Session 锁后，按 `turn_budget` 或 `keep_recent_count` 将当前对话切分为「待归档分片」与「留在活跃上下文的最近消息」。
2. **写入不可变归档并计算校验和**：将待归档消息序列化写入 `archive_NNN/messages.jsonl`，同时计算内容的 `sha256` 摘要（`archive_messages_sha256`），供后续恢复与防篡改校验。
3. **独立租约写就绪态并即刻放锁**：通过 `pathlock_acquire_exact` 获取独立的 `publication_lease`，在元数据中写入 `phase1.status=ready` 与 `messages_sha256`，随后**立即释放 Session 锁与租约**，允许新消息无阻塞写入。
4. **投递保序任务队列**：创建 `TaskTracker` 记录并向 `QueueManager.SESSION_COMMIT` 投递提交任务（带 `group_key` 保序），接口直接返回 `task_id`。

### Phase 2：Working Memory v2 与长期记忆并发双分支

后台 Worker 消费 `SESSION_COMMIT` 队列后进入 `resume_queued_commit()`，校验 `messages_sha256` 并加载断点 `completed_memory_steps`，随后并发启动两条独立分支：

- **分支 A（Working Memory v2 增量更新）**：实现于 `openviking/session/working_memory.py`。它把会话工作记忆固定为 7 个结构化章节（`Session Title`、`Current State`、`Task & Goals`、`Key Facts & Decisions`、`Files & Context`、`Errors & Corrections`、`Open Issues`），要求模型逐段输出 `KEEP`、`UPDATE` 或 `APPEND` 操作，再写回 `.overview.md` 与 `.abstract.md`。
- **工作记忆防退化守卫**：服务端并不盲信模型输出，而是内置了多道硬守卫：`Errors & Corrections` 强制只允许 `APPEND`（`UPDATE` 会被降级提取新增条目）；`Files & Context` 若 `UPDATE` 丢弃了已有文件路径会被直接拒绝；`Session Title` 漂移过大会回退为 `KEEP`；`Key Facts & Decisions` 超过 25 条或 1500 tokens 时会限流 `APPEND` 并强制要求压缩合并。
- **分支 B（长期记忆分批提取与断点续跑）**：调用 `SessionCompressorV3.extract_long_term_memories()` 对归档消息分批提取。每完成一批即持久化 `completed_memory_steps`（记录已完成的 `message.id` 集合），进程崩溃重启后可直接跳过已完成消息续跑，避免重复调用 LLM。

## ReAct ExtractLoop、受限 Python DSL 与流式窗口合批

分支 B 的核心引擎在 `openviking/session/memory/extract_loop.py` 与 `extraction_output_protocol/python_protocol.py`。OpenViking 没有让模型输出冗长的整篇 JSON 覆盖旧文件，而是设计了一套带预读、沙箱 DSL 与自愈回路的补丁协议。

### Prefetch 预读与受限 Python DSL

- **Prefetch 压缩上下文**：在进入 ReAct 循环前，`prefetch()` 自动预执行 `ls`、`read` 与向量召回（`topn=5`），将命中的已有记忆文件分配短 `page_id` 映射，减少模型在长 URI 上的拼写出错率与输入 token 开销。
- **有限迭代 ReAct 循环**：`ExtractLoop` 默认 `max_iterations = 3`。模型在每轮中可以调用只读工具补充查看记忆，也可以直接输出一段受限 Python DSL 脚本，描述新建、行级 `StrPatch`（`SearchReplaceBlock` / `DeleteBlock`）、删除、1:1 替换、双向 `links` 维护以及目录合并。
- **沙箱执行与防放大上限**：DSL 解析器在 AST 层严格限制仅允许 `_SAFE_BUILTINS` 中的安全内置函数与 `sdk.*` 声明方法，并对表达式求值施加上限（1MB），防止模型生成的字符串乘法或嵌套表达式引发内存放大攻击。
- **Refetch 与 Patch Repair 自愈**：当 `SearchReplaceBlock` 在目标文件上匹配失败时，引擎不会直接丢弃整轮结果，而是自动重新 `refetch` 目标文件的最新内容，并将行号差异回灌模型触发 patch repair（动态延长一次迭代额度）完成自愈。

### StreamingMemoryUpdater 窗口合批与精确批锁落盘

提取出的操作集不会直接裸写底层存储，而是经过 `StreamingMemoryUpdater`（`openviking/session/memory/streaming_memory_updater.py`）和 `MemoryUpdater`（`memory_updater.py`）两级收口：

1. **追加型记忆免合批直写**：对于 `operation_mode == "add_only"` 的类型（例如 `events`），由于不存在原地编辑冲突，直接绕过窗口缓冲落盘，降低延迟。
2. **可变记忆按维度窗口合批**：可变记忆按 `(peer_id, memory_type)` 分组进入内存微批队列，默认满 **8 条** 或等待 **10s**（`max_wait_seconds = 10.0`）触发一次刷盘。
3. **冲突检测与二次 LLM 合并**：当同一批中出现跨会话并发修改，或同一 URI 同时存在编辑/删除/替换竞争时，触发二次 LLM 调用 `PatchMergeContextProvider` 重新合成冲突补丁。
4. **300s 精确多路径批锁与悬挂引用守卫**：`MemoryUpdater` 汇总本次触及的全部文件与关联链接端点，一次性申请精确多路径批锁（`_MEMORY_APPLY_LOCK_TIMEOUT_SECONDS = 300.0`），按序落盘、迁移 `links`/`backlinks`，通过 `filter_valid_links()` 剔除指向已删除文件的悬挂引用，最后触发异步向量化与目录摘要刷新。

## Skill / Experience 双分支自进化与热度评分现状

除了常规用户记忆，OpenViking 在 `compressor_v3.py` 与 `openviking/session/train/components/` 中内置了两条面向 Agent 能力演化的后台闭环，分别沉淀策略经验与可执行技能。

{{< fig "diagrams/02-memory-schema-and-evolution.svg" "9 类内置记忆 Schema、Self/Peer 命名空间与 Experience/Skill 双分支自进化闭环" >}}

- **Experience 策略自进化（`agent_evolution_enabled=True`）**：当会话包含具体任务与工具执行证据时，先产出 `cases`；随后由 `TrajectoryRolloutAnalyzer` 归因分析生成 `trajectories`；再进入 `StreamingPolicyTrainer`，由 `ExperienceGradientEstimator` 计算策略梯度，交给 `PatchMergePolicyOptimizer` 增量修补 `experiences` 文档。每次修补都会写入 `OpenViking-Experience-Trajectory-Map` 血缘头，记录该条经验源自哪些历史轨迹。
- **Session Skill 技能自进化（`session_skill_extraction_enabled=True`）**：在允许 `Self` 记忆提取的会话中，`SessionSkillContextProvider` 从工具调用与排错记录里提取 `skill_gradients`，去重后交由 `SkillOperationUpdater` 直接维护 `viking://agent/skills/` 下的 `SKILL.md`，供后续会话渐进加载。
- **热度衰减（`hotness_score`）源码核实**：`openviking/retrieve/memory_lifecycle.py` 已经实现了基于访问频次与时间衰减的热度函数：

```text
hotness_score = sigmoid(log1p(active_count)) * exp(-ln(2) / 7.0 * age_days)
```

默认半衰期为 `DEFAULT_HALF_LIFE_DAYS = 7.0` 天，返回值落在 `[0.0, 1.0]`。但全仓检索结果证实，该函数目前**仅用于记忆健康度统计 API 的冷/温/热分类，尚未接入在线检索排序链路**（`HierarchicalRetriever` 排序阶段并未乘入 `hotness_score`），生产环境不能指望它自动压低陈旧记忆的召回权重。

## 5 处真实工程踩坑点

结合 `c8b5f84` 源码实现，以下 5 处边界问题在多 Worker 部署、异构模型接入或小上下文窗口场景下最容易踩坑：

1. **LLM 调用链放大与 32768 输出上限硬编码**：单次会话提交可能串联 Working Memory v2、`ExtractLoop`（最多 3 轮 + 自愈重试）、冲突 `PatchMergeContextProvider` 以及自进化梯度估计，调用量呈倍数放大；同时 `extract_loop.py` 硬编码了 `_DEFAULT_EXTRACTION_MAX_OUTPUT_TOKENS = 32768`，接入最大输出仅支持 4096 或 8192 的模型（如部分开源小模型或旧版 API）会直接触发参数校验报错，必须在配置中显式覆写输出上限。
2. **流式合批器为进程本地态，多 Worker 并发易致补丁失败**：`StreamingMemoryUpdater` 与 `StreamingPolicyTrainer` 的缓冲窗口都驻留在单进程内存中，跨 Worker 实例没有共享合批队列。多副本水平扩容时，不同 Worker 会绕过窗口合批直接竞争同一份记忆文件，导致后到的 `StrPatch` 行号失效并频繁触发修补重试。
3. **高冲突场景与模板变更直接整批回退抛 `ConflictError`**：在 `streaming_memory_updater.py` 中，如果同一批操作出现多个替换目标竞争同一文件（`disputed`）、被替换文件同时被编辑（`contested`），或底层模板快照在读取后发生变更，引擎无法安全合并，会直接回退整批写入并抛出 `ConflictError`，上游需要具备任务级重试能力。
4. **Phase 1 无回滚孤儿归档 + Phase 2 超时仍写 `.done`**：Phase 1 在写入 `archive_NNN/messages.jsonl` 后若租约申请或入队失败，不会删除已落盘的归档目录，可能留下孤儿 archive；更隐蔽的是 Phase 2 末尾调用 `tracker.wait_for_task_work(timeout=1800.0)` 等待下游向量化与语义索引，**超时后仅记录 `DEADLINE_EXCEEDED` 日志，随后仍把任务标为 `ok` 并写入 `.done` 终态标记**，导致调用方以为提交已完成、但新记忆在向量索引里尚未可见的窗口期。
5. **`Message.estimated_tokens` 低估工具调用且忽略图片**：`openviking/message/message.py` 明确注释了当前估算器的已知缺陷：`ToolPart` 的 `tool_id` 和 `tool_name` 在拼装 Prompt 时会出现两次（`toolUse` + `toolResult`），每次工具调用会低估约 10–20 tokens，且 `ImagePart` 完全不计入 token 估算。在 128k 大窗口下误差可忽略，但在 8k/16k 预算或高频工具调用会话中容易触发上下文超支，建议按工具调用次数额外预留安全 buffer。

上一篇：[OpenViking 深挖（二）：检索与 C++ 向量引擎](/posts/openviking-hierarchical-retrieval-and-vector-engine.html) ｜ 下一篇：[OpenViking 深挖（四）：控制面、隐私加密与踩坑实录](/posts/openviking-server-control-plane-and-pitfalls.html)
