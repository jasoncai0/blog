---
title: "GitHub 周趋势 2026-W52：全榜换血，工具抢跑增量"
date: "2026-12-24T13:43:38+08:00"
summary: "本周 14 席里有 13 席首次上榜（92.9%），总增 +62,273 ★；Rust 任务管理器 Ray-lea/Argus 以 +11,651 ★ 居增量榜首，编码代理技能 Leonxlnx/cinetic 以 +9,219 ★ 排原榜第一。"
description: "GitHub Trending 周榜 2026-W52 复盘：14 个项目周增合计 62,273 ★（环比 -35.4%），13 席为新面孔，仅 BitterSecurity/Decepticon 留榜。AI 编程代理占 5 席（40.7%），开发者工具凭借 Ray-lea/Argus 与 reverse-api-engineer 合占 23.1%。"
tags: ["github-trending"]
slug: "github-trending-2026-w52"
---

> 口径：GitHub Trending `since=weekly`，抓取于 2026-12-24 13:42（Asia/Shanghai），共 14 个项目；星数为榜单显示值，与仓库实时值可能差几十。分类词表见文末。

<div class="gt-kpis">
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>本周上榜席位</span><i class="gt-dot"></i></div><div class="gt-kpi-val">14 席</div><div class="gt-kpi-sub">较上周 19 席变化 -5 席 · 1 席连榜</div></div>
  <div class="gt-kpi" data-cat="other"><div class="gt-kpi-head"><span>周内新增 ★ 合计</span><i class="gt-dot"></i></div><div class="gt-kpi-val">+62,273</div><div class="gt-kpi-sub">较上周 96,465 环比 -35.4%</div></div>
  <div class="gt-kpi" data-cat="ai-coding"><div class="gt-kpi-head"><span>头号主导赛道</span><i class="gt-dot"></i></div><div class="gt-kpi-val">AI 编程代理 · 40.7%</div><div class="gt-kpi-sub">5 个项目合计 +25,354 ★</div></div>
  <div class="gt-kpi" data-cat="frontend"><div class="gt-kpi-head"><span>单周增量榜首</span><i class="gt-dot"></i></div><div class="gt-kpi-val">Argus</div><div class="gt-kpi-sub">+11,651 ★ 领跑 · 新面孔 13 席 (92.9%)</div></div>
</div>

本周榜单几乎全员换血。14 个上榜项目里有 13 个首次出现（92.9%），上周 W51 的 19 个项目只留下 BitterSecurity/Decepticon 1 席。全榜周内新增合计 +62,273 ★，比 W51 的 +96,465 ★ 回落 35.4%，退回到 W50（+62,697 ★）的规模水平。

主线仍是 AI 编程代理与开发工具的分化竞争。AI 编程代理占 5 席、贡献 +25,354 ★（40.7%），但席位与增量占比都较上周（8 席 / 52.3%）回落；单周增量榜第一被只排原榜第 8 的 Windows 任务管理器 Ray-lea/Argus（+11,651 ★）拿走，编码代理动效技能 Leonxlnx/cinetic 以 +9,219 ★ 排原榜第一与增量第二。

原榜顺序和周增量继续明显错位：原榜第 14 的 mattpocock/skills 拿到 +7,195 ★（增量第 3），而原榜第 4 的 deepseek-ai/3FS 周增仅 +1,847 ★ 排最末。日榜与周榜只有 kalil0321/reverse-api-engineer 1 个交集，说明多数项目的周内增量集中在前半周完成。语言分布为 Python 7 个、Rust 2 个，TypeScript、JavaScript、HTML、C++、Shell 各 1 个。

## 1. 本周全貌

{{< fig "diagrams/01-category.svg" "本周 14 个项目按类别分布；顶条按项目席位数切分，下方白卡列示各赛道周增 ★ 贡献。" >}}

<div class="gt-table-wrap">
  <table class="gt-table">
    <thead>
      <tr><th>#</th><th>项目 / 语言</th><th>一句话定位</th><th>类别</th><th class="gt-num">本周 +★</th><th class="gt-num">总 ★</th></tr>
    </thead>
    <tbody>
      <tr><td><span class="gt-rk is-top" data-cat="ai-coding">1</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Leonxlnx/cinetic"><span class="gt-owner">Leonxlnx/</span><strong>cinetic</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">TypeScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-cinetic">给编码代理用的启动片与动效生成技能 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+9,219</span><span class="gt-gain-pct">78.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:79%"></span></div></td><td class="gt-num gt-total">11,800</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="ai-coding">2</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/openai/plugins"><span class="gt-owner">openai/</span><strong>plugins</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">JavaScript · 首次上榜</div></td><td><a class="gt-jump" href="#p-plugins">给 Codex 用的插件示例与默认市场清单 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,459</span><span class="gt-gain-pct">26.7%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:30%"></span></div></td><td class="gt-num gt-total">12,974</td></tr>
      <tr><td><span class="gt-rk is-top" data-cat="learning">3</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/shanraisshan/claude-code-best-practice"><span class="gt-owner">shanraisshan/</span><strong>claude-code-best-practice</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">HTML · 首次上榜</div></td><td><a class="gt-jump" href="#p-claude-code-best-practice">Claude Code 实战最佳实践与技能示例 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="learning"><i class="gt-dot"></i>学习与资源</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+4,733</span><span class="gt-gain-pct">6.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="learning" style="width:41%"></span></div></td><td class="gt-num gt-total">75,504</td></tr>
      <tr><td><span class="gt-rk">04</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/deepseek-ai/3FS"><span class="gt-owner">deepseek-ai/</span><strong>3FS</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">C++ · 首次上榜</div></td><td><a class="gt-jump" href="#p-3fs">面向 AI 训练与推理的高性能分布式文件系统 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="data-infra"><i class="gt-dot"></i>数据与基础设施</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,847</span><span class="gt-gain-pct">14.7%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="data-infra" style="width:16%"></span></div></td><td class="gt-num gt-total">12,596</td></tr>
      <tr><td><span class="gt-rk">05</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/fastrepl/anarlog"><span class="gt-owner">fastrepl/</span><strong>anarlog</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Rust · 首次上榜</div></td><td><a class="gt-jump" href="#p-anarlog">本地优先的开源 AI 会议纪要桌面应用 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+3,416</span><span class="gt-gain-pct">24.7%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:29%"></span></div></td><td class="gt-num gt-total">13,847</td></tr>
      <tr><td><span class="gt-rk">06</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/google-gemini/gemini-skills"><span class="gt-owner">google-gemini/</span><strong>gemini-skills</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-gemini-skills">给 Gemini API 与代理用的官方技能库 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,498</span><span class="gt-gain-pct">31.5%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:21%"></span></div></td><td class="gt-num gt-total">7,923</td></tr>
      <tr><td><span class="gt-rk">07</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/BitterSecurity/Decepticon"><span class="gt-owner">BitterSecurity/</span><strong>Decepticon</strong></a></div><div class="gt-repo-meta">Python · 连榜 2 周</div></td><td><a class="gt-jump" href="#p-decepticon">给安全团队自托管的红队自主渗透测试代理 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="security"><i class="gt-dot"></i>安全</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+5,794</span><span class="gt-gain-pct">24.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="security" style="width:50%"></span></div></td><td class="gt-num gt-total">23,264</td></tr>
      <tr><td><span class="gt-rk">08</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/Ray-lea/Argus"><span class="gt-owner">Ray-lea/</span><strong>Argus</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Rust · 首次上榜</div></td><td><a class="gt-jump" href="#p-argus">Windows 现代任务管理器，性能排障常用 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="devtools"><i class="gt-dot"></i>开发者工具</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+11,651</span><span class="gt-gain-pct">33.3%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="devtools" style="width:100%"></span></div></td><td class="gt-num gt-total">34,993</td></tr>
      <tr><td><span class="gt-rk">09</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/kalil0321/reverse-api-engineer"><span class="gt-owner">kalil0321/</span><strong>reverse-api-engineer</strong></a><span class="gt-chip is-new">NEW</span><span class="gt-chip is-dual">周/日双榜</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-reverse-api-engineer">抓包逆向网站接口并生成强类型客户端 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="devtools"><i class="gt-dot"></i>开发者工具</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,748</span><span class="gt-gain-pct">30.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="devtools" style="width:24%"></span></div></td><td class="gt-num gt-total">8,892</td></tr>
      <tr><td><span class="gt-rk">10</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/commaai/openpilot"><span class="gt-owner">commaai/</span><strong>openpilot</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-openpilot">开源辅助驾驶系统，支持 325+ 款车型 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+1,937</span><span class="gt-gain-pct">2.9%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:17%"></span></div></td><td class="gt-num gt-total">66,678</td></tr>
      <tr><td><span class="gt-rk">11</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/HKUDS/Vibe-Trading"><span class="gt-owner">HKUDS/</span><strong>Vibe-Trading</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-vibe-trading">面向个人投资者的多代理量化回测与交易助手 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="other"><i class="gt-dot"></i>其他</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,785</span><span class="gt-gain-pct">6.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="other" style="width:24%"></span></div></td><td class="gt-num gt-total">43,208</td></tr>
      <tr><td><span class="gt-rk">12</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/sickn33/agentic-awesome-skills"><span class="gt-owner">sickn33/</span><strong>agentic-awesome-skills</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-agentic-awesome-skills">3925+ 可安装编码代理技能与本地目录 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,983</span><span class="gt-gain-pct">5.4%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:26%"></span></div></td><td class="gt-num gt-total">54,749</td></tr>
      <tr><td><span class="gt-rk">13</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/0x4m4/hexstrike-ai"><span class="gt-owner">0x4m4/</span><strong>hexstrike-ai</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Python · 首次上榜</div></td><td><a class="gt-jump" href="#p-hexstrike-ai">集成 150+ 渗透工具的安全代理 MCP 服务 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="security"><i class="gt-dot"></i>安全</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+2,008</span><span class="gt-gain-pct">12.1%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="security" style="width:17%"></span></div></td><td class="gt-num gt-total">16,590</td></tr>
      <tr><td><span class="gt-rk">14</span></td><td><div class="gt-repo-line"><a class="gt-repo-link" href="https://github.com/mattpocock/skills"><span class="gt-owner">mattpocock/</span><strong>skills</strong></a><span class="gt-chip is-new">NEW</span></div><div class="gt-repo-meta">Shell · 首次上榜</div></td><td><a class="gt-jump" href="#p-skills">给编码代理用的可组合工程技能集 <span class="gt-arr">↓</span></a></td><td><span class="gt-cat" data-cat="ai-coding"><i class="gt-dot"></i>AI 编程代理</span></td><td class="gt-num"><div class="gt-gain-row"><span class="gt-gain-val">+7,195</span><span class="gt-gain-pct">2.0%</span></div><div class="gt-bar-track"><span class="gt-bar-fill" data-cat="ai-coding" style="width:62%"></span></div></td><td class="gt-num gt-total">356,391</td></tr>
    </tbody>
  </table>
</div>

这张表最该看两处错位：增量第一的 Ray-lea/Argus 在原榜只排第 8，原榜第 14 的 mattpocock/skills 却拿着 356,391 总星与 +7,195 周增挤进增量前三；同时 AI 编程代理虽然仍是最大赛道（5 席、40.7%），但开发者工具仅凭 2 席就切走了 23.1% 的新增星。

## 2. 分类拆解

### 2.1 AI 编程代理（5 个）

这 5 个项目全围绕编码代理的技能生态与外围扩展：插件市场（plugins）、工程技能集（skills、agentic-awesome-skills）、官方 API 技能（gemini-skills）与短片生成技能（cinetic）。最值得看的是首次上榜即排原榜第 1、周增 +9,219 ★ 的 Leonxlnx/cinetic。

<div id="p-cinetic" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Leonxlnx/cinetic">Leonxlnx/cinetic ↗</a><span class="gt-lang">TypeScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+9,219 ★</span><span class="gt-card-total">总 11,800 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>给编码代理用的发布短片与动效生成技能，交付 1080p60 成片及可继续修改的源文件。</div>
    <div><strong>场景：</strong>产品发版、功能演示或更新说明需要一段带配乐和字幕的短片，但手头没有动效设计人力。</div>
    <div><strong>选型建议：</strong>MIT 协议，本地渲染需 Python 3.10+ 与 <code>ffmpeg</code>（含 <code>libx264</code>、<code>ffprobe</code>）。和自己写 Remotion 代码比，它把脚本、分镜、配乐和导出串成技能工作流，出片更快；缺点是视觉风格受既有镜头模板约束，品牌定制大片仍要手工做。</div>
    <div><strong>本周上榜：</strong>本周首次上榜即排原榜第 1，单周 +9,219 ★ 居增量榜第 2，总星 11,800 中本周增量占 78.1%。</div>
  </div>
</div>

<div id="p-skills" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/mattpocock/skills">mattpocock/skills ↗</a><span class="gt-lang">Shell</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+7,195 ★</span><span class="gt-card-total">总 356,391 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>直接从作者日常 <code>.agents</code> 目录整理出的可组合工程技能集，覆盖问题分诊、计划与落地流程。</div>
    <div><strong>场景：</strong>已经在用 Claude Code、Codex、Copilot 或 Gemini CLI，想补齐工程约束但不想被重型流程框架接管控制权。</div>
    <div><strong>选型建议：</strong>MIT 协议，支持插件自动更新或用 <code>skills.sh</code> 复制可编辑文件（二选一，混装会重复触发），每个仓库需运行一次 <code>/setup-matt-pocock-skills</code> 绑定工单与目录规则。和 GSD、BMAD、Spec-Kit 比，它赢在轻量可改、不锁模型，代价是团队约定要自己配好。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 14），单周 +7,195 ★ 居增量第 3，总星 356,391 为全榜第一。</div>
  </div>
</div>

<div id="p-plugins" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/openai/plugins">openai/plugins ↗</a><span class="gt-lang">JavaScript</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+3,459 ★</span><span class="gt-card-total">总 12,974 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>OpenAI 官方维护的 Codex 插件示例集与默认市场清单，覆盖外部工具接入与构建工作流。</div>
    <div><strong>场景：</strong>想给 Codex 接 Figma、Notion、Expo、Netlify、Remotion 或 iOS/macOS/Web 构建能力，或照着官方清单写自己的插件。</div>
    <div><strong>选型建议：</strong>仓库给出 <code>.codex-plugin/plugin.json</code> 清单和 <code>marketplace.json</code> 索引结构。和社区零散插件比，它胜在字段与官方默认市场对齐，输在不少条目仍偏示范样本而非即用成品，且 GitHub 元数据未声明许可证，商用二次分发前须先核对授权。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 2），单周 +3,459 ★ 居增量第 6，总星 12,974（周增占 26.7%）。</div>
  </div>
</div>

<div id="p-agentic-awesome-skills" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/sickn33/agentic-awesome-skills">sickn33/agentic-awesome-skills ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+2,983 ★</span><span class="gt-card-total">总 54,749 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>汇总 3,925+ 个可安装 <code>SKILL.md</code> 技能包，并配套 AAS Core 本地目录检索、方案预览与 MCP 服务。</div>
    <div><strong>场景：</strong>在 Codex、Claude Code、Cursor、Gemini CLI 等工具间切换，想按任务检索现成技能或用只读 MCP 查目录。</div>
    <div><strong>选型建议：</strong>原创代码 MIT、原创文档 CC BY 4.0，导入的第三方技能按各自条款约束；本地跑 AAS Core 需按 GitHub Release 检出，<code>aas_core</code> 已停止发布到 npm。和 mattpocock/skills 比，它赢在技能数量大、带目录检索与 MCP，输在社区技能质量参差且应用/回滚仍标为实验态。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 12），单周 +2,983 ★ 居增量第 8，总星 54,749。</div>
  </div>
</div>

<div id="p-gemini-skills" class="gt-card" data-cat="ai-coding">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/google-gemini/gemini-skills">google-gemini/gemini-skills ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="ai-coding">+2,498 ★</span><span class="gt-card-total">总 7,923 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>Google 官方给 Gemini API、Python/TypeScript SDK 与 CLI 互动维护的代理技能库。</div>
    <div><strong>场景：</strong>让编码代理调用新版 Gemini Interactions、Decisions、Nano Banana 3、Lyria 4 或 Embedding 接口时少写过时代码。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，开箱接入常见编码代理。和让模型仅凭预训练记忆写调用代码比，README 披露的评测将正确率提到 87%（Gemini 3 Flash）和 96%（Gemini 3.1 Pro）；缺点是强绑定 Gemini 生态，不用 Gemini API 的团队没有收益。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 6），单周 +2,498 ★，总星 7,923（周增占 31.5%）。</div>
  </div>
</div>

### 2.2 开发者工具（2 个）

开发者工具只有 2 个项目，却拿下全榜 23.1% 的新增星：Windows 任务管理器 Ray-lea/Argus 拿走本周增量第 1，抓包生成客户端的 reverse-api-engineer 是本期唯一的周/日双榜项目。

<div id="p-argus" class="gt-card" data-cat="devtools">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/Ray-lea/Argus">Ray-lea/Argus ↗</a><span class="gt-lang">Rust</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="devtools">+11,651 ★</span><span class="gt-card-total">总 34,993 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向 Windows 10/11 的现代任务管理器，直接查看进程、性能曲线、端口连接、文件占用与硬件读数。</div>
    <div><strong>场景：</strong>排查 Windows 卡顿、拖入文件查谁占着句柄、按端口定位进程连接，或回看过去 30 天的系统资源峰值。</div>
    <div><strong>选型建议：</strong>AGPL-3.0 协议，要求 Windows 10 22H2 以上（x64/ARM64）和 DirectX 11，内建默认关闭的只读 MCP 查询接口。和系统自带任务管理器比，冷启动 739 ms 对 2970 ms、保留 30 天历史且能查文件占用与 SMART；代价是只支持 Windows，macOS/Linux 用不了。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 8），单周 +11,651 ★ 拿下增量榜第 1，占全榜总增量的 18.7%。</div>
  </div>
</div>

<div id="p-reverse-api-engineer" class="gt-card" data-cat="devtools">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/kalil0321/reverse-api-engineer">kalil0321/reverse-api-engineer ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span><span class="gt-chip is-dual">周/日双榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="devtools">+2,748 ★</span><span class="gt-card-total">总 8,892 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>捕获浏览器网络请求并生成 Python、TypeScript、Go、Java 等 10 种语言的强类型 API 客户端。</div>
    <div><strong>场景：</strong>目标网站没有公开文档或 SDK，想通过人工浏览或让代理驱动浏览器抓包，直接产出一套可调的请求客户端。</div>
    <div><strong>选型建议：</strong>MIT 协议，不支持 Intel Mac 与 32 位 Windows，需 Linux、Apple Silicon Mac 或 64 位 Windows；代理模式依赖 Node.js 的 Playwright/Chrome DevTools MCP 或 <code>agent-browser</code> CLI。和手扒 DevTools 复制 cURL 比，省去手工整理参数和类型定义，但遇到强反爬或加密载荷时仍得人工介入。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 9），单周 +2,748 ★（占总星 30.9%），也是本期唯一同时进入日榜（#17，今日 +851）的项目。</div>
  </div>
</div>

### 2.3 数据与基础设施（1 个）

本期基础设施赛道仅 DeepSeek 开源的分布式文件系统 3FS 上榜，vnext 分支加入纠删码与 KVCache 客户端后重回周榜。

<div id="p-3fs" class="gt-card" data-cat="data-infra">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/deepseek-ai/3FS">deepseek-ai/3FS ↗</a><span class="gt-lang">C++</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="data-infra">+1,847 ★</span><span class="gt-card-total">总 12,596 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向 AI 训练与推理负载的开源高性能分布式文件系统，兼顾高吞吐读取、并行检查点与 KVCache 存储。</div>
    <div><strong>场景：</strong>多机多卡训练集群做随机样本读取、大模型并行保存 checkpoint，或用高速 SSD 集群分担推理 KVCache 容量压力。</div>
    <div><strong>选型建议：</strong>MIT 协议，依赖 NVMe SSD 与 RDMA 网络环境；<code>vnext</code> 分支新增纠删码（EC）与独立 KVCache 客户端。和 CephFS、Lustre 等通用分布式存储比，它针对训练随机读、写爆检查点与 KVCache 访问路径优化，但对集群硬件和运维要求高，单机或中小团队部署过重。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 4），单周 +1,847 ★，总星 12,596（周增占 14.7%）。</div>
  </div>
</div>

### 2.4 安全（2 个）

安全赛道的两席都聚焦在“AI 代理接管渗透测试”：Decepticon 连续第二周在榜，新进榜的 hexstrike-ai 则把 150+ 安全工具包装成 MCP 服务。

<div id="p-decepticon" class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/BitterSecurity/Decepticon">BitterSecurity/Decepticon ↗</a><span class="gt-lang">Python</span><span class="gt-card-streak">连榜 2 周</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+5,794 ★</span><span class="gt-card-total">总 23,264 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>供安全团队自托管部署的红队自主渗透测试代理，自动执行侦察与漏洞验证。</div>
    <div><strong>场景：</strong>需要在可控内网或授权靶场里跑重复性信息收集、漏洞复核与红队演练，并保留终端操作链路。</div>
    <div><strong>选型建议：</strong>Apache-2.0 协议，当前开源安装形态是终端 CLI 加 Docker Compose v2 栈（桌面端和移动端尚未正式发布）。和 0x4m4/hexstrike-ai 比，它提供开箱的整套自主测试流程与容器编排，缺点是迭代跨度大、桌面入口未开放，严禁在未设授权边界的生产环境直连外网目标。</div>
    <div><strong>本周上榜：</strong>连续第 2 周在榜（全榜唯一连榜项目，原榜第 7），单周 +5,794 ★ 居增量第 4，总星 23,264。</div>
  </div>
</div>

<div id="p-hexstrike-ai" class="gt-card" data-cat="security">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/0x4m4/hexstrike-ai">0x4m4/hexstrike-ai ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="security">+2,008 ★</span><span class="gt-card-total">总 16,590 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>把 150+ 款常见渗透与安全检测工具封装成 MCP 服务，让 Claude Desktop、Cursor 等代理直接调用。</div>
    <div><strong>场景：</strong>安全工程师想在自己常用的编码代理或桌面客户端里，通过对话驱动网络扫描、漏洞探测与赏金辅助流程。</div>
    <div><strong>选型建议：</strong>MIT 协议，支持 Claude Desktop、Cursor、Roo Code、VS Code Copilot 等 MCP 客户端。和 BitterSecurity/Decepticon 比，它胜在直接接入现有编辑器的 MCP 生态、工具数量广，输在需要自行在运行机备齐对应安全工具二进制并管控高危命令权限。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 13），单周 +2,008 ★，总星 16,590（周增占 12.1%）。</div>
  </div>
</div>

### 2.5 学习与资源（1 个）

本周唯一的资源向仓库是 Claude Code 最佳实践指南，在 7.55 万总星的大基数下继续稳定吸星。

<div id="p-claude-code-best-practice" class="gt-card" data-cat="learning">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/shanraisshan/claude-code-best-practice">shanraisshan/claude-code-best-practice ↗</a><span class="gt-lang">HTML</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="learning">+4,733 ★</span><span class="gt-card-total">总 75,504 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>系统整理 Claude Code 实战用法的参考手册与配置范例，涵盖子代理、命令、技能、hooks、MCP 与上下文管理。</div>
    <div><strong>场景：</strong>团队已经引入 Claude Code，想统一 <code>CLAUDE.md</code> 规则、权限模式、会话压缩与自动模式配置，少踩交互坑。</div>
    <div><strong>选型建议：</strong>MIT 协议，纯文档与示例仓。和 mattpocock/skills 这类可安装技能包比，它作为百科式手册胜在概念对齐官方文档、索引全，但不是拿来就能自动运行的插件，读完仍需按自己仓库裁剪；不用 Claude Code 的团队可参考的迁移价值有限。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 3），单周 +4,733 ★ 居增量第 5，总星 75,504 为全榜第二。</div>
  </div>
</div>

### 2.6 其他（3 个）

这 3 个项目各有明确的垂直场景：本地会议纪要桌面应用 fastrepl/anarlog、量化研究助手 HKUDS/Vibe-Trading 与辅助驾驶系统 commaai/openpilot，按固定词表归入「其他」。

<div id="p-anarlog" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/fastrepl/anarlog">fastrepl/anarlog ↗</a><span class="gt-lang">Rust</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+3,416 ★</span><span class="gt-card-total">总 13,847 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>本地优先的开源 AI 会议纪要桌面端，不派机器人进会议室，直接录系统音频并本地存 SQLite。</div>
    <div><strong>场景：</strong>远程开会不想让参会方看到“AI 助手已加入”，同时希望转写文本与纪要留在自己电脑里，支持自带模型 API（BYOK）。</div>
    <div><strong>选型建议：</strong>MIT 协议，macOS 15+ 为正式版，Windows/Linux 仍标为 Beta；实时端侧转写要求 Apple Silicon Mac（Intel Mac 需接本地转写服务或外部接口）。和 Granola 等云端闭源纪要工具比，赢在无机器人打扰、数据完全落本地，输在跨端稳定性和团队协作能力还在补齐。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 5），单周 +3,416 ★ 居增量第 7，总星 13,847（周增占 24.7%）。</div>
  </div>
</div>

<div id="p-vibe-trading" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/HKUDS/Vibe-Trading">HKUDS/Vibe-Trading ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+2,785 ★</span><span class="gt-card-total">总 43,208 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>面向个人交易者的多代理量化研究与交易助手，集成了策略回测、模拟盘回放与期权收益对比。</div>
    <div><strong>场景：</strong>用对话方式对比多条策略在共同交易日上的收益差、筛选回测成交原因、做 1x–4x 模拟账户回放或查看期权到期前盈亏。</div>
    <div><strong>选型建议：</strong>MIT 协议，提供 Web 界面与 API/MCP 接口。和自己用通用编码代理从零拼回测脚本比，它内置行情对比、模拟账本和组合视图，省掉搭界面的功夫；但模拟回测与历史收盘验证不能直接等价为实盘收益，实盘对接和风控仍需自行核验。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 11），单周 +2,785 ★，总星 43,208。</div>
  </div>
</div>

<div id="p-openpilot" class="gt-card" data-cat="other">
  <div class="gt-card-head">
    <div class="gt-card-title"><a href="https://github.com/commaai/openpilot">commaai/openpilot ↗</a><span class="gt-lang">Python</span><span class="gt-chip is-new">本周新上榜</span></div>
    <div class="gt-card-stats"><span class="gt-card-gain" data-cat="other">+1,937 ★</span><span class="gt-card-total">总 66,678 ★</span></div>
  </div>
  <div class="gt-card-grid">
    <div><strong>定位：</strong>开源机器人与辅助驾驶系统，面向兼容车型升级车道保持、自适应巡航等驾驶辅助能力。</div>
    <div><strong>场景：</strong>持有 325+ 款受支持车型之一，希望用开源软件替代或增强原厂偏保守的基础辅助驾驶体验。</div>
    <div><strong>选型建议：</strong>MIT 协议，实际装车需要购买 <code>comma four</code> 或 <code>comma 3X</code> 硬件及对应车型线束（非兼容硬件无法即插即用）。和原厂封闭 ADAS 比，它赢在算法持续 OTA 更新、车型覆盖广，输在需要额外采购硬件、动手安装线束，且须自行承担道路法规与维保边界。</div>
    <div><strong>本周上榜：</strong>本周首次上榜（原榜第 10），单周 +1,937 ★，总星 66,678（创库自 2016 年，周增占 2.9%）。</div>
  </div>
</div>

## 3. 热度结构

{{< fig "diagrams/02-rank.svg" "按本周新增 ★ 降序排列的 14 个项目；柱长取单周增量、颜色为赛道，Ray-lea/Argus 以 +11,651 ★ 居首，Leonxlnx/cinetic 与 mattpocock/skills 紧随其后。" >}}

{{< fig "diagrams/03-scatter.svg" "横轴为总 ★（对数刻度）、纵轴为本周 +★，四象限标出存量老牌与高弹性新秀；悬停任意圆点可看项目名与两个数字。" >}}

靠存量稳住大盘的是头部老仓库：mattpocock/skills 总星 356,391 为全榜最高，本周 +7,195 ★ 只占 2.0%；shanraisshan/claude-code-best-practice 总星 75,504，周增 +4,733 ★（6.3%）；2016 年创建的 commaai/openpilot 总星 66,678，周增 +1,937 ★（2.9%）。靠增量冲榜的则是中小体量项目，包括 Leonxlnx/cinetic（11,800 总星中本周贡献 78.1%）、google-gemini/gemini-skills（7,923 总星、周增占 31.5%）与 kalil0321/reverse-api-engineer（8,892 总星、周增占 30.9%）。

最突出的高弹性样本是两只 9 月底至 10 月中旬新建的仓库：Leonxlnx/cinetic（2026-09-28 创建）本周吸星 +9,219，占比高达 78.1%；Ray-lea/Argus（2026-10-12 创建）在 3.5 万总星的体量下拿到 +11,651 ★（33.3%），超过同期所有 AI 代理项目。

## 4. 趋势判断

{{< fig "diagrams/04-trend.svg" "柱形为 W47–W52 每周上榜项目的新增 ★ 总和，折线为新上榜项目占比；W52 合计 62,273 ★、新面孔 92.9%，低于 W51 的 96,465 ★ / 84.2%。" >}}

1. **大盘回落到 W50 水平，但换血创 5 周新高。** 全榜新增 ★ 合计 +62,273，较 W51 的 +96,465 下降 35.4%；14 席中 13 席是新面孔（92.9%），仅次于首周基线 W47 的 100.0%，W51 的热门项目几乎全部轮换出局。
2. **AI 编程代理降温，但技能打包化仍在继续。** AI 编程代理从 W51 的 8 席 / 52.3% 降至 5 席 / 40.7%，不过在榜的 skills、agentic-awesome-skills、gemini-skills、plugins 和 cinetic 全数属于「技能/插件」形态，重点从单纯造新代理转向给已有代理装能力包。
3. **非 AI 工具与安全代理在分流注意力。** Ray-lea/Argus（+11,651 ★）和 fastrepl/anarlog（+3,416 ★）两个 Rust 桌面应用合占 24.2% 增量；安全赛道由 Decepticon 与 hexstrike-ai 占下 2 席（+7,802 ★），均把渗透工具接入自主代理或 MCP 流程。

## 5. 值得这周动手试的 3 个

- **Ray-lea/Argus**：Windows 10/11 下载安装包约 2 分钟，需要替换系统快捷键可勾选接管 `Ctrl+Shift+Esc`；装好立刻能按端口查进程、拖文件看占用、回看资源历史曲线。最可能卡在 CPU 温度与功耗需要开启内核传感器，以及只支持 Windows。
- **kalil0321/reverse-api-engineer**：执行包安装并装入代理技能约 5 分钟，对一个没有公开接口的网页跑一次抓包（`agent` 或 `manual` 模式）；能直接拿到可运行的强类型 Python/TS 请求代码。最可能卡在目标站点的登录态或反爬校验，以及不支持 Intel Mac。
- **Leonxlnx/cinetic**：把 `skills/cinetic-studio` 装进 Claude Code 或 Codex 约 5 分钟，用一段 20 秒功能更新简报试跑生成；能同时拿到 1080p60 视频和可改参数重渲染的工程源码。最可能卡在本地未提前装好 Python 3.10+ 与 `ffmpeg`（`libx264`）。

## 6. 与上周对比

<div class="gt-table-wrap">
  <table class="gt-table gt-table-cmp">
    <thead>
      <tr><th>对比项</th><th class="gt-num">本周（W52）</th><th class="gt-num">上周（W51）</th><th class="gt-num">环比变化</th></tr>
    </thead>
    <tbody>
      <tr><td>上榜项目数</td><td class="gt-num"><strong>14</strong></td><td class="gt-num">19</td><td class="gt-num gt-delta">-5 席</td></tr>
      <tr><td>新上榜席位</td><td class="gt-num"><strong>13（92.9%）</strong></td><td class="gt-num">16（84.2%）</td><td class="gt-num gt-delta">1 席留榜</td></tr>
      <tr><td>周内新增 ★ 合计</td><td class="gt-num"><strong>+62,273</strong></td><td class="gt-num">+96,465</td><td class="gt-num gt-delta">-34,192 (-35.4%)</td></tr>
      <tr><td>最大单类赛道</td><td class="gt-num"><strong>AI 编程代理（5 个 / 40.7%）</strong></td><td class="gt-num">AI 编程代理（8 个 / 52.3%）</td><td class="gt-num gt-delta">增量占比 -11.6pp</td></tr>
    </tbody>
  </table>
</div>

- 连续在榜：BitterSecurity/Decepticon（连榜 2 周，从 W51 原榜第 1 降至第 7，周增从 +9,491 降至 +5,794）。
- 掉榜：W51 的 19 席中有 18 席本周未再出现在周榜，包括上周增量最高的 stablyai/orca（+19,830 ★）、Niko1221/Strata（+9,653 ★）、magnitudedev/magnitude（+8,800 ★）与 hindsightai/hindsight（+7,709 ★）。

## 附：分类口径

按项目核心选型用途归入 AI 编程代理、模型与推理、开发者工具、前端与设计、数据与基础设施、安全、学习与资源、其他八类，不按语言或公司划分。本期归入「其他」的是 fastrepl/anarlog（本地会议纪要桌面应用）、HKUDS/Vibe-Trading（个人量化回测与交易助手）和 commaai/openpilot（开源辅助驾驶系统）。
