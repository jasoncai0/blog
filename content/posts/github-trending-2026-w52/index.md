---
title: "GitHub 周趋势 2026-W52：全榜换血，工具抢跑增量"
date: "2026-12-25T19:55:01+08:00"
summary: "本周 15 席全部首次上榜（100.0%），总增 +55,942 ★；Rust 任务管理器 Ray-lea/Argus 以 +11,887 ★ 居增量榜首，编码代理动效技能 Leonxlnx/cinetic 以 +9,476 ★ 排原榜第一。"
description: "GitHub Trending 周榜 2026-W52 复盘：15 个项目周增合计 55,942 ★（环比 -42.0%），较 W51 全员换血。AI 编程代理占 4 席（29.5%），开发者工具仅凭 Ray-lea/Argus 与 reverse-api-engineer 两席拿下 27.4% 新增星。"
tags: ["github-trending"]
slug: "github-trending-2026-w52"
---

> 口径：GitHub Trending `since=weekly`，抓取于 2026-12-25 19:52（Asia/Shanghai），共 15 个项目；星数为榜单显示值，与仓库实时值可能差几十。分类词表见文末。

<div class="gt-kpis">
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>本周上榜席位</span><i class="gt-dot"></i></div><div class="gt-kpi-val">15 席</div><div class="gt-kpi-sub">较上周 19 席变化 -4 席 · 0 席连榜</div></div>
  <div class="gt-kpi" data-cat="other"><div class="gt-kpi-head"><span>周内新增 ★ 合计</span><i class="gt-dot"></i></div><div class="gt-kpi-val">+55,942</div><div class="gt-kpi-sub">较上周 96,465 环比 -42.0%</div></div>
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>头号主导赛道</span><i class="gt-dot"></i></div><div class="gt-kpi-val">AI 编程代理 · 29.5%</div><div class="gt-kpi-sub">4 个项目合计 +16,515 ★</div></div>
  <div class="gt-kpi" data-cat="frontend"><div class="gt-kpi-head"><span>单周增量榜首</span><i class="gt-dot"></i></div><div class="gt-kpi-val">Argus</div><div class="gt-kpi-sub">+11,887 ★ 领跑 · 新面孔 15 席 (100.0%)</div></div>
</div>

本周榜单实现 100% 换血。15 个上榜项目全部为首次出现（15/15），上周 W51 的 19 个项目没有一个留榜。全榜周内新增合计 +55,942 ★，比 W51 的 +96,465 ★ 回落 42.0%，整体吸星规模低于 W50（+62,697 ★）与 W47（+61,366 ★）。

主线是 AI 编程代理份额收敛，开发者工具与安全、前端项目明显分流增量。AI 编程代理占 4 席、贡献 +16,515 ★（29.5%），相比 W51（8 席 / 52.3%）大幅回落；开发者工具只凭 2 席就拿到 +15,303 ★（27.4%），紧贴第一赛道，其中仅排原榜第 9 的 Windows 任务管理器 Ray-lea/Argus 以 +11,887 ★ 夺得单周增量第一，编码代理动效技能 Leonxlnx/cinetic 以 +9,476 ★ 排原榜第一与增量第二。

原榜顺序和周增量依然明显错位：原榜第 2 的 deepseek-ai/3FS 周增仅 +2,094 ★（增量第 13），而原榜第 9 的 Ray-lea/Argus 拿走全榜 21.2% 的周增量；日榜与周榜只有 kalil0321/reverse-api-engineer 1 个交集，说明多数项目的周内增量在前半周已经释放。语言分布为 Python 6 个、Rust 4 个，TypeScript 与 HTML 各 2 个，C++ 1 个。

## 1. 本周全貌

{{< fig "diagrams/01-category.svg" "本周 15 个项目按类别分布；顶条按项目席位数切分，下方白卡列示各赛道周增 ★ 贡献。" >}}

<div class="gt-table-wrap">
  <table class="gt-table">
    <thead>
      <tr><th>#</th><th>项目 / 语言</th><th>一句话定位</th><th>类别</th><th class="gt-num">本周 +★</th><th class="gt-num">总 ★</th></tr>
    </thead>
    <tbody>
      <tr><td><span class="gt-rk is-top" data-cat="ai-coding">1</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Leonxlnx/cinetic"><span class="gt-owner">Leonxlnx/</span><strong>cinetic</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-cinetic">给编码代理用的发布短片与动效生成技能 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+9,476</span><span class="gt-gain-pct">75.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:80%"></span></div></td><td class="gt-num gt-total">12,618</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="data-infra">2</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/deepseek-ai/3FS"><span class="gt-owner">deepseek-ai/</span><strong>3FS</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">C++ · 首次上榜</div></td><td><a class="gt-jump" href="#p-3fs">面向 AI 训练与推理的分布式文件系统 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="data-infra"><i class="gt-dot"></i>数据与基础设施</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,094</span><span class="gt-gain-pct">16.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="data-infra" style="width:18%"></span></div></td><td class="gt-num gt-total">12,752</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="devtools">3</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/kalil0321/reverse-api-engineer"><span class="gt-owner">kalil0321/</span><strong>reverse-api-engineer</strong></a><span class="gt-chip is-new">NEW</span><span class="gt-chip is-dual">周/日双榜</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-reverse-api-engineer">抓包逆向网站接口并生成强类型客户端 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="devtools"><i class="gt-dot"></i>开发者工具</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,416</span><span class="gt-gain-pct">31.7%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="devtools" style="width:29%"></span></div></td><td class="gt-num gt-total">10,767</td></tr>
      <tr><td><span class="gt-rk">04</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/fastrepl/anarlog"><span class="gt-owner">fastrepl/</span><strong>anarlog</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Rust · 首次上榜</div></td><td><a class="gt-jump" href="#p-anarlog">本地优先的开源 AI 会议纪要桌面应用 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,757</span><span class="gt-gain-pct">26.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:32%"></span></div></td><td class="gt-num gt-total">14,384</td></tr>
      <tr><td><span class="gt-rk">05</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/shanraisshan/claude-code-best-practice"><span class="gt-owner">shanraisshan/</span><strong>claude-code-best-practice</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">HTML · 首次上榜</div></td><td><a class="gt-jump" href="#p-claude-code-best-practice">Claude Code 实战最佳实践与技能示例 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="learning"><i class="gt-dot"></i>学习与资源</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,798</span><span class="gt-gain-pct">5.0%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="learning" style="width:32%"></span></div></td><td class="gt-num gt-total">75,801</td></tr>
      <tr><td><span class="gt-rk">06</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/NVIDIA/garak"><span class="gt-owner">NVIDIA/</span><strong>garak</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-garak">给大模型与 AI 应用做红队扫描的安全工具 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="security"><i class="gt-dot"></i>安全</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,487</span><span class="gt-gain-pct">18.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="security" style="width:21%"></span></div></td><td class="gt-num gt-total">13,132</td></tr>
      <tr><td><span class="gt-rk">07</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/HKUDS/Vibe-Trading"><span class="gt-owner">HKUDS/</span><strong>Vibe-Trading</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-vibe-trading">面向个人投资者的量化回测与交易代理 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,183</span><span class="gt-gain-pct">7.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:27%"></span></div></td><td class="gt-num gt-total">43,618</td></tr>
      <tr><td><span class="gt-rk">08</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/sickn33/agentic-awesome-skills"><span class="gt-owner">sickn33/</span><strong>agentic-awesome-skills</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-agentic-awesome-skills">3,946+ 可安装编码代理技能与本地目录 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,231</span><span class="gt-gain-pct">5.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:27%"></span></div></td><td class="gt-num gt-total">55,001</td></tr>
      <tr><td><span class="gt-rk">09</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Ray-lea/Argus"><span class="gt-owner">Ray-lea/</span><strong>Argus</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Rust · 首次上榜</div></td><td><a class="gt-jump" href="#p-argus">Windows 现代任务管理器，性能排障常用 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="devtools"><i class="gt-dot"></i>开发者工具</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+11,887</span><span class="gt-gain-pct">32.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="devtools" style="width:100%"></span></div></td><td class="gt-num gt-total">36,805</td></tr>
      <tr><td><span class="gt-rk">10</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/immich-app/immich"><span class="gt-owner">immich-app/</span><strong>immich</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-immich">给个人与家庭自托管的照片视频管理服务 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,210</span><span class="gt-gain-pct">1.8%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:19%"></span></div></td><td class="gt-num gt-total">123,983</td></tr>
      <tr><td><span class="gt-rk">11</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/anomalyco/rune"><span class="gt-owner">anomalyco/</span><strong>rune</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Rust · 首次上榜</div></td><td><a class="gt-jump" href="#p-rune">支持无头校验的跨平台 Rust 原生 UI 框架 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="frontend"><i class="gt-dot"></i>前端与设计</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,444</span><span class="gt-gain-pct">23.6%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="frontend" style="width:29%"></span></div></td><td class="gt-num gt-total">14,577</td></tr>
      <tr><td><span class="gt-rk">12</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/google-gemini/gemini-skills"><span class="gt-owner">google-gemini/</span><strong>gemini-skills</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-gemini-skills">给 Gemini API 与代理用的官方技能库 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,406</span><span class="gt-gain-pct">29.6%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:20%"></span></div></td><td class="gt-num gt-total">8,125</td></tr>
      <tr><td><span class="gt-rk">13</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/1jehuang/jcode"><span class="gt-owner">1jehuang/</span><strong>jcode</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Rust · 首次上榜</div></td><td><a class="gt-jump" href="#p-jcode">Rust 编写的高性能多代理编码工作台 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,402</span><span class="gt-gain-pct">5.8%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:12%"></span></div></td><td class="gt-num gt-total">24,037</td></tr>
      <tr><td><span class="gt-rk">14</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/0x4m4/hexstrike-ai"><span class="gt-owner">0x4m4/</span><strong>hexstrike-ai</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-hexstrike-ai">集成 150+ 渗透工具的安全代理 MCP 服务 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="security"><i class="gt-dot"></i>安全</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,115</span><span class="gt-gain-pct">12.6%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="security" style="width:18%"></span></div></td><td class="gt-num gt-total">16,789</td></tr>
      <tr><td><span class="gt-rk">15</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Jakubantalik/transitions.dev"><span class="gt-owner">Jakubantalik/</span><strong>transitions.dev</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">HTML · 首次上榜</div></td><td><a class="gt-jump" href="#p-transitions-dev">给前端与代理用的 66+ 可复用 CSS 动效库 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="frontend"><i class="gt-dot"></i>前端与设计</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,036</span><span class="gt-gain-pct">13.0%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="frontend" style="width:9%"></span></div></td><td class="gt-num gt-total">7,972</td></tr>
    </tbody>
  </table>
</div>

这张表最该看两处错位：增量第一的 Ray-lea/Argus 在原榜只排第 9，增量第三的 shanraisshan/claude-code-best-practice 排第 5，而原榜第 2 的 deepseek-ai/3FS 在增量榜退到第 13；同时 AI 编程代理（4 席、29.5%）与开发者工具（2 席、27.4%）的增量占比差距已缩到 2.1 个百分点。

## 2. 分类拆解

### 2.1 AI 编程代理（4 个）

这 4 个项目全围绕编码代理的技能生态与高并发运行时展开：短片生成技能（cinetic）、3,946+ 跨工具技能目录（agentic-awesome-skills）、官方 API 技能（gemini-skills）与 Rust 多代理工作台（jcode）。最值得看的是首次上榜即排原榜第 1、周增 +9,476 ★ 的 Leonxlnx/cinetic。

<div id="p-cinetic" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Leonxlnx/cinetic">Leonxlnx/cinetic ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+9,476 ★</span><span class="gt-card-total">总 12,618 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>给编码代理用的发布短片与动效生成技能，交付 1080p60 成片及可继续修改的源文件。</div>
    <div><strong>场景：</strong>产品发版、功能演示或更新说明需要带配乐与字幕的短片，但手头没有专职动效设计人力。</div>
    <div><strong>选型建议：</strong>MIT 协议，本地渲染需 Python 3.10+ 与 <code>ffmpeg</code>（含 <code>libx264</code>、<code>ffprobe</code>）。和自己手写 Remotion 代码比，它把写脚本、编排动画、配乐和导出检查串成代理技能，出片更快；缺点是视觉风格受既有镜头模板约束，高度定制的品牌大片仍要手工打磨。</div>
    <div><strong>本周上榜：</strong>本周首次上榜即排原榜第 1，单周 +9,476 ★ 居增量榜第 2，总星 12,618 中本周增量占 75.1%。</div>
  </div>
</div>

<div id="p-agentic-awesome-skills" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/sickn33/agentic-awesome-skills">sickn33/agentic-awesome-skills ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+3,231 ★</span><span class="gt-card-total">总 55,001 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>汇总 3,946+ 个可安装 <code>SKILL.md</code> 技能包，并配套 AAS Core 本地目录检索、方案预览与只读 MCP 服务。</div>
    <div><strong>场景：</strong>团队在 Codex、Claude Code、Cursor、Gemini CLI 等工具间切换，想按任务查找现成技能或用 MCP 直接浏览技能目录。</div>
    <div><strong>选型建议：</strong>原创代码 MIT、原创文档 CC BY 4.0，导入的第三方技能各自适用原仓库条款；本地运行 AAS Core 需从 GitHub Releases 检出，<code>aas_core</code> 已永久停止发布到 npm。和 shanraisshan/claude-code-best-practice 比，它赢在跨代理技能数量大且带目录检索，输在社区技能质量参差且应用与回滚仍为实验态。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 8），单周 +3,231 ★ 居增量第 7，总星 55,001（周增占 5.9%）。</div>
  </div>
</div>

<div id="p-gemini-skills" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/google-gemini/gemini-skills">google-gemini/gemini-skills ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+2,406 ★</span><span class="gt-card-total">总 8,125 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Google 官方给 Gemini API、Python/TypeScript SDK 与 CLI 互动维护的代理技能库。</div>
    <div><strong>场景：</strong>让编码代理调用新版 Gemini Interactions、Decisions、Nano Banana 3、Lyria 4 或 Embedding 接口时少写出过时用法。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，开箱接入常见编码代理。和让模型仅凭预训练记忆写接口代码比，README 评测显示加上技能后 Gemini 3 Flash 规范正确率达 87%、Gemini 3.1 Pro 达 96%；缺点是强绑定 Gemini 生态，不用 Gemini API 的团队没有直接收益。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 12），单周 +2,406 ★ 居增量第 10，总星 8,125（周增占 29.6%）。</div>
  </div>
</div>

<div id="p-jcode" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/1jehuang/jcode">1jehuang/jcode ↗</a><span class="gt-lang">Rust</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+1,402 ★</span><span class="gt-card-total">总 24,037 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>用 Rust 编写的高性能多代理编码工作台，通过共享后台进程并行调度多个编码会话。</div>
    <div><strong>场景：</strong>需要同时拉起多个编码代理会话并行改代码、跑工具调用，或在终端里附带视频片段让模型排查界面变化。</div>
    <div><strong>选型建议：</strong>MIT 协议，提供独立终端 CLI/TUI 及自动更新通道。和单会话独立进程的终端编码代理比，README 在 Linux 12 月基准测试中显示 10 个无头并行会话总内存 62.02 MiB、每新增会话仅增 0.67 MiB，且支持 <code>--video</code> 帧与音频分析；缺点是生态插件与社区规则积累不如头部商业代理广泛。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 13），单周 +1,402 ★ 居增量第 14，总星 24,037（周增占 5.8%）。</div>
  </div>
</div>

### 2.2 开发者工具（2 个）

开发者工具虽然只占 2 席，却拿下全榜 27.4% 的新增星：Windows 任务管理器 Ray-lea/Argus 拿走本周增量第 1，抓包生成客户端的 reverse-api-engineer 是本期唯一的周/日双榜项目。

<div id="p-argus" class="gt-card" data-cat="devtools">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Ray-lea/Argus">Ray-lea/Argus ↗</a><span class="gt-lang">Rust</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="devtools">+11,887 ★</span><span class="gt-card-total">总 36,805 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向 Windows 10/11 的现代任务管理器，直接查看进程、性能曲线、端口连接、文件占用与硬件读数。</div>
    <div><strong>场景：</strong>排查 Windows 卡顿、拖入文件查谁占着句柄、按端口定位进程连接，或回看过去 30 天的系统资源峰值。</div>
    <div><strong>选型建议：</strong>AGPL-3.0 协议，要求 Windows 10 22H2 以上（x64/ARM64）与 DirectX 11，内建默认关闭的只读 MCP 查询接口。和系统自带任务管理器比，README 实测冷启动 739 ms 对 2970 ms、保留 30 天历史且能查文件占用与 SMART；代价是只支持 Windows，macOS 与 Linux 用不了。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 9），单周 +11,887 ★ 拿下增量榜第 1，占全榜总增量的 21.2%。</div>
  </div>
</div>

<div id="p-reverse-api-engineer" class="gt-card" data-cat="devtools">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/kalil0321/reverse-api-engineer">kalil0321/reverse-api-engineer ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span><span class="gt-chip is-dual">周/日双榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="devtools">+3,416 ★</span><span class="gt-card-total">总 10,767 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>捕获浏览器网络请求并生成 Python、TypeScript、Go、Java 等 10 种语言的强类型 API 客户端。</div>
    <div><strong>场景：</strong>目标网站没有公开文档或 SDK，想通过人工浏览或让代理驱动浏览器抓包，直接产出一套可调的请求客户端。</div>
    <div><strong>选型建议：</strong>MIT 协议，不支持 Intel Mac 与 32 位 Windows，需 Linux、Apple Silicon Mac 或 64 位 Windows；代理模式依赖 Node.js 的 Playwright/Chrome DevTools MCP 或 <code>agent-browser</code> CLI。和手扒 DevTools 复制 cURL 比，省去手工整理参数和类型定义，但遇到强反爬或加密载荷时仍得人工介入。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 3），单周 +3,416 ★ 居增量第 6（占总星 31.7%），也是本期唯一同时进入日榜（#7，今日 +1,522）的项目。</div>
  </div>
</div>

### 2.3 前端与设计（2 个）

前端与设计赛道呈现出「底层原生渲染」与「即插微交互」两头并进：anomalyco/rune 让 Rust 原生 UI 支持无头截图供代理验收，transitions.dev 把 66+ CSS 动效直接打包成代理技能。

<div id="p-rune" class="gt-card" data-cat="frontend">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/anomalyco/rune">anomalyco/rune ↗</a><span class="gt-lang">Rust</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="frontend">+3,444 ★</span><span class="gt-card-total">总 14,577 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>支持 macOS、Windows、Linux、iOS、Android 与 Web 的跨平台 Rust 原生 UI 框架，所有应用均可无头运行。</div>
    <div><strong>场景：</strong>用 Rust 写一套跨端桌面或移动应用，或让编码代理通过无头渲染 PNG 与导出元素树来自动校验界面效果。</div>
    <div><strong>选型建议：</strong>MIT 协议，当前仍处预发布阶段，需锁定 <code>dev</code> 分支 commit 或 <code>0.0.0-dev.N</code> 快照；Windows 推荐 MSVC 工具链，GNU 目标需额外配置 MinGW <code>dlltool</code>。和纯桌面端 UI 框架比，它覆盖端到 Web 六个平台且原生为代理提供无头验收闭环；缺点是 API 尚在预发布演进期，不适合要求长期 ABI 稳定的团队。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 11），单周 +3,444 ★ 居增量第 5，总星 14,577（周增占 23.6%）。</div>
  </div>
</div>

<div id="p-transitions-dev" class="gt-card" data-cat="frontend">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Jakubantalik/transitions.dev">Jakubantalik/transitions.dev ↗</a><span class="gt-lang">HTML</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="frontend">+1,036 ★</span><span class="gt-card-total">总 7,972 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向前端与编码代理的可复用 CSS 动效库，提供 66+ 交互过渡效果、npm CLI 与代理技能包。</div>
    <div><strong>场景：</strong>给卡片缩放、弹窗展开、数字翻牌、提交成功对勾等高频微交互补全细腻过渡，且不想引入整套重型动画运行时。</div>
    <div><strong>选型建议：</strong>仓库许可证标识为 <code>NOASSERTION</code>，66 个动效中 51 个免费开放、15 个 Pro 动效需无密码浏览器登录解锁。和 Motion 等 JS 动画库比，它输出带 <code>:root</code> 变量、<code>t-*</code> 类名和 <code>prefers-reduced-motion</code> 保护的独立 CSS 片段，零运行时开销；缺点是仅覆盖 CSS 过渡样式，复杂物理编排和商业 Pro 授权需先核对条款。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 15），单周 +1,036 ★ 居增量第 15，总星 7,972（周增占 13.0%）。</div>
  </div>
</div>

### 2.4 数据与基础设施（1 个）

本期基础设施赛道仅 DeepSeek 开源的分布式文件系统 3FS 上榜，vnext 分支加入纠删码与 KVCache 客户端后冲上原榜第 2。

<div id="p-3fs" class="gt-card" data-cat="data-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/deepseek-ai/3FS">deepseek-ai/3FS ↗</a><span class="gt-lang">C++</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="data-infra">+2,094 ★</span><span class="gt-card-total">总 12,752 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向 AI 训练与推理负载的开源高性能分布式文件系统，兼顾高吞吐读取、并行检查点与 KVCache 存储。</div>
    <div><strong>场景：</strong>多机多卡训练集群做随机样本读取、大模型并行保存 checkpoint，或用高速 SSD 集群分担推理 KVCache 容量压力。</div>
    <div><strong>选型建议：</strong>依赖 NVMe SSD 与 RDMA 网络环境，<code>vnext</code> 分支新增纠删码（EC）与独立 KVCache 客户端，支持 FUSE、USRBIO 与原生客户端。和 CephFS、Lustre 等通用分布式存储比，它针对训练随机读、并行检查点与 KVCache 访问路径优化，但对集群硬件和运维要求高，单机或中小团队部署过重（本期元数据请求超时，未抓到仓库许可与创建时间）。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 2），单周 +2,094 ★ 居增量第 13，总星 12,752（周增占 16.4%）。</div>
  </div>
</div>

### 2.5 安全（2 个）

安全赛道的两席正好覆盖 AI 安全的一体两面：NVIDIA/garak 用 190+ 探针扫描大模型自身漏洞，hexstrike-ai 则把 150+ 渗透工具包装成 MCP 供代理调用。

<div id="p-garak" class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/NVIDIA/garak">NVIDIA/garak ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+2,487 ★</span><span class="gt-card-total">总 13,132 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>针对大模型与 LLM 应用的开源红队漏洞扫描 CLI 工具，内置 190+ 探针检测幻觉、提示注入、越狱与数据泄露。</div>
    <div><strong>场景：</strong>在模型上线前或 CI 回归阶段，自动化压测自建模型、OpenAI/Anthropic 等外部接口或带护栏的智能体应用。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，Python 命令行运行，支持 Hugging Face、Ollama、llama.cpp 本地模型与主流云端 API 及 REST/WebSocket 端点。和手工编写几条红队测试集比，它像安全领域的 <code>nmap</code> 一样提供静态、动态和自适应探针矩阵；缺点是全量扫描对模型调用额度消耗较大，需要按业务风险挑选探针组合。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 6），单周 +2,487 ★ 居增量第 9，总星 13,132（周增占 18.9%）。</div>
  </div>
</div>

<div id="p-hexstrike-ai" class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/0x4m4/hexstrike-ai">0x4m4/hexstrike-ai ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+2,115 ★</span><span class="gt-card-total">总 16,789 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把 150+ 款常见渗透与安全检测工具封装成 MCP 服务，让 Claude Desktop、Cursor 等代理直接调用。</div>
    <div><strong>场景：</strong>安全工程师想在自己常用的编码代理或桌面客户端里，通过对话驱动网络扫描、漏洞探测与赏金辅助流程。</div>
    <div><strong>选型建议：</strong>MIT 协议，支持 Claude Desktop、Cursor、Roo Code、VS Code Copilot 等 MCP 客户端（5ire v0.14.0 暂不支持）。和 NVIDIA/garak 测大模型自身漏洞不同，它面向传统网络与系统渗透编排，胜在直接接入编辑器 MCP 生态，输在需要自行在运行机备齐安全工具二进制并严控授权边界。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 14），单周 +2,115 ★ 居增量第 12，总星 16,789（周增占 12.6%）。</div>
  </div>
</div>

### 2.6 学习与资源（1 个）

本周唯一的资源向仓库是 Claude Code 最佳实践指南，在 7.58 万总星的大基数下继续稳居增量第 3。

<div id="p-claude-code-best-practice" class="gt-card" data-cat="learning">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/shanraisshan/claude-code-best-practice">shanraisshan/claude-code-best-practice ↗</a><span class="gt-lang">HTML</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="learning">+3,798 ★</span><span class="gt-card-total">总 75,801 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>系统整理 Claude Code 实战用法的参考手册与配置范例，涵盖子代理、命令、技能、hooks、MCP 与上下文管理。</div>
    <div><strong>场景：</strong>团队已经引入 Claude Code，想统一 <code>CLAUDE.md</code> 规则、权限模式、会话压缩与自动模式配置，少踩交互坑。</div>
    <div><strong>选型建议：</strong>MIT 协议，纯文档与示例仓。和 sickn33/agentic-awesome-skills 这类跨平台可安装技能集比，它作为百科式手册胜在概念对齐官方文档、索引全，但不是拿来就能自动运行的插件，读完仍需按自己仓库裁剪；不用 Claude Code 的团队可参考的迁移价值有限。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 5），单周 +3,798 ★ 居增量第 3，总星 75,801 为全榜第二。</div>
  </div>
</div>

### 2.7 其他（3 个）

这 3 个项目各有明确的垂直用户场景：本地会议纪要桌面端 fastrepl/anarlog、个人量化交易助手 HKUDS/Vibe-Trading 与自托管相册 immich-app/immich，按固定词表归入「其他」。

<div id="p-anarlog" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/fastrepl/anarlog">fastrepl/anarlog ↗</a><span class="gt-lang">Rust</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+3,757 ★</span><span class="gt-card-total">总 14,384 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>本地优先的开源 AI 会议纪要桌面端，不派机器人进会议室，直接录系统音频并本地存 SQLite。</div>
    <div><strong>场景：</strong>远程开会不想让参会方看到“AI 助手已加入”，同时希望转写文本与纪要留在自己电脑里，支持自带模型 API（BYOK）。</div>
    <div><strong>选型建议：</strong>macOS 15+ 为正式版，Windows 10/11 x64 与 Linux 仍标为 Beta；端侧实时转写要求 Apple Silicon Mac，Whisper 批量转写在 x86-64 上需支持 AVX2/FMA/F16C/BMI2（本期元数据请求超时，未抓到仓库许可与创建时间）。和 Granola 等云端闭源纪要工具比，赢在无机器人打扰、数据完全落本地，输在跨端稳定性和团队协作能力还在补齐。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 4），单周 +3,757 ★ 居增量第 4，总星 14,384（周增占 26.1%）。</div>
  </div>
</div>

<div id="p-vibe-trading" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/HKUDS/Vibe-Trading">HKUDS/Vibe-Trading ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+3,183 ★</span><span class="gt-card-total">总 43,618 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向个人交易者的多代理量化研究与交易助手，集成了策略回测、模拟盘回放、新闻播报与期权盈亏分析。</div>
    <div><strong>场景：</strong>用对话方式对比板块 ETF 在共同交易日上的收益差、筛选回测结果、做模拟账户回放或旋转观察期权隐含波动率曲面。</div>
    <div><strong>选型建议：</strong>MIT 协议，提供 Web/桌面界面与 API/MCP 接口，可选配本地 Whisper 语音查图。和自己用通用编码代理从零拼回测脚本比，它内置行情对比、模拟账本和组合视图，省掉搭界面的功夫；但模拟回测与历史收盘验证不能直接等价为实盘收益，实盘对接和风控仍需自行核验。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 7），单周 +3,183 ★ 居增量第 8，总星 43,618（周增占 7.3%）。</div>
  </div>
</div>

<div id="p-immich" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/immich-app/immich">immich-app/immich ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+2,210 ★</span><span class="gt-card-total">总 123,983 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>高性能自托管照片与视频管理服务，提供 Web 端与移动端自动备份、AI 人脸与 CLIP 语义检索及共享相册。</div>
    <div><strong>场景：</strong>个人或家庭想摆脱云相册订阅费用与隐私限制，在自建 NAS 或服务器上管理原图、LivePhoto 与手机自动备份。</div>
    <div><strong>选型建议：</strong>AGPL-3.0 协议，服务端基于 TypeScript/Node.js 与 Postgres，配套移动端支持离线浏览与后台备份。和 Google Photos 等托管服务比，它赢在数据完全私有且支持 RAW/360/语义搜图，输在需要自行承担服务器运维与 3-2-1 异地容灾备份责任。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 10），单周 +2,210 ★ 居增量第 11，总星 123,983 为全榜最高。</div>
  </div>
</div>

## 3. 热度结构

{{< fig "diagrams/02-rank.svg" "按本周新增 ★ 降序排列的 15 个项目；柱长取单周增量、颜色为赛道，Ray-lea/Argus 以 +11,887 ★ 居首，Leonxlnx/cinetic 紧随其后。" >}}

{{< fig "diagrams/03-scatter.svg" "横轴为总 ★（对数刻度）、纵轴为本周 +★，四象限标出存量老牌与高弹性新秀；悬停任意圆点可看项目名与两个数字。" >}}

靠存量稳住大盘的是 5 万星以上的高基数项目：immich-app/immich 总星 123,983 为全榜最高，本周 +2,210 ★ 只占 1.8%；shanraisshan/claude-code-best-practice 总星 75,801，周增 +3,798 ★（5.0%）；sickn33/agentic-awesome-skills 总星 55,001，周增 +3,231 ★（5.9%）。靠增量冲榜的则是中小体量项目，包括 Leonxlnx/cinetic（12,618 总星中本周贡献 75.1%）、kalil0321/reverse-api-engineer（10,767 总星、周增占 31.7%）和 google-gemini/gemini-skills（8,125 总星、周增占 29.6%）。

最突出的高弹性样本集中在 9 月底至 10 月下旬新建的三个仓库：Leonxlnx/cinetic（2026-09-28 创建）本周吸星 +9,476，占比 75.1%；Ray-lea/Argus（2026-10-12 创建）在 3.68 万总星体量下拿到 +11,887 ★（32.3%）；anomalyco/rune（2026-10-22 创建）也在 1.46 万总星下拿到 +3,444 ★（23.6%）。

## 4. 趋势判断

{{< fig "diagrams/04-trend.svg" "柱形为 W47–W52 每周上榜项目的新增 ★ 总和，折线为新上榜项目占比；W52 合计 55,942 ★、新面孔 100.0%，低于 W51 的 96,465 ★ / 84.2%。" >}}

1. **大盘跌回 W50 下方，且出现继 W47 后的首次 100% 换血。** 全榜新增 ★ 合计 +55,942，较 W51 的 +96,465 下降 42.0%；15 席中无一连榜，与 W47 首周基线同为 100.0% 新面孔，W51 榜单热量未跨周延续。
2. **AI 编程代理降温，能力包从泛用代理转向垂直技能。** AI 编程代理从 W51 的 8 席 / 52.3% 降至 4 席 / 29.5%，在榜项目除 jcode 外全是技能包与技能目录，重心放在给已有代理补短片生成、API 规范与任务清单。
3. **非 AI 桌面工程与跨端原生 Rust 项目占比抬升。** 本期 15 席中有 4 个 Rust 项目（Argus、anarlog、rune、jcode），合计吸星 +20,490 ★（占全榜 36.6%），覆盖任务管理器、本地会议纪要、跨端 UI 框架与编码工作台。

## 5. 值得这周动手试的 3 个

- **Ray-lea/Argus**：Windows 10/11 下载安装包约 2 分钟，需要替换系统快捷键可勾选接管 <code>Ctrl+Shift+Esc</code>；装好立刻能按端口查进程、拖文件看占用、回看 30 天资源历史曲线。最可能卡在 CPU 温度与功耗需要开启内核传感器，以及只支持 Windows。
- **kalil0321/reverse-api-engineer**：安装 CLI 并装入代理技能约 5 分钟，对一个没有公开接口的网页跑一次抓包（<code>agent</code> 或 <code>manual</code> 模式）；能直接拿到可运行的强类型 Python/TS 请求代码。最可能卡在目标站点的登录态或反爬校验，以及不支持 Intel Mac。
- **NVIDIA/garak**：在独立 Python 环境执行 <code>pip install garak</code> 约 3 分钟，指定一个 OpenAI 兼容接口或本地 Ollama 模型跑单组探针；能直接看到模型在幻觉、注入或越狱维度上的失败样本。最可能卡在全量探针耗时较长且会消耗大量 API 额度，首次试跑建议先用小探针集。

## 6. 与上周对比

<div class="gt-table-wrap">
  <table class="gt-table gt-table-cmp">
    <thead>
      <tr><th>对比项</th><th class="gt-num">本周（W52）</th><th class="gt-num">上周（W51）</th><th class="gt-num">环比变化</th></tr>
    </thead>
    <tbody>
      <tr><td>上榜项目数</td><td class="gt-num"><strong>15</strong></td><td class="gt-num">19</td><td class="gt-num gt-delta">-4 席</td></tr>
      <tr><td>新上榜席位</td><td class="gt-num"><strong>15（100.0%）</strong></td><td class="gt-num">16（84.2%）</td><td class="gt-num gt-delta">0 席留榜</td></tr>
      <tr><td>周内新增 ★ 合计</td><td class="gt-num"><strong>+55,942</strong></td><td class="gt-num">+96,465</td><td class="gt-num gt-delta">-40,523 (-42.0%)</td></tr>
      <tr><td>最大单类赛道</td><td class="gt-num"><strong>AI 编程代理（4 个 / 29.5%）</strong></td><td class="gt-num">AI 编程代理（8 个 / 52.3%）</td><td class="gt-num gt-delta">增量占比 -22.8pp</td></tr>
    </tbody>
  </table>
</div>

- 连续在榜：无（0 席，本周 15 席全部为首次上榜）。
- 掉榜：W51 的 19 席本周全部退出周榜，包括上周增量前五的 stablyai/orca（+19,830 ★）、Niko1221/Strata（+9,653 ★）、magnitudedev/magnitude（+8,800 ★）、hindsightai/hindsight（+7,709 ★）和 tt-a1i/archify（+5,253 ★）。

## 附：分类口径

按项目核心选型用途归入 AI 编程代理、模型与推理、开发者工具、前端与设计、数据与基础设施、安全、学习与资源、其他八类，不按语言或公司划分。本期归入「其他」的是 fastrepl/anarlog（本地会议纪要桌面应用）、HKUDS/Vibe-Trading（个人量化回测与交易代理）和 immich-app/immich（自托管照片视频管理服务）。
