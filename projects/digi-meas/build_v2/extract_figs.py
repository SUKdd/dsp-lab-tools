# -*- coding: utf-8 -*-
"""从用户导出的 PDF 中裁剪矢量图并转成 SVG + PNG。

Multisim 打印的 A4 图纸：外框 21.6pt，内框 36pt，图框与刻度尺之间的内容一律不要。
做法：栅格化 -> 只看内框以内的墨迹 -> 求包围盒 -> 用该包围盒 clip 原页面出 SVG/PNG。
"""
import os, re
import numpy as np
import fitz

SRC = r"I:/数字化测量"
OUT = r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/digi_meas/build_v2/figs"
os.makedirs(OUT, exist_ok=True)

CIRCUITS = ["555电路", "pwm电路", "lm317电路", "相位2电路", "数码管"]
# 示波器符号被页面右边缘切断的，单独收窄右边界
XMAX_FIX = {"lm317电路": 798}


def ink_bbox(page, dpi=300):
    pix = page.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    sc = dpi / 72.0
    ink = a < 205
    W, H = page.rect.width, page.rect.height
    x0, y0 = int(37 * sc), int(37 * sc)
    x1, y1 = int((W - 22 - 15) * sc), int((H - 22 - 15) * sc)
    if page.number in (0,) and page.parent.name.endswith("lm317电路.pdf"):
        x1 = int(XMAX_FIX["lm317电路"] * sc)
    sub = ink[y0:y1, x0:x1]
    ys, xs = np.where(sub)
    bb = fitz.Rect((xs.min() + x0) / sc, (ys.min() + y0) / sc,
                   (xs.max() + x0 + 1) / sc, (ys.max() + y0 + 1) / sc)
    return fitz.Rect(bb.x0 - 5, bb.y0 - 5, bb.x1 + 5, bb.y1 + 5) & fitz.Rect(0, 0, W, H)


def do_circuit(name):
    path = os.path.join(SRC, name + ".pdf")
    src = fitz.open(path)
    bb = ink_bbox(src[0])
    out = fitz.open()
    pg = out.new_page(width=bb.width, height=bb.height)
    pg.show_pdf_page(pg.rect, src, 0, clip=bb)
    svg = pg.get_svg_image(text_as_path=True)
    with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    pg.get_pixmap(dpi=400).save(os.path.join(OUT, name + ".png"))
    print("%-8s bbox=%s  %.1fx%.1fmm  svg=%.0fKB  <image>=%d"
          % (name, [round(v, 1) for v in bb], bb.width / 72 * 25.4, bb.height / 72 * 25.4,
             os.path.getsize(os.path.join(OUT, name + ".svg")) / 1024,
             len(re.findall(r"<image", svg))))


def do_scope(name):
    path = os.path.join(SRC, name + ".pdf")
    page = fitz.open(path)[0]
    info = page.get_image_info()
    x0 = min(i["bbox"][0] for i in info)
    y0 = min(i["bbox"][1] for i in info)
    x1 = max(i["bbox"][2] for i in info if i["bbox"][2] - i["bbox"][0] > 30)
    r = fitz.Rect(max(x0, 1.5), y0, x1, 244)
    pix = page.get_pixmap(dpi=336, clip=r)
    pix.save(os.path.join(OUT, name + ".png"))
    print("%-8s rect=%s  %.1fx%.1fmm  png=%dx%d"
          % (name, [round(v, 1) for v in r], r.width / 72 * 25.4, r.height / 72 * 25.4,
             pix.width, pix.height))


if __name__ == "__main__":
    for c in CIRCUITS:
        do_circuit(c)
    for s in ["555", "pwm", "lm317", "相位"]:
        do_scope(s)
