"""Finish AI-generated backgrounds: upscale to 1920x1080, light grain, and derive
a 'menjelang subuh' (pre-dawn) grade from the night interior.

Usage: python process_bg.py <raw_dir> <out_dir>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RAW, OUT = sys.argv[1], sys.argv[2]
W, H = 1920, 1080
os.makedirs(OUT, exist_ok=True)


def finish(img, seed):
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    arr = np.asarray(img, np.float32)
    arr += np.random.default_rng(seed).normal(0, 3.2, (H, W, 1))  # film grain to match the C theme
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def subuh(img):
    arr = np.asarray(img, np.float32) / 255.0
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    lum = .299 * r + .587 * g + .114 * b
    # warm lamp light: strong red-over-blue -> lamp is burning low / nearly out
    warm = np.clip((r - b - .08) * 3.0, 0, 1)
    dim = 1 - warm * .45
    arr = arr * dim[..., None]
    grey = lum[..., None] * np.array([.86, .90, 1.0])
    arr = arr * (1 - warm[..., None] * .35) + grey * warm[..., None] * .35
    # cool, slightly lifted pre-dawn ambient
    arr = arr * .9 + lum[..., None] * np.array([.74, .82, .98]) * .10
    arr += (1 - lum[..., None]) * np.array([.030, .040, .065])
    out = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    # pale light through the roof gaps (from the upper right, like the moon beams)
    beams = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(beams)
    for x0, w0, a in ((1480, 70, 46), (1300, 50, 34), (760, 40, 26)):
        d.polygon([(x0, 0), (x0 + w0, 0), (x0 - 520 + w0 * 2.4, 900), (x0 - 520, 900)], fill=(214, 222, 236, a))
    beams = beams.filter(ImageFilter.GaussianBlur(28))
    out = Image.alpha_composite(out.convert("RGBA"), beams)
    # thin morning haze near the floor
    ys = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    haze = np.clip((ys - .55) / .45, 0, 1) ** 1.5 * .16
    hz = Image.fromarray(np.dstack([np.full((H, W), 200, np.uint8), np.full((H, W), 208, np.uint8),
                                    np.full((H, W), 220, np.uint8), (np.repeat(haze, W, axis=1) * 255).astype(np.uint8)]), "RGBA")
    out = Image.alpha_composite(out, hz)
    return out.convert("RGB")


interior = finish(Image.open(os.path.join(RAW, "markas_interior_raw.png")), 1)
exterior = finish(Image.open(os.path.join(RAW, "markas_eksterior_raw.png")), 2)
interior.save(os.path.join(OUT, "markas_interior_malam.png"), optimize=True)
subuh(interior).save(os.path.join(OUT, "markas_interior_subuh.png"), optimize=True)
exterior.save(os.path.join(OUT, "markas_eksterior_malam.png"), optimize=True)
sheet = Image.new("RGB", (1920, 1080))
for i, n in enumerate(("markas_interior_malam.png", "markas_interior_subuh.png", "markas_eksterior_malam.png")):
    sheet.paste(Image.open(os.path.join(OUT, n)).resize((960, 540)), ((i % 2) * 960, (i // 2) * 540))
sheet.save(os.path.join(OUT, "_preview_markas.png"))
print("ok")
