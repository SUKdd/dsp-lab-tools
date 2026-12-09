# -*- coding: utf-8 -*-
"""在教师模板基础上填写《实验三：数字系统零极点分布对系统频率特性的影响》"""
import os
import re
from xml.sax.saxutils import escape
from docx import Document
from docx.shared import Cm, Pt
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.text.paragraph import Paragraph

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = lambda f: os.path.join(BASE, 'lab', f + '_c.png')

CN = '宋体'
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


SUP_RE = re.compile(r'(\^\{[^}]*\}|\^\([^)]*\)|\^[-−]?\d+|\^[a-zA-Z])')


def rpr_xml(size=12, bold=False, italic=False, color=None, sup=False):
    sz = int(round(size * 2))
    b = '<w:b/><w:bCs/>' if bold else ''
    it = '<w:i/>' if italic else ''
    c = f'<w:color w:val="{color}"/>' if color else ''
    va = '<w:vertAlign w:val="superscript"/>' if sup else ''
    return (f'<w:rPr {nsdecls("w")}><w:rFonts w:ascii="{LT}" w:hAnsi="{LT}" '
            f'w:eastAsia="{CN}" w:cs="{LT}" w:hint="eastAsia"/>{b}{it}{c}'
            f'<w:kern w:val="0"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>{va}'
            f'</w:rPr>')


def add_runs(p, text, size=12, bold=False):
    """把 __粗体__ 与 ^上标 两种标记渲染成多个 run"""
    p = p._p if hasattr(p, '_p') else p
    for seg in re.split(r'(__[^_].*?__)', text):
        if not seg:
            continue
        b = bold
        if seg.startswith('__') and seg.endswith('__') and len(seg) > 4:
            seg, b = seg[2:-2], True
        for part in SUP_RE.split(seg):
            if not part:
                continue
            sup = bool(SUP_RE.fullmatch(part))
            if sup:
                part = part[1:]
                if part[:1] in '{( ' and part[-1:] in '})':
                    part = part[1:-1]
            r = parse_xml(
                f'<w:r {nsdecls("w")}>{rpr_xml(size, b, sup=sup)}'
                f'<w:t xml:space="preserve">{escape(part)}</w:t></w:r>')
            p.append(r)


def para(text='', align='left', size=12, bold=False, first_line=0, space_before=0,
         space_after=0, line=360, keep_next=False, numid=None):
    jc = f'<w:jc w:val="{align}"/>' if align else ''
    ind = f'<w:ind w:firstLine="{first_line}"/>' if first_line else ''
    sp = ('<w:spacing w:before="%d" w:after="%d" w:line="%d" w:lineRule="auto"/>'
          % (space_before, space_after, line))
    kn = '<w:keepNext/>' if keep_next else ''
    num = ('<w:numPr><w:ilvl w:val="0"/><w:numId w:val="%s"/></w:numPr>' % numid) \
        if numid else ''
    p = parse_xml(
        f'<w:p {nsdecls("w")}><w:pPr>{kn}<w:widowControl/>{num}{sp}{ind}{jc}'
        f'{rpr_xml(size, bold)}</w:pPr></w:p>')
    pPr = p.pPr
    reorder(pPr, PPR_ORDER)
    if text:
        add_runs(p, text, size, bold)
    return p


def img_para(path, width_cm, doc, keep_next=True):
    el = para('', align='center', line=240, keep_next=keep_next)
    Paragraph(el, doc).add_run().add_picture(path, width=Cm(width_cm))
    return el


def fig_block(cap_text, path, width_cm, doc, size=10.5):
    """图与图题放在同一段，行内换行，保证不会被分页拆开"""
    el = para('', align='center', line=240, space_before=60, space_after=140)
    p = Paragraph(el, doc)
    p.add_run().add_picture(path, width=Cm(width_cm))
    rb = p.add_run()
    rb.add_break()
    add_runs(p, cap_text, size, False)
    return el


def caption(text, size=10.5):
    return para(text, align='center', size=size, line=240,
                space_before=60, space_after=140)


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


def build_table(rows, widths, size=10.5, header=True):
    tmp = Document()
    ncol = len(rows[0])
    tbl = tmp.add_table(rows=len(rows), cols=ncol)
    tbl.autofit = False
    for i, w in enumerate(widths):
        tbl.columns[i].width = Cm(w)
    for ri, row in enumerate(rows):
        tbl.rows[ri].height = Cm(0.6)
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.width = Cm(widths[ci])
            cell_text(cell, val, size=size, bold=(header and ri == 0))
            tcPr = cell._tc.get_or_add_tcPr()
            tb = ''
            if header and ri == 0:
                tb = ('<w:tcBorders><w:bottom w:val="single" w:sz="8" w:space="0" '
                      'w:color="000000"/></w:tcBorders>')
            tcPr.append(parse_xml(
                f'<w:vAlign {nsdecls("w")} w:val="center"/>'))
            if tb:
                tcPr.append(parse_xml(tb.replace('<w:', '<w:', 1).replace(
                    '<w:tcBorders>', f'<w:tcBorders {nsdecls("w")}>', 1)))
            reorder(tcPr, TCPR_ORDER)
    new_pr = parse_xml(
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
    reorder(new_pr, TBLPR_ORDER)
    old = tbl._tbl.tblPr
    tbl._tbl.replace(old, new_pr)
    return tbl._tbl


def insert_seq(anchor, elems):
    cur = anchor
    for e in elems:
        cur.addnext(e)
        cur = e
    return cur


# ---------------------------------------------------------------- 开始
doc = Document(os.path.join(BASE, 'report_template.docx'))
t = doc.tables[0]

cell_text(t.cell(1, 1), '2026—2027学年第 一 学期', size=12)
cell_text(t.cell(3, 1), '240412240 杜城', size=12)
cell_text(t.cell(3, 3), '东1教414', size=12)
cell_text(t.cell(4, 1), '2026.10.29', size=12)
cell_text(t.cell(4, 3), 'B8', size=12)

c = t.cell(5, 0)
ps = c.paragraphs
p_img1 = ps[34]
p_fig4 = ps[57]
p_sec4 = ps[64]
e65, e66 = ps[65], ps[66]
p_sec5 = ps[67]
e68, e69 = ps[68], ps[69]
p_q = ps[71]
e72, e73 = ps[72], ps[73]

# 2. 替换原理中张冠李戴的插图（换成本次实验的程序运行结果）
for child in list(p_img1._p):
    if child.tag != W + 'pPr':
        p_img1._p.remove(child)
p_img1.alignment = 1
p_img1.paragraph_format.line_spacing = 1.0
p_img1.add_run().add_picture(IMG('1untitled'), width=Cm(8.2))
# 模板在原理插图后留了 10 个空段，删掉以免出现整段空白
for filler in ps[35:45]:
    filler._p.getparent().remove(filler._p)

# 3. 原理补充：零极点分布与频率特性的关系
item4 = [
    img_para(IMG('2untitled'), 8.8, doc),
    para('', size=6, line=240),
    para('用系统函数的零极点分布与系统频率特性的关系', numid='1', space_before=120),
    para('系统频率响应是系统函数在单位圆上的取值，即 H(e^jω)=H(z)|(z=e^jω)。'
         '把 H(z) 写成零极点增益形式后，幅频特性具有几何意义：'),
    para('|H(e^jω)|=|K|·∏|e^jω−z_r|/∏|e^jω−p_k|', align='center'),
    para('式中 |e^jω−z_r|、|e^jω−p_k| 分别是单位圆上的点 e^jω 到第 r 个零点、'
         '第 k 个极点的向量长度。当 ω 由 0 增到 2π 时，e^jω 沿单位圆转一周，'
         '各向量长度随频率改变，由此得到三条规律：'),
    para('（1）极点靠近单位圆时，在极点辐角所对应的频率附近 |e^jω−p_k| 很小，'
         '幅频特性出现峰值；极点离圆越近，峰越尖锐、越高。', first_line=480),
    para('（2）零点落在单位圆上时，在该零点辐角所对应的频率处 |e^jω−z_r|=0，'
         '幅频特性出现零陷，即陷波；零点靠近单位圆则形成谷值。', first_line=480),
    para('（3）零极点的辐角决定峰值与谷值的位置，模值决定其尖锐程度。因此幅频'
         '特性完全由零极点的位置决定，而稳定性只取决于极点是否全部位于单位圆内，'
         '与零点无关。', first_line=480),
]
insert_seq(p_fig4._p, item4)

# 4. 四、实验结果及分析
S4 = [
    para('1．系统 H(z)=(z^2+2z+1)/(z^3−0.5z^2−0.05z+0.3) 的零极点与稳定性',
         bold=True, space_before=120, keep_next=True),
    para('按实验内容 1 给定的系统函数，用 tf2zp 求零极点、用 zplane 画分布图，'
         'MATLAB 源程序为：', keep_next=True),
    para('B=[1,2,1];  A=[1,-0.5,-0.05,0.3];', align='center', line=240),
    para('[Z,P,K]=tf2zp(B,A)', align='center', line=240),
    para("zplane(B,A); grid on; title('零极点分布图')", align='center', line=240),
    para('运行结果为：零点 z1=z2=−1（二阶零点）；极点 p1,2=0.5285±j0.5093，'
         'p3=−0.5569；增益 K=1。零极点分布与单位取样响应如图 1 所示。'),
    para('三个极点的模分别为 |p1,2|=0.7339、|p3|=0.5569，全部小于 1，即全部极点'
         '位于单位圆内，故该因果系统是稳定系统。'),
    fig_block('图1  H(z)=(z^2+2z+1)/(z^3−0.5z^2−0.05z+0.3) 的零极点分布（左）'
              '与单位取样响应（右）', IMG('3untitled'), 10.0, doc),
    para('由 H(z) 可写出差分方程', keep_next=True),
    para('h(n)=0.5h(n−1)+0.05h(n−2)−0.3h(n−3)+δ(n)+2δ(n−1)+δ(n−2)', align='center'),
    para('取 h(−1)=h(−2)=h(−3)=0 递推，单位取样响应的前 11 个值如表 1。',
         keep_next=True),
    para('表1  系统 H(z) 的单位取样响应 h(n)', align='center', size=10.5,
         space_before=60, keep_next=True),
    build_table([['n'] + [str(i) for i in range(11)],
                 ['h(n)', '1.000', '2.500', '2.300', '0.975', '−0.148', '−0.715',
                  '−0.657', '−0.320', '0.022', '0.192', '0.193']],
                widths=[1.4] + [1.28] * 11, size=10),
    para('', size=6, line=240),
    para('（1）包络的衰减速率由模最大的极点决定。|p1,2|=0.734，0.734^15≈0.0097，'
         '而表中 n≥15 之后 |h(n)| 已降到 5×10^−3 以下，二者一致，说明 h(n) 的衰减'
         '完全由最靠近圆周的那个极点控制，模最小的极点 −0.5569 只影响前几点波形的'
         '形状。', first_line=480),
    para('（2）二阶零点位于 z=−1，对应 ω=π。零点在单位圆上使 |H(e^jπ)|=0，即幅度谱'
         '在最高频率处为零，h(n) 中逐点变号的分量因此被压制，波形以 ω=0.767 的'
         '衰减振荡为主。', first_line=480),
    para('（3）由 H(z) 算得 H(1)=(1+2+1)/(1−0.5−0.05+0.3)=5.333，而表 1 的 h(n)'
         '累加到 n=40 时和为 5.333，验证了直流增益等于单位取样响应之和。',
         first_line=480),

    para('2．七个典型系统的零极点分布与时域波形', bold=True, space_before=180,
         keep_next=True),
    para('对实验内容 2 给出的 7 个系统，分别用 zplane 画零极点分布、用 impz 画单位'
         '取样响应，绘图长度取 50 点。零极点位置与时域形态汇总于表 2，各系统的'
         '图形依次见图 2 至图 8。', keep_next=True),
    para('表2  七个系统零极点分布与时域特性的对应关系', align='center', size=10.5,
         space_before=60, keep_next=True),
    build_table([['序号', 'H(z)', '极点', '|p|', 'h(n) 形态', '稳定性'],
                 ['(1)', 'z/(z−0.8)', '0.8', '0.800', '单调衰减 0.8^n', '稳定'],
                 ['(2)', 'z/(z+0.8)', '−0.8', '0.800', '交替衰减 (−0.8)^n', '稳定'],
                 ['(3)', 'z/(z^2−1.2z+0.72)', '0.6±j0.6', '0.849',
                  '衰减振荡，周期 8 点', '稳定'],
                 ['(4)', 'z/(z−1)', '1', '1.000', '恒等于 1', '临界稳定'],
                 ['(5)', 'z/(z^2−1.6z+1)', '0.8±j0.6', '1.000',
                  '等幅振荡，周期 9.8 点', '临界稳定'],
                 ['(6)', 'z/(z−1.2)', '1.2', '1.200', '单调发散 1.2^n', '不稳定'],
                 ['(7)', 'z/(z^2−2z+1.36)', '1±j0.6', '1.166',
                  '发散振荡，周期 11.6 点', '不稳定']],
                widths=[1.3, 4.0, 2.3, 1.5, 4.4, 1.9], size=10),
    para('', size=6, line=240),
]

figs = [('4.1', '图2  H1(z)=z/(z−0.8) 的零极点分布与单位取样响应 h1(n)'),
        ('4.2', '图3  H2(z)=z/(z+0.8) 的零极点分布与单位取样响应 h2(n)'),
        ('4.3', '图4  H3(z)=z/(z^2−1.2z+0.72) 的零极点分布与单位取样响应 h3(n)'),
        ('4.4', '图5  H4(z)=z/(z−1) 的零极点分布与单位取样响应 h4(n)'),
        ('4.5', '图6  H5(z)=z/(z^2−1.6z+1) 的零极点分布与单位取样响应 h5(n)'),
        ('4.6', '图7  H6(z)=z/(z−1.2) 的零极点分布与单位取样响应 h6(n)'),
        ('4.7', '图8  H7(z)=z/(z^2−2z+1.36) 的零极点分布与单位取样响应 h7(n)')]
for f, cap in figs:
    S4.append(fig_block(cap, IMG(f), 9.4, doc))

S4 += [
    para('结合表 2 与图 2 至图 8，极点位置对时域波形的影响可归纳为四点：'),
    para('（1）极点的模决定包络。|p|<1 时 h(n) 按 |p|^n 衰减，|p| 越小衰减越快，'
         '图 2 中 0.8^10=0.107，n=10 处幅值已不足初值的九分之一；|p|=1 时包络不'
         '衰减，如图 5 的 h(n) 恒为 1、图 6 的等幅振荡；|p|>1 时按 |p|^n 发散，'
         '图 7 中 h(49)=1.2^49≈7.6×10^3，与图中 n=49 处约 7.6×10^3 的峰值一致。',
         first_line=480),
    para('（2）极点的辐角决定振荡频率。实极点的辐角为 0 或 π，波形不振荡：图 2'
         '（+0.8）单调衰减，图 3（−0.8）逐点变号交替衰减，后者是 ω=π 的极端情形。'
         '共轭极点的辐角给出振荡角频率，周期 T=2π/ω：图 4 的 ω=π/4，T=8 点；'
         '图 6 的 ω=0.6435，T≈9.8 点；图 8 的 ω=0.5406，T≈11.6 点。图中波形的'
         '重复间隔与上述计算一致。', first_line=480),
    para('（3）单位圆上的极点对应临界稳定。图 5 的极点 z=1 使 H(z) 在 ω=0 处有'
         '一阶极点，h(n) 为不衰减的阶跃；图 6 的极点在单位圆上且为共轭，h(n) 为'
         '等幅振荡。两种情况下 h(n) 都不绝对可和，系统不满足稳定条件，一旦受到'
         '扰动，响应将长期保持而不消失。', first_line=480),
    para('（4）极点移出单位圆后幅度按指数增长。图 7 与图 8 在 n>35 之后幅值迅速'
         '越过 10^3 量级，实际系统此时对应输出溢出或饱和，故 IIR 滤波器设计时必须'
         '把极点约束在单位圆内。', first_line=480),

    para('3．梳状滤波器中参数 a 对零极点分布与系统特性的影响', bold=True,
         space_before=180, keep_next=True),
    para('实验内容 3 的程序取 B=[1,0,0,0,0,0,0,0,−1]、A=[1,0,0,0,0,0,0,0,−a]，'
         '对应的系统函数为', keep_next=True),
    para('H(z)=(1−z^−8)/(1−a·z^−8)', align='center'),
    para('令分子为零得 z^8=1，即 z_k=e^(j2πk/8)（k=0,1,…,7），8 个零点等间隔分布在'
         '单位圆上，间隔为 π/4；令分母为零得 z^8=a，8 个极点的辐角与零点相同，'
         '半径为 |p|=a^(1/8)。参数 a 只改变极点半径，不移动零点：a=0.2 时 '
         '|p|=0.8178，a=0.9 时 |p|=0.9869。'),
    para('幅频特性为', keep_next=True),
    para('|H(e^jω)|=|1−e^(−j8ω)| / |1−a·e^(−j8ω)|', align='center'),
    para('在 ω=2πk/8=kπ/4 处分子为零，|H|=0，即 ω/π=0、0.25、0.5、0.75、1 五个'
         '频率上出现陷波，形成周期为 π/4 的梳齿；峰值出现在相邻零点的中点 '
         'ω=(2k+1)π/8 处，峰值为 2/(1+a)，a=0.2 时为 1.667，a=0.9 时为 1.053。'
         '程序把幅频特性除以最大值作归一化，故两条曲线的峰值均为 1。'),
    fig_block('图9  a=0.2（上）与 a=0.9（下）时梳状滤波器的零极点分布与'
              '归一化幅频特性', IMG('5'), 10.6, doc),
    para('由图 9 读出并计算得到的归一化幅频特性如表 3。', keep_next=True),
    para('表3  两种 a 值下归一化幅频特性在陷波附近的取值', align='center', size=10.5,
         space_before=60, keep_next=True),
    build_table([['a', 'ω/π=0.005', 'ω/π=0.01', 'ω/π=0.02', 'ω/π=0.05', '0.707 点'],
                 ['0.2', '0.094', '0.186', '0.360', '0.737', '0.0469'],
                 ['0.9', '0.767', '0.923', '0.980', '0.997', '0.0043']],
                widths=[1.6, 2.9, 2.7, 2.7, 2.7, 2.4], size=10),
    para('', size=6, line=240),
    para('（1）陷波频率与 a 无关。零点始终位于单位圆上的 8 等分点，梳齿的位置只由'
         'N=8 决定，改变 a 不移动陷波频率，图 9 上下两幅的陷波都落在 ω/π=0、0.25、'
         '0.5、0.75、1 处。', first_line=480),
    para('（2）a 决定陷波的宽窄。a 越大，极点半径 a^(1/8) 越大、越靠近零点，幅频'
         '特性在陷波处的下凹越尖锐。以幅值回升到 0.707 的位置衡量，a=0.2 时为 '
         'ω/π=0.0469，a=0.9 时仅为 0.0043，相差约 11 倍。表 3 中 ω/π=0.02 处 '
         'a=0.2 的幅值已降到 0.360，而 a=0.9 仍为 0.980，同样说明大 a 对应窄陷波。',
         first_line=480),
    para('（3）a 决定时域拖尾长度。极点模为 0.9869 时，包络衰减到 1/e 需要 '
         '1/ln(1/0.9869)≈76 点；a=0.2 时只需约 5 点。陷波变窄与冲激响应变长是同一'
         '事实的两种表现，即极点越靠近单位圆，谐振品质因数越高。', first_line=480),
    para('（4）两个极限情形。a→0 时极点趋于原点，H(z) 退化为纯 FIR 系统 '
         'H(z)=1−z^−8，陷波最宽最平缓、响应最短；a→1 时极点落到单位圆上，系统'
         '进入临界稳定，陷波理论上无限窄，但极点已在圆周上，系数的任何量化误差都'
         '可能把极点推出圆外，实现时必须留有余量。因此工程上要窄陷波取 a 接近 1，'
         '要宽阻带、快响应取较小的 a。', first_line=480),
]
insert_seq(p_sec4._p, S4)
for e in (e65, e66):
    e._p.getparent().remove(e._p)

# 5. 五、实验结论及讨论
S5 = [
    para('（1）零极点分布是分析离散系统最直接的工具。一张零极点图同时给出稳定性'
         '判据、时域响应的包络与振荡规律、幅频特性的峰谷位置三方面信息。',
         first_line=480),
    para('（2）稳定性只由极点决定。因果系统稳定的充要条件是全部极点位于单位圆内。'
         '本实验中内容 1 的三个极点模为 0.734、0.734、0.557，系统稳定；H1 至 H3'
         '的极点在圆内，稳定；H4、H5 的极点在圆上，临界稳定；H6、H7 的极点在圆外，'
         '不稳定。零点位于何处都不改变这一结论。', first_line=480),
    para('（3）时域特性由极点的模与辐角共同决定。模给出包络 |p|^n 的衰减或增长'
         '速率，辐角给出振荡角频率 ω=arg p 与周期 T=2π/ω；辐角为 0 或 π 的实极点'
         '对应单调或交替波形，共轭极点对应振荡波形。', first_line=480),
    para('（4）频域特性由零极点向量的长度之比决定。极点靠近单位圆抬高峰值，零点'
         '落在单位圆上形成陷波。梳状滤波器把 8 个零点等间隔放在单位圆上，因而在'
         '8 等分频率处周期性陷波；极点半径 a^(1/8) 控制陷波的宽窄，体现了零点定'
         '位置、极点定形状的分工。', first_line=480),
    para('（5）有两点需要在实验中注意。其一，极点越靠近单位圆，h(n) 收敛越慢，'
         '观察长度必须足够：a=0.9 的极点模为 0.9869，50 点内几乎看不出衰减，若'
         '只画 50 点容易误判为等幅振荡。其二，阶数较高时用 roots 直接求根的数值'
         '条件会变差，本实验的三个极点尚属良态，阶数再高宜改用二阶节级联形式，'
         '避免求根误差被放大。', first_line=480),
]
insert_seq(p_sec5._p, S5)
for e in (e68, e69):
    e._p.getparent().remove(e._p)

# 6. 六、思考题
S6 = [
    para('答：设因果系统的系统函数为 H(z)，其收敛域为某圆的外部 |z|>R。系统稳定的'
         '充要条件是 H(z) 的收敛域包含单位圆；对因果系统而言，这等价于全部极点都'
         '位于单位圆内，即 |p_k|<1。按极点位置分三种情况：'),
    para('（1）全部极点在单位圆内（|p_k|<1）。h(n) 按 |p|^n 衰减，满足绝对可和'
         '条件 Σ|h(n)|<∞，系统稳定。本实验的内容 1 及 H1、H2、H3 均属此类，'
         '图 1 至图 4 中 h(n) 最终都趋于零。', first_line=480),
    para('（2）存在极点位于单位圆上（|p_k|=1），其余极点在圆内。h(n) 中含有不衰减'
         '的分量：p=1 给出常数项，p=−1 给出等幅交替项，一对共轭极点给出等幅振荡项。'
         '这类系统不满足绝对可和条件，称为临界稳定，图 5 的 h(n) 恒为 1、图 6 的'
         'h(n) 等幅振荡即属此情形。若圆上的极点是重极点，h(n) 中会出现随 n 增长的'
         '多项式因子，响应发散，例如 H(z)=1/(1−z^−1)^2 对应 h(n)=n+1。',
         first_line=480),
    para('（3）存在极点位于单位圆外（|p_k|>1）。h(n) 按 |p|^n 指数增长，系统不稳定。'
         '图 7 中 h(49)=1.2^49≈7.6×10^3，图 8 中 h(n) 在 n>35 之后迅速越过 10^3，'
         '都是发散的直接证据。', first_line=480),
    para('零点与稳定性无关。零点可以在单位圆内、圆上或圆外，它只改变幅频与相频'
         '特性的形状：零点在圆上造成陷波，零点靠近单位圆使该频率附近的幅值降低，'
         '但不影响收敛域。这也是梳状滤波器可以在保持稳定的前提下把零点全部放在'
         '单位圆上的原因。', first_line=480),
    para('工程意义在于：设计 IIR 滤波器时，极点位置是保证稳定性的约束条件，必须'
         '限制在单位圆内并留有余量，通常取 |p|≤0.99；而极点越靠近单位圆，过渡带'
         '越窄，但冲激响应越长、对系数量化和舍入误差越敏感。稳定性与选择性之间'
         '存在折中。', first_line=480),
]
insert_seq(p_q._p, S6)
for e in (e72, e73):
    e._p.getparent().remove(e._p)

# 7. 统一正文行距（1.5 倍），图片段与空段除外
for p in c.paragraphs:
    if p._p.findall('.//' + W + 'drawing') or not p.runs:
        continue
    p.paragraph_format.line_spacing = 1.5

out = os.path.join(BASE, '实验报告-数字信号处理实验3.docx')
doc.save(out)
print('saved', out, os.path.getsize(out))
