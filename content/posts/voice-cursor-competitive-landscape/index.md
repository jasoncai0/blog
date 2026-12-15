---
title: "Voice Cursor 与语音输入赛道：从听写工具到语音执行入口"
date: "2026-12-15T17:20:00+08:00"
summary: "Voice Cursor 于 2026 年 5 月 22 日完成 800 万美元种子轮，宿华个人领投；截至 12 月 15 日无后续公开轮次。系统输入法守住入口，MosMos 用免费、本地离线与会议功能抬高门槛，OpenAI Skydive 把语音执行推到平台层，Voice Cursor 的位置在跨应用编辑、移动端与硬件。"
description: "Voice Cursor 的 $8M 种子轮、MosMos 超 10 亿元 Pre-A、OpenAI Skydive 发布，以及 Wispr Flow、Typeless、Superwhisper 与系统输入法的对比。"
tags: ["industry"]
slug: "voice-cursor-competitive-landscape"
---

Voice Cursor 有没有融资、在语音输入赛道里站什么位置，是这篇文章要回答的两个问题。答案分别是：2026 年 5 月 22 日宣布完成 800 万美元种子轮，快手创始人宿华以个人身份领投，截至 2026 年 12 月 15 日没有查到后续公开轮次；它站在独立听写工具和平台级 Agent 之间，靠跨应用编辑、移动端与硬件找差异化。

融资信息来自[公司公告](https://voicecursor.ai/blogs/voicecursor-raises-8-million)和多家媒体报道。第三方数据库的口径有冲突：Tracxn 仍标注「未融资」，UniqueBase / Xiniu Data 把同一笔种子轮记到 2026-08-18。前者更像数据未更新，后者可能是入库时间误差，下面以官方公告为准。

把融资放回赛道看，Voice Cursor 的位置比单个产品复杂。系统输入法守着入口，MosMos 用免费和本地离线压低价格预期，OpenAI Skydive 则把语音执行推到平台层。下面用公开资料梳理它们的位置。

## 公司画像与融资

Voice Cursor 的经营主体是 SIGNAL RATIO INC.，总部位于旧金山，2026 年成立。联合创始人是 Long Chen（陈龙，CEO）和 Henry Song。官方披露的种子轮是 800 万美元，由宿华个人领投；估值、跟投方和融资后的估值都没有公开。

Long Chen 的经历集中在产品与增长：百度 NLP、微软、Square；2019 年创办北京鳄梨科技（AI 招聘），拿过红杉中国、金沙江创投、奇绩创坛、顺为资本的钱；公司被字节跳动收购后，他做过飞书产品副总裁。Henry Song 是伯克利计算机背景，做过 GPTBang 和 Skylow，与奇绩创坛、真格基金有交集。

公开资料里没有看到语音模型或推理侧的核心创始人。团队可以外采模型，这意味着它很难在模型层建立 MosMos 那种自研优势，护城河要落在入口和工作流上。

## 产品：听写、润色、编辑和执行

{{< fig "diagrams/01-capability-pipeline.svg" "Voice Cursor 的能力按输入处理顺序分五段，右侧两段是它相对纯听写工具多出的部分。" >}}

官网把 Voice Cursor 的能力分成五段：采集、识别、润色、编辑与执行、入口。真正拉开差异的是后两段。用户可以先说一句话，再对选中的文字下指令，让它改写、缩短、翻译或补细节；Action Mode（Beta）把指令变成跨 App 操作，例如在 Gmail 和 Linear 里执行动作，可选择先审后执行或直接执行。手机端还能远程控制 Claude Code（Beta）。

入口覆盖 macOS、iOS、Android 和 Chrome 扩展，定价页另外提到 Windows。Free 版有基础额度，Pro 是 $20/月或约 $144/年。VoiceKit 是独立硬件，售价 $99，年付用户赠送，基于 M5Stick S3，固件开放。

官网与媒体报道里能看到的早期信号：2026 年 8 月公开发布（[招聘信息](https://www.liepin.com/job/1977555249.shtml)口径），Product Hunt 2026-11-29 当日第一（[Product Hunt 页面](https://www.producthunt.com/products/voice-cursor)，媒体口径），VoiceKit 首周 100 名用户、次日留存 100%（公司口径，未见独立来源）。样本都很小，只能当方向性参考。

本机使用（单样本，2026-12-15）中还有一个官方演示不容易看出的问题：文字往往在停顿或松手后整段插入，没有系统输入法那种逐字上屏的组合态反馈（候选窗里尚未提交、随语音不断更新的文本）。官网的体验描述是「边说边出」。这个差异可能来自三点：Voice Cursor 是独立 App，窗口前没有输入法的预编辑控件；后处理依赖 LLM 对整段润色；产品优先保证最终文本质量。具体原因没有得到官方确认。

对重度用户，这是硬伤。对做尽调的人，建议实测短句、长段落、修改已选文本三类场景的端到端延迟与上屏节奏，不要只看演示视频。

## 赛道地图：四类玩家

{{< fig "diagrams/02-landscape-map.svg" "定性定位：横轴从把话变成字到替你把事做完，纵轴从单点工具到平台级入口，坐标不代表市场份额。" >}}

把语音输入按「离用户输入入口多近」与「替用户做多少事」两条轴展开，可以看到四类玩家。

| 类型 | 代表 | 核心优势 | 核心短板 |
|---|---|---|---|
| 系统输入法 | 豆包、微信、千问 | 系统级入口、免费、组合态实时反馈、分发强 | 跨 App 编辑与执行弱，个性化与隐私顾虑 |
| 独立听写工具 | Wispr Flow、Typeless、Superwhisper、MosMos、Voice Cursor | 润色质量、跨应用、场景化、迭代快 | 无系统入口，获客与留存成本高 |
| 平台级 Agent | OpenAI Skydive | 跨 App 执行、模型与平台资源 | 贵、额度制、仅 macOS、不是听写产品 |
| 模型与基础设施 | 模思智能 MOSS 系列、各类 ASR/TTS 厂商 | 模型能力、行业客户 | 不直接掌握消费端的输入入口 |

Voice Cursor 在单点工具里离平台级 Agent 最近。向左下，系统输入法和免费工具在挤压；向上，它需要靠移动端、硬件或垂直工作流站稳。它必须回答「为什么不用系统输入法」。

## 竞品：谁在压它的价格、入口和场景

### MosMos（模思智能 MOSI.AI）

创始人邱锡鹏是复旦大学教授，也是「复旦 MOSS 之父」。MosMos 把桌面语音输入、会议纪要和 AI 助手放在一起；底层还有 MOSS-Live 全双工（可同时说和听）语音/视频交互、MOSS-TTS、MOSS-Transcribe-Diarize、MOSS Create 和 API 平台。

2026-10-12，模思智能宣布完成超 10 亿元人民币 Pre-A（A 轮之前的一轮融资），华控基金领投，国开科创、上海科创基金、新微资本、徐汇资本、追光硬科技创投、临港策源基金等参与，老股东元禾控股、上海国投旗下上海科创集团、星连资本继续投资。

MosMos 支持 macOS 15+（Apple 芯片）和 Windows 10/11，iOS 即将推出；识别在本地，离线可用；主打「边说边看」实时上屏、润色三档、专属热词、按场景设风格，以及多人逐字稿、会议总结与待办提取。当前服务条款写明没有付费套餐（[产品页](https://mosmos.io/zh.html)，截至 2026-12-15）。

它的优势集中在中文本地化、离线、会议和免费；Voice Cursor 的优势在多语言、跨 App 编辑与执行、移动端与硬件。内地市场如果 MosMos 保持免费，Voice Cursor 的 $20/月很难正面对打。

### Wispr Flow

Wispr Flow 是成熟听写产品，这次没有进一步核实它的融资信息。Starter 免费，每月 100 分钟、单设备；Pro $15/月或 $144/年；Growth 团队版按席位收费，包含 Notetaker。它的位置在跨平台听写、上下文润色和团队协作，对 Voice Cursor 的威胁在英文市场和团队客户。

### Typeless

Typeless 的免费版有每周词数限制；Pro $12/月（年付）或 $30/月（月付）；Enterprise 定制。媒体称其获得真格基金与 StartX 支持。它的作用是把听写的付费预期往下拉。

### Superwhisper

Superwhisper 免费版可以用本地 Whisper 模型；Pro $8.49/月、$84.99/年或 $249.99 买断，覆盖 Mac、Windows、iPhone 和 iPad，Pro 含云端模型、AI 模式与会议/文件转写。它证明了「离线 + 买断」在听写市场是有效卖点，这也是 Voice Cursor 目前缺的一环。

### 系统输入法

豆包输入法（字节）、微信输入法（腾讯）和千问输入法（阿里，2026 年 5 月起在 PC 端加入语音输入）占据默认入口。它们的优势是系统级分发、免费和真正的组合态实时反馈；短板在跨 App 编辑与执行、个性化以及语音上传的隐私顾虑。Voice Cursor 更现实的路径，是把跨 App 深度工作流做深。

### OpenAI Skydive

2026-12-14 发布，放在 ChatGPT 的 macOS 桌面 App 里，模型是 GPT-6.1 Terra。桌面视频流和原生音频流直接进入模型，用户还在说话时它就开始执行操作。OpenAI 公布的数字是：比旧 computer use（模型直接操作电脑界面）快 10 倍以上，最快模式 26 倍；OSWorld 2.1（桌面电脑操作基准测试）的平均单项任务从 11 分钟降到约 2 分钟。

开放范围仅限 macOS。可用档位是 Pro 100 / 200 / 500（欧洲经济区、英国、瑞士的 Pro 用户不可用）与 Business Premium 席位，Pro 约 $100 / $200 / $500 每月；额度与 ChatGPT Work 和 Codex 共享。

它覆盖 Action Mode 的跨 App 操作和一部分「改选中文本」类语音指令，不覆盖移动端、硬件、逐 App 润色、100+ 语言听写（见[功能页](https://voicecursor.ai/features)），也不做 $20 价位的轻量听写入口。短期它不会替代 Voice Cursor，但会吸走愿意付 $100+ 的 Pro 用户里的跨 App 自动化需求。

## 价格与能力对照

| 产品 | 最新公开融资 | 免费版 | 个人付费 | 平台 |
|---|---|---|---|---|
| Voice Cursor | $8M 种子轮（2026-05） | 有 | Pro $20/月或约 $144/年 | macOS、iOS、Android、Chrome（提及 Windows） |
| MosMos | 超 10 亿元 Pre-A（2026-10） | 当前免费，无付费套餐 | 暂无 | macOS 15+（Apple 芯片）、Windows 10/11，iOS 即将 |
| Wispr Flow | 本次未核实 | 有（每月 100 分钟/单设备） | Pro $15/月或 $144/年 | Mac、Windows、iPhone |
| Typeless | 媒体称真格/StartX 支持 | 有（每周词数限制） | Pro $12/月（年付）或 $30/月 | 多平台，未逐一核实 |
| Superwhisper | 本次未核实 | 有（本地 Whisper） | Pro $8.49/月、$84.99/年、$249.99 买断 | Mac、Windows、iPhone、iPad |
| OpenAI Skydive | 母公司 OpenAI | 否 | Pro $100/200/500 每月，Business Premium | 仅 macOS |

能力差异集中在三处：实时反馈、本地/离线和跨 App 执行。Voice Cursor 在跨 App 编辑与执行、移动端和硬件上领先；MosMos 和 Superwhisper 在本地/离线；Skydive 把跨 App 执行推到平台级，模型资源和配额也更充足。系统输入法在入口和实时组合态上有天然优势。

## 2026 年关键事件

{{< fig "diagrams/03-timeline.svg" "2026 年语音输入赛道的关键事件，日期以官方公告和媒体报道为准。" >}}

时间线里最值得看的是节奏。3 月 Long Chen 以联合创始人身份出现在公开履历里，5 月 22 日宣布种子轮，8 月产品公开发布，11 月 29 日拿到 Product Hunt 当日第一；另一边，MosMos 在 9 月 19 日登陆 Product Hunt，10 月 12 日宣布 Pre-A，OpenAI 在 12 月 14 日发布 Skydive。Voice Cursor 融资和发布都更早，但面对的是融资体量更大、产品免费和大平台同时进场的局面。

## 判断

按公开信息看，Voice Cursor 的产品方向合理，护城河尚浅。它把听写、编辑和执行放在一个入口里，价格比 Skydive 低一个数量级，移动端和 VoiceKit 给了它系统输入法没有的形态。短板同样清楚：实时反馈弱，没有本地/离线宣传，资金规模与 MosMos 不在一个量级，品牌刚起步。

更关键的变量是平台动作。Skydive 如果扩展平台或降价，Action Mode 的差异化会被压缩；MosMos 如果进入英文市场，Voice Cursor 的 $20/月会遇到免费替代。Voice Cursor 能守住的位置是跨应用编辑、移动与硬件入口、可负担价格，前提是先把实时体验和隐私叙事补上。

## 给不同读者的行动清单

如果你在评估投资：

1. **留存与频率**：7 日/30 日留存、DAU/MAU（日活/月活）、Action Mode 使用率。
2. **单位经济**：云推理成本 / ARPU、毛利率、付费转化。
3. **体验指标**：短句、长段落、编辑已选文本三类场景的延迟与上屏节奏。
4. **平台依赖**：macOS 占比、第三方模型依赖程度。
5. **竞争反应**：MosMos 进入英文市场、Skydive 扩展平台时的应对方案。

如果你在做产品：

1. **先修实时体验**（2 周–1 个月）：本地预编辑浮层或流式上屏，提供「即时插入 / 智能润色」开关，公开端到端延迟。
2. **放大入口差异**（1–2 个季度）：把 iOS、Android 与 VoiceKit 做成连续体验。
3. **切垂直工作流**（1–2 个季度）：编程、客服、销售、医疗文书，给出可量化的效率案例。
4. **补隐私叙事**（1 个季度）：离线/本地模式，或至少明确数据处理说明。
5. **守住价格带**（持续）：保留免费层和 $20/月，推年付与团队版。

## 方法与来源

信息来自官网、融资公告、应用商店、媒体报道和第三方数据库，调研日期是 2026-12-15。除本机使用观察外，没有对各家产品逐一做功能实测；表格里写「未核实」的地方都表示公开资料不足。价格可能变动，本文不构成投资建议。选样标准是直接争抢桌面或移动听写入口，或在同一价格带提供跨 App 执行的玩家；专业医疗/法律转写、纯 API 厂商没有列入对比。

### 主要来源

1. **Voice Cursor**：[官网定价](https://voicecursor.ai/pricing)、[功能](https://voicecursor.ai/features)、[$8M 种子轮公告](https://voicecursor.ai/blogs/voicecursor-raises-8-million)、[创始人介绍](https://voicecursor.ai/about/founder-long-chen)、[公司信息](https://voicecursor.ai/about/company)、[招聘信息](https://www.liepin.com/job/1977555249.shtml)、[Product Hunt](https://www.producthunt.com/products/voice-cursor)
2. **MosMos / 模思智能**：[产品页](https://mosmos.io/zh.html)、[模思智能官网](https://mosmos.moss.cn/)、[Pre-A 融资（上海证券报）](https://www.cnstock.com/commonDetail/800692)、[融资报道（投资界）](https://news.pedaily.cn/202610/561537.shtml)、[Product Hunt](https://www.producthunt.com/products/mosmos)、[MOSS-Live 1.1](https://platform.moss.cn/promotion/?id=7)
3. **OpenAI Skydive**：[官方发布](https://openai.com/index/meet-skydive/)、[使用与额度说明](https://help.openai.com/zh-hans-cn/articles/20001745-using-skydive-on-your-mac)、[36 氪报道](https://eu.36kr.com/zh/p/4112662698002179)
4. **其他竞品**：[Wispr Flow 套餐](https://docs.wisprflow.ai/articles/9559327591)、[Typeless 定价](https://www.typeless.com/pricing)、[Superwhisper 计费](https://superwhisper.com/docs/billing/plans)、[千问输入法](https://www.alibabacloud.com/en/press-room/alibaba-introduces-qwen-input-method-for-pc)
