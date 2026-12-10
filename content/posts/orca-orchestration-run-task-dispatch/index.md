---
title: "Orca 编排实操：四任务发布流水线，35 分钟可复现"
date: 2026-12-10T18:30:00+08:00
summary: "一条可复现的 Orca 编排流水线：4 个 Task，T1/T2 在独立 worktree 并行，T3 等合并后集成，T4 独立验收。含逐步命令、真实输出、三张示意图、失败处理和 Demo 仓库。"
tags:
  - agent
  - multi-agent
  - planning
  - concurrency
---

下面这条链路在本机跑通了一次四任务编排：两个实现任务并行，一个集成任务等它们合并，一个验收任务独立复查。最终 21 个测试通过，CLI 输出 `2.0.0`。文中的 ID 来自这次实跑，你新建的 Run 和 Task 会是另一组 ID，步骤按变量替换即可。

对象模型、决策门和消息投递的完整讲解见[《用 Orca 编排 Agent 任务：Run、Task DAG 与 worker 全流程》](/posts/orca-agent-orchestration-tutorial.html)。本文是可复现的操作手册，命令按顺序贴，起始文件在附录。

## 一、跑完的盘子

| 对象 | ID | 结果 |
|---|---|---|
| Run | `run_63b28471eb4f` | 4 个 Task，全部完成 |
| T1 changelog | `task_f0a775acd32f` | 7 个测试通过，`src/changelog.mjs` |
| T2 semver | `task_2a1be65528eb` | 10 个测试通过，`src/semver.mjs` |
| T3 CLI 集成 | `task_316957d3ae0a` | 依赖 T1、T2，全量 21 个测试通过 |
| T4 独立验收 | `task_f752f9dea652` | 只写 `orchestration/REPORT.md` |

`task-list --brief` 的实际输出：

```text
runId=run_63b28471eb4f
id=task_f0a775acd32f status=completed title="T1 changelog 分组模块"
id=task_2a1be65528eb status=completed title="T2 semver 版本推演模块"
id=task_316957d3ae0a status=completed title="T3 CLI 集成" deps="[\"task_f0a775acd32f\",\"task_2a1be65528eb\"]"
id=task_f752f9dea652 status=completed title="T4 独立验收" deps="[\"task_316957d3ae0a\"]"
```

最终代码树有六个源文件：两个模块、一个 CLI、三个测试文件，加上 `data/changes.json` 和任务书。项目很小，拆任务、并行、等依赖、验收这四类动作都能在一条命令链里验证。

## 二、四个对象

这四层对象的生命周期不同。混在一起，排障时就分不清是活没干完，还是进程没起来。

| 对象 | 是什么 | 谁创建 | 生命周期 | 挂了怎么办 |
|---|---|---|---|---|
| Run | 命名空间 + 收件箱 | `run-create` | 跨多个 Task，长期存在 | 换新 Run，旧记录保留 |
| Task | 一段规格文本 + 依赖 | `task-create` | `pending → ready → dispatched → completed` | 改 spec 或重试，任务书不丢 |
| Dispatch | 某个 Task 的一次执行 | `worker-start` | `ready → working → done / failed / stopped` | 重试产生新 Dispatch |
| Worker | 跑 agent 的终端 + worktree | `worker-start` 顺带拉起 | 跟 Dispatch 绑定 | 停掉，换 agent 或换 worktree |

Run 本身不调度。`run-create` 只建一个带收件箱的命名空间，不会启动任何进程。真正让事情发生的是 `worker-start`：它把一个 `ready` 的 Task 派发成一次 Dispatch，再在独立 worktree 里拉起 agent。

Task 也不是进程。它是一份写给 worker 的任务书，加上 `deps` 数组。同一个 Task 可以执行多次，每次都是新的 Dispatch，旧记录不覆盖。

{{< fig "diagrams/fig1-objects.svg" "协调者只持有 Run 与 Task，真正干活的是 Dispatch 拉起的 worker，结果通过 worker_done 邮件回流" >}}

图里有一处容易看反：箭头从 Task 指向 Dispatch，但 Dispatch 不属于 Task 的文件。它属于一次执行。T1 的 Dispatch 完成后 Task 变 `completed`；结果不合格，协调者可以再派一次，产生第二个 Dispatch，Task 还是同一个。

## 三、背后原理

### 3.1 控制面和执行面分开

协调者的上下文里只有任务列表、依赖和邮件。worker 的上下文里只有任务书和它自己的 worktree。两边不共享聊天记录。

这个隔离带来两个直接后果。任务书必须自包含，worker 不知道你之前在对话里说过什么；协调者不用读实现细节，它只看 `worker_done` 里的结论和证据。上下文成本摊到每个 worker 身上，协调者的窗口不会被四个任务的源码撑爆。

代价是任务书要写细。少写一句「只允许改这两个文件」，合并时就会多出意外改动。

### 3.2 worktree 隔离与文件所有权

每个 `new-top-level` worker 拿到一份独立 checkout，分支名默认是 `<git 用户名>/<--name>`。T1 在 `t1-changelog` 里改 `src/changelog.mjs`，T2 在 `t2-semver` 里改 `src/semver.mjs`，物理上碰不到对方。

文件所有权是配合隔离用的软约束。任务书写死「只允许改 `src/changelog.mjs` 和 `test/changelog.test.mjs`」，worker 就不会去动 `package.json`。两个并行任务如果必须改同一个文件，正确做法是把它们合成一个 Task，或者加依赖串行，而不是指望 git 自动合并。

协调者负责提交和合并。worker 不碰 git，历史由一个人写，避免两个分支同时 commit 的竞态。

### 3.3 依赖决定启动时机

`deps` 里的 Task 全部 `completed` 之前，下游一直是 `pending`。T3 建出来时就是 `pending`，T1、T2 完成后它自动变 `ready`，这时 `worker-start` 才有意义。

新 worktree 默认从仓库默认分支的当前 HEAD 拉出，所以合并完 T1、T2 再启动 T3，T3 就能直接 import 两个新模块。要换基线，显式传 `--base-branch <ref>`。

### 3.4 邮件与唤醒，替代轮询

worker 干完活，发一条 `worker_done`。消息进 Run 的收件箱，也进协调者的邮箱。Orca 唤醒协调者，把消息投递过来。

协调者不该写 `while true; sleep 10` 去查状态。需要阻塞时用 `check --wait`，平时靠唤醒。worker 之间也不通过终端互相喊话，跨 worker 的通信一律走 `send`，这样消息可审计、可回复、可挂起等人决策。

### 3.5 Task 与 Dispatch 分开记状态

{{< fig "diagrams/fig3-state.svg" "Task 与 Dispatch 各自有状态机，Dispatch 失败或停止不会自动改写 Task 的状态" >}}

图里最值得记的一条：Dispatch 失败、被 `worker-stop`、或者 agent 额度耗尽，Task 仍然是 `dispatched`。系统不会替你判断「这个任务算不算失败」，重试还是收尾由协调者决定。

这也是 Task 和 Dispatch 要分开的原因。执行环境挂了，换一个 worker 重跑就行；任务本身的目标、约束、验收标准都没变，没必要重写。

### 3.6 并发有上限

本机这次同时跑两个 worker，加上协调者一共三个 agent 会话。经验上同时活跃的 worker 控制在 4 个以内：每个都要占一份上下文、一个终端、一份 worktree，合并成本随分支数上升。

任务拆到「一个人半天能做完」的粒度就够。再细，任务书和合并的开销会超过实现本身。

## 四、操作手册：35 分钟跑通

### 第 0 步：准备仓库和发令终端（5 分钟）

需要 Orca 1.4.304 以上、`orca` CLI 在 PATH 上、已安装 `dsh` agent、Node 20 以上、git，并且 git 的 `user.name` 已配置（分支前缀会用到）。

建一个空仓库，把附录 A、B 的文件放进去，再补四份任务书（照第 2 步的 T1 模板写）：

```bash
mkdir -p ~/workspace/orca-orchestration-demo
cd ~/workspace/orca-orchestration-demo
git init -b main
# 写入附录 A 的 package.json、data/changes.json，附录 B 的 orchestration/tasks.md
git add -A
git commit -m "chore: 初始化 Orca 编排演示项目"

orca repo add --path "$PWD" --kind git --json
```

返回里取 `repo.id`，存成变量，本机是 `faf99465-4eb1-4712-af58-bb89af299d05`：

```bash
export REPO=faf99465-4eb1-4712-af58-bb89af299d05
```

CLI 需要一个「发令终端」来确定邮件归属。在 Orca 终端里跑，`ORCA_TERMINAL_HANDLE` 自动存在；在外部 shell 里跑，先建一个专用终端：

```bash
orca terminal create --worktree "path:$PWD" --title ORCH-RUNNER --json
# handle: term_bc67ee28-3b26-4bc5-a77c-513a5ffd32b1

export FROM=term_bc67ee28-3b26-4bc5-a77c-513a5ffd32b1
```

不传 `--from` 会直接报错，错误原文在第六节。

### 第 1 步：建 Run（1 分钟）

```bash
orca orchestration run-create --from "$FROM" \
  --objective "演示 T1/T2 并行、T3 依赖合并、T4 独立验收" --json
```

返回：

```json
{"ok":true,"result":{"runId":"run_63b28471eb4f","objective":"演示 T1/T2 并行、T3 依赖合并、T4 独立验收"}}
```

把 `runId` 存下来，后面用 `$RUN` 指代：

```bash
export RUN=run_63b28471eb4f
```

Run 不会启动任何东西，这一步只建命名空间。

### 第 2 步：写任务书（10 分钟）

一份能用的任务书有六块：

1. 目标：可验收的产物，不是「优化一下」。
2. 可改文件白名单：精确到路径。
3. 接口契约：从 `tasks.md` 引用，别在任务书里复制一份会漂移的。
4. 约束：语言、依赖、是否允许提交 git、是否允许起子 agent。
5. 验收命令与证据：跑什么、贴什么输出。
6. 失败时怎么回报：`worker_done` 里写清哪条判据没过。

T1 的任务书节选：

```text
在**当前工作目录**（Orca 为本次 dispatch 新建的 worktree）内实现发布说明分组模块。
仓库根目录有 `orchestration/tasks.md`，其中的「模块契约」是本任务的唯一接口标准。

## 目标
1. 新建 `src/changelog.mjs`，导出 groupChanges(changes) 与 renderMarkdown(groups)。
2. 新建 `test/changelog.test.mjs`，覆盖正常分组、组内排序、未知 type、空组。

## 约束
- 只允许修改 `src/changelog.mjs` 与 `test/changelog.test.mjs`。
- 纯 ESM，零第三方依赖。不要提交 git，不要启动子 agent。

## 验收证据
运行 `node --test test/changelog.test.mjs`，在 worker_done 的 body 里贴出真实输出。
```

「当前工作目录」这个写法是刻意的。worker 的 checkout 路径由 Orca 分配，任务书里写死绝对路径，换一台机器就失效。

任务书存进仓库：`orchestration/specs/t1-changelog.md`。和代码一起版本化，出了问题能 diff，worker 的 worktree 里也能看到。T2、T3、T4 各一份，T3 的契约多写一条「已包含 T1/T2 合并后的模块」，T4 写「只读验收，只允许写 REPORT.md」。四份写完一起提交。

### 第 3 步：建 Task 和依赖（3 分钟）

```bash
orca orchestration task-create --from "$FROM" --run "$RUN" \
  --task-title "T1 changelog 分组模块" \
  --spec-file orchestration/specs/t1-changelog.md --json
# taskId=task_f0a775acd32f status=ready

orca orchestration task-create --from "$FROM" --run "$RUN" \
  --task-title "T2 semver 版本推演模块" \
  --spec-file orchestration/specs/t2-semver.md --json
# taskId=task_2a1be65528eb status=ready
```

把两个 taskId 存成 `$T1`、`$T2`。T3 带两个依赖，`--deps` 是 JSON 数组：

```bash
orca orchestration task-create --from "$FROM" --run "$RUN" \
  --task-title "T3 CLI 集成" \
  --deps "[\"$T1\",\"$T2\"]" \
  --spec-file orchestration/specs/t3-cli.md --json
# taskId=task_316957d3ae0a status=pending
```

T4 依赖 T3：

```bash
orca orchestration task-create --from "$FROM" --run "$RUN" \
  --task-title "T4 独立验收" \
  --deps "[\"$T3\"]" \
  --spec-file orchestration/specs/t4-acceptance.md --json
# taskId=task_f752f9dea652 status=pending
```

把四个 taskId 分别存成 `$T1`、`$T2`、`$T3`、`$T4`。

T1、T2 没有依赖，建完就是 `ready`；T3 是 `pending`，这是依赖在起作用。

### 第 4 步：并行启动 T1、T2（2 分钟）

两条 `worker-start` 放在同一个 shell 里后台跑：

```bash
orca orchestration worker-start --from "$FROM" \
  --task "$T1" \
  --worktree new-top-level --repo "id:$REPO" \
  --agent dsh --name t1-changelog --json &

orca orchestration worker-start --from "$FROM" \
  --task "$T2" \
  --worktree new-top-level --repo "id:$REPO" \
  --agent dsh --name t2-semver --json &

wait
```

T1 的启动回执：

```json
{"ok":true,"result":{
  "dispatchId":"ctx_c8be5aeb0335",
  "taskId":"task_f0a775acd32f",
  "runId":"run_63b28471eb4f",
  "state":"ready",
  "agent":"dsh",
  "mode":"structured",
  "terminal":"structworker_25988d28-e909-4f59-8e07-9b2b0a633c32",
  "workspace":"faf99465-…::/Users/caizhensheng/orca/workspaces/orca-orchestration-demo/t1-changelog",
  "keptOpen":true
}}
```

回执里五个字段最有用：

- `dispatchId`：这次执行的 ID，后面读输出、停止、重试都用它。
- `workspace`：`<repo.id>::<绝对路径>`。冒号后面才是真正的 checkout。
- `mode: structured`：dsh 用结构化模式跑，结果通过 `worker_done` 邮件回传，不靠解析终端文本。
- `keptOpen`：新 worktree 默认保留，验收完要 `worker-release` 释放。
- `state: ready`：只说明 Dispatch 已建立，不代表任务完成。

`new-top-level` 必须配 `--repo`。不写 `--repo`，Orca 不知道在哪个仓库开 worktree。

两条命令各自等 worker 就绪后返回，放同一条 shell 后台并行，启动等待重叠。不放后台也能跑，只是第二个要等第一个就绪。

### 第 5 步：收回报并合并（5 分钟）

`check` 读当前终端的邮箱：

```bash
orca orchestration check --terminal "$FROM" --unread --json
```

两封回报的核心内容：

```text
T1 changelog 完成：7/7 测试通过
新建 src/changelog.mjs 与 test/changelog.test.mjs……tests 7、pass 7、fail 0。

T2 semver 完成：node --test 10/10 通过
新建 src/semver.mjs……tests 10 / pass 10 / fail 0，duration_ms 73.206917。
```

worker 不提交 git。协调者进各自 worktree 提交，再回主仓库合并。分支名的前缀是你的 git 用户名，本机是 `caizhensheng`：

```bash
cd ~/orca/workspaces/orca-orchestration-demo/t1-changelog
git add src test
git commit -m "feat(changelog): 分组与 Markdown 渲染 (T1)"

cd ~/workspace/orca-orchestration-demo
git merge --no-ff caizhensheng/t1-changelog -m "merge: T1 changelog"
```

T2 同样处理。合并后跑全量测试，17 个通过。

合并顺序不影响结果，因为两个任务改的是不同文件。如果出现冲突，先别解，回去检查文件所有权是不是写漏了。

### 第 6 步：启动 T3（2 分钟）

T1、T2 都 `completed` 后，T3 自动从 `pending` 变 `ready`。启动：

```bash
orca orchestration worker-start --from "$FROM" \
  --task "$T3" \
  --worktree new-top-level --repo "id:$REPO" \
  --agent dsh --name t3-cli --json
# dispatchId: ctx_03e65df8e1c4
```

T3 的 worktree 从合并后的 main 拉出，能同时 import 两个模块。它实现 `src/cli.mjs` 和 `test/integration.test.mjs`（4 个用例），跑全量测试，21 个通过。7 + 10 + 4 = 21，差数就在这里。

### 第 7 步：T4 独立验收（5 分钟）

```bash
orca orchestration worker-start --from "$FROM" \
  --task "$T4" \
  --worktree new-top-level --repo "id:$REPO" \
  --agent dsh --name t4-acceptance --json
# dispatchId: ctx_fd6d8b9271c0
```

T4 的任务书只允许写 `orchestration/REPORT.md`，不许改 `src/` 和 `test/`。它跑一遍 CLI、核对契约、把真实输出贴进报告。T4 不改实现，报告里的结论来自实际执行，不是复述前面的 worker。

报告也在 worktree 里，同样要提交再合并：

```bash
cd ~/orca/workspaces/orca-orchestration-demo/t4-acceptance
git add orchestration/REPORT.md
git commit -m "docs(acceptance): T4 独立验收报告"

cd ~/workspace/orca-orchestration-demo
git merge --no-ff caizhensheng/t4-acceptance -m "merge: T4 验收"
```

### 第 8 步：收尾（2 分钟）

`run-show` 和 `task-list` 只把 JSON 打到屏幕，不会替你写文件。`orchestration/run.json` 是手工整理的归档，记录每个 Task 对应的 Dispatch、分支、提交和消息 ID：

```bash
orca orchestration run-show --id "$RUN" --json
orca orchestration task-list --run "$RUN" --full --json
```

把结果按 `orchestration/run.json` 的格式整理（Demo 仓库里有现成的一份），再更新 README 的运行记录，一起提交。

最后释放保活的 worker。`new-top-level` 默认 `keptOpen: true`，不释放会一直占着终端：

```bash
for d in ctx_c8be5aeb0335 ctx_34c553b3b65d ctx_03e65df8e1c4 ctx_fd6d8b9271c0; do
  orca orchestration worker-release --dispatch "$d"
done
```

四个都要释放。保留记录，别删 Run；下次排障时，这些 ID 是唯一能还原现场的东西。

九个步骤合计约 35 分钟：建 Run 1、任务书 10、建对象 3、启动 2、合并 5、集成 2、验收 5、收尾 2、准备 5。

## 五、时序：一次完整往返

{{< fig "diagrams/fig2-sequence.svg" "协调者发令、两个 worker 并行、邮件唤醒、合并后再派发集成与验收，形成一条闭环" >}}

三个容易忽略的点：

`worker-start` 在 worker 真正干完之前就返回。回执里的 `state: ready` 只说明 Dispatch 已建立，不代表任务完成。别拿它当结果。

唤醒由邮件触发。T1、T2 各自发 `worker_done`，Orca 把两封一起投给协调者，协调者才继续。没有轮询，也没有 sleep。

合并是协调者的动作，不是 Orca 的。Orca 只负责把 worker 和 worktree 管好，git 历史仍然由人（或主 agent）决定。

## 六、失败处理：三个真实故障

**1. 没有发令终端**

在外部 shell 直接跑 `run-create`：

```text
no_active_sender_terminal: Could not determine the calling terminal for this orchestration command.
Pass --from with your own terminal's handle — another pane's handle would act on its mailbox —
or run the command inside a live Orca terminal with ORCA_TERMINAL_HANDLE set.
```

两个解法：在 Orca 终端里跑，或者 `orca terminal create` 建专用终端后传 `--from`。别随便借别人的 handle，邮件会进错邮箱。

**2. agent 额度耗尽**

另一轮演示用 `antigravity` 跑 T4，回执正常，但 worker 很快报：

```text
Antigravity hit its usage limit. Resets in 90h11m50s.
```

处理顺序：`worker-stop --dispatch <id>` 停掉；Task 仍是 `dispatched`；换 `dsh` 重新 `worker-start`，或者用 `--retry-of <dispatch>` 在原 workspace 重试。不要等额度恢复，也不要反复重启同一个 agent。

**3. worker 完成了但没发邮件**

`task-list` 显示 `dispatched`，worktree 里文件却已经写完。先用 `worker-read --dispatch <id> --source transcript` 看它最后说了什么。常见原因是 agent 把结果打在了终端里，没走 `worker_done`。这时可以 `send` 提醒它补发，或者直接停掉，由协调者接管提交。

## 七、Demo 项目

仓库在 `~/workspace/orca-orchestration-demo`，未推远端。结构：

```text
.
├── data/changes.json
├── orchestration/
│   ├── specs/            # 四份任务书
│   ├── tasks.md          # DAG 与模块契约
│   ├── run.json          # Run / Task / Dispatch 记录
│   └── REPORT.md         # T4 验收报告
├── src/
│   ├── changelog.mjs
│   ├── semver.mjs
│   └── cli.mjs
└── test/
    ├── changelog.test.mjs
    ├── semver.test.mjs
    └── integration.test.mjs
```

跑起来：

```bash
cd ~/workspace/orca-orchestration-demo
node --test
node src/cli.mjs --version
node src/cli.mjs
```

输出：

```text
$ node --test
ℹ tests 21
ℹ pass 21
ℹ fail 0

$ node src/cli.mjs --version
2.0.0

$ node src/cli.mjs
# Release 2.0.0

## 新功能
- **api**: add idempotency key to refund endpoint
- **api**: support partial refunds
- **ui**: show invoice status badge

## 修复
- **api**: reject negative refund amount
- **billing**: avoid double charge on retry
```

版本从 `1.4.2` 推到 `2.0.0`，因为 `data/changes.json` 里有一条 `breaking: true` 的 partial refunds。

## 八、什么时候别用

单文件小改，直接开一个 chat 更快。任务书和合并的开销，几分钟就能超过改动本身。

探索性任务也不适合。你还不知道要做什么，写不出可验收的任务书，worker 只会把猜测实现一遍。

需要共享可变状态的任务，比如同时改一个全局配置、跑同一个数据库迁移，并行会互相踩。要么串行，要么合成一个 Task。

## 九、命令速查

| 动作 | 命令 |
|---|---|
| 建 Run | `orca orchestration run-create --from "$FROM" --objective "..."` |
| 建 Task | `orca orchestration task-create --run "$RUN" --task-title "..." --spec-file <path> [--deps '["<id>"]']` |
| 启动 worker | `orca orchestration worker-start --task <id> --worktree new-top-level --repo "id:$REPO" --agent dsh --name <name>` |
| 看任务 | `orca orchestration task-list --run "$RUN" --brief` |
| 看 worker | `orca orchestration worker-list --run "$RUN"` |
| 读输出 | `orca orchestration worker-read --dispatch <id> --source transcript` |
| 收邮件 | `orca orchestration check --terminal "$FROM" --unread` |
| 发消息 | `orca orchestration send --to dispatch:<id> --subject "..." --body "..."` |
| 停 worker | `orca orchestration worker-stop --dispatch <id>` |
| 释放 worker | `orca orchestration worker-release --dispatch <id>` |
| 重试 | `orca orchestration worker-start --task <id> --retry-of <dispatch>` |
| 看 Run | `orca orchestration run-show --id "$RUN"` |

对象模型和底层实现，看[《Orca（stablyai/orca）架构与实现原理拆解》](/posts/stablyai-orca-architecture-deep-dive.html)；工作区、卡片、终端读写这些日常操作，看[《Orca 操作手册》](/posts/orca-operation-guide.html)。

## 附录 A：起始文件

`package.json`：

```json
{
  "name": "orca-orchestration-demo",
  "version": "1.4.2",
  "private": true,
  "type": "module",
  "scripts": {
    "test": "node --test"
  },
  "engines": {
    "node": ">=20"
  }
}
```

`data/changes.json`：

```json
[
  { "type": "feat", "scope": "api", "message": "add idempotency key to refund endpoint" },
  { "type": "fix", "scope": "billing", "message": "avoid double charge on retry" },
  { "type": "feat", "scope": "ui", "message": "show invoice status badge" },
  { "type": "docs", "scope": "api", "message": "document refund timeout" },
  { "type": "chore", "scope": "deps", "message": "bump undici to 7.2.0" },
  { "type": "fix", "scope": "api", "message": "reject negative refund amount" },
  { "type": "feat", "scope": "api", "message": "support partial refunds", "breaking": true }
]
```

## 附录 B：`orchestration/tasks.md` 的契约

```text
T1 changelog ──┐
                ├─→ T3 CLI 集成 ─→ T4 验收
T2 semver ─────┘

changelog.mjs
- groupChanges(changes): 按 feat, fix, docs, chore 固定顺序分组；组内按 scope、message 升序；未知 type 归 chore。
- renderMarkdown(groups): 标题 feat→## 新功能、fix→## 修复、docs→## 文档、chore→## 维护；条目 - **scope**: message；空组不渲染。

semver.mjs
- suggestBump(changes): 任一 breaking:true → major；否则任一 feat → minor；否则任一 fix → patch；否则 none。
- nextVersion(current, bump): 严格 X.Y.Z；major/minor/patch/none 四种进位，非法输入抛错。

cli.mjs
- 默认读 data/changes.json 与 package.json 的 version，输出 # Release 2.0.0 + 正文。
- --version 只打印下一版本号。
- --out <path> 写文件并打印绝对路径。
- 未知参数向 stderr 打印用法，退出码 2。

文件所有权
T1: src/changelog.mjs, test/changelog.test.mjs
T2: src/semver.mjs, test/semver.test.mjs
T3: src/cli.mjs, test/integration.test.mjs
T4: orchestration/REPORT.md
```

T1–T4 的任务书全文在 Demo 仓库 `orchestration/specs/`，每份 30 行左右，按第 2 步的模板写即可。
