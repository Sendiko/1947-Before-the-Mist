"""Finish the Posko Baseh backgrounds and derive time-of-day / effect variants.

Usage: python process_baseh.py <raw_dir> <out_dir> <efek_dir>
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

RAW, OUT, EFEK = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 1920, 1080
os.makedirs(OUT, exist_ok=True)


def finish(img, seed):
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    arr = np.asarray(img, np.float32)
    arr += np.random.default_rng(seed).normal(0, 3.2, (H, W, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def arrf(img):
    return np.asarray(img.convert("RGB"), np.float32) / 255.0


def to_img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def lum(a):
    return (.299 * a[..., 0] + .587 * a[..., 1] + .114 * a[..., 2])[..., None]


def vignette(a, k=.45, col=(0.02, 0.02, 0.04)):
    xs = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
    ys = np.linspace(-1, 1, H, dtype=np.float32)[:, None]
    v = np.clip((xs ** 2 * .55 + ys ** 2 * .8) - .25, 0, 1)[..., None] * k
    return a * (1 - v) + np.array(col, np.float32) * v


def overlay(img, name, alpha=1.0):
    ov = Image.open(os.path.join(EFEK, name)).convert("RGBA")
    if alpha != 1.0:
        a = np.asarray(ov.getchannel("A"), np.float32) * alpha
        ov.putalpha(Image.fromarray(a.astype(np.uint8)))
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def senja(img, fog=False):
    a = arrf(img)
    L = lum(a)
    warm = np.array([1.08, .82, .62], np.float32)
    a = (a * .55 + L * .45) * warm * .78
    ys = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    sky = np.clip(1 - ys / .45, 0, 1) * .22
    a = a * (1 - sky) + np.array([.96, .58, .38], np.float32) * sky
    a = vignette(a, .5, (.08, .03, .05))
    out = to_img(a)
    if fog:
        out = overlay(out, "kabut_2.png")
        out = overlay(out, "kabut_1.png")
        f = arrf(out)
        f = f * .78 + np.array([.62, .52, .50], np.float32) * .22  # thick dusk fog
        out = to_img(f)
    return out


def subuh(img):
    a = arrf(img)
    L = lum(a)
    a = (a * .45 + L * .55) * np.array([.62, .70, .92], np.float32) * .72
    a += (1 - L) * np.array([.015, .02, .045], np.float32)
    a = vignette(a, .55)
    return overlay(to_img(a), "kabut_1.png", .8)


def debu(img):
    a = arrf(img)
    L = lum(a)
    a = (a * .6 + L * .4) * np.array([.92, .84, .72], np.float32) * .8
    haze = np.array([.55, .48, .40], np.float32)
    a = a * .72 + haze * .28
    a = vignette(a, .4, (.06, .04, .03))
    return overlay(to_img(a), "debu_ledakan.png", .85)


def salvo(img):
    """The moment the guns fire: muzzle flashes along the distant town line,
    the valley fog lit orange from below, a faint warm cast over the slope.
    The impact itself is played in Ren'Py with efek_kilatan + vpunch + efek_debu."""
    a = arrf(img)
    xs = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    ys = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    flash = np.zeros((H, W), np.float32)
    for fx, k in ((.43, .8), (.51, 1.0), (.58, .7)):
        flash += np.exp(-(((xs - fx) / .006) ** 2 + ((ys - .215) / .005) ** 2)) * k * .9
        flash += np.exp(-(((xs - fx) / .05) ** 2 + ((ys - .22) / .035) ** 2)) * k * .45
    a = a + flash[..., None] * np.array([1.0, .6, .26], np.float32)
    # valley fog glowing from the flashes
    band = np.exp(-((ys - .29) / .08) ** 2) * np.exp(-((xs - .51) / .28) ** 2) * .42
    a = a + band[..., None] * np.array([.9, .45, .18], np.float32)
    # faint warm cast on the whole scene
    a = a * np.array([1.03, .98, .94], np.float32)
    out = overlay(to_img(a), "debu_ledakan.png", .22)
    return out


def main():
    base = {
        "dapur": finish(Image.open(os.path.join(RAW, "dapur_umum_raw.png")), 11),
        "balai": finish(Image.open(os.path.join(RAW, "balai_bambu_raw.png")), 12),
        "tenda": finish(Image.open(os.path.join(RAW, "tenda_raw.png")), 13),
        "lereng": finish(Image.open(os.path.join(RAW, "lereng_raw.png")), 14),
    }
    out = {
        "baseh_dapur_pagi.png": base["dapur"],
        "baseh_dapur_senja_kabut.png": senja(base["dapur"], fog=True),
        "baseh_balai_pagi.png": base["balai"],
        "baseh_balai_debu.png": debu(base["balai"]),
        "baseh_tenda_pagi.png": base["tenda"],
        "baseh_tenda_senja.png": senja(base["tenda"]),
        "baseh_tenda_subuh.png": subuh(base["tenda"]),
        "baseh_lereng_fajar.png": base["lereng"],
        "baseh_lereng_salvo.png": salvo(base["lereng"]),
    }
    for k, v in out.items():
        v.save(os.path.join(OUT, k), optimize=True)
    sheet = Image.new("RGB", (1920, 1080))
    for i, k in enumerate(out):
        sheet.paste(out[k].resize((640, 360)), ((i % 3) * 640, (i // 3) * 360))
    sheet.save(os.path.join(OUT, "_preview_baseh.png"))
    print("ok", len(out))


if __name__ == "__main__":
    main()
