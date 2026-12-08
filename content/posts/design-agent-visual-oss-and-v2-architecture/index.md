---
title: "18 个视觉与视频开源项目拆解：设计 Agent 的代码转视频选型与自我调优 v0.2"
date: "2026-12-08T11:40:00+08:00"
summary: "把社区热传的 18 个 AI 视频与视觉开源工具还原为四个技术层级：本机只装 Impeccable 与 HyperFrames，拆出 Hallmark 发牌器、OneTake 连续性探针与 Huashu Motion 时空锚点协议，确立零编译 HTML+GSAP 动效渲染主轨，并将自我调优设计 Agent 架构升级至 v0.2。"
description: "面向设计 Agent 开发者的 18 个视觉/视频开源项目全量核实与架构吸纳方案：四层技术归位、HyperFrames 与 Remotion 双轨渲染选型、五组源码级核心机制拆解，以及自我调优设计 Agent v0.2 的三级短路评测漏斗与落地排期。"
tags: ["agent", "architecture", "evaluation", "context-engineering"]
slug: "design-agent-visual-oss-and-v2-architecture"
---

社区流传的一份「18 个 AI 做视频开源 Skill 清单」里，真正值得设计 Agent 开发者装进本机全局环境的只有 `Impeccable` 和 `HyperFrames` 两个；另外 6 个高价值仓库只该稀疏检出源码、把内部机制拆进自己的架构，其余 10 个分属沙箱底层标准库、按需辅轨框架、远端 GPU 推理引擎或重叠提示词，盲目全装只会引发上下文规则打架与本地环境污染。

前序文章分别搭好了设计 Agent 的七层自我调优骨架（见[让设计 Agent 自己变好：一套可落地的自我调优架构](/posts/design-agent-self-tuning.html)）、静态品牌契约（见 [134 份 DESIGN.md 里的设计 Agent 契约层](/posts/design-md-agent-contract.html)）以及扩散类生图生视频 API 的异步接入（见[设计 Agent 的媒体工具：视频与图片生成是怎么接进来的](/posts/design-agent-media-tools.html)）。为方便单独阅读，七层骨架自下而上依次为：L0 多模型路由网关、L1 上下文预算组装、L2 租户资产与血缘权限树、L3 技能注册表与 MCP（Model Context Protocol）工具网关、L4 协同画布编排循环、L5 评审裁判与指标聚合、L6 策略版本灰度与回滚。把这 18 个开源项目逐一核对后，正好补齐此前留下的三块拼图：品牌字效与 UI 演示视频怎么做到像素级可控、用户指着某帧某元素改稿怎么避免整页重生成、离线回放与线上质检怎么甩掉高昂的多模态裁判大模型（VLM）Token 账单。

> 数据与口径说明：仓库结构与脚本机制均基于 2026-12-08 本地检出的 `main` 分支源码核实，包括 `pbakaus/impeccable`（引擎 v0.1.36）、`heygen-com/hyperframes`、`Nutlope/hallmark`、`feitangyuan/onetake`、`alchaincyf/huashu-motion`（v0.6.1）、`nexu-io/open-design`、`storytold/effectcraft` 与 `ahujasid/mcp-for-blender`。第四节架构方案 v0.2 中的局部改稿省 70% 以上 Token、前置探针削减 60% 以上裁判开销为架构预算目标值，非线上生产实测。

## 1. 先按架构角色拆箱：18 个项目分属四个不同技术层

把 18 个项目混称为「18 个做视频的 Skill」会误导技术选型；按它们在系统里的真实运行位置切分，实际横跨了 Agent 技能与 MCP 桥接（9 个）、程序化渲染与推理引擎（4 个）、底层音视频与前端标准库（3 个）、独立桌面端工作台与应用（2 个）四个层级。

{{< fig "diagrams/01-oss-four-tiers.svg" "18 个开源项目经技术层级归位与三条架构门禁过滤后，收敛为装 2 个、拆 6 个、引 6 个、弃 4 个四档处置。" >}}

之所以要设中间那道过滤漏斗，是因为设计 Agent 运行时比个人脚本多出三条硬约束：

1. **同域审美规则在 L1 只能留一套激活主干。** 主流编码与设计 Agent 宿主（Claude Code、Codex、Antigravity 等）默认把全局 `skills/*/SKILL.md` 头部 YAML 的名称与 `description` 注入系统前缀，按语义匹配激活正文。`Impeccable`、`Hallmark`、`Taste Skill` 都在定义排版配色与去模板味规则；三套同时挂载不仅白吃数千字节前缀预算，还会在字号阶梯、留白比例和栅格写法上给出冲突指令，导致产出风格在会话间随机摇摆。
2. **内嵌进商业产品的渲染底座必须先过协议与编译时延关。** 个人写脚本可以用任何开源框架，商业设计 Agent 内嵌渲染器则必须核查企业许可证限制，并优先选择无需打包器转译、能在浏览器沙箱 `iframe` 里毫秒级出首帧的技术栈。
3. **重显存模型推理与端侧编排必须物理隔离。** `ComfyUI` 这类节点式扩散工作流依赖大显存 GPU 与数十 GB 权重文件，在生产架构里应当固化为有向无环图（DAG）JSON 部署在远端推理集群，由 L3 工具网关通过异步任务协议调用，绝不塞进端侧或编排容器。

按这三条门禁过筛，18 个项目的核实结果与四档处置（`[装]` 2 个、`[拆]` 6 个、`[引]` 6 个、`[弃]` 4 个）如下表：

| 处置 | 项目与仓库 | 真实技术层级 | 核心机制、许可证与架构落点 |
| --- | --- | --- | --- |
| `[装]` | `Impeccable` (`pbakaus/impeccable`) | Agent Skill + Rust 检测 CLI | 24 个局部修稿指令、`DESIGN.md` 契约、62 条零 Token 静态反套路规则；装入全局，规则迁入 L5，指令迁入 L3 |
| `[装]` | `HyperFrames` (`heygen-com/hyperframes`) | 程序化渲染引擎 + Skills | Apache-2.0；无头 Chrome 逐帧 `seek` HTML+GSAP 后交 FFmpeg 编码；装入全局核心 Skill，定为 L3 动效主轨沙箱 |
| `[拆]` | `Hallmark` (`Nutlope/hallmark`) | Agent Skill + 门禁脚本 | 仅检出源码；拆解 `theme.mjs` 三轴风格发牌器入 L2，拆解 `sloplint.mjs` 源码与渲染门禁规则入 L5 |
| `[拆]` | `OneTake` (`feitangyuan/onetake`) | Agent Skill + 抽帧探针 | 仅检出源码；PolyForm 非商用协议禁直接拷代码，按公开几何定义在 L5 独立重现连续性与字高探针 |
| `[拆]` | `Huashu Motion` (`alchaincyf/huashu-motion`) | Agent Skill + 本地预览台 | 仅检出源码；拆解 `data-om-id` 时空锚点点击改稿协议与三态偏好隔离机制入 L4 |
| `[拆]` | `Open Design` (`nexu-io/open-design`) | 独立桌面端工作台 | Apache-2.0；仅检出源码作同类设计 Agent 竞品对照（150 套品牌契约与具名产物触碰校验），不装客户端 |
| `[拆]` | `EffectCraft` (`storytold/effectcraft`) | 程序化渲染与合成引擎 | MIT / Apache-2.0；Rust 实现的类 After Effects `.ecproj` 声明式图层关键帧树，仅检出参考图层 Schema |
| `[拆]` | `Blender MCP` (`ahujasid/mcp-for-blender`) | MCP 桥接服务 + Blender 插件 | 仅检出源码；提取三维数字内容创作（DCC）软件接入 L3 网关的「场景树查询 + 视口截屏 + 脚本补丁」契约 |
| `[引]` | `FFmpeg` (`FFmpeg/FFmpeg`) | 底层音视频标准工具 | 本机 `/opt/homebrew/bin/ffmpeg` 已就绪，所有逐帧截图压制 MP4/WebM 与混音的底层编码器 |
| `[引]` | `GSAP` (`greensock/GSAP`) | 前端时间轴动画标准库 | 提供暂停态时间轴精确跳转 `tl.seek(t)`，不装插件，直接内置进 L3 动效渲染沙箱基础模板 |
| `[引]` | `Three.js` (`mrdoob/three.js`) | 前端 WebGL/WebGPU 3D 库 | 网页三维场景与相机轨道运行时，按需打包进 L3 三维视图沙箱模板 |
| `[引]` | `Remotion` (`remotion-dev/remotion`) | 程序化渲染引擎（React） | 超 3 人商业公司需购买企业授权；不全局安装，作为 L3 长视频混剪隔离辅轨按需挂载 |
| `[引]` | `Remotion Skills` (`remotion-dev/skills`) | Agent Skill（框架约束） | 约束必用 `useCurrentFrame()` 等帧渲染条款；仅随 Remotion 辅轨容器配套挂载，不进主会话默认前缀 |
| `[引]` | `OpenScreen` (`getopenscreen/openscreen`) | 独立桌面端录屏应用 | MIT；光标自动跟随缩放与本地离线字幕（Screen Studio 平替），个人录产品演示时按需安装 |
| `[弃]` | `ComfyUI` (`comfyorg/ComfyUI`) | 扩散模型推理引擎 | 本机不装；重 GPU 显存依赖，统一部署于远端推理集群固化为 API 工作流后经 L3 网关调用 |
| `[弃]` | `Taste Skill` (`Leonxlnx/taste-skill`) | Agent Skill（审美提示词） | 本机不装；与已装的 `Impeccable` 职责高度重合，避免 L1 同域审美规则打架 |
| `[弃]` | `Anything2Explainer` (`Vincentwei1021/anything2explainer`) | Agent Skill（讲解视频流） | 本机不装；绑定文本转语音（TTS）与 Remotion 模板，与现有单页图解工具链重合 |
| `[弃]` | `Lemo-Opuscar` (`lemomo-ai/lemo-opuscar`) | Agent Skill（99 套短片模板） | 本机不装；硬编码模板包体量过重且强绑定单一模型长输出，由 L2 自建轻量化风格种子库替代 |

若宿主环境里原本装有其他通用前端审美 Skill（例如本机原有的 71 行 `frontend-design`），装入 `Impeccable` 后必须同步收窄旧 Skill 的 frontmatter `description`（仅在显式点名调用时激活）或直接归档停用，确保常规 UI 生成与改稿任务只命中一套审美规范。

## 2. 动效与视频底座选型：为什么主轨选零编译 HTML+GSAP 而非 React 编译栈

设计 Agent 交付产品宣传片、品牌字效海报和交互演示时，主流工程选型已经收敛为「`HyperFrames` 零编译 HTML+GSAP 为默认主轨（覆盖约 85% 动态设计任务），统一抽帧契约后按需外挂独立 `Remotion` Worker 为辅轨（覆盖约 15% 长视频混剪任务）」。L3 路由器的量化分流规则定为：目标时长 `<= 60 秒` 且单音轨的动效海报、UI 演示与发布会短片默认进主轨；时长 `> 60 秒`、带多音轨逐词时间线字幕或跨十个以上镜头复用复杂数据组件的任务分流至辅轨。

扩散类视频生成模型擅长写实光影与自然镜头运动，一旦遇到品牌 Logo 几何边缘、精确中文排版、真实产品 UI 界面流转，就会频繁出现笔画粘连和布局漂移。2026 年密集涌现的 `HyperFrames`、`OneTake`、`Huashu Motion`、`Open Design` 全部绕开了像素级扩散直出，改走「Agent 写确定性网页动画代码 → 无头浏览器逐帧拨动时钟截图 → FFmpeg 压制视频」路线。在这条路线内部，`HyperFrames` 与 `Remotion` 及纯扩散视频流的工程取舍对比如下：

| 对比维度 | HyperFrames 主轨（HTML + CSS/SVG + GSAP） | Remotion 辅轨（React + TypeScript + Bundler） | 纯扩散视频模型（API / ComfyUI 远端流） |
| --- | --- | --- | --- |
| 首帧可交互预览时延 | 100 毫秒内（单文件直塞沙箱 `iframe` 即看） | 3 至 12 秒（需经历 TS 转译与 Webpack/Rspack 打包） | 30 秒至 4 分钟（排队与多步去噪推理） |
| 品牌字效与 UI 保真度 | 100% 矢量与真实 DOM 还原，零错别字 | 100% 矢量与组件还原，零错别字 | 低，小字号中文与真实界面控件易畸变 |
| Agent 直出一次编译率 | 高，原生 HTML/GSAP 语法扁平，无闭包状态陷阱 | 中，易踩 React Hook 规则、类型报错与异步资源阻塞 | 高（仅拼 JSON 参数），但画面抽卡返工率高 |
| 局部指哪改哪成本 | 极低，凭节点 `id` 与 CSS 变量原位热改 | 中高，需解析修改 JSX 抽象语法树（AST）后重打包 | 高，局部重绘与前后帧运动衔接难对齐 |
| 企业商业产品内嵌协议 | Apache-2.0，商业 SaaS 直接内嵌零授权费 | 团队超 3 人的商业公司需按席位与渲染量买企业授权 | 按 GPU 卡时或厂商 API 积分计费 |

{{< fig "diagrams/02-dual-track-render.svg" "双轨渲染沙箱通过 SeekableFrameContract 时间轴抽帧契约汇合：主轨走零编译 HTML+GSAP 实现毫秒首帧预览与节点热改，辅轨隔离重工程 React 编译与企业商业授权。" >}}

双轨并存的关键是不让上层编排器和质检器感知底层框架差异。只要在 L3 渲染层定义统一的 `SeekableFrameContract` 抽帧契约，强制任何动态产物满足三条不变式，两套渲染栈就能共用同一套预览、探针与编码管线：

1. **画面状态完全由时间参数决定。** 页面必须暴露暂停态时间轴注册表（如 `HyperFrames` 的 `window.__timelines["<composition-id>"] = tl` 或统一封装的 `window.__seek(t)`），严禁调用 `Date.now()`、无种子的 `Math.random()`、`setInterval` 或未预加载的实时网络请求，保证任意两次跳转到 `t = 2.40s` 截出的像素字节完全一致。
2. **仅驱动合成层变换并禁绝非受控状态累加。** 位移与缩放只准动画化浏览器合成层属性 `transform`（`x`、`y`、`scale`、`rotation`）与 `opacity`，禁止对 `left`、`top`、`width`、`height` 做逐帧补间以避免布局重排抖动与亚像素文字跳动；同时严禁在受控时间轴外挂载原生 CSS `transition`、跨帧累加状态回调或增量物理模拟，消除跳帧截图与顺序播放画面不一致的 `history-dependent` 历史依赖缺陷。
3. **重工程长视频通过进程边界隔离授权与依赖。** 命中长视频分流条件的任务由独立容器内的 Remotion Worker（配套挂载 `Remotion Skills`）编译为符合同一抽帧契约的 Bundle 后交回公共编码器，既复用了 React 生态的混剪组件库，又把企业席位授权与重打包开销锁死在 15% 的专用队列内。

## 3. 从八个检出仓库源码里提炼的五组核心机制

把装入全局的 2 个项目与稀疏检出到本地参考目录的 6 个仓库源码逐一拆开后，真正值得搬进商业设计 Agent 的是下面五组已经验证过边界细节的工程机制：

1. **用三轴前置发牌与历史防撞车日志替代负向禁止词（源自 `Hallmark`）。** 大模型在无视觉锚点时生成网页或海报，会高概率坍缩到紫蓝渐变、Inter 字体、套娃圆角卡片和居中胶囊小标题。光在提示词里写「禁止使用紫色渐变」遵从率很低。`Hallmark` 的 `skills/hallmark/scripts/theme.mjs`（660 行零依赖脚本）把 100 多套策展视觉主题按底色明度色相（`paper`）、标题字体骨架（`display`）、强调色冷暖色相（`accent`）三个正交轴建索引，生成前先调 `node theme.mjs deal --genre <类目> --prompt "<需求>"` 发出 3 张具体底牌，再用 `theme.mjs check --log .hallmark/log.json` 校验最近任务未重复命中相同的三轴组合。用正样本发牌加历史轴向去重，从源头切断均值坍缩。
2. **在静态品牌契约之上补齐 `FRAME.md` 镜头翻译层与具名产物触碰校验（源自 `HyperFrames`、`Open Design`）。** 静态 `DESIGN.md`（`Open Design` 仓库内置了 150 多套品牌设计系统样本）管住了品牌色值、圆角与配额，但网页设计规范直接搬进视频必出事故：网页正文 `14px` 在 `1920x1080` 视频流缩到手机屏上难以辨认，网页顶栏导航搬进宣传片全是冗余噪音。`HyperFrames` 的 `FRAME.md` 与 `SKILL.md` 给出了量化转换规则：保留品牌原子色板与字体资产不变，剔除网页导航壳，强制所有运动主体收在画幅中央 `90%` 动作安全框内（防止端侧信息流裁边或播放控件遮挡），核心标题与字幕收在 `80%` 字幕安全框内，并将镜头最小可读字号抬升至 `24px` 以上；交付收尾时参考 `Open Design` 的 `run-deliverable-validation.ts`，机械校验声明的入口文件是否确被本轮修改触碰且媒体类型匹配。
3. **用稳定节点标识打通时空锚点改稿、图层树桥接与三态偏好隔离（源自 `Huashu Motion`、`EffectCraft`、`Blender MCP`）。** 用户对视频或复杂画布提意见时，口述「把中间弹出来的卡片改大一点」极易导致模型改错对象甚至重写整个文件。`Huashu Motion` 规定所有可点选 DOM 节点必须挂载稳定不变的 `data-om-id="name"`（Canvas/WebGL 区域注册 `OM.region(id, t => [x,y,w,h], label)`），可调文案与色值绑定 `data-var-text` 或 CSS 变量；用户在预览台点击某帧提意见后，`om inbox` 直接捕获 `{ 评论文本, 时间戳 t, 指针下元素 ID 与源码行号, 当前变量值 }`，`om look <id>` 同步导出该帧全景 PNG 与点击热区局部特写 PNG 喂给模型做最小修改。同理，接入三维建模或专业合成软件时（对照 `Blender MCP` 的 `server.py` 与 `EffectCraft` 的 `.ecproj` 声明式图层关键帧树），工具接口统一收敛为 `get_scene_tree`（读结构化节点树）、`capture_viewport`（带尺寸上限保护的视口快照）、`apply_patch`（写增量节点或脚本补丁）三件套。针对改稿沉淀的记忆，`Huashu Motion` 的 `om learn` 严格实行三态隔离：单用户主观口味标为 `preference` 只留该用户本地，绝不升为全局规则；单次观察标为 `observed`；仅跨两次以上任务复现或可量化的规律标为 `verified` 并优先写进检测脚本。
4. **用编译型与零依赖静态检查器做零 Token 反模板味门禁（源自 `Impeccable`、`Hallmark`）。** `Impeccable` 随包下发了独立的 Rust 原生二进制（`~/.impeccable/bin/0.1.36/impeccable`），不调大模型、零 API 成本，单次扫描即可检出 62 条设计缺陷（如 `overused-font` 拦截泛滥默认字体、`ai-color-palette` 拦截紫青霓虹配色、`flat-type-hierarchy` 拦截标题与正文字号层级比小于 `1.25x`、`border-accent-on-rounded` 拦截圆角卡片单侧粗竖条，还能直接读取本地背景图像素判定叠字对比度违规）。`Hallmark` 的 `sloplint.mjs`（4426 行）与 `sloplint-render.mjs` 则覆盖 HTML/CSS/JSX/Vue 源码与浏览器渲染态 DOM 几何检查，并支持 `--before` 与 `--kept` 比对改版前后核心文案信息是否被模型擅自删丢。
5. **通过劫持画布上下文与 10Hz 抽样量化检验镜头连续性与运动字高（源自 `OneTake`）。** 宣传片生成最常见的毛病是退化成「带缓动的幻灯片」：上一幕元素全灭，下一幕硬切一张新卡片。`OneTake` 的 `scripts/probe.py`（460 行）实现了零人工标注的连续性探针：在页面脚本运行前注入钩子，同步追踪所有可见 DOM 变换矩形与 `CanvasRenderingContext2D.prototype` 的每次 `drawImage`、`fillText`、`fillRect` 坐标；当 `0.4s` 时间窗内超过半数屏幕绘制面积的元素更换身份时记为一次镜头边界，检查是否有跨边界存活并持续位移缩放的视觉主体（`CARRIED`）或稳定容器框（`ANCHORED`），按 `(carried + anchored / 2) / boundaries` 计算连续性得分（低于 `0.60` 即判定存在明显硬切幻灯片感），并统计每次位移在完成 `80%` 路程前所耗时间占比（`t80 >= 0.55` 才算柔和加减速）。配套的 `legible.py` 以 `10Hz` 频率调用 `window.__legible(t)`，逐词校验阅读窗口内的屏幕字高（`< 24px` 判失败）、三维透视挤压比 `squash`（定义为屏幕投影字高与字宽之比，`< 0.60` 说明文字侧转过陡难以辨认）及字幕区遮挡碰撞。商业产品落地时需注意避开其 PolyForm 非商用源码，依据上述几何指标独立编写 Playwright 探针。

## 4. 合入自我调优架构 v0.2：分层增量与三级短路评测漏斗

将上述五组机制合入七层自我调优架构（升级为 v0.2，L0 模型路由网关保持不变），核心结构变化落在「前置约束具体化、中置改稿局部化、后置评测三级短路化」三处。

{{< fig "diagrams/03-v2-architecture-loop.svg" "自我调优设计 Agent v0.2 双回路：正向装配新增品牌契约槽位、三轴发牌与时空锚点局部改稿；右侧 L5 自下而上以两级零 Token 探针短路拦截违规并触发局部自愈，仅放行合格候选进入异源 VLM 裁判与离线调优回流。" >}}

对比 v0.1，L1 至 L6 各层的职责边界与调优策略升级如下：

1. **L1 上下文层与 L2 资产层联动完成「固定契约 + 动态发牌」。** L1 在消息最前端划出固定槽位 `BrandContract`（默认占总上下文预算 `10%` 至 `15%`），静态任务填入 `DESIGN.md` 值层与配额规则，动效任务自动追加 `FRAME.md` 安全框与 `24px` 字号下限，靠稳定前缀命中 L0 LLM Gateway 的键值缓存（KV Cache）。L2 资产检索在向量召回前增加三轴风格发牌器，将命中的 `style_seed_id` 写入资产血缘树，使回滚或下架劣化风格模板时可秒级定位受影响产物。
2. **L3 能力层与 L4 编排层打通「原子修稿算子 + 时空锚点局部 Patch」。** 把 L3 原本粗粒度的「修改设计」拆分为 24 类单职责原子修稿 Skill，外部三维与合成引擎统一按 `get_scene_tree`、`capture_viewport`、`apply_patch` 三接口接入 MCP 网关。在 L4 与协同画布侧（画布元素由无锁冲突合并数据结构 CRDT 建模，每个组件拥有全局稳定的 `crdtNodeId`，导出 HTML 动效时与标签上的 `data-om-id` 一一映射），用户的框选与帧点击统一上报 `{ crdtNodeId, timestampMs, boundingBox, userIntent }` 四元组。L4 仅抽取该 `crdtNodeId` 对应的子树代码与点击热区特写图送入模型做局部修补，目标将单次改稿的生成侧 Token 消耗压低 70% 以上。
3. **L5 评估层拆成三级短路漏斗，砍掉低级违规占用的 VLM 裁判账单。** v0.1 架构里每次线上质检与离线采样回放都要调多模态裁判大模型，成本与时延双高。v0.2 在异源 VLM 裁判（选用与 L0 主生成模型不同厂商的多模态模型，防止同源模型对自身生成习惯打分偏高）前面挡了两道零 LLM Token 的确定性机器探针，主干控制流如下：

```text
function evaluate_and_heal(artifact, contract, max_heal = 2):
  for round in 0 .. max_heal:
    s1 = run_static_slop_lint(artifact.ast, contract.tokens)      # 检测 0 token, <50ms
    if not s1.ok:
      if round == max_heal: return { pass: false, stage: "S1_FAIL", detail: s1 }
      artifact = patch_subtree(artifact, s1.target_nodes, s1.fix_hints)
      continue
    if artifact.is_seekable_motion:
      s2 = run_timeline_probe(artifact.url, hz = 10, min_px = 24) # 检测 0 token, <2s
      if not s2.ok:
        if round == max_heal: return { pass: false, stage: "S2_FAIL", detail: s2 }
        artifact = patch_subtree(artifact, s2.bad_spans, s2.fix_hints)
        continue
    # 到这里静态套路、对比度、连续性得分(>=0.60)与透视字高已全部达标
    s3 = call_heterogeneous_vlm_judge(artifact.snapshots, contract.rubric)
    return { pass: s3.score >= contract.pass_bar, stage: "S3", detail: s3 }
```

这段伪代码明确了两条成本与正确性边界：第一，Stage 1 与 Stage 2 探针本身的检测开销为 0 LLM Token（命中违规触发 `patch_subtree` 自愈时才消耗少量生成侧局部补丁 Token，且达到 `max_heal` 上限时第 5 行与第 10 行立即终止判败，不做无效尾轮修补），把原本要全量送进第 14 行异源 VLM 裁判的劣质候选提前拦在门外；第二，离线回放历史会话与基准评测集（`golden set`）时同样先跑前两关过滤，目标削减 60% 以上的评测 VLM Token 支出。

4. **L6 治理层扩展声明式可调白名单，并用风格种子熵值监控防模板坍缩。** 保持 v0.1「只改声明式配置不改业务代码、不扩大权限树可见范围、每周期变更上限 5 项且必带 diff 与预期指标」铁律不变，按 `crdtNodeId` 统计组件级返工热区，并在可调白名单中细化四类受控参数：

| 层 | v0.2 新增或细化的可调参数 | 基准值与单次步长上限 | 关联归因指标与防作弊护栏 |
| --- | --- | --- | --- |
| L1 上下文 | `BrandContract` 与 `FRAME.md` 槽位预算占比 | 基准 12%，单次 ±20%（相对值） | 品牌色与字号阶梯 Stage 1 一次合规率 |
| L2 资产 | 风格种子包类目路由权重与发牌轮换温度 | 基准温度 1.0，单类目 ±20% | 线上近千单风格种子香农熵低于均匀基准 65% 即熔断防坍缩 |
| L3 能力 | 24 类原子修稿算子的激活描述与触发词 | 描述 ≤400 字，单次改 1 条算子 | 原子 Skill 激活率与局部 Patch 一次收敛率 |
| L5 评估 | Stage 1 静态规则与 Stage 2 探针（连续性 `0.60`、`squash 0.60`）阈值 | 单条规则 ±15% | 须与抽样人工评审分一致性校验后人审放行，防调松尺子刷高通过率 |

## 5. 落地排期与故障排查入口

把这套方案从研发本机推进到设计 Agent 生产闭环，按依赖顺序分四步执行：

1. **本机工具链安装与同域审美 Skill 隔离（耗时 15 分钟）。** 执行 `npx impeccable install -y --global --no-hooks` 装入全局 Skill 与本地检测二进制（默认落入 `~/.impeccable/bin/` 与宿主全局 `skills/` 目录），再安装 `HyperFrames` 核心技能集（`npx hyperframes skills update` 或拷贝 `hyperframes`、`hyperframes-cli`、`hyperframes-registry`、`media-use`、`style-sampling`、`reverse-any-video` 六个核心子目录至全局 `skills/`）；若本机装有其他旧版通用前端审美 Skill，同步收窄其 `description` 触发条件，最后跑 `impeccable detect --list-rules` 验证 62 条规则就绪。
2. **六个参考仓库稀疏检出与协议抽取（耗时 30 分钟）。** 建立独立本地参考目录，使用 `git clone --depth 1 --filter=blob:none --no-checkout` 配合 `sparse-checkout` 排除 `.mp4`、`.mov`、`.png` 等大体积演示媒体，仅检出 `hallmark`、`onetake`、`huashu-motion`、`open-design`、`effectcraft`、`mcp-for-blender` 的纯代码与规范文档，按 L1 至 L5 整理出字段与接口索引。
3. **搭建 L5 Stage 1/2 本地质检原型（耗时 2 小时）。** 串联 `impeccable detect --json` 的静态扫描输出与基于 Playwright `window.__seek(t)` 独立编写的 `10Hz` 帧连续性及 `24px` 字高探针脚本，用 5 个历史生成的网页与动效 HTML 样本跑通违规检出与 `patch_subtree` 局部修复提示词拼装。
4. **生产链路 P0 至 P3 分期接入（MVP 耗时 8 周，全量 12 周）。** 前三期构成最小闭环 MVP（共 8 周）：P0（2 周）落齐 trace 埋点与 `{ crdtNodeId, timestampMs, boundingBox, userIntent }` 四元组上报；P1（3 周）上线 L5 三级评测漏斗与静态、动效双基线 `golden set`；P2（3 周）接通 L1 `BrandContract` 固定前缀槽位与 L2 三轴风格发牌器。随后进入 P3（4 周）全量切入 `HyperFrames` 确定性时间轴渲染沙箱，并开启 5% 流量 24 小时周度自动灰度调优。

推进与运行过程中遇到异常时，按下面四类高频故障顺序排查：

| 故障现象 | 根因所在层 | 首查命令、日志字段与修法 |
| --- | --- | --- |
| 生成版式在同一会话里前后风格打架，字体与留白忽大忽小 | L1 上下文层 | 查会话 trace 的 `active_skills` 列表；若单轮同时命中多个审美类 Skill，立即收窄次要 Skill 的 frontmatter `description` 或停用重复插件 |
| 预览台拖动进度条看到的画面，与最终导出的 MP4 某几帧不一致 | L3 渲染沙箱层 | 跑 `npx hyperframes check --json` 查 `history-dependent` 警告；清除代码里的 `Date.now()`、无种子随机数、原生 CSS `transition` 或跨帧累加状态回调 |
| Stage 2 帧探针全部判绿，人工看成片却发现标题被前景装饰层挡住 | L5 评估层 | 几何字高探针默认只算包围盒尺寸与安全区坐标，不算任意图层像素级遮挡；检查前景光晕或暗角层是否未置于底层 DOM，并在关键拍点抽静态帧送 Stage 3 VLM 复核 |
| 自动调优跑过两轮后一次通过率上涨，但线上作品长得越来越像同一套模板 | L2 / L6 治理层 | 查 L6 看板的 `style_seed_entropy`（是否跌破均匀基准的 65%）与最近调优 diff；回滚压低发牌轮换温度的变更单，并在离线 `golden set` 中补入跨类目多样性样本 |
