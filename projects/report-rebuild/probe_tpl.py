# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from docx import Document
from lxml import etree

TPL = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\实验报告模板\实验报告模板_杜城_240412240.docx"
doc = Document(TPL)

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def q(t): return '{%s}%s' % (W, t)

body = doc.element.body
# find spacer p (empty paragraph between tbl and sectPr)
tbl = doc.tables[0]._tbl
sectPr = body.find(q('sectPr'))
children = list(body)
spacer = None
for i, ch in enumerate(children):
    if ch.tag == q('p') and tbl.getnext() is ch.tag and False:
        pass
# just locate the paragraph immediately after tbl
p_after = tbl.getnext()
while p_after is not None and p_after.tag != q('p'):
    p_after = p_after.getnext()
print("=== spacer p XML ===")
print(etree.tostring(p_after, pretty_print=True).decode('utf-8'))

print("=== cover table cell structure rows 0-5 ===")
for ri, row in enumerate(doc.tables[0].rows[:6]):
    for ci, cell in enumerate(row.cells):
        tcPr = cell._tc.find(q('tcPr'))
        gs = tcPr.find(q('gridSpan')) if tcPr is not None else None
        vmerge = tcPr.find(q('vMerge')) if tcPr is not None else None
        txt = cell.text.strip()
        if gs is not None or vmerge is not None or txt:
            print(f"r{ri}c{ci} gridSpan={gs.get(q('val')) if gs is not None else '-'} vMerge={vmerge.get(q('val'),'continue') if vmerge is not None else '-'} text={txt[:30]!r}")

# default body style font size
from docx.oxml.ns import qn
styles_el = doc.styles.element
NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
for st in styles_el.findall(q('style')):
    sid = st.get(q('styleId'))
    if sid in ('a','Normal','正文'):
        print("=== style", sid, "===")
        print(etree.tostring(st, pretty_print=True).decode('utf-8')[:2000])