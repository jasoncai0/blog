---
title: "GitHub 周趋势 2026-W51：本地推理引擎集体上位"
date: "2026-12-14T14:19:03+08:00"
summary: "本周 19 席里 16 席是新面孔，本地推理引擎占 5 席；stablyai/orca 单周 +19,830 ★ 领跑，Niko1221/Strata 与 magnitudedev/magnitude 分列增量二三位。"
description: "GitHub Trending 周榜 2026-W51 复盘：本周返回 19 个项目，周内新增星合计 96,465（环比 +53.9%，近五周最高）；16 席新面孔，模型与推理赛道从上周 1 席扩到 5 席、合计 +25,309 ★；stablyai/orca 以 +19,830 ★ 居增量榜首，magnitudedev/magnitude 排原榜第一。"
tags: ["github-trending"]
slug: "github-trending-2026-w51"
---

> 口径：GitHub Trending `since=weekly`，抓取于 2026-12-14 14:14（Asia/Shanghai），共 19 个项目；星数为榜单显示值，与仓库实时值可能差几十。分类词表见文末。

<div class="gt-kpis">
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>本周上榜席位</span><i class="gt-dot"></i></div><div class="gt-kpi-val">19 席</div><div class="gt-kpi-sub">较上周 15 席变化 +4 席 · 3 席连榜</div></div>
  <div class="gt-kpi" data-cat="other"><div class="gt-kpi-head"><span>周内新增 ★ 合计</span><i class="gt-dot"></i></div><div class="gt-kpi-val">+96,465</div><div class="gt-kpi-sub">较上周 62,697 环比 +53.9%</div></div>
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>头号主导赛道</span><i class="gt-dot"></i></div><div class="gt-kpi-val">AI 编程代理 · 52.3%</div><div class="gt-kpi-sub">8 个项目合计 +50,488 ★</div></div>
  <div class="gt-kpi" data-cat="frontend"><div class="gt-kpi-head"><span>单周增量榜首</span><i class="gt-dot"></i></div><div class="gt-kpi-val">orca</div><div class="gt-kpi-sub">+19,830 ★ 领跑 · 新面孔 16 席 (84.2%)</div></div>
</div>

本周 19 个席位里有 16 个首次进榜（占比 84.2%），上周上榜的 15 个项目只留下 3 个，而且这 3 个也都是上周才刚新进榜。与前几周最大不同在于增量流向：模型与推理引擎从 W50 的 1 席（+2,057 ★）扩到本周 5 席，合计吸星 +25,309 ★，占全榜增量的 26.2%。

原榜顺序和实际周增量明显错位。原榜第 1 的 `magnitudedev/magnitude`（+8,800 ★）在增量里只排第 3；真正拉动大盘的是原榜第 10 的 `stablyai/orca`（+19,830 ★，单项目占全榜总增量的 20.6%）和原榜第 8 的 `Niko1221/Strata`（+9,653 ★）。排在原榜第 17 的 `hindsightai/hindsight`（+7,709 ★）和第 19 的 `tt-a1i/archify`（+5,253 ★）也都挤进了增量前五。

全榜周内新增星合计 +96,465 ★，比 W50 的 +62,697 ★ 涨 53.9%，创下 W47 以来五周新高（W47 为 61,366、W48 为 29,133、W49 为 26,449）。语言分布保持以脚本和全栈为主：Python 7 个、TypeScript 5 个、JavaScript 3 个、C++ 2 个、Rust 1 个，另有 1 个纯 Markdown 清单无主语言；今日 12 个日榜项目里只有 `mksglu/context-mode` 和 `koala73/worldmonitor` 与周榜重合，说明多数周榜增量集中在本周早些时候完成。

## 1. 本周全貌

{{< fig "diagrams/01-category.svg" "本周 19 个项目按类别分布；AI 编程代理占 8 席、贡献 52.3% 新增星，模型与推理扩至 5 席、拿下 26.2%。" >}}

<div class="gt-table-wrap">
  <table class="gt-table">
    <thead>
      <tr><th>#</th><th>项目 / 语言</th><th>一句话定位</th><th>类别</th><th class="gt-num">本周 +★</th><th class="gt-num">总 ★</th></tr>
    </thead>
    <tbody>
      <tr><td><span class="gt-rk is-top" data-cat="model-infra">1</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/magnitudedev/magnitude"><span class="gt-owner">magnitudedev/</span><strong>magnitude</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Rust · 首次上榜</div></td><td><a class="gt-jump" href="#p-magnitude">跨 GPU/内存/SSD 跑大模型的本地推理引擎 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+8,800</span><span class="gt-gain-pct">45.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:44%"></span></div></td><td class="gt-num gt-total">19,177</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="ai-coding">2</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/RinDig/icm-architect"><span class="gt-owner">RinDig/</span><strong>icm-architect</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-icm-architect">用目录结构替代编排代码的代理工作区技能 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+5,251</span><span class="gt-gain-pct">43.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:26%"></span></div></td><td class="gt-num gt-total">12,083</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="ai-coding">3</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/langbot-app/LangBot"><span class="gt-owner">langbot-app/</span><strong>LangBot</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-langbot">把 AI 助手接入微信、飞书、Slack 的机器人平台 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,981</span><span class="gt-gain-pct">20.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:25%"></span></div></td><td class="gt-num gt-total">24,544</td></tr>
      <tr><td><span class="gt-rk">04</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/mksglu/context-mode"><span class="gt-owner">mksglu/</span><strong>context-mode</strong></a><span class="gt-chip is-new">NEW</span><span class="gt-chip is-dual">周/日双榜</span></div><div class="gt-repo-meta">JavaScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-context-mode">隔离工具输出、省掉 99% 上下文的编码代理插件 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,596</span><span class="gt-gain-pct">9.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:18%"></span></div></td><td class="gt-num gt-total">39,441</td></tr>
      <tr><td><span class="gt-rk">05</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/jesdga95/basalt"><span class="gt-owner">jesdga95/</span><strong>basalt</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">C++ · 首次上榜</div></td><td><a class="gt-jump" href="#p-basalt">专攻 Blackwell 显卡优化的本地推理引擎 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,397</span><span class="gt-gain-pct">49.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:17%"></span></div></td><td class="gt-num gt-total">6,872</td></tr>
      <tr><td><span class="gt-rk">06</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/BitterSecurity/Decepticon"><span class="gt-owner">BitterSecurity/</span><strong>Decepticon</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-decepticon">自托管的红队渗透测试与漏洞验证自主代理 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="security"><i class="gt-dot"></i>安全</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,924</span><span class="gt-gain-pct">31.7%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="security" style="width:20%"></span></div></td><td class="gt-num gt-total">12,370</td></tr>
      <tr><td><span class="gt-rk">07</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/thesysdev/openui"><span class="gt-owner">thesysdev/</span><strong>openui</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-openui">面向流式输出、跨前端框架的生成式 UI 开放标准 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="frontend"><i class="gt-dot"></i>前端与设计</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,643</span><span class="gt-gain-pct">19.8%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="frontend" style="width:23%"></span></div></td><td class="gt-num gt-total">23,474</td></tr>
      <tr><td><span class="gt-rk">08</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Niko1221/Strata"><span class="gt-owner">Niko1221/</span><strong>Strata</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">C++ · 首次上榜</div></td><td><a class="gt-jump" href="#p-strata">全硬件一键安装跑大模型的本地推理引擎 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+9,653</span><span class="gt-gain-pct">15.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:49%"></span></div></td><td class="gt-num gt-total">62,844</td></tr>
      <tr><td><span class="gt-rk">09</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/koala73/worldmonitor"><span class="gt-owner">koala73/</span><strong>worldmonitor</strong></a><span class="gt-chip is-new">NEW</span><span class="gt-chip is-dual">周/日双榜</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-worldmonitor">开源全球地缘、航运与市场实时态势监控台 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="data-infra"><i class="gt-dot"></i>数据与基础设施</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,340</span><span class="gt-gain-pct">2.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="data-infra" style="width:12%"></span></div></td><td class="gt-num gt-total">94,391</td></tr>
      <tr><td><span class="gt-rk">10</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/stablyai/orca"><span class="gt-owner">stablyai/</span><strong>orca</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-orca">用自有订阅跨桌面手机调度多编码代理的工作台 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+19,830</span><span class="gt-gain-pct">11.0%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:100%"></span></div></td><td class="gt-num gt-total">180,696</td></tr>
      <tr><td><span class="gt-rk">11</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/andrewyng/openworker"><span class="gt-owner">andrewyng/</span><strong>openworker</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-openworker">日常办公桌面 AI 同事与开源代理开发 SDK <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,385</span><span class="gt-gain-pct">10.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:12%"></span></div></td><td class="gt-num gt-total">23,501</td></tr>
      <tr><td><span class="gt-rk">12</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/PurpleDoubleD/locally-uncensored"><span class="gt-owner">PurpleDoubleD/</span><strong>locally-uncensored</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-locally-uncensored">免终端的本地对话、生图、视频与编码桌面工作室 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,362</span><span class="gt-gain-pct">38.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:17%"></span></div></td><td class="gt-num gt-total">8,726</td></tr>
      <tr><td><span class="gt-rk">13</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Infisical/infisical"><span class="gt-owner">Infisical/</span><strong>infisical</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-infisical">统一管密钥、证书与代理权限的开源安全平台 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="security"><i class="gt-dot"></i>安全</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,735</span><span class="gt-gain-pct">5.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="security" style="width:9%"></span></div></td><td class="gt-num gt-total">34,036</td></tr>
      <tr><td><span class="gt-rk">14</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/unslothai/unsloth"><span class="gt-owner">unslothai/</span><strong>unsloth</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-unsloth">本地运行与微调大模型及扩散模型的桌面应用 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,418</span><span class="gt-gain-pct">2.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:12%"></span></div></td><td class="gt-num gt-total">83,897</td></tr>
      <tr><td><span class="gt-rk">15</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/jackwener/OpenCLI"><span class="gt-owner">jackwener/</span><strong>OpenCLI</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">JavaScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-opencli">把网站与登录态 Chrome 变成代理可用的 CLI <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,483</span><span class="gt-gain-pct">4.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:7%"></span></div></td><td class="gt-num gt-total">33,370</td></tr>
      <tr><td><span class="gt-rk">16</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/VoltAgent/awesome-design-md"><span class="gt-owner">VoltAgent/</span><strong>awesome-design-md</strong></a></div><div class="gt-repo-meta">— · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-awesome-design-md">供编码代理直接读取的品牌 DESIGN.md 清单 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="learning"><i class="gt-dot"></i>学习与资源</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,664</span><span class="gt-gain-pct">3.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="learning" style="width:24%"></span></div></td><td class="gt-num gt-total">140,268</td></tr>
      <tr><td><span class="gt-rk">17</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/hindsightai/hindsight"><span class="gt-owner">hindsightai/</span><strong>hindsight</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-hindsight">让代理跨会话总结经验并持续学习的记忆系统 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+7,709</span><span class="gt-gain-pct">10.6%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:39%"></span></div></td><td class="gt-num gt-total">72,715</td></tr>
      <tr><td><span class="gt-rk">18</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/jundot/omlx"><span class="gt-owner">jundot/</span><strong>omlx</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-omlx">Mac 菜单栏管理、带 SSD 缓存的 MLX 推理服务 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,041</span><span class="gt-gain-pct">4.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:5%"></span></div></td><td class="gt-num gt-total">25,687</td></tr>
      <tr><td><span class="gt-rk">19</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/tt-a1i/archify"><span class="gt-owner">tt-a1i/</span><strong>archify</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">JavaScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-archify">把想法或代码库生成可交互架构图的代理技能 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+5,253</span><span class="gt-gain-pct">4.8%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:26%"></span></div></td><td class="gt-num gt-total">109,802</td></tr>
    </tbody>
  </table>
</div>

这张表最该盯的是头部集中度与排名错位：AI 编程代理与模型推理两类合占 13 席、吃掉全榜 78.6% 的新增星，而原榜第 17、19 位的周增量反超了原榜第 2 到第 7 位，挑项目看「本周 +★」比看原榜序号更靠谱。

## 2. 分类拆解

### 2.1 AI 编程代理（8 个）

这 8 个项目把重点从「模型自己写代码」移到「外围工程底座」：调度工作台（`orca`）、长期记忆（`hindsight`）、上下文节流（`context-mode`）、目录规范（`icm-architect`）、浏览器入口（`OpenCLI`）和聊天入口（`LangBot`）各自卡位，最值得看的是增量断层第一的 `stablyai/orca`。

<div id="p-orca" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/stablyai/orca">stablyai/orca ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+19,830 ★</span><span class="gt-card-total">总 180,696 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>用你现有的 Claude Code、Codex 或 Grok 订阅同时调度多路编码代理的跨端工作台，桌面、手机与远端运行时共享会话。</div>
    <div><strong>场景：</strong>手头有多个长任务要在隔离的 Git worktree 里并行推进，合上电脑后希望远端节点继续跑，并在手机端收通知、看 diff 和批注打回。</div>
    <div><strong>选型建议：</strong>MIT 协议，TypeScript 编写，支持桌面端、iOS/Android 移动伴侣和远端 SSH 节点；和自己开多个终端窗口跑 CLI 比，它赢在对话与终端状态互通、且能从 Slack 或 Linear 直接派活，但如果日常只开单代理改小需求，直接用原 CLI 更省配置。</div>
    <div><strong>本周上榜：</strong>本周连榜第 2 周，单周 +19,830 ★ 居全榜增量第一，占全榜新增星的 20.6%，总星 180,696 为全榜最高，但原榜只排第 10。</div>
  </div>
</div>
<div id="p-hindsight" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/hindsightai/hindsight">hindsightai/hindsight ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+7,709 ★</span><span class="gt-card-total">总 72,715 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>让 AI 代理跨会话持续学习并总结经验的长期记忆系统，而不只是把历史对话片段检索回来。</div>
    <div><strong>场景：</strong>每次新开会话都要重新交代项目约定和踩过的坑，代理在不同对话里反复犯同一种错误。</div>
    <div><strong>选型建议：</strong>MIT 协议，可通过独立服务、嵌入式库、LLM wrapper 或 MCP 接入现有代理；和把历史聊天塞进普通 RAG 或知识图谱比，它针对长期记忆评测做了专门的 retain/recall/reflect 机制，代价是多一层记忆服务需要维护，一次性脚本任务用不上。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 17），单周新增 +7,709 ★ 排全榜增量第 4，总星 72,715（周增占 10.6%）。</div>
  </div>
</div>
<div id="p-archify" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/tt-a1i/archify">tt-a1i/archify ↗</a><span class="gt-lang">JavaScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+5,253 ★</span><span class="gt-card-total">总 109,802 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把想法、方案或代码仓库直接生成可交互 HTML 图表与一页纸讲解的编码代理技能，支持 10 种图型、架构诊断与 PR 演练。</div>
    <div><strong>场景：</strong>技术评审前要把系统结构或缓存未命中链路讲清楚，或刚接手陌生仓库时需要一份能点击缩放的可视化导览。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，兼容 Claude Code、Codex、Cursor 与 OpenCode；和 Mermaid 或 D2 等文本画图工具比，它能产出带交互说明与 1080p 演示视频的单文件页面，输在产物不是纯文本，需要放进 Markdown 跟着 PR diff 审阅时仍以 Mermaid 更稳。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 19），单周新增 +5,253 ★ 挤进增量第 5，总星达到 109,802。</div>
  </div>
</div>
<div id="p-icm-architect" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/RinDig/icm-architect">RinDig/icm-architect ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+5,251 ★</span><span class="gt-card-total">总 12,083 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>用带编号的文件夹层级与 Markdown 状态文件替代代理编排代码的开源技能，遵循开放 <code>SKILL.md</code> 格式。</div>
    <div><strong>场景：</strong>多步骤代理工作流写进 Python 编排脚本后难以排查卡在哪一步，希望人和任意模型打开目录就能看清当前状态。</div>
    <div><strong>选型建议：</strong>MIT 协议，输出以 <code>AGENTS.md</code> 为入口的纯目录工作区，适配 Codex、Claude Code、Cursor 等宿主；和 LangGraph 这类代码级状态机比，它赢在零运行时依赖且人类可读，输在缺少并发调度、重试与强类型校验，复杂生产链路还是需要编排代码。</div>
    <div><strong>本周上榜：</strong>本周首次上榜即冲到原榜第 2，单周 +5,251 ★ 占其总星 12,083 的 43.5%，属于高爆发新项目。</div>
  </div>
</div>
<div id="p-langbot" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/langbot-app/LangBot">langbot-app/LangBot ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+4,981 ★</span><span class="gt-card-total">总 24,544 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把大模型与 Dify、n8n 工作流接进 Slack、Discord、Telegram、微信、企微、飞书和 QQ 的多平台机器人平台。</div>
    <div><strong>场景：</strong>需要把内部知识库问答、社群答疑或定时提醒直接部署到团队常用的即时通讯群里，而不是再做一个独立网页套壳。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，提供 <code>lbctl</code> 单行自托管脚本、Docker Compose 与在线云端版；和各平台单独写 Webhook 机器人比，它省掉十几种 IM 协议适配与插件市场对接，但如果只对接单一 Slack 或飞书，用官方 Bot SDK 更轻。</div>
    <div><strong>本周上榜：</strong>本周首次上榜排原榜第 3，单周 +4,981 ★ 占总星 24,544 的 20.3%。</div>
  </div>
</div>
<div id="p-context-mode" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/mksglu/context-mode">mksglu/context-mode ↗</a><span class="gt-lang">JavaScript</span><span class="gt-chip is-new">本周新上榜</span><span class="gt-chip is-dual">周/日双榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+3,596 ★</span><span class="gt-card-total">总 39,441 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把编码代理的命令输出、网页抓取和文件读取挡在上下文窗口之外的本地插件，用本地沙箱加 SQLite FTS5 索引只返回代理查询的那一小段。</div>
    <div><strong>场景：</strong>让代理跑测试或抓大日志时上下文很快被刷爆，触发频繁压缩导致任务前半段指令丢失。</div>
    <div><strong>选型建议：</strong>源码开放、插件本地免费且零遥测（注意仓库许可证标为 <code>NOASSERTION</code>，企业引入前需自行核对源码条款），通过 <code>~/.context-mode</code> 下的本地 <code>context.db</code> 离线运行；和直接把终端输出喂进上下文比，它按项目基准中位数可把回传字节压低 99.4%，但多了一层脚本查询间接性，简单单文件修改没必要装。</div>
    <div><strong>本周上榜：</strong>本周首次入周榜（原榜第 4）且同时在日榜上榜，单周 +3,596 ★，总星 39,441。</div>
  </div>
</div>
<div id="p-openworker" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/andrewyng/openworker">andrewyng/openworker ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+2,385 ★</span><span class="gt-card-total">总 23,501 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向日常办公与编码任务的桌面 AI 同事应用，同时拆出可嵌入自有桌面或 Web 产品的开源代理驱动 SDK。</div>
    <div><strong>场景：</strong>需要一个带操作审批、可接云端 Key 或本地 Ollama 的桌面端助手处理调研简报与 PR 审查，或者在自己产品里复用代理循环和权限审批底座。</div>
    <div><strong>选型建议：</strong>MIT 协议，桌面端支持 macOS 12+（Apple Silicon）与 Windows 10/11（Windows 版尚无代码签名会触发 SmartScreen 警告），SDK 提供 TypeScript 接口与 Rust 引擎；和 Claude Code 等纯终端代理比，它赢在原生桌面审批界面与 NVIDIA OpenShell 沙箱集成，但生态插件比主流 CLI 少。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 11），单周新增 +2,385 ★，总星 23,501（周增占 10.1%）。</div>
  </div>
</div>
<div id="p-opencli" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/jackwener/OpenCLI">jackwener/OpenCLI ↗</a><span class="gt-lang">JavaScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+1,483 ★</span><span class="gt-card-total">总 33,370 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把任意网站和已登录的本地 Chrome 会话变成确定性 CLI 的浏览器自动化工具，内置 170 多个站点适配器并提供 JSON 契约。</div>
    <div><strong>场景：</strong>让编码代理操作需要登录态的网站（如 B 站、知乎、小红书、Reddit）提取数据或填表，又不想折腾导出 Cookie 或让多模态模型看截图烧 token。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，通过 <code>npm install -g @jackwener/opencli</code> 安装并搭配 <code>opencli-browser</code> 技能接入代理；和 Playwright MCP 或 browser-use 比，它复用本地已登录浏览器且不内置 LLM 调用开销，但依赖本机 Chrome 会话，不适合无头云端批量爬虫。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 15），单周新增 +1,483 ★，总星 33,370。</div>
  </div>
</div>

### 2.2 模型与推理（5 个）

这 5 个项目的共同目标都是「把原本跑不动的新一代 MoE 大模型压进现有个人电脑或单卡里」，分歧在于各自锁定的硬件边界；最值得看的是覆盖通用消费级显卡的 `Niko1221/Strata` 和能借 SSD 扩容量的 `magnitudedev/magnitude`。

<div id="p-strata" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Niko1221/Strata">Niko1221/Strata ↗</a><span class="gt-lang">C++</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+9,653 ★</span><span class="gt-card-total">总 62,844 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>为 Windows、Linux 与 Mac 消费级硬件提供一键安装包和分层量化模型包的本地推理引擎。</div>
    <div><strong>场景：</strong>手头只有 6 GiB 显存显卡或 16 GiB 内存 Mac，想尽量免配置跑 Qwen4-35B-A3B 这类 MoE 大模型并用现成编码工具连上本地接口。</div>
    <div><strong>选型建议：</strong>MIT 协议，C++ 实现，兼容 Intel、AMD、NVIDIA 与 Apple 硬件，配套 Hugging Face 上的硬件分级量化包（如按显存/内存分档的 Strata 与 SQ 系列）；和通用 Ollama 比，它把不同硬件档位的量化规格预先配好，但模型目录聚焦 Qwen、Hy4-Flash 等少数主流新模型，长尾模型不如 Ollama 全。</div>
    <div><strong>本周上榜：</strong>本周首次上榜即拿下 +9,653 ★（占总星 62,844 的 15.4%），排全榜增量第 2，原榜第 8。</div>
  </div>
</div>
<div id="p-magnitude" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/magnitudedev/magnitude">magnitudedev/magnitude ↗</a><span class="gt-lang">Rust</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+8,800 ★</span><span class="gt-card-total">总 19,177 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把稀疏 MoE 大模型的专家层自动分摊到 GPU 显存、系统内存与 NVMe SSD 并预测预取的开源本地推理引擎。</div>
    <div><strong>场景：</strong>本地显存装不下百亿/千亿参数稀疏 MoE 模型，但机器有较大内存和高速 SSD，想在普通 Mac 或 PC 上零 token 费用跑编码代理。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，Rust 编写，提供 macOS/Windows/Linux 安装包及纯 CLI、Docker 模式，并可一键对接 Pi、OpenCode、Hermes、Codex；和只靠显存加内存硬扛的推理器比，它能利用 SSD 扩展模型上限且针对具体芯片编译内核，但吞吐受限于 SSD 读取带宽，并发高时延迟不如纯显存方案。</div>
    <div><strong>本周上榜：</strong>本周原榜第 1，首次上榜即暴涨 +8,800 ★，占总星 19,177 的 45.9%，排全榜增量第 3。</div>
  </div>
</div>
<div id="p-basalt" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/jesdga95/basalt">jesdga95/basalt ↗</a><span class="gt-lang">C++</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+3,397 ★</span><span class="gt-card-total">总 6,872 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>专为 NVIDIA Blackwell 架构（sm_120 桌面卡及 DGX/RTX Spark sm_121）优化的 C++ 本地推理引擎，显存装不下的 MoE 专家放进系统内存，对外提供 OpenAI 与 Anthropic 兼容接口。</div>
    <div><strong>场景：</strong>手头有 RTX 50 系 Blackwell 显卡或 DGX Spark，需要压榨新架构算力来跑 DeepSeek-V4.1-Flash、Qwen4-35B-A3B 或 Gemma 4。</div>
    <div><strong>选型建议：</strong>MIT 协议，要求 R580 以上驱动与 CUDA 13（Linux 预编译包需要 glibc 2.38，Ubuntu 22.04 需从源码构建或用容器）；和通用的 llama.cpp 或 Strata 比，它赢在针对 Blackwell 特性深度优化，代价是完全不兼容老一代 NVIDIA 显卡和 Mac。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 5），单周 +3,397 ★ 占其总星 6,872 的 49.4%，爆发率全榜最高。</div>
  </div>
</div>
<div id="p-unsloth" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/unslothai/unsloth">unslothai/unsloth ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+2,418 ★</span><span class="gt-card-total">总 83,897 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把本地大模型推理与 LoRA/QLoRA/RL 微调做到一个原生桌面客户端里的工具，同时兼容 LLM、扩散生图与语音模型。</div>
    <div><strong>场景：</strong>既想在本地用开源模型跑 Claude Code、Codex 和联网 RAG，又需要直接拿自有数据做微调并导出成 GGUF、NVFP4 或 FP8 格式。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，支持 Windows、macOS、Linux 与 Docker，底层覆盖 NVIDIA/AMD/Intel/Vulkan/MLX；和纯推理定位的 Strata、oMLX 比，它强在训练微调省显存且一条龙导出部署，但如果只是日常聊天推理，安装包与功能界面明显偏重。</div>
    <div><strong>本周上榜：</strong>本周首次入周榜（原榜第 14），单周新增 +2,418 ★，总星达到 83,897。</div>
  </div>
</div>
<div id="p-omlx" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/jundot/omlx">jundot/omlx ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+1,041 ★</span><span class="gt-card-total">总 25,687 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>专为 Apple Silicon 设计的 macOS 菜单栏本地推理服务端，支持连续批处理以及内存热层、SSD 冷层的分级 KV 缓存持久化。</div>
    <div><strong>场景：</strong>用 Mac 接 Claude Code 等编码代理时经常切换多轮长对话，希望中途改写上下文后历史前缀缓存依然保留在 SSD 上可复用，不必每次从头预填充。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，要求 macOS 15.0+ 与 Apple Silicon，官方 DMG 安装包内置预编译 Metal 内核（源码编译需完整 Xcode Metal 工具链）；和跨平台的 Magnitude 比，它专注 Mac MLX 生态且把菜单栏常驻管理与快捷键控制做得很顺手，代价是完全绑定苹果芯片。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 18），单周新增 +1,041 ★，总星 25,687。</div>
  </div>
</div>

### 2.3 前端与设计（1 个）

本周前端赛道只有连续两周留榜的 `thesysdev/openui`，主打用更短的流式语言替代 JSON 来加速生成式 UI 渲染。

<div id="p-openui" class="gt-card" data-cat="frontend">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/thesysdev/openui">thesysdev/openui ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="frontend">+4,643 ★</span><span class="gt-card-total">总 23,474 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>用紧凑流式语言 OpenUI Lang 替代 JSON 来让大模型渐进式生成前端界面的开放标准，比 JSON 少用最多 67% 的 token。</div>
    <div><strong>场景：</strong>在 AI 助手或聊天机器人里实时渲染表单、图表、数据表格或 Slack/Teams/Discord 交互卡片，嫌吐 JSON 太慢且容易半途截断。</div>
    <div><strong>选型建议：</strong>MIT 协议，TypeScript 核心配套 React、Vue、Svelte、Angular、SwiftUI 与 Jetpack Compose 运行时及 IM 通道包；和直接让模型写大段 React 代码或传标准 JSON Schema 比，它赢在流式渲染首屏快且跨端复用同一套组件声明，输在需要团队先引入一套自定义的 OpenUI Lang 语法与组件白名单。</div>
    <div><strong>本周上榜：</strong>连续第 2 周留在周榜（原榜第 7），本周新增 +4,643 ★ 高于上周的 +3,232 ★，总星 23,474。</div>
  </div>
</div>

### 2.4 数据与基础设施（1 个）

基础设施类本周仅 `koala73/worldmonitor` 一席，凭借实时多源态势聚合面板与 MCP 接口同时打进周榜和日榜。

<div id="p-worldmonitor" class="gt-card" data-cat="data-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/koala73/worldmonitor">koala73/worldmonitor ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span><span class="gt-chip is-dual">周/日双榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="data-infra">+2,340 ★</span><span class="gt-card-total">总 94,391 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>聚合全球新闻、地缘冲突、航运咽喉、金融行情与国家不稳定指数（CII）的开源实时态势监控台，同时提供 Web、桌面端、终端仪表盘、多语言 SDK 与 MCP 服务。</div>
    <div><strong>场景：</strong>做跨境物流、宏观金融投研或 OSINT 情报分析，需要在一个屏或命令行里交叉比对多路实时信号，或直接通过 MCP 让代理拉取态势数据。</div>
    <div><strong>选型建议：</strong>AGPL-3.0 协议，TypeScript 构建，支持自托管并可纯连本地 Ollama 免 API Key 运行；和自己拼 Grafana 加多路爬虫比，它开箱即带 3D 地球与双地图引擎，但 AGPL-3.0 协议限制了闭源商业二开打包分发。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 9）且连续命中周/日双榜，单周 +2,340 ★，总星 94,391。</div>
  </div>
</div>

### 2.5 安全（2 个）

安全类本周出现两个明确分支：面向红队自动利用的 `BitterSecurity/Decepticon` 和管开发与代理密钥生命周期的 `Infisical/infisical`，其中前者周增占比超过三成。

<div id="p-decepticon" class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/BitterSecurity/Decepticon">BitterSecurity/Decepticon ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+3,924 ★</span><span class="gt-card-total">总 12,370 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>用 Docker Compose 一键拉起的自主红队渗透测试代理，把终端、浏览器、Ghidra 和 BloodHound 集成进统一交互式工作台。</div>
    <div><strong>场景：</strong>安全团队做授权红队演练或漏洞验证，希望代理自动调度专业安全工具执行排查并在浏览器实时旁观操作过程。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，当前 OSS 版靠 Docker Compose 启动 LiteLLM、Neo4j、LangGraph 等组件（仓库说明正推进 Rust 重写与桌面端）；和单纯给 Claude Code 装一个扫描 skill 比，它内置了 BloodHound CE 与 Sliver C2 等重型专精工作负载，代价是本地资源占用高，非安全攻防团队用不到。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 6），单周新增 +3,924 ★ 占其总星 12,370 的 31.7%。</div>
  </div>
</div>
<div id="p-infisical" class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Infisical/infisical">Infisical/infisical ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+1,735 ★</span><span class="gt-card-total">总 34,036 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把应用密钥管理、动态凭据、内部证书、特权访问（PAM）与 AI 代理权限收口在一起的开源安全基础设施平台。</div>
    <div><strong>场景：</strong>多个环境、K8s 集群和编码代理都要读数据库密码或 API Key，担心硬编码进 Git 历史或把长期静态密钥直接暴露给代理。</div>
    <div><strong>选型建议：</strong>仓库许可证显示为 <code>NOASSERTION</code>（混合商业源码许可，企业自托管前需核对协议），TypeScript 全栈并支持 Kubernetes Operator、预提交扫描与蜜罐诱饵凭据；和 HashiCorp Vault 比，它的管理界面与秘密同步（GitHub/Vercel/AWS）开箱体验更贴近普通研发团队，但超大规模金融级合规生态仍以 Vault 更成熟。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 13），单周新增 +1,735 ★，总星 34,036。</div>
  </div>
</div>

### 2.6 学习与资源（1 个）

学习与资源类仅 `VoltAgent/awesome-design-md` 留榜，靠直接给编码代理投喂品牌设计系统 Markdown 维持了连续两周高增量。

<div id="p-awesome-design-md" class="gt-card" data-cat="learning">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/VoltAgent/awesome-design-md">VoltAgent/awesome-design-md ↗</a><span class="gt-lang">—</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="learning">+4,664 ★</span><span class="gt-card-total">总 140,268 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>收录各家主流科技与 AI 产品设计系统的纯文本 <code>DESIGN.md</code> 仓库，让编码代理直接读懂配色、排版和组件规则。</div>
    <div><strong>场景：</strong>用 AI 写落地页或后台前端总是做出千篇一律的通用模板感，想直接套用 Anthropic、Stripe、Linear 等成熟品牌的视觉语言。</div>
    <div><strong>选型建议：</strong>MIT 协议，纯 Markdown 文件零工具依赖，复制进项目根目录即可配合各类编码代理或 Google Stitch 使用；和导出 Figma JSON token 或装一整套 UI 组件库比，它赢在大模型读取零成本、改几行文字就能微调，输在只管视觉约束不管交互组件状态。</div>
    <div><strong>本周上榜：</strong>连续第 2 周留在周榜（原榜第 16），本周再增 +4,664 ★，总星达 140,268。</div>
  </div>
</div>

### 2.7 其他（1 个）

跨多模态桌面入口的 `PurpleDoubleD/locally-uncensored` 无法单归入编程代理或模型推理，本周归入「其他」。

<div id="p-locally-uncensored" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/PurpleDoubleD/locally-uncensored">PurpleDoubleD/locally-uncensored ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+3,362 ★</span><span class="gt-card-total">总 8,726 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>无需终端、Docker 或配置文件的开源本地桌面 AI 工作室，把对话、图像生成、视频生成和带 diff 预览的编码代理塞进同一个安装包。</div>
    <div><strong>场景：</strong>普通桌面用户或不想折腾 Python 环境与命令行参数的人，想在一台 Windows 电脑上离线跑本地对话、生图与基础代码辅助。</div>
    <div><strong>选型建议：</strong>AGPL-3.0 协议，TypeScript 桌面应用，Windows 与 Linux 支持最成熟，Apple Silicon Mac 处于 Beta 且不支持 Intel Mac（生图需 6–8 GB 显存，视频需 12 GB+）；和把 ComfyUI、Ollama、Cursor 分开折腾比，它赢在零命令行门槛，但各子能力上限不如专业单点工具，且受 AGPL-3.0 约束。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 12），单周新增 +3,362 ★ 占其总星 8,726 的 38.5%。</div>
  </div>
</div>

## 3. 热度结构

{{< fig "diagrams/02-rank.svg" "本周 19 个项目按周内新增星降序排列；stablyai/orca 以 +19,830 ★ 断层居首，前五名中有四席来自本周新上榜。" >}}

{{< fig "diagrams/03-scatter.svg" "本周 19 个项目的总星（对数横轴）与周增量（纵轴）四象限分布；虚线标出总星中位数 33,370 与周增中位数 3,924，悬停任意圆点可看项目名与两个数字。" >}}

四象限分布把「靠存量」和「靠爆发」分得很开（全榜总星中位数 33,370、周增中位数 3,924）。右上「头部常青区」站着 5 个项目：`stablyai/orca`（总星 180,696 / +19,830）、`Niko1221/Strata`（62,844 / +9,653）、`hindsightai/hindsight`（72,715 / +7,709）、`tt-a1i/archify`（109,802 / +5,253）和 `VoltAgent/awesome-design-md`（140,268 / +4,664），体量大且依然保持高增量；右下「存量巡航区」有 `worldmonitor`、`unsloth`、`context-mode`、`infisical`、`OpenCLI` 5 席，老底子厚但本周增量落到中位数以下。

真正的异常爆发集中在左上和左下中低体量项目里：总星不到 2 万的新面孔里，`jesdga95/basalt` 单周 +3,397 ★ 一举涨掉总星的 49.4%，`magnitudedev/magnitude` 单周 +8,800 ★ 占总星 45.9% 并直接冲到原榜第 1，`RinDig/icm-architect`（+5,251 ★，占 43.5%）和 `PurpleDoubleD/locally-uncensored`（+3,362 ★，占 38.5%）同样在一周内拉出了接近半数存量的增长。

## 4. 趋势判断

{{< fig "diagrams/04-trend.svg" "W47 至 W51 连续五周的周新增星总和与新上榜占比变化；W51 总增量升至 +96,465 ★ 创新高，换血率连续两周维持在 84% 以上。" >}}

1. **高热度配高换血已成当前周期主调，旧项目留榜周期压缩到两周以内。** W48 与 W49 总增量跌到 2.9 万和 2.6 万时，新面孔占比也降到 21.4% 与 6.7%；W50 和 W51 总增量重新拉回 +62,697 ★ 与 +96,465 ★ 后，新面孔占比连续两周站在 86.7% 和 84.2%，且 W51 留榜的 3 个项目全部只连榜 2 周，没有 W49 或更早的常青树留下。
2. **本地推理引擎正从极客折腾走向开箱即用桌面产品。** 本周上榜的 5 个模型推理项目全部避开了手写编译参数的老路：`Strata` 与 `magnitude` 主打全硬件消费级机器跑 MoE，`omlx` 做进 macOS 菜单栏，`unsloth` 把推理和微调收进原生桌面端，`basalt` 则直接对齐刚铺开的 Blackwell 卡，合计贡献了 +25,309 ★（26.2%）。
3. **编码代理的竞争焦点从单点写代码切向跨会话状态与上下文治理。** 除去 `archify` 之外，本周上榜的代理工具几乎都在解决多代理调度（`orca`）、跨会话记忆（`hindsight`）、上下文防爆炸（`context-mode`）和真实登录态网页执行（`OpenCLI`），单周合计为 AI 编程代理赛道带来 +50,488 ★。

## 5. 值得这周动手试的 3 个

- **mksglu/context-mode**：约 5 分钟上手，按仓库对应宿主插件命令安装后会在本地生成项目级 <code>~/.context-mode/context.db</code>，让代理执行长日志测试或抓取文档时只把查询命中片段放进上下文；最可能卡在你的本地脚本依赖代理直接读全量报错，或者企业合规要求先审核其 <code>NOASSERTION</code> 源码条款。
- **jackwener/OpenCLI**：约 5 分钟上手，跑 <code>npm install -g @jackwener/opencli</code> 并装入 <code>opencli-browser</code> 技能，就能直接用已登录的本地 Chrome 抓站点结构化 JSON 或跑网页点击；最可能卡在目标网站反爬风控或本地 Chrome 未保持登录态。
- **jundot/omlx**：约 3 分钟上手（仅限 Apple Silicon + macOS 15.0+），直接下载官方 Release 的 <code>.dmg</code> 拖进 Applications 即可从菜单栏启动服务并带预编译 Metal 内核；最可能卡在旧版 macOS 无法运行，或试图自己从源码编译时本机未装完整 Xcode Metal 工具链导致速度退化。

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

- 连续在榜：<code>stablyai/orca</code>（2 周，+15,240 → +19,830 ★）、<code>VoltAgent/awesome-design-md</code>（2 周，+5,939 → +4,664 ★）、<code>thesysdev/openui</code>（2 周，+3,232 → +4,643 ★）。
- 掉榜：<code>anthropics/formal-math</code>、<code>bitcoin/bitcoin</code>、<code>cathrynlavery/diagram-design</code>、<code>cursor/plugins</code>、<code>elementalsouls/Claude-BugHunter</code>、<code>google-labs-code/stitch-skills</code>、<code>kunkundi/crossdesk</code>、<code>mvanhorn/last30days-skill</code>、<code>obra/superpowers</code>、<code>p-e-w/heretic</code>、<code>yc-software/qm</code>、<code>zhouxiaoka/autoclip</code>（共 12 个）。

## 附：分类口径

所有项目按「读者选型时的核心用途」唯一归入 `ai-coding`（AI 编程代理）、`model-infra`（模型与推理）、`devtools`（开发者工具）、`frontend`（前端与设计）、`data-infra`（数据与基础设施）、`security`（安全）、`learning`（学习与资源）与 `other`（其他）八类，不按开发语言或发布公司划分；本周同时打包聊天、生图、视频与编码的综合本地工作室 `PurpleDoubleD/locally-uncensored` 无法单归前七类，因此放入「其他」。
