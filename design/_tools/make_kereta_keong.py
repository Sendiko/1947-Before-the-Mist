"""Buat varian kereta keong (1, 3, 5, 6 keong) dari satu CG berisi 6 keong.
Keong di ekor (kanan) ditutup dengan tambalan tanah dari bawahnya, disesuaikan warnanya, tepi dilembutkan.
Pemakaian: python make_kereta_keong.py <cg_6_keong.png> <folder_keluaran>"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
CX = [235, 465, 700, 932, 1172, 1398]   # pusat x tiap keong (gambar 1536x864)
Y0, Y1 = 474, 630                       # rentang y keong + bayangan
SHIFT = 150                             # ambil tanah dari bawahnya

base = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)
H, W, _ = base.shape


def remove(img, cx):
    x0, x1 = cx - 150, cx + 85
    patch = base[Y0 + SHIFT:Y1 + SHIFT, x0:x1].copy()
    # samakan rata-rata warna dengan tanah di kiri-kanan area target
    ring = np.concatenate([base[Y0:Y1, x0 - 25:x0], base[Y0:Y1, x1:x1 + 25]], axis=1)
    patch += ring.reshape(-1, 3).mean(0) - patch.reshape(-1, 3).mean(0)
    m = Image.new("L", (W, H), 0)
    m.paste(255, (x0 + 10, Y0 + 8, x1 - 8, Y1 - 6))
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(7))).astype(np.float32)[..., None] / 255
    full = img.copy()
    full[Y0:Y1, x0:x1] = patch
    return img * (1 - m) + full * m


for n in (1, 3, 5, 6):
    img = base.copy()
    for cx in CX[n:]:
        img = remove(img, cx)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(os.path.join(OUT, f"kereta_keong_{n}.png"))
    print("ok", n)
