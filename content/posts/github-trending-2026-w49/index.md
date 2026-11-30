---
title: "GitHub 周趋势 2026-W49：零掉榜，AI 占七成"
date: "2026-11-30T12:02:38+08:00"
summary: "本周 15 个项目里 14 个来自上周（零掉榜），仅 obsidianmd/obsidian-skills 新上榜；last30days-skill 以 +4,898 居增量榜首，n8n-io/nod 周增幅达 38.9%。"
description: "GitHub Trending 周榜 2026-W49 复盘：本周返回 15 个项目，周内新增星合计 26,449（环比降 9.2%）；上周 14 个项目全部留榜，唯一新面孔 obsidianmd/obsidian-skills 归入 AI 编程代理，该类已占全榜 9 席与 72.3% 新增星。"
tags: ["github-trending"]
slug: "github-trending-2026-w49"
---

> 口径：GitHub Trending `since=weekly`，抓取于 2026-11-30 12:01（Asia/Shanghai），共 15 个项目；星数为榜单显示值，与仓库实时值可能差几十。分类词表见文末。

<div class="gt-kpis">
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>本周上榜席位</span><i class="gt-dot"></i></div><div class="gt-kpi-val">15 席</div><div class="gt-kpi-sub">较上周 14 席变化 +1 席 · 14 席连榜</div></div>
  <div class="gt-kpi" data-cat="other"><div class="gt-kpi-head"><span>周内新增 ★ 合计</span><i class="gt-dot"></i></div><div class="gt-kpi-val">+26,449</div><div class="gt-kpi-sub">较上周 29,133 环比 -9.2%</div></div>
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>头号主导赛道</span><i class="gt-dot"></i></div><div class="gt-kpi-val">AI 编程代理 · 72.3%</div><div class="gt-kpi-sub">9 个项目合计 +19,118 ★</div></div>
  <div class="gt-kpi" data-cat="frontend"><div class="gt-kpi-head"><span>单周增量榜首</span><i class="gt-dot"></i></div><div class="gt-kpi-val">last30days-skill</div><div class="gt-kpi-sub">+4,898 ★ 领跑 · 新面孔 1 席 (6.7%)</div></div>
</div>

上周在榜的 14 个项目本周全部留榜（零掉榜），榜单仅多出 1 个新面孔 `obsidianmd/obsidian-skills`，总席位回到 15 席。全榜周内新增星合计 26,449，比上周的 29,133 小幅回落 2,684（-9.2%），连续两周的剧烈退潮趋于平稳。

AI 编程代理对榜单的虹吸仍在加深。新加入的 `obsidian-skills`（+1,465）同属代理技能包，把该类席位推到 9 个，周增合计 19,118 ★（逆势微增 1.2%），占全榜总增量的 72.3%，比上周的 64.8% 再抬高 7.4 个百分点。开发者工具（+3,019，占 11.4%）、前端与设计（+1,803，占 6.8%）和其他类（+2,509，占 9.5%）席位和名单均未变动，增星同步降温。

个体表现上，增量领先者仍是代理技能与桌面代理：`last30days-skill` 以 +4,898 守住单周新增第一，`ffmpeg-skill` 以 +3,016 排第二，`stitch-skills` 以 +2,387 排第三；`n8n-io/nod` 周增翻倍至 +2,065（占总星 38.9%），是本周增长弹性最大的项目。周榜与今日 16 个日榜的交集依然只有 2 个（`stitch-skills` 与 `last30days-skill`）。

## 1. 本周全貌

{{< fig "diagrams/01-category.svg" "本周 15 个项目按类别分布；顶条按项目席位数切分，下方白卡列示各赛道周增 ★ 贡献。" >}}

<div class="gt-table-wrap">
  <table class="gt-table">
    <thead>
      <tr><th>#</th><th>项目 / 语言</th><th>一句话定位</th><th>类别</th><th class="gt-num">本周 +★</th><th class="gt-num">总 ★</th></tr>
    </thead>
    <tbody>
      <tr><td><span class="gt-rk is-top" data-cat="ai-coding">1</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/backnotprop/plannotator"><span class="gt-owner">backnotprop/</span><strong>plannotator</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 3 周</div></td><td><a class="gt-jump" href="#p-plannotator">给编码代理的计划批注与评审工作台 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,370</span><span class="gt-gain-pct">8.7%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:28%"></span></div></td><td class="gt-num gt-total">15,720</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="ai-coding">2</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/google-labs-code/stitch-skills"><span class="gt-owner">google-labs-code/</span><strong>stitch-skills</strong></a><span class="gt-chip is-dual">周/日双榜</span></div><div class="gt-repo-meta">TypeScript · 连榜 3 周</div></td><td><a class="gt-jump" href="#p-stitch-skills">让编码代理调用 Stitch 做 UI 的技能包 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,387</span><span class="gt-gain-pct">16.6%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:49%"></span></div></td><td class="gt-num gt-total">14,417</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="ai-coding">3</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/GoogleChrome/modern-web-guidance-src"><span class="gt-owner">GoogleChrome/</span><strong>modern-web-guidance-src</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 3 周</div></td><td><a class="gt-jump" href="#p-modern-web-guidance-src">把现代 Web 最佳实践喂给编码代理 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,662</span><span class="gt-gain-pct">14.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:34%"></span></div></td><td class="gt-num gt-total">11,806</td></tr>
      <tr><td><span class="gt-rk">04</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/n8n-io/nod"><span class="gt-owner">n8n-io/</span><strong>nod</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-nod">自带电脑与浏览器的本地个人代理 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,065</span><span class="gt-gain-pct">38.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:42%"></span></div></td><td class="gt-num gt-total">5,305</td></tr>
      <tr><td><span class="gt-rk">05</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/alibaba/open-code-review"><span class="gt-owner">alibaba/</span><strong>open-code-review</strong></a></div><div class="gt-repo-meta">Go · 连榜 3 周</div></td><td><a class="gt-jump" href="#p-open-code-review">阿里开源的行级 AI 代码审查 CLI <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="devtools"><i class="gt-dot"></i>开发者工具</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,958</span><span class="gt-gain-pct">3.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="devtools" style="width:40%"></span></div></td><td class="gt-num gt-total">57,286</td></tr>
      <tr><td><span class="gt-rk">06</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/mvanhorn/last30days-skill"><span class="gt-owner">mvanhorn/</span><strong>last30days-skill</strong></a><span class="gt-chip is-dual">周/日双榜</span></div><div class="gt-repo-meta">Python · 连榜 3 周</div></td><td><a class="gt-jump" href="#p-last30days-skill">跨 Reddit/X/HN 调研近期话题的技能 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,898</span><span class="gt-gain-pct">6.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:100%"></span></div></td><td class="gt-num gt-total">77,612</td></tr>
      <tr><td><span class="gt-rk">07</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/ChromeDevTools/chrome-devtools-mcp"><span class="gt-owner">ChromeDevTools/</span><strong>chrome-devtools-mcp</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 3 周</div></td><td><a class="gt-jump" href="#p-chrome-devtools-mcp">让编码代理操控 Chrome 调试与测速 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="devtools"><i class="gt-dot"></i>开发者工具</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,061</span><span class="gt-gain-pct">1.8%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="devtools" style="width:22%"></span></div></td><td class="gt-num gt-total">59,852</td></tr>
      <tr><td><span class="gt-rk">08</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/tradermonty/claude-trading-skills"><span class="gt-owner">tradermonty/</span><strong>claude-trading-skills</strong></a></div><div class="gt-repo-meta">Python · 连榜 3 周</div></td><td><a class="gt-jump" href="#p-claude-trading-skills">给个人投资者的复盘选股交易技能集 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,220</span><span class="gt-gain-pct">13.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:25%"></span></div></td><td class="gt-num gt-total">9,095</td></tr>
      <tr><td><span class="gt-rk">09</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/ag-ui-protocol/ag-ui"><span class="gt-owner">ag-ui-protocol/</span><strong>ag-ui</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 3 周</div></td><td><a class="gt-jump" href="#p-ag-ui">把任意 AI 代理接进前端应用的事件协议 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,035</span><span class="gt-gain-pct">4.7%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:21%"></span></div></td><td class="gt-num gt-total">22,179</td></tr>
      <tr><td><span class="gt-rk">10</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/meta/astryx"><span class="gt-owner">meta/</span><strong>astryx</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 3 周</div></td><td><a class="gt-jump" href="#p-astryx">Meta 开源的 React 设计系统，150+ 组件 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="frontend"><i class="gt-dot"></i>前端与设计</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,803</span><span class="gt-gain-pct">5.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="frontend" style="width:37%"></span></div></td><td class="gt-num gt-total">33,914</td></tr>
      <tr><td><span class="gt-rk">11</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/pookjw/HermesEnabler"><span class="gt-owner">pookjw/</span><strong>HermesEnabler</strong></a></div><div class="gt-repo-meta">Objective-C · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-hermesenabler">在任意 Apple Watch 上启用爱马仕表盘 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+251</span><span class="gt-gain-pct">9.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:5%"></span></div></td><td class="gt-num gt-total">2,642</td></tr>
      <tr><td><span class="gt-rk">12</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/we-promise/sure"><span class="gt-owner">we-promise/</span><strong>sure</strong></a></div><div class="gt-repo-meta">Ruby · 连榜 3 周</div></td><td><a class="gt-jump" href="#p-sure">可自托管的个人记账与财富管理应用 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,190</span><span class="gt-gain-pct">6.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:24%"></span></div></td><td class="gt-num gt-total">18,472</td></tr>
      <tr><td><span class="gt-rk">13</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/obsidianmd/obsidian-skills"><span class="gt-owner">obsidianmd/</span><strong>obsidian-skills</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Shell · 首次上榜</div></td><td><a class="gt-jump" href="#p-obsidian-skills">让代理读写 Obsidian 笔记与画布的技能 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,465</span><span class="gt-gain-pct">2.7%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:30%"></span></div></td><td class="gt-num gt-total">55,102</td></tr>
      <tr><td><span class="gt-rk">14</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/dream-num/univer"><span class="gt-owner">dream-num/</span><strong>univer</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 3 周</div></td><td><a class="gt-jump" href="#p-univer">可嵌入产品的表格文档协作 SDK <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,068</span><span class="gt-gain-pct">3.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:22%"></span></div></td><td class="gt-num gt-total">32,168</td></tr>
      <tr><td><span class="gt-rk">15</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/kajisho5/ffmpeg-skill"><span class="gt-owner">kajisho5/</span><strong>ffmpeg-skill</strong></a></div><div class="gt-repo-meta">Python · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-ffmpeg-skill">让编码代理本地剪视频的 FFmpeg 技能 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,016</span><span class="gt-gain-pct">23.7%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:62%"></span></div></td><td class="gt-num gt-total">12,730</td></tr>
    </tbody>
  </table>
</div>

原榜顺序与周增量排序继续错位：原榜第 1 的 `plannotator` 周增仅排第 9（+1,370），而原榜第 6 的 `last30days-skill`（+4,898）和原榜第 15 的 `ffmpeg-skill`（+3,016）才是本周吸星前二；前端与开发者工具赛道没有新项目补位，前 3 席全被 `ai-coding` 包揽。

## 2. 分类拆解

### 2.1 AI 编程代理（9 个）

这 9 个项目几乎覆盖了编码代理外接生态的全部热点，重点从早期的“怎么写代码”转向“接管垂直工具与桌面工作流”（调研、剪视频、UI 生成、Obsidian 笔记库、本地网页办杂事）。本周最值得优先关注的是蝉联双榜且增量第一的 `last30days-skill`，以及周增翻倍、增速达 38.9% 的 `n8n-io/nod`。

<div id="p-last30days-skill" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/mvanhorn/last30days-skill">mvanhorn/last30days-skill ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 3 周</span><span class="gt-chip is-dual">周/日双榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+4,898 ★</span><span class="gt-card-total">总 77,612 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>给编码代理用的跨平台话题调研技能，抓取 Reddit、X、YouTube、HN、Polymarket 近 30 天的真实讨论并按互动量与资金赔率排序汇总。</div>
    <div><strong>场景：</strong>写技术选题、见客户前做背景功课、评估某款工具近一个月的真实口碑，需要近期一线反馈而不是过时的搜索引擎文章。</div>
    <div><strong>选型建议：</strong>Reddit、HN、Polymarket 和 GitHub 零配置可跑，X、YouTube 等闭源平台需通过向导配置凭据或浏览器会话；和通用网页搜索比，它赢在跨社区按点赞与真金白银排序并附原始来源，输在受限于各平台接口与 30 天窗口。</div>
    <div><strong>本周上榜：</strong>连续第 3 周在榜，本周 +4,898 蝉联全榜增量第一，总星升至 77,612（占总星增幅 6.3%），同时留在今日日榜第 10。</div>
  </div>
</div>

<div id="p-ffmpeg-skill" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/kajisho5/ffmpeg-skill">kajisho5/ffmpeg-skill ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+3,016 ★</span><span class="gt-card-total">总 12,730 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>让编码代理调用本地 FFmpeg 剪视频的技能包与 MCP 服务，提供 42 个音视频处理工具和本地 HTML 审片页面。</div>
    <div><strong>场景：</strong>手里有录屏、播客或手机拍摄素材，需要去静音、切片段、加卡拉 OK 字幕、转 9:16 竖屏和响度标准化，但不想打开剪辑软件。</div>
    <div><strong>选型建议：</strong>依赖本机 <code>ffmpeg</code> 与 Python 标准库，全程本地执行、不上传素材也不用 API key；和云端视频剪辑 API 比，它赢在隐私可控且零调用费，输在缺乏可视化多轨时间线，复杂调色与特效仍需专业非编软件。</div>
    <div><strong>本周上榜：</strong>连续第 2 周在榜，本周新增 +3,016 排全场第二（几乎持平上周的 +3,048），总星 12,730 中有 23.7% 来自本周。</div>
  </div>
</div>

<div id="p-stitch-skills" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/google-labs-code/stitch-skills">google-labs-code/stitch-skills ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 3 周</span><span class="gt-chip is-dual">周/日双榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+2,387 ★</span><span class="gt-card-total">总 14,417 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向 Google Stitch 的 Agent Skills 技能包，把 Stitch 设计稿转成 React 或 React Native 组件，也能把前端代码反向同步成设计稿。</div>
    <div><strong>场景：</strong>团队用 Google Stitch 出界面原型，希望编码代理按既定设计规范直接还原代码组件，减少手工对照抄样式。</div>
    <div><strong>选型建议：</strong>需搭配 Stitch 账号和 Stitch MCP 服务，兼容 Antigravity、Claude Code、Cursor、Codex，OpenCode 需手动调整目录命名后加载；如果设计源头在 Figma 而非 Stitch，直接用 Figma MCP，别绕道这套技能。</div>
    <div><strong>本周上榜：</strong>连续第 3 周在榜，本周 +2,387 排增量第三且占总星 14,417 的 16.6%，是本周仅有的两个周日双榜项目之一（日榜第 11）。</div>
  </div>
</div>

<div id="p-nod" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/n8n-io/nod">n8n-io/nod ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+2,065 ★</span><span class="gt-card-total">总 5,305 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>n8n 推出的开源本地个人代理，自带桌面环境与浏览器控制，能跨 Gmail、日历、Slack、Notion 和真实网页自动催发票、准备会议简报或取消试用订阅。</div>
    <div><strong>场景：</strong>需要一个跑在自己电脑上的助理处理多网页表单、邮件跟进和网页变更监控，并要求高风险外发操作前先弹窗由人确认。</div>
    <div><strong>选型建议：</strong>Electron 桌面端，支持 macOS 14+（Windows 11 与 Linux 为预览版），可自接 20 多家模型或复用 ChatGPT Plus/Pro；和只跑云端 API 节点的 n8n 主站比，它赢在本地保存登录态且能直接操作网页，输在桌面端跨平台稳定度尚在早期。</div>
    <div><strong>本周上榜：</strong>连续第 2 周在榜且动能翻倍，本周 +2,065 是上周（+1,008）的两倍多，单周增速高达 38.9%（总星 5,305），稳居原榜第 4。</div>
  </div>
</div>

<div id="p-modern-web-guidance-src" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/GoogleChrome/modern-web-guidance-src">GoogleChrome/modern-web-guidance-src ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 3 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+1,662 ★</span><span class="gt-card-total">总 11,806 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>由 Chrome、Edge、Firefox 与 MDN 团队联合维护的 Web 平台技能，按任务把现代浏览器原生 API 与兼容性指南精简注入代理上下文。</div>
    <div><strong>场景：</strong>编码代理写前端总爱堆砌笨重依赖或过时兼容写法，或团队希望新代码优先采用原生高性能 Web 标准能力。</div>
    <div><strong>选型建议：</strong>要求 Node.js 22 以上环境，通过 CLI 按场景返回裁剪后的规则；和直接让代理查 MDN 比，它赢在剔除了模型已掌握的冗余常识、节省 token 且带兼容性判定，输在聚焦现代特性，冷门历史 API 仍需自行查文档。</div>
    <div><strong>本周上榜：</strong>连续第 3 周在榜，本周新增 +1,662（占总星 11,806 的 14.1%），虽较上周 +2,309 有所回落，仍保持原榜第 3。</div>
  </div>
</div>

<div id="p-obsidian-skills" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/obsidianmd/obsidian-skills">obsidianmd/obsidian-skills ↗</a><span class="gt-lang">Shell</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+1,465 ★</span><span class="gt-card-total">总 55,102 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Obsidian 官方的 Agent Skills 技能包，教会 AI 代理按开放规范读写 Obsidian 笔记库，覆盖 Markdown、Bases 与 JSON Canvas。</div>
    <div><strong>场景：</strong>用 Obsidian 管理个人或团队知识库，希望 Claude Code、Codex、Cursor 等代理直接整理笔记、生成画布或检索库内关联。</div>
    <div><strong>选型建议：</strong>基于 Shell 脚本与 Skill 规范，支持 Claude、ChatGPT、Antigravity、Cursor 等官方插件市场安装，部分云端沙箱代理需配合 Obsidian Headless 同步；如果只维护零散普通 Markdown 文件且不用 Bases 或 Canvas，直接用文件系统工具即可，不必引入整套技能。</div>
    <div><strong>本周上榜：</strong>本周唯一新上榜项目（原榜第 13），单周新增 +1,465，依托 55,102 的高总星基数直接切入榜单中段。</div>
  </div>
</div>

<div id="p-plannotator" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/backnotprop/plannotator">backnotprop/plannotator ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 3 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+1,370 ★</span><span class="gt-card-total">总 15,720 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>在本地浏览器运行的代理审阅与批注工作台，支持对计划文档、Markdown、HTML 产物与代码 diff 划线留言并一键回传代理。</div>
    <div><strong>场景：</strong>编码代理一次性改十几个文件或写出长份方案时，你想在独立审阅界面逐段圈改批注，替代在终端里打大段文字描述位置。</div>
    <div><strong>选型建议：</strong>通过插件或 MCP 接入主流编码代理，支持 Git、GitButler、jj 与 Perforce；如果日常只让代理修改几十行小文件，切出终端进浏览器批注会多出一层切换成本。</div>
    <div><strong>本周上榜：</strong>连续第 3 周蝉联 GitHub 原始周榜第 1，本周新增 +1,370（总星 15,720），增量较上周的 +1,764 放缓 22.3%。</div>
  </div>
</div>

<div id="p-claude-trading-skills" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/tradermonty/claude-trading-skills">tradermonty/claude-trading-skills ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 3 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+1,220 ★</span><span class="gt-card-total">总 9,095 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向个人投资者的交易流程技能集，提供市场状态判断、持仓复盘、选股筛选、经济日历与交易日志模板。</div>
    <div><strong>场景：</strong>时间有限的个人长线或波段交易者，想用固定检查清单做每周股市复盘、控制仓位风险并沉淀交易记录。</div>
    <div><strong>选型建议：</strong>Python 工具集，公开 CSV 与图表截图即可起步，接 Alpaca 或 FMP 属于可选增强；它明确不做自动下单与买卖信号预测，需要高频量化回测或全自动实盘交易的用户别选它。</div>
    <div><strong>本周上榜：</strong>连续第 3 周在榜，本周 +1,220 占总星 9,095 的 13.4%，维持稳定的中小体量活跃增长。</div>
  </div>
</div>

<div id="p-ag-ui" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/ag-ui-protocol/ag-ui">ag-ui-protocol/ag-ui ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 3 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+1,035 ★</span><span class="gt-card-total">总 22,179 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>连接后端 AI 代理与前端应用的双向事件交互协议，1.0 规范已冻结并配有 TypeScript、Python 和 .NET SDK。</div>
    <div><strong>场景：</strong>后端使用了多种异构代理框架，前端需要一套统一接口承接流式文本、工具调用、共享状态和人工审批中断。</div>
    <div><strong>选型建议：</strong>与 CopilotKit 等前端组件集成最快，可与 MCP、A2A 协议配合；如果前后端同栈且只服务单一框架，直接用框架自带的流式接口更轻，不必多加一层协议适配。</div>
    <div><strong>本周上榜：</strong>连续第 3 周在榜，本周 +1,035（总星 22,179），较上周的 +1,421 继续回落，列原始榜第 9。</div>
  </div>
</div>

### 2.2 开发者工具（2 个）

开发者工具本周保持上期原班人马，两个项目都把代码审查或浏览器调试封装成 CLI 与 MCP 接口，直接服务于 CI 卡点与编码代理的自动化验证环节。

<div id="p-open-code-review" class="gt-card" data-cat="devtools">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/alibaba/open-code-review">alibaba/open-code-review ↗</a><span class="gt-lang">Go</span><span class="gt-card-streak">连榜 3 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="devtools">+1,958 ★</span><span class="gt-card-total">总 57,286 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>阿里开源的混合架构代码审查 CLI，结合确定性规则流水线与工具调用 LLM 代理，按行输出缺陷评论并支持全库扫描。</div>
    <div><strong>场景：</strong>CI 流水线里需要一道低误报的自动评审卡点，或在代码合入前排查 NPE、线程安全、XSS 与 SQL 注入等硬缺陷。</div>
    <div><strong>选型建议：</strong>Go 编写的 CLI，支持配置 OpenAI/Anthropic 兼容模型端点；和直接让通用编码代理审 diff 比，它在基准测试中精准率更高且仅消耗约 1/9 的 token，代价是主动压低了召回率以减少噪音误报。</div>
    <div><strong>本周上榜：</strong>连续第 3 周在榜，本周 +1,958 领跑开发者工具类，总星达到 57,286（周增占比 3.4%），位列原榜第 5。</div>
  </div>
</div>

<div id="p-chrome-devtools-mcp" class="gt-card" data-cat="devtools">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/ChromeDevTools/chrome-devtools-mcp">ChromeDevTools/chrome-devtools-mcp ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 3 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="devtools">+1,061 ★</span><span class="gt-card-total">总 59,852 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Google 官方的 Chrome DevTools MCP 服务与 CLI，让编码代理直接连接真实 Chrome 查看网络请求、控制台报错和性能轨迹。</div>
    <div><strong>场景：</strong>代理改完前端代码后需要自主打开页面验证交互、排查报错堆栈，或录制真实性能 trace 定位渲染卡顿。</div>
    <div><strong>选型建议：</strong>TypeScript 实现，仅支持 Chrome 及 Chrome for Testing，且默认开启使用统计和 CrUX 数据上报（可加 <code>--no-performance-crux</code> 等参数关闭）；和 Playwright 方案比，它赢在原生 DevTools 性能剖析深度，输在不支持 Firefox 和 Safari 跨浏览器测试。</div>
    <div><strong>本周上榜：</strong>连续第 3 周在榜，本周 +1,061 仅占 59,852 总星的 1.8%，是本周大仓中增量占比最低的项目。</div>
  </div>
</div>

### 2.3 前端与设计（1 个）

前端与设计赛道连续两周仅剩 Meta 开源的 `astryx` 独撑，关注点集中在如何让人类前端工程与 AI 代理基于同一份 React 19 组件规范输出界面。

<div id="p-astryx" class="gt-card" data-cat="frontend">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/meta/astryx">meta/astryx ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 3 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="frontend">+1,803 ★</span><span class="gt-card-total">总 33,914 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Meta 内部沉淀八年的开源 React 设计系统，提供 150 多个可访问组件、CSS 变量主题与同步生成给代理看的组件文档。</div>
    <div><strong>场景：</strong>启动 React 19 新项目或企业后台时，希望人类开发者与编码代理依据同一份组件规范与 CLI 写界面，减少代理自行捏造样式。</div>
    <div><strong>选型建议：</strong>硬性要求 React 19 以上，底层用 StyleX 编写但对外暴露预构建 CSS，目前仍处 Beta 阶段；和 shadcn/ui 比，它赢在大厂级组件密度与主题一致性，输在社区外围生态和版本稳定度还在早期。</div>
    <div><strong>本周上榜：</strong>连续第 3 周在榜，本周 +1,803（总星 33,914，占比 5.3%），较上周 +2,635 继续降温，仍是前端与设计类唯一在榜项目。</div>
  </div>
</div>

### 2.4 其他（3 个）

这三个项目分属个人财务自托管、企业办公嵌入 SDK 和 Apple Watch 系统工具，彼此没有技术交集，共同点是面向明确垂直场景提供可私有化部署或可替代商业软件的方案。

<div id="p-sure" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/we-promise/sure">we-promise/sure ↗</a><span class="gt-lang">Ruby</span><span class="gt-card-streak">连榜 3 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+1,190 ★</span><span class="gt-card-total">总 18,472 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>社区接手原 Maybe Finance 开源代码库并持续维护的自托管个人记账与财富管理应用。</div>
    <div><strong>场景：</strong>不愿把银行账户、资产负债和流水交给商业记账平台，希望在本地或私有服务器跑一套完全可控的财务看板。</div>
    <div><strong>选型建议：</strong>基于 Ruby 和 Docker 部署，采用 AGPL-3.0 协议，支持网页、桌面、移动端与 LLM 代理接入；和商业记账软件比，它赢在数据私有且功能完整，输在容器运维和第三方银行账单同步需自行维护。</div>
    <div><strong>本周上榜：</strong>连续第 3 周在榜，本周 +1,190（总星 18,472，占比 6.4%），排原榜第 12。</div>
  </div>
</div>

<div id="p-univer" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/dream-num/univer">dream-num/univer ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 3 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+1,068 ★</span><span class="gt-card-total">总 32,168 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>可嵌入自有产品的开源办公文档与表格 SDK，Apache-2.0 核心覆盖电子表格、文档、幻灯片编辑与 Headless 公式计算。</div>
    <div><strong>场景：</strong>SaaS 或企业内部系统需要内嵌类 Excel/Word 编辑器，或让 AI 代理通过统一 API 批量读写工作簿数据与公式。</div>
    <div><strong>选型建议：</strong>Web SDK 核心开源可商用，但服务端实时协同、Office 导入导出与商业 AI 扩展需单独授权；和直接嵌入在线表格 SaaS 比，它赢在数据留在自有业务系统内且插件化可控，输在完整服务端协同需要自建或采购授权。</div>
    <div><strong>本周上榜：</strong>连续第 3 周在榜，本周 +1,068（总星 32,168），较上周 +2,319 再降一半，从前期爆发进入稳态。</div>
  </div>
</div>

<div id="p-hermesenabler" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/pookjw/HermesEnabler">pookjw/HermesEnabler ↗</a><span class="gt-lang">Objective-C</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+251 ★</span><span class="gt-card-total">总 2,642 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>通过侧载自签名应用在普通 Apple Watch 上开启爱马仕表盘的工具。</div>
    <div><strong>场景：</strong>拥有非爱马仕版 Apple Watch 且系统版本恰好落在支持窗口内，愿意开启开发者模式折腾表盘外观。</div>
    <div><strong>选型建议：</strong>Objective-C 原生项目，当前仅支持 watchOS 27.0 至 27.3 beta 1，需经 Xcode、Sideloadly 或 WatchBridge 自签名安装；系统版本不符或不想每 7 天续签证书的用户直接跳过。</div>
    <div><strong>本周上榜：</strong>连续第 2 周在榜，本周仅增 +251（总星 2,642），增量与体量均为全榜最小。</div>
  </div>
</div>

## 3. 热度结构

{{< fig "diagrams/02-rank.svg" "按本周新增 ★ 降序排列；前 3 名用高亮色，last30days-skill 以 +4,898 领跑，末尾 HermesEnabler 仅 +251。" >}}

{{< fig "diagrams/03-scatter.svg" "横轴为仓库总 ★（对数刻度），纵轴为本周 +★；越靠右上体量与本周增量越高。悬停任意圆点可看项目名与两个数字。" >}}

5 万星以上的四个高存量项目分化明显：`last30days-skill`（总星 77,612）单周仍拿 +4,898（占总星 6.3%），继续处在右上角孤立位置；而新进的 `obsidian-skills`（55,102，+1,465，占 2.7%）、`open-code-review`（57,286，+1,958，占 3.4%）与 `chrome-devtools-mcp`（59,852，+1,061，占 1.8%）周增比例均不足 3.5%，主要依赖庞大的原有星数基数留在周榜上。

本周真正的高弹性增长集中在 5,000 到 15,000 星区间。`n8n-io/nod` 总星只有 5,305，单周却新增 +2,065（38.9%），是本周增势最猛的中小体量项目；`ffmpeg-skill`（总星 12,730，+3,016，占 23.7%）、`stitch-skills`（16.6%）与 `modern-web-guidance-src`（14.1%）也保持了较高渗透斜率。相比之下，总星最小的 `HermesEnabler`（2,642）本周只加了 251 星，停留在垂直小圈子。

## 4. 趋势判断

{{< fig "diagrams/04-trend.svg" "柱 = 每周上榜项目新增 ★ 总和，折线 = 新上榜项目占比（右轴）。2026-W49 总增小幅回落至 26,449，新上榜占比降至 6.7%（1/15）。" >}}

1. **榜单换血几乎停滞，11 个项目已连续在榜 3 周。** 上周在榜的 14 个项目本周无一掉榜，新面孔占比从 W48 的 21.4% 降到 6.7%（1/15）；周增总和从 W47 的 61,366、W48 的 29,133 收敛至 26,449，存量项目占据了周榜绝大多数版面。
2. **AI 编程代理集中度继续冲高至 72.3%，非 AI 赛道缺少新供给。** 9 个 `ai-coding` 项目合计贡献 +19,118 ★，相比上周的 +18,890 反而微增；反观其他三个赛道（`devtools`、`frontend`、`other`）零新增项目且增量全部下滑，导致赛道集中度三周内从 38.0% → 64.8% → 72.3%。
3. **日榜热点已明显切换到下一批项目，周榜存在半周滞后。** 今日 16 个日榜项目里只有 `last30days-skill` 和 `stitch-skills` 与周榜重合，日榜前三已被 `Claude-BugHunter`、`superpowers`、`CLI-Anything` 占据，下周榜单大概率会迎来一波新旧交替。
4. **桌面级与本地文件操作型代理开始放量。** 本周增幅前四中，`ffmpeg-skill`（+3,016）和 `n8n-io/nod`（+2,065，周增 38.9%）都不是传统写代码的工具，而是直接替人剪本地视频、操作网页表单和邮箱，新入榜的 `obsidian-skills` 也瞄准本地笔记库管理。

## 5. 值得这周动手试的 3 个

- **mvanhorn/last30days-skill**：在 Claude Code 或 Codex 中全局安装技能包，Reddit、HN、Polymarket 与 GitHub 数据源无需配置即可直接运行，5 分钟能拿到一份带引用链接的近 30 天社区讨论简报。最可能卡在 X 或 YouTube 平台的账号会话或接口凭据授权。
- **n8n-io/nod**：在 macOS 14+ 设备下载客户端并填入模型 API key（或绑定 ChatGPT Plus/Pro），给它派一个只读网页巡检或邮件简报任务，15 分钟能走通授权规则确认流程。最可能卡在本地浏览器登录态隔离与企业邮箱的二次验证拦截。
- **obsidianmd/obsidian-skills**：把仓库里的 `plugins/obsidian/skills/` 复制进本地编码代理技能目录（或在 Claude/Cursor 插件市场直接启用），10 分钟就能让代理按 Obsidian 的 Markdown 和 JSON Canvas 规范整理现有笔记库。最可能卡在云端运行的代理无法访问本地库，必须额外配置 Obsidian Headless 同步。

## 6. 与上周对比

<div class="gt-table-wrap">
  <table class="gt-table gt-table-cmp">
    <thead>
      <tr><th>对比项</th><th class="gt-num">本周（W49）</th><th class="gt-num">上周（W48）</th><th class="gt-num">环比变化</th></tr>
    </thead>
    <tbody>
      <tr><td>上榜项目数</td><td class="gt-num"><strong>15</strong></td><td class="gt-num">14</td><td class="gt-num gt-delta">+1 席</td></tr>
      <tr><td>新上榜席位</td><td class="gt-num"><strong>1（6.7%）</strong></td><td class="gt-num">3（21.4%）</td><td class="gt-num gt-delta">14 席留榜</td></tr>
      <tr><td>周内新增 ★ 合计</td><td class="gt-num"><strong>+26,449</strong></td><td class="gt-num">+29,133</td><td class="gt-num gt-delta">-2,684 (-9.2%)</td></tr>
      <tr><td>最大单类赛道</td><td class="gt-num"><strong>AI 编程代理（9 个 / 72.3%）</strong></td><td class="gt-num">AI 编程代理（8 个 / 64.8%）</td><td class="gt-num gt-delta">增量占比 +7.4pp</td></tr>
    </tbody>
  </table>
</div>

- 连续在榜：14 个，其中 11 个已连续在榜 3 周（`plannotator`、`stitch-skills`、`modern-web-guidance-src`、`open-code-review`、`last30days-skill`、`chrome-devtools-mcp`、`claude-trading-skills`、`ag-ui`、`astryx`、`sure`、`univer`），3 个连续在榜 2 周（`n8n-io/nod`、`HermesEnabler`、`ffmpeg-skill`）。
- 掉榜：0 个（上周 W48 的 14 个项目本周全部留榜）。
- 周增总量比上周减少 2,684（-9.2%）；本周唯一新上榜项目为 `obsidianmd/obsidian-skills`（+1,465 ★，总星 55,102）。

## 附：分类口径

八类固定词表为 `ai-coding`（AI 编程代理）、`model-infra`（模型与推理）、`devtools`（开发者工具）、`frontend`（前端与设计）、`data-infra`（数据与基础设施）、`security`（安全）、`learning`（学习与资源）、`other`（其他）。按项目实际核心用途归类，不按语言或发布公司划分；本周无法归入前七类的项目均归入「其他」，共 `we-promise/sure`、`dream-num/univer` 与 `pookjw/HermesEnabler` 三个。
