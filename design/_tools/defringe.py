"""Remove leftover light halo pixels on the edge of a cut-out sprite.

Usage: python defringe.py <png> [passes]
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

p = sys.argv[1]
passes = int(sys.argv[2]) if len(sys.argv) > 2 else 3
im = Image.open(p).convert("RGBA")
a = np.asarray(im, np.float32)
for _ in range(passes):
    alpha = a[..., 3]
    near_clear = np.asarray(Image.fromarray((alpha < 10).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3)), np.float32) > 0
    rgb = a[..., :3]
    bright = rgb.min(-1) > 205
    flat = (rgb.max(-1) - rgb.min(-1)) < 30
    kill = near_clear & bright & flat & (alpha > 0)
    a[kill, 3] = 0
# isolated specks: tiny opaque islands
alpha = (a[..., 3] > 10).astype(np.uint8) * 255
solid = np.asarray(Image.fromarray(alpha).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(5)), np.float32) > 0
a[..., 3] = np.where(solid, a[..., 3], 0)
Image.fromarray(a.astype(np.uint8), "RGBA").save(p)
print("defringed", p)
