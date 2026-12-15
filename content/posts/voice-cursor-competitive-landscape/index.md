---
title: "Voice Cursor 与语音输入赛道：融资、事件线与竞品动态"
date: "2026-12-15T18:30:00+08:00"
summary: "Voice Cursor 于 2026 年 5 月 22 日完成 800 万美元种子轮，宿华个人领投；截至 12 月 15 日无后续公开轮次。2026 年赛道融资向头部集中：Wispr Flow 累计 $361M、Granola $125M C 轮、MosMos 超 10 亿元 Pre-A；同时 Granola、Aqua 反向进入听写，OpenAI Skydive 从平台层下沉执行。"
description: "Voice Cursor 的 $8M 种子轮，Wispr Flow、Granola、MosMos、Otter 的 2026 融资节奏，Aqua Voice、Willow Voice、Granola 的听写动态，以及 OpenAI Skydive 的竞争关系。"
tags: ["industry"]
slug: "voice-cursor-competitive-landscape"
---

Voice Cursor 在 2026 年 5 月 22 日宣布完成 800 万美元种子轮，快手创始人宿华以个人身份领投；截至 2026 年 12 月 15 日，没有查到后续公开轮次。

把它的 $8M 放回 2026 年的融资节奏里看，这个数字不宽裕。3 月 Granola 以 $1.5B 估值完成 $125M C 轮，8 月 Wispr Flow 完成 $280M B 轮、估值 $2B，10 月 MosMos 宣布超 10 亿元 Pre-A、Otter.ai 拿到 $320M growth。按金额，最近一轮排序是 Otter $320M、Wispr $280M、MosMos 约 $140M、Granola $125M、Voice Cursor $8M；按对听写入口的直接争夺，Wispr 和 Granola 更关键。Voice Cursor 只能用更少的钱，先去证明留存和单位经济。

融资信息来自[公司公告](https://voicecursor.ai/blogs/voicecursor-raises-8-million)和多家媒体报道。第三方数据库的口径有冲突：Tracxn 仍标注「未融资」，UniqueBase / Xiniu Data 把同一笔种子轮记到 2026-08-18。前者更像数据未更新，后者可能是入库时间误差，下面以官方公告为准。

## 公司画像与融资

Voice Cursor 的经营主体是 SIGNAL RATIO INC.，总部位于旧金山，2026 年成立。联合创始人是 Long Chen（陈龙，CEO）和 Henry Song。官方披露的种子轮是 800 万美元，由宿华个人领投；估值、跟投方都没有公开。

Long Chen 的经历集中在产品与增长：百度 NLP、微软、Square；2019 年创办北京鳄梨科技（AI 招聘），拿过红杉中国、金沙江创投、奇绩创坛、顺为资本的钱；公司被字节跳动收购后，他做过飞书产品副总裁。Henry Song 是伯克利计算机背景，做过 GPTBang 和 Skylow，与奇绩创坛、真格基金有交集。

公开资料里没有看到语音模型或推理侧的核心创始人。团队可以外采模型，这意味着它很难在模型层建立 MosMos 那种自研优势，护城河要落在入口和工作流上。

公开履历里，Long Chen 从 2026 年 3 月起以联合创始人身份出现；公司博客在 5 月发布融资；招聘信息称产品在 8 月已上线；11 月 29 日拿到 Product Hunt 当日第一（媒体口径）。这几个时间点放在一起看，公司从成立到被市场看见只用了不到一年，节奏不慢。

## 产品：听写、润色、编辑和执行

{{< fig "diagrams/01-capability-pipeline.svg" "Voice Cursor 的能力按输入处理顺序分五段，右侧两段是它相对纯听写工具多出的部分。" >}}

官网把 Voice Cursor 的能力分成五段：采集、识别、润色、编辑与执行、入口。真正拉开差异的是后两段。用户可以先说一句话，再对选中的文字下指令，让它改写、缩短、翻译或补细节；Action Mode（Beta）把指令变成跨 App 操作，例如在 Gmail 和 Linear 里执行动作，可选择先审后执行或直接执行。手机端还能远程控制 Claude Code（Beta）。

入口覆盖 macOS、iOS、Android 和 Chrome 扩展，定价页另外提到 Windows。Free 版有基础额度，Pro 是 $20/月或约 $144/年。VoiceKit 是独立硬件，售价 $99，年付用户赠送，基于 M5Stick S3，固件开放。

本机使用（单样本，2026-12-15）中还有一个官方演示不容易看出的问题：文字往往在停顿或松手后整段插入，没有系统输入法那种逐字上屏的组合态反馈（候选窗里尚未提交、随语音不断更新的文本）。官网的体验描述是「边说边出」。这个差异可能来自三点：Voice Cursor 是独立 App，窗口前没有输入法的预编辑控件；后处理依赖 LLM 对整段润色；产品优先保证最终文本质量。具体原因没有得到官方确认。本机实测只代表一台 Mac 和一次设置，官方演示可能用了不同版本；这个冲突是尽调项，不是对官方的定论。

对重度用户，这是硬伤。对做尽调的人，建议实测短句、长段落、修改已选文本三类场景的端到端延迟与上屏节奏，不要只看演示视频。

VoiceKit 首周 100 名用户、次日留存 100% 是公司口径，样本很小，只能当方向性参考。

## 赛道地图：五类玩家

{{< fig "diagrams/02-landscape-map.svg" "定性定位：横轴从把话变成字到替你把事做完，纵轴从单点工具到平台级入口，坐标不代表市场份额。" >}}

把语音输入按「离用户输入入口多近」与「替用户做多少事」两条轴展开，可以看到五类玩家。

| 类型 | 代表 | 核心优势 | 核心短板 |
|---|---|---|---|
| 系统输入法 | 豆包、微信、千问、讯飞 | 系统级入口、免费、组合态实时反馈、分发强 | 跨 App 编辑与执行弱，个性化与隐私顾虑 |
| 独立听写与语音键盘 | Wispr Flow、Typeless、Superwhisper、Aqua Voice、Willow Voice、MosMos、Voice Cursor | 润色质量、跨应用、场景化、迭代快 | 无系统入口，获客与留存成本高 |
| 会议记录与笔记平台 | Granola、Otter.ai、Plaud | 会议数据、工作流、团队客户 | 入口在会议，不在日常听写；正在反向补听写 |
| 平台级 Agent | OpenAI Skydive | 跨 App 执行、模型与平台资源 | 贵、额度制、仅 macOS、不是听写产品 |
| 模型与基础设施 | ElevenLabs、模思智能 MOSS 系列、Apple SpeechAnalyzer、各类 ASR/TTS 厂商 | 模型能力、行业客户、端侧能力 | 不直接掌握消费端入口 |

Voice Cursor 在独立工具里离平台级 Agent 最近。向左下，系统输入法和免费工具在挤压；向上，它需要靠移动端、硬件或垂直工作流站稳。会议记录平台（Granola、Otter）正在从另一侧进入听写，这条战线以前不在 Voice Cursor 的正面。

## 事件线：2022–2026

{{< fig "diagrams/03-timeline.svg" "2026 年赛道的关键节点：融资、产品发布和平台动作在几个月内互相咬合。" >}}

2026 年是融资与功能同时加速的一年。Wispr Flow 在 8 月完成 $280M B 轮，同一周推出 Notetaker；10 月 MosMos 拿到超 10 亿元 Pre-A，Otter.ai 拿到 $320M growth；10 月 29 日 Granola 上线免费听写；12 月 14 日 OpenAI 发布 Skydive。听写、会议记录和跨 App 执行三条线开始重叠。

| 时间 | 事件 | 对赛道的意义 |
|---|---|---|
| 2022-09-21 | OpenAI 开源 Whisper | 语音识别基座公开，听写能力开始商品化 |
| 2023-04-14 | Granola 种子轮 $4.25M | 会议记录作为独立产品被验证 |
| 2023-06 | Plaud Note 在 Kickstarter 开放预订 | 录音硬件 + 转写/摘要模式成立 |
| 2023-07 | Superwhisper 开始开发 | 本地 Whisper 的个人开发者产品出现 |
| 2024 年初 | Aqua Voice 进入 YC W24 | 语音编辑/听写产品进入孵化器 |
| 2024-10 | Granola Series A $20M | 会议记录进入规模化阶段 |
| 2025-06-09 | Apple 发布 SpeechAnalyzer / DictationTranscriber | 端侧转写与 volatile results 成为系统 API |
| 2025-06-24 | Wispr Flow Series A $30M；Flow iOS 上线 | 听写产品向移动端扩展；累计融资 $56M |
| 2025-08 | Typeless 上线 | 轻量听写以更低价格进入 |
| 2025-11-12 | Willow Voice iOS 语音键盘被 TechCrunch 报道 | 移动端 voice keyboard 受到关注 |
| 2025-11-24 | 豆包输入法正式上线 | 系统输入法用语音键盘争夺入口 |
| 2025-12-05 | Meta 宣布收购 Limitless | 语音可穿戴并入平台公司；Rewind 随后下线 |
| 2026-02-04 | ElevenLabs Series D $500M，估值 $11B | 语音模型基础设施继续吸金 |
| 2026-03 | Typeless Seed（金额未披露） | 听写赛道融资仍在继续 |
| 2026-03-25 | Granola Series C $125M，估值 $1.5B | 会议记录平台化，开始反向做听写 |
| 2026-04-01 | 模思智能天使轮数亿元 | 中文语音输入与模型团队获得资金 |
| 2026-05-07 | 千问电脑版上线 AI 语音输入法 | 系统级入口继续加语音输入 |
| 2026-05-22 | Voice Cursor 宣布 $8M 种子轮 | 本报告研究对象；宿华个人领投 |
| 2026-06-16 | Plaud 宣布 ARR $100M、用户超 200 万 | 硬件 + 订阅模式得到规模验证 |
| 2026-08-05 | Wispr Flow 推出 Notetaker | 从听写扩展到会议记录 |
| 2026-08-17 | Wispr Flow Series B $280M，估值 $2B | 听写赛道出现明确资本领跑者；累计 $361M |
| 2026-08-23 | Willow Voice 完成 $4.2M 种子轮 | 移动 voice keyboard 继续融资 |
| 2026-09-08 | 豆包输入法 Windows 版上线 | 系统输入法跨端覆盖 |
| 2026-09-16 | Plaud 宣布新加坡 APAC 总部 + S$20M 投资 | 录音硬件向亚太扩张 |
| 2026-09-19 | MosMos 登陆 Product Hunt | 中文本地/离线听写产品获得国际曝光 |
| 2026-10-06 | Aqua Voice 上线 Android | 听写产品补齐桌面/移动平台 |
| 2026-10-12 | 模思智能完成超 10 亿元 Pre-A | 中文语音输入赛道单笔大额融资 |
| 2026-10-20 | Otter.ai 获 $320M growth 融资 | 会议记录平台加速企业化 |
| 2026-10-22 | 讯飞输入法 16.0 发布 | 系统输入法从“记录”走向“意图成稿” |
| 2026-10-29 | Granola 上线免费语音听写 | 会议记录厂商反向进入听写，价格压力上升 |
| 2026-11-12 | Wispr Flow 在 Voice Arena 听写评测中列第一 | 质量竞争仍在继续；zero-edit 79.4% |
| 2026-11-24 | Wispr Flow 发布 Canto-2 | 自研语音模型继续迭代 |
| 2026-11-29 | Voice Cursor 登顶 Product Hunt 当日第一 | 分发上的单点胜利，但不等于留存 |
| 2026-12-02 | Willow Voice 上线 Android | 移动端多平台补齐 |
| 2026-12-14 | OpenAI 发布 Skydive | 平台级 Agent 从“听写”向“执行”下沉 |

事件线给出三个结论：

1. **融资正在向已证明收入或工作流的公司集中。** Wispr Flow、Granola、Otter、Plaud 都有明确的付费场景；Voice Cursor 还处在验证阶段，资金差距会直接影响投放、模型采购和招聘速度。
2. **产品优势的保鲜期变短。** Wispr Flow 在 8 月推出 Notetaker，Aqua 在 11 月推出 Notetaker，Granola 在 10 月 29 日上线免费听写。听写、会议、执行之间的功能边界在几个月内被抹平。
3. **Voice Cursor 的节奏不慢，但入场更晚。** 3 月联合创始人公开履历出现，5 月宣布种子轮，8 月产品上线，11 月拿到 Product Hunt 第一。它面对的是 2025 年就开始融资和移动化、2026 年已经有会议/执行能力的对手。

## 资本位置

{{< fig "diagrams/04-funding-rounds.svg" "最近一轮公开融资对比：Voice Cursor 的 $8M 与头部玩家差一到两个数量级，图中使用对数刻度。" >}}

最近一轮公开融资里，Otter.ai 的 $320M growth、Wispr Flow 的 $280M B 轮、MosMos 的超 10 亿元 Pre-A、Granola 的 $125M C 轮都在 Voice Cursor 的 $8M 之上。Plaud 没有披露 2026 年新一轮的具体金额，但 2026 年 5 月有报道称其估值约 $2B；2025 年中的腾讯投资对应估值约 $1B。Aqua Voice 的口径从 $500K 可转债到 $2.75M seed 都有；Typeless 的金额没有披露；Superwhisper 没有外部融资。

融资规模不等于胜负，但决定了能买多少时间。Wispr Flow 可以用 B 轮资金做模型、做营销、做团队客户；MosMos 可以用 Pre-A 做渠道和出海；Granola 可以把语音听写作为免费功能送出去。Voice Cursor 的 $8M 很难在三件事上同时投入，必须先选一个最有把握的场景。

## 竞品动态：谁在压价格、入口和场景

### Wispr Flow

Wispr Flow 是 2026 年听写赛道资金最充足的公司。2025 年 6 月完成 $30M A 轮（Menlo Ventures 领投，累计 $56M），2026 年 8 月 17 日完成 $280M B 轮、估值 $2B（Menlo Ventures 领投，Notable、PLUS Capital 等参投，累计 $361M）。官方称用户累计说出 60B words；2026 年 11 月 12 日在 Voice Arena 的 10 款 Mac 听写 App 评测中排第一，79.4% 的输出无需编辑。

产品从听写扩到了会议。2026 年 8 月 5 日推出 Notetaker，覆盖 Mac/Windows，能加入 Zoom、Meet、Teams、Slack huddle，利用个人词典、Slack 和日历上下文生成摘要、决定与待办，并把结果通过 MCP 导出到 Claude 或 ChatGPT。11 月 18 日 Notetaker 上 iPhone；11 月 24 日发布 Canto-2，称 14 种语言的词错误率比 Canto-1 降低 36%，英语降低超过 15%。

现价是 Free（每周听写额度，Notetaker 30 天历史）、Pro $15/月（年付 $12/月）、Growth $23 限制席或 $33 全席（年付 $18/$26）、Enterprise 定制；平台覆盖 Mac、Windows、iPhone、iPad、Android。对 Voice Cursor 的含义是：听写、会议和团队协作被打包进同一个套餐，且资金更足，正面竞争团队客户会很难。

### MosMos（模思智能 MOSI.AI）

创始人邱锡鹏是复旦大学教授，也是「复旦 MOSS 之父」。MosMos 把桌面语音输入、会议纪要和 AI 助手放在一起；底层还有 MOSS-Live 全双工语音/视频交互、MOSS-TTS、MOSS-Transcribe-Diarize、MOSS Create 和 API 平台。

2026 年 10 月 12 日，模思智能宣布完成超 10 亿元人民币 Pre-A，华控基金领投，国开科创、上海科创基金、新微资本、徐汇资本、追光硬科技创投、临港策源基金等参与，老股东元禾控股、上海国投旗下上海科创集团、星连资本继续投资。此前它在 4 月 1 日宣布天使轮数亿元，上海未来产业基金与 IDG 领投。

MosMos 支持 macOS 15+（Apple 芯片）和 Windows 10/11，iOS 即将推出；识别在本地，离线可用；主打「边说边看」实时上屏、润色三档、专属热词、按场景设风格，以及多人逐字稿、会议总结与待办提取。当前服务条款写明没有付费套餐（[产品页](https://mosmos.io/zh.html)，截至 2026-12-15）。

它的优势集中在中文本地化、离线、会议和免费；Voice Cursor 的优势在多语言、跨 App 编辑与执行、移动端与硬件。内地市场如果 MosMos 保持免费，Voice Cursor 的 $20/月很难正面对打。

### Granola

Granola 原本是会议记录产品，2026 年 3 月 25 日以 $1.5B 估值完成 $125M C 轮，Index Ventures 领投，Kleiner Perkins、Lightspeed、Spark、NFDG 跟投。10 月 29 日，它上线了 Voice typing：对全部 Granola 用户免费、无词数上限，按一下键就能在任意 App 里说话，文本会经过清理和格式化后插入。发布时支持 Mac，后续页面列出 Mac、Windows 和 iOS，Android 即将推出。

这条动作直接改变了 Voice Cursor 的竞争环境。用户如果只想在邮件、Slack 和文档里说话输入，Granola 的免费听写足够；Voice Cursor 的 $20/月需要证明「听写之后」的编辑和执行值这个价。Granola 还有会议上下文和 MCP/API，往企业工作流走的路径比 Voice Cursor 更宽。

### Aqua Voice

Aqua Voice 在 2026 年补得很快。它 2023 年由 Finnian Brown、Jack McIntire 创立，YC W24；融资口径有冲突（CB Insights/Tracxn 记 $500K 可转债，Simplify 记累计 $2.4M，AInvest 记约 $2.75M seed，另有 Peter Thiel、Rice Capital 个人投资）。10 月 6 日上线 Android，覆盖 Mac、Windows、iPhone、Android。

产品包括 Avalon 模型、Edit Mode、Deep Context、MCP/CLI、Aqua Pen/Pet；11 月上线 Notetaker，没有机器人入会，首 3 场免费，Pro 每月 3 场，Max/Business 不限，可连接 Claude/ChatGPT。11 月 10 日上线 Max 套餐，包含 Realtime Mode 和 Voice Commands。价格是 Free 2,000 words 加前 3 场会议，Pro $10/月（年付，月付 $12），Max $19/月（年付，月付 $24），Business $19/席/月（年付，月付 $24，至少 2 席）。

Aqua 的组合会吸走想要「听写 + 会议」一体化的人，价格也比 Voice Cursor 低。Voice Cursor 的 Action Mode 更激进，但要用真实使用频率证明跨 App 执行是刚需。

### Willow Voice

Willow 的切口是移动端语音键盘。创始人 Allan Guo、Lawrence Liu 是 Stanford dropout，Willow 参加 YC S2024 后进入 S2025；2025 年推出 iOS 语音键盘，11 月 12 日被 TechCrunch 报道，公司称用户环比增长约 50%/月。2026 年 8 月 23 日完成 $4.2M 种子轮，BoxGroup 领投，Goodwater、Burst、Liquid 2 参投，累计约 $4.5M。

价格是 Free、Individual Pro $15/月（年付 8 折）、Team Pro $12/user/月（至少 3 席）、Enterprise 定制；平台 Mac、Windows、iOS，Android 在 12 月 2 日上线，延迟约 200ms。它不需要跨 App 执行，也能在短信、邮件、社交这些高频场景站住。Voice Cursor 的移动端优势会被它稀释。

### Typeless

Typeless 由 Stanford 华人团队在 2024 年创立（CEO Huang Song，前 Apple/Google/LinkedIn），总部 Palo Alto，自称「The Voice OS Company」。2026 年 3 月完成种子轮，投资方包括 Hat-Trick Capital 和 StartX，金额未披露；第三方有「约 €1.7M / 真格」等不同说法，不能当确定数。注意：Doctolib 收购的 Typless 是医疗语音公司，不是 Typeless。

产品支持 100+ 语言、按 App 语气、个人词典、翻译、Ask anything、Whisper mode。价格是 Free（每周词数限制）、Pro $12/月（年付）或 $30/月（月付）、Enterprise 定制。Typeless 体量不大，但它用低价和轻量体验拉低用户对听写的付费预期。

### 本地工具：Superwhisper、Spokenly、Handy

Superwhisper 是自举公司的代表。SuperUltra Inc. 在 2023 年 7 月由 Neil Chudleigh 开始开发，没有外部融资；2026 年 5 月的数据是数十万 WAU、七位数年收入。免费版可用本地 Whisper 模型，Pro 是 $8.49/月、$84.99/年或 $249.99 买断，覆盖 Mac、Windows、iPhone 和 iPad。MacWhisper 同样是本地转写、无外部融资；Spokenly 用本地模型/BYOK 免费，Pro $9.99/月或 $99.99/年，并提供一个给 coding agent 的本地 MCP server；Handy 是开源跨平台本地语音输入。

这些产品证明「本地 + 买断 + 隐私」在听写市场能形成付费。MosMos 把本地识别当核心卖点，Apple 把端侧转写做成系统 API。Voice Cursor 目前没有本地/离线叙事，这是结构性缺口。

### 系统输入法

豆包输入法在 2025 年 11 月 24 日正式上线，2026 年 9 月 8 日推出 Windows 版；千问在 2026 年 5 月 7 日把 AI 语音输入法放到 PC 端；讯飞输入法在 2026 年 10 月 22 日发布 16.0，把语音输入从「忠实记录」推进到「表达成稿」和「意图成稿」。微信输入法和百度输入法继续提供语音转文字、方言和离线能力。

它们的优势是系统级分发、免费、真正的组合态实时反馈；短板在跨 App 编辑与执行、个性化以及语音上传的隐私顾虑。Voice Cursor 更现实的路径，是把跨 App 深度工作流做深。

### OpenAI Skydive

2026 年 12 月 14 日发布，放在 ChatGPT 的 macOS 桌面 App 里，模型是 GPT-6.1 Terra。桌面视频流和原生音频流直接进入模型，用户还在说话时它就开始执行操作。OpenAI 公布的数字是：比旧 computer use 快 10 倍以上，最快模式 26 倍；OSWorld 2.1 的平均单项任务从 11 分钟降到约 2 分钟。

开放范围仅限 macOS。可用档位是 Pro 100 / 200 / 500（欧洲经济区、英国、瑞士的 Pro 用户不可用）与 Business Premium 席位，Pro 约 $100 / $200 / $500 每月；额度与 ChatGPT Work 和 Codex 共享。

它覆盖 Action Mode 的跨 App 操作和一部分「改选中文本」类语音指令，不覆盖移动端、硬件、逐 App 润色、100+ 语言听写（见[功能页](https://voicecursor.ai/features)），也不做 $20 价位的轻量听写入口。短期它不会替代 Voice Cursor，但会吸走愿意付 $100+ 的 Pro 用户里的跨 App 自动化需求。

### 邻接赛道：会议记录、硬件与模型

Otter.ai 在 2026 年 10 月 20 日拿到 General Catalyst Customer Value Fund 的 $320M growth 融资，继续做企业增长和国际化；Plaud 在 2026 年 6 月 16 日宣布 ARR $100M、用户超 200 万，产品是 Note、Note Pro、NotePin S 等录音硬件；Limitless 在 2025 年 12 月被 Meta 收购，Rewind 随后下线，Meta 据报在 2026 年基于 Limitless 技术做 AI pendant；ElevenLabs 在 2026 年 2 月完成 $500M D 轮、估值 $11B，9 月员工 tender 对应估值 $22B，11 月有报道称在洽谈 2027 年 $33B 估值。

这些玩家不直接和 Voice Cursor 抢听写按钮，但会影响三件事：会议和企业采购的入口（Otter）、硬件与可穿戴的形态（Plaud、Meta）、语音能力的成本与上限（ElevenLabs）。平台能力也在变便宜：OpenAI 在 2022 年开源 Whisper，Apple 在 WWDC25 把 SpeechAnalyzer 做成系统 API。

## 价格与能力对照

| 产品 | 最新公开融资 | 免费版 | 个人付费 | 平台 |
|---|---|---|---|---|
| Voice Cursor | $8M 种子轮（2026-05） | 有 | Pro $20/月或约 $144/年 | macOS、iOS、Android、Chrome（提及 Windows） |
| Wispr Flow | $280M B 轮（2026-08），累计 $361M | 有（每周额度） | Pro $15/月，年付 $12/月 | Mac、Windows、iPhone、iPad、Android |
| MosMos | 超 10 亿元 Pre-A（2026-10） | 当前免费 | 暂无 | macOS 15+（Apple 芯片）、Windows 10/11，iOS 即将 |
| Aqua Voice | 口径冲突：约 $0.5–2.75M | 2,000 words + 前 3 场会议 | Pro $10/月（年付）；Max $19/月（年付） | Mac、Windows、iPhone、Android |
| Granola | $125M C 轮（2026-03），估值 $1.5B | 免费，含语音听写 | Business / Enterprise 付费 | Mac、Windows、iOS（Android 即将） |
| Willow Voice | $4.2M seed（2026-08） | 有 | Pro $15/月；Team $12/user/月 | Mac、Windows、iOS、Android |
| Typeless | Seed（2026-03，金额未披露） | 有（每周词数限制） | Pro $12/月（年付）或 $30/月 | 多平台，未逐一核实 |
| Superwhisper | 无外部融资 | 有（本地 Whisper） | Pro $8.49/月、$84.99/年、$249.99 买断 | Mac、Windows、iPhone、iPad |
| OpenAI Skydive | 母公司 OpenAI | 否 | Pro $100/200/500 每月；Business Premium | 仅 macOS |

能力对比集中在三处：实时反馈、本地/离线和跨 App 执行。Voice Cursor 在跨 App 编辑与执行、移动端和硬件上领先；Wispr Flow 在资本、会议记录和团队客户上领先；MosMos 在中文、本地/离线、免费上领先；Granola 在免费听写和会议入口上领先；Skydive 把跨 App 执行推到平台级。系统输入法在入口和实时组合态上有天然优势。

| 能力 | Voice Cursor | Wispr Flow | MosMos | Aqua Voice | Granola | Superwhisper | OpenAI Skydive |
|---|---|---|---|---|---|---|---|
| 实时听写/上屏 | 官方称边说边出；用户实测停顿后整段插入（冲突待核实） | 组合态未核实 | 是（边说边看） | 未核实 | 听写产品，卖点是润色 | 本地模型，未核实 | 边说边执行（非听写） |
| 本地/离线 | 未宣传 | 未查到 | 是（本地识别） | 未查到 | 未查到 | 是 | 否 |
| 去口头禅/润色 | 有 | 有 | 有（三档） | 有（Edit Mode） | 有 | 有（AI 模式） | 不适用 |
| 热词/词典 | 有 | 有 | 有 | 有（个人词典） | 有（会议上下文） | 有 | 无 |
| 选中文本语音编辑 | 有 | 未查到 | 未明确 | 有（Edit Mode） | 未核实 | 未查到 | 通过 UI 操作 |
| 会议纪要 | 未宣传 | 有（Notetaker） | 有（逐字稿/总结/待办） | 有（Notetaker） | 核心能力 | 有（Pro） | 无 |
| 跨 App 执行/Agent | Action Mode（Beta）；手机控 Claude Code | 无 | AI 助手，非跨 App 操作 | 有限（MCP/CLI） | MCP/API | 无 | 核心能力 |
| 移动端 | iOS、Android | iPhone、iPad、Android | iOS 即将 | iPhone、Android | iOS（Android 即将） | iPhone、iPad | 无 |
| 硬件 | VoiceKit | 无 | 无 | Aqua Pen/Pet | 无 | 无 | 无 |
| 语言 | 100+ | 多语言 | 中文优化为主 | 多语言 | 多语言 | Whisper 多语言 | 多语言界面 |

空白和「未核实」表示公开资料未明确，不代表产品一定不支持。

## 判断

按公开信息看，Voice Cursor 的产品方向合理，护城河尚浅。它把听写、编辑和执行放在一个入口里，价格比 Skydive 低一个数量级，移动端和 VoiceKit 给了它系统输入法没有的形态。短板同样清楚：实时反馈弱，没有本地/离线宣传，资金规模与 Wispr Flow、MosMos、Granola 不在一个量级，品牌刚起步。按优先级，实时反馈是短期第一硬伤，本地/离线是第二层的结构性缺口。

更关键的变量是平台和竞争动作。Skydive 如果扩展平台或降价，Action Mode 的差异化会被压缩；Granola 如果保持免费且无上限的听写，Voice Cursor 的 $20/月会遇到更直接的替代；MosMos 如果进入英文市场，价格和本地/离线的压力会同时出现；Wispr Flow 把 Notetaker 捆进套餐，会削弱 Voice Cursor 的团队故事。

Voice Cursor 能守住的位置是跨应用编辑、移动与硬件入口、可负担价格，前提是先把实时体验、隐私叙事和垂直工作流补上。$8M 的融资规模决定了它不能同时打三场仗，必须在接下来的一到两个季度里选出一个能证明留存和付费的场景。

## 给不同读者的行动清单

如果你在评估投资：

1. **先看留存与频率。** 7 日/30 日留存、DAU/MAU（日活/月活）、Action Mode 使用率、VoiceKit 的 30 日留存。
2. **再看单位经济。** 云推理成本 / ARPU、毛利率、付费转化、团队版续费。
3. **体验要按场景测。** 短句、长段落、编辑已选文本三类场景的延迟与上屏节奏；与 Wispr、Granola、MosMos 做盲测。
4. **平台依赖要拆开。** macOS 占比、第三方模型依赖、Apple/OpenAI 平台政策变化的风险。
5. **竞品反应要有预案。** Wispr 捆绑 Notetaker、Granola 免费听写、MosMos 进入英文市场、Skydive 扩平台时的应对。

如果你在做产品：

1. **先修实时体验**（2 周–1 个月）：本地预编辑浮层或流式上屏，提供「即时插入 / 智能润色」开关，公开端到端延迟。
2. **补本地/离线与隐私叙事**（1 个季度）：至少提供离线或本地识别模式，并明确数据处理说明。
3. **放大入口差异**（1–2 个季度）：把 iOS、Android 与 VoiceKit 做成连续体验，词典、语气和工作流能跨端迁移。
4. **切垂直工作流**（1–2 个季度）：编程、客服、销售、医疗文书，给出可量化的效率案例。
5. **守住价格带**（持续）：保留免费层和 $20/月，推年付、团队版或用 VoiceKit 提高续费。

## 方法与来源

信息来自官网、融资公告、应用商店、媒体报道和第三方数据库，调研日期是 2026-12-15。除本机使用观察外，没有对各家产品逐一做功能实测；表格里写「未核实」的地方表示公开资料不足。价格可能变动，本文不构成投资建议。选样标准是直接争抢桌面或移动听写入口、在同一价格带提供跨 App 执行，或已经从会议记录/平台侧进入听写的玩家；专业医疗/法律转写、纯 API 厂商没有列入对比。

### 主要来源

1. **Voice Cursor**：[官网定价](https://voicecursor.ai/pricing)、[功能](https://voicecursor.ai/features)、[$8M 种子轮公告](https://voicecursor.ai/blogs/voicecursor-raises-8-million)、[创始人介绍](https://voicecursor.ai/about/founder-long-chen)、[公司信息](https://voicecursor.ai/about/company)、[招聘信息](https://www.liepin.com/job/1977555249.shtml)、[Product Hunt](https://www.producthunt.com/products/voice-cursor)
2. **MosMos / 模思智能**：[产品页](https://mosmos.io/zh.html)、[模思智能官网](https://mosmos.moss.cn/)、[Pre-A 融资（上海证券报）](https://www.cnstock.com/commonDetail/800692)、[融资报道（投资界）](https://news.pedaily.cn/202610/561537.shtml)、[天使轮报道](https://news.qq.com/rain/a/20260401A033SJ00)、[Product Hunt](https://www.producthunt.com/products/mosmos)、[MOSS-Live 1.1](https://platform.moss.cn/promotion/?id=7)
3. **Wispr Flow**：[Series B](https://wisprflow.ai/post/series-b)、[Series A](https://wisprflow.ai/post/wispr-raises-series-a)、[Notetaker](https://wisprflow.ai/post/wispr-flow-notetaker)、[定价](https://wisprflow.ai/pricing)、[Canto-2](https://wisprflow.ai/post/introducing-canto-2)、[Voice Arena](https://wisprflow.ai/research/voice-arena)
4. **Aqua Voice**：[定价](https://aquavoice.com/pricing)、[产品索引](https://aquavoice.com/llms.txt)、[Notetaker](https://aquavoice.com/blog/introducing-aqua-notetaker)、[Android 上线](https://www.businesswirenews.com/news/home/20261006971603/en/Aqua-Voice-Brings-Its-AI-Dictation-App-to-Android)
5. **Granola**：[Series C](https://www.granola.ai/blog/series-c)、[Voice typing](https://www.granola.ai/voice-typing)、[定价](https://www.granola.ai/pricing)、[语音听写报道](https://www.itsdw.cn/news/41834.html)
6. **Willow Voice**：[融资（Dealroom）](https://dealroom.co/news/146403-willow-voice-raises-4-2m-seed/)、[iOS 键盘（TechCrunch）](https://techcrunch.com/2025/11/12/willows-voice-keyboard-lets-you-type-across-all-your-ios-apps-and-actually-edit-what-you-said/)、[定价](https://help.willowvoice.com/en/articles/12854184-willow-pricing-plans-overview)、[Android 上线](https://www.aiposthub.com/willow-android-voice-dictation-free-plan-chinese-guide/)
7. **Typeless / Superwhisper**：[Typeless 定价](https://www.typeless.com/pricing)、[Superwhisper 计费](https://superwhisper.com/docs/billing/plans)、[Spokenly 开源](https://spokenly.app/open-source)
8. **系统输入法**：[千问输入法](https://www.alibabacloud.com/en/press-room/alibaba-introduces-qwen-input-method-for-pc)、[豆包输入法](https://www.stdaily.com/web/gdxw/2025-11/24/content_436901.html)、[豆包 Windows 版](https://www.163.com/dy/article/L6BBOS300511CPVM.html)、[讯飞输入法 16.0](https://news.pconline.com.cn/2145/21452451.html)
9. **OpenAI Skydive**：[官方发布](https://openai.com/index/meet-skydive/)、[使用与额度说明](https://help.openai.com/zh-hans-cn/articles/20001745-using-skydive-on-your-mac)、[36 氪报道](https://eu.36kr.com/zh/p/4112662698002179)
10. **邻接赛道**：[Otter $320M](https://staging.otter.ai/blog/general-catalyst-backs-otter-ais-voice-ai-ambitions-with-320m-growth-investment)、[Plaud 估值与融资](https://eu.36kr.com/en/p/3799129165863937)、[Plaud ARR](https://plaud.se/en/blog/plaud-100-million-arr-2-million-users)、[Limitless 被 Meta 收购](https://www.limitless.ai/)、[ElevenLabs Series D](https://elevenlabs.io/blog/series-d)、[Apple SpeechAnalyzer](https://developer.apple.com/cn/videos/play/wwdc2025/277/)、[OpenAI Whisper](https://openai.com/index/whisper/)
