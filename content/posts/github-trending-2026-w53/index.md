---
title: "GitHub 周趋势 2026-W53：十席连榜，工具回升"
date: "2026-12-28T12:03:09+08:00"
summary: "本周 15 席中有 10 席连续第 2 周留榜（66.7%），总增 +63,330 ★（环比 +13.2%）；开发者工具凭借 Ray-lea/Argus（+11,111 ★）与 reverse-api-engineer（+7,331 ★）以 29.1% 占比登顶第一赛道。"
description: "GitHub Trending 周榜 2026-W53 复盘：15 个项目周增合计 63,330 ★（环比 +13.2%），W52 的 10 个项目继续留榜，5 个新上榜项目中 google/GNM 以 +6,797 ★ 领跑，Thysrael/Horizon 同时拿下日榜第一。"
tags: ["github-trending"]
slug: "github-trending-2026-w53"
---

> 口径：GitHub Trending `since=weekly`，抓取于 2026-12-28 12:01（Asia/Shanghai），共 15 个项目；星数为榜单显示值，与仓库实时值可能差几十。分类词表见文末。

<div class="gt-kpis">
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>本周上榜席位</span><i class="gt-dot"></i></div><div class="gt-kpi-val">15 席</div><div class="gt-kpi-sub">较上周 15 席持平 · 10 席连榜</div></div>
  <div class="gt-kpi" data-cat="other"><div class="gt-kpi-head"><span>周内新增 ★ 合计</span><i class="gt-dot"></i></div><div class="gt-kpi-val">+63,330</div><div class="gt-kpi-sub">较上周 55,942 环比 +13.2%</div></div>
  <div class="gt-kpi" data-cat="other"><div class="gt-kpi-head"><span>头号主导赛道</span><i class="gt-dot"></i></div><div class="gt-kpi-val">其他 · 25.0%</div><div class="gt-kpi-sub">5 个项目合计 +15,859 ★</div></div>
  <div class="gt-kpi" data-cat="frontend"><div class="gt-kpi-head"><span>单周增量榜首</span><i class="gt-dot"></i></div><div class="gt-kpi-val">Argus</div><div class="gt-kpi-sub">+11,111 ★ 领跑 · 新面孔 5 席 (33.3%)</div></div>
</div>

经历 W52 的 100% 换血后，本周榜单在 W53 迅速收敛并放量回温：15 个上榜项目中有 10 席来自上周留榜（留榜率 66.7%），全榜周内新增合计 +63,330 ★，较上周 W52（+55,942 ★）回升 13.2%，新面孔缩减到 5 席（33.3%）。

赛道重心从 AI 编程代理切换到了开发者工具与垂直应用。开发者工具仅占 2 席却吸走全榜 29.1% 的新增星（+18,442 ★），超越上周头号赛道 AI 编程代理（本周 2 席、+10,954 ★ / 17.3%）；其中 `Ray-lea/Argus` 以 +11,111 ★ 蝉联单周增量榜首，`kalil0321/reverse-api-engineer` 周增量从 +3,416 ★ 翻倍至 +7,331 ★ 冲上增量第 3。与此同时，5 个新面孔主要补进了模型与推理（`google/GNM` +6,797 ★、`mlflow/mlflow` +1,320 ★）、安全（`openhackai/OpenHack` +3,707 ★）和垂直应用（`Thysrael/Horizon` +4,365 ★、`hacksider/Deep-Live-Cam` +2,940 ★）。

原榜顺序与实际周增量继续倒挂：排在原榜第 14 的 `Ray-lea/Argus` 拿下单周增量第 1，原榜第 6 的 `kalil0321/reverse-api-engineer` 排增量第 3，而原榜第 10 的 `mlflow/mlflow` 周增 +1,320 ★ 排增量末尾；周榜与日榜的交集只有 `Thysrael/Horizon` 1 个项目（同时排日榜第 1，今日 +1,579 ★）。语言分布向 Python 集中，占 8 席，TypeScript 占 3 席，Rust 占 2 席，C++ 与 HTML 各 1 席。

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

这张表最该注意两处结构错位：头号赛道开发者工具只占 2 席就拿走 29.1% 增量，增量前三名（`Ray-lea/Argus`、`Leonxlnx/cinetic`、`kalil0321/reverse-api-engineer`）合计吸星 +26,466 ★（占全榜 41.8%），但三者在原榜分别只排第 14、第 3 和第 6；而原榜第 1 的 `google/GNM`（+6,797 ★）与第 2 的 `openhackai/OpenHack`（+3,707 ★）在增量榜分别排第 4 和第 6。

## 2. 分类拆解

### 2.1 AI 编程代理（2 个）
本周 AI 编程代理收敛到 2 个连榜老面孔——短片动效技能 <code>Leonxlnx/cinetic</code> 与跨工具技能目录 <code>sickn33/agentic-awesome-skills</code>，重心全部落在即装即用的代理技能生态，其中 cinetic 单周 +8,024 ★ 占该赛道总增量的 73.3%。
<div id="p-cinetic" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Leonxlnx/cinetic">Leonxlnx/cinetic ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+8,024 ★</span><span class="gt-card-total">总 14,548 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>给编码代理用的发布短片与动效生成技能，根据简报生成 1080p60 视频及可修改源码。</div>
    <div><strong>场景：</strong>产品发版、功能演示或更新说明需要带旁白、配乐与字幕的短片，但没有专职动效设计人力。</div>
    <div><strong>选型建议：</strong>MIT 协议，本地渲染工具链依赖 Python 3.10+ 与 <code>ffmpeg</code>（含 <code>libx264</code>、<code>ffprobe</code>），v3.1 新增 <code>assets/phrasing.html</code> 波形卡点编辑器；Canvas 逐帧导出需另配 Playwright 与 Chromium。和手写 Remotion 动画相比，它把脚本、镜头、配乐和导出校验包成现成技能，出片更快；缺点是高度定制的品牌视觉仍需手动改生成代码。</div>
    <div><strong>本周上榜：</strong>连续第 2 周上榜（原榜第 3），本周再增 +8,024 ★ 居增量榜第 2，总星 14,548 中本周增量占 55.2%。</div>
  </div>
</div>
<div id="p-agentic-awesome-skills" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/sickn33/agentic-awesome-skills">sickn33/agentic-awesome-skills ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+2,930 ★</span><span class="gt-card-total">总 55,503 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>汇总 4,009+ 个可安装 <code>SKILL.md</code> 技能包的跨代理目录，配套 AAS Core 本地检索、方案预览与只读 MCP 服务。</div>
    <div><strong>场景：</strong>团队在 Claude Code、Codex、Cursor、Gemini CLI 间切换，想按任务直接检索现成技能或通过 MCP 浏览技能索引。</div>
    <div><strong>选型建议：</strong>原创代码 MIT、原创文档 CC BY 4.0，导入技能沿用原仓库协议；V23.6.0 本地运行 AAS Core 需从 GitHub Releases 检出，<code>aas_core</code> 已永久停止发布到 npm。和单工具最佳实践文档相比，它胜在跨代理覆盖广且带目录检索，但社区技能质量参差，且安装后应用与回滚功能仍标为实验态。</div>
    <div><strong>本周上榜：</strong>连续第 2 周上榜（原榜第 8），单周 +2,930 ★ 居增量第 10，总星升至 55,503（周增占 5.3%）。</div>
  </div>
</div>
### 2.2 模型与推理（2 个）
模型与推理本周新进 2 席，覆盖两条不同路线：Google 开源的 3D 参数化人体模型套件 <code>google/GNM</code> 以 +6,797 ★ 领跑，老牌平台 <code>mlflow/mlflow</code> 则凭借代理可观测与评测能力在 3 万星体量上继续吸星。
<div id="p-gnm" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/google/GNM">google/GNM ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+6,797 ★</span><span class="gt-card-total">总 10,689 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Google 开源的 3D 参数化统计人体模型与感知推理套件，当前包含高精度头部模型（GNM Head）、全身预览（GNM Body）与单目预测拟合工具。</div>
    <div><strong>场景：</strong>数字人、虚拟化身、计算机视觉或图形学管线需要语义可控的人脸/全身 3D 几何表示与单目重建基线。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，支持 NumPy、JAX、PyTorch 与 TensorFlow 多后端。和 FLAME 等早期单部位 3DMM 模型相比，GNM 统一覆盖头部（含眼球、牙齿、舌头与皮肤参数）与全身-手部耦合建模并配套单目预测套件；缺点是全身模型（GNM Body）目前仍为 Preview 阶段，工程集成与实时渲染优化需自行补齐。</div>
    <div><strong>本周上榜：</strong>本周首次上榜即冲上原榜第 1，单周 +6,797 ★ 居增量榜第 4，总星 10,689 中本周增量占 63.6%（12 月 17 日与 21 日接连发布预测套件与全身预览）。</div>
  </div>
</div>
<div id="p-mlflow" class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/mlflow/mlflow">mlflow/mlflow ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+1,320 ★</span><span class="gt-card-total">总 30,657 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>覆盖 AI 代理、大模型与传统机器学习模型的开源工程平台，集成了可观测追踪、系统评测、提示词管理与 AI Gateway。</div>
    <div><strong>场景：</strong>需要自托管一套统一后台，记录代理调用链路（OpenTelemetry）、跑批量评测集、做提示词版本管理并控制多模型路由成本。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，支持 Docker、Kubernetes 或本地启动（默认 UI 在 <code>http://localhost:5000</code>），兼容 Python、TypeScript/JS、Java 及 MCP 集成。和 Langfuse 等纯 LLM 追踪工具相比，它赢在同时管传统 ML 实验与模型生命周期；若团队只需要轻量提示词日志且已有独立网关，整套平台偏重。</div>
    <div><strong>本周上榜：</strong>本周首次进入周榜（原榜第 10），单周 +1,320 ★ 居增量第 15，在 30,657 总星的成熟基数上回热（周增占 4.3%）。</div>
  </div>
</div>
### 2.3 开发者工具（2 个）
开发者工具仅凭 2 个连榜项目就拿下全榜 29.1% 的新增星（+18,442 ★），反超 AI 编程代理成为本周吸星第一赛道；<code>Ray-lea/Argus</code> 蝉联增量榜首，<code>kalil0321/reverse-api-engineer</code> 周增量翻倍至 +7,331 ★。
<div id="p-argus" class="gt-card" data-cat="devtools">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Ray-lea/Argus">Ray-lea/Argus ↗</a><span class="gt-lang">Rust</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="devtools">+11,111 ★</span><span class="gt-card-total">总 40,244 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向 Windows 10/11 的现代任务管理器，直接查看进程树、30 天资源历史、端口连接、文件句柄占用与硬件温度功耗。</div>
    <div><strong>场景：</strong>排查 Windows 卡顿、拖入文件查谁占着句柄、按端口定位并断开连接，或回溯过去 30 天某个卡顿时刻最忙的进程。</div>
    <div><strong>选型建议：</strong>AGPL-3.0 协议，要求 Windows 10 22H2 以上（x64/ARM64）与 DirectX 11，内建默认关闭的本机只读 MCP 接口。和系统自带任务管理器比，README 实测冷启动 739 ms 对 2970 ms、切换排序 28–52 ms 且保留 30 天历史；代价是仅支持 Windows，macOS 与 Linux 用户无法使用。</div>
    <div><strong>本周上榜：</strong>连续第 2 周上榜（原榜第 14），单周再拿 +11,111 ★ 蝉联增量榜第 1，总星突破 40,244（周增占 27.6%）。</div>
  </div>
</div>
<div id="p-reverse-api-engineer" class="gt-card" data-cat="devtools">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/kalil0321/reverse-api-engineer">kalil0321/reverse-api-engineer ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="devtools">+7,331 ★</span><span class="gt-card-total">总 14,061 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>捕获浏览器网络请求并生成 Python、TypeScript、Go 等多语言强类型 API 客户端的本地工具与代理技能。</div>
    <div><strong>场景：</strong>目标网站没有公开 API 或 SDK，需要自己浏览或由编码代理驱动浏览器抓包，快速产出可运行的接口调用代码。</div>
    <div><strong>选型建议：</strong>MIT 协议，支持 Linux、Apple Silicon Mac 与 64 位 Windows，不支持 Intel Mac 与 32 位 Windows，默认对模型隐藏已识别凭据。和在 DevTools 手工复制 cURL 再改代码比，它把抓包、生成客户端与可用性验证串成一步；遇到强反爬、签名混淆或加密载荷时仍需人工接管。</div>
    <div><strong>本周上榜：</strong>连续第 2 周上榜（原榜第 6），本周增量从上周 +3,416 ★ 翻倍至 +7,331 ★ 冲到增量榜第 3，总星 14,061 中本周增量占 52.1%。</div>
  </div>
</div>
### 2.4 前端与设计（1 个）
本周前端与设计仅 <code>Jakubantalik/transitions.dev</code> 1 个连榜项目留守，把 66 个轻量过渡动效与本地代码评分扫描带给前端和编码代理。
<div id="p-transitions-dev" class="gt-card" data-cat="frontend">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Jakubantalik/transitions.dev">Jakubantalik/transitions.dev ↗</a><span class="gt-lang">HTML</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="frontend">+1,326 ★</span><span class="gt-card-total">总 8,399 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向前端与编码代理的可复用 UI 过渡动效库，提供 66 个 CSS/React 过渡片段、代码扫描评分器与代理技能。</div>
    <div><strong>场景：</strong>给卡片缩放、数字翻牌、下拉菜单、成功对勾等高频微交互补齐统一动效规范，同时让本地扫描给出可落地的 diff 修复。</div>
    <div><strong>选型建议：</strong>仓库许可证标识为 <code>NOASSERTION</code>，66 个动效中 51 个免费、15 个 Pro 动效及 Builder MCP 需付费解锁；<code>npx transitions-agent</code> 默认纯本地确定性扫描代码库打分。和 Motion 等 JS 动画运行时比，它胜在独立 CSS/React 片段轻量、自带 <code>prefers-reduced-motion</code> 保护，输在复杂物理编排不足及商业条款需先核对。</div>
    <div><strong>本周上榜：</strong>连续第 2 周上榜（原榜第 15），单周 +1,326 ★ 居增量第 14，总星 8,399（周增占 15.8%）。</div>
  </div>
</div>
### 2.5 数据与基础设施（1 个）
数据与基础设施本周仍只有 DeepSeek 开源的分布式文件系统 <code>deepseek-ai/3FS</code> 1 席在榜，依托 <code>vnext</code> 分支的纠删码与 KVCache 客户端维持稳定关注。
<div id="p-3fs" class="gt-card" data-cat="data-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/deepseek-ai/3FS">deepseek-ai/3FS ↗</a><span class="gt-lang">C++</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="data-infra">+2,004 ★</span><span class="gt-card-total">总 12,985 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>DeepSeek 开源的 AI 训练与推理高性能分布式文件系统，聚焦海量随机读、并行 checkpoint 与大容量 KVCache 存储。</div>
    <div><strong>场景：</strong>多机多卡训练集群做随机样本读取、大模型并行保存检查点，或用高速 SSD 集群替代昂贵 DRAM 扩展推理 KVCache 容量。</div>
    <div><strong>选型建议：</strong>MIT 协议，C++ 实现，强依赖现代 NVMe SSD 与 RDMA 网络环境，<code>vnext</code> 分支提供纠删码（EC）与专用 KVCache 客户端，支持 FUSE、USRBIO 与原生接口。和 CephFS、Lustre 等通用存储比，它对训练随机读与 KVCache 吞吐做了专门优化；但硬件门槛与集群运维复杂度高，中小团队或单机场景不宜硬上。</div>
    <div><strong>本周上榜：</strong>连续第 2 周上榜（原榜第 5），单周 +2,004 ★ 居增量第 12，总星 12,985（周增占 15.4%）。</div>
  </div>
</div>
### 2.6 安全（2 个）
安全赛道本周扩至 2 席且分工互补：新上榜的 <code>openhackai/OpenHack</code> 专注源码审计与 Docker 沙箱渗透复现，连榜的 <code>NVIDIA/garak</code> 专注大模型输入输出面的红队探针扫描。
<div id="p-openhack" class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/openhackai/OpenHack">openhackai/OpenHack ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+3,707 ★</span><span class="gt-card-total">总 6,281 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>本地优先的开源 AI 安全扫描与渗透测试工具，对接自有模型 API 对源码做分阶段审计，并在 Docker 沙箱里对运行中 Web 应用复现漏洞。</div>
    <div><strong>场景：</strong>开发或安全团队在发版前，用自有模型密钥在本地跑源码漏洞审计，或对授权测试环境执行带 PoC 验证的自动化渗透测试。</div>
    <div><strong>选型建议：</strong>AGPL-3.0 协议，单二进制分发（无需 Node.js、Bun 或 Python，仅渗透测试需 Docker），支持 macOS、Linux（glibc）与 Windows WSL 2，暂不提供原生 Windows 包与 Alpine/musl 支持。和传统纯静态 SAST 规则扫描器比，它能用独立代理在沙箱复现攻击路径并给出 PoC；代价是会消耗模型 API 额度且渗透测试必须严格限定授权目标。</div>
    <div><strong>本周上榜：</strong>本周首次上榜即排原榜第 2，单周 +3,707 ★ 居增量榜第 6，总星 6,281 中本周增量占 59.0%。</div>
  </div>
</div>
<div id="p-garak" class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/NVIDIA/garak">NVIDIA/garak ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+2,921 ★</span><span class="gt-card-total">总 13,515 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向大模型与 LLM 应用的开源红队漏洞扫描 CLI 工具，内置 190+ 探针检测幻觉、提示注入、越狱与数据泄露。</div>
    <div><strong>场景：</strong>模型或智能体应用上线前及 CI 回归阶段，自动化压测本地模型（Ollama/Hugging Face/llama.cpp）或主流云端 API 端点。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，Python 命令行工具，支持 REST/WebSocket 与主流代理护栏框架。和 openhackai/OpenHack 偏代码审计与 Web 应用渗透不同，garak 专注模型输入输出面的对抗探针矩阵；全量扫探针耗时和调用成本较高，建议按业务风险挑选探针子集。</div>
    <div><strong>本周上榜：</strong>连续第 2 周上榜（原榜第 12），单周 +2,921 ★ 居增量第 11，比上周（+2,487）还高出 17.5%，总星 13,515（周增占 21.6%）。</div>
  </div>
</div>
### 2.7 其他（5 个）
按固定词表，本周有 5 个贴近垂直终端用户的项目归入「其他」，涵盖 AI 新闻日报雷达（Horizon）、本地会议纪要（anarlog）、量化研究代理（Vibe-Trading）、实时换脸（Deep-Live-Cam）与自托管相册（immich），最值得关注的是兼登周榜与日榜第一的 <code>Thysrael/Horizon</code>。
<div id="p-horizon" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Thysrael/Horizon">Thysrael/Horizon ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span><span class="gt-chip is-dual">周/日双榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+4,365 ★</span><span class="gt-card-total">总 21,417 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>可自托管的 AI 新闻雷达，聚合 RSS、HN、Reddit、Telegram、X、GitHub 与财经资讯并按自定义评分规则生成中英文日报。</div>
    <div><strong>场景：</strong>不想每天刷十几个信息源，希望按自己的兴趣权重筛选、去重并结合历史简报上下文，定时推送到飞书、企业微信、微信或邮箱。</div>
    <div><strong>选型建议：</strong>MIT 协议，Python 实现，通过 Markdown 提示词与 JSON 块定义 Profile 评分规则（0–10 分过滤与配额上限），v2.1.0 新增 Bluesky、GitHub Trending 与企业微信推送。和单纯 RSS 阅读器或通用总结脚本比，它赢在跨平台多源去重、历史上下文关联与中文触达渠道完整；前期调顺各主题 Profile 权重需要花点时间。</div>
    <div><strong>本周上榜：</strong>本周首次上榜即排原榜第 4，单周 +4,365 ★ 居增量第 5（占总星 20.4%），同时也是本期唯一冲上日榜（#1，今日 +1,579）的周榜项目。</div>
  </div>
</div>
<div id="p-anarlog" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/fastrepl/anarlog">fastrepl/anarlog ↗</a><span class="gt-lang">Rust</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+3,474 ★</span><span class="gt-card-total">总 14,969 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>本地优先的开源 AI 会议纪要桌面端，不拉机器人进会议室，直接录制系统音频并将笔记保存在本地 SQLite。</div>
    <div><strong>场景：</strong>线上开会不想让对方看到“AI 参会助手”，同时要求转写与纪要完全留在本地、支持自带模型 API（BYOK）。</div>
    <div><strong>选型建议：</strong>MIT 协议，macOS 15+ 为正式版，Windows 10/11 x64 与 Linux 仍标为 Beta；端侧实时转写要求 Apple Silicon Mac，Whisper 批量转写在 x86-64 上需 AVX2/FMA/F16C/BMI2。和 Granola 等云端闭源纪要工具比，赢在无打扰与数据完全本地化；输在非 macOS 端仍在 Beta 期且缺少多人协同空间。</div>
    <div><strong>本周上榜：</strong>连续第 2 周上榜（原榜第 7），单周 +3,474 ★ 居增量第 7，总星 14,969（周增占 23.2%）。</div>
  </div>
</div>
<div id="p-vibe-trading" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/HKUDS/Vibe-Trading">HKUDS/Vibe-Trading ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+3,217 ★</span><span class="gt-card-total">总 44,350 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向个人投资者的多代理量化研究与交易助手，集成了自然语言策略生成、历史回测、模拟盘回放与 MCP 接口。</div>
    <div><strong>场景：</strong>用自然语言把投资想法转成可验证的选股/择时规则，在时点数据上做多因子回测并转入模拟账户跟踪模型漂移。</div>
    <div><strong>选型建议：</strong>MIT 协议，Python 实现并带 Web/桌面界面及 API/MCP。和自己让通用编码代理临时写回测脚本比，它自带历史股池、因子评估与模拟盘流水线，省去重复搭基建的时间；但回测与模拟盘收益不能等同于实盘表现，接入真实券商与风控必须自行独立把关。</div>
    <div><strong>本周上榜：</strong>连续第 2 周上榜（原榜第 9），单周 +3,217 ★ 居增量第 8，总星 44,350（周增占 7.3%），12 月 28 日刚发布 26 项量化投研与模拟交易更新。</div>
  </div>
</div>
<div id="p-deep-live-cam" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/hacksider/Deep-Live-Cam">hacksider/Deep-Live-Cam ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+2,940 ★</span><span class="gt-card-total">总 102,700 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>仅凭单张参考图实现实时换脸与一键视频合成的桌面工具，兼顾虚拟摄像头输出与本地硬件加速。</div>
    <div><strong>场景：</strong>数字媒体创作、自定义角色动画演示或合规授权场景下的实时视频换脸处理。</div>
    <div><strong>选型建议：</strong>开源主体采用 AGPL-3.0 协议，官方另提供面向 Windows、Mac Silicon、CPU、NVIDIA 与 AMD 优化的预构建版本（2.9 Ultimate 为商业增值版）。和需要多图训练的传统换脸管线比，它赢在单图开箱即用；但 AGPL-3.0 与深度伪造合规边界严格，商业嵌入与真人肖像使用前必须先看清授权与法律限制。</div>
    <div><strong>本周上榜：</strong>本周首次进入本系列周榜统计（原榜第 11），在 102,700 总星体量下周增 +2,940 ★ 居增量第 9（占总星 2.9%）。</div>
  </div>
</div>
<div id="p-immich" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/immich-app/immich">immich-app/immich ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+1,863 ★</span><span class="gt-card-total">总 124,518 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>高性能自托管照片与视频管理服务，提供手机端自动备份、原图/LivePhoto 存储、AI 人脸聚类与 CLIP 语义搜图。</div>
    <div><strong>场景：</strong>个人或家庭想替代 Google Photos 等云相册订阅，把多年原图与视频托管在自家 NAS 或服务器上。</div>
    <div><strong>选型建议：</strong>AGPL-3.0 协议，TypeScript 服务端搭配移动端 App（支持离线浏览与后台备份）。和商用云相册比，它赢在隐私可控、无按年扩容费且检索能力接近商业产品；输在必须自己承担升级维护与官方反复提示的 3-2-1 异地容灾备份责任。</div>
    <div><strong>本周上榜：</strong>连续第 2 周上榜（原榜第 13），单周 +1,863 ★ 居增量第 13，总星 124,518 仍是全榜最高（周增占 1.5%）。</div>
  </div>
</div>

## 3. 热度结构

{{< fig "diagrams/02-rank.svg" "按本周新增 ★ 降序排列的 15 个项目；柱长取单周增量、颜色为赛道，Ray-lea/Argus 以 +11,111 ★ 居首，Leonxlnx/cinetic 与 reverse-api-engineer 分列二三。" >}}

{{< fig "diagrams/03-scatter.svg" "横轴为总 ★（对数刻度）、纵轴为本周 +★，四象限标出存量老牌与高弹性新秀；悬停任意圆点可看项目名与两个数字。" >}}

本周的存量底盘由 4 个 3 万星以上的成熟项目撑住：`immich-app/immich` 总星 124,518 为全榜最高，本周 +1,863 ★ 仅占 1.5%；新上榜的 `hacksider/Deep-Live-Cam` 总星 102,700，周增 +2,940 ★ 占比 2.9%；`sickn33/agentic-awesome-skills` 总星 55,503，周增 +2,930 ★（5.3%）；2018 年建仓的 `mlflow/mlflow` 在 30,657 总星下周增 +1,320 ★（4.3%）。

高弹性象限（体量在 2 万星以内、单周增量占比过半）集中了 4 个高爆发项目：新上榜的 `google/GNM` 总星 10,689 中本周贡献 +6,797 ★（占比 63.6%，全榜弹性最高），同样新上榜的 `openhackai/OpenHack` 总星 6,281 中周增 +3,707 ★（59.0%）；连榜的 `Leonxlnx/cinetic`（14,548 总星、周增 +8,024 ★ 占 55.2%）与 `kalil0321/reverse-api-engineer`（14,061 总星、周增 +7,331 ★ 占 52.1%）则在第二周依然保持过半的新星占比。

## 4. 趋势判断

{{< fig "diagrams/04-trend.svg" "柱形为 W47–W53 每周上榜项目的新增 ★ 总和，折线为新上榜项目占比；W53 回升至 +63,330 ★、新面孔占比降至 33.3%。" >}}

1. **大盘吸星量止跌回升，榜单从剧烈换血切回高留存窗口。** 依据是 W53 周新增总和从 W52 的 +55,942 ★ 回升 13.2% 至 +63,330 ★（7 周里仅次于 W51 的 +96,465 ★），同时新上榜占比从 100.0% 骤降至 33.3%（5/15），出现类似 W48（21.4%）的强留榜惯性。
2. **编码代理热潮降温，外部开发与安全工具接棒增量主力。** 依据是 AI 编程代理连续两周占比下滑，从 W51 的 8 席 / 52.3% 降至 W52 的 4 席 / 29.5%，再到本周 2 席 / 17.3%；而开发者工具（2 席 / 29.1%）与安全（2 席 / 10.5%）合计贡献近四成周增量。
3. **「代理技能化 + 本地自托管」仍是跨赛道共同的爆发入口。** 依据是本周增量前六中，<code>cinetic</code>（动效技能）、<code>reverse-api-engineer</code>（抓包生成客户端技能）、<code>OpenHack</code>（本地沙箱渗透代理）与 <code>Horizon</code>（自托管 AI 新闻雷达）四席均围绕本地执行或代理能力扩展展开，合计吸星 +23,427 ★（占全榜 37.0%）。

## 5. 值得这周动手试的 3 个

- **openhackai/OpenHack**：macOS 或 Linux 运行单行安装脚本装入 <code>~/.local/bin/openhack</code> 约 2 分钟，填好自有模型 API Key 对一个本地项目跑源码扫描；几分钟内就能在终端或本地 Web 看板看到带验证路径的候选漏洞与 PoC。最可能卡在动态渗透需要本地启动 Docker，以及暂不提供原生 Windows 包（需走 WSL 2）。
- **Thysrael/Horizon**：拉取仓库并配置至少一个模型密钥与 RSS/HN 订阅源约 10 分钟，跑通一次简报生成；能直接看到按 0–10 评分筛选、去重并附带历史上下文的中英文日报，还能一键推到飞书或企业微信。最可能卡在首次需要按自己的阅读偏好微调 Profile 评分阈值。
- **google/GNM**：Python 环境安装依赖并按主页指南跑通 GNM Head 推理或参数采样示例约 15 分钟；能直接输出带可控皮肤、眼球、牙齿与表情参数的 3D 头部网格或单目拟合结果。最可能卡在多框架环境（PyTorch/JAX）与三维可视化依赖配环境，以及全身模型目前仍处 Preview 阶段。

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

- 连续在榜（10 席，均连榜 2 周）：`Ray-lea/Argus`（+11,111 ★）、`Leonxlnx/cinetic`（+8,024 ★）、`kalil0321/reverse-api-engineer`（+7,331 ★）、`fastrepl/anarlog`（+3,474 ★）、`HKUDS/Vibe-Trading`（+3,217 ★）、`sickn33/agentic-awesome-skills`（+2,930 ★）、`NVIDIA/garak`（+2,921 ★）、`deepseek-ai/3FS`（+2,004 ★）、`immich-app/immich`（+1,863 ★）、`Jakubantalik/transitions.dev`（+1,326 ★）。
- 掉榜（5 席，均为 W52 上榜项目）：`shanraisshan/claude-code-best-practice`（上周 +3,798 ★）、`anomalyco/rune`（上周 +3,444 ★）、`google-gemini/gemini-skills`（上周 +2,406 ★）、`0x4m4/hexstrike-ai`（上周 +2,115 ★）、`1jehuang/jcode`（上周 +1,402 ★）。

## 附：分类口径

按项目核心选型用途归入 AI 编程代理、模型与推理、开发者工具、前端与设计、数据与基础设施、安全、学习与资源、其他八类，不按语言或公司划分。本期归入「其他」的 5 个项目为：<code>Thysrael/Horizon</code>（AI 新闻聚合同步日报工具）、<code>fastrepl/anarlog</code>（本地优先会议纪要桌面端）、<code>HKUDS/Vibe-Trading</code>（个人量化研究与交易代理）、<code>hacksider/Deep-Live-Cam</code>（单图实时换脸桌面工具）与 <code>immich-app/immich</code>（自托管照片视频管理服务）。
