import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from docx import Document
from docx.oxml.ns import qn

tpl=r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\weak_signal\report_template.docx"
d=Document(tpl)
out=[]
for i,p in enumerate(d.paragraphs):
    t=p.text
    style=p.style.name if p.style else "?"
    # check runs
    runs=[]
    for r in p.runs:
        rPr=r._element.rPr
        ea=rPr.rFonts.get(qn('w:eastAsia')) if rPr is not None and rPr.rFonts is not None else None
        ascii_f=rPr.rFonts.get(qn('w:ascii')) if rPr is not None and rPr.rFonts is not None else None
        sz=rPr.sz.val if rPr is not None and rPr.sz is not None else None
        b=r.bold
        runs.append(f"[{ea}/{ascii_f}/{sz}/{b}]'{r.text[:20]}'")
    # first line indent
    pPr=p._p.pPr
    ind=""
    if pPr is not None and pPr.ind is not None:
        ind=f"first={pPr.ind.get(qn('w:firstLine'))} chars={pPr.ind.get(qn('w:firstLineChars'))}"
    head = "HEAD" if i in (7,10,14,18,23) else ""
    out.append(f"{i} [{style}] {ind} {head}: '{t[:40]}'")
    for rr in runs[:3]:
        out.append("     run "+rr)
with open(r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\weak_signal\tpl_dump.txt","w",encoding="utf-8") as f:
    f.write("\n".join(out))
print(len(out))