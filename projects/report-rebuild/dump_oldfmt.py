# -*- coding: utf-8 -*-
import sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def q(t): return '{%s}%s' % (W, t)

path = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\_digi_rebuild\old_exp1_document.xml"
tree = etree.parse(path)
root = tree.getroot()
body = root.find(q('body'))
for i, child in enumerate(body):
    tag = child.tag.split('}')[-1]
    if tag != 'p':
        print(i, 'TBL' if tag == 'tbl' else tag)
        continue
    text = ''.join(t.text or '' for t in child.iter(q('t')))
    ppr = child.find(q('pPr'))
    info = []
    if ppr is not None:
        jc = ppr.find(q('jc'))
        if jc is not None: info.append('jc=' + jc.get(q('val')))
        ind = ppr.find(q('ind'))
        if ind is not None:
            fl = ind.get(q('firstLineChars')) or ind.get(q('firstLine'))
            hl = ind.get(q('hangingChars')) or ind.get(q('hanging'))
            info.append('ind fl=%s hl=%s' % (fl, hl))
        spacing = ppr.find(q('spacing'))
        if spacing is not None:
            info.append('line=%s rule=%s before=%s after=%s' % (
                spacing.get(q('line')), spacing.get(q('lineRule')),
                spacing.get(q('before')), spacing.get(q('after'))))
    # runs: first run font/size/bold
    rinfo = []
    for r in child.findall(q('r')):
        rpr = r.find(q('rPr'))
        if rpr is None: continue
        rf = rpr.find(q('rFonts'))
        sz = rpr.find(q('sz'))
        b = rpr.find(q('b'))
        ea = rf.get(q('eastAsia')) if rf is not None else None
        ascii_ = rf.get(q('ascii')) if rf is not None else None
        rinfo.append('f=%s/%s sz=%s b=%s' % (ascii_, ea, sz.get(q('val')) if sz is not None else None,
                                              'Y' if (b is not None and b.get(q('val')) != '0') else ('' if b is None else 'N')))
    print(i, repr(text[:50]), ' | '.join(info))
    print('    R1:', ' | '.join(rinfo[:4]))