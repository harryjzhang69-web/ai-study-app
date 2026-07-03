import chapters
total = 0
print('章节总数:', len(chapters.CHAPTERS))
for c in chapters.CHAPTERS:
    cl = len(c['content'])
    total += cl
    tag = '完整版' if c['is_full'] else '短  版'
    print(f"  ch{c['id']:>2} [{tag}] {cl:>7} 字符  {c['title']}")
print('总字符数:', total)
