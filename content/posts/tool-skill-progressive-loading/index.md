---
title: "工具与技能的按需加载：六种方案怎么选"
date: "2026-12-16T21:00:00+08:00"
summary: "常驻区一次性塞进全部工具和技能，付的是 token 占位、选择准确率和每轮重复这三笔账。把技能正文、工具定义和中间结果移出去，有源头减量、Skill 路由、Tool 检索、子 agent 隔离、代码环境承载、MCP server 级延迟六种做法。每种的省法、代价与适用规模，配流程图对照。"
description: "工具与技能按需加载的六种方案：省什么、代价是什么、什么规模值得用。"
tags: ["context-engineering", "harness", "agent"]
slug: "tool-skill-progressive-loading"
---

> 先把常驻区砍到能砍的最小，再按「是否每轮都必须」把剩下的分出去。技能正文可以完全不进 SP；工具 schema 不进 SP 需要延迟加载或检索，否则只能合并成更少的入口。六种方案下面逐个配流程图说明。

本文说的 SP 是口语，指每轮请求都带上的常驻内容：system prompt、工具 schema 和技能目录。DSH 把技能目录放在持久 user 消息里，不占 system prompt，但每轮都发，成本一样。

## 1. 成本有三块，先量清楚

一次性把技能和工具塞进 SP，花出去的不只是 token。第一块是占位：工具定义在 tools 数组里，每轮请求都发；技能正文加载后进 tool result，之后每轮对话都跟着发。第二块是选择准确率：工具和技能越多、名字越像，模型选错的概率越高。第三块是缓存与延迟：加一次检索、一次子 agent 交接，都要多一轮往返。

技能和工具有个关键差别。技能正文是指令文本，可以等模型要用时再读；工具 schema 是调用契约，模型在请求里看不到，就没法调用。所以「把路由放进 Skill」能省掉工具用法说明，工具 schema 仍会留在请求里。

DSH 自己就是这么分的：system prompt 里只有 `skill` 工具的 schema；技能目录是持久 user 消息里的 name 加一句 description；SKILL.md 正文要等模型调用 `skill` 才作为 tool result 进来。

| 内容 | 通常在哪 | 不加载时省什么 | 能否不进 SP |
| --- | --- | --- | --- |
| 工具 schema | tools 数组，每轮请求 | token 与选择面 | 需要延迟加载、检索或代码环境，否则不能 |
| 技能目录 | 持久 user 消息 | 每条 name 与 description | 可以完全不发布 |
| 技能正文 | tool result / user 消息 | 正文与附带资源 | 可以，默认就是按需 |
| 中间结果 | tool result | 大段返回值 | 可以，由代码环境或子 agent 承接 |

## 2. 六种方案总览

| 方案 | 做法 | 省的是什么 | 主要代价 | 典型场景 |
| --- | --- | --- | --- | --- |
| 源头减量 | 同域动作合并成一个库带 action 参数；删转发壳；加命名空间 | schema token 与选择冲突 | 单工具校验变复杂，错误信息变粗 | 任何规模，第一步先做 |
| Skill 路由 | 常驻只有 skill 工具与目录；正文写工作流与工具路由，用时加载 | 技能正文、低频流程说明 | 多一跳，依赖触发词；工具 schema 仍在 | 领域技能多，非每轮都用 |
| Tool 检索与规划 | 按 preset、任务类型切范围，再检索 top-k schema | schema token 与选择数 | 检索延迟与 miss，要兜底与评测 | 工具超过 10 个或 schema 超 10K tokens，或多台 MCP |
| 子 agent 隔离 | 主 agent 只挂 delegate，子 agent 带窄工具集，结果回传 | 父会话的 schema 与中间结果 | 拆解损耗、延迟与费用 | 多域长任务、可并行 |
| 代码环境承载 | 模型写代码调 SDK，签名按需读，只回最终结果 | schema 与中间结果 | 沙箱、调试与权限成本 | 多步批处理、大中间结果 |
| MCP server 级延迟 | 整台 server 标记延迟加载，常热 1–2 个工具 | server 级 schema | 依赖 API 与 harness 支持，搜索延迟 | 接多台 MCP |

下面六节按这个顺序展开。

## 3. 源头减量：先并掉同域动作

{{< fig "diagrams/01-source-reduction.svg" "12 个 jira_* 工具合并为一个带 action 参数的入口，schema 从 12 份变成 1 份，选择面随之下降。" >}}

动态加载之前，先做确定性的合并。同一域 12 个 `jira_*` 工具，可以收敛成一个 `jira(action, ...)` 入口；只做转发的包装工具删掉；近似名字加命名空间区分，例如 `github.pullRequest.get` 与 `jira.issue.get`；描述只写何时用、返回什么，删掉内部实现与重复的参数说明。技能侧同理：同域技能合并成一份正文，公共约定放引用文件，正文只留任务流程。

代价要提前接受：入口少了，action 枚举变长，参数校验和错误定位得在工具内部做细。好处是公共 schema 只留一份，token 与选择面一起下降。

## 4. Skill 路由：正文和工具用法按需加载

{{< fig "diagrams/02-skill-ladder.svg" "目录常驻，命中后调 skill 载入正文，资源再按需读取；正文负责写工具路由，工具 schema 仍在 tools 数组里。" >}}

常驻区只放两部分：`skill` 工具的 schema 和技能目录（name 加一句 description）。模型匹配目录后调用 `skill`，正文进入上下文；正文写清这类任务先调哪个工具、参数怎么取、失败走哪条退路。模板、长参考这类资源留在文件里，正文只给路径。

这一步的边界要说清：Skill 路由省掉的是工具用法说明，工具 schema 还会留在 tools 数组里。要让 schema 也不进初始请求，得靠后面的检索、子 agent、MCP 延迟，或由 harness 在激活 Skill 时按头部元数据动态挂载（见第 9 节）。

四条约束：

1. **描述写触发词。** 目录里的 description 写清什么时候用这个技能，以及什么时候不要用；泛泛的「处理数据库相关问题」不会让模型想起它。
2. **层数不超过两层。** skill 正文到引用文件为止，再往下模型会跳读；需要三层的流程，拆成两个技能更稳。
3. **保留兜底。** 目录没命中时，模型要能通过 `search_tools` 或列全量找到入口；只留技能路由、没有退路，漏加载就变成答不了。
4. **正文按任务顺序写。** 先写第几步调什么工具、失败怎么退，再写注意事项；先列工具清单再写流程，模型容易只读清单。

失败模式集中在三处：描述太泛导致不加载；同类技能两个都命中，模型挑错；正文过短没补上流程，模型仍靠猜。

## 5. Tool 检索与规划：先切范围，再挂 schema

{{< fig "diagrams/03-tool-retrieval.svg" "请求先按 preset、workspace 或任务类型切成候选域，再由检索或小模型在候选里挑 top-k 挂进请求；检索为空时由 search_tools 兜底。" >}}

流程分两段。第一段是确定性的：按 agent preset、workspace、任务类型或用户显式选择，把候选工具切到一个域。这种不靠模型判断、由配置直接决定工具子集的做法，下文叫确定性 scope。第二段才是在候选里检索，用 BM25、embedding 或小模型分类挑 top-k 的 schema 挂进请求。确定性优先，因为这一步没有检索误差，也不引入额外往返。

下文把这类检索入口统称 `search_tools`；Anthropic 内置的 Tool Search Tool 是它的一种实现。兜底与核心要一起配。3–5 个每轮都用的核心工具常驻；检索为空时，通过 `search_tools` 列出全部或退回固定集合；检索命中率要记录，低命中率的查询补关键词或换模型。待检索的工具池少于 10 个或原始 schema 总量不到 10K tokens 时，检索多一跳、多一次选错机会，收益为负。

Anthropic 在 58 个工具、约 55K tokens 的例子里，用 Tool Search Tool 把初始加载降到约 8.7K tokens；其 MCP 评测中 Opus 4 的选择准确率从 49% 升到 74%，Opus 4.5 从 79.5% 升到 88.1%。这是官方数据，未在本机复测，自己上之前按第 10 节先评。

规划是另一种变体：让模型先输出「需要哪些工具」的 plan，下一轮只挂这些 schema。适合步骤明确的长流程，代价是每一步多一轮生成，还要防 plan 里的工具名不存在。

## 6. 子 agent 隔离：主会话只挂 delegate

{{< fig "diagrams/04-subagent-boundary.svg" "父会话只挂 delegate 与通用核心工具；子 agent 在自己上下文里带窄工具集执行，只把结论回传。" >}}

主 agent 的工具表只有 `delegate` 和少量通用工具；子 agent 带自己那一域的工具集，在自己的上下文里加载、调用、读大结果，最后只回传结论。父会话从头到尾看不到子域工具的 schema 与中间结果。

代价在拆解。任务拆错了，子 agent 的工具再对也补不回来；交接时丢掉的约束，子 agent 无法自己知道。它适合多域、可并行、子结果能压成一段答案的任务；单线程反复改口的调试任务，交接成本通常大于省下的加载成本。

实现上有三个要点：delegate 的描述写清何时派、派给谁；子 agent 的返回固定结构，给结论、证据位置和未决问题；父会话只保留最终汇总，不转贴子会话日志。

## 7. 代码环境承载：工具定义移到 SDK

{{< fig "diagrams/05-code-env.svg" "模型写代码调用 SDK 函数，工具签名与中间结果留在代码环境，只有最终输出回到模型上下文。" >}}

工具调用次数一多，每次往返既发 schema 又回大结果。把工具定义放进代码环境，做成可导入的 SDK 函数（文件里给签名与说明），模型写代码调用；循环、条件、重试、批量都在代码里完成，只有最终结果回上下文。Anthropic 的 code execution with MCP 说的就是把工具定义从模型上下文移到文件系统。

代价是需要可执行的沙箱和权限边界；模型写出的代码会错，要留日志与最小重试；回传结果要约定格式和大小上限，否则中间结果换个位置又塞了回来。适合多步批处理、依赖前一步结果、或中间数据大的任务；单次查询仍用普通工具调用更直接。

## 8. MCP server 级延迟：整台按需展开

{{< fig "diagrams/06-mcp-defer.svg" "初始请求只带核心工具与 search_tools，整台 MCP server 的工具定义延迟；搜索命中后，只有命中的 schema 展开进请求。" >}}

MCP 的粒度可以细到 server：初始请求只放核心工具和 `search_tools`，整台 server 的工具定义标记延迟，不进 prompt；模型先搜，命中的 schema 再展开。Anthropic Tool Search 里这个延迟字段叫 `defer_loading`；Claude Code 对 MCP 工具默认启用 tool search，按工具占比阈值自动切换，具体阈值随版本变化，以官方文档为准；不支持该能力的模型退回全量加载。配置上每台 server 常热 1–2 个工具（如 search、get），其余延迟。这些常热工具占用全局 3–5 个核心名额，不另加一套。

缓存账要单独算。延迟的 schema 不进初始 prompt，因此不破坏 prompt cache 的前缀；如果 harness 每轮临时改 tools 数组，缓存仍会失效。要么确认 harness 的缓存策略，要么把稳定前缀放前、动态段放后。延迟连接 server 时工具列表可能变化，要做好搜不到或连接失败的提示。

## 9. Harness 侧落地：MCP 转换与 Skill 依赖挂载

前面六种方案决定「什么进上下文」，真正把模型输出转成工具执行、把延迟的 schema 挂进请求，全由 harness 完成。核心靠三件事：在运行时把 function call 反查路由并转为 MCP `tools/call`、区分全量工具库与每轮活跃 `tools` 数组、把 Skill 依赖的 tool 写进结构化头部元数据。

### Function Call 到 MCP 调用的转换

模型返回的 function call 到 MCP Server 执行，走的是「启动期建路由表、运行期反查转发、结果归一化回填」三段链路：

1. **启动期拉取并建路由表。** Harness 内的 MCP Client 连上各 MCP Server，调 `tools/list` 获取 `name`、`description` 与 `inputSchema`。为防多台 Server 工具重名，给工具名加命名空间前缀（如 `github__create_issue`），在内存维护 `route_table[exposed_name] = (server_id, raw_name)`，同时把 `inputSchema` 映射到模型 API 的 function 定义格式（OpenAI 为 `parameters`，Anthropic 为 `input_schema`）。
2. **推理期反查并转 JSON-RPC。** 模型返回 `tool_calls`（含 `id`、`name`、`arguments`）后，harness 将 `arguments` 反序列化为对象，用 `name` 查 `route_table` 定位目标 MCP Client 与原始工具名 `raw_name`，组装 JSON-RPC 2.0 请求（`method: "tools/call"`，`params: {"name": raw_name, "arguments": args}`）经 stdio 或 Streamable HTTP 发给 MCP Server。
3. **结果归一化回填对话。** MCP Server 返回 `{content: [...], isError}` 后，harness 把 `content` 里的文本、图片或资源块序列化，绑定原始 `tool_call_id` 作为 `role: "tool"` 消息写回 `messages`，再进入下一轮模型推理。

```text
# 启动期：拉取 MCP 工具，建全量库与路由表
for server_id, client in mcp_clients:
    for t in client.list_tools():                    # JSON-RPC: tools/list
        exposed = f"{server_id}__{t.name}"
        route_table[exposed] = (server_id, t.name)
        tool_registry[exposed] = to_llm_schema(t)    # 全量库，不等于每轮都发给模型

# 运行期：function call -> MCP tools/call
def dispatch(tool_call):
    args = parse_json(tool_call.arguments)
    server_id, raw_name = route_table[tool_call.name]
    res = mcp_clients[server_id].call_tool(raw_name, args)  # JSON-RPC: tools/call
    return serialize_content(res.content)                   # 绑定 tool_call.id 回填 messages
```

这段说明两个边界：全量库 `tool_registry` 存的是「可用工具」，不等同于每轮发给模型的 `tools` 数组；模型只见带前缀的 `exposed`，MCP Server 只见原始的 `raw_name`，两者靠 `route_table` 解耦。工程上还需处理三处细节：按厂商限制清洗或截断超长函数名（如 64 字符上限）、裁剪模型不兼容的 JSON Schema 关键字（如 `$defs` / `anyOf`）、对超大工具返回值做截断或落盘摘要。

### Skill 编排 Tool 时的渐进挂载

Skill 引用的结构化 Tool 必须存在于 harness 的全量库 `tool_registry` 里（或能在激活时懒连 MCP Server 拉取），但不需要一开始全塞进发给模型的活跃 `active_tools`。模型本身无状态，无法修改下一轮 HTTP 请求体里的 `tools` 字段，把依赖 Tool 挂进活跃列表的操作由 harness 在 Skill 激活时执行。如果 Skill 只通过通用 `bash` 或 `run_command` 调 CLI 命令，则不需要把每个 CLI 单独注册进 `tool_registry`。

```text
# 初始仅暴露基础工具与 activate_skill
active_tools = {"activate_skill": tool_registry["activate_skill"]}

def on_activate_skill(skill_name):
    skill = skill_registry[skill_name]
    for name in skill.required_tools:                # 从头部元数据读取依赖，不解析正文
        active_tools[name] = tool_registry[name]     # Harness 挂入下一轮活跃列表
    return skill.instructions                        # 正文作为 tool result 返回模型

# 下一轮请求携带更新后的 active_tools
resp = llm.chat(messages=messages, tools=list(active_tools.values()))
```

这段说明触发时序：模型调用 `activate_skill` 只是发出信号，真正把依赖 schema 塞进 `active_tools` 的是 harness；下一轮 `llm.chat` 时，模型同时看到 Skill 正文和刚挂载的 Tool schema。

工程上有两种暴露方式，核心取舍在 Prompt Prefix Cache 与参数校验强度之间：

| 挂载方式 | Harness 做法 | Prompt Prefix Cache 影响 | 参数校验强度 |
| --- | --- | --- | --- |
| 动态修改 `tools` 数组 | 激活 Skill 后把依赖 schema 追加进 API 的 `tools` 参数 | 改动 `tools` 段易导致前缀缓存失效 | 高，走模型厂商原生 schema 校验 |
| 固定代理工具 + 上下文注入 | `tools` 固定只放通用转发工具（如 `call_mcp_tool`），schema 放进 `tool` 返回消息 | `tools` 前缀不变，缓存命中率高 | 中，依赖模型按上下文文本填参 |

### 依赖清单放哪：Skill Header 还是外置 Meta

依赖的 Tool 列表必须放在结构化元数据里，不要只写在 Markdown 正文里让 harness 解析自然语言。单 Skill 场景直接放 `SKILL.md` 顶部的 YAML Frontmatter（Skill Header）；多 Skill 打包成插件时，MCP Server 的连接配置放外置 Meta（如 `plugin.json` 或 `mcp.json`），单个 Skill 用到的具体 Tool 列表放各自 `SKILL.md` 的 Header。

```yaml
# SKILL.md 顶部 Frontmatter（Header）
---
name: github-issue-triage
description: 分类 GitHub Issue 并自动打标签、关联 PR
mcp_servers: [github]
required_tools: [github__get_issue, github__add_labels, github__create_comment]
---
```

这样拆分有三个直接收益：

1. **启动期扫描轻量且确定。** Harness 初始化时只需截取 `SKILL.md` 开头两个 `---` 之间做 YAML 解析，不读正文就能提取 `name`、`description` 和 `required_tools`。
2. **前置静态校验避免中途空转。** 启动时对照 `tool_registry` 检查每个 Skill 的 `required_tools`，缺工具直接告警或禁用该 Skill，不会等模型读完正文后幻觉调用不存在的入口。
3. **连接配置与工具清单解耦。** 多 Skill 共用一台 MCP Server 时，启动命令、URL 和鉴权统一放在插件级 `plugin.json` 里，每个 `SKILL.md` Header 只声明 `mcp_servers` 别名和 `required_tools`，避免重复维护。

启动扫描阶段，harness 只把 `name` 和 `description` 放进目录给模型看，`required_tools` 缓存在 harness 内存里；激活阶段直接按内存里的依赖列表从 `tool_registry` 挂载，全程不拦截也不解析正文。

## 10. 公共约束：缓存、兜底、权限

1. **固定核心与兜底。** 3–5 个核心工具常驻；检索和路由路径都保留 `search_tools` 与列出全部的退路，检索为空时不能让模型卡死。
2. **触发词写进描述。** 技能目录的 description 或 delegate 的描述写明何时用、何时不用；skill 正文层数不超过两层；正文按任务顺序写。
3. **缓存先于动态。** 会话中不变的模型与工具集放前缀；延迟加载的工具不放进初始请求；harness 每轮改 tools 时先确认缓存策略，或先做 A/B 把每轮重建 schema 的账算清。
4. **未加载不等于无权限。** 可见性过滤不能代替权限校验；执行工具的地方仍要校验身份、范围并审计，删掉的工具要从权限表一起删。
5. **用评测选方案。** 记录每次选择的工具、是否命中预期、命中所需轮数；对比选择准确率、初始上下文 token、首次可用延迟和中途失败率。没有统一门槛：拿 30–50 条真实请求测，top-1 命中率低于 90% 或经常多错一次，再上检索。工具超过 10 个或原始 schema 总量超过 10K tokens 也可以上检索，这里的量看检索前的工具池，不看检索后的加载量；最终用真实工具集测，不用官方数字代替自己的。

## 11. 按规模选型

1. **少于 10 个工具：只做源头减量。** 合并同域动作、删包装、改描述就够；检索只会增加一跳和一次选错机会。
2. **10–50 个工具、单域多步：减量加 Skill 路由加确定性 scope。** 核心工具常驻，技能正文写流程；前提是已有可路由的领域技能，没有就先写技能或只做确定性 scope；按第 10 节的评测，选错率仍高再上检索。
3. **50 个以上工具、多 MCP、多域：检索加子 agent 加代码环境。** MCP 整台延迟，每台 server 常热 1–2 个；长流程放子 agent 或代码环境，父会话只收结果。
4. **落地顺序：** 先减量（半天内、零风险），再确定性 scope 与 Skill 路由（1 天），然后检索（1–2 天，先评测再灰度），最后子 agent 与代码环境（按产品形态定）。

工具数和域数打架时，先按域拆 preset 或子 agent：15 个工具跨 3 个域，先拆成 3 个 preset，再决定要不要全局检索。

## 12. 参考

- Anthropic, Advanced Tool Use (2025-11-20): <https://www.anthropic.com/engineering/advanced-tool-use>。Tool Search Tool、Programmatic Tool Calling、Tool Use Examples 三个特性；原文的工具数量与准确率数字未在本机复测。
- Anthropic, Code execution with MCP: <https://www.anthropic.com/engineering/code-execution-with-mcp>。
- Claude Code 的 MCP 文档，tool search 的默认行为与门控: <https://code.claude.com/docs/en/mcp>。
- 本站对照：[Skill 机制对照](/posts/harness-skill-compare.html)、[工具注册与 token 预算](/posts/agent-tool-registration.html)、[DSH 的 Skill 子系统](/posts/dsh-skill-system.html)、[工具与技能的位置差别](/posts/dsh-tool-vs-skill-sequence.html)。
