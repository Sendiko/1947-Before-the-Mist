"""Place base sprites into display-ready PNGs for a 1920x1080 stage.

Each output is exactly 1080 px tall: the character is scaled so its head top sits at
`top` and its body runs off the bottom edge (or stops at the feet for full-body art).
In Ren'Py they can then be shown with the default bottom anchor and only an xalign.

Usage: python prepare_sprites.py <base_dir> <out_dir>
"""
import os
import sys

from PIL import Image

BASE, OUT = sys.argv[1], sys.argv[2]
STAGE_H = 1080
# name: (head_top_y, displayed height of the whole base image)
SPEC = {
    "sumarno": (110, 1250),   # head to knees
    "ibu": (170, 1150),       # full body, a bit shorter
    "adik": (450, 690),       # child, full body
    "paman": (95, 1290),      # head to knees, broad
    "komandan": (100, 1420),  # head to shins
    "laskar": (140, 1500),    # full body (feet fall off-screen)
    "mayer": (70, 1720),      # full body, tall
    # Gelombang C
    "ibu_jamu": (160, 1260),
    "pak_tahu": (130, 1290),
    "mantri_karto": (105, 1390),
    "pak_lurah": (110, 1330),
    "prajurit_tni": (115, 1560),
    "tukang_becak": (110, 1560),
    "soeprapto": (110, 1300),
    "nenek": (250, 1130),
    "ibu_muda": (175, 1330),
    "penjaga_stasiun": (110, 1400),
    # Bab 9
    "tarjo": (110, 1560),
    "pak_guru": (125, 1500),
    # Gelombang D — tentara Belanda
    "sersan_willem": (95, 1190),
    "kopral_pieter": (105, 1150),
    "soldat_hendrik": (110, 1320),
    "kopral_gerrit": (100, 1280),
    "letnan_de_vries": (85, 1380),
    "soldat_jan": (105, 1330),
    "soldat": (95, 1300),
}
os.makedirs(OUT, exist_ok=True)
ONLY = sys.argv[3:] or list(SPEC)
for name, (top, h) in SPEC.items():
    if name not in ONLY:
        continue
    im = Image.open(os.path.join(BASE, f"{name}.png")).convert("RGBA")
    s = h / im.height
    im = im.resize((round(im.width * s), h), Image.LANCZOS)
    canvas = Image.new("RGBA", (im.width, STAGE_H), (0, 0, 0, 0))
    canvas.alpha_composite(im.crop((0, 0, im.width, min(h, STAGE_H - top))), (0, top))
    canvas.save(os.path.join(OUT, f"{name}.png"), optimize=True)
    print(name, canvas.size)
