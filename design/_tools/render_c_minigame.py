"""Reference C — minigame frame, bars, Babak 2 hub map + markers, and previews.

Usage: python render_c_minigame.py <fonts_dir> <out_root> <game_dir>
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_c_textbox as T  # noqa: E402  (consumes argv[3])
import render_c as C  # noqa: E402
R = T.R

DIR = T.DIR
INK = (35, 33, 31)
BONE = (237, 230, 214)
CHAR = np.array([33, 31, 29], np.float32)
VERM = R.A_VERM
EMBER = (232, 106, 44)
AMBER = (226, 176, 79)
SAGE = (169, 191, 142)
DANGER = (224, 86, 60)
MUTED = (189, 179, 166)

# hub marker centres (1x canvas) — keep in sync with 6_babak2_hub.rpy
SPOTS = {
    "telik_sandi": C.P(-120, -200, 1),
    "penyergapan": C.P(380, 150, 1),
    "lindungi_keluarga": C.P(0, -470, 1),
}


def charcoal(w, h, seed):
    base = np.ones((h, w, 3), np.float32) * CHAR
    base += (R.fbm(w, h, seed, ((10, .5), (40, .5))) - .5)[..., None] * 14
    base += np.random.default_rng(seed).normal(0, 3.5, (h, w, 1))
    return base


# ----------------------------------------------------------------------------- frame
def frame():
    w, h = 960, 640
    img = R.to_img(charcoal(w, h, 300), np.ones((h, w), np.float32) * .95)
    d = ImageDraw.Draw(img)
    i = 12
    d.rectangle([i, i, w - 1 - i, h - 1 - i], outline=BONE + (70,), width=1)
    d.rectangle([0, 0, w - 1, h - 1], outline=(0, 0, 0, 160), width=1)
    t = 16
    for (x, y, sx, sy) in ((i, i, 1, 1), (w - 1 - i, i, -1, 1), (i, h - 1 - i, 1, -1), (w - 1 - i, h - 1 - i, -1, -1)):
        d.line([(x, y), (x + t * sx, y)], fill=BONE + (170,), width=2)
        d.line([(x, y), (x, y + t * sy)], fill=BONE + (170,), width=2)
    d.line([(i + 26, i), (i + 66, i)], fill=VERM, width=3)
    return img


# ----------------------------------------------------------------------------- bars
def bar_fill(w, h, vertical=False):
    W_, H_ = (h, w) if vertical else (w, h)
    t = np.linspace(0, 1, W_, dtype=np.float32)[None, :]
    a = np.array(VERM[:3], np.float32)
    b = np.array(AMBER, np.float32)
    col = a * (1 - t[..., None]) + b * t[..., None]
    col = np.repeat(col, H_, axis=0)
    yy, xx = np.mgrid[0:H_, 0:W_]
    hatch = ((xx + yy) % 9 < 2).astype(np.float32)
    col = col * (1 - hatch[..., None] * .18)
    col[:3, :] = col[:3, :] * .8 + 255 * .2
    img = R.to_img(col, np.ones((H_, W_), np.float32))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W_ - 1, H_ - 1], outline=(20, 16, 14, 220), width=1)
    return img.rotate(90, expand=True) if vertical else img


def bar_empty(w, h, vertical=False):
    W_, H_ = (h, w) if vertical else (w, h)
    img = R.to_img(charcoal(W_, H_, 310) * .7, np.ones((H_, W_), np.float32) * .95)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W_ - 1, H_ - 1], outline=BONE + (90,), width=1)
    for x in range(0, W_, 25):
        d.line([(x, H_ - 6), (x, H_ - 1)], fill=BONE + (60,), width=1)
    return img.rotate(90, expand=True) if vertical else img


# ----------------------------------------------------------------------------- hub
def hub_background():
    w, h = R.W * R.SS, R.H * R.SS
    arr = np.asarray(R.a_paper(w, h, seed=33), np.float32)
    arr = C.terrain(arr, w, h, False)
    arr, _ = C.city(arr, w, h, False)
    arr = C.fog(arr, w, h, False)
    arr = C.scorch(arr, w, h)
    img = R.to_img(arr).resize((R.W, R.H), Image.LANCZOS)
    img = C.annotations(img, header="LEMBAR 04  ·  PETA OPERASI  ·  BABAK 2",
                        skip=("KE BASEH  ↑", "REL PABRIK GULA", "PASAR", "STASIUN TIMUR", "GEDUNG PEMERINTAHAN"))
    # left paper panel for the header (text is drawn by Ren'Py)
    panel = R.a_overlay_main()
    img = Image.alpha_composite(img.convert("RGBA"), panel)
    d = ImageDraw.Draw(img)
    # dashed routes from the base (penggilingan, west edge of town) to each spot
    base = C.P(-330, 40, 1)
    for key, (x, y) in SPOTS.items():
        n = 60
        for k in range(0, n - 1, 2):
            t0, t1 = k / n, (k + 1) / n
            bend = math.sin(t0 * math.pi) * 40
            p0 = (base[0] + (x - base[0]) * t0, base[1] + (y - base[1]) * t0 - bend)
            bend1 = math.sin(t1 * math.pi) * 40
            p1 = (base[0] + (x - base[0]) * t1, base[1] + (y - base[1]) * t1 - bend1)
            d.line([p0, p1], fill=VERM[:3] + (150,), width=2)
    # base marker: the hidden HQ
    bx, by = base
    d.rectangle([bx - 9, by - 9, bx + 9, by + 9], outline=INK + (230,), width=2)
    d.line([(bx - 9, by - 9), (bx + 9, by + 9)], fill=INK + (230,), width=2)
    mono = R.font("IBMPlexMono-Regular.ttf", 12)
    tw = R.tracked_width(d, "MARKAS · PENGGILINGAN PADI", mono, 2)
    d.rectangle([bx - tw / 2 - 6, by + 18, bx + tw / 2 + 6, by + 40], fill=(236, 228, 213, 225))
    R.tracked(d, (bx - tw / 2, by + 21), "MARKAS · PENGGILINGAN PADI", mono, INK + (200,), 2)
    return img


def icon_eye(d, cx, cy, r, col, w):
    pts_top = [(cx - r + 2 * r * k / 40, cy - math.sin(math.pi * k / 40) * r * .55) for k in range(41)]
    pts_bot = [(cx - r + 2 * r * k / 40, cy + math.sin(math.pi * k / 40) * r * .55) for k in range(41)]
    d.line(pts_top, fill=col, width=w)
    d.line(pts_bot, fill=col, width=w)
    d.ellipse([cx - r * .28, cy - r * .28, cx + r * .28, cy + r * .28], outline=col, width=w)
    d.ellipse([cx - r * .1, cy - r * .1, cx + r * .1, cy + r * .1], fill=col)


def icon_blade(d, cx, cy, r, col, w):
    # a straight dagger, tilted
    ang = math.radians(-40)
    ca, sa = math.cos(ang), math.sin(ang)

    def tr(x, y):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca)
    blade = [tr(-r * .25, -r * .09), tr(r * .85, 0), tr(-r * .25, r * .09)]
    d.polygon(blade, outline=col)
    d.line([tr(-r * .25, -r * .09), tr(r * .85, 0)], fill=col, width=w)
    d.line([tr(-r * .25, r * .09), tr(r * .85, 0)], fill=col, width=w)
    d.line([tr(-r * .28, -r * .26), tr(-r * .28, r * .26)], fill=col, width=w + 1)
    d.line([tr(-r * .3, 0), tr(-r * .8, 0)], fill=col, width=w + 3)


def icon_house(d, cx, cy, r, col, w):
    # joglo-like roof over a small house
    d.polygon([(cx - r * .85, cy + r * .05), (cx - r * .35, cy - r * .45), (cx + r * .35, cy - r * .45), (cx + r * .85, cy + r * .05)], outline=col)
    d.line([(cx - r * .85, cy + r * .05), (cx - r * .35, cy - r * .45), (cx + r * .35, cy - r * .45), (cx + r * .85, cy + r * .05), (cx - r * .85, cy + r * .05)], fill=col, width=w)
    d.line([(cx - r * .35, cy - r * .45), (cx - r * .15, cy - r * .7), (cx + r * .15, cy - r * .7), (cx + r * .35, cy - r * .45)], fill=col, width=w)
    d.rectangle([cx - r * .6, cy + r * .05, cx + r * .6, cy + r * .6], outline=col, width=w)
    d.rectangle([cx - r * .13, cy + r * .25, cx + r * .13, cy + r * .6], outline=col, width=w)


def icon_dynamite(d, cx, cy, r, col, w):
    # tiga batang dinamit diikat, sumbu melengkung dengan percik api
    r = r * 1.4
    cy = cy + r * .08
    bw, bh = r * .30, r * 1.05
    for k in (-1, 0, 1):
        x = cx + k * bw * 1.02
        d.rounded_rectangle([x - bw / 2, cy - bh * .35, x + bw / 2, cy + bh * .65], radius=int(bw * .35), outline=col, width=w)
    d.line([(cx - bw * 1.6, cy + bh * .12), (cx + bw * 1.6, cy + bh * .12)], fill=col, width=w)
    d.line([(cx - bw * 1.6, cy + bh * .30), (cx + bw * 1.6, cy + bh * .30)], fill=col, width=w)
    fuse = [(cx + r * (.02 + .5 * t), cy - bh * .35 - r * (.42 * math.sin(math.pi * t * .9))) for t in [i / 20 for i in range(21)]]
    d.line(fuse, fill=col, width=w)
    sx, sy = fuse[-1]
    for a in range(0, 360, 45):
        rr = r * (.2 if a % 90 == 0 else .12)
        d.line([(sx, sy), (sx + rr * math.cos(math.radians(a)), sy + rr * math.sin(math.radians(a)))], fill=col, width=max(1, w - 1))


ICONS = {"mata": icon_eye, "taring": icon_blade, "rumah": icon_house, "ledak": icon_dynamite}


def marker(kind, state):
    s = 4
    n = 140 * s
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    c = n / 2
    rad = 54 * s
    if state == "hover":
        glow = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([c - rad - 2 * s, c - rad - 2 * s, c + rad + 2 * s, c + rad + 2 * s], fill=EMBER + (190,))
        img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(4 * s)))
    disc = Image.new("L", (n, n), 0)
    ImageDraw.Draw(disc).ellipse([c - rad, c - rad, c + rad, c + rad], fill=255)
    if state == "hover":
        fill = R.to_img(charcoal(n, n, 320), np.ones((n, n), np.float32))
        fg, ring_c = BONE + (255,), BONE + (150,)
    else:
        fill = R.a_paper(n, n, seed=321).convert("RGBA")
        fg = INK + (255,) if state == "idle" else INK + (110,)
        ring_c = INK + (150,) if state == "idle" else INK + (70,)
    img.paste(fill, (0, 0), disc)
    d = ImageDraw.Draw(img)
    for i, rr in enumerate((rad, rad - 7 * s)):
        d.ellipse([c - rr, c - rr, c + rr, c + rr], outline=ring_c, width=(2 if i else 3) * s)
    # contour wobble ring
    pts = []
    for k in range(121):
        th = k / 120 * 2 * math.pi
        wob = 1 + .05 * math.sin(th * 4) + .03 * math.sin(th * 7)
        pts.append((c + (rad - 15 * s) * wob * math.cos(th), c + (rad - 15 * s) * wob * math.sin(th)))
    d.line(pts, fill=ring_c[:3] + (ring_c[3] // 2,), width=s)
    ICONS[kind](d, c, c, (34 if kind == "taring" else 28) * s, fg, 3 * s)
    if state == "idle":
        d.ellipse([c + rad * .62 - 6 * s, c - rad * .62 - 6 * s, c + rad * .62 + 6 * s, c - rad * .62 + 6 * s], fill=VERM)
    elif state == "hover":
        d.ellipse([c + rad * .62 - 7 * s, c - rad * .62 - 7 * s, c + rad * .62 + 7 * s, c - rad * .62 + 7 * s], fill=(255, 150, 80, 255))
    else:  # done: struck through with hatching
        hatch = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        dh = ImageDraw.Draw(hatch)
        for k in range(-2 * rad, 2 * rad, 9 * s):
            dh.line([(c + k - rad, c + rad), (c + k + rad, c - rad)], fill=INK + (40,), width=s)
        img.alpha_composite(Image.composite(hatch, Image.new("RGBA", (n, n), (0, 0, 0, 0)), disc))
        d = ImageDraw.Draw(img)
        d.line([(c - rad * .7, c + rad * .7), (c + rad * .7, c - rad * .7)], fill=VERM[:3] + (200,), width=3 * s)
    return img.resize((140, 140), Image.LANCZOS)


def label_slip():
    w, h = 380, 110
    s = 2
    img = R.a_paper(w * s, h * s, seed=330).convert("RGBA")
    a = np.ones((h * s, w * s), np.float32) * .95
    img.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w * s - 1, h * s - 1], outline=INK + (110,), width=s)
    d.rectangle([6 * s, 6 * s, (w - 7) * s, (h - 7) * s], outline=INK + (50,), width=s)
    d.line([(6 * s, 6 * s), (26 * s, 6 * s)], fill=VERM, width=2 * s)
    return img.resize((w, h), Image.LANCZOS)


# ----------------------------------------------------------------------------- previews
def preview_hub(bg, markers, slip, hot="penyergapan"):
    img = bg.copy()
    d = ImageDraw.Draw(img)
    title = R.font("Gloock-Regular.ttf", 64)
    ital = R.font("InstrumentSerif-Italic.ttf", 34)
    ser = R.font("InstrumentSerif-Regular.ttf", 30)
    mono = R.font("IBMPlexMono-Regular.ttf", 16)
    d.text((70, 130), "Babak 2", font=title, fill=INK + (255,))
    d.text((72, 214), "Peta Kota Purwokerto", font=ital, fill=INK + (220,))
    R.tracked(d, (72, 290), "MALAM 1/3  ·  AKSI 2/2", mono, VERM[:3] + (255,), 3)
    R.tracked(d, (72, 322), "SISA SLOT: 5", mono, INK + (200,), 3)
    lines = ["Kabut tipis bergerak di atas", "tiga titik arang. Pilih ke mana", "Marno pergi malam ini."]
    for i, ln in enumerate(lines):
        d.text((72, 390 + i * 40), ln, font=ser, fill=INK + (200,))
    data = {
        "telik_sandi": ("Jalan-jalan Kota", "TELIK SANDI · MATA", "Dimainkan 1/3 · Hari 2", "mata", "right"),
        "penyergapan": ("Jalur Truk, Pinggir Kota", "PENYERGAPAN · TARING", "Dimainkan 0/3 · Hari 1", "taring", "left"),
        "lindungi_keluarga": ("Lereng Slamet, Baseh", "LINDUNGI KELUARGA · RUMAH", "Dimainkan 0/3 · Hari 1", "rumah", "right"),
    }
    nf = R.font("InstrumentSerif-Regular.ttf", 32)
    for key, (x, y) in SPOTS.items():
        name, kind, status, icon, side = data[key]
        st = "hover" if key == hot else "idle"
        img.alpha_composite(markers[(icon, st)], (int(x - 70), int(y - 70)))
        tw = max(d.textlength(name, font=nf), R.tracked_width(d, kind, R.font("IBMPlexMono-Regular.ttf", 13), 2), d.textlength(status, font=R.font("IBMPlexMono-Regular.ttf", 15))) + 44
        box = T.nine_slice(slip, int(tw), 110, (18, 18, 18, 18))
        bx = int(x + 80) if side == "right" else int(x - 80 - tw)
        by = int(y - 55)
        img.alpha_composite(box, (bx, by))
        R.tracked(d, (bx + 22, by + 16), kind, R.font("IBMPlexMono-Regular.ttf", 13), VERM[:3] + (255,), 2)
        d.text((bx + 22, by + 36), name, font=nf, fill=INK + (255,))
        d.text((bx + 22, by + 76), status, font=R.font("IBMPlexMono-Regular.ttf", 15), fill=INK + (170,))
    return img.convert("RGB")


def preview_logistik(scene, frm, fill, empty):
    img = scene.convert("RGBA").copy()
    fw, fh = 900, 330
    x0, y0 = (1920 - fw) // 2, (1080 - fh) // 2
    img.alpha_composite(T.nine_slice(frm, fw, fh, (28, 28, 28, 28)), (x0, y0))
    d = ImageDraw.Draw(img)
    f34 = R.font("DejaVuSans.ttf", 34) if False else R.font("WorkSans-Bold.ttf", 34)
    f26 = R.font("WorkSans-Regular.ttf", 26)
    f22 = R.font("WorkSans-Regular.ttf", 22)

    def ctext(y, t, f, c):
        tw = d.textlength(t, font=f)
        d.text((x0 + (fw - tw) / 2, y), t, font=f, fill=c)
    ctext(y0 + 32, "ANTAR LOGISTIK — Soldat Hendrik", f34, BONE + (255,))
    ctext(y0 + 92, "PENJAGA MULAI MENOLEH! — Lepas SPASI!", f26, AMBER + (255,))
    bx0, by0, bw = x0 + 40, y0 + 150, fw - 80
    prog = .62
    d.rectangle([bx0, by0, bx0 + bw, by0 + 32], fill=None)
    img.alpha_composite(T.nine_slice(fill, int(bw * prog), 32, (6, 6, 6, 6)), (bx0, by0))
    img.alpha_composite(T.nine_slice(empty, bw - int(bw * prog), 32, (6, 6, 6, 6)), (bx0 + int(bw * prog), by0))
    d.text((bx0, by0 + 56), "Titik: 1 / 3", font=f22, fill=BONE + (255,))
    t = "Peringatan: 1 / 2"
    d.text((bx0 + bw - d.textlength(t, font=f22), by0 + 56), t, font=f22, fill=BONE + (255,))
    ctext(by0 + 110, "Status: Diam (tahan SPASI untuk maju)", R.font("WorkSans-Regular.ttf", 20), MUTED + (255,))
    return img.convert("RGB")


def main():
    frm = frame()
    R.save(frm, DIR, "frame.png")
    fill, empty = bar_fill(525, 38), bar_empty(525, 38)
    R.save(fill, DIR, "bar", "left.png")
    R.save(empty, DIR, "bar", "right.png")
    R.save(bar_fill(38, 525, vertical=True), DIR, "bar", "bottom.png")
    R.save(bar_empty(38, 525, vertical=True), DIR, "bar", "top.png")
    bg = hub_background()
    R.save(bg.convert("RGB"), DIR, "hub", "peta_hub.png")
    markers = {}
    for kind in ICONS:
        for st in ("idle", "hover", "done"):
            m = marker(kind, st)
            markers[(kind, st)] = m
            R.save(m, DIR, "hub", f"{kind}_{st}.png")
    slip = label_slip()
    R.save(slip, DIR, "hub", "label.png")
    R.save(preview_hub(bg, markers, slip), DIR, "_preview", "9_peta_hub.png")
    R.save(preview_logistik(T.night_scene(), frm, fill, empty), DIR, "_preview", "10_minigame_antar_logistik.png")
    for k, (x, y) in SPOTS.items():
        print("SPOT", k, round(x), round(y))


if __name__ == "__main__":
    main()
