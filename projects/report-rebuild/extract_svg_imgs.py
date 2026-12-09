# -*- coding: utf-8 -*-
"""Extract embedded data:image payloads from an SVG to temp PNG files for inspection."""
import sys, os, re, base64
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

WS = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace"
SVGDIR = os.path.join(WS, "_digi_media")
OUT = os.path.join(WS, "_digi_media", "svg_extract")
os.makedirs(OUT, exist_ok=True)

svgs = [
    "fig1_circuit.svg", "fig2_circuit.svg", "fig3_circuit.svg", "fig4_circuit.svg",
    "instr_555_circuit.svg", "instr_pwm_circuit.svg", "instr_lm317_circuit.svg",
    "instr_相位_circuit.svg", "instr_相位2_circuit.svg",
]
pat = re.compile(r'<image[^>]*href="data:image/(png|jpeg|jpg);base64,([^"]+)"[^>]*/?>|<image[^>]*xlink:href="data:image/(png|jpeg|jpg);base64,([^"]+)"[^>]*/?>', re.I)
att = re.compile(r'<image[^>]*?(?:href|xlink:href)="data:image/(png|jpeg|jpg);base64,([^"]+)"[^>]*/?>', re.I)

for svg in svgs:
    raw = open(os.path.join(SVGDIR, svg), "r", encoding="utf-8").read()
    embeds = []
    m = att.search(raw)
    n = 0
    for mm in att.finditer(raw):
        ext = "png" if mm.group(1).lower() in ("png",) else "jpg"
        payload = mm.group(2)
        try:
            data = base64.b64decode(payload)
        except Exception as e:
            print(svg, "decode err", e)
            continue
        n += 1
        # probe dimensions via PNG header
        dims = "?"
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            w = int.from_bytes(data[16:20], "big")
            h = int.from_bytes(data[20:24], "big")
            dims = f"{w}x{h}"
        fn = os.path.join(OUT, svg.replace(".svg", f"__{n}.{ext}"))
        open(fn, "wb").write(data)
        embeds.append(f"{n}:{ext}:{dims}:{len(data)}B")
    print(svg, "->", "; ".join(embeds) if embeds else "(no embedded raster)")