---
title: "互动影游 Agent 架构设计：基于三平面视频底座的扩展、审阅自动化与 Coding-to-Video 混合轨"
date: "2026-12-28T14:15:00+08:00"
summary: "从《敕勒川》111 场互动影游实战的六大工程痛点出发，拆解 L1–L4 分层审阅 Harness 自动化、通用资产底座防重绘爆炸的领域策略解耦、Coding-to-Video 混合渲染演进，并基于 ReaTV/LibTV 三平面底座给出完整的 8 模块架构、跨模块时序与 JSON Handoff 契约。"
description: "AI 互动影游 Agent 系统架构方案：6 大制作痛点与返工复盘、L1-L4 审阅 Harness 自动化、不可变资产版本与外置 Domain Invalidation Policy、Coding-to-Video 混合渲染轨、基于三平面视频平台底座的 8 大模块拆分、七列泳道时序与 5 份 JSON Handoff 契约。"
tags: ["architecture", "harness", "agent", "game-dev"]
slug: "interactive-film-agent-architecture"
---

把能生成线性短剧的通用视频/设计 Agent 扩展为**互动影游（交互式电影 / 分支剧情视频游戏）设计 Agent**，核心难点不在单镜头画质，而在产出物形态的跃迁：从「单线时间轴 MP4」变成「**非线性叙事状态机（StoryGraph）+ 分段成片媒体 + 确定性交互浮层 + 可玩运行时（Web / Unity）**」。

本文结合两点真实底座展开设计：一是 [interactive-film-pipeline](https://github.com/jasoncai0/interactive-film-pipeline)（《敕勒川》：111 场、171 个选择、36 种死法、11 个结局、约 85 分钟成片，两天跑完立项到上架前置包）的实战返工教训；二是前文还原的 [三端共用的多模态视频 Agent 平台架构](/posts/video-agent-platform-architecture.html)（ReaTV / LibTV 三平面底座）与 [coding-to-video-agent](https://github.com/jasoncai0/coding-to-video-agent) 确定性渲染原型。全篇回答四个工程问题：痛点在哪、审阅 Harness 怎么自动化、通用资产底座如何防根节点重构雪崩、以及如何在不污染通用底座的前提下完成整体架构扩展。

---

## 一、互动影游工业化的 6 大工程痛点

在《敕勒川》全流程实战中，耗时最多的环节几乎全落在「非确定性生成媒体」撞上「强状态耦合的游戏工程」所引发的返工、对齐与并发冲突上。

### 1. 审阅重人工、口径不量化导致误报与漏检
影视审阅偏主观，但百场规模（111 场 / 85 分钟）靠人从头看到尾根本看不过来；交给 Agent 或外部审片，只要口径有一点模糊就会失控：
- **口径漂移引发 16 条 P0 误报**：主角规则最初只写了「不露嘴」，全片质检按最严口径把中远景闭嘴镜头也标为 P0。后来开工前写死口径「开口（说话/咀嚼/嘶吼）和近景特写必遮，中远景闭嘴可接受」，误报直接清零。
- **抽检维度不全拖到上架前返工**：前期只对「有对白的镜头」查主角露嘴，忽略了静态特写和结局片，结果上架前终检才发现 3 段结局片露嘴被迫重出。
- **口播配比未前置约束**：前期写成有声小说风格，事后被迫把 40 段成片全部重混，将第二人称旁白压到每段不超过 2 句，其余改成第一人称「主角心声」或纯画面表达。

### 2. 扩散视频是不可微黑盒，局部修改触发返工雪崩
代码改一行只需重编译；扩散视频改一个字、挡一张脸或调 0.5 秒构图，都可能重跑「首帧 → 尾帧 → 视频 → 混音 → 组装」整条链，且换随机种子无法保证修好：
- **局部镜头强行补人脸**：只想拍「手指翻页」或「手握军旗」，模型仍会根据参考图（甚至无参考图）强行补出主角正脸。必须写死所有人的头脸在画外；极近特写还会与「底部 20% 留字幕区」冲突，需取消字幕区约束并写死裁切到鼻尖以上。
- **首尾帧差异大导致叠化鬼影**：首尾帧构图跨度大时，模型会硬叠化或让人物半透明淡入，换随机种子无效，必须在提示词写清连续运镜方向与实体入画路径。
- **被迫设计 0/1/2 级零补拍修法**：为了止损，所有评审问题强制标注修法级别——0 级改文本/条件/引擎字段（如结局卡加 `after` 避免和结局片台词重复播两遍，分钟级解决）；1 级重配 TTS 或用前一镜末帧定格缓推顶替露脸收尾；万不得已才走 2 级补镜。

### 3. 跨模态与跨分辨率的一致性极易漂移
一部互动影游同时维护剧本台词、音轨（TTS + 同期声）、字幕时间轴（`cues`）、480p 样片与 1080p 母片四套强耦合数据：
- **480p 升 1080p 时 `audio2video` 44% 跑偏且烧字幕**：为保配角口型与字幕时间，同期镜喂 480p 原音轨走 `audio2video`。实测 167 镜里有 74 镜尾帧构图跑偏；提示词里若带引号括起来的中文台词，480p 没烧字、1080p 反而烧进了画面；部分镜头触发合规拦截后被迫降级 `frames2video` 并手动平移字幕。
- **`-shortest` 截短引发起点雪崩**：`audio2video` 重生成的音轨必须换回原片音轨；用 FFmpeg `-shortest` 会因几毫秒微差截短视频，导致后续镜头起点和字幕整体漂移，必须改用 `apad` 加 `-t <视频时长>` 锁死帧长。
- **派生片缓存与起声重测漂移**：白场、定格等本地派生片若按旧缓存复用，1080p 与 480p 时长不一致会拖偏整段；只改旁白时顺手重跑同期声起声检测，不同脚本算法差异会让原本对齐的字幕漂移 0.5–2 秒。

### 4. 分支状态爆炸与互动玩法失衡
- **2700 万状态空间爆炸**：全量枚举分支路径时把所有变量放进状态键，检查脚本直接跑崩；裁剪为「只保留影响分支跳转的字段」并让历史记忆按年份失效后才恢复秒级验证。
- **正确选项 62% 排第一**：人工写剧本顺手把好选项放第一个，玩家无脑狂点第一个就能通关；还有旗标命名歧义导致条件写反、对手线误用第二人称导致视角错乱。
- **剧本与成片台词漂移**：多会话按不同版本稿子配音，导致剧本导出稿与成片念的不一致。

### 5. 资产血缘不清与多轮返修版本失控
- **帧节点跨章节复用**：序章第一镜与终章某镜共用同一张「榻前帧」，修完终章才发现序章第一镜依然露嘴。
- **返修链无限递归与字典序踩坑**：同一场景经历 `fix-1` 到 `fix-10` 返修，反查产出脚本没剥离 `-fixN` 和重配 `-r6` 后缀导致无限递归；按字典序比较时 `fix10` 排在 `fix2` 前面；换片没清高清缓存导致组装器把旧问题镜头装回。
- **同进程组装文件锁自锁死**：同一进程连续组装多段成片，文件锁重复包装导致自锁死（CPU 0%、空挂 80 分钟）；差量发布只扫媒体清单漏传了新增的图鉴目录。

### 6. 多 Agent 并行编排冲突与配额争抢
- **共享 4 路服务端并发上限**：多会话共用账号配额，不统一调度频繁限流，甚至把瞬时 `request fail` 误判成「节点不存在」而错误降级；按「整批全退才升并发」又造成尾部空转，必须改成「实时总数 < 上限即补位」。
- **写冲突与指令冲突**：多子会话同时写媒体总表或撞名覆盖说明文件、子会话互派冲突任务、多会话同时跑全量路径检查把本机负载打到 60+。

---

## 二、人工审阅 Harness 自动化：L1–L4 分层方案

人工审阅中约 **70%–80% 的确定性检查与结构审查可以完全自动化**，剩余 20%–30% 的主观审美、情绪张力与商业合规保留为人工关键闸门。核心原则是把质检尽量左移：**能在代码层拦截的绝不留到视觉层，能在视觉层拦截的绝不留给人眼**。

| 层级 | 自动化率 | 触发时机 | 检查内容与工程实现 | 拦截案例 |
|---|---|---|---|---|
| **L1 静态规则与玩法仿真** | 100%（0 Token） | 清单合并 / 剧本提交 | 无头蒙特卡洛走局（3–6 万局，状态键剪枝）；口播配比 Linter；`cues` 单一真源回写剧本（缺失句打 `†`）；按数值解析 `-fixN` 返修链 | 抓出 62% 选项排第一并按场景 ID 确定性洗牌；校验 11 结局 / 36 死法全可达 |
| **L2 多模态确定性门禁** | 85%–90%（0 LLM Token） | 单镜出片当下 | 本地 OCR（macOS Vision / PaddleOCR，3000 帧约 10 分钟）；MediaPipe 人脸占比 + 嘴部开合检测；**48×27 灰度 SSIM（0.4 为界）**；Silero VAD 实测人声（≥0.25s）；1080p vs 480p 时长差（≤0.15s） | 精准捕获 `audio2video` 74/167 个跑偏镜头与 1080p 隐蔽烧字；杜绝派生片漂移 |
| **L3 VLM 语义裁判 + 有界自愈** | 半自动 | L2 全通过后 | 异源 VLM 审阅首/中/尾联系表（Contact Sheet），检查时代/服化道穿帮与情绪匹配；输出结构化 `QcReportV2` 并标 0/1/2 级修法；确定性 P0 自动进**最多 3 轮有界自愈** | 抓出南朝角色穿胡服；烧字自动去中文引号+否定词重跑，3 轮不过升人工 |
| **L4 人工决策闸门** | 人工拍板 | 3 个冻结里程碑 | 仅保留 3 个异步 `PENDING` 节点：大纲冻结、美术/声音定妆脸确认、终审情绪与上架合规；配 Web 审阅调试器（任意节点跳转 + 篡改旗标 + 版本切换） | 把 20 分钟重玩验结局压到 10 秒直达，压缩 80% 人工扫雷耗时 |

其中两个容易踩坑的实测细节值得单独说明：
1. **为什么 SSIM 要先缩到 48×27 灰度再比**：1080p 比 480p 更锐利，直接按原分辨率算 SSIM 会把一半正常升清镜头误判成偏差；缩到 48×27 灰度后分布呈清晰双峰，0.4 以下目检几乎全是真偏差（景别变近、姿势不同、首帧闪切或鬼影）。
2. **为什么 L3 自愈必须有界且分级**：无上限自愈会瞬间烧光算力积分；强制优先 0 级（改数据）和 1 级（重配/裁切/`apad -t` 重封装），最多 3 轮失败立即熔断转人工。

---

## 三、通用资产底座边界：根节点重构如何避免全树重绘爆炸

当一个根节点资产（例如主角定妆图或被多镜复用的首帧）需要重构时，如果照搬代码构建系统（Bazel / Make）的强一致级联重编，整个依赖树上的 70 个下游镜头全部重绘，成本和回归风险会瞬间失控。

但这里有一个极易踩中的架构陷阱：**能否直接在通用资产库底座里硬编码 `identity_hard`、`costume_soft`、`layout_only` 这类影视语义边？答案是绝对不行。** 一旦把影视概念塞进通用资产底座，就会污染平台 Schema，同一套资产树将无法复用到品牌设计、电商广告或 3D 游戏资产场景。

### 1. 通用底座 vs 领域策略的三层解耦

- **层 1：通用资产底座（完全领域无关）**
  - 节点只维护不可变版本 `asset_id@vN`、内容哈希与通用 `meta`。
  - 边只保留 3 种通用结构原语：`CONTAINS`（目录/资源树）、`DERIVED_FROM`（生成派生）、`REFERENCES`（普通引用），外加一个不透明扩展字段 `usage_slot`。
  - 底座只负责存储、权限树校验、血缘上下游查询和发布 `AssetVersionCreated` 事件，**永远不做「要不要重绘」的业务裁决**。
- **层 2：执行溯源自动捕获（Provenance Capture，零人工标注）**
  - 影视里的依赖语义天然对应模型工具调用时的入参槽位。工具落盘时自动把槽位名写进 `edge.usage_slot`（如 `face_ref`、`depth_layout`、`start_frame`、`audio_track`），无需人工维护边标签。
- **层 3：外置领域失效策略插件（Domain Invalidation Policy）**
  - 影视、品牌设计、3D 游戏各自注册独立 Policy 插件订阅 `AssetVersionCreated` 事件，按各自业务规则读取通用血缘图与 `usage_slot` 自行裁决影响面。

### 2. 防重绘爆炸的 6 项协同优化

基于上述解耦，把强一致全量重绘改为**感知一致性（Perceptual Consistency）**，通常可压减 70%–90% 的重构成本：

1. **不可变版本 + 延迟升级（Immutable Pin）**：重构产出 `char_hero@v2` 不覆盖 `v1`，下游默认继续 Pin `v1`，只标逻辑 `stale` 不自动重绘。
2. **槽位与变更语义二维过滤**：Policy 将根节点变更打标（`minor_detail` / `costume_change` / `face_swap`），与 `usage_slot` 做矩阵匹配（如 `depth_layout` 和 `audio_track` 直接阻断传播）。
3. **感知相似度剪枝**：调 `TOS Vectors`（ArcFace / CLIP）算 `v1` 与 `v2` 余弦相似度；中远景、背影、暗光或 <2 秒短镜头保持 Pin `v1`。
4. **成本阶梯降级**：真正需升级的镜头按 **L0 零生成热修（LUT 调色 / 裁切 / Coding-to-Video 参数热更）→ L1 局部 Inpainting / 换脸（锁光流与时长）→ L2 仅重出视频（`apad -t` 复用原音轨与 `cues`）→ L3 全链路重出** 阶梯降级。
5. **结构层解耦**：把高频变动的字幕、刻字、UI、红签从底层视频底片剥离到 Coding-to-Video 图层。
6. **Impact-Plan 预算熔断 + 波次灰度**：重构前先输出 `impact-plan`（受影响镜数、按 L0–L3 估算的 Credit 与耗时），超整片预算阈值强制熔断；通过后先跑 Wave 1（3–5 个核心特写）人工确认 `v2` 优于 `v1` 再放行 Wave 2。

---

## 四、Coding-to-Video 混合轨与中长期演进方向

扩散视频擅长「从无到有的写实表演」，Coding-to-Video（如 [coding-to-video-agent](https://github.com/jasoncai0/coding-to-video-agent) 基于 HyperFrames 路线的 Web2D / WebGL3D 确定性渲染）擅长「确定性、可迭代、可交互」。短期不做全片替换，而是走**混合管线（Hybrid Pipeline）**：

- **消灭烧字与零成本二改**：字幕、刻字（如碗底「欠一局」）、竖排红签、人物图鉴、地图推演、结局卡全部由确定性代码渲染；通过 `window.__applyVars(vars)` 桥接 CRDT 画布，改台词、换多语言、调字体零生成成本，且 Agent 二改自动保留人工精修。
- **Audio-First 音画驱动**：先生成 TTS 词级时间戳与 BGM 拍点，再反推 `window.__seekTo(t)` 帧级切点，彻底避开起声漂移。
- **验证前移到代码层**：L1 静态 Lint 禁止 `Date.now` / `Math.random` / 运行时 `fetch` 保逐帧确定性 + L2 Headless Chromium 黑屏/安全区检测 + L3 VLM 关键帧审查。
- **透明通道叠层与实时交互**：输出 VP9 Alpha 透明 WebM 叠在无字底片上，或在 Web/Unity 运行时直接渲染，让画面元素随玩家旗标实时联动。

中长期分三阶段演进：
1. **阶段 1（0–3 个月）**：浮层与信息类镜头全面 Coding 化，消除 40% 以上零碎补镜。
2. **阶段 2（3–9 个月）**：底片与前景解耦，扩散模型只出无字纯净底片，运镜、动态立绘、光效与分支状态由确定性代码时间轴装配。
3. **阶段 3（9–18 个月）**：结合 WebGPU 与低延迟实时驱动，从预渲染有限分支视频演进为代码驱动的实时可交互剧场。

---

## 五、基于 ReaTV / LibTV 底座的互动影游 Agent 架构设计

沿用 [ReaTV / LibTV 三平面平台架构](/posts/video-agent-platform-architecture.html)（控制编排面、双层模型路由与安全出网面、近存储媒体数据面），不推倒重做，而是通过**底座最小原语增强 + 领域 Skill / Policy / MCP / Sandbox Profile 外挂**完成扩展。

{{< fig "diagrams/01-interactive-film-architecture.svg" "互动影游 Agent 扩展全景架构：实线为 ReaTV/LibTV 通用底座复用与最小增强，虚线为互动影游领域插件、三视图扩展与专用 Sandbox Profile。" >}}

### 8 大核心模块拆分与边界

| 模块 | 所属平面 | 底座复用 vs 领域新增 | 核心职责与工程契约 |
|---|---|---|---|
| **1. CRDT 三视图工作台** | 创作应用层 | 复用 CRDT 画布 + 扩展三视图 | 联动「分支剧情节点图（StoryGraph）+ 单场镜头/时间轴 + 内嵌可玩 Web 审阅调试器」，支持 Point-to-Edit 时空锚点改稿 |
| **2. Canda 主从编排器** | 控制编排面 | 底座复用 + 闸门与写锁增强 | 阶段冻结闸门（大纲→定妆→480p→1080p→打包）；主会话独占总表写入与派单；4 段保 Prefix KV Cache（Block 2 注入 `BibleContract`）；分钟级任务与人工闸门共用 `PENDING` + `join_barrier` |
| **3. StoryGraph 叙事引擎** | 控制编排面（外挂） | 领域新增 | 维护分支节点、选项、旗标与结局 Schema；强制 `cues` 单一真源回写剧本；状态键剪枝支撑 L1 蒙特卡洛仿真 |
| **4. 资产底座与 Domain Policy** | 数据面 + 控制面 | 底座补 `asset@vN` 与 `usage_slot` + Policy 外置 | 底座存不可变版本与通用边并发变更事件；影视 Policy 订阅事件执行三重剪枝、`impact-plan` 预算估算与波次灰度 |
| **5. TGW 调度与 Credit 账本** | 模型路由面 | 底座复用 + 并发池增强 | 多模态能力矩阵；账号级全局并发信号量池（空位即补）；`audio2video` 合规降级 `frames2video`；两阶段预冻结/实扣/退款账本与熔断 |
| **6. Coding-to-Video 子 Agent** | 控制面（MCP）+ 数据面 | 领域新增 | MCP 接入，Audio-First 驱动 `Engine-Web2D/WebGL3D`，遵循 `window.__seekTo(t)` 与 `window.__applyVars(vars)`，输出 VP9 Alpha WebM 或运行时包 |
| **7. L1–L4 审阅与自愈 Harness** | 控制面 + 质检沙箱 | 扩展 ReaTV `QcReportV2` | 串起 L1 走局、L2 `media/qc-probe` 探针、L3 异源 VLM Judge 与最多 3 轮有界自愈（0/1/2 级修法），L4 人工闸门 |
| **8. 隔离组装与双端编译器** | 近存储数据面 | 扩展 Sandbox Executor Profile | `media/ffmpeg-transform` 强制「一段一子进程」+ `apad -t`；`build/playable-export` 输出 Web 差量调试包（≤256MB）与终版 Unity/Steam 包 |

### Sandbox Executor Profile 扩展清单

| Profile ID | 运行时与池 | 网络与文件系统边界 | 核心用途 |
|---|---|---|---|
| `media/ffmpeg-transform@v3`（原有） | `runc` / Kata；`media-cpu` | 无公网；TOS 只读输入；**一段一子进程** | 混音、拼接、Alpha 叠层、`apad -t` 锁时长、降码率 |
| `media/qc-probe@v1`（新增） | `runc`；`media-cpu` / 轻 GPU | 无公网；只读挂载成片与 480p 基准 | OCR 查烧字、MediaPipe 露嘴、`48×27` 灰度 SSIM、Silero VAD、时长差对账 |
| `render/hyperframes-c2v@v1`（新增） | `runsc` / Kata；`render-cpu` | 禁运行时 `fetch`；字体与组件库只读 | L1 静态 Lint、Headless Chromium 分片出帧导出 MP4 / VP9 Alpha WebM |
| `build/playable-export@v1`（新增） | `runc`；`build-cpu` | 无公网；输出落盘发布桶 | L1 蒙特卡洛走局、Web 差量调试包、终版 Unity/Steam 上架前置包 |

---

## 六、三条核心数据流交互时序

### 1. 分场并行生产 → L2 确定性门禁 → L3 语义审阅与有界自愈

沿用 ReaTV 固定七列泳道（左控制、中路由、右资产），显式标出「① 入圈压缩 / ② 出圈解引 / ③ 落盘收敛」三次载荷变形以及 `join_barrier` 异步挂起断裂带：

{{< fig "diagrams/02-production-qc-swimlane.svg" "七列泳道时序：分场并行生产在 PENDING 处销毁协程释放内存，出片落盘即在数据面跑完 L2 确定性探针，未过则进入最多 3 轮局部自愈。" >}}

### 2. 根节点资产重构：不可变版本 Pin → 领域 Policy 剪枝 → 波次热修

当主角定妆图从 `v1` 重构为 `v2` 时，通用底座只签发新版本并发事件，影视 Policy 插件完成三重剪枝与预算熔断，将 70 镜全量重绘压减至 20 镜分波次局部修复：

{{< fig "diagrams/03-root-asset-invalidation-sequence.svg" "根节点资产重构时序：通过不可变版本 Pin、槽位与感知相似度三重剪枝、impact-plan 预算熔断和 Wave 1/2 灰度验证，避免全树重绘爆炸。" >}}

### 3. Coding-to-Video 混合轨渲染、隔离组装与双端编译交付

写实底片与确定性代码图层彻底解耦；每段成片在独立子进程沙箱中完成 Alpha 叠层与 `apad -t` 锁时长组装，通过 L1 蒙特卡洛全局走局后分别走向高频 Web 调试出口与终版 Unity/Steam 出口：

{{< fig "diagrams/04-c2v-hybrid-render-export.svg" "Coding-to-Video 混合轨与双端交付数据流：Audio-First 驱动确定性渲染与 CRDT 变量热更，L1 玩法仿真全通过才允许发布。" >}}

---

## 七、5 份核心跨模块 JSON Handoff 契约

### 1. 通用资产底座写入（自动捕获 `usage_slot`，底座零影视硬编码）

```json
{
  "ingest_job_id": "ing_20261228_042",
  "target_uri": "asset://team_film/proj_chilechuan/shot_042@v2",
  "source_stream_url": "https://vendor-tmp.example.com/v_9912.mp4",
  "parents": [
    { "uri": "asset://team_film/proj_chilechuan/char_hero@v2", "edge_type": "DERIVED_FROM", "usage_slot": "face_ref" },
    { "uri": "asset://team_film/proj_chilechuan/frame_042_start@v1", "edge_type": "DERIVED_FROM", "usage_slot": "start_frame" },
    { "uri": "asset://team_film/proj_chilechuan/audio_042_sync@v1", "edge_type": "REFERENCES", "usage_slot": "audio_track" }
  ],
  "meta": { "scene_id": "sc_042", "shot_type": "close_up", "resolution": "1080p", "duration_ms": 5000, "fix_round": 2 }
}
```

### 2. 领域失效策略 `impact-plan`（预算熔断与波次灰度单）

```json
{
  "plan_id": "imp_hero_v1_to_v2",
  "trigger_event": { "asset": "asset://team_film/proj_chilechuan/char_hero", "from": "v1", "to": "v2", "diff_tags": ["costume_change"] },
  "summary": {
    "total_downstream": 70,
    "skipped_by_slot_or_perceptual": 50,
    "actionable_shots": 20,
    "estimated_credits": 148.5,
    "budget_threshold": 200.0,
    "circuit_breaker": "PASS"
  },
  "waves": [
    {
      "wave": 1,
      "label": "核心特写灰度验证",
      "requires_human_gate": true,
      "actions": [
        { "shot_uri": "asset://.../shot_042@v1", "upgrade_level": "L2_VIDEO_ONLY", "keep_audio": true, "est_credits": 12.0 },
        { "shot_uri": "asset://.../shot_089@v1", "upgrade_level": "L1_INPAINT", "keep_audio": true, "est_credits": 6.5 }
      ]
    },
    {
      "wave": 2,
      "label": "其余主线镜头与 C2V 热更",
      "actions": [
        { "shot_uri": "asset://.../ending_card_03@v1", "upgrade_level": "L0_C2V_VARS_PATCH", "est_credits": 0.0 }
      ]
    }
  ]
}
```

### 3. L2/L3 结构化审阅工单（扩展 ReaTV `QcReportV2`）

```json
{
  "report_id": "qc_sc042_r3",
  "scene_id": "sc_042",
  "stage": "1080p_master",
  "items": [
    {
      "layer": "L2_PROBE",
      "code": "BURNED_TEXT_DETECTED",
      "severity": "P0",
      "fix_level": 2,
      "shot_id": "shot_042_02",
      "timestamp_ms": 1800,
      "evidence_frames": ["asset://.../qc/042_02_1800@v1"],
      "metrics": { "ocr_text": "宇文泰冷笑", "ocr_confidence": 0.94 },
      "auto_fixable": true,
      "retry_count": 1,
      "max_retries": 3,
      "suggested_action": "strip_quoted_dialogue_and_retry_a2v"
    },
    {
      "layer": "L2_PROBE",
      "code": "DURATION_DRIFT_VS_480P",
      "severity": "P0",
      "fix_level": 1,
      "shot_id": "shot_042_03",
      "metrics": { "dur_480p_ms": 5000, "dur_1080p_ms": 5240, "diff_ms": 240 },
      "auto_fixable": true,
      "suggested_action": "remux_with_apad_and_exact_t"
    }
  ],
  "verdict": "AUTO_HEAL_THEN_HUMAN"
}
```

### 4. Coding-to-Video 混合轨渲染请求（MCP Tool 入参）

```json
{
  "tool": "c2v_render_overlay",
  "scene_id": "sc_042",
  "engine": "web2d",
  "output_format": "webm_vp9_alpha",
  "resolution": "1920x1080",
  "fps": 30,
  "audio_sync": {
    "duration_ms": 5000,
    "word_timestamps": [{ "word": "欠一局", "start_ms": 1200, "end_ms": 1950 }]
  },
  "crdt_vars": {
    "inscription_text": "欠一局",
    "banner_title": "天平四年 · 晋阳",
    "font_family": "SourceHanSerifCN",
    "theme_accent": "#A62C2B"
  },
  "verification": { "l1_static_lint": true, "l2_safe_area_check": true, "max_self_heal": 3 }
}
```

### 5. L1 蒙特卡洛玩法仿真校验结果

```json
{
  "sim_job_id": "sim_chilechuan_v12",
  "runs": 50000,
  "state_key_pruned_fields": ["loyalty_gao", "has_seal", "year_phase"],
  "endings": { "total": 11, "reachable": 11, "unreachable_ids": [] },
  "deaths": { "total": 36, "reachable": 36 },
  "choice_bias": { "first_option_optimal_ratio": 0.34, "threshold": 0.45, "shuffled_by_scene_id": true },
  "script_cues_sync": { "drifted_lines": 0, "unspoken_marked_dagger": 4 },
  "verdict": "PASS"
}
```

---

## 八、分期落地路线图（9–13 周）

| 阶段 | 工期 | 交付范围 | 验收硬指标 |
|---|---|---|---|
| **P1：非线性能玩闭环** | 2–3 周 | `StoryGraph` Schema、Canda 阶段闸门与单一写入者锁、TGW 并发信号量池、L1 蒙特卡洛走局、Web 单页调试引擎 | 输入大纲端到端产出 480p 可玩分支 Demo，全结局可达、零写冲突 |
| **P2：审阅自动化与混合轨** | 3–4 周 | `media/qc-probe@v1`（OCR / 露嘴 / SSIM / VAD）、L3 有界 3 轮自愈、1080p 升清复用与返修叠加、`render/hyperframes-c2v@v1` 浮层接入 | 人工审阅耗时下降 ≥70%，文字/UI 改动零补镜，1080p 升清时长漂移清零 |
| **P3：资产治理与商业交付** | 4–6 周 | 资产不可变版本 + `usage_slot` 自动捕获、`Domain Invalidation Policy`（`impact-plan` 预算熔断 + 波次灰度）、CRDT 三视图画布、Unity/Steam 打包器 | 根节点重构成本压降 70%–90%，支持多人多 Agent 协同直出上架前置包 |
