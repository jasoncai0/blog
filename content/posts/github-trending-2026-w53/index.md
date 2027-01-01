---
title: "GitHub 周趋势 2026-W53：大换血放量，技能领跑"
date: "2027-01-01T21:42:00+08:00"
summary: "本周 14 席中 13 席为新上榜（92.9%），总增 +70,262 ★（环比 +25.6%）；AI 编程代理以 5 席 +23,809 ★（33.9%）重回第一赛道，BitterSecurity/Decepticon 以 +9,499 ★ 领跑单周增量。"
description: "GitHub Trending 周榜 2026-W53 复盘：14 个项目周增合计 70,262 ★（环比 +25.6%），相比 W52 仅 kalil0321/reverse-api-engineer 连榜；代理技能包（agent-sprite-forge、ui-ux-pro-max-skill、linkedin-skills）与自主渗透代理 Decepticon 领涨全榜。"
tags: ["github-trending"]
slug: "github-trending-2026-w53"
---

> 口径：GitHub Trending `since=weekly`，抓取于 2027-01-01 21:41（Asia/Shanghai），共 14 个项目；星数为榜单显示值，与仓库实时值可能差几十。分类词表见文末。

<div class="gt-kpis">
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>本周上榜席位</span><i class="gt-dot"></i></div><div class="gt-kpi-val">14 席</div><div class="gt-kpi-sub">较上周 15 席变化 -1 席 · 1 席连榜</div></div>
  <div class="gt-kpi" data-cat="other"><div class="gt-kpi-head"><span>周内新增 ★ 合计</span><i class="gt-dot"></i></div><div class="gt-kpi-val">+70,262</div><div class="gt-kpi-sub">较上周 55,942 环比 +25.6%</div></div>
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>头号主导赛道</span><i class="gt-dot"></i></div><div class="gt-kpi-val">AI 编程代理 · 33.9%</div><div class="gt-kpi-sub">5 个项目合计 +23,809 ★</div></div>
  <div class="gt-kpi" data-cat="frontend"><div class="gt-kpi-head"><span>单周增量榜首</span><i class="gt-dot"></i></div><div class="gt-kpi-val">Decepticon</div><div class="gt-kpi-sub">+9,499 ★ 领跑 · 新面孔 13 席 (92.9%)</div></div>
</div>

继 W52 全榜 100% 换血之后，本周（W53）继续保持剧烈轮动并显著放量：14 个上榜项目中多达 13 席是相对 W52 的新面孔（新上榜率 92.9%），仅 `kalil0321/reverse-api-engineer` 连续两周留榜；全榜周内新增合计 +70,262 ★，较 W52（+55,942 ★）跳涨 25.6%。

赛道重心重新回到「AI 编程代理」与可即装即用的技能包：该赛道拿走 5 席与 +23,809 ★（占全榜增量 33.9%），覆盖 2D 游戏美术生成（`0x0funky/agent-sprite-forge`）、全网信息检索 CLI（`Panniantong/Agent-Reach`）、领英内容技能集（`sergebulaev/linkedin-skills`）、GPU 视频动效引擎（`shinyobjectz/raea`）与长任务编排框架（`bytedance/deer-flow`）。不过单周增量第一被安全赛道的自主红队代理 `BitterSecurity/Decepticon`（+9,499 ★）拿下。

本周日榜与周榜交集为 0（日榜 15 个项目全部未出现在周榜中），说明假期前后热点切换极快。语言分布高度集中在 Python（11 席），其余为 TypeScript（2 席）与 C（1 席）。

## 1. 本周全貌

{{< fig "diagrams/01-category.svg" "本周 14 个项目按类别分布；顶条按项目席位数切分，下方白卡列示各赛道周增 ★ 贡献。" >}}

<div class="gt-table-wrap">
  <table class="gt-table">
    <thead>
      <tr><th>#</th><th>项目 / 语言</th><th>一句话定位</th><th>类别</th><th class="gt-num">本周 +★</th><th class="gt-num">总 ★</th></tr>
    </thead>
    <tbody>
      <tr><td><span class="gt-rk is-top" data-cat="ai-coding">1</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/0x0funky/agent-sprite-forge"><span class="gt-owner">0x0funky/</span><strong>agent-sprite-forge</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-agent-sprite-forge">给编码代理用的 2D 游戏美术与整游生成技能集 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+8,531</span><span class="gt-gain-pct">51.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:90%"></span></div></td><td class="gt-num gt-total">16,427</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="other">2</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Thysrael/Horizon"><span class="gt-owner">Thysrael/</span><strong>Horizon</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-horizon">可自托管的 AI 新闻聚合与中英文日报工具 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+8,402</span><span class="gt-gain-pct">33.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:88%"></span></div></td><td class="gt-num gt-total">25,151</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="data-infra">3</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/opendatalab/MinerU"><span class="gt-owner">opendatalab/</span><strong>MinerU</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-mineru">把 PDF 与办公文档转成大模型可用数据的解析器 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="data-infra"><i class="gt-dot"></i>数据与基础设施</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,706</span><span class="gt-gain-pct">5.2%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="data-infra" style="width:50%"></span></div></td><td class="gt-num gt-total">90,888</td></tr>
      <tr><td><span class="gt-rk">04</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/kalil0321/reverse-api-engineer"><span class="gt-owner">kalil0321/</span><strong>reverse-api-engineer</strong></a></div><div class="gt-repo-meta">Python · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-reverse-api-engineer">抓包逆向网站接口并生成强类型客户端 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="devtools"><i class="gt-dot"></i>开发者工具</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+7,424</span><span class="gt-gain-pct">41.6%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="devtools" style="width:78%"></span></div></td><td class="gt-num gt-total">17,831</td></tr>
      <tr><td><span class="gt-rk">05</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/BitterSecurity/Decepticon"><span class="gt-owner">BitterSecurity/</span><strong>Decepticon</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-decepticon">面向红队授权测试的自主渗透攻击代理 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="security"><i class="gt-dot"></i>安全</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+9,499</span><span class="gt-gain-pct">28.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="security" style="width:100%"></span></div></td><td class="gt-num gt-total">33,608</td></tr>
      <tr><td><span class="gt-rk">06</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Panniantong/Agent-Reach"><span class="gt-owner">Panniantong/</span><strong>Agent-Reach</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-agent-reach">给 AI 代理接入小红书等 14 平台检索的 CLI <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+8,475</span><span class="gt-gain-pct">6.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:89%"></span></div></td><td class="gt-num gt-total">132,003</td></tr>
      <tr><td><span class="gt-rk">07</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/anhao/ai-pose-gallery-zh"><span class="gt-owner">anhao/</span><strong>ai-pose-gallery-zh</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-ai-pose-gallery-zh">四合一 AI 角色姿势图库与 ComfyUI 插件 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,643</span><span class="gt-gain-pct">19.0%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:28%"></span></div></td><td class="gt-num gt-total">13,896</td></tr>
      <tr><td><span class="gt-rk">08</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/nextlevelbuilder/ui-ux-pro-max-skill"><span class="gt-owner">nextlevelbuilder/</span><strong>ui-ux-pro-max-skill</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-ui-ux-pro-max-skill">给前端与代理生成成套 UI/UX 设计规范的技能 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="frontend"><i class="gt-dot"></i>前端与设计</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+8,164</span><span class="gt-gain-pct">4.6%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="frontend" style="width:86%"></span></div></td><td class="gt-num gt-total">177,694</td></tr>
      <tr><td><span class="gt-rk">09</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/shinyobjectz/raea"><span class="gt-owner">shinyobjectz/</span><strong>raea</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-raea">由 AI 代理驱动本地 GPU 生成视频与动效的引擎 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,488</span><span class="gt-gain-pct">24.7%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:26%"></span></div></td><td class="gt-num gt-total">10,082</td></tr>
      <tr><td><span class="gt-rk">10</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/sergebulaev/linkedin-skills"><span class="gt-owner">sergebulaev/</span><strong>linkedin-skills</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-linkedin-skills">给 Claude 与 Codex 用的领英写作运营技能集 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,947</span><span class="gt-gain-pct">29.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:31%"></span></div></td><td class="gt-num gt-total">9,870</td></tr>
      <tr><td><span class="gt-rk">11</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/OpenBMB/VoxCPM"><span class="gt-owner">OpenBMB/</span><strong>VoxCPM</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-voxcpm">无分词器多语种语音合成与声音克隆开源模型 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,554</span><span class="gt-gain-pct">5.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:27%"></span></div></td><td class="gt-num gt-total">47,185</td></tr>
      <tr><td><span class="gt-rk">12</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/bytedance/deer-flow"><span class="gt-owner">bytedance/</span><strong>deer-flow</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-deer-flow">字节开源的多代理、沙箱与长任务编排框架 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,368</span><span class="gt-gain-pct">1.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:14%"></span></div></td><td class="gt-num gt-total">88,507</td></tr>
      <tr><td><span class="gt-rk">13</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Gamer92000/echo-dot-assist"><span class="gt-owner">Gamer92000/</span><strong>echo-dot-assist</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">C · 首次上榜</div></td><td><a class="gt-jump" href="#p-echo-dot-assist">把旧款 Amazon Echo 改造成本地语音卫星的固件 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,532</span><span class="gt-gain-pct">31.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:16%"></span></div></td><td class="gt-num gt-total">4,877</td></tr>
      <tr><td><span class="gt-rk">14</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/NVIDIA/warp"><span class="gt-owner">NVIDIA/</span><strong>warp</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-warp">面向物理仿真与可微机器学习的 GPU 内核框架 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,529</span><span class="gt-gain-pct">16.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:16%"></span></div></td><td class="gt-num gt-total">9,033</td></tr>
    </tbody>
  </table>
</div>

这张表最明显的结构特征是「头部爆发极度集中」：增量前 5 名（`Decepticon`、`agent-sprite-forge`、`Agent-Reach`、`Horizon`、`ui-ux-pro-max-skill`）本周新增全部超过 8,000 ★，5 个项目合计吸走 +43,071 ★（占全榜 61.3%）；而原榜排第 3 的 `opendatalab/MinerU`（+4,706 ★）与第 12 的 `bytedance/deer-flow`（+1,368 ★）在增量榜只排第 7 和第 14。

## 2. 分类拆解

### 2.1 AI 编程代理（5 个）

本周 AI 编程代理重回第一赛道，5 个项目几乎全部围绕「给编码代理装垂直技能或外部感知能力」展开，最值得看的是周榜第 1 且增幅过半的 <code>0x0funky/agent-sprite-forge</code> 与突破 13 万星的 <code>Panniantong/Agent-Reach</code>。

<div id="p-agent-sprite-forge" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/0x0funky/agent-sprite-forge">0x0funky/agent-sprite-forge ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+8,531 ★</span><span class="gt-card-total">总 16,427 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向 Claude Code、Codex、Grok 与 Antigravity 的代理技能包，用对话把需求做成 2D 游戏角色、动作序列、地图与可玩网页小游戏。</div>
    <div><strong>场景：</strong>独立开发者或原型团队需要统一画风的角色与地图资产，却没有专职像素画师或想跳过手工逐帧修图。</div>
    <div><strong>选型建议：</strong>MIT 协议，依托你已有的 AI 订阅驱动生图与修像素（无需单独配生图 API Key 也能跑）。和单张生图的通用文生图工作流比，它胜在先出多风格样张再统一产出完整动作表与可玩原型；不适合追求写实 3A 美术或商业大作级精修的场景。</div>
    <div><strong>本周上榜：</strong>本周首登原榜第 1，单周 +8,531 ★ 居增量榜第 2，在 16,427 总星中本周增量占比高达 51.9%。</div>
  </div>
</div>

<div id="p-agent-reach" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Panniantong/Agent-Reach">Panniantong/Agent-Reach ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+8,475 ★</span><span class="gt-card-total">总 132,003 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>给编码代理与个人助手接入互联网读网能力的 CLI 与远程 MCP 工具，免额外 API 费读取 14 个开源渠道与中文社区内容。</div>
    <div><strong>场景：</strong>让本地代理直接抓取小红书笔记与评论、B 站/YouTube 字幕、Reddit、X、雪球或 V2EX 完整讨论并做结构化总结。</div>
    <div><strong>选型建议：</strong>MIT 协议，开源本地版只读不发帖且登录态只存本机；也提供按量计费的免安装云端 MCP 版（支持 60+ 数据源）。和通用网页搜索工具比，它赢在覆盖需要登录态的中文社交与音视频字幕；若你的业务只读公开英文网页或需要稳定 SLA 商业爬虫，通用网页抓取 API 更省心。</div>
    <div><strong>本周上榜：</strong>在 132,003 总星体量下仍以 +8,475 ★ 排原榜第 6、增量榜第 3，本周增量占总星 6.4%。</div>
  </div>
</div>

<div id="p-linkedin-skills" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/sergebulaev/linkedin-skills">sergebulaev/linkedin-skills ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+2,947 ★</span><span class="gt-card-total">总 9,870 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>包含 12 个 Claude Code 与 Codex 技能的领英内容工程包，在终端里完成动态撰写、评论互动、信息流分析与排期节奏管理。</div>
    <div><strong>场景：</strong>做个人品牌或出海 B2B 获客时，希望代理按真实口吻起草帖子、去掉常见 AI 套话并在发布前逐条人工审批。</div>
    <div><strong>选型建议：</strong>MIT 协议，支持 Claude Code、Codex CLI、OpenClaw 及 Claude Desktop/网页插件市场（需付费订阅开启代码执行）。和全自动无审核的社媒群发工具相比，它强在「去 AI 味 + 审批后发布」流程可控；仅面向中文平台或需要直接托管发布账号的团队不必选用。</div>
    <div><strong>本周上榜：</strong>本周首登周榜第 10，单周新增 +2,947 ★ 居增量第 8，总星 9,870 中本周增量占 29.9%。</div>
  </div>
</div>

<div id="p-raea" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/shinyobjectz/raea">shinyobjectz/raea ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+2,488 ★</span><span class="gt-card-total">总 10,082 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>本地 GPU 渲染的视频、动效与 3D 生成引擎（Render Anything Engine），通过配套技能让 AI 代理直接读写代码片并剪辑出片。</div>
    <div><strong>场景：</strong>市场或增长团队需要批量产出 9:16 / 1:1 多尺寸、不同开头与字幕版本的营销短片，且希望画质可控、本机免费渲染。</div>
    <div><strong>选型建议：</strong>支持 Apple Silicon Mac、Linux（需系统 <code>ffmpeg</code> 与音频库）及 Windows 10/11，自带浏览器预览 <code>raea serve</code> 与跨版本素材复用；仓库许可证标注为 <code>NOASSERTION</code>，商用前需先核对协议原文。和纯靠云端视频模型抽卡比，它赢在按台词剪辑、多尺寸共用工程且迭代极快；不适合需要真人实拍感 AI 生成的场景。</div>
    <div><strong>本周上榜：</strong>本周首登周榜第 9，单周新增 +2,488 ★，总星突破 10,082（本周增量占 24.7%）。</div>
  </div>
</div>

<div id="p-deer-flow" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/bytedance/deer-flow">bytedance/deer-flow ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+1,368 ★</span><span class="gt-card-total">总 88,507 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>字节跳动开源的长周期 SuperAgent 编排底座，集成沙箱、长期记忆、可扩展技能、子代理与消息网关来承接数分钟到数小时的复杂任务。</div>
    <div><strong>场景：</strong>要自托管一套能做深度研究、写代码、生成演示文稿并接入外部搜索爬虫的多代理工作台。</div>
    <div><strong>选型建议：</strong>MIT 协议，v2.0 为完全重写的独立分支，推荐使用 Docker 一键拉起。和只做单轮问答的轻量工作流工具相比，它赢在完整的沙箱隔离与长任务状态管理；如果只是做简单脚本自动化或不想维护完整前后端服务，整套底座偏重。</div>
    <div><strong>本周上榜：</strong>本周重返周榜第 12，在 88,507 总星的高基数下周增 +1,368 ★（占总星 1.5%）。</div>
  </div>
</div>

### 2.2 模型与推理（2 个）

模型与推理本周收录 2 席，分别落在端到端语音合成与 GPU 物理仿真内核两个硬核方向，且全部采用 Apache-2.0 商用友好协议。

<div id="p-voxcpm" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/OpenBMB/VoxCPM">OpenBMB/VoxCPM ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+2,554 ★</span><span class="gt-card-total">总 47,185 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>OpenBMB 开源的 2B 参数无分词器（Tokenizer-Free）语音合成模型，最新 VoxCPM2 支持 30 种语言、自然语言捏声线与 48kHz 声音克隆。</div>
    <div><strong>场景：</strong>播客配音、有声书制作或语音交互应用需要高自然度、低延迟的流式多语种 TTS 与参考音色克隆。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议可免费商用，在 RTX 4090 上直接推理 RTF 约 0.3，接入 Nano-vLLM 或 vLLM-Omni 后可压到 ~0.13 并提供 OpenAI 兼容接口。和必须依赖离散语音 Token 的同类 TTS 相比，它省去外部超分即可直出 48kHz 音频；但 2B 模型仍要求独立 GPU 算力，无法塞进纯 CPU 边缘端。</div>
    <div><strong>本周上榜：</strong>本周排原榜第 11，单周新增 +2,554 ★，总星升至 47,185（周增占 5.4%）。</div>
  </div>
</div>

<div id="p-warp" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/NVIDIA/warp">NVIDIA/warp ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+1,529 ★</span><span class="gt-card-total">总 9,033 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>NVIDIA 开源的 Python GPU 内核框架，把常规 Python 函数即时编译为高性能 CPU/CUDA 内核，专注物理仿真、机器人与可微机器学习。</div>
    <div><strong>场景：</strong>具身智能训练、流体/粒子仿真或几何处理流水线需要写自定义可微算子，并无缝塞进 PyTorch、JAX 或 Paddle 反向传播。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，要求 Python 3.11+，通过 <code>pip install warp-lang</code> 安装，Windows/Linux 的 CUDA 13.4 加速需 Turing 及以上显卡与 R580+ 驱动（macOS 仅支持 CPU）。和手写 C++/CUDA 扩展比，它开发与梯度求导门槛低得多；但苹果芯片不支持 Metal GPU 加速，Mac 用户无法在本地跑满性能。</div>
    <div><strong>本周上榜：</strong>本周排原榜第 14，单周新增 +1,529 ★，总星来到 9,033（周增占 16.9%）。</div>
  </div>
</div>

### 2.3 开发者工具（1 个）

开发者工具本周仅剩 <code>kalil0321/reverse-api-engineer</code> 1 席，它也是相对上周 W52 唯一连续留榜的项目，增量稳在高位。

<div id="p-reverse-api-engineer" class="gt-card" data-cat="devtools">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/kalil0321/reverse-api-engineer">kalil0321/reverse-api-engineer ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="devtools">+7,424 ★</span><span class="gt-card-total">总 17,831 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>本地运行且可接入 Claude Code、Codex、Cursor 与 OpenCode 的接口逆向工具，从浏览器抓包自动生成对应语言的强类型 API 客户端。</div>
    <div><strong>场景：</strong>目标网站没有公开 SDK 或 API 文档，需要自己操作或让编码代理驱动浏览器录一次请求，立刻拿到可调用并验证通过的客户端代码。</div>
    <div><strong>选型建议：</strong>MIT 协议，默认对模型隐藏已识别凭据并提供 <code>purge</code> 清理录屏与会话记录。和在浏览器 DevTools 手工复制 cURL 再拼脚本比，它把抓包、生成与验通串成闭环；遇到重度签名混淆、加密载荷或强人机校验站点仍需人工介入。</div>
    <div><strong>本周上榜：</strong>全榜唯一从 W52 连续留榜项目（原榜第 4），单周再增 +7,424 ★ 居增量第 6，总星 17,831 中本周增量占 41.6%。</div>
  </div>
</div>

### 2.4 前端与设计（1 个）

前端与设计本周由高星设计智能技能包 <code>nextlevelbuilder/ui-ux-pro-max-skill</code> 独撑，在接近 18 万星的超高体量上仍拉出 8 千+ 单周增量。

<div id="p-ui-ux-pro-max-skill" class="gt-card" data-cat="frontend">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/nextlevelbuilder/ui-ux-pro-max-skill">nextlevelbuilder/ui-ux-pro-max-skill ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="frontend">+8,164 ★</span><span class="gt-card-total">总 177,694 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向多平台编码代理的 UI/UX 设计智能技能，内置 194 条行业推理规则，根据业务需求直接生成成套设计系统与落地规范。</div>
    <div><strong>场景：</strong>用 Claude Code、Codex、Cursor 或 Windsurf 从零写落地页、SaaS 控制台或移动端界面时，避免代理写出千篇一律的通用模板感。</div>
    <div><strong>选型建议：</strong>MIT 协议，覆盖 React、Tailwind CSS、HTML5 与主流多端 UI 栈。和只给几十个固定 CSS 片段的动效库相比，它解决的是「选什么配色、字体、版式与交互层级」的设计决策问题；若团队已有成熟的 Figma 设计系统与严格 token，无需再由它生成一套新规范。</div>
    <div><strong>本周上榜：</strong>本周重返原榜第 8，177,694 总星为全榜最高，单周仍增 +8,164 ★ 居增量第 5（周增占 4.6%）。</div>
  </div>
</div>

### 2.5 数据与基础设施（1 个）

数据与基础设施本周聚焦大模型与 RAG 上游的数据清洗环节，<code>opendatalab/MinerU</code> 凭 v4.5 小模型提速与多格式原生解析进入前三。

<div id="p-mineru" class="gt-card" data-cat="data-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/opendatalab/MinerU">opendatalab/MinerU ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="data-infra">+4,706 ★</span><span class="gt-card-total">总 90,888 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把复杂 PDF、OFD、扫描件与各类办公文档转成大模型和代理可直接消费的 Markdown 与结构化 JSON 的本地解析器。</div>
    <div><strong>场景：</strong>搭建 RAG 知识库、科研文献提取或预训练语料清洗流水线，需要准确抽取跨页表格、数学公式、图文混排与歪斜拍照文档。</div>
    <div><strong>选型建议：</strong>支持不先转 PDF 直接解析 Office、WPS（<code>.wps/.et/.dps</code>）、Apple iWork、LaTeX 与 EPUB，MinerU 4.5 基础小模型包约 400 MB 且支持 ONNX GPU/CPU 加速；仓库许可证标为 <code>NOASSERTION</code>，商业集成需核对具体条款。和简单文本抽提库比，它胜在复杂版面与公式还原率高；纯数字文本且格式规整的 PDF 用轻量解析库更快。</div>
    <div><strong>本周上榜：</strong>本周排原榜第 3，在 90,888 总星体量下周增 +4,706 ★ 居增量第 7（周增占 5.2%）。</div>
  </div>
</div>

### 2.6 安全（1 个）

安全赛道本周仅 <code>BitterSecurity/Decepticon</code> 1 席上榜，却以 +9,499 ★ 夺得全榜周增量冠军，延续了近期「自主渗透代理」的高关注度。

<div id="p-decepticon" class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/BitterSecurity/Decepticon">BitterSecurity/Decepticon ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+9,499 ★</span><span class="gt-card-total">总 33,608 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向红队授权测试的自主渗透攻击代理，支持在终端运行、作为 MCP 服务接入 Claude Code/Codex 或通过 Python SDK 编排。</div>
    <div><strong>场景：</strong>安全团队在获得明确书面授权后，对无源码黑盒 Web 目标做自动化漏洞探测与攻击路径验证。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，本地运行强制依赖 Docker Compose v2（旧版 OSS Web 面板已停止支持，当前主推终端与 SDK）。和仅输出静态规则告警的传统扫描器相比，它在发布的 XBOW 基准测试中无源码通过 102/104 道题；但模型 API 消耗不低，且仅限明确授权的合法测试环境使用。</div>
    <div><strong>本周上榜：</strong>本周回归原榜第 5，单周吸星 +9,499 ★ 位列全榜增量第 1，总星来到 33,608（周增占 28.3%）。</div>
  </div>
</div>

### 2.7 其他（3 个）

按固定词表，本周有 3 个贴近个人工作台、AI 绘画资产库与智能硬件改造的项目归入「其他」，其中 <code>Thysrael/Horizon</code> 表现最突出，拿到原榜第 2 与 +8,402 ★ 增量。

<div id="p-horizon" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Thysrael/Horizon">Thysrael/Horizon ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+8,402 ★</span><span class="gt-card-total">总 25,151 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>可自托管的个人 AI 新闻雷达，聚合 RSS、HN、Reddit、Telegram、X、GitHub 与 Bluesky 等信源，按自定义评分生成中英文日报。</div>
    <div><strong>场景：</strong>不想每天在十几个信息流里刷碎片内容，想按个人主题权重去重过滤，并定时推到飞书、微信、企业微信或邮箱。</div>
    <div><strong>选型建议：</strong>MIT 协议，通过 Markdown 提示词与 JSON 块配置 0–10 分筛选规则并支持关联历史简报（<code>history_search</code>）。和普通 RSS 阅读器或一次性总结脚本比，它赢在跨平台去重、主题配额防刷屏与国内 IM 推送完备；初次上手需要花时间调顺各主题 Profile 权重。</div>
    <div><strong>本周上榜：</strong>本周居原榜第 2，单周 +8,402 ★ 排增量第 4，总星 25,151 中本周增量占 33.4%。</div>
  </div>
</div>

<div id="p-ai-pose-gallery-zh" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/anhao/ai-pose-gallery-zh">anhao/ai-pose-gallery-zh ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+2,643 ★</span><span class="gt-card-total">总 13,896 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>四合一 AI 角色参考图库与合成工作台，整合 1,000 张原创角色三视图、姿势素体与深度图、服装及人像数据，同时提供 ComfyUI 节点与 Remote MCP。</div>
    <div><strong>场景：</strong>AI 绘画创作者或 ComfyUI 用户需要高一致性的正/侧/背三视图、Depth 控制参考或中文化本地离线图库检索。</div>
    <div><strong>选型建议：</strong>仓库本体为 MIT 协议（注意原图素材版权归各自原作者，严禁打包倒卖），前端支持直连 Gemini、GPT Image、Qwen、Doubao 与本地 ComfyUI。和分散翻日文参考站或纯靠文字抽卡比，它赢在四站合一全中文化与 14,022 张本地图开箱即用；仓库体积大且仅限合法艺术学习与创作。</div>
    <div><strong>本周上榜：</strong>本周首登周榜第 7，单周新增 +2,643 ★，总星达到 13,896（周增占 19.0%）。</div>
  </div>
</div>

<div id="p-echo-dot-assist" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Gamer92000/echo-dot-assist">Gamer92000/echo-dot-assist ↗</a><span class="gt-lang">C</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+1,532 ★</span><span class="gt-card-total">总 4,877 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把旧款 Amazon Echo 硬件改造成纯本地 Home Assistant 语音卫星的 C 语言固件方案，保留原有麦克风阵列与唤醒引擎并完全移除 Alexa 云端。</div>
    <div><strong>场景：</strong>手里吃灰的 Echo Dot 2/3、Echo 2 或早期 Echo Show 想接入本地 Home Assistant 语音助手与多房间音频，又不想买新硬件或走云端。</div>
    <div><strong>选型建议：</strong>MIT 协议，安装后由 <code>hassmic</code> 守护进程以 ESPHome 或 Wyoming 设备接入 Home Assistant（无需额外插件）。和直接买现成 ESP32 语音开发板比，它复用 Echo 远场麦克风拾音效果更好；但刷机需解锁 Bootloader 并写系统分区（部分机型需拆机焊接），作者明确标注代码由 AI 辅助完成且有变砖风险。</div>
    <div><strong>本周上榜：</strong>本周排原榜第 13，单周新增 +1,532 ★，是全榜总星最小（4,877 ★）但周增占比达 31.4% 的硬件极客项目。</div>
  </div>
</div>

## 3. 热度结构

{{< fig "diagrams/02-rank.svg" "按本周新增 ★ 降序排列的 14 个项目；BitterSecurity/Decepticon 以 +9,499 ★ 居首，前五名周增均突破 8,000 ★。" >}}

{{< fig "diagrams/03-scatter.svg" "横轴为总 ★（对数刻度）、纵轴为本周 +★，四象限标出存量老牌与高弹性新秀；悬停任意圆点可看项目名与两个数字。" >}}

存量底盘主要由 4 个接近或超过 9 万星的成熟项目撑住：`nextlevelbuilder/ui-ux-pro-max-skill` 总星 177,694 为全榜最高，本周再增 +8,164 ★（占总星 4.6%）；`Panniantong/Agent-Reach` 总星 132,003，本周 +8,475 ★（占比 6.4%）；`opendatalab/MinerU` 在 90,888 总星上新增 +4,706 ★（5.2%）；`bytedance/deer-flow` 在 88,507 总星上新增 +1,368 ★（1.5%）。可以看到，这批高基数项目依然能稳定贡献可观的绝对增量。

高弹性象限（体量在 3.5 万星以内、单周增量占比超过三成）则集中在 5 个高爆发项目中：`0x0funky/agent-sprite-forge` 总星 16,427 中本周贡献 +8,531 ★（占比 51.9%，全榜弹性最高）；唯一连榜的 `kalil0321/reverse-api-engineer` 在 17,831 总星下继续录得 +7,424 ★（41.6%）；`Thysrael/Horizon` 25,151 总星中周增 +8,402 ★（33.4%）；`Gamer92000/echo-dot-assist` 虽总星仅 4,877，本周也冲出 +1,532 ★（31.4%）；加上安全榜首 `BitterSecurity/Decepticon`（33,608 总星中本周贡献 +9,499 ★，占 28.3%），共同拉高了本周的整体增速。

## 4. 趋势判断

{{< fig "diagrams/04-trend.svg" "柱形为 W47–W53 每周上榜项目的新增 ★ 总和，折线为新上榜项目占比；W53 升至 +70,262 ★、新面孔占比回到 92.9%。" >}}

1. **大盘连续放量且维持极高换血率。** 依据是 W53 总新增星从 W52 的 +55,942 ★ 回升 25.6% 至 +70,262 ★（仅次于 W51 的 +96,465 ★），同时相对 W52 的新上榜占比高达 92.9%（13/14），且与当日日榜 0 交集。
2. **「代理技能化（Skill）」正从单纯写代码外溢到美术、设计、社媒与视频制作。** 依据是本周新增前十中，<code>agent-sprite-forge</code>（2D 游戏美术，+8,531 ★）、<code>ui-ux-pro-max-skill</code>（UI/UX 设计规范，+8,164 ★）、<code>linkedin-skills</code>（社媒运营，+2,947 ★）与 <code>raea</code>（视频动效引擎，+2,488 ★）合计吸星 +22,130 ★（占全榜 31.5%）。
3. **Python 在周榜上的统治力进一步拉大。** 依据是本周 14 席中 Python 独占 11 席（占比 78.6%），哪怕是前端设计技能（<code>ui-ux-pro-max-skill</code>）和本地视频/游戏工具链也普遍以 Python 入口封装 CLI 与代理技能。

## 5. 值得这周动手试的 3 个

- **0x0funky/agent-sprite-forge**：把仓库技能装进 Claude Code、Codex 或 Antigravity 约 5 分钟，直接发一句角色或场景描述即可让代理先生成 3–4 种画风小样再输出完整动作序列。最可能卡在像素微调阶段需要反复用自然语言对齐参考图画风，以及跨引擎导出帧率适配。
- **nextlevelbuilder/ui-ux-pro-max-skill**：按仓库 Quick Start 把技能装入常用编码代理约 3 分钟，给一个具体的产品需求（如 SaaS 仪表盘或电商着陆页），几秒内就能输出带配色、字体和布局层级的设计系统约束。最可能卡在项目已有固定组件库规范时，需要手动限定它沿用现有 Token 而不是另起一套视觉方案。
- **BitterSecurity/Decepticon**：提前启动 Docker Compose v2 后执行 `decepticon onboard` 配好模型 API Key 约 10 分钟，即可在终端或通过 MCP 接入 Claude Code 对自有授权靶场跑黑盒验证。最可能卡在容器网络与目标靶场连通性配置，以及多轮自主探测带来的模型 Token 消耗。

## 6. 与上周对比

<div class="gt-table-wrap">
  <table class="gt-table gt-table-cmp">
    <thead>
      <tr><th>对比项</th><th class="gt-num">本周（W53）</th><th class="gt-num">上周（W52）</th><th class="gt-num">环比变化</th></tr>
    </thead>
    <tbody>
      <tr><td>上榜项目数</td><td class="gt-num"><strong>14</strong></td><td class="gt-num">15</td><td class="gt-num gt-delta">-1 席</td></tr>
      <tr><td>新上榜席位</td><td class="gt-num"><strong>13（92.9%）</strong></td><td class="gt-num">15（100.0%）</td><td class="gt-num gt-delta">1 席留榜</td></tr>
      <tr><td>周内新增 ★ 合计</td><td class="gt-num"><strong>+70,262</strong></td><td class="gt-num">+55,942</td><td class="gt-num gt-delta">+14,320 (+25.6%)</td></tr>
      <tr><td>最大单类赛道</td><td class="gt-num"><strong>AI 编程代理（5 个 / 33.9%）</strong></td><td class="gt-num">AI 编程代理（4 个 / 29.5%）</td><td class="gt-num gt-delta">增量占比 +4.4pp</td></tr>
    </tbody>
  </table>
</div>

- 连续在榜（1 席，连榜 2 周）：`kalil0321/reverse-api-engineer`（+7,424 ★）。
- 掉榜（14 席，均为 W52 上榜项目）：`Ray-lea/Argus`（上周 +11,887 ★）、`Leonxlnx/cinetic`（上周 +9,476 ★）、`shanraisshan/claude-code-best-practice`（上周 +3,798 ★）、`fastrepl/anarlog`（上周 +3,757 ★）、`anomalyco/rune`（上周 +3,444 ★）、`sickn33/agentic-awesome-skills`（上周 +3,231 ★）、`HKUDS/Vibe-Trading`（上周 +3,183 ★）、`NVIDIA/garak`（上周 +2,487 ★）、`google-gemini/gemini-skills`（上周 +2,406 ★）、`immich-app/immich`（上周 +2,210 ★）、`0x4m4/hexstrike-ai`（上周 +2,115 ★）、`deepseek-ai/3FS`（上周 +2,094 ★）、`1jehuang/jcode`（上周 +1,402 ★）、`Jakubantalik/transitions.dev`（上周 +1,036 ★）。

## 附：分类口径

按项目核心选型用途唯一归入 AI 编程代理、模型与推理、开发者工具、前端与设计、数据与基础设施、安全、学习与资源、其他八类，不按语言或公司划分。本期归入「其他」的 3 个项目为：<code>Thysrael/Horizon</code>（个人 AI 新闻聚合与中英文日报工具）、<code>anhao/ai-pose-gallery-zh</code>（四合一 AI 角色姿势图库与 ComfyUI 插件）与 <code>Gamer92000/echo-dot-assist</code>（把旧款 Amazon Echo 改造成本地语音卫星的固件）。
