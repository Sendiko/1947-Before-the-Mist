"""Reference C — choice buttons (idle / hover) + in-game previews.

Usage: python render_c_choice.py <fonts_dir> <out_root> <game_dir>
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_c_textbox as T  # noqa: E402  (consumes argv[3])
R = T.R

DIR = T.DIR
W, H = 1185, 84
BORDERS = (150, 18, 150, 18)
INK = (35, 33, 31)
BONE = (237, 230, 214)
VERM = R.A_VERM


def ring(d, cx, cy, col_outer, col_inner, core, glow=None):
    for i, rr in enumerate((15, 10, 6)):
        pts = []
        for k in range(73):
            th = k / 72 * 2 * math.pi
            wob = 1 + .08 * math.sin(th * 3 + i) + .03 * math.sin(th * 5 + i)
            pts.append((cx + rr * wob * math.cos(th), cy + rr * wob * .8 * math.sin(th)))
        d.line(pts, fill=col_outer if i == 0 else col_inner, width=2)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=core)


def slip(hover):
    s = 2
    w, h = W * s, H * s
    yy = np.arange(h, dtype=np.float32)[:, None]
    xs = np.arange(w, dtype=np.float32)[None, :]
    # torn left/right ends (inside the 150px fixed borders)
    nl = R.fbm(1, h, 120 + hover, ((10, .6), (30, .4)))[:, 0][:, None]
    nr = R.fbm(1, h, 130 + hover, ((10, .6), (30, .4)))[:, 0][:, None]
    left = 8 * s + (nl - .5) * 10 * s
    right = w - 8 * s - (nr - .5) * 10 * s
    a = np.clip((xs - left) / (1.5 * s), 0, 1) * np.clip((right - xs) / (1.5 * s), 0, 1)
    a = a * ((yy >= 4 * s) & (yy <= h - 4 * s))
    if hover:
        base = np.ones((h, w, 3), np.float32) * np.array([33, 31, 29], np.float32)
        base += (R.fbm(w, h, 141, ((20, .5), (60, .5))) - .5)[..., None] * 12
        base += np.random.default_rng(7).normal(0, 3.5, (h, w, 1))
        alpha = a * .95
    else:
        base = np.asarray(R.a_paper(w, h, seed=150), np.float32)
        alpha = a * .93
    img = R.to_img(base, alpha)
    d = ImageDraw.Draw(img)
    line = BONE + (90,) if hover else INK + (80,)
    tick = BONE + (170,) if hover else INK + (140,)
    # hairline frame (top/bottom rows live in the fixed 18px borders)
    y0, y1 = 10 * s, h - 10 * s
    x0, x1 = 44 * s, w - 44 * s
    d.line([(x0, y0), (x1, y0)], fill=line, width=s)
    d.line([(x0, y1), (x1, y1)], fill=line, width=s)
    for x in (x0, x1):
        d.line([(x, y0 - 5 * s), (x, y0 + 7 * s)], fill=tick, width=s)
        d.line([(x, y1 - 7 * s), (x, y1 + 5 * s)], fill=tick, width=s)
    if hover:
        d.rectangle([left[0, 0] if False else 10 * s, 4 * s, 16 * s, h - 4 * s], fill=VERM)
    cy = h / 2
    img_small = img.resize((W, H), Image.LANCZOS)
    d2 = ImageDraw.Draw(img_small)
    if hover:
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([84 - 22, H / 2 - 18, 84 + 22, H / 2 + 18], fill=(232, 106, 44, 150))
        glow = glow.filter(ImageFilter.GaussianBlur(8))
        img_small = Image.alpha_composite(img_small, glow)
        d2 = ImageDraw.Draw(img_small)
        ring(d2, 84, H / 2, BONE + (200,), BONE + (130,), (255, 150, 80, 255))
        ring(d2, W - 84, H / 2, BONE + (90,), BONE + (60,), BONE + (120,))
    else:
        ring(d2, 84, H / 2, INK + (150,), INK + (90,), VERM)
        ring(d2, W - 84, H / 2, INK + (70,), INK + (45,), INK + (90,))
    return img_small


def preview(scene, idle, hover, options, hot, caption=None, tb=None):
    img = scene.convert("RGBA").resize((1920, 1080))
    d = ImageDraw.Draw(img)
    f = R.font("CrimsonPro-Regular.ttf", 36)
    total = len(options) * H + (len(options) - 1) * 33
    y = 405 - total / 2
    for i, opt in enumerate(options):
        btn = hover if i == hot else idle
        x = (1920 - W) // 2
        img.alpha_composite(btn, (x, int(y)))
        tw = d.textlength(opt, font=f)
        col = BONE + (255,) if i == hot else INK + (255,)
        d.text(((1920 - tw) / 2, y + H / 2 - 24), opt, font=f, fill=col)
        y += H + 33
    if caption and tb is not None:
        y0 = 1080 - T.TB_H
        img.alpha_composite(tb, (0, y0))
        yy = y0 + T.DLG_Y
        for line in T.wrap(d, caption, f, T.DLG_W):
            d.text((T.DLG_X, yy), line, font=f, fill=INK + (255,))
            yy += 46
    return img.convert("RGB")


def main():
    idle, hover = slip(False), slip(True)
    R.save(idle, DIR, "button", "choice_idle_background.png")
    R.save(hover, DIR, "button", "choice_hover_background.png")
    night = T.night_scene()
    R.save(preview(night, idle, hover,
                   ["Memastikan Ibu dan Adik selamat sampai posko.",
                    "Bergabung dengan pasukan laskar untuk mempertahankan kota."], 0),
           DIR, "_preview", "7_choice_bab2.png")
    tb = Image.open(os.path.join(R.OUT, DIR, "textbox.png")).convert("RGBA")
    R.save(preview(night, idle, hover,
                   ["Tetap, dengarkan lagi (Risiko terlihat: 40%)", "Mundur pelan-pelan"], 1,
                   caption="Sebatang bambu berderak di bawah lutut Sumarno. Willem melirik sekilas, lalu kembali ke cangkir kopinya.",
                   tb=tb),
           DIR, "_preview", "8_choice_telik_sandi.png")


if __name__ == "__main__":
    main()
