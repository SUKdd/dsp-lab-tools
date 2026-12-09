# -*- coding: utf-8 -*-
"""给每张图底部补白：Word 行内图片会吃掉底部几个 pt，补白用于吸收。"""
import os
import re
from PIL import Image

FIGS = r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/digi_meas/build_v2/figs"
PAD_PT = 14


def pad_svg(path, pad=PAD_PT):
    s = open(path, encoding="utf-8").read()
    head = re.search(r"<svg[^>]*>", s).group(0)
    m_w = re.search(r'\bwidth="([\d.]+)"', head)
    m_h = re.search(r'\bheight="([\d.]+)"', head)
    m_vb = re.search(r'viewBox="([-\d.]+) ([\d.]+) ([\d.]+) ([\d.]+)"', head)
    w = float(m_w.group(1))
    h = float(m_h.group(1))
    x0, y0, vw, vh = map(float, m_vb.groups())
    new_head = head
    new_head = new_head.replace('height="%s"' % m_h.group(1), 'height="%g"' % (h + pad))
    new_head = new_head.replace(m_vb.group(0),
                                'viewBox="%g %g %g %g"' % (x0, y0, vw, vh + pad))
    rect = ('<rect x="%g" y="%g" width="%g" height="%g" fill="#ffffff"/>'
            % (x0, y0 + vh, vw, pad + 1))
    s = s.replace(head, new_head, 1)
    s = s.replace("</svg>", rect + "</svg>")
    open(path, "w", encoding="utf-8").write(s)
    return h, pad


def pad_png(path, h0, pad):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    rows = int(round(h * pad / h0))
    out = Image.new("RGB", (w, h + rows), "white")
    out.paste(im, (0, 0))
    out.save(path, dpi=(400, 400))
    return rows


if __name__ == "__main__":
    for name in ["555电路", "pwm电路", "lm317电路", "相位2电路", "数码管"]:
        svg = os.path.join(FIGS, name + ".svg")
        png = os.path.join(FIGS, name + ".png")
        h0, pad = pad_svg(svg)
        pad_png(png, h0, pad)
        print("padded", name, "svg h %d -> %d" % (h0, h0 + pad))
    for name in ["555", "pwm", "lm317", "相位"]:
        png = os.path.join(FIGS, name + ".png")
        im = Image.open(png)
        w, h = im.size
        rows = int(round(h * PAD_PT / (h * 72 / (216.5 * 336 / 72))))
        # 直接用像素比例：源 216.5pt / 336dpi -> 每 pt 4.667 px
        rows = int(round(PAD_PT * 336 / 72))
        out = Image.new("RGB", (w, h + rows), "white")
        out.paste(im.convert("RGB"), (0, 0))
        out.save(png, dpi=(336, 336))
        print("padded", name, "png", (w, h), "->", (w, h + rows))
