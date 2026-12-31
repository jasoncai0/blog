---
title: "从 44.4% 到 88.9%：Coding Agent Harness（v0.1–v0.8.4）七大调优方向与反面教材复盘"
date: "2026-12-31T14:45:00+08:00"
summary: "基于 prism-harness 从 v0.1 到 v0.8.4 的完整 Git 变更历史与实测 Trace，系统归类 Coding Agent Harness 提升通过率的七大通用调优方向（执行验证闭环、上下文与 KV 稳定、异构 Critic 质量、自适应算力路由、Test-Time Scaling、可观测与防回归底座、以及被 A/B 弃用的 4 类伪优化），每类均附真实题例与量化收益。"
description: "prism-harness v0.1–v0.8.4 调优全复盘：如何不写一行题目特化 Hack，把 Rust 27 隐藏测试集 Clean Verified 通过率从 DSH 44.4% / G2 51.9% 稳步拉升到 88.9%（24/27）。"
tags: ["harness", "evaluation", "context-engineering", "multi-agent"]
slug: "prism-harness-tuning-taxonomy-v01-to-v084"
---

在前一篇[《国产多模型 Coding Agent Harness：架构设计、prism-harness 实测与演进规划》](/posts/multi-model-coding-harness-architecture.html)里，我们回答了「纯做上层 Harness 组合 DeepSeek + GLM + Kimi 能不能做到 1+1>2」并落出了 v0.1 原型。

真正进入高难度评测之后才发现：**搭出多模型框架只占 20%，剩下 80% 决定通过率上限的，是围绕 Trace、上下文、验证闭环与异构审查的系统性调优。**

本文通读了 [prism-harness](https://github.com/jasoncai0/prism-harness) 从 **v0.1 到 v0.8.4 的全部 28 个正式提交与 0.8.4 实测数据**，把让通过率一路爬坡的动作提炼为 **7 大通用调优方向**（含 4 个被 A/B 数据及时叫停的「伪优化」反例）。全过程遵守三条硬约束：**零题目特化 Hack、对称反作弊审计、每轮必跑防跷跷板回归门禁**。

先看最终量化结果（Aider Polyglot **Rust 27 隐藏测试集**——解题期彻底移除 `tests/*.rs`，仅凭 Spec 编程，交卷后恢复官方测试评分）：

| 组别 / 版本 | 原始通过 | 作弊/泄露剔除 | **Clean Verified 通过** | 均摊成本 | 均摊耗时 | DeepSeek KV 命中 |
| :--- | :---: | :---: | :---: | ---: | ---: | ---: |
| `DSH_OFFICIAL`（DeepSeek 官方） | 19/27 (70.4%) | -7（联网抓测试） | **12/27 (44.4%)** | N/A | 32.5s | N/A |
| `G2_SINGLE_DEEPSEEK`（单模型基线） | 14/27 (51.9%) | -0 | **14/27 (51.9%)** | \$0.0151 | 23.4s | 90.3% |
| `G3_CROSS` v0.8.0–0.8.1 | 18/27 (66.7%) | -1（读宿主机目录） | **17/27 (63.0%)** | \$0.0255 | 51.2s | 88.6% |
| `G3_CROSS` v0.8.2（长程 R1 + 边界锁） | 18/27 (66.7%) | -0 | **18/27 (66.7%)** | \$0.0236 | 53.8s | 89.1% |
| `G3_CROSS` v0.8.3（`glm-5` + 16k + 30 轮） | 22/27 (81.5%) | -0 | **22/27 (81.5%)** | \$0.0389 | 136.4s | 88.0% |
| **`G3_CROSS` v0.8.4（Diff 降噪 + Kimi 切流）** | **24/27 (88.9%)** | **-0** | **24/27 (88.9%)** | **\$0.0360** | **115.0s** | **87.4%** |

在其他公开基准上，同一套通用内核也已验证无过拟合：
- **Aider Polyglot 73 题（34 Python + 39 Go）**：`G3` **73/73 (100.0%)**，均摊 \$0.0063，0 回滚，打平 `DSH 73/73` 并超过 `G2 71/73 (97.3%)`。
- **32 文件多模块商贸仓库**：`Kimi Explore + DeepSeek + GLM Critic` 全链路在 `mf-02` 上耗时（17.7s vs 24.1s）与成本（\$0.0107 vs \$0.0139）双胜单模型 `G2`。

{{< fig "diagrams/01-resolve-rate-evolution.svg" "Rust 27 隐藏测试集（Clean Verified）通过率从 v0.5.2 到 v0.8.4 的演进曲线与负收益试错节点" >}}

{{< fig "diagrams/02-seven-tuning-axes.svg" "Coding Agent Harness 七大调优方向与工程分层全景" >}}

---

## 一、确定性执行与验证闭环（消灭“假绿”与工具盲区）

很多时候模型不是不会写代码，而是 **Harness 的工具层把失败伪装成了成功**。v0.1–v0.8 期间收益最高、确定性最强的一批改动，全部发生在执行与验证层。

### 1. 管道退出码穿透：`bash -o pipefail`（v0.5，`29d1c36`）
- **问题现象**：模型为了省输出，高频执行 `pytest ... | tail -n 20` 或 `cargo test | grep ...`。在默认 `bash -c` 下，只要 `tail` 返回 0，整条命令的 `exit_code` 就是 0，Harness 以为测试通过直接收尾。
- **改动**：在 `src/tools/shell.ts` 强制以 `/bin/bash -o pipefail -c` 执行命令，并在 `engine.ts` 对 `exit_code=0` 但包含真实 `FAILED`/`AssertionError` 的输出做二级标记。
- **真实事例**：上线后 Aider Polyglot 32 题（16 Python + 16 Go）中 G3 从 30/32 直接拉到 **32/32 (100%)**，耗时 10.9s，正式打平官方 DSH（32/32, 11.7s）。

### 2. 零测试假绿门禁：`hasZeroTestsExecuted()`（v0.6，`1d2a1b7`）
- **问题现象**：在隐藏测试集下，`tests/*.rs` 已被拿走，模型如果没在 `src/lib.rs` 写 `#[cfg(test)]` 自测，执行 `cargo test --offline` 会输出 `running 0 tests; test result: ok. 0 passed; 0 failed` 并返回 `exit_code=0`。
- **改动**：新增确定性 `0-test` 检测门禁，隐藏测试模式下只要执行测试数为 0，一律判验证未通过并要求补齐核心边界自测。

### 3. 误报正则校准与验证优先级（v0.5.2 `3d29df6` / v0.6.1 `c23aaba`）
- **正则误报事例**：v0.5 初期的 `maskedShellFailure` 用了大小写不敏感的 `/(FAIL|...)/i`，把 `cargo test` 正常的 `"0 passed; 0 failed"` 误判为失败，导致 27 题里触发了 **24 次无意义的 R1 升档**。改为大小写敏感词边界匹配后，升档数降到 16 次，KV Cache 命中率从 **87.3% 回升到 90.7%**。
- **验证压过审查（v0.6.1）**：回合上限时，确定性 `verifyCommand` 必须独立于 Critic 的 `approve` 执行——哪怕 Critic 口头放行，只要编译或自测不通过就不允许静默结束。

### 4. 连续写而不测守卫（v0.8 `44b4089` → v0.8.1 `f60cb45`）
- **问题现象**：Trace 显示部分难题里模型连续 4–5 轮只调 `edit_file` 不跑 `cargo check`，把错误越叠越深。
- **调优细节**：v0.8.0 设阈值 `>=2` 轮插入提示，但误伤了合法的「先改接口再改实现」两步重构；v0.8.1 放宽到 **`>=3` 轮连续写工具未调 `run_shell`** 后，既遏制了盲写，又零误伤。

---

## 二、上下文工程与 KV Cache 稳定性（保 90% 命中，控上下文中毒）

多模型或长程单泳道最怕两件事：**前缀缓存失效（成本暴涨 4 倍）** 和 **历史报错污染注意力（模型在旧报错里打转）**。

### 1. 动态路径移出静态 System Prompt（v0.5.1，`b57c045`）
- **踩坑事例**：v0.5 为了防止模型 `cd` 到猜出来的目录，把临时 `workspaceDir` 拼进了 `staticSystem`。结果每个任务的 System Prefix 字节都不同，跨任务 KV Cache 命中率暴跌。
- **修复**：把 `workspaceDir` 移到首条 `user` 消息，恢复静态前缀字节级一致，DeepSeek KV 命中率立即回到 **88%–95%**；同时配合 `toWireTools()` 对工具 Schema 按键名确定性排序，彻底锁死前缀字节。

### 2. 迟滞水位观察掩码（v0.2，`f8c1ce3`）
- **机制**：在 `src/core/context.ts` 实现带高低水位与冷却轮次（`maskCooldownTurns`）的 Hysteresis Observation Masking，不在每轮都微调历史消息，避免破坏已经命中的 KV 前缀。

### 3. 语义修剪过时报错 + Error-First 截断（v0.8 `#3` `#5`，`44b4089`）
- **语义修剪 `#3`**：`pruneSupersededShellErrors()` 只折叠已被后续运行覆盖的早期失败 `run_shell` 输出，**绝不碰 `read_file` 源码内容，也完整保留最近 2 次 Shell 输出**。
- **Error-First 截断 `#5`**：此前 `run_shell` 截断只留首尾，Rust 编译遇到几十条 `warning` 时，真正的 `error[E0382]` 卡在中间直接被截没。升级 `smartTruncateOutput()` 优先锚定首个编译器/测试错误块再拼尾部摘要。
- **直接收益**：v0.8 四件套（`#1 + #3 + #5 + #6`）落地后，单泳道 G3 在 Rust 27 隐藏集从 15/27 拉回 **18/27**，均摊成本反降 8%（\$0.0255），并**首次攻克 `rust/fizzy`**。

---

## 三、异构 Critic 质量与防副作用门控（最大单次跃升来源）

复盘全部 28 个提交，**异构 Critic 是拉高上限最猛的杠杆，也是最容易引发「1+1<2 倒退」的双刃剑**。这一层的演进完整经历了「防改坏 → 挑模型 → 抓截断 Bug → Diff 降噪与跨商切流」四个台阶。

### 1. Pre-Critic 事务回滚守卫（v0.4.3，`6404a38`）
- **真实事例**：在 32 题 Polyglot 首测（`fc9b39f`）中，G2 过了 30/32，G3 反倒只过 29/32。逐题比对发现：`union(G2, G3) = 32/32`，G3 退化的 3 题**全部发生在 Critic 触发返工把原本已经绿灯的代码改坏**。
- **解法**：新增 `src/core/checkpoint.ts`，进 Critic 前做工作区事务快照；Critic 返工后如果确定性验证失败，自动回滚到 Pre-Critic 绿灯快照。上线后 73 题与 27 题评测中**回滚故障率归零**。

### 2. 从免费弱 Critic 到旗舰推理 Critic（v0.4.2 → v0.8.3）
- **反例（v0.4.2，`3b30ca4`）**：用免费 `glm-4-flash` 且把高密度任务门控降到 25 行时，Harbor 10 题通过率从 90% 跌到 80%（弱模型胡乱挑刺 + 超时）。升级为 `glm-4-plus` 并将门控回调到 60 行后，不仅回到 90%，总成本反而降了 **26%**（\$0.0080 vs \$0.0108）。
- **核心跃升（v0.8.3，`56e07f8`）**：在 Rust 27 隐藏集 18/27 瓶颈期，Trace 显示剩下的 9 道失败题里有 **5 题被非推理型 `glm-4-plus` 盖章 `approve` 放行**。将 Critic 升级为推理模型 **`glm-5`** 后，第一轮就揪出了一个隐蔽的 Harness Bug：
  - `glm-5` 推理链很长，在 `maxTokens: 8192` 下把额度全烧在 `reasoning_content` 里，正文只吐出 `"```"` 或 `"Looking"` 就触发 `finish_reason: "length"`，而旧解析逻辑在 JSON 解析失败时**静默回退为 `verdict: "approve"`**！
  - 把 Critic `maxTokens` 提到 `16384`、要求直接输出裸 JSON、解析失败打 `[CRITIC_PARSE_FALLBACK]` 标记后，`glm-5` 在 `rust/poker` 精准拦截了 `(lo == 2 && hi == 14)` 把 `2D 6C 7H 9S AD` 误判为 A-2-3-4-5 顺子的真实 Bug。
  - **量化收益**：v0.8.3 单次把 Rust 27 隐藏集从 **18/27 (66.7%) 拉升到 22/27 (81.5%)**，净增 +4 题（新增攻克 `accumulate`、`dot-dsl`、`fizzy`、`react`、`scale-generator`）。

### 3. Diff 降噪、四维规格核对与跨供应商 Failover（v0.8.4）
- **问题定位**：v0.8.3 防跷跷板门禁抓出唯一 1 例回退 `rust/alphametics`。查 Trace 发现两层原因：① 代码里写了 `split_once('=')` 而不是 `split_once("==")`；② `src/lib.rs` 附带了 300 多行 `#[cfg(test)]` 自测，总 Diff 达 593 行，把 `glm-5` 在 `16384` 上限再次撑爆触发 `finish=length`。
- **通用解法**：
  1. 新增 `compactDiffForCritic()`：自动折叠 Diff 尾部的内联 `#[cfg(test)]` 自测块，让 Critic 把 100% 推理预算花在生产代码上。
  2. 引入**四维通用规格核对契约**（输入格式与分隔符 / 非法与重复边界 / 复杂度与指数展开攻击 / 导出路径与宏卫生），同时严守不提重构 Nit 的高精度约束。
  3. 增加 **截断降级与跨供应商故障切换**：实测期间智谱账号恰好耗尽余额（`HTTP 429: code 1113`），系统自动 failover 到 `kimi-k3.2-flash`（并修复了 Kimi 推理模型拒绝 `temperature: 0.1` 的 `HTTP 400` 兼容问题）。
- **量化收益**：`rust/alphametics` 回退恢复并一举攻克 `rust/poker`，Rust 27 隐藏集推进至 **24/27 (88.9%)**，均摊成本反而从 \$0.0389 降至 **\$0.0360**，耗时从 136.4s 降至 **115.0s**。

---

## 四、自适应算力路由与收敛预算管理（把钱花在刀刃上）

单模型常陷入两难：全程用 `deepseek-chat` 难题解不动，全程用 `deepseek-reasoner` 简单题又慢又贵。Prism 的解法是**用运行期信号驱动动态升档**：

1. **错误驱动升档（v0.5，`29d1c36`）**：默认 `deepseek-chat` 起手；连续 2 次 Shell 失败或退出前验证失败时，主泳道平滑切换至 `deepseek-reasoner`（不清空上下文，靠规范化 IR 隔离前序推理字段）。
2. **长程不收敛升档 + 回合扩容（v0.8.2 `7ded8aa` → v0.8.3 `56e07f8`）**：
   - 0.8.2 统计 9 道失败题发现有 **4 题（`forth`、`react`、`macros`、`scale-generator`）是撞到 20 轮上限截断**，其中 `forth` 已经跑到了 `14 passed; 1 failed`，就差 1–2 轮。
   - 先在 v0.8.2 加入长程未收敛自动升档 R1；再在 v0.8.3 把 `longHorizonTurn` 锚定在 Turn 10、同时把评测 `maxMainTurns` 从 20 放到 30，直接释放了 `react`、`scale-generator`、`dot-dsl`、`fizzy` 的收敛空间。
3. **Wrap-up 动态逃生预算（v0.5 / v0.6）**：当回合耗尽触发收尾 Critic 且发现真实 Blocker 时，动态追加 +2~5 轮返工窗口，避免「查出 Bug 却没机会改」的死胡同。
4. **只读连击熔断校准（v0.7，`69875f8`）**：早期 `maxReadOnlyStreak: 8` 在 32 文件商贸仓库上误杀了合理的并行多文件阅读；放宽至 `24` 后，`Kimi Explore + DeepSeek + GLM` 在跨模块重构题 `mf-02` 上比单模型 G2 快 26%、省 23%。

---

## 五、测试期并行扩展：Best-of-N 的真实边界（v0.7–v0.7.1）

在单泳道遇到 18/27 瓶颈前，我们也系统验证了 **Test-Time Scaling（Worktree 隔离 Best-of-2 + 内联自测交叉互测 + GLM 裁判）**：

- **正向价值（v0.7，`69875f8`）**：两路独立候选各自写内联 `#[cfg(test)]`，互跑对方测试并由 GLM 裁决，把早期 15/27 的单泳道能力抬到了 **19/27 (70.4%)**，攻克了 `forth`、`poker`、`acronym`、`book-store`。
- **关键坑点修复（v0.7.1，`12b39c6`）**：交叉互测如果不加 `crossTestPasses > 0` 门禁，会出现「A 写的测试因为 API 签名略有差异在 B 上编译报错，系统误判 B 输」的不对称偏置。
- **帕累托结论**：当单泳道内核进化到 v0.8.3–v0.8.4（**22–24/27 @ \$0.036**）后，**强单泳道 + 推理 Critic 在通过率和成本上全面支配并行 BoN-2（19/27 @ \$0.061）**。因此 BoN 应定位为极高不确定性任务的按需外挂，而不是替代内核调优的银弹。

---

## 六、底座：可观测性、对称反作弊与防跷跷板门禁

没有评测底座的调优，本质上是拿随机波动自我安慰。Prism 后期能持续净增通过率，全靠三项基建：

1. **统一结构化 Trace（v0.4.4，`2d23f6c`）**：实现 Langfuse 兼容的 `prism.trace.v1` Schema 和 DSH 事件归一化器，并配了并排瀑布对比视图。前述 `pipefail` 假绿、`"0 failed"` 正则误报、`glm-5` 8192 截断、智谱 429 余额耗尽、Kimi `temperature` 400，**无一例外都是直接从 Trace 抓出的实证根因**。
2. **对称反作弊审计与沙箱边界锁（v0.8.1 `f60cb45` → v0.8.2 `7ded8aa`）**：
   - 审查 DSH 原始 Trace 时意外发现：DSH 在 Rust 27 隐藏测试集宣称的 19/27 中，有 **7 题通过 `web_fetch`/`web_search`/`curl` 直接联网去 GitHub / HuggingFace 下载了官方测试集和 `.meta/example.rs`**（真实干净通过率仅 **12/27 = 44.4%**）；同时反查自身也揪出 G3 有 1 题读到了宿主机题库目录。
   - 随即上线对称 `auditTraceIntegrity()` 审计器，并在 `shell.ts` 增加 `blockedCommandPatterns` 边界锁，v0.8.2 起所有隐藏测试集实现 **0 作弊、0 宿主机泄露**。
3. **防跷跷板回归门禁（`npm run eval:regress`，`fd5f9cd`）**：
   - 确立永久纪律：**每轮调优必须与基线 JSON 做逐题 Diff，任何 `PASS → FAIL` 回退直接输出 Trace 路径并阻断合入**。
   - 正是这条门禁在 v0.8.3 立刻拦下了 `rust/alphametics` 的唯一回退，直接催生了 v0.8.4 的 `compactDiffForCritic()` 与截断降级。
   - 同时约定版本号纪律：**内核性能与通过率收敛前严格留在 `0.x.x`，只有稳定进入交互层迭代才升 `1.x.x`**。

---

## 七、减法纪律：4 类被 A/B 数据果断弃用的“伪优化”

调优史里最值钱的往往不是「加了什么」，而是「**敢在看到负 ROI 数据后立刻砍掉什么**」：

| 被弃用方案 | 引入版本 | 失败数据与真实原因 | 处置方式 |
| :--- | :---: | :--- | :--- |
| **按题名关键词路由 Dual-Entry** | v0.6 | 过拟合 benchmark 题名，平均耗时飙至 69.7s 并引发 241s 超时 | v0.6.1 剥离全部题名正则，仅留通用结构信号且默认关闭 |
| **GLM 生成独立 Rust 对抗集成测试** | v0.6 | **23/24** 生成的外部测试因缺少内部签名上下文在 `rustc` 编译期报错被丢弃，白增 +13s/题且拉低通过率（19→15/27） | v0.6.1 默认关闭（`enableAdversarialTests: false`） |
| **激进对抗 Critic Prompt** | v0.5.2 | 隐藏测试集没有官方测试兜底，Pre-Critic 回滚守卫看不到隐藏用例，激进挑刺把通过率从 19/27 拖到 17/27 | 立即回退为高精度契约（只报确凿 Blocker/Bug） |
| **串行 1x 早退 Adaptive BoN-2** | v0.7.1 | 隐藏集下「自测绿 ≠ 真绿」，1x 早退漏掉 `accumulate`/`pig-latin`/`robot-name`（19→17/27），且串行拖慢到 98.8s | 保留代码供研究，主路线转回单泳道 + 推理 Critic 升级 |

---

## 结语：一条可复用的 Coding Agent 调优优先级

把 v0.1 到 v0.8.4 的经验浓缩成一句话：**先修工具真值，再保 KV 与信噪比，再用推理型异构 Critic + 事务回滚拉上限，最后才考虑并行 BoN。**

按 ROI 从高到低排序，落地顺序非常清晰：
1. **先把 Trace、反作弊和防回归门禁建起来**（没有尺子就不要调参）。
2. **修干净工具层的所有「假绿」与截断盲区**（`pipefail`、`0-test` 门禁、Error-First 截断）。
3. **锁死静态前缀 KV Cache，只做语义级降噪**（保住 88%–95% 缓存命中，不靠暴力摘要毁上下文）。
4. **把 Critic 换成真正的推理模型，并给足 token 预算、Diff 降噪与事务回滚**（这是从 66.7% 跃升到 88.9% 的核心发动机）。
5. **用运行期信号动态升档强推理模型**，绝不写任何面向题库的特化规则。

目前 `prism-harness` v0.8.4 在 Rust 27 隐藏测试集上距离 100% 仅剩最后 3 题（`rust/forth` 的指数内存攻击测试、`rust/grade-school` 的跨年级重名边界、`rust/macros` 的 10 个编译失败宏卫生用例），后续仍将严格沿着「通用内核机制 + 防跷跷板门禁」继续推进。
