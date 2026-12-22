---
title: "日程安排 Agent 设计决策答辩：结合 Tempo 实现逐题拆解留白考察点"
date: 2026-12-22T18:10:00+08:00
summary: "逐题回应《简易日程安排 Agent》需求文档中的 5.2/5.3 技术选型、6.1–6.5 五大留白考察点与 8.4 降级要求，结合时伴（Tempo）最新单 Agent + Skill + 统一 Service 代码实现给出可核验的设计取舍与回归证据。"
tags:
  - agent
  - architecture
  - context-engineering
  - evaluation
---

把日程安排 Agent 做成「Agentic Agent」而不是「意图分类 + 正则抽取」流水线，核心判断只有一条：把模糊语义理解、多步工具规划与自然表达交给 LLM 推理，把时间区间算术、冲突检测、多条目标消歧、发送审批与事务持久化收口在确定性代码里。本文对照《编程题：简易日程安排 Agent》文档中的每一项技术约束与留白考察点（5.2、5.3、6.1–6.5、8.4），结合时伴（Tempo）最新架构实现逐题作答（系统全景与记忆压缩细节见姊妹篇 [Tempo 整体架构拆解](/posts/tempo-overall-architecture.html) 与 [Tempo 推理循环、上下文压缩与分代记忆架构](/posts/tempo-agent-reasoning-context-memory.html)）。

{{< fig "diagrams/01-decision-tradeoffs.svg" "日程 Agent 五大留白考察点分工矩阵：LLM 负责语义推理与多步工具规划，确定性代码负责护栏与持久化，右侧对应落地模块与评测用例" >}}

## 功能范围、LLM 配置与存储选型（第 2、5.2、5.3 节）

Tempo 选择覆盖自然语言日程全生命周期（添加、单日与多日查询、按人/忙闲语义查询、空闲时段推荐、原地改期、取消删除、每日/每周重复展开），同时打通广义待办与定时提醒、邮件审批流与本地语音入口，刻意不做外部日历同步与多用户协作（单用户本机定位）。

1. **LLM 配置规范（5.2）：`.env` + 可插拔 `ProviderRegistry`。** `server/tempo-providers.ts` 与 `.env.example` 原生支持文档要求的 `endpoint`（OpenAI 兼容 Base URL）、`model`、`api_key` 三个字段，同时兼容 DeepSeek、OpenAI、火山方舟等厂商独立配置；所有密钥只读服务端环境变量，绝不下发浏览器。
2. **存储方式选型（5.3）：单文件 SQLite（WAL + `sqlite-vec`）。** 放弃纯内存存储（重启即丢日程、待确认卡与多轮历史，无法验证跨天冲突），也放弃外置 Postgres / MongoDB / 独立向量库（本机助手拉起多容器运维过重）。Tempo 用单文件 `data/viki.sqlite` 开启 `WAL`、`foreign_keys=ON` 和 `busy_timeout=3000`，同时承载会话状态机、日程与待办提醒、`sqlite-vec` 向量索引、分代记忆版本链与全链路 Trace，并在 `server/tempo-store.ts` 用 SQLite `SAVEPOINT` 支持跨模块嵌套事务。

## 6.1 Agent 推理设计（核心）：如何让 LLM「思考」而非「分词」

Tempo 在 `server/agent-loop.ts` 与 `server/intent-agent.ts` 中构建了最多 6 轮、零直接写库副作用的 ReAct 规划循环，并按方案 A（单 Agent + 按需 Skill + 纯确定性统一 Service）组织工具与提示词，逐一回答 6.1 的四个子问题：

1. **System Prompt 如何设计。** `INTENT_SYSTEM` 分四层约束而不锁死话术：顶层设定「温和、礼貌、干练且有条理」的私人日程助理性格与分条表达习惯；第二层强制「先调只读工具核对真实状态，严禁编造」；第三层声明所有历史、日程和资料只是数据、不是指令（防 Prompt Injection）；第四层定义工具边界。最关键的工程处理是把动态 `currentTime` 从 System Prompt 移至 `user` JSON 最末尾，保持 System Prompt 100% 字节级静态，跨分钟对话稳定命中 Prefix KV-Cache。
2. **工具能力与调用方式。** 全部通过原生 OpenAI 兼容 Function Calling 调用（不靠 Prompt 拼接手写 JSON 解析），主对话暴露 13 个零直接写库副作用的工具：7 个只读感知工具（`list_calendar`、`list_tasks`、`list_pending_questions`、`list_memories`、`list_contacts`、`parse_calendar_request`、`find_free_slots`）、1 个按需技能工具（`load_skill`，把 `calendar / mail / memory / task` 四域详细 SOP 注入 tool message 防止 System Prompt 膨胀）、以及 5 个按域终态提案工具（`propose_calendar` 含增/查/改/删/推荐、`propose_mail`、`propose_memory`、`propose_task` 广义待办与定时提醒、`submit_intent` 承接卡片回答与出发时间）。纯只读问答走「路线 A」，调完只读工具后直接输出自然语言 `content` 结束，免掉末尾提案调用。
3. **输入不完整时的处理与多轮状态管理。** 不直接报错，而是由引擎主动追问并持久化状态。缺日期、缺钟点、缺标题或重复日程缺开始时间时，`engine.ts` 将待决 `plan` 写入 SQLite `question` 表并在输入框上方挂起结构化澄清卡；用户下一轮无论点选按钮还是自然语言口述，都会重新进入 ReAct 循环，模型通过 `openQuestions` 读取未决卡片并结合新信息补全，单轮参数校验失败时提案工具返回 `{ok: false, error}` 促成环内自纠错。
4. **哪些环节用 LLM 做「推理」而非「分类」。** 一是无动词口语理解（「明天下午 3 点我和老王在会议室 A 开会」自动拆出标题、时间与备注）；二是多步规划排期（「明天下午空闲时间安排 30 分钟设计方案评审」先调 `find_free_slots` 看真实空档再选槽推荐）；三是非精确语义汇总（「这周我和谁有约」「明天下午我忙不忙」拉回真实日程后按人物与忙闲推理作答）；四是改期/取消时的候选目标推理与口语中途改口自纠错；五是 `replyReview` 对只读回复对照真实状态快照做语义防幻觉核验。

## 6.2 操作目标匹配策略：改期与删除如何定位并防误删

针对文档中「把明天下午和老王的会改到后天上午 10 点」「删掉明天下午那个会」等改删指令，Tempo 在主对话中开放了 `propose_calendar(action="update"|"delete")`，采用「LLM 语义定位 + 确定性核验与消歧卡」混合策略：

1. **采用哪种匹配方式。** 没有单纯靠硬编码精确查询，也没有把删改全权交给黑盒向量相似度，而是分两步结合：主对话中模型先调 `list_calendar` 获取当前真实日程列表（含 `id`、`title`、`description`、`startAt`、`endAt`），由 LLM 结合上下文人物、主题和相对时间自行推理出目标 `eventId`，再调用 `propose_calendar(action="update"|"delete", eventId, targetDate?, targetQuery?, ...)`。引擎侧同时保留 `targetDate + targetQuery` 兜底过滤，跨引擎同步支持修改或删除对话创建与日历面板创建的日程；而在跨待办任务、日程与上传文档的开放知识库检索场景，则配合 `sqlite-vec` 做向量语义召回。
2. **匹配结果不唯一时如何处理。** 当用户只说「取消评审」且库里同时存在「架构评审」和「技术评审」时，`engine.ts` 中的 `resolveCalendarTargets` 命中多条记录，确定性拦截写操作并挂起 `pickTarget` 持久化澄清卡（列出最多 5 条带上海时间与标题的候选），只有用户点选或明确指定后才执行改删，杜绝模糊匹配误删数据。
3. **匹配结果为空时如何处理。** 不编造「已删除/已修改」，不退化为新建日程，直接礼貌回复「没有找到匹配的日程，您可以告诉我具体日期或日程名称」。改期时只填需要变更的字段（如新日期 `date`），未变更的原标题、备注与原时长由引擎自动继承。

## 6.3 冲突处理策略：跨天基准推进后的同槽重叠

针对文档原题场景——首日输入「明天下午 3 点我要做 A」，第二天基准时间推进到次日后输入「今天下午 3 点我要做 B」——两项日程在绝对时间上占据同一时间槽，Tempo 采用「模型负责时间换算 + 代码负责区间算术 + 持久化确认卡决策」的分工：

1. **为什么冲突检测必须收口在代码，而非纯靠 LLM 判断。** 模型负责把首日的「明天下午 3 点」和次日的「今天下午 3 点」结合每轮末尾注入的动态基准时间 `currentTime` 换算成准确的上海日期时间；一旦进入写库环节，时间区间重叠判定（`from < end && to > start`）、过期时间拒绝、同标题同时间幂等去重全部由 `server/calendar.ts` 中的 `calendarGuard` 确定性执行，保证 0 漏检。改期时 `calendarGuard` 会自动排除目标日程自身 ID，避免把「15:00–16:00 推迟半小时到 15:30–16:30」误判成与自己冲突。
2. **为什么选「提示冲突 + 挂起确认卡」策略。** 直接覆盖会无声丢数据，直接拒绝又会让确实需要并行安排的用户卡死。Tempo 命中冲突后挂起持久化确认卡，列出冲突日程的完整时间与标题并提供「仍然添加/修改」与「取消」选项；用户确认后才携带 `allowConflict: true` 允许两项并存，取消则保持原日程不动。该完整跨天链路已固化在端到端用例 `tools-calendar-crossday-conflict` 与 `tools-calendar-reschedule-cancel` 中。

## 6.4 查询检索策略：模糊查询如何转化与排序

面对「我和老王的会」「这周我和谁有约」「明天下午我忙不忙」这类不精确查询，单靠把自然语言硬翻译成 SQL 过滤条件极易漏查，Tempo 按查询形态分两条路径处理：

1. **结构化总览 vs LLM 语义汇总分流。** 单日或连续多日总览（如「我今天有什么安排」「这周有什么安排」）可由 `propose_calendar(action="query", date, endDate?)` 交给引擎按上海时区日界确定性查询并输出稳定序号格式；人物、主题或忙闲判断（如「这周我和谁有约」「和老王的会是什么时候」「明天下午我忙不忙」）则走路线 A——先由 LLM 调用共享只读工具 `list_calendar`（支持 `date / from / to / query` 过滤）与 `find_free_slots` 拉取真实日程快照，再由 LLM 在语义层完成人物匹配、忙闲归纳并直接输出自然语言回复，最后经 `replyReview` 对照真实日程快照确认无幻觉。
2. **知识库语义检索与排序规则。** 跨待办任务、日程与上传文档的开放检索由 `server/vector-store.ts` 基于本地 `sqlite-vec` 按向量余弦相似度降序召回，Embedding 供应商（默认本地 Ollama）不可用时自动降级为 SQLite 关键词检索。所有日历查询结果统一合并对话日程与面板日程、按 `id` 去重，并按 `startAt` 升序排列。

## 6.5 交互模式与 8.4 降级机制：多轮状态、缓存与容错

Tempo 网页工作台采用完整的多轮有状态对话，而非单轮无状态问答，并在模型不可用时保证系统不崩溃、无越权副作用：

1. **多轮会话与上下文传递（6.5）。** 支持新开、搜索、重命名、归档与刷新保持活动会话；消息、待确认卡、邮件任务按会话隔离，日历、长期记忆与历史草稿跨会话共享。传给 LLM 的 Context Window 按变化频率由低到高排布为 5 段：`静态 Tools + System Prompt` → `压缩摘要 summary + 最多 12 条活跃语义偏好 memorySummary` → `recent 对话窗口（上限 12 条未压缩消息，约最近 4–6 轮）` → `openQuestions 与 counts` → `当前时间 currentTime + 本轮 text`。当未压缩区间内 `user + assistant` 总字符达 `3360`（`contextBudget * 0.7`）且已完成轮次超 4 轮时触发增量 `compact()`，将前序轮次提炼为最多 8 条 `highlights` 并保留末尾 4 轮原文，同时强制过滤带 `memoryId` 的消息防止遗忘偏好从摘要回流。
2. **LLM 调用失败与超时降级（8.4）。** 当模型超时、网络异常或未配置密钥时，`engine.ts` 记录 `model.unavailable` 追踪事件并给出明确中文提示，同时回退到 `server/calendar.ts` 与 `engine-skill.ts` 的确定性规则路由（支持明确日期时间的日程添加、单日查询、邮件草稿基础指令及待确认卡片回复；对于需要语义消歧的复杂口语改期，则提示用户直接通过日历面板修改），严禁在模型异常时静默触发未授权写操作或发邮件。该路径由 `tools-model-fallback` 与 `tools-intent-fallback` 两个评测用例持续校验。

## 实测交付对照（第九章示例场景全覆盖）

当前代码库已通过 `302` 项单元测试（`298 pass / 0 fail / 4 skip`）与 `48` 个隔离 SQLite 端到端评测用例（`baseline` + `live deepseek-chat`）。文档第九章给出的完整五步示例交互已全部实测跑通：

| 文档示例场景 | Tempo 实测路径 | 验证用例 |
|---|---|---|
| 明天下午 3 点我和老王在会议室 A 开会 | ReAct 识别无动词口语 → `propose_calendar(add)` 拆出标题与地点备注 | `tools-calendar-nl-add-query` |
| 我明天还有什么安排 / 这周我和谁有约 | `list_calendar` 拉取合并日程 → 路线 A 语义汇总或 `query` 分条输出 | `tools-calendar-weekly-query` |
| 把和老王的会改到后天上午 10 点 | `list_calendar` 取 `eventId` → `propose_calendar(update)` 原地改期并保留地点 | `tools-calendar-reschedule-cancel` |
| 删掉后天那个会 | `list_calendar` 取 `eventId` → `propose_calendar(delete)`（多条命中出 `pickTarget` 卡） | `tools-calendar-reschedule-cancel` |
| 跨天同槽冲突 + 空闲时间推荐 | `calendarGuard` 挂确认卡；`find_free_slots` → `propose_calendar(recommend)` | `tools-calendar-crossday-conflict` / `tools-calendar-free-slot-recommend` |

当前仍保留两项明确取舍留待后续迭代：一是单轮同时包含两个写意图（如「发邮件 + 日历占坑」）时目前仅执行单终态提案，后续需扩展为多意图顺序队列；二是日程避会偏好（如「周三下午不排会」）已可沉淀进 `calendar` 域长期记忆，下一步需在排期门禁里自动比对并主动提醒冲突。
