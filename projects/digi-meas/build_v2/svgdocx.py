# -*- coding: utf-8 -*-
"""把 SVG 以矢量形式塞进 docx（Word 2016+ 的 svgBlip 机制，PNG 作后备）。"""
import os
import zipfile
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml.ns import nsdecls
from docx.oxml import parse_xml
from docx.shared import Cm
from docx.parts.image import Image

NS = (nsdecls("w", "wp", "a", "pic", "r")
      + ' xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main"')

_uid = [1000]


def add_svg_picture(doc, paragraph, svg_path, png_path, width_cm, name=None):
    """在段落里插入一张矢量图（同时带 PNG 后备）。返回 inline 元素。"""
    rId_png, png_part = doc.part.get_or_add_image(png_path)
    svg_bytes = open(svg_path, "rb").read()
    idx = len([p for p in doc.part.package.iter_parts()
               if str(p.partname).startswith("/word/media/")]) + 1
    partname = PackURI("/word/media/image%d.svg" % idx)
    while partname in [p.partname for p in doc.part.package.iter_parts()]:
        idx += 1
        partname = PackURI("/word/media/image%d.svg" % idx)
    svg_part = Part(partname, "image/svg+xml", svg_bytes, doc.part.package)
    rId_svg = doc.part.relate_to(svg_part, RT.IMAGE)

    # 按 SVG 的 viewBox 比例算高度
    w_emu = Cm(width_cm)
    from PIL import Image as PILImage
    iw, ih = PILImage.open(png_path).size
    h_emu = int(w_emu * ih / iw)

    _uid[0] += 1
    n = _uid[0]
    xml = f"""<w:drawing {NS}>
  <wp:inline distT="0" distB="0" distL="0" distR="0">
    <wp:extent cx="{w_emu}" cy="{h_emu}"/>
    <wp:effectExtent l="0" t="0" r="0" b="0"/>
    <wp:docPr id="{n}" name="{'图' if not name else name}{n}"/>
    <wp:cNvGraphicFramePr>
      <a:graphicFrameLocks noChangeAspect="1"/>
    </wp:cNvGraphicFramePr>
    <a:graphic>
      <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
        <pic:pic>
          <pic:nvPicPr>
            <pic:cNvPr id="{n}" name="{os.path.basename(svg_path)}"/>
            <pic:cNvPicPr/>
          </pic:nvPicPr>
          <pic:blipFill>
            <a:blip r:embed="{rId_png}">
              <a:extLst>
                <a:ext uri="{{96DAC541-7B7A-43D3-8B79-37D633B846F1}}">
                  <asvg:svgBlip r:embed="{rId_svg}"/>
                </a:ext>
              </a:extLst>
            </a:blip>
            <a:stretch><a:fillRect/></a:stretch>
          </pic:blipFill>
          <pic:spPr>
            <a:xfrm><a:off x="0" y="0"/><a:ext cx="{w_emu}" cy="{h_emu}"/></a:xfrm>
            <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
          </pic:spPr>
        </pic:pic>
      </a:graphicData>
    </a:graphic>
  </wp:inline>
</w:drawing>"""
    paragraph._p.append(parse_xml(xml))
    return h_emu


def patch_svg_content_type(path):
    """补 [Content_Types].xml 里的 svg Default。"""
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "[Content_Types].xml":
                s = data.decode("utf-8")
                if 'Extension="svg"' not in s:
                    import re as _re
                    m = _re.search(r"<Types[^>]*>", s)
                    i = m.end()
                    s = s[:i] + '<Default Extension="svg" ContentType="image/svg+xml"/>' + s[i:]
                data = s.encode("utf-8")
            zout.writestr(item, data)
    os.replace(tmp, path)
