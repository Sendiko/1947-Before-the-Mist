"""Reference C — textbox & namebox (Peta Kota Terbakar), plus in-game previews.

Usage: python render_c_textbox.py <fonts_dir> <out_root> <game_dir>
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

GAME = sys.argv[3]
sys.argv = sys.argv[:3]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_menu as R  # noqa: E402

DIR = "ref_C_peta_kota_terbakar"
PAPER = R.A_PAPER
INK = (35, 33, 31)
VERM = R.A_VERM
TB_W, TB_H = 1920, 278
EDGE = 30          # paper starts this far below the top of the textbox window
NAME_X, NAME_Y = 360, -2
DLG_X, DLG_Y, DLG_W = 402, 92, 1116


def textbox():
    w, h = TB_W, TB_H
    paper = R.a_paper(w, h, seed=71).convert("RGBA")
    a = np.zeros((h, w), np.float32)
    # deckled top edge
    xs = np.arange(w, dtype=np.float32)
    nz = R.fbm(w, 1, 72, ((30, .5), (90, .3), (300, .2)))[0]
    edge = EDGE + (nz - .5) * 9
    yy = np.arange(h, dtype=np.float32)[:, None]
    a = np.clip((yy - edge[None, :]) / 1.6, 0, 1) * .965
    paper.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    # soft shadow above the edge so the strip lifts off the scene
    sh = np.clip(1 - (edge[None, :] - yy) / 26, 0, 1) * (yy < edge[None, :]) * .28
    shadow = R.to_img(np.zeros((h, w, 3), np.float32), sh)
    img = Image.alpha_composite(shadow, paper)

    # faint contour fragment on the right margin
    fw, fh = 420, h
    hf = R.b_height(fw * 2, fh * 2)
    e, m = R.b_contours(hf * 1.3, 40, fw * 2, fh * 2)
    frag = Image.fromarray(((np.clip(e * .5 + m, 0, 1)) * 255).astype(np.uint8)).resize((fw, fh), Image.LANCZOS)
    fa = np.asarray(frag, np.float32) / 255
    fx = np.linspace(0, 1, fw, dtype=np.float32)[None, :]
    fa = fa * np.clip((fx - .05) / .35, 0, 1) * .30 * (np.asarray(paper.getchannel("A"), np.float32)[:, w - fw:] / 255)
    cont = R.to_img(np.ones((fh, fw, 3), np.float32) * np.array(INK, np.float32), fa)
    img.alpha_composite(cont, (w - fw, 0))

    d = ImageDraw.Draw(img)
    faint = INK + (70,)
    mid = INK + (120,)
    mono = R.font("IBMPlexMono-Regular.ttf", 12)
    top, bot = EDGE + 20, h - 18
    # survey frame: hairlines with registration ticks
    d.line([(60, top), (w - 60, top)], fill=faint, width=1)
    # bottom rule leaves a gap in the middle for the quick menu
    d.line([(60, bot), (580, bot)], fill=faint, width=1)
    d.line([(1340, bot), (w - 60, bot)], fill=faint, width=1)
    for x in (60, w - 60):
        d.line([(x, top - 8), (x, top + 8)], fill=mid, width=1)
        d.line([(x, bot - 8), (x, bot + 8)], fill=mid, width=1)
    for x in range(120, w - 60, 120):
        if 580 < x < 1340:
            continue
        d.line([(x, bot), (x, bot - 5)], fill=faint, width=1)
    d.line([(60, top), (96, top)], fill=VERM, width=2)
    # left cartouche: contour rings around an ember, echoing the window icon
    cx, cy = 200, (top + bot) // 2 + 4
    for i, rr in enumerate((54, 42, 31, 21, 12)):
        pts = []
        for k in range(121):
            th = k / 120 * 2 * math.pi
            wob = 1 + .07 * math.sin(th * 3 + i) + .03 * math.sin(th * 5 + 2 * i)
            pts.append((cx + rr * wob * math.cos(th), cy + rr * wob * .82 * math.sin(th)))
        d.line(pts, fill=INK + (60 + i * 18,), width=1)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=VERM)
    R.tracked(d, (cx - R.tracked_width(d, "PWT · 1947", mono, 3) / 2, cy + 62), "PWT · 1947", mono, mid, 3)
    # right-bottom coordinates
    R.tracked(d, (w - 78, bot - 26), "07°25'S  109°14'E", mono, mid, 2, anchor_right=True)
    return img


def namebox():
    w, h = 400, 72
    s = 2
    img = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    base = np.ones((h * s, w * s, 3), np.float32) * np.array([33, 31, 29], np.float32)
    base += (R.fbm(w * s, h * s, 91, ((12, .5), (40, .5))) - .5)[..., None] * 14
    base += np.random.default_rng(5).normal(0, 4, (h * s, w * s, 1))
    img = R.to_img(base, np.ones((h * s, w * s), np.float32) * .96)
    d = ImageDraw.Draw(img)
    d.rectangle([5 * s, 5 * s, (w - 6) * s, (h - 6) * s], outline=(237, 230, 214, 80), width=s)
    d.rectangle([0, 0, 5 * s, h * s], fill=VERM)
    t = 8 * s
    for (x, y, sx, sy) in ((w * s - 1, 0, -1, 1), (w * s - 1, h * s - 1, -1, -1)):
        d.line([(x, y), (x + t * sx, y)], fill=(237, 230, 214, 150), width=s)
        d.line([(x, y), (x, y + t * sy)], fill=(237, 230, 214, 150), width=s)
    return img.resize((w, h), Image.LANCZOS)


NB_BORDERS = (26, 12, 26, 12)  # left, top, right, bottom (scaled 9-slice in Ren'Py)


def nine_slice(src, w, h, b):
    l, t, r, btm = b
    sw, sh = src.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    boxes = [(0, l, 0, l), (l, sw - r, l, w - r), (sw - r, sw, w - r, w)]
    rows = [(0, t, 0, t), (t, sh - btm, t, h - btm), (sh - btm, sh, h - btm, h)]
    for sx0, sx1, dx0, dx1 in boxes:
        for sy0, sy1, dy0, dy1 in rows:
            if dx1 > dx0 and dy1 > dy0:
                out.paste(src.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0)), (dx0, dy0))
    return out


def wrap(d, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=fnt) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    lines.append(cur)
    return lines


def say(scene, tb, nb, name, name_color, text, sprite=None):
    img = scene.convert("RGBA").resize((1920, 1080))
    if sprite is not None:
        sp = sprite
        scale = 1000 / sp.height
        sp = sp.resize((int(sp.width * scale), 1000), Image.LANCZOS)
        img.alpha_composite(sp, ((1920 - sp.width) // 2 + 380, 1080 - sp.height + 60 if False else 120))
    y0 = 1080 - TB_H
    img.alpha_composite(tb, (0, y0))
    d = ImageDraw.Draw(img)
    if name:
        nf = R.font("InstrumentSerif-Regular.ttf", 40)
        tw = int(d.textlength(name, font=nf))
        box = nine_slice(nb, tw + NB_BORDERS[0] + NB_BORDERS[2] + 8, 62, NB_BORDERS)
        img.alpha_composite(box, (NAME_X, y0 + NAME_Y))
        d.text((NAME_X + NB_BORDERS[0] + 4, y0 + NAME_Y + 7), name, font=nf, fill=name_color)
    df = R.font("CrimsonPro-Regular.ttf", 36)
    yy = y0 + DLG_Y
    for line in wrap(d, text, df, DLG_W):
        d.text((DLG_X, yy), line, font=df, fill=INK + (255,))
        yy += 46
    qf = R.font("DejaVuSans.ttf", 21) if os.path.exists(os.path.join(R.FONTS, "DejaVuSans.ttf")) else R.font("WorkSans-Regular.ttf", 21)
    items = ["Back", "History", "Skip", "Auto", "Save", "Q.Save", "Q.Load", "Prefs"]
    total = sum(d.textlength(t, font=qf) for t in items) + 30 * (len(items) - 1)
    x = (1920 - total) / 2
    for t in items:
        d.text((x, 1080 - 34), t, font=qf, fill=(92, 84, 76, 255))
        x += d.textlength(t, font=qf) + 30
    return img.convert("RGB")


def night_scene():
    w, h = 1920, 1080
    arr = np.ones((h, w, 3), np.float32) * np.array([14, 16, 22], np.float32)
    n = R.fbm(w, h, 808, ((4, .6), (12, .4)))
    arr += (n[..., None] - .5) * 30 * np.array([.8, .9, 1.1])
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    glow = np.exp(-((yy - .62) ** 2) / .01) * np.clip(R.fbm(w, h, 809, ((6, 1),)) * 1.4 - .3, 0, 1)
    arr = arr * (1 - glow[..., None] * .45) + np.array([200, 90, 40], np.float32) * glow[..., None] * .45
    return R.to_img(arr)


def main():
    tb = textbox()
    nb = namebox()
    R.save(tb, DIR, "textbox.png")
    R.save(nb, DIR, "namebox.png")
    day = Image.open(os.path.join(GAME, "images", "backgrounds", "gedung soetedja.png")).convert("RGB")
    spr = Image.open(os.path.join(GAME, "images", "characters", "sumarno_1947.png")).convert("RGBA")
    R.save(say(day, tb, nb, "Sumarno", (200, 255, 200, 255),
               "Bu... koran hari ini bilang perundingan gagal lagi. NICA sudah mendarat di pelabuhan utara. Anak-anak di alun-alun mulai mengumpulkan bambu runcing.",
               spr), DIR, "_preview", "4_textbox_siang.png")
    R.save(say(night_scene(), tb, nb, None, None,
               "Purwokerto terbentang seperti lautan api. Kobaran jingga menjilat langit dan asap hitam menggulung naik."),
           DIR, "_preview", "5_textbox_narasi_malam.png")
    R.save(say(night_scene(), tb, nb, "Kolonel Mayer", (217, 217, 217, 255),
               "(Pelan, dingin) Mereka tidak meninggalkan kita kota. Mereka meninggalkan kita kuburan."),
           DIR, "_preview", "6_textbox_malam.png")


if __name__ == "__main__":
    main()
