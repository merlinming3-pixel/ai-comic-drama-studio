#!/usr/bin/env python3
"""台词剧本 vs 小说定稿 逐句比对
用法: python3 scripts/check_script_vs_novel.py <剧本.md> <小说.md> <章节标题>
例:   python3 scripts/check_script_vs_novel.py 01_juben/台词剧本_e01.md 01_juben/小说_幕一_定稿.md 第一章 第二章
把剧本里每一句台词拿去小说对应章节里找；找不到就报错。
**每集写完必跑。不许再凭印象写"台词没改"。**
"""
import re, sys

script_path, novel_path, start, end = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
novel = open(novel_path, encoding='utf-8').read()
chap = novel[novel.index('## '+start):novel.index('## '+end)]
novel_text = re.sub(r'\s', '', chap)

script = open(script_path, encoding='utf-8').read()
rows = re.findall(r'\|\s*(e\d+_s\d+_l\d+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|', script)

bad = []
for sid, role, line in rows:
    key = re.sub(r'\s', '', line)
    if key not in novel_text:
        bad.append((sid, role, line))

print(f"剧本台词 {len(rows)} 句")
if bad:
    print(f"\n❌ {len(bad)} 句在小说里找不到原文：\n")
    for sid, role, line in bad:
        print(f"  {sid}  [{role}]  {line}")
    sys.exit(1)
print("✅ 每一句都能在小说原文里找到，字面完全一致。")
