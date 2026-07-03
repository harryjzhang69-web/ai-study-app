"""第 6 章：AI Agent 与工作流"""

CONTENT = """
<h2>第 6 章 AI Agent 与工作流：让 AI 从"问答"走向"做事"</h2>

<blockquote>
<b>本章学习目标</b><br>
1. 搞清"Agent"和"Chatbot"到底差在哪——这是 2024-2025 年最大的产品范式转移；<br>
2. 掌握 Agent 4 大核心能力（Planning/Memory/Tools/Reflection）；<br>
3. 看懂 5 种主流 Agent 架构（ReAct/Plan-Execute/CoT/Tree-of-Thoughts/Multi-Agent）；<br>
4. 学会 MCP 协议——2024 年 11 月 Anthropic 提出的"AI 时代的 USB-C"；<br>
5. 复盘 4 个 Agent 真实落地案例 + 自己动手设计一个 Agent。
</blockquote>

<h3>1. 核心概念：Agent 到底是什么？</h3>

<p><b>定义</b>：AI Agent（智能体）= 一个能<b>自主规划、调用工具、与环境交互、完成复杂任务</b>的 AI 系统。</p>

<p>用一个对比说清楚：</p>

<table>
<tr><th>维度</th><th>Chatbot（聊天机器人）</th><th>Agent（智能体）</th></tr>
<tr><td>核心能力</td><td>回答问题</td><td>完成任务</td></tr>
<tr><td>典型交互</td><td>"什么是 RAG？"</td><td>"帮我做一份 RAG 行业研究报告"</td></tr>
<tr><td>调用工具</td><td>不调用</td><td>会调用搜索/计算/邮件/数据库</td></tr>
<tr><td>多步操作</td><td>一问一答</td><td>分解任务，多步执行</td></tr>
<tr><td>状态记忆</td><td>会话级</td><td>长期 + 短期 + 任务级</td></tr>
<tr><td>反思能力</td><td>无</td><td>有（执行后评估，必要时重做）</td></tr>
<tr><td>典型代表</td><td>ChatGPT 早期</td><td>AutoGPT / Claude Computer Use / Devin</td></tr>
</table>

<p><b>为什么 Agent 是范式转移？</b></p>

<p>过去 2 年（2023-2024）AI 产品形态在快速进化：</p>

<pre>
2022       2023        2024            2025
Chatbot → Copilot → Agent (single) → Agent (multi)
"问答"     "辅助"      "代你做"        "团队协作"
</pre>

<ul>
<li><b>Chatbot 时代</b>：你提问 AI 答；</li>
<li><b>Copilot 时代</b>：AI 在你工作中辅助（如 Copilot 写代码）；</li>
<li><b>Agent 时代</b>：你说目标 AI 自己想办法做完（"帮我订一张明天去上海的高铁"）；</li>
<li><b>Multi-Agent 时代</b>：多个 Agent 协作完成复杂任务（产品经理 Agent + 程序员 Agent + 测试 Agent 配合开发一个功能）。</li>
</ul>

<p>这不是简单的功能升级，<b>而是商业模式的根本变化</b>：</p>
<ul>
<li>SaaS（软件即服务）→ AaaS（Agent as a Service，"代理即服务"）；</li>
<li>用户从"按席位付费"变成"按任务/结果付费"；</li>
<li>软件的边界从"工具"变成"员工"（数字员工 / Digital Worker）。</li>
</ul>

<h3>2. Agent 的 4 大核心能力</h3>

<p>这是 Lilian Weng（OpenAI）2023 年那篇经典文章 <i>"LLM Powered Autonomous Agents"</i> 总结的框架，已成行业共识：</p>

<pre>
        ┌──────────────────────────────────┐
        │            Agent 大脑（LLM）     │
        └────┬──────────┬──────────┬───────┘
             ▼          ▼          ▼
        ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
        │Planning│ │Memory  │ │Tools   │ │Reflect │
        │规划    │ │记忆    │ │工具    │ │反思    │
        └────────┘ └────────┘ └────────┘ └────────┘
</pre>

<h4>① Planning（规划）</h4>

<p><b>能力</b>：把一个大任务分解成多个小步骤，并按合理顺序执行。</p>

<p><b>例子</b>：用户说"帮我写一份特斯拉 2024 Q3 财报分析"，Agent 分解为：</p>
<ol>
<li>搜索特斯拉 2024 Q3 财报原文（调用搜索工具）；</li>
<li>读取财报，提取关键数据（调用文档解析工具）；</li>
<li>对比 2023 Q3 同期数据（调用搜索 + 计算工具）；</li>
<li>生成分析框架（营收/利润/毛利/现金流/汽车交付）；</li>
<li>逐项分析 + 同比环比对比；</li>
<li>结论 + 投资建议；</li>
<li>排版生成 PDF（调用文档生成工具）。</li>
</ol>

<p><b>规划 2 种主流方法</b>：</p>
<ul>
<li><b>Chain-of-Thought（思维链）</b>：让 LLM 一步步想，"我先做 A，然后做 B...";</li>
<li><b>Tree-of-Thoughts（思维树）</b>：让 LLM 并行考虑多种方案，比较后选最优。</li>
</ul>

<h4>② Memory（记忆）</h4>

<p><b>能力</b>：记住用户偏好、对话历史、任务上下文、长期知识。</p>

<p><b>3 种记忆类型</b>：</p>

<table>
<tr><th>类型</th><th>对应人脑</th><th>实现方式</th><th>例子</th></tr>
<tr><td>感官记忆</td><td>瞬时</td><td>当前 prompt 上下文</td><td>"我刚才说了啥"</td></tr>
<tr><td>短期记忆</td><td>工作记忆</td><td>对话历史 + 任务状态</td><td>"这次任务进行到第 3 步"</td></tr>
<tr><td>长期记忆</td><td>陈述/技能</td><td>向量数据库 + 检索</td><td>"用户偏好咖啡不加糖"</td></tr>
</table>

<p><b>实战</b>：长期记忆通常用 RAG 实现——把过往对话/用户档案存进向量库，每次需要时检索相关片段塞进 prompt。</p>

<h4>③ Tools（工具）</h4>

<p><b>能力</b>：调用外部 API/函数/工具完成 LLM 自身做不到的事。</p>

<p>LLM 自身能做：理解、生成、推理。<br>
LLM 自身做不到：实时数据、精确计算、操作外部系统、生成图像。</p>

<p><b>主流 Agent 工具类型</b>：</p>
<ul>
<li>搜索工具：Google Search / Bing / Tavily / Perplexity API</li>
<li>计算工具：Python REPL（执行代码）/ Wolfram Alpha</li>
<li>文档工具：读 PDF/Word/Excel</li>
<li>数据库工具：SQL 查询、调用业务 API</li>
<li>办公工具：发邮件、订日历、写文档</li>
<li>开发工具：写代码、运行测试、Git 操作</li>
<li>多模态工具：DALL-E 生成图、语音 TTS、视频处理</li>
</ul>

<p><b>工具调用的实现机制（重点）</b>：</p>
<p>OpenAI 在 2023 年 6 月引入 <b>Function Calling</b>，让 LLM 能"决定调用哪个工具"。流程：</p>
<ol>
<li>开发者定义一组工具（函数名 + 参数 schema + 描述）；</li>
<li>用户提问，LLM 判断是否需要调工具；</li>
<li>需要调用，LLM 输出 <code>{"function": "search", "args": {"query": "特斯拉财报"}}</code>；</li>
<li>开发者代码接到这个 JSON，真正执行 search 函数；</li>
<li>把执行结果再丢回给 LLM，LLM 综合后给出最终答案。</li>
</ol>

<h4>④ Reflection（反思）</h4>

<p><b>能力</b>：执行任务后自评效果，必要时重做。</p>

<p><b>典型场景</b>：</p>
<ul>
<li>写代码 → 自动跑测试 → 测试失败 → 看报错 → 改代码 → 再跑（Devin 的核心机制）；</li>
<li>写文章 → 自评是否切题、是否达到要求 → 不达标重写；</li>
<li>多轮对话 → 评估是否真正解决了用户问题。</li>
</ul>

<p><b>反思的 3 种实现</b>：</p>
<ul>
<li><b>自我批评</b>：让 LLM 假装是评审者，给自己的答案打分；</li>
<li><b>多模型对抗</b>：用另一个 LLM 评估第一个 LLM 的答案；</li>
<li><b>外部验证</b>：用客观工具（测试用例、计算结果）验证。</li>
</ul>

<h3>3. 5 种主流 Agent 架构</h3>

<h4>架构 ①：ReAct（最经典）</h4>

<p>2022 年提出，思路是 <b>Reasoning + Acting 交替进行</b>：</p>

<pre>
Thought: 我需要先搜索特斯拉财报
Action: search("特斯拉 2024 Q3 财报")
Observation: 搜到 5 篇相关文章
Thought: 第一篇看起来是官方原文，我需要读它
Action: read_url("https://...")
Observation: 财报内容...
Thought: 数据已有，我可以开始分析了
Action: write_analysis(...)
Final Answer: ...
</pre>

<p><b>优势</b>：实现简单，调试直观（每一步都看得到）；</p>
<p><b>劣势</b>：每步都要 LLM 调用，慢且贵；</p>
<p><b>适合</b>：复杂决策、需要中间结果调整方向的任务。</p>

<h4>架构 ②：Plan-and-Execute（规划-执行）</h4>

<p>2023 年提出，思路是<b>先一次性把所有步骤规划完，再分别执行</b>：</p>

<pre>
[规划阶段] LLM 一次性输出：
1. 搜索特斯拉财报
2. 读取财报内容
3. 搜索 2023 Q3 财报对比
4. 生成分析报告
5. 排版输出

[执行阶段] 按计划执行步骤 1-5
</pre>

<p><b>优势</b>：LLM 调用次数少，速度快；</p>
<p><b>劣势</b>：计划一旦做错，后面错到底；</p>
<p><b>适合</b>：流程明确、不需要根据中间结果调整的任务。</p>

<h4>架构 ③：Chain-of-Thought（思维链）</h4>

<p>不算独立架构，是一种通用提示技巧——让 LLM 输出"思考过程"。</p>

<p>例子：</p>
<pre>
问：小明有 5 个苹果，给了小红 2 个，又买了 3 个，最后有几个？

普通回答：6 个 ❌（错了）

CoT 回答：
Step 1: 小明开始有 5 个
Step 2: 给了小红 2 个，剩 5-2=3 个
Step 3: 又买了 3 个，3+3=6 个
答案：6 个 ✅
</pre>

<p>关键在于让模型"显式思考"，对复杂推理类任务准确率提升 30-50%。</p>

<h4>架构 ④：Tree-of-Thoughts（思维树）</h4>

<p>2023 年普林斯顿提出。CoT 是单链思考，ToT 是<b>并行多链思考 + 选最优</b>。</p>

<pre>
                问题
                 │
        ┌────────┼────────┐
       想法 A   想法 B   想法 C
        │       │       │
      展开    展开    展开
        │       │       │
      评分    评分    评分
                 │
              选最高分继续
</pre>

<p><b>优势</b>：复杂问题（如数学竞赛、规划游戏）准确率比 CoT 再提升 20-40%；</p>
<p><b>劣势</b>：LLM 调用爆炸（每个分支都要算），成本高；</p>
<p><b>适合</b>：高价值任务、研究/探索性任务。</p>

<h4>架构 ⑤：Multi-Agent（多智能体协作）</h4>

<p>2024 年最热门的范式。多个 Agent 各司其职、相互配合：</p>

<pre>
[产品 Agent] 输出需求文档
       ↓
[设计 Agent] 输出 UI 草图
       ↓
[前端 Agent] + [后端 Agent] 并行开发
       ↓
[测试 Agent] 自动测试
       ↓
[部署 Agent] 上线
</pre>

<p><b>典型框架</b>：</p>
<ul>
<li><b>AutoGen</b>（微软）—— 多 Agent 对话协作</li>
<li><b>CrewAI</b>—— 角色扮演式 Agent 协作</li>
<li><b>MetaGPT</b>—— 模拟软件公司的多 Agent 协作</li>
<li><b>AutoGPT</b>—— 单 Agent 但能自主拆解任务</li>
</ul>

<p><b>典型应用</b>：</p>
<ul>
<li>研究报告生成（搜索 Agent + 写作 Agent + 校对 Agent）；</li>
<li>客服系统（理解 Agent + 知识 Agent + 升级 Agent）；</li>
<li>代码开发（架构 Agent + 编码 Agent + 测试 Agent）。</li>
</ul>

<h3>4. MCP 协议：AI 时代的"USB-C"</h3>

<p><b>背景</b>：2024 年 11 月，Anthropic（Claude 公司）开源了 <b>Model Context Protocol（MCP）</b>。</p>

<p><b>问题</b>：以前每个 LLM 应用想接入工具（数据库、API、文件系统），都要单独写适配代码——好比每种电子设备都有自己的接口。</p>

<p><b>MCP 解决的事</b>：定义一个标准协议，所有 AI 应用都能用统一方式调用工具。就像 USB-C 让所有设备都能用同一根线。</p>

<p><b>MCP 三大角色</b>：</p>

<table>
<tr><th>角色</th><th>作用</th><th>例子</th></tr>
<tr><td>MCP Client</td><td>AI 应用方（消费工具）</td><td>Claude Desktop / Cursor / 自己的 Agent</td></tr>
<tr><td>MCP Server</td><td>工具提供方（提供能力）</td><td>GitHub 官方 MCP / Notion / 公司内部 API</td></tr>
<tr><td>MCP Protocol</td><td>双方通信的标准</td><td>JSON-RPC over stdio/HTTP</td></tr>
</table>

<p><b>MCP 的实际意义</b>：</p>
<ul>
<li>对开发者：一次开发 MCP Server，所有 MCP 兼容的 AI 应用都能用；</li>
<li>对 AI 应用：用户可以"安装插件"扩展 AI 能力，类似浏览器扩展生态；</li>
<li>对企业：把内部系统封装成 MCP Server，员工用任何 AI 都能查公司数据。</li>
</ul>

<p><b>主流 MCP Server 生态（2025 年）</b>：</p>
<ul>
<li>GitHub / GitLab —— 仓库操作</li>
<li>Slack / Notion / 飞书 —— 协作工具</li>
<li>PostgreSQL / MongoDB —— 数据库</li>
<li>Filesystem —— 本地文件</li>
<li>Google Drive / OneDrive —— 云存储</li>
<li>各大云厂商（AWS/Azure/腾讯云）官方 MCP</li>
</ul>

<p><b>MCP 是 AI Agent 的下一代基础设施，2025 年所有 AI 产品经理都必须会用</b>。</p>

<h3>5. Agent 落地案例 4 则</h3>

<h4>案例 1：Devin（首个"AI 程序员"）</h4>

<p><b>背景</b>：2024 年 3 月，Cognition 公司发布 Devin，号称"全球首个 AI 软件工程师"。</p>

<p><b>能力</b>：</p>
<ul>
<li>给定一个 GitHub 仓库 + 一个 issue，能自主写代码、跑测试、提交 PR；</li>
<li>在 SWE-bench（真实软件工程任务）上得分 13.86%（之前最高 1.96%）；</li>
<li>能处理简单的客户端 bug、新功能开发。</li>
</ul>

<p><b>架构</b>：ReAct + 长期记忆 + 工具集（终端、浏览器、代码编辑器） + 反思机制。</p>

<p><b>启示</b>：</p>
<ul>
<li>Agent 必须有完整工具集（不是只会调 API），让它能像人一样"操作电脑"；</li>
<li>SWE-bench 13% 听起来不高，但已经能处理大量重复性开发任务；</li>
<li>2024 年 Q4 实际数据：Devin 真实场景下成功率约 20-30%，但每次成本 1-3 美元；</li>
<li>启示开发团队：人 + Agent 协作模式开始替代纯人工开发。</li>
</ul>

<h4>案例 2：Claude Computer Use</h4>

<p><b>背景</b>：2024 年 10 月 Anthropic 发布 Computer Use（计算机使用）能力——让 Claude 能像人一样看屏幕、移动鼠标、点击、打字。</p>

<p><b>能力</b>：</p>
<ul>
<li>截屏识别屏幕内容；</li>
<li>自主决定移动鼠标到哪、点击什么；</li>
<li>能完成"打开浏览器搜索/填表单/订机票"等任务。</li>
</ul>

<p><b>意义</b>：所有现有软件不需要 API 改造，AI 都能用。这是 Agent 走出"API 围栏"的关键一步。</p>

<p><b>挑战</b>：</p>
<ul>
<li>速度慢（每次截屏 + 决策 + 操作要几秒）；</li>
<li>误操作风险（点错按钮可能造成业务事故）；</li>
<li>OSWorld 基准 14% 的成功率，离实用还远。</li>
</ul>

<h4>案例 3：阿里通义千问 Qwen-Agent（中国实践）</h4>

<p><b>背景</b>：2024 年阿里推出 Qwen-Agent 框架，支撑了一系列内部 Agent 应用。</p>

<p><b>典型应用：通义千问 App"长文档助手"</b></p>
<ul>
<li>用户上传 100 页 PDF，AI 自主拆解成章节；</li>
<li>多 Agent 协作：每个 Agent 读一章；</li>
<li>主 Agent 整合各 Agent 的总结；</li>
<li>用户提问时，主 Agent 决定"问哪个 Agent"；</li>
<li>成本控制：长文档读取一次，后续问答只调小 Agent。</li>
</ul>

<p><b>启示</b>：Multi-Agent 在中文长文档场景非常实用——传统 RAG 容易遗漏全局信息，多 Agent 能解决"宏观+微观"问题。</p>

<h4>案例 4：Salesforce Agentforce（B 端范例）</h4>

<p><b>背景</b>：2024 年 9 月 Salesforce 推出 Agentforce 平台，主打"AI 数字员工"。</p>

<p><b>核心 Agent 类型</b>：</p>
<ul>
<li><b>Sales Agent</b>—— 自动跟进 lead，发邮件，约会议；</li>
<li><b>Service Agent</b>—— 处理客户工单，多轮对话解决问题；</li>
<li><b>Commerce Agent</b>—— 推荐商品，引导购买；</li>
<li><b>Marketing Agent</b>—— 写营销文案，做 A/B 测试。</li>
</ul>

<p><b>商业模式创新</b>：按"对话次数"收费（2 美元/对话），不按席位 → 标志着从 SaaS 到 AaaS 的转变。</p>

<p><b>2025 年数据</b>：上线 6 个月，Salesforce 老客户中 30% 已部署至少一个 Agent；预计 2026 年 ARR 贡献 10 亿美元。</p>

<h3>6. 自己设计一个 Agent：6 步法</h3>

<p>用一个具体例子——"给我做一个'每周科技新闻摘要'Agent"——演示设计流程：</p>

<p><b>第 1 步：定义目标</b><br>
明确 Agent 要做什么，输出什么。<br>
- 输入：用户订阅的领域（如"AI、自动驾驶"）<br>
- 输出：每周一邮件，包含 5-10 条精选新闻 + 简评</p>

<p><b>第 2 步：拆解任务</b><br>
- 搜索新闻<br>
- 筛选高价值（去重/去广告/按重要性排序）<br>
- 总结每条<br>
- 整合排版<br>
- 发邮件</p>

<p><b>第 3 步：选择架构</b><br>
任务流程明确 → 用 Plan-and-Execute（不用 ReAct，因为不需要边走边调整）。</p>

<p><b>第 4 步：选择工具</b><br>
- 搜索：Tavily API（专为 AI 设计的搜索）<br>
- 网页阅读：requests + BeautifulSoup<br>
- 总结：调 LLM<br>
- 发邮件：SMTP 或 SendGrid API</p>

<p><b>第 5 步：设计记忆</b><br>
- 短期：本次任务上下文<br>
- 长期：用户偏好（领域）+ 已发送过的新闻（避免重复推送）</p>

<p><b>第 6 步：评估 + 反馈</b><br>
- 用户每条新闻可以"点赞/不喜欢"<br>
- 反馈数据用于调整下周筛选权重<br>
- 每月人工评估一次：内容是否有价值、有无明显错漏</p>

<h3>7. Agent 当前局限与未来</h3>

<p><b>2025 年 Agent 的真实局限（PM 必须诚实告诉用户）</b>：</p>

<ol>
<li><b>可靠性低</b>：复杂任务成功率仅 30-50%，需要人工兜底；</li>
<li><b>速度慢</b>：完成一个复杂任务可能 5-30 分钟（远比人慢）；</li>
<li><b>成本高</b>：单次复杂任务 0.5-5 美元 API 成本；</li>
<li><b>不可控</b>：可能调错工具/做错决策，缺乏完善权限管理；</li>
<li><b>幻觉链式放大</b>：一步错，后面全错。</li>
</ol>

<p><b>未来 12-24 个月的关键趋势</b>：</p>

<ul>
<li><b>专业化 Agent</b>：通用 Agent 难做，垂类 Agent（法律 Agent、医疗 Agent）会先成熟；</li>
<li><b>Agent OS</b>：操作系统级别的 Agent 调度（Apple Intelligence / 华为小艺）；</li>
<li><b>本地小模型 + 云端大模型</b>：简单任务本地处理，复杂任务云端，平衡成本和隐私；</li>
<li><b>Agent 安全</b>：Prompt 注入、越权操作、数据泄漏将成为最大挑战，催生"Agent 防火墙"赛道。</li>
</ul>

<h3>8. 学习要点 & 自检清单</h3>

<ol>
<li>Agent ≠ Chatbot——核心是"完成任务"而非"回答问题"；</li>
<li>4 大核心能力：Planning + Memory + Tools + Reflection；</li>
<li>5 种架构：ReAct/Plan-Execute/CoT/ToT/Multi-Agent，按场景选；</li>
<li>ReAct 适合复杂决策，Plan-Execute 适合流程明确，Multi-Agent 适合分工协作；</li>
<li>Function Calling 是 Agent 调工具的底层机制，必须掌握；</li>
<li>MCP 协议是 2024 年 Agent 时代的"USB-C"，2025 年必学；</li>
<li>Devin/Computer Use 等先驱已证明 Agent 可行，但成功率/成本仍是瓶颈；</li>
<li>商业模式从 SaaS 转向 AaaS（按结果付费），是 PM 必须理解的转变；</li>
<li>设计 Agent 6 步：定目标 → 拆任务 → 选架构 → 选工具 → 设计记忆 → 评估反馈；</li>
<li>当前 Agent 仍有可靠性/速度/成本/可控性问题，PM 要诚实告诉用户。</li>
</ol>
"""
