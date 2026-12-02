"""Finish the Babak 2 mission-location backgrounds (upscale + grain) and make a contact sheet.

Usage: python process_misi.py <raw_dir> <out_dir> <efek_dir>
Reuses finish() from process_baseh.py (same folder).
"""
import glob
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import process_baseh as PB  # noqa: E402

RAW, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
files = sorted(glob.glob(os.path.join(RAW, "*_raw.png")))
outs = []
for i, f in enumerate(files):
    name = os.path.basename(f).replace("_raw.png", ".png")
    PB.finish(Image.open(f), 50 + i).save(os.path.join(OUT, name), optimize=True)
    outs.append(name)
sheet = Image.new("RGB", (1920, 1260))
for i, n in enumerate(outs):
    sheet.paste(Image.open(os.path.join(OUT, n)).resize((480, 270)), ((i % 4) * 480, (i // 4) * 315))
sheet.save(os.path.join(OUT, "_preview_misi.png"))
print("ok", len(outs))
