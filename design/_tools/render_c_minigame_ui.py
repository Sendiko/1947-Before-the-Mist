"""Reference C — minigame UI kit (items 38–57): icons, tokens, tiles, meters, train.

Line pictograms in bone on transparent (for the charcoal minigame frame), paper
medallions for tokens, plus four mockup previews.

Usage: python render_c_minigame_ui.py <fonts_dir> <out_root> <game_dir>
Output: <out_root>/ref_C_peta_kota_terbakar/minigame/*.png
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_c_textbox as T  # noqa: E402  (consumes argv[3])
import render_c_minigame as M  # noqa: E402
R = T.R

DIR = T.DIR
S = 4  # supersampling
BONE = (237, 230, 214)
INK = (35, 33, 31)
VERM = tuple(R.A_VERM[:3])
EMBER = (232, 106, 44)
AMBER = (226, 176, 79)
SAGE = (169, 191, 142)
DANGER = (224, 86, 60)
RIVER = (120, 146, 168)
MUTED = (150, 142, 130)


# ----------------------------------------------------------------------------- helpers
class Pen:
    """Draw in a normalised 0..100 box on a supersampled canvas."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        self.k = min(w, h) * S / 100.0
        self.ox = (w * S - 100 * self.k) / 2
        self.oy = (h * S - 100 * self.k) / 2

    def p(self, x, y):
        return (self.ox + x * self.k, self.oy + y * self.k)

    def pts(self, pts):
        return [self.p(x, y) for x, y in pts]

    def lw(self, w):
        return max(1, int(w * self.k / 2.2))

    def line(self, pts, col=BONE, w=4, a=255):
        self.d.line(self.pts(pts), fill=col + (a,), width=self.lw(w), joint="curve")

    def poly(self, pts, col=BONE, w=4, fill=None, a=255):
        P = self.pts(pts)
        if fill is not None:
            self.d.polygon(P, fill=fill if len(fill) == 4 else fill + (255,))
        if w:
            self.d.line(P + [P[0]], fill=col + (a,), width=self.lw(w), joint="curve")

    def rect(self, x0, y0, x1, y1, col=BONE, w=4, fill=None, r=0):
        b = [*self.p(x0, y0), *self.p(x1, y1)]
        f = None if fill is None else (fill if len(fill) == 4 else fill + (255,))
        if r:
            self.d.rounded_rectangle(b, radius=r * self.k, outline=col + (255,) if w else None, width=self.lw(w) if w else 0, fill=f)
        else:
            self.d.rectangle(b, outline=col + (255,) if w else None, width=self.lw(w) if w else 0, fill=f)

    def ellipse(self, cx, cy, rx, ry=None, col=BONE, w=4, fill=None):
        ry = rx if ry is None else ry
        b = [*self.p(cx - rx, cy - ry), *self.p(cx + rx, cy + ry)]
        f = None if fill is None else (fill if len(fill) == 4 else fill + (255,))
        self.d.ellipse(b, outline=col + (255,) if w else None, width=self.lw(w) if w else 0, fill=f)

    def arc(self, cx, cy, r, a0, a1, col=BONE, w=4):
        b = [*self.p(cx - r, cy - r), *self.p(cx + r, cy + r)]
        self.d.arc(b, a0, a1, fill=col + (255,), width=self.lw(w))

    def text(self, x, y, t, size, col=BONE, font="IBMPlexMono-Regular.ttf", anchor="mm"):
        f = R.font(font, int(size * self.k))
        self.d.text(self.p(x, y), t, font=f, fill=col + (255,), anchor=anchor)

    def glow(self, cx, cy, r, col, a=150, blur=8):
        g = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        b = [*self.p(cx - r, cy - r), *self.p(cx + r, cy + r)]
        ImageDraw.Draw(g).ellipse(b, fill=col + (a,))
        self.img = Image.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur * self.k)), self.img)
        self.d = ImageDraw.Draw(self.img)

    def out(self):
        return self.img.resize((self.w, self.h), Image.LANCZOS)


def spiral(pen, cx, cy, r0, turns, growth, col, w):
    pts = []
    for i in range(240):
        th = turns * 2 * math.pi * i / 239
        r = r0 * math.exp(growth * th)
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
    pen.line(pts, col, w)


# ----------------------------------------------------------------------------- 38 jalur
def jalur_dasar():
    w, h = 860, 48
    p = Pen(w, h)
    d = p.d
    y = h * S / 2
    for x in range(0, w * S, 26 * S):
        d.line([(x, y), (x + 14 * S, y)], fill=BONE + (110,), width=2 * S)
    return p.out()


def pip(filled, current=False):
    p = Pen(40, 40)
    if filled:
        p.ellipse(50, 50, 30, col=BONE, w=6, fill=EMBER)
    else:
        p.ellipse(50, 50, 30, col=BONE, w=6, fill=(30, 28, 26))
    if current:
        p.glow(50, 50, 40, EMBER, 160, 10)
        p.ellipse(50, 50, 16, col=BONE, w=0, fill=BONE)
    return p.out()


# ----------------------------------------------------------------------------- 39 / 45 guards
def guard(pose, col, torch=False, size=(160, 160)):
    """pose: back | turn | front | walk_r | walk_l"""
    p = Pen(*size)
    flip = pose == "walk_l"
    fx = (lambda x: 100 - x) if flip else (lambda x: x)
    if pose in ("back", "turn", "front"):
        # shoulders & torso
        p.line([(30, 98), (70, 8)] if pose != "front" else [(68, 98), (74, 30)], col, 3)
        p.poly([(22, 98), (26, 72), (40, 62), (60, 62), (74, 72), (78, 98)], col=col, w=4, fill=(34, 31, 29, 255))
        # head + KNIL-style helmet
        p.ellipse(50, 42, 13, col=col, w=4, fill=(34, 31, 29, 255))
        p.d.chord([*p.p(34, 22), *p.p(66, 50)], 180, 360, fill=col + (255,))
        p.line([(30, 36), (70, 36)], col, 5)
        if pose == "turn":
            p.line([(63, 40), (72, 43)], col, 5)  # nose turning
            p.text(82, 20, "!", 22, AMBER, font="Gloock-Regular.ttf")
        if pose == "front":
            p.ellipse(45, 43, 2.4, col=col, w=0, fill=col)
            p.ellipse(55, 43, 2.4, col=col, w=0, fill=col)
            for ang in (-40, -15, 15, 40):
                a = math.radians(ang - 90)
                p.line([(50 + 22 * math.cos(a), 30 + 22 * math.sin(a)), (50 + 32 * math.cos(a), 30 + 32 * math.sin(a))], DANGER, 4)
    else:
        # walking silhouette, side view
        p.ellipse(fx(48), 22, 9, col=col, w=0, fill=col)
        p.d.chord([*p.p(min(fx(36), fx(60)), 10), *p.p(max(fx(36), fx(60)), 28)], 180, 360, fill=col + (255,))
        p.poly([(fx(40), 32), (fx(58), 32), (fx(60), 62), (fx(40), 62)], col=col, w=0, fill=col)
        p.line([(fx(46), 62), (fx(38), 94)], col, 7)
        p.line([(fx(54), 62), (fx(62), 94)], col, 7)
        p.line([(fx(42), 36), (fx(30), 6)], col, 4)  # rifle
        p.line([(fx(58), 38), (fx(66), 52)], col, 6)
        if torch:
            beam = [(fx(66), 50), (fx(100), 36), (fx(100), 70)]
            p.poly(beam, col=AMBER, w=0, fill=AMBER + (90,))
            p.ellipse(fx(67), 51, 3, col=AMBER, w=0, fill=AMBER)
    return p.out()


def jalur_patroli():
    w, h = 840, 88
    img = R.to_img(M.charcoal(w, h, 777) * .75, np.ones((h, w), np.float32))
    d = ImageDraw.Draw(img)
    d.line([(0, h - 14), (w, h - 14)], fill=BONE + (90,), width=2)
    for x in range(0, w, 18):
        d.line([(x, h - 14), (x - 6, h - 6)], fill=BONE + (40,), width=1)
    for x in (120, 420, 720):  # dead lamp posts
        d.line([(x, h - 14), (x, 10)], fill=BONE + (70,), width=2)
        d.line([(x, 10), (x + 14, 14)], fill=BONE + (70,), width=2)
    d.rectangle([0, 0, w - 1, h - 1], outline=BONE + (60,), width=1)
    return img


# ----------------------------------------------------------------------------- 40 / 41 / 42 / 43
def peringatan(n):
    p = Pen(120, 48)
    for i in range(2):
        cx = -18 + i * 72
        fill = (AMBER if n == 1 else DANGER) if i < n else (40, 37, 34)
        p.poly([(cx, 10), (cx - 28, 88), (cx + 28, 88)], col=BONE, w=4, fill=fill)
        p.text(cx, 64, "!", 40, INK if i < n else BONE, font="Gloock-Regular.ttf")
    return p.out()


def tombol_spasi(pressed):
    w, h = 240, 70
    p = Pen(w, h)
    d = p.d
    off = 4 * S if pressed else 0
    if not pressed:
        d.rounded_rectangle([4 * S, 10 * S, (w - 4) * S, (h - 2) * S], radius=10 * S, fill=(15, 13, 12, 255))
    d.rounded_rectangle([4 * S, 4 * S + off, (w - 4) * S, (h - 10) * S + off], radius=10 * S,
                        fill=(EMBER if pressed else (52, 48, 44)) + (255,), outline=BONE + (220,), width=2 * S)
    f = R.font("IBMPlexMono-Regular.ttf", 22 * S)
    d.text((w * S / 2, (h - 6) * S / 2 + off), "SPASI", font=f, fill=BONE + (255,), anchor="mm")
    return p.out()


def meter_risiko(level):
    vals = [15, 40, 65, 90]
    cols = [SAGE, AMBER, EMBER, DANGER]
    k = vals.index(level)
    w, h = 320, 64
    p = Pen(w, h)
    d = p.d
    for i in range(4):
        x0 = (6 + i * 52) * S
        box = [x0, 14 * S, x0 + 46 * S, 42 * S]
        if i <= k:
            d.rectangle(box, fill=cols[k] + (255,))
        d.rectangle(box, outline=BONE + (180,), width=2 * S)
    f = R.font("IBMPlexMono-Regular.ttf", 26 * S)
    d.text((230 * S, 28 * S), f"{level}%", font=f, fill=cols[k] + (255,), anchor="lm")
    for i, v in enumerate(vals):
        d.text(((6 + i * 52 + 23) * S, 54 * S), str(v), font=R.font("IBMPlexMono-Regular.ttf", 11 * S), fill=BONE + (120,), anchor="mm")
    return p.out()


def ikon_telinga():
    p = Pen(96, 96)
    p.arc(50, 42, 24, 160, 380, BONE, 6)
    p.line([(70, 52), (60, 70), (54, 84), (44, 86)], BONE, 6)
    p.arc(50, 44, 11, 190, 360, BONE, 5)
    p.line([(50, 55), (48, 64)], BONE, 5)
    for i, r in enumerate((12, 20)):
        p.arc(84, 40, r, -50, 50, AMBER, 4)
    return p.out()


# ----------------------------------------------------------------------------- 44 / 46
def cincin(col):
    p = Pen(200, 200)
    p.ellipse(50, 50, 44, col=col, w=7)
    p.ellipse(50, 50, 38, col=col, w=2)
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        p.line([(50 + 44 * math.cos(a), 50 + 44 * math.sin(a)), (50 + 49 * math.cos(a), 50 + 49 * math.sin(a))], col, 3)
    return p.out()


def ikon_terbungkam():
    p = Pen(96, 96)
    p.ellipse(50, 46, 22, col=BONE, w=5)
    p.d.chord([*p.p(28, 18), *p.p(72, 54)], 180, 360, fill=BONE + (255,))
    p.line([(24, 32), (76, 32)], BONE, 5)
    p.line([(32, 84), (68, 18)], VERM, 7)
    return p.out()


# ----------------------------------------------------------------------------- 47 wagons
def gerbong(state):
    w, h = 180, 110
    p = Pen(w, h)
    # box car (in 0..100 normalised, wide canvas => use x scale manually)
    p.rect(8, 22, 92, 72, col=BONE, w=4, fill=(52, 48, 44, 255))
    for x in range(16, 92, 10):
        p.line([(x, 26), (x, 68)], BONE, 1, a=70)
    p.rect(8, 16, 92, 22, col=BONE, w=3, fill=(40, 37, 34, 255))
    # wheels & frame
    p.line([(4, 76), (96, 76)], BONE, 3)
    for x in (22, 34, 66, 78):
        p.ellipse(x, 82, 6, col=BONE, w=3, fill=(25, 23, 21, 255))
    if state == "terkunci":
        p.rect(38, 30, 62, 68, col=BONE, w=3)
        p.arc(50, 46, 6, 180, 360, AMBER, 3)
        p.rect(44, 46, 56, 56, col=AMBER, w=0, fill=AMBER)
    elif state == "terbuka":
        p.rect(28, 30, 50, 68, col=BONE, w=3, fill=(10, 9, 8, 255))
        p.rect(50, 30, 72, 68, col=BONE, w=3, fill=(60, 56, 50, 255))
        p.ellipse(39, 56, 5, col=EMBER, w=0, fill=EMBER)
    else:  # dijarah (looted)
        p.rect(28, 30, 50, 68, col=BONE, w=3, fill=(10, 9, 8, 255))
        p.rect(50, 30, 72, 68, col=BONE, w=3, fill=(60, 56, 50, 255))
        p.line([(30, 64), (48, 34)], SAGE, 5)
        p.line([(30, 34), (48, 64)], SAGE, 0)
        p.text(39, 49, "✓", 14, SAGE, font="DejaVuSans.ttf") if False else None
    return p.out()


# ----------------------------------------------------------------------------- 48 loot / 54 needs
def loot(kind):
    p = Pen(96, 96)
    B, A = BONE, EMBER
    if kind == "ransum":
        p.rect(18, 34, 82, 80, col=B, w=5)
        p.rect(18, 26, 82, 34, col=B, w=5)
        for x in (32, 50, 68):
            p.ellipse(x, 56, 6, col=A, w=3)
    elif kind == "susu_sarden":
        p.rect(16, 30, 48, 82, col=B, w=5, r=4)
        p.line([(16, 44), (48, 44)], B, 3)
        p.text(32, 62, "S", 16, A, font="Gloock-Regular.ttf")
        p.rect(52, 58, 88, 82, col=B, w=5, r=8)
        p.line([(56, 64), (84, 64)], A, 3)
    elif kind == "selimut":
        for i, y in enumerate((30, 46, 62)):
            p.rect(18, y, 82, y + 16, col=B, w=4, r=4)
        p.line([(18, 38), (82, 38)], A, 2)
        p.line([(18, 70), (82, 70)], A, 2)
    elif kind == "garam_gula":
        for cx, lab in ((34, "G"), (66, "G")):
            p.poly([(cx - 14, 84), (cx - 16, 40), (cx - 8, 28), (cx + 8, 28), (cx + 16, 40), (cx + 14, 84)], col=B, w=5)
            p.line([(cx - 8, 34), (cx + 8, 34)], A, 3)
    elif kind == "peti_senapan":
        p.rect(12, 44, 88, 82, col=B, w=5)
        p.line([(12, 58), (88, 58)], B, 3)
        p.line([(18, 38), (84, 22)], A, 5)
        p.line([(70, 26), (76, 34)], A, 5)
    elif kind == "beras":
        p.poly([(24, 86), (20, 44), (34, 26), (66, 26), (80, 44), (76, 86)], col=B, w=5)
        p.line([(34, 26), (40, 18), (60, 18), (66, 26)], B, 4)
        for x, y in ((40, 54), (52, 62), (60, 50), (46, 72), (62, 72)):
            p.ellipse(x, y, 3, 5, col=A, w=0, fill=A)
    elif kind == "obat":
        p.rect(16, 32, 70, 84, col=B, w=5, r=4)
        p.rect(37, 44, 49, 72, col=VERM, w=0, fill=VERM)
        p.rect(29, 52, 57, 64, col=VERM, w=0, fill=VERM)
        p.ellipse(78, 66, 12, col=B, w=4)
        p.ellipse(78, 66, 4, col=B, w=3)
    elif kind == "kabel":
        for r in (30, 22, 14):
            p.ellipse(46, 56, r, col=B, w=4)
        p.line([(76, 56), (88, 30), (80, 18)], A, 4)
    elif kind == "peluru":
        for i, x in enumerate((28, 46, 64)):
            p.rect(x - 6, 44, x + 6, 84, col=B, w=4)
            p.poly([(x - 6, 44), (x, 26), (x + 6, 44)], col=A, w=4, fill=A)
    elif kind == "minyak":
        p.poly([(22, 86), (22, 34), (40, 22), (78, 22), (78, 86)], col=B, w=5)
        p.rect(56, 12, 70, 22, col=B, w=4)
        p.line([(30, 50), (70, 78)], A, 3)
        p.line([(30, 78), (70, 50)], A, 3)
    elif kind == "jaket_bot":
        p.poly([(30, 20), (52, 20), (52, 66), (80, 70), (84, 86), (30, 86)], col=B, w=5)
        p.line([(30, 76), (84, 76)], A, 3)
        p.line([(34, 30), (50, 30)], B, 3)
    elif kind == "dinamit":
        for x in (34, 50, 66):
            p.rect(x - 7, 36, x + 7, 86, col=VERM, w=0, fill=VERM)
            p.rect(x - 7, 36, x + 7, 86, col=B, w=3)
        p.line([(50, 36), (54, 22), (64, 16)], B, 3)
        p.glow(66, 14, 6, AMBER, 220, 3)
        p.ellipse(66, 14, 3, col=AMBER, w=0, fill=AMBER)
    elif kind == "dokumen":
        p.rect(20, 18, 74, 84, col=B, w=4, fill=(150, 40, 30, 255))
        p.rect(28, 26, 82, 90, col=B, w=4, fill=VERM)
        for y in (44, 54, 64):
            p.line([(36, y), (72, y)], BONE, 3)
        p.text(55, 34, "RAHASIA", 7, BONE)
    # --- needs (54)
    elif kind == "makanan_anak":
        p.arc(50, 52, 30, 0, 180, B, 5)
        p.line([(20, 52), (80, 52)], B, 5)
        p.line([(66, 44), (86, 18)], A, 4)
        p.ellipse(50, 46, 12, 4, col=A, w=3)
    elif kind == "air_bersih":
        p.poly([(40, 18), (60, 18), (58, 30), (74, 46), (72, 78), (62, 88), (38, 88), (28, 78), (26, 46), (42, 30)], col=B, w=5)
        p.line([(30, 60), (70, 60)], RIVER, 4)
        p.line([(32, 70), (68, 70)], RIVER, 3)
    elif kind == "obat_luka":
        p.ellipse(42, 56, 26, col=B, w=5)
        p.ellipse(42, 56, 10, col=B, w=4)
        p.line([(66, 56), (90, 70)], B, 5)
        p.rect(36, 50, 48, 62, col=VERM, w=0, fill=VERM)
    elif kind == "makanan_lansia":
        p.arc(46, 56, 26, 0, 180, B, 5)
        p.line([(20, 56), (72, 56)], B, 5)
        for x in (36, 48, 60):
            p.line([(x, 46), (x - 4, 36), (x, 26)], A, 3)
        p.line([(84, 20), (84, 88)], B, 4)
        p.arc(78, 20, 6, 180, 360, B, 4)
    elif kind == "obat_darurat":
        p.rect(14, 30, 86, 84, col=B, w=5, r=4)
        p.rect(40, 22, 60, 30, col=B, w=4)
        p.rect(44, 40, 56, 76, col=VERM, w=0, fill=VERM)
        p.rect(32, 52, 68, 64, col=VERM, w=0, fill=VERM)
        p.text(80, 24, "!", 18, DANGER, font="Gloock-Regular.ttf")
    return p.out()


LOOT = ["ransum", "susu_sarden", "selimut", "garam_gula", "peti_senapan", "beras", "obat",
        "kabel", "peluru", "minyak", "jaket_bot", "dinamit", "dokumen"]
NEEDS = ["makanan_anak", "air_bersih", "obat_luka", "selimut", "makanan_lansia", "obat_darurat"]


# ----------------------------------------------------------------------------- 49 / 52 tiles
def tile(kind):
    w, h = 175, 88
    base = M.charcoal(w, h, 900) * .85
    ys, xs = np.mgrid[0:h, 0:w]
    soil = R.fbm(w, h, 901, ((8, .5), (24, .5)))
    base = base * (.85 + .3 * soil[..., None]) + np.array([20, 14, 8], np.float32)
    img = R.to_img(base, np.ones((h, w), np.float32))
    d = ImageDraw.Draw(img)
    if kind == "aman":
        d.rectangle([0, 0, w - 1, h - 1], outline=BONE + (60,), width=1)
    elif kind == "aman_hover":
        d.rectangle([0, 0, w - 1, h - 1], outline=BONE + (170,), width=2)
    elif kind == "target":
        ov = Image.new("RGBA", (w, h), (110, 36, 25, 150))
        img = Image.alpha_composite(img, ov)
        d = ImageDraw.Draw(img)
        for k in range(-h, w, 10):
            d.line([(k, h), (k + h, 0)], fill=DANGER + (110,), width=2)
        cx, cy = w / 2, h / 2
        d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], outline=DANGER + (255,), width=3)
        d.line([(cx - 32, cy), (cx + 32, cy)], fill=DANGER + (255,), width=2)
        d.line([(cx, cy - 32), (cx, cy + 32)], fill=DANGER + (255,), width=2)
        d.rectangle([0, 0, w - 1, h - 1], outline=DANGER + (255,), width=2)
    elif kind == "terpilih":
        d.rectangle([1, 1, w - 2, h - 2], outline=AMBER + (255,), width=4)
    elif kind == "bahaya":
        ov = Image.new("RGBA", (w, h), (168, 54, 42, 190))
        img = Image.alpha_composite(img, ov)
        d = ImageDraw.Draw(img)
        d.rectangle([1, 1, w - 2, h - 2], outline=(255, 190, 120, 255), width=4)
    return img


def ledakan_petak():
    w, h = 175, 88
    p = Pen(w, h)
    r = np.random.default_rng(52)
    p.glow(50, 55, 34, EMBER, 230, 6)
    pts = []
    for i in range(18):
        a = i / 18 * 2 * math.pi
        rr = 30 if i % 2 == 0 else 14
        rr *= .8 + r.random() * .5
        pts.append((50 + rr * math.cos(a) * 1.4, 52 + rr * math.sin(a)))
    p.poly(pts, col=(255, 210, 140), w=2, fill=(255, 170, 80, 255))
    for _ in range(26):
        a = r.random() * 2 * math.pi
        rr = 30 + r.random() * 18
        x, y = 50 + rr * math.cos(a) * 1.5, 52 + rr * math.sin(a) * .9
        p.ellipse(x, y, 1.6, col=BONE, w=0, fill=(90, 80, 70))
    return p.out()


# ----------------------------------------------------------------------------- 50 / 51 / 53 / 55
def token(kind):
    s = 4
    n = 72 * s
    img = R.a_paper(n, n, seed=950).convert("RGBA")
    m = Image.new("L", (n, n), 0)
    ImageDraw.Draw(m).ellipse([2 * s, 2 * s, n - 2 * s, n - 2 * s], fill=255)
    img.putalpha(m)
    d = ImageDraw.Draw(img)
    c = n / 2
    ring = {"ibu": VERM, "adik": AMBER, "warga": (63, 85, 104)}[kind]
    d.ellipse([3 * s, 3 * s, n - 3 * s, n - 3 * s], outline=ring + (255,), width=4 * s)
    # bust silhouette
    d.ellipse([c - 11 * s, c - 20 * s, c + 11 * s, c + 2 * s], fill=INK + (255,))
    d.chord([c - 22 * s, c + 4 * s, c + 22 * s, c + 40 * s], 180, 360, fill=INK + (255,))
    if kind == "ibu":  # sanggul (hair bun)
        d.ellipse([c - 6 * s, c - 28 * s, c + 6 * s, c - 16 * s], fill=INK + (255,))
    elif kind == "adik":  # two small pigtails
        d.ellipse([c - 17 * s, c - 14 * s, c - 9 * s, c - 4 * s], fill=INK + (255,))
        d.ellipse([c + 9 * s, c - 14 * s, c + 17 * s, c - 4 * s], fill=INK + (255,))
    else:  # peci
        d.rectangle([c - 11 * s, c - 24 * s, c + 11 * s, c - 16 * s], fill=INK + (255,))
    return img.resize((72, 72), Image.LANCZOS)


def keong_bercahaya():
    p = Pen(96, 96)
    p.glow(48, 50, 34, AMBER, 200, 10)
    p.ellipse(48, 52, 26, 22, col=BONE, w=0, fill=(230, 200, 140))
    spiral(p, 48, 54, 2.2, 2.6, .23, (120, 80, 40), 4)
    p.ellipse(48, 52, 26, 22, col=(255, 230, 170), w=3)
    return p.out()


def ikon_salvo():
    p = Pen(64, 64)
    p.poly([(50, 12), (62, 30), (62, 82), (38, 82), (38, 30)], col=BONE, w=5)
    p.line([(38, 66), (62, 66)], EMBER, 4)
    p.line([(20, 30), (30, 20)], AMBER, 4)
    p.line([(16, 46), (30, 44)], AMBER, 4)
    return p.out()


def ikon_terkena():
    p = Pen(64, 64)
    p.rect(14, 36, 86, 64, col=BONE, w=5, r=10)
    p.rect(40, 38, 60, 62, col=VERM, w=0, fill=VERM)
    for x, y in ((24, 46), (24, 56), (76, 46), (76, 56)):
        p.ellipse(x, y, 2.5, col=BONE, w=0, fill=BONE)
    return p.out()


def token_jatah(used):
    p = Pen(64, 64)
    col = MUTED if used else AMBER
    p.ellipse(50, 50, 40, col=BONE if not used else MUTED, w=5, fill=(70, 62, 50, 255) if used else (110, 86, 40, 255))
    p.poly([(50, 24), (70, 60), (30, 60)], col=col, w=0, fill=col)  # nasi kepal
    p.rect(36, 58, 64, 70, col=INK, w=0, fill=(40, 40, 36))
    if used:
        p.line([(22, 78), (78, 22)], MUTED, 6)
    return p.out()


def tombol_kecil(state):
    w, h = 240, 60
    if state == "hover":
        img = R.to_img(M.charcoal(w, h, 960), np.ones((h, w), np.float32) * .95)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, w - 1, h - 1], outline=EMBER + (230,), width=2)
        d.rectangle([0, 0, 5, h], fill=VERM)
    elif state == "aktif":
        img = R.to_img(np.ones((h, w, 3), np.float32) * np.array([85, 102, 63], np.float32), np.ones((h, w), np.float32) * .95)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, w - 1, h - 1], outline=SAGE + (255,), width=2)
    else:
        img = R.a_paper(w, h, seed=961).convert("RGBA")
        img.putalpha(240)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, w - 1, h - 1], outline=INK + (130,), width=1)
        d.line([(6, 6), (30, 6)], fill=VERM + (255,), width=2)
    return img


# ----------------------------------------------------------------------------- 56 / 57
def lokomotif():
    w, h = 200, 120
    p = Pen(w, h)
    p.rect(30, 34, 80, 74, col=BONE, w=4, fill=(52, 48, 44, 255))
    p.rect(62, 20, 82, 74, col=BONE, w=4, fill=(60, 56, 50, 255))
    p.rect(66, 26, 78, 40, col=AMBER, w=0, fill=AMBER + (200,))
    p.rect(36, 18, 46, 34, col=BONE, w=4, fill=(40, 37, 34, 255))
    p.poly([(18, 74), (30, 54), (30, 74)], col=BONE, w=4, fill=(40, 37, 34, 255))
    p.line([(10, 82), (90, 82)], BONE, 3)
    for x in (36, 54, 72):
        p.ellipse(x, 80, 8, col=BONE, w=3, fill=(25, 23, 21, 255))
    for i, (x, y, r) in enumerate(((40, 12, 4), (36, 4, 5), (28, -2, 6))):
        p.ellipse(x, y + 4, r, col=BONE, w=0, fill=(200, 196, 188, 120))
    return p.out()


def gerbong_keong(i):
    w, h = 130, 120
    p = Pen(w, h)
    p.line([(2, 82), (98, 82)], BONE, 3)
    p.rect(12, 54, 88, 74, col=BONE, w=4, fill=(52, 48, 44, 255))
    for x in (26, 74):
        p.ellipse(x, 80, 7, col=BONE, w=3, fill=(25, 23, 21, 255))
    tones = [(230, 200, 140), (214, 170, 120), (236, 214, 176), (190, 150, 110), (226, 190, 150), (205, 182, 160)]
    p.ellipse(50, 40, 22, 18, col=BONE, w=0, fill=tones[i % 6])
    spiral(p, 50, 42, 2.0, 2.4, .24, (110, 76, 40), 3)
    p.ellipse(50, 40, 22, 18, col=(255, 236, 200), w=2)
    p.line([(2, 64), (12, 64)], BONE, 3)  # coupling
    return p.out()


def ikon_stat(kind):
    p = Pen(64, 64)
    if kind == "semangat":
        p.line([(30, 90), (62, 14)], BONE, 6)  # bambu runcing
        p.poly([(56, 28), (62, 14), (66, 30)], col=BONE, w=0, fill=BONE)
        p.glow(62, 74, 16, EMBER, 200, 5)
        p.poly([(52, 90), (56, 66), (62, 76), (66, 58), (74, 90)], col=EMBER, w=0, fill=EMBER)
    elif kind == "keluarga":
        p.poly([(14, 52), (50, 20), (86, 52)], col=BONE, w=5)
        p.rect(24, 52, 76, 86, col=BONE, w=5)
        p.rect(44, 64, 56, 86, col=RIVER, w=0, fill=RIVER)
    else:
        p.arc(50, 70, 40, 220, 320, BONE, 5)
        p.arc(50, 30, 40, 40, 140, BONE, 5)
        p.ellipse(50, 50, 12, col=SAGE, w=5)
        p.ellipse(50, 50, 4, col=SAGE, w=0, fill=SAGE)
    return p.out()


# ----------------------------------------------------------------------------- mockups
def frame_box(img, x, y, w, h):
    frm = Image.open(os.path.join(R.OUT, DIR, "frame.png")).convert("RGBA")
    img.alpha_composite(T.nine_slice(frm, w, h, (28, 28, 28, 28)), (x, y))


def label(d, x, y, t, size=22, col=BONE, font="WorkSans-Regular.ttf", anchor="la"):
    d.text((x, y), t, font=R.font(font, size), fill=col + (255,), anchor=anchor)


def mock_logistik_menguping(a):
    img = T.night_scene().convert("RGBA")
    frame_box(img, 120, 140, 820, 560)
    d = ImageDraw.Draw(img)
    label(d, 530, 190, "ANTAR LOGISTIK — Kopral Gerrit", 30, BONE, "WorkSans-Bold.ttf", "mm")
    img.alpha_composite(a["penjaga_menoleh"], (450, 230))
    label(d, 530, 410, "PENJAGA MULAI MENOLEH — lepas SPASI", 22, AMBER, anchor="mm")
    img.alpha_composite(a["jalur_dasar"].resize((700, 48)), (180, 450))
    for i in range(5):
        st = "pip_terisi" if i < 2 else ("pip_sekarang" if i == 2 else "pip_kosong")
        img.alpha_composite(a[st], (180 + i * 165, 454))
    img.alpha_composite(a["tombol_spasi"], (190, 560))
    img.alpha_composite(a["peringatan_1"], (760, 572))
    # menguping panel
    frame_box(img, 1000, 140, 800, 560)
    d = ImageDraw.Draw(img)
    img.alpha_composite(a["ikon_telinga"], (1050, 190))
    label(d, 1160, 215, "MENGUPING — Pos Jaga Pasar", 28, BONE, "WorkSans-Bold.ttf")
    label(d, 1160, 255, "Intel malam ini: 2", 22, SAGE)
    label(d, 1050, 330, "Risiko terlihat jika tetap mendengar:", 22, BONE)
    img.alpha_composite(a["meter_risiko_40"], (1050, 370))
    label(d, 1050, 470, "“Truk dari pelabuhan utara datang lagi lusa?”", 24, (217, 208, 194), "InstrumentSerif-Italic.ttf")
    choice = Image.open(os.path.join(R.OUT, DIR, "button", "choice_idle_background.png")).convert("RGBA").resize((700, 60))
    img.alpha_composite(choice, (1050, 560))
    label(d, 1400, 590, "Tetap, dengarkan lagi (Risiko 40%)", 26, INK, "CrimsonPro-Regular.ttf", "mm")
    return img.convert("RGB")


def mock_sergap_jarah(a):
    img = T.night_scene().convert("RGBA")
    frame_box(img, 100, 120, 900, 600)
    d = ImageDraw.Draw(img)
    label(d, 550, 170, "SERGAP PENJAGA — 2 / 4", 30, BONE, "WorkSans-Bold.ttf", "mm")
    img.alpha_composite(a["ikon_terbungkam"].resize((48, 48)), (150, 205))
    label(d, 205, 218, "Terbungkam: 1", 22, SAGE)
    img.alpha_composite(a["peringatan_0"], (820, 206))
    img.alpha_composite(a["jalur_patroli"], (130, 280))
    img.alpha_composite(a["penjaga_jalan_kanan_senter"].resize((80, 80)), (520, 284))
    img.alpha_composite(a["cincin_hijau"].resize((150, 150)), (485, 250))
    label(d, 550, 430, "CINCIN HIJAU — TEKAN SPASI!", 26, SAGE, anchor="mm")
    fill = Image.open(os.path.join(R.OUT, DIR, "bar", "left.png")).convert("RGBA")
    emp = Image.open(os.path.join(R.OUT, DIR, "bar", "right.png")).convert("RGBA")
    img.alpha_composite(T.nine_slice(fill, 500, 30, (6, 6, 6, 6)), (150, 480))
    img.alpha_composite(T.nine_slice(emp, 340, 30, (6, 6, 6, 6)), (650, 480))
    label(d, 150, 520, "Progres pergumulan", 20, MUTED)
    img.alpha_composite(a["tombol_spasi_tekan"], (420, 600))
    # jarah gerbong
    frame_box(img, 1040, 120, 780, 600)
    d = ImageDraw.Draw(img)
    label(d, 1430, 170, "JARAH GERBONG — Rel Mati", 30, BONE, "WorkSans-Bold.ttf", "mm")
    states = ["gerbong_dijarah", "gerbong_dijarah", "gerbong_terbuka", "gerbong_terkunci", "gerbong_terkunci"]
    for i, st in enumerate(states):
        img.alpha_composite(a[st].resize((140, 86)), (1070 + i * 148, 220))
    label(d, 1080, 340, "Rampasan malam ini", 22, MUTED)
    for i, k in enumerate(["loot_ransum", "loot_susu_sarden", "loot_selimut"]):
        img.alpha_composite(a[k], (1080 + i * 110, 380))
    img.alpha_composite(a["meter_risiko_65"], (1080, 530))
    label(d, 1420, 562, "risiko gerbong berikutnya", 20, MUTED)
    return img.convert("RGB")


def mock_hujan_bagi(a):
    img = T.night_scene().convert("RGBA")
    frame_box(img, 80, 60, 900, 960)
    d = ImageDraw.Draw(img)
    label(d, 530, 110, "HUJAN MERIAM — Salvo 2 / 5", 30, BONE, "WorkSans-Bold.ttf", "mm")
    img.alpha_composite(a["ikon_salvo"], (130, 150))
    label(d, 200, 166, "Siulan peluru! Pindahkan warga.", 22, DANGER)
    img.alpha_composite(a["ikon_terkena"], (800, 150))
    label(d, 870, 166, "1 / 2", 22, BONE)
    gx, gy = 150, 240
    layout = {0: "aman", 1: "target", 2: "aman", 3: "aman", 4: "aman", 5: "bahaya", 6: "aman", 7: "target",
              8: "terpilih", 9: "aman", 10: "aman", 11: "aman", 12: "aman", 13: "aman", 14: "aman", 15: "aman"}
    units = {5: "token_ibu", 8: "token_adik", 10: "token_warga", 14: "token_warga"}
    for idx in range(16):
        x, y = gx + (idx % 4) * 185, gy + (idx // 4) * 98
        img.alpha_composite(a["petak_" + layout[idx]], (x, y))
        if idx in units:
            img.alpha_composite(a[units[idx]], (x + 52, y + 8))
        if idx == 13:
            img.alpha_composite(a["keong_bercahaya"].resize((80, 80)), (x + 48, y + 4))
    img.alpha_composite(a["ledakan_petak"], (gx + 2 * 185, gy + 3 * 98 + 98 + 10))
    label(d, gx, gy + 4 * 98 + 120, "Efek ledakan di petak (dipakai saat salvo jatuh)", 18, MUTED)
    # bagi jatah
    frame_box(img, 1020, 60, 820, 960)
    d = ImageDraw.Draw(img)
    label(d, 1430, 110, "BAGI JATAH — Dapur Umum Baseh", 30, BONE, "WorkSans-Bold.ttf", "mm")
    for i in range(4):
        img.alpha_composite(a["token_jatah_pakai" if i < 2 else "token_jatah"], (1260 + i * 76, 150))
    names = [("need_makanan_anak", "Makanan Anak-anak", True), ("need_air_bersih", "Air Bersih", True),
             ("need_obat_luka", "Obat Luka", False), ("need_selimut", "Selimut", False),
             ("need_makanan_lansia", "Makanan Lansia", False), ("need_obat_darurat", "Obat Darurat", False)]
    for i, (k, n, done) in enumerate(names):
        y = 250 + i * 110
        img.alpha_composite(a[k].resize((80, 80)), (1060, y))
        label(d, 1160, y + 26, n, 26, BONE)
        btn = a["tombol_aktif"] if done else (a["tombol_hover"] if i == 2 else a["tombol_idle"])
        img.alpha_composite(btn, (1560, y + 10))
        label(d, 1680, y + 40, "Terpenuhi" if done else "Beri Jatah", 22,
              BONE if (done or i == 2) else INK, anchor="mm")
    img.alpha_composite(a["tombol_idle"], (1310, 935))
    label(d, 1430, 965, "Selesai Membagi", 22, INK, anchor="mm")
    return img.convert("RGB")


def mock_bab7(a):
    img = Image.open(os.path.join(GAME_DIR, "images", "backgrounds", "gedung soetedja.png")).convert("RGBA").resize((1920, 1080))
    img = Image.alpha_composite(img, Image.new("RGBA", (1920, 1080), (10, 8, 6, 150)))
    frame_box(img, 260, 70, 1400, 260)
    d = ImageDraw.Draw(img)
    label(d, 960, 115, "Kereta Api Cangkang Keong Adik", 30, BONE, "InstrumentSerif-Regular.ttf", "mm")
    x = 340
    img.alpha_composite(a["lokomotif"], (x, 160))
    x += 190
    for i in range(6):
        img.alpha_composite(a[f"gerbong_keong_{i + 1}"], (x, 160))
        x += 128
    frame_box(img, 1300, 400, 520, 520)
    d = ImageDraw.Draw(img)
    label(d, 1560, 450, "Refleksi Diri", 34, BONE, "InstrumentSerif-Regular.ttf", "mm")
    fill = Image.open(os.path.join(R.OUT, DIR, "bar", "left.png")).convert("RGBA")
    emp = Image.open(os.path.join(R.OUT, DIR, "bar", "right.png")).convert("RGBA")
    for i, (k, n, v, c) in enumerate((("stat_semangat", "Semangat Juang", .7, (234, 160, 142)),
                                      ("stat_keluarga", "Ikatan Keluarga", .45, (169, 188, 203)),
                                      ("stat_kewaspadaan", "Kewaspadaan", .85, (198, 212, 176)))):
        y = 510 + i * 130
        img.alpha_composite(a[k], (1340, y))
        label(d, 1420, y + 4, n, 24, c)
        img.alpha_composite(T.nine_slice(fill, int(360 * v), 18, (6, 6, 6, 6)), (1420, y + 44))
        img.alpha_composite(T.nine_slice(emp, 360 - int(360 * v), 18, (6, 6, 6, 6)), (1420 + int(360 * v), y + 44))
    return img.convert("RGB")


def icon_sheet(a, keys, cols=8, cell=150, title=""):
    rows = (len(keys) + cols - 1) // cols
    w, h = cols * cell + 40, rows * (cell + 30) + 90
    img = R.to_img(M.charcoal(w, h, 990), np.ones((h, w), np.float32)).convert("RGBA")
    d = ImageDraw.Draw(img)
    label(d, 20, 20, title, 28, BONE, "WorkSans-Bold.ttf")
    for i, k in enumerate(keys):
        im = a[k]
        sc = min(1.0, (cell - 30) / max(im.size))
        im2 = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
        x = 20 + (i % cols) * cell + (cell - im2.width) // 2
        y = 80 + (i // cols) * (cell + 30) + (cell - 30 - im2.height) // 2
        img.alpha_composite(im2, (x, y))
        label(d, 20 + (i % cols) * cell + cell // 2, 80 + (i // cols) * (cell + 30) + cell - 12, k, 13, MUTED, anchor="mm")
    return img.convert("RGB")


GAME_DIR = None


def main():
    global GAME_DIR
    GAME_DIR = os.path.dirname(os.path.dirname(os.path.join(R.OUT)))  # placeholder, replaced below
    GAME_DIR = T.GAME
    a = {}
    a["jalur_dasar"] = jalur_dasar()
    a["pip_kosong"], a["pip_terisi"], a["pip_sekarang"] = pip(False), pip(True), pip(True, True)
    a["penjaga_membelakangi"] = guard("back", SAGE)
    a["penjaga_menoleh"] = guard("turn", AMBER)
    a["penjaga_melihat"] = guard("front", DANGER)
    for n in range(3):
        a[f"peringatan_{n}"] = peringatan(n)
    a["tombol_spasi"], a["tombol_spasi_tekan"] = tombol_spasi(False), tombol_spasi(True)
    for v in (15, 40, 65, 90):
        a[f"meter_risiko_{v}"] = meter_risiko(v)
    a["ikon_telinga"] = ikon_telinga()
    a["cincin_merah"], a["cincin_kuning"], a["cincin_hijau"] = cincin(DANGER), cincin(AMBER), cincin(SAGE)
    a["jalur_patroli"] = jalur_patroli()
    for side in ("kanan", "kiri"):
        pose = "walk_r" if side == "kanan" else "walk_l"
        a[f"penjaga_jalan_{side}"] = guard(pose, BONE, size=(80, 88))
        a[f"penjaga_jalan_{side}_senter"] = guard(pose, BONE, torch=True, size=(80, 88))
    a["ikon_terbungkam"] = ikon_terbungkam()
    for st in ("terkunci", "terbuka", "dijarah"):
        a[f"gerbong_{st}"] = gerbong(st)
    for k in LOOT:
        a[f"loot_{k}"] = loot(k)
    for k in NEEDS:
        a[f"need_{k}"] = loot(k)
    for k in ("aman", "aman_hover", "target", "terpilih", "bahaya"):
        a[f"petak_{k}"] = tile(k)
    a["ledakan_petak"] = ledakan_petak()
    for k in ("ibu", "adik", "warga"):
        a[f"token_{k}"] = token(k)
    a["keong_bercahaya"] = keong_bercahaya()
    a["ikon_salvo"], a["ikon_terkena"] = ikon_salvo(), ikon_terkena()
    a["token_jatah"], a["token_jatah_pakai"] = token_jatah(False), token_jatah(True)
    for st in ("idle", "hover", "aktif"):
        a[f"tombol_{st}"] = tombol_kecil(st)
    a["lokomotif"] = lokomotif()
    for i in range(6):
        a[f"gerbong_keong_{i + 1}"] = gerbong_keong(i)
    for k in ("semangat", "keluarga", "kewaspadaan"):
        a[f"stat_{k}"] = ikon_stat(k)
    for k, v in a.items():
        R.save(v, DIR, "minigame", k + ".png")
    R.save(mock_logistik_menguping(a), DIR, "_preview", "19_mg_logistik_menguping.png")
    R.save(mock_sergap_jarah(a), DIR, "_preview", "20_mg_sergap_jarah.png")
    R.save(mock_hujan_bagi(a), DIR, "_preview", "21_mg_hujan_bagi.png")
    R.save(mock_bab7(a), DIR, "_preview", "22_mg_bab7_kereta_refleksi.png")
    R.save(icon_sheet(a, [f"loot_{k}" for k in LOOT] + [f"need_{k}" for k in NEEDS], 7, 170, "Ikon rampasan (13) & kebutuhan (6)"), DIR, "_preview", "23_mg_ikon.png")
    print("TOTAL", len(a))


if __name__ == "__main__":
    main()
