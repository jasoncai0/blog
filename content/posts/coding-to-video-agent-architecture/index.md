---
title: "Coding-to-Video 设计子 Agent 架构拆解：确定性渲染、多轮改码与资产血缘闭环"
date: 2026-12-23T02:30:00+08:00
summary: "从真实落地的 coding-to-video-agent 出发，拆解如何把视频生成做成可嵌入设计主 Agent 的确定性工程子系统，覆盖双创作模式分流、L1/L2/L3 自愈校验、多轮增量改码、类 Langfuse Trace 与 AssetWiki 血缘入库。"
tags: ["architecture", "multi-agent", "codegen", "lineage"]
---

Coding-to-Video 子 Agent 解决的不是「把视频画得更写实」，而是把视频生产从扩散模型的概率抽卡变成确定性、可局部编辑、可验证、可模板复用的软件工程交付。这篇文章对应开源实现 [coding-to-video-agent](https://github.com/jasoncai0/coding-to-video-agent)，拆解它作为子 Agent 嵌入设计主 Agent 时的模块边界、数据链路、交互时序，以及实测踩出来的 5 个底层坑与修法。

## 为什么需要独立的 Coding-to-Video 子 Agent

在设计主 Agent 里，扩散视频模型（Sora / Kling / Wan）与 Coding-to-Video 分工明确：前者负责实拍感 B-roll、角色镜头与氛围底图，后者负责文字拼写零错误、品牌色值零偏差、数据图表、产品 UI 演示、矢量动画与参数化模板批量出片。两者通过租户资产树做混合编排，扩散片段作为轨道素材塞进代码工程里。

对比近期两个行业标杆也能看清架构分叉：ReaTV「代码成片」走多引擎全栈路线（Web/Remotion/Three.js + Blender Python 3D + 思考强度分档 + `reatv-skills` 异步协议），Higgsfield「Vibe Motion」走单引擎做深路线（Claude 推理 + Web/React/Canvas 实时交互画布 + 透明通道 WebM 导出）。我们的系统同时吸收了两边的核心做法：对内作为设计主 Agent 的隔离执行子 Agent，对外暴露标准 MCP Server，默认锁定轻量的浏览器确定性运行时，再按需路由 WebGL3D。

| 维度 | 扩散视频模型 | Coding-to-Video 子 Agent |
|---|---|---|
| 渲染机理 | 像素空间概率采样 | 确定性函数 `frame = f(t)` |
| 局部修改成本 | 重抽或局部重绘，易牵连周边像素 | 改参数槽位 0 次 LLM 调用；对话改结构基于上一轮代码增量 Patch |
| 质量门禁 | 出片后人工肉眼筛查 | 出片前 L1 语法/契约 + L2 无头浏览器像素/布局 + L3 视觉审查 |
| 批量裂变成本 | 每条重复消耗 GPU 推理 | 沉淀为参数化模板后，换数据批量渲染仅耗 CPU 算力 |

## 整体拓扑与七大核心模块（M1–M7）

整个子 Agent 按「Agent 即操作系统」划清边界：上下文与主 Agent 物理隔离（防止数千行前端代码和报错日志挤爆主 Agent 的 Token 预算），通过结构化契约 `VideoTaskSpec` 接收任务，只向主 Agent 返回 `VideoDeliveryPayload` 交付摘要。

{{< fig "diagrams/01-system-topology.svg" "Coding-to-Video 子 Agent 的双入口拓扑、M1–M7 核心流水线及与外部底座的依赖边界" >}}

1. **M1 协议装配与权限校验（`m1-context-adapter.ts`）。** 校验租户对引用资产的访问权限，跨租户访问直接抛 `PERMISSION_DENIED` 并触发 M7 全额退还预冻结额度；若是二改任务，先读取上一轮人工修改产生的 `HumanEditDiff` 注入上下文。
2. **M2.5 Audio-First 音画先行（`m25-audio-pipeline.ts`）。** 有旁白时先合成音频并做 `-14 LUFS` 响度归一化，用 `ffprobe` 反推真实时长与词级时间戳，把场景切点吸附到 120BPM（0.5 秒）节拍网格，避免画面和配音长度打架。
3. **M2 双模式分流与思考分档（`m2-spec-planner.ts`）。** 自动区分 `template_deck`（发布会/数据图表/KPI/CLI 卡片）与 `visual_scene`（具象角色与风景动画），并按 `fast / standard / pro` 将任务路由到不同模型档位（DeepSeek 对应 `deepseek-chat` 与 `deepseek-reasoner`）。
4. **M3 多引擎确定性代码生成（`m3-codegen-engine.ts` / `m3-scene-codegen.ts` / `m3-webgl3d-engine.ts`）。** 所有产物统一遵守 Render Contract：画面完全由 `window.__seekTo(t)` 驱动，变量槽位通过 `window.__applyVars(vars)` 在 60fps 下热更新，严禁 `Date.now()`、无种子 `Math.random()`、定时器和运行时 `fetch`。
5. **M4 三级校验与有界自愈（`m4-verifier.ts`）。** L1 做静态禁用 API 与 `new Function()` 语法检查（耗时 5 毫秒内）；L2 启 Headless Chromium 检查安全区越界、JS 运行时报错、Canvas 像素活跃度与帧间运动；L3 截取关键帧送 VLM 视觉打分。任一层失败回灌 M3，最多自愈 3 轮。

支撑层由 M5–M7 与可观测模块补齐：M5（`m5-renderer.ts`）按并发分片启动多个 Chromium Page 并行截帧，由 FFmpeg 封装带 AAC 音轨的 H.264 MP4 与带透明通道的 VP9 WebM；M6 负责将产物落库到画布节点（`m6-crdt-bridge.ts`，画布仅是产物承载形态之一，若宿主画布需要多人实时协同，CRDT 可作为可选协同算法）与 `asset-llm-wiki` 血缘入库（`m6-wiki-bridge.ts`）；M7（`m7-credit-ledger.ts`）管 Credit 预冻结、幂等结算与异常退款。

## 为什么必须拆出「双创作模式」

第一版上线后，我们用「生成一个鹈鹕在上海外滩骑自行车的动画」做实测，结果页面渲染出 3 页类似 PPT 的文字卡片。原因不在提示词不够长，而在底层把两类完全不同的创作模式混在了一起。

`template_deck` 模式依赖 11 个预验商业组件（如 `hero_kinetic_title`、`bar_chart_race`、`terminal_code_typing`），LLM 只填标题、指标和 CTA 几个字符串，适合信息流广告和产品发布会的稳定批量出片。但遇到具象画面需求时，套模板必然退化成文字 PPT。

拆分出 `visual_scene` 模式后，M3 直接让 DeepSeek 编写完整的 Canvas 2D 矢量绘制函数体 `renderScene(ctx, W, H, t, duration, vars)`，按天空/地标背景 → 中景视差 → 前景角色骨骼与车轮联动分层绘制。同时 M4 的 L2 校验从 DOM 盒模型切换为 Canvas 像素检测：在 `0.2 * duration` 与 `0.7 * duration` 两个时刻采样，唯一色桶小于 6 判为 `CANVAS_BLANK_OR_FLAT`，两帧像素差异点小于 3 判为 `CANVAS_NO_MOTION`。实测同一句「鹈鹕在上海外滩骑自行车」，DeepSeek 一次生成出戴头盔的鹈鹕、辐条旋转的自行车、外滩护栏路灯、黄浦江与东方明珠夜景，0 轮修复通过 L1/L2。

## 多轮对话增量改码与端到端交互时序

单次生成只是起点，Coding-to-Video 真正拉开与扩散模型差距的场景是多轮局部修改。交互界面从单输入框改成三栏多轮 Chatbox 后，同一会话下的后续轮次自动以 `mode = iterate` 运行：M3 会把上一轮的 `renderBody` 源码连同用户新指令一起送给模型做局部修改，而不是从零重画。

{{< fig "diagrams/02-multiturn-sequence.svg" "多轮 Chatbox 提交、SSE 实时进度推送、增量改码自愈与 AssetWiki 原子入库的完整时序" >}}

为了让前端进度条与轮询接口都不出现脏读，主执行循环必须守住一个顺序不变式——先完成 AssetWiki 入库与 `delivery` 落盘，再把状态机切到 `PREVIEW_READY`：

```text
runTask(task):
  freeze = creditLedger.preFreeze(task.tenantId, task.reasoningTier)
  # M1 + M2.5 + M2：鉴权、音频时间戳、模式分流
  spec = plan(assembleContext(task, humanDiff), prepareAudio(task))
  # M3 <-> M4：有界自愈，最多 3 轮
  snap = generateOrIterate(spec, previousSnapshot)
  report = verifyL1L2L3(snap)
  while not report.passed and round < 3:
    snap = repair(snap, report)
    report = verifyL1L2L3(snap)
  # M6：先挂载画布并同步 AssetWiki，再原子发布状态
  delivery.wikiAsset = wikiBridge.commitVideoArtifact(snap, previousSnapshot)
  session.delivery = delivery
  fsm.transition(report.passed ? "PREVIEW_READY" : "DEGRADED_PREVIEW")
  emitSSE(100%, fsm.state)
```

这段主干说明两点：一是 `PREVIEW_READY` 是对外的原子发布屏障，此前我们在调用 `commitVideoArtifact` 之前就切了状态，导致 E2E 轮询在 20 毫秒窗口内读到空的 `wikiAsset`；二是所有同步进度与最终 `100%` 事件都通过 `GET /api/sessions/:id/events` 推送，晚订阅的前端会自动回放历史进度事件。

## 数据链路、参数微调与 AssetWiki 血缘闭环

视频在编辑态和发布态走两条独立的数据链路：编辑态通过前端受控 iframe 直接调用 `window.__seekTo(t)` 拖拽预览，右侧修改 `headline`、`accentColor`、`speed` 直接更新节点变量槽位（`editableVars`）并热重绘，服务端渲染算力消耗为 0；画布只是产物的一种落库承载形态，确认成片后才触发 M5 并行分片导出。

{{< fig "diagrams/03-data-lineage-flow.svg" "代码快照、人工参数微调 Catch-up 与 AssetWiki OS MySQL 血缘有向无环图的数据流转" >}}

资产沉淀直接对接了同一套生态里的 `asset-llm-wiki`（Java Spring Boot + MySQL，端口 `18080`）：

1. **自动发现上游锚点。** 首次入库前通过 `GET /api/v1/wiki/discover` 查出租户可见的 `SPACE` 目录与上游 `BRAND_SPEC` 节点。
2. **幂等写入产物与血缘边。** 调用 `POST /api/v1/wiki/artifacts` 写入 `AGENT_ARTIFACT` 节点，正文记录 `Task ID`、`Trace ID`、`Snapshot ID`、可编辑参数槽位、成片路径与核心渲染代码；`derivedFromSlugs` 在 Turn 1 指向上游 `BRAND_SPEC`，在 Turn 2+ 指向 Turn 1 的产物 `slug`，在 MySQL `asset_wiki_link` 表里形成连续的 `DERIVED_FROM` 有向无环图。
3. **跨服务 Trace 透传与离线降级。** 请求头携带 `X-Trace-Id` 贯通 Node 子 Agent 与 Java AssetWiki 日志；当 `asset-llm-wiki` 离线时自动退回本地血缘记录，不影响生成与预览。

## 可观测 Trace、评测基准与 5 个实测踩坑

参考 Tempo 的可观测与评测设计，系统内置了两张 SQLite 表：

1. **类 Langfuse Trace（`trace-store.ts`）。** 基于 `AsyncLocalStorage` 自动维护 `Session → Turn → Step → LLM` 嵌套树，透明拦截 `LlmProvider` 记录完整的 System Prompt、User Prompt、模型原始返回与 Token 消耗，入库前自动脱敏 `sk-...` 与 `Bearer ...`；页面「Trace 追踪」页签提供三栏瀑布检查器。
2. **Tempo 风格 8 题基准评测（`src/eval/`）。** 覆盖 Web2D 编码、数据图表、CLI 演示、WebGL3D、Audio-First 拍点对齐、人工微调不覆盖、L1 拦截自愈、跨租户 ACL 退款 8 个用例，采用加权计分与关键项失败封顶 59 分规则，记录源码 SHA256 构建指纹。在 DeepSeek `deepseek-chat` 在线模式与离线规则基线下均实测 100/100（8/8 通过，0 关键失败）。

联调和 E2E 过程中，Trace 和测试门禁抓出了 5 个真实问题，全部已落盘为回归用例：

| 现象 | 根因 | 修法 |
|---|---|---|
| 生成代码报 `Unterminated string in JSON` | 把百行 JS 塞进 `jsonMode` 字符串触发截断与转义失败 | `visual_scene` 改用原始 `javascript` 代码块输出 |
| 多轮改码第 3 轮报 `__seekTo is not a function` | 4096 Token 上限截断代码 + L1 无语法检查 + L2 未捕获异常绕过自愈 | 提额至 8192 Token、L1 加 `new Function` 语法门禁、L2 转为结构化诊断触发自愈 |
| SSE 进度条卡在 94% 不触发完成 | 94% 入库中事件误发了终态 `PREVIEW_READY`，前端提前关闭连接 | 94% 改为 `VERIFYING`，仅 100% 发终态事件 |
| AssetWiki 入库返回 500 或 `nodeId=undefined` | 预置身份键应为 `lovart-owner`、DTO 主键名为 `artifactNodeId` | 对齐真实服务端契约并补充跨服务 E2E-5 校验 |
| GitHub Actions gitleaks 报 2 处泄露 | 脱敏单测里写了高熵假密钥字面量 | 改为动态拼接低熵占位符，CI 全绿通过 |

当前本地单测 13/13、端到端测试 5/5（覆盖浏览器 UI、DeepSeek、FFprobe 音视频流、MCP 子进程与 `asset-llm-wiki` 真实 MySQL 血缘）和 GitHub Actions CI 均已通过。下一步演进聚焦两件事：在 `visual_scene` 中接入透明底角色图与代码骨骼的 Hybrid 混编，以及把 M5 分片渲染扩展到多机无状态 Worker 队列。
