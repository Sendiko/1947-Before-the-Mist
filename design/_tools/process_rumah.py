"""Finish the Sumarno house backgrounds and derive variants.

Usage: python process_rumah.py <raw_dir> <out_dir> <efek_dir>
Reuses finish()/senja()/helpers from process_baseh.py (same folder).
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import process_baseh as PB  # noqa: E402  (reads the same 3 argv values)

RAW, OUT = sys.argv[1], sys.argv[2]
W, H = PB.W, PB.H
os.makedirs(OUT, exist_ok=True)

# positions measured on the living-room image (fractions of width/height)
LAMP = (.742, .135)
WINDOW = (.80, .99, .0, .42)  # x0, x1, y0, y1


def gauss(cx, cy, sx, sy):
    xs = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    ys = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    return np.exp(-(((xs - cx) / sx) ** 2 + ((ys - cy) / sy) ** 2))


def window_mask(soft=.03):
    x0, x1, y0, y1 = WINDOW
    xs = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    ys = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    m = (np.clip((xs - x0) / soft, 0, 1) * np.clip((x1 - xs) / soft, 0, 1)
         * np.clip((ys - y0) / soft, 0, 1) * np.clip((y1 - ys) / soft, 0, 1))
    return m


def albedo(a, sigma=38):
    """Rough 'unlit' version of the room: divide out large-scale lighting
    (removes the golden sun streaks so the room can be relit at night)."""
    from PIL import ImageFilter
    L = PB.lum(a)[..., 0]
    blur = Image.fromarray((np.clip(L, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma))
    B = np.asarray(blur, np.float32)[..., None] / 255.0
    alb = a / (B + .08) * .42
    return np.clip(alb, 0, 1)


def malam_lampu(img):
    """Night with the wall lamp lit: relit from a flat albedo, dark blue ambient,
    warm pool around the lamp and table."""
    a = PB.arrf(img)
    alb = albedo(a)
    Lb = PB.lum(alb)
    ambient = (alb * .5 + Lb * .5) * np.array([.30, .36, .55], np.float32) * .55
    lamp = np.clip(gauss(LAMP[0], LAMP[1] + .25, .34, .62) * 1.15, 0, 1)[..., None]
    warm = alb * np.array([1.25, .86, .52], np.float32) * 1.05
    out = ambient * (1 - lamp) + warm * lamp
    # window: dark night outside, curtain faintly lit by the lamp
    wm = window_mask()[..., None]
    win = (PB.lum(a) * .35) * np.array([.25, .32, .52], np.float32)
    out = out * (1 - wm * .7) + win * wm * .7
    # the flame
    out += gauss(*LAMP, .010, .018)[..., None] * np.array([1.0, .86, .55], np.float32)
    out += gauss(*LAMP, .05, .085)[..., None] * np.array([.55, .32, .1], np.float32) * .55
    return PB.to_img(PB.vignette(out, .5))


def malam_api(img):
    """Same night room, an orange fire glow behind the curtain: the cloth folds
    stay visible, light spills over the bench and floor on the right."""
    a = PB.arrf(img)
    base = PB.arrf(malam_lampu(img))
    wm = window_mask(.02)[..., None]
    Lw = PB.lum(a)
    fire = np.array([1.0, .5, .16], np.float32)
    flick = np.clip(gauss(.90, .20, .09, .2) * 1.2, 0, 1)[..., None]
    curtain = fire * (.35 + .85 * Lw) * (.8 + .3 * flick)
    base = base * (1 - wm * .9) + curtain * wm * .9
    alb = albedo(a)
    spill = np.clip(gauss(.86, .62, .26, .55), 0, 1)[..., None] * .75
    base = base * (1 - spill) + (alb * fire * 1.25) * spill + base * spill * .25
    base = base + gauss(.90, .22, .22, .30)[..., None] * fire * .18
    return PB.to_img(base)


def main():
    base = {
        "dapur": PB.finish(Image.open(os.path.join(RAW, "dapur_raw.png")), 21),
        "teras": PB.finish(Image.open(os.path.join(RAW, "teras_raw.png")), 22),
        "ruang": PB.finish(Image.open(os.path.join(RAW, "ruang_tengah_raw.png")), 23),
        "jalan": PB.finish(Image.open(os.path.join(RAW, "jalan_desa_raw.png")), 24),
    }
    out = {
        "rumah_dapur_pagi.png": base["dapur"],
        "rumah_teras_siang.png": base["teras"],
        "rumah_teras_senja.png": PB.senja(base["teras"]),
        "rumah_ruang_tengah_senja.png": base["ruang"],
        "rumah_ruang_tengah_malam.png": malam_lampu(base["ruang"]),
        "rumah_ruang_tengah_api.png": malam_api(base["ruang"]),
        "jalan_desa_malam_api.png": base["jalan"],
    }
    for k, v in out.items():
        v.save(os.path.join(OUT, k), optimize=True)
    sheet = Image.new("RGB", (1920, 1080))
    for i, k in enumerate(out):
        sheet.paste(out[k].resize((640, 360)), ((i % 3) * 640, (i // 3) * 360))
    sheet.save(os.path.join(OUT, "_preview_rumah.png"))
    print("ok", len(out))


if __name__ == "__main__":
    main()
