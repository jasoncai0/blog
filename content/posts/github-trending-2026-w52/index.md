---
title: "GitHub 周趋势 2026-W52：代理过半，桌面异类抢星"
date: "2026-12-21T12:11:48+08:00"
summary: "AI 编程代理占 8 席、贡献 52.6% 新增星；stablyai/orca 连榜第三周并以 +19,558 ★ 居增量榜首，Ray-lea/Argus 与 twobirdsfly/Hentai-Park 两个非 AI 项目分列增量二三位。"
description: "GitHub Trending 周榜 2026-W52 复盘：15 个项目，周内新增合计 90,891 ★（环比 -5.8%）；10 席首次上榜，AI 编程代理占 8 席、贡献 52.6%。stablyai/orca 连榜第三周并以 +19,558 ★ 居增量榜首，Ray-lea/Argus 与 twobirdsfly/Hentai-Park 分列二三位。"
tags: ["github-trending"]
slug: "github-trending-2026-w52"
---

> 口径：GitHub Trending `since=weekly`，抓取于 2026-12-21 12:10（Asia/Shanghai），共 15 个项目；星数为榜单显示值，与仓库实时值可能差几十。分类词表见文末。

<div class="gt-kpis">
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>本周上榜席位</span><i class="gt-dot"></i></div><div class="gt-kpi-val">15 席</div><div class="gt-kpi-sub">较上周 19 席变化 -4 席 · 5 席连榜</div></div>
  <div class="gt-kpi" data-cat="other"><div class="gt-kpi-head"><span>周内新增 ★ 合计</span><i class="gt-dot"></i></div><div class="gt-kpi-val">+90,891</div><div class="gt-kpi-sub">较上周 96,465 环比 -5.8%</div></div>
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>头号主导赛道</span><i class="gt-dot"></i></div><div class="gt-kpi-val">AI 编程代理 · 52.6%</div><div class="gt-kpi-sub">8 个项目合计 +47,837 ★</div></div>
  <div class="gt-kpi" data-cat="frontend"><div class="gt-kpi-head"><span>单周增量榜首</span><i class="gt-dot"></i></div><div class="gt-kpi-val">orca</div><div class="gt-kpi-sub">+19,558 ★ 领跑 · 新面孔 10 席 (66.7%)</div></div>
</div>

本周 15 席里有 10 席首次进榜（66.7%），上周 19 席只留下 5 个：stablyai/orca、BitterSecurity/Decepticon、mksglu/context-mode、magnitudedev/magnitude 和 langbot-app/LangBot。全榜周增合计 +90,891 ★，比 W51 的 +96,465 ★ 回落 5.8%，仍是 W47 以来第二高。

主线仍是 AI 编程代理，但增量前十里混进了两个非 AI 项目。AI 编程代理拿下 8 席、贡献 +47,837 ★（52.6%），增量榜首是连榜第三周的 stablyai/orca（+19,558 ★）；增量第二和第三却被 Windows 任务管理器 Ray-lea/Argus（+11,319 ★）与成人内容客户端 twobirdsfly/Hentai-Park（+10,070 ★）拿走，分别只排原榜第 5 和第 4。

原榜排名与周增量依旧错位：原榜第 1 的 BitterSecurity/Decepticon 只有 +9,491 ★，排增量第 4；增量第一的 orca 原榜仅第 15。日榜与周榜只有 Leonxlnx/cinetic 一个交集，说明多数周增在本周早些时候完成。语言分布为 Python 5 个、TypeScript 3 个、JavaScript 2 个、Rust 2 个，Go、HTML、Shell 各 1 个。

## 1. 本周全貌

{{< fig "diagrams/01-category.svg" "本周 15 个项目按类别分布；AI 编程代理占 8 席、贡献 52.6% 新增星，其余五类合计拿走 43,054 ★。" >}}

<div class="gt-table-wrap">
  <table class="gt-table">
    <thead>
      <tr><th>#</th><th>项目 / 语言</th><th>一句话定位</th><th>类别</th><th class="gt-num">本周 +★</th><th class="gt-num">总 ★</th></tr>
    </thead>
    <tbody>
      <tr><td><span class="gt-rk is-top" data-cat="security">1</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/BitterSecurity/Decepticon"><span class="gt-owner">BitterSecurity/</span><strong>Decepticon</strong></a></div><div class="gt-repo-meta">Python · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-decepticon">给安全团队自托管的红队自主渗透测试代理 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="security"><i class="gt-dot"></i>安全</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+9,491</span><span class="gt-gain-pct">44.8%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="security" style="width:49%"></span></div></td><td class="gt-num gt-total">21,203</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="ai-coding">2</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/openai/plugins"><span class="gt-owner">openai/</span><strong>plugins</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">JavaScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-plugins">给 Codex 用的插件示例与市场清单 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,746</span><span class="gt-gain-pct">30.0%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:19%"></span></div></td><td class="gt-num gt-total">12,478</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="learning">3</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/shanraisshan/claude-code-best-practice"><span class="gt-owner">shanraisshan/</span><strong>claude-code-best-practice</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">HTML · 首次上榜</div></td><td><a class="gt-jump" href="#p-claude-code-best-practice">Claude Code 实战最佳实践与技能示例 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="learning"><i class="gt-dot"></i>学习与资源</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,495</span><span class="gt-gain-pct">6.0%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="learning" style="width:23%"></span></div></td><td class="gt-num gt-total">74,503</td></tr>
      <tr><td><span class="gt-rk">04</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/twobirdsfly/Hentai-Park"><span class="gt-owner">twobirdsfly/</span><strong>Hentai-Park</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-hentai-park">跨平台成人内容聚合阅读播放客户端 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+10,070</span><span class="gt-gain-pct">46.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:51%"></span></div></td><td class="gt-num gt-total">21,680</td></tr>
      <tr><td><span class="gt-rk">05</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Ray-lea/Argus"><span class="gt-owner">Ray-lea/</span><strong>Argus</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Rust · 首次上榜</div></td><td><a class="gt-jump" href="#p-argus">Windows 现代任务管理器，性能排障常用 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="devtools"><i class="gt-dot"></i>开发者工具</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+11,319</span><span class="gt-gain-pct">38.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="devtools" style="width:58%"></span></div></td><td class="gt-num gt-total">29,575</td></tr>
      <tr><td><span class="gt-rk">06</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Leonxlnx/cinetic"><span class="gt-owner">Leonxlnx/</span><strong>cinetic</strong></a><span class="gt-chip is-new">NEW</span><span class="gt-chip is-dual">周/日双榜</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-cinetic">给编码代理用的启动片与动效生成技能 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,287</span><span class="gt-gain-pct">59.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:22%"></span></div></td><td class="gt-num gt-total">7,210</td></tr>
      <tr><td><span class="gt-rk">07</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/mksglu/context-mode"><span class="gt-owner">mksglu/</span><strong>context-mode</strong></a></div><div class="gt-repo-meta">JavaScript · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-context-mode">把工具输出挡在编码代理上下文外的本地插件 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,725</span><span class="gt-gain-pct">10.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:24%"></span></div></td><td class="gt-num gt-total">43,325</td></tr>
      <tr><td><span class="gt-rk">08</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/abhinavxd/libredesk"><span class="gt-owner">abhinavxd/</span><strong>libredesk</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Go · 首次上榜</div></td><td><a class="gt-jump" href="#p-libredesk">单二进制自托管客服台，替代 Zendesk <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,662</span><span class="gt-gain-pct">29.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:8%"></span></div></td><td class="gt-num gt-total">5,626</td></tr>
      <tr><td><span class="gt-rk">09</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/google-gemini/gemini-skills"><span class="gt-owner">google-gemini/</span><strong>gemini-skills</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-gemini-skills">给 Gemini API 与代理用的官方技能库 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,090</span><span class="gt-gain-pct">27.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:11%"></span></div></td><td class="gt-num gt-total">7,478</td></tr>
      <tr><td><span class="gt-rk">10</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/magnitudedev/magnitude"><span class="gt-owner">magnitudedev/</span><strong>magnitude</strong></a></div><div class="gt-repo-meta">Rust · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-magnitude">把大模型铺到 GPU/内存/SSD 的本地推理引擎 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,510</span><span class="gt-gain-pct">19.2%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:23%"></span></div></td><td class="gt-num gt-total">23,466</td></tr>
      <tr><td><span class="gt-rk">11</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/NousResearch/hermes-agent"><span class="gt-owner">NousResearch/</span><strong>hermes-agent</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-hermes-agent">可自进化的终端 AI 代理，跨会话记忆偏好 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,706</span><span class="gt-gain-pct">1.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:19%"></span></div></td><td class="gt-num gt-total">274,933</td></tr>
      <tr><td><span class="gt-rk">12</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/langbot-app/LangBot"><span class="gt-owner">langbot-app/</span><strong>LangBot</strong></a></div><div class="gt-repo-meta">Python · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-langbot">把 AI 代理接入微信飞书等聊天平台的机器人框架 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,952</span><span class="gt-gain-pct">7.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:10%"></span></div></td><td class="gt-num gt-total">26,379</td></tr>
      <tr><td><span class="gt-rk">13</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/shiyu-coder/Kronos"><span class="gt-owner">shiyu-coder/</span><strong>Kronos</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-kronos">面向金融市场 K 线的开源基础模型 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="model-infra"><i class="gt-dot"></i>模型与推理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,507</span><span class="gt-gain-pct">3.0%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="model-infra" style="width:8%"></span></div></td><td class="gt-num gt-total">50,413</td></tr>
      <tr><td><span class="gt-rk">14</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/mattpocock/skills"><span class="gt-owner">mattpocock/</span><strong>skills</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Shell · 首次上榜</div></td><td><a class="gt-jump" href="#p-skills">给编码代理用的可组合工程技能集 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+7,773</span><span class="gt-gain-pct">2.2%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:40%"></span></div></td><td class="gt-num gt-total">353,966</td></tr>
      <tr><td><span class="gt-rk">15</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/stablyai/orca"><span class="gt-owner">stablyai/</span><strong>orca</strong></a></div><div class="gt-repo-meta">TypeScript · 连榜 3 周</div></td><td><a class="gt-jump" href="#p-orca">用自有订阅跨端调度多编码代理的工作台 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+19,558</span><span class="gt-gain-pct">9.8%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:100%"></span></div></td><td class="gt-num gt-total">199,599</td></tr>
    </tbody>
  </table>
</div>

这张表最该盯两处：原榜序与周增量的错位（增量榜首 orca 原榜第 15，原榜第 1 的 Decepticon 增量只排第 4），以及 AI 编程代理 8 席合占 52.6% 新增星；头部集中度没有松动，但增量第二、第三分别被 Windows 工具和成人内容客户端拿走。

## 2. 分类拆解

### 2.1 AI 编程代理（8 个）

这 8 个项目继续围绕编码代理的外围工程：多代理调度（orca）、工程技能（skills、context-mode）、技能与插件分发（plugins、gemini-skills）、聊天入口（LangBot）和新增的短片生成（cinetic）。最值得看的是连榜第三周、增量第一的 stablyai/orca。

<a id="p-orca" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/stablyai/orca">stablyai/orca ↗</a><span class="gt-lang">TypeScript</span><span class="gt-card-streak">连榜 3 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+19,558 ★</span><span class="gt-card-total">总 199,599 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>用自有 Claude Code、Codex 等订阅，跨桌面、手机与远端节点调度多路编码代理的工作台。</div>
    <div><strong>场景：</strong>手头多个长任务要并行推进、电脑要合盖或人离开工位，还想在手机收通知、看 diff 并给代理留行级反馈。</div>
    <div><strong>选型建议：</strong>MIT 协议，覆盖桌面、iOS/Android 与远端节点；和直接开多个终端跑 CLI 比，它赢在能接 Slack/Linear/GitHub 派活、内置 worktree 隔离和行级 diff 审阅，手机上也能收通知和批注，代价是多一层工作台；只跑单代理改小需求时原 CLI 更省配置。</div>
    <div><strong>本周上榜：</strong>连续第 3 周在榜（本周唯一连榜 3 周的项目），单周 +19,558 ★ 居增量第一，占全榜新增星 21.5%，总星 199,599 居全榜第三，原榜只排第 15。</div>
  </div>
</div>

<a id="p-skills" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/mattpocock/skills">mattpocock/skills ↗</a><span class="gt-lang">Shell</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+7,773 ★</span><span class="gt-card-total">总 353,966 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>给编码代理用的可组合工程技能集，直接从作者日常用的 .agents 目录整理而来。</div>
    <div><strong>场景：</strong>想让 Claude Code、Codex、Copilot、Gemini CLI 按固定工程流程做事，又不想被 GSD、BMAD、Spec-Kit 那类全流程框架管住。</div>
    <div><strong>选型建议：</strong>MIT 协议，提供插件版与可编辑文件版（二选一安装，装两套会重复）；和重型流程框架比，它胜在技能小、可改、可组合且不锁模型，输在需要自己按仓库配置 issue 跟踪和工程规则，团队没有统一规范得先补。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 14），单周 +7,773 ★ 居增量第 5，总星 353,966 为全榜第一。</div>
  </div>
</div>

<a id="p-context-mode" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/mksglu/context-mode">mksglu/context-mode ↗</a><span class="gt-lang">JavaScript</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+4,725 ★</span><span class="gt-card-total">总 43,325 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把工具输出留在本机、只把需要的片段回传给编码代理的本地插件。</div>
    <div><strong>场景：</strong>编码代理的上下文总被测试日志、网页抓取结果塞满，想省 token 又不想把数据传到云端。</div>
    <div><strong>选型建议：</strong>本地插件，支持 Claude Code、Codex、OpenCode、Gemini CLI 等 11 种代理；和把工具输出整段塞给模型比，它把完整输出留在本机、按需取片段，README 声称可减少 99% 上下文字节；注意仓库许可是源码可见的非标准条款（GitHub 识别为 NOASSERTION），商用前要确认，短会话收益也有限。</div>
    <div><strong>本周上榜：</strong>连续第 2 周在榜（原榜第 7），单周 +4,725 ★，总星 43,325。</div>
  </div>
</div>

<a id="p-cinetic" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Leonxlnx/cinetic">Leonxlnx/cinetic ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span><span class="gt-chip is-dual">周/日双榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+4,287 ★</span><span class="gt-card-total">总 7,210 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>给编码代理用的启动片与动效生成技能，交付成片和可改的源文件。</div>
    <div><strong>场景：</strong>发版、功能演示或产品更新要一段带配乐和字幕的 1080p60 短片，但不想开 After Effects。</div>
    <div><strong>选型建议：</strong>MIT 协议，以技能形式接入 Claude Code、Codex 等，本地渲染需要 Python 3.10+ 和 ffmpeg；和直接用 Remotion 写代码做动效比，它把脚本、分镜、配乐和导出封成工作流，适合快速出片，输在成片受模板约束，复杂品牌动效仍要手工做。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 6），单周 +4,287 ★，同时进入今日榜（周/日双榜），总星 7,210。</div>
  </div>
</div>

<a id="p-plugins" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/openai/plugins">openai/plugins ↗</a><span class="gt-lang">JavaScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+3,746 ★</span><span class="gt-card-total">总 12,478 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>OpenAI 官方维护的 Codex 插件示例集与默认插件市场清单。</div>
    <div><strong>场景：</strong>想给 Codex 接 Figma、Notion、iOS/macOS/Web 构建、Expo、Netlify、Remotion 等外部能力，或照着示例写自己的插件。</div>
    <div><strong>选型建议：</strong>仓库同时给出插件示例和默认市场路径，适合作为写 Codex 插件的参照；和社区插件市场比，它胜在官方示例贴近 Codex 实际用法，输在覆盖面仍在扩充、不少只是示例而非成品；仓库未声明许可证，二次分发前先确认条款。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 2），单周 +3,746 ★，总星 12,478。</div>
  </div>
</div>

<a id="p-hermes-agent" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/NousResearch/hermes-agent">NousResearch/hermes-agent ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+3,706 ★</span><span class="gt-card-total">总 274,933 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Nous Research 的可自进化终端 AI 代理，跨会话记住偏好并把复杂任务沉淀成可复用技能。</div>
    <div><strong>场景：</strong>想在笔记本或服务器上跑一个能记忆、能定时干活、能派子代理的通用代理，并能从手机继续同一段对话。</div>
    <div><strong>选型建议：</strong>提供完整终端界面、多模型接入和 Telegram/Discord/Slack/WhatsApp 网关；和专用编码代理比，它覆盖面更广，赢在记忆与定时自动化，输在编码任务上未必比 Claude Code/Codex 原生强；README 写 MIT，但 GitHub 许可识别为 NOASSERTION，企业采用前需核对。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 11），单周 +3,706 ★，总星 274,933 居全榜第二，周增只占 1.3%，属大存量、大基数。</div>
  </div>
</div>

<a id="p-gemini-skills" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/google-gemini/gemini-skills">google-gemini/gemini-skills ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+2,090 ★</span><span class="gt-card-total">总 7,478 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Google 官方给 Gemini API、SDK 与模型/代理交互准备的技能库。</div>
    <div><strong>场景：</strong>让编码代理按最新的 Gemini API 写法生成代码，而不是靠训练时学到的旧知识。</div>
    <div><strong>选型建议：</strong>Apache-2.0，官方技能可直接装进代理；和让模型凭训练知识自由写 Gemini 代码比，README 的评测称加装后正确率 87%（Gemini 3 Flash）和 96%（Gemini 3.1 Pro）；重度用 Gemini API 的团队值得装，不用 Gemini 的栈用不上。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 9），单周 +2,090 ★，总星 7,478。</div>
  </div>
</div>

<a id="p-langbot" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/langbot-app/LangBot">langbot-app/LangBot ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+1,952 ★</span><span class="gt-card-total">总 26,379 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把 AI 代理接入微信、企微、飞书、钉钉、QQ、Discord、Slack、Telegram 等聊天平台的机器人框架。</div>
    <div><strong>场景：</strong>团队想在现有聊天软件里用工作流或知识库机器人答疑、做社区管理、发定时提醒。</div>
    <div><strong>选型建议：</strong>Apache-2.0，可自托管也可用云服务，能接 Dify、n8n、Coze 等已有编排；和逐个平台写机器人比，它赢在多平台适配与可视化工作流，输在平台接口变动时需跟版本升级；只做一个平台的轻量机器人，直接官方 SDK 更省。</div>
    <div><strong>本周上榜：</strong>连续第 2 周在榜（原榜第 12），单周 +1,952 ★，总星 26,379。</div>
  </div>
</div>

### 2.2 开发者工具（1 个）

本期只有 1 个 Windows 系统工具，但增量高达 +11,319 ★，是全榜增量第二。

<a id="p-argus" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="devtools">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Ray-lea/Argus">Ray-lea/Argus ↗</a><span class="gt-lang">Rust</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="devtools">+11,319 ★</span><span class="gt-card-total">总 29,575 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向 Windows 10/11 的现代任务管理器，替代系统任务管理器看进程、性能、端口与文件占用。</div>
    <div><strong>场景：</strong>进程卡死、CPU 温度/功耗/磁盘 SMART 排查、按端口找连接、拖文件查占用进程，或让本机 AI 客户端只读查询进程与性能。</div>
    <div><strong>选型建议：</strong>AGPL-3.0，原生 Rust 界面，支持 x64/ARM64，内含默认关闭的只读 AI 查询接口；和系统任务管理器比，多了 30 天资源历史、文件占用/端口/句柄检查和更高刷新率，代价是只支持 Windows，非 Windows 用内置工具或 Process Explorer 更合适。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 5），单周 +11,319 ★ 居增量第二，总星 29,575。</div>
  </div>
</div>

### 2.3 安全（1 个）

本周唯一的安全项目连续第二周在榜并升至原榜第一，自托管红队代理的热度没有退。

<a id="p-decepticon" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/BitterSecurity/Decepticon">BitterSecurity/Decepticon ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+9,491 ★</span><span class="gt-card-total">总 21,203 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>给安全团队自托管部署的红队自主渗透测试与漏洞验证代理。</div>
    <div><strong>场景：</strong>需要让代理按目标自主完成侦察、漏洞验证或红队演练，并且能控制在自己的环境里运行。</div>
    <div><strong>选型建议：</strong>Apache-2.0，可自托管；和人工渗透测试比，它赢在可自动跑重复性侦察与漏洞验证，输在仍要人设范围、审结果并承担误报与合规风险；别在生产环境给未经限制的外网授权。</div>
    <div><strong>本周上榜：</strong>连续第 2 周在榜并升至原榜第 1，单周 +9,491 ★ 居增量第四，总星 21,203。</div>
  </div>
</div>

### 2.4 模型与推理（2 个）

本地推理引擎 magnitude 连榜第二周，新上榜的 Kronos 把基础模型用到了金融 K 线。

<a id="p-magnitude" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/magnitudedev/magnitude">magnitudedev/magnitude ↗</a><span class="gt-lang">Rust</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+4,510 ★</span><span class="gt-card-total">总 23,466 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把大模型分布到 GPU、内存与 SSD 上、让普通 Mac/PC 也能跑的开源本地推理引擎。</div>
    <div><strong>场景：</strong>显存装不下想要的 MoE 模型，想在 Apple Silicon、NVIDIA、AMD、Intel 或仅有 CPU 的机器上本地跑，并一键接给已有编码代理。</div>
    <div><strong>选型建议：</strong>Apache-2.0，提供桌面安装包、命令行与 Docker，支持多个编码代理并发；和 llama.cpp/Ollama 比，它的卖点是按硬件优化并跨 GPU、内存、SSD 放模型，适合大 MoE 在普通机器上跑；日常只跑小模型的话，既有推理栈生态更成熟。</div>
    <div><strong>本周上榜：</strong>连续第 2 周在榜（原榜第 10），单周 +4,510 ★，总星 23,466。</div>
  </div>
</div>

<a id="p-kronos" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="model-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/shiyu-coder/Kronos">shiyu-coder/Kronos ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="model-infra">+1,507 ★</span><span class="gt-card-total">总 50,413 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向金融市场 K 线序列的开源基础模型。</div>
    <div><strong>场景：</strong>量化研究、金融时序预测想在一个专门训练的模型上做微调或基准对比，而不是用通用时序模型。</div>
    <div><strong>选型建议：</strong>MIT 协议，提供多种参数规模的预训练模型与微调脚本；和通用时序基础模型比，它针对金融 K 线的高噪声和多变量 OHLCV 做专门训练，赢在领域贴合，输在不能当通用预测模型用，实盘前必须自己回测。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 13），单周 +1,507 ★，总星 50,413。</div>
  </div>
</div>

### 2.5 学习与资源（1 个）

本周的收藏型资源是 Claude Code 最佳实践，在 7.4 万总星的大基数背景下首次进榜。

<a id="p-claude-code-best-practice" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="learning">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/shanraisshan/claude-code-best-practice">shanraisshan/claude-code-best-practice ↗</a><span class="gt-lang">HTML</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="learning">+4,495 ★</span><span class="gt-card-total">总 74,503 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Claude Code 实战最佳实践与 agents、commands、skills 示例集合。</div>
    <div><strong>场景：</strong>已经在用 Claude Code，想系统了解子代理、命令、技能、hooks、MCP、记忆与上下文管理的用法和踩坑。</div>
    <div><strong>选型建议：</strong>MIT 协议，偏文档与示例的收藏型仓库；和零散博客比，它把常用配置与工作方式集中起来，适合团队做内部规范参考，但它不是开箱即用的产品，读完仍要按自家仓库落地；不用 Claude Code 的团队参考价值有限。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 3），单周 +4,495 ★，总星 74,503。</div>
  </div>
</div>

### 2.6 其他（2 个）

这两个项目不算开发者工具，一个是增量第三的成人内容客户端，一个是单周 +1,662 ★ 的自托管客服台；按固定词表归入「其他」。

<a id="p-hentai-park" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/twobirdsfly/Hentai-Park">twobirdsfly/Hentai-Park ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+10,070 ★</span><span class="gt-card-total">总 21,680 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>跨平台成人内容聚合客户端，覆盖图集、视频、音声、小说与游戏资源的搜索、阅读、播放与收藏。</div>
    <div><strong>场景：</strong>成年用户在 Android、Windows、iOS 等设备上想统一检索多个第三方成人站点、离线下载与追更。</div>
    <div><strong>选型建议：</strong>AGPL-3.0，目前唯一推荐日常使用的是 Android 手机版，其他端仍在原型验证，各端不自动同步；它不托管内容、依赖第三方站点与插件，使用前自行判断合规与安全，不适合有企业合规要求的设备安装。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 4），单周 +10,070 ★ 居增量第三，总星 21,680。</div>
  </div>
</div>

<a id="p-libredesk" style="scroll-margin-top:96px"></a>
<div class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/abhinavxd/libredesk">abhinavxd/libredesk ↗</a><span class="gt-lang">Go</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+1,662 ★</span><span class="gt-card-total">总 5,626 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>开源可自托管的客服工单台，单二进制部署，定位为 Intercom、Zendesk、Chatwoot 的轻量替代。</div>
    <div><strong>场景：</strong>小团队想用邮箱、在线聊天与 WhatsApp 统一收客户消息，自带知识库、SLA、宏和 AI 助手，又不想买 SaaS。</div>
    <div><strong>选型建议：</strong>AGPL-3.0，单二进制部署，支持 SSO 与 webhook，也有 Railway 一键部署；和 Zendesk/Intercom 比，赢在自托管与成本可控，输在第三方集成生态和成熟度，需要自己运维升级；只需要邮件工单的话可以看更轻量的开源方案。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 8），单周 +1,662 ★，总星 5,626。</div>
  </div>
</div>

## 3. 热度结构

{{< fig "diagrams/02-rank.svg" "按本周新增 ★ 降序排列的 15 个项目；柱长取单周增量、颜色为赛道，stablyai/orca 以 +19,558 ★ 居首，Ray-lea/Argus 与 twobirdsfly/Hentai-Park 紧随其后。" >}}

{{< fig "diagrams/03-scatter.svg" "横轴为总 ★（对数刻度）、纵轴为本周 +★，四象限标出存量老牌与高弹性新秀；悬停任意圆点可看项目名与两个数字。" >}}

靠存量的是总星榜头部：第一的 mattpocock/skills 有 353,966 ★，本周 +7,773 ★ 只占 2.2%；第二的 NousResearch/hermes-agent 有 274,933 ★，周增 1.3%；第三的 stablyai/orca 199,599 ★，周增 9.8%。靠增量的是中小体量项目：twobirdsfly/Hentai-Park 以 21,680 总星拿到 +10,070 ★（46.4%），Ray-lea/Argus 29,575 总星 +11,319 ★（38.3%），Leonxlnx/cinetic 7,210 总星 +4,287 ★（59.5%）。

异常点是两个 10 月新建的小体量仓库：Argus（2026-10-12 创建）和 Hentai-Park（2026-10-11 创建）一周分别吸走 11,319 和 10,070 颗星，体量不到 3 万却同时挤进增量前三。

## 4. 趋势判断

{{< fig "diagrams/04-trend.svg" "柱形为 W47–W52 每周上榜项目的新增 ★ 总和，折线为新上榜项目占比；W52 合计 90,891 ★、新面孔 66.7%，低于 W51 的 96,465 ★ / 84.2%。" >}}

1. **AI 编程代理继续占半壁。** 8 席、+47,837 ★（52.6%），与 W51 的 8 席 / 52.3% 基本持平，席位和增量占比都稳在第一。
2. **大盘回落但换血仍快。** 周增合计 90,891 ★（环比 -5.8%），10 席新面孔占 66.7%，仅 5 席连榜，其中 orca 已连榜 3 周并拿下 +19,558 ★。
3. **非 AI 桌面与工具在抢增量。** Argus（+11,319 ★）与 Hentai-Park（+10,070 ★）合计 +21,389 ★，占全榜 23.5%；日榜仅 cinetic 与周榜重合，热度集中在周初。

## 5. 值得这周动手试的 3 个

- **stablyai/orca**：装桌面端或手机端约 10 分钟，接入自有 Claude Code/Codex 订阅，在一个 worktree 里派个修 bug 任务；能立刻看到多代理并行、手机收通知与行级 diff 审阅。最可能卡在模型额度和远端节点配置，第一次先只连本机。
- **Ray-lea/Argus**：Windows 10/11 下载安装包约 2 分钟，可替换系统任务管理器并按 Ctrl+Shift+Esc 唤起；能立刻看到 30 天资源历史、按端口/文件占用查进程。最可能卡在 CPU 温度等读数需要开启内核传感器或管理员权限。
- **mksglu/context-mode**：在 Claude Code/Codex/OpenCode 等代理里装插件约 5 分钟，跑一次长日志或网页抓取任务；装完能立刻看到上下文里只回传需要的片段。最可能卡在许可条款（NOASSERTION）需要先确认，以及首次本地索引的等待。

## 6. 与上周对比

<div class="gt-table-wrap">
  <table class="gt-table gt-table-cmp">
    <thead>
      <tr><th>对比项</th><th class="gt-num">本周（W52）</th><th class="gt-num">上周（W51）</th><th class="gt-num">环比变化</th></tr>
    </thead>
    <tbody>
      <tr><td>上榜项目数</td><td class="gt-num"><strong>15</strong></td><td class="gt-num">19</td><td class="gt-num gt-delta">-4 席</td></tr>
      <tr><td>新上榜席位</td><td class="gt-num"><strong>10（66.7%）</strong></td><td class="gt-num">16（84.2%）</td><td class="gt-num gt-delta">5 席留榜</td></tr>
      <tr><td>周内新增 ★ 合计</td><td class="gt-num"><strong>+90,891</strong></td><td class="gt-num">+96,465</td><td class="gt-num gt-delta">-5,574 (-5.8%)</td></tr>
      <tr><td>最大单类赛道</td><td class="gt-num"><strong>AI 编程代理（8 个 / 52.6%）</strong></td><td class="gt-num">AI 编程代理（8 个 / 52.3%）</td><td class="gt-num gt-delta">增量占比 +0.3pp</td></tr>
    </tbody>
  </table>
</div>

- 连续在榜：stablyai/orca（连榜 3 周），BitterSecurity/Decepticon、mksglu/context-mode、magnitudedev/magnitude、langbot-app/LangBot（各连榜 2 周）。
- 掉榜：W51 的 19 席中有 14 席本周未再出现，包括上周增量前五里的 Niko1221/Strata、hindsightai/hindsight 与 tt-a1i/archify；magnitudedev/magnitude 仍在榜但从第 1 降至第 10。

## 附：分类口径

按项目实际用途归入 AI 编程代理、模型与推理、开发者工具、前端与设计、数据与基础设施、安全、学习与资源、其他八类，不按语言或公司划分。本期归入「其他」的是 twobirdsfly/Hentai-Park（成人内容客户端）和 abhinavxd/libredesk（客服工单台）。
