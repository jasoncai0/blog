---
title: "字节跳动 Agent 面试第三篇：生产稳定性与场景设计六题深挖"
date: 2026-12-27T12:50:00+08:00
summary: "独立整理字节 Agent 二三面里偏生产稳定性的六类题：会话与运行轨迹的四张表设计、上游模型 429 与超时的分类重试和熔断切换、带环检测与失败传播的 DAG 工具调度器手撕、Prompt 与模型版本的影子流量与按会话灰度、长程任务的外置待办清单与子目标验收、基于 GenAI 语义约定的可观测性与计费口径。两段 Go 代码均经 go test -race 验证。"
description: "字节跳动 Agent 研发二三面生产稳定性专题：会话存储表结构与 keyset 分页、上游错误分类与全抖动退避及重试预算、熔断与对冲请求、DAG 工具调度器手撕、Prompt 版本影子流量与自动回滚、长程任务规划与假完成检测、OpenTelemetry GenAI 语义约定与尾采样、计费为何不能读 Trace。"
tags: ["agent", "harness", "architecture", "concurrency"]
---

字节 Agent 面试到二面后半程和三面，问题会从「Agent 怎么跑起来」转到「Agent 上线后出了事怎么办」：数据怎么存、上游模型挂了怎么扛、新 Prompt 怎么安全上线、跑几十分钟的任务怎么不跑偏、出了问题怎么查和怎么算钱。本篇把这六类题各拆成主问题加三层追问，其中两道手撕题给出可运行的 Go 实现。

这一篇可以独立阅读，面向准备 Agent 研发二三面、或者正在把 Agent 从演示推到生产的后端工程师。选题来自 2025–2026 年公开面经里反复出现、但在本站前两篇（[十一道工程关卡](/posts/bytedance-agent-engineering-interview-deep-dive.html)、[手撕代码与记忆生命周期](/posts/bytedance-agent-interview-handcode-memory-harness.html)）中没有展开的方向；文中的阈值（重试预算 10%、熔断错误率 50%、灰度回滚线 2 个百分点等）是常见的工程起点值，需要按自己业务的基线校准，不是任何团队的内部标准。两段 Go 代码在 Go 1.27 下通过 `go vet` 与 `go test -race`（连跑 3 轮）。

## 一、会话与运行轨迹存储：四张表、分页与写入幂等

「Agent 的对话和执行过程怎么存」是二面高频的落地题，面试官看的是能否把对话消息与执行轨迹分开建模，并且同时解决分页、幂等、大字段和成本统计四个问题。

最常见的错误答案是一张 `session` 表加一个 `messages` JSON 列。它在演示阶段能用，上线后有三个问题：每追加一轮都要整列读出再写回，写放大随会话长度线性增长；两个请求同时追加时后写的覆盖先写的；前端向上翻历史无法按消息分页。生产上拆成四张表：

```sql
CREATE TABLE agent_session (
  id            BIGINT PRIMARY KEY,
  tenant_id     BIGINT NOT NULL,
  user_id       BIGINT NOT NULL,
  title         VARCHAR(200) NOT NULL,
  last_seq      INT NOT NULL DEFAULT 0,
  last_preview  VARCHAR(200) NOT NULL DEFAULT '',  -- 冗余，列表页不再逐个查消息
  version       INT NOT NULL DEFAULT 0,            -- 乐观锁
  created_at    DATETIME(3) NOT NULL, updated_at DATETIME(3) NOT NULL, deleted_at DATETIME(3) NULL,
  KEY idx_user_updated (tenant_id, user_id, updated_at, id)
);

CREATE TABLE agent_message (
  id            BIGINT PRIMARY KEY,
  session_id    BIGINT NOT NULL,
  seq           INT NOT NULL,
  client_msg_id VARCHAR(64) NOT NULL,  -- 客户端幂等键，防网络重试重复落库
  role          TINYINT NOT NULL,
  token_count   INT NOT NULL,
  content       TEXT NULL,             -- ≤ 16 KB 内联
  blob_ref      VARCHAR(255) NULL,     -- 超过则写对象存储，这里只存指针
  created_at    DATETIME(3) NOT NULL,
  UNIQUE KEY uk_session_seq (session_id, seq),
  UNIQUE KEY uk_session_client_msg (session_id, client_msg_id)
);
-- agent_run：一次完整执行，含 model、prompt_version、各类 token 数、cost_micros（微美元整数，×10⁻⁶ 避开浮点误差）、epoch（分布式锁单调递增纪元号）
-- agent_step：单步 LLM 或工具调用，UNIQUE (run_id, step_seq) 与 UNIQUE (idempotency_key)
```

{{< fig "diagrams/01-session-schema.svg" "会话、消息、执行、步骤四张表按 session_id 共同分片，大字段外置对象存储，计费只读 agent_run" >}}

围绕这套表结构，面试官会追三层：

1. **两个唯一键分工：`(session_id, client_msg_id)` 管幂等，`(session_id, seq)` 管保序与分页。** `seq` 由服务端用乐观锁 `UPDATE agent_session SET last_seq = last_seq + 1, version = version + 1 WHERE id = ? AND version = ?` 递增分配，因此客户端超时重发会拿到新 `seq`，单靠 `seq` 拦不住重复提交；靠客户端随请求携带的 `client_msg_id` 撞唯一键直接返回首次结果。前端向上翻历史走 keyset（游标）分页 `WHERE session_id = ? AND seq < ? ORDER BY seq DESC LIMIT 50`，只扫唯一索引，避开 `OFFSET` 深分页。
2. **列表页的 N+1 用写时冗余消掉。** 「我的会话」列表要显示每个会话的最后一句话，逐个会话去查最新消息会让 SQL 条数随列表长度增长；写消息时在同一事务里更新 `last_preview` 和 `updated_at`，列表页只查 `agent_session` 一张表，按 `(tenant_id, user_id, updated_at, id)` 做 keyset 分页。
3. **四张表用同一个分片键 `session_id`。** 一次会话的消息、执行和步骤落在同一分片，读写一个会话不跨库；工具参数这类只写不查的数据存成带 `schema_version` 的 payload，不对它建索引或做条件查询，需要按工具名、状态筛选的字段单独成列；会话 90 天无活动后整体归档到对象存储，在线库只保留热数据。

## 二、上游模型不稳定：错误分类、全抖动退避、重试预算与熔断切换

模型厂商返回 429 或超时时，正确的处理顺序是先判断该不该重试，再判断还能不能重试，最后才是等多久；只答「指数退避」会被追问到故障期流量放大。

{{< fig "diagrams/02-upstream-retry-breaker.svg" "上游出错时按状态码、流式是否已开始、重试预算三道判定决定重试与否，熔断器按厂商与模型独立维护三种状态" >}}

下面是请求级的重试执行器，熔断器和多厂商切换放在它外层：

```go
type UpstreamError struct {
	Status      int
	RetryAfter  time.Duration
	StreamBegan bool // 流式响应已向客户端发出首个 token
}

// 429、5xx、超时可重试；400 参数错、401 鉴权、上下文超长不可重试；
// 流式已开始向用户输出后不可透明重试，否则用户会看到重复内容。
func retryable(err error) bool {
	var ue *UpstreamError
	if errors.As(err, &ue) {
		if ue.StreamBegan {
			return false
		}
		return ue.Status == 429 || ue.Status >= 500
	}
	return errors.Is(err, context.DeadlineExceeded)
}

// tryRetry：重试数不超过请求数 × ratio，另留 10 次最低额度供冷启动使用；
// 生产环境需给 requests/retries 加 60 秒滑动时间窗，防止长运行进程攒下巨量历史基数。
func (b *RetryBudget) tryRetry() bool {
	b.mu.Lock()
	defer b.mu.Unlock()
	if b.retries+1 > b.requests*b.ratio+10 {
		return false
	}
	b.retries++
	return true
}

// Do 失败时按 full jitter 退避：wait = rand(0, min(Cap, Base*2^n))，
// 服务端给了 Retry-After 时取二者较大值；等待期间响应 ctx 取消。
func Do(ctx context.Context, p Policy, call func(ctx context.Context) error) error {
	if p.Budget != nil {
		p.Budget.onRequest()
	}
	var err error
	for attempt := 0; attempt < p.MaxAttempts; attempt++ {
		if err = call(ctx); err == nil || !retryable(err) {
			return err
		}
		if attempt == p.MaxAttempts-1 || (p.Budget != nil && !p.Budget.tryRetry()) {
			return err
		}
		ceil := p.Cap
		if attempt < 30 && p.Base<<attempt > 0 && p.Base<<attempt < ceil {
			ceil = p.Base << attempt
		}
		wait := time.Duration(rand.Int63n(int64(ceil) + 1))
		var ue *UpstreamError
		if errors.As(err, &ue) && ue.RetryAfter > wait {
			wait = ue.RetryAfter
		}
		if serr := p.Sleep(ctx, wait); serr != nil {
			return serr
		}
	}
	return err
}
```

测试覆盖了五种情况：429 带 `Retry-After: 2s` 时等待取 2 秒、400 只调一次、流式已开始的 503 只调一次、500 重试到上限且每次等待不超过当次上界、上下文 20 毫秒超时后立即返回。重试预算那条测试最能说明问题：1000 个请求全部失败、每个最多试 3 次，无预算时上游要承受 3000 次调用，有 10% 预算时实际不超过 1110 次。追问集中在：

1. **全抖动比「固定指数加小随机数」更能打散重试。** 一批请求在同一秒失败，固定退避会让它们在第 1、2、4 秒整齐地再撞一次；全抖动在 `[0, 上界]` 内均匀取值，重试时间分布在整个窗口里。
2. **熔断器按「厂商 × 模型」粒度维护，打开后切备用模型。** 10 秒窗口内请求不少于 20 次且错误率超过 50%（或 429 占比超过 30%）时打开，30 秒后进入半开放 5 个探测请求，全部成功才关闭。切备用模型前要经过协议适配层：工具 Schema 格式、`system` 字段位置、停止原因枚举各家不同；备用模型的前缀缓存（服务端按前缀完全匹配复用 KV Cache，前缀一变即失效）是冷的，切换后首字延迟会上升，告警阈值要预留这段余量。
3. **对冲请求只用于短的纯生成请求。** 到 P95 时间点还没收到首字，就向备用厂商再发一份，先到者胜、另一份立即取消；代价是最多双倍输入费用，所以长上下文请求不做，带写副作用的工具调用不做。

## 三、手撕：带环检测与失败传播的 DAG 工具调度器

规划阶段一次输出多个带依赖的工具调用后，需要一个调度器按依赖并发执行；这道题的评分点是环检测、并发上限、上游失败时下游跳过而无关分支继续、以及 panic 隔离。

它是上一篇「并行工具执行器」的进阶版：上一篇处理的是同一轮里互不依赖的调用，这里处理调用之间有先后关系的情况。

```go
// RunDAG 按依赖并发执行：先用 Kahn 算法检测环，依赖全部成功时启动节点；
// 任一上游失败则下游标记 Skipped，无关分支照常执行。maxConc 限制同时运行数。
func RunDAG(ctx context.Context, nodes []Node, maxConc int) (map[string]NodeResult, error) {
	if maxConc <= 0 {
		maxConc = 1
	}
	// …构建 byID、indeg（对 Deps 去重后计入度）、children（下游列表），校验重复 ID 与未知依赖…
	if hasCycle(nodes, indeg, children) {
		return nil, ErrCycle
	}
	var (
		mu      sync.Mutex
		wg      sync.WaitGroup
		results = make(map[string]NodeResult, len(nodes))
		remain  = make(map[string]int, len(nodes)) // 剩余未完成的上游数
		sem     = make(chan struct{}, maxConc)
	)
	for id, d := range indeg {
		remain[id] = d
	}
	var start func(id string)
	var settle func(id string, r NodeResult) // 持锁调用：记录结果并推进下游
	settle = func(id string, r NodeResult) {
		results[id] = r
		for _, c := range children[id] {
			if _, done := results[c]; done {
				continue // 已被另一个失败的上游标记为跳过
			}
			if r.Status != Succeeded {
				settle(c, NodeResult{Status: Skipped, Err: fmt.Errorf("upstream %s not succeeded", id)})
				continue
			}
			if remain[c]--; remain[c] == 0 {
				start(c)
			}
		}
	}
	start = func(id string) {
		n := byID[id]
		inputs := make(map[string]string, len(n.Deps))
		for _, d := range n.Deps {
			inputs[d] = results[d].Output // 上游输出作为本节点输入
		}
		wg.Add(1)
		go func() {
			defer wg.Done()
			var out string
			var err error
			select {
			case sem <- struct{}{}:
				out, err = safeRun(ctx, n, inputs) // 内部 recover，panic 转成 Failed
				<-sem
			case <-ctx.Done():
				err = ctx.Err() // 取消时不死等并发槽位
			}
			r := NodeResult{Status: Succeeded, Output: out}
			if err != nil {
				r = NodeResult{Status: Failed, Err: err}
			}
			mu.Lock()
			settle(id, r)
			mu.Unlock()
		}()
	}
	mu.Lock()
	for _, n := range nodes {
		if indeg[n.ID] == 0 {
			start(n.ID)
		}
	}
	mu.Unlock()
	wg.Wait()
	return results, nil
}
```

测试用例是 6 个节点：A、B、E 无依赖，C 依赖 A，D 依赖 B 和 C，F 依赖 D，其中 B 返回错误。结果是 C 拿到 A 的输出、D 与 F 被跳过、E 正常完成，峰值并发不超过 2；另有环检测、未知依赖、panic 节点三组用例。面试官会追问：

1. **环检测要在执行前做完。** 边执行边检测的话，环上的节点入度永远到不了 0，调度器会卡在 `wg.Wait()`；Kahn 算法出队节点数小于总数即有环，直接把错误返回给模型让它重新规划。
2. **`settle` 在锁内递归，所以跳过的传播是原子的。** 一个节点有两个上游时，先失败的上游把它标记为跳过，后成功的上游看到 `results[c]` 已存在就不再启动它，不会出现「已跳过又被执行」。
3. **失败后要不要继续跑无关分支，取决于结果怎么用。** 这里选择继续，因为模型拿到「E 成功、B 失败、D 和 F 跳过」后可以只针对 B 重新规划；如果业务要求全有或全无（例如一组写操作），就在第一个失败时取消 `ctx`，并对已成功的写操作执行补偿。

## 四、Prompt 与模型版本发布：离线门禁、影子流量、按会话灰度与自动回滚

「新 Prompt 上线后效果变差怎么办」的标准答案是把 Prompt 当作代码发布：版本化、上线前有评测门禁、上线中有自动判定的回滚条件；只答「人工观察一下再全量」会被认为没有生产经验。

{{< fig "diagrams/03-release-pipeline.svg" "Prompt 与模型版本依次经过离线门禁、影子流量和按会话粘性的四级灰度，任一级触发回滚条件即自动退回上一版本" >}}

流程本身不难，追问集中在三个容易出事故的细节：

1. **影子流量里的写副作用工具必须替换成桩。** 影子请求复制了真实用户的输入，新版本如果真的调用了「发通知」「创建工单」「扣额度」，用户会收到两份；影子环境只记录调用意图（工具名和参数），由裁判模型（LLM-as-a-Judge，独立模型按检查清单自动打分）对新旧版本的调用意图和最终回答做成对比较。
2. **按会话加实验盐值分流，不按请求分流。** 同一会话前后两轮落到不同版本，提示词前缀不同会让前缀缓存全部失效，模型的说话方式也会前后不一致；用 `hash(experiment_id, session_id)` 决定版本（加实验盐值防止多个实验永远撞上同一批用户），并把 `prompt_version` 写进 `agent_run`，事后每条坏例都能定位到版本。
3. **回滚条件要和基线同时段对比。** 任务成功率下降超过 2 个百分点、5 秒内撤销或重新生成的比例上升超过 30%、单任务成本或 P95 延迟上升超过 20%、工具参数校验失败率翻倍，任一触发即自动回滚；对比基线取同一时段未进灰度的流量，避免把晚高峰的正常波动误判为版本问题。换基座模型时前一个小时仅放宽首字延迟阈值给前缀缓存预热，错误率与成功率回滚线依然实时生效。

## 五、长程任务规划：外置待办清单、子目标验收与预算分配

跑几十分钟的长程任务最常见的两种失败是「做着做着忘了目标」和「没做完就宣布完成」；前者靠把计划外置成结构化状态解决，后者靠独立于模型的验收检查解决。

以「把一个模块从 Python 迁移到 Go」这类 40 步以上的任务为例，面试官通常这样追：

1. **待办清单存成运行时状态，每轮注入在上下文末尾。** 计划只写在第 3 轮的模型回复里，几十轮之后会被压缩摘要吃掉，模型逐渐偏离原始目标。做法是把清单存进 `agent_run` 关联的状态（每项包含描述、状态、验收条件），每轮把当前清单附在最后一条消息尾部：放在末尾一是模型对最近的内容关注度最高，二是不改动前缀，保住前缀缓存通常能把多步任务的输入费用压降 60%–70%（完整成本算例见[上一篇第六节](/posts/bytedance-agent-interview-handcode-memory-harness.html)）。
2. **每个子目标带可执行的验收条件，由运行时去检查。** 「迁移 `parser` 模块」的验收条件是「`go test ./parser/...` 通过且覆盖原有 12 个测试用例」；模型声称完成时，运行时自己执行验收命令，失败就把输出作为观测值退回，不接受模型的自我报告，直接拦住「假完成」。
3. **预算按子目标分配，超支触发重新规划。** 总预算（例如 200 步、300 万 tokens）在规划时按子目标拆开，单个子目标连续 2 次验收失败或超出自身预算的 150%，就暂停执行并让模型基于当前进度重新规划剩余部分，避免硬失败白费前序进度；涉及删除文件、推送代码这类不可逆动作前设人工确认点，确认卡片直接展示已完成的子目标清单与验收结果，免去人工通读几十轮对话。

## 六、可观测性与成本归因：GenAI 语义约定、尾采样与计费口径

「线上 Agent 怎么监控、钱怎么算到每个租户头上」这道题的关键区分点是：Trace 用来排查问题，可以采样；计费和成本归因必须来自全量的运行记录，不能读 Trace。

可观测性部分按 OpenTelemetry 的生成式 AI 语义约定建 Span 树：一次 Agent 执行是根 Span，下面挂每次模型调用和每次工具执行，属性名用约定里的标准字段（如 `gen_ai.request.model`、`gen_ai.usage.input_tokens`、`gen_ai.usage.output_tokens`、`gen_ai.response.finish_reasons`），再补上业务自己的 `tenant_id`、`prompt_version` 和缓存命中 token 数。好处是换观测后端时不用改埋点。追问有三层：

1. **用尾采样保留有问题的 Trace。** 全量保存每次执行的 Trace 成本过高，但头采样（请求开始时按比例决定）会把少数出问题的执行一并丢掉；尾采样在执行结束后决定：报错的、耗时超过 P99 的、成本超过中位数 3 倍的、用户点了踩或立即重新生成的全部保留，其余按 5% 抽样。
2. **提示词和回复正文不进 Span 属性。** 正文体积大且含用户隐私，放进 Span 会让观测系统变成一个没有访问控制的敏感数据库；正文写入单独的内容存储，保留 7 天、访问留审计日志，Span 里只放内容 ID。
3. **成本归因从 `agent_run` 全量表按租户和天汇总。** Trace 经过尾采样后只剩一部分，用它算账一定少算；`agent_run` 每次执行都写，包含输入、缓存命中、输出三类 token 数和按当时价格算出的 `cost_micros`（微美元整数），按 `(tenant_id, 日期)` 汇总即为账单口径。告警看两个比率：单任务平均成本较 7 日均值上升超过 50%，以及循环熔断（Agent 陷入重复工具调用触发步数上限强停）触发率，前者通常意味着缓存命中率掉了，后者意味着某个版本让模型陷入重复调用。

这六类题建议按「先给结论和判定条件，再给数字，最后讲反例」的顺序准备口述稿，每题控制在 3 分钟；两段代码各默写一遍，重点练环检测、`settle` 的跳过传播和重试预算三处最容易写错的地方。
