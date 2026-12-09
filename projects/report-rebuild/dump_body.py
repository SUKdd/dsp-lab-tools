# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from docx import Document
from docx.oxml.ns import qn

tpl = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\实验报告模板\实验报告模板_杜城_240412240.docx"
doc = Document(tpl)
print("body children:", len(doc.element.body))
for i, child in enumerate(doc.element.body):
    tag = child.tag.split('}')[-1]
    txt = ""
    if tag == 'p':
        txt = "".join(node.text or "" for node in child.iter(qn('w:t')))
    print(i, tag, repr(txt[:40]))
print("tables:", len(doc.tables))
for ti, tbl in enumerate(doc.tables):
    print("table", ti, "rows", len(tbl.rows))
    for ri, row in enumerate(tbl.rows):
        seen = []
        for ci, c in enumerate(row.cells):
            seen.append((ci, c.text.strip()[:24]))
        print("  r%d:" % ri, seen)