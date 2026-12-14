---
title: "GitHub 周趋势 2026-W51：本地推理引擎集体上位"
date: "2026-12-14T12:55:11+08:00"
summary: "本周 19 席里 16 席是新面孔，本地推理引擎占 5 席；orca 单周 +19,830 ★ 领跑，magnitude 一周涨掉 46% 的总星。"
description: "GitHub Trending 周榜 2026-W51 复盘：本周返回 19 个项目，周内新增星合计 96,465（环比 +53.9%，近五周最高）；16 席新面孔，本地推理引擎占 5 席、合计 +25,309；stablyai/orca 单周 +19,830 居增量榜首，magnitudedev/magnitude 以 +8,800 居原榜第一。"
tags: ["github-trending"]
slug: "github-trending-2026-w51"
---

> 口径：GitHub Trending `since=weekly`，抓取于 2026-12-14 12:44（Asia/Shanghai），共 19 个项目；星数为榜单显示值，与仓库实时值可能差几十。分类词表见文末。

<div class="gt-kpis">
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>本周上榜席位</span><i class="gt-dot"></i></div><div class="gt-kpi-val">19 席</div><div class="gt-kpi-sub">较上周 15 席变化 +4 席 · 3 席连榜</div></div>
  <div class="gt-kpi" data-cat="other"><div class="gt-kpi-head"><span>周内新增 ★ 合计</span><i class="gt-dot"></i></div><div class="gt-kpi-val">+96,465</div><div class="gt-kpi-sub">较上周 62,697 环比 +53.9%</div></div>
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>头号主导赛道</span><i class="gt-dot"></i></div><div class="gt-kpi-val">AI 编程代理 · 52.3%</div><div class="gt-kpi-sub">8 个项目合计 +50,488 ★</div></div>
  <div class="gt-kpi" data-cat="frontend"><div class="gt-kpi-head"><span>单周增量榜首</span><i class="gt-dot"></i></div><div class="gt-kpi-val">orca</div><div class="gt-kpi-sub">+19,830 ★ 领跑 · 新面孔 16 席 (84.2%)</div></div>
</div>

本周 19 个席位里 16 个是新面孔（84.2%），只有三席留下，而这三席上周才刚上榜。名单换血不稀奇，稀奇的是换进来的东西同质：本地推理引擎从上周 1 席涨到 5 席，合计 +25,309 ★，占全榜增量的 26.2%。

增量榜和原榜几乎对不上号。原榜第 1 的 `magnitudedev/magnitude`（+8,800）在增量里只排第 3；真正拉动大盘的是原榜第 10 的 `stablyai/orca`（+19,830，占全榜 11.0%）和原榜第 8 的 `Niko1221/Strata`（+9,653）。原榜第 17 的 `hindsightai/hindsight`（+7,709）与原榜第 19 的 `tt-a1i/archify`（+5,253）也都挤进增量前五。

全榜周内新增星合计 96,465，比上周的 62,697 涨 53.9%，是近五周最高（W47 61,366、W48 29,133、W49 26,449）。语言分布没有大变：Python 7 个、TypeScript 5 个、JavaScript 3 个、C++ 2 个、Rust 1 个。

## 1. 本周全貌

{{< fig "diagrams/01-category.svg" "本周 19 个项目按类别分布；AI 编程代理占 8 席、52.3% 的新增星，模型与推理从上周 1 席涨到 5 席、拿下 26.2%。" >}}

<div class="gt-table-wrap">
  <table class="gt-table">
    <thead>
      <tr><th>#</th><th>项目 / 语言</th><th>一句话定位</th><th>类别</th><th class="gt-num">本周 +★</th><th class="gt-num">总 ★</th></tr>
    </thead>
    <tbody>
      <tr><td><span class="gt-rk is-top" data-cat="model-infra">1</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/magnitudedev/magnitude"><span class="gt-owner">magnitudedev/</span><strong>magnitude</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Rust · 首次上榜</div></td><td><a class="gt-jump" href="#p-magnitude">把模型分摊到 GPU、内存与 SSD 的本地推理引擎 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+8,800</span><span class="gt-gain-pct">46.0%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:44%"></span></div></td><td class="gt-num gt-total">19,138</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="ai-coding">2</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/RinDig/icm-architect"><span class="gt-owner">RinDig/</span><strong>icm-architect</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-icm-architect">把文件夹结构当代理架构来设计的技能包 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+5,251</span><span class="gt-gain-pct">43.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:26%"></span></div></td><td class="gt-num gt-total">12,062</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="ai-coding">3</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/langbot-app/LangBot"><span class="gt-owner">langbot-app/</span><strong>LangBot</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-langbot">把 AI 机器人接进 Slack、微信等聊天平台 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,981</span><span class="gt-gain-pct">20.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:25%"></span></div></td><td class="gt-num gt-total">24,515</td></tr>
      <tr><td><span class="gt-rk">04</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/mksglu/context-mode"><span class="gt-owner">mksglu/</span><strong>context-mode</strong></a><span class="gt-chip is-new">NEW</span><span class="gt-chip is-dual">周/日双榜</span></div><div class="gt-repo-meta">JavaScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-context-mode">把工具输出挡在编码代理上下文外的插件 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,596</span><span class="gt-gain-pct">9.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:18%"></span></div></td><td class="gt-num gt-total">39,345</td></tr>
      <tr><td><span class="gt-rk">05</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/jesdga95/basalt"><span class="gt-owner">jesdga95/</span><strong>basalt</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">C++ · 首次上榜</div></td><td><a class="gt-jump" href="#p-basalt">面向 Blackwell 显卡的本地推理引擎 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,397</span><span class="gt-gain-pct">49.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:17%"></span></div></td><td class="gt-num gt-total">6,856</td></tr>
      <tr><td><span class="gt-rk">06</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/BitterSecurity/Decepticon"><span class="gt-owner">BitterSecurity/</span><strong>Decepticon</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-decepticon">自动跑渗透测试与漏洞验证的红队代理 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="security"><i class="gt-dot"></i>安全</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,924</span><span class="gt-gain-pct">32.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="security" style="width:20%"></span></div></td><td class="gt-num gt-total">12,225</td></tr>
      <tr><td><span class="gt-rk">07</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/thesysdev/openui"><span class="gt-owner">thesysdev/</span><strong>openui</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-openui">生成式 UI 的开放标准与 React 实现 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="frontend"><i class="gt-dot"></i>前端与设计</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,643</span><span class="gt-gain-pct">19.8%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="frontend" style="width:23%"></span></div></td><td class="gt-num gt-total">23,455</td></tr>
      <tr><td><span class="gt-rk">08</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Niko1221/Strata"><span class="gt-owner">Niko1221/</span><strong>Strata</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">C++ · 首次上榜</div></td><td><a class="gt-jump" href="#p-strata">一键装好、跑在消费级硬件上的推理引擎 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+9,653</span><span class="gt-gain-pct">15.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:49%"></span></div></td><td class="gt-num gt-total">62,785</td></tr>
      <tr><td><span class="gt-rk">09</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/koala73/worldmonitor"><span class="gt-owner">koala73/</span><strong>worldmonitor</strong></a><span class="gt-chip is-new">NEW</span><span class="gt-chip is-dual">周/日双榜</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-worldmonitor">实时地缘、航运与市场态势监控面板 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="data-infra"><i class="gt-dot"></i>数据与基础设施</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,340</span><span class="gt-gain-pct">2.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="data-infra" style="width:12%"></span></div></td><td class="gt-num gt-total">94,328</td></tr>
      <tr><td><span class="gt-rk">10</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/stablyai/orca"><span class="gt-owner">stablyai/</span><strong>orca</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-orca">用自带订阅批量调度编码代理的跨端工作台 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+19,830</span><span class="gt-gain-pct">11.0%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:100%"></span></div></td><td class="gt-num gt-total">180,476</td></tr>
      <tr><td><span class="gt-rk">11</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/andrewyng/openworker"><span class="gt-owner">andrewyng/</span><strong>openworker</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-openworker">面向日常工作的桌面 AI 同事与代理 SDK <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,385</span><span class="gt-gain-pct">10.2%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:12%"></span></div></td><td class="gt-num gt-total">23,494</td></tr>
      <tr><td><span class="gt-rk">12</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/PurpleDoubleD/locally-uncensored"><span class="gt-owner">PurpleDoubleD/</span><strong>locally-uncensored</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-locally-uncensored">本地聊天、绘画、视频一体的桌面工作室 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,362</span><span class="gt-gain-pct">38.7%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:17%"></span></div></td><td class="gt-num gt-total">8,685</td></tr>
      <tr><td><span class="gt-rk">13</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Infisical/infisical"><span class="gt-owner">Infisical/</span><strong>infisical</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-infisical">统一管理密钥、证书与代理访问的安全平台 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="security"><i class="gt-dot"></i>安全</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,735</span><span class="gt-gain-pct">5.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="security" style="width:9%"></span></div></td><td class="gt-num gt-total">34,034</td></tr>
      <tr><td><span class="gt-rk">14</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/unslothai/unsloth"><span class="gt-owner">unslothai/</span><strong>unsloth</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-unsloth">既能跑模型也能微调的本地桌面应用 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,418</span><span class="gt-gain-pct">2.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:12%"></span></div></td><td class="gt-num gt-total">83,887</td></tr>
      <tr><td><span class="gt-rk">15</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/jackwener/OpenCLI"><span class="gt-owner">jackwener/</span><strong>OpenCLI</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">JavaScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-opencli">把网站与登录态浏览器变成代理可用的 CLI <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,483</span><span class="gt-gain-pct">4.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:7%"></span></div></td><td class="gt-num gt-total">33,357</td></tr>
      <tr><td><span class="gt-rk">16</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/VoltAgent/awesome-design-md"><span class="gt-owner">VoltAgent/</span><strong>awesome-design-md</strong></a></div><div class="gt-repo-meta">— · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-awesome-design-md">供编码代理读取的品牌 DESIGN.md 清单 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="learning"><i class="gt-dot"></i>学习与资源</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,664</span><span class="gt-gain-pct">3.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="learning" style="width:24%"></span></div></td><td class="gt-num gt-total">140,238</td></tr>
      <tr><td><span class="gt-rk">17</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/hindsightai/hindsight"><span class="gt-owner">hindsightai/</span><strong>hindsight</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-hindsight">让代理跨会话记住并学会经验的记忆层 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+7,709</span><span class="gt-gain-pct">10.6%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:39%"></span></div></td><td class="gt-num gt-total">72,658</td></tr>
      <tr><td><span class="gt-rk">18</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/jundot/omlx"><span class="gt-owner">jundot/</span><strong>omlx</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-omlx">菜单栏管理的 Mac 本地推理服务 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,041</span><span class="gt-gain-pct">4.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:5%"></span></div></td><td class="gt-num gt-total">25,682</td></tr>
      <tr><td><span class="gt-rk">19</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/tt-a1i/archify"><span class="gt-owner">tt-a1i/</span><strong>archify</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">JavaScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-archify">把想法或仓库画成交互图的代理技能 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+5,253</span><span class="gt-gain-pct">4.8%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:26%"></span></div></td><td class="gt-num gt-total">109,769</td></tr>
    </tbody>
  </table>
</div>

这张表最该注意的是原榜顺序与增量排序的错位：前四名里只有 `magnitudedev/magnitude` 的增量排进前三，第 2、第 4 名的增量分别排第 6 和第 11；反过来，排在 17、19 位的两个项目增量都在前五。挑项目时看「本周 +★」那列，比看序号有用。

## 2. 分类拆解

### 2.1 AI 编程代理（8 个）

这一类的共同取向是「不再比谁更会写代码，而是比谁管得住代理」：调度（orca）、记忆（hindsight）、上下文（context-mode）、结构（icm-architect）、入口（OpenCLI）各占一角，纯技能包只剩 archify 一个。最值得看的是 orca。

<div id="p-orca" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/stablyai/orca">stablyai/orca ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+19,830 ★</span><span class="gt-card-total">总 180,476 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把一群编码代理当成「机器人团队」来派活的工作台，桌面、手机、远端三端共享同一会话。</div>
    <div><strong>场景：</strong>手上有多个模型订阅（Claude Code、Codex、Grok 等）和几台机器，想把一个任务拆给多个代理并行跑，再回到一个界面收结果。</div>
    <div><strong>选型建议：</strong>和「开几个终端各跑一个代理」比，它赢在会话能在 chat 与 CLI 之间来回切而不丢上下文，也能从 Slack 或手机下指令；输在要先把各家代理账号接进来，团队没有统一订阅时配置很费劲。单人单代理的轻活，终端更省。</div>
    <div><strong>本周上榜：</strong>单周 +19,830 ★，全榜增量第一，也是唯一破万的；总星 180,476 全榜最高，原榜却只排第 10。</div>
  </div>
</div>
<div id="p-hindsight" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/hindsightai/hindsight">hindsightai/hindsight ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+7,709 ★</span><span class="gt-card-total">总 72,658 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>给代理加长期记忆的服务，目标是让代理从做过的事里学到偏好，而不只是检索历史。</div>
    <div><strong>场景：</strong>每次新开会话都要重新交代项目约定和上次做到哪，代理反复犯同样的错。</div>
    <div><strong>选型建议：</strong>和「把历史对话塞进 RAG 或知识图谱」比，它把记忆做成可写入、可演化的层，接入方式是 LLM wrapper 或 MCP；代价是多一个服务和存储要运维，一次性任务不值得上。</div>
    <div><strong>本周上榜：</strong>+7,709 ★ 排增量第 4，原榜第 17，典型的位置靠后、吸星靠前。</div>
  </div>
</div>
<div id="p-archify" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/tt-a1i/archify">tt-a1i/archify ↗</a><span class="gt-lang">JavaScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+5,253 ★</span><span class="gt-card-total">总 109,769 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把想法、方案或仓库变成可交互图与一页纸答案的代理技能，覆盖架构诊断、PR 讲解和口播视频。</div>
    <div><strong>场景：</strong>评审前要把系统结构讲清楚，或者刚接手陌生仓库，先要一张能点开的图。</div>
    <div><strong>选型建议：</strong>和 Mermaid、diagrams-as-code 比，它产出可交互 HTML，胜在能讲能点；输在产物不是纯文本，要进文档仓库、走 PR diff 的图还是 Mermaid 稳。</div>
    <div><strong>本周上榜：</strong>+5,253 ★（增量第 5），总星 109,769，原榜第 19 位。</div>
  </div>
</div>
<div id="p-icm-architect" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/RinDig/icm-architect">RinDig/icm-architect ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+5,251 ★</span><span class="gt-card-total">总 12,062 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>用文件夹结构代替编排代码来组织代理工作的技能，按 ICM 方法论把状态摊在 markdown 文件里。</div>
    <div><strong>场景：</strong>代理任务越堆越多，编排脚本越来越难看懂，希望人也能直接读出系统当前状态。</div>
    <div><strong>选型建议：</strong>和 LangGraph 这类代码编排比，它把流程变成可读目录，改起来不用碰代码；但没有运行时保证，复杂分支、重试、并发还得写代码。项目 7 月建仓、1.2 万星，生产用先小范围验证。</div>
    <div><strong>本周上榜：</strong>+5,251 ★，占其总星 43.5%，一周涨掉近一半身家。</div>
  </div>
</div>
<div id="p-langbot" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/langbot-app/LangBot">langbot-app/LangBot ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+4,981 ★</span><span class="gt-card-total">总 24,515 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把 AI 机器人接进 Slack、Discord、微信、飞书、QQ 等聊天平台的开源框架，自带工作流、知识库和插件市场。</div>
    <div><strong>场景：</strong>要在社区群或客服群里放一个能查文档、答常规问题的机器人，又不想按平台各写一套。</div>
    <div><strong>选型建议：</strong>和自建 Bot 比，它省掉多平台适配和后台；只做一个平台、逻辑极简时，用官方 SDK 更轻。</div>
    <div><strong>本周上榜：</strong>+4,981 ★，占总星 20.3%，是 AI 编程代理里少见的平台型项目，其余多是代理增强件。</div>
  </div>
</div>
<div id="p-context-mode" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/mksglu/context-mode">mksglu/context-mode ↗</a><span class="gt-lang">JavaScript</span><span class="gt-chip is-new">本周新上榜</span><span class="gt-chip is-dual">周/日双榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+3,596 ★</span><span class="gt-card-total">总 39,345 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把工具输出挡在编码代理上下文之外的本地插件，用沙箱和 SQLite 全文检索按需取回。</div>
    <div><strong>场景：</strong>跑测试、构建、grep 的输出把上下文撑爆，代理开始忘事、开始重复劳动。</div>
    <div><strong>选型建议：</strong>和「换更长上下文的模型」比，它省 token 且数据不出本机；代价是多一层插件和索引，短会话收益不明显。号称支持 11 种代理，团队混用代理时省心。</div>
    <div><strong>本周上榜：</strong>+3,596 ★，是本周仅有的两个同时进日榜的项目之一，热度不像纯周榜堆积。</div>
  </div>
</div>
<div id="p-openworker" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/andrewyng/openworker">andrewyng/openworker ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+2,385 ★</span><span class="gt-card-total">总 23,494 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向日常工作的桌面 AI 同事，外加一套给开发者搭代理应用的 harness SDK。</div>
    <div><strong>场景：</strong>想让桌面代理在既有工具链里跑调研、写作、代码审阅这类多步任务，且每步权限可控。</div>
    <div><strong>选型建议：</strong>和通用聊天客户端比，它把「把活干完」当主线、审批内建；生态还新（7 月建仓、2.3 万星），要跑长期生产流程先看 SDK 文档的成熟度。</div>
    <div><strong>本周上榜：</strong>+2,385 ★，增量第 15，属于稳定上榜而非爆发。</div>
  </div>
</div>
<div id="p-opencli" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/jackwener/OpenCLI">jackwener/OpenCLI ↗</a><span class="gt-lang">JavaScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+1,483 ★</span><span class="gt-card-total">总 33,357 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把任意网站和已登录的 Chrome 变成代理可调用的 CLI，内置 170+ 站点适配器。</div>
    <div><strong>场景：</strong>代理要登录内网后台导数据、填表单，但不想导出 cookie 交给浏览器自动化。</div>
    <div><strong>选型建议：</strong>和 Playwright MCP、browser-use 比，它复用你已登录的浏览器，不需要模型去理解页面结构；输在站点适配器要跟着页面改版维护。</div>
    <div><strong>本周上榜：</strong>+1,483 ★，增量第 18，排名靠前但吸星有限，存量项目。</div>
  </div>
</div>

### 2.2 模型与推理（5 个）

五个席位都在解决「在自己机器上跑模型」，分工不同：magnitude 和 Strata 抢「一键装好」，basalt 抢特定硬件，unsloth 把训练也塞进桌面应用，omlx 守 Mac 上的服务端。最值得看的是 magnitude。

<div id="p-strata" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Niko1221/Strata">Niko1221/Strata ↗</a><span class="gt-lang">C++</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+9,653 ★</span><span class="gt-card-total">总 62,785 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向消费级硬件的一键推理引擎，覆盖 Intel、AMD、NVIDIA、Apple，按显存分档提供模型包。</div>
    <div><strong>场景：</strong>想在自己机器上跑 Qwen、DeepSeek 这类模型，又不想折腾编译和量化参数。</div>
    <div><strong>选型建议：</strong>和 magnitude 比，它更强调硬件全覆盖和现成模型包，适合不想看参数的人；要追最新模型、深调后端，还是 llama.cpp 系更灵活。</div>
    <div><strong>本周上榜：</strong>+9,653 ★ 排增量第 2，原榜第 8；9 月建仓，不到三个月做到 6.3 万星。</div>
  </div>
</div>
<div id="p-magnitude" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/magnitudedev/magnitude">magnitudedev/magnitude ↗</a><span class="gt-lang">Rust</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+8,800 ★</span><span class="gt-card-total">总 19,138 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把模型分摊到 GPU、内存和 SSD 的本地推理引擎，让普通 Mac 和 PC 跑得动大模型。</div>
    <div><strong>场景：</strong>手里是 16–32GB 内存的普通机器，想本地跑开源模型给编码代理用，又不想先研究量化。</div>
    <div><strong>选型建议：</strong>和 llama.cpp、Ollama 比，它主打装好即用、一键接现有代理；输在生态广度，冷门模型可能没有现成包。6 月建仓、1.9 万星，属新项目。</div>
    <div><strong>本周上榜：</strong>+8,800 ★，占其总星 46.0%，近一半的星是一周涨的；原榜第 1，增量只排第 3。</div>
  </div>
</div>
<div id="p-basalt" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/jesdga95/basalt">jesdga95/basalt ↗</a><span class="gt-lang">C++</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+3,397 ★</span><span class="gt-card-total">总 6,856 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>只针对 NVIDIA Blackwell 优化的本地推理引擎，把 MoE 的专家权重放系统内存，支持多卡。</div>
    <div><strong>场景：</strong>手上有 RTX 50 系或 DGX Spark，想跑大 MoE 模型又不想全塞进显存。</div>
    <div><strong>选型建议：</strong>硬件不对直接排除——没有 Blackwell 就别选；有的话它是少见的针对性优化。和通用引擎比赢在 Blackwell 吞吐，输在覆盖面（只支持 Linux/Windows x64 与 Arm64）。</div>
    <div><strong>本周上榜：</strong>+3,397 ★，占总星 49.5%。10 月建仓、6,856 星的小项目，一周涨了近一半。</div>
  </div>
</div>
<div id="p-unsloth" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/unslothai/unsloth">unslothai/unsloth ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+2,418 ★</span><span class="gt-card-total">总 83,887 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>既能跑模型也能微调的本地桌面应用，支持 GGUF、MLX 和一批新模型。</div>
    <div><strong>场景：</strong>手里有数据想快速微调一个小模型，或者只想在桌面先跑起来试用。</div>
    <div><strong>选型建议：</strong>和 Axolotl、LLaMA-Factory 比，它把跑和训放进一个桌面应用，门槛低；要做严肃训练流水线、多机调度，还是回到脚本化框架。</div>
    <div><strong>本周上榜：</strong>+2,418 ★，只占总星 2.9%，存量项目被顺带浏览，不算爆发。</div>
  </div>
</div>
<div id="p-omlx" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/jundot/omlx">jundot/omlx ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+1,041 ★</span><span class="gt-card-total">总 25,682 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Mac 上的 LLM 推理服务，带连续批处理和 KV 缓存分层（内存 + SSD），从菜单栏管理。</div>
    <div><strong>场景：</strong>在 Mac 上长期跑一个本地模型服务给编码工具用，需要扛住多请求并发。</div>
    <div><strong>选型建议：</strong>和 Ollama、LM Studio 比，它专攻 Apple Silicon 的并发与缓存复用，能省重复 prefill；只支持 macOS，跨平台团队别选。</div>
    <div><strong>本周上榜：</strong>+1,041 ★，全榜增量最低，长尾席位。</div>
  </div>
</div>

### 2.3 安全（2 个）

一端是攻击，一端是防守。Decepticon 让代理自己跑红队，Infisical 管密钥与证书——看似无关，其实都在回答「代理拿了权限之后怎么被管住」。

<div id="p-decepticon" class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/BitterSecurity/Decepticon">BitterSecurity/Decepticon ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+3,924 ★</span><span class="gt-card-total">总 12,225 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>自动跑红队渗透的代理，把侦察到漏洞验证串成一条链。</div>
    <div><strong>场景：</strong>授权范围内做漏洞挖掘、CTF 或内部红队演练，想让代理先把重复侦察跑完。</div>
    <div><strong>选型建议：</strong>和商业扫描器比，它更接近「代理自己决定下一步」；但自动化攻击的误操作成本高，必须先划授权边界、放进隔离环境。合规敏感的场景别直接上。</div>
    <div><strong>本周上榜：</strong>+3,924 ★，占总星 32.1%，2025 年 6 月建仓、1.2 万星。</div>
  </div>
</div>
<div id="p-infisical" class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Infisical/infisical">Infisical/infisical ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+1,735 ★</span><span class="gt-card-total">总 34,034 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>开源的密钥、证书与特权访问管理平台，今年把 AI 代理访问控制也放了进来。</div>
    <div><strong>场景：</strong>密钥散在 .env 和 CI 变量里，或者要给代理发短期凭据。</div>
    <div><strong>选型建议：</strong>和 Vault 比，它更贴开发者体验、自带证书与 PKI；重度合规、需要 HSM 的场景 Vault 更成熟。自托管的运维成本要先算。</div>
    <div><strong>本周上榜：</strong>+1,735 ★，只占总星 5.1%，稳定存量，本周进榜和「给代理管密钥」这个话题有关。</div>
  </div>
</div>

### 2.4 前端与设计（1 个）

openui 是协议层。加上上周留下的 awesome-design-md，本周「让代理产出 UI」的两条路各占一席：一条定标准，一条给素材。

<div id="p-openui" class="gt-card" data-cat="frontend">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/thesysdev/openui">thesysdev/openui ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="frontend">+4,643 ★</span><span class="gt-card-total">总 23,455 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>生成式 UI 的开放标准加 React 实现，把模型的流式输出映射成界面组件。</div>
    <div><strong>场景：</strong>做 AI 应用，模型边生成边渲染卡片、表单，而不是吐一段 markdown。</div>
    <div><strong>选型建议：</strong>和 Vercel AI SDK 的生成式 UI 比，它是协议层，换框架也能用；生态还早，已经锁死某家 SDK 的项目直接用官方方案更快。</div>
    <div><strong>本周上榜：</strong>+4,643 ★，连续第 2 周在榜，是上周 15 席里留下的 3 席之一。</div>
  </div>
</div>

### 2.5 数据与基础设施（1 个）

worldmonitor 把 OSINT 面板、REST API 和 MCP server 绑在一个仓库里，是本周唯一的基础设施类项目。

<div id="p-worldmonitor" class="gt-card" data-cat="data-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/koala73/worldmonitor">koala73/worldmonitor ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span><span class="gt-chip is-dual">周/日双榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="data-infra">+2,340 ★</span><span class="gt-card-total">总 94,328 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>实时地缘、冲突、航运与市场态势的监控面板，附 REST API 与 MCP server。</div>
    <div><strong>场景：</strong>做风险或供应链研判，要把新闻、航运、市场数据放到一个屏上；或者让代理通过 MCP 查态势。</div>
    <div><strong>选型建议：</strong>和商业 OSINT 平台比，它开源可自托管、有 API；但数据源质量要自己评估，AGPL-3.0 也限制闭源分发。只看新闻用网页版就够。</div>
    <div><strong>本周上榜：</strong>+2,340 ★，本周两个进日榜的项目之一；原榜第 9，增量第 16。</div>
  </div>
</div>

### 2.6 学习与资源（1 个）

清单类项目只剩 awesome-design-md，且它是连续第二周在榜。

<div id="p-awesome-design-md" class="gt-card" data-cat="learning">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/VoltAgent/awesome-design-md">VoltAgent/awesome-design-md ↗</a><span class="gt-lang">—</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="learning">+4,664 ★</span><span class="gt-card-total">总 140,238 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>按品牌整理的 DESIGN.md 清单，丢进项目就能让编码代理照着生成同风格 UI。</div>
    <div><strong>场景：</strong>要让代理产出「像某品牌」的页面，又不想从头写设计规范。</div>
    <div><strong>选型建议：</strong>和完整设计系统（组件库 + token）比，它只是一份可读的 markdown，轻、上手快；但定义不了组件行为，复杂交互还得上真设计系统。注意品牌素材的授权。</div>
    <div><strong>本周上榜：</strong>+4,664 ★，连续 2 周在榜，总星 140,238 为本周体量第二。</div>
  </div>
</div>

### 2.7 其他（1 个）

locally-uncensored 是本地 AI 桌面工作台，聊天、绘图、视频、编码代理都在一个应用里，放不进上面任何一类。

<div id="p-locally-uncensored" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/PurpleDoubleD/locally-uncensored">PurpleDoubleD/locally-uncensored ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+3,362 ★</span><span class="gt-card-total">总 8,685 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Windows 和 Linux 上的本地 AI 桌面工作室，聊天、绘图、视频、编码代理一个应用装完。</div>
    <div><strong>场景：</strong>不想碰 Docker 和命令行，只想在自己电脑上把开源模型用起来。</div>
    <div><strong>选型建议：</strong>和 LM Studio 比，它把图像、视频生成也塞了进来；代价是 AGPL-3.0，商用集成要看许可证。macOS 用户本周用不了。</div>
    <div><strong>本周上榜：</strong>+3,362 ★，占总星 38.7%，3 月建仓、8,685 星的小项目一周涨近四成。</div>
  </div>
</div>

## 3. 热度结构

{{< fig "diagrams/02-rank.svg" "按本周新增星降序排列；orca 以 19,830 领跑，Strata 9,653 与 magnitude 8,800 紧随，第 4 名之后曲线明显收敛。" >}}

{{< fig "diagrams/03-scatter.svg" "总 ★ 与本周 +★ 的四象限散点；对角线以上是增量型项目，以下靠存量。悬停任意圆点可看项目名与两个数字。" >}}

增量头部三个之后迅速收敛：orca（+19,830）、Strata（+9,653）、magnitude（+8,800）之后，第 4 名 hindsight 的 7,709 已经掉了一个台阶，19 个项目里有 10 个增量不到 4,000。中位数只有 3,924，说明榜单大半是「跟着头部喝汤」。

散点图能看出两种上榜方式。一种是增量型：magnitude 一周涨掉总星的 46.0%，basalt 49.5%，icm-architect 43.5%，locally-uncensored 38.7%，四个项目的星数在三到五成之间是新长出来的。另一种是存量惯性：unsloth 增量只占总星 2.9%，awesome-design-md 3.3%，archify 4.8%，大仓库进榜更多是被顺带浏览。日榜与周榜的交集只有 context-mode 和 worldmonitor 两个，本周热度以周为单位发酵，不是当天爆点。

## 4. 趋势判断

{{< fig "diagrams/04-trend.svg" "近五周的周新增星合计（柱）与新上榜占比（线）：W49 触底 26,449 后连续两周回升，本周到 96,465，新面孔占比回到 84.2%。" >}}

1. **本地推理的卖点从「跑得动」变成「装得快、接得上代理」。** magnitude 和 Strata 的 README 都在强调一键安装与接入现成编码代理，5 席合计 +25,309 ★、占全榜 26.2%，而上周这个赛道只有 1 席。
2. **AI 编程代理正在从「技能包」变成「底座」。** 8 席里 5 席是调度、记忆、上下文、CLI、结构这类基础设施，纯技能包只剩 archify；增量占比从上周 55.6% 降到 52.3%，不是退潮，是被本地推理分走了一块。
3. **榜单半衰期在继续缩短。** 19 席里 16 席新面孔，留下的 3 席全都只连 2 周；上周 15 席掉了 12 个，包括上周增量第二的 `Claude-BugHunter`（+7,983）。

## 5. 值得这周动手试的 3 个

- **magnitudedev/magnitude**：装安装包约 10 分钟，选一个 8–12GB 的模型包，接上你在用的编码代理，能立刻看到本地模型跑起来。最容易卡在显存不够，先从 4-bit 小模型试。
- **mksglu/context-mode**：给一个代理装插件约 5 分钟，跑一次带测试的会话，对比装前后的上下文占用。卡点在它只覆盖支持的那 11 种代理。
- **tt-a1i/archify**：在代理里装技能约 5 分钟，给它一个仓库路径要一张架构图，能立刻拿到可点击的 HTML。卡点是复杂仓库的图会拥挤，需要手动收范围。

## 6. 与上周对比

<div class="gt-table-wrap">
  <table class="gt-table gt-table-cmp">
    <thead>
      <tr><th>对比项</th><th class="gt-num">本周（W51）</th><th class="gt-num">上周（W50）</th><th class="gt-num">环比变化</th></tr>
    </thead>
    <tbody>
      <tr><td>上榜项目数</td><td class="gt-num"><strong>19</strong></td><td class="gt-num">15</td><td class="gt-num gt-delta">+4 席</td></tr>
      <tr><td>新上榜席位</td><td class="gt-num"><strong>16（84.2%）</strong></td><td class="gt-num">13（86.7%）</td><td class="gt-num gt-delta">3 席留榜</td></tr>
      <tr><td>周内新增 ★ 合计</td><td class="gt-num"><strong>+96,465</strong></td><td class="gt-num">+62,697</td><td class="gt-num gt-delta">+33,768 (+53.9%)</td></tr>
      <tr><td>最大单类赛道</td><td class="gt-num"><strong>AI 编程代理（8 个 / 52.3%）</strong></td><td class="gt-num">AI 编程代理（7 个 / 55.6%）</td><td class="gt-num gt-delta">增量占比 -3.2pp</td></tr>
    </tbody>
  </table>
</div>

- 连续在榜：`stablyai/orca`、`thesysdev/openui`、`VoltAgent/awesome-design-md`（各 2 周）
- 掉榜：12 个，含上周原榜第 1 的 `anthropics/formal-math`（本周未见）、上周增量第二的 `elementalsouls/Claude-BugHunter`（+7,983）和总星 33 万的 `obra/superpowers`

## 附：分类口径

八类按项目实际用途划分，不按语言或公司：`ai-coding` 涵盖编码代理、技能包与 MCP 工具；`model-infra` 含推理、训练与评测；`devtools` 覆盖 CLI 与调试工具；`frontend` 管 UI 框架与设计；`data-infra` 是数据库、可观测性与云原生；`security` 覆盖攻防两端；`learning` 是清单与教程。本周归入「其他」的是 `PurpleDoubleD/locally-uncensored`（本地 AI 桌面工作室，跨聊天、绘图、视频与编码）。
