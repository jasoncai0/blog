---
title: "134 份 DESIGN.md 里的设计 Agent 契约层"
date: "2026-12-07T15:20:00+08:00"
summary: "把 awesome-design-md 的 134 份 DESIGN.md 拆成值、判断、绑定、缺口四层，落到 Lovart 的 brand.md、生成后 lint、缺口降级、编辑协议与反向抽取，再把 134 份规格变成遵守度与区分度的双轴评测集。再用五段口播演示契约层如何改写 prompt。含 7 张图。"
description: "awesome-design-md 的 134 份 DESIGN.md 能怎么用：YAML 值层、散文判断层、token 绑定、Known Gaps，设计 Agent 的 lint、缺口降级、编辑协议与双轴评测集，以及五段口播如何被改写成受约束的 prompt。"
tags: ["agent", "architecture", "evaluation"]
slug: "design-md-agent-contract"
---

一份品牌设计做完，海报会被保存，判断不会。哪块留白可以压到 24 像素、珊瑚色只准出现在主按钮、标题加粗会显得浮夸，这些结论多半躺在评审记录和设计师脑子里。下一次任务换个人或换一个会话，agent 从头猜一遍。

VoltAgent 的 awesome-design-md 把这部分写成了文件。仓库里 134 份 DESIGN.md，每份对应一个真实网站：YAML 定值，散文写规则，`{colors.primary}` 这样的引用把两边绑住。README 给的用法很简单，复制一份进项目，让 agent 照这个做。

它的视觉分析准不准不在讨论范围。对做设计 Agent 的人，更值得看的是结构：哪些能直接搬，搬进 Lovart 要补哪一层，134 份文件除了当风格模板还能干什么。

> 仓库数据取自 2026-12-07 的 main 分支，star 数 13.6 万。文中产品侧的阈值和耗时是默认值，不是线上实测；第四节的五段口播是构造的示例。

## 1. 它把设计知识拆成两份文档

仓库首页的分工表只有两行。AGENTS.md 给编码 agent，写项目怎么建：命令、目录、测试。DESIGN.md 给设计 agent，写项目长什么样：颜色、字体、组件、断点。两份都放项目根目录，谁需要谁读。

这个切法对 Lovart 不陌生。Lovart 是带画布的设计 Agent，Brand Kit 是它的品牌配置入口。Brand Kit 也在收集同一批信息，差别在形态。Brand Kit 是表单、上传和预设，DESIGN.md 是一份人能直接打开、改一行、看到 diff 的文本。表单擅长约束，文本擅长解释。

先看体量。134 个品牌目录，合计 3.9 MB 文本，单份中位 30 KB、595 行，最小 4 KB，最大 44 KB。134 份里 124 份带 YAML 头，字段固定为 colors、typography、rounded、spacing、components；正文共享七节主干：Overview、Colors、Typography、Layout、Components、Elevation & Depth、Shapes。

后来补的三节覆盖率依次下降：Responsive Behavior 53 份、Iteration Guide 52 份、Known Gaps 44 份。Do's and Don'ts 出现在 123 份里，共 856 条 Don't。剩下 10 份没有 YAML 头，沿用 README 描述的 Stitch 9 节格式，带一节 Agent Prompt Guide。README 列了这 9 节，124 份的主干却是另外七节，固定含 Shapes，而 README 的清单里没有它。这个错位先记下，第六节还会用到。

{{< fig "diagrams/01-corpus.svg" "134 份文件的构成：124 份是 YAML 加七节正文的第二代格式，10 份沿用 9 节；响应式、迭代指南、已知缺口是后补的三节，覆盖率依次下降。" >}}

具体写法看 Claude 那份。coral `#cc785c` 的定义带配额，主 CTA 和整块 coral callout 可以用，别处不刷。展示标题固定 Copernicus 400。两条规则都是原文：

> Don't bold serif display weight. Copernicus at 700 reads as bombastic; the system stays at 400.
>
> Reserve `{colors.primary}` (coral) for primary CTAs and full-bleed callout moments. Don't paint accent moments coral elsewhere.

第一句带了理由，agent 才知道「标题再醒目一点」应该动字号，不该动字重。第二句是配额，防止模型把品牌色当装饰。页面节奏也一样：cream 画布、深色产品卡、coral 行动卡交替，连续两个 band 不许用同一种表面。这些是判断，落不进一个 hex 字段。

## 2. 拆开一份 spec：四层各管什么

把一份 DESIGN.md 拆开，能看到四层，每层解决一个不同的问题。四层合起来就是标题说的契约层：模型读什么、产出后查什么、缺信息时往哪退，都写在同一份文件里。

### 2.1 值层：YAML 只放能被检查的东西

```yaml
colors:
  primary: "#cc785c"
  primary-active: "#a9583e"
  canvas: "#faf9f5"
rounded:
  md: 8px
  lg: 12px
typography:
  display-lg:
    fontFamily: "Copernicus, Tiempos Headline, serif"
    fontSize: 48px
    fontWeight: 400
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    rounded: "{rounded.md}"
    height: 40px
  button-primary-active:
    backgroundColor: "{colors.primary-active}"
```

YAML 里没有一个字解释为什么。它的职责是让校验器有东西可查：色值、字号阶梯、圆角档位、组件状态。124 份文件共用同一组键名，所以同一套 linter 能跨品牌跑。

### 2.2 判断层：散文写「什么时候别用」

YAML 能表达 primary 是 `#cc785c`，表达不了「只准用在哪」。这句话在正文里，带配额和理由。同理，标题 400 是值，「700 会显得浮夸」是判断。后者让 agent 在收到「标题再醒目一点」时改字号，不动字重。

Do's and Don'ts 出现在 123 份文件里，共 856 条 Don't。按这 123 份算，平均每份 7 条。密度有讲究：规则太少，模型会自己补；规则多到互相冲突，又没法执行。从样本看，七条左右能盖住一个页面最常见的破例。

### 2.3 绑定层：引用让值和判断对得上

37,937 处 `{colors.primary}` 这类引用；按 124 份带 YAML 头的文件算，平均每份 306 处。YAML 定义一次 hex，组件和正文都引 token，不复制值。改主色只改一行，校验器也能把输出里的实际色值反查回 token 名。

组件状态是独立条目：`button-primary`、`button-primary-active`、`button-primary-disabled` 各占一个键，各自引用不同的颜色 token。模型不用理解「按下时变深」，状态切换时取对应条目。

### 2.4 缺口层：写清这里没有

Claude 那份的 Known Gaps 列了六条，其中三条对 agent 直接有用：Copernicus 和 StyreneB 是授权字体，公开网页用不了，替代栈里有 Tiempos Headline、Cormorant Garamond、Inter；logo 是内联 SVG，没有 token 化；聊天产品界面、动画、表单错误态不在抽取范围。

写缺口的作用是给失败留出口。设计 agent 最常见的失败不在画面，在缺信息时编一个看起来合理的答案：字体找不到就用默认 sans，产品图没有就生成一张。缺口写清楚，降级和提问才有依据。

{{< fig "diagrams/02-anatomy.svg" "一份 DESIGN.md 的四层。YAML 的值可校验，散文规则可解释，token 引用把两层绑定，Known Gaps 标出不能编的部分。" >}}

## 3. 搬进 Lovart，要改五个地方

整份 DESIGN.md 拖进上下文，对编码 agent 够用，对设计 agent 不够。编码产物错了有编译器，设计产物错了只能靠人看。下面五条按改动代价排，第一条最贵，也最先见效。

1. **品牌包升级成 brand.md。** 现有 Brand Kit 是结构化字段，缺判断和缺口。改成项目根目录的一份文档：YAML 存 token，正文存规则，引用贯穿组件与正文，末尾存 gaps；每次生成把 spec 版本写进 trace。用户在画布侧边能打开、改一行、看到 diff，下一次生成立即生效。代价是编辑器与版本管理，收益是品牌约束第一次成为可交接的资产。

2. **生成后跑 lint，把遵守率当产品反馈。** 一份 spec 中位 30 KB，英文约 7 到 8 千 token，全量常驻会挤掉画布和素材的预算。按节注入：Overview、Colors、Typography、Components 常驻，Responsive 与 Iteration Guide 按任务类型取。出图后跑六类检查：色值命中 token（ΔE ≤ 2）、字号落在阶梯、圆角在档位、间距走 4/8 网格、logo 落在模板预留的安全区、禁用字体。结果给「9 条过了 7 条」，每条带期望值和实际值。全是规则，40 毫秒内能跑完，不调模型。

3. **让 Known Gaps 触发降级或提问。** 字体没授权，换替代栈，并在交付物里标一行「已用 Inter 替代 Copernicus」；产品图缺失，留占位框并问一句，不生成假产品；印刷任务缺出血和色彩模式，先补参数再开工。每种缺口的处理方式写进 brand.md，agent 不用临场判断。

4. **把「改」写成协议。** 设计任务的回合大半花在改上。Claude 的 Iteration Guide 给了七条。四条是流程：一次只改一个组件并引用它的 YAML key；变体单列一条；一律用 token 引用，不写死 hex；不文档化 hover，只写默认与按下态。一条是优先级规则：「When in doubt about emphasis: bigger Copernicus serif before bolder weight.」模糊指令下有了确定的动作顺序，第三轮才不会把前两轮的判断覆盖掉。剩下两条绑死 Claude 的字体搭配和三种表面色，搬不动。

5. **从用户素材反向抽 spec。** 用户贴一个官网、传一套现有物料，目标是 30 分钟内产出一份可编辑的 brand.md：从计算样式或视觉聚类得到颜色、字号、圆角、间距；按出现位置命名 token（主 CTA、画布、卡片）；组件按结构归并；每条散文规则附证据（哪个页面、哪个选择器）；抽不到的部分列进 gaps，等人确认。抽出来的值只是候选，判断要人过一遍。

整条链路收在一段伪代码里，重点是 lint 的返回值。

```python
spec = load_brand(project)          # token + 规则 + gaps
brief = freeze(request)             # 渠道、尺寸、必含信息
plan = agent.plan(brief, spec)
art = render(plan, spec)
report = lint(art, spec)            # 每条规则：期望 / 实际
while report.failed and tries < 2:
    art = repair(art, report, spec)
    tries += 1
deliver(art, report, spec.version)
```

如果 lint 只回布尔，repair 就只能整张重画；回「哪条、期望、实际」，它才能只改那一处。repair 限两轮，第三轮通常是在猜，交给人更快。

{{< fig "diagrams/03-loop.svg" "生成、校验、回写的闭环。lint 不过进修复，最多两轮；缺口分支去提问或降级；人改完的 diff 回写 spec，版本进 trace。" >}}

## 4. 口播进来，契约层改写了什么

把 DESIGN.md 当成一个技能看，它由三部分组成：注入的规则、归并出的槽位、生成后的检查。它不改用户原话，改的是每句话在 prompt 里的位置。原话照旧进上下文，契约层决定哪句变成槽位、哪句变成禁忌、哪句触发追问。

一段口播被语音转写切开，通常是下面这样，停顿和改口都在。这段是构造的示例：

| # | 原话 | 归成什么 | 哪层管 |
|---|---|---|---|
| V1 | 「新品海报，别太吵，高级一点。」 | 1080×1350；cream、400、1 个 coral | 值层 + Don't |
| V2 | 「颜色跟官网走，主色别铺满，就点一下。」 | canvas `#faf9f5`；coral 仅 CTA + 1 callout | 配额 |
| V3 | 「标题大一点，但别加粗，上次那个太土了。」 | display 48→64，weight 400 | Iteration Guide |
| V4 | 「右下角放二维码，别压到 logo。」 | QR 槽位；与 logo 框相交检查 | brand.md 槽位 |
| V5 | 「今天就要，先出一版看看。」 | 社交渠道；draft；不补印刷 | 渠道 + 缺口 |

五段里有两处不能直接执行：「高级一点」没有可计算的定义，「别压到 logo」要先知道 logo 框在哪。契约层把前者翻译成已有的品牌规则，把后者变成模板坐标上的一次相交检测。翻译不了的留在 unknown，不猜。

然后 prompt 只装这次要用的节。一份 spec 30 KB，这里注入约 1.2k token：

```text
role: brand-constrained design agent
task: 1080x1350 launch poster, draft
locked:
  canvas: {colors.canvas} #faf9f5
  accent: {colors.primary} #cc785c — CTA + one callout only
  display: Copernicus 64/400 — bold forbidden
  body: Inter 16/1.5
  grid: 8px; margin: 24px
layout:
  logo: top-left, 32px safe area
  qr: bottom-right, inside margin, no intersection with logo box
unknown:
  product image — ask, use placeholder
  headline copy — draft, mark provisional
output:
  1080x1350 png + lint_report + spec_version
```

三处值得看。V2 的「别铺满」不是感受，是能算的配额：coral 只允许出现在主 CTA 和一个 callout。V3 的「大一点」落到 64，不是 72，因为同一份 Iteration Guide 规定强调时先动字号、再动字重；64 是阶梯里的下一档。V5 的「今天就要」没有让 agent 跳过检查，只把交付状态标成 draft，lint 照跑。

生成后 lint 报了一条：二维码框与 logo 安全区相交 6 px。repair 只改 QR 坐标，不动版式。第二次通过，交付物带 spec_version 和两条 unknown 标注。

{{< fig "diagrams/05-voice-pipeline.svg" "五段口播先归并成 brief 槽位，按节注入后生成；lint 失败后 repair 只改一处，缺口回到追问。" >}}

同一段话，没有契约层会怎样？「高级」大概率变成深色渐变加金色衬线，「主色别铺满」仍会有近一半画面是 coral，「大一点」直接加粗到 72。三种做法都能出图，也都无法解释为什么。

{{< fig "diagrams/06-same-words.svg" "同一句「高级一点」，没有契约层时落到通用审美，有契约层时落到可检查的品牌规则。" >}}

这段演示里，技能影响五个位置：

1. **意图归并。** 五段合成一个 brief，指代和省略能对上。
2. **槽位默认值。** 用户没说的，用品牌规则补，不靠模型猜。
3. **注入范围。** 整份 30 KB，只注入这次要用的约 1.2k token。
4. **生成后判定。** lint 给规则、期望、实际，决定修复还是交付。
5. **缺口动作。** 问一句、留占位、标 draft，都有固定出口。

它不改模型权重，也不改用户原话；它让同一句话在链路里有可查的落点：对应哪条规则、哪次 lint、哪个版本。

### 4.1 一条消息的完整旅程

把前面的口播合成一条连续消息，走一遍完整链路：

> 新品海报，1080×1350，别太吵，高级一点。颜色跟官网走，主色别铺满。  
> 标题大一点，但别加粗，上次那个太土了。右下角放二维码，别压到 logo。今天就要，先出一版看看。

{{< fig "diagrams/07-message-journey.svg" "一条消息经过解析、注入、规划、生成、检查、修复、交付七个节点，每个节点都留下可查的产物。" >}}

七个节点里，模型和渲染器只在 3、4 消费注入结果；其余五处由契约层介入。解析时它给槽位和缺口规则，注入时它决定取哪几节，检查时它给规则与期望值，修复时它限定只改一处，交付时它写版本和 trace。任何一处缺席，链路都会变成「出图靠猜、改图靠重画」。

图中的时间为示意，token 数是默认预算。


## 5. 134 份 spec 的第二个用途：评测集

仓库的本意是让人抄风格。对做 agent 的人，它更值钱的地方是一批冻结输入：134 个品牌规格，可以配同一组 brief 反复跑。

评测要两个轴。纵轴是遵守度：lint 规则命中率、[评测那篇的四层 rubric](/posts/design-agent-eval-system.html)（评分口径，与上面的文档四层无关）、返工次数，合成一个 0 到 1 的分数。横轴是区分度：同一句 brief 在 134 份 spec 下的产出两两之间的嵌入距离，加上色板与字体组合的重合度。只看纵轴，模型会学成什么都像模板；只看横轴，模型会为了不一样而乱来。

四个象限对应四种病。左上遵守高、区分低，是模板化：所有品牌长一个样，说明 spec 只进了提示词，没进生成链路。右上双高，算合格：同 brief 能认出品牌，规则也没破。左下双低，是跑偏。右下遵守低、区分高，是随机：风格拉开了，但不是 spec 拉开的。

{{< fig "diagrams/04-quadrant.svg" "遵守度与区分度两个轴。模板化和随机是两种相反的退化，合格区要求同一句 brief 既认得出品牌，也不破规则。" >}}

同一份 spec 还要跑稳定性：生成 5 次，色值和字号的命中率方差要小。起步门槛可以设成色值 ≥95%、字号 ≥90%、组件状态 ≥85%，按品类调。这三个数是默认值，不是实测。

最后把 `spec_id`、`spec_version`、`lint_report`、`rubric`、人工编辑 diff 一起写进 trace。线上出 bad case 时，才能分清是 spec 缺一条，还是模型没遵守。前者改文档，后者改上下文注入或修复回路，修法完全不同。

## 6. 五处不能照搬

1. **营销面不等于交付面。** 这 134 份抽的是官网营销页，源站有 hover、滚动动画、响应式断点；文档只记静态规则，断点也只在 53 份里补齐。海报和印刷品要出血、CMYK、300 dpi、字号下限、文字安全区，这些字段一份都没有。照搬会得到网页好看、印出来裁掉半行字。

2. **公开 CSS 是快照，会过期。** 抽取时的颜色可能来自 A/B 实验，断点只覆盖三个宽度，伪元素和动态主题经常抓不到。用之前标抽取日期，默认 90 天重抽。品牌改版后，旧 spec 比没有更危险。

3. **替代字体解决渲染，不解决授权。** Known Gaps 写 Inter 可以替代 Copernicus，这句话对内部预览成立，对商用交付不成立。字体授权要单独一条链路查，替代栈不能当免责声明。

4. **文档不会自我执行。** README 写 9 节，124 份的主干是 7 节，Shapes 不在 README 的清单里，这是仓库自己给出的例子。没有 linter、没有评测、没有版本号，spec 三个月后就是一篇过期散文。13.6 万 stars 说明大家需要这个格式，不说明它能约束模型。

5. **学结构不等于复制品牌身份。** 抽色值、字号、间距是分析；把别人的 logo、字体、整套视觉资产用进商用交付是另一件事。仓库的 MIT 只覆盖文本，不覆盖品牌。做「像某个品牌」的模板时，这条边界要写进产品文案。

## 7. 这周先做哪一步

三步，按验证成本排。

1. **2 小时：验证 spec 有没有用。** 挑三份跨度大的（Stripe、Starbucks、Linear），同一句 brief 各跑一版，遮住品牌名让同事猜。猜不出来，说明 spec 还没进生成链路，后面都不用做。

2. **半天：补三块字段，接六条 lint。** 给现有品牌包加 token 引用、7 条 Do/Don't、一页 Known Gaps；产物侧先接六条规则。不要一次做全量，先看哪条最常被破。

3. **两天：接 20 份 spec 进评测。** 5 个 brief 乘 20 份 spec，算遵守度和区分度，看象限分布。分布正常，再把 134 份全量接进来。

只做一件，做第 1 步。它花 2 小时，能证明这个方向值不值得投两个月。
