# -*- coding: utf-8 -*-
"""画一张「像学生画的」IIR/FIR 滤波器设计流程图：黑白细框、宽度不一、6 步。"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig1_flow.png")
F = r"C:\Windows\Fonts\simsun.ttc"
FB = r"C:\Windows\Fonts\simhei.ttf"

STEPS = [
    ("读入信号，做 FFT 看频谱，\n确定要保留和滤掉的分量", 560),
    ("定指标：Ap=1dB、As=60dB，\n给出通带与阻带边界", 560),
    ("选 Kaiser 窗，kaiserord\n求出阶数 N、截止频率 Wn 和 β", 600),
    ("fir1 生成单位脉冲响应 h(n)", 520),
    ("filter 滤波，去掉前 N/2 点暂态", 540),
    ("FFT / freqz 校核，\n不满足指标就加阶数重来", 560),
]

W = 1040
H = 60 + len(STEPS) * (86 + 56)
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
f = ImageFont.truetype(F, 25)
fnum = ImageFont.truetype(FB, 22)

y = 40
cx = W // 2
boxes = []
for i, (text, bw) in enumerate(STEPS):
    bh = 86
    # 每块宽窄略有差别、位置轻微偏移，看起来不是机器对齐的
    jitter = [-4, 3, -2, 5, -3, 2][i % 6]
    x0 = cx - bw // 2 + jitter
    x1 = x0 + bw
    d.rectangle([x0, y, x1, y + bh], outline=(45, 45, 45), width=2)
    # 编号写在左上角里面，像手写标号
    d.text((x0 + 12, y + 8), "%d." % (i + 1), font=fnum, fill=(45, 45, 45))
    lines = text.split("\n")
    th = len(lines) * 30
    ty = y + (bh - th) // 2 + 4
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.text((x0 + (bw - tw) / 2 + 8, ty), ln, font=f, fill=(30, 30, 30))
        ty += 30
    boxes.append((x0, x1, y, y + bh))
    y += bh + 56

# 箭头：细直线 + 小三角
for i in range(len(boxes) - 1):
    bx0, bx1, by0, by1 = boxes[i]
    nx0, nx1, ny0, ny1 = boxes[i + 1]
    sx = (bx0 + bx1) // 2
    ex = (nx0 + nx1) // 2
    d.line([sx, by1, ex, ny0 - 10], fill=(45, 45, 45), width=2)
    d.polygon([(ex - 6, ny0 - 12), (ex + 6, ny0 - 12), (ex, ny0 - 1)], fill=(45, 45, 45))

img.save(OUT, "PNG")
print(OUT, img.size)
