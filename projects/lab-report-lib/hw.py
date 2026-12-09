# -*- coding: utf-8 -*-
"""按 Linux 实验报告模板生成"手写体"实验报告（实验二/三/四）。"""
import io, os, random, re
import fitz
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TPL_PDF = r"C:\labtmp\tpl.pdf"
OUT = r"E:\10月份实验报告填写\实验报告_手写版"

DPI = 300
K = DPI / 72.0
PT = lambda v: v * K

F_CJK = r"C:\Windows\Fonts\STXINGKA.TTF"
F_EN = r"C:\Windows\Fonts\Inkfree.ttf"
INK = (26, 30, 44)

SIZE_BODY = 66
SIZE_CODE = 60
SIZE_CELL = 56
PITCH = 98
MARGIN_X = 55.4
INDENT = 34.0
SLANT = 0.055        # 字向右倾的剪切量

CJK_RE = re.compile(r"[\u2e80-\u9fff\u3000-\u303f\uff00-\uffef]")


def split_runs(text):
    runs, buf, cur = [], "", None
    for ch in text:
        c = bool(CJK_RE.match(ch))
        if cur is None or c == cur:
            buf += ch
            cur = c
        else:
            runs.append((cur, buf))
            buf, cur = ch, c
    if buf:
        runs.append((cur, buf))
    return runs


_fc = {}


def font(path, size):
    key = (path, size)
    if key not in _fc:
        _fc[key] = ImageFont.truetype(path, max(8, size))
    return _fc[key]


def measure(text, size):
    d = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    w = 0
    for c, s in split_runs(text):
        f = font(F_CJK, size) if c else font(F_EN, int(size * 0.95))
        w += d.textlength(s, font=f)
    return w


def draw_line(layer, x, baseline, text, size=SIZE_BODY, rng=None, alpha=240):
    if not text.strip():
        return 0
    tmp_h = int(size * 2.4)
    tmp_w = int(measure(text, size) + 40)
    tmp = Image.new("RGBA", (max(8, tmp_w), tmp_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    cx = 8
    base = tmp_h * 0.74
    for is_cjk, seg in split_runs(text):
        f = font(F_CJK, size) if is_cjk else font(F_EN, int(size * 0.95))
        for ch in seg:
            dy = rng.uniform(-1.3, 1.3) if rng else 0
            d.text((cx, base + dy), ch, font=f, fill=INK + (alpha,), anchor="ls")
            cx += f.getlength(ch)
    # 右倾（模拟手写斜度）
    k = SLANT * (1 + (rng.uniform(-0.25, 0.25) if rng else 0))
    pad = int(k * tmp_h) + 4
    tmp = tmp.transform((tmp_w + pad, tmp_h), Image.AFFINE,
                        (1, -k, k * tmp_h, 0, 1, 0), resample=Image.BICUBIC)
    if rng:
        tmp = tmp.rotate(rng.uniform(-1.1, 1.1), resample=Image.BICUBIC, expand=True)
    tmp = tmp.filter(ImageFilter.GaussianBlur(0.5))
    layer.alpha_composite(tmp, (max(0, int(x - 8)), max(0, int(baseline - tmp_h * 0.74))))
    return cx - 8


def body_page(bg, lines, start_y_pt, x_pt, rng, end_y_pt, size=SIZE_BODY, code_size=SIZE_CODE, pitch=PITCH):
    y = PT(start_y_pt)
    limit = PT(end_y_pt)
    for i, spec in enumerate(lines):
        kind, text = spec[0], spec[1]
        if kind == "blank":
            if y + pitch * 0.55 > limit:
                return lines[i:], i
            y += pitch * 0.55
            continue
        if y + pitch * 0.7 > limit:
            return lines[i:], i
        sz = code_size if kind == "c" else size
        nspace = len(text) - len(text.lstrip(" "))
        if kind == "c":       # 代码行按半角空格真实宽度缩进
            dx = PT(INDENT) + font(F_EN, int(sz * 0.95)).getlength(" ") * nspace
        else:
            dx = PT(INDENT) * (nspace // 2)
        draw_line(bg, PT(x_pt) + dx + rng.uniform(-5, 5), y + rng.uniform(-4, 4),
                  text.strip(), size=sz, rng=rng, alpha=rng.randint(222, 248))
        y += pitch * (0.94 if kind == "c" else 1.0) + rng.uniform(-4, 4)
    return [], len(lines)


def cell_text(bg, box_pt, text, size=SIZE_CELL, rng=None, two_lines=False, x_override=None):
    x0, y0, x1, y1 = box_pt
    w, h = PT(x1 - x0), PT(y1 - y0)
    if two_lines:
        parts = text.split("|")
        fs = int(size * 0.85)
        for i, p in enumerate(parts):
            cy = PT(y0) + h * (i + 1) / (len(parts) + 1)
            tw = measure(p, fs)
            lay = Image.new("RGBA", bg.size, (0, 0, 0, 0))
            draw_line(lay, PT(x0) + (w - tw) / 2, cy + fs * 0.34, p, size=fs, rng=rng)
            bg.alpha_composite(lay)
        return
    tw = measure(text, size)
    while tw > w - PT(8) and size > 26:      # 超宽自动缩字
        size -= 2
        tw = measure(text, size)
    tx = PT(x_override) if x_override is not None else PT(x0) + (w - tw) / 2
    lay = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    draw_line(lay, tx, PT(y0) + h / 2 + size * 0.36, text, size=size, rng=rng)
    bg.alpha_composite(lay)


def build(rep):
    doc = fitz.open(TPL_PDF)
    pages = []
    for i in range(2):
        pix = doc[i].get_pixmap(dpi=DPI)
        pages.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("RGBA"))

    rng = random.Random(rep["seed"])
    p1, p2 = pages[0], pages[1]

    for (x0, x1), val in zip([(154.7, 214.8), (245.0, 312.7), (372.9, 410.5)], rep["year"]):
        lay = Image.new("RGBA", p1.size, (0, 0, 0, 0))
        tw = measure(val, 40)
        draw_line(lay, PT((x0 + x1) / 2) - tw / 2, PT(121.4), val, size=40, rng=rng)
        p1.alpha_composite(lay)

    for box, val, extra in rep["meta"]:
        cell_text(p1, box, val, rng=rng,
                  two_lines=(extra is True),
                  x_override=518.0 if extra == "group" else None)

    size = rep.get("size", SIZE_BODY)
    pitch = rep.get("pitch", PITCH)
    code_size = int(size * 0.9)
    rest, n1 = body_page(p1, rep["lines"], 358.0, MARGIN_X, rng, 762.0, size, code_size, pitch)
    rest, n2 = body_page(p2, rest, 46.0, MARGIN_X, rng, 327.0, size, code_size, pitch)
    return pages, len(rep["lines"]) - n1, len(rest)


def scanify(im):
    """轻微扫描质感：不均匀光照 + 极轻噪点。"""
    import numpy as np
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    yy = np.linspace(-1, 1, h)[:, None]
    xx = np.linspace(-1, 1, w)[None, :]
    grad = 1.0 - 0.012 * (xx ** 2 * 0.6 + yy ** 2 * 0.4)
    a = a * grad[:, :, None]
    a = a * np.array([0.998, 0.998, 0.994], dtype=np.float32)
    rng = np.random.default_rng(7)
    a = a + rng.normal(0, 1.6, (h, w, 1)).astype(np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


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
        w_in = im.width / DPI * 72
        h_in = im.height / DPI * 72
        page = doc.new_page(width=w_in, height=h_in)
        page.insert_image(page.rect, stream=buf.getvalue())
    doc.save(pdf, deflate=True, garbage=3)
    doc.close()
    return pdf, pngs
