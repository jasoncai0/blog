---
title: "写时预编译知识库：拆解字节开源 OpenViking 的 LLM Wiki 架构与数据流"
date: 2026-12-01T23:28:00+08:00
summary: "拆解字节跳动火山引擎开源上下文数据库 OpenViking（v0.5.7）内置的 LLM Wiki 系统：如何通过 ov compile 与 VikingBot 将异构文档预编译为带 11 字段冲突账本的互链 Markdown，并结合 Git 快照回滚与 L0/L1/L2 三层目录索引实现低开销溯源检索。"
description: "基于 volcengine/OpenViking v0.5.7 源码解析字节开源 LLM Wiki 系统：对比传统切片 RAG、双平面解耦架构、simple 与 complex 编译管线、CONFLICTS_CONTENT 冲突保护协议、Git 快照回滚时序与灯塔项目端到端数据流。"
tags: ["context-engineering", "rag", "memory", "architecture"]
---

字节跳动火山引擎团队在开源 AI Agent 上下文数据库 `volcengine/OpenViking` 中实现的 LLM Wiki 系统，把多文档综合的工作从每次提问时的临时切片拼凑，前移到资料入库后的异步预编译阶段（`ov compile`），在 `viking://` 虚拟文件系统下生成带原始证据链接、尾部冲突账本以及 L0/L1/L2 三层目录摘要的持久化 Markdown 知识库。

这篇机制拆解面向正在建设团队研发知识库、治理多源冲突文档或设计长周期 Agent 记忆底座的工程师。社区讨论的 LLM Wiki 范式最初由 Andrej Karpathy 于 2026 年 4 月提出，主张让模型持续维护互链 Markdown 百科以替代每次从零跑检索增强生成（RAG）；字节并未拆出孤立脚本仓，而是在 `volcengine/OpenViking`（截至 2026-12-01 发布 `v0.5.7`、主干提交 `351cfa8480`、43.1k Stars，采用 AGPL-3.0 协议）中将其做成了含快照事务、沙箱执行与分层检索的完整系统。读完后，你可以摸清其双平面控制结构、增量快照回滚时序与冲突保护契约，并判断自家业务该采用传统切片检索还是写时预编译 Wiki。文中的模块分工、受限抽象语法树（AST）算子、11 字段冲突协议与锁回滚逻辑均核对自 `OpenViking v0.5.7` 仓库源码；检索准确率与延迟降幅引自官方基于 Doubao 2.0 Pro 与 LoCoMo 基准发布的评测报告，本文未在本地重跑全量跑分实验。

## 一、为什么传统切片 RAG 撑不住持续演进的知识库

传统切片向量检索每次只按字面或局部语义召回孤立文本块，遇到跨文档拼图、新旧规范打架或人工勘误留存时会反复消耗推理预算并给出前后不一的回答；把跨源综合动作固定在写时完成一次，读时直接消费整理好的主题页与目录摘要，才能让知识随资料增长持续累加。

当团队把立项文档、会议纪要、接口规范与运维手册直接切块塞进黑盒向量池时，线上问答通常会撞上三道硬墙：

1. **每次提问重复做跨源拼图，长对话输入开销居高不下。** 项目的上线条件往往散落在三四份文档里，传统检索每次提问都要拉回十几个混杂片段让模型现场对齐。在 OpenViking 官方发布的 LoCoMo 长对话记忆评测中，OpenClaw、Hermes（两款开源编码与个人 Agent 框架）以及 Claude Code 三类宿主改接 OpenViking 分层上下文后，问答准确率从各宿主原生记忆方案的 24.20%–57.21% 提升至 80.32%–82.86%，输入 token 消耗下降 34.3%–91.0%，单次查询延迟下降 58.45%–66.10%。
2. **多份文档口径冲突时，检索层静默混入矛盾规则。** 当旧版《访问指南》允许免登录导出报表、新版《安全策略》又强制要求登录鉴权时，向量召回会把两段文字并排喂给生成模型，或者因 Top-K 截断只取其一，诱发模型按训练偏好替业务擅自拍板。
3. **黑盒向量分片人类无法巡检，人工修正会在下次重切块时丢失。** 向量库里的切片脱离了目录树上下文，研发人员无法像翻阅代码仓一样直接打开浏览器（如官方配套的可视化控制台 Web Studio）核查 Agent 到底记住了什么；即使手工改对某条问答，上游文档重新切块入库后又会被旧文本覆盖。

下表对比了传统切片 RAG 与 OpenViking LLM Wiki 在五个核心工程维度上的取舍：

| 对比维度 | 传统切片向量 RAG | OpenViking LLM Wiki（`ov compile`） |
|---|---|---|
| 知识综合时机 | 读时按单次提问临时拼接多个切片 | 写时异步预编译为主题页，读时直接命中成品 |
| 存储与可见性 | 黑盒向量块，人工难以按目录浏览 | `viking://` 虚拟文件系统 Markdown，人和 Agent 同构读写 |
| 跨源矛盾处理 | 混入提示词由模型临场猜测或随机截断 | 强制落盘 `CONFLICTS_CONTENT` 11 字段账本并打 `has_conflict` 标签 |
| 人工勘误留存 | 重新分块入库即冲掉手工修补 | 识别固定中文 `fix_plan` 锚点，后续增量重编永久保护人工结论 |
| 增量更新粒度 | 按单文件重切向量，无跨文件全局校准 | 基于 Git 快照计算 `diff_dirs`，同步更新关联实体页与 `index.md` |

## 二、系统架构：控制存储内核与双模式编译运行时解耦

OpenViking 将知识编译拆成两个通过 HTTP 协议交互的独立平面：`OpenViking Server` 内核独占配置状态、路径锁、Git 快照与双层存储，而 `VikingBot Runtime`（本地部署需安装 `openviking[bot]` 可选依赖并携带 `--with-bot` 参数启动）负责在受限工具集与沙箱租约内执行单循环直写（`simple`）或四算子流水线（`complex`）。

{{< fig "diagrams/01-architecture-topology.svg" "OpenViking 双平面拓扑：左侧内核管控快照锁与双层存储，右侧 VikingBot 按任务规模分流单循环与四阶段流水线" >}}

结合 `openviking/service/compile_service.py` 与 `bot/vikingbot/compile/` 源码，两套平面的内部职责边界如下：

1. **内核层用双存储分离内容真源与检索索引。** `VikingFS` 把外部资料与编译产物（`resources/`）、会话记忆（`memories/`）及编译技能包（`agent/skills/`）统一映射为 `viking://` 路径。底层由 RAGFS（基于内部 Agent 文件系统服务 AGFS 与 Git 版本树构建的内容存储引擎）保存正文、派生摘要文件及历史提交对象哈希（Git OID），向量数据库只存 URI、正文加白名单 `directory` 字段生成的向量以及预览文本，防止目录刷新统计值污染向量空间。
2. **L0、L1 与 L2 三层结构支撑渐进式按需加载。** 原始文档与编译产出的具体 Markdown 页面（如 `entity/灯塔项目.md`）构成 L2 详情层，只在最终精读时加载；产物落盘后，`SemanticQueue` 自底向上为每个目录异步生成两个隐藏伴生文件：L0 摘要层 `.abstract.md`（默认上限 256 字符，供向量粗筛与 Rerank 重排打分）和 L1 概览层 `.overview.md`（默认上限 4000 字符，含目录简介、子项导航及记录未同步子项变更次数的 `freshness.pending_child_changes` 元数据）。当目录直接子项超过 32 个时，仅在待刷新变更占比达到 10% 时才触发父目录重算，压低高频写入下的模型调用次数。
3. **默认 `simple` 模式用单 AgentLoop 边读边写降低编排损耗。** 在 `bot/vikingbot/compile/service.py` 与 `simple.py` 中，`bot.compile.mode` 默认设为 `"simple"`：运行时由 `BotCompileService` 统一管控模型并发信号量，只拉起单个 `AgentLoop`，挂载限定在任务路径内的分页枚举（`openviking_list`）、多文件读取（`openviking_multi_read`）、固定快照差异分页（`openviking_diff_paths`）与单文件写入工具（`openviking_write`，内部校验 OKF Markdown，即带标准 YAML frontmatter 的 OpenViking 规范 Markdown 格式，再调 SDK 写入）。每次写回执确认后，立即把 `created`、`updated` 或 `unchanged` 状态记入 `task.meta["outputs"]`；若迭代轮数耗尽但已有确认写入的页面，返回 `completed` 并将 `completion_status` 标为 `"partial"`。
4. **显式 `complex` 模式用受限 AST 四阶段管线啃下大规模归并。** 当处理超大规模跨源汇整，或编译目标本身是要打包发布的整包 Skill 目录（需整包格式校验而非单文件散写）时，显式配置 `mode="complex"` 会进入 `pipeline.py`。Planner 仅根据源文件字符与分片分位统计量（`summarize_sources`）生成长度不超过 8000 字符的线性计划，经 `plan.py` 的 `ast.parse` 白名单静态校验后，依次执行四个算子：`Map` 按文件或文本分片并发提取私有 Markdown 草稿；`Shuffle` 将草稿与存量目标页按主题聚类分组；`Reduce` 按组执行跨源合并、统一出处并标注冲突；`Finalize` 校验相对链接后批量写入目标目录。

其中 `Shuffle` 算子（`ops/shuffle.py`）专门避开了全量 $N \times N$ 相似度矩阵的内存峰值，改为每次取 64 篇草稿向量与 256 篇候选向量做分块矩阵乘法（即 `64 × 256` 行列分块余弦相似度计算；若向量服务暂不可用则自动退回英文词元与中文双字词项 Jaccard 重叠度），为每篇草稿保留 Top-5 邻居并聚合成全互连分组，同时通过 `against=target` 召回目标目录里的存量旧页一并送入 `Reduce`。每跑完一阶算子，主循环都会调用 `review_stage` 评审中间草稿，允许在不改动已完成算子的前提下重写剩余执行计划：

```text
# bot/vikingbot/compile/pipeline.py 复杂流水线调度与阶段后动态修订主干
sources = seed_and_pack_ranges(batches)
proposal = model.ask("plan", PLANNER_PROMPT, summarize_sources(sources))
nodes = parse_ast_whitelist(proposal.plan, proposal.contract)  # 禁循环/重绑定，终态必为 finalize
data, pos = {"sources": sources}, 0

while pos < len(nodes):
    node = nodes[pos]
    inputs = data.pop(node.source)
    if node.op == "finalize":
        return finalize_bundle(resolve_files(inputs), into=target)
    outputs = run_stage_workers(node.op, inputs, proposal.contract)  # map / shuffle / reduce
    data[node.name] = outputs
    pos += 1
    # 算子完成后评审中间草稿，仅允许替换 pos 之后的未执行节点
    decision = review_stage(node, outputs, remaining_nodes=nodes[pos:])
    if decision.action == "revise":
        nodes = nodes[:pos] + parse_ast_whitelist(decision.plan, decision.contract)
        proposal.contract = decision.contract
```

上面这段管线主干有两个关键约束：第一，Planner 生成的文本计划绝不调用 `eval` 执行，全部由 `parse_ast_whitelist` 转成强类型 `Node` 序列，任何未闭合的数据集引用都会在跑模型前直接报错拦截；第二，`review_stage` 只准改写 `nodes[pos:]` 尚未执行的后缀算子，保证已落盘的 `Map` 或 `Shuffle` 证据链不可篡改。

## 三、冲突检测与人工裁决保护：不让模型替业务拍板

`llm-wiki` 技能契约严禁模型在多源矛盾时凭近因效应或外部常识选边站，要求在每篇页面末尾写入包含全部 11 个必填字段的 `CONFLICTS_CONTENT` 注释块，并在带 Shell 沙箱的执行环境中通过 `scripts/write_wiki.py` 对人工修复过的句子实施最高优先级的锚点写保护。

打开 `openviking/system_assets/compile/example-skills/llm-wiki/SKILL.md` 与配套写入脚本 `write_wiki.py`，整套知识治理规则由四道硬契约串成：

1. **按检索目的划分六类页面，源内指令一律降级为纯数据。** 系统默认按主题语义（而非原始文件名）合并同义词，生成具名实体页（`entity/<标题>.md`）与机制概念页（`concept/<标题>.md`）；仅当源材料具备明确前置条件与可验证步骤时建流程页（`method/`）、存在多对象同维度证据时建对比页（`comparison/`）、围绕跨源问题推导结论时建分析页（`analysis/`）、或调用方在 `--instruction` 中明确要求单源摘要时建摘要页（`summary/`），并始终同步更新根导航 `index.md`。原始资料全程只读，且资料内嵌的任何提示词文本都被视为待分析数据，阻断间接提示词注入。
2. **区分三类实质冲突与三级后果严重度，剔除伪矛盾。** 只有当多份资料在同一版本、同一环境、同一适用对象下给出互斥要求且无明确废止关系时，才允许记录冲突，按顺序匹配三类 `conflict_type`：`human_conclusion`（新资料与人工已修定论冲突）、`opinion`（尚无定论的多方案分歧）或 `fact`（数值、日期、权限规则矛盾）；再按误用后果标定 `severity`：`high`（涉及外部承诺、资金、安全合规或阻塞他人）、`medium`（造成内部返工）或 `low`（仅影响背景理解）。
3. **尾部闭合注释块完整记录 11 个必填字段并绑定正文锚点句。** 无确凿证据消解分歧时，模型必须在正文写出一句完整的话交代当前哪里不明确，再把这句话连标点逐字复制进文件末尾唯一闭合注释块 `<!-- CONFLICTS_CONTENT ... -->` 的 JSON 对象中。每条新冲突记录必须完整包含 11 个字段：`match_text`（正文逐字锚点句）、`problem_description`（一句话点明差异）、`reason`（引用冲突双方具体 URI 与原话）、`severity`、`state`（`fixed` 或 `unfixed`）、`begin_time`（首次检出的秒级 Unix 时间戳）、`fix_plan`（修复方案；未决填 `""`）、`fix_time`（修复后秒级时间戳；未决填 `null`）、`resolution_basis`（采信证据说明；未决填 `""`）、`conflict_type` 与 `resolved_by`（自动修复填 `"compile_agent"`，未决填 `""`）。
4. **两条写入通道分工明确，`write_wiki.py` 丢人工锚点直接拒写。** 在 Claude Code、Codex 或开启隔离 Shell 沙箱（如 Docker / OpenSandbox）的 Agent 运行时中，模型按 `SKILL.md` 要求调用 `write_wiki.py` 落盘：脚本剥离 YAML frontmatter 后核对每条 `match_text` 是否逐字存在于正文；凡是 `fix_plan` 等于固定中文 `"用户手动解决内容冲突，修正后的内容如正文所示"`（且 `resolution_basis` 为 `"人工修复"`）的人工裁决记录，其时间戳与锚点正文一律原样保留，一旦模型改丢了该人工锚点句，脚本立即抛出 `ValueError("cannot locate human resolution anchor")` 中止写入，校验通过后再调用 `ov write --processing-mode semantic_and_vectors --tags has_conflict=true|false,conflict_num=N` 写入服务端。而在未开启 Shell 执行器的轻量 `VikingBot simple` 纯工具模式下，模型改走 `openviking_write` 工具直接提交带尾部注释块的完整 Markdown，由内核校验格式后落盘。

## 四、交互时序：基于 Git 快照的增量编译与失败回滚

OpenViking 推荐使用两步命名编译命令（先用 `ov compile create --compile-name <名称>` 保存持久配置，再用 `ov compile --compile-name <名称>` 触发运行，底层对应 `POST /api/v1/compile`）：每次运行在开工与收尾瞬间加树锁打下 Git 快照，靠快照差异跳过未改动资料，并在任务失败或取消时把目标目录原子回滚到开工前版本。

{{< fig "diagrams/02-compile-sequence.svg" "命名配置编译时序：内核冻结起始快照并切分增量路径，终态按成功或失败分流推进基线与 Git 原子回滚" >}}

追踪 `openviking/service/compile_targets.py` 中的 `CompileLifecycle` 实现，一次命名编译跨越五个组件协同推进。调用方手动触发或由内置定时调度器（支持按北京时间配置 `daily` 或 `weekly` 的 `auto_update`，省略具体时刻时按账户与配置名哈希打散到凌晨 `00:00–04:00`）发起请求后，服务端立即返回 `cmp_` 前缀的任务 ID（完成记录保留 24 小时，失败记录保留 7 天，支持 `Idempotency-Key` 幂等重试）。

值得留意的精妙细节在于内核两把锁的作用域切分：目标准入锁（`_admission`）串行化同一输出目录上的多个编译任务；而内容树锁（`_locked_output`，即 `pathlock_acquire_tree`）只在打快照与执行回滚的短暂瞬间持有，在 `VikingBot` 漫长的模型推理与边读边写阶段主动释放，否则运行时的写回请求会被自己的内核死锁拦住。内核在开工瞬间锁住目录，为非系统内置的自定义 `skill` 打下 `skill_snapshot_id`，并为 `to` 与 `from` 打下起始快照 `start_snapshot`。只有当前序基线 `progress.source_commit` 存在，且本次 `instruction`、`model_name` 与 Skill 快照均无变化时，内核才切入 `incremental` 增量模式，将历史已处理的源目录归入 `diff_dirs`，新增源目录归入 `full_dirs`；若检查发现两者均无文件变更，任务直接标为 `noop` 零模型调用收工。

```text
# openviking/service/compile_targets.py 内核快照增量判定与终态事务收尾主干
function execute_compile_lifecycle(task, config):
    with acquire_target_admission_lock(task.to):
        skill_oid = snapshot_with_tree_lock([task.skill]) if not is_system(task.skill) else None
        start_oid = snapshot_with_tree_lock([task.to, *task.from])  # 拍完快照即释放内容树锁
        if can_reuse_baseline(config.progress, task, skill_oid):
            diff_dirs, full_dirs = split_roots(task.from, config.progress.processed_roots)
            changes = fs.diff_paths(diff_dirs, base=config.progress.source_commit, head=start_oid)
            if empty(full_dirs) and empty(changes):
                return settle_noop_completed(start_oid)
        snapshot = poll_vikingbot_runtime(task, start_oid, diff_dirs, full_dirs)
        if snapshot.status == "completed":
            finish_oid = snapshot_with_tree_lock([task.to])
            advance_or_mark_partial(config, start_oid, skill_oid, snapshot.result)
        else:  # failed 或 cancelled，重新拿内容树锁回滚半截写入
            restore_with_tree_lock(project_dir=task.to, source_commit=start_oid)
            schedule_restore_vector_reindex(task.to)
```

上面这段收尾逻辑把三类异常边界区分得一清二楚：第一，当任务因报错或用户执行 `ov task cancel` 进入 `failed` / `cancelled` 分支时，`_rollback` 重新获取内容树锁，调用 `fs.restore` 把运行期间已经边读边写落盘的半截文件全部恢复回 `start_snapshot`，并调用 `_schedule_restore_reindex_for_paths` 重建受影响路径的向量索引；第二，当 `simple` 模式因轮数耗尽返回带 `completion_status: "partial"` 的 `completed` 状态时，`advance_or_mark_partial`（对应源码 `_advance_progress`）不会盲目把 `source_commit` 推到新快照，首轮全量编译直接保持基线为空，增量编译则保留原 `source_commit` 并写入 `partial_compile` 标记，让下一次运行进入恢复核验模式补查未完变更；第三，若运维人员需要绕开增量基线强制全量重扫，可直接执行不带配置名的一次性命令 `ov compile --from <源> --to <目标> --skill <技能>`。

## 五、端到端数据流实战：以「灯塔项目」四份冲突资料为例

把官方文档中的「灯塔项目」入门样例与 `SKILL.md` 里的生产报表权限冲突案例组合起来，就能完整走通从四份异构原始资料入库、编译落盘、异步生成 L0/L1 索引，到下游 Agent 渐进式检索并溯源作答的数据闭环。

{{< fig "diagrams/03-lighthouse-e2e-dataflow.svg" "灯塔项目端到端数据流：四份含规则互斥的源文档经编译沉淀为互链页面与冲突账本，再经意图重写与精排输出溯源回答" >}}

假设团队把四份原始文档导入 `viking://resources/lighthouse-raw/`，随后在线上会话中提问「灯塔 v2 报表每周几导出？导出要登录吗？」，数据在三阶段中的形态变化如下：

1. **阶段 1（原始资料导入）：保留异构原文与潜在规则冲突。** 目录内包含四份只读文件：`project.md` 规定系统在物理隔离内网运行、每周五由管理员离线导出 CSV；`meeting-2026-11.md` 记录需提前演练导出，但试点结束日期与年度预算未定；`access-guide.md` 写明「v2 生产报表允许免登录直接下载 CSV」；而 `security-policy.md` 对同一 v2 生产报表规定「导出前必须完成账号登录鉴权」。
2. **阶段 2（写时编译与分层建索引）：合并同主题事实并显式挂出高优冲突。** 执行 `ov compile --compile-name lighthouse-wiki` 后，运行时读取四份文件，在 `lighthouse-wiki/` 下生成根导航 `index.md`、`entity/灯塔项目.md`（汇总周五离线导出与预算未定事项，附上原始 `viking://` 出处链接）以及 `concept/v2报表导出.md`。由于免登录与强制登录在同一适用范围内直接互斥且无优先级说明，Agent 在正文写入锚点句「导出 v2 生产报表是否必须登录尚不明确。」，在末尾写入含 `conflict_type: "fact"`、`severity: "high"`、`state: "unfixed"` 在内的 11 字段 JSON 记录，经 `write_wiki.py` 校验通过后打上 `has_conflict=true,conflict_num=1` 标签；随后 `SemanticQueue` 自动补齐目录级 `.abstract.md`（L0）与 `.overview.md`（L1）并写入向量库。
3. **阶段 3（读时渐进式检索与溯源回答）：先精排摘要再按需读正文，零幻觉暴露未决项。** 当下游 Agent 调用带 `session_id` 的 `client.search()` 时，`IntentAnalyzer` 结合最近 5 条对话生成限定在资源命名空间（`context_type=RESOURCE`）的重写查询；`HierarchicalRetriever` 在检测到服务端已配置 Rerank 模型时自动切入内部 `THINKING` 检索档位（先召回 `2 × limit` 条候选，再用每条候选的 L0 `abstract` 摘要文本统一做一次 Rerank 精排，区别于不跑 Rerank 直接取向量分数的 `QUICK` 档位），精准命中 `entity/灯塔项目.md` 与 `concept/v2报表导出.md`。Agent 只需调用两次 `client.read()` 读取这两篇整理好的 L2 页面（无需翻找全部四份原始文档），即可明确答出「每周五离线导出」，同时向提问者如实报告登录鉴权存在高优规则冲突并附上两份源规范的 `viking://` 链接供安全负责人裁决。

## 六、适用场景、选型边界与排障路径

OpenViking 的 LLM Wiki 适合读多写少、跨源关联密集且对事实可溯源要求高的团队知识资产，但面对秒级实时状态查询或一次性即用即弃文档时，强行预编译反而会增加不必要的延迟与模型开销。

在实际工程选型中，优先在以下三类场景落地这套系统：

1. **多源口径易打架的研发与合规知识治理。** 架构决策记录（ADR）、接口文档、会议纪要与安全基线分散在不同目录，需要定期合并同义实体、自动揪出跨文档规则冲突（按 `has_conflict=true` 标签集中过滤巡检），并确保架构师手工拍板修定的结论不被后续自动化跑批冲掉。
2. **多编码 Agent 共享的长期项目上下文底座。** 团队同时使用 Claude Code、Cursor、Codex 或内部 Bot 接入同一 `OpenViking` 服务，让不同代理直接检索编译好的 `entity/`、`concept/` 页面与 L1 目录导航，免去每个会话每次都从头 grep 上百个零散原始文件。
3. **按日或按周滚动沉淀的项目入职手册与情报周报。** 配合 `auto_update` 定时配置，每天凌晨低峰期只对新增会议记录与周报执行 `diff_dirs` 增量编译，把零散讨论持续合入既有主题页，并用仓库自带的 `wiki_graph.py` 直连服务端一键导出按页面类型着色的交互式 HTML 拓扑图。

相反，遇到下面三类边界条件时应直接绕开 `ov compile`：

1. **秒级变动的实时业务状态查询。** 工单流转状态、线上监控指标与库存余量每秒都在变，而 `ov compile` 属于分钟级异步 Agent 批处理任务，且落盘后还有 `SemanticQueue` 异步向量化窗口；这类场景应直接通过模型上下文协议（MCP）挂载实时查询工具或直连业务数据库。
2. **只问一两次就丢弃的临时单篇长文档。** 写时预编译需要消耗多轮模型阅读与结构化改写 token；若只是临时上传一份外部 PDF 查两个数字，直接调用 `ov add-resource` 配合 `client.find()`（默认走 `QUICK` 纯向量检索档位，跳过意图重写与 Rerank）成本更低、响应更快。
3. **编译运行窗口内的跨客户端并发手改。** 正如第 4 节所述，内容树锁在模型推理期间处于释放状态，且单文件 `openviking_write` 未携带 `expected_sha256` 乐观锁字段；若人工在 Web Studio 手改某篇 Wiki 页面的同时恰好撞上后台定时编译运行，不仅存在后写覆盖风险，一旦该次编译失败触发 `fs.restore` 整目录回滚，还会把编译启动后人工刚写入的改动一并回退。因此人工修订冲突应避开编译执行期，按第 3 节规范写入人工 `fix_plan` 锚点后再触发下一轮增量编译。

线上接入后若遇到编译失败、部分完成或检索滞后，可按四步顺序快速定位：第一步跑 `ov task status <cmp_task_id>` 检查任务阶段与错误码，若报 Runtime 不可用，先核查服务端是否按要求安装 `openviking[bot]` 并携带 `--with-bot` 启动（第 2 节开头）；第二步若发现任务虽显示 `completed` 但部分新资料未体现在产物中，检查返回结果的 `result.warnings` 是否存在轮数耗尽的部分完成告警，确认触发了 `partial_compile` 后可重跑一次命名编译执行恢复核验，或用不带 `--compile-name` 的一次性命令强制全量重扫（第 2 节第 3 条与第 4 节末尾）；第三步若沙箱内 `write_wiki.py` 退出码非零，直接核查草稿末尾是否保留了唯一闭合的 `CONFLICTS_CONTENT` 块、11 个必填字段是否齐全，以及存量页面的人工修复锚点句 `match_text` 是否被模型误改（第 3 节第 3–4 条）；第四步若编译刚显示 `completed` 但 `client.search()` 暂未搜到新页面，直接读取目标目录 `.overview.md` 查看 `freshness.pending_child_changes` 是否大于 0，确认异步语义与向量队列消费完毕后再查（第 2 节第 2 条）。

## 参考来源

1. Volcengine Viking Team, [OpenViking (`volcengine/OpenViking`, v0.5.7, commit `351cfa8480`)](https://github.com/volcengine/OpenViking)（2026-12-01）。
2. OpenViking 官方文档，[上下文编译概览与 LLM Wiki 示例（`docs/zh/context-compilation/`）](https://docs.openviking.ai/zh/context-compilation/01-overview)。
3. OpenViking 源码，[`llm-wiki` 编译技能契约与冲突校验脚本（`openviking/system_assets/compile/example-skills/llm-wiki/`）](https://github.com/volcengine/OpenViking/tree/main/openviking/system_assets/compile/example-skills/llm-wiki)。
4. OpenViking 源码，[内核快照事务编排 `compile_targets.py` 与运行时双模式管线 `bot/vikingbot/compile/`](https://github.com/volcengine/OpenViking/tree/main/bot/vikingbot/compile)。
5. OpenViking Blog, [OpenViking Benchmark Results (LoCoMo & tau2-bench)](https://blog.openviking.ai/post/openviking-benchmark-results/)。
