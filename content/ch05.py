"""第 5 章：RAG 与企业知识库"""

CONTENT = """
<h2>第 5 章 RAG 与企业知识库：让 AI 拥有"专属大脑"</h2>

<blockquote>
<b>本章学习目标</b><br>
1. 搞懂 RAG 是什么、为什么需要它（讲透"幻觉"和"长尾知识"问题）；<br>
2. 掌握 RAG 完整流程的 7 个环节，每个环节的关键决策；<br>
3. 学会评估和优化 RAG 系统（5 个核心指标 + 12 个调优手段）；<br>
4. 看懂 5 种 RAG 变体（Naive/Advanced/Modular/GraphRAG/Self-RAG）；<br>
5. 复盘 4 个企业 RAG 落地案例（含血泪坑）。
</blockquote>

<h3>1. 核心概念：什么是 RAG？为什么人人在做？</h3>

<p><b>RAG = Retrieval Augmented Generation = 检索增强生成</b></p>

<p>用大白话讲：让大模型在回答问题前，先去"查资料"，再基于资料生成答案。</p>

<p>用一个类比：</p>
<ul>
<li><b>纯 LLM</b> = 一个特别博学但<b>知识停留在训练时</b>的人，回答全靠记忆；</li>
<li><b>RAG</b> = 同一个人，但每次回答前能<b>翻书</b>查最新资料再回答。</li>
</ul>

<p><b>为什么需要 RAG？4 大刚需场景：</b></p>

<table>
<tr><th>痛点</th><th>纯 LLM 的问题</th><th>RAG 的解决方案</th></tr>
<tr><td>知识时效</td><td>GPT-4 训练数据停留在 2023-12，不知道之后的事</td><td>检索最新文档/网页/数据库</td></tr>
<tr><td>专业领域</td><td>不知道你公司内部的产品文档/SOP/客户案例</td><td>把企业知识库喂给检索系统</td></tr>
<tr><td>幻觉</td><td>对不知道的事会编造答案</td><td>找不到资料就回答"不知道"，找到资料就引用回答</td></tr>
<tr><td>可追溯</td><td>答案没有出处，无法验证</td><td>每个答案标注引用来源，可点击溯源</td></tr>
</table>

<p><b>RAG vs 微调：什么时候用哪个？</b></p>

<table>
<tr><th>维度</th><th>RAG</th><th>微调</th></tr>
<tr><td>知识更新</td><td>实时（改文档即可）</td><td>需重新训练</td></tr>
<tr><td>成本</td><td>低（向量化文档即可）</td><td>高（需 GPU + 标注数据）</td></tr>
<tr><td>适合场景</td><td>知识问答、客服、文档助手</td><td>风格定制、特定任务格式化</td></tr>
<tr><td>可解释性</td><td>高（有引用来源）</td><td>低（黑箱）</td></tr>
<tr><td>典型例子</td><td>企业内部知识助手</td><td>法律文书生成器</td></tr>
</table>

<p><b>结论</b>：90% 的企业 AI 需求 RAG 就够了，微调是少数高定制需求才用。</p>

<h3>2. RAG 完整流程：7 个环节</h3>

<pre>
┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ ① 文档加载   │→│ ② 文档切分   │→│ ③ 向量化     │→│ ④ 存入向量库 │
│ Loading      │  │ Chunking     │  │ Embedding    │  │ Vector Store │
└──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘
                                                              │
                                                              ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ ⑦ 答案返回   │←│ ⑥ LLM 生成   │←│ ⑤ 检索召回   │←│ 用户提问     │
│ + 引用       │  │ + Prompt     │  │ Retrieval    │  │ Query        │
└──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘
</pre>

<p>下面把每个环节讲透——这是 RAG PM 的核心知识。</p>

<h4>环节 ①：文档加载（Loading）</h4>

<p><b>要解决的问题</b>：把各种格式的文档变成统一的纯文本。</p>

<p><b>常见文档格式</b>及对应工具：</p>
<ul>
<li>PDF：PyPDF2 / pdfplumber / Unstructured（Unstructured 对扫描件 + OCR 支持最好）</li>
<li>Word：python-docx / Unstructured</li>
<li>PPT：python-pptx</li>
<li>Excel：openpyxl / pandas</li>
<li>HTML：BeautifulSoup / Trafilatura（去广告效果好）</li>
<li>Markdown：原生读取</li>
<li>图片中的文字：Tesseract OCR / PaddleOCR / 通义千问 VL（多模态模型直接看图）</li>
</ul>

<p><b>典型坑</b>：</p>
<ul>
<li>PDF 扫描件用 PyPDF2 读出来全是空——必须用 OCR；</li>
<li>表格被读成乱序——要用 Unstructured 的 hi_res 模式；</li>
<li>页眉页脚反复出现污染检索——加正则清洗；</li>
<li>合同/财报里的多列布局被读成串行——需要专门的版面分析工具。</li>
</ul>

<h4>环节 ②：文档切分（Chunking）</h4>

<p><b>要解决的问题</b>：LLM 的上下文窗口有限，不可能把整本书丢给它。要切成"块"再检索。</p>

<p><b>切分的核心矛盾</b>：</p>
<ul>
<li>切太小 → 上下文不足，答非所问</li>
<li>切太大 → 检索精度低，浪费 token</li>
</ul>

<p><b>主流切分策略</b>：</p>

<table>
<tr><th>策略</th><th>方法</th><th>适用场景</th></tr>
<tr><td>固定长度</td><td>每 500 字符切一刀</td><td>简单粗暴，万能但效果一般</td></tr>
<tr><td>滑动窗口</td><td>500 字符块 + 100 字符重叠</td><td>避免被切断的句子丢上下文</td></tr>
<tr><td>语义切分</td><td>按段落/小节/章节切</td><td>结构化文档（论文/教材）</td></tr>
<tr><td>递归切分</td><td>先按章节切，太长再按段落，再按句子</td><td>长文档万能方案</td></tr>
<tr><td>语义聚类</td><td>计算句子相似度，相似的合并</td><td>非结构化对话/聊天记录</td></tr>
</table>

<p><b>实战推荐参数</b>（基于 OpenAI 官方建议 + 大量实测）：</p>
<ul>
<li>中文文档：每块 <b>800-1200 字</b>，重叠 <b>100-200 字</b></li>
<li>英文文档：每块 <b>500-1000 tokens</b>，重叠 <b>50-100 tokens</b></li>
<li>代码文档：按函数/类切分（不要切断函数）</li>
<li>对话记录：按"轮次"切分（用户问 + AI 答 = 一块）</li>
</ul>

<p><b>典型踩坑</b>：</p>
<ul>
<li>把"产品规格表"按 500 字切，结果型号和参数被切到不同块——必须按表格行切；</li>
<li>把法律条文切到一半，"不得"被切走，导致回答完全相反——必须按条款切；</li>
<li>没加重叠窗口，检索到的块前后文缺失——必须加 10-20% 重叠。</li>
</ul>

<h4>环节 ③：向量化（Embedding）</h4>

<p><b>要解决的问题</b>：把文本转成"向量"（一串数字），相似的文本对应相近的向量。</p>

<p>原理：用预训练模型把每个文本块映射到 768~3072 维空间。"猫"和"狗"的向量距离近，"猫"和"汽车"距离远。</p>

<p><b>主流 Embedding 模型</b>（2025 年）：</p>

<table>
<tr><th>模型</th><th>维度</th><th>价格</th><th>中文表现</th><th>使用建议</th></tr>
<tr><td>OpenAI text-embedding-3-small</td><td>1536</td><td>$0.00002/1k tokens</td><td>良好</td><td>通用首选，便宜</td></tr>
<tr><td>OpenAI text-embedding-3-large</td><td>3072</td><td>$0.00013/1k tokens</td><td>优秀</td><td>追求效果</td></tr>
<tr><td>BGE-M3（智源）</td><td>1024</td><td>开源免费</td><td>极好</td><td>中文场景首选</td></tr>
<tr><td>BGE-Large-zh</td><td>1024</td><td>开源免费</td><td>极好</td><td>纯中文场景</td></tr>
<tr><td>Cohere embed-multilingual-v3</td><td>1024</td><td>$0.0001/1k tokens</td><td>好</td><td>多语言</td></tr>
<tr><td>百度 ERNIE-Embedding</td><td>1024</td><td>0.0005 元/1k tokens</td><td>好</td><td>国内合规要求</td></tr>
</table>

<p><b>选型建议</b>：</p>
<ul>
<li>纯中文 + 开源：BGE-M3</li>
<li>中英混合 + 商业：OpenAI text-embedding-3-small</li>
<li>追求最佳效果：text-embedding-3-large</li>
<li>合规要求（数据不出国）：BGE-M3 私有部署</li>
</ul>

<h4>环节 ④：向量库（Vector Store）</h4>

<p><b>要解决的问题</b>：向量化后的数据要存起来，且要能"快速找最近的 K 个"。</p>

<p><b>主流向量库对比</b>：</p>

<table>
<tr><th>产品</th><th>类型</th><th>优势</th><th>适用规模</th></tr>
<tr><td>Pinecone</td><td>SaaS</td><td>开箱即用，性能强</td><td>中大型，1 千万+</td></tr>
<tr><td>Weaviate</td><td>开源 + SaaS</td><td>支持混合搜索</td><td>中型，百万级</td></tr>
<tr><td>Milvus</td><td>开源</td><td>性能极强，企业级</td><td>大型，亿级</td></tr>
<tr><td>Qdrant</td><td>开源</td><td>Rust 实现，单机性能好</td><td>中型，千万级</td></tr>
<tr><td>Chroma</td><td>开源</td><td>轻量，集成简单</td><td>小型 demo，10 万以下</td></tr>
<tr><td>FAISS</td><td>库</td><td>Meta 出品，纯库</td><td>研究/小项目</td></tr>
<tr><td>PGVector</td><td>PostgreSQL 插件</td><td>已用 PG 的顺手</td><td>中小型，百万级</td></tr>
</table>

<p><b>选型简化决策</b>：</p>
<ul>
<li>Demo / 个人项目：Chroma（5 行代码搞定）</li>
<li>已经用 PostgreSQL：直接装 PGVector 插件</li>
<li>商业公司不想运维：Pinecone（最贵但最省心）</li>
<li>大规模 + 私有部署：Milvus</li>
</ul>

<h4>环节 ⑤：检索召回（Retrieval）</h4>

<p><b>要解决的问题</b>：用户提问 → 向量化 → 在向量库找 Top K 个最相关块。</p>

<p><b>3 种检索方式</b>：</p>

<table>
<tr><th>方式</th><th>原理</th><th>优势</th><th>劣势</th></tr>
<tr><td>稠密检索（向量）</td><td>语义相似度</td><td>理解同义词</td><td>关键词命中差</td></tr>
<tr><td>稀疏检索（BM25）</td><td>关键词匹配</td><td>专有名词命中准</td><td>不懂同义</td></tr>
<tr><td>混合检索</td><td>两者加权融合</td><td>兼具优势</td><td>实现复杂</td></tr>
</table>

<p><b>实战经验</b>：单纯向量检索在中文场景下经常翻车——比如用户问"GPT-4o 价格"，向量检索可能召回"GPT-4 价格"和"OpenAI 收费"，但漏掉真正的"GPT-4o 价格"那一块。<b>混合检索（BM25 + 向量）+ Rerank</b> 几乎是企业级标配。</p>

<p><b>Top K 设置</b>：</p>
<ul>
<li>初始召回 K=20（宽召回，避免漏）</li>
<li>Rerank 后保留 K=3~5（精排，控制 token）</li>
</ul>

<h4>环节 ⑥：LLM 生成</h4>

<p><b>要解决的问题</b>：把检索到的内容塞给 LLM，让它基于内容生成答案。</p>

<p><b>核心 Prompt 模板</b>：</p>
<pre>
你是一个专业的企业知识助手。请基于以下"参考资料"回答用户问题。

要求：
1. 答案必须来自参考资料，不得编造；
2. 如果参考资料无法回答，请回答"根据已有资料无法回答"；
3. 答案末尾标注引用来源[1][2]。

【参考资料】
[1] {chunk_1.content}
来源：{chunk_1.source}

[2] {chunk_2.content}
来源：{chunk_2.source}

【用户问题】
{user_question}

【你的回答】
</pre>

<p><b>关键技巧</b>：</p>
<ul>
<li>用 Markdown 分块标注资料，LLM 容易理解；</li>
<li>明确告诉它"不知道就说不知道"——不然会幻觉；</li>
<li>要求标注引用来源，方便用户验证；</li>
<li>如果用户问题模糊，可以先 LLM 改写 query，再检索（Query Rewriting）。</li>
</ul>

<h4>环节 ⑦：答案返回 + 引用</h4>

<p><b>要做的事</b>：把 LLM 生成的答案 + 引用来源返回给用户。</p>

<p><b>体验设计要点</b>：</p>
<ul>
<li>引用来源做成可点击链接，跳转原文；</li>
<li>引用来源高亮原文中被引用的具体段落（不是整篇文档）；</li>
<li>答案输出用流式（streaming），用户感觉响应快；</li>
<li>提供"答案不准？"反馈按钮，收集 bad case 优化。</li>
</ul>

<h3>3. RAG 评估：5 个核心指标</h3>

<p>RAG 系统不是上线就完事了，必须建立评估体系持续优化。</p>

<table>
<tr><th>指标</th><th>含义</th><th>计算方式</th><th>合格线</th></tr>
<tr><td>召回率（Recall）</td><td>正确答案是否在 Top K 中</td><td>命中数 / 总测试问题数</td><td>>85%</td></tr>
<tr><td>精确率（Precision）</td><td>Top K 中真正相关的比例</td><td>相关块数 / Top K</td><td>>60%</td></tr>
<tr><td>答案准确率</td><td>LLM 最终答案是否对</td><td>人工标注</td><td>>80%</td></tr>
<tr><td>幻觉率</td><td>答案中编造的比例</td><td>1 - (引用资料的句子 / 总句子)</td><td><10%</td></tr>
<tr><td>响应延迟</td><td>从提问到答案完成时间</td><td>P95 延迟</td><td><5 秒</td></tr>
</table>

<p><b>建立测试集的方法</b>：</p>
<ol>
<li>从真实用户对话中筛 100-200 个典型问题；</li>
<li>人工标注每个问题的"标准答案"和"答案应该来自哪个文档";</li>
<li>每次系统改动后跑一次测试集，看 5 个指标变化；</li>
<li>使用 RAGAS、TruLens 等工具自动化评估。</li>
</ol>

<h3>4. 5 种 RAG 变体：从基础到高阶</h3>

<h4>① Naive RAG（朴素 RAG）</h4>
<p>就是上面讲的标准流程——加载 → 切分 → 向量化 → 检索 → 生成。<b>适合：Demo / POC / 简单场景</b>。问题：切分粗糙、检索粗糙、对长文档支持差。</p>

<h4>② Advanced RAG（增强 RAG）</h4>
<p>在 Naive 基础上加了多个优化点：</p>
<ul>
<li><b>Query Rewriting</b>：用 LLM 把用户问题改写成更适合检索的形式</li>
<li><b>Hybrid Search</b>：BM25 + 向量检索混合</li>
<li><b>Rerank</b>：用 Cross-Encoder 模型对初召回结果重排序</li>
<li><b>Metadata Filtering</b>：按文档类型、时间、作者等元数据过滤</li>
<li><b>Sentence Window</b>：检索单句，但返回前后 N 句作为上下文</li>
</ul>
<p><b>适合：90% 的生产环境</b>。这是当前的事实标准。</p>

<h4>③ Modular RAG（模块化 RAG）</h4>
<p>把 RAG 流程拆成可插拔模块，可以根据场景动态组合。比如：</p>
<ul>
<li>简单问题 → 直接检索 + 回答</li>
<li>复杂问题 → 先分解 → 多次检索 → 综合回答</li>
<li>需要计算的问题 → 先检索 → 调用计算工具 → 回答</li>
</ul>
<p><b>适合：复杂业务场景，需要根据问题类型走不同流程</b>。</p>

<h4>④ GraphRAG（图谱 RAG）</h4>
<p>微软 2024 年提出。核心思想：不只是把文档切成块，还要构建知识图谱（实体 + 关系），检索时同时利用文本和图谱。</p>
<p><b>优势</b>：擅长回答"全局性"问题，如"这本书的核心思想是什么"——传统 RAG 只能检索局部块，GraphRAG 能从图谱看全貌。</p>
<p><b>劣势</b>：构建成本高（建图需要大量 LLM 调用），适合超大文档库。</p>

<h4>⑤ Self-RAG（自反思 RAG）</h4>
<p>2023 年论文提出。核心思想：让 LLM 在生成过程中"反思"——是否需要检索、检索内容是否相关、生成内容是否被支撑。</p>
<p><b>流程</b>：</p>
<ol>
<li>判断是否需要检索（很多问题用 LLM 内置知识就够）；</li>
<li>检索后判断是否相关（不相关就重新检索或不用）；</li>
<li>生成后自评是否真的基于了检索内容。</li>
</ol>
<p><b>适合：高准确率要求场景（如医疗/法律），延迟可以高一点</b>。</p>

<h3>5. RAG 调优：12 个真实可用的手段</h3>

<p>按性价比排序（从最容易做、效果最明显的开始）：</p>

<ol>
<li><b>调整 Chunk 大小</b>——从 500 → 1000 → 1500 各试一次，看哪个效果最好</li>
<li><b>加 Chunk 重叠</b>——10-20% 重叠能解决很多"答案被切断"问题</li>
<li><b>开启混合检索</b>——加上 BM25，对专有名词（型号/产品名）命中率大涨</li>
<li><b>加 Rerank</b>——用 BGE-Reranker / Cohere Rerank，Top 5 精度可提升 20-40%</li>
<li><b>升级 Embedding 模型</b>——从 ada-002 换 BGE-M3 或 text-embedding-3-large</li>
<li><b>Query 改写</b>——让 LLM 把口语化问题改成检索友好的形式</li>
<li><b>多 Query 召回</b>——同一问题生成 3-5 个不同表述，分别召回再合并</li>
<li><b>元数据过滤</b>——按时间、部门、文档类型先过滤再检索</li>
<li><b>HyDE（假设性回答）</b>——先用 LLM 生成假设答案，用答案去检索（解决问题和答案语言风格不一致）</li>
<li><b>父子文档</b>（Sentence Window）——检索小块，返回大块上下文</li>
<li><b>引用与高亮</b>——在 LLM Prompt 里要求标注引用，强制对齐文档</li>
<li><b>Bad Case 闭环</b>——用户反馈错误答案后，把这条加入测试集，定期回归</li>
</ol>

<h3>6. 企业 RAG 落地案例 4 则</h3>

<h4>案例 1：摩根士丹利 GPT 助手（金融业）</h4>

<p><b>背景</b>：2023 年 9 月上线，给 1.6 万名财富顾问用，覆盖 10 万+ 内部研究报告。</p>

<p><b>关键技术</b>：</p>
<ul>
<li>底层模型：GPT-4 + 自有 RAG 系统</li>
<li>文档库：所有内部研报、合规文件、市场分析（10 万+ 文档）</li>
<li>评估：每个回答必须有引用来源，合规审计可追溯</li>
</ul>

<p><b>效果</b>：</p>
<ul>
<li>顾问查找信息时间从平均 30 分钟 → 3 分钟；</li>
<li>新人培训周期从 6 个月 → 2 个月；</li>
<li>使用率：上线 6 个月内 90% 的财富顾问每周使用。</li>
</ul>

<p><b>关键启示</b>：金融业 RAG 的"硬要求"是可追溯——每个答案必须能定位到原文。</p>

<h4>案例 2：李宁智能客服（零售业）</h4>

<p><b>背景</b>：2024 年初接入 AI 客服，覆盖售前咨询、售后处理。</p>

<p><b>知识库内容</b>：</p>
<ul>
<li>3000+ 商品 SKU 详情（材质、尺码、洗涤）</li>
<li>500+ 常见 FAQ（运费、退换、会员）</li>
<li>50+ 处理 SOP（退款流程、投诉处理）</li>
</ul>

<p><b>关键设计</b>：</p>
<ul>
<li>商品库每天自动同步（增量更新）；</li>
<li>多轮对话上下文保持（用户问"那它有红色吗"能理解"它"指上文商品）；</li>
<li>不确定时转人工。</li>
</ul>

<p><b>效果</b>：</p>
<ul>
<li>AI 处理率从 0 → 65%；</li>
<li>人工客服减少 40%；</li>
<li>客户满意度从 78% → 84%（AI 24 小时在线）。</li>
</ul>

<p><b>启示</b>：零售业 RAG 关键是"数据同步"——商品/价格/库存随时变。</p>

<h4>案例 3：某律所合同审查 RAG（失败案例）</h4>

<p><b>背景</b>：2023 年某中型律所投入 200 万做"AI 合同审查助手"，希望用 RAG 让 AI 帮助律师快速找出合同风险条款。</p>

<p><b>翻车点</b>：</p>
<ul>
<li>用了 Naive RAG，每次只检索 Top 3 段落 → 漏了关键风险条款；</li>
<li>合同 PDF 多列布局被读串行，文本错乱；</li>
<li>法律术语向量不准（"违约金"和"赔偿金"意思相近但法律意义不同）；</li>
<li>律师反馈"漏掉风险点比没用还危险"，使用率 < 5%。</li>
</ul>

<p><b>2024 年修复方案</b>：</p>
<ul>
<li>切换 Advanced RAG（混合检索 + Rerank）；</li>
<li>用专门的法律领域 Embedding 模型（LegalBERT）；</li>
<li>每个合同条款单独成块，绝不跨条款；</li>
<li>多 Query 召回：每个风险点用 3 个表述去检索；</li>
<li>建立 1000 条法律 Bad Case 测试集，每周回归。</li>
</ul>

<p><b>修复后效果</b>：风险点召回率从 60% → 92%，律师使用率达 70%。</p>

<p><b>启示</b>：高风险领域不能用 Naive RAG，必须从 Advanced 起步 + 专业 Embedding + 严格评估。</p>

<h4>案例 4：阿里通义灵码（代码 RAG）</h4>

<p><b>背景</b>：2024 年阿里推出针对企业代码库的 AI 编程助手。</p>

<p><b>独特挑战</b>：代码 RAG 和文本 RAG 不一样：</p>
<ul>
<li>不能按字符切分代码——会切断函数；</li>
<li>需要理解代码结构（类、函数、调用关系）；</li>
<li>需要识别 import / 依赖关系。</li>
</ul>

<p><b>关键技术</b>：</p>
<ul>
<li>用 AST（抽象语法树）解析代码，按函数/类切块；</li>
<li>构建依赖图（哪个函数调了哪个）；</li>
<li>用代码专用 Embedding（CodeBERT / UniXcoder）；</li>
<li>检索时同时返回函数 + 它的调用者 + 被调用者上下文。</li>
</ul>

<p><b>效果</b>：在阿里内部上线后，工程师代码补全采纳率从 12%（通用 LLM）提升到 32%（带企业代码 RAG）。</p>

<h3>7. RAG 工具链：搭建一个 RAG 应用要哪些工具？</h3>

<table>
<tr><th>组件</th><th>开源选择</th><th>商业选择</th></tr>
<tr><td>编排框架</td><td>LangChain / LlamaIndex</td><td>Dify / Coze / FastGPT</td></tr>
<tr><td>文档解析</td><td>Unstructured / LLamaParse</td><td>Azure Document Intelligence</td></tr>
<tr><td>Embedding</td><td>BGE-M3 / Sentence-Transformers</td><td>OpenAI / Cohere</td></tr>
<tr><td>向量库</td><td>Milvus / Qdrant / Chroma</td><td>Pinecone / Weaviate Cloud</td></tr>
<tr><td>Rerank</td><td>BGE-Reranker</td><td>Cohere Rerank</td></tr>
<tr><td>评估</td><td>RAGAS / TruLens</td><td>LangSmith / Helicone</td></tr>
<tr><td>LLM</td><td>Llama 3 / Qwen / DeepSeek</td><td>OpenAI / Claude / 通义</td></tr>
</table>

<p><b>2025 年极简方案</b>（30 分钟跑通）：Dify + Qwen-72B + BGE-M3 + Chroma。</p>

<h3>8. 学习要点 & 自检清单</h3>

<ol>
<li>RAG = "让 AI 先翻书再回答"，解决知识时效、专业领域、幻觉、可追溯 4 大问题；</li>
<li>RAG vs 微调：RAG 改文档即可生效，微调成本高，90% 场景 RAG 够用；</li>
<li>完整流程 7 环节：加载/切分/向量化/存储/检索/生成/返回；</li>
<li>切分黄金参数：中文 800-1200 字 + 100-200 字重叠；</li>
<li>Embedding 选型：中文 BGE-M3，英文 OpenAI text-embedding-3；</li>
<li>必上"混合检索 + Rerank"——单纯向量检索翻车率高；</li>
<li>5 个评估指标：召回/精确/答案准确/幻觉率/延迟，必须有测试集；</li>
<li>5 种 RAG 变体：Naive / Advanced / Modular / GraphRAG / Self-RAG；</li>
<li>调优 12 招按性价比排序，先调 Chunk 和 Rerank 收益最大；</li>
<li>企业落地核心是"数据同步 + 评估闭环"，不是上线就完事。</li>
</ol>
"""
