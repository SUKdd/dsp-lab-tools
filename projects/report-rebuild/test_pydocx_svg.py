# -*- coding: utf-8 -*-
"""Mini test: python-docx native Part for SVG + handwritten drawing run with svgBlip."""
import sys, os, zipfile
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from docx import Document
from docx.oxml import parse_xml
from docx.oxml.ns import qn, nsmap
from docx.opc.part import Part
from docx.opc.packuri import PackURI
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Cm

WS = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace"
TPL = os.path.join(WS, "实验报告模板", "实验报告模板_杜城_240412240.docx")
OUT = os.path.join(WS, "_digi_media", "build_test", "pydocx_svg_test.docx")
SVG = os.path.join(WS, "_digi_media", "fig1_circuit.svg")
PNG = os.path.join(WS, "_digi_media", "fig1_circuit_png-01.png")

doc = Document(TPL)

svg_bytes = open(SVG, "rb").read()
png_bytes = open(PNG, "rb").read()

svg_part = Part(PackURI("/word/media/fig1_circuit.svg"), "image/svg+xml", svg_bytes, doc.part.package)
r_svg = doc.part.relate_to(svg_part, RT.IMAGE)
png_part = Part(PackURI("/word/media/fig1_circuit_png.png"), "image/png", png_bytes, doc.part.package)
r_png = doc.part.relate_to(png_part, RT.IMAGE)
print("r_svg:", r_svg, "r_png:", r_png)

W = 914400 / 2.54 * 15.5
H = 914400 / 2.54 * 11.0
drawing_xml = f'''<w:p xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main"><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{int(W)}" cy="{int(H)}"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="9901" name="Fig1"/><wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="9902" name="Fig1"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="{r_png}"><a:extLst><a:ext uri="{{96DAC541-7B7A-43D3-8B79-37D633B846F1}}"><asvg:svgBlip r:embed="{r_svg}"/></a:ext></a:extLst></a:blip><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{int(W)}" cy="{int(H)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'''

p_el = parse_xml(drawing_xml)
# insert before final sectPr
sectPr = doc.element.body.find(qn('w:sectPr'))
sectPr.addprevious(p_el)

doc.save(OUT)
print("saved:", OUT, os.path.getsize(OUT))

z = zipfile.ZipFile(OUT)
names = set(z.namelist())
print("svg media part:", "word/media/fig1_circuit.svg" in names)
print("png media part:", "word/media/fig1_circuit_png.png" in names)
d = z.read("word/document.xml").decode("utf-8")
print("svgBlip present:", "asvg:svgBlip" in d and ('r:embed="%s"' % r_svg) in d)
ct = z.read("[Content_Types].xml").decode("utf-8")
print("svg CT:", "image/svg+xml" in ct)
rels = z.read("word/_rels/document.xml.rels").decode("utf-8")
print("rels svg rel:", 'Id="%s"' % r_svg in rels and "media/fig1_circuit.svg" in rels)
# duplicate entries check
from collections import Counter
c = Counter(z.namelist())
dups = [k for k, v in c.items() if v > 1]
print("duplicate entries:", dups)
z.close()
print("DONE")