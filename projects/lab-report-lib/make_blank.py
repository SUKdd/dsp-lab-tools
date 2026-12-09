# -*- coding: utf-8 -*-
"""按官方模板生成 7 份可打印的实验报告（表头填好，正文留空）。"""
import os, shutil
import docx
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

SRC = r"C:\labtmp\tpl.docx"
TMP = r"C:\labtmp\out"
KAI = "楷体"

LABS = [
    ("实验一", "Linux 操作系统入门", "10.8", "验证"),
    ("实验二", "Linux 系统管理", "10.15", "验证"),
    ("实验三", "Linux 环境下实用工具软件的使用", "10.22", "验证"),
    ("实验四", "Linux 环境下C/C++编程", "10.29", "验证"),
    ("实验五", "shell 编程（一）", "11.5", "设计"),
    ("实验六", "shell 编程（二）", "11.12", "设计"),
    ("实验七", "FTP 服务器配置", "11.19", "验证"),
]

FIXED = {
    "course": "Linux 操作系统",
    "name": "杜城",
    "dept": "电子信息工程",
    "sid": "240412240",
    "place": "603",
    "group_n": "2",
    "group": "第  1  组",
    "env": "Lenovo 台式机 Core i2 Duo",
    "year": [" 26 ", " 27 ", " 1 "],
}


def set_cell(cell, text):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.font.name = KAI
    r.font.size = Pt(11)
    r._element.rPr.rFonts.set(qn("w:eastAsia"), KAI)
    return p


def fill_year(doc):
    runs = doc.paragraphs[1].runs
    for idx, val in zip([1, 6, 13], FIXED["year"]):
        runs[idx].text = val


def build(spec):
    tag, item, date, nature = spec
    doc = docx.Document(SRC)
    fill_year(doc)
    t = doc.tables[0]
    rows = t.rows
    set_cell(rows[0].cells[1], FIXED["course"])
    set_cell(rows[0].cells[3], FIXED["name"])
    set_cell(rows[1].cells[1], item)
    set_cell(rows[1].cells[3], FIXED["dept"])
    set_cell(rows[2].cells[1], nature)
    set_cell(rows[2].cells[3], FIXED["sid"])
    set_cell(rows[3].cells[1], FIXED["place"])
    set_cell(rows[3].cells[3], FIXED["group_n"])
    set_cell(rows[3].cells[4], FIXED["group"])
    set_cell(rows[4].cells[1], date)
    set_cell(rows[5].cells[1], FIXED["env"])
    out = os.path.join(TMP, f"240412240杜城 {tag}.docx")
    doc.save(out)
    return out


if __name__ == "__main__":
    os.makedirs(TMP, exist_ok=True)
    paths = [build(s) for s in LABS]
    print("\n".join(paths))
