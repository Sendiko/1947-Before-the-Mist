"""Reference C — overlay effects: fog layers (seamless), fire sky, blast dust,
night vignette, paper & burlap textures, cannon flash, plus previews.

Usage: python render_c_effects.py <fonts_dir> <out_root> <game_dir>
Output: <out_root>/ref_C_peta_kota_terbakar/efek/*.png
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

GAME = sys.argv[3]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_c_textbox as T  # noqa: E402  (consumes argv[3])
R = T.R

DIR = T.DIR
W, H = 1920, 1080
FOG = np.array([226, 224, 218], np.float32)
EMBER = np.array([232, 106, 44], np.float32)
VERM = np.array(R.A_VERM[:3], np.float32)


def periodic_noise(w, h, cells_x, seed):
    """Noise that tiles seamlessly in x (wraps at w)."""
    r = np.random.default_rng(seed)
    cy = max(2, int(cells_x * h / w))
    g = r.random((cy, cells_x)).astype(np.float32)
    g3 = np.concatenate([g, g, g], axis=1)
    im = Image.fromarray((g3 * 255).astype(np.uint8)).resize((w * 3, h), Image.BICUBIC)
    a = np.asarray(im, np.float32)[:, w:2 * w] / 255
    return a


def periodic_fbm(w, h, seed, octaves):
    acc, tot = np.zeros((h, w), np.float32), 0
    for i, (c, amp) in enumerate(octaves):
        acc += periodic_noise(w, h, c, seed + 17 * i) * amp
        tot += amp
    return acc / tot


def fog_layer(seed, band_center, band_width, cells, amp, thresh):
    n = periodic_fbm(W, H, seed, ((cells, .6), (cells * 2, .28), (cells * 4, .12)))
    # seamless blur: wrap horizontally, blur, crop back
    pad = 120
    wrapd = np.concatenate([n[:, -pad:], n, n[:, :pad]], axis=1)
    bl = Image.fromarray((wrapd * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(22))
    n = np.asarray(bl, np.float32)[:, pad:pad + W] / 255
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    band = np.exp(-((yy - band_center) / band_width) ** 2)
    a = np.clip((n - thresh) / (1 - thresh) * 1.8, 0, 1) * band * amp
    return R.to_img(np.ones((H, W, 3), np.float32) * FOG, a)


def fire_sky():
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    xs = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    n = R.fbm(W, H, 812, ((5, .5), (14, .3), (40, .2)))
    horizon = .70
    glow = np.exp(-((yy - horizon) / .22) ** 2) * (.55 + .45 * n)
    glow *= np.clip(.35 + .9 * np.exp(-((xs - .58) / .45) ** 2), 0, 1)
    top = np.clip((horizon - yy) / horizon, 0, 1)
    col = EMBER[None, None, :] * (1 - top[..., None] * .5) + np.array([120, 40, 20], np.float32) * top[..., None] * .5
    col = np.broadcast_to(col, (H, W, 3))
    a = np.clip(glow * .75, 0, .8)
    return R.to_img(col, a)


def blast_dust():
    r = np.random.default_rng(31)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    n = R.fbm(W, H, 333, ((4, .5), (10, .3), (30, .2)))
    cloud = np.clip((n - .35) * 2.2, 0, 1) * np.clip((yy - .25) / .5, 0, 1) ** 1.2
    col = np.ones((H, W, 3), np.float32) * np.array([118, 104, 88], np.float32)
    col += (n[..., None] - .5) * 40
    img = R.to_img(col, np.clip(cloud * .8, 0, .85))
    d = ImageDraw.Draw(img)
    for _ in range(1400):
        x, y = r.random() * W, r.random() ** .6 * H
        s = r.random() ** 3 * 4 + .6
        c = int(70 + r.random() * 60)
        d.ellipse([x - s, y - s, x + s, y + s], fill=(c, c - 8, c - 18, int(90 + r.random() * 140)))
    # a few bamboo splinters
    for _ in range(40):
        x, y = r.random() * W, .3 * H + r.random() * .7 * H
        ang = r.random() * math.pi
        ln = 8 + r.random() * 26
        d.line([(x, y), (x + math.cos(ang) * ln, y + math.sin(ang) * ln)], fill=(150, 128, 82, 200), width=2)
    return img


def vignette():
    xs = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
    ys = np.linspace(-1, 1, H, dtype=np.float32)[:, None]
    dist = np.sqrt(xs ** 2 * .9 + ys ** 2 * 1.25)
    n = R.fbm(W, H, 404, ((6, .6), (18, .4)))
    a = np.clip((dist - .45) / .75 + (n - .5) * .12, 0, 1) ** 1.6 * .92
    col = np.ones((H, W, 3), np.float32) * np.array([6, 8, 14], np.float32)
    return R.to_img(col, a)


def cannon_flash():
    xs = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    cx, cy = .74, .62
    d = np.sqrt(((xs - cx) * 1.78) ** 2 + (yy - cy) ** 2)
    core = np.exp(-(d / .05) ** 2)
    halo = np.exp(-(d / .30) ** 2)
    wash = .14
    a = np.clip(core * 1.0 + halo * .55 + wash, 0, 1)
    col = np.array([255, 236, 200], np.float32) * core[..., None] + np.array([255, 205, 150], np.float32) * (1 - core[..., None])
    return R.to_img(col, a)


def paper_texture():
    return R.a_paper(W, H, seed=901).convert("RGB")


def burlap_texture():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.random.default_rng(77)
    wob_x = R.fbm(W, H, 71, ((20, .5), (80, .5))) * 3
    wob_y = R.fbm(W, H, 72, ((20, .5), (80, .5))) * 3
    cell = 9.0
    weft = np.sin(((yy + wob_x) % cell) / cell * math.pi) ** 1.5
    warp = np.sin(((xx + wob_y) % cell) / cell * math.pi) ** 1.5
    checker = ((np.floor((xx + wob_y) / cell) + np.floor((yy + wob_x) / cell)) % 2)
    weave = np.where(checker > 0, weft, warp)
    base = np.array([168, 140, 98], np.float32)
    arr = base * (.72 + .36 * weave[..., None])
    arr += (R.fbm(W, H, 73) - .5)[..., None] * 40
    arr += r.normal(0, 6, (H, W, 1))
    # loose fibres
    img = R.to_img(arr)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(900):
        x, y = r.random() * W, r.random() * H
        ang = r.random() * math.pi
        ln = 10 + r.random() * 40
        d.line([(x, y), (x + math.cos(ang) * ln, y + math.sin(ang) * ln)], fill=(205, 180, 130, 60), width=1)
    return img


# ----------------------------------------------------------------------------- previews
def comp(base, *layers):
    img = base.convert("RGBA").copy()
    for l in layers:
        img = Image.alpha_composite(img, l)
    return img.convert("RGB")


def main():
    out = {
        "kabut_1.png": fog_layer(1001, .82, .22, 4, .62, .30),
        "kabut_2.png": fog_layer(1002, .58, .26, 6, .45, .38),
        "kabut_3.png": fog_layer(1003, .30, .30, 9, .28, .45),
        "langit_api.png": fire_sky(),
        "debu_ledakan.png": blast_dust(),
        "vignette_malam.png": vignette(),
        "kilatan_meriam.png": cannon_flash(),
        "tekstur_kertas.png": paper_texture(),
        "tekstur_karung.png": burlap_texture(),
    }
    for k, v in out.items():
        R.save(v, DIR, "efek", k)
    night = T.night_scene()
    day = Image.open(os.path.join(GAME, "images", "backgrounds", "gedung soetedja.png")).convert("RGB").resize((W, H))
    R.save(comp(night, out["kabut_3.png"], out["kabut_2.png"], out["kabut_1.png"], out["vignette_malam.png"]), DIR, "_preview", "15_efek_kabut_malam.png")
    dusk = Image.fromarray((np.asarray(day, np.float32) * np.array([.45, .38, .40])).astype(np.uint8))
    R.save(comp(dusk, out["langit_api.png"], out["kabut_1.png"], out["vignette_malam.png"]), DIR, "_preview", "16_efek_langit_api.png")
    R.save(comp(night, out["kilatan_meriam.png"], out["debu_ledakan.png"]), DIR, "_preview", "17_efek_kilatan_debu.png")
    sheet = Image.new("RGB", (W, H), (40, 38, 36))
    sheet.paste(out["tekstur_kertas.png"].resize((940, 529)), (13, 275))
    sheet.paste(out["tekstur_karung.png"].crop((0, 0, 940, 529)), (967, 275))
    R.save(sheet, DIR, "_preview", "18_tekstur.png")


if __name__ == "__main__":
    main()
