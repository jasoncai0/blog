---
title: "GitHub 周趋势 2026-W53：连榜接棒，工具抬增量"
date: "2026-12-28T12:00:50+08:00"
summary: "本周 15 席中 10 席连榜（66.7%），周增合计 +63,330 ★（环比 +13.2%）；Ray-lea/Argus 以 +11,111 ★ 蝉联增量榜首，google/GNM 首次上榜即排原榜第 1。"
description: "GitHub Trending 周榜 2026-W53 复盘：15 个项目周增合计 63,330 ★（环比 +13.2%），10 席延续上周；开发者工具仅 2 席却贡献 29.1% 增量，AI 编程代理收缩至 2 席，日榜与周榜仅 Thysrael/Horizon 一个交集。"
tags: ["github-trending"]
slug: "github-trending-2026-w53"
---

> 口径：GitHub Trending `since=weekly`，抓取于 2026-12-28 12:00（Asia/Shanghai），共 15 个项目；星数为榜单显示值，与仓库实时值可能差几十。分类词表见文末。

<div class="gt-kpis">
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>本周上榜席位</span><i class="gt-dot"></i></div><div class="gt-kpi-val">15 席</div><div class="gt-kpi-sub">较上周 15 席持平 · 10 席连榜</div></div>
  <div class="gt-kpi" data-cat="other"><div class="gt-kpi-head"><span>周内新增 ★ 合计</span><i class="gt-dot"></i></div><div class="gt-kpi-val">+63,330</div><div class="gt-kpi-sub">较上周 55,942 环比 +13.2%</div></div>
  <div class="gt-kpi" data-cat="other"><div class="gt-kpi-head"><span>头号主导赛道</span><i class="gt-dot"></i></div><div class="gt-kpi-val">其他 · 25.0%</div><div class="gt-kpi-sub">5 个项目合计 +15,859 ★</div></div>
  <div class="gt-kpi" data-cat="frontend"><div class="gt-kpi-head"><span>单周增量榜首</span><i class="gt-dot"></i></div><div class="gt-kpi-val">Argus</div><div class="gt-kpi-sub">+11,111 ★ 领跑 · 新面孔 5 席 (33.3%)</div></div>
</div>

本周榜单 15 个项目，10 席为上周连榜，5 席新上榜（33.3%），W52 的 100% 换血结束；周增合计 +63,330 ★，较上周 +55,942 ★ 回升 13.2%，但只有 W51（+96,465 ★）的六成多。

主线是连榜项目接棒、增量向工具类集中：开发者工具只占 2 席却拿下 18,442 ★（29.1%），Ray-lea/Argus +11,111 ★ 居增量第一，kalil0321/reverse-api-engineer +7,331 ★ 居第三；「其他」5 席贡献 25.0%，AI 编程代理从 W52 的 4 席 / 29.5% 缩到 2 席 / 17.3%。

原榜与增量的错位仍在：原榜第 1 的 google/GNM 周增排第 4，原榜第 14 的 Argus 排增量第 1；日榜与周榜只有 Thysrael/Horizon 一个交集。语言分布为 Python 8 个、TypeScript 3 个、Rust 2 个、C++ 与 HTML 各 1 个。

## 1. 本周全貌

{{< fig "diagrams/01-category.svg" "本周 15 个项目按类别分布；顶条按项目席位数切分，下方白卡列示各赛道周增 ★ 贡献。" >}}

<div class="gt-table-wrap">
  <table class="gt-table">
    <thead>
      <tr><th>#</th><th>项目 / 语言</th><th>一句话定位</th><th>类别</th><th class="gt-num">本周 +★</th><th class="gt-num">总 ★</th></tr>
    </thead>
    <tbody>
      <tr><td><span class="gt-rk is-top" data-cat="model-infra">1</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/google/GNM"><span class="gt-owner">google/</span><strong>GNM</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-gnm">开源 3D 参数化人体模型与感知推理套件 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+6,797</span><span class="gt-gain-pct">63.6%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:61%"></span></div></td><td class="gt-num gt-total">10,689</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="security">2</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/openhackai/OpenHack"><span class="gt-owner">openhackai/</span><strong>OpenHack</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-openhack">本地开源 AI 代码安全扫描与渗透测试工具 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="security"><i class="gt-dot"></i>安全</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,707</span><span class="gt-gain-pct">59.0%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="security" style="width:33%"></span></div></td><td class="gt-num gt-total">6,281</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="ai-coding">3</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Leonxlnx/cinetic"><span class="gt-owner">Leonxlnx/</span><strong>cinetic</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-cinetic">给编码代理用的发布短片与动效生成技能 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+8,024</span><span class="gt-gain-pct">55.2%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:72%"></span></div></td><td class="gt-num gt-total">14,548</td></tr>
      <tr><td><span class="gt-rk">04</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Thysrael/Horizon"><span class="gt-owner">Thysrael/</span><strong>Horizon</strong></a><span class="gt-chip is-new">NEW</span><span class="gt-chip is-dual">周/日双榜</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-horizon">可自托管的 AI 新闻聚合与中英文日报工具 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,365</span><span class="gt-gain-pct">20.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:39%"></span></div></td><td class="gt-num gt-total">21,417</td></tr>
      <tr><td><span class="gt-rk">05</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/deepseek-ai/3FS"><span class="gt-owner">deepseek-ai/</span><strong>3FS</strong></a></div><div class="gt-repo-meta">C++ · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-3fs">面向 AI 训练与推理的分布式文件系统 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="data-infra"><i class="gt-dot"></i>数据与基础设施</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,004</span><span class="gt-gain-pct">15.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="data-infra" style="width:18%"></span></div></td><td class="gt-num gt-total">12,985</td></tr>
      <tr><td><span class="gt-rk">06</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/kalil0321/reverse-api-engineer"><span class="gt-owner">kalil0321/</span><strong>reverse-api-engineer</strong></a></div><div class="gt-repo-meta">Python · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-reverse-api-engineer">抓包逆向网站接口并生成强类型客户端 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="devtools"><i class="gt-dot"></i>开发者工具</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+7,331</span><span class="gt-gain-pct">52.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="devtools" style="width:66%"></span></div></td><td class="gt-num gt-total">14,061</td></tr>
      <tr><td><span class="gt-rk">07</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/fastrepl/anarlog"><span class="gt-owner">fastrepl/</span><strong>anarlog</strong></a></div><div class="gt-repo-meta">Rust · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-anarlog">本地优先的开源 AI 会议纪要桌面应用 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,474</span><span class="gt-gain-pct">23.2%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:31%"></span></div></td><td class="gt-num gt-total">14,969</td></tr>
      <tr><td><span class="gt-rk">08</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/sickn33/agentic-awesome-skills"><span class="gt-owner">sickn33/</span><strong>agentic-awesome-skills</strong></a></div><div class="gt-repo-meta">Python · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-agentic-awesome-skills">4,009+ 可安装编码代理技能与本地目录 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,930</span><span class="gt-gain-pct">5.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:26%"></span></div></td><td class="gt-num gt-total">55,503</td></tr>
      <tr><td><span class="gt-rk">09</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/HKUDS/Vibe-Trading"><span class="gt-owner">HKUDS/</span><strong>Vibe-Trading</strong></a></div><div class="gt-repo-meta">Python · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-vibe-trading">面向个人投资者的量化回测与交易代理 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,217</span><span class="gt-gain-pct">7.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:29%"></span></div></td><td class="gt-num gt-total">44,350</td></tr>
      <tr><td><span class="gt-rk">10</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/mlflow/mlflow"><span class="gt-owner">mlflow/</span><strong>mlflow</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-mlflow">覆盖代理可观测、评测与模型管理的开源平台 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,320</span><span class="gt-gain-pct">4.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:12%"></span></div></td><td class="gt-num gt-total">30,657</td></tr>
      <tr><td><span class="gt-rk">11</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/hacksider/Deep-Live-Cam"><span class="gt-owner">hacksider/</span><strong>Deep-Live-Cam</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-deep-live-cam">单图驱动的实时换脸与视频合成桌面工具 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,940</span><span class="gt-gain-pct">2.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:26%"></span></div></td><td class="gt-num gt-total">102,700</td></tr>
      <tr><td><span class="gt-rk">12</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/NVIDIA/garak"><span class="gt-owner">NVIDIA/</span><strong>garak</strong></a></div><div class="gt-repo-meta">Python · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-garak">给大模型与 AI 应用做红队扫描的安全工具 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="security"><i class="gt-dot"></i>安全</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,921</span><span class="gt-gain-pct">21.6%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="security" style="width:26%"></span></div></td><td class="gt-num gt-total">13,515</td></tr>
      <tr><td><span class="gt-rk">13</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/immich-app/immich"><span class="gt-owner">immich-app/</span><strong>immich</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-immich">给个人与家庭自托管的照片视频管理服务 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,863</span><span class="gt-gain-pct">1.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:17%"></span></div></td><td class="gt-num gt-total">124,518</td></tr>
      <tr><td><span class="gt-rk">14</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Ray-lea/Argus"><span class="gt-owner">Ray-lea/</span><strong>Argus</strong></a></div><div class="gt-repo-meta">Rust · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-argus">Windows 现代任务管理器，性能排障常用 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="devtools"><i class="gt-dot"></i>开发者工具</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+11,111</span><span class="gt-gain-pct">27.6%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="devtools" style="width:100%"></span></div></td><td class="gt-num gt-total">40,244</td></tr>
      <tr><td><span class="gt-rk">15</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Jakubantalik/transitions.dev"><span class="gt-owner">Jakubantalik/</span><strong>transitions.dev</strong></a></div><div class="gt-repo-meta">HTML · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-transitions-dev">给前端与代理用的 66+ 可复用 CSS 动效库 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="frontend"><i class="gt-dot"></i>前端与设计</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,326</span><span class="gt-gain-pct">15.8%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="frontend" style="width:12%"></span></div></td><td class="gt-num gt-total">8,399</td></tr>
    </tbody>
  </table>
</div>

这张表最该注意两处错位：增量第 1 的 Ray-lea/Argus 在原榜只排第 14，原榜第 1 的 google/GNM 增量只排第 4，说明本周头部名次更多由项目体量决定；同时开发者工具（2 席、29.1%）的增量占比高于项目数更多的「其他」（5 席、25.0%）。

## 2. 分类拆解

### 2.1 AI 编程代理（2 个）

两个都是给编码代理补能力的技能包：cinetic 管短片生成，agentic-awesome-skills 提供 4,009+ 技能目录；本类席位从上周 4 个缩到 2 个。

<div id="p-cinetic" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Leonxlnx/cinetic">Leonxlnx/cinetic ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+8,024 ★</span><span class="gt-card-total">总 14,548 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>给编码代理用的动效与发布短片生成技能（Cinetic Studio），产出带配乐字幕的 1080p60 成片及可继续修改的源文件。</div>
    <div><strong>场景：</strong>产品发版、功能演示或更新说明要做 30–60 秒短片，团队没有专职动效设计时。</div>
    <div><strong>选型建议：</strong>和手写 Remotion 代码比，它把脚本、动画、剪辑和导出检查串成代理技能，出片更快；视觉风格受既有镜头模板约束，高度定制品牌大片仍需手工打磨。本地渲染需 Python 3.10+ 与 <code>ffmpeg</code>（<code>libx264</code>、<code>ffprobe</code>）。</div>
    <div><strong>本周上榜：</strong>本周 +8,024 ★，较上周 +9,476 ★ 回落，仍连续第二周在榜；总星 14,548（周增占 55.2%）。</div>
  </div>
</div>

<div id="p-agentic-awesome-skills" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/sickn33/agentic-awesome-skills">sickn33/agentic-awesome-skills ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+2,930 ★</span><span class="gt-card-total">总 55,503 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向编码代理的可安装技能库，收录 4,009+ 个 <code>SKILL.md</code>，配套 AAS Core 本地目录检索与只读 MCP 服务。</div>
    <div><strong>场景：</strong>团队在 Codex、Claude Code、Cursor、Gemini CLI 间切换，想按任务找现成技能并在本地挑选用。</div>
    <div><strong>选型建议：</strong>和零散抄来的技能仓库比，它胜在技能数量大、带目录检索和固定版本安装；社区技能质量参差、应用与回滚仍为实验态，先挑少量验证再扩大使用。</div>
    <div><strong>本周上榜：</strong>本周 +2,930 ★，连续第二周在榜；总星 55,503（周增占 5.3%）。</div>
  </div>
</div>

### 2.2 模型与推理（2 个）

一头是新模型生态 google/GNM（首次上榜即原榜第 1），一头是平台老将 mlflow 回热；合计 +8,117 ★（占全榜 12.8%）。

<div id="p-gnm" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/google/GNM">google/GNM ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+6,797 ★</span><span class="gt-card-total">总 10,689 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>开源的参数化人体模型生态，包含高精度 3D 头部模型 GNM Head 与全身模型 GNM Body 预览。</div>
    <div><strong>场景：</strong>做数字人、3D 建模、姿态与面部拟合研究，需要一个可商用的高精度人体统计模型时。</div>
    <div><strong>选型建议：</strong>Apache 2.0 许可，可用于商业项目，并提供单目头部拟合套件；和学术人体模型比，它的许可更宽松、感知工具更完整，但 GNM Body 仍是预览，生产项目要评估 API 稳定性。</div>
    <div><strong>本周上榜：</strong>首次上榜即排原榜第 1，本周 +6,797 ★（周增占 63.6%）；12 月 21 日放出全身模型预览、12 月 17 日发布预测套件。</div>
  </div>
</div>

<div id="p-mlflow" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/mlflow/mlflow">mlflow/mlflow ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+1,320 ★</span><span class="gt-card-total">总 30,657 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>开源 AI 工程平台，面向代理、LLM 与传统模型提供追踪、评测、提示管理和 AI 网关。</div>
    <div><strong>场景：</strong>已有 MLflow 或 Databricks 体系，要给 LLM 应用补上 tracing、评测和成本管控时。</div>
    <div><strong>选型建议：</strong>和 LangSmith、Langfuse 等专注 LLM 的工具比，它胜在与既有 ML 实验体系打通、可自托管整套平台；LLM 侧功能相对新，纯 LLM 团队可先对比专一度。</div>
    <div><strong>本周上榜：</strong>本周 +1,320 ★，老项目重新上榜；总星 30,657（周增占 4.3%）。</div>
  </div>
</div>

### 2.3 开发者工具（2 个）

只占 2 席却贡献全榜 29.1% 的增量：Ray-lea/Argus 与 kalil0321/reverse-api-engineer 分别拿下增量第 1 与第 3。

<div id="p-argus" class="gt-card" data-cat="devtools">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Ray-lea/Argus">Ray-lea/Argus ↗</a><span class="gt-lang">Rust</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="devtools">+11,111 ★</span><span class="gt-card-total">总 40,244 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>现代 Windows 任务管理器，提供进程、服务与启动项管理，以及硬件读数和 30 天资源历史。</div>
    <div><strong>场景：</strong>Windows 上排查卡顿、按端口查连接、拖入文件查占用，或想看 CPU 温度与磁盘 SMART 时。</div>
    <div><strong>选型建议：</strong>和系统自带任务管理器比，它冷启动与页面切换更快、保留 30 天历史、能查文件占用和 CPU 温度，还支持默认关闭的只读 MCP；只支持 Windows 10 22H2 以上。</div>
    <div><strong>本周上榜：</strong>本周 +11,111 ★ 拿下增量榜第 1（占全榜 17.5%），连续第二周在榜；总星 40,244。</div>
  </div>
</div>

<div id="p-reverse-api-engineer" class="gt-card" data-cat="devtools">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/kalil0321/reverse-api-engineer">kalil0321/reverse-api-engineer ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="devtools">+7,331 ★</span><span class="gt-card-total">总 14,061 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把网站逆向成强类型 API 客户端的工具，配合 Claude Code、Codex、Cursor 等编码代理使用。</div>
    <div><strong>场景：</strong>目标网站没有公开 API 或 SDK，想通过抓包生成可直接调用的请求客户端时。</div>
    <div><strong>选型建议：</strong>和手工复制 cURL 比，它自动生成客户端并验证可用，默认隐藏凭证；遇到强反爬或加密载荷仍需人工介入，目标站点的授权条款要自行确认。</div>
    <div><strong>本周上榜：</strong>本周 +7,331 ★（周增占 52.1%，较上周 +3,416 ★ 翻倍），连续第二周在榜，增量榜第 3。</div>
  </div>
</div>

### 2.4 前端与设计（1 个）

transitions.dev 以 UI 动效库加代理技能的单席入围，周增 +1,326 ★（占全榜 2.1%）。

<div id="p-transitions-dev" class="gt-card" data-cat="frontend">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Jakubantalik/transitions.dev">Jakubantalik/transitions.dev ↗</a><span class="gt-lang">HTML</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="frontend">+1,326 ★</span><span class="gt-card-total">总 8,399 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向编码代理与前端开发者的 UI 动效工具集，含 66 个预制过渡（51 免费 + 15 Pro）、动效 Agent 与技能包。</div>
    <div><strong>场景：</strong>给卡片缩放、弹窗、数字弹入等微交互补过渡，或让代理扫描并修复现有页面的动效评分。</div>
    <div><strong>选型建议：</strong>和 Framer Motion、GSAP 这类动画库比，它输出纯 CSS/React 片段并带 reduced-motion 保护，零运行时开销；复杂时间线与物理动效仍需专用库，Pro 过渡要解锁授权。</div>
    <div><strong>本周上榜：</strong>本周 +1,326 ★，连续第二周在榜，较上周 +1,036 ★ 回升；总星 8,399（周增占 15.8%）。</div>
  </div>
</div>

### 2.5 数据与基础设施（1 个）

3FS 随 vnext 分支的纠删码与 KVCache 客户端更新，连续第二周在榜。

<div id="p-3fs" class="gt-card" data-cat="data-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/deepseek-ai/3FS">deepseek-ai/3FS ↗</a><span class="gt-lang">C++</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="data-infra">+2,004 ★</span><span class="gt-card-total">总 12,985 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向 AI 训练与推理的高性能分布式文件系统，用 SSD 与 RDMA 提供共享存储层。</div>
    <div><strong>场景：</strong>自建大规模训练或推理集群，需要多节点以文件接口共享数据，或加速 KVCache 读写时。</div>
    <div><strong>选型建议：</strong>和通用分布式文件系统比，它针对 AI 负载设计，提供 FUSE、USRBIO 与原生客户端，并以 CRAQ 保证强一致；部署需要 RDMA 网络与专职运维，中小团队或云上对象存储场景不必上。</div>
    <div><strong>本周上榜：</strong>本周 +2,004 ★，连续第二周在榜；总星 12,985（周增占 15.4%）；vnext 分支加入纠删码与 KVCache 客户端。</div>
  </div>
</div>

### 2.6 安全（2 个）

OpenHack 首次上榜即排原榜第 2，garak 继续连榜；一个面向代码与 Web 扫描，一个面向 LLM 红队，合计 +6,628 ★（占全榜 10.5%）。

<div id="p-openhack" class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/openhackai/OpenHack">openhackai/OpenHack ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+3,707 ★</span><span class="gt-card-total">总 6,281 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>本地运行的 AI 安全扫描与渗透测试工具，可在浏览器看板或终端审阅发现。</div>
    <div><strong>场景：</strong>对代码库做一轮 AI 辅助安全审查，或在授权目标上从 Docker 沙箱跑渗透测试时。</div>
    <div><strong>选型建议：</strong>和商业托管扫描服务比，它把扫描与发现留在本机、支持自带 AI provider，每条发现附可复现 PoC；渗透模式需要 Docker，且必须对目标有授权。</div>
    <div><strong>本周上榜：</strong>首次上榜即排原榜第 2，本周 +3,707 ★，占自身总星 59.0%；总星 6,281。</div>
  </div>
</div>

<div id="p-garak" class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/NVIDIA/garak">NVIDIA/garak ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+2,921 ★</span><span class="gt-card-total">总 13,515 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>大模型漏洞扫描器，内置 190+ 探针，覆盖幻觉、数据泄露、提示注入、越狱等风险。</div>
    <div><strong>场景：</strong>上线 LLM 应用前做红队测试，或对比不同模型与护栏的安全表现时。</div>
    <div><strong>选型建议：</strong>和人工红队比，它免费、可脚本化，支持本地模型、主流 API 与 LangChain 等框架；但探针结果需人工判读，全面扫描耗时且消耗 API 额度。</div>
    <div><strong>本周上榜：</strong>本周 +2,921 ★，连续第二周在榜，较上周 +2,487 ★ 继续上升；总星 13,515（周增占 21.6%）。</div>
  </div>
</div>

### 2.7 其他（5 个）

5 个垂直场景项目归入「其他」，合计贡献全榜 25.0% 的增量，其中 Thysrael/Horizon 是本周唯一周/日双榜交集。

<div id="p-horizon" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Thysrael/Horizon">Thysrael/Horizon ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span><span class="gt-chip is-dual">周/日双榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+4,365 ★</span><span class="gt-card-total">总 21,417 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>可自托管的 AI 新闻雷达，聚合 RSS、Hacker News、Reddit、Telegram、X、GitHub 等来源并生成中英文日报。</div>
    <div><strong>场景：</strong>每天集中读一次筛选后的资讯，自定义评分口径，并把简报推送到飞书、邮箱或微信时。</div>
    <div><strong>选型建议：</strong>和 Feedly 等托管阅读器比，它用可编辑的 0–10 评分规则和 Markdown 提示词决定什么值得读，可配不同内容 profile；需要自己部署并接模型，开箱即用不如托管服务。</div>
    <div><strong>本周上榜：</strong>首次上榜即排原榜第 4，本周 +4,365 ★，是本期周榜与日榜的唯一交集；v2.1.0 新增 Bluesky、GitHub Trending 与企业微信推送。</div>
  </div>
</div>

<div id="p-anarlog" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/fastrepl/anarlog">fastrepl/anarlog ↗</a><span class="gt-lang">Rust</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+3,474 ★</span><span class="gt-card-total">总 14,969 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>本地优先的开源 AI 会议纪要桌面应用，不派机器人入会，直接录设备音频并本地存 SQLite。</div>
    <div><strong>场景：</strong>远程开会不想让参会方看到录制机器人，同时希望转写与纪要留在本机、自带模型 API（BYOK）。</div>
    <div><strong>选型建议：</strong>和 Granola 等云端纪要工具比，它赢在无机器人打扰、数据本地化；macOS 15+ 为正式版，Windows 与 Linux 仍是 Beta，跨端体验与团队协作还在补齐。</div>
    <div><strong>本周上榜：</strong>本周 +3,474 ★，连续第二周在榜；总星 14,969（周增占 23.2%）。</div>
  </div>
</div>

<div id="p-vibe-trading" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/HKUDS/Vibe-Trading">HKUDS/Vibe-Trading ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+3,217 ★</span><span class="gt-card-total">总 44,350 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向个人交易者的量化研究与交易代理，支持自然语言写策略、回测、模拟盘与期权分析。</div>
    <div><strong>场景：</strong>想用对话方式把投资想法变成可回测规则，或让代理接入行情与回测接口时。</div>
    <div><strong>选型建议：</strong>和自己拼回测脚本比，它内置行情对比、模拟账本与 MCP 接口，上手快；回测与历史验证不等价于实盘收益，实盘对接和风控仍需自行核验。</div>
    <div><strong>本周上榜：</strong>本周 +3,217 ★，连续第二周在榜；总星 44,350（周增占 7.3%）；本周更新聚焦量化与基本面研究。</div>
  </div>
</div>

<div id="p-deep-live-cam" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/hacksider/Deep-Live-Cam">hacksider/Deep-Live-Cam ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+2,940 ★</span><span class="gt-card-total">总 102,700 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>单张图片即可实时换脸与一键视频深度伪造的工具。</div>
    <div><strong>场景：</strong>视觉特效、数字内容创作中需要合成人脸素材的场景（须获得本人授权）。</div>
    <div><strong>选型建议：</strong>和商业换脸软件比，它开源且单图即可出效果；内置内容检查，使用真人面孔必须获授权并标注，商业发布前要核对当地法规。</div>
    <div><strong>本周上榜：</strong>本周 +2,940 ★，老项目重新上榜；总星 102,700（周增占 2.9%）；2.2 版本主打单图实时换脸与一键视频。</div>
  </div>
</div>

<div id="p-immich" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/immich-app/immich">immich-app/immich ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+1,863 ★</span><span class="gt-card-total">总 124,518 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>自托管的照片与视频管理服务，提供 Web 与移动端自动备份、AI 人脸与 CLIP 语义检索及共享相册。</div>
    <div><strong>场景：</strong>个人或家庭想在自建 NAS 或服务器上管理原图、LivePhoto 与手机备份，替代云相册时。</div>
    <div><strong>选型建议：</strong>和 Google Photos 等云服务比，它数据完全私有、支持 RAW 与语义搜图；代价是自己承担服务器运维与 3-2-1 备份责任。</div>
    <div><strong>本周上榜：</strong>本周 +1,863 ★，连续第二周在榜；总星 124,518 为全榜最高（周增占 1.5%）。</div>
  </div>
</div>

## 3. 热度结构

{{< fig "diagrams/02-rank.svg" "按本周新增 ★ 降序排列的 15 个项目；柱长取单周增量、颜色为赛道，Ray-lea/Argus 以 +11,111 ★ 居首，Leonxlnx/cinetic 紧随其后。" >}}

{{< fig "diagrams/03-scatter.svg" "横轴为总 ★（对数刻度）、纵轴为本周 +★，四象限标出存量老牌与高弹性新秀；悬停任意圆点可看项目名与两个数字。" >}}

靠存量稳住大盘的是 3 万星以上的高基数项目：immich-app/immich 总星 124,518 为全榜最高，本周 +1,863 ★ 只占 1.5%；hacksider/Deep-Live-Cam 总星 102,700，周增 +2,940 ★（2.9%）；sickn33/agentic-awesome-skills 总星 55,503，周增 +2,930 ★（5.3%）；mlflow/mlflow 总星 30,657，周增 +1,320 ★（4.3%）。

靠增量冲榜的是小体量项目：google/GNM 总星 10,689 中本周贡献 63.6%，openhackai/OpenHack 为 59.0%，Leonxlnx/cinetic 为 55.2%，kalil0321/reverse-api-engineer 为 52.1%。最突出的反常点是总星 40,244 的 Ray-lea/Argus：周增 +11,111 ★ 占自身 27.6%，体量已经不小，增量仍排全榜第 1。

## 4. 趋势判断

{{< fig "diagrams/04-trend.svg" "柱形为 W47–W53 每周上榜项目的新增 ★ 总和，折线为新上榜项目占比；W53 合计 63,330 ★、新面孔 33.3%，总量较 W52 的 55,942 ★ 回升，新面孔占比从 100.0% 回落。" >}}

1. **连榜率回到 66.7%，榜单进入低位换手。** 15 席中 10 席延续上周，新面孔从 W52 的 100.0% 降到 33.3%，周增合计 +63,330 ★ 回升 13.2%，但仍低于 W51 的 +96,465 ★。
2. **增量集中到工具型项目。** 开发者工具 2 席占 29.1%；Argus +11,111 ★、reverse-api-engineer +7,331 ★ 分列增量第 1 与第 3，加上两个首次上榜的 GNM（+6,797 ★）与 OpenHack（+3,707 ★），四者合计 28,946 ★，占全榜 45.7%。
3. **AI 编程代理继续收缩，技能包成为仅存席位。** 从 W52 的 4 席 / 29.5% 降到 2 席 / 17.3%（+10,954 ★），上榜的是短片技能与技能目录两个项目，没有新的通用编码代理。

## 5. 值得这周动手试的 3 个

- **Ray-lea/Argus**：Windows 10/11 下载安装约 2 分钟；装好立刻能看 30 天资源历史、拖文件查占用、按端口定位进程。最可能卡在只支持 Windows 10 22H2 以上，CPU 温度还需要开启内核传感器。
- **openhackai/OpenHack**：在 macOS、Linux 或 WSL 2 上执行安装脚本约 1 分钟，接上 AI provider 后扫描一个代码仓库；能直接拿到每条发现的可复现 PoC。最可能卡在渗透模式需要 Docker、Linux 需 glibc，且只能对已授权目标使用。
- **Thysrael/Horizon**：部署服务并配置数据源与模型约 10 分钟；能立刻配置飞书、邮箱或微信推送每日简报。最可能卡在需要自己维护数据源配置和模型费用，抓取频率越高成本越高。

## 6. 与上周对比

<div class="gt-table-wrap">
  <table class="gt-table gt-table-cmp">
    <thead>
      <tr><th>对比项</th><th class="gt-num">本周（W53）</th><th class="gt-num">上周（W52）</th><th class="gt-num">环比变化</th></tr>
    </thead>
    <tbody>
      <tr><td>上榜项目数</td><td class="gt-num"><strong>15</strong></td><td class="gt-num">15</td><td class="gt-num gt-delta">持平</td></tr>
      <tr><td>新上榜席位</td><td class="gt-num"><strong>5（33.3%）</strong></td><td class="gt-num">15（100.0%）</td><td class="gt-num gt-delta">10 席留榜</td></tr>
      <tr><td>周内新增 ★ 合计</td><td class="gt-num"><strong>+63,330</strong></td><td class="gt-num">+55,942</td><td class="gt-num gt-delta">+7,388 (+13.2%)</td></tr>
      <tr><td>最大单类赛道</td><td class="gt-num"><strong>其他（5 个 / 25.0%）</strong></td><td class="gt-num">AI 编程代理（4 个 / 29.5%）</td><td class="gt-num gt-delta">增量占比 -4.5pp</td></tr>
    </tbody>
  </table>
</div>

- 连续在榜：10 席（2 周），分别是 cinetic、3FS、reverse-api-engineer、anarlog、agentic-awesome-skills、Vibe-Trading、garak、immich、Argus、transitions.dev。
- 掉榜：W52 的 5 席本周退出，包括 shanraisshan/claude-code-best-practice、google-gemini/gemini-skills、1jehuang/jcode、0x4m4/hexstrike-ai 和 anomalyco/rune。

## 附：分类口径

按项目核心选型用途归入 AI 编程代理、模型与推理、开发者工具、前端与设计、数据与基础设施、安全、学习与资源、其他八类，不按语言或公司划分。本期归入「其他」的是 Thysrael/Horizon（自托管 AI 新闻雷达）、fastrepl/anarlog（本地会议纪要桌面应用）、HKUDS/Vibe-Trading（个人量化回测与交易代理）、hacksider/Deep-Live-Cam（实时换脸工具）和 immich-app/immich（自托管照片视频管理服务）。
