"""Remove a flat near-white background by flood-filling from the image border.

Usage: python remove_bg.py <input.png> <output.png> [threshold]
"""
import sys
from collections import deque

from PIL import Image, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
thr = int(sys.argv[3]) if len(sys.argv) > 3 else 238

img = Image.open(src).convert("RGBA")
w, h = img.size
px = img.load()


def is_bg(p):
    r, g, b, _ = p
    return r >= thr and g >= thr and b >= thr and (max(r, g, b) - min(r, g, b)) <= 18


mask = Image.new("L", (w, h), 0)  # 255 = background
m = mask.load()
q = deque()
for x in range(w):
    q.append((x, 0)); q.append((x, h - 1))
for y in range(h):
    q.append((0, y)); q.append((w - 1, y))

while q:
    x, y = q.popleft()
    if m[x, y] or not is_bg(px[x, y]):
        continue
    m[x, y] = 255
    if x > 0: q.append((x - 1, y))
    if x < w - 1: q.append((x + 1, y))
    if y > 0: q.append((x, y - 1))
    if y < h - 1: q.append((x, y + 1))

# Also clear enclosed pure-white pockets (e.g. gap between arm and body).
seen = set()
for sy in range(h):
    for sx in range(w):
        if m[sx, sy] or (sx, sy) in seen:
            continue
        r, g, b, _ = px[sx, sy]
        if not (r >= 246 and g >= 246 and b >= 246):
            continue
        comp = []
        dq = deque([(sx, sy)])
        seen.add((sx, sy))
        while dq:
            x, y = dq.popleft()
            comp.append((x, y))
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and not m[nx, ny] and is_bg(px[nx, ny]):
                    seen.add((nx, ny))
                    dq.append((nx, ny))
        if len(comp) >= 400:
            for x, y in comp:
                m[x, y] = 255

# Soften the cut edge slightly to avoid a white halo.
soft = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))
alpha = img.getchannel("A")
alpha = Image.eval(soft, lambda v: 255 - v)
img.putalpha(alpha)

bbox = img.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
if bbox:
    pad = 8
    bbox = (max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(w, bbox[2] + pad), min(h, bbox[3] + pad))
    img = img.crop(bbox)

img.save(dst)
print("saved", dst, img.size)
