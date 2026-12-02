"""Finish Bab 4–7 backgrounds; derive the pre-dawn foggy cliff from the dusk cliff.

Usage: python process_bab4_7.py <raw_dir> <out_dir> <efek_dir>
Reuses helpers from process_baseh.py (same folder).
"""
import glob
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import process_baseh as PB  # noqa: E402

RAW, OUT = sys.argv[1], sys.argv[2]
W, H = PB.W, PB.H
os.makedirs(OUT, exist_ok=True)


def tebing_subuh(img):
    """Dusk -> cool pre-dawn with valley fog lifting ('kabut menipis')."""
    a = PB.arrf(img)
    L = PB.lum(a)
    a = (a * .4 + L * .6) * np.array([.72, .80, .98], np.float32) * .85
    ys = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    # pale dawn band low in the sky
    band = np.exp(-((ys - .32) / .10) ** 2) * .22
    a = a * (1 - band) + np.array([.92, .80, .74], np.float32) * band
    out = PB.overlay(PB.to_img(PB.vignette(a, .35)), "kabut_2.png", .8)
    return PB.overlay(out, "kabut_1.png", .55)


outs = []
for i, f in enumerate(sorted(glob.glob(os.path.join(RAW, "*_raw.png")))):
    name = os.path.basename(f).replace("_raw.png", "")
    img = PB.finish(Image.open(f), 70 + i)
    if name == "b7_tebing":
        img.save(os.path.join(OUT, "b7_tebing_senja.png"), optimize=True)
        tebing_subuh(img).save(os.path.join(OUT, "b7_tebing_subuh.png"), optimize=True)
        outs += ["b7_tebing_senja.png", "b7_tebing_subuh.png"]
    else:
        img.save(os.path.join(OUT, name + ".png"), optimize=True)
        outs.append(name + ".png")
sheet = Image.new("RGB", (1920, 1080))
for i, n in enumerate(outs):
    sheet.paste(Image.open(os.path.join(OUT, n)).resize((640, 360)), ((i % 3) * 640, (i // 3) * 360))
sheet.save(os.path.join(OUT, "_preview_bab4_7.png"))
print("ok", outs)
