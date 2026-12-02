"""Clear near-white background pockets trapped between hair strands (top part only).
Only pockets that touch an already-transparent pixel are removed, so eye whites stay.

Usage: python clean_hair.py <png> <top_fraction>
"""
import sys
from collections import deque

import numpy as np
from PIL import Image

p, frac = sys.argv[1], float(sys.argv[2])
im = Image.open(p).convert("RGBA")
a = np.asarray(im).copy()
h, w = a.shape[:2]
lim = int(h * frac)
rgb = a[..., :3].astype(int)
whiteish = (rgb.min(-1) > 205) & ((rgb.max(-1) - rgb.min(-1)) < 26) & (a[..., 3] > 0)
whiteish[lim:, :] = False
seen = np.zeros_like(whiteish)
cleared = 0
for y in range(lim):
    for x in range(w):
        if not whiteish[y, x] or seen[y, x]:
            continue
        comp = []
        q = deque([(y, x)])
        seen[y, x] = True
        while q:
            cy, cx = q.popleft()
            comp.append((cy, cx))
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < lim and 0 <= nx < w and whiteish[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        touches_clear = any(
            (cy > 0 and a[cy - 1, cx, 3] < 200) or (cy < h - 1 and a[cy + 1, cx, 3] < 200) or
            (cx > 0 and a[cy, cx - 1, 3] < 200) or (cx < w - 1 and a[cy, cx + 1, 3] < 200)
            for cy, cx in comp)
        if len(comp) >= 12 and touches_clear:
            for cy, cx in comp:
                a[cy, cx, 3] = 0
            cleared += len(comp)
Image.fromarray(a, "RGBA").save(p)
print("cleared", cleared, "px in", p)
