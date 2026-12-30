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

---

## 八、异构多车道架构的 5 大核心设计难点复盘

把原型从 v0.1 一路迭代到 v0.4.2 并在真实 Harbor 容器里跑完 40 个 trial 后，可以很清晰地看到：异构多车道架构的真正难点，在于同时平衡 **5 组互相拉扯的系统级矛盾**，而远不只是写好一个 Handoff 结构体：

1. **KV Cache 命中率 vs 上下文治理的两头挤压**：
   - 隔离上下文消灭了主线程来回切模型的缓存雪崩，却引入了**短命 Worker 冷启动 Prefill 税**（实测 Kimi 2 轮探索命中率仅 **14.6%**；强行拆出独立规划跳数的方案 A 单题成本是方案 B 的 **2.9 倍**、KV 命中率低 6.8pp）。
   - 长会话里，原地改写历史消息做压缩会每轮击穿前缀，死活不压缩又会触发上下文毒化；必须做成**高低水位 Hysteresis 批量掩码 + 冷却轮数**，并在死循环时果断放弃缓存从 Checkpoint 重开窗口。
2. **Handoff 的难点在「一手证据保真」与「信任域隔离」**：
   - 4 字段结构体本身很简单，真正难的是减少“二手自然语言转述损耗”（必须传一手 `file:line`、符号名、原始报错栈和真实 Diff，高耦合的“读懂+重构”环节尽量不拆跳数）；
   - 同时黑板必须在数据结构层强隔离 `untrusted_data` 与 `trusted_instruction`，防外部文本经探索模型洗白后触发 Indirect Prompt Injection；
   - 在非 Git 容器环境里，传统 `git diff` 交接会直接变空，必须靠 `L1 rollbackSnapshots` 在内存合成 Diff 兜底。
3. **调度必须贴合各家模型的「协议怪癖、限流脾气与能力位阶」**：
   - 国产 API 表面 OpenAI 兼容，底层流式 `tool_calls` 拆包、`reasoning_content` 回传规则、`cached_tokens` 字段名各不相同；
   - Kimi 起步档 `RPM=3`，只限并发数挡不住串行突发 429，必须上按 Provider 的滑动窗口 RPM 令牌桶 + 主车道优先队列 + 非致命显式降级；
   - 能力位阶错配会引发反噬：弱模型高频审查强模型代码会触发过度挑刺与误打回（见下文 25L 门控反例）。
4. **门控路由的「ROI 临界点」极难拍准**：
   - 无脑开跨模型在小题上是负 ROI；门控太松会烧钱且引发弱 Critic 误打回；门控太紧又会漏审单文件高密度解析器/状态机逻辑。门控阈值只能绑死自动化 Eval 持续校准。
5. **确定性执行底座与副作用隔离**：
   - `Ctrl+C` 悬空 `tool_use` 导致 400 锁死、交互式命令 TTY 死锁、Linux 容器缺 `zsh` 直接崩溃、Best-of-N 导出 patch 漏掉未追踪新文件、外部手改文件被旧快照覆盖——底座漏一条就会把多模型带来的增益全部吞掉。

---

## 九、最新进展（v0.4.2）：演进落地、40 容器 Harbor 实测与业界横向对比

### 1. V0.2 → V0.4.2 全部核心能力已落地

截至 commit `842b284`（[jasoncai0/prism-harness](https://github.com/jasoncai0/prism-harness)，`tsc --noEmit` 0 错、`vitest` 14/14 通过、GitHub Actions `ubuntu-latest` + `gitleaks` 全绿），前期 Review 暴露的 3 个 P0 与二次复审的 5 项遗留不足已全部收口：
- **V0.2 内核加固**：`inspectGitDiffStats()` 合并未追踪新文件并支持非 Git 容器 `L1 rollbackSnapshots` 兜底；`LaneContext` 升级为高低水位 Hysteresis 冷却掩码；`maxMainTurns` 触顶前 1 轮强制收尾并兜底 Critic；`PriorityRateLimiter` 接入滑动窗口 RPM 令牌桶；`shell.ts` 增加 45s 静默早停与 Linux `/bin/bash -> /bin/sh` 兼容。
- **V0.3 代码智能与事务编辑**：新增 `code_outline` L0 符号大纲工具；`verifyFileSyntax()` 实现 JSON / JS / Python 与 <20ms 真实 TypeScript（`ts.transpileModule`）写后语法报错拦截；`L1` 写操作自动记快照支持事务回滚。
- **V0.4 进阶编排与模型升级**：落地 Git Worktree 隔离的 `runBestOfN()`（`git add -N` 完整纳入新建文件）、`--scheme-a` 方案 A/B 运行时切换、SQLite `--resume` 断点恢复、`PRISM_CRITIC_PROVIDER=glm|kimi` 动态切换；智谱 Critic 已升级至 **`glm-4-plus`**（实测 `TTFT=332ms`，`glm-5` 亦验证 `HTTP 200` 可用）。

### 2. 40 个独立 Harbor Docker 容器实测（10 题 `prism-bench`）

将本地 Harbor 容器题集从 3 题扩充至 10 题（覆盖 TTL+LRU、SemVer、并发队列、DAG 拓扑判环、RFC 6902 JSON Patch、Trie 路由、RFC 4180 CSV、TokenBucket、5 字段 Cron、通配符 EventBus），在隔离 Node v22.24.0 Linux 容器内平跑 4 组共 40 个 trial：

| Harbor Job / 配置 | 题数 | 通过 | 异常 | Resolve Rate | 平均成本 (USD) | KV Cache 命中率 | 关键结论 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `G2-prism-10task`（DeepSeek 单模型） | 10 | 8 | 0 | 80.0% | \$0.0041 | 92.0% | 单模型基线 |
| **`G3-prism-10task`（标准门控 `80L/2文件` + GLM）** | 10 | **9** | 0 | **90.0% (+10pp)** | **\$0.0108** | 91.4% | **最优**：非 Git 快照 Diff 触发 Critic 在 `t6-trie-router` 揪出边界 Bug 翻盘 |
| `G3-kimi-critic-hard2`（保守门控 `60L` + `kimi-k3`） | 10 | 8 | 0 | 80.0% | \$0.0064 | **93.7%** | 0 异常，主车道缓存命中最高 |
| `G3-prism-10task-v042`（激进门控 `25L` + `glm-4-flash`） | 10 | 8 | 1 | 80.0% | \$0.0121 | 91.9% | **负例实证**：弱 Critic 过度挑刺引发返工与 1 次超时，已回调默认阈值至 `60L` |

{{< fig "diagrams/06-harbor-10task-v04-results.svg" "prism-harness v0.4.2 40 容器 10 题 Harbor 实测对比（解决率、单题成本与 KV 命中率）" >}}

### 3. 与业界 6 大主流 Harness 横向对比

| 维度 | **prism-harness (v0.4.2)** | **Claude Code** | **Codex CLI** | **DSH** | **OpenHands** | **Aider** | **mini-SWE-agent** |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **多模型编排** | **原生异构多车道**（DeepSeek + Kimi + GLM + Best-of-N） | 单厂商家族 | 单厂商家族 | 单模型 DeepSeek | 默认单模型 | 双模型 Architect+Editor | 单模型 |
| **KV Cache 纪律** | **强**（实测 91.4%–93.7%） | 极强（原厂 Co-design） | 极强（原厂缓存） | 中–强 | 中 | 中 | 低–中 |
| **编辑与副作用底座** | 唯一模糊 Edit + TS/JS/Py 语法检查 + L1 快照 + PGID/L2 门禁 | 极强（RL 内化 + 沙箱） | 极强（OS 级沙箱） | 中 | 强（Docker） | 强（多格式 Edit） | 弱（纯 bash） |
| **单题典型成本量级** | **\$0.004 – \$0.011**（10 题实测） | \$0.30 – \$2.50+ | \$0.25 – \$2.00+ | \$0.005 – \$0.05 | \$0.02 – \$0.15 | \$0.01 – \$0.20 | 极低但重试率高 |
| **Harbor 评测** | 原生接入（`G1/G2/G3/G3A`） | 原生内置 | 原生内置 | 原生内置 | 原生内置 | 原生内置 | 原生内置 |

下一步只需在已配通代理的 Docker 环境中执行 `bash eval/harbor/run_g1_g4.sh NovitaAI/tb21-code-debug 32`，即可用升级后的 `glm-4-plus` 补齐公开 32 题集上 `G1 / DSH / G2 / G3` 的正式四线帕累托曲线。

---

## 十、公开 32 题三方对决（v0.4.3 → v0.5.1）：从落后 DSH 到追平满分且更快

考虑到本地拉取海外 Docker 镜像受限（带宽约 100 KB/s），我们将权威公开基准切换为零镜像依赖、本地原生可跑的官方 [**Aider-AI/polyglot-benchmark**](https://github.com/Aider-AI/polyglot-benchmark)（评测前强制还原官方原始测试集、剥离 `.meta/` 标准答案），先取 32 题（16 Python + 16 Go）拉齐 **官方 `DSH`（`deepseek-harness`） vs `Prism G2`（单模型 `deepseek-chat`） vs `Prism G3`（跨模型 + `glm-4-plus`）** 做三方正面实测。

### 1. 第一轮实测（v0.4.3）：暴露「弱底座劣化」与 Critic 回归

上线 **Pre-Critic 事务回滚守卫**（`src/core/checkpoint.ts`，确保 Critic 返工绝不会把原本已通过的代码改挂）后，第一轮 32 题三方实测结果如下：

| 组别（v0.4.3） | 总通过率 | Python (16) | Go (16) | 均成本 (USD) | 均耗时 | DeepSeek KV 命中 | Critic (回滚) |
| :--- | :---: | :---: | :---: | ---: | ---: | ---: | :---: |
| `DSH_OFFICIAL`（官方 `dsh`） | **32/32 (100.0%)** | 16/16 | 16/16 | N/A | 13.8s | N/A | 0 |
| `G2_SINGLE_DEEPSEEK`（`deepseek-chat`） | 28/32 (87.5%) | 14/16 | 14/16 | \$0.0055 | **10.5s** | 90.7% | 0 |
| `G3_CROSS_GLM4PLUS`（`chat` + `glm-4-plus`） | 30/32 (93.8%) | 15/16 | 15/16 | \$0.0059 | 10.8s | 90.5% | 8 (rb=0) |

这组真实数据暴露出一个残酷但极具价值的工程事实：
- **跨模型编排层是正收益（G3 30/32 vs G2 28/32，+6.3pp，仅增 \$0.0004/题）**；
- **但整体相对官方 `DSH` 仍处于劣化状态（93.8% vs 100.0%）**——「弱底座 + 跨模型编排」打不过「强底座官方单模型」。

### 2. Trace 逐层归因（Worker / 调度 / Tool 三层铁证）

为彻底查清劣化究竟发生在哪一层，我们在 Harness 中内建了类 Langfuse 统一结构化 Span 采集器（`src/core/trace.ts`，schema `prism.trace.v1`，同时归一化 `dsh headless --json` 与 `PrismEngine` 事件），对 `python/bowling`、`go/dominoes`、`go/alphametics`、`python/forth` 4 道差距题做了 12 组全量树形 Trace 对比，精准定位出 4 个根因：

| 层级 | 占比 | Trace 中的直接证据 |
| :--- | :---: | :--- |
| **Worker 推理模式层** | ~55% | `DSH` 默认走 `deepseek-reasoner`，单步产出 4,000–8,200 字符 `thinking` 后 5–7 步一次收尾；`Prism` 走无推理链的 `deepseek-chat`，被迫用「连续 3 次整文件 `write_file`（`python/forth`）」或「7 轮 `python3 -c` 打印调试（`python/bowling`）」充当外部草稿纸。 |
| **调度编排层 Bug** | ~20% | `python/bowling` 撞满 `maxMainTurns=14` 退出循环后，`engine.ts` 才跑 wrap-up Critic；**`glm-4-plus` 精准查出了 `bowling.py:40` 的真实 Blocker**，但因循环已结束，返回值被直接丢弃，0 轮返工。 |
| **Tool 工具层 Bug** | ~15% | `shell.ts` 未开 `set -o pipefail`，模型习惯跑 `unittest ... 2>&1 \| tail -40` 时，管道吞掉非零退出码返回 `exit_code=0`，导致 `TaskLedger` 死循环熔断器全程失明。 |
| **Prompt 与轮次损耗** | ~10% | 未注入 `cwd` 导致幻觉 `cd /Users/agent` 浪费轮次；测试全绿后模型自发重写引入风险；`go/alphametics` 拆成 3 次碎片 `read_file` 读 165 行文件撞 14 轮截断。 |

### 3. P0 修复与第二轮复测（v0.5 → v0.5.1）：32/32 追平 DSH 且更快

针对上述 4 个根因，我们落地了 3 项 P0 + 底座共性优化（commit `29d1c36` → `b57c045`，16/16 单测全绿）：
1. **Tool 层强制 `pipefail`**（`shell.ts`）：`/bin/bash -o pipefail -c`，管道命令真实透传非零退出码。
2. **调度层 Wrap-Up Critic 返工逃生**（`engine.ts`）：撞满轮次触发 Critic 发现 Blocker/Bug 时自动授予 `+2` 轮返工预算，不再丢弃 Critic 反馈。
3. **快慢双系统自适应升级 `deepseek-reasoner`**：默认仍用低成本高速 `deepseek-chat` 起手；仅当连续 2 次 shell 失败、触发死循环或退出前 `verifyCommand` 仍未通过时，自动切 `deepseek-reasoner` 补救（并配套纯 Harness 级 `stuck_coach` 反盲调提示）。
4. **KV Cache 前缀还原**：把动态 `workspaceDir` 从 `staticSystem` 移到首条 `user` 消息，恢复 88%–95% 跨任务 DeepSeek KV 命中率；统一对齐 `maxMainTurns=20`。

第二轮 32 题三方实测结果：

| 组别（v0.5 P0） | 优化前 (v0.4.3) | 优化后 (v0.5 P0) | Python (16) | Go (16) | 均成本 (USD) | 均耗时 | Critic / 升级统计 |
| :--- | :---: | :---: | :---: | :---: | ---: | ---: | :---: |
| `DSH_OFFICIAL` | 32/32 (100.0%) | **32/32 (100.0%)** | 16/16 | 16/16 | N/A | 11.7s | - |
| `G2_SINGLE_DEEPSEEK` | 28/32 (87.5%) / 10.5s | **30/32 (93.8%) / 7.7s** | 16/16 | 14/16 | \$0.0052 | **7.7s** | 0 |
| **`G3_CROSS_GLM4PLUS`** | 30/32 (93.8%) / 10.8s | **32/32 (100.0%) / 10.9s** | **16/16** | **16/16** | **\$0.0071** | **10.9s** | `critic=7, rb=0, R1=4` |

关键结论：
- **为什么主泳道不直接全程改 `deepseek-reasoner`？** 32 题中 **28/32（87.5%）** 根本不需要思考链（例如 `go/counter`，DSH 跑 39.6s–76.3s，Prism `deepseek-chat` 仅 1.7s），仅 4 题需要按需升级 `R1`。快慢双系统分层让 **G3 在追平 DSH 100.0% 解决率的同时，均耗时比 DSH 快 6.8%（10.9s vs 11.7s），单题成本压在 \$0.0071**。
- 随后对 G2 仅剩的 `go/alphametics` 与 `go/forth` 补齐 `maxMainTurns=20` 与 KV 前缀修复（v0.5.1）后，两题在纯 `deepseek-chat` 底座上也均复测 `PASS`（KV 命中率 88.3% / 94.8%）。

### 4. 后续演进 Roadmap（V0.6+）

1. **放量完备评测集（32 题 → 73 题 → 225 题全量 Polyglot）**：当前 32 题基数偏小且 DSH 与 G3 均已触顶满分，难以区分高难上限。接下来先放量跑完本地全量 **Python (34) + Go (39) = 73 题**（支持断点续跑与全量 `prism.trace.v1` 落盘），再逐步扩展至 JavaScript (49) / Rust (30) / Java (47) / C++ (26)，在高难度失分区间持续拉齐与反超对比。
2. **双入口策略（Dual-Entry Routing · 待完备评测门禁后上线）**：在默认「`deepseek-chat` 起手 + 失败升级 `reasoner`」之外，规划入口复杂度分类器——对高密度算法、跨 ≥3 文件架构重构、复杂状态机/并发任务直接从第 1 步走 `deepseek-reasoner` 直通档（省去前 2 次试错延迟）。**硬性上线门禁**：必须在放量评测集上验证「解决率不降且总耗时/成本帕累托更优」后方可合入默认策略。

---

## 十一、放量与边界实测（v0.5.1 → v0.7）：73 题全量、Rust 隐藏测试、32 文件三模型全链路与 8 大真坑复盘

32 题跑满后，我们继续按「**全量放量 → 打穿 DSH 边界 → 真实多文件三模型全链路**」推进了累计 **367+ 次真实 API 实测**，得出比纸面推演深刻得多的工程结论。

### 1. 全量评测矩阵（从饱和区到 DSH 边界区）

| 评测集 | 规模与特点 | `DSH_OFFICIAL` | `G2 (单模型 chat)` | `G3 (跨模型最优)` | 关键发现 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Polyglot Python+Go 全量** | **73 题**（34 Py + 39 Go，219 组实跑） | **73/73 (100%)**<br>11.5s | 71/73 (97.3%)<br>\$0.0055 · **9.8s** | **73/73 (100%)**<br>\$0.0063 · 12.0s* | 剔除 1 题长尾后 G3 均耗时 **9.6s**（快于 DSH），仅 13/73 升级 R1，0 回滚 |
| **Polyglot Rust（开放单测）** | 27 题零依赖 Rust（所有权/宏/并发） | **27/27 (100%)** | — | — | 可见单测单文件题 DSH 达 **100/100 饱和** |
| **Polyglot Rust（隐藏验收测试）** | **27 题 Spec-Only**（解题期移除 `tests/*.rs`） | **19/27 (70.4%)**<br>32.5s | 14/27 (51.9%)<br>\$0.0151 · **23.4s** | **19/27 (70.4%)**<br>V0.5.1 \$0.0226 / BoN-2 \$0.0607 | **打穿 DSH 边界**：G3 超 G2 **+18.5pp**；在 DSH 失手的 `acronym`/`book-store`/`poker`（单线与 BoN-2）及 `react`/`alphametics` 均有反超，`DSH ∪ G3 = 23/27 (85.2%)` |
| **32 文件多模块后端仓** | 32 个源码文件 / 8 模块（跨租户鉴权、缓存失效、原子扣库存、税前折扣） | **2/2 (100%)**<br>15.6s | **2/2 (100%)**<br>\$0.0106 · 19.0s | **2/2 (100%)**<br>\$0.0118 · 20.1s（KV **89.7%**） | **首次跑通 Kimi Explore + DeepSeek + GLM 三模型全链路**；在 `mf-02` 上三模型比单模型 G2 **更快（17.7s vs 24.1s）且更省钱（\$0.0107 vs \$0.0139）** |

### 2. 反直觉核心教训：为什么 Harness 越 Tricky，通过率反而越低？

我们在 Rust 27 题隐藏测试上连续跑了 4 轮 A/B（V0.5.1 极简版 → V0.5.2 激进 Critic → V0.6 对抗自测 + 题名双入口 → V0.7 通用 Worktree BoN-2 互测择优），用真实数据抓出了 **8 个高价值工程真坑**：

1. **管道吞掉非零退出码**：`unittest ... | tail -40` 挂了却返 `exit_code=0`，熔断器失明 → 强制 `bash -o pipefail -c`。
2. **`0 failed` 正则误判**：`cargo test` 通过输出 `"0 passed; 0 failed"` 被 `/(FAIL|...)/i` 误判成失败，触发 24/27 误升级 R1 → 改为大小写敏感精确词界匹配。
3. **动态 `workspaceDir` 污染静态前缀**：写进 `staticSystem` 后跨任务 KV 命中率从 90.5% 掉到 78.8% → 移入首条 `user` 消息立即恢复 88%–95%。
4. **Wrap-Up Critic 死胡同**：撞满轮次后在循环外跑 Critic，查出 Blocker 却丢弃返回值 → 改为循环内触顶动态授予 `+2..5` 轮，且确定性 `verifyCommand` 永远优先于主观 Critic `approve`。
5. **`maxReadOnlyStreak=8` 按单次工具计数**：32 文件仓里模型并行批量读 8 个文件（仅 3 轮）就被死循环熔断直接掐死 → 放宽至 `24`，立刻跑通 2/2。
6. **激进对抗 Critic 引发回归**：无确定性测试兜底时，V0.5.2 激进 Critic 迫使已正确代码返工改挂（19/27 → 17/27）→ 坚持「高置信度、低误报」+ Pre-Critic 事务回滚。
7. **题名正则过拟合与 GLM 盲写 Rust 测试编译率低**：V0.6 硬编码题名切 R1 拖垮耗时至 69.7s；`glm-4-plus` 盲写 Rust 集成测试 23/24 编译报错 → 彻底删除所有题名正则，默认关闭低 ROI 对抗测试。
8. **BoN-2 互测的 `0 > -1` 假不对称陷阱**：在 `rust/decimal` 与 `rust/scale-generator` 中，候选 #1 因接口偏离导致对手测试编译报错得 `0` 分，反胜跑了对手测试挂 1 条得 `-1` 分的候选 #2 → 强制要求仅当 `crossTestPasses > 0` 时才算互测胜出，否则交 `glm-4-plus` 裁判裁决。

### 3. 完整优化路径复盘：从 V0.1 到 V0.7.1 的 5 组帕累托对照（Rust 27 隐藏测试）

把 Rust 27 题隐藏验收测试上的 5 条完整策略线摆在同一张表里，优化路径的边界一目了然：

| 策略线 | 通过率 | 均成本 (USD) | 均耗时 | 定位与工程取舍 |
| :--- | :---: | ---: | ---: | :--- |
| `DSH_OFFICIAL`（全程 `deepseek-reasoner`） | **19/27 (70.4%)** | N/A | 32.5s | 单模型官方基线（约 5 题属隐藏 API 契约缺口） |
| `G2_SINGLE_DEEPSEEK`（纯 `deepseek-chat`） | 14/27 (51.9%) | **\$0.0151** | **23.4s** | 极速底座，高难隐藏测试掉队明显 |
| **`G3 (V0.5.1 极简单车道)`** | **19/27 (70.4%)** | **\$0.0226** | **44.4s** | **默认生产最优解**：快起手 + 失败升 R1 + 精准 Critic + 回滚，超 G2 +18.5pp，打平 DSH |
| `G3_BON2`（V0.7 并行 Worktree 互测 + GLM 裁判） | **19/27 (70.4%)** | \$0.0607 | 91.7s | 重型兜底档：零 Tricky 规则，适合验证明确失败或高可靠场景 |
| `G3_ADAPTIVE_BON2`（V0.7.1 串行按需 2 候选） | 17/27 (63.0%) | \$0.0551 | 98.8s | 9/27 简单题实现 **8–10s / \$0.003 的 1x 退出** 且翻盘 `decimal`；但串行叠加耗时且 1x 早停漏掉 3 题 |

**最终沉淀下来的清晰双档生产路线**：
1. **默认档走极简单车道 `G3 (V0.5.1)`**：覆盖 95% 日常研发场景——在 73 题 Python+Go 拿 **100%**（均耗时 **9.6s** 快于 DSH、均成本 **\$0.0063**），在 32 文件多模块仓跑通 Kimi+DeepSeek+GLM 三模型全链路（**100%**、KV 命中 **89.7%**），在 Rust 27 隐藏测试打平 DSH（**70.4%**）。
2. **重型兜底档走并行 `G3_BON2`（`--best-of-2`）**：只在单车道验证明确失败或用户显式开启高可靠模式时触发，不做复杂的串行阈值猜测，既守住架构简洁性，又保留并行异构择优的能力上限。

### 4. 下一阶段演进方向（V0.8 → V1.0）

- **V0.8 真实开源大仓评测（50–500 文件）**：在 SWE-bench Verified 子集或真实中大型开源仓 Issue 上扩展多文件测试，持续量化 Kimi Explore 指针测绘与大仓通用双入口（≥20 文件 + 跨模块重构信号）的帕累托收益。
- **V1.0 产品化与可观测闭环**：补齐交互式终端 REPL、L2 危险命令审批 TUI、内置 `prism trace view` 类 Langfuse 树形瀑布图以及标准 MCP Tool Server 挂载。
