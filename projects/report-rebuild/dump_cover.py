# -*- coding: utf-8 -*-
"""Dump template cover table grid (row/col text, merges) + old final cover lines + check for 六、 heading."""
import sys, os, zipfile, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

WS = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace"
TPL = os.path.join(WS, "实验报告模板", "实验报告模板_杜城_240412240.docx")
FIN = os.path.join(WS, "_digi_rebuild", "backup_old_finals")

from docx import Document
from docx.oxml.ns import qn

doc = Document(TPL)
body = doc.element.body
print("### TEMPLATE BODY CHILDREN ###")
for i, child in enumerate(body.iterchildren()):
    tag = child.tag.split('}')[1]
    if tag == 'p':
        texts = child.findall('.//' + qn('w:t'))
        txt = "".join(t.text or "" for t in texts)
        print(f"[{i}] p: {txt[:80]!r}")
    elif tag == 'tbl':
        print(f"[{i}] tbl:")
        from docx.table import Table
        t = Table(child, doc)
        print(f"   rows={len(t.rows)} cols={len(t.columns)}")
        for r, row in enumerate(t.rows):
            cells = []
            seen = 0
            for c in row.cells:
                txt = c.text.replace("\n", "⏎")
                cells.append(txt[:30])
            print(f"   r{r}: {cells}")
    elif tag == 'sectPr':
        print(f"[{i}] sectPr")
    else:
        print(f"[{i}] {tag}")

print()
print("### OLD FINAL COVER + SIXTH HEADING ###")
FILES = [
    "数字化测量技术-实验一-BCD七段显示译码器(4511BD)驱动电路-杜城.docx",
    "数字化测量技术-实验二-NE555占空比可调矩形波发生器-杜城.docx",
    "数字化测量技术-实验三-直流稳压电路实验(LM317)-杜城.docx",
    "数字化测量技术-实验四-锁相环应用电路实验-杜城.docx",
]
for fn in FILES:
    z = zipfile.ZipFile(os.path.join(FIN, fn))
    d = z.read("word/document.xml").decode("utf-8")
    texts = re.findall(r"<w:t[^>]*>(.*?)</w:t>", d, re.S)
    lines = []
    for t in texts:
        t2 = t.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
        if t2.strip():
            lines.append(t2)
    print("=" * 60)
    print("FILE:", fn)
    print("FIRST 8 LINES:")
    for ln in lines[:8]:
        print("   ", ln)
    six = [ln for ln in lines if "六、" in ln]
    print("SIXTH HEADING LINES:", six if six else "(none)")
    z.close()