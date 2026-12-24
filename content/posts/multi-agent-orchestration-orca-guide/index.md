---
title: "多 Agent 任务编排指南与 Orca 实操手册"
date: 2026-12-24T22:35:00+08:00
summary: "整理多 Agent 架构下的强弱模型分工、Coding 场景边界、KV Cache 隔离机制，以及 Orca 三层资源组织与 CLI 编排实操手册。"
tags:
  - multi-agent
  - architecture
  - context-engineering
  - harness
---

本手册整理自多 Agent 架构选型实践与 Orca 运行时规范，用于指导日常工程开发中的多 Agent 拆分、KV Cache 保护、资源调度与 Orca 命令行编排。

---

## 核心结论速查

| 决策维度 | 结论 | 关键原因 |
| :--- | :--- | :--- |
| **强/弱模型主从关系** | **强模型指挥弱模型** | 指挥层负责任务拆解、上下文裁剪、报错归因与结果验收，决定系统上限。弱模型当指挥容易拆错方向且漏检隐蔽错误。 |
| **Coding 核心实现归属** | **强模型同时扛规划与核心编码** | 自然语言大纲容易藏坑，真正的全局把控涉及跨文件耦合与边界条件；复杂实现交给弱模型也会产出生效但脆弱的代码。 |
| **KV Cache 保护方式** | **独立上下文子代理，禁止同上下文切模型** | KV Cache 绑定模型权重且要求前缀严格匹配。主控挂起保前缀，弱模型在独立上下文吞 50k 原文、吐 500 字摘要回 `tool_result`。 |
| **Orca 资源组织形态** | **1 主控 + 内置只读 Subagent + 2~4 隔离 Worker** | 只读检索走内置子代理（零 Worktree 开销）；并行写代码走 Orca `new-child` Worktree（写文件正交，并发上限 4 个）。 |
| **编排与移交边界** | **要回收走 `worker-start`，纯移交走 `worktree create`** | 需要主控汇总验收的走受控编排（完成后自动关闭）；移交用户自行跟进的走独立 Worktree（不占主控上下文）。 |

---

## 一、多 Agent 架构选型原则

### 1.1 强模型指挥弱模型，不反过来

在不考虑 Token 和成本的前提下，多 Agent 架构保留弱模型的实际价值主要是**低延迟**与**高并发吞吐**。分工原则如下：

- **指挥与验收必须用强模型**：任务拆解、异常纠偏、多源结果汇总对推理上限要求最高。弱模型在明确约束下执行稳定性高，一旦出错也能被强模型在验收阶段拦截重试。
- **唯一接近「弱模型在前」的合理模式是前置分流器（Router）**：弱模型只在入口做轻量意图分类，命中简单规则直接回复，复杂请求原样转交强模型全权处理。它只负责分流，不负责拆解和验收强模型的工作。

### 1.2 Coding 场景的特殊性

Coding 场景下，常见的误区是认为「弱模型对全局把控差距不大，只把实现交给强模型就行」。实际工程中这个假设在三个环节会失效：

1. **高层大纲藏坑**：弱模型能写出「先改数据结构、再改接口、最后补单测」的合理大纲，但难以提前识别跨文件耦合、状态归属、向后兼容和并发边界。方向定歪后，强模型只会高效产出结构工整的错误代码。
2. **上下文筛选不全**：多文件仓库里，弱模型容易漏掉关键依赖文件，喂给强模型残缺上下文。
3. **报错归因偏差**：集成测试失败时，弱模型容易把架构设计缺陷误判为局部小 bug，指挥强模型反复打补丁。

因此在 Coding 场景里，**架构规划、核心编码和代码审查都应由强模型承担**。弱模型降级为辅助层，只做三类低风险、高并发工作：

- 代码库检索与长日志/报错堆栈压缩。
- 强模型定死接口和规格后的机械样板改动（批量改字段、固定格式 mock、按既定 diff 落盘）。
- 编译、lint 和单测结果的格式化提取。

### 1.3 KV Cache 隔离机制与失效红线

KV Cache（Prefix Caching）绑定具体模型权重，并且依赖严格的前缀匹配。多模型混用时的缓存表现取决于是否做**上下文隔离**：

| 组织方式 | 弱模型 Prefill | 强模型恢复时 KV Cache | 结论 |
| :--- | :--- | :--- | :--- |
| **同一条长上下文里中途切模型** | 全量重算（例如 50k 历史从头算） | 前缀变动或过期导致全量重算 | **禁止**，成本与延迟双差 |
| **独立上下文子代理 / Worker** | 仅算几百字指令 + 局部文件 | 原有主前缀 **100% 命中**，只增量算 500 字 `tool_result` | **推荐**，同时隔离过程噪音 |

> **注意（缓存失效的两个真实坑）：**
> 1. **子任务超时击穿缓存 TTL**：主控 KV Cache 通常有 5 分钟左右的生存期（TTL）。若弱模型子任务跑太久，主控醒来时前缀已被逐出，被迫全量重算 Prefill。
> 2. **任务过小导致冷启动倒挂**：如果只是读一两个短文件，新起弱模型要付系统提示词冷启动与网络往返耗时，不如直接留在强模型热缓存内一步完成。

<figure>
  <img src="/images/multi-agent-orchestration-orca-guide/diagram-1-three-tier-kv-cache.png" alt="多 Agent 三层编排与 KV Cache 隔离架构图" style="width:100%;height:auto;border-radius:10px;display:block;">
  <figcaption>图 1 · 多 Agent 三层编排与 KV Cache 隔离架构：主控保热缓存，子代理与 Worker 在独立上下文消化噪音</figcaption>
</figure>

---

## 二、Orca 多 Agent 资源组织方案

### 2.1 三层角色分工

在 Orca 环境中，将手里的 Agent 资源按以下三层组织（以 `antigravity` 主控 + `dsh` / `antigravity` Worker 为例）：

| 层级 | 承载载体 | 推荐 Agent / 模型 | 工作区模式 | 职责边界 |
| :--- | :--- | :--- | :--- | :--- |
| **第一层：主控协调者** | Orca Chat UI（1 个） | `antigravity`（强模型） | 主 Worktree（`current`） | 需求拆解、先落定公共接口与 Schema、划定可改文件范围、处理 `ask/reply`、审 Diff 并合并主干 |
| **第二层：只读调研层** | 主控内置 Subagent | 轻量快模型（只读） | 共享当前 Worktree（只读） | 搜代码、查调用链、读长文档、压缩 CI / 单测报错日志；零 Worktree 开销 |
| **第三层：并行写入层** | Orca Worker（2~4 个） | `dsh` / `antigravity` | 独立 `new-child` Worktree | `dsh` 负责明确规格的功能编码、单测、批量重构；`antigravity` 负责跨模块复杂改动、内置浏览器校验与交叉 Review |

### 2.2 任务派发选型决策流

接到一个子任务时，按下面流程决定用哪种执行形态，避免过度编排或误开 Worktree：

<figure>
  <img src="/images/multi-agent-orchestration-orca-guide/diagram-3-dispatch-decision.png" alt="多 Agent 任务派发选型决策流" style="width:100%;height:auto;border-radius:10px;display:block;">
  <figcaption>图 2 · 多 Agent 任务派发选型决策流：按写文件、上下文体量、验收归属与规格复杂度四步分流</figcaption>
</figure>

### 2.3 资源调度四条硬约束

1. **公共契约前置，写入范围正交**：主控先在主干定死共享类型、接口签名或 DB Schema，再扇出子任务。每个 Worker 的 Spec 明确写死允许编辑的目录或文件清单，避免两个 Worker 同时改同一个路由表或核心配置。
2. **并发上限控制在 2~4 个**：每批最多同时拉起约 4 个独立 Worker，等回传后再派下一批。并发过高会引起本机 CPU、内存、编译缓存和本地服务端口争抢，也会拉长主控等待时间导致 KV Cache 过期。
3. **运行时环境隔离**：Git Worktree 只解决文件目录隔离。涉及数据库或本地端口的并行测试，需在初始化脚本或配置里为每个 Worktree 分配独立 `.env.local`、独立 Schema 或偏移端口。
4. **质量门禁不盲挂自动 DAG**：在 Orca 中，一个 Task 只要正常汇报结束（`worker_done`）就会解锁下游依赖，即使报告里包含失败用例。如果下游任务要求「上游验证全通过」才能启动，不要硬挂 `--deps`，由主控审完报告后再手动派发下一棒。

---

## 三、Orca 使用说明与操作示例

<figure>
  <img src="/images/multi-agent-orchestration-orca-guide/diagram-2-orca-workflow-ops.png" alt="Orca 多 Worktree 并行编排实操流与命令拓扑图" style="width:100%;height:auto;border-radius:10px;display:block;">
  <figcaption>图 3 · Orca 多 Worktree 并行编排实操流与命令拓扑：四步扇出、事件唤醒与自动清理</figcaption>
</figure>

### 3.1 环境准备与 CLI 解析

- **可执行文件选择**：如果会话里存在 `ORCA_CLI_COMMAND` 环境变量，直接使用该值；否则在 macOS 常规环境下直接使用 `orca`。
- **拉取当前版本匹配的完整手册**（每次大版本升级后建议确认一次）：

```bash
orca skills get orchestration
orca skills get orca-cli
```

- **基础状态检查**：

```bash
orca status --json
orca repo list --json
orca worktree ps --json
```

### 3.2 场景 A：启动单个受控 Worker（带自包含 Spec）

先把任务说明写成独立 Markdown 文件（避免 shell 引号转义问题，**严禁使用 `<<EOF` heredoc**），Spec 必须包含四要素：目标、允许修改的文件范围、约束条件、验证证据。

示例文件 `w1-orders-api.md`：

```markdown
目标：实现取消订单接口 POST /api/orders/:id/cancel。
可编辑范围：仅修改 src/orders/handler.go 与 src/orders/service.go，不要改动公共 types/order.go。
约束：已发货状态返回 409 CONFLICT；接口需幂等。
交付与验证：提交本地改动后运行 `go test ./src/orders/...`，在完成报告中附上修改文件列表与测试输出。
```

启动命令（本机编排统一带 `--environment local`）：

```bash
orca orchestration worker-start \
  --environment local \
  --spec-file w1-orders-api.md \
  --worktree new-child \
  --name w1-orders-api \
  --agent dsh
```

> **重要：** 命令返回后**立刻结束当前回合**，等待 Orca 自动唤醒。不要自己写循环去轮询状态。

### 3.3 场景 B：单命令并发扇出多个独立 Worker（推荐）

每个 `worker-start` 需要等待目标 Agent 就绪（通常约 10 秒）。串行执行多条工具调用会白白叠加启动时间，应在同一条 Shell 命令里后台并发启动 2~4 个 Worker，并为每个 Worker 保留独立回执文件：

```bash
d=$(mktemp -d)
orca orchestration worker-start --environment local --spec-file w1-api.md   --worktree new-child --name w1-api   --agent dsh         >"$d/w1.out" 2>"$d/w1.err" & p1=$!
orca orchestration worker-start --environment local --spec-file w2-tests.md --worktree new-child --name w2-tests --agent dsh         >"$d/w2.out" 2>"$d/w2.err" & p2=$!
orca orchestration worker-start --environment local --spec-file w3-ui.md    --worktree new-child --name w3-ui    --agent antigravity >"$d/w3.out" 2>"$d/w3.err" & p3=$!

for pair in "w1:$p1" "w2:$p2" "w3:$p3"; do
  name="${pair%%:*}"; pid="${pair##*:}"
  s=0; wait "$pid" || s=$?; echo "$name exit $s"
done
for f in "$d"/*; do echo "== $f"; cat "$f"; done
```

如果任一回执缺失、截断或报错，**不要盲目重跑**，先查当前 Worker 列表确认真实状态：

```bash
orca orchestration worker-list --environment local
```

### 3.4 场景 C：使用 Task DAG 管理多阶段依赖

当任务明确分成前后阶段（例如阶段 1 生成代码骨架，阶段 2 并行补模块）且无需人工质量门禁拦截时，可以创建 Run 和带依赖的 Task：

```bash
# 1. 创建 Run
orca orchestration run-create --environment local --objective "实现订单取消全链路"

# 2. 创建带依赖的下游 Task（--deps 填前置 Task ID 的 JSON 数组）
orca orchestration task-create --environment local --spec-file stage2.md --deps '["task_01"]'

# 3. 每次被唤醒时查看已就绪的 Task 并启动
orca orchestration task-list --environment local --ready --brief
orca orchestration worker-start --environment local --task <task_id> --worktree new-child --name stage2 --agent dsh
```

### 3.5 场景 D：事件唤醒、中途干预与异常恢复

Orca 编排采用纯事件驱动模型，主控与 Worker 的交互时序如下：

<figure>
  <img src="/images/multi-agent-orchestration-orca-guide/diagram-4-orca-event-sequence.png" alt="Orca 事件驱动唤醒与中途干预时序图" style="width:100%;height:auto;border-radius:10px;display:block;">
  <figcaption>图 4 · Orca 事件驱动唤醒与中途干预时序：派发挂起、ask/reply、send --interrupt 与 worker_done 回收</figcaption>
</figure>

常用交互与排障命令：

```bash
# 回答 Worker 提问
orca orchestration reply --id <message_id> --body "返回 409 CONFLICT"

# 中途给 Worker 发消息（已关闭的 Worker 会自动重新打开并作为后续 Task 执行）
orca orchestration send --to dispatch:<dispatch_id> --subject "补充边界" --body "同时覆盖超时重试场景"

# 打断正在跑偏的 Worker 当前回合
orca orchestration send --to dispatch:<dispatch_id> --subject "停止重构" --body "只改 handler，不要动公共层" --interrupt

# 只读查看 Worker 最近输出（不直接操作其终端）
orca orchestration worker-read --dispatch <dispatch_id>

# 让用户在任务结束后继续保留该 Worker 聊天窗口
orca orchestration worker-keep-open --dispatch <dispatch_id>

# 丢线索时回看已处理的历史消息
orca orchestration inbox --terminal run:<run_id> --limit 50
```

异常处理规则：

- 收到 `escalation` 且 `stopReason` 为 `lost` 或状态为 `unverifiable` 时，先查 `worker-show`，**不要自动重试或发消息**（原进程可能仍在跑），向用户说明不确定状态。
- `stopReason` 为 `exited`（确认进程已退出）时，可按需清理后重试或回报用户。

### 3.6 场景 E：纯移交 Handoff（不需要回传主控）

当你的目的只是开一个新分支/新 Worktree，让另一个 Agent 开始干活并由用户直接进那个窗口接管时，**不要走 `orchestration`**，直接用 `orca-cli` 的移交命令：

```bash
# 新建独立顶层 Worktree 并启动 dsh 接手
orca worktree create \
  --name fix-login-ui \
  --no-parent \
  --agent dsh \
  --prompt "修复登录页表单校验报错位置偏移问题，完成后跑 e2e 验证" \
  --json

# 在已有 Worktree 中新起一个 Agent
orca agent launch \
  --agent antigravity \
  --worktree id:<repoId>::<worktreePath> \
  --prompt "审查当前分支的并发安全问题" \
  --json
```

确认返回的 `prompt.outcome` 为 `journaled` 或 `handed-to-terminal` 即移交完成，原会话直接结束，不等待结果。

---

## 四、红线清单与派发前自检

### 严禁操作红线

| 红线项 | 后果 | 正确做法 |
| :--- | :--- | :--- |
| 写 `watch` 或循环脚本轮询 `check` | 会提前吃掉信箱消息，导致 Orca 无法唤醒主控 | 派发后直接结束回合，等事件唤醒 |
| 直接向 Worker 终端灌输入或读 PTY | 结构化 Chat Worker 没有终端，会导致命令失败或状态错乱 | 统一用 `orchestration send` 与 `worker-read` |
| 手动 `git worktree add` 再塞给 Worker | 脱离 Orca 托管，无法自动追踪和关闭清理 | 统一由 `worker-start --worktree new-child` 创建 |
| Shell 命令中使用 `<<EOF` heredoc | 在部分 Agent Shell 环境下会挂起卡死 | 先写独立文件，再用 `--spec-file` / `--body-file` |
| 同一条对话上下文里来回切强/弱模型 | 两边 KV Cache 全部失效，Prefill 成本和延迟暴增 | 主控保长上下文，子任务走独立上下文子代理或 Worker |

### 派发前 5 项快速自检

1. **是否真的需要开 Worker？** 只读检索走内置 Subagent，1~2 个短文件留主控直接做。
2. **公共契约是否已落定？** 跨模块共享的接口、类型、Schema 已在主干定死。
3. **写文件边界是否正交？** 同批并行的 2~4 个 Worker 允许编辑的路径互不重叠。
4. **Spec 是否自包含？** 写明了目标、可编辑文件、约束条件和必须自跑的验证命令。
5. **归属模式是否选对？** 要回收验收走 `worker-start`，移交用户跟进走 `worktree create --no-parent`。
