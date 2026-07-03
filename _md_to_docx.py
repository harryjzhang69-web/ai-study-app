# -*- coding: utf-8 -*-
"""把桌面 AI学习宝典 v2.1 包内的所有 md 转成 docx，转完删 md。"""
import os
import re
import sys
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


PKG = Path(os.path.expanduser("~/Desktop")) / "🎓 AI学习宝典 v2.1"


def set_cell_shading(cell, fill_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tc_pr.append(shd)


def add_inline(paragraph, text):
    """处理 **粗体** *斜体* `代码` 行内格式。"""
    # 同时切分 `code` / **bold** / *italic*
    pattern = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)")
    parts = pattern.split(text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(10)
            # 灰色背景（用 highlight 不行，简化为字体颜色）
            run.font.color.rgb = RGBColor(0xC7, 0x25, 0x4E)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        else:
            paragraph.add_run(part)


def add_table_from_md(doc, header_cells, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(header_cells))
    table.style = "Light Grid Accent 1"
    # 表头
    hdr = table.rows[0].cells
    for i, h in enumerate(header_cells):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        set_cell_shading(hdr[i], "D5E8F0")
    # 数据
    for r_idx, row in enumerate(rows, start=1):
        cells = table.rows[r_idx].cells
        for i, c in enumerate(row):
            if i < len(cells):
                cells[i].text = ""
                add_inline(cells[i].paragraphs[0], c.strip())


def md_to_docx(md_path: Path, docx_path: Path):
    text = md_path.read_text(encoding="utf-8")
    doc = Document()

    # 默认字体
    style = doc.styles["Normal"]
    style.font.name = "微软雅黑"
    style.font.size = Pt(11)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

    # 页边距
    for section in doc.sections:
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.2)
        section.right_margin = Cm(2.2)

    lines = text.split("\n")
    i = 0
    in_code = False
    code_buf = []

    while i < len(lines):
        line = lines[i].rstrip()

        # 代码块
        if line.startswith("```"):
            if not in_code:
                in_code = True
                code_buf = []
            else:
                # 结束代码块
                code_text = "\n".join(code_buf)
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.5)
                run = p.add_run(code_text)
                run.font.name = "Consolas"
                run.font.size = Pt(9.5)
                run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
                # 浅灰背景
                p_pr = p._p.get_or_add_pPr()
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear")
                shd.set(qn("w:fill"), "F5F5F5")
                p_pr.append(shd)
                in_code = False
                code_buf = []
            i += 1
            continue

        if in_code:
            code_buf.append(line)
            i += 1
            continue

        # 表格（连续两行 | 开头 + 第二行是分隔符）
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|\s*:?-+", lines[i + 1]):
            header_cells = [c.strip() for c in line.strip("|").split("|")]
            i += 2  # 跳过表头和分隔符
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                row = [c.strip() for c in lines[i].strip("|").split("|")]
                rows.append(row)
                i += 1
            add_table_from_md(doc, header_cells, rows)
            doc.add_paragraph()  # 表格后空一行
            continue

        # 标题
        m = re.match(r"^(#{1,6})\s+(.+)$", line)
        if m:
            level = len(m.group(1))
            title = m.group(2).strip()
            heading = doc.add_heading(level=min(level, 4))
            run = heading.add_run(title)
            run.font.name = "微软雅黑"
            run.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79) if level <= 2 else RGBColor(0x2E, 0x75, 0xB6)
            heading._p.find(qn("w:pPr")).append(OxmlElement("w:keepNext"))
            i += 1
            continue

        # 水平分割线
        if re.match(r"^-{3,}$", line) or re.match(r"^={3,}$", line):
            p = doc.add_paragraph()
            p_pr = p._p.get_or_add_pPr()
            pBdr = OxmlElement("w:pBdr")
            bottom = OxmlElement("w:bottom")
            bottom.set(qn("w:val"), "single")
            bottom.set(qn("w:sz"), "6")
            bottom.set(qn("w:space"), "1")
            bottom.set(qn("w:color"), "BFBFBF")
            pBdr.append(bottom)
            p_pr.append(pBdr)
            i += 1
            continue

        # 引用
        if line.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            run = p.add_run(line[2:].strip())
            run.italic = True
            run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
            i += 1
            continue

        # 无序列表
        m = re.match(r"^(\s*)[-*+]\s+(.+)$", line)
        if m:
            indent = len(m.group(1)) // 2
            content = m.group(2)
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.left_indent = Cm(0.75 + indent * 0.5)
            add_inline(p, content)
            i += 1
            continue

        # 有序列表
        m = re.match(r"^(\s*)\d+\.\s+(.+)$", line)
        if m:
            indent = len(m.group(1)) // 2
            content = m.group(2)
            p = doc.add_paragraph(style="List Number")
            p.paragraph_format.left_indent = Cm(0.75 + indent * 0.5)
            add_inline(p, content)
            i += 1
            continue

        # 空行
        if not line.strip():
            i += 1
            continue

        # 普通段落
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        add_inline(p, line)
        i += 1

    doc.save(docx_path)


def main():
    if not PKG.exists():
        print(f"包目录不存在: {PKG}")
        sys.exit(1)

    md_files = list(PKG.rglob("*.md"))
    print(f"找到 {len(md_files)} 个 md 文件，开始转换...\n")

    converted = []
    for md in md_files:
        docx_path = md.with_suffix(".docx")
        try:
            md_to_docx(md, docx_path)
            size_kb = docx_path.stat().st_size / 1024
            print(f"  [OK] {md.name}  ->  {docx_path.name}  ({size_kb:.1f} KB)")
            converted.append((md, docx_path))
        except Exception as e:
            print(f"  [FAIL] {md.name}: {e}")

    print(f"\n转换完成: {len(converted)}/{len(md_files)}")

    # 删除 md
    print("\n开始删除 md 文件...")
    for md, _ in converted:
        try:
            md.unlink()
            print(f"  [DEL] {md.name}")
        except Exception as e:
            print(f"  [FAIL DEL] {md.name}: {e}")

    print("\n全部完成。")


if __name__ == "__main__":
    main()
