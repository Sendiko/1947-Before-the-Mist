"""Render main-menu & identity assets (two reference directions) for 1947 Before the Mist.

Usage: python render_menu.py <fonts_dir> <out_root>
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = sys.argv[1]
OUT = sys.argv[2]
W, H = 1920, 1080
SS = 2  # supersampling for scene art
rng = np.random.default_rng(1947)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def smooth_noise(w, h, cells, seed):
    r = np.random.default_rng(seed)
    small = r.random((max(2, int(h / w * cells)), cells))
    im = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32) / 255.0


def fbm(w, h, seed, octaves=((6, .5), (14, .27), (34, .15), (80, .08))):
    acc = np.zeros((h, w), np.float32)
    tot = 0
    for i, (c, a) in enumerate(octaves):
        acc += smooth_noise(w, h, c, seed + i * 31) * a
        tot += a
    return acc / tot


def to_img(arr_rgb, alpha=None):
    arr = np.clip(arr_rgb, 0, 255).astype(np.uint8)
    if alpha is None:
        return Image.fromarray(arr, "RGB")
    a = np.clip(alpha * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([arr, a]), "RGBA")


def tracked(draw, xy, text, fnt, fill, tracking, anchor_right=False):
    """Draw text with letter-spacing; returns total width."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x, y = xy
    if anchor_right:
        x -= total
    for ch, cw in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += cw + tracking
    return total


def tracked_width(draw, text, fnt, tracking):
    return sum(draw.textlength(ch, font=fnt) for ch in text) + tracking * (len(text) - 1)


def save(img, *parts):
    p = os.path.join(OUT, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    img.save(p, optimize=True)
    print("saved", p, img.size)


# =============================================================================
# DIRECTION A — KABUT ARANG
# =============================================================================
A_PAPER = np.array([233, 225, 209], np.float32)
A_INK = np.array([35, 33, 31], np.float32)
A_VERM = hexc("#C2412D")


def a_paper(w, h, seed=3):
    base = np.ones((h, w, 3), np.float32) * A_PAPER
    mott = fbm(w, h, seed)[..., None]
    base += (mott - .5) * 26 * np.array([1, .95, .85])
    grain = rng.normal(0, 7, (h, w, 1)).astype(np.float32)
    base += grain
    img = to_img(base)
    # fibres
    d = ImageDraw.Draw(img, "RGBA")
    fr = np.random.default_rng(seed + 9)
    for _ in range(int(w * h / 9000)):
        x, y = fr.random() * w, fr.random() * h
        ang = fr.random() * math.pi
        ln = 4 + fr.random() * 18 * (w / 1920)
        c = (150, 138, 118, int(18 + fr.random() * 26))
        d.line([(x, y), (x + math.cos(ang) * ln, y + math.sin(ang) * ln)], fill=c, width=1)
    return img


def ridge_profile(xs, cx, half, peak_y, base_y, power, rough, seed, amp):
    t = np.abs(xs - cx) / half
    prof = base_y - (base_y - peak_y) * np.exp(-np.power(t, power))
    r = np.random.default_rng(seed)
    n = np.zeros_like(xs, dtype=np.float32)
    for k, a in ((3, 1), (9, .5), (27, .25), (81, .12)):
        ph = r.random() * 6.28
        n += a * np.sin(xs / xs.max() * k * 6.28 + ph) * (r.random() * .6 + .7)
    return prof + n * rough * amp


def a_scene(faint=False):
    w, h = W * SS, H * SS
    img = a_paper(w, h)
    arr = np.asarray(img, np.float32)
    xs = np.arange(w, dtype=np.float32)
    yy = np.arange(h, dtype=np.float32)[:, None]
    hatch = (np.sin(yy / (3.0 * SS) * math.pi) * .5 + .5)  # horizontal engraving
    # layers: (cx, half, peak, base, power, rough, value 0..1 of ink)
    layers = [
        (0.70, 0.46, 0.20, 0.60, 1.25, 5, 0.22),   # G. Slamet, far and pale
        (0.30, 0.42, 0.52, 0.70, 1.8, 7, 0.36),
        (0.86, 0.30, 0.55, 0.74, 1.6, 6, 0.50),
        (0.48, 0.60, 0.66, 0.82, 2.2, 5, 0.66),
    ]
    fogn = fbm(w, 1, 77, ((5, .6), (17, .3), (40, .1)))[0]
    for i, (cx, half, pk, bs, pw, rough, val) in enumerate(layers):
        prof = ridge_profile(xs, cx * w, half * w, pk * h, bs * h + 400 * SS, pw, rough, 11 + i, SS * 2.2)
        mask = (yy >= prof[None, :]).astype(np.float32)
        # soft edge
        mimg = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8 * SS))
        mask = np.asarray(mimg, np.float32) / 255.0
        if faint:
            val *= .45
        col = A_PAPER * (1 - val) + A_INK * val
        tex = col[None, None, :] * (1 - .10 * hatch[..., None] * val * 1.4)
        arr = arr * (1 - mask[..., None]) + tex * mask[..., None]
        # fog pooling in the valley above the next layer
        if i < len(layers) - 1:
            nxt = layers[i + 1]
            fy = (nxt[2] + (nxt[3] - nxt[2]) * .55) * h
            band = 150 * SS
            g = np.clip(1 - np.abs(yy - fy) / band, 0, 1) ** 1.6
            g = g * (0.55 + 0.45 * fogn[None, :]) * (0.62 if not faint else 0.85)
            fog = A_PAPER + 10
            arr = arr * (1 - g[..., None]) + fog * g[..., None]
    if not faint:
        arr = a_town(arr, w, h, xs, yy)
    # global low mist
    top = np.clip((yy / h - .05) / .3, 0, 1)
    veil = (1 - top) * .18
    arr = arr * (1 - veil[..., None]) + (A_PAPER + 8) * veil[..., None]
    if faint:
        arr = arr * .55 + (A_PAPER + 6) * .45
    img = to_img(arr)
    return img


def a_town(arr, w, h, xs, yy):
    r = np.random.default_rng(1945)
    horizon = 0.875 * h
    # fire seam: glow behind the town
    glow = np.zeros((h, w), np.float32)
    gx0, gx1 = 0.50 * w, 0.97 * w
    for _ in range(9):
        cx = gx0 + r.random() * (gx1 - gx0)
        sx = (40 + r.random() * 90) * SS
        glow += np.exp(-((xs[None, :] - cx) ** 2) / (2 * sx ** 2)) * np.exp(-((yy - horizon) ** 2) / (2 * (34 * SS) ** 2)) * (0.5 + r.random() * .5)
    glow = np.clip(glow, 0, 1) * .42
    verm = np.array(A_VERM[:3], np.float32)
    arr = arr * (1 - glow[..., None]) + (verm * .55 + A_PAPER * .45) * glow[..., None]
    # smoke columns
    smoke = np.zeros((h, w), np.float32)
    for _ in range(6):
        cx = gx0 + r.random() * (gx1 - gx0)
        top = horizon - (180 + r.random() * 260) * SS
        lean = (r.random() - .3) * 120 * SS
        t = np.clip((horizon - yy) / (horizon - top), 0, 1)
        cxl = cx + lean * t ** 1.5
        width = (8 + 46 * t) * SS
        col = np.exp(-((xs[None, :] - cxl) ** 2) / (2 * width ** 2)) * (t > 0) * (1 - t) ** .7
        smoke += col * (.5 + r.random() * .4)
    sn = fbm(w, h, 404, ((20, .5), (60, .5)))
    smoke = np.clip(smoke * (.6 + .8 * sn), 0, 1) * .22
    arr = arr * (1 - smoke[..., None]) + (A_INK + 70) * smoke[..., None]
    # vermilion seam behind the town: a single hairline over the burning stretch
    seam = np.exp(-((yy - (horizon - 3 * SS)) ** 2) / (2 * (1.1 * SS) ** 2))
    span = np.clip((xs - 0.54 * w) / (0.06 * w), 0, 1) * np.clip((0.985 * w - xs) / (0.04 * w), 0, 1)
    s = seam * span[None, :] * .9
    arr = arr * (1 - s[..., None]) + verm * s[..., None]
    # low mist: the lower foothills sink into paper-white fog
    lown = fbm(w, 1, 909, ((6, .6), (19, .4)))[0]
    low = np.clip((yy - (horizon - 50 * SS)) / (170 * SS), 0, 1) ** .9
    low = np.clip(low * (0.88 + 0.24 * lown[None, :]), 0, 1)
    arr = arr * (1 - low[..., None]) + (A_PAPER + 6) * low[..., None]
    # town on its own layer so it can dissolve westward without banding
    town = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(town)
    ink = 255
    # town silhouette: rooftops along horizon, densest on the right
    x = 0.44 * w
    while x < w:
        dens = (x / w - 0.44) / 0.56
        bw = (18 + r.random() * 46) * SS
        bh = (6 + r.random() * 20 * (0.4 + dens)) * SS
        base = horizon + 12 * SS
        kind = r.random()
        if kind < .55:  # gabled roof (joglo/limasan feel)
            d.polygon([(x, base), (x, base - bh), (x + bw * .5, base - bh - bw * .32), (x + bw, base - bh), (x + bw, base)], fill=ink)
        elif kind < .8:
            d.rectangle([x, base - bh, x + bw, base], fill=ink)
        else:  # palm / tree
            d.rectangle([x + bw * .45, base - bh * 2.2, x + bw * .55, base], fill=ink)
            d.ellipse([x + bw * .15, base - bh * 2.2 - bw * .3, x + bw * .85, base - bh * 2.2 + bw * .15], fill=ink)
        x += bw + r.random() * 6 * SS
    # the station shed: long low roof
    sx = 0.62 * w
    d.polygon([(sx, horizon + 12 * SS), (sx + 8 * SS, horizon - 22 * SS), (sx + 240 * SS, horizon - 22 * SS), (sx + 248 * SS, horizon + 12 * SS)], fill=ink)
    # thin ground strip under the town
    d.rectangle([0.40 * w, horizon + 10 * SS, w, horizon + 22 * SS], fill=ink)
    ta = np.asarray(town.filter(ImageFilter.GaussianBlur(.6 * SS)), np.float32) / 255
    fade = np.clip((xs - 0.44 * w) / (0.24 * w), 0, 1) ** 1.2
    # the town's base also melts into the low mist
    base_fade = 1 - np.clip((yy - (horizon + 8 * SS)) / (40 * SS), 0, 1) * .55
    ta = ta * fade[None, :] * base_fade
    arr = arr * (1 - ta[..., None]) + A_INK * ta[..., None]
    return arr


def a_annotations(img, scale=1):
    d = ImageDraw.Draw(img, "RGBA")
    s = scale
    mono = font("IBMPlexMono-Regular.ttf", 13 * s)
    ink = (35, 33, 31, 150)
    faint = (35, 33, 31, 90)
    # right-edge altitude scale
    x = (W - 54) * s
    top, bot = 120 * s, int(H * .76) * s
    d.line([(x, top), (x, bot)], fill=faint, width=s)
    for i in range(0, 15):
        y = top + (bot - top) * i / 14
        ln = 14 * s if i % 2 == 0 else 7 * s
        d.line([(x - ln, y), (x, y)], fill=faint, width=s)
        if i % 2 == 0:
            alt = int(3428 - (3428 - 75) * i / 14)
            tw = d.textlength(f"{alt}", font=mono)
            d.text((x - ln - 8 * s - tw, y - 9 * s), f"{alt}", font=mono, fill=ink)
    # peak marker for Slamet
    px, py = int(0.70 * W * s), int(0.20 * H * s) - 10 * s
    d.line([(px, py - 16 * s), (px, py - 4 * s)], fill=ink, width=s)
    d.text((px + 8 * s, py - 26 * s), "G. SLAMET  3428", font=mono, fill=ink)
    # top coordinates
    tracked(d, ((W - 54) * s, 54 * s), "07°14′S   109°12′E", mono, ink, 2 * s, anchor_right=True)
    tracked(d, (54 * s, 54 * s), "LEMBAR 01  ·  PURWOKERTO  ·  1947", mono, ink, 2 * s)
    d.line([(54 * s, 80 * s), ((W - 54) * s, 80 * s)], fill=faint, width=s)
    return img


def a_logo():
    w, h = 1400, 600
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ink = (35, 33, 31, 255)
    big = font("Gloock-Regular.ttf", 330)
    mono = font("IBMPlexMono-Regular.ttf", 40)
    small = font("IBMPlexMono-Regular.ttf", 20)
    t = "1947"
    tw = tracked_width(d, t, big, 18)
    tracked(d, ((w - tw) / 2, 20), t, big, ink, 18)
    yrule = 400
    d.line([(150, yrule), (w / 2 - 22, yrule)], fill=ink, width=2)
    d.line([(w / 2 + 22, yrule), (w - 150, yrule)], fill=ink, width=2)
    d.ellipse([w / 2 - 7, yrule - 7, w / 2 + 7, yrule + 7], fill=A_VERM)
    sub = "BEFORE THE MIST"
    sw = tracked_width(d, sub, mono, 22)
    tracked(d, ((w - sw) / 2, 440), sub, mono, ink, 22)
    cap = "PURWOKERTO — BANYUMAS"
    cw = tracked_width(d, cap, small, 9)
    tracked(d, ((w - cw) / 2, 518), cap, small, (35, 33, 31, 170), 9)
    # printed-ink texture
    a = np.asarray(img.getchannel("A"), np.float32)
    tex = .86 + .14 * fbm(w, h, 55, ((40, .5), (160, .5)))
    img.putalpha(Image.fromarray(np.clip(a * tex, 0, 255).astype(np.uint8)))
    return img


def spiral_points(cx, cy, r0, turns, a_growth, steps=900, start=0):
    pts = []
    for i in range(steps):
        th = start + turns * 2 * math.pi * i / steps
        r = r0 * math.exp(a_growth * th)
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
    return pts


def a_icon():
    s = 4
    n = 256 * s
    img = a_paper(n, n, seed=21).convert("RGBA")
    m = Image.new("L", (n, n), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, n - 1, n - 1], radius=48 * s, fill=255)
    img.putalpha(m)
    d = ImageDraw.Draw(img)
    pts = spiral_points(n / 2, n / 2 + 6 * s, 3.2 * s, 3.1, 0.19)
    d.line(pts, fill=(35, 33, 31, 255), width=9 * s, joint="curve")
    d.ellipse([n / 2 - 9 * s, n / 2 - 3 * s, n / 2 + 9 * s, n / 2 + 15 * s], fill=A_VERM)
    d.rounded_rectangle([3 * s, 3 * s, n - 3 * s, n - 3 * s], radius=46 * s, outline=(35, 33, 31, 120), width=3 * s)
    return img.resize((256, 256), Image.LANCZOS)


def a_overlay_main():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pw = 520
    xs = np.arange(W, dtype=np.float32)
    a = np.where(xs < pw - 140, .86, np.clip((pw - xs) / 140, 0, 1) * .86)
    alpha = np.tile(a, (H, 1))
    col = np.ones((H, W, 3), np.float32) * (A_PAPER + 6)
    img = to_img(col, alpha)
    d = ImageDraw.Draw(img)
    d.line([(pw - 50, 140), (pw - 50, H - 140)], fill=(35, 33, 31, 90), width=1)
    d.line([(pw - 50, 140), (pw - 50, 176)], fill=A_VERM, width=2)
    return img


def a_overlay_game():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 440, H], fill=(239, 232, 218, 225))
    d.line([(440, 0), (440, H)], fill=(35, 33, 31, 110), width=1)
    d.line([(440, 120), (440, 160)], fill=A_VERM, width=3)
    # content frame with registration ticks
    x0, y0, x1, y1 = 500, 60, W - 60, H - 60
    c = (35, 33, 31, 120)
    d.rectangle([x0, y0, x1, y1], outline=(35, 33, 31, 60), width=1)
    t = 18
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(x, y), (x + t * sx, y)], fill=c, width=2)
        d.line([(x, y), (x, y + t * sy)], fill=c, width=2)
    return img


def a_confirm():
    n = fbm(W, H, 88, ((5, .6), (16, .4)))
    alpha = .66 + .1 * (n - .5)
    col = np.ones((H, W, 3), np.float32) * np.array([29, 27, 25], np.float32)
    return to_img(col, alpha)


# =============================================================================
# DIRECTION B — KARTOGRAFI BARA
# =============================================================================
B_BG = np.array([12, 17, 27], np.float32)
B_LINE = np.array([128, 150, 172], np.float32)
B_BONE = (237, 230, 214, 255)
B_EMBER = np.array([232, 106, 44], np.float32)


def b_height(w, h):
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    ys = np.linspace(0, 1, h, dtype=np.float32)[:, None] * (h / w)
    warp_x = (fbm(w, h, 5, ((4, .6), (10, .4))) - .5) * .09
    warp_y = (fbm(w, h, 6, ((4, .6), (10, .4))) - .5) * .09
    px, py = xs + warp_x, ys + warp_y
    cx, cy = 0.64, 0.33 * (h / w) / (1080 / 1920) * (1080 / 1920)
    cy = 0.33 * (h / w)
    r = np.sqrt((px - cx) ** 2 + (py - cy) ** 2)
    hgt = np.exp(-r / 0.17) * 1.0
    hgt += np.exp(-((px - 0.40) ** 2 + (py - 0.22 * (h / w)) ** 2) / 0.012) * .22   # flank
    hgt += np.exp(-((px - 0.88) ** 2 + (py - 0.18 * (h / w)) ** 2) / 0.006) * .15
    hgt += (fbm(w, h, 9) - .5) * .09
    # gentle plain falling to the south-east (Purwokerto)
    hgt += (1 - ys / (h / w)) * .05
    return hgt


def b_contours(hgt, levels, w, h):
    q = np.floor(hgt * levels).astype(np.int32)
    edge = np.zeros_like(q, dtype=bool)
    edge[:, 1:] |= q[:, 1:] != q[:, :-1]
    edge[1:, :] |= q[1:, :] != q[:-1, :]
    idx = np.zeros_like(edge, dtype=bool)
    major = (q % 5 == 0)
    idx[:, 1:] |= edge[:, 1:] & major[:, 1:]
    idx[1:, :] |= edge[1:, :] & major[1:, :]
    return edge.astype(np.float32), idx.astype(np.float32)


def b_scene(faint=False):
    w, h = W * SS, H * SS
    yy = np.arange(h, dtype=np.float32)[:, None] / h
    xs = np.arange(w, dtype=np.float32)[None, :] / w
    arr = np.ones((h, w, 3), np.float32) * B_BG
    arr += (yy * 6)[..., None] * np.array([.4, .6, 1.0])
    arr += (fbm(w, h, 12) - .5)[..., None] * 10
    hgt = b_height(w, h)
    edge, major = b_contours(hgt, 64, w, h)
    edge = np.asarray(Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)), np.float32) / 255
    major = np.asarray(Image.fromarray((major * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)), np.float32) / 255
    k = .32 if not faint else .12
    km = .62 if not faint else .22
    arr = arr * (1 - edge[..., None] * k) + B_LINE * edge[..., None] * k
    arr = arr * (1 - major[..., None] * (km - k)) + (B_LINE + 40) * major[..., None] * (km - k)
    # graticule
    for gx in range(1, 8):
        x = int(gx * w / 8)
        arr[:, x:x + SS] = arr[:, x:x + SS] * .86 + (B_LINE + 20) * .14
    for gy in range(1, 5):
        y = int(gy * h / 5)
        arr[y:y + SS, :] = arr[y:y + SS, :] * .86 + (B_LINE + 20) * .14
    if not faint:
        arr = b_embers(arr, w, h)
    # fog veils, heavier to the west (left)
    for i, (cells, amp) in enumerate(((3, .30), (7, .22), (15, .12))):
        n = fbm(w, h, 300 + i, ((cells, .7), (cells * 3, .3)))
        v = np.clip((n - .45) * 2.2, 0, 1) * amp
        v *= (1.25 - xs * .75)
        arr = arr * (1 - v[..., None]) + np.array([150, 170, 192], np.float32) * v[..., None]
    if faint:
        arr = arr * .6 + B_BG * .4
    # vignette
    vx = (xs - .5) ** 2 * 1.2 + (yy - .5) ** 2 * 1.6
    vig = np.clip(vx * .9, 0, .55)
    arr = arr * (1 - vig[..., None]) + B_BG * .5 * vig[..., None]
    return to_img(arr)


CITY = (0.80, 0.80)
BASEH = (0.69, 0.53)


def b_embers(arr, w, h):
    r = np.random.default_rng(1947)
    xs = np.arange(w, dtype=np.float32)[None, :]
    yy = np.arange(h, dtype=np.float32)[:, None]
    cx, cy = CITY[0] * w, CITY[1] * h
    glow = np.exp(-(((xs - cx) / (260 * SS)) ** 2 + ((yy - cy) / (150 * SS)) ** 2))
    glow2 = np.exp(-(((xs - cx) / (90 * SS)) ** 2 + ((yy - cy) / (60 * SS)) ** 2))
    g = np.clip(glow * .38 + glow2 * .35, 0, 1)
    arr = arr * (1 - g[..., None]) + B_EMBER * g[..., None]
    img = to_img(arr)
    d = ImageDraw.Draw(img, "RGBA")
    # city street grid, faint
    for i in range(-6, 7):
        x = cx + i * 22 * SS
        d.line([(x, cy - 120 * SS), (x + 30 * SS, cy + 120 * SS)], fill=(232, 150, 90, 26), width=SS)
        y = cy + i * 18 * SS
        d.line([(cx - 170 * SS, y), (cx + 170 * SS, y - 20 * SS)], fill=(232, 150, 90, 22), width=SS)
    # ember points
    for _ in range(520):
        ex = cx + r.normal(0, 85 * SS)
        ey = cy + r.normal(0, 52 * SS)
        rad = (0.6 + r.random() ** 3 * 3.2) * SS
        heat = r.random()
        col = (255, int(150 + 90 * heat), int(60 + 90 * heat ** 3), int(120 + 135 * heat))
        d.ellipse([ex - rad, ey - rad, ex + rad, ey + rad], fill=col)
    # dashed route from the city up to Baseh
    bx, by = BASEH[0] * w, BASEH[1] * h
    pts = []
    for i in range(120):
        t = i / 119
        x = cx + (bx - cx) * t + math.sin(t * 9) * 18 * SS
        y = cy + (by - cy) * t + math.cos(t * 7) * 10 * SS
        pts.append((x, y))
    for i in range(0, len(pts) - 2, 4):
        d.line([pts[i], pts[i + 2]], fill=(237, 230, 214, 120), width=2 * SS)
    return np.asarray(img.convert("RGB"), np.float32)


def b_annotations(img):
    d = ImageDraw.Draw(img, "RGBA")
    mono = font("DMMono-Regular.ttf", 13)
    lab = (196, 208, 222, 150)
    faint = (196, 208, 222, 80)
    # degree markers on top and right edges
    for gx in range(1, 8):
        x = gx * W / 8
        d.line([(x, 34), (x, 46)], fill=faint, width=1)
        txt = f"109°{gx * 4 + 2:02d}'"
        tw = d.textlength(txt, font=mono)
        d.text((x - tw / 2, 14), txt, font=mono, fill=lab)
    for gy in range(1, 5):
        y = gy * H / 5
        d.line([(W - 46, y), (W - 34, y)], fill=faint, width=1)
        txt = f"07°{gy * 6 + 3:02d}'"
        tw = d.textlength(txt, font=mono)
        d.text((W - 52 - tw, y - 20), txt, font=mono, fill=lab)
    # station labels
    def marker(x, y, text, tri=False, ember=False):
        c = (232, 140, 80, 230) if ember else (237, 230, 214, 210)
        if tri:
            d.polygon([(x, y - 7), (x - 6, y + 4), (x + 6, y + 4)], outline=c)
        else:
            d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=c, width=1)
        tracked(d, (x + 14, y - 9), text, mono, c, 2)
    marker(0.64 * W, 0.33 * H, "G. SLAMET  3428", tri=True)
    marker(BASEH[0] * W, BASEH[1] * H, "BASEH")
    marker(CITY[0] * W + 120, CITY[1] * H - 70, "PURWOKERTO", ember=True)
    # scale bar bottom right
    x1, y = W - 60, H - 46
    x0 = x1 - 200
    d.line([(x0, y), (x1, y)], fill=lab, width=1)
    for i in range(5):
        xx = x0 + i * 50
        d.line([(xx, y - 5), (xx, y + 5)], fill=lab, width=1)
    d.rectangle([x0, y - 2, x0 + 50, y + 2], fill=lab)
    d.rectangle([x0 + 100, y - 2, x0 + 150, y + 2], fill=lab)
    tracked(d, (x0, y - 26), "0     5     10 KM", mono, lab, 1)
    return img


def b_logo():
    w, h = 1400, 600
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    big = font("BigShoulders-Bold.ttf", 360)
    ital = font("InstrumentSerif-Italic.ttf", 96)
    mono = font("DMMono-Regular.ttf", 20)
    t = "1947"
    tw = tracked_width(d, t, big, 26)
    tracked(d, ((w - tw) / 2, 0), t, big, B_BONE, 26)
    sub = "Before the Mist"
    sw = d.textlength(sub, font=ital)
    d.text(((w - sw) / 2, 400), sub, font=ital, fill=B_BONE)
    ember = tuple(int(v) for v in B_EMBER) + (255,)
    y = 528
    d.line([(w / 2 - 260, y), (w / 2 - 16, y)], fill=ember, width=2)
    d.line([(w / 2 + 16, y), (w / 2 + 260, y)], fill=ember, width=2)
    d.ellipse([w / 2 - 6, y - 6, w / 2 + 6, y + 6], outline=ember, width=2)
    cap = "07°25'S  ·  109°14'E"
    cw = tracked_width(d, cap, mono, 6)
    tracked(d, ((w - cw) / 2, 554), cap, mono, (237, 230, 214, 170), 6)
    return img


def b_icon():
    s = 4
    n = 256 * s
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    bg = Image.new("RGBA", (n, n), tuple(int(v) for v in B_BG) + (255,))
    m = Image.new("L", (n, n), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, n - 1, n - 1], radius=48 * s, fill=255)
    img.paste(bg, (0, 0), m)
    d = ImageDraw.Draw(img)
    cx, cy = n * .52, n * .48
    r = np.random.default_rng(3)
    for i in range(9, 0, -1):
        rad = i * 12.5 * s
        pts = []
        for k in range(181):
            th = k / 180 * 2 * math.pi
            wob = 1 + .06 * math.sin(th * 3 + i) + .03 * math.sin(th * 5 + i * 2)
            pts.append((cx + rad * wob * math.cos(th), cy + rad * wob * .92 * math.sin(th)))
        col = (160, 180, 200, 255) if i % 3 == 0 else (110, 130, 152, 255)
        d.line(pts, fill=col, width=(3 if i % 3 == 0 else 2) * s)
    ember = tuple(int(v) for v in B_EMBER) + (255,)
    ex, ey = n * .74, n * .76
    glow = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([ex - 40 * s, ey - 40 * s, ex + 40 * s, ey + 40 * s], fill=ember[:3] + (150,))
    glow = glow.filter(ImageFilter.GaussianBlur(18 * s))
    img = Image.alpha_composite(img, Image.composite(glow, Image.new("RGBA", (n, n), (0, 0, 0, 0)), m))
    d = ImageDraw.Draw(img)
    d.ellipse([ex - 11 * s, ey - 11 * s, ex + 11 * s, ey + 11 * s], fill=ember)
    return img.resize((256, 256), Image.LANCZOS)


def b_overlay_main():
    pw = 520
    xs = np.arange(W, dtype=np.float32)
    a = np.where(xs < pw - 160, .84, np.clip((pw - xs) / 160, 0, 1) * .84)
    col = np.ones((H, W, 3), np.float32) * np.array([8, 11, 18], np.float32)
    img = to_img(col, np.tile(a, (H, 1)))
    d = ImageDraw.Draw(img)
    d.line([(pw - 50, 140), (pw - 50, H - 140)], fill=(196, 208, 222, 60), width=1)
    d.line([(pw - 50, 140), (pw - 50, 176)], fill=tuple(int(v) for v in B_EMBER) + (255,), width=2)
    return img


def b_overlay_game():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 440, H], fill=(8, 11, 18, 228))
    d.line([(440, 0), (440, H)], fill=(196, 208, 222, 70), width=1)
    d.line([(440, 120), (440, 160)], fill=tuple(int(v) for v in B_EMBER) + (255,), width=3)
    x0, y0, x1, y1 = 500, 60, W - 60, H - 60
    d.rectangle([x0, y0, x1, y1], fill=(8, 11, 18, 120), outline=(196, 208, 222, 50), width=1)
    c = (196, 208, 222, 140)
    t = 18
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(x, y), (x + t * sx, y)], fill=c, width=2)
        d.line([(x, y), (x, y + t * sy)], fill=c, width=2)
    return img


def b_confirm():
    n = fbm(W, H, 99, ((5, .6), (16, .4)))
    alpha = .72 + .1 * (n - .5)
    col = np.ones((H, W, 3), np.float32) * np.array([6, 9, 15], np.float32)
    return to_img(col, alpha)


# =============================================================================
# previews
# =============================================================================
def preview_main(bg, overlay, logo, nav_font, color, logo_xy, logo_w):
    img = bg.convert("RGBA")
    img = Image.alpha_composite(img, overlay)
    lg = logo.resize((logo_w, int(logo.height * logo_w / logo.width)), Image.LANCZOS)
    img.alpha_composite(lg, logo_xy)
    d = ImageDraw.Draw(img)
    items = ["Mulai", "Muat", "Pengaturan", "Tentang", "Bantuan", "Keluar"]
    y = 420
    for i, it in enumerate(items):
        c = color if i else (color[0], color[1], color[2], 255)
        d.text((86, y), it, font=nav_font, fill=c)
        y += 62
    return img.convert("RGB")


def preview_game(bg, overlay, title_font, nav_font, color, accent):
    img = Image.alpha_composite(bg.convert("RGBA"), overlay)
    d = ImageDraw.Draw(img)
    items = ["Riwayat", "Simpan", "Muat", "Pengaturan", "Menu Utama", "Tentang", "Bantuan", "Keluar"]
    y = 260
    for i, it in enumerate(items):
        d.text((70, y), it, font=nav_font, fill=accent if it == "Simpan" else color)
        y += 58
    d.text((560, 92), "Simpan", font=title_font, fill=color)
    for r_ in range(2):
        for c_ in range(3):
            x = 560 + c_ * 420
            yv = 240 + r_ * 380
            d.rectangle([x, yv, x + 380, yv + 214], outline=color[:3] + (90,), width=1)
            d.text((x, yv + 228), f"Slot {r_ * 3 + c_ + 1}  ·  kosong", font=nav_font.font_variant(size=20), fill=color[:3] + (150,))
    return img.convert("RGB")


def preview_confirm(bg, overlay_game, confirm, frame_fill, color, font_q, font_b, accent):
    img = Image.alpha_composite(bg.convert("RGBA"), overlay_game)
    img = Image.alpha_composite(img, confirm)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 560, 360, 1360, 720
    d.rectangle([x0, y0, x1, y1], fill=frame_fill, outline=color[:3] + (110,), width=1)
    q = "Yakin ingin kembali ke menu utama?"
    qw = d.textlength(q, font=font_q)
    d.text(((W - qw) / 2, 450), q, font=font_q, fill=color)
    for lbl, xc, c in (("Ya", 820, accent), ("Tidak", 1100, color)):
        tw = d.textlength(lbl, font=font_b)
        d.text((xc - tw / 2, 590), lbl, font=font_b, fill=c)
    return img.convert("RGB")


def main():
    # ---------------- A
    sceneA = a_scene().resize((W, H), Image.LANCZOS)
    sceneA = a_annotations(sceneA)
    save(sceneA, "ref_A_kabut_arang", "main_menu.png")
    gameA = a_scene(faint=True).resize((W, H), Image.LANCZOS)
    save(gameA, "ref_A_kabut_arang", "game_menu.png")
    oA = a_overlay_main(); save(oA, "ref_A_kabut_arang", "overlay", "main_menu.png")
    ogA = a_overlay_game(); save(ogA, "ref_A_kabut_arang", "overlay", "game_menu.png")
    cA = a_confirm(); save(cA, "ref_A_kabut_arang", "overlay", "confirm.png")
    lA = a_logo(); save(lA, "ref_A_kabut_arang", "logo.png")
    iA = a_icon(); save(iA, "ref_A_kabut_arang", "window_icon.png")
    navA = font("CrimsonPro-Regular.ttf", 38)
    inkA = (35, 33, 31, 200)
    save(preview_main(sceneA, oA, lA, navA, inkA, (60, 150), 400), "ref_A_kabut_arang", "_preview", "1_main_menu.png")
    save(preview_game(gameA, ogA, font("Gloock-Regular.ttf", 64), font("CrimsonPro-Regular.ttf", 32), (35, 33, 31, 230), A_VERM), "ref_A_kabut_arang", "_preview", "2_game_menu.png")
    save(preview_confirm(gameA, ogA, cA, (236, 229, 214, 250), (35, 33, 31, 240), font("CrimsonPro-Regular.ttf", 40), font("CrimsonPro-Regular.ttf", 38), A_VERM), "ref_A_kabut_arang", "_preview", "3_confirm.png")

    # ---------------- B
    sceneB = b_scene().resize((W, H), Image.LANCZOS)
    sceneB = b_annotations(sceneB)
    save(sceneB, "ref_B_kartografi_bara", "main_menu.png")
    gameB = b_scene(faint=True).resize((W, H), Image.LANCZOS)
    save(gameB, "ref_B_kartografi_bara", "game_menu.png")
    oB = b_overlay_main(); save(oB, "ref_B_kartografi_bara", "overlay", "main_menu.png")
    ogB = b_overlay_game(); save(ogB, "ref_B_kartografi_bara", "overlay", "game_menu.png")
    cB = b_confirm(); save(cB, "ref_B_kartografi_bara", "overlay", "confirm.png")
    lB = b_logo(); save(lB, "ref_B_kartografi_bara", "logo.png")
    iB = b_icon(); save(iB, "ref_B_kartografi_bara", "window_icon.png")
    navB = font("InstrumentSerif-Regular.ttf", 40)
    boneB = (237, 230, 214, 200)
    ember = tuple(int(v) for v in B_EMBER) + (255,)
    save(preview_main(sceneB, oB, lB, navB, boneB, (60, 140), 400), "ref_B_kartografi_bara", "_preview", "1_main_menu.png")
    save(preview_game(gameB, ogB, font("BigShoulders-Bold.ttf", 72), font("InstrumentSerif-Regular.ttf", 34), (237, 230, 214, 230), ember), "ref_B_kartografi_bara", "_preview", "2_game_menu.png")
    save(preview_confirm(gameB, ogB, cB, (14, 19, 30, 250), (237, 230, 214, 240), font("InstrumentSerif-Regular.ttf", 44), font("InstrumentSerif-Regular.ttf", 40), ember), "ref_B_kartografi_bara", "_preview", "3_confirm.png")


if __name__ == "__main__":
    main()
