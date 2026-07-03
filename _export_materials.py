# -*- coding: utf-8 -*-
"""把 App 内置的 10 章正文 + 题库导出成 Markdown，输出到桌面"""
import os, sys, re, html as html_lib

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

DESKTOP = os.path.join(os.environ["USERPROFILE"], "Desktop")
PKG_DIR = os.path.join(DESKTOP, "🎓 AI学习宝典 v2.1")
MAT_DIR = os.path.join(PKG_DIR, "学习资料")
os.makedirs(MAT_DIR, exist_ok=True)

from chapters import CHAPTERS
from questions import QUESTIONS

# ---------- HTML → Markdown 简易转换 ----------
def html_to_md(s: str) -> str:
    if not s:
        return ""
    out = s
    # 块级标签换行
    out = re.sub(r"<h1[^>]*>(.*?)</h1>", r"\n# \1\n", out, flags=re.S | re.I)
    out = re.sub(r"<h2[^>]*>(.*?)</h2>", r"\n## \1\n", out, flags=re.S | re.I)
    out = re.sub(r"<h3[^>]*>(.*?)</h3>", r"\n### \1\n", out, flags=re.S | re.I)
    out = re.sub(r"<h4[^>]*>(.*?)</h4>", r"\n#### \1\n", out, flags=re.S | re.I)
    out = re.sub(r"<blockquote[^>]*>(.*?)</blockquote>", lambda m: "\n" + "\n".join("> " + l for l in m.group(1).strip().splitlines()) + "\n", out, flags=re.S | re.I)
    out = re.sub(r"<pre[^>]*>(.*?)</pre>", lambda m: "\n```\n" + m.group(1).strip("\n") + "\n```\n", out, flags=re.S | re.I)
    out = re.sub(r"<code[^>]*>(.*?)</code>", r"`\1`", out, flags=re.S | re.I)
    # 列表
    out = re.sub(r"<li[^>]*>(.*?)</li>", r"- \1\n", out, flags=re.S | re.I)
    out = re.sub(r"</?(ul|ol)[^>]*>", "\n", out, flags=re.I)
    # 段落
    out = re.sub(r"<p[^>]*>(.*?)</p>", r"\n\1\n", out, flags=re.S | re.I)
    out = re.sub(r"<br\s*/?>", "\n", out, flags=re.I)
    # 强调
    out = re.sub(r"<(b|strong)[^>]*>(.*?)</\1>", r"**\2**", out, flags=re.S | re.I)
    out = re.sub(r"<(i|em)[^>]*>(.*?)</\1>", r"*\2*", out, flags=re.S | re.I)
    # 链接
    out = re.sub(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', r"[\2](\1)", out, flags=re.S | re.I)
    # 表格保留为简单文本
    out = re.sub(r"</?(table|thead|tbody|tr|th|td)[^>]*>", " ", out, flags=re.I)
    # 剩余标签全部去掉
    out = re.sub(r"<[^>]+>", "", out)
    # 实体转义
    out = html_lib.unescape(out)
    # 收紧多余空行
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out.strip() + "\n"

# ---------- 导出每章 ----------
print("=== 导出章节正文 ===")
chap_index = []
for ch in CHAPTERS:
    cid = ch["id"]
    title = ch["title"]
    summary = ch.get("summary", "")
    md_body = html_to_md(ch.get("content", ""))
    full = f"<!-- AI 学习宝典 v2.1 -->\n\n# {title}\n\n> {summary}\n\n---\n\n{md_body}"
    safe_title = re.sub(r'[\\/:*?"<>|]', "_", title).replace(" ", "")
    fname = f"第{cid:02d}章_{safe_title.split('·',1)[-1].strip()}.md"
    fpath = os.path.join(MAT_DIR, fname)
    with open(fpath, "w", encoding="utf-8") as f:
        f.write(full)
    print(f"  ✓ {fname}  ({len(full):>7} chars)")
    chap_index.append((cid, title, fname, len(full)))

# ---------- 导出题库 ----------
print("\n=== 导出题库 ===")
q_path = os.path.join(MAT_DIR, "题库_350题（含答案解析）.md")
total_q = 0
labels = "ABCDEFGH"
with open(q_path, "w", encoding="utf-8") as f:
    f.write("# AI 学习宝典 · 题库（含答案解析）\n\n")
    f.write("> 按章节分组 · 单选 / 多选 / 判断 · 答案与解析齐全\n\n")
    for cid in sorted(QUESTIONS.keys()):
        qs = QUESTIONS[cid]
        ch_title = next((c["title"] for c in CHAPTERS if c["id"] == cid), f"第 {cid} 章")
        f.write(f"\n---\n\n## {ch_title}（共 {len(qs)} 题）\n\n")
        for i, q in enumerate(qs, 1):
            total_q += 1
            qtype = q.get("type", "single")
            stem = q.get("q", "")
            opts = q.get("options", [])
            ans = q.get("answer")
            exp = q.get("explain", "")
            type_zh = {"single": "单选", "multi": "多选", "judge": "判断"}.get(qtype, qtype)
            f.write(f"**{i}. [{type_zh}] {stem}**\n\n")
            for j, op in enumerate(opts):
                f.write(f"- {labels[j] if j < len(labels) else j+1}. {op}\n")
            if isinstance(ans, list):
                ans_str = " / ".join(labels[a] if a < len(labels) else str(a) for a in ans)
            elif isinstance(ans, int):
                ans_str = labels[ans] if ans < len(labels) else str(ans)
            else:
                ans_str = str(ans)
            f.write(f"\n答案：**{ans_str}**\n")
            if exp:
                f.write(f"\n解析：{exp}\n")
            f.write("\n")
print(f"  ✓ 题库_350题（含答案解析）.md  共 {total_q} 题")

# ---------- 索引页 ----------
idx_path = os.path.join(MAT_DIR, "00_目录与导读.md")
with open(idx_path, "w", encoding="utf-8") as f:
    f.write("# 🎓 AI 学习宝典 v2.1 · 学习资料索引\n\n")
    f.write("本目录是离线 Markdown 学习资料，跟同级 `AI学习宝典.exe` 内容一致。\n")
    f.write("适合：不开 App 直接阅读 / 打印 / 同步到 Obsidian / 在手机查看。\n\n")
    f.write("## 📖 章节正文\n\n")
    total_chars = 0
    for cid, title, name, n in chap_index:
        f.write(f"- [{title}](./{name})  · 约 {n//1000}K 字符\n")
        total_chars += n
    f.write(f"\n> 全 10 章合计约 **{total_chars//1000}K 字符 / {total_chars//500} 段**\n\n")
    f.write("## 📝 题库\n\n")
    f.write(f"- [题库_350题（含答案解析）.md](./题库_350题（含答案解析）.md)  · 共 {total_q} 题\n\n")
    f.write("## 🗺️ 推荐学习路径\n\n")
    f.write("| 阶段 | 章节 | 目标 |\n|---|---|---|\n")
    f.write("| 第 1 周 · 地基 | Ch1 概念 + Ch2 LLM 原理 | 建立体系，弄清 AI/ML/DL/LLM 关系 |\n")
    f.write("| 第 2 周 · 核心 | Ch3 Prompt + Ch5 RAG + Ch6 Agent/MCP | 掌握 LLM 应用三件套 |\n")
    f.write("| 第 3 周 · 落地 | Ch4 PM 方法 + Ch7 行业全景 | 把 AI 套进真实业务 |\n")
    f.write("| 第 4 周 · 上线 | Ch8 评估 + Ch9 商业化 + Ch10 从业 | 上线、收钱、长期成长 |\n\n")
    f.write("> 配套节奏：每天 1 小时正文 + 30 题，约 3-4 周通读一遍。\n")
print(f"\n✓ 全部导出到 {MAT_DIR}")
