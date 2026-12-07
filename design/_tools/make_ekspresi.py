"""Overlay ekspresi untuk sprite (pengganti ekspresi wajah yang belum bisa digambar ulang).
Tiap overlay seukuran kanvas sprite, jadi cukup ditumpuk di atas sprite (layeredimage).
Posisi mata/mulut diukur manual dari sprite di game (koordinat piksel kanvas).
Pemakaian: python make_ekspresi.py <game_dir> <out_dir>"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

GAME, OUT = sys.argv[1], sys.argv[2]
CH = os.path.join(GAME, "images/characters")
# nama: (file sprite, mata kiri (layar), mata kanan, mulut)
FACE = {
    "sumarno":          ("keluarga/sumarno",          (192, 267), (256, 259), (230, 326)),
    "sumarno_jelaga":   ("keluarga/sumarno_jelaga",   (204, 264), (271, 253), (235, 320)),
    "sumarno_penyusup": ("keluarga/sumarno_penyusup", (331, 306), (398, 304), (358, 368)),
    "sumarno_memikul":  ("keluarga/sumarno_memikul",  (478, 270), (548, 270), (508, 334)),
    "ibu":              ("keluarga/ibu",              (119, 281), (170, 278), (153, 317)),
    "adik":             ("keluarga/adik",             (85, 542), (133, 540), (111, 574)),
    "paman":            ("keluarga/paman",            (306, 232), (367, 230), (336, 305)),
    "komandan":         ("laskar/komandan",           (223, 240), (285, 233), (259, 301)),
    "laskar":           ("laskar/laskar",             (233, 292), (302, 277), (279, 341)),
    "mayer":            ("belanda/mayer",             (283, 210), (347, 210), (321, 271)),
}
S = 3  # supersampling


def canvas(size):
    return Image.new("RGBA", (size[0] * S, size[1] * S), (0, 0, 0, 0))


def down(im, size, alpha_mask=None):
    im = im.resize(size, Image.LANCZOS)
    if alpha_mask is not None:
        a = np.asarray(im.getchannel("A"), np.float32) * (np.asarray(alpha_mask, np.float32) / 255)
        im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im


def air_mata(size, le, re, D):
    im = canvas(size); d = ImageDraw.Draw(im)
    for (x, y), side in ((le, -1), (re, 1)):
        # kilau berkaca-kaca di kelopak bawah
        d.arc([(x - .2 * D) * S, (y - .06 * D) * S, (x + .2 * D) * S, (y + .17 * D) * S], 40, 140, fill=(235, 246, 255, 150), width=max(1, int(.03 * D * S)))
        # aliran air mata di pipi, dari sudut luar bawah
        x0, y0 = x + side * .16 * D, y + .14 * D
        pts = [(x0 + side * .03 * D * t * t, y0 + 1.25 * D * t) for t in np.linspace(0, 1, 24)]
        for i in range(len(pts) - 1):
            w = max(1, int((.05 - .025 * i / len(pts)) * D * S))
            d.line([(pts[i][0] * S, pts[i][1] * S), (pts[i + 1][0] * S, pts[i + 1][1] * S)], fill=(200, 228, 255, 175), width=w)
        ex, ey = pts[-1]
        r = .07 * D
        d.ellipse([(ex - r) * S, (ey - r) * S, (ex + r) * S, (ey + 1.6 * r) * S], fill=(205, 232, 255, 200))
        d.ellipse([(ex - .35 * r) * S, (ey - .2 * r) * S, (ex + .1 * r) * S, (ey + .3 * r) * S], fill=(255, 255, 255, 230))
    return im


def merona(size, le, re, D):
    im = canvas(size); d = ImageDraw.Draw(im)
    for (x, y), side in ((le, -1), (re, 1)):
        cx, cy = x + side * .12 * D, y + .42 * D
        d.ellipse([(cx - .38 * D) * S, (cy - .14 * D) * S, (cx + .38 * D) * S, (cy + .14 * D) * S], fill=(232, 96, 96, 105))
    im = im.filter(ImageFilter.GaussianBlur(.09 * D * S))
    d = ImageDraw.Draw(im)
    for (x, y), side in ((le, -1), (re, 1)):
        cx, cy = x + side * .12 * D, y + .42 * D
        for k in (-1, 0, 1):
            lx = cx + k * .14 * D
            d.line([((lx + .05 * D) * S, (cy - .07 * D) * S), ((lx - .05 * D) * S, (cy + .07 * D) * S)], fill=(205, 70, 70, 140), width=max(1, int(.025 * D * S)))
    return im


def keringat(size, le, re, D):
    im = canvas(size); d = ImageDraw.Draw(im)
    for (x, y, r) in ((re[0] + .55 * D, re[1] - .55 * D, .16 * D), (le[0] - .45 * D, le[1] - .75 * D, .1 * D)):
        top = (x, y - 1.2 * r)
        d.ellipse([(x - r) * S, y * S, (x + r) * S, (y + 2 * r) * S], fill=(190, 225, 245, 235))
        d.polygon([(top[0] * S, top[1] * S), ((x - r * .9) * S, (y + .6 * r) * S), ((x + r * .9) * S, (y + .6 * r) * S)], fill=(190, 225, 245, 235))
        d.ellipse([(x - .45 * r) * S, (y + .3 * r) * S, (x - .05 * r) * S, (y + .9 * r) * S], fill=(255, 255, 255, 240))
        d.arc([(x - r) * S, y * S, (x + r) * S, (y + 2 * r) * S], 0, 180, fill=(90, 140, 175, 220), width=max(1, int(.06 * r * S)))
    return im


def muram(size, le, re, D):
    im = canvas(size)
    mx, my = (le[0] + re[0]) / 2, (le[1] + re[1]) / 2
    top, bot = my - 1.0 * D, my + .3 * D
    h = int((bot - top) * S); w = int(2.4 * D * S)
    t = np.linspace(0, 1, h)[:, None]
    g = (1 - t) ** 1.2 * np.clip(t * 5, 0, 1)   # pudar juga di tepi atas
    xs = np.linspace(-1, 1, w)[None, :]
    a = (g * np.clip(1.4 - np.abs(xs) ** 2 * 1.4, 0, 1) * 140).astype(np.uint8)
    shade = Image.new("RGBA", (w, h), (34, 30, 62, 0)); shade.putalpha(Image.fromarray(a))
    d = ImageDraw.Draw(shade)
    for k in range(7):
        lx = int(w * (.2 + .1 * k))
        d.line([(lx, int(h * .05)), (lx, int(h * (.45 + .07 * (k % 3))))], fill=(20, 18, 40, 120), width=max(1, int(.022 * D * S)))
    im.alpha_composite(shade, (int((mx - 1.2 * D) * S), int(top * S)))
    return im


def kaget(size, le, re, D):
    im = canvas(size); d = ImageDraw.Draw(im)
    mx, my = (le[0] + re[0]) / 2, (le[1] + re[1]) / 2
    cx, cy = mx + 1.0 * D, my - 1.1 * D        # samping-atas kepala, menyebar ke kanan atas
    for ang in (20, 55, 90):
        t = np.radians(ang)
        r0, r1 = .35 * D, .8 * D
        d.line([((cx + r0 * np.sin(t)) * S, (cy - r0 * np.cos(t)) * S), ((cx + r1 * np.sin(t)) * S, (cy - r1 * np.cos(t)) * S)],
               fill=(30, 26, 24, 235), width=max(2, int(.07 * D * S)))
    return im


EKSPRESI = {"sedih": air_mata, "merona": merona, "tegang": keringat, "muram": muram, "kaget": kaget}
KLIP = {"sedih", "merona", "muram"}   # dipotong mengikuti bentuk sprite
LUAR = {"kaget"}                      # hanya di luar sprite (tidak menutupi kepala)
for name, (f, le, re, mo) in FACE.items():
    spr = Image.open(os.path.join(CH, f + ".png")).convert("RGBA")
    D = float(np.hypot(re[0] - le[0], re[1] - le[1]))
    os.makedirs(os.path.join(OUT, name.split("_")[0]), exist_ok=True)
    for e, fn in EKSPRESI.items():
        mask = spr.getchannel("A") if e in KLIP else (spr.getchannel("A").point(lambda v: 255 - v) if e in LUAR else None)
        ov = down(fn(spr.size, le, re, D), spr.size, mask)
        ov.save(os.path.join(OUT, name.split("_")[0], f"{name}_{e}.png"), optimize=True)
    print(name, round(D))
