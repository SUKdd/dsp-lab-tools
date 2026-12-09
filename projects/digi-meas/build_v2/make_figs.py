# -*- coding: utf-8 -*-
"""一次性生成全部插图：电路图出 SVG（viewBox 裁切）+ PNG，示波器出 PNG，底部统一补白。"""
import os
import re
from PIL import Image
import fitz

SRC = r"I:/数字化测量"
OUT = r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/digi_meas/build_v2/figs"
PAD = 14  # pt，吸收 Word 行内图片底部的裁切

RECTS = {
    "555电路":   (245, 95, 625, 375),
    "pwm电路":   (125, 38, 597, 352),
    "lm317电路": (185, 55, 820, 300),
    "相位2电路": (44, 84, 526, 497),
    "数码管":    (45, 40, 762, 561),
}
SCOPES = ["555", "pwm", "lm317", "相位"]


def crop_svg(page, bb):
    s = page.get_svg_image(text_as_path=True)
    head = re.search(r"<svg[^>]*>", s).group(0)
    head2 = re.sub(r'\bwidth="[^"]*"', 'width="%g"' % bb.width, head)
    head2 = re.sub(r'\bheight="[^"]*"', 'height="%g"' % bb.height, head2)
    head2 = re.sub(r'viewBox="[^"]*"',
                   'viewBox="%g %g %g %g"' % (bb.x0, bb.y0, bb.width, bb.height), head2)
    return s.replace(head, head2, 1)


def pad_svg(s, pad=PAD):
    head = re.search(r"<svg[^>]*>", s).group(0)
    m_h = re.search(r'\bheight="([\d.]+)"', head)
    m_vb = re.search(r'viewBox="([-\d.]+) ([\d.]+) ([\d.]+) ([\d.]+)"', head)
    x0, y0, vw, vh = map(float, m_vb.groups())
    head2 = head.replace('height="%s"' % m_h.group(1),
                         'height="%g"' % (float(m_h.group(1)) + pad))
    head2 = head2.replace(m_vb.group(0), 'viewBox="%g %g %g %g"' % (x0, y0, vw, vh + pad))
    rect = ('<rect x="%g" y="%g" width="%g" height="%g" fill="#ffffff"/>'
            % (x0, y0 + vh, vw, pad + 1))
    return s.replace(head, head2, 1).replace("</svg>", rect + "</svg>")


def pad_png(path, pad_pt, dpi):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    rows = int(round(pad_pt * dpi / 72.0))
    out = Image.new("RGB", (w, h + rows), "white")
    out.paste(im, (0, 0))
    out.save(path, dpi=(dpi, dpi))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, rect in RECTS.items():
        bb = fitz.Rect(*rect)
        page = fitz.open(os.path.join(SRC, name + ".pdf"))[0]
        svg = pad_svg(crop_svg(page, bb))
        open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write(svg)
        png = os.path.join(OUT, name + ".png")
        page.get_pixmap(dpi=400, clip=bb).save(png)
        pad_png(png, PAD, 400)
        print("%-8s %.1fx%.1fmm svg=%dKB" % (name, bb.width / 72 * 25.4,
                                             (bb.height + PAD) / 72 * 25.4,
                                             os.path.getsize(os.path.join(OUT, name + ".svg")) / 1024))

    for name in SCOPES:
        page = fitz.open(os.path.join(SRC, name + ".pdf"))[0]
        info = page.get_image_info()
        x0 = min(i["bbox"][0] for i in info)
        y0 = min(i["bbox"][1] for i in info)
        x1 = max(i["bbox"][2] for i in info if i["bbox"][2] - i["bbox"][0] > 30)
        bb = fitz.Rect(max(x0, 1.5), y0, x1, 244)
        if name == "lm317":          # 直流电平只有一条直线，纵向收窄到 5 格
            bb = fitz.Rect(max(x0, 1.5), 44, x1, 176)
        png = os.path.join(OUT, name + ".png")
        page.get_pixmap(dpi=336, clip=bb).save(png)
        pad_png(png, PAD, 336)
        print("%-8s %.1fx%.1fmm png=%s" % (name, bb.width / 72 * 25.4,
                                           (bb.height + PAD) / 72 * 25.4,
                                           Image.open(png).size))


if __name__ == "__main__":
    main()
