# 🎓 AI 学习宝典 v2.1

> 一个离线、免安装的 **AI 全栈学习软件**，像驾考宝典一样分章节学习 + 刷题 + 模拟考试。

定位拓宽：不再局限于"AI 产品经理"，覆盖 **大模型原理 / Prompt 工程 / RAG / Agent & MCP / 评估 / 商业化 / 产品方法 / 行业落地** 等全维度，无论你是想做 AI PM、AI 工程师、AI 应用开发者，还是单纯想搞清楚 AI 是怎么回事，都能从中受益。

## ✨ 特性

- **10 大章节 · 8.5 万字干货**
  1. AI 发展史与核心概念
  2. 大语言模型原理与 Transformer
  3. Prompt 工程实战
  4. AI 产品经理方法论
  5. RAG 与企业知识库
  6. **AI Agent 与工作流**（4 大能力 / 5 种架构 / MCP 协议 / Devin & Computer Use）
  7. AI 应用场景全景（12 大行业）
  8. AI 评估与 AB 测试
  9. AI 商业化路径
  10. AI 从业与持续成长
- **350 道题库**：单选/多选/判断，含解析
- **模拟考试**：50 题 / 90 分钟 / 倒计时 / 自动判分
- **错题本**：答错自动收录，重做答对自动移除
- **学习进度**：每章完成情况一目了然
- **字体可调**：A- / A+ / 滑块（80%-180%），全局生效，持久化
- **完全离线**：无需联网，数据全部存本地
- **绿色软件**：单 .exe 文件，删除即卸载

## 📦 给最终用户

只需要：
1. 把 `dist/AI学习宝典.exe` 拷到任何 Windows 电脑
2. 双击运行
3. 学习数据自动保存在同目录的 `userdata.json`

支持系统：Windows 7 / 10 / 11（64位）

## 🛠️ 开发者

### 运行
```powershell
cd ai_study_app
py main.py
```

### 打包
```powershell
cd ai_study_app
py -m PyInstaller --clean AI学习宝典.spec
```
打包产物在 `dist/AI学习宝典.exe`，约 35 MB。

### 文件结构
```
ai_study_app/
├── main.py             # 主程序（PyQt5 UI + 业务逻辑）
├── chapters.py         # 10 章索引
├── content/
│   └── ch01.py ~ ch10.py    # 10 章正文（HTML）
├── questions.py        # 题库 v1
├── questions_extra.py  # 题库扩展
├── AI学习宝典.spec     # PyInstaller 打包配置
└── README.md
```

### 扩展题库
直接编辑 `questions.py` 或 `questions_extra.py`，格式：
```python
{"type":"single","q":"题目","options":["A","B","C","D"],"answer":1,"explain":"解析"}
{"type":"multi","q":"题目","options":["A","B","C","D"],"answer":[0,2],"explain":"解析"}
{"type":"judge","q":"题目","options":["对","错"],"answer":0,"explain":"解析"}
```
