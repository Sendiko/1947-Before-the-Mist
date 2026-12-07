"""Siluet figuran dari sprite yang sudah ada (tanpa kredit AI).
Tiap sprite diisi warna gelap, tepinya diberi cahaya tipis (rim), lalu disusun jadi kelompok
latar: pengungsi, tentara Belanda, laskar. Semua 1920x1080 transparan, menapak di bawah layar.
Pemakaian: python make_figuran.py <game_dir> <out_dir>"""
import os, sys, random
import numpy as np
from PIL import Image, ImageFilter, ImageOps

GAME, OUT = sys.argv[1], sys.argv[2]
CH = os.path.join(GAME, "images/characters")
os.makedirs(OUT, exist_ok=True)
INK = (24, 21, 20)
RIM = (214, 150, 92)       # rim hangat; di Ren'Py bisa diwarnai ulang dengan matrixcolor


def path(name):
    for sub in ("keluarga", "laskar", "belanda", "pendukung"):
        p = os.path.join(CH, sub, name + ".png")
        if os.path.exists(p):
            return p
    raise FileNotFoundError(name)


def siluet(name, rim=True):
    im = Image.open(path(name)).convert("RGBA")
    a = im.getchannel("A").crop(im.getchannel("A").getbbox())
    box = im.getchannel("A").getbbox()
    a = im.getchannel("A").crop(box)
    sil = Image.new("RGBA", a.size, INK + (0,))
    sil.putalpha(a)
    if rim:
        # tepi kanan atas sedikit terang: alpha - alpha geser ke kiri-bawah
        arr = np.asarray(a, np.float32)
        sh = np.zeros_like(arr)
        sh[3:, :-3] = arr[:-3, 3:]          # geser ke kiri-bawah: sisa = tepi kanan-atas
        edge = np.clip(arr - sh, 0, 255) * 0.3
        rim_l = Image.new("RGBA", a.size, RIM + (0,))
        rim_l.putalpha(Image.fromarray(edge.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)))
        sil = Image.alpha_composite(sil, rim_l)
    return sil


TOKOH = {
    "pengungsi": ["nenek", "ibu_muda", "ibu", "adik", "tukang_becak", "ibu_jamu", "pak_tahu", "paman", "pak_lurah", "mantri_karto"],
    "tentara": ["soldat", "sersan_willem", "kopral_pieter", "soldat_hendrik", "kopral_gerrit", "soldat_jan"],
    "laskar": ["laskar", "komandan", "prajurit_tni", "laskar", "penjaga_stasiun"],
}

# 1) siluet satuan, tinggi 720 px (setara tokoh di tengah latar)
sat = os.path.join(OUT, "satuan")
os.makedirs(sat, exist_ok=True)
for name in sorted({n for v in TOKOH.values() for n in v}):
    s = siluet(name)
    s = s.resize((round(s.width * 720 / s.height), 720), Image.LANCZOS)
    s.save(os.path.join(sat, f"siluet_{name}.png"), optimize=True)


# 2) kelompok: beberapa baris kedalaman, makin jauh makin kecil dan pudar
def kelompok(kind, seed, rows, flip_some=True):
    rnd = random.Random(seed)
    canvas = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    for depth, (count, height, base_y, fade) in enumerate(rows):
        xs = sorted(rnd.uniform(60, 1860) for _ in range(count))
        for x in xs:
            n = rnd.choice(TOKOH[kind])
            s = siluet(n)
            h = int(height * rnd.uniform(0.92, 1.06))
            if n == "adik":
                h = int(h * 0.62)
            s = s.resize((max(1, round(s.width * h / s.height)), h), Image.LANCZOS)
            if flip_some and rnd.random() < 0.45:
                s = ImageOps.mirror(s)
            a = np.asarray(s.getchannel("A"), np.float32) * fade
            if base_y < 1080:   # kaki sprite terpotong: pudarkan bagian bawah (tertutup kabut/rumput)
                g = np.clip((h - np.arange(h)) / (0.3 * h), 0, 1)[:, None]
                a *= g
            s.putalpha(Image.fromarray(a.astype(np.uint8)))
            canvas.alpha_composite(s, (int(x - s.width / 2), base_y - h + rnd.randint(-6, 6)))
    return canvas


SET = {
    # nama: (jenis, seed, [(jumlah, tinggi, y_kaki, opasitas) dari belakang ke depan])
    "kerumunan_pengungsi": ("pengungsi", 3, [(9, 300, 800, .88), (7, 420, 930, .94), (4, 520, 1080, 1)]),
    "barisan_pengungsi_jauh": ("pengungsi", 7, [(14, 190, 760, .85), (10, 260, 860, .92)]),
    "barisan_tentara": ("tentara", 11, [(8, 330, 860, .9), (5, 470, 1080, 1)]),
    "patroli_tentara": ("tentara", 5, [(3, 430, 1000, .95)]),
    "kelompok_laskar": ("laskar", 2, [(6, 360, 900, .9), (4, 500, 1080, 1)]),
}
for name, (kind, seed, rows) in SET.items():
    kelompok(kind, seed, rows).save(os.path.join(OUT, f"figuran_{name}.png"), optimize=True)
    print(name)
