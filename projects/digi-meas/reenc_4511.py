# -*- coding: utf-8 -*-
from PIL import Image
src=r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\digi_meas\exp1_4511.jpg"
out=r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\digi_meas\exp1_4511_ok.png"
im=Image.open(src)
print("mode", im.mode, "size", im.size)
im.save(out, "PNG")
print("saved", out)
