# -*- coding: utf-8 -*-
"""Dump, for each old final docx: paragraph text + inline image media markers in order."""
import sys, os, re, zipfile
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

WS = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace"
SRC = os.path.join(WS, "_digi_rebuild", "backup_old_finals")
FILES = [
    "数字化测量技术-实验一-BCD七段显示译码器(4511BD)驱动电路-杜城.docx",
    "数字化测量技术-实验二-NE555占空比可调矩形波发生器-杜城.docx",
    "数字化测量技术-实验三-直流稳压电路实验(LM317)-杜城.docx",
    "数字化测量技术-实验四-锁相环应用电路实验-杜城.docx",
]

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PIC = "{http://schemas.openxmlformats.org/drawingml/2006/picture}"
SVGNS = "http://schemas.microsoft.com/office/drawing/2016/SVG/main"

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

for fn in FILES:
    print("=" * 70)
    print("FILE:", fn)
    path = os.path.join(SRC, fn)
    z = zipfile.ZipFile(path)
    d = z.read("word/document.xml").decode("utf-8")
    rels = z.read("word/_rels/document.xml.rels").decode("utf-8")
    rid2target = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="([^"]+)"', rels))
    media = sorted(n for n in z.namelist() if n.startswith("word/media/"))
    print("media:", media)
    # walk body children
    body = d
    # split into top-level elements by regex on w:p / w:tbl
    pattern = re.compile(r"<w:p\b.*?</w:p>|<w:tbl\b.*?</w:tbl>", re.S)
    for i, el in enumerate(pattern.findall(body)):
        texts = "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", el, re.S))
        texts = re.sub(r"<[^>]+>", "", texts)
        # find image embeds: pic blip r:embed + svgBlip
        embeds = re.findall(r'<a:blip[^>]*r:embed="(rId\d+)"', el)
        svgblips = re.findall(r'<asvg:svgBlip[^>]*r:embed="(rId\d+)"', el)
        imgs = []
        for rid in embeds:
            tgt = rid2target.get(rid, "?")
            imgs.append((rid, os.path.basename(tgt)))
        flags = []
        for rid in svgblips:
            flags.append("svg:" + os.path.basename(rid2target.get(rid, "?")))
        line = "[%d]" % i
        if imgs:
            line += " [IMG " + ", ".join(n for _, n in imgs) + "]"
        if flags:
            line += " {" + ", ".join(flags) + "}"
        line += " " + texts[:60]
        print(line)
    z.close()