# -*- coding: utf-8 -*-
"""Fixture test: raw OPC injection of SVG vector part + PNG fallback into a docx copy,
wiring the svgBlip extension in document.xml so Word renders the vector SVG."""
import sys, os, shutil, zipfile
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

WS = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace"
TPL = os.path.join(WS, "实验报告模板", "实验报告模板_杜城_240412240.docx")
OUT = os.path.join(WS, "_digi_media", "build_test", "fixture_vector.docx")
SVG = os.path.join(WS, "_digi_media", "fig1_circuit.svg")
PNG = os.path.join(WS, "_digi_media", "fig1_circuit_png-01.png")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
shutil.copy(TPL, OUT)

SVG_NAME = "word/media/fig1_circuit.svg"
PNG_NAME = "word/media/fig1_circuit_png.png"

# SVG content is raw XML; PNG binary
with open(SVG, "rb") as f:
    svg_bytes = f.read()
with open(PNG, "rb") as f:
    png_bytes = f.read()

zin = zipfile.ZipFile(OUT, "r")
names = zin.namelist()
entries = {n: zin.read(n) for n in names}
doc_xml = entries["word/document.xml"].decode("utf-8")
rels_xml = entries["word/_rels/document.xml.rels"].decode("utf-8")
ct_xml = entries["[Content_Types].xml"].decode("utf-8")

# 1) content types: add Default svg + Override svgBlip? Only need Default for .svg ext.
if 'Extension="svg"' not in ct_xml:
    ct_xml = ct_xml.replace(
        '<Default Extension="rels"',
        '<Default Extension="svg" ContentType="image/svg+xml"/><Default Extension="rels"',
        1)

# 2) document rels: add svgRid and pngRid
max_rid = max(int(m) for m in __import__("re").findall(r'Id="rId(\d+)"', rels_xml))
svg_rid = f"rId{max_rid+1}"
png_rid = f"rId{max_rid+2}"
rel_svg = (f'<Relationship Id="{svg_rid}" '
           f'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
           f'Target="media/fig1_circuit.svg"/>')
rel_png = (f'<Relationship Id="{png_rid}" '
           f'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
           f'Target="media/fig1_circuit_png.png"/>')
rels_xml = rels_xml.replace('</Relationships>', rel_svg + rel_png + '</Relationships>', 1)

# 3) insert an inline drawing paragraph right before the final sectPr:
#    use wp:inline with extent 15.5cm x 11cm (approximate), blip with PNG fallback + svgBlip ext
EXT_W = 914400 / 2.54 * 15.5   # EMU for 15.5 cm
EXT_H = 914400 / 2.54 * 11.0   # EMU for 11.0 cm
drawing = f'''<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{int(EXT_W)}" cy="{int(EXT_H)}"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="9901" name="Fig1 SVG"/><wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="9902" name="Fig1"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="{png_rid}"><a:extLst><a:ext uri="{{96DAC541-7B7A-43D3-8B79-37D633B846F1}}"><asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" r:embed="{svg_rid}"/></a:ext></a:extLst></a:blip><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{int(EXT_W)}" cy="{int(EXT_H)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'''

# document.xml root namespace declarations contain wp, r, a, pic, asvg? Asvg not declared in document.
# The asvg: prefix must be declared. Add xmlns:asvg to the drawing element itself to be safe.
drawing = drawing.replace('<w:p>', '<w:p xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main">', 1)

insert_pos = doc_xml.rfind('</w:body>')
assert insert_pos > 0
doc_xml = doc_xml[:insert_pos] + drawing + doc_xml[insert_pos:]

# 4) write zip: rewrite all entries from memory (write each once)
zout = zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED)
for n in names:
    if n == "word/document.xml":
        zout.writestr(n, doc_xml.encode("utf-8"))
    elif n == "word/_rels/document.xml.rels":
        zout.writestr(n, rels_xml.encode("utf-8"))
    elif n == "[Content_Types].xml":
        zout.writestr(n, ct_xml.encode("utf-8"))
    else:
        zout.writestr(n, entries[n])
zout.writestr(SVG_NAME, svg_bytes)
zout.writestr(PNG_NAME, png_bytes)
zout.close()
zin.close()
print("fixture written:", OUT, os.path.getsize(OUT))
print("svgRid:", svg_rid, "pngRid:", png_rid)

# 5) verify
z = zipfile.ZipFile(OUT)
print("svg part present:", "word/media/fig1_circuit.svg" in set(z.namelist()))
newdoc = z.read("word/document.xml").decode("utf-8")
print("svgBlip in doc:", "asvg:svgBlip" in newdoc and f'r:embed="{svg_rid}"' in newdoc)
newct = z.read("[Content_Types].xml").decode("utf-8")
print("svg default in CT:", 'Extension="svg" ContentType="image/svg+xml"' in newct)
newrels = z.read("word/_rels/document.xml.rels").decode("utf-8")
print("rels contain svg:", f'Id="{svg_rid}"' in newrels and "media/fig1_circuit.svg" in newrels)
print("rels contain png:", f'Id="{png_rid}"' in newrels and "media/fig1_circuit_png.png" in newrels)
z.close()
print("DONE")