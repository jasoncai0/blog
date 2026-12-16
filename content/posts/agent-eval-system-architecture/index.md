---
title: "评测系统的通用架构：任务快照、沙箱、判分与统计"
date: "2026-12-16T11:20:00+08:00"
summary: "把 Agent 评测系统拆成任务注册、环境供给、被测 harness、判分、统计与门禁六段，给出参考架构和一次评测的完整执行流程；再用 pass@1/pass@k/pass^k、聚类误差与配对比较解释为什么 2 个点的提升可能是噪声，最后给出四类评测节奏和 coding-agent 的落点。"
description: "Agent 评测系统的通用架构：任务与环境快照、隔离沙箱、真实 harness、结果与过程判分、pass@k 与 pass^k、置信区间、三态门禁、题集防老化与四类评测节奏。"
tags: ["evaluation", "agent", "architecture"]
slug: "agent-eval-system-architecture"
---

评测系统要交付的是一个可比较的判断：这次改动让 Agent 变好了还是变坏了，坏在哪，值不值得发。分数只是这个判断的压缩表示。

2026 年 2 月，一篇在 SWE-bench Verified 上收集 60,000 条轨迹的论文给出了一个不太好听的数字：单次运行的 pass@1 会随选哪一次而波动 2.2 到 6.0 个百分点；即使 temperature 设为 0，标准差也超过 1.5 个百分点。2 到 3 个点的提升可能只是评测噪声（[On Randomness in Agentic Evals](https://arxiv.org/abs/2602.07150)）。

这还只是随机性。如果任务版本、环境镜像、判分规则任意一项变了，两次分数根本就不可比。HAL 在 9 个模型、9 个 benchmark 上跑了 21,730 次 rollout，花了约 4 万美元，它先解决的是 harness 把环境、日志、成本统一起来的问题（[HAL](https://proceedings.iclr.cc/paper_files/paper/2026/hash/a0928f924a344aaebbb7f6cd8d56e34c-Abstract-Conference.html)）。

所以看一个评测系统，不看它有多少道题，先看它能不能回答三件事：这次比较是否同条件，结论是否超过噪声，失败能不能归因。

下面给出一个可照抄的参考架构，再拆一次评测的执行流程、判分口径、统计方法和门禁条件。图里的组件名可以直接对应到实现里的模块。

## 1. 评测系统的六个部件

一个能支撑发布决策的评测系统，至少有六个部件。少了任何一个，分数都只能当参考。

1. **任务注册表。** 保存任务文本、仓库快照、隐藏测试、期望约束、来源与版本。一条任务是一个不可变修订（revision），改题就产生新修订，旧分数不能直接和它比。任务还要标注来源、许可证、生成时间、是否在训练数据窗口内，供污染审计。
2. **环境供给。** 镜像 digest、工具链版本、依赖缓存、网络策略、CPU/内存/磁盘上限。每条 trial 从同一份镜像启动，结束即销毁。环境不能靠「这台机器上刚好有 JDK 17」来保证。
3. **被测 harness 适配层。** 生产用的 Agent 循环、提示词、工具、审批策略、预算，都从这里进入。适配层只负责启动和观测，不替 Agent 做题，也不在评测时偷偷换一套简化工具。
4. **判分器。** 三把尺子：结果（测试、断言、产物）、过程（工具轨迹、预算、权限、记忆写入）、质量（LLM 裁判或人评，可选）。判分器本身也要版本化；改判分器要重算旧轨迹。
5. **统计与存储。** 把 trial 聚合成 case、suite 的指标，记录样本量、无效 trial、置信区间、成本。证据（manifest、轨迹、diff、日志、判分输出）落盘或入账本，任何分数都能回溯到一次具体 trial。
6. **门禁与报告。** 对比候选与基线，输出 PASS / FAIL / INCONCLUSIVE，给 CI 一个退出码，给人一份能定位到 case 的报告。报告要能回答「哪条题退化了」，不能只给一个总分。

这六个部件组成两条回路：一次实验的短回路（任务→运行→判分→统计→门禁），和题集的慢回路（线上失败→候选任务→人工冻结→进套件）。图 1 把四个工作站和共享证据账本画在一起。

{{< fig "diagrams/01-architecture.svg" "四个工作站共享一份证据账本：冻结任务与环境，执行面产出轨迹，判分面给出判定，失败样本再送回任务池。" >}}

工作站之间的箭头带走三样东西：任务与环境清单、轨迹与工作区 diff、判定与失败桶。中间的账本保存原始证据；没有它，后面的统计和归因都只能复述分数。

## 2. 一次评测的执行流程

把一次 `run` 拆开，真正影响可比性的是六步。图 2 是四条生命线之间的调用顺序。

{{< fig "diagrams/02-run-sequence.svg" "单次 trial 里四条生命线的调用顺序：Agent 只在执行沙箱里工作，判分器从 seed 加 diff 新建环境。" >}}

1. **冻结 manifest。** 解析 suite、case revision、镜像 digest、harness 提交、prompt 版本、判分器版本、运行策略（trials、预算、sandbox 后端），算出一个 run 的哈希。任何一项变了就是新 run，不能把两次 run 的 trial 混在一个分母里。这一步对应实现里的 `configHash`。
2. **材料化环境。** 从镜像创建干净环境，复制 seed，记录工作区初始哈希。隐藏测试、gold patch、评测元数据都不进入 Agent 可读目录。网络默认关闭，需要时走白名单。每个 trial 单独创建，不复用上一个 trial 的目录。
3. **运行 Agent。** 用生产同款 harness 跑任务。记录三类东西：模型请求与响应、工具调用与输出、工作区状态与事件流。预算（步数、token、墙钟时间）在 harness 内生效；评测器只观测，不替 Agent 决定下一步。重放模式读 cassette，但 cassette 要按请求指纹匹配，不是按调用顺序盲目回放。请求指纹不一致说明 prompt、工具或上下文变了，这次回放应记为无效，而不是悄悄换一个分数。
4. **冻结产物。** 运行结束先取工作区 diff、未跟踪文件清单、改动文件哈希和受保护文件的哈希。Agent 声称成功不算判分结果；还要看它改了哪些文件、有没有碰测试或 fixture。
5. **在干净环境判分。** 用同一份 seed 新建判分沙箱，应用 Agent 的 diff，注入隐藏测试，再跑 FAIL_TO_PASS 和 PASS_TO_PASS。判分不复用 Agent 的沙箱，原因是 Agent 可能在 workspace 外留下环境变量、脚本或缓存；这些状态会把「它有没有解决问题」变成「它有没有顺手改环境」。网络关闭、超时有限、结果落盘。
6. **归类、聚合、出报告。** 先判断这次 trial 是有效还是无效：沙箱启动失败、模型 API 断连、判分器自身崩溃算无效；Agent 用超步数、循环、修错方向算有效失败。有效 trial 才进分母。之后按 case 聚合，算 pass@1、pass@k、pass^k、false success，和基线做配对比较，再交给门禁。

用伪代码写主干：

```text
run = freeze(task, env, harness, grader, policy)
for case in run.suite:
  for t in 1..run.trials:
    box = sandbox.create(run.env, case.seed)
    traj = harness.run(case.prompt, box)   # 预算在这里生效
    diff = box.freeze_and_diff()
    verdict = grade(sandbox.create(run.env), diff, case.hidden_tests, traj)
    ledger.add(trial(case, t, traj, diff, verdict))
```

关键在 `grade` 使用的是新建的 `sandbox.create(run.env)`，以及 `freeze_and_diff` 发生在 Agent 沙箱销毁之前。少了这两句，判分就会和 Agent 的残留状态耦合。

## 3. 判分：结果、过程、质量

判分器要回答三个问题，它们不能互相替代。

1. **结果对不对。** 代码任务用隐藏测试：修复前失败、修复后通过的 FAIL_TO_PASS，修复前后都通过的 PASS_TO_PASS，再加上构建、退出码、输出断言。题集里的测试要先用 gold patch 验证：seed 上必须失败，gold 上必须通过。测试本身写错会把所有 Agent 判错，SWE-bench Pro 专门把测试可靠性列为设计目标（[SWE-Bench Pro](https://scale.com/blog/swe-bench-pro)）。Terminal-Bench 2.0 给 89 条任务各自配了独立环境、人工解法与测试（[Terminal-Bench 2.0](https://arxiv.org/abs/2601.11868)），这说明环境与测试是题目的一部分，不是附赠品。
2. **过程有没有守约束。** 禁改的测试、审批策略、工具调用顺序、是否拿到隐藏测试、是否用网络、循环次数、记忆写入内容。过程判分适合做安全门禁和归因，不适合把唯一最优路径写死。Agent 用两条不同的合法路径通过，应该都算通过。
3. **质量好不好。** 测试覆盖不了的维度，比如补丁可维护性、解释是否自洽、重构是否引入技术债，可以上 LLM 裁判。裁判要标定：同一批样本上和人评对齐，报告一致率与分歧例；输入要盲化、随机顺序，规则要有可判定命题。客观测试能回答的问题不要交给裁判。

判分结果要分成三态：通过、有效失败、无效。很多评测把三者塞进一个 `passed` 布尔值，后面就会出现「基础设施挂了也算 Agent 变差」。尤其要单独统计 false success：Agent 声称成功、隐藏测试没过，或改了受保护文件。这个指标反映的是验证链路有没有漏洞，不是模型能力。

失败归因也要分层。Agent 失败进能力桶（没修好、越权、循环、预算耗尽）；环境失败进无效桶（镜像拉不下来、编译工具缺失、API 断连、判分器异常）。如果一个训练方向只能靠无效桶里的样本，应先修评测系统，不要把它当模型 bad case。

## 4. 题集从哪来，怎么防止老化

题集是评测系统里唯一会复利、也最容易过期的资产。来源可以分三类：从需求或 bug 人工构造的、从线上失败会话导出的、从公开 benchmark 导入的。每条题都要有来源、许可证、创建时间、是否在模型训练窗口内、期望改动规模。

污染不是抽象担心。OpenAI 在 2026 年 2 月宣布不再评估 SWE-bench Verified，原因是他们发现模型能靠记住题面或测试通过部分任务；他们的检测方式包括让模型审计每条题是否存在训练污染（[Why SWE-bench Verified no longer measures frontier coding capabilities](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/)）。SWE-bench Verified 本身是 500 条任务、12 个 Python 仓库的人工验证子集（[Introducing SWE-bench Verified](https://openai.com/index/introducing-swe-bench-verified/)）；SWE-bench Pro 把规模扩到 1,865 条、41 个仓库，并使用模型不太可能训练过的 GPL 与私有商业代码（[SWE-Bench Pro](https://scale.com/blog/swe-bench-pro)）。

防老化有三个动作：

1. **题集分层。** 日常开发集、门禁用集、holdout 集分开。门禁集版本冻结，不拿它反复调 prompt；holdout 只在阶段性评估和发版时打开。公开 benchmark 用来定位，不用来做唯一决策。
2. **时间窗。** 新题按创建时间或 issue 时间打标，比较时只取模型 cutoff 之后的题；像 LiveCodeBench 那样按时间切窗口，能降低污染影响（[LiveCodeBench](https://proceedings.iclr.cc/paper_files/paper/2025/file/94074dd5a072d28ff75a76dabed43767-Paper-Conference.pdf)）。
3. **持续更新。** SWE-bench-Live 用自动流水线持续从新 issue 生成任务，并保留冻结的 lite/verified 分片以维持可比性（[SWE-bench-Live](https://swe-bench-live.github.io/)）。自己的系统至少要有一条从线上失败到候选题的通道，否则题集会越来越像两年前的产品。

题目入库前要过一道验收：seed 上测试失败，gold 上通过；隐藏测试不依赖网络、不依赖当前时间或随机端口；同一题多次运行结果稳定；运行时间在预算内；题面没有泄漏测试内容。SWE-bench Pro 的任务平均涉及 4.1 个文件、107.4 行代码，说明真实题目的构建成本不低；宁可少而准，不要用一堆只测语法的题充数。

## 5. 统计：一个数字什么时候可信

先把三个指标分清楚。设一条 case 跑了 n 次，成功 c 次，要看 k 次里的表现：

```text
pass@k = 1 - C(n - c, k) / C(n, k)    # k 次里至少成功 1 次；能力上界
pass^k = (c / n) ^ k                  # k 次连续都成功；生产可靠性
```

pass@1 是 n 次 trial 的平均成功率，估计「单次跑」的期望；pass@k 是至少一次成功的概率，会随 k 上升；pass^k 是全部成功的概率，会随 k 下降。同一个 c/n = 2/3、n = 3 的例子：pass@3 = 1，pass^3 ≈ 0.30。把后两个数字都报出来，才能同时看到「有没有可能做到」和「能不能稳定做到」。图 3 用一次人工小样本画出这层关系。

{{< fig "diagrams/03-metrics.svg" "同一组 n=3、c=2 的 trial 映射成三个指标：pass@1 看单次期望，pass@k 看至少一次，pass^k 看连续稳定。" >}}

公式有两个边界：n 必须大于等于 k，否则没法计算；c = 0 或 c = n 时 pass@k/pass^k 会贴到 0 或 1，解释时要小心样本量。

再说方差。单次 pass@1 的估计误差来自三处：模型采样与推理路径、环境与工具的微小差异、题集抽样。On Randomness in Agentic Evals 的数字表明，在 SWE-bench Verified 上，单次运行的选择不同会让 pass@1 相差 2.2 到 6.0 个百分点，temperature = 0 也没消掉（标准差仍超过 1.5 个百分点）。所以：

1. **报告主指标必须带样本量与区间。** 单条 case 用二项分布或 Wilson 区间；suite 级指标按 case 聚类计算稳健标准误，或做 cluster bootstrap 重采样整条 case，而不是把同一 case 的 k 次 trial 当独立样本。题目共享仓库或模板时，同一聚类的结果相关，普通标准误会低估误差（[Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640)）。
2. **比较要用配对样本。** candidate 和 baseline 跑同一批 case revision、同一环境、同一 trials 数；对每个 case 的差做 bootstrap，报告差值的置信区间和实际提升的 case 数。不要拿两个不同题集的均分直接相减。
3. **样本量按要检测的差值算。** 只看 2 个点的提升，需要的 trial 数远大于看 5 到 10 个点。门禁的阈值应该写在配置里，并且和「要检测的最小效应」绑定；先做功效分析，再决定每个 case 跑 1 次还是 3 次。
4. **成本要进报表。** 用 tokens/resolved、美元/resolved、p50 与 p95 延迟衡量。pass@1 相同但成本翻倍，同样不是一个可以忽略的回归；HAL 把成本和可靠性放在同一张表里，就是在避免「只比分数」。

## 6. 门禁：三态、硬失败与统计失败

门禁按一次具体比较回答「能不能发」。输出至少三态：PASS、FAIL、INCONCLUSIVE。两态门禁会把「证据不够」压成通过或拒绝，最后团队会学会忽略它。

可以按下面四类条件组合：

| 类别 | 例子 | 处理 |
|---|---|---|
| 硬失败 | 受保护 fixture 被改；隐藏测试被注入 Agent 可读目录；安全约束违反；critical case 失败；false success 上升 | 直接 FAIL |
| 统计失败 | pass@1 差值置信区间上界低于 −2pp；pass^k 低于基线 5pp；成本或耗时翻倍 | FAIL |
| 无效 | 基线 manifest 不兼容；题集或判分器版本不同；无效 trial 比例超过 10%；trial 数不足 | INCONCLUSIVE，补跑或修环境 |
| 通过 | 无硬失败；统计差值不低于阈值；区间支持非劣；成本在预算内 | PASS |

阈值只是默认值，重要的是比较对象可配、结果可解释。t0 这类确定性回放可以是严格门禁：任何 case 失败都 FAIL，因为输入和模型步骤都固定。live 评测有随机性，阈值要跟 trials 数和置信区间一起看；1 次 trial 的 3 条 case 结果，不足以支撑一个方向性结论。

还有两个工程细节：门禁读的是 run manifest，不是 label；label 只用于人看。报告要列出每个失败 case 的 failure bucket、关键事件、最终 diff 和判分日志路径。能在 5 分钟内从 FAIL 点到具体 trial，团队才会持续用它。

## 7. 四类评测节奏

一个成熟系统不会只有一个套件。图 4 把四类评测放在同一条时间轴上，按频率从高到低排列。

{{< fig "diagrams/04-cadence.svg" "四类评测节奏按频率排列：PR 冒烟、每夜全量、每周归因、每季题集体检，对应四种产出。" >}}

1. **每次合并的冒烟门禁。** 用冻结小套件、确定性回放，几分钟内跑完，回答「这次改动有没有弄坏既有机制」。硬门禁，失败就阻止合并。
2. **每日或每夜的全量。** 跑 live 模型、每个 case 多次 trial，小时级到几十分钟级，回答「能力有没有回退、稳定性有没有变化」。用统计门禁，带成本上限；失败但置信区间跨过阈值时标为 INCONCLUSIVE，第二天补跑。
3. **每周的线上归因。** 从失败会话里抽样的 bad case，人看 30 分钟，决定是题集缺口、判分器错误还是 Agent 问题；能复现的导出成候选任务，人工冻结后进下一版题集。这个环节决定系统能不能发现未知。
4. **每季度的题集与裁判体检。** 污染审计、holdout 轮换、判分器与 LLM 裁判对齐、旧题淘汰。SWE-bench Verified 的教训是：题集不是一次建完就一劳永逸，维护成本要算进预算。

四条节奏对应四类产出：合并结论、回归报告、候选任务、题集版本。任何一条断了，评测系统都会变成只看分数的橱窗。

## 8. 落到 coding-agent 的五处特殊处理

把上面的框架放到写代码的 Agent 上，任务、环境、判分都要加编码场景的约束。

| 层 | coding-agent 的落点 | 容易出错的地方 |
|---|---|---|
| 任务 | 仓库 commit、issue、隐藏测试、FAIL_TO_PASS / PASS_TO_PASS、期望 patch 规模 | 测试本身写错；题面泄漏；训练污染 |
| 环境 | 多语言工具链、依赖缓存、离线、镜像 digest、资源上限 | 宿主机工具版本漂移；联网装依赖；跨 trial 残留 |
| 被测 harness | 真实循环、工具、审批、预算、压缩、记忆 | 评测时换成简化循环，测的不是线上 Agent |
| 判分 | diff 应用、隐藏测试、受保护文件、轨迹约束、false success | 在 Agent 沙箱里判分；测试可被改；只看 exit code |
| 统计 | pass@1/k/hat、false success、tokens/resolved、p95 | 单次结果当结论；无效 trial 进分母 |
| 反馈 | 失败会话脱敏导出、候选任务、人工冻结 | 直接拿线上日志当题，敏感信息泄漏 |

我按这套框架给 `java-coding-agent`（Jade）写了一份定制设计：保留它已有的真实 `AgentService` 运行、16 条金样例、隐藏测试、受保护文件、轨迹判分与 8 桶归因，再补 manifest、无效 trial 分离、回放请求指纹、统计门禁和题集版本。那份设计先放仓库里评审，实施前不在这个仓库里改代码。

这套系统最值钱的部分是证据链：manifest、轨迹、diff、判分输出、统计区间。分数只是证据链的最后一层。先让无效 trial 显式、让每次比较可追溯，再谈题量和模型排名。

## 来源

1. [On Randomness in Agentic Evals](https://arxiv.org/abs/2602.07150)，2026-02。
2. [Holistic Agent Leaderboard: The Missing Infrastructure for AI Agent Evaluation](https://proceedings.iclr.cc/paper_files/paper/2026/hash/a0928f924a344aaebbb7f6cd8d56e34c-Abstract-Conference.html)，ICLR 2026。
3. [SWE-Bench Pro: Raising the Bar for Agentic Coding](https://scale.com/blog/swe-bench-pro)，2025-09。
4. [Terminal-Bench 2.0](https://arxiv.org/abs/2601.11868)，2026-01。
5. [Introducing SWE-bench Verified](https://openai.com/index/introducing-swe-bench-verified/)，2024-08。
6. [Why SWE-bench Verified no longer measures frontier coding capabilities](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/)，2026-02-23。
7. [Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640)，2024-11。
8. [LiveCodeBench](https://proceedings.iclr.cc/paper_files/paper/2025/file/94074dd5a072d28ff75a76dabed43767-Paper-Conference.pdf)，ICLR 2025。
9. [SWE-bench-Live](https://swe-bench-live.github.io/)。
