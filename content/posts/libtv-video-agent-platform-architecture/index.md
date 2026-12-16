---
title: "三端共用的多模态视频 Agent 平台架构：控制编排、双层模型路由与近存储媒体数据面"
date: "2026-12-16T14:40:00+08:00"
summary: "基于火山引擎 FORCE 大会公开的 LibTV Agent Platform 分层拓扑，还原多模态视频 Agent 平台的完整工程方案：把底座拆成控制编排、双层模型与域名出网、近存储媒体数据三个平面，给出 Canda 异步挂起状态机、四段保 Prefix Cache 上下文栈、三级渐进式资产召回与跨模块 JSON Handoff 契约。"
description: "多模态视频 Agent 平台方案设计：Canda 异步挂起恢复运行时、AssembleContext 四段保 KV Cache 提示词栈、L0/L1/L2 资产权限树联动、TGW 与 AgentKit 双层模型路由、EgressService 域名分流出网、TOS 与 AI MediaKit 原地媒体加工。"
tags: ["architecture", "harness", "context-engineering", "agent"]
slug: "libtv-video-agent-platform-architecture"
---

多模态视频 Agent 平台要同时支撑 Web 画布、移动 App 与桌面剪辑客户端，前提是在基础设施层把「轻量控制编排」「异构模型路由与域名级出网」「百 MB 至 GB 级音视频数据流」拆进三条物理隔离的链路。任何一条链路混用，都会在并发上升时引发运行时容器内存溢出（OOM）、大模型前缀缓存（Prefix KV Cache）失效率飙升或跨洋模型调用超时。

火山引擎 FORCE 2026 大会公开展示了「LibTV Agent Platform：三端创作共用一套基础设施」的顶层架构图，明确了一条设计原则：各端共用 Harness 架构组件，各自保留适合该设备的策略与扩展。以下先声明事实与方案还原的边界：顶层分层命名（Canda 编排系统、TGW 模型调度、策略与扩展、统一对象访问链路、AgentKit 模型网关、EgressService、TOS / AI MediaKit）及火山引擎云组件规格来自大会公开演讲与官方文档；各模块内部的状态机迁移、四段式上下文字节布局、三级资产联动协议及跨模块 JSON 移交契约，是结合多模态视频生产约束还原的完整工程设计方案。

## 1. 三平面拆分：为什么视频 Agent 不能照搬纯文本底座

纯文本或代码 Agent 的单轮执行通常在 30 秒内结束，上下文与工具返回值都是 KB 级文本。把这套常驻连接底座直接搬到影视创作场景，会撞上三个硬约束：一段 5 秒高清视频生成耗时 90 到 180 秒，持连接同步等待会让运行时容器无法滚动发版与缩容；单个团队项目的 4K 母片与分镜素材动辄数十 GB，经过业务微服务转发会占满容器网卡与堆内存；平台聚合海内外数十款视频、图像与语音模型，厂商私有异步协议与跨境网络抖动并存。

解法是按数据量级与等待周期，把业务应用层之下的平台层（Agent Platform 能力层）和基础设施层（AI Infra 层）切进三条纵向轨道，右侧单独挂载贯穿各层的治理切面（账号与权限、会员权益与计费、内容安全、任务成本与质量、开放接口）。

{{< fig "diagrams/01-three-planes-topology.svg" "七个核心模块按控制编排、模型与域名出网、近存储媒体数据三条纵向轨道隔离，右侧挂载横向治理切面。" >}}

Agent Platform 能力层承担三端共用的运行时 Harness，拆为四个部件：

1. **Canda 编排系统托管可挂起的 Agent 循环。** 维护会话检查点（Checkpoint）、单步推理行动循环（ReAct）与微型有向无环图（DAG）并发执行引擎；遇到分钟级生视频任务立即落盘挂起并销毁执行协程，上下文内只流转百字节以内的 `asset://team/proj/id` 逻辑句柄。
2. **TGW 模型调度负责业务语义层的异构选型。** TGW（Task Gateway，任务级模型调度器）根据创作工序（剧本拆解、分镜生图、首尾帧图生视频）、会员权益档位、单任务成本上限与各厂商实时排队水位选定主备模型，并统一托管第三方私有异步生成接口的提交、轮询与回调幂等。
3. **策略与扩展隔离三端设备差异与高频业务迭代。** 集中管理分镜提示词模板、AB 实验分桶染色、领域技能包（Skills）以及模型上下文协议（MCP）工具宿主；桌面端在此挂载本地多轨非线性编辑（NLE，即支持多视频轨与音频轨独立裁剪对齐的专业时间线）客户端工具，App 端挂载一键成片轻量模板，避免侵入 Canda 内核。
4. **统一对象访问链路收敛跨端与团队空间的逻辑资产。** 结合租户权限树统一签发短效临时凭证（STS）与全局三段式 `asset://<team>/<project>/<id>` 句柄，管理内容哈希秒传、父子生成血缘图谱，以及面向运行时的三级渐进式资产检索供给。

AI Infra 层贴近云资源底座，向下屏蔽多厂商协议、网络出口与重算力音视频加工，拆为三个部件：

1. **AgentKit 模型网关统一标准推理协议与凭证托管。** 基于火山引擎 AgentKit Model Gateway 对外暴露 OpenAI 兼容接口，将大模型供应商原始 AK/SK 锁入密钥管理系统（KMS），向内部签发虚拟消费者密钥（Consumer Key），并在服务端流式推送（SSE）层完成每分钟 Token/请求数（TPM/RPM）限流、跨区故障回退与精细计量。
2. **EgressService 按目标域名管控一切出网流量。** 接管 AgentKit、TGW 外部请求与 MCP 云端沙箱的所有出网连接，按 HTTP Host 头与 TLS 握手阶段的服务器名称指示（SNI，无需解密流量即可识别目标域名）将连接分流至云内私网、国内固定公网 IP 池或跨境专线，同时封禁沙箱探测云厂商内网元数据地址以防御服务端请求伪造（SSRF）。
3. **TOS 与 AI MediaKit 构成存算就近的媒体底座。** 火山引擎对象存储（TOS）承载 4K 母片桶、低码率代理桶与对象原生多模态向量索引（TOS Vectors）；AI MediaKit 在存储同地域内网直接执行抽帧、硬字幕擦除、人声分离、4K 超分与 HTTP 实时流切片（HLS）等 100 余项音视频算子，免去业务容器搬运视频字节。

## 2. Canda 运行时与上下文装配：保住 Prefix Cache 与镜头连贯性

大模型推理引擎的 Prefix KV Cache 采用严格的逐字节前缀匹配：只要请求序列头部有一个字符变化，从该位置往后的全部历史注意力键值缓存都会失效重算。Canda 状态机的入口 `AssembleContext`（上下文装配）与 `PlanAndThink`（规划与推理）一旦把时间戳、请求 ID 或实时变化的目录塞进提示词头部，前缀缓存命中率就会跌到 0%，导致首字延迟（TTFT）翻倍、输入 Token 成本增加 3 到 5 倍。

{{< fig "diagrams/02-context-cache-slice.svg" "左侧将上下文按变化频率排成四段连续字节槽位保住前缀缓存，右侧通过三级漏斗将物理媒体地址旁路到工具拦截器。" >}}

### 四段式从静到动的上下文槽位布局

`AssembleContext` 按字节变化频率从低到高严格拼接四个区块，把一切单轮波动压到序列最底部：

1. **Block 1 放置全局冻结内核，固定在 System 顶层。** 包含 Canda 状态机输出规范、只读数据块安全声明、`asset://` 引用约束，以及内置原子工具的 JSON Schema。工具列表按名称字典序排列并采用固定键序（Canonical JSON）序列化，消除哈希表无序遍历造成的字节抖动，使全平台请求 100% 共享一级前缀缓存。
2. **Block 2 放置端侧与工序策略层，紧接 System 底层。** 由`策略与扩展`模块按 `(device_type, active_skill, ab_bucket)` 三元组生成确定性文本块。例如桌面端拼入本地时间线轨道工具声明，Web 端拼入景别词表与影视 180 度轴线规则（同一场对手戏摄像机保持在角色连线同一侧，防止相邻镜头人物左右朝向突变穿帮）。此层严禁混入 `request_id`、当前时间或用户昵称，保证同端同工序分桶命中二级缓存。
3. **Block 3 放置项目锚点与追加式历史，位于 Messages 前缀。** 开头写入当前项目的固定画幅、全局画风锚点与会话启动时冻结的基线 L0 资产目录快照（约 400 Tokens）；其后严格按只追加（Append-Only）方式排列多轮对话历史。会话期间新生成的资产直接随每轮 Tool Result 自然追加在历史尾部，绝不回头修改开头的基线 L0 快照；当历史触及窗口上限时，每满 8 轮按固定边界将旧分镜草稿归档为已确认的 `asset://` 节点，保住单会话多轮增量缓存。
4. **Block 4 放置当轮动态工作区，压入末尾 User Message。** 集中承载当轮画布框选拓扑 `<canvas_state>`、跨协作成员刚上传的增量目录 `<l0_delta>`、分级裁剪后的激活资产摘要 `<active_assets readonly="true">`、并发配额提示及用户当轮原话。日常交互每轮末尾仅需重算约 1200 到 1500 Tokens（多节点批量框选时激活资产摘要硬上限封顶 3500 Tokens）。

### 与资产体系的三级渐进联动与摘要构造

团队项目空间常驻数十套角色设定与上百条视频片段。Canda 与`统一对象访问链路`（下文伪代码简称 `assets` 服务）按三级粒度协同供给上下文：

1. **入口单次批量预取 L0 目录与焦点 L1 卡片。** `AssembleContext` 调用一次 `assets.batch_load(tenant, project, focus_uris, neighbor_uris)`，在资产服务内一次完成租户与项目权限树校验，拿回增量 L0 目录项（每项约 10 Tokens，仅含 URI、名称与模态）及当轮 `@` 引用或框选节点的 L1 摘要，禁止按画布节点循环发起查询。
2. **入库离线提炼首尾帧姿态锚点，按 3500 Tokens 硬上限分级裁剪。** 素材入库时由 `AI MediaKit` 抽帧配合视觉模型离线提取控制锚点：角色资产固化外貌特征词 `visual_anchors` 与绑定音色句柄；视频资产分别提取首帧姿态 `first_frame_state` 与尾帧姿态 `last_frame_state`（含人物朝向、手部动作与景别）。单轮 `<active_assets>` 按 3500 Tokens 封顶：显式 `@` 的焦点资产保留完整 `L1-Full`（约 140 Tokens/个）；时间线前后紧邻的 2 个镜头降级为单行 `L1-Compact`（约 40 Tokens/个，仅保尾帧姿态防穿帮）；超预算节点退回 L0 索引，由模型按需分批展开。
3. **推理期混合检索补齐与执行期物理参数旁路解引。** 当用户提到未选中的存量场景时，`PlanAndThink` 调 `asset_search` 结合权限前缀过滤与 `TOS Vectors` 向量检索补齐 L1 卡片。模型输出的工具调用或微型 DAG 计划只允许填 `asset://` 句柄或前置步骤占位符 `$step_1.output_uri`；出圈进入 `Tool Interceptor` 后，拦截器先静态校验 URI 存在于权限树（幻觉编造 ID 直接在进程内打回重算），再批量兑换为 2 小时只读预签名 URL（覆盖高峰期生视频排队等待）、微调权重（LoRA）或音色 ID 发给 `TGW`。同时 `<active_assets>` 声明 `readonly="true"`，隔离视频语音转写台词里的祈使句注入。

下面这段伪代码展示 `Canda` 按拓扑批次并发派发 DAG 子任务、遇到异步任务设置汇聚屏障（Join Barrier）并挂起的主干逻辑：

```text
ctx = assemble_blocks(kernel, strategy.get(device, skill, ab), session.base_l0, session.history)
l0_delta, l1_cards = assets.batch_load(tenant, project, req.focus_uris, max_tokens=3500)
plan = llm.plan_and_think(ctx.with_ephemeral(l0_delta, l1_cards, req.user_text))

for batch in plan.topological_batches():             # 同层无依赖子任务整批并发
  assert assets.validate_uris(tenant, batch.all_uris(), plan.placeholders())
  phys_map = assets.batch_resolve_l2(batch.all_uris(), ttl_sec=7200)
  results = tgw.dispatch_parallel(batch, phys_map, user.tier)
  pending_ids = [r.tgw_task_id for r in results if r.status == "PENDING"]
  if pending_ids:
    session.save_checkpoint_cas(plan, join_barrier=pending_ids, ver=session.ver + 1)
    return SUSPEND_RELEASE_MEMORY                    # 全部同批任务齐发后挂起释放协程
```

关键在第 5 行的按拓扑层整批派发（例如 4 张分镜首帧图一次并发提交，全部发出后再进入第 11 行挂起），以及 `save_checkpoint_cas` 写入的乐观锁版本号 `ver` 与 `join_barrier` 集合：当多路异步任务乱序回调时，每次回调通过数据库原子扣减屏障集合，只有最后一个子任务完成使屏障清零时才真正唤醒下一轮 `PlanAndThink`。

## 3. 双层模型路由与分域名安全出网：TGW、AgentKit 与 EgressService

把「业务选哪个模型」和「底层调通模型协议」塞进单层网关，在多模态视频平台上会很快失控。文本与视觉理解走同步或 SSE 流式的 OpenAI 兼容协议；而国内外数十款视频生成模型能力极不对称（有的擅长动漫打斗，有的支持首尾帧控制，有的带原生环境音），且普遍采用厂商私有的异步任务协议。

因此图 1 中间轨道采用了双分支分层结构：同步与流式推理请求走 `Canda / TGW -> AgentKit 模型网关 -> EgressService`；厂商私有异步生视频请求走 `TGW -> EgressService`（TGW 与 AgentKit 共用底层 KMS 凭证保险箱读取厂商密钥，并向同一计费总线上报账单；厂商完成后的公网 Webhook 经外部入口 API 网关验签后打回 TGW）。三者的边界对比如下：

| 组件名称 | 所属层级 | 输入契约 | 核心路由与控制依据 | 幂等、容灾与安全边界 |
|---|---|---|---|---|
| TGW 模型调度 | Agent Platform 层 | 工序类型、能力约束列表（如首尾帧、音画同步）、会员档位、AB 桶号 | 模态能力矩阵过滤候选集；按单秒成本、实时排队水位与近期失败率动态算权 | 维护任务状态原子流转（`PENDING -> COMPLETED`），确保厂商 Webhook 与后台退避轮询并发到达时只触发一次转存与计费 |
| AgentKit 模型网关 | AI Infra 层 | 标准 OpenAI 兼容请求 + 内部签发的虚拟 `Consumer Key` | 协议转换适配（火山方舟豆包系列、Claude、GPT、自建集群）；按供应商维护 TPM/RPM 令牌桶 | 业务容器零原始 AK/SK 接触；遇 `429` 限流或首字超时跨区无感切备；流结束上报输入、命中缓存与输出 Token 明细 |
| EgressService | AI Infra 层 | 容器发出的出网 HTTP 请求（读 `Host`）或 TLS 握手流（嗅探 `SNI`） | 动态域名规则表三路分流：云内私网通道、国内固定公网 EIP 池、海外合规跨境专线 | 业务与沙箱容器不绑公网网卡；封禁访问 `10.0.0.0/8` 内网与 `169.254.169.254` 云主机实例元数据接口防凭证窃取 |

单独设立 `EgressService` 同时解决了网络质量与沙箱零信任两个生产难题：一是调用 `*.volces.com` 等火山引擎云内服务直接命中 VPC PrivateLink 私网直连，免公网流量费；国内合作厂商收敛到固定高防公网 IP 方便对方配置企业白名单；海外多模态模型切入跨境专线消除跨洋握手重置。二是当`策略与扩展`层在容器沙箱中运行外部 MCP 工具时，一切非白名单域名与内网探测流量在出口网关即被阻断并留存审计日志。

## 4. 统一对象访问链路与近存储媒体数据面：逻辑资产与物理算子解耦

架构落地上需要严格划清业务层「资产库系统」与基础设施层 `TOS / AI MediaKit` 的职责边界。业务资产库对应图中的`统一对象访问链路`加应用层的团队项目空间与右侧`账号与权限`，负责租户目录树、空间读写鉴权、父子生成血缘以及面向 Agent 上下文的分级摘要；而 `TOS / AI MediaKit` 只认 `tos://bucket/key` 物理路径，是紧贴对象存储部署的重算力音视频算子底座。

这套分层适配影视工业标准的「离线代理剪辑（Proxy Workflow）」工作流：剪辑预览阶段只传轻量的 720p 低码率代理片保证多端拖动不卡顿，最终成片渲染阶段再回套云端 4K 高码率母片。完整数据面按四步闭环：

1. **三端凭 15 分钟单路径 STS 直传与哈希秒传。** 客户端上传实拍素材前先上报文件哈希，命中存量对象直接秒传绑入当前项目树；未命中则凭限定单路径写权限的 15 分钟 STS 令牌分片直传 `TOS 原片桶`，零字节经过应用服务器。
2. **先抽帧过内容安全审核，再跑重算力超分算子。** 原片或三方生成视频写入 `TOS` 后唤醒同地域 `AI MediaKit` 集群。流水线严格按成本递增排序：先做毫秒级关键帧抽取并送右侧`内容安全`模块审核；若命中违规直接标为拦截、解冻预扣积分并唤醒 Canda 走提示词修正分支，绝不在违规废片上白烧 4K 超分 GPU 算力。
3. **存储内网原地生成 4K 母片与 720p HLS 代理流。** 审核通过后，`AI MediaKit` 在存储同地域内网就近读取原片，依次完成水印与硬字幕擦除、4K 60 帧超分母片落盘，以及 720p HLS 流媒体分片与时间线缩略雪碧图制作。Web 与 App 经 CDN 秒播 720p 代理流；桌面端拉取代理片进本地多轨时间线粗剪，导出时再关联 4K 母片合成。
4. **原生向量索引绑定与生成血缘归档。** 抽帧提取的多模态特征向量直接写入 `TOS Vectors` 并与对象生命周期绑定，删除资产时索引同步清理；`统一对象访问链路`将模型版本、Prompt、Seed 与父资产 URI 写入血缘图谱，支撑团队跨项目检索复用与单镜头局部重绘。

## 5. 端到端数据 Handoff 实例：分镜拆解与首尾帧异步生视频

把七个模块串成端到端创作链路，跨模块数据移交（Handoff）全程围绕三段式统一句柄 `asset://<team>/<project>/<id>` 发生三次载荷变形：入圈压缩为百余 Tokens 姿态摘要、出圈解引为 2 小时只读签名 URL、落盘加工后收敛回新句柄。

{{< fig "diagrams/03-video-handoff-sequence.svg" "首尾帧异步生视频跨七条生命线的完整移交时序：中间断裂带释放运行时内存，三次载荷变形隔离逻辑句柄与物理字节。" >}}

### 场景一：剧本拆解四镜分镜表并并发生成首帧图

用户在 Web 画布输入雨夜巷战剧本，引用团队项目角色资产 `asset://team_8/proj_ep1/role_01`，要求拆解 4 个连续分镜并并发生成分镜首帧图。五跳移交载荷如下表：

| 跳数与移交方向 | 移交的核心载荷字段 | 该跳完成的边界转换 |
|---|---|---|
| 1. 三端画布 → Canda | `session_id="s_101"`, `device="web"`, `refs=["asset://team_8/proj_ep1/role_01"]`, `script="雨夜巷战..."` | 客户端仅传 64 字节逻辑句柄与设备标识，不传任何图片字节 |
| 2. 策略与扩展 → Canda | `skill_id="storyboard_v4"`, `exp_id="ab_shot_b2"`, `schema_ref="ShotListV2"` | 按 Web 画布 Profile 拼入 Block 2 景别运镜词表与 JSON 输出约束 |
| 3. 统一对象链路 → Canda | `uri="asset://team_8/proj_ep1/role_01"`, `visual_anchors="黑衣短发少年,左脸斜疤,银色长刀"` | 变形 ① 入圈压缩：过权限树校验，MB 级设定图浓缩为 140 Tokens 锚点入 Block 4 |
| 4. Canda → TGW → AgentKit | `consumer_key="ck_canda"`, `model="doubao-pro-32k"`, `response_format=ShotListV2` | TGW 选定推理模型；AgentKit 换真实密钥经 EgressService 走 `*.volces.com` 私网返回 4 镜 JSON |
| 5. Canda 拦截器 → TGW → 统一对象链路 | 拦截器解引 `role_01` 只读 URL 整批派发 4 路生图；落盘回写 `parent="asset://team_8/proj_ep1/role_01"` | 变形 ② 与 ③：4 张临时图转存 `TOS` 并过审，汇聚屏障清零后返回 `asset://team_8/proj_ep1/shot_img_01..04` |

### 场景二：首尾帧异步生视频与原地后处理的四份边界契约

分镜首帧确认后，用户框选 `asset://team_8/proj_ep1/shot_img_01` 与 `asset://team_8/proj_ep1/shot_img_02` 发起 5 秒镜头生成（完整十步顺序见图 3：第 1 至 2 步完成请求接入、策略加载与首尾帧姿态摘要注入，第 3 至 5 步出圈解引、提交专线并挂起协程，第 6 至 8 步回调转存并跑原地算子，第 9 至 10 步唤醒会话并双轨分发三端）。其中四个关键跨模块边界的 JSON 契约如下：

第一份契约对应图 3 第 3 步，`Canda` 拦截器将两个三段式句柄解引为 7200 秒只读预签名 URL 后移交给 `TGW`，只声明能力诉求而不耦合具体厂商参数名：

```json
{
  "request_id": "req_99201",
  "session_id": "s_101",
  "task_type": "video_generation",
  "capabilities_required": ["image_to_video", "first_last_frame_control"],
  "user_tier": "studio_pro",
  "input_spec": {
    "prompt": "低机位跟随少年侧身滑步挥刀，雨水飞溅，慢动作特写",
    "first_frame_url": "https://tos-presigned.volces.com/shot_img_01?X-Tos-Expires=7200",
    "last_frame_url": "https://tos-presigned.volces.com/shot_img_02?X-Tos-Expires=7200",
    "duration_sec": 5,
    "aspect_ratio": "16:9"
  }
}
```

第二份契约对应图 3 第 5 步，`TGW` 冻结预扣配额、经 `EgressService` 跨境专线提交厂商拿到任务号后立即回执 `Canda`，触发 `Canda` 落盘 Checkpoint 并销毁运行协程：

```json
{
  "tgw_task_id": "tgw_552",
  "routed_provider": "seedance_v2_pro",
  "status": "PENDING",
  "estimated_wait_sec": 110,
  "checkpoint_version": 8
}
```

第三份契约对应图 3 第 7 至 8 步，厂商完成回调（或 `TGW` 轮询命中）并通过 `PENDING -> COMPLETED` 原子幂等校验后，向`统一对象访问链路`与 `TOS / AI MediaKit` 下发先审后超分的原地流水线指令：

```json
{
  "ingest_job_id": "ing_7781",
  "target_uri": "asset://team_8/proj_ep1/vid_552",
  "source_stream_url": "https://vendor-cdn.example.com/out/vt_8891.mp4",
  "mediakit_pipeline": [
    {"op": "extract_audit_frames", "params": {"count": 5, "gate": "content_safety"}},
    {"op": "clean_artifact", "params": {"remove_watermark": true}},
    {"op": "super_resolution", "params": {"target": "3840x2160", "fps": 60}},
    {"op": "transcode_proxy", "params": {"format": "hls", "resolution": "1280x720"}},
    {"op": "index_vectors", "params": {"write_tos_vectors": true}}
  ],
  "lineage": {
    "parent_assets": ["asset://team_8/proj_ep1/shot_img_01", "asset://team_8/proj_ep1/shot_img_02"],
    "model": "seedance_v2_pro",
    "tgw_task_id": "tgw_552"
  }
}
```

第四份契约对应图 3 第 9 步，原地加工完成并实扣积分后，`统一对象访问链路`携带离线算好的新首尾帧姿态发出 `AssetReady` 事件唤醒 `Canda`：

```json
{
  "asset_uri": "asset://team_8/proj_ep1/vid_552",
  "audit_status": "PASSED",
  "media_variants": {
    "proxy_hls": "https://cdn.example.com/proxy/vid_552/index.m3u8",
    "master_tos": "tos://prod-master/team_8/proj_ep1/vid_552_4k60.mp4"
  },
  "first_frame_state": "少年侧身屈膝按刀，面向画面右侧",
  "last_frame_state": "少年滑步收刀站定，转身面向镜头左前方"
}
```

这支新视频落盘即自带 `first_frame_state` 与 `last_frame_state`，下一轮用户继续往后拍第 2 镜时，它无需二次视觉解析就能直接作为焦点 L1 摘要喂入 Block 4。

## 6. 方案取舍、适用边界与线上排障切入点

这套七模块三平面架构有明确的工程成本：它引入了 Checkpoint 乐观锁状态表、预签名地址交换以及独立出口网关的维护开销。如果团队当前仅服务单一 Web 端、只做秒级单图生成且日均调用量低于 5000 次，可以把 `TGW` 路由规则合并进模型网关，也不必额外部署 `EgressService`。一旦业务进入「多端协同 + 分钟级异步生视频 + 海内外多模型聚合」阶段，以下三个常见捷径必须否掉：

1. **否掉把 Base64 或预签名 URL 直接写进 LLM 消息历史。** 预签名 URL 长达数百字符且每次签名串变化，进入历史记录会直接击穿 Block 3 会话级 Prefix Cache，且多轮对话后模型极易复用已过期的旧 URL 触发 `403 Expired`；只在上下文保留永久三段式 `asset://`、出圈最后一跳动态解引，才能同时保住缓存命中率与长会话可用性。
2. **否掉让运行时进程持连接同步等待视频生成。** 同步空等最致命的隐患在于有状态长连接会锁死容器生命周期：生视频耗时 2 到 3 分钟，期间一旦触发集群滚动发版、节点缩容或网关连接超时，所有飞行中的生成任务状态就会整批丢失；改为无状态 Checkpoint 落盘挂起加幂等事件唤醒后，运行时容器可随时重启替换，工作节点规模缩减 80% 以上。
3. **否掉在业务微服务容器内直接跑 FFmpeg 转码抽帧。** 视频编解码属于突发重 CPU/GPU 与高磁盘 IO 负载，与延迟敏感的编排服务混部会直接拖慢同节点 SSE 流式输出并引发临时磁盘打满驱逐；将媒体算子全部卸载到存储侧 `AI MediaKit` 异步集群，才能隔离控制面与数据面的资源争抢。

线上出现异常时，按故障现象对照下表定位首查组件与修复动作：

| 线上故障现象 | 首查组件与核心观测点 | 常见根因 | 修复动作 |
|---|---|---|---|
| 推理首字延迟（TTFT）突增一倍，账单输入成本飙升 | `AgentKit 模型网关` 的缓存命中 Token 占比（`cached_tokens / prompt_tokens`） | Block 1/2 混入了时间戳或请求 ID；或 Block 3 开头的基线 L0 快照被中途改写，击穿整段历史缓存 | 对相邻请求做前缀字节 Diff，波动字段移入 Block 4 `<l0_delta>`，工具 Schema 强制固定键序 |
| 画布节点长时间卡在「生成中」，但厂商后台已完成 | `TGW` 异步任务状态表（是否卡在 `PENDING`）与 `Canda` 屏障表剩余未完成子任务数 | 入口 API 网关漏放行厂商 Webhook IP 段；或同批 DAG 中某一路子任务失败未触发屏障异常收敛 | 校验 `TGW` 指数退避轮询兜底任务是否存活；为 `join_barrier` 配置单步超时降级，按 `tgw_task_id` 重放唤醒 |
| 连续镜头人物服装或朝向穿帮，或工具报资产不存在 | `Canda` 拦截器 URI 静态校验拒绝计数、L1 摘要字段完整度及 `TGW` 下发参数 | 入库抽帧队列积压导致 `visual_anchors` / `last_frame_state` 为空；或 `TGW` 适配层漏传了首尾帧参考权重与 Seed | 扩容入库抽帧消费队列；核对 `TGW` 厂商参数映射表中的角色参考图权重，确保 `@` 焦点资产不被裁剪降级 |
| 海外生视频接口或外部 MCP 间歇报 TLS 握手重置 | `EgressService` 按目标域名统计的上游连接失败率与出口通道命中日志 | 新接入的海外模型域名未登记进跨境专线规则，回落到普通公网出口或被沙箱域名白名单拦截 | 在 `EgressService` 动态域名表中补齐目标域名与专线出口映射，校验固定出口 EIP 连通性 |
| 昨天生成的视频在画布可预览，但外部导出或旧链接报 403 | `统一对象访问链路` 的 `TOS` 转存落盘完成率与前端返回字段审计 | 适配器直接把第三方厂商 24 小时过期的临时 CDN 外链写进了业务库，跳过了 `TOS` 母片转存 | 封禁前端响应出现第三方临时域名，强制走完 `TOS` 转存与 `proxy_hls` 切片后再发出 `AssetReady` |
