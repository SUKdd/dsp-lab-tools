# -*- coding: utf-8 -*-
"""手写实验报告生成器 v2：逐字变形（缩放/旋转/倾斜/游走），单一手写字体。"""
import io, os, math, random, re
import fitz
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

TPL_PDF = r"C:\labtmp\tpl.pdf"
OUT = r"E:\10月份实验报告填写\实验报告_手写版"
DPI = 300
K = DPI / 72.0
PT = lambda v: v * K

HAND = r"C:\labtmp\fonts\ZhiMangXing.ttf"   # 志莽行书（Google Fonts, OFL）
INK = (28, 30, 43)
CELL_SIZE = 66
CJK_RE = re.compile(r"[\u2e80-\u9fff\u3000-\u303f\uff00-\uffef]")

_fc = {}


def font(size):
    key = (HAND, int(size))
    if key not in _fc:
        _fc[key] = ImageFont.truetype(HAND, max(8, int(size)))
    return _fc[key]


def render_text(img, x, y, text, size, rng, alpha=243, bold=0.0, wander_phase=None):
    """逐字渲染，返回结束 x。每个字独立缩放、旋转、倾斜、上下浮动。"""
    ph1 = rng.uniform(0, 6.28) if wander_phase is None else wander_phase
    ph2 = rng.uniform(0, 6.28)
    for ch in text:
        if ch == " ":
            x += size * 0.30 * rng.uniform(0.85, 1.15)
            continue
        fs = int(size * rng.uniform(0.93, 1.07))
        f = font(fs)
        adv = f.getlength(ch)
        h = int(fs * 2.1)
        pad = int(fs * 0.6)
        tile = Image.new("RGBA", (max(int(adv) + 2 * pad, 8), h), (0, 0, 0, 0))
        d = ImageDraw.Draw(tile)
        d.text((pad, h * 0.75), ch, font=f, fill=INK + (int(alpha * rng.uniform(0.88, 1.0)),), anchor="ls")

        # 笔画加粗（模拟钢笔/中性笔的着墨）
        if bold > 0:
            from PIL import ImageFilter as IF
            a = tile.split()[3].filter(IF.MaxFilter(3))
            tile.putalpha(a.point(lambda v: min(255, int(v * (1 + bold * 0.55)))))

        # 逐字倾斜：同一个人写每个字的角度都在变
        k = rng.uniform(0.035, 0.085)
        tile = tile.transform((int(tile.width + k * h), h), Image.AFFINE,
                              (1, -k, k * h, 0, 1, 0), resample=Image.BICUBIC)
        tile = tile.rotate(rng.uniform(-3.2, 3.2), resample=Image.BICUBIC, expand=True)

        dy = 2.6 * math.sin(x / 150.0 + ph1) + 1.5 * math.sin(x / 47.0 + ph2)
        dy += rng.uniform(-0.025, 0.025) * size
        img.alpha_composite(tile, (max(0, int(x - pad)), max(0, int(y + dy - h * 0.75))))
        x += adv * rng.uniform(1.02, 1.07) + rng.uniform(-0.004, 0.01) * size
    return x


def hand_line(img, x, y, text, size, rng, **kw):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    render_text(lay, x, y, text, size, rng, **kw)
    lay = lay.filter(ImageFilter.GaussianBlur(0.35))
    img.alpha_composite(lay)


def scanify(im):
    """扫描/拍照质感：轻度旋转、光照不均、噪点。"""
    import numpy as np
    ang = 0.22
    im = im.rotate(ang, resample=Image.BICUBIC, fillcolor=(252, 252, 251))
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    yy = np.linspace(-1, 1, h)[:, None]
    xx = np.linspace(-1, 1, w)[None, :]
    a = a * (1.0 - 0.018 * (xx ** 2 * 0.55 + yy ** 2 * 0.45))[:, :, None]
    a = a * np.array([0.999, 0.999, 0.995], dtype=np.float32)
    rng = np.random.default_rng(11)
    a = a + rng.normal(0, 2.2, (h, w, 1)).astype(np.float32)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return out


def build(rep):
    doc = fitz.open(TPL_PDF)
    pages = []
    for i in range(2):
        pix = doc[i].get_pixmap(dpi=DPI)
        p = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("RGBA")
        pages.append(p)

    rng = random.Random(rep["seed"])
    p1, p2 = pages[0], pages[1]

    # 学年
    for (x0, x1), val in zip([(154.7, 214.8), (245.0, 312.7), (372.9, 410.5)], rep["year"]):
        tw = font(54).getlength(val)
        hand_line(p1, PT((x0 + x1) / 2) - tw / 2, PT(122.5), val, 54, rng)

    for box, val, extra in rep["meta"]:
        x0, y0, x1, y1 = box
        w, h = PT(x1 - x0), PT(y1 - y0)
        if extra is True:                       # 两行（环境参数）
            for i, part in enumerate(val.split("|")):
                cy = PT(y0) + h * (i + 1) / 3
                tw = sum(font(int(CELL_SIZE * 0.86)).getlength(c) for c in part)
                hand_line(p1, PT(x0) + (w - tw) / 2, cy + CELL_SIZE * 0.3, part, int(CELL_SIZE * 0.86), rng)
            continue
        size = CELL_SIZE
        tw = sum(font(size).getlength(c) for c in val)
        while tw > w - PT(10) and size > 30:
            size -= 2
            tw = sum(font(size).getlength(c) for c in val)
        tx = PT(518.0) if extra == "group" else PT(x0) + (w - tw) / 2
        hand_line(p1, tx, PT(y0) + h / 2 + size * 0.34, val, size, rng)

    size = rep.get("size", 78)
    pitch = rep.get("pitch", 100)
    code_size = int(size * 0.86)

    def flow(img, lines, y0, ylim, rng):
        y = PT(y0)
        for i, (kind, text) in enumerate(lines):
            if kind == "blank":
                if y + pitch * 0.5 > PT(ylim):
                    return lines[i:]
                y += pitch * 0.5
                continue
            if y + pitch * 0.72 > PT(ylim):
                return lines[i:]
            nspace = len(text) - len(text.lstrip(" "))
            if kind == "c":
                dx = PT(34) + font(code_size).getlength(" ") * nspace
                sz = code_size
            else:
                dx = PT(34) * (nspace // 2)
                sz = size
            hand_line(img, PT(55.4) + dx + rng.uniform(-4, 4), y, text.strip(), sz, rng)
            y += pitch + rng.uniform(-3.5, 3.5)
        return []

    rest = flow(p1, rep["lines"], 354.0, 762.0, rng)
    rest = flow(p2, rest, 44.0, 328.0, rng)
    return pages, len(rest)


def export(pages, name):
    os.makedirs(OUT, exist_ok=True)
    rgb = [scanify(p) for p in pages]
    pngs = []
    for i, im in enumerate(rgb):
        pth = os.path.join(OUT, f"{name}_p{i + 1}.png")
        im.save(pth, dpi=(DPI, DPI))
        pngs.append(pth)
    pdf = os.path.join(OUT, name + ".pdf")
    doc = fitz.open()
    for im in rgb:
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=90, subsampling=0)
        page = doc.new_page(width=im.width / DPI * 72, height=im.height / DPI * 72)
        page.insert_image(page.rect, stream=buf.getvalue())
    doc.save(pdf, deflate=True, garbage=3)
    doc.close()
    return pdf, pngs
