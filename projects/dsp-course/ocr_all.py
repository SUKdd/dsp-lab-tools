import os, glob, sys, time
from rapidocr_onnxruntime import RapidOCR
from PIL import Image

SRC = r'D:\数字信号处理课设'
OUT = r'C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\dsp_course\ocr'
os.makedirs(OUT, exist_ok=True)
engine = RapidOCR()
files = sorted(glob.glob(os.path.join(SRC, '*.jpg')))
summary = []
t0 = time.time()
for i, f in enumerate(files):
    name = os.path.basename(f)
    dst = os.path.join(OUT, name.replace('.jpg', '.txt'))
    if os.path.exists(dst):
        summary.append((name, open(dst, encoding='utf-8').read()))
        continue
    try:
        res, _ = engine(f)
        lines = [x[1] for x in (res or [])]
        txt = '\n'.join(lines)
        with open(dst, 'w', encoding='utf-8') as fh:
            fh.write(txt)
        summary.append((name, txt))
        print('[%3d/%d] %s  %d lines  %.1fs' % (i+1, len(files), name, len(lines), time.time()-t0), flush=True)
    except Exception as e:
        print('ERR', name, e, flush=True)

with open(os.path.join(OUT, '_all.txt'), 'w', encoding='utf-8') as fh:
    for name, txt in summary:
        fh.write('\n===== %s =====\n' % name)
        fh.write(txt + '\n')
print('DONE', time.time()-t0, flush=True)
