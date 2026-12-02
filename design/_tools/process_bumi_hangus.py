"""Finish the scorched-earth night backgrounds (Bab 3) and derive variants.

Usage: python process_bumi_hangus.py <raw_dir> <out_dir> <efek_dir> <baseh_lereng_png>
Reuses helpers from process_baseh.py (same folder).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

LERENG = sys.argv[4]
sys.argv = sys.argv[:4]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import process_baseh as PB  # noqa: E402

RAW, OUT = sys.argv[1], sys.argv[2]
W, H = PB.W, PB.H
os.makedirs(OUT, exist_ok=True)
XS = np.linspace(0, 1, W, dtype=np.float32)[None, :]
YS = np.linspace(0, 1, H, dtype=np.float32)[:, None]


def gauss(cx, cy, sx, sy):
    return np.exp(-(((XS - cx) / sx) ** 2 + ((YS - cy) / sy) ** 2))


def noise(cells, seed):
    r = np.random.default_rng(seed)
    g = r.random((max(2, int(cells * H / W)), cells)).astype(np.float32)
    return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255


def tiket_terbakar(img):
    """Ticket hall as the fire takes hold in the storeroom: orange light from the
    side door, smoke haze under the ceiling, embers in the air."""
    a = PB.arrf(img)
    fire = np.array([1.0, .52, .18], np.float32)
    door = np.clip(gauss(.90, .40, .07, .26) * 1.4, 0, 1)[..., None]
    a = a * (1 - door * .8) + fire * (.7 + .3 * a.mean(-1, keepdims=True)) * door * .95
    spill = np.clip(gauss(.82, .78, .30, .30), 0, 1)[..., None]
    a = a + a * spill * np.array([1.2, .55, .15], np.float32) * .9
    wall = np.clip(gauss(.95, .35, .30, .45), 0, 1)[..., None] * .35
    a = a + wall * fire * .5
    # smoke under the ceiling
    n = noise(6, 81) * .6 + noise(18, 82) * .4
    smoke = np.clip((.55 - YS) / .55, 0, 1) * np.clip((n - .3) * 1.6, 0, 1) * .65
    a = a * (1 - smoke[..., None]) + np.array([.16, .12, .11], np.float32) * smoke[..., None]
    out = PB.to_img(a)
    out = PB.overlay(out, "debu_ledakan.png", .35)
    return out


def lereng_lautan_api(img):
    """The Baseh slope just before dawn, with the town on the horizon burning:
    a band of fire, smoke columns lit from below, valley fog glowing orange."""
    a = PB.arrf(img)
    L = PB.lum(a)
    a = (a * .6 + L * .4) * np.array([.62, .66, .86], np.float32) * .78  # darker pre-dawn
    horizon = .215
    fire = np.array([1.0, .48, .14], np.float32)
    # continuous line of fire along the town, flickering in brightness
    n = noise(80, 91) * .6 + noise(240, 92) * .4
    span = np.exp(-((XS - .55) / .30) ** 2) * np.clip((XS - .30) / .05, 0, 1) * np.clip((.86 - XS) / .05, 0, 1)
    line = np.exp(-((YS - horizon) / .010) ** 2) * (.55 + .7 * n) * span
    a = a + line[..., None] * fire * 1.5
    tongues = np.exp(-((YS - (horizon - .012)) / .016) ** 2) * np.clip((n - .45) * 2.5, 0, 1) * span
    a = a + tongues[..., None] * np.array([1.0, .62, .25], np.float32) * .9
    glow = np.exp(-((YS - horizon) / .06) ** 2) * np.exp(-((XS - .55) / .32) ** 2) * np.clip((XS - .26) / .08, 0, 1)
    a = a + glow[..., None] * fire * .5
    # a heavy smoke canopy hanging over the town, lit orange from below
    sn = noise(10, 94) * .55 + noise(34, 95) * .3 + noise(110, 96) * .15
    above = np.clip((horizon - YS) / .16, 0, 1)
    canopy = (np.exp(-((YS - (horizon - .085)) / .07) ** 2) * np.clip((sn - .25) * 1.8, 0, 1)
              * np.exp(-((XS - .5) / .38) ** 2) * (YS < horizon + .005))
    under = np.clip(1 - above * 1.6, 0, 1)  # lower part of the canopy catches the firelight
    smoke_col = np.array([.14, .10, .10], np.float32) * (1 - under[..., None]) + np.array([.62, .26, .12], np.float32) * under[..., None]
    a = a * (1 - canopy[..., None] * .85) + smoke_col * canopy[..., None] * .85
    # sky above the smoke turns a dull red
    sky = np.clip((horizon - .12 - YS) / .12, 0, 1) * np.exp(-((XS - .5) / .5) ** 2) * .28
    a = a * (1 - sky[..., None]) + np.array([.42, .18, .16], np.float32) * sky[..., None]
    # valley fog lit from the fire
    vf = np.exp(-((YS - .30) / .07) ** 2) * np.exp(-((XS - .5) / .35) ** 2) * .38
    a = a + vf[..., None] * np.array([.9, .42, .15], np.float32)
    # warm rim on the near slope
    a = a + np.clip((YS - .45) / .55, 0, 1)[..., None] * np.array([.05, .02, 0], np.float32)
    out = PB.to_img(PB.vignette(a, .4))
    return out


def main():
    base = {k: PB.finish(Image.open(os.path.join(RAW, f"{k}_raw.png")), 30 + i)
            for i, k in enumerate(("gudang", "stasiun_tiket", "stasiun_terbakar", "gedung_malam", "gedung_terbakar", "jalan_setapak"))}
    out = {
        "bh_gudang_malam.png": base["gudang"],
        "bh_stasiun_tiket_malam.png": base["stasiun_tiket"],
        "bh_stasiun_tiket_terbakar.png": tiket_terbakar(base["stasiun_tiket"]),
        "bh_stasiun_terbakar.png": base["stasiun_terbakar"],
        "bh_gedung_malam.png": base["gedung_malam"],
        "bh_gedung_terbakar.png": base["gedung_terbakar"],
        "bh_jalan_setapak_obor.png": base["jalan_setapak"],
        "bh_lereng_lautan_api.png": lereng_lautan_api(Image.open(LERENG)),
    }
    for k, v in out.items():
        v.save(os.path.join(OUT, k), optimize=True)
    sheet = Image.new("RGB", (1920, 1080))
    for i, k in enumerate(out):
        sheet.paste(out[k].resize((640, 360)), ((i % 3) * 640, (i // 3) * 360))
    sheet.save(os.path.join(OUT, "_preview_bumi_hangus.png"))
    print("ok", len(out))


if __name__ == "__main__":
    main()
