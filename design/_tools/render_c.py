"""Reference C — Peta Kota Terbakar: merges A (charcoal on paper) and B (contour cartography)
with a hand-drawn plan of Purwokerto, 1947.

Usage: python render_c.py <fonts_dir> <out_root>
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_menu as R  # noqa: E402

W, H, SS = R.W, R.H, R.SS
PAPER = R.A_PAPER
INK = R.A_INK
VERM = np.array(R.A_VERM[:3], np.float32)
EMBER = R.B_EMBER
RIVER = np.array([92, 112, 132], np.float32)
DIR = "ref_C_peta_kota_terbakar"

# City frame (in 1x canvas units). North is up; the plan is rotated slightly.
CX, CY = 1300, 760
ANG = math.radians(-7)
UNIT = 1.0


def P(u, v, s=SS):
    """City-local (u east, v south) -> canvas pixels at scale s."""
    x = CX + (u * math.cos(ANG) - v * math.sin(ANG)) * UNIT
    y = CY + (u * math.sin(ANG) + v * math.cos(ANG)) * UNIT
    return (x * s, y * s)


def blend(arr, mask, color, k=1.0):
    m = (mask * k)[..., None]
    return arr * (1 - m) + np.asarray(color, np.float32) * m


def layer(w, h):
    return Image.new("L", (w, h), 0)


def arrf(img):
    return np.asarray(img, np.float32) / 255.0


# -----------------------------------------------------------------------------
def terrain(arr, w, h, faint):
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    ys = np.linspace(0, 1, h, dtype=np.float32)[:, None] * (h / w)
    wx = (R.fbm(w, h, 15, ((4, .6), (10, .4))) - .5) * .08
    wy = (R.fbm(w, h, 16, ((4, .6), (10, .4))) - .5) * .08
    px, py = xs + wx, ys + wy
    pk = (0.60, 0.09)
    r = np.sqrt((px - pk[0]) ** 2 + ((py - pk[1]) * 1.15) ** 2)
    hgt = np.exp(-r / 0.21)
    hgt += np.exp(-((px - 0.95) ** 2 + (py - 0.10) ** 2) / 0.010) * .18
    hgt += np.exp(-((px - 0.30) ** 2 + (py - 0.05) ** 2) / 0.016) * .20
    hgt += (R.fbm(w, h, 19) - .5) * .06
    edge, major = R.b_contours(hgt, 70, w, h)
    edge = arrf(Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)))
    major = arrf(Image.fromarray((major * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)))
    # contours fade out toward the plain where the city sits
    south = np.clip(1 - (ys / (h / w) - 0.18) / 0.42, 0, 1) ** 1.3
    k = (.42 if not faint else .16) * south
    km = (.70 if not faint else .26) * south
    arr = blend(arr, edge, INK + 30, 1) if False else arr
    arr = arr * (1 - (edge * k)[..., None]) + (INK + 40) * (edge * k)[..., None]
    arr = arr * (1 - (major * (km - k).clip(0))[..., None]) + INK * (major * (km - k).clip(0))[..., None]
    # engraved hatching inside the high ground, very light
    yy = np.arange(h, dtype=np.float32)[:, None]
    hatch = (np.sin(yy / (3.0 * SS) * math.pi) * .5 + .5)
    hv = np.clip((hgt - .35) / .5, 0, 1) * south * (.10 if not faint else .04)
    arr = arr * (1 - (hatch * hv)[..., None]) + INK * (hatch * hv)[..., None]
    return arr


def city(arr, w, h, faint):
    r = np.random.default_rng(4719)
    blocks = layer(w, h)
    db = ImageDraw.Draw(blocks)
    roads = layer(w, h)
    dr = ImageDraw.Draw(roads)
    fire = layer(w, h)
    df = ImageDraw.Draw(fire)
    rail = layer(w, h)
    drl = ImageDraw.Draw(rail)

    def inside(u, v):
        # irregular city footprint (kampung thinning outward)
        d = math.hypot(u / 430, v / 290)
        return d < 1 + 0.18 * math.sin(u * 0.02) * math.cos(v * 0.03)

    # street grid
    step_u, step_v = 46, 40
    us = list(range(-460, 470, step_u))
    vs = list(range(-320, 330, step_v))
    for u in us:
        pts = [P(u + r.normal(0, 1.5), v) for v in range(-320, 321, 8) if inside(u, v)]
        if len(pts) > 2:
            dr.line(pts, fill=150 if u % (step_u * 3) else 255, width=SS)
    for v in vs:
        pts = [P(u, v + r.normal(0, 1.5)) for u in range(-470, 471, 8) if inside(u, v)]
        if len(pts) > 2:
            dr.line(pts, fill=150 if v % (step_v * 3) else 255, width=SS)
    # two main roads: north to Baseh, and east-west
    dr.line([P(0, -420), P(0, 420)], fill=255, width=3 * SS)
    for k in range(-560, -420, 14):
        dr.line([P(0, k), P(0, k + 7)], fill=255, width=2 * SS)
    dr.line([P(-560, 0), P(560, 0)], fill=255, width=3 * SS)

    # alun-alun: open square north of the crossroads
    aw, ah = 70, 60
    sq = [P(-aw, -ah * 2 - 6), P(aw, -ah * 2 - 6), P(aw, -6), P(-aw, -6)]

    def in_square(u, v):
        return -aw - 10 <= u <= aw + 10 and -ah * 2 - 16 <= v <= 4

    # house blocks: many tiny rectangles
    for bu in range(len(us) - 1):
        for bv in range(len(vs) - 1):
            u0, u1 = us[bu] + 5, us[bu + 1] - 5
            v0, v1 = vs[bv] + 5, vs[bv + 1] - 5
            uc, vc = (u0 + u1) / 2, (v0 + v1) / 2
            if not inside(uc, vc) or in_square(uc, vc):
                continue
            dist = math.hypot(uc / 430, vc / 290)
            n = int(14 * (1.15 - dist) + r.integers(0, 4))
            for _ in range(max(0, n)):
                hu = r.uniform(u0, u1 - 6)
                hv = r.uniform(v0, v1 - 5)
                sw, sh = r.uniform(3, 8), r.uniform(3, 6)
                db.polygon([P(hu, hv), P(hu + sw, hv), P(hu + sw, hv + sh), P(hu, hv + sh)], fill=255)

    # alun-alun outline, twin banyans, mosque on the west
    dr.line(sq + [sq[0]], fill=255, width=2 * SS)
    for bu in (-22, 22):
        x, y = P(bu, -ah - 6)
        rr = 7 * SS
        db.ellipse([x - rr, y - rr, x + rr, y + rr], fill=255)
    mx, my = P(-aw - 26, -ah - 6)
    db.rectangle([mx - 11 * SS, my - 11 * SS, mx + 11 * SS, my + 11 * SS], fill=255)

    # landmarks (u, v, w, h) in city units
    gedung = (-36, 12, 72, 22)       # gedung pemerintahan, south of square
    pasar = (96, 52, 52, 34)
    for (u, v, bw, bh) in (gedung, pasar):
        db.polygon([P(u, v), P(u + bw, v), P(u + bw, v + bh), P(u, v + bh)], fill=255)

    # railway: east-west south of centre, with two stations and the sugar-mill branch
    rv = 150
    rpts = [P(u, rv + 18 * math.sin(u / 260)) for u in range(-620, 640, 6)]
    drl.line(rpts, fill=255, width=2 * SS)
    for i in range(0, len(rpts) - 1, 3):
        (x0, y0), (x1, y1) = rpts[i], rpts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * 5 * SS, dx / L * 5 * SS
        drl.line([(x0 - nx, y0 - ny), (x0 + nx, y0 + ny)], fill=200, width=SS)
    st_w = (-250, rv + 18 * math.sin(-250 / 260) - 22, 70, 16)
    st_e = (210, rv + 18 * math.sin(210 / 260) - 22, 70, 16)
    for (u, v, bw, bh) in (st_w, st_e):
        db.polygon([P(u, v), P(u + bw, v), P(u + bw, v + bh), P(u, v + bh)], fill=255)
    # sugar-mill branch, dashed (rel mati)
    bpts = [P(380 + t * 2.4, rv + 18 * math.sin(380 / 260) + t * 1.1) for t in range(0, 110)]
    for i in range(0, len(bpts) - 3, 6):
        drl.line([bpts[i], bpts[i + 3]], fill=230, width=2 * SS)

    # fire: burned blocks get vermilion hatching
    burn_sites = [st_w, st_e, gedung]
    for (u, v, bw, bh) in burn_sites:
        pad = 14
        for k in range(0, int(bw + bh + 2 * pad) * 2, 7):
            a = P(u - pad + k * .5, v - pad)
            b = P(u - pad, v - pad + k * .5)
            df.line([a, b], fill=255, width=SS)
    fire_mask_raw = arrf(fire)
    # clip hatching to an ellipse around each site
    clip = layer(w, h)
    dc = ImageDraw.Draw(clip)
    for (u, v, bw, bh) in burn_sites:
        x, y = P(u + bw / 2, v + bh / 2)
        rx, ry = (bw / 2 + 22) * SS, (bh / 2 + 20) * SS
        dc.ellipse([x - rx, y - ry, x + rx, y + ry], fill=255)
    clip = arrf(clip.filter(ImageFilter.GaussianBlur(6 * SS)))
    fire_mask = fire_mask_raw * clip

    # river Kali Kranji: winding north-south on the east side
    river = layer(w, h)
    drv = ImageDraw.Draw(river)
    rp = [P(300 + 40 * math.sin(v / 90) + 18 * math.sin(v / 37), v) for v in range(-700, 520, 6)]
    drv.line(rp, fill=255, width=4 * SS, joint="curve")
    drv.line([(x + 5 * SS, y) for x, y in rp], fill=140, width=SS)

    fade = 0.45 if faint else 1.0
    arr = blend(arr, arrf(roads.filter(ImageFilter.GaussianBlur(.5 * SS))), INK + 20, .55 * fade)
    arr = blend(arr, arrf(rail.filter(ImageFilter.GaussianBlur(.4 * SS))), INK, .85 * fade)
    arr = blend(arr, arrf(river.filter(ImageFilter.GaussianBlur(.6 * SS))), RIVER, .75 * fade)
    bl = arrf(blocks.filter(ImageFilter.GaussianBlur(.5 * SS)))
    arr = blend(arr, bl, INK, .80 * fade)

    if faint:
        return arr, None
    # ember glow + hatching + points + smoke
    xs = np.arange(w, dtype=np.float32)[None, :]
    yy = np.arange(h, dtype=np.float32)[:, None]
    glow = np.zeros((h, w), np.float32)
    for (u, v, bw, bh) in burn_sites:
        x, y = P(u + bw / 2, v + bh / 2)
        glow += np.exp(-(((xs - x) / (90 * SS)) ** 2 + ((yy - y) / (60 * SS)) ** 2))
    glow = np.clip(glow, 0, 1)
    arr = blend(arr, glow, VERM * .5 + PAPER * .5, .38)
    arr = blend(arr, fire_mask, VERM, .9)
    img = R.to_img(arr)
    d = ImageDraw.Draw(img, "RGBA")
    for (u, v, bw, bh) in burn_sites:
        cx, cy = P(u + bw / 2, v + bh / 2)
        for _ in range(70):
            ex = cx + r.normal(0, 30 * SS)
            ey = cy + r.normal(0, 18 * SS)
            rad = (0.6 + r.random() ** 3 * 2.6) * SS
            heat = r.random()
            d.ellipse([ex - rad, ey - rad, ex + rad, ey + rad], fill=(int(EMBER[0]), int(EMBER[1] + 60 * heat), int(EMBER[2] + 40 * heat), int(140 + 110 * heat)))
    arr = np.asarray(img, np.float32)
    smoke = np.zeros((h, w), np.float32)
    for (u, v, bw, bh) in burn_sites:
        bx, by = P(u + bw / 2, v)
        top = by - 300 * SS
        t = np.clip((by - yy) / (by - top), 0, 1)
        cxl = bx - 140 * SS * t ** 1.6
        width = (10 + 60 * t) * SS
        smoke += np.exp(-((xs - cxl) ** 2) / (2 * width ** 2)) * (t > 0) * (1 - t) ** .8
    sn = R.fbm(w, h, 707, ((20, .5), (60, .5)))
    smoke = np.clip(smoke * (.5 + .9 * sn), 0, 1) * .30
    arr = blend(arr, smoke, INK + 60)
    return arr, burn_sites


def scorch(arr, w, h):
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    ys = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    n = R.fbm(w, h, 61, ((5, .5), (13, .3), (40, .2)))
    d = np.sqrt((1 - xs) ** 2 * 1.0 + (1 - ys) ** 2 * 1.9)
    burnt = np.clip((0.15 - d + (n - .5) * .10) / 0.05, 0, 1)
    rim = np.clip(1 - np.abs((0.15 - d + (n - .5) * .10) - 0.0) / 0.010, 0, 1)
    arr = blend(arr, rim, EMBER * .8 + PAPER * .2, .55)
    arr = blend(arr, burnt, np.array([58, 42, 32], np.float32), .92)
    return arr


def fog(arr, w, h, faint):
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    ys = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    for i, (cells, amp) in enumerate(((3, .55), (6, .38), (12, .20))):
        n = R.fbm(w, h, 520 + i, ((cells, .7), (cells * 3, .3)))
        v = np.clip((n - .48) * 2.4, 0, 1) * amp
        v *= np.clip(1.25 - xs * .9, .25, 1)   # heavier to the west, over the menu
        if faint:
            v = np.clip(v * 1.5, 0, 1)
        arr = blend(arr, v, PAPER + 8)
    return arr


def scene(faint=False):
    w, h = W * SS, H * SS
    arr = np.asarray(R.a_paper(w, h, seed=33), np.float32)
    arr = terrain(arr, w, h, faint)
    arr, _ = city(arr, w, h, faint)
    arr = fog(arr, w, h, faint)
    if not faint:
        arr = scorch(arr, w, h)
    else:
        arr = arr * .7 + (PAPER + 6) * .3
    return R.to_img(arr).resize((W, H), Image.LANCZOS)


# -----------------------------------------------------------------------------
def annotations(img, header="LEMBAR 03  ·  PETA KOTA PURWOKERTO  ·  1947", skip=()):
    d = ImageDraw.Draw(img, "RGBA")
    mono = R.font("IBMPlexMono-Regular.ttf", 13)
    mono_s = R.font("IBMPlexMono-Regular.ttf", 12)
    ink = (35, 33, 31, 175)
    faint = (35, 33, 31, 95)
    verm = (194, 65, 45, 235)
    # header strip
    R.tracked(d, (54, 46), header, mono, ink, 2)
    R.tracked(d, (W - 54, 46), "07°25'S   109°14'E", mono, ink, 2, anchor_right=True)
    d.line([(54, 72), (W - 54, 72)], fill=faint, width=1)
    # graticule ticks on the right edge (B)
    for i in range(1, 5):
        y = 72 + i * (H - 72) / 5
        d.line([(W - 54, y), (W - 40, y)], fill=faint, width=1)

    def lab(u, v, text, dx, dy, c=ink, anchor_right=False):
        if text in skip:
            return
        x, y = P(u, v, 1)
        tw = R.tracked_width(d, text, mono_s, 2)
        x0 = x + dx - (tw if anchor_right else 0)
        y0 = y + dy
        d.rectangle([x0 - 6, y0 - 3, x0 + tw + 6, y0 + 18], fill=(236, 228, 213, 225))
        R.tracked(d, (x0, y0), text, mono_s, c, 2)

    lab(0, -70, "ALUN-ALUN", 84, -8)
    lab(-36, 22, "GEDUNG PEMERINTAHAN", -46, 18, verm, anchor_right=True)
    lab(122, 69, "PASAR", 34, -8)
    lab(-215, 140, "STASIUN BARAT", -2, -44, verm)
    lab(245, 135, "STASIUN TIMUR", 50, -40, verm)
    lab(430, 196, "REL PABRIK GULA", -20, 22)
    lab(330, -330, "KALI KRANJI", 18, 0, (70, 90, 110, 210))
    lab(0, -470, "KE BASEH  ↑", 16, -8)
    # Slamet summit marker
    sx, sy = 0.60 * W, 0.09 * W
    gw = R.tracked_width(d, "G. SLAMET  3428", mono_s, 2)
    d.rectangle([sx - 12, sy - 14, sx + 20 + gw, sy + 12], fill=(236, 228, 213, 225))
    d.polygon([(sx, sy - 7), (sx - 6, sy + 4), (sx + 6, sy + 4)], outline=ink)
    R.tracked(d, (sx + 14, sy - 9), "G. SLAMET  3428", mono_s, ink, 2)
    # legend (bottom-left of the map area, clear of the scorch)
    lx, ly = 600, H - 150
    d.line([(lx, ly - 14), (lx + 300, ly - 14)], fill=faint, width=1)
    R.tracked(d, (lx, ly - 40), "KETERANGAN", mono_s, ink, 3)
    for k in range(6):
        d.line([(lx + k * 4, ly + 12), (lx + k * 4 + 10, ly + 2)], fill=verm, width=1)
    R.tracked(d, (lx + 40, ly), "DIBUMIHANGUSKAN", mono_s, ink, 2)
    d.line([(lx, ly + 34), (lx + 26, ly + 34)], fill=(35, 33, 31, 220), width=2)
    for k in range(4):
        d.line([(lx + 3 + k * 7, ly + 30), (lx + 3 + k * 7, ly + 38)], fill=(35, 33, 31, 200), width=1)
    R.tracked(d, (lx + 40, ly + 25), "REL KERETA", mono_s, ink, 2)
    d.line([(lx, ly + 60), (lx + 26, ly + 60)], fill=(92, 112, 132, 230), width=3)
    R.tracked(d, (lx + 40, ly + 51), "SUNGAI", mono_s, ink, 2)
    return img


# -----------------------------------------------------------------------------
def logo():
    w, h = 1400, 600
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ink = (35, 33, 31, 255)
    big = R.font("Gloock-Regular.ttf", 320)
    ital = R.font("InstrumentSerif-Italic.ttf", 92)
    mono = R.font("IBMPlexMono-Regular.ttf", 20)
    t = "1947"
    tw = R.tracked_width(d, t, big, 16)
    R.tracked(d, ((w - tw) / 2, 0), t, big, ink, 16)
    sub = "Before the Mist"
    sw = d.textlength(sub, font=ital)
    d.text(((w - sw) / 2, 372), sub, font=ital, fill=ink)
    y = 500
    # contour-ring mark flanked by rules, with an ember core
    d.line([(w / 2 - 300, y), (w / 2 - 30, y)], fill=ink, width=2)
    d.line([(w / 2 + 30, y), (w / 2 + 300, y)], fill=ink, width=2)
    for rr in (18, 12):
        d.ellipse([w / 2 - rr, y - rr * .8, w / 2 + rr, y + rr * .8], outline=ink, width=2)
    d.ellipse([w / 2 - 5, y - 5, w / 2 + 5, y + 5], fill=R.A_VERM)
    cap = "PURWOKERTO  ·  1947"
    cw = R.tracked_width(d, cap, mono, 8)
    R.tracked(d, ((w - cw) / 2, 540), cap, mono, (35, 33, 31, 170), 8)
    a = np.asarray(img.getchannel("A"), np.float32)
    tex = .86 + .14 * R.fbm(w, h, 56, ((40, .5), (160, .5)))
    img.putalpha(Image.fromarray(np.clip(a * tex, 0, 255).astype(np.uint8)))
    return img


def icon():
    s = 4
    n = 256 * s
    img = R.a_paper(n, n, seed=27).convert("RGBA")
    m = Image.new("L", (n, n), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, n - 1, n - 1], radius=48 * s, fill=255)
    img.putalpha(m)
    d = ImageDraw.Draw(img)
    cx, cy = n / 2, n / 2 + 4 * s
    # snail spiral drawn as three parallel contour lines
    for k, (r0, wd, col) in enumerate(((3.0, 5, (35, 33, 31, 255)), (4.4, 2, (35, 33, 31, 170)), (5.8, 2, (35, 33, 31, 110)))):
        pts = R.spiral_points(cx, cy, r0 * s, 2.75, 0.19)
        d.line(pts, fill=col, width=wd * s, joint="curve")
    glow = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - 34 * s, cy - 30 * s, cx + 34 * s, cy + 38 * s], fill=(232, 106, 44, 140))
    glow = glow.filter(ImageFilter.GaussianBlur(14 * s))
    img = Image.alpha_composite(img, Image.composite(glow, Image.new("RGBA", (n, n), (0, 0, 0, 0)), m))
    d = ImageDraw.Draw(img)
    d.ellipse([cx - 9 * s, cy - 5 * s, cx + 9 * s, cy + 13 * s], fill=R.A_VERM)
    d.rounded_rectangle([3 * s, 3 * s, n - 3 * s, n - 3 * s], radius=46 * s, outline=(35, 33, 31, 120), width=3 * s)
    img.putalpha(m)
    return img.resize((256, 256), Image.LANCZOS)


def overlay_main():
    img = R.a_overlay_main()
    d = ImageDraw.Draw(img)
    x = 470
    for y in range(180, H - 140, 60):  # registration ticks along the rule (B)
        d.line([(x, y), (x + 8, y)], fill=(35, 33, 31, 90), width=1)
    return img


def confirm():
    n = R.fbm(W, H, 77, ((5, .6), (16, .4)))
    alpha = .68 + .1 * (n - .5)
    col = np.ones((H, W, 3), np.float32) * np.array([38, 30, 26], np.float32)
    return R.to_img(col, alpha)


def save(img, *parts):
    R.save(img, DIR, *parts)


def main():
    bg = annotations(scene())
    save(bg, "main_menu.png")
    gm = scene(faint=True)
    save(gm, "game_menu.png")
    om = overlay_main(); save(om, "overlay", "main_menu.png")
    og = R.a_overlay_game(); save(og, "overlay", "game_menu.png")
    cf = confirm(); save(cf, "overlay", "confirm.png")
    lg = logo(); save(lg, "logo.png")
    ic = icon(); save(ic, "window_icon.png")
    nav = R.font("InstrumentSerif-Regular.ttf", 42)
    ink = (35, 33, 31, 215)
    save(R.preview_main(bg, om, lg, nav, ink, (70, 140), 380), "_preview", "1_main_menu.png")
    save(R.preview_game(gm, og, R.font("Gloock-Regular.ttf", 64), R.font("InstrumentSerif-Regular.ttf", 34), (35, 33, 31, 230), R.A_VERM), "_preview", "2_game_menu.png")
    save(R.preview_confirm(gm, og, cf, (236, 229, 214, 250), (35, 33, 31, 240), R.font("InstrumentSerif-Regular.ttf", 44), R.font("InstrumentSerif-Regular.ttf", 40), R.A_VERM), "_preview", "3_confirm.png")


if __name__ == "__main__":
    main()
