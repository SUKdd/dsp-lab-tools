# -*- coding: utf-8 -*-
"""Final builder: four digital-measurement experiment reports from template.

For each report:
  1. copy template 实验报告模板_杜城_240412240.docx
  2. fill cover table value cells
  3. insert exactly six headings + verbatim old body between spacer p and w:sectPr
  4. embed circuit drawing (SVG + PNG fallback via python-docx Part route, proven)
  5. embed raster instrument screenshots
  6. save to digi_meas\\final\\<old-style name>.docx and verify
"""
import sys, os, zipfile, json
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from docx import Document
from docx.oxml import parse_xml
from docx.oxml.ns import qn
from docx.opc.part import Part
from docx.opc.packuri import PackURI
from docx.opc.constants import RELATIONSHIP_TYPE as RT

WS = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace"
TPL = os.path.join(WS, "实验报告模板", "实验报告模板_杜城_240412240.docx")
FIN = os.path.join(WS, "digi_meas", "final")
MEDIA = os.path.join(WS, "_digi_media")
DATA = json.load(open(os.path.join(WS, "_digi_rebuild", "old_docs.json"), encoding="utf-8"))

# ---------------------------------------------------------------- xml helpers
NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" '
      'xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main"')

def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

RPR = ('<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
       'w:eastAsia="宋体"/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>')

def text_para(text, kind):
    """kind: h=heading, b=body, c=caption, s=spacer"""
    if kind == "h":
        ppr = '<w:pPr><w:spacing w:before="240" w:after="0"/>' + RPR + '</w:pPr>'
    elif kind == "b":
        ppr = ('<w:pPr><w:spacing w:before="0" w:after="0"/>'
               '<w:ind w:firstLineChars="200" w:firstLine="482"/>'
               '<w:jc w:val="both"/>' + RPR + '</w:pPr>')
    elif kind == "c":
        ppr = ('<w:pPr><w:spacing w:before="0" w:after="0"/>'
               '<w:jc w:val="center"/>' + RPR + '</w:pPr>')
    else:  # spacer
        ppr = ('<w:pPr><w:spacing w:before="0" w:after="0"/>'
               '<w:jc w:val="center"/>' + RPR + '</w:pPr>')
    if kind == "s":
        body = ""
    else:
        body = '<w:r>' + RPR + '<w:t xml:space="preserve">%s</w:t></w:r>' % esc(text)
    return (u'<w:p %s>%s%s</w:p>' % (NS, ppr, body)).encode("utf-8")

def img_para(svg_media, png_media, r_svg, r_png, w_cm, h_cm, docpr_id, name,
             has_svg=True):
    docpr_id = int(docpr_id)
    W = int(round(914400 / 2.54 * float(w_cm)))
    H = int(round(914400 / 2.54 * float(h_cm)))
    if has_svg:
        blip = ('<a:blip r:embed="%s"><a:extLst><a:ext uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}">'
                '<asvg:svgBlip r:embed="%s"/></a:ext></a:extLst></a:blip>' % (r_png, r_svg))
    else:
        blip = '<a:blip r:embed="%s"/>' % r_png
    xml = ((u'<w:p %s><w:pPr><w:spacing w:before="0" w:after="0"/><w:jc w:val="center"/>'
            + RPR + u'</w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" '
            u'distR="0"><wp:extent cx="%d" cy="%d"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
            u'<wp:docPr id="%d" name="%s"/><wp:cNvGraphicFramePr><a:graphicFrameLocks '
            u'noChangeAspect="1"/></wp:cNvGraphicFramePr><a:graphic><a:graphicData '
            u'uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic>'
            u'<pic:nvPicPr><pic:cNvPr id="%d" name="%s"/><pic:cNvPicPr/></pic:nvPicPr>'
            u'<pic:blipFill>%s<a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            u'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            u'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
            u'</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')
           % (NS, int(W), int(H), int(docpr_id), str(name).replace(" ", "_"),
              int(docpr_id) + 1, str(name).replace(" ", "_"), blip, int(W), int(H)))
    return xml.encode("utf-8")

# ---------------------------------------------------------------- report data
REPORTS = [
    dict(
        out="数字化测量技术-实验一-BCD七段显示译码器(4511BD)驱动电路-杜城.docx",
        key="数字化测量技术-实验一-BCD七段显示译码器(4511BD)驱动电路-杜城.docx",
        project="实验一  BCD—七段显示译码器（4511BD）驱动电路",
        svg="fig1_circuit.svg", png="fig1_circuit_png-01.png",
        circuit_caption="图1  4511BD BCD—七段显示译码器译码显示电路",
        circuit_idx=None,  # auto: spacer before '图1' caption
        shots=[],  # (after_body_idx, png_file, caption)
        conclusion=("本实验搭建并测试了以 4511BD 为核心的 BCD—七段显示译码驱动电路。"
                    "结果表明，输入 BCD 码 0000~1001 时数码管能依次正确显示 0~9，"
                    "输出段组合与真值表完全一致，验证了 4511BD 的译码-驱动功能，达到了实验目的。"),
    ),
    dict(
        out="数字化测量技术-实验二-NE555占空比可调矩形波发生器-杜城.docx",
        key="数字化测量技术-实验二-NE555占空比可调矩形波发生器-杜城.docx",
        project="实验二  NE555 占空比可调矩形波发生器",
        svg="fig2_circuit.svg", png="fig2_circuit_png-01.png",
        circuit_caption="图1  NE555 占空比可调多谐振荡器仿真电路（Multisim：555 定时器、D3/D4 1N4002、RP 电位器、XSC1 示波器）",
        circuit_idx=None,
        shots=[
            (13, "instr_555.png", "图2  NE555 施密特触发器输入/输出实测波形（Multisim 截图）"),
            (22, "instr_pwm.png", "图3  NE555 占空比可调多谐振荡器输出实测波形（Multisim 截图）"),
        ],
        conclusion=("本实验验证了 NE555 施密特触发器与占空比可调多谐振荡器的工作原理。"
                    "实测翻转阈值、回差电压与理论值（VT+=8V、VT-=4V、ΔVT=4V）相符；"
                    "多谐振荡器在频率基本不变的条件下实现了 10%~90% 的占空比连续调节，实验数据与理论计算一致。"),
    ),
    dict(
        out="数字化测量技术-实验三-直流稳压电路实验(LM317)-杜城.docx",
        key="数字化测量技术-实验三-直流稳压电路实验(LM317)-杜城.docx",
        project="实验三  直流稳压电路实验（LM317 可调稳压电源）",
        svg="fig3_circuit.svg", png="fig3_circuit_png-01.png",
        circuit_caption="图1  LM317 可调直流稳压电源仿真电路（Multisim：U1=LM317H、整流滤波、2200µF 电容、输出调节）",
        circuit_idx=None,
        shots=[
            (16, "instr_lm317.png", "图2  LM317 输出纹波实测波形（Multisim 截图）"),
        ],
        conclusion=("本实验完成了 LM317 可调直流稳压电源的仿真搭建与性能测量。"
                    "输出电压在 1.25~29.66V 之间连续可调，纹波、电压调整率、负载调整率与效率"
                    "均符合线性稳压电路的特性与指标要求，实验结果与理论分析吻合。"),
    ),
    dict(
        out="数字化测量技术-实验四-锁相环应用电路实验-杜城.docx",
        key="数字化测量技术-实验四-锁相环应用电路实验-杜城.docx",
        project="实验四  锁相环应用电路实验（检相器与锁相环）",
        svg="fig4_circuit.svg", png="fig4_circuit_png-1.png",
        circuit_caption="图1  锁相环闭环仿真模型（模拟乘法器鉴相器 A1 + 环路滤波器 R1、C1）",
        circuit_idx=None,
        shots=[
            (14, "instr_相位.png", "图2  锁相环锁定时输入信号与 VCO 输出波形（Multisim 截图）"),
            (18, "instr_相位2.png", "图3  锁相环鉴频解调输出波形（Multisim 截图）"),
        ],
        conclusion=("本实验验证了锁相环的锁定、调频与鉴频功能。锁定时 VCO 输出频率与输入一致且相位稳定；"
                    "调频时输出频率随调制信号同步变化、频偏随调制幅度增大；"
                    "鉴频时能恢复出原调制信号，符合锁相环工作原理与参数设计规律。"),
    ),
]

CIRCUIT_W, CIRCUIT_H = 15.5, 11.0   # cm
SHOT_W = 12.0                      # cm; height derived from 1241x1754 aspect
SHOT_ASPECT = 1754 / 1241.0

# ---------------------------------------------------------------- build
os.makedirs(FIN, exist_ok=True)

for rep in REPORTS:
    out_path = os.path.join(FIN, rep["out"])
    paras = DATA[rep["key"]]["paragraphs"]
    body = paras[5:]  # drop the 5 cover lines (index 0..4); body starts at 一、实验目的
    # locate circuit spacer: first '' whose next para starts with '图1'
    circ_idx = None
    for i, p in enumerate(body):
        if p.strip() == "" and i + 1 < len(body) and body[i + 1].startswith("图1"):
            circ_idx = i
            break
    rep["circuit_idx"] = circ_idx

    doc = Document(TPL)

    # ---- cover fill (row.cells col index 1: value cells)
    tbl = doc.tables[0]
    fills = {
        0: "数字化测量技术",      # 实验课程
        1: rep["project"],        # 实验项目（实验名称）
        2: "验证性",              # 实验性质
        3: "东1-710",             # 实验地点
        4: "2026年11月",          # 实验日期
        5: "常规实验环境（Multisim 仿真）",  # 环境参数
    }
    for ridx, val in fills.items():
        cell = tbl.rows[ridx].cells[1]
        # clear existing paragraphs, keep first one
        for p in cell.paragraphs[1:]:
            p._p.getparent().remove(p._p)
        p0 = cell.paragraphs[0]
        for r in list(p0.runs):
            r._r.getparent().remove(r._r)
        p0.add_run(val)

    # ---- media parts
    svg_f = os.path.join(MEDIA, rep["svg"])
    png_f = os.path.join(MEDIA, rep["png"])
    svg_bytes = open(svg_f, "rb").read()
    png_bytes = open(png_f, "rb").read()
    svg_name = rep["svg"]
    png_name = rep["png"]
    svg_part = Part(PackURI("/word/media/" + svg_name), "image/svg+xml", svg_bytes, doc.part.package)
    r_svg = doc.part.relate_to(svg_part, RT.IMAGE)
    png_part = Part(PackURI("/word/media/" + png_name), "image/png", png_bytes, doc.part.package)
    r_png = doc.part.relate_to(png_part, RT.IMAGE)

    shot_parts = []
    for after_idx, pngfile, cap in rep["shots"]:
        pb = open(os.path.join(MEDIA, pngfile), "rb").read()
        media = "%s_shot%d.png" % (rep["svg"].replace(".svg", ""), len(shot_parts) + 1)
        part = Part(PackURI("/word/media/" + media), "image/png", pb, doc.part.package)
        rid = doc.part.relate_to(part, RT.IMAGE)
        shot_parts.append((after_idx, rid, cap))

    # ---- assemble paragraph XML (order preserved)
    img_counter = {"n": 9000}  # docPr id; cNvPr id = n+1
    elems = []  # list of ("text", txt, kind) or ("img", dict)
    for i, p in enumerate(body):
        txt = p
        if txt == "一、实验目的" or txt == "二、实验仪器仪表" or \
           txt == "三、实验原理" or txt == "四、实验数据与结果分析" or \
           txt == "五、实验思考题":
            elems.append(("text", txt, "h"))
        elif txt.strip() == "":
            if i == circ_idx:
                # spacer, image, spacer, caption (circuit figure)
                elems.append(("text", "", "s"))
                elems.append(("img", dict(svg=svg_name, png=png_name, rs=r_svg,
                                          rp=r_png, w=CIRCUIT_W, h=CIRCUIT_H,
                                          did=img_counter["n"])))
                img_counter["n"] += 2
                elems.append(("text", "", "s"))
                elems.append(("text", rep["circuit_caption"], "c"))
            else:
                elems.append(("text", "", "s"))
        elif txt.startswith("图1"):
            pass  # handled with circuit above
        else:
            # body: note that 结果分析： / （1）... rows stay plain body
            elems.append(("text", txt, "b"))
            for after_idx, rid, cap in rep["shots"]:
                if after_idx == i:
                    elems.append(("img", dict(svg=None, png=None, rs=None,
                                              rp=rid, w=SHOT_W,
                                              h=SHOT_W * SHOT_ASPECT,
                                              did=img_counter["n"])))
                    img_counter["n"] += 2
                    elems.append(("text", "", "s"))
                    elems.append(("text", cap, "c"))
    # sixth heading + conclusion
    elems.append(("text", "六、实验结论", "h"))
    elems.append(("text", rep["conclusion"], "b"))

    # ---- insert before w:sectPr
    sectPr = doc.element.body.find(qn('w:sectPr'))
    for el in elems:
        if el[0] == "text":
            p_el = parse_xml(text_para(el[1], el[2]))
        else:
            d = el[1]
            p_el = parse_xml(img_para(d["svg"], d["png"], d["rs"], d["rp"],
                                      d["w"], d["h"], d["did"], "Fig",
                                      has_svg=(d["svg"] is not None)))
        sectPr.addprevious(p_el)

    doc.save(out_path)
    print("== saved:", out_path, os.path.getsize(out_path), "bytes")

    # ---- verification
    z = zipfile.ZipFile(out_path)
    names = z.namelist()
    c = Counter(names)
    dups = [k for k, v in c.items() if v > 1]
    ddoc = z.read("word/document.xml").decode("utf-8")
    ct = z.read("[Content_Types].xml").decode("utf-8")
    rels = z.read("word/_rels/document.xml.rels").decode("utf-8")
    print("   svgBlip:", "asvg:svgBlip" in ddoc,
          "| svg rel:", ('Id="%s"' % r_svg) in rels and svg_name in rels,
          "| png rel:", ('Id="%s"' % r_png) in rels and png_name in rels)
    print("   svg CT:", "image/svg+xml" in ct, "| dups:", dups)
    # reopen check
    d2 = Document(out_path)
    body_texts = [pp.text for pp in d2.paragraphs]
    headings = [t for t in body_texts if t and t.strip() in
                ("一、实验目的", "二、实验仪器仪表", "三、实验原理",
                 "四、实验数据与结果分析", "五、实验思考题", "六、实验结论")]
    print("   headings found (6 expected):", len(headings), headings)
    n_img = sum(1 for pp in d2.paragraphs if "w:drawing" in pp._p.xml)
    print("   image paragraphs:", n_img)
    z.close()

print("ALL DONE")