# -*- coding: utf-8 -*-
"""图纸内框范围内的墨迹包围盒（pt）。图框外沿 21.6pt、刻度尺到 36pt，故从 40pt 起扫。"""
import numpy as np
import fitz

LIMITS = {  # 该页图纸内框右下角（个别图纸不是整幅 A4）
    "相位2电路": (728, 547),
}
DEFAULT_LIMIT = (810, 558)


def ink_bbox(page, name, dpi=300, th=230, pad=4):
    pix = page.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    sc = dpi / 72.0
    x1l, y1l = LIMITS.get(name, DEFAULT_LIMIT)
    x0, y0 = 40, 40
    sub = (a < th)[int(y0 * sc):int(y1l * sc), int(x0 * sc):int(x1l * sc)]
    ys, xs = np.where(sub)
    return fitz.Rect(x0 + xs.min() / sc - pad, y0 + ys.min() / sc - pad,
                     x0 + (xs.max() + 1) / sc + pad, y0 + (ys.max() + 1) / sc + pad)
