# -*- coding: utf-8 -*-
"""实验三报告（精简版）：数字系统零极点分布对系统频率特性的影响"""
import os
import re
from xml.sax.saxutils import escape
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.text.paragraph import Paragraph

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = lambda f: os.path.join(BASE, '..', '_dsp3', 'lab', f + '_c.png')

CN = '宋体'
HT = '黑体'
LT = 'Times New Roman'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

RPR_ORDER = ['rStyle', 'rFonts', 'b', 'bCs', 'i', 'iCs', 'caps', 'smallCaps', 'strike',
             'dstrike', 'outline', 'shadow', 'emboss', 'imprint', 'noProof',
             'snapToGrid', 'vanish', 'webHidden', 'color', 'spacing', 'w', 'kern',
             'position', 'sz', 'szCs', 'highlight', 'u', 'effect', 'bdr', 'shd',
             'fitText', 'vertAlign', 'rtl', 'cs', 'em', 'lang', 'eastAsianLayout',
             'specVanish', 'oMath']
PPR_ORDER = ['pStyle', 'keepNext', 'keepLines', 'pageBreakBefore', 'framePr',
             'widowControl', 'numPr', 'suppressLineNumbers', 'pBdr', 'shd', 'tabs',
             'suppressAutoHyphens', 'kinsoku', 'wordWrap', 'overflowPunct',
             'topLinePunct', 'autoSpaceDE', 'autoSpaceDN', 'bidi', 'adjustRightInd',
             'snapToGrid', 'spacing', 'ind', 'contextualSpacing', 'mirrorIndents',
             'suppressOverlap', 'jc', 'textDirection', 'textAlignment',
             'textboxTightWrap', 'outlineLvl', 'divId', 'cnfStyle', 'rPr', 'sectPr',
             'pPrChange']
TBLPR_ORDER = ['tblStyle', 'tblpPr', 'tblOverlap', 'bidiVisual', 'tblStyleRowBandSize',
               'tblStyleColBandSize', 'tblW', 'jc', 'tblCellSpacing', 'tblInd',
               'tblBorders', 'shd', 'tblLayout', 'tblCellMar', 'tblLook',
               'tblCaption', 'tblDescription']
TCPR_ORDER = ['cnfStyle', 'tcW', 'gridSpan', 'hMerge', 'vMerge', 'tcBorders', 'shd',
              'noWrap', 'tcMar', 'textDirection', 'tcFitText', 'vAlign', 'hideMark']


def reorder(el, order):
    kids = list(el)
    idx = lambda k: order.index(k.tag.split('}')[1]) if k.tag.split('}')[1] in order else 99
    for k in kids:
        el.remove(k)
    for k in sorted(kids, key=idx):
        el.append(k)


MARK_RE = re.compile(r'(\^\{[^}]*\}|\^\([^)]*\)|\^[-−]?\d+|\^[a-zA-Z]'
                    r'|_\{[^}]*\}|_[a-zA-Z0-9])')


def rpr_xml(size=12, bold=False, italic=False, color=None, sup=False, font=None,
            sub=False):
    sz = int(round(size * 2))
    ea = font or CN
    asc = LT if not font else font
    b = '<w:b/><w:bCs/>' if bold else ''
    it = '<w:i/>' if italic else ''
    c = f'<w:color w:val="{color}"/>' if color else ''
    va = '<w:vertAlign w:val="superscript"/>' if sup else ''
    if sub:
        va = '<w:vertAlign w:val="subscript"/>'
    return (f'<w:rPr {nsdecls("w")}><w:rFonts w:ascii="{asc}" w:hAnsi="{asc}" '
            f'w:eastAsia="{ea}" w:cs="{LT}" w:hint="eastAsia"/>{b}{it}{c}'
            f'<w:kern w:val="0"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>{va}'
            f'</w:rPr>')


def add_runs(p, text, size=12, bold=False, font=None):
    """__粗体__ 与 ^上标 两种标记"""
    p = p._p if hasattr(p, '_p') else p
    for seg in re.split(r'(__[^_].*?__)', text):
        if not seg:
            continue
        b = bold
        if seg.startswith('__') and seg.endswith('__') and len(seg) > 4:
            seg, b = seg[2:-2], True
        for part in MARK_RE.split(seg):
            if not part:
                continue
            mark = part[0] if MARK_RE.fullmatch(part) else ''
            sup = mark == '^'
            sub = mark == '_'
            if sup or sub:
                part = part[1:]
                if part[:1] == '{' and part[-1:] == '}':
                    part = part[1:-1]
                elif sup and part[:1] in '{( ' and part[-1:] in '})':
                    part = part[1:-1]
            r = parse_xml(
                f'<w:r {nsdecls("w")}>{rpr_xml(size, b, sup=sup, font=font, sub=sub)}'
                f'<w:t xml:space="preserve">{escape(part)}</w:t></w:r>')
            p.append(r)


def para(text='', align='left', size=12, bold=False, first_line=0, space_before=0,
         space_after=0, line=360, keep_next=False, numid=None, font=None,
         page_break=False):
    jc = f'<w:jc w:val="{align}"/>' if align else ''
    ind = f'<w:ind w:firstLine="{first_line}" w:firstLineChars="{first_line*100//240}"/>' \
        if first_line else ''
    sp = ('<w:spacing w:before="%d" w:after="%d" w:line="%d" w:lineRule="auto"/>'
          % (space_before, space_after, line))
    kn = '<w:keepNext/>' if keep_next else ''
    pb = ''
    num = ('<w:numPr><w:ilvl w:val="0"/><w:numId w:val="%s"/></w:numPr>' % numid) \
        if numid else ''
    p = parse_xml(
        f'<w:p {nsdecls("w")}><w:pPr>{kn}{pb}<w:widowControl/>{num}{sp}{ind}{jc}'
        f'{rpr_xml(size, bold, font=font)}</w:pPr></w:p>')
    reorder(p.pPr, PPR_ORDER)
    if text:
        add_runs(p, text, size, bold, font=font)
    return p


def body(text, **kw):
    kw.setdefault('first_line', 480)
    return para(text, **kw)


def heading(text):
    return para(text, bold=True, font=HT, space_before=180, space_after=60,
                keep_next=True)


def caption(text, size=10.5, keep_next=False, page_break=False):
    el = para(text, align='center', size=size, line=240,
              space_before=60, space_after=140, keep_next=keep_next)
    if page_break:
        br = parse_xml(f'<w:r {nsdecls("w")}><w:br w:type="page"/></w:r>')
        el.pPr.addnext(br)
    return el


def rcpr(w=8040):
    """无边框表格的 tblPr"""
    return (
        f'<w:tblPr {nsdecls("w")}>'
        f'<w:tblW w:w="{w}" w:type="dxa"/>'
        '<w:jc w:val="center"/>'
        '<w:tblBorders>'
        '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
        '<w:tblLayout w:type="fixed"/>'
        '<w:tblCellMar><w:left w:w="28" w:type="dxa"/>'
        '<w:right w:w="28" w:type="dxa"/></w:tblCellMar>'
        '<w:tblLook w:val="0000" w:firstRow="0" w:lastRow="0" w:firstColumn="0" '
        'w:lastColumn="0" w:noHBand="1" w:noVBand="1"/>'
        '</w:tblPr>')


def new_table(doc, rows, cols, widths):
    tbl = doc.add_table(rows=rows, cols=cols)
    el = tbl._tbl
    el.getparent().remove(el)
    tbl.autofit = False
    for i, w in enumerate(widths):
        tbl.columns[i].width = Cm(w)
    for ri in range(rows):
        for ci in range(cols):
            tbl.cell(ri, ci).width = Cm(widths[ci])
    return tbl, el


def cell_text(cell, text, size=10.5, bold=False):
    for p in list(cell.paragraphs[1:]):
        p._p.getparent().remove(p._p)
    p = cell.paragraphs[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    p.alignment = 1
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(1)
    pf.space_after = Pt(1)
    add_runs(p, text, size, bold)


def three_line(doc, rows, widths, size=10, header=True):
    """三线表：顶线、底线粗，表头下细线，其余无框"""
    tbl, el = new_table(doc, len(rows), len(rows[0]), widths)
    for ri, row in enumerate(rows):
        tbl.rows[ri].height = Cm(0.62)
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell_text(cell, val, size=size, bold=(header and ri == 0))
            tcPr = cell._tc.get_or_add_tcPr()
            if header and ri == 0:
                tcPr.append(parse_xml(
                    f'<w:tcBorders {nsdecls("w")}><w:bottom w:val="single" w:sz="8" '
                    'w:space="0" w:color="000000"/></w:tcBorders>'))
            tcPr.append(parse_xml(f'<w:vAlign {nsdecls("w")} w:val="center"/>'))
            reorder(tcPr, TCPR_ORDER)
    pr = parse_xml(
        f'<w:tblPr {nsdecls("w")}>'
        f'<w:tblW w:w="{int(round(sum(widths) * 567))}" w:type="dxa"/>'
        '<w:jc w:val="center"/>'
        '<w:tblBorders>'
        '<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
        '<w:tblLayout w:type="fixed"/>'
        '<w:tblCellMar><w:left w:w="57" w:type="dxa"/>'
        '<w:right w:w="57" w:type="dxa"/></w:tblCellMar>'
        '</w:tblPr>')
    reorder(pr, TBLPR_ORDER)
    el.replace(el.tblPr, pr)
    keep_together(tbl)
    return el


def keep_together(tbl):
    """除最后一行外，行内段落全部设「与下段同页」，整表不跨页"""
    rows = tbl.rows
    for row in rows[:-1]:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next = True
    for row in rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))


def wrap_keep(doc, elems, width_cm=14.6):
    """把若干块级元素包进单行单元格并设 cantSplit，使整块不跨页"""
    tbl = doc.add_table(rows=1, cols=1)
    el = tbl._tbl
    el.getparent().remove(el)
    tbl.autofit = False
    tbl.columns[0].width = Cm(width_cm)
    cell = tbl.cell(0, 0)
    cell.width = Cm(width_cm)
    for p in list(cell.paragraphs):
        p._p.getparent().remove(p._p)
    for e in elems:
        cell._tc.append(e)
    cell._tc.append(para('', size=1, line=240))
    pr = parse_xml(rcpr(int(round(width_cm * 567))))
    reorder(pr, TBLPR_ORDER)
    el.replace(el.tblPr, pr)
    el.tr_lst[0].insert(0, parse_xml(f'<w:trPr {nsdecls("w")}><w:cantSplit/></w:trPr>'))
    return el


def fig_grid(doc, items, widths=(7.1, 7.1), pic_w=6.5, size=9):
    """两列并排的图，每格内「图 + 换行 + 图题」同一段"""
    rows = (len(items) + 1) // 2
    tbl, el = new_table(doc, rows, 2, list(widths))
    pr = parse_xml(rcpr())
    reorder(pr, TBLPR_ORDER)
    el.replace(el.tblPr, pr)
    if len(items) % 2:
        tbl.cell(rows - 1, 0).merge(tbl.cell(rows - 1, 1))
    for ri in range(rows):
        trPr = parse_xml(f'<w:trPr {nsdecls("w")}><w:cantSplit/></w:trPr>')
        el.tr_lst[ri].insert(0, trPr)
        for ci in range(2):
            idx = ri * 2 + ci
            cell = tbl.cell(ri, ci)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf = p.paragraph_format
            pf.line_spacing = 1.0
            pf.space_before = Pt(3)
            pf.space_after = Pt(3)
            if idx >= len(items):
                continue
            path, cap = items[idx]
            p.add_run().add_picture(path, width=Cm(pic_w))
            p.add_run().add_break()
            add_runs(p, cap, size, False)
    return el


def fig_block(cap_text, path, width_cm, doc, size=10.5):
    el = para('', align='center', line=240, space_before=60, space_after=140)
    p = Paragraph(el, doc)
    p.add_run().add_picture(path, width=Cm(width_cm))
    p.add_run().add_break()
    add_runs(p, cap_text, size, False)
    return el


def insert_seq(anchor, elems):
    cur = anchor._p if hasattr(anchor, '_p') else anchor
    for e in elems:
        cur.addnext(e)
        cur = e
    return cur


def fix_text(p, old, new):
    """只改 w:t 文本节点，保留段内的公式对象"""
    ts = p._p.findall('.//' + W + 't')
    if not ts:
        return
    joined = ''.join(t.text or '' for t in ts)
    if old not in joined:
        print('  ! 未匹配:', old, '|', p.text[:40])
        return
    ts[0].text = joined.replace(old, new)
    ts[0].set(qn('xml:space'), 'preserve')
    for t in ts[1:]:
        t.text = ''


# ---------------------------------------------------------------- 开始
doc = Document(os.path.join(BASE, 'teacher_template.docx'))
t = doc.tables[0]

cell_text(t.cell(1, 1), '2026—2027 学年第一学期', size=12)
cell_text(t.cell(3, 1), '240412240 杜城', size=12)
cell_text(t.cell(3, 3), '东1教414', size=12)
cell_text(t.cell(4, 1), '2026.10.29', size=12)
cell_text(t.cell(4, 3), 'B8', size=12)

c = t.cell(5, 0)
ps = c.paragraphs
p_img1 = ps[34]
p_last_code = ps[57]     # 一阶极点示例的最后一行代码
p_sec4 = ps[64]
p_sec5 = ps[67]
p_q = ps[71]

# ---- 1. 原理部分两处笔误
fix_text(ps[14], '己知', '已知')
fix_text(ps[20], 'P=-0.8000-0.2000', 'P= -0.8000   -0.2000')
fix_text(ps[22], '零点为z=0.32，极点为p=0.8与P2=0.2',
         '零点为z=−0.32，极点为p1=−0.8与p2=−0.2')
fix_text(ps[31], "'零点’,’极点'", "'零点','极点'")
fix_text(ps[53], 'zplane(bl,al)', 'zplane(b1,a1)')

# ---- 2. 原理里的示例图：换成本次 zplane 的实际运行结果
for child in list(p_img1._p):
    if child.tag != W + 'pPr':
        p_img1._p.remove(child)
p_img1.alignment = 1
p_img1.paragraph_format.line_spacing = 1.0
p_img1.paragraph_format.space_before = Pt(6)
p_img1.paragraph_format.space_after = Pt(2)
p_img1.add_run().add_picture(IMG('1untitled'), width=Cm(8.0))
cap1 = p_img1.add_run()
cap1.add_break()
add_runs(p_img1, '图1  H(z)=(z^2−0.36)/(z^2−1.52z+0.68) 的零极点分布', 10.5)
# 模板在插图后留了 10 个空段
for filler in ps[35:45]:
    filler._p.getparent().remove(filler._p)

# ---- 3. 原理补充：零极点与幅频特性的关系（一段）
P_AFTER = [
    body('一阶极点的情况在图 3 的 H1 里还会再出现一次。极点模小于 1 时 h(n) 的包络按 '
         '|p|^n 收缩，为负实数时还要逐点变号；极点模等于 1 时包络不再收缩；模大于 1 '
         '则按指数发散。'),
    body('零极点与幅频特性的关系也能从同一张图上读出来。H(e^jω) 就是 H(z) 在单位圆上'
         '的取值，写成零极点形式后，|H(e^jω)|=|K|·∏|e^jω−z_{r}|/∏|e^jω−p_{k}|，分子分母'
         '分别是单位圆上的点到各零点、各极点的距离。极点离圆越近，对应频率上分母越小、'
         '幅值越高；零点落在圆上，该频率处分子为零，形成陷波。峰谷的位置由辐角决定，'
         '尖锐程度由模决定。'),
]
insert_seq(p_last_code, P_AFTER)

# ---- 4. 四、实验结果及分析
TABLE2 = three_line(doc, [
    ['序号', 'H(z)', '极点', '|p|', 'h(n) 形态', '稳定性'],
    ['(1)', 'z/(z−0.8)', '0.8', '0.800', '单调衰减 0.8^n', '稳定'],
    ['(2)', 'z/(z+0.8)', '−0.8', '0.800', '交替衰减 (−0.8)^n', '稳定'],
    ['(3)', 'z/(z^2−1.2z+0.72)', '0.6±j0.6', '0.849', '衰减振荡，周期 8 点', '稳定'],
    ['(4)', 'z/(z−1)', '1', '1.000', '恒等于 1', '临界稳定'],
    ['(5)', 'z/(z^2−1.6z+1)', '0.8±j0.6', '1.000', '等幅振荡，周期 9.8 点', '临界稳定'],
    ['(6)', 'z/(z−1.2)', '1.2', '1.200', '单调发散 1.2^n', '不稳定'],
    ['(7)', 'z/(z^2−2z+1.36)', '1±j0.6', '1.166', '发散振荡，周期 11.6 点', '不稳定'],
], widths=[1.0, 3.5, 2.2, 1.2, 4.5, 1.8], size=9.5)
wrap2 = wrap_keep(doc, [caption('表2  七个系统的极点与时域波形'), TABLE2])

S4 = [
    body('以下结果均在 B8 台 MATLAB 上运行得到，作图用 zplane 与 impz，单位取样'
         '响应的长度取 50 点。'),

    heading('1．系统 H(z)=(z^2+2z+1)/(z^3−0.5z^2−0.05z+0.3) 的零极点与稳定性'),
    para('B=[1,2,1];  A=[1,-0.5,-0.05,0.3];', align='center', line=240,
         space_before=60),
    para('[Z,P,K]=tf2zp(B,A);  zplane(B,A);  grid on', align='center', line=240,
         space_after=60),
    body('得到两个零点 z1=z2=−1，三个极点 p1,2=0.5285±j0.5093、p3=−0.5569，增益 K=1。'
         '三个极点的模分别为 0.734、0.734、0.557，都在单位圆内，所以这个因果系统是稳定的。'
         '零极点分布与单位取样响应见图 2。'),
    fig_block('图2  该系统的零极点分布（左）与单位取样响应（右）', IMG('3untitled'),
              9.6, doc),
    body('h(n) 的前 10 个值列在表 1。n=0 时 h(0)=1，n=2 时达到最大值 2.5，此后迅速'
         '回落，n≥15 时幅值已在 5×10^−3 以下。', keep_next=True),
    caption('表1  h(n) 的前 10 个取样值', keep_next=True),
    three_line(doc, [['n'] + [str(i) for i in range(10)],
                     ['h(n)', '1.000', '2.500', '2.300', '0.975', '−0.148',
                      '−0.715', '−0.657', '−0.320', '0.022', '0.192']],
               widths=[1.2] + [1.3] * 10),
    para('', size=6, line=240),
    body('衰减的快慢基本由模最大的那对极点决定。|p1,2|^10=0.045，与表 1 中 h(10)=0.192 '
         '同量级；模较小的极点 −0.5569 收敛更快，只影响前几点的形状。二阶零点在 z=−1，'
         '对应 ω=π，使最高频率处的幅值为零，所以波形里没有逐点变号的分量，振荡由 '
         'ω≈0.767 的共轭极点给出。'),
    body('还可以核对一下直流增益。H(1)=4/(1−0.5−0.05+0.3)=5.333，把 h(n) 累加到 n=40 '
         '也得到 5.333，说明求出的零极点和 h(n) 是自洽的。'),

    heading('2．七个典型系统的零极点分布与时域波形'),
    body('内容 2 的 7 个系统用同样的方法处理，极点位置、模值和波形形态列于表 2，'
         '图形依次见图 3～图 9。', keep_next=True),
    wrap2,
    para('', size=6, line=240),
]
cur = insert_seq(p_sec4._p, S4)

GRID = fig_grid(doc, [
    (IMG('4.1'), '图3  H1(z)=z/(z−0.8) 的零极点分布与 h1(n)'),
    (IMG('4.2'), '图4  H2(z)=z/(z+0.8) 的零极点分布与 h2(n)'),
    (IMG('4.3'), '图5  H3(z)=z/(z^2−1.2z+0.72) 的零极点分布与 h3(n)'),
    (IMG('4.4'), '图6  H4(z)=z/(z−1) 的零极点分布与 h4(n)'),
    (IMG('4.5'), '图7  H5(z)=z/(z^2−1.6z+1) 的零极点分布与 h5(n)'),
    (IMG('4.6'), '图8  H6(z)=z/(z−1.2) 的零极点分布与 h6(n)'),
    (IMG('4.7'), '图9  H7(z)=z/(z^2−2z+1.36) 的零极点分布与 h7(n)'),
], pic_w=6.5, size=9)

S4B = [
    para('', size=6, line=240),
    body('把 7 组图放在一起对比，规律比较清楚。极点在圆内时（图 3～图 5）包络按 |p|^n '
         '收缩，|p| 越接近 1 收缩越慢；极点在圆上时（图 6、图 7）包络不再变化，h(n) '
         '恒为 1 或作等幅振荡；极点出圆后（图 8、图 9）幅值按指数增长，图 8 在 n=49 处'
         '已到 1.2^49≈7.6×10^3。'),
    body('实极点和共轭极点的差别也很直接。极点取 +0.8 时波形单调下降，取 −0.8 时逐点'
         '变号，相当于 ω=π 的振荡；共轭极点给出真正的振荡，周期由辐角决定，图 5 的 '
         'ω=π/4 对应 8 点，图 7 的 ω=0.6435 对应约 9.8 点，图 9 的 ω=0.5406 对应约 '
         '11.6 点，图上相邻峰值的间隔与这几个数对得上。'),
    body('图 6 需要单独说明。极点正好落在 z=1，h(n) 是不衰减的阶跃，属于临界稳定。'
         '严格来说这种系统不满足绝对可和，实际中只要输入带一点直流偏移，输出就会一直'
         '累积下去，所以不能当成稳定系统使用。'),

    heading('3．梳状滤波器中参数 a 对零极点分布与系统特性的影响'),
    body('内容 3 的程序对应 H(z)=(1−z^−8)/(1−a·z^−8)。分子零点满足 z^8=1，8 个零点'
         '等间隔落在单位圆上，间隔 π/4；分母极点满足 z^8=a，辐角与零点相同，半径为 '
         'a^(1/8)。所以 a 只改变极点的半径，不移动零点：a=0.2 时 |p|=0.8178，a=0.9 时'
         ' |p|=0.9869。两种情况的曲线见图 10。'),
]
FIG10 = fig_block('图10  a=0.2（上）与 a=0.9（下）时的零极点分布与归一化幅频特性',
                  IMG('5'), 10.6, doc)

S4C = [
    body('两幅图的差别集中在陷波的宽窄上。陷波位置都在 ω/π=0、0.25、0.5、0.75、1，'
         '与 a 无关，因为零点始终在圆上；但幅值从零回升到 0.707 所需的宽度，a=0.2 时'
         '为 ω/π=0.0469，a=0.9 时只有 0.0043，相差约 11 倍。'),
    body('时域上对应的是拖尾长度。a=0.9 的极点模 0.9869，包络衰减到 1/e 约需 76 点；'
         'a=0.2 只需约 5 点。也就是说 a 越大陷波越窄、选择性越好，代价是响应拖得更长，'
         '对系数量化和舍入误差也更敏感。a 取到 1 时极点落到圆上，系统进入临界稳定，'
         '实际实现时必须留余量。'),
]
cur.addnext(GRID)
cur = insert_seq(GRID, S4B + [FIG10] + S4C)

# ---- 5. 五、实验结论及讨论
S5 = [
    body('零极点分布把稳定性、时域波形和幅频特性三件事放在同一张图里。极点全在单位圆内'
         '系统就稳定，这一点与零点在什么位置无关；极点的模决定包络 |p|^n 的衰减或增长速度，'
         '辐角给出振荡频率；零点落在圆上造成陷波，极点靠近圆则把该频率附近的幅值抬高。'),
    body('实验数据和这个结论是对得上的。内容 1 的三个极点模为 0.734、0.734、0.557，'
         '系统稳定；H1～H3 的极点在圆内，稳定；H4、H5 在圆上，临界稳定；H6、H7 在圆外，'
         '响应发散。梳状滤波器的 8 个零点固定在圆上，所以陷波频率只由 N=8 决定，a 只能'
         '改变陷波的宽窄，这正是零点定位置、极点定形状的分工。'),
    body('实验中有两点值得记下来。一是画图长度要够，a=0.9 的极点模为 0.9869，只画 50 '
         '点几乎看不出衰减，很容易误判成等幅振荡；二是高阶系统直接用 roots 求根时数值'
         '条件会变差，本实验的三个极点还算良态，阶数再高应改用二阶节级联的形式。'),
]
insert_seq(p_sec5._p, S5)

# ---- 6. 六、思考题
S6 = [
    body('答：因果系统的收敛域是某个圆的外部 |z|>R，系统稳定等价于收敛域包含单位圆，'
         '也就等价于全部极点落在单位圆内。'),
    body('极点全在圆内时 h(n) 按 |p|^n 衰减，满足绝对可和，系统稳定，内容 1 与 H1～H3 '
         '属于这一类。有极点落在圆上时 h(n) 里留下不衰减的分量，p=1 给出常数项，一对'
         '共轭极点给出等幅振荡，这类系统不绝对可和，称为临界稳定，图 6、图 7 就是这种'
         '情况；如果圆上的极点是重极点，还会多出随 n 增长的因子，例如 1/(1−z^−1)^2 '
         '对应 h(n)=n+1。极点出圆之后 h(n) 按 |p|^n 增长，图 8 中 h(49)=1.2^49≈7.6×10^3，'
         '系统不稳定。'),
    body('零点在圆内、圆上还是圆外都不影响这个判断，它只改变幅频和相频的形状。'
         '设计 IIR 滤波器时，极点位置是保证稳定的约束，通常要求 |p|≤0.99；极点越靠近'
         '圆，过渡带越窄，但冲激响应越长、对量化误差越敏感，稳定性与选择性之间需要折中。'),
]
insert_seq(p_q._p, S6)

# ---- 7. 删除模板留下的空段
# 注意：单元格最后是模板的评分表（嵌套表格），保留几段空行做间距
for idx in (65, 66, 68, 69):
    e = ps[idx]._p
    if e.getparent() is not None:
        e.getparent().remove(e)

# 单元格必须以段落收尾（末尾是评分表）
c._tc.append(para('', size=1, line=240))

# ---- 8. 模板原有段落统一 1.5 倍行距（自己写的段落已显式设定）
for p in c.paragraphs:
    pPr = p._p.pPr
    if pPr is None or pPr.find(qn('w:spacing')) is not None:
        continue
    if not p.runs or p._p.findall('.//' + W + 'drawing'):
        continue
    p.paragraph_format.line_spacing = 1.5

out = os.path.join(os.path.dirname(BASE),
                   '240412240杜城 实验报告-数字信号处理实验3.docx')
doc.save(out)
print('saved', out, os.path.getsize(out))
