"""Reference C — props (58–64) and silhouette backgrounds (65–68).

Usage: python render_c_props.py <fonts_dir> <out_root> <game_dir>
Output: <out_root>/ref_C_peta_kota_terbakar/props/*.png and .../bg_siluet/*.png
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_c_effects as E  # noqa: E402  (reads argv[3], then T trims argv)
import render_c_textbox as T  # noqa: E402
import render_c_minigame as M  # noqa: E402
import render_c as C  # noqa: E402
R = T.R

DIR = T.DIR
W, H = 1920, 1080
INK = (35, 33, 31)
BONE = (237, 230, 214)
PAPER = tuple(int(v) for v in R.A_PAPER)
VERM = tuple(R.A_VERM[:3])
EMBER = (232, 106, 44)
AMBER = (226, 176, 79)
PENCIL_BLUE = (52, 84, 130)
HAND = "NothingYouCouldDo-Regular.ttf"
MONO = "IBMPlexMono-Regular.ttf"
MONO_B = "IBMPlexMono-Bold.ttf"
rng = np.random.default_rng(58)


def f(name, size):
    return R.font(name, size)


def aged_paper(w, h, seed, yellow=.0, alpha=255):
    img = R.a_paper(w, h, seed=seed).convert("RGBA")
    if yellow:
        arr = np.asarray(img, np.float32)
        arr[..., :3] = arr[..., :3] * (1 - yellow) + np.array([214, 190, 140], np.float32) * yellow
        stain = R.fbm(w, h, seed + 1, ((3, .6), (9, .4)))
        arr[..., :3] -= (np.clip(stain - .55, 0, 1) * 70)[..., None] * np.array([.6, .7, 1.0])
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    if alpha != 255:
        img.putalpha(alpha)
    return img


def edge_wear(img, seed, depth=10):
    """Ragged, slightly darkened paper edges."""
    w, h = img.size
    a = np.asarray(img.getchannel("A"), np.float32)
    xs = np.arange(w, dtype=np.float32)[None, :]
    ys = np.arange(h, dtype=np.float32)[:, None]
    d = np.minimum(np.minimum(xs, w - 1 - xs), np.minimum(ys, h - 1 - ys))
    n = R.fbm(w, h, seed, ((40, .5), (160, .5)))
    cut = np.clip((d - (n - .3) * depth) / 2.0, 0, 1)
    img.putalpha(Image.fromarray((a * cut).astype(np.uint8)))
    arr = np.asarray(img, np.float32)
    dark = np.clip(1 - d / (depth * 5), 0, 1) * .35
    arr[..., :3] = arr[..., :3] * (1 - dark[..., None]) + np.array([120, 96, 60], np.float32) * dark[..., None]
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def drop_shadow(img, pad=40, blur=18, off=(10, 16), alpha=140):
    w, h = img.size
    out = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    a = img.getchannel("A").point(lambda v: v * alpha // 255)
    sh.paste((0, 0, 0, 255), (pad + off[0], pad + off[1]), a)
    out = Image.alpha_composite(out, sh.filter(ImageFilter.GaussianBlur(blur)))
    out.alpha_composite(img, (pad, pad))
    return out


def typed(d, xy, text, font, col, seed=0, jitter=.8):
    """Typewriter text: per-glyph baseline jitter and ink variation."""
    r = np.random.default_rng(seed)
    x, y = xy
    for ch in text:
        a = int(170 + r.random() * 85)
        d.text((x + r.normal(0, jitter * .3), y + r.normal(0, jitter)), ch, font=font, fill=col + (a,))
        x += d.textlength(ch, font=font)
    return x


def charcoal_line(d, pts, w=6, col=(28, 26, 24), passes=3, seed=0, a=150):
    r = np.random.default_rng(seed)
    for p in range(passes):
        jp = [(x + r.normal(0, w * .35), y + r.normal(0, w * .35)) for x, y in pts]
        d.line(jp, fill=col + (a,), width=max(1, int(w * (0.6 + .5 * r.random()))), joint="curve")


def stamp(text, col, size=64, angle=-12, w=560, h=150, seed=3):
    s = 2
    img = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([6 * s, 6 * s, (w - 6) * s, (h - 6) * s], outline=col + (255,), width=6 * s)
    d.rectangle([16 * s, 16 * s, (w - 16) * s, (h - 16) * s], outline=col + (255,), width=2 * s)
    d.text((w * s / 2, h * s / 2), text, font=f("Gloock-Regular.ttf", size * s), fill=col + (255,), anchor="mm")
    a = np.asarray(img.getchannel("A"), np.float32)
    wear = R.fbm(w * s, h * s, 300 + seed, ((40, .4), (160, .6)))
    img.putalpha(Image.fromarray((a * np.clip((wear - .2) * 2.4, 0, 1)).astype(np.uint8)))
    return img.rotate(angle, resample=Image.BICUBIC, expand=True).resize(((w * s) // s, (h * s) // s) if False else (int(img.width / s * 1.0) + 0, int(img.height / s)), Image.LANCZOS) if False else img.rotate(angle, resample=Image.BICUBIC, expand=True).resize((int(w * 1.1), int(h * 1.6)), Image.LANCZOS)


# ============================================================================= 58 keong
SHELLS = [
    ("keong_1", (232, 214, 176), None, 1.00, 0, "milik Adik"),
    ("keong_2", (226, 176, 92), (120, 70, 30), 1.00, 25, ""),
    ("keong_3", (150, 104, 62), (70, 44, 26), .95, -20, ""),
    ("keong_4", (214, 196, 168), (150, 120, 90), 1.35, 18, ""),
    ("keong_5", (176, 182, 184), (90, 96, 104), .90, 40, ""),
    ("keong_6", (232, 190, 170), (170, 110, 96), 1.05, -35, ""),
]


def shell(base, stripe, aspect, rot, seed):
    s = 4
    n = 320 * s
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = n * .5, n * .52
    a, b, turns = 2.1 * s, .205, 3.15
    tmax = turns * 2 * math.pi

    def rr(t):
        return a * math.exp(b * t)

    # outer outline = last whorl
    outer = []
    for k in range(361):
        t = tmax - 2 * math.pi + k / 360 * 2 * math.pi
        r = rr(t) * 1.02
        outer.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    d.polygon(outer, fill=base + (255,))
    # whorl shading: darker toward the sutures
    for j in range(int(turns) + 1, 0, -1):
        for k in range(0, 360, 3):
            t = tmax - j * 2 * math.pi + k / 360 * 2 * math.pi
            if t < 0:
                continue
            r0, r1 = rr(t), rr(t + 2 * math.pi)
            pass
    if stripe:
        for off in (.35, .7):
            pts = []
            for k in range(600):
                t = k / 599 * (tmax - 2 * math.pi)
                r0, r1 = rr(t), rr(t + 2 * math.pi)
                rad = r0 + (r1 - r0) * off
                pts.append((cx + rad * math.cos(t), cy + rad * math.sin(t)))
            d.line(pts, fill=stripe + (170,), width=int(5 * s), joint="curve")
    # growth lines
    for k in range(0, 900, 9):
        t = k / 900 * tmax
        if t < 1.0:
            continue
        r0, r1 = rr(t), rr(t + 2 * math.pi) if t + 2 * math.pi < tmax else rr(t) * 1.02 * math.exp(b * 2 * math.pi) / math.exp(b * 2 * math.pi)
        r1 = min(rr(t + 2 * math.pi), rr(tmax) * 1.02) if t + 2 * math.pi <= tmax else rr(t) * 1.02
        p0 = (cx + r0 * math.cos(t), cy + r0 * math.sin(t))
        p1 = (cx + r1 * math.cos(t + .06), cy + r1 * math.sin(t + .06))
        if k % 18 == 0:
            d.line([p0, p1], fill=(60, 44, 28, 28), width=s)
    shade = [(cx + rr(t) * 1.12 * math.cos(t), cy + rr(t) * 1.12 * math.sin(t)) for t in np.linspace(.2, tmax, 700)]
    sh_l = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(sh_l).line(shade, fill=(50, 34, 20, 70), width=int(9 * s), joint="curve")
    img = Image.alpha_composite(img, sh_l.filter(ImageFilter.GaussianBlur(5 * s)))
    d = ImageDraw.Draw(img)
    # suture spiral
    sut = [(cx + rr(t) * math.cos(t), cy + rr(t) * math.sin(t)) for t in np.linspace(.2, tmax, 700)]
    d.line(sut, fill=INK + (230,), width=int(2.6 * s), joint="curve")
    d.line(outer, fill=INK + (240,), width=int(3 * s), joint="curve")
    # aperture
    t = tmax
    ar = rr(t) * .27
    ax, ay = cx + rr(t) * .86 * math.cos(t), cy + rr(t) * .86 * math.sin(t)
    d.ellipse([ax - ar, ay - ar * .7, ax + ar, ay + ar * .7], fill=(70, 50, 32, 235), outline=INK + (240,), width=int(2.6 * s))
    d.ellipse([ax - ar * .6, ay - ar * .4, ax + ar * .55, ay + ar * .4], fill=(40, 28, 18, 220))
    # highlight
    hl = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse([cx - rr(tmax) * .55, cy - rr(tmax) * .7, cx - rr(tmax) * .05, cy - rr(tmax) * .2], fill=(255, 250, 235, 70))
    img = Image.alpha_composite(img, hl.filter(ImageFilter.GaussianBlur(12 * s)))
    # paper grain inside
    grain = np.random.default_rng(seed).normal(0, 9, (n, n, 1))
    arr = np.asarray(img, np.float32)
    arr[..., :3] = np.clip(arr[..., :3] + grain, 0, 255)
    img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    img = img.resize((n, int(n / aspect)) if aspect < 1 else (int(n / aspect), n), Image.LANCZOS) if aspect != 1 else img
    canvas = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    canvas.alpha_composite(img, ((n - img.width) // 2, (n - img.height) // 2))
    canvas = canvas.rotate(rot, resample=Image.BICUBIC)
    # crop to the shell and fit it into 320x320 with a small margin
    bb = canvas.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    shell_img = canvas.crop(bb)
    sc = (300 * s) / max(shell_img.size)
    shell_img = shell_img.resize((int(shell_img.width * sc), int(shell_img.height * sc)), Image.LANCZOS)
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    out.alpha_composite(shell_img, ((n - shell_img.width) // 2, (n - shell_img.height) // 2))
    return out.resize((320, 320), Image.LANCZOS)


# ============================================================================= 59 peta karung
def peta_karung(lit):
    img = E.burlap_texture().convert("RGBA")
    arr = np.asarray(img, np.float32)
    xs = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
    ys = np.linspace(-1, 1, H, dtype=np.float32)[:, None]
    vig = np.clip((xs ** 2 * .6 + ys ** 2 * .8) - .2, 0, 1) * .55
    arr[..., :3] *= (1 - vig[..., None])
    if lit:
        arr[..., :3] *= .72
    img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = 980, 600
    # river
    charcoal_line(d, [(1380 + 40 * math.sin(y / 70), y) for y in range(-20, H + 20, 30)], 7, seed=1)
    # main roads
    charcoal_line(d, [(cx - 30, 40), (cx, cy), (cx + 30, H - 30)], 9, seed=2)
    charcoal_line(d, [(250, cy + 40), (cx, cy), (1750, cy - 50)], 9, seed=3)
    # rail with ties
    rail = [(200 + k * 16, 820 - 40 * math.sin(k / 30)) for k in range(0, 100)]
    charcoal_line(d, rail, 6, seed=4)
    for i in range(0, len(rail), 4):
        x, y = rail[i]
        charcoal_line(d, [(x, y - 12), (x, y + 12)], 3, passes=2, seed=10 + i)
    # alun-alun
    charcoal_line(d, [(cx - 120, cy - 230), (cx + 110, cy - 240), (cx + 120, cy - 40), (cx - 115, cy - 30), (cx - 120, cy - 230)], 6, seed=5)
    for bx in (cx - 40, cx + 40):
        charcoal_line(d, [(bx + 14 * math.cos(t), cy - 135 + 14 * math.sin(t)) for t in np.linspace(0, 6.4, 20)], 5, seed=int(bx))
    # kampung hatching
    rr = np.random.default_rng(7)
    for _ in range(140):
        x = cx + rr.normal(0, 380)
        y = cy + rr.normal(0, 200)
        if abs(x - cx) < 140 and cy - 250 < y < cy - 20:
            continue
        for k in range(3):
            d.line([(x + k * 6, y), (x + k * 6 + 10, y - 14)], fill=(30, 27, 24, 90), width=3)
    # labels (charcoal handwriting)
    hf = f(HAND, 46)
    for (x, y, t) in ((cx + 140, cy - 200, "alun2"), (1420, 120, "kali"), (240, 860, "rel"), (cx + 60, 40, "ke lereng ↑")):
        d.text((x, y), t, font=hf, fill=(26, 24, 22, 200))
    # three charcoal marks: mata (kota), taring (rel timur), rumah (lereng)
    marks = [(860, 520, "pasar"), (1560, 760, "jalur truk"), (760, 170, "Baseh")]
    for i, (x, y, t) in enumerate(marks):
        charcoal_line(d, [(x - 34, y - 34), (x + 34, y + 34)], 11, seed=40 + i, a=200)
        charcoal_line(d, [(x + 34, y - 34), (x - 34, y + 34)], 11, seed=50 + i, a=200)
        circ = [(x + 58 * math.cos(t2), y + 50 * math.sin(t2)) for t2 in np.linspace(0, 6.6, 40)]
        charcoal_line(d, circ, 6, seed=60 + i)
        d.text((x + 70, y - 70), t, font=hf, fill=(26, 24, 22, 210))
    layer = layer.filter(ImageFilter.GaussianBlur(.8))
    # charcoal dust smudge
    dust = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dust)
    for _ in range(2500):
        x, y = rr.random() * W, rr.random() * H
        r_ = rr.random() * 2
        dd.ellipse([x - r_, y - r_, x + r_, y + r_], fill=(20, 18, 16, int(rr.random() * 60)))
    img = Image.alpha_composite(img, dust)
    img = Image.alpha_composite(img, layer)
    if lit:
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        for (x, y, _) in marks:
            gd.ellipse([x - 120, y - 110, x + 120, y + 110], fill=EMBER + (150,))
        img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(45)))
        hot = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(hot)
        for (x, y, _) in marks:
            hd.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(255, 214, 150, 255))
        img = Image.alpha_composite(img, hot.filter(ImageFilter.GaussianBlur(5)))
        # thin fog drifting over the map
        img = Image.alpha_composite(img, Image.open(os.path.join(R.OUT, DIR, "efek", "kabut_2.png")).convert("RGBA"))
    return img.convert("RGB")


# ============================================================================= 60 peta Soeprapto
def peta_soeprapto():
    w2, h2 = W * R.SS, H * R.SS
    arr = np.asarray(aged_paper(w2, h2, 1600, yellow=.18), np.float32)[..., :3]
    arr = C.terrain(arr, w2, h2, True)
    arr, _ = C.city(arr, w2, h2, True)
    img = R.to_img(arr).resize((W, H), Image.LANCZOS).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    P = lambda u, v: C.P(u, v, 1)  # noqa: E731
    hf = f(HAND, 34)
    # telephone cable along the eastern ring road, with poles
    cable = [P(470, v) for v in range(-520, 420, 10)]
    for i in range(0, len(cable) - 1, 2):
        d.line([cable[i], cable[i + 1]], fill=PENCIL_BLUE + (230,), width=4)
    for i in range(0, len(cable), 9):
        x, y = cable[i]
        d.line([(x - 9, y - 9), (x + 9, y - 9)], fill=PENCIL_BLUE + (230,), width=3)
        d.line([(x, y - 9), (x, y + 6)], fill=PENCIL_BLUE + (230,), width=3)
    x, y = P(470, -300)
    d.text((x - 24, y - 20), "kabel → Banjoemas", font=hf, fill=PENCIL_BLUE + (240,), anchor="ra")
    x, y = P(470, 280)
    d.text((x - 30, y + 10), "potong di sini", font=hf, fill=VERM + (240,), anchor="ra")
    d.line([(x - 22, y - 22), (x + 22, y + 22)], fill=VERM + (255,), width=6)
    d.line([(x + 22, y - 22), (x - 22, y + 22)], fill=VERM + (255,), width=6)
    # rail overdrawn in red pencil
    rpts = [P(u, 150 + 18 * math.sin(u / 260)) for u in range(-620, 640, 8)]
    d.line(rpts, fill=VERM + (210,), width=5, joint="curve")
    x, y = P(-560, 150)
    d.text((x - 10, y + 18), "rel", font=hf, fill=VERM + (240,))
    # ammunition store behind the government building
    gx, gy = P(-20, 70)
    d.rectangle([gx - 40, gy - 22, gx + 40, gy + 22], outline=VERM + (255,), width=5)
    d.line([(gx - 40, gy - 22), (gx + 40, gy + 22)], fill=VERM + (255,), width=4)
    d.line([(gx + 40, gy - 22), (gx - 40, gy + 22)], fill=VERM + (255,), width=4)
    d.text((gx - 150, gy + 34), "goedang amoenisi — 25 ton", font=hf, fill=VERM + (245,))
    # the three old charcoal points, re-circled in pencil
    for (u, v, t) in ((-120, -200, "mata"), (380, 150, "taring"), (0, -470, "roemah")):
        x, y = P(u, v)
        d.ellipse([x - 30, y - 26, x + 30, y + 26], outline=INK + (230,), width=4)
        d.text((x + 36, y - 44), t, font=hf, fill=INK + (230,))
    # new arrow: route out of town
    a0, a1 = P(-330, 40), P(-560, -320)
    d.line([a0, a1], fill=PENCIL_BLUE + (230,), width=5)
    d.polygon([a1, (a1[0] + 26, a1[1] + 6), (a1[0] + 6, a1[1] + 26)], fill=PENCIL_BLUE + (230,))
    d.text((a1[0] - 40, a1[1] - 50), "djaloer moendoer", font=hf, fill=PENCIL_BLUE + (240,))
    # typed header label pasted on
    lab = aged_paper(700, 110, 1601, yellow=.1)
    ld = ImageDraw.Draw(lab)
    typed(ld, (24, 20), "PASOEKAN PELADJAR — I.M.A.M.", f(MONO_B if os.path.exists(os.path.join(R.FONTS, MONO_B)) else MONO, 30), INK, seed=4)
    typed(ld, (24, 66), "Poerwokerto · Djanoeari 1948 · R A H A S I A", f(MONO, 20), INK, seed=5)
    ld.rectangle([0, 0, 699, 109], outline=INK + (120,), width=2)
    img.alpha_composite(lab, (70, 60))
    # fold creases
    arr = np.asarray(img, np.float32)
    for x in (W // 3, 2 * W // 3):
        arr[:, x - 2:x, :3] *= .86
        arr[:, x:x + 3, :3] = np.minimum(arr[:, x:x + 3, :3] * 1.06, 255)
    y = H // 2
    arr[y - 2:y, :, :3] *= .86
    arr[y:y + 3, :, :3] = np.minimum(arr[y:y + 3, :, :3] * 1.06, 255)
    xs = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
    ys = np.linspace(-1, 1, H, dtype=np.float32)[:, None]
    vig = np.clip((xs ** 2 * .5 + ys ** 2 * .7) - .3, 0, 1) * .45
    arr[..., :3] = arr[..., :3] * (1 - vig[..., None]) + np.array([110, 84, 50], np.float32) * vig[..., None]
    return Image.fromarray(arr.astype(np.uint8), "RGBA").convert("RGB")


# ============================================================================= 61 koran
def greek_column(d, x, y, w, h, seed, size=18, gap=27):
    r = np.random.default_rng(seed)
    yy = y
    while yy < y + h:
        if r.random() < .08:
            yy += gap * .7
            continue
        ln = w if r.random() > .14 else w * (.3 + r.random() * .5)
        xx = x
        while xx < x + ln - 10:
            word = 14 + r.random() * 60
            word = min(word, x + ln - xx)
            d.rectangle([xx, yy, xx + word, yy + size * .42], fill=(60, 54, 46, int(110 + r.random() * 60)))
            xx += word + 9
        yy += gap
    return yy


def koran():
    w, h = 1200, 1600
    img = aged_paper(w, h, 1610, yellow=.32)
    d = ImageDraw.Draw(img)
    m = 70
    d.line([(m, 70), (w - m, 70)], fill=INK + (220,), width=3)
    d.text((w / 2, 165), "SOEARA BANJOEMAS", font=f("Gloock-Regular.ttf", 104), fill=INK + (245,), anchor="mm")
    d.line([(m, 236), (w - m, 236)], fill=INK + (220,), width=2)
    typed(d, (m, 248), "POERWOKERTO, 1947   ·   TAHOEN II   ·   No. 112   ·   HARGA 10 SEN", f(MONO, 19), INK, seed=11)
    d.line([(m, 284), (w - m, 284)], fill=INK + (220,), width=4)
    hl = f("Gloock-Regular.ttf", 86)
    for i, line in enumerate(("NICA MENDARAT DI", "PELABOEHAN OETARA")):
        d.text((w / 2, 360 + i * 96), line, font=hl, fill=INK + (250,), anchor="mm")
    d.text((w / 2, 548), "Peroendingan gagal lagi — rakjat diminta waspada dan tetap tenang",
           font=f("CrimsonPro-Italic.ttf", 34), fill=INK + (230,), anchor="mm")
    d.line([(m, 590), (w - m, 590)], fill=INK + (200,), width=2)
    colw = (w - 2 * m - 3 * 24) / 4
    # halftone picture box in the first two columns
    bx0, by0, bx1, by1 = m, 616, m + colw * 2 + 24, 960
    pic = Image.new("L", (int(bx1 - bx0), int(by1 - by0)), 235)
    pd = ImageDraw.Draw(pic)
    pw, ph = pic.size
    pd.rectangle([0, int(ph * .62), pw, ph], fill=150)  # sea
    pd.polygon([(pw * .18, ph * .62), (pw * .26, ph * .44), (pw * .74, ph * .44), (pw * .84, ph * .62)], fill=60)  # ship hull
    pd.rectangle([pw * .4, ph * .26, pw * .52, ph * .44], fill=70)
    pd.rectangle([pw * .56, ph * .3, pw * .62, ph * .44], fill=80)
    pd.line([(pw * .46, ph * .26), (pw * .46, ph * .08)], fill=60, width=4)
    pic = pic.filter(ImageFilter.GaussianBlur(3))
    pa = np.asarray(pic, np.float32) / 255
    dots = Image.new("RGBA", pic.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    step = 7
    for yy in range(0, ph, step):
        for xx in range(0, pw, step):
            v = 1 - pa[yy, xx]
            r_ = step * .62 * math.sqrt(v)
            if r_ > .3:
                dd.ellipse([xx - r_ + step / 2, yy - r_ + step / 2, xx + r_ + step / 2, yy + r_ + step / 2], fill=INK + (215,))
    img.alpha_composite(dots, (int(bx0), int(by0)))
    d = ImageDraw.Draw(img)
    d.rectangle([bx0, by0, bx1, by1], outline=INK + (200,), width=2)
    d.text((bx0, by1 + 10), "Kapal pengangkoet pasoekan di pelaboehan oetara.", font=f("CrimsonPro-Italic.ttf", 22), fill=INK + (220,))
    y_after = by1 + 50
    heads = {0: "Laskar peladjar berkoempoel di aloen-aloen", 1: "", 2: "Harga beras naik di pasar Wage", 3: "Pengoemoeman Karesidenan"}
    hf_ = f("Gloock-Regular.ttf", 24)
    for c in range(4):
        x = m + c * (colw + 24)
        y0 = y_after if c < 2 else 616
        if heads[c]:
            for ln in T.wrap(d, heads[c], hf_, colw):
                d.text((x, y0), ln, font=hf_, fill=INK + (235,))
                y0 += 30
            y0 += 14
        greek_column(d, x, y0, colw, h - 110 - y0, seed=20 + c)
        if c < 3:
            d.line([(x + colw + 12, 616), (x + colw + 12, h - 90)], fill=INK + (90,), width=1)
    # fold crease & wear
    arr = np.asarray(img, np.float32)
    arr[:, w // 2 - 2:w // 2, :3] *= .85
    arr[:, w // 2:w // 2 + 3, :3] = np.minimum(arr[:, w // 2:w // 2 + 3, :3] * 1.05, 255)
    img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    img = edge_wear(img, 1611, 14)
    return drop_shadow(img)


# ============================================================================= 62 daftar buruan
def daftar_buruan():
    w, h = 1200, 1600
    img = aged_paper(w, h, 1620, yellow=.2)
    d = ImageDraw.Draw(img)
    tf = f(MONO, 28)
    tb = f(MONO_B if os.path.exists(os.path.join(R.FONTS, MONO_B)) else MONO, 32)
    y = 120
    typed(d, (110, y), "LIJST VAN VERDACHTEN", tb, INK, seed=1)
    y += 52
    typed(d, (110, y), "Personen in dienst der Republiek — Poerwokerto", tf, INK, seed=2)
    y += 46
    typed(d, (110, y), "Op last van Kolonel J. Mayer", tf, INK, seed=3)
    y += 40
    d.line([(110, y + 20), (w - 110, y + 20)], fill=INK + (180,), width=2)
    y += 70
    entries = [
        "Goeroe Sekolah Rakjat, dekat aloen-aloen",
        "   (roemah berpagar kajoe) — VLUCHTIG",
        "Pegawai Kantor Pos Poerwokerto",
        "Kepala Stasioen Poerwokerto",
        "Djoeroe toelis Karesidenan",
        "Mantri kesehatan, Pasar Wage",
        None, None, None,
    ]
    n = 0
    rows = []
    for e in entries:
        if e is None:
            n += 1
            typed(d, (110, y), f"{n}.", tf, INK, seed=10 + n)
            d.rectangle([170, y + 4, 170 + 380 + n * 60, y + 30], fill=(20, 18, 16, 235))
            y += 62
            continue
        if not e.startswith("   "):
            n += 1
            typed(d, (110, y), f"{n}.", tf, INK, seed=10 + n)
        rows.append((y, e))
        typed(d, (170, y), e.strip() if e.startswith("   ") else e, tf, INK, seed=30 + n)
        y += 62 if not e.startswith("   ") else 62
    # red pencil circle around the teacher (Pak Guru) and a handwritten margin note
    y0 = rows[0][0]
    circ = [(640 + 520 * math.cos(t), y0 + 46 + 70 * math.sin(t)) for t in np.linspace(0, 6.5, 60)]
    d.line(circ, fill=VERM + (210,), width=5, joint="curve")
    hf = f(HAND, 40)
    d.text((660, y + 40), "+ pendjoeal djamoe?  awasi", font=hf, fill=PENCIL_BLUE + (230,))
    d.line([(650, y + 100), (1080, y + 96)], fill=PENCIL_BLUE + (200,), width=3)
    typed(d, (110, h - 260), "Poerwokerto, .... 1947", tf, INK, seed=90)
    typed(d, (700, h - 260), "w.g. ...................", tf, INK, seed=91)
    st = stamp("GEHEIM", (176, 40, 28), 78, angle=-10)
    img.alpha_composite(st, (w - st.width - 90, h - st.height - 360))
    img = edge_wear(img, 1621, 10)
    return drop_shadow(img)


# ============================================================================= 63 dokumen merah
def map_sketch(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], outline=INK + (180,), width=2)
    for i in range(6):
        yy = y0 + 20 + i * (h - 40) / 5
        d.line([(x0 + 10, yy), (x0 + w - 10, yy + 12 * math.sin(i))], fill=INK + (60,), width=1)
    d.line([(x0 + 20, y0 + h * .7), (x0 + w - 20, y0 + h * .45)], fill=INK + (200,), width=3)
    for k in range(8):
        xx = x0 + 30 + k * (w - 60) / 7
        d.line([(xx, y0 + h * .7 - (h * .25) * k / 7 - 6), (xx, y0 + h * .7 - (h * .25) * k / 7 + 6)], fill=INK + (200,), width=2)
    d.ellipse([x0 + w * .6 - 10, y0 + h * .3 - 10, x0 + w * .6 + 10, y0 + h * .3 + 10], outline=(176, 40, 28, 230), width=3)


def dokumen_tertutup():
    w, h = 1100, 820
    s = 2
    img = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cloth = np.ones((h * s, w * s, 3), np.float32) * np.array([150, 38, 30], np.float32)
    cloth += (R.fbm(w * s, h * s, 1630, ((12, .5), (60, .5))) - .5)[..., None] * 40
    yy, xx = np.mgrid[0:h * s, 0:w * s]
    cloth *= (1 - (((xx + yy) % 6) < 1)[..., None] * .06)
    cimg = R.to_img(cloth)
    m = Image.new("L", (w * s, h * s), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * s - 1, h * s - 1], radius=14 * s, fill=255)
    img.paste(cimg, (0, 0), m)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], radius=14 * s, outline=(90, 20, 16, 255), width=6 * s)
    d.rectangle([0, 0, 40 * s, h * s], fill=(110, 26, 20, 255))  # spine
    # label
    lab = aged_paper(560 * s, 200 * s, 1631, yellow=.15)
    ld = ImageDraw.Draw(lab)
    ld.rectangle([0, 0, 560 * s - 1, 200 * s - 1], outline=INK + (200,), width=3 * s)
    typed(ld, (34 * s, 34 * s), "GEHEIM", f(MONO_B if os.path.exists(os.path.join(R.FONTS, MONO_B)) else MONO, 50 * s), INK, seed=7, jitter=1.6)
    typed(ld, (34 * s, 110 * s), "Konvooi · Posten · Codes", f(MONO, 26 * s), INK, seed=8, jitter=1.6)
    typed(ld, (34 * s, 150 * s), "Hoofdkwartier Poerwokerto", f(MONO, 22 * s), INK, seed=9, jitter=1.6)
    img.alpha_composite(lab, (300 * s, 160 * s))
    # string tie
    d.ellipse([920 * s, 380 * s, 980 * s, 440 * s], fill=(200, 190, 170, 255), outline=(90, 80, 60, 255), width=3 * s)
    d.ellipse([920 * s, 470 * s, 980 * s, 530 * s], fill=(200, 190, 170, 255), outline=(90, 80, 60, 255), width=3 * s)
    d.line([(950 * s, 410 * s), (900 * s, 470 * s), (950 * s, 500 * s), (1010 * s, 560 * s)], fill=(214, 200, 170, 255), width=4 * s, joint="curve")
    st = stamp("STRENG GEHEIM", (235, 220, 200), 40, angle=8, w=480, h=120, seed=9)
    st = st.resize((st.width * s, st.height * s), Image.LANCZOS)
    img.alpha_composite(st, (380 * s, 520 * s))
    img = img.resize((w, h), Image.LANCZOS)
    return drop_shadow(img)


def dokumen_terbuka():
    w, h = 1600, 1000
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cover = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cover)
    cd.rounded_rectangle([0, 0, w - 1, h - 1], radius=14, fill=(140, 34, 26, 255), outline=(90, 20, 16, 255), width=6)
    cd.line([(w / 2, 0), (w / 2, h)], fill=(90, 20, 16, 255), width=8)
    img = Image.alpha_composite(img, cover)
    left = aged_paper(720, 900, 1640, yellow=.15)
    right = aged_paper(720, 900, 1641, yellow=.15)
    ldr, rdr = ImageDraw.Draw(left), ImageDraw.Draw(right)
    tf = f(MONO, 22)
    typed(ldr, (50, 50), "KONVOOI-SCHEMA", f(MONO, 32), INK, seed=1)
    ldr.line([(50, 100), (670, 100)], fill=INK + (180,), width=2)
    hdr = ["DAG", "UUR", "ROUTE", "TRUCKS"]
    cols = [50, 170, 300, 560]
    for c, t in zip(cols, hdr):
        typed(ldr, (c, 120), t, tf, INK, seed=2 + c)
    rows = [("Ma", "04.30", "Pelab. N — ringweg O", "2+1"), ("Wo", "04.30", "Pelab. N — ringweg O", "2+1"),
            ("Vr", "05.00", "Banjoemas — stasion", "3"), ("Za", "04.30", "Pelab. N — depot", "2"),
            ("Zo", "—", "—", "—")]
    for i, row in enumerate(rows):
        y = 170 + i * 50
        for c, t in zip(cols, row):
            typed(ldr, (c, y), t, tf, INK, seed=100 + i * 7 + c)
        ldr.line([(50, y + 38), (670, y + 38)], fill=INK + (60,), width=1)
    typed(ldr, (50, 470), "POSTEN", f(MONO, 28), INK, seed=5)
    for i, t in enumerate(("Pasar ............ 6 man", "Ringweg O ......... 4 man", "Depot ............ 6 man", "Hoofdkwartier .... 12 man")):
        typed(ldr, (50, 520 + i * 44), t, tf, INK, seed=200 + i)
    typed(rdr, (50, 50), "RADIOCODE — DECEMBER", f(MONO, 32), INK, seed=6)
    rdr.line([(50, 100), (670, 100)], fill=INK + (180,), width=2)
    rr = np.random.default_rng(16)
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for i in range(10):
        for j in range(10):
            t = letters[rr.integers(0, 26)] + letters[rr.integers(0, 26)]
            typed(rdr, (60 + j * 62, 130 + i * 40), t, tf, INK, seed=300 + i * 10 + j)
    map_sketch(rdr, 60, 560, 600, 280)
    st = stamp("GEHEIM", (176, 40, 28), 60, angle=-14, w=420, h=120, seed=12)
    right.alpha_composite(st, (300, 400))
    img.alpha_composite(left, (50, 50))
    img.alpha_composite(right, (w - 770, 50))
    return drop_shadow(img)


# ============================================================================= 64 lencana IMAM
def lencana():
    s = 4
    n = 420 * s
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    c = n / 2
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    rr_ = np.sqrt((xx - c) ** 2 + (yy - c) ** 2)
    ang = np.arctan2(yy - c, xx - c)
    brass = np.array([186, 150, 80], np.float32)
    shade = (np.cos(ang + 2.3) * .5 + .5)[..., None]
    metal = brass * (.55 + .6 * shade)
    ring_mask = ((rr_ < 196 * s) & (rr_ > 150 * s)).astype(np.float32)
    inner = (rr_ <= 150 * s)
    top = (yy < c)
    enamel = np.where(top[..., None], np.array([176, 40, 34], np.float32), np.array([236, 230, 216], np.float32))
    enamel = enamel * (.92 + .1 * shade)
    arr = np.zeros((n, n, 3), np.float32)
    arr = np.where(ring_mask[..., None] > 0, metal, arr)
    arr = np.where(inner[..., None], enamel, arr)
    alpha = ((rr_ < 196 * s)).astype(np.float32)
    img = R.to_img(arr, alpha)
    d = ImageDraw.Draw(img)
    for r0, wd in ((196, 4), (150, 5), (140, 2)):
        d.ellipse([c - r0 * s, c - r0 * s, c + r0 * s, c + r0 * s], outline=(90, 66, 30, 255), width=wd * s)
    # ring lettering
    txt = "INDONESIA MERDEKA ATAU MATI  •  "
    font = f(MONO_B if os.path.exists(os.path.join(R.FONTS, MONO_B)) else MONO, 22 * s)
    for i, ch in enumerate(txt):
        a = -math.pi / 2 + i / len(txt) * 2 * math.pi
        ci = Image.new("RGBA", (60 * s, 60 * s), (0, 0, 0, 0))
        ImageDraw.Draw(ci).text((30 * s, 30 * s), ch, font=font, fill=(60, 40, 16, 255), anchor="mm")
        ci = ci.rotate(-math.degrees(a) - 90, resample=Image.BICUBIC)
        img.alpha_composite(ci, (int(c + 173 * s * math.cos(a) - 30 * s), int(c + 173 * s * math.sin(a) - 30 * s)))
    d = ImageDraw.Draw(img)
    # crossed bambu runcing behind the word
    for sgn in (-1, 1):
        x0, y0 = c - sgn * 92 * s, c + 100 * s
        x1, y1 = c + sgn * 92 * s, c - 100 * s
        d.line([(x0, y0), (x1, y1)], fill=(60, 50, 30, 170), width=6 * s)
        for k in range(1, 5):
            t = k / 5
            px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            d.line([(px - 8 * s, py - 4 * s * sgn), (px + 8 * s, py + 4 * s * sgn)], fill=(40, 32, 20, 255), width=3 * s)
        d.polygon([(x1, y1), (x1 - sgn * 18 * s, y1 + 8 * s), (x1 - sgn * 6 * s, y1 + 20 * s)], fill=(60, 50, 30, 255))
    d.text((c, c + 4 * s), "IMAM", font=f("Gloock-Regular.ttf", 74 * s), fill=(250, 244, 230, 255), anchor="mm",
           stroke_width=5 * s, stroke_fill=(40, 30, 20, 255))
    # wear: scratches & chipped enamel
    r = np.random.default_rng(64)
    for _ in range(60):
        x, y = c + r.normal(0, 110 * s), c + r.normal(0, 110 * s)
        a = r.random() * math.pi
        ln = r.random() * 30 * s
        d.line([(x, y), (x + math.cos(a) * ln, y + math.sin(a) * ln)], fill=(255, 250, 235, 60), width=s)
    # specular highlight
    hl = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse([c - 150 * s, c - 180 * s, c + 20 * s, c - 40 * s], fill=(255, 255, 255, 55))
    hl = hl.filter(ImageFilter.GaussianBlur(30 * s))
    img = Image.alpha_composite(img, Image.composite(hl, Image.new("RGBA", (n, n), (0, 0, 0, 0)), img.getchannel("A")))
    img = img.resize((420, 420), Image.LANCZOS)
    return drop_shadow(img, pad=30, blur=10, off=(6, 10))


# ============================================================================= silhouettes
def ridge(w, base, amp, seed, cells=(3, 9, 27)):
    n = R.fbm(w, 2, 900 + seed, ((4, .55), (11, .25), (37, .13), (120, .07)))[0]
    return base + (n - .5) * 2.6 * amp


def fill_below(arr, prof, col, alpha=1.0, soft=1.5):
    h, w = arr.shape[:2]
    yy = np.arange(h, dtype=np.float32)[:, None]
    m = np.clip((yy - prof[None, :]) / soft, 0, 1) * alpha
    return arr * (1 - m[..., None]) + np.array(col, np.float32) * m[..., None]


def vgrad(h, w, stops):
    ys = np.linspace(0, 1, h, dtype=np.float32)
    out = np.zeros((h, 3), np.float32)
    for i in range(len(stops) - 1):
        (p0, c0), (p1, c1) = stops[i], stops[i + 1]
        m = (ys >= p0) & (ys <= p1)
        t = ((ys[m] - p0) / max(1e-6, p1 - p0))[:, None]
        out[m] = np.array(c0, np.float32) * (1 - t) + np.array(c1, np.float32) * t
    return np.repeat(out[:, None, :], w, axis=1)


def person(d, x, ground, hh, kind, col):
    head = hh * .13
    d.ellipse([x - head / 2, ground - hh, x + head / 2, ground - hh + head], fill=col)
    if kind == "man":
        d.rounded_rectangle([x - head * .46, ground - hh - head * .18, x + head * .46, ground - hh + head * .18], radius=head * .1, fill=col)  # peci
        d.polygon([(x - hh * .14, ground - hh * .82), (x + hh * .14, ground - hh * .82), (x + hh * .12, ground - hh * .42), (x - hh * .12, ground - hh * .42)], fill=col)
        d.line([(x - hh * .05, ground - hh * .42), (x - hh * .07, ground)], fill=col, width=int(hh * .08))
        d.line([(x + hh * .05, ground - hh * .42), (x + hh * .07, ground)], fill=col, width=int(hh * .08))
        d.ellipse([x - hh * .22, ground - hh * .8, x - hh * .04, ground - hh * .58], fill=col)  # bundle on back
    elif kind == "woman":
        d.ellipse([x - head * .2, ground - hh - head * .2, x + head * .45, ground - hh + head * .35], fill=col)  # sanggul
        d.polygon([(x - hh * .12, ground - hh * .82), (x + hh * .12, ground - hh * .82), (x + hh * .16, ground), (x - hh * .16, ground)], fill=col)
    else:  # child
        d.polygon([(x - hh * .14, ground - hh * .82), (x + hh * .14, ground - hh * .82), (x + hh * .16, ground - hh * .3), (x - hh * .16, ground - hh * .3)], fill=col)
        d.line([(x - hh * .06, ground - hh * .3), (x - hh * .07, ground)], fill=col, width=int(hh * .1))
        d.line([(x + hh * .06, ground - hh * .3), (x + hh * .07, ground)], fill=col, width=int(hh * .1))


def grass(d, prof, col, density=900, hmax=26, seed=1):
    r = np.random.default_rng(seed)
    w = len(prof)
    for _ in range(density):
        x = r.random() * w
        y = prof[int(x)]
        ln = 6 + r.random() * hmax
        lean = r.normal(0, 6)
        d.line([(x, y + 2), (x + lean, y - ln)], fill=col, width=2)


def bamboo(d, x, ground, height, bend, col, width, seed):
    r = np.random.default_rng(seed)
    pts = []
    n = 40
    for i in range(n + 1):
        t = i / n
        pts.append((x + bend * t ** 2, ground - height * t))
    d.line(pts, fill=col, width=width, joint="curve")
    for i in range(3, n, 4):  # nodes
        px, py = pts[i]
        d.line([(px - width * .8, py), (px + width * .8, py)], fill=col, width=max(2, width // 3))
    for i in range(n // 2, n + 1, 2):  # leaves
        px, py = pts[i]
        for _ in range(3):
            a = r.normal(math.pi / 2 if bend > 0 else -math.pi / 2, .9) + (0 if r.random() > .5 else math.pi)
            ln = 30 + r.random() * 50
            ex, ey = px + math.cos(a) * ln, py + math.sin(a) * ln * .5 + 10
            d.polygon([(px, py), ((px + ex) / 2 + 5, (py + ey) / 2 - 5), (ex, ey), ((px + ex) / 2 - 5, (py + ey) / 2 + 5)], fill=col)


def tree(d, x, ground, scale, col, seed):
    r = np.random.default_rng(seed)
    d.polygon([(x - 10 * scale, ground), (x - 4 * scale, ground - 160 * scale), (x + 4 * scale, ground - 160 * scale), (x + 12 * scale, ground)], fill=col)
    d.line([(x, ground - 120 * scale), (x + 60 * scale, ground - 190 * scale)], fill=col, width=int(8 * scale))
    d.line([(x, ground - 140 * scale), (x - 50 * scale, ground - 200 * scale)], fill=col, width=int(7 * scale))
    for _ in range(26):
        cx = x + r.normal(0, 70 * scale)
        cy = ground - 210 * scale + r.normal(0, 40 * scale)
        rr = (30 + r.random() * 30) * scale
        d.ellipse([cx - rr, cy - rr * .7, cx + rr, cy + rr * .7], fill=col)


def city_line(d, base, x0, x1, col, seed, hmax=36):
    r = np.random.default_rng(seed)
    x = x0
    while x < x1:
        bw = 14 + r.random() * 40
        bh = 6 + r.random() * hmax
        k = r.random()
        if k < .55:
            d.polygon([(x, base), (x, base - bh), (x + bw / 2, base - bh - bw * .3), (x + bw, base - bh), (x + bw, base)], fill=col)
        elif k < .85:
            d.rectangle([x, base - bh, x + bw, base], fill=col)
        else:
            d.rectangle([x + bw * .45, base - bh * 2, x + bw * .55, base], fill=col)
            d.ellipse([x + bw * .1, base - bh * 2 - bw * .3, x + bw * .9, base - bh * 2 + bw * .1], fill=col)
        x += bw + r.random() * 4


def grain_overlay(img, amount=10, seed=0):
    arr = np.asarray(img.convert("RGB"), np.float32)
    arr += np.random.default_rng(seed).normal(0, amount, arr.shape[:2] + (1,))
    paper = np.asarray(R.a_paper(W, H, seed=777 + seed), np.float32)
    arr = arr * .92 + (arr * paper / 235) * .08
    return R.to_img(arr)


# ============================================================================= 65 lautan api
def bg_lautan_api():
    s = 2
    w, h = W * s, H * s
    arr = vgrad(h, w, [(0, (12, 12, 22)), (.35, (40, 22, 26)), (.55, (150, 60, 30)), (.64, (230, 120, 50)), (.70, (120, 44, 24)), (1, (20, 14, 14))])
    xs = np.arange(w, dtype=np.float32)[None, :]
    yy = np.arange(h, dtype=np.float32)[:, None]
    horizon = .66 * h
    # smoke columns lit from below
    n = R.fbm(w, h, 650, ((4, .5), (12, .3), (36, .2)))
    smoke = np.zeros((h, w), np.float32)
    r = np.random.default_rng(65)
    for _ in range(7):
        cx = w * (.35 + r.random() * .6)
        top = horizon - h * (.35 + r.random() * .3)
        t = np.clip((horizon - yy) / (horizon - top), 0, 1)
        cxl = cx - w * .12 * t ** 1.4
        wd = (40 + 260 * t) * s
        smoke += np.exp(-((xs - cxl) ** 2) / (2 * wd ** 2)) * (t > 0) * (1 - t * .6)
    smoke = np.clip(smoke * (.4 + .9 * n), 0, 1) * .85
    lit = np.clip(1 - (horizon - yy) / (h * .35), 0, 1)
    smoke_col = np.array([30, 22, 22], np.float32) * (1 - lit[..., None]) + np.array([150, 70, 36], np.float32) * lit[..., None]
    arr = arr * (1 - smoke[..., None]) + smoke_col * smoke[..., None]
    img = R.to_img(arr)
    d = ImageDraw.Draw(img)
    # far ridge, burning city line
    far = ridge(w, horizon + 10 * s, 14 * s, 1)
    arr = fill_below(np.asarray(img, np.float32), far, (36, 18, 16))
    img = R.to_img(arr)
    d = ImageDraw.Draw(img)
    city_line(d, horizon + 14 * s, .3 * w, .98 * w, (22, 12, 10), seed=2, hmax=34 * s)
    # flames along the skyline
    fl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fl)
    for _ in range(220):
        x = w * (.32 + r.random() * .66)
        fh = (6 + r.random() ** 3 * 70) * s
        fw = (6 + r.random() * 18) * s
        y = horizon + 14 * s
        fd.ellipse([x - fw, y - fh, x + fw, y + fw * .4], fill=(255, int(130 + r.random() * 90), 60, int(110 + r.random() * 110)))
    img = Image.alpha_composite(img.convert("RGBA"), fl.filter(ImageFilter.GaussianBlur(14 * s)))
    img = Image.alpha_composite(img, fl.filter(ImageFilter.GaussianBlur(5 * s)))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([.3 * w, horizon - 160 * s, w * 1.05, horizon + 120 * s], fill=EMBER + (110,))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(70 * s)))
    # embers rising
    d = ImageDraw.Draw(img)
    for _ in range(220):
        x = w * (.3 + r.random() * .7)
        y = horizon - r.random() ** 2.2 * h * .5
        rr = (.4 + r.random() ** 2 * 1.6) * s
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, int(150 + r.random() * 90), 80, int(120 + r.random() * 135)))
    # mid hills and the dark foreground slope
    arr = np.asarray(img.convert("RGB"), np.float32)
    mid = ridge(w, .78 * h, 26 * s, 3)
    arr = fill_below(arr, mid, (24, 14, 14))
    fg = ridge(w, .86 * h, 30 * s, 4) - np.linspace(0, 110 * s, w) + 60 * s
    arr = fill_below(arr, fg, (10, 8, 9))
    img = R.to_img(arr)
    d = ImageDraw.Draw(img)
    grass(d, fg, (10, 8, 9), density=1600, hmax=30 * s, seed=5)
    # family watching the city (Marno, Ibu, Adik, Paman)
    gx = int(.2 * w)
    base = fg[gx]
    for dx, hh, kind in ((-90, 200, "man"), (-20, 180, "woman"), (30, 120, "child"), (110, 205, "man")):
        xi = gx + dx * s
        person(d, xi, fg[xi] + 4 * s, hh * s, kind, (8, 6, 7))
    img = img.resize((W, H), Image.LANCZOS)
    return grain_overlay(img, 7, 65)


# ============================================================================= 66 tebing
def bg_tebing(mode):
    s = 2
    w, h = W * s, H * s
    if mode == "senja":
        arr = vgrad(h, w, [(0, (58, 52, 86)), (.35, (168, 96, 110)), (.55, (236, 150, 96)), (.62, (246, 190, 120)), (1, (60, 40, 46))])
    else:
        arr = vgrad(h, w, [(0, (120, 132, 150)), (.4, (176, 184, 192)), (.6, (210, 210, 206)), (1, (150, 150, 152))])
    img = R.to_img(arr)
    if mode == "senja":
        sun = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sun).ellipse([.62 * w, .5 * h, .62 * w + 90 * s, .5 * h + 90 * s], fill=(255, 222, 170, 255))
        img = Image.alpha_composite(img.convert("RGBA"), sun.filter(ImageFilter.GaussianBlur(3 * s)))
        img = Image.alpha_composite(img, sun.filter(ImageFilter.GaussianBlur(60 * s)))
    arr = np.asarray(img.convert("RGB"), np.float32)
    horizon = .62 * h
    far_col = (92, 70, 86) if mode == "senja" else (150, 154, 160)
    city_col = (70, 52, 66) if mode == "senja" else (120, 124, 132)
    far = ridge(w, horizon, 10 * s, 11)
    arr = fill_below(arr, far, far_col)
    img = R.to_img(arr)
    d = ImageDraw.Draw(img)
    city_line(d, horizon + 6 * s, .25 * w, .9 * w, city_col, seed=12, hmax=24 * s)
    arr = np.asarray(img, np.float32)
    if mode == "subuh":  # valley fog banks
        for i, (yc, amp) in enumerate(((.66, .9), (.74, .85), (.82, .7))):
            n = R.fbm(w, h, 660 + i, ((4, .6), (12, .4)))
            yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
            band = np.exp(-((yy - yc) / .06) ** 2) * np.clip((n - .3) * 2, 0, 1) * amp
            arr = arr * (1 - band[..., None]) + np.array([222, 222, 218], np.float32) * band[..., None]
    mid_col = (56, 40, 52) if mode == "senja" else (110, 112, 118)
    mid = ridge(w, .8 * h, 20 * s, 13)
    arr = fill_below(arr, mid, mid_col)
    # cliff: rises on the left
    xs = np.arange(w, dtype=np.float32)
    cliff = .74 * h + (xs / w) ** 1.8 * .5 * h + ridge(w, 0, 8 * s, 14)
    cliff = np.minimum(cliff, h + 10)
    fgc = (22, 16, 22) if mode == "senja" else (54, 56, 60)
    arr = fill_below(arr, cliff, fgc)
    img = R.to_img(arr)
    d = ImageDraw.Draw(img)
    grass(d, cliff, fgc, density=1200, hmax=26 * s, seed=15)
    tree(d, int(.16 * w), cliff[int(.16 * w)] + 6 * s, 2.3 * s / 2, fgc, 16)
    img = img.resize((W, H), Image.LANCZOS)
    if mode == "subuh":
        img = Image.alpha_composite(img.convert("RGBA"), Image.open(os.path.join(R.OUT, DIR, "efek", "kabut_1.png")).convert("RGBA")).convert("RGB")
    return grain_overlay(img, 6, 66 if mode == "senja" else 67)


# ============================================================================= 67 / 68 jalan berkabut
def bg_jalan(heavy=False):
    s = 2
    w, h = W * s, H * s
    arr = vgrad(h, w, [(0, (10, 12, 20)), (.45, (30, 36, 50)), (.62, (64, 72, 86)), (1, (14, 16, 22))])
    img = R.to_img(arr).convert("RGBA")
    moon = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(moon).ellipse([.68 * w, .1 * h, .68 * w + 70 * s, .1 * h + 70 * s], fill=(230, 230, 220, 200))
    img = Image.alpha_composite(img, moon.filter(ImageFilter.GaussianBlur(40 * s)))
    img = Image.alpha_composite(img, moon.filter(ImageFilter.GaussianBlur(2 * s)))
    d = ImageDraw.Draw(img)
    vx, vy = .52 * w, .58 * h
    # ground plane, then a soft earthen path to the vanishing point
    d.rectangle([0, vy, w, h], fill=(18, 20, 26, 255))
    path = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pd = ImageDraw.Draw(path)
    pd.polygon([(vx - 6 * s, vy), (vx + 6 * s, vy), (.70 * w, h), (.30 * w, h)], fill=(58, 58, 64, 255))
    pd.polygon([(vx - 3 * s, vy), (vx + 3 * s, vy), (.58 * w, h), (.44 * w, h)], fill=(74, 74, 80, 255))
    img = Image.alpha_composite(img, path.filter(ImageFilter.GaussianBlur(10 * s)))
    d = ImageDraw.Draw(img)
    # ground both sides
    arr = np.asarray(img.convert("RGB"), np.float32)
    left = np.where(np.arange(w) < vx, vy + (vx - np.arange(w)) * .02, np.inf).astype(np.float32)
    gnd = np.full(w, vy + 6 * s, np.float32)
    img = R.to_img(arr).convert("RGBA")
    d = ImageDraw.Draw(img)
    # bamboo groves, near ones darker and larger
    r = np.random.default_rng(67)
    for layer, (col, hmin, hmax, wd, xr) in enumerate((((40, 46, 58), .25, .4, 4, (.05, .45)), ((26, 30, 40), .45, .7, 7, (0, .4)), ((12, 14, 18), .8, 1.1, 14, (-.05, .32)))):
        for _ in range(9):
            for side in (-1, 1):
                x = (r.uniform(*xr)) * w
                x = x if side < 0 else w - x
                hgt = r.uniform(hmin, hmax) * h
                ground_y = vy + (abs(x - vx) / w) * h * .5 + layer * 30 * s
                bamboo(d, x, min(ground_y, h), hgt, side * -r.uniform(40, 140) * s * (layer + 1) / 2, col + (255,), wd * s, int(r.integers(0, 10000)))
    band = np.exp(-((np.arange(h, dtype=np.float32)[:, None] - vy) / (60 * s)) ** 2) * .75
    img = Image.alpha_composite(img, R.to_img(np.ones((h, w, 3), np.float32) * np.array([70, 78, 92], np.float32), np.repeat(band, w, axis=1)))
    img = img.resize((W, H), Image.LANCZOS)
    for name in ("kabut_3.png", "kabut_2.png", "kabut_1.png") if not heavy else ("kabut_3.png", "kabut_2.png", "kabut_1.png", "kabut_2.png", "kabut_1.png"):
        img = Image.alpha_composite(img, Image.open(os.path.join(R.OUT, DIR, "efek", name)).convert("RGBA"))
    if heavy:
        xs = np.linspace(0, 1, W, dtype=np.float32)[None, :]
        ys = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        n = R.fbm(W, H, 680, ((4, .6), (12, .4)))
        a = np.clip(.45 + (ys - .3) * .9 + (n - .5) * .5, 0, .93)
        fog = R.to_img(np.ones((H, W, 3), np.float32) * np.array([196, 200, 206], np.float32), a)
        img = Image.alpha_composite(img, fog)
    img = Image.alpha_composite(img, Image.open(os.path.join(R.OUT, DIR, "efek", "vignette_malam.png")).convert("RGBA"))
    return grain_overlay(img, 6, 68 if heavy else 69)


def kabut_mask():
    """Grayscale ramp for ImageDissolve: fog rises from the bottom edge."""
    ys = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    n = R.fbm(W, H, 690, ((3, .5), (8, .3), (24, .2)))
    v = np.clip((1 - ys) * .75 + (n - .5) * .55 + .12, 0, 1)
    img = Image.fromarray((v * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(6))
    return img


# ============================================================================= main
def main():
    out_p, out_b = {}, {}
    for i, (name, base, stripe, aspect, rot, _) in enumerate(SHELLS):
        out_p[name + ".png"] = shell(base, stripe, aspect, rot, 580 + i)
    out_p["peta_karung.png"] = peta_karung(False)
    out_p["peta_karung_menyala.png"] = peta_karung(True)
    out_p["peta_soeprapto.png"] = peta_soeprapto()
    out_p["koran_nica.png"] = koran()
    out_p["daftar_buruan.png"] = daftar_buruan()
    out_p["dokumen_merah.png"] = dokumen_tertutup()
    out_p["dokumen_merah_terbuka.png"] = dokumen_terbuka()
    out_p["lencana_imam.png"] = lencana()
    for k, v in out_p.items():
        R.save(v, DIR, "props", k)
    out_b["lautan_api.png"] = bg_lautan_api()
    out_b["tebing_senja.png"] = bg_tebing("senja")
    out_b["tebing_subuh.png"] = bg_tebing("subuh")
    out_b["jalan_berkabut.png"] = bg_jalan(False)
    out_b["kabut_menelan_jalan.png"] = bg_jalan(True)
    out_b["transisi_kabut_mask.png"] = kabut_mask()
    for k, v in out_b.items():
        R.save(v, DIR, "bg_siluet", k)
    # contact sheets
    sheet = Image.new("RGBA", (1920, 1080), (233, 225, 209, 255))
    for i in range(6):
        sheet.alpha_composite(out_p[f"keong_{i + 1}.png"], (40 + i * 310, 40))
    for i, k in enumerate(("koran_nica.png", "daftar_buruan.png")):
        im = out_p[k]
        sc = 640 / im.height
        sheet.alpha_composite(im.resize((int(im.width * sc), 640), Image.LANCZOS), (40 + i * 480, 400))
    im = out_p["dokumen_merah.png"]
    sheet.alpha_composite(im.resize((int(im.width * .42), int(im.height * .42)), Image.LANCZOS), (1000, 400))
    im = out_p["lencana_imam.png"]
    sheet.alpha_composite(im.resize((300, 300), Image.LANCZOS), (1560, 380))
    im = out_p["dokumen_merah_terbuka.png"]
    sheet.alpha_composite(im.resize((int(im.width * .4), int(im.height * .4)), Image.LANCZOS), (1000, 760 - 20))
    R.save(sheet.convert("RGB"), DIR, "_preview", "24_props.png")
    sheet2 = Image.new("RGB", (1920, 1080))
    for i, k in enumerate(("lautan_api.png", "tebing_senja.png", "tebing_subuh.png", "jalan_berkabut.png", "kabut_menelan_jalan.png", "peta_soeprapto.png")):
        src = out_b.get(k) or out_p.get(k)
        sheet2.paste(src.convert("RGB").resize((640, 360)), ((i % 3) * 640, (i // 3) * 360))
    sheet2.paste(out_p["peta_karung.png"].resize((640, 360)), (0, 720))
    sheet2.paste(out_p["peta_karung_menyala.png"].resize((640, 360)), (640, 720))
    sheet2.paste(out_b["transisi_kabut_mask.png"].convert("RGB").resize((640, 360)), (1280, 720))
    R.save(sheet2, DIR, "_preview", "25_bg_siluet_peta.png")


if __name__ == "__main__":
    main()
