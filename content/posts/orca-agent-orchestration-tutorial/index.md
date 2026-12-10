---
title: "用 Orca 编排 Agent 任务：Run、Task DAG 与 worker 全流程"
date: 2026-12-10T18:25:00+08:00
summary: "按 Orca 1.4.304 实测：从建 Run、拆 Task DAG、并行拉起两个 worker，到依赖 join、决策门与验收，并拆解 tasks/dispatch/mailbox 的源码实现与状态落点。"
tags:
  - multi-agent
  - harness
  - planning
  - architecture
---

编排一个 Agent 任务只需要五类对象：Run 是命名空间，Task 是带依赖的工作项，Dispatch 是一次 worker 启动，Message 是邮箱，Gate 是人工决策点。Orca 把这五类对象记在本地 SQLite 里，协调者（coordinator）用 `orca orchestration` 改账本，worker 用同一套 CLI 汇报。整套流程七步。下面这次实跑用了 4 个任务、2 个并行 worker，从建 Run 到验收报告落盘 9 分 04 秒，其中约 4 分钟花在两次 worker 故障与重试上。

## 一、先认清五个对象

| 对象 | 存在哪张表 | 管什么 | 你会用的命令 |
|---|---|---|---|
| Run | `runs` | 一次编排目标的命名空间和邮箱 | `run-create`、`run-current` |
| Task | `tasks` | 工作项、依赖、状态、结果 | `task-create`、`task-list` |
| Dispatch | `worker_dispatches` | 一次 worker 启动的进程账 | `worker-start`、`worker-show` |
| Message | `messages` | worker 的提问、报告、升级 | `send`、`ask`、`reply` |
| Gate | `decision_gates` | 卡住任务的待决问题 | `gate-create`、`gate-resolve` |

协调者不是特殊进程。它就是当前这个 agent 会话，只因为执行了 `run-create` 才成为某个 Run 的 coordinator。worker 是另一个独立会话，有自己的上下文窗口，看不到协调者和你聊过什么。它的全部输入是 `worker-start` 注入的 brief，全部输出是 run 邮箱里的消息。

{{< fig "diagrams/01-control-data-plane.svg" "协调者只改 Orca 运行时里的账本，worker 在独立上下文里执行并通过 run 邮箱汇报，文件改动落在 Git worktree" >}}

分清两本账很重要。任务状态、依赖、报告在 SQLite 里；代码在 Git worktree 里。把任务标成 `completed` 不会替你提交任何文件，`git status` 干净也不代表任务完成了。

## 二、七步操作

### 第 1 步：登记仓库，开一个独立 worktree（5 分钟）

```bash
orca repo add --path /abs/path/orca-orchestration-demo --json
orca worktree create --repo id:<repoId> --name orchestration-demo --no-parent --json
```

`repo add` 只建立登记关系，不复制目录。`worktree create` 才会在 Orca 的工作区根目录下开一份新 checkout，并从仓库默认分支拉一条新分支。输出里的 `worktree.id` 是 `<repoId>::<绝对路径>`，后面启动 worker 时要用。

让 worker 在独立 worktree 里干活有两个好处：主检出保持干净；多个任务的文件改动互不覆盖。代价是收尾时要合并分支。任务之间如果文件完全不重叠，也可以共用一个 worktree，省掉合并。

### 第 2 步：建 Run（1 分钟）

```bash
orca orchestration run-create --environment local \
  --objective "在 orca-orchestration-demo 上演示 Run/Task DAG/并行 worker/依赖 join/验收"
```

返回 `run_dc90d75479ea` 这样的 ID。`--environment local` 把命令钉在本机 Orca，避免环境变量或配对码把它带到别的服务器。Run 会自动绑定当前会话，之后不带 `--run` 的命令都作用于它。要恢复旧 Run，用 `run-use --id <run_id>`。

### 第 3 步：把工作拆成 Task DAG（10 分钟）

Task 的 spec 要自包含。worker 看不到你的聊天，spec 缺什么它就会问什么，或者按自己的理解做错。一份能直接执行的 spec 包含五块：

1. **目标**：在哪个绝对路径、产出哪几个文件。
2. **契约**：函数签名、输入输出、排序规则、错误行为。
3. **边界**：只允许改哪些文件，不许碰哪些。
4. **验证**：跑哪条命令，什么算通过。
5. **汇报**：worker_done 的 body 里要带什么证据。

把 spec 写成文件，用 `--spec-file` 传入，避免 shell 引号把反引号和换行吃掉：

```bash
orca orchestration task-create --environment local --run <run_id> \
  --spec-file .orca-demo-specs/t1.md \
  --task-title "T1 changelog 分组模块" --display-name "T1 changelog" --json
```

有依赖的任务加 `--deps`，值是 task ID 的 JSON 数组：

```bash
orca orchestration task-create --environment local --run <run_id> \
  --spec-file .orca-demo-specs/t3.md \
  --task-title "T3 CLI 与集成测试" \
  --deps '["task_d01bf478f05d","task_b4c9d337865a"]' --json
```

建完用 `task-list --ready --brief` 看待办队列。没有依赖的任务直接是 `ready`；依赖没满足的是 `pending`。`--brief` 会带上依赖和标题，比看裸 ID 快。

### 第 4 步：并行起 worker（2 分钟）

```bash
orca orchestration worker-start --environment local --run <run_id> \
  --task task_d01bf478f05d \
  --worktree path:/Users/caizhensheng/orca/workspaces/orca-orchestration-demo/orchestration-demo \
  --agent dsh --json
```

独立任务要在同一条 shell 命令里一起拉起，否则容易变成串行：

```bash
( orca orchestration worker-start ... --task T1 ... > /tmp/w1.json ) &
( orca orchestration worker-start ... --task T2 ... > /tmp/w2.json ) &
wait
```

回执里有四个关键字段：`dispatchId`、`state`、`agent`、`workspace`。`state: ready` 表示 brief 已经投递、agent 已就绪，不代表任务完成。回执最后的 `next` 会写「Orca wakes you when workers report; end your turn when you're done」。照做：结束当前回合，等 Orca 唤醒。

`--worktree` 必须显式给。省略它时 worker 会落在协调者自己的 workspace，改错 checkout 是编排里最常见的事故。

### 第 5 步：接住提问与报告（分钟级到小时级）

worker 收到的 brief 长这样（截取关键行）：

```text
You are a dispatched worker.
Your coordinator's Orca session ID is: orca_session_id:8a98765d-...
Your task ID is: task_d01bf478f05d
Your Orca session ID is: orca_session_id:872a1b57-...
```

brief 还会给出三条命令：`ask` 问协调者、`send --type escalation` 报阻塞、`send --type worker_done` 收尾。`worker_done` 必须带 `--task-id`、`--dispatch-id` 和 `--outcome succeeded|failed`。`failed` 只表示它没法完成（比如没有仓库权限）；测试跑出 bug 但工作做完了，仍然是 `succeeded`，问题写在 body 里。

协调者这边不需要轮询。worker 的报告先落进 `messages`，Orca 再把消息投进 run 邮箱并唤醒协调者。醒来后（或主动跑一次 `check`）按顺序看三样：

```bash
orca orchestration task-list --environment local --run <run_id> --brief
orca orchestration worker-show --dispatch <dispatch_id> --json
orca orchestration worker-read --dispatch <dispatch_id> --json
```

`worker-show` 看进程与工作区，`worker-read` 读它最近的输出，`task-list` 看状态有没有从 `dispatched` 变成 `completed`。如果 worker 问了一个只有你能答的问题，用 `reply --id <message_id> --body "..."`；不要让它在本地弹一个你看不到的确认框。

### 第 6 步：依赖 join 与决策门（5 分钟）

T1、T2 都完成后，T3 的依赖满足，状态从 `pending` 变 `ready`。这时再跑一次 `task-list --ready`，起下一批。不要提前起 T3：它要 import 的两个模块还不存在，worker 只能猜。

需要人拍板的任务用 gate 卡住：

```bash
orca orchestration gate-create --environment local --task task_0cca91775a7c \
  --question "验收通过后是否直接发布 v2.0.0？" \
  --options '["发布","暂不发布"]' --json
```

创建 gate 后任务立刻变成 `blocked`，`worker-start` 不会启动它。`gate-list` 看所有待决门，`gate-resolve --id <gate_id> --resolution "发布"` 之后任务回到 `ready`。这次实跑里 T4 从建 Run 起就停在 `blocked`，一直到 T3 完成后才决议。

### 第 7 步：验收、合并、回收（5 分钟）

worker 报 `succeeded` 只代表它认为自己干完了，不代表代码对。协调者要自己做最后一遍：

1. 在 worker 的 worktree 里跑 spec 里指定的验证命令。
2. 读 `worker_done` 的 body；报告带 `files-modified` 时一并核对，确认没有越界改动。
3. 把分支合并回主检出，再跑一次全量测试。
4. 提交，写清这次编排的 Run ID 和任务 ID。

收尾时看 `worker-list`：已完成但还占着终端的 worker 会出现在 `reclaimable` 里，到 `autoReleaseAt` 自动释放。用户还要继续聊的才加 `--keep-open`；跑飞了用 `worker-stop`，它只发停止请求，不保证进程立刻退出。

## 三、背后原理

### 默认没有调度器，另有一个可选的 Coordinator

默认的 `worker-start` 路径里，Orca 运行时只做三件事：持久化状态、投递消息、在状态变化时唤醒相关会话。它不会自己挑 ready 的 Task 派出去，调度循环在协调者的上下文里：

```text
loop:
  tasks = task-list --ready
  for t in tasks: worker-start t
  wait for mail
  on worker_done: task-list --ready again
```

这个设计的好处是调度策略可以随任务变：这次是「两个并行 + 一个 join + 一个验收」，下次可以是「先调研再实现」「按文件分组并行」。坏处是协调者必须一直活着；它退出后任务不会自己继续跑，只能等下一次 `run-use` 恢复。

Orca 源码里另有一个可选的 Coordinator runner（`orchestration.run`，`src/main/runtime/orchestration/coordinator/coordinator.ts`）。Task 预建好后，它每 2 秒扫一次 ready，最多并发 4 个自动派发，处理 `worker_done`、escalation 和 gate，然后检查 DAG 是否收敛。两条路径共用同一套 `tasks`、`dispatch_contexts`、`messages`，区别只是谁在循环。它同样不拆任务：`decompose()` 目前是占位，Task 必须预建。

### 就绪是一个纯函数

Task 的状态是物化在表里的，不是每次查询现算。依赖满足时，运行时把 `pending` 改成 `ready`；gate 创建时改成 `blocked`；gate 决议后改回 `ready`。可以把它写成一行：

```text
ready(t) = t.status == pending
        and all(dep.status == completed for dep in t.deps)
        and no pending gate on t
```

`deps` 是任务行里的 JSON 数组，运行时在依赖任务完成时检查所有下游。这解释了两件事：为什么修改依赖要新建任务而不是直接改数组；为什么一个任务 `failed` 后，下游会一直停在 `pending`，直到你重试成功或把它标成 `completed`。

### Dispatch 把任务翻译成一次进程启动

`worker-start` 做四件事：写 dispatch 上下文（task、run、worktree）、启动一个 agent 会话、把 brief 注入它的第一轮输入、等 agent 报告就绪。`worker_dispatches` 里的状态和 Task 状态是两套：

- Task 看的是工作有没有完成：`pending → ready → dispatched → completed/failed/blocked`。
- Dispatch 看的是进程有没有起来、有没有退出：`starting → ready → succeeded/failed`，停止路径是 `stopping → stopped`，无法证实退出时记 `abandoned`。

分开记账的原因很实际：一个 Task 已经 `completed`，它的终端可能还没释放；一个 Dispatch `failed`，Task 可能已经进入重试。把它们合成一个状态，排障时就分不清是「活没干完」还是「进程没起来」。

{{< fig "diagrams/02-task-state.svg" "Task 状态由报告驱动，Dispatch 状态由进程驱动，失败重试与停止/放弃走不同分支" >}}

### 消息先落库，再唤醒

worker 的 `worker_done` 不是直接写进协调者的终端。它先写 `messages`，再由投递表 `deliveries` 记录「这条消息该唤醒谁、有没有确认」。协调者正在跑一个长回合时，消息排队，不会丢；协调者重启后，未读消息还在。这就是为什么编排里禁止轮询和读终端：邮箱是耐久的，终端屏幕不是。

### 隔离边界与故障处理

worker 之间默认共享不了上下文，也共享不了对话历史。它们能共享的只有 worktree 里的文件和 run 邮箱。两个 worker 同时改同一个文件，后写的覆盖先写的，Orca 不会替你合并。文件会重叠时，给每个任务开独立 worktree，收尾时按顺序合并。

启动失败、agent 崩溃、报告丢失分别走不同路径：启动失败把 Dispatch 记 `failed`，Task 进入重试；agent 中途退出而没有 `worker_done` 会触发 escalation，协调者看到的是 `stopReason`；连续失败到阈值后任务进入 `circuit_broken`，避免无限重试烧 token。

## 四、交互时序

把上面的步骤压成一条时间线，只有四个阶段：准备、并行执行、依赖 join、收尾验收。

{{< fig "diagrams/03-sequence.svg" "一次编排从 run-create 到验收的调用与唤醒顺序，协调者在每次唤醒后只查 ready 列表并起下一批" >}}

图里有一条容易忽略的规则：协调者被唤醒后不要接着上一个任务的上下文往下写，而是重新查 `task-list --ready`。worker 的报告可能带来新信息（某个任务失败、某个依赖被 gate 卡住），按旧计划直接起下一批会踩空。

## 五、本次实跑记录

这次演示的 DAG 是「两个模块并行 → CLI 集成 → 独立验收」，验收前加了一个发布决策门。

{{< fig "diagrams/04-task-dag.svg" "四个任务组成两路并行再汇合的 DAG，T4 验收被发布决策门挡住直到人工决议" >}}

| Task | 依赖 | 内容 | Dispatch（agent） | 起止 | 结果 |
|---|---|---|---|---|---|
| T1 | 无 | changelog 分组模块 | `ctx_e400f5cdda3c`（antigravity） | 18:22:46–18:24:11 | completed，单测 5/5 |
| T2 | 无 | semver 版本推断 | `ctx_d52858c4b501`（antigravity） | 18:22:52–18:23:51 | completed，单测 9/9 |
| T3 | T1、T2 | CLI 与集成测试 | `ctx_c8cfbf9dca22`（antigravity） | 18:24:43–18:25:54 | completed，全量 19/19 |
| T4 | T3 + gate | 独立验收 | `ctx_2e90dbf14bb0`（dsh，`deepseek-v4-flash`） | 18:27:21–18:27:52 | completed，报告通过 |

Run 是 `run_dc90d75479ea`，2026-12-10 18:18:48 创建，18:27:52 最后一个任务完成，全程 9 分 04 秒。T2 先完成，T1 后完成，两者相差 20 秒；T3 的依赖在 18:24:11 全部满足，18:24:43 起 worker。T4 在 18:26:10 起第一个 worker，18:27:52 交报告。

最终验证不是看 worker 的自我报告，而是在 worktree 里自己跑：

```text
$ node --test
ℹ tests 19
ℹ suites 3
ℹ pass 19
ℹ fail 0

$ node src/cli.mjs --version
2.0.0

$ node src/cli.mjs
# Release 2.0.0

## 新功能
- **api**: add idempotency key to refund endpoint
- **api**: support partial refunds
- **ui**: show invoice status badge
```

T4 的报告在 `orchestration/REPORT.md`，结论是「通过」，同时留下两条真实风险：breaking 条目在渲染结果里没有视觉标记；组内排序是 UTF-16 代码单元比较，不是 locale-aware。两条都不在契约里，所以不影响验收，但都能被后续任务接着修。

### 实跑里踩到的两次故障

第一次：18:18:58 用默认模型启动的两名 dsh worker，3 分钟后都以 `failed` 结束。`worker-read` 的第一轮输出是：

```text
llm-deepseek: no API key for provider route "deepseek-official";
store DEEPSEEK_API_KEY through the credentials service ...
```

`worker-show` 的 `lastError` 写的是 `The worker's chat was closed in Orca`。run 邮箱里多了两条 escalation：`Worker stopped on an error without reporting` 和 `Worker lost without reporting`。两个任务没有卡在 `dispatched`，而是回到 `ready`，可以直接重试。`worker-release` 释放两个失败终端后，换 antigravity 重起，2 分钟内完成。

后来 T4 用 dsh 重试时，显式传了 `--model deepseek-v4-flash`，31 秒跑完。两次都用 dsh，差别只有模型参数：默认模型在 worker 环境里解析到一条没有凭据的 provider route；显式给 plain model id 后没有再报同样的错。所以 `worker-start` 返回 `state: ready` 只代表 brief 投递和进程就绪，第一次用某个 agent 时，先读一轮 `worker-read` 再离开。

第二次：18:26:10 给 T4 起的 antigravity worker 碰到用量上限，transcript 里只有一句 `Antigravity hit its usage limit.`。`worker-stop` 之后任务回到了 `blocked`（gate 历史还在），用 `task-update --status ready` 拉回 ready，再换 dsh。T4 也换了一次 agent；四个任务里只有 T3 是一次跑成的。

产物在 `/Users/caizhensheng/orca/workspaces/lamprey/orca-orchestration-demo`：`src/` 三个模块、`test/` 三个测试文件、`orchestration/REPORT.md`，以及记录 Run / Task / Dispatch 对应关系的 `orchestration/run.json`。

## 六、命令速查

| 目的 | 命令 |
|---|---|
| 登记仓库 | `orca repo add --path <abs> --json` |
| 开 worktree | `orca worktree create --repo id:<id> --name <n> --no-parent --json` |
| 建 Run | `orca orchestration run-create --environment local --objective "<goal>"` |
| 建 Task | `orca orchestration task-create --run <id> --spec-file <f> --task-title "<t>" --deps '["<id>"]'` |
| 看待办 | `orca orchestration task-list --run <id> --ready --brief` |
| 起 worker | `orca orchestration worker-start --run <id> --task <id> --worktree path:<abs> --agent dsh --json` |
| 看 worker | `orca orchestration worker-show --dispatch <id> --json` |
| 读输出 | `orca orchestration worker-read --dispatch <id> --json` |
| 建 gate | `orca orchestration gate-create --task <id> --question "<q>" --options '["a","b"]'` |
| 决议 gate | `orca orchestration gate-resolve --id <gate_id> --resolution "<r>"` |
| 改任务状态 | `orca orchestration task-update --id <task_id> --status completed --result "<r>"` |
| 停止 worker | `orca orchestration worker-stop --dispatch <id>` |

## 七、五个常见坑

1. **spec 不自包含。** worker 看不到你的聊天，也看不到别的任务的报告。路径、契约、验证命令、允许改的文件，四样缺一不可。缺了它要么问，要么猜，两种都慢。
2. **两个 worker 改同一个文件。** 没有冲突检测，后写的直接覆盖。要么拆文件，要么给每个任务开独立 worktree，收尾按顺序合并。
3. **把 `worker_done failed` 当成业务失败。** 它只表示 worker 没法完成这次工作。测试发现 bug、评审不通过但报告写完了，都是 `succeeded`，问题写进 body。
4. **轮询或读终端等结果。** 结果会以邮件唤醒你，`worker-read` 也能读历史输出。自己写 `while` 循环既费 token，又会和投递机制打架。
5. **忘了 `--worktree`。** worker 会落在协调者的 workspace，改的文件可能根本不是你要的那份 checkout。每次启动都显式传绝对路径，别依赖默认值。

## 八、源码解析：从 task-create 到 worker_done

源码按 Orca `v1.4.304`（tag `v1.4.304`，commit `4bc25c26`）核对，编排 schema 版本 `55`。根目录是 `src/main/runtime/orchestration/`，下面只挑和 DAG、派发、汇报直接相关的路径。

{{< fig "diagrams/05-source-call-path.svg" "两种协调入口共用 tasks、dispatch_contexts 与 mailbox；内置 Coordinator 只是把建任务、派发、收报告放进每 2 秒的轮询" >}}

### 8.1 `decompose()` 是占位，DAG 必须预建

`coordinator.ts` 的 `decompose()` 不是自然语言拆解器，它只数一遍任务：

```ts
// src/main/runtime/orchestration/coordinator/coordinator.ts:150
// Tasks must be pre-created until decomposition is implemented.
private async decompose(): Promise<void> {
  const total = totalTaskCount(this.db.countTasksByStatus())
  if (total === 0) {
    throw new Error(
      'No tasks found. Create tasks with orchestration.taskCreate before running the coordinator.'
    )
  }
}
```

这行注释和报错说明：Orca 内置的 Coordinator 不负责规划。Task 为 0 时它直接拒绝启动。所谓「告诉它流程就自动生成 DAG」，实际是协调者 agent 读你的描述后调用 `orchestration.taskCreate`，把 Task 写进表，再启动这个 Coordinator 或手动 `worker-start`。规划在 agent 的上下文里，不在这个类里。

### 8.2 初始状态由一条 SQL 决定

`createTask()` 不先写 `pending` 再异步改状态，它在 INSERT 里直接算：

```sql
-- src/main/runtime/orchestration/db/tasks/task-store.ts:64
CASE WHEN EXISTS (
  SELECT 1 FROM json_each(?) requested
  LEFT JOIN tasks dependency ON dependency.id = requested.value
  WHERE dependency.id IS NULL
     OR dependency.run_id <> ?
     OR dependency.status <> 'completed'
) THEN 'pending' ELSE 'ready' END
```

三种情况会落到 `pending`：依赖 ID 不存在、依赖不在同一个 Run、依赖还没 `completed`。否则一步到位 `ready`。`deps` 是 `tasks` 表里的 JSON 数组，用 SQLite 的 `json_each` 展开；插入前 JS 还会再校验每个依赖属于同一个 Run。

### 8.3 完成一个任务，在同一事务里推进下游

`updateTaskStatus()` 在把任务标成 `completed` 后调用 `promoteReadyTasks()`，后者只扫 `pending` 任务，找出 deps 里包含刚完成任务的候选：

```ts
// src/main/runtime/orchestration/db/tasks/task-store.ts:221
if (!deps.includes(completedTaskId)) continue
const allDepsCompleted = deps.every((depId) => this.getTask(depId)?.status === 'completed')
if (allDepsCompleted) {
  transitionLifecycleWithDb(this.db, {
    entity: 'task', id: task.id, from: 'pending', to: 'ready'
  })
}
```

关键是它在完成事务内部执行，所以「任务完成」和「下游变 ready」要么一起提交，要么一起回滚。不会出现任务已完成、下游还停在 pending 的中间态。这也解释了为什么不需要一个定时扫描 DAG 的调度器：依赖推进是完成事件的副作用。

### 8.4 dispatch 把 Task 变成一次终端输入

`dispatchTaskToWorker()` 先做 stale-base 检查，再写 dispatch 上下文、拼 preamble、发给目标终端：

```ts
// src/main/runtime/orchestration/coordinator/dispatch/coordinator-task-dispatch.ts:94
const dispatch = db.createDispatchContext({
  taskId: task.id,
  assigneeHandle: targetHandle,
  creator: { kind: 'system' },
  maxDepth: params.nestedWorkerMaxDepth
})
const preamble = buildDispatchPreamble({
  taskId: task.id, dispatchId: dispatch.id, taskSpec: strippedSpec,
  coordinatorHandle: params.coordinatorHandle, workerHandle: targetHandle
})
await sendAgentTurn({
  kind: 'terminal', runtime, handle: targetHandle,
  turn: { purpose: 'dispatch-preamble', body: preamble, operationId: dispatch.id }
})
```

`dispatch.id` 同时是消息的 `operationId`，worker 的 `worker_done` 必须带它回来。注释写得很直白：Dispatch ID 用来在同一个 Task 的多次重试之间隔离完成权限。Task ID 不够，因为重试会换 Dispatch。

### 8.5 `worker_done` 至少要过三道校验

```ts
// src/main/runtime/orchestration/workers/lifecycle/lifecycle-reconciliation.ts:240
if (dispatch.task_id !== taskId) reject('task_dispatch_mismatch')
if (!hasLifecycleAuthority(dispatch, msg)) reject('sender_not_assignee')
const settlement = db.settleWorkerReport({
  taskId, dispatchId, outcome, result, observation: workerReportObservation(msg)
})
```

第一道确认 Dispatch 确实属于这个 Task；第二道确认发送者是当初派发的 pane 或 handle，别的 worker 不能替它交卷；第三道才把报告写进 `tasks.result` 和 `worker_dispatches`。`result` 不是纯文本，是一段带 `provenance: 'worker_report'`、`outcome`、`filesModified`、`completedAt` 的 JSON，后面查账能分清这是 worker 报的还是人改的。

### 8.6 普通失败回 ready，连续 3 次才熔断

```ts
// src/main/runtime/orchestration/db/dispatch-context/dispatch-completion.ts:151
const nextStatus =
  before.failure_count + 1 >= DISPATCH_CIRCUIT_BREAK_FAILURES ? 'circuit_broken' : 'failed'
// ...
const taskStatus: TaskStatus = ctx.status === 'circuit_broken' ? 'failed' : 'ready'
```

`DISPATCH_CIRCUIT_BREAK_FAILURES` 的值是 3。前两次失败把 Dispatch 记 `failed`、Task 拉回 `ready`，下次 tick 还能重试；第三次记 `circuit_broken`，Task 变 `failed`，避免无限重试烧 token。这解释了实跑里两个 dsh worker 失败后任务为什么直接回到 `ready`，而不是卡在 `dispatched`。

### 8.7 收敛判定：有活跃任务就不算完

```ts
// src/main/runtime/orchestration/coordinator/coordinator-dag-convergence.ts
const active = counts.ready + counts.dispatched + counts.pending
if (active === 0 && counts.blocked === 0) return 'all-done'
if (active === 0 && counts.blocked > 0) {
  onLog(`Stuck: ${counts.blocked} tasks blocked with no active tasks. Resolve decision gates to continue.`)
}
```

只要还有 `pending`、`ready`、`dispatched` 就不收敛；全停但只剩 `blocked` 会明确打「Stuck」日志，提示去解 gate。Coordinator 收尾时再看一遍计数：任何未完成状态都会把整次 Run 标成 `failed`，不会把半成品静默标成功。

### 8.8 源码地图

| 文件 | 职责 |
|---|---|
| `coordinator/coordinator.ts` | 内置 Coordinator：2 秒 tick、并发 4、收报告、收敛 |
| `coordinator/dispatch/coordinator-task-dispatch.ts` | stale-base 检查、写 dispatch 上下文、发 preamble |
| `db/tasks/task-store.ts` | 建 Task 的初始状态 SQL、完成后的下游推进 |
| `db/lifecycle-transition.ts` | 三套状态机的合法边：Task、Dispatch、Worker |
| `workers/lifecycle/lifecycle-reconciliation.ts` | `worker_done` 的 task/dispatch/发送者校验与结算 |
| `db/dispatch-context/dispatch-completion.ts` | 失败计数、3 次熔断、Task 回 ready/failed |
| `db/messages/role-mailbox-delivery.ts` | 取信批次、`deliveries` 回执、`consumer_generation` 隔离 |
| `db/schema/create-graph-tables-sql.ts` | `tasks`、`dispatch_contexts` 等表定义，schema v55 |

这套实现的关键取舍是：状态全部落在 SQLite，函数只做「读当前状态 → 校验 → 写下一状态」，没有内存里的调度队列。进程重启后，Coordinator 重新 tick 就能接着跑；worker 重试也不会误用上一次的完成权限。
