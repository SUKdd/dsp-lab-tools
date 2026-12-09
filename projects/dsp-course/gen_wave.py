# -*- coding: utf-8 -*-
"""Render GHDL VCD dumps into report-ready waveform PNGs."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\数字系统课程设计_预备包'
FONT = 'C:/Windows/Fonts/msyh.ttc'
f18 = ImageFont.truetype(FONT, 18)
f14 = ImageFont.truetype(FONT, 14)
f12 = ImageFont.truetype(FONT, 12)


def parse_vcd(path, wanted_ids):
    trans = {i: [] for i in wanted_ids}
    t = 0
    with open(path, 'r', encoding='latin-1') as fh:
        for line in fh:
            line = line.rstrip('\n')
            if not line:
                continue
            if line[0] == '#':
                t = int(line[1:])
                continue
            if line[0] in '$':
                continue
            if line[0] == 'b':
                parts = line.split()
                val, ident = parts[0][1:], parts[1]
            elif line[0] in '01xXzZ':
                val, ident = line[0], line[1:].strip()
            else:
                continue
            if ident in trans:
                lst = trans[ident]
                if (not lst) or lst[-1][1] != val:
                    lst.append((t, val))
    return trans


def hexval(bits):
    if any(c not in '01' for c in bits):
        return 'X'
    if len(bits) <= 4:                 # 窄总线直接显示二进制，读数更直观
        return bits
    n = int(bits, 2)
    return ('%X' % n).zfill(max(1, (len(bits) + 3) // 4))


def render(path, title, rows, t_end_fs, tick_fs, tick_label, note):
    W, row_h, top = 1680, 74, 96
    H = top + len(rows) * row_h + 70
    img = Image.new('RGB', (W, H), '#FFFFFF')
    d = ImageDraw.Draw(img)
    d.text((28, 20), title, fill='#111827', font=f18)
    d.text((28, 50), 'GHDL 6.0.0  |  ' + note, fill='#6B7280', font=f12)

    x0, x1 = 230, W - 40
    sx = (x1 - x0) / t_end_fs

    def X(t):
        return x0 + min(t, t_end_fs) * sx

    # time grid
    k = 0
    while k * tick_fs <= t_end_fs:
        x = X(k * tick_fs)
        d.line([(x, top - 12), (x, top + len(rows) * row_h)], fill='#E5E7EB')
        d.text((x + 3, top - 30), tick_label(k), fill='#6B7280', font=f12)
        k += 1

    for ri, row in enumerate(rows):
        y = top + ri * row_h + row_h // 2
        name, ident, kind = row[0], row[1], row[2]
        d.text((28, y - 10), name, fill='#1F2937', font=f14)
        d.line([(x0, y + 26), (x1, y + 26)], fill='#F3F4F6')
        if kind == 'pulse':
            d.line([(x0, y), (x1, y)], fill='#9CA3AF', width=2)
            for t, v in trans[ident]:
                if v == '1':
                    x = X(t)
                    d.line([(x, y - 22), (x, y + 14)], fill='#DC2626', width=3)
                    d.polygon([(x - 4, y - 22), (x + 4, y - 22), (x, y - 14)], fill='#DC2626')
            continue
        if kind == 'bit':
            hi, lo = y - 20, y + 14
            prev_t, prev_v = 0, '0'
            pts = [(x0, lo)]
            for t, v in trans[ident]:
                x = X(t)
                if t > t_end_fs:
                    break
                lvl = hi if v == '1' else lo
                pts.append((x, pts[-1][1]))
                pts.append((x, lvl))
                prev_t, prev_v = t, v
            # build from actual transitions
            seq = [(0, '0')] + [(t, v) for t, v in trans[ident] if t <= t_end_fs]
            line = []
            for i, (t, v) in enumerate(seq):
                x = X(t)
                lvl = hi if v == '1' else lo
                if i == 0:
                    line.append((x0, lvl))
                else:
                    line.append((x, line[-1][1]))
                    line.append((x, lvl))
            line.append((x1, line[-1][1]))
            d.line(line, fill='#1D4ED8', width=2, joint='curve')
            continue
        # bus: each change starts a segment that lasts until the next change
        changes = [(t, v) for t, v in trans[ident] if t <= t_end_fs]
        if not changes:
            changes = [(0, '0')]
        elif changes[0][0] > 0:
            changes.insert(0, (0, changes[0][1]))
        for i, (t, v) in enumerate(changes):
            t2 = changes[i + 1][0] if i + 1 < len(changes) else t_end_fs
            a, b = X(t), X(min(t2, t_end_fs))
            d.rectangle([a, y - 20, b, y + 14], fill='#EFF6FF', outline='#93C5FD')
            if b - a > 42:
                s = hexval(v)
                tw = d.textlength(s, font=f12)
                d.text(((a + b - tw) / 2, y - 9), s, fill='#1E3A8A', font=f12)
            else:
                d.line([(a, y - 20), (a, y + 14)], fill='#60A5FA')

    d.text((28, H - 38), '时间轴单位：' + note.split('|')[-1].strip(), fill='#6B7280', font=f12)
    img.save(path)
    print('saved', path)


# ---- 计数器波形 ----
trans = parse_vcd(r'H:\dsp_vhdl_build\cnt.vcd', ['!', '"', '#', '$', '%', '&', "'"])
render(os.path.join(OUT, '仿真波形_计数器进位.png'),
       '60 进制 BCD 计数器：预置 58 → 59 → 00 与进位',
       [('clk', '!', 'bit'), ('rst_n', '"', 'bit'), ('load', '$', 'bit'),
        ('en', '#', 'bit'), ('din[7:0]', '&', 'bus'), ('q[7:0]', "'", 'bus'),
        ('cout', '%', 'bit')],
       200000000, 20000000, lambda k: '%dns' % (k * 20),
       'tb_bcd_cnt  |  PASS  |  每格 20 ns')

# ---- 顶层走时波形 ----
trans = parse_vcd(r'H:\dsp_vhdl_build\top.vcd',
                  ['!', '"', '#', ';', '*', '+', ',', '(', 'O'])
render(os.path.join(OUT, '仿真波形_顶层走时与校时.png'),
       '顶层仿真：走时 3 秒、模式键进入校时、加键使小时 +1',
       [('rst_n', '"', 'bit'), ('key_n[3:0]', '#', 'bus'),
        ('en_1hz (脉冲)', ';', 'pulse'), ('DBG_SEC', '*', 'bus'),
        ('DBG_MIN', '+', 'bus'), ('DBG_HOUR', ',', 'bus'),
        ('LED_MODE', '(', 'bus'), ('load_h', 'O', 'bit')],
       400000000000, 50000000000, lambda k: '%dus' % (k * 50),
       'tb_digital_clock  |  PASS  |  CLK_FREQ=5000  |  每格 50 us')
