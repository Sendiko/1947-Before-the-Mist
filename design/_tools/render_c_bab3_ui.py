"""Reference C — UI kit for the five new chapter 3 minigames (friend's design doc).

A1 Beban dan Keseimbangan · A2 Alihkan Perhatian · B1 Pastikan Kosong ·
B2 Jejak Bensin · B3 Lari Sebelum Subuh. Plus 5 mockups.

Usage: python render_c_bab3_ui.py <fonts_dir> <out_root=design/main_menu> <game_dir> <a2_raw_png>
Output: <out_root>/ref_C_peta_kota_terbakar/minigame_bab3/*.png
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

A2_RAW = sys.argv[4]
sys.argv = sys.argv[:4]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_c_props as PR  # noqa: E402  (must come first: reads argv[3])
import render_c_minigame_ui as U  # noqa: E402

T, M = U.T, U.M
R = T.R
DIR = T.DIR
SUB = "minigame_bab3"
W, H = 1920, 1080
BONE, INK, VERM, EMBER, AMBER, SAGE, DANGER, MUTED = U.BONE, U.INK, U.VERM, U.EMBER, U.AMBER, U.SAGE, U.DANGER, U.MUTED
SIL = (14, 12, 13)
S = 4
OUT = {}


def save(img, name):
    OUT[name] = img
    R.save(img, DIR, SUB, name + ".png")


def charcoal_img(w, h, seed, a=.95):
    return R.to_img(M.charcoal(w, h, seed), np.ones((h, w), np.float32) * a)


def down(img, w, h):
    return img.resize((w, h), Image.LANCZOS)


# ============================================================================ shared
def keycap(kind, pressed):
    w = h = 96
    img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    off = 5 * S if pressed else 0
    if not pressed:
        d.rounded_rectangle([5 * S, 12 * S, (w - 5) * S, (h - 3) * S], radius=12 * S, fill=(15, 13, 12, 255))
    face = (EMBER if pressed else (52, 48, 44)) + (255,)
    d.rounded_rectangle([5 * S, 5 * S + off, (w - 5) * S, (h - 12) * S + off], radius=12 * S, fill=face, outline=BONE + (220,), width=2 * S)
    cx, cy = w * S / 2, (h - 7) * S / 2 + off
    if kind in ("kiri", "kanan"):
        sgn = -1 if kind == "kiri" else 1
        pts = [(cx + sgn * 20 * S, cy), (cx - sgn * 4 * S, cy - 18 * S), (cx - sgn * 4 * S, cy - 7 * S),
               (cx - sgn * 20 * S, cy - 7 * S), (cx - sgn * 20 * S, cy + 7 * S), (cx - sgn * 4 * S, cy + 7 * S), (cx - sgn * 4 * S, cy + 18 * S)]
        d.polygon(pts, fill=BONE + (255,))
    else:
        d.text((cx, cy), kind.upper(), font=R.font("WorkSans-Bold.ttf", 40 * S), fill=BONE + (255,), anchor="mm")
    return down(img, w, h)


def medallion(draw_fn, dim=False, size=112, seed=1):
    n = size * S
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    disc = Image.new("L", (n, n), 0)
    ImageDraw.Draw(disc).ellipse([2 * S, 2 * S, n - 2 * S, n - 2 * S], fill=255)
    img.paste(charcoal_img(n, n, 700 + seed), (0, 0), disc)
    d = ImageDraw.Draw(img)
    d.ellipse([3 * S, 3 * S, n - 3 * S, n - 3 * S], outline=BONE + (200,), width=3 * S)
    d.ellipse([10 * S, 10 * S, n - 10 * S, n - 10 * S], outline=BONE + (70,), width=S)
    p = U.Pen(size, size)
    draw_fn(p)
    icon = p.img
    img.alpha_composite(icon)
    if dim:
        shade = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shade)
        sd.pieslice([3 * S, 3 * S, n - 3 * S, n - 3 * S], -90, 150, fill=(10, 9, 8, 170))
        img = Image.alpha_composite(img, Image.composite(shade, Image.new("RGBA", (n, n), (0, 0, 0, 0)), disc))
    return down(img, size, size)


def frame_bar(w, h, seed):
    img = charcoal_img(w, h, seed)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], outline=BONE + (150,), width=2)
    d.line([(6, 6), (40, 6)], fill=VERM + (255,), width=3)
    return img


# ============================================================================ A1
def a1_background():
    s = 2
    w, h = W * s, H * s
    arr = PR.vgrad(h, w, [(0, (12, 12, 22)), (.45, (40, 24, 30)), (.7, (110, 46, 32)), (1, (30, 16, 16))])
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    ys = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    glow = np.exp(-(((xs - .05) / .35) ** 2 + ((ys - .72) / .22) ** 2)) * .7
    arr = arr * (1 - glow[..., None]) + np.array([200, 80, 36], np.float32) * glow[..., None]
    far = PR.ridge(w, .52 * h, 26 * s, 31) + np.linspace(60 * s, -140 * s, w)
    arr = PR.fill_below(arr, far, (34, 22, 30))
    img = R.to_img(arr)
    d = ImageDraw.Draw(img)
    rr = np.random.default_rng(7)
    # mid bamboo groves along the slope
    ground = (np.linspace(.80, .56, w) * h).astype(np.float32) + PR.ridge(w, 0, 8 * s, 32)
    for x in range(0, w, 90 * s):
        if rr.random() < .55:
            for k in range(3):
                bx = x + rr.integers(-30, 30) * s
                PR.bamboo(d, bx, ground[min(w - 1, max(0, bx))] - 6 * s, rr.uniform(.35, .6) * h, rr.uniform(-80, 80) * s,
                          (22, 16, 20, 255), 7 * s, int(rr.integers(0, 9999)))
    arr = PR.fill_below(np.asarray(img.convert("RGB"), np.float32), ground, (20, 14, 14))
    img = R.to_img(arr)
    d = ImageDraw.Draw(img)
    # the path: a lighter earthen band on top of the ground line
    top = ground - 4 * s
    pts_top = [(x, top[x]) for x in range(0, w, 8)]
    pts_bot = [(x, top[x] + 34 * s) for x in range(w - 1, -1, -8)]
    d.polygon(pts_top + pts_bot, fill=(62, 44, 36, 255))
    for _ in range(260):  # stones
        x = int(rr.random() * (w - 1))
        y = top[x] + rr.random() * 30 * s
        r = rr.random() * 4 * s + s
        d.ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=(86, 66, 54, 255))
    PR.grass(d, top + 34 * s, (14, 10, 10, 255), density=1300, hmax=34 * s, seed=33)
    # torches: bamboo pole stuck in the verge, small flame, soft warm pool
    img = img.convert("RGBA")
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    flame = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(flame)
    d = ImageDraw.Draw(img)
    for fx in (.22, .64):
        x = int(fx * w)
        y = top[x] + 26 * s
        tipx, tipy = x - 8 * s, y - 150 * s
        d.line([(x, y), (tipx, tipy)], fill=(70, 52, 30, 255), width=7 * s)
        d.line([(tipx - 6 * s, tipy + 14 * s), (tipx + 6 * s, tipy + 14 * s)], fill=(40, 30, 20, 255), width=5 * s)
        gd.ellipse([tipx - 120 * s, tipy - 90 * s, tipx + 120 * s, tipy + 150 * s], fill=EMBER + (70,))
        fd.polygon([(tipx - 10 * s, tipy + 4 * s), (tipx - 4 * s, tipy - 26 * s), (tipx + 2 * s, tipy - 40 * s),
                    (tipx + 8 * s, tipy - 20 * s), (tipx + 10 * s, tipy + 4 * s)], fill=(255, 150, 60, 255))
        fd.polygon([(tipx - 5 * s, tipy + 2 * s), (tipx, tipy - 22 * s), (tipx + 5 * s, tipy + 2 * s)], fill=(255, 226, 160, 255))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(40 * s)))
    img = Image.alpha_composite(img, flame.filter(ImageFilter.GaussianBlur(1.5 * s)))
    img = img.resize((W, H), Image.LANCZOS)
    return PR.grain_overlay(img, 6, 301), (ground / s)[::s][:W]


def a1_carrier():
    """Side-view silhouette layers on one 360x420 canvas: body, left & right bundles."""
    w, h = 360, 420
    layers = {}
    for name in ("badan", "buntelan_kiri", "buntelan_kanan"):
        img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        c = SIL + (255,)
        if name == "badan":
            cx = 185
            d.ellipse([(cx - 22) * S, 52 * S, (cx + 22) * S, 98 * S], fill=c)                    # head
            d.rounded_rectangle([(cx - 21) * S, 40 * S, (cx + 19) * S, 64 * S], radius=3 * S, fill=c)  # peci
            d.rectangle([(cx - 8) * S, 92 * S, (cx + 8) * S, 114 * S], fill=c)                    # neck
            d.polygon([((cx - 34) * S, 118 * S), ((cx + 30) * S, 112 * S), ((cx + 26) * S, 180 * S),
                       ((cx + 22) * S, 252 * S), ((cx - 26) * S, 254 * S), ((cx - 30) * S, 180 * S)], fill=c)
            d.ellipse([(cx - 40) * S, 108 * S, (cx - 14) * S, 136 * S], fill=c)            # back shoulder
            d.ellipse([(cx + 8) * S, 104 * S, (cx + 36) * S, 132 * S], fill=c)             # front shoulder
            d.line([((cx - 30) * S, 130 * S), ((cx - 44) * S, 190 * S), ((cx - 36) * S, 236 * S)], fill=c, width=15 * S, joint="curve")  # back arm swinging
            d.line([((cx - 10) * S, 248 * S), ((cx - 46) * S, 330 * S), ((cx - 60) * S, 408 * S)], fill=c, width=22 * S, joint="curve")
            d.line([((cx + 12) * S, 248 * S), ((cx + 30) * S, 330 * S), ((cx + 52) * S, 404 * S)], fill=c, width=22 * S, joint="curve")
            d.ellipse([(cx - 76) * S, 398 * S, (cx - 44) * S, 414 * S], fill=c)
            d.ellipse([(cx + 40) * S, 394 * S, (cx + 72) * S, 410 * S], fill=c)
            d.line([((cx + 18) * S, 124 * S), ((cx + 40) * S, 104 * S), ((cx + 34) * S, 92 * S)], fill=c, width=16 * S, joint="curve")  # arm to pole
            d.line([(18 * S, 98 * S), (342 * S, 88 * S)], fill=(52, 38, 26, 255), width=9 * S)  # carrying pole
            d.line([(18 * S, 98 * S), (342 * S, 88 * S)], fill=(BONE[0], BONE[1], BONE[2], 60), width=2 * S)
        else:
            x = 36 if name == "buntelan_kiri" else 326
            yp = 98 if name == "buntelan_kiri" else 88
            d.line([(x * S, yp * S), ((x - 6) * S, (yp + 46) * S)], fill=(60, 46, 30, 255), width=3 * S)
            d.line([(x * S, yp * S), ((x + 6) * S, (yp + 46) * S)], fill=(60, 46, 30, 255), width=3 * S)
            d.ellipse([(x - 34) * S, (yp + 40) * S, (x + 34) * S, (yp + 116) * S], fill=(46, 34, 28, 255))
            d.polygon([((x - 10) * S, (yp + 44) * S), (x * S, (yp + 30) * S), ((x + 10) * S, (yp + 44) * S)], fill=(46, 34, 28, 255))
            for k in range(3):
                d.arc([(x - 30 + k * 6) * S, (yp + 50 + k * 14) * S, (x + 30 - k * 6) * S, (yp + 110 - k * 4) * S], 200, 340, fill=(90, 70, 52, 255), width=2 * S)
        a = img.getchannel("A").filter(ImageFilter.GaussianBlur(3 * S)).point(lambda v: 255 if v > 110 else int(v * 2.3))
        img.putalpha(a)
        layers[name] = down(img, w, h)
    return layers


def a1_bar():
    w, h = 900, 70
    img = frame_bar(w, h, 310)
    a = np.asarray(img, np.float32)
    xs = np.linspace(0, 1, w, dtype=np.float32)
    dist = np.abs(xs - .5)
    col = np.zeros((w, 3), np.float32)
    safe = dist <= .2
    col[safe] = SAGE
    col[~safe] = np.array(AMBER, np.float32) * (1 - np.clip((dist[~safe] - .2) / .3, 0, 1))[:, None] + np.array(DANGER, np.float32) * np.clip((dist[~safe] - .2) / .3, 0, 1)[:, None]
    band = slice(22, 48)
    a[band, 14:w - 14, :3] = a[band, 14:w - 14, :3] * .35 + col[None, 14:w - 14] * .65
    img = Image.fromarray(a.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(img)
    for fx in (.3, .7):
        d.line([(int(w * fx), 16), (int(w * fx), 54)], fill=BONE + (230,), width=3)
    for k in range(0, 21):
        x = 14 + k * (w - 28) / 20
        d.line([(x, 48), (x, 54 if k % 5 else 58)], fill=BONE + (120,), width=1)
    return img


def a1_marker():
    w, h = 44, 96
    p = U.Pen(w, h)
    d = p.d
    d.polygon([(w * S / 2, 6 * S), (w * S / 2 + 14 * S, 22 * S), (w * S / 2, 38 * S), (w * S / 2 - 14 * S, 22 * S)], fill=EMBER + (255,), outline=BONE + (255,))
    d.line([(w * S / 2, 38 * S), (w * S / 2, 90 * S)], fill=BONE + (255,), width=5 * S)
    return p.out()


def buntelan_icon(kind, lost):
    def draw(p):
        col = MUTED if lost else BONE
        p.ellipse(50, 60, 30, 26, col=col, w=5)
        p.poly([(40, 36), (50, 22), (60, 36)], col=col, w=4)
        if kind == "makanan":
            p.ellipse(42, 62, 6, 9, col=AMBER if not lost else MUTED, w=0, fill=AMBER if not lost else MUTED)
            p.ellipse(58, 64, 6, 9, col=AMBER if not lost else MUTED, w=0, fill=AMBER if not lost else MUTED)
            p.line([(36, 74), (64, 74)], col, 3)
        else:
            for k in range(3):
                p.line([(30 + k * 4, 52 + k * 9), (70 - k * 4, 52 + k * 9)], (120, 146, 168) if not lost else MUTED, 4)
        if lost:
            p.line([(22, 84), (80, 26)], DANGER, 7)
    return medallion(draw, dim=False, size=120, seed=10 if kind == "makanan" else 11)


# ============================================================================ A2
def a2_scene():
    img = Image.open(A2_RAW).convert("RGB").resize((W, H), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    arr = np.asarray(img, np.float32) + np.random.default_rng(42).normal(0, 3.2, (H, W, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def adik_face(scared):
    def draw(p):
        p.ellipse(50, 54, 26, col=BONE, w=4)
        p.ellipse(22, 40, 8, col=BONE, w=3)
        p.ellipse(78, 40, 8, col=BONE, w=3)
        if scared:
            p.ellipse(41, 52, 4, 5, col=BONE, w=0, fill=BONE)
            p.ellipse(59, 52, 4, 5, col=BONE, w=0, fill=BONE)
            p.line([(34, 42), (46, 46)], BONE, 3)
            p.line([(66, 42), (54, 46)], BONE, 3)
            p.ellipse(50, 68, 5, 6, col=BONE, w=3)
            p.line([(66, 58), (66, 66)], (150, 190, 230), 3)
        else:
            p.arc(41, 54, 5, 200, 340, BONE, 3)
            p.arc(59, 54, 5, 200, 340, BONE, 3)
            p.arc(50, 60, 12, 20, 160, BONE, 4)
            p.ellipse(36, 64, 4, 3, col=(234, 160, 142), w=0, fill=(234, 160, 142))
            p.ellipse(64, 64, 4, 3, col=(234, 160, 142), w=0, fill=(234, 160, 142))
    return medallion(draw, size=96, seed=20 if scared else 21)


def aksi_burung(p):
    p.ellipse(52, 52, 18, 14, col=BONE, w=4)
    p.ellipse(68, 42, 9, col=BONE, w=4)
    p.poly([(77, 42), (88, 45), (77, 48)], col=AMBER, w=0, fill=AMBER)
    p.poly([(36, 50), (16, 40), (30, 58)], col=BONE, w=4)
    p.line([(46, 66), (44, 78)], BONE, 3)
    p.line([(56, 66), (58, 78)], BONE, 3)
    p.line([(20, 80), (84, 80)], (120, 90, 60), 5)


def aksi_tangan(p):
    p.poly([(22, 64), (40, 46), (58, 46), (66, 52), (58, 60), (46, 60)], col=BONE, w=4)
    p.poly([(78, 40), (64, 58), (54, 64), (60, 70), (72, 66), (84, 52)], col=AMBER, w=4)
    p.line([(26, 70), (34, 78)], BONE, 3)


def aksi_telinga(p):
    p.arc(50, 44, 22, 160, 380, BONE, 5)
    p.line([(68, 52), (60, 68), (54, 80), (44, 82)], BONE, 5)
    p.arc(50, 46, 10, 190, 360, BONE, 4)
    p.rect(18, 30, 28, 66, col=AMBER, w=4, r=4)
    p.rect(72, 30, 82, 66, col=AMBER, w=4, r=4)
    p.arc(50, 34, 32, 200, 340, AMBER, 4)


def burung(frame):
    w, h = 130, 100
    p = U.Pen(w, h)
    c = (24, 18, 18)
    rim = EMBER
    if frame == 1:
        p.ellipse(50, 58, 18, 12, col=rim, w=2, fill=c)
        p.ellipse(66, 46, 9, col=rim, w=2, fill=c)
        p.poly([(74, 46), (84, 48), (74, 51)], col=AMBER, w=0, fill=AMBER)
        p.poly([(34, 56), (14, 48), (28, 64)], col=rim, w=2, fill=c)
        p.ellipse(68, 44, 1.6, col=AMBER, w=0, fill=AMBER)
    else:
        p.ellipse(50, 58, 18, 12, col=rim, w=2, fill=c)
        p.ellipse(66, 46, 9, col=rim, w=2, fill=c)
        p.poly([(74, 46), (84, 48), (74, 51)], col=AMBER, w=0, fill=AMBER)
        p.poly([(44, 52), (30, 14), (58, 46)], col=rim, w=2, fill=c)
        p.poly([(52, 52), (66, 18), (62, 50)], col=rim, w=2, fill=c)
    p.line([(46, 70), (44, 80)], c, 3)
    p.line([(54, 70), (56, 80)], c, 3)
    return p.out()


def siulan():
    w = h = 150
    p = U.Pen(w, h)
    for i, r in enumerate((44, 32, 20)):
        p.arc(50, 70, r, 200, 340, AMBER, 5 - i)
    p.line([(76, 10), (54, 52)], AMBER, 4)
    p.poly([(50, 60), (46, 48), (58, 52)], col=AMBER, w=0, fill=AMBER)
    p.text(50, 86, "!", 26, DANGER, font="Gloock-Regular.ttf")
    return p.out()


# ============================================================================ B1 / B2 station plan
MAP = (160, 110, 1760, 970)   # outer walls
ROOMS = {  # name: (x0, y0, x1, y1)
    "RUANG TUNGGU": (160, 110, 900, 600),
    "RUANG TIKET": (900, 110, 1340, 470),
    "GUDANG": (1340, 110, 1760, 560),
    "RUANG SINYAL": (160, 600, 560, 970),
    "LORONG": (560, 600, 1340, 970),
    "KANTOR KEPALA STASIUN": (1340, 560, 1760, 970),
}
DOORS = [  # (x0, y0, x1, y1) openings cut in internal walls
    (700, 588, 800, 612),     # tunggu <-> lorong
    (888, 300, 912, 400),     # tunggu <-> tiket
    (1050, 458, 1150, 482),   # tiket <-> lorong
    (1328, 300, 1352, 400),   # tiket <-> gudang
    (548, 760, 572, 860),     # sinyal <-> lorong
    (1328, 760, 1352, 860),   # lorong <-> kantor
    (1440, 548, 1540, 572),   # gudang <-> kantor
]
PINTU_SAMPING = (1020, 970)
SUDUT_BARAT = (220, 170)
KUNCI = {"balok_penyangga": (540, 350), "meja_loket": (1120, 220), "lantai_pintu": (1020, 905)}
FURNITURE = [
    ("bench", (240, 220, 600, 260)), ("bench", (240, 430, 600, 470)), ("pillar", (520, 330, 560, 370)),
    ("counter", (930, 180, 1310, 240)),
    ("crates", (1380, 150, 1520, 270)), ("crates", (1600, 150, 1720, 230)), ("sacks", (1600, 400, 1720, 520)),
    ("levers", (200, 660, 520, 720)), ("desk", (1560, 640, 1720, 740)), ("cot", (1380, 820, 1560, 930)),
    ("bench", (620, 640, 820, 680)), ("trolley", (1150, 640, 1290, 720)),
]


def wood_floor(w, h, seed):
    rr = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    plank = 26.0
    row = np.floor(yy / plank)
    offs = (row * 137.0) % 300
    seam_y = (yy % plank) < 2
    seam_x = ((xx + offs) % 300) < 2
    grain = R.fbm(w, h, seed, ((60, .5), (200, .5)))
    tone = (np.sin(row * 1.7) * .5 + .5) * .12
    # brighter planks (x1.2) so the plan still reads outside the lantern circle
    base = np.array([96, 70, 46], np.float32) * 1.2 * (.82 + .3 * grain[..., None] + tone[..., None])
    base[seam_y | seam_x] *= .55
    return base


def station_plan():
    arr = M.charcoal(W, H, 820) * .7
    x0, y0, x1, y1 = MAP
    floor = wood_floor(x1 - x0, y1 - y0, 821)
    arr[y0:y1, x0:x1] = floor
    img = R.to_img(arr).convert("RGBA")
    d = ImageDraw.Draw(img)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([x0, y0, x1, y1], fill=255)
    wall = (30, 26, 24, 255)
    edge = BONE + (150,)
    # internal walls (room borders)
    lines = set()
    for (a, b, c, e) in ROOMS.values():
        for seg in (((a, b), (c, b)), ((c, b), (c, e)), ((a, e), (c, e)), ((a, b), (a, e))):
            lines.add(seg)
    for (p0, p1) in lines:
        d.line([p0, p1], fill=wall, width=22)
        md.line([p0, p1], fill=0, width=22)
    # door openings
    for (a, b, c, e) in DOORS:
        crop = Image.fromarray(floor[max(0, b - y0):e - y0, max(0, a - x0):c - x0].astype(np.uint8)).convert("RGBA")
        img.paste(crop, (a, b))
        md.rectangle([a, b, c, e], fill=255)
    # outer wall with side door gap
    px, py = PINTU_SAMPING
    d.rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], outline=wall, width=28)
    md.rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], outline=0, width=28)
    d.rectangle([px - 60, y1 - 14, px + 60, y1 + 14], fill=(60, 44, 30, 255))
    # furniture
    for kind, (a, b, c, e) in FURNITURE:
        if kind == "bench":
            d.rectangle([a, b, c, e], fill=(58, 40, 28, 255), outline=(20, 16, 14, 255), width=3)
            for x in range(a + 20, c, 40):
                d.line([(x, b), (x, e)], fill=(40, 28, 20, 255), width=2)
        elif kind == "pillar":
            d.rectangle([a, b, c, e], fill=(70, 52, 36, 255), outline=(20, 16, 14, 255), width=3)
            d.line([(a, b), (c, e)], fill=(40, 30, 22, 255), width=2)
        elif kind == "counter":
            d.rectangle([a, b, c, e], fill=(74, 50, 32, 255), outline=(20, 16, 14, 255), width=4)
            for x in range(a + 40, c, 70):
                d.rectangle([x, b + 10, x + 30, e - 10], outline=(150, 120, 70, 255), width=2)
        elif kind == "crates":
            for cx in range(a, c - 50, 64):
                for cy in range(b, e - 50, 64):
                    d.rectangle([cx, cy, cx + 58, cy + 58], fill=(92, 70, 44, 255), outline=(30, 22, 16, 255), width=3)
                    d.line([(cx, cy), (cx + 58, cy + 58)], fill=(60, 44, 28, 255), width=2)
        elif kind == "sacks":
            for k in range(6):
                cx = a + 20 + (k % 3) * 36
                cy = b + 20 + (k // 3) * 50
                d.ellipse([cx - 22, cy - 26, cx + 22, cy + 26], fill=(150, 128, 92, 255), outline=(60, 48, 32, 255), width=2)
        elif kind == "levers":
            d.rectangle([a, b, c, e], fill=(50, 50, 52, 255), outline=(20, 20, 20, 255), width=3)
            for x in range(a + 20, c - 10, 34):
                d.line([(x, b + 30), (x + 10, b - 10)], fill=(180, 60, 40, 255) if (x // 34) % 2 else (190, 180, 160, 255), width=6)
        elif kind == "desk":
            d.rectangle([a, b, c, e], fill=(84, 58, 36, 255), outline=(20, 16, 14, 255), width=3)
            d.rectangle([a + 50, e + 10, a + 100, e + 50], fill=(60, 42, 28, 255), outline=(20, 16, 14, 255), width=3)  # chair
            d.ellipse([c - 40, b + 14, c - 14, b + 40], fill=(255, 196, 110, 255))  # oil lamp
        elif kind == "cot":
            d.rectangle([a, b, c, e], fill=(120, 110, 96, 255), outline=(30, 26, 22, 255), width=3)
            d.ellipse([a + 10, b + 30, a + 50, b + 80], fill=(150, 140, 120, 255))
        elif kind == "trolley":
            d.rectangle([a, b, c, e], fill=(70, 60, 50, 255), outline=(20, 18, 16, 255), width=3)
            for wx in (a + 10, c - 30):
                d.ellipse([wx, e - 6, wx + 20, e + 14], fill=(30, 26, 24, 255))
        if kind not in ("pillar",):
            md.rectangle([a, b, c, e], fill=0)
        else:
            md.rectangle([a, b, c, e], fill=0)
    # room labels (map annotations)
    f = R.font("IBMPlexMono-Regular.ttf", 20)
    for name, (a, b, c, e) in ROOMS.items():
        if name == "LORONG":
            continue
        tw = R.tracked_width(d, name, f, 3)
        lx, ly = (a + c) / 2 - tw / 2, e - 50
        d.rectangle([lx - 10, ly - 5, lx + tw + 10, ly + 29], fill=(20, 17, 15, 225), outline=BONE + (110,), width=1)
        R.tracked(d, (lx, ly), name, f, BONE + (255,), 3)
    # title strip
    ft = R.font("IBMPlexMono-Regular.ttf", 16)
    R.tracked(d, (x0, 60), "DENAH STASIUN BARAT  ·  PURWOKERTO  ·  SKALA 1 : 200", ft, BONE + (170,), 3)
    d.line([(x0, 90), (x1, 90)], fill=BONE + (70,), width=1)
    return img.convert("RGB"), mask


def lantern_overlay():
    w, h = 3840, 2160
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.sqrt((xx - w / 2) ** 2 + (yy - h / 2) ** 2)
    # outside the circle the plan stays faintly visible (.72) so room shapes and labels can be read
    a = np.clip((dist - 190) / 150, 0, 1) * .72
    warm = np.clip(1 - dist / 330, 0, 1) * .18
    col = np.zeros((h, w, 3), np.float32) + np.array([6, 5, 8], np.float32)
    col = col * (1 - warm[..., None]) + np.array([255, 180, 90], np.float32) * warm[..., None]
    alpha = np.maximum(a, warm)
    return R.to_img(col, alpha)


def ikon_cek():
    w = h = 96
    p = U.Pen(w, h)
    p.ellipse(50, 50, 40, col=SAGE, w=6)
    p.line([(28, 52), (44, 68), (74, 34)], SAGE, 9)
    return p.out()


def karcis():
    w = h = 110
    p = U.Pen(w, h)
    for k, (dx, dy, rot) in enumerate(((0, 0, 0), (6, -8, 0), (12, -16, 0))):
        p.rect(18 + dx, 40 + dy, 78 + dx, 74 + dy, col=INK, w=2, fill=(226, 206, 160, 255))
        p.line([(30 + dx, 52 + dy), (66 + dx, 52 + dy)], (120, 90, 60), 2)
        p.line([(30 + dx, 60 + dy), (56 + dx, 60 + dy)], (120, 90, 60), 2)
        p.ellipse(70 + dx, 57 + dy, 3, col=VERM, w=0, fill=VERM)
    return p.out()


def sandal():
    w = h = 96
    p = U.Pen(w, h)
    for dx in (34, 64):
        p.ellipse(dx, 52, 12, 26, col=BONE, w=3, fill=(70, 52, 36, 255))
        p.arc(dx, 40, 9, 200, 340, (150, 60, 40), 4)
    return p.out()


def cahaya_pintu():
    w, h = 220, 40
    a = np.zeros((h, w), np.float32)
    xs = np.linspace(-1, 1, w, dtype=np.float32)[None, :]
    ys = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    a = np.clip(1 - np.abs(xs) ** 3, 0, 1) * np.clip(1 - ys * 1.2, 0, 1) * .9
    col = np.ones((h, w, 3), np.float32) * np.array([255, 190, 100], np.float32)
    return R.to_img(col, a)


def marker_sudut():
    w = h = 120
    p = U.Pen(w, h)
    p.glow(50, 54, 30, AMBER, 120, 6)
    p.line([(40, 86), (40, 18)], BONE, 5)
    p.poly([(40, 18), (76, 30), (40, 44)], col=BONE, w=0, fill=EMBER)
    p.ellipse(40, 86, 14, 5, col=BONE, w=3)
    return p.out()


def marker_pintu():
    w = h = 120
    p = U.Pen(w, h)
    p.rect(30, 20, 70, 82, col=BONE, w=5)
    p.ellipse(62, 54, 3, col=BONE, w=0, fill=BONE)
    p.line([(50, 96), (50, 86)], EMBER, 5)
    p.poly([(40, 88), (50, 98), (60, 88)], col=EMBER, w=0, fill=EMBER)
    return p.out()


def titik_kunci(frame):
    w = h = 120
    p = U.Pen(w, h)
    r = 30 if frame == 1 else 38
    a = 220 if frame == 1 else 120
    p.glow(50, 50, r + 6, EMBER, a // 2, 6)
    p.ellipse(50, 50, r, col=AMBER, w=4)
    p.ellipse(50, 50, 8, col=AMBER, w=0, fill=AMBER)
    return p.out()


def jejak_bensin():
    w = h = 40
    p = U.Pen(w, h)
    p.ellipse(50, 50, 40, 34, col=(24, 22, 26), w=0, fill=(30, 28, 34, 210))
    p.ellipse(40, 40, 14, 8, col=(120, 140, 170), w=0, fill=(120, 140, 170, 90))
    return p.out()


def api(frame):
    w, h = 72, 110
    p = U.Pen(w, h)
    sway = (-6, 0, 6)[frame - 1]
    p.glow(50, 70, 34, EMBER, 160, 8)
    p.poly([(26, 92), (34 + sway, 50), (50 + sway, 8), (62 + sway, 46), (74, 92)], col=EMBER, w=0, fill=EMBER)
    p.poly([(38, 92), (44 + sway, 64), (52 + sway, 36), (58 + sway, 64), (62, 92)], col=AMBER, w=0, fill=AMBER)
    p.poly([(46, 92), (50 + sway, 72), (54, 92)], col=(255, 236, 190), w=0, fill=(255, 236, 190))
    return p.out()


def ikon_jeriken():
    def draw(p):
        p.poly([(28, 84), (28, 36), (42, 24), (74, 24), (74, 84)], col=BONE, w=5)
        p.rect(54, 14, 66, 24, col=BONE, w=4)
        p.line([(36, 46), (66, 76)], VERM, 4)
        p.line([(36, 76), (66, 46)], VERM, 4)
    return medallion(draw, size=96, seed=30)


# ============================================================================ B3
def b3_sky(dawn):
    if dawn:
        arr = PR.vgrad(H, W, [(0, (96, 108, 140)), (.35, (190, 170, 170)), (.5, (246, 206, 160)), (1, (120, 110, 110))])
    else:
        arr = PR.vgrad(H, W, [(0, (10, 12, 22)), (.35, (26, 26, 44)), (.5, (70, 40, 50)), (1, (20, 16, 20))])
    n = R.fbm(W, H, 901 + dawn, ((5, .6), (15, .4)))
    ys = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    cloud = np.clip((n - .5) * 2, 0, 1) * np.clip((.45 - ys) / .45, 0, 1) * .35
    ccol = np.array([230, 200, 190] if dawn else [60, 50, 70], np.float32)
    arr = arr * (1 - cloud[..., None]) + ccol * cloud[..., None]
    return R.to_img(arr)


def b3_path():
    s = 2
    w, h = W * s, H * s
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    hz = int(.48 * h)
    vx = .5 * w
    d.rectangle([0, hz, w, h], fill=(22, 18, 18, 255))
    # perspective path
    path = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pd = ImageDraw.Draw(path)
    pd.polygon([(vx - 30 * s, hz), (vx + 30 * s, hz), (w * .86, h), (w * .14, h)], fill=(74, 56, 44, 255))
    img = Image.alpha_composite(img, path.filter(ImageFilter.GaussianBlur(3 * s)))
    d = ImageDraw.Draw(img)
    # lane ruts
    for f in (1 / 3, 2 / 3):
        bx = w * .14 + (w * .72) * f
        d.line([(vx - 30 * s + 60 * s * f, hz), (bx, h)], fill=(54, 40, 32, 255), width=4 * s)
    rr = np.random.default_rng(55)
    for _ in range(500):
        t = rr.random() ** 1.6
        y = hz + t * (h - hz)
        half = (30 * s + (w * .36 - 30 * s) * t)
        x = vx + (rr.random() * 2 - 1) * half
        r = (1 + 5 * t) * s * rr.random()
        d.ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=(96, 76, 60, 255))
    # vegetation walls
    for side in (-1, 1):
        for k in range(26):
            t = rr.random()
            y = hz + t * (h - hz)
            x = vx + side * (40 * s + (w * .38) * t) + side * rr.random() * 80 * s
            PR.bamboo(d, x, y + 10 * s, (.25 + .55 * t) * h, side * rr.uniform(20, 120) * s, (16, 12, 14, 255), int((3 + 8 * t) * s), int(rr.integers(0, 9999)))
        gx = np.arange(w)
        edge = np.where(gx < vx, hz + (vx - gx) / (vx - w * .14) * (h - hz), hz + (gx - vx) / (w * .86 - vx) * (h - hz))
    # far hill and posko tents at the top of the path
    d.polygon([(vx - 400 * s, hz), (vx - 120 * s, hz - 60 * s), (vx + 160 * s, hz - 40 * s), (vx + 420 * s, hz)], fill=(28, 22, 26, 255))
    for dx in (-40, 10, 50):
        x = vx + dx * s
        d.polygon([(x - 14 * s, hz), (x, hz - 16 * s), (x + 14 * s, hz)], fill=(60, 58, 50, 255))
    out = img.resize((W, H), Image.LANCZOS)
    return out


def runner(frame):
    w, h = 300, 420
    img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = SIL + (255,)
    cx = 150
    d.ellipse([(cx - 26) * S, 30 * S, (cx + 26) * S, 86 * S], fill=c)
    d.rounded_rectangle([(cx - 25) * S, 18 * S, (cx + 25) * S, 44 * S], radius=3 * S, fill=c)
    d.polygon([((cx - 46) * S, 100 * S), ((cx + 46) * S, 100 * S), ((cx + 36) * S, 250 * S), ((cx - 36) * S, 250 * S)], fill=c)
    lead = 1 if frame == 1 else -1
    d.line([((cx - 20) * S, 246 * S), ((cx - 20 - 14 * lead) * S, 330 * S), ((cx - 22) * S, 410 * S if lead > 0 else 380 * S)], fill=c, width=28 * S, joint="curve")
    d.line([((cx + 20) * S, 246 * S), ((cx + 20 + 14 * lead) * S, 330 * S), ((cx + 22) * S, 380 * S if lead > 0 else 410 * S)], fill=c, width=28 * S, joint="curve")
    d.line([((cx - 44) * S, 110 * S), ((cx - 62) * S, (170 + 30 * lead) * S)], fill=c, width=20 * S)
    d.line([((cx + 44) * S, 110 * S), ((cx + 62) * S, (170 - 30 * lead) * S)], fill=c, width=20 * S)
    d.ellipse([(cx - 58) * S, 92 * S, (cx - 18) * S, 132 * S], fill=c)
    d.ellipse([(cx + 18) * S, 92 * S, (cx + 58) * S, 132 * S], fill=c)
    d.rectangle([(cx - 10) * S, 80 * S, (cx + 10) * S, 104 * S], fill=c)
    img.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(4 * S)).point(lambda v: 255 if v > 110 else int(v * 2.3)))
    rim = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(rim).rectangle([0, 0, w * S, h * S], fill=EMBER + (255,))
    a = img.getchannel("A")
    edge = a.filter(ImageFilter.MaxFilter(9)).point(lambda v: v)  # slight outer rim
    rim.putalpha(Image.eval(edge, lambda v: v // 4))
    out = Image.alpha_composite(rim, img)
    return down(out, w, h)


def puing(kind):
    w = h = 140
    p = U.Pen(w, h)
    if kind == "balok":
        p.poly([(14, 60), (80, 34), (88, 48), (22, 74)], col=(30, 20, 16), w=3, fill=(70, 46, 30, 255))
        p.glow(80, 40, 12, EMBER, 220, 4)
        p.poly([(76, 30), (88, 28), (92, 42), (84, 50)], col=EMBER, w=0, fill=EMBER)
        p.line([(30, 56), (70, 40)], (40, 26, 18), 2)
    elif kind == "genteng":
        p.poly([(20, 40), (76, 30), (84, 66), (28, 76)], col=(60, 24, 16), w=3, fill=(160, 70, 44, 255))
        p.arc(50, 52, 24, 200, 330, (100, 40, 26), 3)
        p.line([(46, 36), (54, 70)], (40, 20, 14), 3)
    else:
        p.poly([(22, 70), (30, 38), (56, 24), (80, 40), (84, 68), (54, 80)], col=(30, 26, 24), w=3, fill=(96, 86, 76, 255))
        p.line([(40, 40), (52, 60)], (60, 54, 48), 3)
    return p.out()


def bayangan():
    w, h = 180, 60
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    a = np.clip(1 - d, 0, 1) ** .7 * .75
    col = np.zeros((h, w, 3), np.float32) + np.array([40, 6, 4], np.float32)
    img = R.to_img(col, a)
    dd = ImageDraw.Draw(img)
    dd.ellipse([4, 4, w - 4, h - 4], outline=DANGER + (200,), width=3)
    return img


def ikon_posko():
    w = h = 90
    p = U.Pen(w, h)
    p.poly([(14, 78), (50, 26), (86, 78)], col=BONE, w=5)
    p.line([(50, 26), (50, 78)], BONE, 3)
    p.line([(50, 26), (50, 12)], BONE, 3)
    p.poly([(50, 12), (68, 16), (50, 22)], col=VERM, w=0, fill=VERM)
    return p.out()


def ikon_pelari():
    w = h = 70
    p = U.Pen(w, h)
    p.ellipse(56, 18, 9, col=AMBER, w=0, fill=AMBER)
    p.line([(52, 30), (42, 56)], AMBER, 8)
    p.line([(42, 56), (58, 72), (56, 90)], AMBER, 7)
    p.line([(42, 56), (28, 74), (14, 76)], AMBER, 7)
    p.line([(50, 36), (68, 48)], AMBER, 6)
    p.line([(48, 38), (30, 44)], AMBER, 6)
    return p.out()


# ============================================================================ mockups
def frame_box(img, x, y, w, h):
    U.frame_box(img, x, y, w, h)


def lab(d, x, y, t, size=22, col=BONE, font="WorkSans-Regular.ttf", anchor="la"):
    U.label(d, x, y, t, size, col, font, anchor)


def bar_fill(img, x, y, w, h, frac):
    fill = Image.open(os.path.join(R.OUT, DIR, "bar", "left.png")).convert("RGBA")
    emp = Image.open(os.path.join(R.OUT, DIR, "bar", "right.png")).convert("RGBA")
    fw = max(12, int(w * frac))
    img.alpha_composite(T.nine_slice(fill, fw, h, (6, 6, 6, 6)), (x, y))
    if w - fw > 12:
        img.alpha_composite(T.nine_slice(emp, w - fw, h, (6, 6, 6, 6)), (x + fw, y))


def mock_a1(bg, ground, car):
    img = bg.convert("RGBA")
    gx = 760
    gy = int(ground[gx]) - 404
    tilt = -8
    for k in ("badan", "buntelan_kiri", "buntelan_kanan"):
        layer = car[k].rotate(tilt, resample=Image.BICUBIC, expand=False)
        img.alpha_composite(layer, (gx - 180, gy))
    frame_box(img, 510, 40, 900, 210)
    d = ImageDraw.Draw(img)
    lab(d, 960, 70, "BEBAN DAN KESEIMBANGAN — Segmen 2 / 3", 28, BONE, "WorkSans-Bold.ttf", "mm")
    img.alpha_composite(OUT["a1_bar_keseimbangan"], (510, 110))
    img.alpha_composite(OUT["a1_marker"], (510 + int(900 * .66) - 22, 98))
    lab(d, 960, 214, "OLENG! Tarik kembali ke tengah", 22, AMBER, anchor="mm")
    img.alpha_composite(OUT["a1_buntelan_makanan"], (1450, 60))
    img.alpha_composite(OUT["a1_buntelan_pakaian_hilang"], (1590, 60))
    img.alpha_composite(OUT["tombol_kiri"], (60, 920))
    img.alpha_composite(OUT["tombol_kanan_tekan"], (170, 920))
    lab(d, 290, 955, "Tahan ← / → untuk menyeimbangkan", 22, BONE)
    return img.convert("RGB")


def mock_a2(scene):
    img = scene.convert("RGBA")
    img.alpha_composite(OUT["a2_burung_2"], (250, 200))
    img.alpha_composite(OUT["a2_siulan"], (1500, 140))
    frame_box(img, 560, 30, 800, 140)
    d = ImageDraw.Draw(img)
    img.alpha_composite(OUT["a2_adik_tenang"], (590, 52))
    lab(d, 710, 62, "Ketenangan Adik", 24, BONE, "WorkSans-Bold.ttf")
    bar_fill(img, 710, 104, 560, 30, .62)
    lab(d, 1290, 108, "62", 22, SAGE)
    strip = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(strip).rectangle([0, 860, W, H], fill=(10, 8, 8, 150))
    img = Image.alpha_composite(img, strip.filter(ImageFilter.GaussianBlur(20)))
    d = ImageDraw.Draw(img)
    for i, (k, t) in enumerate((("a2_aksi_burung", "Tunjuk Burung"), ("a2_aksi_tangan_cooldown", "Genggam Tangan"), ("a2_aksi_telinga", "Tutup Telinga"))):
        x = 640 + i * 230
        img.alpha_composite(OUT[k], (x, 880))
        lab(d, x + 56, 1006, t, 20, BONE, anchor="mm")
    lab(d, 60, 1040, "Klik untuk mengalihkan perhatian Adik  ·  00:23", 20, MUTED)
    return img.convert("RGB")


def mock_b1(plan):
    img = plan.convert("RGBA")
    lamp = OUT["b1_cahaya_lampu"]
    cx, cy = 1460, 760
    img.alpha_composite(lamp.crop((1920 - cx, 1080 - cy, 1920 - cx + W, 1080 - cy + H)))
    d = ImageDraw.Draw(img)
    for name in ("RUANG TUNGGU", "RUANG TIKET", "RUANG SINYAL"):
        a, b, c, e = ROOMS[name]
        img.alpha_composite(OUT["b1_cek"], (int((a + c) / 2) - 48, int((b + e) / 2) - 48))
    img.alpha_composite(OUT["b1_cahaya_pintu"], (1230, 800))
    img.alpha_composite(OUT["b1_sandal"], (1250, 830))
    frame_box(img, 1300, 20, 600, 120)
    d = ImageDraw.Draw(img)
    lab(d, 1330, 44, "PASTIKAN KOSONG — 3 / 5 ruangan", 24, BONE, "WorkSans-Bold.ttf")
    lab(d, 1330, 86, "Klik ruangan untuk memeriksa", 20, MUTED)
    img.alpha_composite(OUT["tombol_aktif_contoh"], (1640, 960))
    lab(d, 1760, 990, "Siram Sekarang", 22, BONE, anchor="mm")
    return img.convert("RGB")


def mock_b2(plan):
    img = plan.convert("RGBA")
    # a fuel trail from the west corner through two key points toward the door
    pts = [SUDUT_BARAT, (300, 330), KUNCI["balok_penyangga"], (750, 560), (760, 640), (1000, 660), (1080, 520), KUNCI["meja_loket"]]
    trail = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(math.hypot(x1 - x0, y1 - y0) / 14)
        trail += [(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n) for t in range(n)]
    for i, (x, y) in enumerate(trail):
        img.alpha_composite(OUT["b2_jejak_bensin"], (int(x - 20), int(y - 20)))
    for i, (x, y) in enumerate(trail[:len(trail) // 3]):
        if i % 3 == 0:
            img.alpha_composite(OUT[f"b2_api_{i % 3 + 1}"], (int(x - 36), int(y - 96)))
    img.alpha_composite(OUT["b2_sudut_barat"], (SUDUT_BARAT[0] - 40, SUDUT_BARAT[1] - 90))
    img.alpha_composite(OUT["b2_pintu_samping"], (PINTU_SAMPING[0] - 60, PINTU_SAMPING[1] - 112))
    img.alpha_composite(OUT["b2_titik_kunci_2"], (KUNCI["balok_penyangga"][0] - 60, KUNCI["balok_penyangga"][1] - 60))
    img.alpha_composite(OUT["b2_titik_kunci_2"], (KUNCI["meja_loket"][0] - 60, KUNCI["meja_loket"][1] - 60))
    img.alpha_composite(OUT["b2_titik_kunci_1"], (KUNCI["lantai_pintu"][0] - 60, KUNCI["lantai_pintu"][1] - 60))
    frame_box(img, 1300, 20, 600, 150)
    d = ImageDraw.Draw(img)
    img.alpha_composite(OUT["b2_ikon_jeriken"], (1326, 44))
    lab(d, 1440, 46, "JEJAK BENSIN", 24, BONE, "WorkSans-Bold.ttf")
    bar_fill(img, 1440, 90, 420, 28, .46)
    lab(d, 1440, 128, "Titik kunci 2 / 3", 18, AMBER)
    return img.convert("RGB")


def mock_b3(sky_n, sky_d, path):
    a = np.asarray(sky_n, np.float32) * .55 + np.asarray(sky_d, np.float32) * .45
    img = Image.fromarray(a.astype(np.uint8)).convert("RGBA")
    img.alpha_composite(path)
    img.alpha_composite(OUT["b3_bayangan"], (1180, 640))
    img.alpha_composite(OUT["b3_puing_balok"], (1200, 420))
    img.alpha_composite(OUT["b3_puing_genteng"], (720, 300))
    img.alpha_composite(OUT["b3_sumarno_lari_1"], (810, 640))
    frame_box(img, 460, 24, 1000, 120)
    d = ImageDraw.Draw(img)
    lab(d, 500, 46, "LARI SEBELUM SUBUH", 24, BONE, "WorkSans-Bold.ttf")
    bar_fill(img, 500, 90, 780, 26, .58)
    img.alpha_composite(OUT["b3_ikon_pelari"], (500 + int(780 * .58) - 35, 70))
    img.alpha_composite(OUT["b3_ikon_posko"], (1300, 44))
    img.alpha_composite(OUT["tombol_spasi_kecil"], (60, 940))
    img.alpha_composite(OUT["tombol_kiri"], (300, 940))
    img.alpha_composite(OUT["tombol_kanan"], (400, 940))
    lab(d, 520, 975, "SPASI berlari · ← / → pindah lajur", 22, BONE)
    return img.convert("RGB")


def main():
    for k in ("kiri", "kanan", "a", "d"):
        save(keycap(k, False), f"tombol_{k}")
        save(keycap(k, True), f"tombol_{k}_tekan")
    sp = Image.open(os.path.join(T.GAME, "images", "minigame", "tombol_spasi.png")).convert("RGBA")
    OUT["tombol_spasi_kecil"] = sp.resize((sp.width * 96 // sp.height, 96), Image.LANCZOS)
    OUT["tombol_aktif_contoh"] = Image.open(os.path.join(T.GAME, "images", "minigame", "tombol_hover.png")).convert("RGBA")
    # A1
    bg, ground = a1_background()
    save(bg, "a1_jalan_samping")
    car = a1_carrier()
    for k, v in car.items():
        save(v, f"a1_sumarno_{k}")
    save(a1_bar(), "a1_bar_keseimbangan")
    save(a1_marker(), "a1_marker")
    for kind in ("makanan", "pakaian"):
        save(buntelan_icon(kind, False), f"a1_buntelan_{kind}")
        save(buntelan_icon(kind, True), f"a1_buntelan_{kind}_hilang")
    # A2
    scene = a2_scene()
    save(scene, "a2_adegan")
    save(adik_face(False), "a2_adik_tenang")
    save(adik_face(True), "a2_adik_takut")
    for name, fn in (("burung", aksi_burung), ("tangan", aksi_tangan), ("telinga", aksi_telinga)):
        save(medallion(fn, seed=40 + len(name)), f"a2_aksi_{name}")
        save(medallion(fn, dim=True, seed=40 + len(name)), f"a2_aksi_{name}_cooldown")
    save(burung(1), "a2_burung_1")
    save(burung(2), "a2_burung_2")
    save(siulan(), "a2_siulan")
    # B1 / B2
    plan, mask = station_plan()
    save(plan, "b1_denah_stasiun")
    save(mask, "b2_denah_mask")
    save(lantern_overlay(), "b1_cahaya_lampu")
    save(ikon_cek(), "b1_cek")
    save(karcis(), "b1_karcis")
    save(sandal(), "b1_sandal")
    save(cahaya_pintu(), "b1_cahaya_pintu")
    save(marker_sudut(), "b2_sudut_barat")
    save(marker_pintu(), "b2_pintu_samping")
    save(titik_kunci(1), "b2_titik_kunci_1")
    save(titik_kunci(2), "b2_titik_kunci_2")
    save(jejak_bensin(), "b2_jejak_bensin")
    for f in (1, 2, 3):
        save(api(f), f"b2_api_{f}")
    save(ikon_jeriken(), "b2_ikon_jeriken")
    # B3
    sn, sd = b3_sky(False), b3_sky(True)
    save(sn, "b3_langit_malam")
    save(sd, "b3_langit_fajar")
    path = b3_path()
    save(path, "b3_jalan")
    save(runner(1), "b3_sumarno_lari_1")
    save(runner(2), "b3_sumarno_lari_2")
    for k in ("balok", "genteng", "batu"):
        save(puing(k), f"b3_puing_{k}")
    save(bayangan(), "b3_bayangan")
    save(ikon_posko(), "b3_ikon_posko")
    save(ikon_pelari(), "b3_ikon_pelari")
    # geometry for programmers
    geo = {"rooms": ROOMS, "doors": DOORS, "pintu_samping": PINTU_SAMPING, "sudut_barat": SUDUT_BARAT,
           "titik_kunci": KUNCI, "a1_ground_y_every_120px": [round(float(ground[x])) for x in range(0, W, 120)],
           "b3_lajur_x_bawah": [640, 960, 1280]}
    p = os.path.join(R.OUT, DIR, SUB, "koordinat.json")
    json.dump(geo, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    # mockups
    R.save(mock_a1(bg, ground, car), DIR, "_preview", "26_bab3_a1_keseimbangan.png")
    R.save(mock_a2(scene), DIR, "_preview", "27_bab3_a2_alihkan.png")
    R.save(mock_b1(plan), DIR, "_preview", "28_bab3_b1_pastikan_kosong.png")
    R.save(mock_b2(plan), DIR, "_preview", "29_bab3_b2_jejak_bensin.png")
    R.save(mock_b3(sn, sd, path), DIR, "_preview", "30_bab3_b3_lari.png")
    print("TOTAL", len([k for k in OUT if not k.startswith("tombol_spasi_kecil") and k != "tombol_aktif_contoh"]))


if __name__ == "__main__":
    main()
