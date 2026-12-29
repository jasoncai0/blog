---
title: "国产多模型 Coding Agent Harness：架构设计、prism-harness 实测与演进规划"
date: "2026-12-29T23:55:00+08:00"
summary: "系统拆解“纯做上层 Harness、组合 DeepSeek + 智谱 GLM + Kimi 实现 1+1>2”的可行性、KV Cache 与 Side Effect 深坑、Coordinator/Worker 选型与 Handoff 权衡，并给出开源原型 prism-harness 的完整架构设计、真实 API 消融评测报表、v0.1.0 代码 Review 与 V0.2–V0.4 演进 Roadmap。"
description: "国产多模型 Coding Agent Harness（DeepSeek + GLM + Kimi）的理论上限、KV Cache 雪崩与 Lane-Sticky 设计、Side Effect 防线、prism-harness 六层落地架构、真实 API 消融评测报表与 V0.2–V0.4 规划。"
tags: ["harness", "multi-agent", "context-engineering", "evaluation"]
slug: "multi-model-coding-harness-architecture"
---

如果一家做 Coding Agent 的团队不自研底层大模型，而是组合 DeepSeek、智谱 GLM、Kimi 等国产模型，只做上层 **Harness（编排、上下文、工具链与验证闭环）**，宣称能做到「1+1>2」——这条路线到底能不能成立？上限能不能超过单模型 Harness（例如 DeepSeek Harness / DSH），甚至逼近 Anthropic 的 Claude Code？

带着这个问题，本文不只停留在纸面推演，而是走完了**「可行性研判 → 架构反推与副作用清单 → 选型与 Handoff 权衡 → 亲手落地开源原型 [prism-harness](https://github.com/jasoncai0/prism-harness) → 真实 API 消融实测 → v0.1.0 代码 Review 与 V0.2–V0.4 演进规划」**的完整闭环。

先把确信结论放在最前面：

| 评估维度 | 确信结论 | 关键前提 / 约束 |
| :--- | :--- | :--- |
| **1+1>2 是否可行** | **可行，但有严格架构条件** | 必须做「主车道锁定 + 门控隔离异构子车道」，严禁在同一对话循环里高频来回切模型。 |
| **会不会退化为 1+1<2** | **非常容易，且是默认结局** | 没处理好 KV Cache 隔离、短命 Worker 冷启动税、交接失真与副作用隔离时，成本翻倍、时延暴涨。 |
| **对比 DSH（DeepSeek 单模型 Harness）** | **可以稳定超过** | 用 DeepSeek + Kimi / GLM 补齐多模态、长程探索与异构审查短板，配合强验证闭环，端到端体验和解决率可明显优于 DSH。 |
| **对比 Anthropic（Claude Code）** | **可验证任务可接近/局部打平；开放式复杂重构仍落后半代** | 差距来自 Anthropic 的「模型权重 + Harness 联合 RL 训练（Co-design）」红利，纯上层 Harness 只能靠推理期算力与工程约束逼近。 |

---

## 一、「1+1>2」的真实增益来源与能力上限

多模型组合在 Coding Agent 中能产生超过单模型的能力增量，来自 4 个具体工程机制，而非简单把几个模型串在一起：

1. **消除单一模型的确认偏误（跨模型交叉验证）**：同一模型既当作者又当审稿人时容易重复盲区。引入训练分布不同的异构模型做 Critic / Reviewer（例如 DeepSeek 写实现，GLM 或 Kimi 只看需求、Git Diff 和单测结果做独立审查），能有效抓出边界遗漏、隐式空指针和偷改测试。
2. **补齐国产模型的偏科短板**：
   - **DeepSeek 系列**：算法逻辑、后端推理深度、单次调用性价比领先，适合承担核心排障与主力编码。
   - **Kimi 系列**：超长上下文信息保持、长程多轮工具调用以及原生多模态（前端 UI 截图比对）更强，但单次全量调用成本较高且起步档有严格 RPM 限制。
   - **智谱 GLM 系列**：结构化 Function Calling 稳定、中文工程语境适配好、企业私有化合规成熟，适合做独立审查与确定性工具节点。
3. **确定性环境闭环放大弱模型能力（Test-Time Scaling）**：把 LSP/AST、编译、单测、沙箱结果接进循环，用低单价模型跑多候选方案（Best-of-N）+ 异构裁判选优，能把 70 分单次生成拉到 90 分以上交付率。
4. **成本-质量帕累托优化**：编码会话 70%–85% 的 token 消耗在读文件、检索与日志摘要等低复杂度动作上，把预算集中到关键决策点与异构评审，同等单任务预算下通过率高于全程锁死单一贵模型。

### 对比 Anthropic（Claude Code）的真实天花板

| 任务类型 | 国产多模型 Harness 相对 Claude Code 的表现 | 核心原因 |
| :--- | :--- | :--- |
| **强验证闭环任务**（有复现脚本的 Bug 修复、补单测、标准 CRUD/API、CI 修复） | **接近至持平（局部可反超），成本仅 1/3–1/5** | 外部编译器/测试集提供确定性奖励信号，多模型冗余 + 异构审查可用算力换质量。 |
| **高模糊度开放任务**（0 到 1 复杂架构设计、无测试遗留代码大重构、跨模块隐式并发排障） | **落后半代到一代（约达 80%–90% 体验）** | 缺乏底层模型权重与 Harness 的联合 RL 训练（Co-design），隐式工程直觉仍有差距。 |
| **私有化 / 合规 / 成本敏感企业场景** | **显著优于 Anthropic** | 国产模型合规可控、支持私有部署、单位 token 成本低一个数量级。 |

---

## 二、为什么多模型 Harness 默认退化成「1+1 < 2」

如果只在单线程循环里加一个 Router 按轮次动态选模型，实际落地大概率出现**更慢、更贵、更蠢**：

1. **KV Cache 失效与前缀雪崩**：Coding Agent 输入输出比常达 **50:1 到 200:1**，Prompt Caching 能把命中输入成本打 1 折、TTFT 降 60%–80%。但 KV Cache 严格绑定单模型与推理集群——轮次级切模型会让命中率瞬间归零，触发全量冷 Prefill；切回原模型时中间插入了异构回复且可能超过 Cache TTL，双向缓存同时击穿。
2. **上下文隔离后的「短命 Worker 冷启动税」**：很多人以为“拆成 Multi-Agent 隔离上下文就没有 KV Cache 问题了”，这只对了一半——每次派生新 Worker 都要从零 Prefill System Prompt + Tool Schema + Handoff 包（8k–25k tokens）。把小任务切太碎，总输入 Token 反而比单 Agent 贵 2–3 倍（后文实测中 Kimi 2 轮探索的 KV 命中率仅 **14.6%**，直接印证了这一点）。
3. **上下文交接失真与 Reasoning 断层**：全量透传触发冷 Prefill 且各家 `reasoning_content` 协议不互通；自由文本摘要又极易丢掉精确行号、否定性约束和“已排除的错误假设”。
4. **Tool Calling 与编辑协议分布冲突**：同一套 Prompt 和编辑格式硬套所有模型，为了迁就格式遵循最弱的模型塞满防御性规则，反而拖垮主力模型。
5. **多供应商 SLA 乘法衰减与归因黑盒**：三家强串联可用性按乘法衰减（$0.98^3 \approx 94.1\%$），线上回退极难归因。

{{< fig "diagrams/01-kv-cache-avalanche-vs-lane-sticky.svg" "KV Cache 视角：轮次级切模型导致缓存雪崩 vs Lane-Sticky 主车道锁定与隔离派发" >}}

---

## 三、Multi-Agent 选型、Handoff 权衡与 Side Effect 防线

### 1. Coordinator vs Worker 选型与两套国产落位取舍

| 落位方案 | 典型配置 | 核心优势 | 核心代价（取舍点） | 适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| **方案 A：强编排主控 + 垂类执行** | **Kimi / 智谱旗舰** 做 Coordinator；**DeepSeek** 做核心 Coding Worker；异构模型做 Critic | 规划与长程状态保持上限高；原生多模态无缝接入 | 主控单价偏高；规划与编码之间存在一次关键 Handoff 损耗 | 全栈开发、前端/视觉交互多、跨多子系统大型任务 |
| **方案 B：主线编码合一 + 边界外包** | **DeepSeek** 同时兼任 Coordinator 与主 Coding 车道；仅在测绘/UI 派 **Kimi**，高风险提交前派 **GLM** 做 Critic | 消灭最致命的「规划→编码」Handoff 断层；主车道 KV 命中率最高（90%+）；成本最低、延迟最稳 | 超复杂跨领域规划与原生视觉闭环弱于方案 A | 后端/算法/基础设施重度开发、预算敏感或高频 CI 修复 |

选型 Benchmark 重点看：**SWE-bench Live / Pro**（防污染与高难长程）、**Terminal-Bench**（Agent+Harness 实操闭环）、**Multi-SWE-bench**（多语言）、**Aider Polyglot**（编辑格式一次成功率）与 **BFCL / Tau-bench**（多轮工具遵循）。

### 2. Handoff 语义丢失的 5 条权衡原则

1. **高耦合环节宁可合一，绝不硬拆**：「读懂复杂代码」和「改代码」耦合度最高，涉及跨文件微妙重构时主模型一条龙做完。
2. **只传一手指针与确定性证据，不传二手总结**：传 `file:line`、符号名、可复现命令与原始报错栈，不传口述大意。
3. **强制 4 字段结构化 Handoff 契约**：固定传递 `goal_and_acceptance`、`hard_constraints`（否定性红线）、`verified_pointers`、`ruled_out`（已排除的错误假设）。
4. **用版本化文件系统做事实底座**：设计稿、任务状态与中间产物落盘 Git Worktree，消息只做调度索引。
5. **按耦合度动态门控**：只对边界清晰、可机验或高风险的重任务派发隔离 Worker。

### 3. 9 类高频 Side Effect 与优化权衡矩阵

在 Harness 工程中，**每上一项优化都会在另一个维度引入伴生副作用**，必须成对设计反制防线：

{{< fig "diagrams/03-optimization-vs-side-effect-balance.svg" "Harness 核心优化手段与伴生 Side Effect 及必备反制防线权衡矩阵" >}}

---

## 四、`prism-harness` 完整系统设计与架构落盘

基于上述分析，我们完成了从立项决策（D1–D8）到开源原型 [jasoncai0/prism-harness](https://github.com/jasoncai0/prism-harness) 的完整落地：

- **D1 产品形态**：CLI-First（TypeScript / Node 22+），Core Runtime 独立，天然可接入 Harbor 自动化跑分，后续 IDE/Bot 只做薄壳。
- **D2 编排拓扑**：以**方案 B 起步**（DeepSeek 主车道锁定 + 门控隔离 Kimi Explore / GLM Critic），预留平滑升级方案 A 的接口。
- **D4 原生薄 Adapter**：直连 DeepSeek / 智谱 GLM / Kimi 原生流式 API，通过 Canonical Message IR 严禁 `reasoning_content` 跨车道泄露，统一提取服务端真实 `usage` / `cached_tokens`。
- **D5–D6 确定性工具与沙箱**：精确 + 唯一模糊匹配 Edit（带外部修改 hash 检测）、防 TTY 死锁 Shell（`CI=true` / 关 stdin / PGID 进程组整组回收 / 尾错保留截断）、L0/L1/L2 副作用门禁。
- **D7–D8 状态持久化与硬熔断**：Node 内置 SQLite Event Log + 信任域隔离黑板（`untrusted_data` vs `trusted_instruction`）+ 三重硬熔断（USD 预算上限、墙钟超时、死循环指纹）。

{{< fig "diagrams/02-prism-harness-system-architecture.svg" "prism-harness 完整系统设计架构图（DeepSeek + 智谱 GLM + Kimi · D1–D8 决策落地版）" >}}

---

## 五、实测评测总报表（真实 API 跑分与消融对比）

### 1. 三家模型实时流式连通性基线（`npm run smoke`）

| Provider | 实测模型 | 结果 | TTFT | 总耗时 | Input / Cached / Output | 备注 |
| :--- | :--- | :---: | ---: | ---: | :---: | :--- |
| **DeepSeek** | `deepseek-chat` | PASS | 329ms | 477ms | 15 / 0 / 2 | 服务端真实返回 `prompt_cache_hit_tokens` |
| **智谱 GLM** | `glm-4-flash` | PASS | 375ms | 1126ms | 16 / 0 / 35 | `glm-4-plus` 需余额，当前暂用免费档 `glm-4-flash` |
| **Kimi** | `kimi-k3.2-flash` | PASS | 651ms | 780ms | 111 / 0 / 41 | 含 `reasoning_content`；当前起步档 `RPM=3` |

### 2. 端到端三模型自举任务实测（Dogfooding）

让 `prism-harness` 自主给自己新增 `TaskLedger.formatTelemetrySummary()` 与 2 个单测（`tsc --noEmit` 0 错、`vitest` 10/10 通过）：
- **DeepSeek 主车道**：20 次调用，`in=235,468`、`cached=218,752`，**实测 KV Cache 命中率 92.9%**，费用 **\$0.0232**；
- **Kimi 隔离探索子车道**：2 次调用，`in=5,259`、`cached=768`，**命中率 14.6%**（实证短命 Worker 冷启动税），费用 **\$0.0049**；
- **合计**：总耗时 `30.8s`，总成本 **\$0.0281**；同时现场抓到 Kimi `RPM=3` 触发 429 的坑，立即补上了 `Explore 2 轮上限 + subagent_degraded 非致命降级`。

### 3. Phase 0 隐藏单测消融报表（门控上线前 vs 门控上线后）

为了避免单测作弊，所有评测题均在独立临时 Git 仓库中运行，**仅在 Agent 结束后才写入隐藏验真测试集**。下表对比了门控上线前（无脑开子模型）与门控上线后（`minFilesForExplore=25`, `minChangedFiles=2 || minChangedLines=80`）的实测数据：

| 阶段 / 实验组 | 任务 | Pass | 成本 (USD) | 耗时 (s) | DeepSeek KV 命中 | Diff 行数 | Explore / Critic 门控 |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: | :---: |
| 门控前 · G2 单模型 | `T1-ttl-lru-cache` | PASS | \$0.0068 | 16.3 | 90.4% | 34L | OFF / OFF |
| 门控前 · G3 无门控 | `T1-ttl-lru-cache` | PASS | \$0.0097 | 27.8 | 92.0% | 31L | ON / ON |
| **门控后 · G2 单模型** | `T1-ttl-lru-cache` | PASS | \$0.0066 | 16.8 | **92.6%** | 29L | OFF / OFF |
| **门控后 · G3 跨模型** | `T1-ttl-lru-cache` | PASS | **\$0.0056** | **14.8** | **90.9%** | 32L | OFF / OFF |
| **门控后 · G2 单模型** | `T2-semver-range` | PASS | \$0.0023 | 6.5 | **90.8%** | 66L | OFF / OFF |
| **门控后 · G3 跨模型** | `T2-semver-range` | PASS | \$0.0116 | 32.8 | **92.8%** | 127L | OFF / **ON** |
| **门控后 · G2 单模型** | `T3-multi-file-queue` | PASS | \$0.0053 | 12.9 | 84.8% | 31L | OFF / OFF |
| **门控后 · G3 跨模型** | `T3-multi-file-queue` | PASS | \$0.0078 | 16.9 | **92.1%** | 41L | OFF / OFF |

{{< fig "diagrams/04-ablation-gating-comparison.svg" "prism-harness v0.1.0 门控前后 G2 vs G3 实测耗时、成本与主车道 KV 命中率对比" >}}

Harbor + Inspect AI 容器评测适配器（`PrismG2Agent` / `PrismG3Agent`、`run_g1_g4.sh`、`summarize_pareto.py`）也已接通，首轮本机拉取 `NovitaAI/tb21-code-debug` Docker Hub 基准镜像时因直连超时（600s）触发 `EnvironmentStartTimeoutError`，后续配好 Docker 代理或切 Modal / Daytona 云沙箱即可直接产出 G1–G4 帕累托曲线。

---

## 六、v0.1.0 代码级 Review：暴露出的 8 个真实坑与不足

把原型跑起来并做完第一轮消融后，立刻暴露出 8 个必须正视的工程缺陷（按 P0–P2 分级）：

### P0（影响核心架构承诺，必须最先修）
1. **`inspectGitDiffStats()` 漏算未追踪新文件**：只读 `git diff --numstat`，若 Agent 新建 3 个文件共 400 行，`changedFiles` 仍报 0，导致 GLM Critic 门控静默跳过。需合并 `git status --porcelain` 中的 `??` 新文件行数。
2. **`applyObservationMasking()` 原地改写历史会击穿 KV Cache**：超过 80k chars 后每轮原地修改旧消息，等于持续破坏前缀。需改为**高低水位 Hysteresis 批量压缩**（如 100k 压回 50k + 至少 5 轮冷却期）。
3. **`maxMainTurns` 触顶直接退出，跳过 Critic 且 `finalOutput` 为空**：自举测试第 20 轮刚改完文件即退出。需在 `maxTurns - 1` 轮注入收尾指令，且触顶时只要存在代码改动仍强制补跑验证与 Critic 闸门。

### P1（高价值工程短板）
4. **Edit 引擎缺 Tree-sitter 写后语法校验与 `L1` 写前快照回滚**：语法写坏要等下轮 `tsc` 才暴露；写前缺事务性回滚锚点。
5. **`PriorityRateLimiter` 只限并发数、缺按分钟 RPM 令牌桶**：串行连发 4 次依然会撞 Kimi `RPM=3` 限流。
6. **Shell 缺 45s 静默无输出早停与工作区残留文件告警**：遇到静默假死会白等总超时，且调试残留的临时文件缺少退出前检查。

### P2（评测说服力与 CI 稳定性）
7. **3 题本地集太简单，尚未打出 `Resolve Rate(G3) > Resolve Rate(G2)`**：当前数据证明了 90%+ KV 命中与门控零额外开销，但还需要在 G2 失败率 > 30% 的高难 SWE-bench / Terminal-Bench 题集上叠加 `glm-4-plus` / `glm-5` 证明跨模型解决率净增量。
8. **CI 中 `macos-latest` 队列偶发排队超时**：GitHub 免费 arm64 runner 排队超 15 分钟会把正常提交染红，建议与 `ubuntu-latest` 主门禁解耦。

---

## 七、演进 Roadmap（V0.2 → V0.4）

整体遵循**「先修 P0 内核止血 → 再拿公开集 G1–G4 帕累托曲线自证 1+1>2 → 最后做 Best-of-N 与产品化」**三步推进，每阶段绑定量化退出门禁：

{{< fig "diagrams/05-roadmap-v02-v04.svg" "prism-harness V0.2 到 V0.4 分阶段演进 Roadmap 与量化退出门禁" >}}

1. **V0.2 内核止血与加固（3–4 天）**：修完 3 个 P0（含新文件统计的门控、Hysteresis 高低水位掩码、触顶收尾与兜底审查）+ 真实 RPM 令牌桶 + Shell 静默早停 + CI 解耦。退出门禁：单测 ≥ 20 项全绿、CI 30s 内过、Kimi 3-RPM 下连跑 10 题零 429。
2. **V0.3 基准证明与代码智能（1–2 周）**：打通 Docker 代理或 Modal/Daytona 云沙箱，智谱切 `glm-4-plus` / `glm-5`，在 `NovitaAI/tb21-code-debug`（32 题）+ `Multi-SWE-bench`（20 题）跑齐 **G1（mini-swe/DSH）→ G2 → G3 → G4（Claude Code）**；同步落地 Tree-sitter 写后校验、写前快照与 AST 符号大纲检索。退出门禁：产出真实 G1–G4 同预算帕累托曲线且 `Resolve Rate(G3) > G2 > G1`。
3. **V0.4 进阶编排与产品化（2–3 周）**：上线难题专用 Best-of-N（Worktree/容器并发 + 裁判择优）、支持方案 A/B 运行时切换、交互式 REPL + L2 审批 TUI + `prism resume` 断点恢复、开放 MCP 接入并发布 `v1.0.0`。
