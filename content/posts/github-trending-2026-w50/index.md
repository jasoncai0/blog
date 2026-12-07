---
title: "GitHub 周趋势 2026-W50：大换血，13 席新面孔"
date: "2026-12-07T12:42:30+08:00"
summary: "本周 15 个项目里 13 个为新面孔，总增星反弹至 +62,697（+137.0%）；stablyai/orca 单周 +15,240 居增量榜首，Claude-BugHunter 以 +7,983 排第二。"
description: "GitHub Trending 周榜 2026-W50 复盘：本周返回 15 个项目，周内新增星合计 62,697（环比升 137.0%）；上周仅 2 个项目留榜、13 个新上榜，AI 编程代理占 7 席（55.6%），安全红队、生成式 UI 与本地桌面工具集中补位。"
tags: ["github-trending"]
slug: "github-trending-2026-w50"
---

> 口径：GitHub Trending `since=weekly`，抓取于 2026-12-07 12:40（Asia/Shanghai），共 15 个项目；星数为榜单显示值，与仓库实时值可能差几十。分类词表见文末。

<div class="gt-kpis">
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>本周上榜席位</span><i class="gt-dot"></i></div><div class="gt-kpi-val">15 席</div><div class="gt-kpi-sub">较上周 15 席持平 · 2 席连榜</div></div>
  <div class="gt-kpi" data-cat="other"><div class="gt-kpi-head"><span>周内新增 ★ 合计</span><i class="gt-dot"></i></div><div class="gt-kpi-val">+62,697</div><div class="gt-kpi-sub">较上周 26,449 环比 +137.0%</div></div>
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>头号主导赛道</span><i class="gt-dot"></i></div><div class="gt-kpi-val">AI 编程代理 · 55.6%</div><div class="gt-kpi-sub">7 个项目合计 +34,829 ★</div></div>
  <div class="gt-kpi" data-cat="frontend"><div class="gt-kpi-head"><span>单周增量榜首</span><i class="gt-dot"></i></div><div class="gt-kpi-val">orca</div><div class="gt-kpi-sub">+15,240 ★ 领跑 · 新面孔 13 席 (86.7%)</div></div>
</div>

连续两周收敛后，本周周榜迎来剧烈换血：15 个席位里有 13 个首次入榜（占比 86.7%），上周在榜的 15 个项目一口气掉出 13 个，仅 `mvanhorn/last30days-skill` 与 `google-labs-code/stitch-skills` 连续第 4 周留榜。全榜周内新增星合计反弹至 62,697，较上周的 26,449 暴涨 137.0%，高于 W47 的 61,366。

AI 编程代理仍是最大赛道（7 席、+34,829 ★），但新增星占比从上周的 72.3% 回落至 55.6%（-16.7 个百分点）。原因在于多个垂直方向同时涌入高增量新面孔：安全红队技能包 `Claude-BugHunter` 单周吸星 +7,983（占 12.7%）、品牌设计系统规范清单 `awesome-design-md` 获 +5,939（占 9.5%）、本地视频剪辑工具 `autoclip`（+4,162）与远程桌面 `crossdesk`（+2,822）把其他类推到 +8,657（占 13.8%），生成式 UI 标准 `openui` 也拿下 +3,232。

原榜顺序与实际吸星能力出现明显错位。GitHub 原榜第 1 的 `anthropics/formal-math` 本周只涨 +949（总星 2,152），增量排全榜第 13；真正拉动大盘的是多代理工作台 `stablyai/orca`（+15,240，原榜第 6）和红队技能包 `Claude-BugHunter`（+7,983，原榜第 8）。此外，周榜与今日 12 个日榜项目仅有 `openui`（日榜第 10）和 `bitcoin`（日榜第 2）重合。

## 1. 本周全貌

{{< fig "diagrams/01-category.svg" "本周 15 个项目按类别分布；顶条按席位数切分，AI 编程代理占 7 席与 55.6% 新增星，其余 8 席分散在 5 个赛道。" >}}

<div class="gt-table-wrap">
  <table class="gt-table">
    <thead>
      <tr><th>#</th><th>项目 / 语言</th><th>一句话定位</th><th>类别</th><th class="gt-num">本周 +★</th><th class="gt-num">总 ★</th></tr>
    </thead>
    <tbody>
      <tr><td><span class="gt-rk is-top" data-cat="other">1</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/anthropics/formal-math"><span class="gt-owner">anthropics/</span><strong>formal-math</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Lean · 首次上榜</div></td><td><a class="gt-jump" href="#p-formal-math">Anthropic 发布的 Lean 4 数学形式化库 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+949</span><span class="gt-gain-pct">44.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:6%"></span></div></td><td class="gt-num gt-total">2,152</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="learning">2</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/VoltAgent/awesome-design-md"><span class="gt-owner">VoltAgent/</span><strong>awesome-design-md</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">— · 首次上榜</div></td><td><a class="gt-jump" href="#p-awesome-design-md">供编码代理读取的品牌 DESIGN.md 清单 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="learning"><i class="gt-dot"></i>学习与资源</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+5,939</span><span class="gt-gain-pct">4.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="learning" style="width:39%"></span></div></td><td class="gt-num gt-total">135,999</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="model-infra">3</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/p-e-w/heretic"><span class="gt-owner">p-e-w/</span><strong>heretic</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-heretic">免训练移除本地大模型拒答倾向的工具 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,057</span><span class="gt-gain-pct">4.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:13%"></span></div></td><td class="gt-num gt-total">46,094</td></tr>
      <tr><td><span class="gt-rk">04</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/mvanhorn/last30days-skill"><span class="gt-owner">mvanhorn/</span><strong>last30days-skill</strong></a></div><div class="gt-repo-meta">Python · 连榜 4 周</div></td><td><a class="gt-jump" href="#p-last30days-skill">跨 Reddit/X/HN 调研近期话题的技能 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,233</span><span class="gt-gain-pct">5.2%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:28%"></span></div></td><td class="gt-num gt-total">81,538</td></tr>
      <tr><td><span class="gt-rk">05</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/zhouxiaoka/autoclip"><span class="gt-owner">zhouxiaoka/</span><strong>autoclip</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-autoclip">本地优先的开源 AI 长视频切片桌面工具 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,162</span><span class="gt-gain-pct">18.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:27%"></span></div></td><td class="gt-num gt-total">22,751</td></tr>
      <tr><td><span class="gt-rk">06</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/stablyai/orca"><span class="gt-owner">stablyai/</span><strong>orca</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-orca">统一调度多编码代理并行工作的跨端工作台 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+15,240</span><span class="gt-gain-pct">9.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:100%"></span></div></td><td class="gt-num gt-total">160,932</td></tr>
      <tr><td><span class="gt-rk">07</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/thesysdev/openui"><span class="gt-owner">thesysdev/</span><strong>openui</strong></a><span class="gt-chip is-new">NEW</span><span class="gt-chip is-dual">周/日双榜</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-openui">面向上下文流式输出的生成式 UI 开放标准 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="frontend"><i class="gt-dot"></i>前端与设计</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,232</span><span class="gt-gain-pct">16.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="frontend" style="width:21%"></span></div></td><td class="gt-num gt-total">19,546</td></tr>
      <tr><td><span class="gt-rk">08</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/elementalsouls/Claude-BugHunter"><span class="gt-owner">elementalsouls/</span><strong>Claude-BugHunter</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-claude-bughunter">给 Claude Code 用的漏洞赏金与红队技能包 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="security"><i class="gt-dot"></i>安全</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+7,983</span><span class="gt-gain-pct">22.2%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="security" style="width:52%"></span></div></td><td class="gt-num gt-total">35,981</td></tr>
      <tr><td><span class="gt-rk">09</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/kunkundi/crossdesk"><span class="gt-owner">kunkundi/</span><strong>crossdesk</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">C++ · 首次上榜</div></td><td><a class="gt-jump" href="#p-crossdesk">支持浏览器与终端访问的轻量跨平台远程桌面 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,822</span><span class="gt-gain-pct">23.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:19%"></span></div></td><td class="gt-num gt-total">12,130</td></tr>
      <tr><td><span class="gt-rk">10</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/cathrynlavery/diagram-design"><span class="gt-owner">cathrynlavery/</span><strong>diagram-design</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">HTML · 首次上榜</div></td><td><a class="gt-jump" href="#p-diagram-design">让编码代理生成品牌 HTML/SVG 的制图技能 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,658</span><span class="gt-gain-pct">5.8%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:31%"></span></div></td><td class="gt-num gt-total">80,002</td></tr>
      <tr><td><span class="gt-rk">11</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/obra/superpowers"><span class="gt-owner">obra/</span><strong>superpowers</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Shell · 首次上榜</div></td><td><a class="gt-jump" href="#p-superpowers">带需求澄清与子代理驱动的编码代理工程框架 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+5,642</span><span class="gt-gain-pct">1.7%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:37%"></span></div></td><td class="gt-num gt-total">334,028</td></tr>
      <tr><td><span class="gt-rk">12</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/yc-software/qm"><span class="gt-owner">yc-software/</span><strong>qm</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-qm">跑在自有云端、支持团队协作的代理运行环境 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+405</span><span class="gt-gain-pct">2.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:3%"></span></div></td><td class="gt-num gt-total">16,445</td></tr>
      <tr><td><span class="gt-rk">13</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/cursor/plugins"><span class="gt-owner">cursor/</span><strong>plugins</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-plugins">Cursor 官方插件规范与开发工作流插件集 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,798</span><span class="gt-gain-pct">8.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:12%"></span></div></td><td class="gt-num gt-total">22,163</td></tr>
      <tr><td><span class="gt-rk">14</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/bitcoin/bitcoin"><span class="gt-owner">bitcoin/</span><strong>bitcoin</strong></a><span class="gt-chip is-new">NEW</span><span class="gt-chip is-dual">周/日双榜</span></div><div class="gt-repo-meta">C++ · 首次上榜</div></td><td><a class="gt-jump" href="#p-bitcoin">比特币核心全节点验证与点对点网络参考实现 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+724</span><span class="gt-gain-pct">0.8%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:5%"></span></div></td><td class="gt-num gt-total">91,791</td></tr>
      <tr><td><span class="gt-rk">15</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/google-labs-code/stitch-skills"><span class="gt-owner">google-labs-code/</span><strong>stitch-skills</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 4 周</div></td><td><a class="gt-jump" href="#p-stitch-skills">让编码代理调用 Stitch 做 UI 的技能包 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,853</span><span class="gt-gain-pct">16.8%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:19%"></span></div></td><td class="gt-num gt-total">17,007</td></tr>
    </tbody>
  </table>
</div>

这张表最明显的是原榜排位与周增量的背离：原榜第 1 的 `formal-math` 本周只涨 +949，而原榜第 6 的 `orca` 拿下 +15,240，原榜前三里只有 `awesome-design-md`（+5,939）同时进入增量前三；新面孔一口气占到 13 席。

## 2. 分类拆解

### 2.1 AI 编程代理（7 个）

这 7 个项目把重心从单个问答助手推向「多代理并行编排与工程化流程约束」，覆盖桌面/手机统一调度、团队私有部署、规范插件生态以及图表和界面生成技能。本周最值得优先看的是以 +15,240 领跑全场的 `stablyai/orca`，以及总星超过 33 万的工程流框架 `obra/superpowers`。

<div id="p-orca" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/stablyai/orca">stablyai/orca ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+15,240 ★</span><span class="gt-card-total">总 160,932 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>跨桌面、移动端与远程运行时统一调度多编码代理的开源工作台，让用户用自有 Claude Code、Codex、Grok 等订阅同时跑一队并行代理。</div>
    <div><strong>场景：</strong>需要让多个任务在隔离的 Git worktree 中同时推进，合上笔记本后仍由远端节点续跑，并在手机端收通知、看 diff 和批注打回。</div>
    <div><strong>选型建议：</strong>MIT 协议、TypeScript 编写的跨端客户端（含 iOS/Android 移动伴侣与远端服务器）；和单机跑的 Claude Code/Codex CLI 比，它赢在远程持久化、多代理并行与 Slack/Linear/GitHub 联动，如果日常只在本地开一两个终端窗口改代码，直接用原 CLI 更轻。</div>
    <div><strong>本周上榜：</strong>本周首次上榜即成为全榜增量王，单周暴涨 +15,240（占总星 160,932 的 9.5%），位列原榜第 6。</div>
  </div>
</div>

<div id="p-superpowers" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/obra/superpowers">obra/superpowers ↗</a><span class="gt-lang">Shell</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+5,642 ★</span><span class="gt-card-total">总 334,028 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>一套靠可组合技能自动触发的软件工程方法论框架，强制编码代理先澄清需求与设计方案，再按 TDD 与子代理分工连续执行数小时。</div>
    <div><strong>场景：</strong>把大需求交给代理后常遇到「不问需求就乱改代码」或「半途偏离目标」，需要用刚性流程锁住设计评审、测试先行与代码审查节奏。</div>
    <div><strong>选型建议：</strong>MIT 协议，基于 Shell 与开放技能规范，现成覆盖 Claude Code、Cursor、Codex、Antigravity、Gemini CLI 等十余种宿主；和只写几条规则的 <code>AGENTS.md</code> 比，它赢在内置完整研发流水线与多代理协同纪律，但做一次性小脚本时会显得流程偏重。</div>
    <div><strong>本周上榜：</strong>首次进入周榜（原榜第 11），本周再增 +5,642，推动总星升至全榜最高 334,028（周增占比 1.7%）。</div>
  </div>
</div>

<div id="p-diagram-design" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/cathrynlavery/diagram-design">cathrynlavery/diagram-design ↗</a><span class="gt-lang">HTML</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+4,658 ★</span><span class="gt-card-total">总 80,002 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向编码代理的编辑级制图技能包，支持 54 种图表类型，按目标网站品牌配色和字体生成可双击打开的单文件 HTML + SVG。</div>
    <div><strong>场景：</strong>写技术方案、汇报架构或做象限权衡图时，嫌模型默认生成的 Mermaid 图排版拥挤、样式粗糙，希望直接拿到能进文档的干净矢量图。</div>
    <div><strong>选型建议：</strong>MIT 协议，通过 <code>npx skills add cathrynlavery/diagram-design</code> 接入 Cursor、Claude Code、Codex 等宿主（Claude Desktop 手工传包需先跑构建脚本裁剪）；和 Mermaid 文本画图比，它赢在 54 类版式与品牌视觉贴合度，输在产物是独立 HTML/SVG，无法像 Mermaid 一样在 Markdown 原生块里一行文字微调。</div>
    <div><strong>本周上榜：</strong>本周新上榜排原榜第 10，单周增星 +4,658（占总星 80,002 的 5.8%），在所有技能类项目里增量仅次于 <code>superpowers</code>。</div>
  </div>
</div>

<div id="p-last30days-skill" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/mvanhorn/last30days-skill">mvanhorn/last30days-skill ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 4 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+4,233 ★</span><span class="gt-card-total">总 81,538 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>给编码代理用的跨平台社交调研技能，同时抓取 Reddit、X、YouTube、TikTok、HN 与 Polymarket 近 30 天的讨论与真金白银赔率。</div>
    <div><strong>场景：</strong>技术选型前摸底社区真实口碑、见客户前补最近一个月动态，避免被过时搜索结果或厂商宣传稿误导。</div>
    <div><strong>选型建议：</strong>Python 实现且 MIT 开源，Reddit、HN、Polymarket 和 GitHub 零配置即用，X 和 YouTube 等需配置密钥或浏览器会话；和常规网页搜索相比，它赢在按社区互动和市场赔率重排信号，输在强依赖第三方平台接口与 30 天时间窗。</div>
    <div><strong>本周上榜：</strong>全榜唯二连续 4 周在榜的项目之一，本周 +4,233 守住原榜第 4（总星 81,538，周增占 5.2%）。</div>
  </div>
</div>

<div id="p-stitch-skills" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/google-labs-code/stitch-skills">google-labs-code/stitch-skills ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 4 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+2,853 ★</span><span class="gt-card-total">总 17,007 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Google 官方围绕 Stitch 推出的 Agent Skills 集合，将 16 项技能打包成设计、构建与工具三组插件，打通 Stitch 设计稿与前端代码。</div>
    <div><strong>场景：</strong>团队使用 Google Stitch 产出界面原型，希望编码代理按项目规范直接读取 Stitch MCP 并落地可运行页面组件。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，硬性依赖 Stitch API Key 与 Stitch MCP 服务，兼容 Antigravity、Claude Code、Codex、Cursor 等；如果团队设计源头一直在 Figma 而不是 Stitch，直接上 Figma MCP，不必迁入这套技能。</div>
    <div><strong>本周上榜：</strong>同样连续第 4 周在榜，本周新增 +2,853 反而高于上周的 +2,387（总星 17,007，占比 16.8%），韧性明显强于上周退榜的其他技能包。</div>
  </div>
</div>

<div id="p-plugins" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/cursor/plugins">cursor/plugins ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+1,798 ★</span><span class="gt-card-total">总 22,163 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Cursor 官方插件清单规范与首批官方插件集合，涵盖深度分支审计（Thermos）、PR 评审画布、持续学习记忆和代理专用 CLI 模式。</div>
    <div><strong>场景：</strong>重度使用 Cursor 的团队想把代码审查标准、学习复盘、文档画布或内部工程规范封装成团队可一键装卸的插件包。</div>
    <div><strong>选型建议：</strong>仓库内每个目录自带 <code>.cursor-plugin/plugin.json</code> 清单，注意仓库当前未声明开源许可证（license 为空）；如果是多编辑器混用团队，优先看遵循开放 Agent Skills 标准的方案，别把团队资产绑死在 Cursor 专有清单上。</div>
    <div><strong>本周上榜：</strong>本周新上榜列第 13，新增 +1,798（总星 22,163，占比 8.1%）。</div>
  </div>
</div>

<div id="p-qm" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/yc-software/qm">yc-software/qm ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+405 ★</span><span class="gt-card-total">总 16,445 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>可自部署在自有云上的团队多人协作代理运行环境，把个人隔离沙箱、Slack 频道协作、定时任务与内部 Web 应用打包在一起。</div>
    <div><strong>场景：</strong>公司不愿把代码、凭据和业务上下文放进厂商托管的共享 Bot，希望全员共用一套可按人和频道隔离权限与记忆的常驻代理。</div>
    <div><strong>选型建议：</strong>MIT 协议，基于 TypeScript 自带模型无关运行时，支持 DigitalOcean、E2B、Render 等部署（也有托管版 Agent 37）；和个人桌面代理工作台 <code>stablyai/orca</code> 比，它赢在组织级权限隔离与 Slack 协同，但个人开发者自建一套后端沙箱运维偏重。</div>
    <div><strong>本周上榜：</strong>本周新上榜列第 12，周增 +405（总星 16,445，占比 2.5%），绝对增量在全榜垫底。</div>
  </div>
</div>

### 2.2 安全（1 个）

安全赛道本周由 `elementalsouls/Claude-BugHunter` 单独撑起，它把传统漏洞赏金方法论与 681 个公开漏洞报告模式做成了编码代理技能包，成为本周周榜第二大吸星来源。

<div id="p-claude-bughunter" class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/elementalsouls/Claude-BugHunter">elementalsouls/Claude-BugHunter ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+7,983 ★</span><span class="gt-card-total">总 35,981 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向漏洞赏金挖掘与授权红队作业的 Claude Code 技能包，打包了 85 个技能、16 个斜杠命令、681 条公开报告模式与 Burp MCP 集成。</div>
    <div><strong>场景：</strong>安全研究员或红队工程师在做 Web 渗透、企业身份（M365/Entra/Okta）测试与漏洞报告撰写时，让代理按漏洞分类和范围守则推进排查。</div>
    <div><strong>选型建议：</strong>MIT 协议、面向 Claude Code 插件系统（HackerOne 凭据可选）；和通用编码审查工具比，它赢在沉淀了 24 类漏洞载荷与绕过表，但仅限授权测试范围使用，普通业务研发团队日常做 CI 代码扫描应选常规 SAST/SCA，别直接套攻击面剧本。</div>
    <div><strong>本周上榜：</strong>本周首次上榜即飙出 +7,983（占总星 35,981 的 22.2%），高居全榜周增量第 2 位（原榜第 8）。</div>
  </div>
</div>

### 2.3 学习与资源（1 个）

学习与资源类本周仅 `VoltAgent/awesome-design-md` 上榜，但单项目就吸走 +5,939 ★，折射出开发者用纯 Markdown 规范直接喂给编码代理做前端的流行趋势。

<div id="p-awesome-design-md" class="gt-card" data-cat="learning">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/VoltAgent/awesome-design-md">VoltAgent/awesome-design-md ↗</a><span class="gt-lang">—</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="learning">+5,939 ★</span><span class="gt-card-total">总 135,999 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>按品牌网站拆解整理的 <code>DESIGN.md</code> 设计系统文档合集，把色彩、字体、排版间距与组件规则写成纯 Markdown 供编码代理直接读取。</div>
    <div><strong>场景：</strong>用编码代理或 Google Stitch 生成落地页与后台界面时，不想自己从零写视觉规范、也不想导出复杂 Figma JSON，直接拷一份现成品牌规范放进项目根目录。</div>
    <div><strong>选型建议：</strong>MIT 开源清单、零构建工具依赖；和直接装 React 组件库（如 shadcn/ui）比，它赢在零框架绑定且模型理解成本极低，但属于外观规范参考而不是可运行代码，生产项目仍需配合真实组件库落地交互与可访问性。</div>
    <div><strong>本周上榜：</strong>本周首次上榜即拿下原榜第 2、周增量第 3（+5,939），总星达到 135,999（周增占 4.4%）。</div>
  </div>
</div>

### 2.4 前端与设计（1 个）

前端与设计本周由 `thesysdev/openui` 接棒入榜，聚焦 AI 应用里「模型边输出边渲染富交互组件」的流式协议与运行时标准。

<div id="p-openui" class="gt-card" data-cat="frontend">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/thesysdev/openui">thesysdev/openui ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span><span class="gt-chip is-dual">周/日双榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="frontend">+3,232 ★</span><span class="gt-card-total">总 19,546 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向生成式 UI 的开源全栈标准与流式渲染框架，内置紧凑的 OpenUI Lang 语言（号称比 JSON 省最多 67% token）以及图表、表单、表格组件库。</div>
    <div><strong>场景：</strong>开发 AI Copilot 或对话式业务应用，希望模型在流式返回过程中逐步把表格、图表和交互表单渲染出来，而不是等整段 JSON 输出完毕。</div>
    <div><strong>选型建议：</strong>MIT 协议、TypeScript 编写，核心支持 React、Vue、Svelte 与 Angular（内置开箱即用组件库仅限 React）；和通用代理事件协议 AG-UI 比，它赢在专攻模型端 UI 生成与 token 压缩，如果前端交互只是一般文本气泡加少数几个工具卡片，直接写死固定组件更可控。</div>
    <div><strong>本周上榜：</strong>本周首次入榜并同时登上今日日榜第 10，单周新增 +3,232（占总星 19,546 的 16.5%），位列原榜第 7。</div>
  </div>
</div>

### 2.5 模型与推理（1 个）

模型与推理本周只有 `p-e-w/heretic` 一席，主打本地消费级显卡半小时免训练修改开源模型权重，但选型前必须注意该仓库目前已归档停更。

<div id="p-heretic" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/p-e-w/heretic">p-e-w/heretic ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+2,057 ★</span><span class="gt-card-total">总 46,094 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>免重训的本地大语言模型行为修改工具，通过正反提示词对比与数学方向消除（abliteration）去除模型拒答倾向、套话（slop）和过度迎合。</div>
    <div><strong>场景：</strong>研究本地开源权重模型对齐机制，或需要快速压低模型在特定生成任务里的模板化废话与多余拒答，手头只有单张消费级 GPU。</div>
    <div><strong>选型建议：</strong>AGPL-3.0 协议、Python 工具（支持 4-bit 量化省显存，覆盖主流稠密模型与部分 MoE/混合架构），且<strong>仓库在 2026-11-28 后已标记为归档只读</strong>；和 LoRA 微调比，它赢在零训练成本、半天内出结果，但对后续新增模型架构不会再跟进维护。</div>
    <div><strong>本周上榜：</strong>尽管仓库已归档，本周仍以原榜第 3 的位置吸星 +2,057（总星 46,094，占比 4.5%），属于老牌社区项目因话题发酵回榜。</div>
  </div>
</div>

### 2.6 其他（4 个）

这 4 个项目横跨创作者视频切片、远程桌面、Lean 4 数学证明与区块链节点，彼此没有直接关联。其中 `zhouxiaoka/autoclip` 与 `kunkundi/crossdesk` 分别主打高颜值本地桌面体验和跨终端直连，增幅均接近两成；`anthropics/formal-math` 则是 Anthropic 放出的形式化数学证明集。

<div id="p-autoclip" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/zhouxiaoka/autoclip">zhouxiaoka/autoclip ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+4,162 ★</span><span class="gt-card-total">总 22,751 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>本地优先的开源 AI 视频切片桌面工具，输入视频链接、本地文件或直播回放即可自动找高光、追踪说话人、烧录字幕并生成封面文案，同时内置 MCP 接口。</div>
    <div><strong>场景：</strong>把长播客、课程或访谈批量拆成适配抖音、小红书、TikTok 和 YouTube Shorts 的竖屏短视频，不想按月付商业剪辑订阅费。</div>
    <div><strong>选型建议：</strong>MIT 协议、Python 驱动本地剪辑渲染，支持自有 API 或配合 Ollama / Whisper / SenseVoice 完全离线运行；和上周在榜的 <code>ffmpeg-skill</code> 比，它赢在开箱即用的桌面界面与样式模板克隆（v1.6），如果是想在编码代理里无头批处理简单剪辑，后者更轻。</div>
    <div><strong>本周上榜：</strong>本周首次上榜即居原榜第 5，单周新增 +4,162（占总星 22,751 的 18.3%）。</div>
  </div>
</div>

<div id="p-crossdesk" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/kunkundi/crossdesk">kunkundi/crossdesk ↗</a><span class="gt-lang">C++</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+2,822 ★</span><span class="gt-card-total">总 12,130 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>基于自研 MiniRTC 的轻量跨平台远程桌面软件，支持桌面、浏览器、iOS/Android 移动端以及终端 Sixel/ANSI 视图访问，并附带多机控制墙 DeskHub。</div>
    <div><strong>场景：</strong>个人或运维需要用浏览器、手机甚至 SSH 终端同时查看和控制多台 Windows、macOS、Linux 主机，或在局域网内不经云端直接 IP 互连。</div>
    <div><strong>选型建议：</strong>C++ 实现、支持自托管（GitHub 识别许可证为 <code>NOASSERTION</code>，商用前需自行核对源码声明）；和 RustDesk 等成熟远控比，它赢在原生终端控屏、批量文件下发与 DeskHub 多屏预览，但社区生态和长期稳定性仍在追赶期。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 9），新增 +2,822 占到总星 12,130 的 23.3%，弹性在非 AI 项目里最高。</div>
  </div>
</div>

<div id="p-formal-math" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/anthropics/formal-math">anthropics/formal-math ↗</a><span class="gt-lang">Lean</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+949 ★</span><span class="gt-card-total">总 2,152 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Anthropic 公开的 Lean 4 机器验证数学形式化证明仓库，每个子目录对应一项独立论文或猜想的形式化工程（包括黎曼 Zeta 零点、ETH 与 VP≠VNP 相关结果）。</div>
    <div><strong>场景：</strong>形式化验证研究者或 AI 数学评测团队需要查阅、复现或基准对比提交至 Palomar 的前沿 Lean 4 证明工程。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，每个子目录各自锁定 Lake 与 Lean 4 / Mathlib 工具链版本，必须在子目录内单独构建；如果只是想学 Lean 4 语法入门或找通用数学库，直接看官方 Mathlib4 文档，这个仓库面向具体论文级证明验证。</div>
    <div><strong>本周上榜：</strong>总星仅 2,152 却冲上本周原榜第 1，单周 +949 占比高达 44.1%，是全榜成长斜率最陡的小基数新项目。</div>
  </div>
</div>

<div id="p-bitcoin" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/bitcoin/bitcoin">bitcoin/bitcoin ↗</a><span class="gt-lang">C++</span><span class="gt-chip is-new">本周新上榜</span><span class="gt-chip is-dual">周/日双榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+724 ★</span><span class="gt-card-total">总 91,791 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Bitcoin Core 比特币点对点网络参考实现，提供完整的区块与交易共识验证、全节点软件以及可选的钱包和图形界面。</div>
    <div><strong>场景：</strong>需要独立验证链上交易合法性而不信任第三方节点接口，或为比特币核心协议和相关基础设施做构建测试与 PR 复核。</div>
    <div><strong>选型建议：</strong>MIT 协议、C++ 主导，对本地磁盘空间与初始区块同步带宽有硬门槛；如果应用只需收发少量转账或查询余额，接入轻钱包或索引服务 API 更现实，没必要自建全节点。</div>
    <div><strong>本周上榜：</strong>老牌基石仓库罕见回归周榜第 14 并挂在今日日榜第 2，但周增仅 +724，占 91,791 总星的 0.8%，为全榜增量比率最低。</div>
  </div>
</div>

## 3. 热度结构

{{< fig "diagrams/02-rank.svg" "按本周新增 ★ 降序排列；前 3 名用赛道色高亮，orca 以 +15,240 断层领先，末尾 qm 仅 +405。" >}}

{{< fig "diagrams/03-scatter.svg" "横轴为仓库总 ★（对数刻度），纵轴为本周 +★；orca 与 superpowers 居右上高存量区，formal-math 位于左下高占比区。悬停任意圆点可看项目名与两个数字。" >}}

本周 8 万星以上的 6 个大仓把绝大部分绝对增量收进口袋：`stablyai/orca`（总星 160,932，+15,240，占 9.5%）一骑绝尘，独自贡献了全榜近四分之一的新增星；`VoltAgent/awesome-design-md`（135,999，+5,939）、`obra/superpowers`（334,028，+5,642）、`cathrynlavery/diagram-design`（80,002，+4,658）与 `mvanhorn/last30days-skill`（81,538，+4,233）紧随其后。同在高存量区的 `bitcoin/bitcoin`（91,791）本周仅加 +724（0.8%），属于纯存量驱动上榜。

真正的成长弹性落在 4 万星以下的中小体量区。`anthropics/formal-math` 以 2,152 总星拿下 +949（44.1%），斜率全榜第一；2 万星上下同时走出 4 个高弹性新秀：`kunkundi/crossdesk`（12,130，+2,822，占 23.3%）、`elementalsouls/Claude-BugHunter`（35,981，+7,983，占 22.2%）、`zhouxiaoka/autoclip`（22,751，+4,162，占 18.3%）和 `thesysdev/openui`（19,546，+3,232，占 16.5%）。连榜 4 周的 `stitch-skills`（17,007，+2,853，占 16.8%）仍在放量，反观同体量的 `yc-software/qm`（16,445）周增只有 +405（2.5%）。

## 4. 趋势判断

{{< fig "diagrams/04-trend.svg" "柱 = 每周上榜项目新增 ★ 总和，折线 = 新上榜项目占比（右轴）。2026-W50 总增反弹至 +62,697（+137.0%），新面孔占比由 6.7% 飙升至 86.7%。" >}}

1. **老代理工具集体退潮，新一批「工程纪律 + 多代理编排」上位。** 连续霸榜三周的 `plannotator`、`ffmpeg-skill`、`open-code-review` 等 13 个项目本周全部掉出榜单，取而代之的是调度多代理并行运行的 `orca`、约束工程流程的 `superpowers` 与服务团队自托管的 `qm`，仅 `last30days-skill` 和 `stitch-skills` 连榜 4 周。
2. **周增总和走出两周低谷，但热度重新向单一头部集中。** 全榜周增从 W48 的 29,133、W49 的 26,449 跃升至 W50 的 62,697（+137.0%），仅前两名 `orca`（+15,240）和 `Claude-BugHunter`（+7,983）就拿走了 23,223 ★（占全榜 37.0%）。
3. **Agent Skills 正在突破写代码本身，向安全红队、图表设计与前端规范扩散。** 本周最活跃的技能包不再局限于改代码，而是覆盖漏洞赏金（`Claude-BugHunter`，+7,983）、品牌 UI 规范（`awesome-design-md`，+5,939）与编辑级矢量制图（`diagram-design`，+4,658）。
4. **日榜已经率先切向「本地模型推理引擎」，下周大概率轮动到推理基础设施。** 今日 12 个日榜项目仅有 `openui` 和 `bitcoin` 与周榜重叠，日榜前五里有三个是消费级硬件与本地模型推理引擎（`Niko1221/Strata`、`jundot/omlx`、`jesdga95/basalt`），另有 `unslothai/unsloth`（第 9）与 `Infisical/infisical`（第 6），下周 `model-infra` 赛道预计明显扩容。

## 5. 值得这周动手试的 3 个

- **stablyai/orca**：从官网或 GitHub Releases 下载桌面端，接入本机已登录的 Claude Code 或 Codex 订阅后建两个并行 Git worktree，10 分钟就能看到两路代理各自跑完测试再在界面逐行审 diff 的效果。最可能卡在远端服务器 SSH/工作区权限或手机通知配对。
- **thesysdev/openui**：用官方脚手架拉起 React 示例工程并填入一个大模型 API key，10 分钟能直观体验模型边流式输出 OpenUI Lang 边渐进渲染出图表和交互表单，比等待整块 JSON 响应轻快得多。最可能卡在自定义业务组件尚未注册到提示词白名单导致渲染回退。
- **cathrynlavery/diagram-design**：在终端跑 `npx skills add cathrynlavery/diagram-design` 安装技能，对编码代理输入一句架构图或四象限图需求（甚至指定参考站点提取配色），5 分钟就能双击打开它产出的单文件 HTML + SVG。最可能卡在较复杂拓扑图出现文字拥挤，需要再补一句尺寸或拆图提示。

## 6. 与上周对比

<div class="gt-table-wrap">
  <table class="gt-table gt-table-cmp">
    <thead>
      <tr><th>对比项</th><th class="gt-num">本周（W50）</th><th class="gt-num">上周（W49）</th><th class="gt-num">环比变化</th></tr>
    </thead>
    <tbody>
      <tr><td>上榜项目数</td><td class="gt-num"><strong>15</strong></td><td class="gt-num">15</td><td class="gt-num gt-delta">持平</td></tr>
      <tr><td>新上榜席位</td><td class="gt-num"><strong>13（86.7%）</strong></td><td class="gt-num">1（6.7%）</td><td class="gt-num gt-delta">2 席留榜</td></tr>
      <tr><td>周内新增 ★ 合计</td><td class="gt-num"><strong>+62,697</strong></td><td class="gt-num">+26,449</td><td class="gt-num gt-delta">+36,248 (+137.0%)</td></tr>
      <tr><td>最大单类赛道</td><td class="gt-num"><strong>AI 编程代理（7 个 / 55.6%）</strong></td><td class="gt-num">AI 编程代理（9 个 / 72.3%）</td><td class="gt-num gt-delta">增量占比 -16.7pp</td></tr>
    </tbody>
  </table>
</div>

- 连续在榜：2 个，均已连续 4 周在榜（`mvanhorn/last30days-skill` 与 `google-labs-code/stitch-skills`）。
- 掉榜：13 个（上周 W49 除上述 2 个外全部退榜，包括上周原榜第 1 `plannotator`，以及 `ffmpeg-skill`、`n8n-io/nod`、`open-code-review`、`obsidian-skills`、`chrome-devtools-mcp`、`modern-web-guidance-src`、`claude-trading-skills`、`ag-ui`、`astryx`、`sure`、`univer`、`HermesEnabler`）。
- 本周 13 个新上榜项目合计贡献 +55,611 ★，占全榜总增量的 88.7%。

## 附：分类口径

八类固定词表为 `ai-coding`（AI 编程代理）、`model-infra`（模型与推理）、`devtools`（开发者工具）、`frontend`（前端与设计）、`data-infra`（数据与基础设施）、`security`（安全）、`learning`（学习与资源）、`other`（其他）。按项目实际核心用途归类，不按语言或发布公司划分；本周无法归入前七类的 4 个项目归入「其他」，分别是视频切片桌面工具 `zhouxiaoka/autoclip`、跨平台远程桌面 `kunkundi/crossdesk`、Lean 4 数学形式化证明库 `anthropics/formal-math` 以及区块链核心节点 `bitcoin/bitcoin`。
