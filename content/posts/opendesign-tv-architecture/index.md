---
title: "OpenDesign TV 的架构与执行流程"
date: 2026-12-16T23:45:00+08:00
summary: "OpenDesign TV 把短剧生成放进本地无限画布：Studio 和 Agent 共用一套项目状态与执行器，DAG 按拓扑层并发调用模型，剪辑节点收口到 FFmpeg。本文拆解架构和一次 run 的推进方式，并用仓库自带的《霓虹雨夜》走完整流程。"
description: "从 Hono API、ProjectStore、ProviderService、WorkflowExecutor 和 FFmpeg 的职责划分，到 202 作业、拓扑分层、并发与失败传播，再以 8 节点 6 边的示例项目说明实际生成流程。"
tags: ["architecture", "planning", "concurrency"]
slug: "opendesign-tv-architecture"
---

[OpenDesign TV](https://github.com/nexu-io/opendesign-tv) 是 nexu-io 的开源项目，把短剧、漫剧和广告生成做成一张可编辑的无限画布。节点可以是一条提示词、一个剧本、一张分镜图、一段视频、一条旁白或一个剪辑器；节点之间连边后，一次运行按依赖顺序调用模型。图里有剪辑器节点时，再由 FFmpeg 把上游素材合成为 MP4。Studio 界面和外部 Agent 操作同一个项目：Studio 用 HTTP + SSE，Agent 用 41 个 MCP 工具。

本文按 `main` 分支 `0d84562`（2026-12-16）读源码整理，回答三个问题：服务怎么拆，run 怎么推进，仓库自带示例实际长什么样。示例中的成本和耗时来自 `examples/short-drama-neon-rain/project.json`；本地没有安装或重跑模型，下面的数字是样例元数据，不是性能实测。

## 状态和渲染留在本机

项目使用 React 19 + TypeScript + Vite 做 Studio，画布库是 `@xyflow/react`，界面状态用 Zustand；服务端是 Node.js 22.19+ 和 Hono，FFmpeg、FFprobe 直接在本机调用；MCP 同时提供 Stdio 和本地 Streamable HTTP。Electron 桌面端主要承担 sidecar 宿主：开发和打包后的服务端命令不同，但都启动同一个 Node 服务，再把界面装进窗口。

{{< fig "diagrams/01-architecture.svg" "Studio 和本地 Agent 共享同一个 Node 进程里的画布、作业和素材索引；模型推理由独立的模型服务承担" >}}

| 职责块 | 做什么 | 实现位置 |
|---|---|---|
| Studio 界面 | 无限画布、节点编辑、Agent 面板、故事板和时间线 | `web/src/App.tsx`、`web/src/components/CanvasWorkspace.tsx` |
| 本地 Agent | 项目定位、绘制 DAG、启动和查询作业等 41 个 MCP 工具 | `mcp/tools.ts`、`mcp/index.ts` |
| 接口层 | Hono REST、SSE 事件流、`/mcp`；校验参数并返回 202 作业号 | `server/index.ts`、`server/workflows/http-jobs.ts` |
| 调度器 | DAG 分层、提交前检查、依赖就绪后并发、取消和失败传播、take 管理 | `server/workflows/executor.ts` |
| 项目存储 | 项目目录、画布 JSON、素材索引、SHA-256 版本号、项目级写锁 | `server/projects/store.ts` |
| 生成与合成 | Provider 路由与计费、FFmpeg 归一化、拼接、混音和字幕 | `server/providers/`、`server/media/ffmpeg.ts` |

ProjectStore 是本地优先的核心。项目状态落在项目目录里的 JSON 和 `assets/`。每次写画布前，store 用画布内容计算 SHA-256 作为版本号，和调用方带来的 `expectedRevision` 比对；不一致就返回冲突，让界面或 Agent 重新读取。写画布按项目串行执行。调度器给节点写结果时还会检查节点的 `lastJobId`，迟到或重跑的旧作业不会覆盖新作业的结果。

Executor 跑在同一个 Node 进程里，没有消息队列或数据库。它完成后把素材登记进项目，事件总线再通过 SSE 把画布、节点和作业状态推给 Studio；前端同时轮询作业状态作为兜底。

Agent 和界面的差别在入口。Agent 先调用 `opentv_list_projects` 或 `opentv_get_project` 定位项目，再读写画布、启动运行；真正的生成仍走同一个 ProviderService 和执行器。模型凭据支持 BYOK，也支持 OpenDesign Go、AtlasCloud、Fal、WaveSpeed 等渠道配置。所谓本地优先，范围是项目状态、作业调度和本地渲染；模型推理仍发往本机可访问的服务，可能是云端 API。

## 一次 run 如何分层推进

`POST /api/projects/:id/canvases/:cid/run` 返回 202 时，只表示作业已被接受，不是节点已经生成完成。请求的范围是二选一：`all: true`，或非空且不重复的 `nodeIds`；两者混用、缺失或含空值都会在入口被拒绝。

{{< fig "diagrams/02-workflow.svg" "从提交运行到成片：作业创建后立即返回，执行器按拓扑层调度，失败、取消和视频等待会改变本轮推进" >}}

1. **校验范围并创建作业。** 接口校验请求里的画布版本、账号 scope、幂等键和运行范围，再创建 workflow job 及其节点子作业。接口立即返回 job ID，后台用 `setImmediate` 启动执行。`stopOnError` 打开时，执行器会先做一轮预检，检查选中节点和上游依赖是否齐全，避免开始计费后才发现图不完整。

2. **计算拓扑层。** 执行器读取当前画布的节点和边，只保留选中节点及其之间的边，用 Kahn 算法按入度分层。图里有环就拒绝运行。分层看的是边，节点名称、提示词和模型类型都不参与依赖判断。

3. **层内并发执行。** 默认并发上限是 3，可用 `concurrency` 调整。每个节点有独立的子作业、取消信号和状态；文本、图片、视频、音频节点通过 ProviderService 发起生成。视频服务端尚未返回结果时，节点子作业进入 `waiting`，执行器会中止本轮剩余生成并以等待状态结束本次运行，等订单确认后再续跑，避免把未完成结果当成功传给下游。

4. **提交节点结果。** 生成的文件先落到项目素材目录，再登记成 asset 和该节点的 take，随后更新节点状态和画布。画布更新带版本号校验，节点结果带 `lastJobId` 校验，因此后台作业写入时不会把用户新改的画布整块覆盖。

5. **推进下一层。** 执行器等当前层的任务全部落定，再释放下一层。失败或取消的节点不会生成结果，它后面的节点标为跳过；`stopOnError` 决定是否中止整轮。同一个节点可以重试或产生多个 take，下游重新运行时会读取当前生效的 take。

剪辑器节点也遵守这套调度，只是内部不调用模型，而是调用 FFmpeg：把上游视频归一化成统一分辨率、帧率和编码，拼接片段，混入音频，有字幕就按字幕量绘制。若某段没有视频素材，编辑器会用上游图片生成 3 秒镜头做后备。最终文件写回素材库，成为项目输出。

## 《霓虹雨夜》的生成示例

仓库自带一个 9:16 竖屏短剧样例，画布里有 8 个节点、6 条边，所有节点在项目文件里都已是 `completed`。这 6 条边是：premise 文本 → script 剧本；image1 → video1；image2 → video2；video1、video2 和 audio → editor。

{{< fig "diagrams/03-example-dag.svg" "《霓虹雨夜》的 8 个节点按边分成 3 个拓扑层；剧本写出的两个 shot 没有对应边，因此脚本不是图片或音频的上游" >}}

按这条边表分层，结果是：

1. **L0**：premise 文本节点、两张分镜图、一条旁白。
2. **L1**：script 剧本、video1、video2。
3. **L2**：editor 剪辑器。

剧本节点里写着两个 shot，但样例没有从 script 连向 image 或 audio 的边。脚本处于 L1，执行时和两个视频同层；图片和旁白在 L0 就能开始。因此，从依赖关系上看，剧本不是这两条素材链的上游。样例让提示词文本保持一致，执行器并不知道这种语义关系。

如果从一张空画布重建这个项目，流程如下：

1. Agent 先用 `opentv_list_projects` 或 `opentv_get_project` 找到项目，用 `opentv_get_canvas` 取得画布和版本号，再提交一次 `all: true` 的 run。也可以由 Studio 直接提交。接口返回 202 和 workflow job ID。

2. 执行器读到 8 个节点和 6 条边，算出三层。L0 的四个节点最多三个同时启动：两张图走 Nano Banana 3，旁白走 Gemini 2.5 Flash TTS，premise 是文本；它们的顺序由调度决定，不由画布上的左右位置决定。

3. L0 全部完成后才进入 L1。L1 中，script 的边只来自 premise，video1 和 video2 的边分别来自各自的分镜图。两个视频节点一个走 MiniMax H3 Dev、一个走 HappyWan，说明同一张画布可以给不同镜头配置不同模型。默认并发 3 正好覆盖这一层的三个节点。

4. L1 全部完成后，L2 的 editor 同时拿到两段视频和一条旁白，调用 FFmpeg 拼接和混音，输出竖屏成片。最终素材登记在项目目录，前端通过作业轮询和 SSE 更新看到完成状态。

对应到已提交的样例元数据，各节点记录的耗时和成本如下：

| 节点 | 模型或处理 | 记录耗时 | 记录成本 |
|---|---|---|---|
| premise | 文本，无模型调用 | — | $0 |
| script | `deepseek-ai/deepseek-v4.1-flash` | 12.2 秒 | $0.00028 |
| image 1 | `google/nano-banana-3/text-to-image` | 13.2 秒 | $0.017 |
| image 2 | `google/nano-banana-3/text-to-image` | 14.5 秒 | $0.017 |
| video 1 | `minimax/h3-developer/image-to-video` | 103.7 秒 | $0.075 |
| video 2 | `alibaba/happywan/image-to-video` | 215.7 秒 | $0.225 |
| audio | `google/gemini-2.5-flash-tts` | 22.6 秒 | $0.004 |
| editor | FFmpeg | 1.1 秒 | $0 |
| **合计** |  |  | **$0.33828** |

成片是 720×1280 的 MP4，时长 10.229 秒；样例在运行时记录了每个节点的 `lastDurationMs`。这些耗时不能直接相加得到整轮时间，同层节点是并行的，项目本身也没有记录端到端耗时。

## 四个需要留意的边界

**层内屏障会放大慢节点的等待。** 下游节点要等整个上一层结束，而不是只等自己连着的上游。样例里 video1 和 video2 都只依赖 L0 的图片，却还要等 L0 的旁白和 premise 完成。分层屏障让调度、失败传播和重试容易推理，代价是并行度受同层最慢节点影响。

**边决定调度，提示词决定语义。** 执行器只沿着边收集输入。提示词里写“使用剧本第 2 个镜头”不会自动生成依赖。样例靠提示词人工保持脚本和分镜一致；如果要让剧本变化传递到下游，需要显式连线或让上层 Agent 重建这段图。

**202 是受理回执，不是成功回执。** 生成是异步的，长时间的视频任务可能先进入 `waiting`。取消 run 不会撤回已经发给模型服务商的请求；重跑前需要按服务商状态核实并避免重复计费，仓库自带的端到端测试文档也要求检查没有重复订单。

**本地优先不包含模型推理。** 项目数据、调度和最终合成留在本机，代码可以离线安装和运行；生成任务仍依赖本机可访问的模型服务。服务部署在云端时断网会让未完成的生成节点失败或等待，部署在本机时才可以全流程离线。

## 源码入口

如果顺着一次 run 读代码，建议从 `server/index.ts` 的 run 路由进入，转到 `server/workflows/http-jobs.ts` 看 202 和作业入队，再看 `server/workflows/executor.ts` 的 `runWorkflow`。随后看 `server/projects/store.ts` 的 `mutateCanvas` 如何比较版本、写节点结果，以及 `server/providers/store.ts` 如何选择和调用模型渠道。Agent 侧的对应实现集中在 `mcp/tools.ts`，示例数据在 `examples/short-drama-neon-rain/project.json`。
