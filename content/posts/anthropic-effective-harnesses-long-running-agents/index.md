---
title: "长程编码 Agent 的跨窗口接力：拆解 Anthropic 双阶段 Harness 设计"
date: 2026-12-01T13:20:00+08:00
summary: "拆解 Anthropic Engineering《Effective harnesses for long-running agents》与配套开源实现：为什么单靠上下文压缩撑不住数小时以上的全栈开发，以及如何用首轮初始化（Initializer）与逐轮单特性闭环（Coding）两套用户提示词，配合只改布尔值的 JSON 特性账本、开场冒烟守卫与 Puppeteer 实机自检完成跨窗口无损交接。"
description: "解析 Anthropic 在 Claude Agent SDK 与 Opus 4.5 上的长程自主编码实践：上下文压缩的跨轮交接盲区、feature_list.json 四件套脚手架、外层宿主循环与内层开场冒烟守卫、四类高频故障对照。"
tags: ["anthropic-engineering", "harness", "agent", "context-engineering"]
---

跨多个上下文窗口运行数小时至数天的编码 Agent，单靠会话内上下文压缩（Compaction，即窗口快满时自动把历史对话摘要压缩以继续运行）无法交付生产级应用；必须在首个上下文窗口用专用提示词完成环境与验收账本初始化（Initializer Agent），再在后续每个独立新建窗口强制按「开场冒烟自检 → 单特性开发 → 浏览器端到端验证 → 全量暂存提交」增量推进（Coding Agent），靠工作区磁盘上的结构化文件完成跨班次交接。

这篇机制解析面向正在搭建长周期自主编码代理或跨会话任务编排器的工程师，拆解 Anthropic Engineering（作者 Justin Young，2025-11-26）发布的《Effective harnesses for long-running agents》及官方配套仓库 `anthropics/claude-quickstarts` 下的 `autonomous-coding` 源码。读完后，你可以直接复用文中的双阶段提示词契约与工作区四件套改造自家 Harness（包裹在模型推理外围、负责会话生命周期控制与工具调度的宿主层），消除长任务中途烂尾、过早宣布完工、跳过真实交互虚报通过以及每轮重复摸索启动命令四类故障。文中的架构设计、耗时区间与失败模式均取自 Anthropic 官方在 Claude Agent SDK（官方通用 Agent 循环与工具调度开发套件）上驱动 Claude Opus 4.5 构建 `claude.ai` 克隆版的实验记录，本文未重跑该 200 余项特性的全栈克隆实验。

{{< fig "diagrams/01-shift-handoff-architecture.svg" "双阶段接力架构：Initializer 首轮生成磁盘四件套，后续 Coding 会话跨清空边界按单特性读取与回写" >}}

## 一、为什么单靠上下文压缩撑不住长程开发

会话内压缩只能延缓单次窗口溢出，无法在特性写到一半耗尽上下文时把无歧义的现场状态传给下一轮；只给一句高层提示词（如「构建一个 claude.ai 克隆版」）时，即便在支持自动压缩的 Claude Agent SDK 上循环运行前沿模型 Claude Opus 4.5，也会因状态断层而无法产出可用系统。

复杂软件工程的体量远超单个上下文窗口上限，长程 Agent 被迫按离散会话（Discrete Sessions）分段推进；一旦切入新会话窗口，模型对上一窗口的推理过程零记忆，好比轮班开发的工程师每次换班上岗时脑子里完全没有上一班次的记忆。在缺乏外部工程脚手架的默认循环下，Anthropic 总结出四类高频失控模式：

1. **单轮贪多铺开全局，耗尽窗口留下烂摊子。** 模型面对宽泛需求倾向于一次性写完整个应用（One-shotting），常在功能写到一半时耗尽上下文，留下半截未完成且无文档说明的代码。即便开启了自动压缩续跑，压缩摘要也常丢失关键的未竟步骤指令；后续窗口只能靠猜还原现场，把大量时间花在修复基础运行错误上。
2. **后期见到局部进展，误判整个项目已完工。** 当项目推进到中后期、仓库里已有若干成型页面后，新启动的 Agent 实例环顾目录看到已有进展，便在缺乏全局待办对账的情况下直接宣布任务大功告成。
3. **只跑单测或接口请求，跳过真人路径报完工。** 若无显式提示词强制约束，模型改完代码后通常只跑单元测试或用 `curl` 请求本地开发服接口，看到返回值正常就标记特性完成，漏掉了前端渲染错位或端到端交互断裂。
4. **每轮从头试探启动命令，白白消耗上下文。** 新窗口不知道本地服务该怎么拉起、监听哪个端口，每次开工前都要反复读配置试错才能跑起应用。

这四类问题将工程解法指向两个层面：首个窗口必须先把高层需求拆解成不可篡改的全量验收账本与一键启动脚本；后续每个窗口只准做单特性增量推进，且下班前必须把代码库留在可随时合入 `main` 分支的干净状态（`clean state`，即无主流程破坏性缺陷、工作区无未提交脏文件、变更日志与 Git 提交对齐，接手者无需替前人收拾残局即可直接开发新功能）。

## 二、环境脚手架四件套：用结构化文件锁住任务边界

Initializer Agent 在首个上下文窗口（耗时约 10–20 分钟）使用专用初始化提示词，不直接开发完整业务页面，专门在项目目录生成 `feature_list.json`、`claude-progress.txt`、`init.sh` 与初始 Git 提交四样持久化制品，为后续所有编码班次建立唯一状态源。

原文在脚注中点明了一项极易被误解的实现细节：Initializer Agent 与 Coding Agent 共用同一份系统提示词（System Prompt）、同一组工具（受目录边界与命令白名单约束的 Bash、文件读写、浏览器工具）以及同一套底层 Harness，两者唯一的区别是注入首个窗口（`initializer_prompt.md`）与后续窗口（`coding_prompt.md`）的用户提示词不同。首轮落盘的四件套各司其职：

1. **用 JSON 存全量特性，严禁删改验收项。** 首轮提示词要求模型根据应用规格书扩写出完整的端到端功能列表（在 `claude.ai` 克隆实验中生成了超 200 条特性），初始全部将 `passes` 标为 `false`。团队对比实验后弃用 Markdown 改选 JSON，原因是模型在后续多轮编辑中擅自改写或覆盖 JSON 结构的概率明显低于 Markdown；提示词同时写入强硬禁令：「严禁删除或修改测试项，否则会导致功能缺失或引入缺陷」，后续窗口只准翻转 `passes` 布尔值。
2. **限制单特性增量修改，靠提交与日志锁回退点。** 后续每个 Coding 会话（单轮耗时约 5–15 分钟）被严格限定一次只处理一条特性。每轮收尾前必须更新 `claude-progress.txt` 工作摘要并写入带明确说明的 Git commit；一旦某轮改坏存量逻辑，后续会话可直接利用 Git 历史比对或回退到上一个健康版本。
3. **强制调用浏览器自动化，按真人视角实机点按。** 为堵住只测 `curl` 的假阳性，提示词强制要求模型通过 MCP（Model Context Protocol，模型连接外部工具的标准协议）调用 Puppeteer（驱动本地或无头浏览器的自动化库），像真实人类用户一样打开页面点击、输入并截图核验，把静态代码审查看不见的 UI 与状态联动缺陷暴露出来。
4. **预置标准启动脚本，免去每轮重复摸索环境。** 首轮同步生成一键启动本地开发服务器的 `init.sh`，后续数十个窗口开场直接调用，省去每轮试探构建与运行命令的 token 开销。

在 `claude.ai` 克隆案例中，`feature_list.json` 单条记录格式如下：

```json
{
  "category": "functional",
  "description": "New chat button creates a fresh conversation",
  "steps": [
    "Navigate to main interface",
    "Click the 'New Chat' button",
    "Verify a new conversation is created",
    "Check that chat area shows welcome state",
    "Verify conversation appears in sidebar"
  ],
  "passes": false
}
```

每条记录把宽泛的功能名称拆成了可逐条勾选的浏览器操作步骤（`steps`），模型不需要设置额外数字优先级字段，每次按工程依赖顺序从排在前面的基础 `passes: false` 条目开始认领即可。

## 三、外层宿主调度与单次会话标准循环：先验旧账，再领新活

外层宿主脚本每次迭代都销毁旧客户端并新建空白上下文窗口，而内层每个 Coding Agent 会话启动后必须先读档定向并用 `init.sh` 跑通核心冒烟测试，确认存量基线完好后才允许认领单条未通特性。

配套开源实现 `autonomous-coding/agent.py` 展示了极简的外层循环逻辑：宿主启动时检查项目目录下是否存在 `feature_list.json`；若不存在则判定为首轮，拉起全新 `ClaudeSDKClient` 会话注入初始化提示词；首轮结束后间隔 3 秒自动进入下一轮，每次都重新实例化空白上下文的 `ClaudeSDKClient` 并注入增量编码提示词，支持随时按 `Ctrl+C` 中断并在日后用同一命令基于磁盘状态原地续跑（也可通过 `--max-iterations` 限制最大轮数），同时通过安全钩子把文件读写锁死在项目目录内、把 Bash 限制在 `git`、`npm`、`node`、`lsof` 等白名单命令集。

进入单次 Coding 会话后，如果上一班留下了未察觉的隐患，直接往上叠新代码只会让故障失控。为此，每个新窗口开场都严格执行同一套定向与守卫流程：先跑 `pwd` 确认工作目录，再读 `claude-progress.txt`、`feature_list.json` 与最近 20 条提交日志（`git log --oneline -20`）；接着执行 `init.sh` 拉起开发服务器，在动任何新功能代码前，先用 Puppeteer 跑一遍基础端到端冒烟验证（例如在 `claude.ai` 克隆版中先验证新建对话、收发消息，并同步核验会话加载与主题切换正常）。

{{< fig "diagrams/02-coding-session-loop.svg" "单轮 Coding Agent 状态机：开场基线冒烟与收尾实机测试两道守卫回路拦截带病推进" >}}

```text
# 外层每轮新建空白 ClaudeSDKClient 窗口后，单次 Coding 会话的执行主干
function run_coding_session():
    workdir = bash("pwd")
    progress = read("claude-progress.txt")
    git_recent = bash("git log --oneline -20")
    feature_list = read_json("feature_list.json")

    bash("./init.sh")  # 拉起本地开发服务器
    if not puppeteer_smoke_test_core_flow():
        fix_bugs_or_restore_git_baseline()  # 守卫 1：基线破损时先修旧账，严禁领新活

    target = pick_highest_priority_failing(feature_list)  # 按依赖顺序仅取 1 条未通项
    implement_single_feature(target)
    while not puppeteer_verify_steps(target.steps):
        fix_feature_implementation(target)  # 守卫 2：实机步骤全通前保持 passes == false

    mark_passes_true("feature_list.json", target)  # 只准翻转布尔值
    append("claude-progress.txt", summarize_session(target))
    bash("git add -A && git commit -m 'descriptive feature & progress update'")
```

上面这段执行主干有两处不能颠倒的时序边界：第一，`puppeteer_smoke_test_core_flow()` 挡在认领新特性之前，一旦发现前序遗留破损，当前窗口立即转为清理未提交脏改动（`git checkout` / `git clean`）或回退错误提交（`git revert`）并修复主干；第二，`feature_list.json` 状态翻转与 `claude-progress.txt` 进度追加必须在 `git add -A && git commit` 之前完成，保证会话退出瞬间工作区零未提交修改。

## 四、四类故障对照、已知局限与演进边界

这套双提示词脚手架在不改动底层模型与工具链的前提下封堵了四类长程编码失控现象，但在浏览器宿主级原生弹窗视野与多角色拆解收益上仍留有明确边界。

下表汇总了官方实验中四类高频故障与双阶段动作的完整映射：

| 常见长程故障现象 | Initializer Agent 首轮动作 | Coding Agent 每轮动作 |
|---|---|---|
| 整个项目过早宣布大功告成 | 按输入规格书生成含 200+ 条端到端步骤的 `feature_list.json`（初始全标未通过） | 开场读取 `feature_list.json`，每次只挑单条 `passes: false` 特性实现 |
| 会话结束留下半截 Bug 或无文档改动 | 初始化 Git 仓库并写入首份 `claude-progress.txt` 日志 | 开场读进度日志与 `git log` 并跑开发服冒烟测试抓漏；收尾把进度与代码一并提交 Git |
| 未经充分验证提前把单个特性标为完成 | 建立带分步浏览器核验指令的 `feature_list.json` | 用 Puppeteer 逐项跑通真人交互步骤，实测全过才将 `passes` 改为 `true` |
| 每轮浪费时间摸索怎么把应用跑起来 | 编写一键拉起本地开发服务器的 `init.sh` 脚本 | 开场直接读取并执行 `init.sh` 启动服务 |

在把这套模式搬进生产系统前，还需注意作者在文末明确指出的两项局限与开放问题：

1. **原生阻塞弹窗存在视觉盲区，相关特性缺陷偏多。** 浏览器原生的 `alert` 模态框属于浏览器宿主级弹窗，不在普通网页 DOM 截图与 Puppeteer MCP 常规视觉捕获范围内；实验中凡是依赖原生 `alert` 弹窗的功能，遗留缺陷率明显高于常规 DOM 组件。
2. **单通用代理与多专职角色代理的取舍尚待验证。** 本方案全程由单一通用 Coding Agent 兼顾写代码、跑测试与整理提交；拆出独立的测试代理（Testing Agent）、质量保障代理（QA Agent）或代码清理代理（Code Cleanup Agent）能否在研发周期各环节取得更高上限，以及这套全栈 Web 经验如何推广到科学研究与金融建模等长周期任务，在 2025 年 11 月发布时仍是待解课题（四个月后 Anthropic 在续作《Harness design for long-running application development》中引入独立 Evaluator 角色继续推进了这一方向，可参看站内《[Anthropic Engineering 热门文章全景](/posts/anthropic-engineering-principles.html)》第 2 节）。

当你手头的长程编码或自动化 Agent 出现跨窗口跑偏、半途烂尾或虚报完工时，可直接按这四步逐项排查：先检查首轮窗口是否生成了只准改布尔值、禁止删改条目的 JSON 验收账本（第 2 节第 1 条）；再检查每个续跑窗口写新代码前，是否先用 `init.sh` 拉起服务跑通了核心端到端冒烟测试（第 3 节）；接着检查自测工具是否走通真实页面交互，并把业务提示从浏览器原生 `alert` 改为页面内 DOM 组件以避开视觉盲区（第 4 节第 1 条）；最后检查每轮退出前是否把状态文件与代码一并纳入 `git commit`，确保任意一班跑偏都能在 1 分钟内通过 `git checkout`（清理未提交残局）或 `git revert`（回滚错误提交）退回干净主干（第 3 节）。

## 参考来源

1. Justin Young (Anthropic Engineering), [Effective harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)（2025-11-26）。
2. Anthropic, [Autonomous Coding Quickstart (`claude-quickstarts/autonomous-coding`)](https://github.com/anthropics/claude-quickstarts/tree/main/autonomous-coding)。
3. Anthropic Documentation, [Claude 4 prompt engineering best practices: Multi-context-window workflows](https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/claude-4-best-practices#multi-context-window-workflows)。
