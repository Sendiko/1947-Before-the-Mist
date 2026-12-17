"""Finish Bab 10 (Kabut Terangkat) slide images: nine AI-painted history slides.

Usage: python process_bab10.py <raw_dir> <out_dir> <efek_dir>
  raw design/backgrounds/bab10/raw -> design/backgrounds/bab10
Reuses helpers from process_baseh.py (same folder).
The slides are shown under a caption bar at the top and the game adds its own fog layers,
so they only get a light vignette here. The early, darker slides get a stronger one.
"""
import glob
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import process_baseh as PB  # noqa: E402

RAW, OUT = sys.argv[1], sys.argv[2]  # efek_dir (argv[3]) is read by process_baseh
os.makedirs(OUT, exist_ok=True)

# name -> vignette strength (slide order follows the chapter: dark war years -> clear sky)
LOOK = {
    "b10_radio_agresi": .45,      # 10.2 Agresi Militer II
    "b10_imam_hutan": .35,        # 10.3 Pasukan IMAM
    "b10_peta_sabotase": .40,     # 10.4 Kota yang tak bisa dikuasai
    "b10_peta_yogya": .30,        # 10.5 Serangan Umum 1 Maret
    "b10_koran_pbb": .30,         # 10.6 Tekanan dan diplomasi
    "b10_meja_bundar": .35,       # 10.7 Konferensi Meja Bundar
    "b10_merah_putih": .20,       # 10.8 Kedaulatan
    "b10_purwokerto_terang": .15, # 10.9 Purwokerto kembali
    "b10_tebing_jernih": .15,     # 10.10 Kabut terangkat
}

outs = []
for i, name in enumerate(LOOK):
    f = os.path.join(RAW, name + "_raw.png")
    a = PB.arrf(PB.finish(Image.open(f), 100 + i))
    img = PB.to_img(PB.vignette(a, LOOK[name]))
    img.save(os.path.join(OUT, name + ".png"), optimize=True)
    outs.append(name + ".png")
sheet = Image.new("RGB", (1920, 1080))
for i, n in enumerate(outs):
    sheet.paste(Image.open(os.path.join(OUT, n)).resize((640, 360)), ((i % 3) * 640, (i // 3) * 360))
sheet.save(os.path.join(OUT, "_preview_bab10.png"))
print("ok", outs)
