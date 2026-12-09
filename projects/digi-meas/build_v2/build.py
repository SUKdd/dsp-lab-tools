# -*- coding: utf-8 -*-
"""按学校模板生成四份实验报告（电路图为 SVG 矢量）。"""
import os
import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from svgdocx import add_svg_picture, patch_svg_content_type
from content import REPORTS

TPL = r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/实验报告模板/实验报告模板_杜城_240412240.docx"
OUTDIR = r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/digi_meas/final_v2"
FIGS = r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/digi_meas/build_v2/figs"

SONG, TNR = "宋体", "Times New Roman"


def set_run(run, size=12, bold=False):
    run.font.name = TNR
    run.font.size = Pt(size)
    run.font.bold = bold
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:eastAsia"), SONG)
    rFonts.set(qn("w:ascii"), TNR)
    rFonts.set(qn("w:hAnsi"), TNR)


class Body:
    """往模板正文框里按块追加内容，第一段复用单元格原有的空段落。"""

    def __init__(self, container, doc):
        self.c = container
        self.doc = doc
        self.used = False

    def p(self, size=12, bold=False, align=None, indent_chars=0,
          before=0, after=0, line=1.5, keep_next=False):
        if not self.used:
            self.used = True
            para = self.c.paragraphs[0]
            for r in list(para.runs):
                r._element.getparent().remove(r._element)
        else:
            para = self.c.add_paragraph()
        pf = para.paragraph_format
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        pf.line_spacing = line
        pf.first_line_indent = Pt(size * indent_chars)
        pf.keep_with_next = keep_next
        pf.keep_together = True
        if align is not None:
            para.alignment = align
        return para

    def text(self, s, **kw):
        para = self.p(**kw)
        set_run(para.add_run(s), kw.get("size", 12), kw.get("bold", False))
        return para

    def formula(self, parts, size=12):
        para = self.p(size=size, before=3, after=3, align=WD_ALIGN_PARAGRAPH.CENTER)
        for text, kind in parts:
            r = para.add_run(text)
            set_run(r, size)
            if kind == 1:
                r.font.subscript = True
            elif kind == 2:
                r.font.superscript = True
        return para


def three_line_table(cell, caption, header, rows, widths):
    """三线表：表题作为首行（无框线）一并放在表内，避免表题与表分页。"""
    n_row = len(rows) + 2
    t = cell.add_table(rows=n_row, cols=len(header))
    t.autofit = False
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = t._tbl.tblPr

    old = tblPr.find(qn("w:tblBorders"))
    if old is not None:
        tblPr.remove(old)
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + edge)
        e.set(qn("w:val"), "nil")
        b.append(e)
    tblPr.insert_element_before(b, "w:shd", "w:tblLayout", "w:tblCellMar",
                                "w:tblLook", "w:tblCaption", "w:tblDescription")

    grid = t._tbl.find(qn("w:tblGrid"))
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w * 567)))
    for row in t.rows:
        for c, w in zip(row.cells, widths):
            c.width = Cm(w)

    def cell_border(c, edges):
        tcPr = c._tc.get_or_add_tcPr()
        tb = OxmlElement("w:tcBorders")
        for edge, sz in edges:
            e = OxmlElement("w:" + edge)
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), str(sz))
            e.set(qn("w:space"), "0")
            e.set(qn("w:color"), "000000")
            tb.append(e)
        tcPr.insert_element_before(tb, "w:shd", "w:noWrap", "w:tcMar",
                                   "w:textDirection", "w:tcFitText",
                                   "w:vAlign", "w:hideMark")

    # 第一行：表题（跨列）
    title_row = t.rows[0]
    merged = title_row.cells[0].merge(title_row.cells[-1])
    p = merged.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(4)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.0
    pf.first_line_indent = Pt(0)
    pf.keep_with_next = True      # 表题行与表头同页
    set_run(p.add_run(caption), 10.5)

    for i, texts in enumerate([header] + rows):
        ri = i + 1
        for j, txt in enumerate(texts):
            c = t.cell(ri, j)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf = p.paragraph_format
            pf.space_before = Pt(1)
            pf.space_after = Pt(1)
            pf.line_spacing = 1.0
            pf.first_line_indent = Pt(0)
            if ri < len(t.rows) - 1:
                pf.keep_with_next = True     # 整张表不跨页
            set_run(p.add_run(str(txt)), 10.5)
            if i == 0:
                cell_border(c, [("top", 12), ("bottom", 8)])
            elif i == len(rows):
                cell_border(c, [("bottom", 12)])
    return t


def fill_info(table, rep):
    vals = {
        (0, 1): ("数字化测量技术", 14),
        (1, 1): (rep["title"], 11),
        (2, 1): (rep["nature"], 14),
        (3, 1): ("东1-710", 14),
        (4, 1): (rep["date"], 14),
        (5, 1): (rep["env"], 12),
    }
    for (r, c), (text, size) in vals.items():
        cell = table.rows[r].cells[c]
        p = cell.paragraphs[0]
        for run in list(p.runs):
            run._element.getparent().remove(run._element)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_run(p.add_run(text), size)


def build(rep, out_path):
    doc = docx.Document(TPL)
    table = doc.tables[0]
    fill_info(table, rep)

    cell = table.rows[6].cells[0]
    for p in list(cell.paragraphs)[1:]:
        p._p.getparent().remove(p._p)

    b = Body(cell, doc)

    for blk in rep["blocks"]:
        kind = blk[0]
        if kind == "h1":
            if len(blk) > 2 and blk[2] == "brk":
                from docx.enum.text import WD_BREAK
                brk = b.p(size=1, before=0, after=0, line=1.0)
                brk.add_run().add_break(WD_BREAK.PAGE)
            para = b.text(blk[1], size=12, bold=True, before=10, after=4)
        elif kind == "h2":
            b.text(blk[1], size=12, bold=True, before=6, after=2)
        elif kind in ("p", "li"):
            b.text(blk[1], size=12, indent_chars=2, after=2)
        elif kind == "formula":
            b.formula(blk[1])
        elif kind == "fig":
            name, width, caption = blk[1], blk[2], blk[3]
            p = b.p(size=12, before=6, after=2, line=1.0,
                    align=WD_ALIGN_PARAGRAPH.CENTER, keep_next=True)
            svg = os.path.join(FIGS, name + ".svg")
            png = os.path.join(FIGS, name + ".png")
            if os.path.exists(svg):
                add_svg_picture(doc, p, svg, png, width)
            else:
                p.add_run().add_picture(png, width=Cm(width))
            b.text(caption, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER,
                   before=0, after=8, line=1.0)
        elif kind == "tbl":
            cap, header, rows, widths = blk[1], blk[2], blk[3], blk[4]
            three_line_table(cell, cap, header, rows, widths)

    doc.save(out_path)
    patch_svg_content_type(out_path)
    return out_path


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    for rep in REPORTS:
        tag = rep["title"].split("  ")[0]
        out = os.path.join(OUTDIR, "数字化测量技术-%s-杜城.docx" % tag)
        build(rep, out)
        print("ok", os.path.basename(out), os.path.getsize(out) // 1024, "KB")
