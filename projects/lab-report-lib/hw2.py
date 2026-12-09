# -*- coding: utf-8 -*-
"""逐字变形的手写渲染原型：每个字独立缩放/旋转/漂移，笔画不重合。"""
import re, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

INK = (26, 30, 44)
CJK_RE = re.compile(r"[\u2e80-\u9fff\u3000-\u303f\uff00-\uffef]")
_fc = {}


def font(path, size):
    key = (path, int(size))
    if key not in _fc:
        _fc[key] = ImageFont.truetype(path, max(8, int(size)))
    return _fc[key]


def render_hand(draw_img, x, y, text, fpath, size, rng, alpha=238,
                slant=0.055, wander=False, cjk_only_font=True):
    """把 text 逐字画到 RGBA 图 draw_img 上，返回结束 x。"""
    base_y = y
    for ch in text:
        if ch == " ":
            x += size * 0.32
            continue
        is_cjk = bool(CJK_RE.match(ch))
        fs = int(size * rng.uniform(0.94, 1.06))
        f = font(fpath, fs)

        # 单字图块（留足旋转余量）
        pad = int(fs * 0.55)
        w = int(f.getlength(ch)) + 2 * pad
        h = int(fs * 2.0)
        tile = Image.new("RGBA", (max(w, 8), h), (0, 0, 0, 0))
        d = ImageDraw.Draw(tile)
        d.text((pad, h * 0.74), ch, font=f, fill=INK + (int(alpha * rng.uniform(0.9, 1.0)),), anchor="ls")

        # 逐字倾斜（模拟运笔角度）
        k = slant + rng.uniform(-0.025, 0.025)
        tile = tile.transform((int(tile.width + k * h), h), Image.AFFINE,
                              (1, -k, k * h, 0, 1, 0), resample=Image.BICUBIC)
        ang = rng.uniform(-2.4, 2.4)
        tile = tile.rotate(ang, resample=Image.BICUBIC, expand=True)

        dy = 0.0
        if wander:
            dy += 2.2 * __import__("math").sin(x / 170.0) + 1.4 * __import__("math").sin(x / 61.0 + 1.7)
        dy += rng.uniform(-0.035, 0.035) * size

        draw_img.alpha_composite(tile, (max(0, int(x - pad)), max(0, int(base_y + dy - h * 0.74))))
        x += f.getlength(ch) * rng.uniform(0.97, 1.04) + rng.uniform(-0.006, 0.01) * size
    return x


def line(img, x, y, text, fpath, size, rng, **kw):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    render_hand(lay, x, y, text, fpath, size, rng, **kw)
    lay = lay.filter(ImageFilter.GaussianBlur(0.45))
    img.alpha_composite(lay)
