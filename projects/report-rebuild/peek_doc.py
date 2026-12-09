# -*- coding: utf-8 -*-
"""看我们自己 final 实验二里到底写的什么标题、用的什么图。"""
import sys, io, os, docx, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

base = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\digi_meas'

for label, folder, fn in [
    ('OUR 实验二', 'final', '数字化测量技术-实验二-NE555占空比可调矩形波发生器-杜城.docx'),
    ('v2  实验二', 'final_v2', '数字化测量技术-实验二-杜城.docx'),
]:
    p = os.path.join(base, folder, fn)
    print('=' * 70)
    print(label, '->', fn)
    z = zipfile.ZipFile(p)
    print('-- media parts:')
    for n in z.namelist():
        if n.startswith('word/media/'):
            print('   ', n, z.getinfo(n).file_size)
    d = docx.Document(p)
    print('-- tables:', len(d.tables))
    # 找含文字最多的表，打印前 60 个非空段落
    best = max(d.tables, key=lambda t: sum(1 for r in t.rows for c in r.cells for p in c.paragraphs if p.text.strip()))
    seen = set()
    cnt = 0
    for row in best.rows:
        for c in row.cells:
            for para in c.paragraphs:
                s = para.text.strip()
                if s and s not in seen:
                    seen.add(s)
                    print('   |', s[:70])
                    cnt += 1
                    if cnt > 55:
                        break
            if cnt > 55:
                break
        if cnt > 55:
            break
print('done')