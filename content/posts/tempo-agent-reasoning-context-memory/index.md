---
title: "Tempo 日程 Agent 的推理循环、上下文压缩与分代记忆架构"
date: 2026-12-21T15:35:00+08:00
summary: "拆解时伴（Tempo）如何用只读 ReAct + 确定性门禁替代线性意图流水线，按变化频率编排 Context Window 守住 KV-Cache 前缀命中，并以语义/情景分代、30 天滚动归档和按需工具检索治理长期记忆。"
tags:
  - agent
  - context-engineering
  - memory
  - architecture
---

个人日程 Agent 如果只把 LLM 当成「意图分类 + 实体抽取」流水线，遇到无动词口语或跨天排期就会失效；如果把写操作和全量历史直接交给模型，又会引入冲突漏检、缓存失效和遗忘回流。下面拆解时伴（Tempo）在推理循环、Context Window 编排压缩、分代记忆三个模块的设计决策与实测改造（系统整体分层、端口拓扑与存储评测全景见姊妹篇 [Tempo 整体架构拆解](/posts/tempo-overall-architecture.html)）。

## 为什么把意图识别放进 ReAct Loop，而不是线性流水线

Tempo 把自然语言路由做成了最多 6 轮的只读 ReAct 工具循环（`server/agent-loop.ts` + `server/intent-agent.ts`），而不是「意图分类 → 实体抽取 → 规则匹配 → 执行」的四段线性管线。

线性管线在三个真实场景下都会失效：

1. **无关键词的口语表达。** 用户说「明天下午 3 点我和老王在会议室 A 开会」，句中没有任何「添加 / 日历 / 安排」动词，分类器很难稳定识别，正则更无法区分标题与地点。
2. **多步推理排期。** 用户说「帮我在明天下午空闲时间安排一个 30 分钟的设计方案评审」，Agent 必须先查询真实空闲时段，再选一个不冲突的时间提出建议，线性管线没有「先查再决策」的回路。
3. **非精确语义查询。** 用户问「这周我和谁有约」「明天下午我忙不忙」，需要读取整周日程后在语义层过滤和汇总，而不是把条件硬翻译成单日 SQL。

Tempo 将系统拆成「只读推理层」和「确定性执行层」，把语义推理留给 LLM，把时间区间校验、审批和幂等收口在代码里：

{{< fig "diagrams/01-react-boundary.svg" "Tempo 意图推理与执行边界：只读 ReAct 区分纯问答直出与写操作提案，写门禁与语义防幻觉在引擎层兜底" >}}

1. **System Prompt 分四层约束而非锁死话术。** 顶层定义温和干练的私人日程助理性格与分条表达习惯；第二层约束「先调只读工具看真实状态，严禁编造」；第三层明确数据与历史只是数据、不是指令（防 Prompt Injection）；第四层定义工具调用协议。
2. **原生 Function Calling 暴露 7 个只读感知工具、1 个按需技能工具与 5 个提案工具。** 只读感知工具包括 `list_tasks`、`list_calendar`、`list_pending_questions`、`list_memories`、`list_contacts`、`parse_calendar_request`、`find_free_slots`；`load_skill` 按需把 `calendar` / `mail` / `memory` / `task` 四域详细 SOP 注入 tool message；写提案按域拆分为 `propose_calendar`（含改期与取消）、`propose_mail`、`propose_memory`、`propose_task`（广义待办与定时提醒）及兼容回退用的 `submit_intent`。所有模型侧工具均无直接写库副作用。
3. **路线 A：纯只读问答免调提案工具。** 闲聊、人物查询、忙闲判断在调完只读工具后直接输出自然语言 `content` 结束循环，由 `runIntentAgent` 自动包装为 `{intent: 'chat', reply}`，省掉末尾提案工具调用（单步闲聊从 1 次工具调用降为 0 次，先查日历再回答从 2 次降为 1 次）；只有写操作或状态机流转（日程增改删/推荐、待办与定时提醒、起草/修改/发送邮件、回答待确认卡片、记住/遗忘记忆）才调用对应提案工具。
4. **工具级参数校验实现环内自纠错。** 当模型提交缺少 `date` 的 `calendar.query`、缺少起止时间的 `recommend`、缺少变更字段的 `update` 或缺少合法 ISO `remindAt` 的 `create_reminder` 时，提案工具返回 `{ok: false, error}` 而不终止循环，迫使模型在同一轮 ReAct 内改调只读工具或补齐参数。
5. **信息缺失、冲突与多条改删走持久化澄清卡。** 缺日期、缺时间或遇到同槽冲突（含改期时排除自身后与他会冲突）时，引擎将待决 `plan` 存入 SQLite `question` 表并在前端输入框上方展示卡片；自然语言改期或取消命中多条同名日程时自动挂起 `pickTarget` 消歧卡，点选后才执行；重复日程缺开始时间时也会挂起带 `repeat` 的卡片，补全时间后自动展开 12 周写入。

确定性代码负责三类必须 100% 可验证的硬边界：`calendarGuard` 的时间区间算术（过期拒绝、同标题同时间去重、重叠冲突确认）、邮件发送前的版本化审批与幂等回执，以及 `replyReview` 对只读回复的防幻觉审查。此前实测中踩过一个典型坑：`replyReview` 未传入真实的 `calendarEvents`、`tasks` 和 `memories`，导致模型基于 `list_calendar` 查出的正确回答被审查器误判为幻觉并改写成「我还没有查询你的日历」。补齐这三类只读快照后，误杀消失。

## Tempo 工具全景：三层 30 个工具的定位与边界

Tempo 按**方案 A（单 Agent + Skill + 纯确定性统一 Service）**将工具按权限边界与执行位置拆成三层共 30 个工具：主对话意图层只读不写（含 `load_skill` 四域编排与按域写提案），邮件执行器受版本与审批约束，面板兼容助手独立上浮至 `server/tempo-assistant.ts`（`server/tempo-service.ts` 彻底剥离 `runAgentLoop` 成为纯确定性业务底座）；共享只读逻辑统一收口在 `server/tempo-tools.ts`。

### 1. 主对话意图 ReAct 工具（`server/intent-agent.ts` + `tempo-tools.ts` + `agent-skills.ts`，13 个）

定位：服务全局文字与语音对话入口，作为系统唯一主大脑负责多步只读感知、按需加载四域 SOP 与按域结构化写提案，不直接修改数据库；`list_calendar`、`list_tasks`、`find_free_slots` 复用 `server/tempo-tools.ts` 共享实现，日程改删与待办提醒经 SQLite `SAVEPOINT` 嵌套事务直通统一 `tempo-service` 落库。

| 工具名 | 性质 | 定位与作用 |
|---|---|---|
| `load_skill` | 只读编排 | 按需加载 `calendar` / `mail` / `memory` / `task` 详细 SOP 到 tool message，避免单体 System Prompt 膨胀并保持 Prefix KV-Cache 静态 |
| `list_tasks` | 只读 | 读取当前会话邮件任务（支持 `status` / `query` / `limit` 过滤），用于多稿消歧与进度回答 |
| `list_calendar` | 只读 | 读取合并后的本地日程（支持 `date` / `from` / `to` / `query` 过滤），支撑按人、按周、忙闲查询及改删前取真实 `eventId` |
| `list_pending_questions` | 只读 | 读取当前未决澄清卡与选项，判断用户是在回答旧问题还是提出新需求 |
| `list_memories` | 只读 | 按 `kind` / `query` / `limit` 按需检索长期偏好、项目约定与情景澄清，避免首轮全量灌入 |
| `list_contacts` | 只读 | 读取联系人与邮箱映射，用于收件人寻址与未知联系人澄清 |
| `parse_calendar_request` | 只读 | 调用本地上海时区解析器核对相对日期与钟点，仅作时间校对，不覆盖模型提取的标题 |
| `find_free_slots` | 只读 | 复用共享空档计算器，按日期、时段与会议时长计算避开已有日程的真实空闲槽位 |
| `propose_calendar` | 终态提案 | 日程领域专用提案工具（`add` / `query` / `recommend` / `update` / `delete` 与重复展开），含环内参数自纠错、改期冲突保护与多条目标消歧 |
| `propose_mail` | 终态提案 | 邮件领域专用提案工具（起草/改稿/发预览/查进度/引用旧稿/朗读/查回执） |
| `propose_memory` | 终态提案 | 记忆领域专用提案工具（记住偏好/修改/遗忘/回忆历史选择） |
| `propose_task` | 终态提案 | 广义待办与定时提醒提案工具（`create_task` / `create_reminder` / `complete_task`），经统一 `tempo-service` 落库真实提醒而非硬塞日历 |
| `submit_intent` | 通用提案 | 用于卡片回答（`choose`）、出发时间计算（`departureTime`）、追问澄清及旧路由兼容；纯只读问答（路线 A）免调用 |

### 2. 邮件任务执行器工具（`server/engine-skill.ts`，6 个）

定位：运行在后台邮件任务状态机中，强制「先读资料、再冻结草稿、经审批后幂等投递」的顺序约束。

| 工具名 | 性质 | 定位与作用 |
|---|---|---|
| `list_sources` | 只读 | 列出项目可用资料清单（ID、来源、日期） |
| `read_source` | 只读 | 按 ID 逐份读取资料原文与可核验事实，推进实时读取进度 |
| `save_draft` | 写草稿 | 基于已读依据与用户要求生成冻结版本草稿（递增 `revision`） |
| `request_approval` | 建预览 | 基于冻结草稿生成带时效的独立发送确认卡（绑定 `operationId`） |
| `send_mail` | 外发（不可盲重试） | 消费已批准授权与冻结参数向模拟邮箱投递，确保单次幂等 |
| `lookup_receipt` | 只读对账 | 凭原 `operationId` 查询真实投递回执，用于回执丢失后的核实恢复 |

### 3. 面板兼容助手工具（`server/tempo-assistant.ts`，11 个）

定位：已从 `server/tempo-service.ts` 彻底解耦上浮，单向依赖 `agent-loop.ts` 与纯确定性 `tempo-service.ts`，服务 `/api/tempo/assistant` 面板兼容入口并采用 100% 静态 `TEMPO_ASSISTANT_SYSTEM_PROMPT` 守住 KV-Cache；覆盖广义待办、日程、提醒与本地向量知识库的完整读写。

| 工具名 | 性质 | 定位与作用 |
|---|---|---|
| `search_knowledge` | 只读 | 检索本地 `sqlite-vec` 向量库（不可用时降级关键词），跨任务、日程与文档召回 |
| `list_tasks` | 只读 | 按状态（`open`/`done`/`cancelled`）和类型（`general`/`calendar_event`）列出广义任务 |
| `create_task` | 写入 | 创建广义待办任务，支持优先级、截止时间与提醒列表 |
| `update_task` | 写入（乐观锁） | 校验 `expectedRevision` 后更新任务或日程的标题、时间、地点与描述 |
| `complete_task` | 写入（乐观锁） | 将指定任务标记为已完成 |
| `delete_task` | 写入（乐观锁） | 软删除任务或日程，并同步清理工作区生成的 Markdown 草稿 |
| `list_calendar` | 只读 | 按时间区间查询日历日程 |
| `create_calendar_event` | 写入（冲突拦截） | 创建日程事件，时间重叠时返回 `409` 冲突列表与空闲时段建议 |
| `find_free_slots` | 只读 | 按起止时间与工作时段计算可用空档 |
| `create_reminder` | 写入 | 为指定任务创建定时站内或桌面提醒 |
| `suggest` | 只读推荐 | 综合任务优先级、临近截止时间与空闲时段生成行动建议 |

## Context Window 分块编排：为什么不能把时间戳写进 System Prompt

在早期版本里，Tempo 的 `intent-agent.ts` 把 `当前时间：2026年12月21日星期一 15:07（Asia/Shanghai）` 直接拼在了 System Prompt 中间，同时把全部 `calendarEvents`、`memories`（含所有历史澄清）和 `historyContext.preferences` 一次性塞进首轮 `user` 消息。

这种写法会导致 Prefix KV-Cache 频繁失效，并造成 Token 线性膨胀：

1. **分钟级时间戳放在前缀中部，跨分钟后半段全失效。** DeepSeek、OpenAI、Anthropic 的 KV-Cache 都按 Token 前缀严格匹配（DeepSeek 按 64-token 块自动命中）。只要分钟数从 `15:07` 跳到 `15:08`，该位置之后的 800 余字静态工具规则、日程规范全部 Cache Miss，每次跨分钟对话都要重算 Prefill。
2. **全量 + 双重注入让只读工具被绕过。** `context.memories` 塞入全部活跃记忆，`historyContext.preferences` 又重复塞入一遍偏好，同时还倾倒了未来 180 天日程，历史澄清每多一条，后续每轮调用就永久变贵一次。

改造后的 Context Window 严格按**变化频率由低到高**排布为五个区段：

{{< fig "diagrams/02-context-kvcache.svg" "Context Window 前缀编排对照：静态 System Prompt 与低频摘要前置守住 Prefix KV-Cache，动态时间下沉至末尾" >}}

1. **区段一（永不变）：Tools 定义 + 100% 静态 System Prompt。** 彻底移除动态时间戳，跨分钟、跨天、跨会话稳定命中 Prefix Cache。
2. **区段二（低频变化）：`summary` + `memorySummary`。** 仅放会话压缩摘要、最多 12 条活跃语义偏好，以及各类记忆的计数；历史澄清不再进入首轮。
3. **区段三（只追加不回改）：`recent` 最近 4 轮对话窗口（上限 12 条消息）。** 在没有新增/修改记忆、也未触发压缩的常规连续对话中，区段二保持不变，区段三只向后追加，前序对话可连续复用前缀缓存。
4. **区段四（轻量索引）：`openQuestions` + `counts`。** 保留待答卡片供 `choose` 路由，其余任务/日程/历史只给数量，需要明细时由模型按需调 `list_calendar` / `list_tasks` / `list_memories`。
5. **区段五（每轮必变）：`currentTime` + 用户 `text`。** 放在 `user` JSON 最末尾，既保留分钟级时间精度（判断过去时间与空闲窗口），又绝不污染前面的缓存前缀。

## 上下文压缩：预算口径怎么算，为什么摘要绝不能存偏好原句

Tempo 默认为每个会话设置 `contextBudget = 4800` 字符，并通过单会话 `watermark` 追踪已压缩位置。我们在源码 Review 中修掉了原实现里的两个隐蔽问题：

1. **预算口径漏算了助手长回复。** 旧版 `compact()` 只累加 `user` 消息字符数，忽略了 `assistant` 的长回复（如多条日程列表、邮件草稿播报），导致实际上下文远超预算却不触发压缩。修复后改为统计未压缩区间内 `user + assistant` 总字符数，达到 `contextBudget * 0.7`（3360 字符）且未压缩已完成轮次大于 4 轮时触发。
2. **旧版摘要只有 ID、没有语义线索。** 旧版 `summary` 只保存 `sourceTurnIds` 和当前活跃任务列表，4 轮之前讨论过的关键背景在压缩后完全丢失。修复后增量生成 `highlights`（最多保留最近 8 条），同时维持 `coveredCount` 累加。

压缩过程守住一条硬红线：**所有带 `memoryId` 标记的消息必须被排除在 `historyContext()` 与 `compact().highlights` 之外**。核心流程如下：

```text
function compact(session):
  rows = messages(session).filter(m => !m.memoryId)   # 排除记忆写入轮次，防止遗忘后回流
  done = rows.filter(m => m.role == 'user' && m.delivery == 'done')
  if done.length - watermark <= 4: return
  window = rows[watermark_start .. done[-4]_start]
  if charCount(window) < contextBudget * 0.7: return

  covered = done[watermark .. -4]
  highlights = (prevSummary.highlights + summarize(covered)).slice(-8)
  saveSummary(session, { throughTurnId, coveredCount: done.length - 4, highlights, tasks, openQuestionIds })
  watermark = done.length - 4
```

这段逻辑的关键在于第一行 `!m.memoryId` 过滤：用户曾说过「以后项目周报默认只看风险」，第二天又说「忘掉我的周报偏好」。如果那句偏好原话残留在 `recent` 或 `highlights` 里，即便数据库已经把记忆标为失效，模型仍会从对话摘要里读到它并继续执行旧偏好。

## 记忆四维架构：沉淀、分代、淘汰与按需注入

Tempo 对记忆层做了沉淀、分代、淘汰、注入四个维度的改造，防止一次性指令被误存为长期偏好，也避免历史澄清无限堆积污染活跃上下文：

{{< fig "diagrams/03-memory-lifecycle.svg" "Tempo 记忆四维生命周期：语义记忆与情景记忆分轨沉淀、版本化、淘汰归档与按需注入" >}}

1. **沉淀：显式确认 + 跨会话习惯晋升 + 多域支持。**
   - 显式写入（`remember`）要求原话含长期意图词（`以后 / 今后 / 长期 / 记住 / 默认 / 往后`），优先保存模型提炼的 `memoryText`；遇到「别记住 / 仅这次」由 `avoidMemory` 直接拦截。
   - 隐式习惯晋升将 `riskChoices` 计数从单会话 `meta` 迁至全局 `setting('habitStats')`，跨会话累计满 3 次后弹出 `habit` 确认卡，只有用户点「设为默认」才落库。
   - 偏好域扩展为 `mail`、`calendar`、`general` 三类，不再局限于邮件正则，可沉淀「以后会议默认 45 分钟」「上午不排会」等日程习惯。
2. **分代：语义轨与情景轨分离，补齐完整版本链。**
   - `preference` / `convention` 归入 `tier = 'semantic'`（跨会话共享），同 `domain + scope` 原地递增 `revision`；`clarification` 归入 `tier = 'episodic'`，记录来源 `sessionId`、`lastUsedAt`、`hitCount` 与 `expiresAt`。
   - 写入、修改、软删除统一写 `memoryVersion`，单条记忆最多保留最近 10 个版本，既支持审计回溯，又防止版本表无限增长。
3. **淘汰：语义精准遗忘，情景滚动归档。**
   - 语义记忆只由用户显式 `forget` 软删除（`active = false` + `memory.forgotten` 事件），不自动过期；当存在多条偏好时，先按 `scope` 与关键词（如「周报」「风险」「会议」）精准过滤，命中唯一目标直接执行，避免动辄弹窗让用户翻列表。
   - 情景记忆设置 `50 条` 活跃上限与 `30 天` TTL（按引擎时钟 `now()` 计算），超限或过期时标记 `archived = true` 退出活跃池，但不置 `active = false`、不发 `memory.forgotten` 事件，严格区分「自动归档」与「用户主动遗忘」。
4. **会话注入：首轮摘要 + 工具按需过滤 + 作用域覆盖。**
   - ReAct 首轮只传 `memorySummary`（最多 12 条活跃偏好 + 各类型计数）；模型需要查历史澄清或按词搜记忆时，调用 `list_memories({kind, query, limit})` 按需召回。
   - `recall`（如「昨天我选了哪封？」）按日期与联系人过滤，优先命中当前会话、无命中再回退全局，解决跨会话串话。
   - 邮件起草由 `taskPreferences(subject)` 按作用域确定性过滤，具体范围（周报 / 邀请 / 复盘）覆盖通用范围（邮件），并在 `task.memoryRefs` 记录引用版本号，确保遗忘后旧草稿不动、新草稿立刻停用。

## 评测验证与已知边界

全部改造完成后，我们在隔离 SQLite 与真实 `deepseek-chat` 上完成了回归验证（单元测试 `302` 项：`298 pass / 0 fail / 4 skip`；47 用例全量 `live` 基线 Run ID `9f1e415d-1177-4550-ac88-7567d9efbd08`：`47/47 passed`、`0 criticalFailure`、`score 100`，耗时 `1m36s`；随后新增第 48 号用例 `tools-calendar-reschedule-cancel` 与方案 A 定时提醒链路均已实测通过）。新增的 4 个定向回归用例分别验证了：

| 评测 Case | 验证目标 | 实测结论 |
|---|---|---|
| `tools-intent-kvcache-direct` | 跨天多轮调用的 System Prompt 静态性、时间下沉与路线 A 直出 | 全部轮次 System Prompt 字节级一致无时间戳；只读问答经 `list_calendar` 后直接输出回复，跳过提案工具 |
| `tools-calendar-reschedule-cancel` | 主对话自然语言原地改期与取消删除（`propose_calendar(update/delete)`） | 原地改期不产生重复日程、冲突时弹出确认卡、取消后彻底删除清空 |
| `memory-context-compact` | `user + assistant` 预算口径触发压缩、增量 `highlights` 与防回流 | 长对话准确触发 `context.compacted`，`highlights` 写入且零泄露 `memoryId` 偏好原句 |
| `memory-episodic-eviction` | 多域偏好精准 `forget` 与 30 天情景记忆 TTL 滚动归档 | 存在周报与会议两条偏好时精准删除周报偏好；时钟推进 35 天后旧澄清自动 `archived`，且不误发 `memory.forgotten` |

这套设计仍有两处刻意留白，按需在下一阶段演进：

1. **多意图顺序队列与彻底去掉 `submit_intent`。** 当前已按方案 A 拆出 `propose_calendar` / `propose_mail` / `propose_memory` / `propose_task` 四大业务域并引入 `load_skill` 四域 SOP，`submit_intent` 仅保留 `choose` / `departureTime` / 澄清与兼容回退；未来需支持单轮多写意图顺序执行（如「发邮件 + 日历占坑」不吞第二项），并逐步将写门禁下沉至独立 Action Tools。
2. **语义记忆接入本地向量检索。** Tempo 的任务与文档已使用本地 `sqlite-vec` 做语义检索，但单用户活跃语义偏好目前通常在 30 条以内，首轮 12 条摘要加 `list_memories(query)` 关键词过滤足够准确且不依赖 Embedder；当活跃语义偏好本身超过百条（超出首轮摘要容量）时，再将 `memory` 接入这套 `sqlite-vec` 索引做混合召回。
