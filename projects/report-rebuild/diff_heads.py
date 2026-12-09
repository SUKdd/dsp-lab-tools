# -*- coding: utf-8 -*-
"""打印两份成品的章节标题与关键结构对比（反思用）。"""
import sys, io, os, docx, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

base = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\digi_meas'


def headings(path):
    d = docx.Document(path)
    out = []
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    s = p.text.strip()
                    if s.startswith(('一、', '二、', '三、', '四、', '五、', '六、')):
                        out.append(s)
    return out


def body_text(path):
    d = docx.Document(path)
    out = []
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    s = p.text.strip()
                    if s:
                        out.append(s)
    return out


def media_stats(path):
    z = zipfile.ZipFile(path)
    names = z.namelist()
    media = [n for n in names if n.startswith('word/media/')]
    svg = sorted(n for n in media if n.endswith('.svg'))
    png = sorted(n for n in media if n.endswith('.png'))
    xml = z.read('word/document.xml').decode('utf-8')
    return media, svg, png, xml.count('svgBlip'), xml.count('a:blip')


OUR = [
    ('OUR 实验二', 'final', '数字化测量技术-实验二-NE555占空比可调矩形波发生器-杜城.docx'),
]
V2 = [
    ('v2  实验二', 'final_v2', '数字化测量技术-实验二-杜城.docx'),
]

for label, folder, fn in OUR + V2:
    p = os.path.join(base, folder, fn)
    print('=' * 70)
    print('====', label, '====')
    for h in headings(p):
        print('   H:', h)
    n_svg = None
    for _label, _folder, _fn in ([('', folder, fn)]):
        media, svg, png, blip, ablip = media_stats(p)
        print('   media=%d  svg=%d png=%d  svgBlip=%d a:blip=%d' % (len(media), len(svg), len(png), blip, ablip))
        for s in svg:
            print('     svg part:', s, os.path.getsize(p) and zipfile.ZipFile(p).getinfo(s).file_size)
    # 表格三线表判断: 首表前两行有没有 w:tblBorders/w:tcBorders
print('done')