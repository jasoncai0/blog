---
title: "Review Agent 架构设计：面向设计 Agent 的三级短路质检、CRDT 锚点诊断与线上离线双模复用"
date: "2026-12-22T23:15:00+08:00"
summary: "把设计 Agent 里的 Review Agent 拆成可落地的独立只读质检服务：复用租户资产树、权限树、CRDT 协同画布与 LLM Gateway，用静态规则、时间轴帧探针、异源 VLM 三级短路漏斗把硬约束拦截压到 50ms 内，把带 crdtNodeId 的结构化诊断退回主 Agent 做局部修稿，并用同一套执行器同时支撑线上实时护栏与离线评测回放。"
description: "设计 Agent 中 Review Agent 的完整架构设计：设计目标与资产/运行时底座复用、四处核心架构选型、整体拓扑图、与主 Agent 的架构关系与五类触发时机、六大模块划分、数据流向与契约、实时拦截与局部自愈时序、线上离线双模复用与护栏排障。"
tags: ["architecture", "agent", "evaluation", "multi-agent"]
slug: "review-agent-architecture"
---

Review Agent 是设计 Agent 系统里独立于生成主循环的只读质检引擎。它直接复用租户资产树、权限树、CRDT 协同画布和 LLM Gateway，用「静态规则 → 时间轴帧探针 → 异源 VLM 裁判」三级短路漏斗把硬约束拦截压到 50ms 内，把精确到 `crdtNodeId` 的结构化诊断退回主 Agent 局部修稿，并用同一套执行器同时支撑线上实时拦截与离线评测回放。

之前在[设计 Agent 的自调优架构](/posts/design-agent-self-tuning.html)和[设计 Agent 的四层 Rubric 与回测门禁](/posts/design-agent-eval-system.html)里，Review Agent 只作为 L5 评估层的一个黑盒出现，在[自动评测闭环](/posts/design-agent-eval-auto-loop.html)里也只展开了离线裁判链路。真正要把 Review Agent 跑进线上生产，需要回答六个工程问题：边界怎么划、为什么不让主 Agent 自审、内部拆成哪几个模块、数据怎么流、实时改稿时序怎么不死循环、线上与离线怎么共享一套实现。

## 1. 设计目标与已有能力底座

Review Agent 不从零另起一套基础设施，而是长在设计 Agent 现有的「资产前台 + 运行时」底座上。核心目标是把产物质量检查做成低延迟、低成本、可归因、可回放的独立旁路服务。

设计目标拆成四条硬指标：

1. **硬缺陷 50ms 内上屏前短路拦截。** 品牌色越界、默认字体泄露、对比度低于 4.5:1、文案溢出裁切、禁用内容这类 P0 确定性缺陷，必须在零 LLM Token 条件下拦截在画布上屏前并打回，既不曝光给用户，也不进入昂贵的多模态推理。
2. **线上质检 Token 成本削减 60% 以上。** 通过静态规则与帧采样探针前置过滤劣质候选，只有前两关全过的产物才调用 VLM 裁判，同时靠固定前缀路由命中 LLM Gateway 的 KV Cache。
3. **诊断精确到画布节点与时间点，驱动局部修稿。** 每条缺陷都附带 `crdtNodeId`、`boundingBox`（动效/视频追加 `timestampMs`）和结构化 `fixHint`，让主 Agent 做 Point-to-Edit（指哪改哪）局部 Patch，避免整页重生成（单次改稿可省 70% 以上 Token）。
4. **线上实时护栏与离线评测回放最大限度同构。** 线上与离线共用同一套 Stage 1 静态探针、Stage 2 渲染探针、Stage 3 提示词模板与 `rubricVersion`；Stage 3 仅在聚合策略上有意区分（线上单路保延迟、离线 3 路投票保统计显著性），并用锚点集盯住两者一致率（≥ 90%）控住口径漂移。

同步划清三条非目标：

1. **不直接修改 CRDT 画布或写回资产树。** Review Agent 只有只读权限，写操作一律交回主 Agent 或人工确认，避免双写冲突和越权修改。
2. **不自建或微调裁判模型。** 模型调度全部收口到 LLM Gateway，通过异源模型路由和校准锚点控制裁判质量。
3. **不做脱离业务契约的通用审美打分。** 所有评审结论都必须绑定具体租户的 `BrandContract`、任务 brief 和版本化 `rubricVersion`。

整套设计直接复用设计 Agent 现有的三项核心底座：

| 已有底座能力 | 在 Review Agent 中的复用方式 | 解决的工程问题 |
|---|---|---|
| 租户资产树与三层权限树（租户 / 资源树 / 权限树） | 只读拉取品牌契约 `BrandContract`（从租户资产树序列化出的品牌色板、字体阶梯、Logo 安全区与禁用套路清单），复用统一鉴权拦截器 | 防止跨租户串品牌规范，确保评审链路零提权 |
| 协同画布 CRDT 数据模型 | 直接读取不可变 CRDT 节点树快照做 AST 级规则扫描，输出精确 `crdtNodeId` 锚点 | 零渲染开销完成结构检，支持局部手术改稿与组件级返工统计 |
| Agent Runtime（Skill / MCP / LLM Gateway / Memory） | 评审规则封装为按任务类目渐进激活的 Review Skill；VLM 走 Gateway 异源路由与前缀缓存；返工信号沉淀回 Memory 与归因库 | 避免 60+ 条规则撑爆上下文，规避同族模型自评偏置（self-preference） |

## 2. 架构选型与四处关键取舍

把评审塞进主 Agent 的 prompt 里最省事，但在生产环境很快会撞上四个问题：自己改自己判通过、上下文越滚越长、全量调 VLM 账单失控、改稿重审互相覆盖。围绕这四个痛点，架构上做了四处明确取舍。

| 选型维度 | 放弃的方案 | 采用的方案 | 核心取舍与量化收益 |
|---|---|---|---|
| 角色与上下文隔离 | 主 Agent 末尾追加「请自我检查」的反思步骤 | 独立只读 Review Agent，隔离会话与工具集 | 消除自审盲区与上下文污染；权限最小化，只开放读资产、读画布、跑探针三类工具 |
| 质检执行模型 | 所有产物直接截图送 VLM 综合打分 | 三级短路漏斗（Stage 1 静态规则 → Stage 2 帧探针 → Stage 3 VLM） | Stage 1 零 Token 且 < 50ms，前置拦下约 45% 硬缺陷；Stage 2 拦下约 15% 渲染/动效缺陷，VLM 调用量降 60%+ |
| 缺陷修复边界 | Review Agent 发现问题直接调用画布工具修复 | 只输出结构化 `ReviewVerdict`，退回主 Agent 做局部 Patch | 避免并发双写打架与绕过业务权限校验；绑定 `crdtNodeId` 局部改稿，比整页重生成省 70%+ Token |
| 模型路由与规则装配 | 复用主生成模型 + 全量规则硬编码进 System Prompt | LLM Gateway 异源模型路由 + Review Skill 按需加载 + 固定前缀缓存 | 跨模型家族消除 self-preference；按海报/UI/动效类目渐进加载规则，保持 KV Cache 前缀稳定命中 |

四处选型里有两条需要重点说明的代价：

1. **三级漏斗要求把隐性设计规范翻译成显式 AST 规则。** 品牌色、字号阶梯、安全区和对比度可以写成确定性代码，但「画面拥挤」「主次不清」写不成硬规则。因此 Stage 1 只守底线（对应 L0/L1），意图与审美（对应 L2）留给 Stage 3 VLM，不强行用正则替代语义判断。
2. **独立服务多了一次跨进程快照序列化。** 为避免传递整棵画布和全量素材二进制，请求侧只传 `crdtSnapshotRef`、`docRev` 和资产树指针，Review Agent 按需从对象存储与只读缓存拉取，把跨服务传输控制在 KB 级。

## 3. 整体架构图与边界划分

Review Agent 在系统里以独立无状态服务运行，上承主 Agent Loop 与离线评测 Runner，左连租户资产树与 CRDT 画布只读副本，右接异源 LLM Gateway 与评测归因存储。

{{< fig "diagrams/01-overall-architecture.svg" "Review Agent 整体架构拓扑：入口流量先冻结不可变快照与权限上下文，再进入三级短路漏斗，经异源 LLM Gateway 产出带 CRDT 锚点的诊断，双路回流主 Agent 局部修稿与评测归因闭环" >}}

图 1 中有三条不可逾越的系统边界：

1. **只读数据边界。** Review Agent 对 CRDT 画布存储、租户资产树和 Memory 只有 `READ` 权限，进程级 IAM 与服务间鉴权 Token 均不授予写接口。画布上的红线高亮与批注卡片，由主网关收到 `ReviewVerdict` 事件后以只读评审图层渲染，不污染用户画布 CRDT 主文档。
2. **租户与权限树三层校验边界。** 每次评审请求必须携带 `tenantId`、`workspaceId` 和 `actorToken`，装配器拉取 `BrandContract` 与参考资产前先过租户、资源树、权限树三层鉴权，防止离线回放或共享模板触发越权读取。
3. **模型异源与预算隔离边界。** LLM Gateway 按请求头 `x-caller-role: reviewer` 强制路由到与主生成模型不同家族的 VLM（例如主生成用家族 A，裁判固定路由家族 B），并为 Review 流量分配独立配额池，防止评审尖峰挤占主创作链路。

## 4. 与主 Agent 的架构关系与触发时机

Review Agent 不是主 Agent 按心情调用的普通 Subagent，而是由 Agent 运行时在关键状态节点强制挂钩的独立旁路门禁（Gatekeeper）。把两者的控制权、通信面和触发时机划清，才能既不让主 Agent 绕过质检，也不在用户高频编辑时产生无效打扰。

### 与主 Agent 的四层架构关系

1. **编排归属：运行时强制 Hook，而非主 Agent 自主 Tool Call。** 普通 Subagent 由主 Agent 的 LLM 自己决定要不要调用、传什么摘要；一旦上下文吃紧或模型过度自信，主 Agent 会跳过检查或只传美化后的片段。正确做法是由运行时（Runtime）在主 Agent 的提交前/状态迁移节点强制拦截，直接从 CRDT 与资产树拉取冻结快照送入 Review Agent，主 Agent 既无法跳过也无法篡改输入。
2. **权责与通信面：读写彻底分离，上下文零共享。** 主 Agent 是画布 CRDT 与工具执行的唯一写侧，负责规划、生成与局部修稿；Review Agent 零写权限，只负责判定、定位与给出 `fixHint`。两者不共享对话历史，正向只传不可变 `ReviewTaskSnapshot`，反向只传结构化 `ReviewVerdict`，避免主 Agent 的推理惯性污染裁判，也避免 60+ 条规则塞爆主 Agent 窗口。
3. **控制权与终止权：主 Agent 管执行，运行时与 Review Agent 管熔断。** 命中 P0 时，运行时把 `crdtNodeId + fixHint` 注入主 Agent 的下一轮局部修稿任务；但修稿轮次上限（≤ 2 轮）由 Review Agent 与运行时共同强制执行。第 2 轮仍未收敛时，Review Agent 立起 `escalateHuman=true`，运行时直接终止主 Agent 的修稿循环并交由人工接管。
4. **底座复用与算力隔离：同源资产、异源模型。** 两个 Agent 共用同一套租户资产树、三层权限树、Skill 注册表与 Trace 存储；但在 LLM Gateway 层按 `x-caller-role` 分流到跨家族 VLM 与独立配额池，既防同族自评偏置，也防质检流量挤占主创作限流。

### Review Agent 的五类触发时机与静默边界

不同业务节点对延迟和阻断强度的要求不同，不能所有动作都跑全量三级漏斗：

| 触发时机 | 触发方 | 同步 / 异步 | 执行范围 | 阻断与处置策略 |
|---|---|---|---|---|
| 1. 初稿生成完成（上屏前） | 运行时 Hook（强制） | Stage 1 同步（< 50ms）；Stage 2/3 异步 | 全三级漏斗 | Stage 1 命中 P0 阻断上屏并退回主 Agent 局部自愈（≤ 2 轮）；通过后上屏，Stage 2/3 异步补批注 |
| 2. Point-to-Edit 局部改稿后 | 运行时 Hook（强制） | Stage 1 同步；Stage 2/3 按变更面触发 | 必跑目标子树及关联容器的 Stage 1；改版式/跨容器再跑 Stage 2/3 | 防止「修好当前节点却挤爆相邻图层」；不重复全量重审未改动区域，控住耗时与 Token |
| 3. 导出 / 发布 / 回写资产树前 | 业务网关（强门禁） | 全链路同步阻塞 | Stage 1 + Stage 2 必跑；品牌关键物料必跑 Stage 3 | 存在未消除的 P0 禁止导出或沉淀回团队资产库，防止脏资产污染后续检索召回 |
| 4. 用户在画布主动点击「体检」 | 画布前端（按需） | Stage 1 同步返回，Stage 2/3 后台回写 | 全三级漏斗（含 P1/P2 优化建议） | 不自动改画布，全部以只读批注卡片呈现，由用户逐条一键采纳或忽略 |
| 5. 离线评测与策略回放 | 评测 Runner（批次） | 离线批处理 | 全三级（Stage 3 开 3 路投票 + 位置对调） | 静默写入评测与归因存储，物理隔离线上画布与用户态 |

与五类触发时机同等重要的是明确不触发的静默边界：用户在协同画布上高频手动拖拽图层、逐字改文案、试色期间，严禁对单次 CRDT 编辑操作触发 Review Agent；只有用户主动点击「体检」、发起导出/回写资产树，或再次召唤主 Agent 改稿时才介入，避免打断创作流和制造海量无效请求。

## 5. 核心模块划分

按请求生命周期，Review Agent 内部拆成六个高内聚模块，分为「入口与装配」「执行与闭环」两组。

### 入口与装配层

1. **触发与快照冻结器（Trigger & Snapshot Freezer）。** 承接三类入口：主 Agent 生成/局部改稿后的实时事件、用户主动点击质检的同步请求、以及离线评测 Runner 的批次任务。它把 `artifactHash`、`crdtDocRev`、`brandContractRev`、`rubricVersion` 和 `mode` 打包成不可变 `ReviewTaskSnapshot`，确保重审、人审和离线复现读到完全一致的输入。
2. **规则与契约渐进装配器（Rule & Context Assembler）。** 借鉴 Skill 的 Discovery → Activation → Execution 范式，按任务类型（平面海报 / UI 界面 / 动效短片）只激活对应的 Review Skill 规则包与 Rubric 切片，再从租户资产树拉取 `BrandContract`。发往 Stage 3 的提示词按「静态 System 指令 → 租户 `BrandContract` 固定槽位 → 版本化 Rubric → 动态产物与锚点摘要」顺序拼装，最大化前缀 KV Cache 命中率。

### 执行与闭环层

3. **三级短路评审引擎（3-Stage Short-Circuit Pipeline）。** 串联三类异构执行器：Stage 1 确定性静态探针（扫描 CRDT 节点树与 DOM/CSS AST，覆盖 60+ 条品牌与排版硬规则，< 50ms，命中 P0 直接短路）；Stage 2 渲染与时间轴探针（覆盖所有视觉产物，0.5–2s：静态海报与 UI 跑单帧渲染快照查 OCR 必选文案、Logo 完好与实际像素对比度，动效与视频额外在无头渲染沙箱调 `window.__seek(t)` 在关键拍点抽多帧查黑帧与帧间突变断层）；Stage 3 异源 VLM 语义裁判（仅前两关全过才触发，评估 brief 覆盖、信息层级、最小改动与主题贴合度，3–8s）。
4. **时空锚点诊断生成器（Anchor Diagnostics Builder）。** 把三阶段产出的原始告警归一化为统一的 `ReviewIssue` 列表，将 CSS/DOM 选择器或渲染坐标反查回画布 `crdtNodeId` 与 `timestampMs`，按 P0/P1/P2 去重排序，并生成面向主 Agent 的可执行 `fixHint`（如「将节点 `n_title_02` 字体由默认 sans 替换为品牌主字体，并将对比度提至 ≥ 4.5:1」）。
5. **裁判校准与成本护栏模块（Calibration & Budget Guard）。** 管住自动裁判的漂移与失控：定期在 30 条固定锚点集上复测校准指标（双人标注 Cohen's κ ≥ 0.6、人机一致率 ≥ 85%、同图重测分差 ≤ 0.03）；离线批次开启成对位置对调消除位置偏差；线上强制执行单任务最大自愈重审轮次（≤ 2 轮）、单次 Token 上限与超时降级。
6. **Trace 归因与离线复用适配器（Trace & Eval Adapter）。** 每次评审无论通过还是短路，都落一条带全链路 `traceId` 的不可变 Trace 记录（含短路阶段、命中 `ruleId`、返工热区 `crdtNodeId`、耗时与 Token 成本）到 Trace 存储；同时把确认后的失败样本按哈希推入离线自调优归因库，供指标聚合与策略回放复用。

各模块的核心输入输出与 SLA 汇总如下：

| 模块 | 核心输入 | 核心输出 | 目标延迟 / 成本 |
|---|---|---|---|
| 触发与快照冻结器 | 实时事件 / Runner 任务 | 不可变 `ReviewTaskSnapshot` | < 10ms，0 Token |
| 规则与契约装配器 | `tenantId`、`taskType` | 激活的规则集 + 固定前缀 Prompt | < 20ms，命中缓存 |
| 三级短路评审引擎 | 快照 + 规则集 + 渲染图/帧 | 分阶段原始检查结果 | Stage 1 < 50ms；Stage 2 0.5–2s；Stage 3 3–8s |
| 时空锚点诊断生成器 | 三阶段原始告警 | 归一化 `ReviewVerdict`（含 `crdtNodeId`） | < 15ms，0 Token |
| 裁判校准与成本护栏 | 裁判得分 + 轮次/预算计数 | 放行 / 熔断 / 转人工复核信号 | 线上 < 5ms；离线季度/换版复测 |
| Trace 与离线复用适配器 | `ReviewVerdict` + 耗时/Token | Trace 记录 / 离线评测归因样本 | 异步落盘，不计入主链路耗时 |

## 6. 数据流向与核心契约

数据流的核心原则是「前快后慢、早筛早退、双路汇聚」。所有进入 Review Agent 的产物先走零 Token 的结构与渲染检查，只有真正具备交付潜力的候选才会消费多模态推理预算；无论在哪一关结束，最终都收敛为同一份结构化 `ReviewVerdict`。

{{< fig "diagrams/02-data-flow-funnel.svg" "Review Agent 数据流与三级短路漏斗：全量冻结快照依次经过 50ms 静态探针和秒级帧探针筛选，仅约 40% 候选进入异源 VLM，最终统一封装为 ReviewVerdict 分流至主 Agent 修稿与评测归因库" >}}

三级短路执行与轮次熔断的主干逻辑如下：

```text
function runReview(snapshot, budget):
  contract = loadBrandContract(snapshot.tenantId, snapshot.brandContractRev)
  rules    = activateReviewSkills(snapshot.taskType, snapshot.rubricVersion)
  canRetry = (snapshot.retryCount < 2)               # 第 2 轮仍失败即熔断，不再自动打回

  s1 = runStaticAstProbe(snapshot.crdtTree, contract, rules.static)
  if s1.hasP0Failure:                                # 0 Token 短路，阻断上屏
    return buildVerdict(snapshot, stage=1, pass=false, escalate=!canRetry, issues=s1.issues)

  s2 = runRenderAndMotionProbe(snapshot.renderRef, contract, rules.frame)
  if s2.passRate < 0.95 or s2.hasP0Failure:          # 阻断黑帧、断层、必选文案缺失
    return buildVerdict(snapshot, stage=2, pass=false, escalate=!canRetry, issues=s2.issues)

  if budget.exceeded:                                # 预算/配额耗尽，跳过 VLM 并标记降级
    return buildVerdict(snapshot, stage="budget_guard", pass=true, degraded=true, issues=s1.p1 + s2.p1)

  s3 = callHeterogeneousVLM(contract, rules.rubric, snapshot.renderRef)
  passed = (s3.weightedScore >= 0.80)
  return buildVerdict(snapshot, stage=3, pass=passed, escalate=(!passed and !canRetry), issues=merge(s1, s2, s3))
```

这段主干守住三个不变式：第一，Stage 1 命中任何 P0 缺陷立即返回，绝不把「不能发」的产物送给 Stage 3 打审美分；第二，`canRetry = (snapshot.retryCount < 2)` 覆盖全部三个阶段，无论哪一关在第 2 轮重审仍未过都会立起 `escalate=true` 熔断转人工，不会在 Stage 1/2 形成死循环；第三，预算耗尽时显式标记 `stage="budget_guard"` 与 `degraded=true`，不伪造 Stage 3 统计口径。

输入快照、品牌契约与输出诊断的核心字段严格对齐，保证线上与离线零转换开销：

| 契约对象 | 关键字段 | 写入方 | 消费方 |
|---|---|---|---|
| `BrandContract` | `tenantId`、`brandContractRev`、`palette[]`、`fontScale`、`logoSafeArea`、`bannedPatterns[]`、`motionMinFontPx` | 租户资产树（只读序列化） | 规则装配器、Stage 1/2 探针、Stage 3 固定前缀 |
| `ReviewTaskSnapshot` | `taskId`、`artifactHash`、`crdtDocRev`、`brandContractRev`、`rubricVersion`、`mode`、`retryCount` | 触发与快照冻结器 | 三级引擎、Trace 适配器、离线回放器 |
| `ReviewIssue` | `issueId`、`stage`、`severity(P0/P1/P2)`、`ruleId`、`crdtNodeId`、`timestampMs`、`boundingBox`、`fixHint` | 时空锚点诊断生成器 | 主 Agent Point-to-Edit、画布批注图层 |
| `ReviewVerdict` | `verdictId`、`artifactHash`、`crdtDocRev`、`passed`、`shortCircuitStage`、`l2Score`、`escalateHuman`、`issues[]`、`costMeta` | Review Agent | 主 Agent Loop、画布网关、Trace 存储、评测汇总 |

## 7. 交互时序：实时拦截、局部自愈与人工兜底

在线上协同画布场景里，用户不能干等 8 秒才看到结果，但也不能把命中禁用内容或严重破版的稿件直接曝光上屏。Review Agent 采用「Stage 1 上屏前同步护栏（< 50ms）+ 合法首帧上屏 + Stage 2/3 后台异步回写 + 乐观版本比对」的交互时序：Stage 1 毫秒级拦截 P0 并触发后台局部自愈，通过后再正式落画布，Stage 2/3 异步执行完成后将诊断结果回写给画布批注图层，达到熔断上限则交给人工接管。

{{< fig "diagrams/03-interaction-sequence.svg" "一次设计任务的线上评审与自愈时序：初稿先过 Stage 1 毫秒级上屏前校验，命中 P0 带 crdtNodeId 退回主 Agent 局部 Patch 并重审，通过后上屏并后台异步拉取异源 VLM 建议，超两轮仍失败则熔断转人工复核" >}}

图 3 里有三条容易踩坑的并发与交互细节：

1. **用 `crdtDocRev` 变更日志做节点级脏检测，防过期建议覆盖新编辑。** Stage 3 VLM 耗时 3–8 秒，期间用户可能已经手动拖动了图层或修改了文案。画布网关收到异步 `ReviewVerdict` 时，拉取 `verdict.crdtDocRev` 到当前 `currentDocRev` 之间的 CRDT 操作日志，提取已被用户改动的 `modifiedNodeIds` 集合；凡是目标 `crdtNodeId` 落在集合里的过时建议直接丢弃，只保留未改动节点的有效提示。
2. **自动自愈只针对 P0 硬缺陷且受限于 2 轮上限。** 命中 Stage 1/2 的 P0 缺陷时，主 Agent 在后台自动发起 Point-to-Edit 局部 Patch 并触发重审，前端仅展示「自动校准中」占位态，不让违规稿上屏；若连续 2 轮仍未消除 P0，系统立即停止自动重试，把带高亮框的 `escalateHuman` 卡片推给用户决策。P1 缺陷不触发短路，汇总后供用户一键采纳或由主 Agent 按需修复，P2 仅作只读批注提示。
3. **人工采纳或忽略信号回流评测归因。** 用户在画布上点击「一键采纳建议」「手动修改该节点」或「忽略误报」，前端把动作连同 `verdictId`、`ruleId`、`crdtNodeId` 写入 Trace 与归因存储，成为衡量规则误报率与 VLM 有效性的真实线上标签。

## 8. 线上离线双模复用、护栏指标与排障清单

很多团队把线上风控脚本和离线评测脚本写成两套代码，结果离线评测涨了 5%，线上违规率反而升高。Review Agent 通过 `ReviewTaskSnapshot.mode` 参数实现同一套执行器的双模复用：

| 维度 | 线上实时模式（`online_guard`） | 离线评测模式（`offline_eval`） |
|---|---|---|
| 触发源 | 画布生成/改稿事件、用户手动质检 | 评测 Runner 按 `taskId@revision` 批量驱动 |
| Stage 1 / Stage 2 | 复用同一套 AST 规则集与帧探针，严格短路 | 完全相同执行器，直接输出 L0/L1 门禁结果 |
| Stage 3 VLM 策略 | 单路异源模型 + 固定前缀缓存，严格 8s 超时熔断（锚点集监控与离线多数票一致率 ≥ 90%） | 共用同一 Prompt 与异源模型池，改为 3 路盲评投票 + 成对位置对调（L2/L3），不设 8s 紧超时 |
| 失败处置 | 退回主 Agent 局部 Patch（≤ 2 轮）或转人工卡片 | 写不可变归因记录，confirmed 样本流向自调优器 |
| 副作用与结果投递 | 同步返回 Stage 1 阻断结果；Stage 2/3 异步通知画布只读批注图层 | 静默写评测存储，完全隔离线上画布与用户库 |

线上运行必须盯紧五条护栏指标，任一条击穿阈值即触发告警或自动降级：

| 护栏指标 | 目标阈值 | 击穿后的自动动作 |
|---|---|---|
| Stage 1 P95 延迟 | ≤ 50ms | 查大画布节点数上限，超过 2000 节点切增量 Diff 扫描 |
| Stage 3 VLM 调用占比 | ≤ 40%（相对总提交量） | 复核 Stage 1/2 规则覆盖率，防止劣质稿漏进 VLM |
| Stage 1/2 硬违规漏检率（抽检） | ≤ 1.5% | 暂停对应类目的自动调优灰度，补齐 AST/帧探针规则 |
| 自动自愈 2 轮内收敛率 | ≥ 85% | 将高频不收敛 `ruleId` 降级为人工卡片，停止自动重试 |
| 单任务 Review Token 占比 | ≤ 主生成成本的 25% | 触发预算护栏，非关键 P2 建议降级跳过 Stage 3 |

线上出问题时，按以下四步排查，不盲改提示词：

1. **误拦率突然升高，先查 `BrandContract` 版本与策略变更记录。** 按 `ruleId` 统计最近 1 小时的 P0 拦截量，核对 `brandContractRev` 是否刚被租户修改或某条静态规则阈值刚经策略版本发布收紧；确认异常后按版本号一键回滚规则包。
2. **评审延迟飙升，先看 Stage 2 沙箱排队与 LLM Gateway 前缀缓存命中率。** 若 Stage 2 耗时超过 2 秒，检查无头渲染 Worker 队列积压；若 Stage 3 超过 8 秒，检查装配器是否把动态时间戳或随机字段放进了固定前缀槽位导致 KV Cache 失效。
3. **主 Agent 反复修稿触发 2 轮熔断，先查 `crdtNodeId` 映射与 `fixHint` 冲突。** 拉取 `traceId` 对照两轮 `ReviewVerdict`，常见问题是两条规则互斥（例如字号下限与容器溢出同时告警）或节点重组后 `crdtNodeId` 漂移导致局部 Patch 改错节点。
4. **离线回测通过但线上漏检，先比对 `rubricVersion` 与快照哈希。** 确认线上与离线加载的是否为同一 `rubricVersion`，并把线上漏检的 `artifactHash` 直接灌入离线 Runner 重跑，定位是规则缺口还是 VLM 裁判校准漂移。

下一步落地时，先上线只读的触发冻结器、Stage 1 静态规则探针与 Trace 归因存储，用影子流量跑满 7 天摸清误报率，再接入主 Agent 的自动局部自愈与 Stage 2/3。
