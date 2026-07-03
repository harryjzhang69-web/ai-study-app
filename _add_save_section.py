# -*- coding: utf-8 -*-
"""
在「使用说明_必看.docx」开头加一段「进度保存说明」。
策略：找到第一个 Heading 1 之前/之后插入；找不到就在文档最前面 prepend。
"""
import os, sys, glob
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from copy import deepcopy

# 定位桌面包
desktop = os.path.join(os.environ['USERPROFILE'], 'Desktop')
candidates = [d for d in glob.glob(os.path.join(desktop, '*AI学习宝典*')) if os.path.isdir(d)]
if not candidates:
    print('找不到桌面包目录'); sys.exit(1)
pkg = candidates[0]
docx_path = os.path.join(pkg, '使用说明_必看.docx')
if not os.path.exists(docx_path):
    print('找不到', docx_path); sys.exit(1)
print('目标:', docx_path)

doc = Document(docx_path)

# 在第一个段落前插入新段落
def insert_paragraph_before(target_para, text='', style=None):
    new_p = OxmlElement('w:p')
    target_para._p.addprevious(new_p)
    from docx.text.paragraph import Paragraph
    p = Paragraph(new_p, target_para._parent)
    if style:
        try: p.style = doc.styles[style]
        except Exception: pass
    if text:
        p.add_run(text)
    return p

# 找第一个段落
first_para = doc.paragraphs[0] if doc.paragraphs else None
if first_para is None:
    print('文档为空'); sys.exit(1)

# 倒序插入（每次插在 first_para 前面）
def add(text, style=None, bold=False, color=None, size=None):
    p = insert_paragraph_before(first_para, '', style=style)
    if text:
        r = p.add_run(text)
        if bold: r.bold = True
        if color: r.font.color.rgb = RGBColor.from_string(color)
        if size: r.font.size = Pt(size)
        # 统一中文字体
        rPr = r._element.get_or_add_rPr()
        rFonts = OxmlElement('w:rFonts')
        rFonts.set(qn('w:eastAsia'), '微软雅黑')
        rFonts.set(qn('w:ascii'), '微软雅黑')
        rFonts.set(qn('w:hAnsi'), '微软雅黑')
        # 移除已有 rFonts 避免冲突
        for old in rPr.findall(qn('w:rFonts'))[:-1]:
            rPr.remove(old)
        rPr.append(rFonts) if rFonts.getparent() is None else None
    return p

# 倒着插：最后插入的会出现在最前面
# 期望最终顺序：
# [标题] 💾 学习进度自动保存
# [正文] 软件会自动保存你的学习记录...（章节阅读、答题记录、错题本、考试成绩）
# [正文] 下次打开软件直接看到上次进度，无需手动操作。
# [警告] ⚠️ 注意：请勿删除或移动 exe 同目录下的 userdata.json 文件...
# [分隔]
# 倒序插入：
add('────────────────────────────────', size=11, color='BFBFBF')
add('⚠️  注意：请勿删除或移动 exe 同目录下的 userdata.json 文件，否则历史记录会丢失。换电脑使用时，把整个文件夹一起拷贝即可保留进度。', size=11, color='C0392B')
add('下次打开软件，章节进度、错题本、考试成绩会自动恢复，从断点继续学习，无需任何手动操作。', size=11)
add('软件会自动保存你的学习记录：章节是否已读、每章答题数与正确率、错题本、模拟考试成绩、字体大小偏好。', size=11)
add('💾  学习进度自动保存', bold=True, size=14, color='1F4E79')

doc.save(docx_path)
print('完成。已在文档开头插入进度保存说明。')
