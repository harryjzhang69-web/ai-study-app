# -*- coding: utf-8 -*-
"""
AI 学习宝典 · 章节配置中心 (v2.0 完整版)
所有 10 章均为完整版（每章 8000-12000 字），从 content/chXX.py 加载。
"""

from __future__ import annotations

from content import ch01, ch02, ch03, ch04, ch05, ch06, ch07, ch08, ch09, ch10

CHAPTER_INFO = {
    1: {
        "title": "第 1 章 · AI 发展史与核心概念",
        "summary": "AI / ML / DL / LLM / GenAI 五大概念彻底厘清；70 年发展史 4 次寒冬 3 次浪潮；2025 年全球与中国 AI 行业格局。",
        "module": ch01,
    },
    2: {
        "title": "第 2 章 · 大语言模型原理与 Transformer",
        "summary": "从 Token、Embedding 讲到 Transformer / Attention 内部机制；预训练 SFT RLHF 全流程；幻觉根因与 5 种缓解方案。",
        "module": ch02,
    },
    3: {
        "title": "第 3 章 · Prompt 工程实战",
        "summary": "5 大经典框架（CRISPE / CO-STAR / RTF / BROKE / ICIO）+ 30 个真实场景模板 + 6 大高级技巧 + Prompt 注入安全。",
        "module": ch03,
    },
    4: {
        "title": "第 4 章 · AI 产品经理方法论",
        "summary": "AI PM 与传统 PM 本质差异；AI 三要素（场景 / 数据 / 模型）；5 步法判需求；PMF 验证 4 步；6 个真实落地案例。",
        "module": ch04,
    },
    5: {
        "title": "第 5 章 · RAG 与企业知识库",
        "summary": "RAG 完整 7 环节流程；向量库 / Embedding 选型；5 种 RAG 变体；12 招调优；4 个企业 RAG 落地案例（含血泪坑）。",
        "module": ch05,
    },
    6: {
        "title": "第 6 章 · AI Agent 与工作流",
        "summary": "Agent 4 大核心能力（Planning/Memory/Tools/Reflection）；5 种 Agent 架构；MCP 协议；Devin/Computer Use 案例剖析。",
        "module": ch06,
    },
    7: {
        "title": "第 7 章 · AI 应用场景全景（12 大行业）",
        "summary": "金融 / 医疗 / 教育 / 零售 / 制造 / 法律 / 媒体 / 政务 / 物流 / 农业 / 能源 / HR 全行业落地与 ROI 测算。",
        "module": ch07,
    },
    8: {
        "title": "第 8 章 · AI 评估与 AB 测试",
        "summary": "评估三层指标（能力 / 体验 / 业务）；主流 Benchmark；自建评估集 4 步法；AI 产品 AB 测试 + 灰度发布；3 个翻车复盘。",
        "module": ch08,
    },
    9: {
        "title": "第 9 章 · AI 商业化路径",
        "summary": "5 大商业模式（API / 订阅 / 按次 / 企业 / AaaS）；定价 4 步 + 降本 6 招；OpenAI / Anthropic / Cursor 财报拆解。",
        "module": ch09,
    },
    10: {
        "title": "第 10 章 · AI 从业与持续成长",
        "summary": "AI 行业岗位地图（PM/算法/工程/解决方案）；薪资水平与公司分布；JD 解读 + 简历包装；100 道高频面试题；3/6/12 月成长路径。",
        "module": ch10,
    },
}


CHAPTERS = []
for cid in range(1, 11):
    info = CHAPTER_INFO[cid]
    CHAPTERS.append({
        "id": cid,
        "title": info["title"],
        "summary": info["summary"],
        "content": info["module"].CONTENT,
        "is_full": True,
    })
