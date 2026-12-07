"""Siapkan varian kostum Sumarno (design/characters/base/sumarno_<varian>.png) agar ukurannya sama
dengan sprite Sumarno di game: kepala (puncak -> leher) diskalakan ke tinggi kepala sprite asli,
puncak kepala di y=110 (seperti SPEC "sumarno"). Pemakaian:
python prepare_sumarno_varian.py <base_dir> <game_dir> [varian ...]"""
import os, sys
import numpy as np
from PIL import Image

BASE, GAME = sys.argv[1], sys.argv[2]
VARIAN = sys.argv[3:] or ["jelaga", "penyusup", "memikul"]
TOP = 110
TOP_VARIAN = {"penyusup": 150}   # tanpa peci, puncak kepala lebih rendah
KOREKSI = {"penyusup": 0.93}   # ikat kepala lebih tinggi dari kepala; disesuaikan dengan pratinjau
LEHER = {"penyusup": 195}      # leher tidak menyempit tajam (ikat kepala), isi manual


def head_h(a):
    rows = (a > 128).sum(1)
    top = int(np.argmax(rows > 0))
    band = rows[top:]
    widest = 0
    for i, w in enumerate(band):
        widest = max(widest, w)
        nxt = band[i + 25:i + 70]
        if i > 40 and len(nxt) and w < widest * 0.72 and nxt.max() > w * 1.5:
            return top, i
    raise SystemExit("leher tidak ketemu")


ref = np.asarray(Image.open(os.path.join(GAME, "images/characters/keluarga/sumarno.png")).getchannel("A"))
_, ref_h = head_h(ref)
for v in VARIAN:
    im = Image.open(os.path.join(BASE, f"sumarno_{v}.png")).convert("RGBA")
    a = np.asarray(im.getchannel("A"))
    top, hh = head_h(a) if v not in LEHER else (int(np.argmax((a > 128).any(1))), LEHER[v])
    s = ref_h / hh * KOREKSI.get(v, 1.0)
    im = im.crop((0, top, im.width, im.height))
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    canvas = Image.new("RGBA", (im.width, 1080), (0, 0, 0, 0))
    t = TOP_VARIAN.get(v, TOP)
    canvas.alpha_composite(im.crop((0, 0, im.width, min(im.height, 1080 - t))), (0, t))
    canvas.save(os.path.join(GAME, "images/characters/keluarga", f"sumarno_{v}.png"), optimize=True)
    print(v, "kepala", hh, "skala", round(s, 3), canvas.size)
