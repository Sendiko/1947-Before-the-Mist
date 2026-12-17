"""Finish Bab 8 (Sabotase) and Bab 9 (Tikus yang Hidup) backgrounds: AI-painted night/pre-dawn locations.

Usage: python process_bab8.py <raw_dir> <out_dir> <efek_dir>
  Bab 8: raw design/backgrounds/bab8/raw -> design/backgrounds/bab8
  Bab 9: raw design/backgrounds/bab9/raw -> design/backgrounds/bab9
Reuses helpers from process_baseh.py (same folder).
Night scenes get a cool grade and a soft vignette; the misty ones get a light fog overlay
so they match the earlier Bab 5-7 backgrounds.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import process_baseh as PB  # noqa: E402

RAW, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

# name -> (vignette strength, fog overlay or None, fog alpha)
LOOK = {
    "b8_jalan_lingkar": (.45, "kabut_2.png", .45),
    "b8_tanggul_rel": (.45, "kabut_1.png", .35),
    "b8_kebun_pisang": (.40, "kabut_1.png", .40),
    "b8_belakang_gudang": (.40, "kabut_2.png", .40),
    "b8_lorong_reruntuhan": (.35, None, 0),
    "b8_jalur_tikus": (.25, "kabut_1.png", .30),
    "b9_ruang_interogasi": (.50, None, 0),
    "b9_lorong_belakang": (.40, "kabut_1.png", .30),
}


def grade(img, k):
    a = PB.arrf(img)
    L = PB.lum(a)
    a = a * .9 + L * .1  # slightly calmer saturation, same as Bab 5-7
    return PB.to_img(PB.vignette(a, k))


outs = []
for i, f in enumerate(sorted(glob.glob(os.path.join(RAW, "b[89]_*_raw.png")))):
    name = os.path.basename(f).replace("_raw.png", "")
    k, fog, alpha = LOOK[name]
    img = grade(PB.finish(Image.open(f), 80 + i), k)
    if fog:
        img = PB.overlay(img, fog, alpha)
    img.save(os.path.join(OUT, name + ".png"), optimize=True)
    outs.append(name + ".png")
sheet = Image.new("RGB", (1920, 720))
for i, n in enumerate(outs):
    sheet.paste(Image.open(os.path.join(OUT, n)).resize((640, 360)), ((i % 3) * 640, (i // 3) * 360))
sheet.save(os.path.join(OUT, "_preview_" + os.path.basename(os.path.normpath(OUT)) + ".png"))
print("ok", outs)
