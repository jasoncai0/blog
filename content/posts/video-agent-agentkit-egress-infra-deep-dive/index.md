---
title: "视频 Agent AI Infra 通信底座深挖：AgentKit 亲和网关、断流计量与 EgressService 零信任出网"
date: "2026-12-26T21:52:00+08:00"
summary: "深入拆解 视频 Agent 平台 多模态视频 Agent 平台 AI Infra 层的双通信底座：AgentKit 模型网关的异构流式协议归一化、有界一致性哈希亲和路由与 15 分钟熔断锁定、KMS 凭证隔离、SSE 断流兜底估算计量；以及 EgressService 的 TLS SNI 零解密三通道分流、Dial-Time 单次解析防 DNS Rebinding 机制与域名级舱壁连接池，并剖析四个生产级大坑与验收排障速查表。"
description: "视频 Agent AI Infra 通信底座深度工程剖析：AgentKit 模型网关四大子组件（Schema/Stream Normalizer、Bounded-Load Prefix Affinity Router、KMS Vault、SSE Metering Estimator）、EgressService 四大子组件（SNI Classifier、Three-Channel Pool、Dial-Time IP CIDR Guard、Per-Domain Bulkhead Pool），以及 KV Cache 击穿、断流漏记账、DNS Rebinding 穿透与共享出口池雪崩四大真实大坑拆解。"
tags: ["architecture", "inference", "sandbox", "context-engineering"]
slug: "video-agent-agentkit-egress-infra-deep-dive"
---

<style>
.lab-embed { margin: 22px 0 26px; }
.lab-embed iframe {
  width: 100%;
  border: 1px solid var(--rule);
  border-radius: 6px;
  background: var(--paper);
  display: block;
}
.lab-embed.lab-egress iframe { height: 430px; }
.lab-embed .lab-link {
  margin-top: 6px;
  text-align: right;
  font-family: var(--mono);
  font-size: 12px;
}
.lab-embed .lab-link a {
  color: var(--accent);
  text-decoration: none;
  border-bottom: 1px solid rgba(191, 69, 32, 0.35);
}
@media (max-width: 720px) {
  .lab-embed.lab-egress iframe { height: 640px; }
}
</style>

本文是 视频 Agent 平台 多模态视频 Agent 平台系列专题的第四篇，总览架构与上下游边界见父文档 [三端共用的多模态视频 Agent 平台架构](/posts/video-agent-platform-architecture.html)。上层 Canda 编排与 TGW 模型调度决定「用哪个模型跑哪道创作工序」，而决定平台在大规模并发下「推理账单不失控、跨洋流式不漏账、第三方沙箱不击穿内网」的，是沉在 AI Infra 层的两块通信底座：AgentKit 模型网关与 EgressService 零信任出网服务。

先划清公开能力与工程还原的边界：火山引擎 FORCE 2026 大会公开了 视频 Agent 平台 架构中「AgentKit 模型网关（统一模型服务）」与「EgressService（按域名匹配网络出口）」两个一级模块定位，以及火山引擎 AgentKit 面向多模型接入、凭证托管与可观测网关的公开能力范围；下文展开的八大内部子组件切分、15 分钟熔断漂移租约、SSE 断流本地 Tokenizer 补算机制、自定义 Dialer 单次解析防 DNS Rebinding 方案与按域名舱壁连接池参数，是围绕多模态视频长会话与不可信 MCP 沙箱出网约束还原的生产级工程实现。

## 1. AgentKit 与 EgressService 的职责切分与双轨流量拓扑

把模型推理网关和出网安全代理拆成两个独立模块，核心原因是两者处理的协议层级与流量覆盖面并不重合。Canda 的同步与 SSE 流式大模型推理（剧本拆解、分镜规划、质检打分）需要协议归一化、会话亲和选路与 Token 级流式计量，必须走 AgentKit；而 TGW 向国内外数十家视频生成厂商提交的私有异步协议（Submit / Poll），以及策略层运行第三方 MCP 工具沙箱产生的任意 HTTPS 外联，并不属于 OpenAI 推理协议族，它们绕过 AgentKit 直接进入 EgressService 接受域名分流与 SSRF 拦截。

{{< fig "diagrams/01-agentkit-egress-architecture.svg" "AgentKit 与 EgressService 双模块内部子组件协作全景：同步推理经 AgentKit 归一化与亲和路由后入 Egress，私有异步生视频与沙箱外联直连 Egress 受控出网。" >}}

两者的边界与输入输出契约如下表：

| 模块 | 覆盖流量类型 | 核心职责 | 严禁越界的事项 |
|---|---|---|---|
| AgentKit 模型网关 | 同步与 SSE 流式标准 LLM / VLM 推理 | 虚拟凭证鉴权、异构协议归一、有界一致性哈希亲和选路、TTFT 熔断与断流兜底计量 | 不承载视频生成私有异步轮询状态机，不直接管理底层公网 EIP 或跨境专线网卡 |
| EgressService | 全部容器出网（含 AgentKit、TGW 异步提交、MCP 沙箱） | L7 Host / L4 TLS SNI 零解密分流、三通道物理池路由、Dial-Time IP CIDR 校验、按域名舱壁连接池 | 不做 TLS 中间人解密（避免破坏证书校验与引入高昂加解密开销），不解析大模型业务 Token 语义 |

## 2. AgentKit 模型网关：四大核心子组件深度设计

多模态视频创作单次会话动辄持续 20 到 40 轮，每轮携带 15k 至 30k Token 的系统协议、分镜脚本与历史资产摘要。在这个负载特征下，普通 API 代理只要在协议转换、负载均衡或流式计费上留一个缺口，线上就会立刻演变成工具调用解析失败、Prefix KV Cache 击穿或月底账单黑洞。AgentKit 内部由四个紧耦合子组件闭环这些问题。

### 2.1 OpenAI Schema & Stream Normalizer（异构协议与流式分片归一化）

平台后端同时对接火山方舟豆包系列、Claude、GPT、DeepSeek 以及自部署推理集群。即便各厂商都宣称「兼容 OpenAI 接口」，流式 SSE 分片细节依然存在大量破坏性差异，Normalizer 在网关层把所有上游响应收敛为单一确定性契约：

1. **Tool Call delta 分片索引对齐。** 不同厂商在流式吐出多个并行工具调用时，有的仅在首个 chunk 给 `id` 和 `function.name`，后续参数块只带 `index`；有的厂商会省略 `index` 或把多个完整参数拼在同一个 chunk。Normalizer 维护连接级分片状态机，补齐连续 `index` 与 `tool_call_id`，确保下游 Canda 拦截器按固定顺序拼装 JSON 参数。
2. **深度推理链 `reasoning_content` 显式隔离。** 推理模型（如 DeepSeek-R1、豆包思考版、Claude Extended Thinking）对思维链字段命名不一，有的放在独立字段，有的夹在正文的 `<think>` 标签中。Normalizer 统一抽取为独立的 `delta.reasoning_content` 通道，既供前端折叠展示，也防止思考过程污染结构化分镜 JSON 解析。
3. **Structured Output 降级与语法纠偏。** 当 Canda 请求 `response_format: {type: "json_schema"}` 而目标备选厂商仅支持基础 `json_object` 时，Normalizer 自动把 Schema 编译为强约束系统后缀并在流结束前做流式括号平衡校验，剥离厂商偶发包裹的 Markdown 代码块围栏。
4. **错误码与重试语义归一化。** 将各厂商私有的限流、内容审核拒绝、上下文超长与上游 503 统一映射为网关标准错误码（如 `RATE_LIMITED`、`CONTEXT_OVERFLOW`、`UPSTREAM_TTFT_TIMEOUT`），避免业务层写满厂商专属分支。

### 2.2 Bounded-Load Prefix Affinity Router（有界一致性哈希亲和路由）

长上下文 Agent 的输入 Token 成本高度依赖推理引擎的 Prefix KV Cache 命中率。火山方舟与主流云推理集群的 KV Cache 均按 Region 与底层推理副本池驻留，一旦同一会话的第 5 轮请求被无状态负载均衡打到另一个 Region，前 4 轮积累的 25k Token 前缀缓存立即归零，不仅首字延迟（TTFT）翻倍，缓存折扣失效还会直接拉高成本。

{{< fig "diagrams/02-affinity-failover-ring.svg" "有界一致性哈希环按会话锁死主区保 KV Cache，超载 1.25 倍顺延，熔断漂移后写入 15 分钟锁定租约杜绝来回震荡。" >}}

Router 用三项机制在「保缓存」和「高可用」之间取平衡：

1. **三元组亲和哈希键锁定推理落点。** 以 `(tenant_id, session_id, model_family)` 拼出哈希键映射到一致性哈希环（每个物理 Region / Provider 池挂 128 个虚拟节点），让同一会话的多轮推理稳定命中同一后端池，将长会话 Prefix Cache 命中率维持在 75% 至 85% 区间。
2. **1.25 倍有界负载防单点热点打爆。** 纯一致性哈希在头部大工作室并发发起百路分镜任务时容易产生单区热点。Router 引入 Bounded-Load 约束，实时统计各后端池的在途并发数 `inflight`，当主节点满足 `inflight > ceil(1.25 * avg_load)` 时顺时针跳到下一个未超载节点，兼顾负载均衡与最小哈希扰动。
3. **熔断漂移锁定 15 分钟防止半开震荡。** 当主区连续返回 `429` 或触发 TTFT 超时熔断时，Router 将该会话切到备区，同时在 Redis 写入 `pin:{tenant}:{session}:{model} = backup_node` 且设置 `TTL = 900s`。即便主区 2 分钟后恢复健康，已漂移的活跃长会话也不回切，只在备区重建一次 KV Cache 后吃满剩余轮次；恢复后的主区只承接新开启的会话。

### 2.3 KMS Credential Vault & Virtual Consumer Auth（密钥隔离与虚拟凭证鉴权）

在多团队、多业务线共享基础设施的环境下，把厂商真实 AK/SK 散落在 Canda 或 TGW 的环境变量里属于高危反模式。AgentKit 把凭证管理收口为两层隔离：

1. **虚拟 `Consumer Key` 替代原始密钥。** 上游微服务（Canda、TGW、评测任务、离线脚本）只能持有网关签发的虚拟 `Consumer Key`，请求头携带 `X-Consumer-Key` 与业务租户标识，业务容器内存、日志与配置文件中永远不出现任何云厂商或海外模型原始密钥。
2. **细粒度模型白名单与双维度配额。** 每个 `Consumer Key` 绑定显式允许调用的模型白名单、每分钟请求数（RPM）与每分钟 Token 数（TPM）令牌桶。例如普通移动端免费流量通道被严格锁死在低成本模型白名单内，即便上游代码传错参数也无法越权打到昂贵的旗舰推理模型。
3. **KMS 内存驻留与双版本无感轮转。** 真实 AK/SK 加密存放在云 KMS 中，AgentKit 进程启动及定时刷新时仅拉取到加密内存态，禁止落盘或打印至调试日志；换钥期间同时保留 `active` 与 `previous` 两版句柄，待在途长流全部结束后下线旧密钥。

### 2.4 SSE Metering & Mid-Stream Fallback Estimator（流式熔断与断流兜底计量）

大语言模型流式响应的计量难点在于「计费信号在末尾，故障往往发生在中间」。标准 OpenAI SSE 流只在最后一个 `[DONE]` 前的 chunk 附带 `usage` 对象（含 `prompt_tokens`、`cached_tokens`、`completion_tokens`）。一旦跨洋网络抖动、客户端主动点取消、或网关因首字超时切换备区重试，缺失尾包就会导致内部账本漏记。

1. **首字超时（TTFT）分层熔断。** 网关在发出上游请求后启动独立的 TTFT 计时器（常规模型 3.5 秒，深度推理模型按白名单放宽至 8 秒）。超时未收到首字节立即主动断开该路连接并切往备区重试；但一旦首字节已经吐出给下游客户端，严禁网关层静默重试，防止流内容拼接错乱。
2. **每次上游尝试 `attempt` 独立记账。** 同一个用户请求 `request_id` 若经历两次上游调用（如首次超时但上游实际已扣费、第二次备区成功），计量器为每次上游发包生成独立 `attempt_id` 并分别落盘至计费 Kafka 总线，由财务对账任务按 `request_id` 聚合核对上游真实账单。
3. **断流缺失 `usage` 尾包时本地 Tokenizer 兜底估算。** 计量器在流式转发过程中以零拷贝方式旁路累加已透传的文本与 `tool_calls` 增量字节。若上游 TCP 异常复位或客户端提前取消导致未收到 `usage` chunk，立即在异步协程中调用同模型家族本地 Tokenizer（如 `tiktoken` 或对应 SentencePiece 词表）对已发出字节补算 `completion_tokens`，连同请求侧预估的 `prompt_tokens` 上报计费总线，并显式打标 `estimated=true` 与 `disconnect_reason`，供后续监控告警与月度误差校准。

下面这段伪代码汇总了 AgentKit 的亲和选路、15 分钟熔断锁定与 SSE 断流兜底估算主干：

```text
func routeAndMeter(req Request) {
  key := req.TenantID + ":" + req.SessionID + ":" + req.ModelFamily
  node := redis.Get("pin:" + key)
  if node == "" { node = hashRing.PickBounded(key, loadFactor=1.25) }
  for attempt := 1; attempt <= 2; attempt++ {
    stream, err := dialWithTTFT(node, req, ttftTimeout=3500ms)
    if err != nil {
      node = hashRing.NextHealthy(node)
      redis.SetEX("pin:"+key, node, 900s)             // 熔断漂移锁定 15 分钟
      emitBilling(req.ID, attempt, promptEst, 0, estimated=true, err)
      continue
    }
    buf, usage, closedErr := relaySSE(stream)         // 转发并旁路缓存已吐文本
    if usage == nil {                                 // 中途断流缺 usage 尾包
      outTok := localTokenizer(req.ModelFamily).Count(buf)
      emitBilling(req.ID, attempt, promptEst, outTok, estimated=true, closedErr)
    } else { emitBilling(req.ID, attempt, usage.Prompt, usage.Out, estimated=false, nil) }
    return
  }
}
```

## 3. EgressService 零信任出网：四大核心子组件深度设计

当视频 Agent 平台接入第三方 MCP 工具沙箱、外部生视频 API 和用户自定义回调 Webhook 后，出网层同时面临三类棘手问题：云内海量流量误走公网产生高额 NAT 费用、外部厂商要求固定出口 IP 白名单、以及沙箱内的恶意插件或 Prompt 注入试图扫描内网数据库与云主机元数据服务。EgressService 作为所有业务与沙箱容器的唯一出网收敛点（业务与沙箱 Pod 不分配公网网卡且禁止直连宿主机网桥），由四个子组件构成防线。

### 3.1 Envoy L7 Host / L4 TLS SNI Classifier（零解密域名嗅探）

如果在出口网关对所有出向 HTTPS 流量做 TLS 中间人解密（MITM），不仅要在所有容器和第三方沙箱镜像里预埋私有根证书、破坏 Certificate Pinning，还会消耗大量 CPU 在加解密上。EgressService 采用零解密分层分类策略：

1. **明文 HTTP 读七层 `Host` 头，加密 HTTPS 嗅探四层 TLS `ClientHello` SNI。** Envoy 在 TCP 握手后的首包直接解析明文携带的 `server_name`（SNI）扩展字段完成域名匹配，随后以纯四层字节流透传加密载荷，既保留端到端 TLS 校验，又把网关 CPU 开销压到最低。
2. **默认拒绝（Default Deny）与源标签匹配。** 规则表按「源工作负载身份（AgentKit / TGW / 沙箱租户级）+ 目标域名模式」双维匹配。未命中规则表的非白名单域名直接返回 `TCP RST` 或 `403 EgressBlocked`，阻止沙箱内的任意外联与数据外泄。
3. **严禁直接以 IP 字面量绕过 SNI 检查。** 除明确放行的内部 PrivateLink 终端节点外，Classifier 默认拦截所有无 SNI 或 SNI 为裸 IP 地址的 TLS 握手，防止恶意脚本直接写死公网或内网 IP 绕过域名规则表。

### 3.2 Three-Channel Physical Pool（三通道物理网络池）

域名分类完成后，EgressService 将流量绑定到三条物理隔离的出口通道，把成本、合规与跨境稳定性一次性解耦：

| 物理通道 | 匹配域名规则示例 | 底层网络形态 | 核心工程收益 |
|---|---|---|---|
| 通道 1：云内私网 | `*.volces.com`（方舟推理、TOS 对象存储、AI MediaKit） | VPC PrivateLink 内网终端节点 | 免公网出向流量费，绕开 NAT 网关瓶颈，单跳内网延迟低于 2ms |
| 通道 2：国内固定高防 EIP | 国内合作生视频与模型厂商域名、企业客户备案回调域名 | 固定高防弹性公网 IP 池（带冗余主备） | 源 IP 固定可交付合作方配置双向白名单，抗外部 DDoS 反射攻击 |
| 通道 3：海外跨境加速专线 | 海外视频与 LLM 厂商、海外第三方 MCP SaaS 域名 | 合规跨境加速隧道 + 专线出口 | 消除跨洋公网晚高峰丢包与 TCP RST 重置，稳住长 SSE 与大文件上传 |

### 3.3 Dial-Time IP CIDR Guard（建连前单次解析防 DNS Rebinding）

对于允许用户配置自定义 Webhook 或有限放开外部抓取的沙箱场景，单靠域名白名单无法防住 SSRF。攻击者只需注册一个自有域名并配置 `TTL = 0` 的权威 DNS 服务器，首次校验时返回合法公网 IP，几毫秒后真正发起连接时 DNS 翻转返回 `169.254.169.254`（云主机实例元数据服务，可窃取宿主机临时 IAM 凭证）或 `10.0.0.0/8`（内部 Redis / 数据库网段）。

{{< fig "diagrams/03-egress-dns-rebinding-sequence.svg" "EgressService 零解密 SNI 分类与 Dial-Time 单次 DNS 解析校验时序：合法公网 IP 直拨透传，DNS Rebinding 翻转至 169.254.169.254 在 connect 前被硬拦截。" >}}

根除 DNS Rebinding 的唯一办法是消灭「校验时解析」和「建连时解析」之间的时间差（TOCTOU 竞态）：

1. **在自定义 Dialer 内执行唯一一次 DNS 解析。** 严禁业务层先调一次 DNS 校验再把域名交给 HTTP Client；全部解析收口到 EgressService 底层 `DialContext` 中。
2. **全量候选 IP 过私网与元数据黑名单 CIDR。** 强制拦截 `10.0.0.0/8`、`172.16.0.0/12`、`192.168.0.0/16`、`127.0.0.0/8`、`169.254.0.0/16`、`100.64.0.0/10`（CGNAT）、IPv6 回环 `::1/128` 与唯一本地地址 `fc00::/7`（云内 PrivateLink 通道仅对已登记的特定 VPCE IP 段白名单豁免）。
3. **直接对校验通过的字面量 IP 发起 `connect()`。** 校验通过后，Dialer 直接拨号 `resolved_ip:port` 而不是再次传入域名，同时保留原始 SNI 供 TLS 握手验证证书，彻底关闭二次解析窗口。

下面这段伪代码展示防 DNS Rebinding 的自定义 Dialer 核心逻辑：

```text
func safeDialContext(ctx Context, network, addr string) (Conn, error) {
  host, port := splitHostPort(addr)
  ips, err := resolver.LookupIP(ctx, host)            // 建连前唯一一次 DNS 解析
  if err != nil || len(ips) == 0 { return nil, ErrDNSFailed }

  for _, ip := range ips {
    if isBlockedCIDR(ip) && !isAllowedVPCE(host, ip) {
      auditAlert("P0_SSRF_REBINDING", host, ip)
      return nil, ErrEgressCIDRBlocked                // 命中内网/169.254 直接阻断
    }
  }
  target := joinHostPort(ips[0].String(), port)       // 直接拨校验后的字面量 IP
  return rawDialer.DialContext(ctx, network, target)  // 不给二次解析任何窗口
}
```

### 3.4 Per-Domain Bulkhead Pool（按信任域与厂商域名隔离舱壁连接池）

出口代理如果把所有通道与外部厂商放在同一个共享连接池和全局 FD 上限里，任何一个慢依赖都会把整台代理打满。EgressService 沿用舱壁隔离（Bulkhead）模式：

1. **按信任域与目标域名双维切分连接池。** 云内 `*.volces.com`、国内各合作厂商、海外各视频与模型厂商、以及非信任 MCP 沙箱各自拥有独立的最大并发连接数（`max_connections`）、等待队列上限（`max_pending_requests`）与文件描述符配额。
2. **收紧半开连接建连超时与空闲回收。** 海外慢链路容易产生大量停留在 `SYN_SENT` 或 TLS 握手阶段的半开连接。网关对非云内域名强制设置 3 秒 TCP 建连超时、5 秒 TLS 握手超时与 60 秒空闲连接清理，单域名超限时快速失败返回 `503 BulkheadFull`，绝不拖累云内方舟推理的 2ms 通道。

下方交互演练台支持切换「四类出网与亲和流量路径（云内私网 / 国内固定 EIP / 跨境专线 / 恶意 DNS Rebinding 拦截）」与「四大生产雷区排雷对照」，点击标签即可查看逐跳状态与审计日志样本：

<div class="lab-embed lab-egress">
<iframe src="/lab/video-agent-agentkit-egress-infra-deep-dive/explorer.html" title="AgentKit 亲和网关与 EgressService 出网路径交互演练台" loading="lazy"></iframe>
<div class="lab-link"><a href="/lab/video-agent-agentkit-egress-infra-deep-dive/explorer.html" target="_blank" rel="noopener">在新窗口打开出网与亲和演练台 ↗</a></div>
</div>

## 4. 通信底座特有的四个生产大坑拆解

这四个故障在低并发联调阶段几乎不会暴露，但只要平台进入真实多模态视频并发生产，就会按固定物理规律必然触发。

### 4.1 坑一：多通道轮询负载均衡打散 Prefix KV Cache 导致账单涨 5 倍

1. **必然触发条件。** 为提升高可用或均摊配额，模型网关对同一模型家族挂载了 4 个 Region 或多个上游推理池，但采用默认的无状态 Round-Robin 或随机加权分发；同时视频创作单会话长达 20 轮以上，每轮携带 20k Token 以上的固定系统提示与历史消息。
2. **规避实现。** 上线 `Bounded-Load Prefix Affinity Router`，按 `(tenant_id, session_id, model_family)` 一致性哈希固定路由落点，单节点超 1.25 倍均值才顺延；触发 429 或 TTFT 熔断切备区时写入 15 分钟漂移锁定租约，恢复后旧会话不回切。
3. **设计原因。** 大模型推理集群的 Prefix KV Cache 属于有状态显存与本地分级缓存，跨 Region 或跨独立推理池无法共享。4 节点轮询会让缓存命中率从 80% 跌至不足 20%，每轮都触发全量 Prefill 计算，输入账单失去缓存折扣直接膨胀 3 到 5 倍，且首字延迟同步恶化。

### 4.2 坑二：SSE 中途断流与重试缺失 `usage` 尾包引发成本漏记

1. **必然触发条件。** 创作者在移动 App 弱网下频繁点「停止生成」打断长分镜推理，或海外跨境链路在吐出 1500 Token 后突发 TCP Reset；此外网关在首字超时后自动发起了二次重试，而计费埋点只监听正常结束的 `[DONE]` 前最后一个 `usage` chunk。
2. **规避实现。** 在 `SSE Metering & Mid-Stream Fallback Estimator` 中为每次上游发包分配独立 `attempt_id` 分别记账；流转发期间旁路累加已输出文本，连接异常关闭且缺失 `usage` 尾包时，立即用同模型家族本地 Tokenizer 补算输出 Token 并标 `estimated=true` 推送计费总线。
3. **设计原因。** 上游推理厂商对已经生成的半截流和超时前已执行的 Prefill 照常计费，并不因客户端中途断开而免单。若网关只在流完整结束时记账，高并发抽卡与频繁取消场景下，平台内部扣费账本与月底云厂商结算账单之间会出现 10% 至 25% 的成本黑洞。

### 4.3 坑三：域名白名单被 DNS Rebinding 绕过穿透内网与云元数据接口

1. **必然触发条件。** 平台允许第三方 MCP 插件或团队自定义回调域名出网，安全校验代码先在应用层调一次 `net.LookupIP(domain)` 确认不是私网 IP，随后把原始 `https://domain/...` 交给标准 HTTP Client 发起请求；攻击者控制该域名的权威 DNS 并设置 `TTL = 0`。
2. **规避实现。** 在 `EgressService` 的 `Dial-Time IP CIDR Guard` 中接管底层 `DialContext`，建连前只执行一次 DNS 解析并校验全部返回 IP 不落入私网、回环及 `169.254.0.0/16` 元数据段，校验通过后直接对字面量 IP 发起 `connect()`，禁止任何二次域名解析。
3. **设计原因。** 先查后连的写法存在典型的 TOCTOU 竞态窗口：攻击者 DNS 第一次回复公网 IP 骗过应用层校验，几毫秒后 HTTP Client 二次解析时翻转回复 `169.254.169.254`。一旦请求打通云主机元数据接口，沙箱内的不可信代码就能直接读走宿主机绑定角色的临时安全凭证，造成整集群横向失陷。

### 4.4 坑四：单家海外视频厂商丢包半开连接耗尽共享出口池拖死云内方舟流量

1. **必然触发条件。** `EgressService` 未做分域名资源隔离，云内方舟推理、国内合作厂商与海外生视频 API 共用同一套全局连接池、工作线程与进程 FD 上限；某晚高峰海外某家生视频厂商接口严重丢包，大量 TCP 连接卡在握手或 60 秒读超时状态持续堆积。
2. **规避实现。** 启用 `Per-Domain Bulkhead Pool`，按信任域（云内 / 国内 EIP / 海外专线 / 非信任沙箱）与具体厂商域名分配独立连接上限、排队上限与 3 秒建连超时，单个外部域名池满立即快速拒绝并触发熔断告警。
3. **设计原因。** 根据排队论与利特尔法则，当慢依赖响应时间从 200ms 恶化到 30 秒时，即便请求速率不变，占用的并发连接数也会瞬间放大 150 倍。在共享出口池模型下，一家边缘海外厂商的半开连接足以在几十秒内吸干代理节点的全部 FD 与 worker，导致原本走 VPC 内网 2ms 可达的火山方舟主干推理全部因拿不到本地 socket 而雪崩。

## 5. 上线前验收与线上排障速查表

通信底座上线前与日常值班排障可直接对照下表逐项核验：

| 检查域 | 核心指标或验证动作 | 验收基线 / 告警红线 | 线上异常时的优先排查路径 |
|---|---|---|---|
| 亲和路由与缓存 | 压测同一 `session_id` 连续 20 轮对话的 `prompt_cache_hit_ratio` | 命中率高于 75%；主区模拟 429 后 15 分钟内不回切 | 检查请求头是否遗漏 `session_id`、Block 1/2 是否混入时间戳、Redis `pin:*` 租约写入是否报错 |
| 协议归一化 | 覆盖方舟、Claude、GPT、DeepSeek 并行 Tool Call 与思考链回放 | 0 次 JSON 截断或 `tool_call_id` 错位 | 抓取 Normalizer 原始上游 SSE chunk 日志，核对厂商是否变更 delta `index` 规则 |
| 断流与重试计量 | 压测主动中途掐断 SSE 与注入首字超时 | `estimated=true` 占比低于 1.5%；`attempt` 账单偏差低于 0.5% | 对比 `sse_missing_usage_fallback_count` 突增时段与跨境专线丢包监控，检查本地词表版本 |
| 零信任与防 Rebinding | 构造 `TTL=0` 测试域名翻转指向 `169.254.169.254` 与 `10.0.0.1` | 100% 在 `connect()` 前返回 `EgressBlocked`，元数据侧抓包为 0 | 核查业务/沙箱 Pod 是否误绑公网网卡、是否绕过 Egress 代理或走直连宿主机网桥 |
| 物理通道与舱壁池 | 模拟单家海外厂商丢包 100% 并持续发压 3 分钟 | 云内 `*.volces.com` P99 延迟波动低于 5ms，0 笔误伤超时 | 查看 `egress_pool_utilization{domain}` 与 `bulkhead_rejected_total`，确认未共用全局连接上限 |
| 密钥安全与轮转 | 扫描业务容器镜像、环境变量与日志，演练 KMS 双版本换钥 | 业务侧 0 条原始 AK/SK 泄露；换钥期间 0 笔在途长流失败 | 检查 `gitleaks` 扫描与 KMS 内存刷新日志，确认旧版本句柄延迟下线窗口覆盖最长 SSE 耗时 |
