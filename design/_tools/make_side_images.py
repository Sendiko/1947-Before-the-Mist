"""Side image (potret kecil di kiri textbox) dari sprite yang sudah ada.
Wajah dipotong otomatis: mulai dari puncak kepala (SPEC prepare_sprites.py), tinggi potongan
= tinggi kepala (puncak -> leher tersempit) x ZOOM. Hasil 300x350 dengan bingkai kertas gaya C.
Pemakaian: python make_side_images.py <game_dir> <out_dir> [nama ...]"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from prepare_sprites_spec import SPEC, FOLDER

GAME, OUT = sys.argv[1], sys.argv[2]
ONLY = sys.argv[3:] or list(SPEC)
W, H = 300, 350            # ukuran kartu
PAD = 14                   # bingkai kertas
PW, PH = W - 2 * PAD, H - 2 * PAD
PAPER, INK, RED = (232, 226, 212), (35, 33, 31), (176, 46, 34)
ZOOM = {"adik": 2.0, "mayer": 2.2, "nenek": 1.55, "sumarno_penyusup": 2.55}   # default 2.35
GESER_X = {"nenek": -45}   # geser pusat potongan (px sprite)
LEHER = {"sumarno_penyusup": 190}   # tinggi kepala manual bila leher tak terdeteksi
os.makedirs(OUT, exist_ok=True)


def head_box(a, top):
    rows = (a > 128).sum(1)
    band = rows[top:top + 700]
    widest = 0
    for i, w in enumerate(band):
        widest = max(widest, w)
        nxt = band[i + 25:i + 70]
        if i > 60 and len(nxt) and w < widest * 0.72 and nxt.max() > w * 1.5:
            return i            # leher: menyempit lalu bahu melebar
    return 230


def backdrop():
    y = np.linspace(0, 1, PH)[:, None, None]
    top, bot = np.array([84, 74, 62]), np.array([38, 33, 29])
    g = (top * (1 - y) + bot * y).repeat(PW, 1)
    im = Image.fromarray(g.astype(np.uint8), "RGB").convert("RGBA")
    glow = Image.new("L", (PW, PH), 0)
    ImageDraw.Draw(glow).ellipse([-40, -30, PW + 40, PH * 0.9], fill=70)
    warm = Image.new("RGBA", (PW, PH), (210, 150, 90, 255))
    warm.putalpha(glow.filter(ImageFilter.GaussianBlur(40)))
    return Image.alpha_composite(im, warm)


for name in ONLY:
    top = SPEC[name][0]
    spr = Image.open(os.path.join(GAME, "images/characters", FOLDER[name], name + ".png")).convert("RGBA")
    a = np.asarray(spr.getchannel("A"))
    hh = LEHER.get(name) or head_box(a, top)
    ch = int(hh * ZOOM.get(name, 2.35))
    cw = int(ch * PW / PH)
    cols = np.where((a[top:top + hh] > 128).any(0))[0]
    cx = (cols.min() + cols.max()) // 2 + GESER_X.get(name, 0)
    y0 = top - int(ch * 0.10)
    crop = spr.crop((cx - cw // 2, y0, cx - cw // 2 + cw, y0 + ch)).resize((PW, PH), Image.LANCZOS)
    port = backdrop()
    port.alpha_composite(crop)
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rectangle([0, 0, W - 1, H - 1], fill=PAPER + (255,))
    card.alpha_composite(port, (PAD, PAD))
    d = ImageDraw.Draw(card)
    d.rectangle([PAD - 1, PAD - 1, W - PAD, H - PAD], outline=INK + (255,), width=2)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK + (110,), width=1)
    d.rectangle([W - PAD - 34, H - PAD - 6, W - PAD, H - PAD], fill=RED + (255,))   # aksen merah kecil
    shadow = Image.new("RGBA", (W + 24, H + 24), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle([12, 16, W + 10, H + 14], fill=(0, 0, 0, 90))
    out = shadow.filter(ImageFilter.GaussianBlur(6))
    out.alpha_composite(card, (6, 4))
    out.save(os.path.join(OUT, f"side_{name}.png"), optimize=True)
    print(name, "kepala", hh)
