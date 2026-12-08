---
title: "CLI-Anything 拆解：把 GUI 软件改造成 Agent 原生 CLI 的七阶段流水线"
date: 2026-12-08T13:52:00+08:00
summary: "HKUDS 的 CLI-Anything 用 747 行生成规范把有源码的 GUI 软件转成带状态、带 --json、带真文件测试的 CLI harness，再靠 CLI-Hub 分发。拆开看它的三份交付物、真后端与中间格式的桥接方式、会话撤销与产物校验，以及 69 个成品的质量信号。最后按我的使用场景给出不装全局环境的理由和一条可逆的试用手径。"
tags:
  - agent
  - harness
  - architecture
  - codegen
---

[`CLI-Anything`](https://github.com/HKUDS/CLI-Anything) 干的事一句话说得清：给一个**有源码**的 GUI 软件，生成一层带状态、带 `--json`、带真文件测试的命令行外壳，让 agent 用命令而不是鼠标坐标去操作它。样例包括 `cli-anything-blender`、`cli-anything-kdenlive`、`cli-anything-libreoffice`、`cli-anything-qgis` 这类重型桌面软件。

仓库 `HKUDS/CLI-Anything` 的交付物分三份，价值分配很不均匀：

1. **生成规范**：747 行 `cli-anything-plugin/HARNESS.md`，外加 `/cli-anything`、`:refine`、`:test`、`:validate` 四条命令和 8 篇 guides。这是方法论本体。
2. **69 个现成 harness**：每个都是独立可 `pip install -e .` 的包，装完得到 `cli-anything-<软件名>` 可执行文件。
3. **CLI-Hub 包管理器**：`pip install cli-anything-hub` 得到 `cli-hub`，实测列出 103 条条目（79 个 harness、24 个 public），本机按需装。

下面所有路径、常量、命令输出来自 2026-12-08 对主干 `34f51953` 的浅克隆，以及 `cli-hub 0.4.1` 在隔离 venv 里的实测。仓库 Apache-2.0 许可，71,815 stars、408 个 open issues、最新 release `v0.4.0`（2026-06-25），主干最后一个提交停在 2026-09-22，这几个数字后面对结论有用。

## 一、三份交付物的关系

{{< fig "diagrams/01-deliverables.svg" "生成期由 SOP 把源码改写成 CLI 包，运行期每条命令都回到真软件渲染并回读产物做校验" >}}

图里分了上下两条带。上带是**生成期**，一次性发生：`/cli-anything <源码路径或仓库 URL>` 触发 Claude Code / Codex / Cursor 里的 SOP，产出一个 `agent-harness/` 目录；打包后进入 `cli-hub` 的 registry。下带是**运行期**，每次调用发生：agent 发命令，CLI 写中间格式，真软件渲染，产物回读校验。

两条带之间只有一个接口：装好的可执行文件。生成器本身不进运行期，agent 也不需要知道 HARNESS.md 存在。这个切分让 69 个 harness 可以各自独立维护、独立发布，代价是生成质量无法统一。

`agent-harness` 的目录结构被规范钉死了，每个软件都一样：

```
<software>/agent-harness/
├── <SOFTWARE>.md              # 该软件的后端分析文档
├── setup.py
└── cli_anything/<software>/   # PEP 420 命名空间包
    ├── <software>_cli.py      # Click 命令树 + REPL 入口
    ├── core/                  # project / export / session 等领域模块
    ├── utils/<software>_backend.py   # 唯一调用真软件的地方
    └── tests/                 # test_core.py + test_full_e2e.py + TEST.md
```

`cli_anything/` 这一层**故意不放 `__init__.py`**，靠 PEP 420 隐式命名空间让 `cli-anything-gimp` 和 `cli-anything-blender` 装进同一个 Python 环境而不冲突。这是整套分发能成立的前提，也是 Phase 7 唯一的硬性约束。

## 二、为什么把 GUI 换成 CLI

论文《CLI-Anything: Towards Agent-Native Computer Use》（arXiv 2606.03854）里的论点是：GUI agent 在做有损的视觉到计算翻译。截图里读不出精确数值，坐标点击随界面改动失效，动画时序让"点完等一会儿"变成赌博。

换成 CLI 后，agent 拿到的是四样东西：

- **显式状态**：工程存成 JSON，字段名就是语义，`project info --json` 直接读出 `{project_path, line_count, theme_json, modified}`。
- **确定性反馈**：退出码加结构化输出，不需要从像素里猜成功与否。
- **便宜**：量级上一屏截图加坐标推理的 token 开销远高于一条命令。
- **可组合**：能进 shell 管道、能被脚本批量跑、能并行。

先说清代价，否则容易把 CLI 当银弹。命令行本身不保证 agent 友好：Linux 上一半的 CLI 输出是给人看的表格，失败时只打印一行 `Error`，状态藏在 dotfile 里。CLI-Anything 用五条硬规则堵这些洞：真软件是硬依赖、REPL 与子命令双模、统一 REPL 皮肤、每条命令必须支持 `--json`、后端缺失时测试失败而不是跳过。五条里 agent 真正依赖的是 `--json` 和 fail 不 skip；双模入口与统一皮肤主要为人服务；真后端是整套设计的地基。

## 三、七阶段流水线

{{< fig "diagrams/02-pipeline.svg" "九道工序把软件源码变成可发布的 harness，每道工序有明确的产物文件和验收门禁" >}}

官方编号是 Phase 0 到 7，另有一个 6.5，共九道工序：

| 阶段 | 干什么 | 产物 | 门禁 |
| --- | --- | --- | --- |
| 0 | 克隆或定位源码 | 本地路径 | 路径真实存在 |
| 1 | 读源码，找后端引擎、把 GUI 动作映射到 API | `<SOFTWARE>.md` | 能说清哪个函数是渲染入口 |
| 2 | 设计命令组与状态模型 | 命令清单 | 覆盖增删改查与导出 |
| 3 | 按固定顺序实现 | CLI + backend 适配器 | 真后端能被调起来 |
| 4 | 先写测试计划 | `TEST.md` 上半 | 计划里有真实工作流 |
| 5 | 写测试 | `test_core.py`、`test_full_e2e.py` | 后端缺失时 fail 不 skip |
| 6 | 跑测试，回填结果 | `TEST.md` 下半 | 产物格式校验通过 |
| 6.5 | 从 Click 命令树反推 skill | `SKILL.md` | 命令与文档一致 |
| 7 | 打包发布 | `setup.py` | 命名空间不冲突 |

两个细节值得单独说。

**Phase 3 的实现顺序是强制的**：数据层（project）→ 只读探针（probe/info）→ 变更命令（mutation）→ `utils/<software>_backend.py` 桥接 → export → session/undo → REPL 皮肤。顺序是规范硬性要求的，这么排的理由是我从实现反推的：agent 的工作循环里读取次数远多于写入，探针做便宜了整个循环才便宜；数据层必须先于变更，因为 undo 和 export 都要读同一份状态。

**Phase 4 到 6 把测试计划当成交付物**。先写 `TEST.md` 说明打算测什么真实工作流，再写代码，跑完把 `pytest -v` 的完整输出追加回同一个文件。这一手比"测试覆盖率 80%"有用：读 `TEST.md` 能知道这个 harness 到底被真人跑通过哪些流程，哪些是纯单元测试糊出来的。

## 四、机制一：真后端与渲染缺口

{{< fig "diagrams/03-render-gap.svg" "同一条时间线走三条导出路径，只有前两条会应用渲染期效果，第三条会静默产出无效果的视频" >}}

HARNESS.md 里最重要的一段在讲"渲染缺口"。视频剪辑软件的特效、转场、调色往往**不在工程文件里存结果**，只在渲染时由引擎应用。一个只读工程文件、然后用 ffmpeg 简单拼流的实现会成功退出、产出能播的视频、丢掉全部特效。这种失败没有任何报错。

规范给了三级优先策略：

1. **原生引擎**：`melt project.mlt -consumer avformat:out.mp4`，Kdenlive 和 Shotcut 都走这条路。
2. **滤镜翻译**：把 MLT 的滤镜链翻译成 ffmpeg `-filter_complex`。译文要处理重复滤镜合并、交织流顺序、参数空间差异，映射不了的效果必须显式报错。
3. **生成渲染脚本**：让目标软件自己的脚本接口跑一遍。

同样的思路套到别的软件上：LibreOffice 用 `--headless --convert-to`，Blender 用 `--background --python` 加生成的 bpy 脚本，GIMP 用 `-i -b '(script-fu-console-eval ...)'`，Inkscape 用 `--actions=...`。CLI 从来不自己画图、自己排版、自己编码视频，它只生成合法的中间格式再交给真软件。

配套的时间码细则写得比多数视频工具认真：29.97 fps 的非整数帧率换算必须用 `round()` 而不是 `int()`，帧级断言留 ±1 帧容差。29.97 fps 下按整数截断的误差会随帧数累积，最后表现成音画不同步。

## 五、机制二：会话、撤销与文件锁

`core/session.py` 的 `Session` 维护工程状态和撤销栈，`MAX_UNDO = 50`。写盘走 `_locked_save_json()`：先 `open(path, "r+")`，再 `fcntl.flock(f.fileno(), fcntl.LOCK_EX)`，锁内 `seek(0)` 加 `truncate()` 后写入。

这两处设计都指向同一个使用场景：**多个 agent 会话同时操作同一个工程**。撤销栈是给 agent 试错用的，改错了回退比重跑一遍便宜；文件锁是给并发用的，两个会话各自读改写 JSON 会丢更新。

## 六、机制三：可验证性

"跑完没报错"在生成式工程里是最危险的信号。规范要求四次验证：

- **单元测试**：合成数据，不依赖外部软件。
- **端到端测试**：真实文件走完整管线，产出真实 PDF / PNG / MP4。
- **子进程测试**：`_resolve_cli("cli-anything-<software>")` 调装好的可执行文件，不靠 `sys.path` 蒙混。
- **产物分析**：查 magic bytes（PDF 要 `%PDF-`）、查 ZIP/OOXML 内部结构、视频抽帧比对像素、音频算 RMS、核对时长。

最后一条是分水岭。文件存在、大小不为零、ffprobe 能读，这三件事同时成立时视频仍可能是一帧黑屏。只有抽帧算像素差才能抓到。

## 七、机制四：预览与轨迹

2026 年的版本加了一套预览协议 `preview-bundle/v1`，把预览状态拆成三个对象：

- `bundle_dir`：不可变快照，一次渲染一个目录。
- `session.json`：实时预览的可变头指针。
- `trajectory.json`：只追加的命令到预览映射历史。

生产者和消费者分工明确：`cli-anything-<sw> preview capture` 负责渲染并发布，`cli-hub previews inspect|html|watch|open` 只读已有产物，**永不渲染**。规范还禁止截屏 GUI 窗口充当预览，理由是截图会把界面状态和工程状态混为一谈，agent 拿到后无法判断哪部分是真实数据。

配套的 `preview live status --json` 要求带一份紧凑的 `trajectory_summary`，让 agent 不必读完整条轨迹就能知道"上一条命令产出了哪个 bundle"。这是把 agent 的 token 预算当设计约束的例子，比单纯加功能更说明作者真在跑 agent。

## 八、规模、质量与维护状态

仓库里 69 个 `agent-harness` 目录、1,267 个 Python 文件、310,796 行代码，`def test_` 出现 5,161 次。覆盖的软件跨度很大：Blender、GIMP、Krita、Inkscape、LibreOffice、FreeCAD、QGIS、Kdenlive、Shotcut、Audacity、OBS、Godot、Zotero、Calibre、Obsidian、draw.io、Mermaid 都在列。

自报数字有对不上的地方。README 的测试结果表有 30 行，逐行相加是 2,622，表尾写的 TOTAL 是 2,464，徽章上又是 2,461。三个数字互相矛盾，量级没错，但精确到个位的自报统计不该这样。

维护状态也要看清：408 个 open issues，主干最后提交 2026-09-22，最新 release 是 2026-06-25 的 `v0.4.0`。这更像论文配套仓库的节奏：论文发布前后密集提交，之后转入低速维护。把它当**方法论仓库加现成 CLI 集合**是合适的，当**持续演进的框架**会失望。

## 九、边界

- **必须有源码**。只有二进制、需要反编译时，生成质量按 README 自述会大幅下降。
- **吃前沿模型**。README 明说需要 Claude Opus 4.6 / Sonnet 4.6 / GPT-5.4 这类模型，弱模型跑不完七阶段。
- **一次生成不全**。官方建议用 `/cli-anything:refine` 多轮补齐，单轮产物通常只覆盖主干命令。
- **真后端是硬依赖**。装 `cli-anything-blender` 之前得先有 Blender，几个 GB 起步；`find_blender()` 找不到就直接抛 `RuntimeError` 并附 apt/brew 安装提示。
- **命令面不可猜**。实测 `cli-anything-mermaid` 有 `diagram/export/project/repl/session` 五组命令，但 `diagram set --source` 不存在，报 `Error: No such option '--source'`。用之前先 `--help` 或读 `SKILL.md`。
- **没有 DeepSeek Harness 插件**。支持列表里是 Claude Code、Cursor、Codex、Pi、OpenClaw、OpenCode、Hermes、Reasonix、Qodercli、GitHub Copilot CLI。要在 DSH 里用，得手工把 `HARNESS.md` 和命令说明搬成 skill。

## 十、对我的价值

{{< fig "diagrams/04-fit.svg" "按调用频率和可脚本化程度划分四类软件，只有高频且后端可编程的那一类值得为它生成 harness" >}}

把候选软件按"我多久用一次"和"它有没有可编程后端"放到两个轴上，结论很清楚：

| 场景 | 频率 | 判断 |
| --- | --- | --- |
| 博客配图（手写 SVG，有 id 前缀与版式规范） | 每周 | 不值。draw.io / Mermaid 生成的是模板化图形，风格与站点现有 SVG 冲突，改回手写更费时 |
| 视频剪辑、3D、GIS 重活 | 每月以下 | 不值。装几 GB 后端只为跑几次命令，收益不抵 |
| 抄接口契约：`--json`、双模入口、fail 不 skip、产物校验 | 长期 | 最值。这套规范能直接用在自家脚本上 |
| 自家服务（博客发布、批注 API）CLI 化 | 每周 | 中等。模式适用，但已有脚本，收益在结构化输出和自描述，不在"从零生成" |

**结论：不装全局 `cli-hub`，不跑生成器。**

三条理由：

1. 我没有"每周调用十次以上、有源码、后端可脚本化"的软件。缺这个前提，生成的 harness 只会变成需要维护的死代码。
2. 生成器要求前沿模型加多轮 refine，成本落在 token 和人工复核上；一次成功的产物还要长期跟上游界面改动同步。
3. 仓库主干已经两个半月没有提交，现在把工作流押上去，等于赌它继续维护。

真正值钱的是那份 747 行的规范。它把"给 agent 设计命令行"这件事拆成了可检查的条目，我按它改自家脚本比装它更划算。

### 如果要试，最小路径

1. **10 分钟**：`python3 -m venv /tmp/cavenv && /tmp/cavenv/bin/pip install cli-anything-hub`，跑 `cli-hub list` 看 registry。
2. **10 分钟**：`cli-hub install mermaid`，用 `cli-anything-mermaid --json project info` 确认 JSON 通路。
3. **半天**：挑一个你每周真在用、且有源码的软件，在 Claude Code 或 Codex 里跑 `/cli-anything <路径>`。
4. **1 到 2 天**：`/cli-anything:test` 加 `/cli-anything:refine` 补命令面，把 `TEST.md` 里的真实工作流跑通。
5. **此后每周**：上游改接口就跟着改 `utils/<software>_backend.py`，这部分没有自动化。

隔离 venv 是我实际用过的路径，装完不污染主环境，不满意 `rm -rf` 即可。

## 结论

这个仓库把"给软件做 agent 接口"从手工活变成了有九道工序、五条硬规则的流水线，规范本身可复用；69 个成品里能直接用的取决于你有没有那个真后端，而它当前处于论文发布后的低速维护期。
