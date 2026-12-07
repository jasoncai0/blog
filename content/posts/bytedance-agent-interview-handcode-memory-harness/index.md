---
title: "字节跳动 Agent 面试续篇：三道手撕代码、记忆生命周期与 Harness 扩展机制"
date: 2026-12-07T14:20:00+08:00
summary: "接上篇十一道工程关卡，补齐字节 Agent 面试里另一半高频题：带 TTL 的线程安全 LRU、跨 chunk 边界的流式标签解析器、令牌桶与并行工具执行器三道可运行的 Go 手撕代码，以及长期记忆的写入门控与删除权级联、Skill/Hook/Subagent 与 MCP/A2A 的分工、延迟预算与单任务成本账、项目深挖的五个固定追问。"
description: "字节跳动 Agent 研发面试续篇：三道经 go test -race 验证的手撕代码（LRU+TTL、流式标签状态机、令牌桶与并行工具调用），记忆生命周期（幂等 Upsert、时序图失效边、crypto-shredding 删除权），Harness 扩展机制，并行 DAG 与投机解码的延迟账，Prompt Cache 成本公式和项目深挖作答结构。"
tags: ["agent", "harness", "memory", "concurrency"]
---

字节 Agent 面试每一轮都留 20–25 分钟写代码，题目几乎都是 Agent 运行时里真实存在的组件；本篇给出三道高频题的可运行 Go 实现，再补四类上篇没有展开的追问：长期记忆、Harness 扩展机制、延迟与成本账、项目深挖。

这是[《字节跳动 Agent 研发面试考什么：十一道生产级工程关卡与三层追问拆解》](/posts/bytedance-agent-engineering-interview-deep-dive.html)的续篇，面向已经读过上篇、准备进入写代码和项目深挖环节的候选人。题目来源同上篇（2025–2026 年牛客、知乎、小红书公开面经），三段代码均在 Go 1.27 下通过 `go vet` 与 `go test -race`；成本与延迟数字是为说明计算方法设定的示例值，不是任何厂商的实测或报价。读完后你可以直接默写这三段代码，并按文中的作答结构回答记忆、扩展机制和项目复盘类问题。

## 一、手撕 1：带 TTL 的线程安全 LRU 缓存

这道题考的是三件事能不能同时写对：哈希表加双向链表的 O(1) 淘汰、过期项的惰性删除与定期回收、并发安全；面试官最常追加的是 TTL 抖动和单次持锁时长。

Agent 系统里它对应工具结果缓存和会话元数据缓存。下面的实现用标准库 `container/list` 承担双向链表，把精力留给边界：

```go
type entry struct {
	key      string
	val      any
	expireAt time.Time // 零值表示永不过期
}

type TTLCache struct {
	mu    sync.Mutex
	cap   int
	ll    *list.List // 头部最新，尾部最旧
	items map[string]*list.Element
	now   func() time.Time // 测试时注入假时钟
	stop  chan struct{}
}

// Put 的 ttl 叠加 0–10% 随机抖动，避免同批写入在同一秒集中过期打穿下游。
func (c *TTLCache) Put(key string, val any, ttl time.Duration) {
	var exp time.Time
	if ttl > 0 {
		jitter := time.Duration(rand.Int63n(int64(ttl)/10 + 1))
		exp = c.now().Add(ttl + jitter)
	}
	c.mu.Lock()
	defer c.mu.Unlock()
	if el, ok := c.items[key]; ok {
		e := el.Value.(*entry)
		e.val, e.expireAt = val, exp
		c.ll.MoveToFront(el)
		return
	}
	if c.ll.Len() >= c.cap {
		c.removeElement(c.ll.Back())
	}
	c.items[key] = c.ll.PushFront(&entry{key: key, val: val, expireAt: exp})
}

func (c *TTLCache) Get(key string) (any, bool) {
	c.mu.Lock()
	defer c.mu.Unlock()
	el, ok := c.items[key]
	if !ok {
		return nil, false
	}
	e := el.Value.(*entry)
	if !e.expireAt.IsZero() && c.now().After(e.expireAt) {
		c.removeElement(el) // 惰性删除
		return nil, false
	}
	c.ll.MoveToFront(el)
	return e.val, true
}

// janitor 每轮从尾部最多扫 64 个元素，限制单次持锁时长。
func (c *TTLCache) janitor(every time.Duration) {
	t := time.NewTicker(every)
	defer t.Stop()
	for {
		select {
		case <-c.stop:
			return
		case <-t.C:
			c.mu.Lock()
			now := c.now()
			for el, n := c.ll.Back(), 0; el != nil && n < 64; n++ {
				prev := el.Prev()
				if e := el.Value.(*entry); !e.expireAt.IsZero() && now.After(e.expireAt) {
					c.removeElement(el)
				}
				el = prev
			}
			c.mu.Unlock()
		}
	}
}
```

`removeElement` 只做两件事：`ll.Remove(el)` 与 `delete(items, key)`。测试用 16 个协程各做 2000 次读写并开 `-race`，容量始终不超过上限。面试官会接着问：

1. **只靠惰性删除会让冷 key 永远占内存。** 一个写入后再没被读过的过期项，Get 永远碰不到它，所以必须配 janitor；janitor 从尾部扫是因为尾部是最久未访问的元素，过期概率最高。
2. **单把互斥锁在高并发下成为瓶颈时改分段。** 按 `hash(key) % 16` 拆成 16 个独立的 `TTLCache` 分片，每片自己的锁和链表，代价是 LRU 只在分片内精确，全局淘汰顺序变成近似。
3. **Get 也要拿写锁。** 因为 `MoveToFront` 会改链表，换成读写锁的 `RLock` 会出数据竞争；想让读不阻塞，可改成 CLOCK 近似算法，用访问位代替移动节点。

## 二、手撕 2：跨 chunk 边界的流式标签解析器

模型流式输出 `<thought>…</thought>` 时，标签会被切在两个网络包之间；解析器要在不延迟正文首字的前提下，把半截标签扣住到下一个 chunk 再判断。

常见错误写法是每来一个 chunk 就对累积缓冲区做一次 `strings.Index`，这样要么把 `"<tho"` 当正文吐给用户，要么为了保险整段缓存到流结束，首字延迟退化成整段生成时间。正确做法是两状态机加尾部暂存：

```go
type TagParser struct {
	inThought bool
	pending   string // 可能是标签前缀的尾巴
}

func (p *TagParser) Feed(chunk string) []Event {
	buf := p.pending + chunk
	p.pending = ""
	var out []Event
	for len(buf) > 0 {
		tag, kind := "<thought>", "text"
		if p.inThought {
			tag, kind = "</thought>", "thought"
		}
		if i := strings.Index(buf, tag); i >= 0 {
			if i > 0 {
				out = append(out, Event{kind, buf[:i]})
			}
			buf = buf[i+len(tag):]
			p.inThought = !p.inThought
			continue
		}
		keep := partialSuffix(buf, tag)
		if emit := buf[:len(buf)-keep]; emit != "" {
			out = append(out, Event{kind, emit})
		}
		p.pending = buf[len(buf)-keep:]
		break
	}
	return out
}

// partialSuffix 返回 s 的最长后缀长度，该后缀同时是 tag 的真前缀。
func partialSuffix(s, tag string) int {
	max := len(tag) - 1
	if len(s) < max {
		max = len(s)
	}
	for n := max; n > 0; n-- {
		if strings.HasSuffix(s, tag[:n]) {
			return n
		}
	}
	return 0
}
```

`Flush()` 在流结束时把残留的 `pending` 按当前状态原样吐出。测试把 `"hi <thought>plan A < B</thought>answer: 3 < 5<"` 在每一个字节位置切成两段、以及逐字节喂入，输出都等于正文 `"hi answer: 3 < 5<"` 加思考 `"plan A < B"`。

{{< fig "diagrams/01-tagparser-states.svg" "流式标签解析器在 TEXT 与 THOUGHT 两态间切换，只扣住可能构成标签前缀的尾巴，其余字符立即吐出" >}}

追问集中在三处：

1. **暂存长度有上界，所以首字延迟有上界。** 最多扣住 `len(tag) - 1` 个字节；`"3 < 5"` 里的 `"< "` 不是任何标签的前缀，会立刻作为正文吐出。
2. **扩展到流式 JSON 时，状态从 2 个变成一个栈。** 需要跟踪当前是否在字符串内、是否处于转义、括号嵌套深度；前端要展示部分参数时，按栈逆序补齐引号和括号得到一个临时可解析的对象，下一个 chunk 到来后丢弃重算。
3. **模型输出被 Markdown 代码栅栏包住时，把栅栏当成第三种标签。** 在同一状态机里加一个 `IN_FENCE` 状态，栅栏外的说明文字按正文吐出，栅栏内的内容交给 JSON 解析器。

## 三、手撕 3：令牌桶与并行工具执行器

这道题通常分两问：先写一个按 Token 数扣减的限流器，再写一轮内多个互不依赖的工具调用怎么并发执行；评分点是限并发、单调用超时、部分失败不连坐和 panic 隔离。

令牌桶用惰性补充，不起后台协程，`AllowN` 的参数直接传本次请求的预估词元数，就成了上篇讲的 TPM 限流：

```go
func (b *TokenBucket) AllowN(n float64) bool {
	b.mu.Lock()
	defer b.mu.Unlock()
	now := b.now()
	b.tokens += now.Sub(b.last).Seconds() * b.rate
	if b.tokens > b.burst {
		b.tokens = b.burst
	}
	b.last = now
	if b.tokens < n {
		return false
	}
	b.tokens -= n
	return true
}

// RunParallel 并发执行同一轮里互不依赖的工具调用：信号量限并发、每个调用独立超时、
// 单个失败不取消其他调用，结果按输入顺序返回，交给模型统一看到成功和失败。
func RunParallel(ctx context.Context, calls []ToolCall, maxConc int, perCall time.Duration) []ToolResult {
	results := make([]ToolResult, len(calls))
	sem := make(chan struct{}, maxConc)
	var wg sync.WaitGroup
	for i, c := range calls {
		wg.Add(1)
		go func(i int, c ToolCall) {
			defer wg.Done()
			defer func() {
				if r := recover(); r != nil {
					results[i] = ToolResult{ID: c.ID, Err: errPanic}
				}
			}()
			select {
			case sem <- struct{}{}:
				defer func() { <-sem }()
			case <-ctx.Done():
				results[i] = ToolResult{ID: c.ID, Err: ctx.Err()}
				return
			}
			cctx, cancel := context.WithTimeout(ctx, perCall)
			defer cancel()
			out, err := c.Run(cctx)
			results[i] = ToolResult{ID: c.ID, Output: out, Err: err}
		}(i, c)
	}
	wg.Wait()
	return results
}
```

测试里 5 个调用分别是正常、返回错误、超时、正常、panic，并发上限 2：整轮在 300 毫秒内返回，峰值并发不超过 2，每个结果都落在对应位置。追问如下：

1. **为什么不用 `errgroup.WithContext`。** 它在第一个错误出现时取消整组上下文，适合「全有或全无」；工具调用要的是部分成功，模型拿到「A 成功、B 超时」后可以只重试 B。
2. **每个 goroutine 写自己的 `results[i]`，不需要加锁。** 不同下标互不重叠，`wg.Wait()` 建立了写入与读取之间的先后关系，`-race` 不会报警。
3. **令牌桶在多实例网关上要搬到 Redis。** 单机版只能限本进程；多副本部署时把 `tokens` 与 `last` 存进 Redis，用 Lua 脚本把「补充、比较、扣减」做成一次原子操作，时间取 Redis 服务端的 `TIME`，避免各实例时钟漂移。

## 四、记忆生命周期：写入门控、幂等 Upsert、时序失效与删除权

长期记忆的面试追问几乎不问「用什么向量库」，而是沿着一条记忆从写入到删除的生命周期问：什么不该写、重复写怎么办、事实变了怎么改、用户要求删除时怎么删干净。

上篇第四节讲了冲突消解和时间衰减打分，这里补另外四个环节：

1. **写入门控先挡掉一半垃圾记忆。** 用户问「你还记得我喜欢什么吗」是查询，不是断言；「这张图先用红色」是单次任务指令，不是长期偏好。会话结束后先过一个轻量分类器，只放行断言句和在 3 次以上会话中重复出现的偏好，反问、闲聊和临时指令直接丢弃。
2. **用主体加谓词做幂等键，重试不产生重复条目。** 记忆写入走异步队列，消费者重试是常态；键取 `hash(user_id, 主体, 谓词)`，写入用 Upsert，同一事实重放多少次都只有一行，值变化时走下一条的冲突流程。
3. **事实变化时让旧边失效，不物理删除。** 图记忆的每条边带 `valid_from` 和 `valid_to`，用户从 Python 换成 Go 时给旧边写上 `valid_to`、新建一条边；默认检索只取 `valid_to` 为空的边，用户问「我以前用什么」时才查历史。
4. **删除权先落账本再级联，派生数据和冷备份最容易漏。** 用户点「删除这条记忆」时同步写一条 tombstone，检索层立刻按账本过滤，用户侧即时生效；随后异步清理主库行、向量条目、图边、缓存和语义缓存。滚动摘要和用户画像里如果已经写进了这条事实，需要靠 `memory_id → 派生产物` 的血缘记录找到并重新生成；冷备份无法逐条改写，做法是每个用户一把独立加密密钥，删除时销毁密钥（crypto-shredding），备份里的密文随之不可读。

{{< fig "diagrams/02-memory-lifecycle.svg" "一条长期记忆从写入门控、幂等 Upsert、时序失效到删除权级联的完整路径，删除时派生摘要与冷备份需要单独处理" >}}

## 五、Harness 扩展机制：Skill、Hook、Subagent 与 MCP、A2A

面试官问「做一个编程 Agent，什么时候用 Skill、什么时候用 Hook、什么时候开子代理」，考的是能否按「谁做决定」来划分：模型自己决定读的用 Skill，必须执行不容模型拒绝的用 Hook，需要隔离上下文和权限的用 Subagent。

三者的分工可以压成一张表：

| 机制 | 由谁触发 | 解决的问题 | 典型用法 | 失败时的处理 |
| :--- | :--- | :--- | :--- | :--- |
| `Skill` | 模型按描述自行决定加载 | 专业流程说明太长，不能常驻上下文 | 发布流程、内部框架用法、写作规范 | 没加载只是效果变差，不影响安全 |
| `Hook` | 运行时在固定生命周期事件上强制执行 | 某些检查不能依赖模型自觉 | `PreToolUse` 拦截危险命令，`PostToolUse` 改完代码自动跑 lint | 安全类 Hook 失败即拒绝执行；质量类 Hook 失败只告警 |
| `Subagent` | 主代理显式派发 | 子任务会产生大量中间输出，或需要更小的工具权限 | 全仓搜索调用链、读外部网页、批量重构 | 只回传结论与引用，失败不污染主上下文 |

在这张表之上，常见的三个追问：

1. **Hook 本身会拖慢每一次工具调用。** `PreToolUse` 在每次调用前同步执行，耗时要压在几十毫秒内；重的检查（完整测试集）放到 `PostToolUse` 或任务结束事件里异步跑，结果作为下一轮的观测值喂回模型。
2. **安全 Hook 要失败即拒绝。** 拦截脚本自身崩溃或超时时，如果默认放行，攻击者只要让检查超时就能绕过；所以安全类默认拒绝，质量类默认放行并记录。
3. **MCP 与 A2A 解决的是两个方向的连接。** MCP 连接 Agent 与工具、数据源，调用方完全掌控流程，被调方是被动的函数；A2A 连接 Agent 与 Agent，对端是有自己推理和状态的自治体，所以协议里有用于能力发现的 Agent Card、带状态的任务生命周期（提交、执行中、需要输入、完成、失败）以及异步推送。判断用哪个只看一点：对方需不需要自己做多步决策。

## 六、延迟预算与成本账：并行调用、投机解码与单任务成本

二面后半程常给一个具体数字让你算：「端到端要压到 2 秒内」「一次任务成本要降一半」；答题要先把总量拆到每一步，再说每一步用什么手段省多少。

延迟按步骤拆成瀑布图后，最大的浪费通常不在单次推理，而在串行等待：

{{< fig "diagrams/03-latency-waterfall.svg" "同一任务串行逐个调工具耗时 2600 ms 超出预算，规划阶段一次输出带依赖的多个调用后按 DAG 并行降到 1450 ms" >}}

图中示例的 1150 毫秒节省来自两处：两次中间推理往返被合并进一次规划，独立的工具 A、B 同时执行；依赖 A 结果的 C 仍然要等 A 返回。围绕延迟与成本，追问集中在下面三条：

1. **投机解码在 Agent 场景收益高，但只在低并发时成立。** 草稿模型连续猜 `γ` 个词元，目标模型一次前向并行验证；单个词元接受率为 `α` 时，每次目标前向平均产出 `(1 − α^(γ+1)) / (1 − α)` 个词元，`α = 0.8`、`γ = 4` 时约为 3.36 个。工具调用 JSON 和代码编辑的输出高度可预测（大量内容直接抄自上下文），接受率高，用提示词查找（prompt lookup，从输入里匹配 n-gram 当草稿）就能拿到收益；但批量已经打满 GPU 算力时，验证草稿的额外计算会抵消收益。
2. **单任务成本主要由缓存命中率决定。** 设单价为输入 3、缓存命中输入 0.3、输出 15 美元每百万 tokens（示例值），一次任务 15 步、每步平均输入 2 万 tokens、输出 400 tokens。不用缓存时输入 `300k × 3 / 1M = 0.90` 美元，加输出 `6k × 15 / 1M = 0.09` 美元，合计 0.99 美元；前缀命中率 85% 时，未命中部分 `45k × 3 / 1M = 0.135`，命中部分 `255k × 0.3 / 1M = 0.0765`，加输出 0.09，合计约 0.30 美元，降幅 70%。这也是上篇第四节坚持「只追加、不改历史」的经济理由。
3. **降本手段按生效快慢排序回答。** 先做前缀缓存保活（改提示词排列，当天生效），再做大小模型级联路由（需要一周左右的路由数据），最后才是蒸馏小模型（需要训练与评测周期）；每一项都要给出改前改后的同口径数字。

## 七、项目深挖：面试官的五个固定追问与作答结构

项目深挖通常占一面和二面各 20 分钟，问题形状高度固定；每个问题都按「现象或数字 → 证据 → 你的决策 → 结果」回答，避免只讲架构图。

按出现频率排序：

1. **为什么用 Agent，不用固定工作流。** 回答要给出可量化的边界：例如路径分支超过 20 种、且 30% 以上请求需要根据中间结果改变下一步时才放开自主循环，其余主干仍是状态机；说不出边界会被认为是为了用而用。
2. **最难的一个线上坏例。** 按现象（用户看到什么、频率多少）、定位证据（哪条 Trace、哪一步的哪个字段）、根因、修法、回归样本五段讲；最后一段最关键，说明这个坏例已进入评测集，之后的版本会被自动拦截。
3. **这个指标是怎么算出来的。** 提前准备口径：分母是什么、样本量多大、对照组是什么、统计周期多长；例如「任务成功率从 72% 到 89%」要能说清是 500 条固定评测集还是线上 7 天全量。
4. **哪部分是你做的。** 把个人动作和团队成果分开说，用「我设计了 / 我实现了 / 我推动了」开头，不确定的部分直接说明是协作方完成。
5. **如果重做一次会改什么。** 给一个具体的取舍反思，例如「当时先做了多智能体拆分，后来发现单代理加 Skill 更稳，重做会先把评测集建起来再决定拆不拆」；这道题考的是复盘能力，空泛的「会做得更好」等于没答。

三道手撕题建议各默写两遍，第二遍关掉编辑器补全并计时 20 分钟；项目深挖按第七节五个问题各准备一段 2 分钟的口述稿，其中的每个数字都要能回答「怎么算的」。
