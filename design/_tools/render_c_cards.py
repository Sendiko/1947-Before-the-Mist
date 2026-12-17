"""Reference C — title cards: chapters, acts, mission days, date cards, result badges.

Usage: python render_c_cards.py <fonts_dir> <out_root> <game_dir>
Output: <out_root>/ref_C_peta_kota_terbakar/cards/*.png
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_c_textbox as T  # noqa: E402  (consumes argv[3])
import render_c_minigame as M  # noqa: E402
R = T.R

DIR = T.DIR
W, H = 1920, 1080
INK = (35, 33, 31)
BONE = (237, 230, 214)
VERM = R.A_VERM
PAPER = R.A_PAPER

CHAPTERS = [
    (1, "Suasana Keseharian", "BABAK SATU — PROLOG"),
    (2, "Ketukan Pintu Malam", "BABAK SATU — PROLOG"),
    (3, "Malam Lautan Api", "BABAK SATU — PROLOG"),
    (4, "Warga Melawan Penjajah Belanda", "BABAK DUA — KONFLIK"),
    (5, "Tiba di Kota untuk Bertarung", "BABAK DUA — KONFLIK"),
    (6, "Mata, Taring, Rumah", "BABAK DUA — KONFLIK"),
    (7, "Kabut Menipis", "BABAK DUA — KONFLIK"),
    (8, "Sabotase", "BABAK TIGA — KONSOLIDASI", "DESEMBER 1948 – JANUARI 1949"),
    (9, "Tikus yang Hidup", "BABAK TIGA — KONSOLIDASI", "JANUARI 1949"),
    (10, "Kabut Terangkat", "BABAK TIGA — KONSOLIDASI", "JANUARI – DESEMBER 1949"),
    (11, "Epilog", "BABAK TIGA — KONSOLIDASI", "AKHIR DESEMBER 1949"),
]
ACTS = [(1, "SATU", "Prolog"), (2, "DUA", "Konflik"), (3, "TIGA", "Kabut Menipis")]
MISSIONS = [
    ("telik_sandi", "TELIK SANDI · MATA", "mata", ["Bakul Jamu", "Senter di Tengah Kabut", "Di Bawah Atap yang Runtuh"]),
    ("penyergapan", "PENYERGAPAN · TARING", "taring", ["Rel Mati", "Cahaya Senter", "Depo Lokomotif"]),
    ("lindungi_keluarga", "LINDUNGI KELUARGA · RUMAH", "rumah", ["Petak Kebun", "Siulan di Atas Kabut", "Salvo Penutup"]),
]
LEVEL = ["MUDAH", "SEDANG", "SULIT"]
# Bab 8: tiga target sabotase berurutan (label, judul, kotak kesulitan terisi, teks kesulitan)
SABOTASE = [
    ("TARGET 1", "Kabel Jalan Lingkar", 2, "SEDANG"),
    ("TARGET 2", "Percabangan Rel", 3, "SULIT"),
    ("TARGET 3", "Gudang Amunisi", 3, "SANGAT SULIT"),
]
DATES = [
    ("purwokerto_1947", "Purwokerto, 1947", "KARESIDENAN BANYUMAS"),
    ("januari_1948", "Januari 1948", "PERJANJIAN RENVILLE DITANDATANGANI"),
    ("desember_1948", "Desember 1948", "HAMPIR SATU TAHUN SETELAH RENVILLE"),
]
BADGES = [
    ("sempurna", "SEMPURNA", VERM[:3], False),
    ("cukup", "CUKUP", INK, False),
    ("minim", "MINIM", (110, 102, 94), False),
    ("gagal", "GAGAL", (122, 38, 28), True),
]


def fit(d, text, font_name, size, max_w):
    while size > 20:
        f = R.font(font_name, size)
        if d.textlength(text, font=f) <= max_w:
            return f
        size -= 4
    return R.font(font_name, size)


def wrap(d, text, f, max_w):
    return T.wrap(d, text, f, max_w)


_BASE = {}


def base_paper():
    if "p" not in _BASE:
        gm = Image.open(os.path.join(R.OUT, DIR, "game_menu.png")).convert("RGB")
        arr = np.asarray(gm, np.float32) * .55 + PAPER * .45
        xs = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
        ys = np.linspace(-1, 1, H, dtype=np.float32)[:, None]
        vig = np.clip((xs ** 2 * .5 + ys ** 2 * .7) - .25, 0, 1) * .35
        arr = arr * (1 - vig[..., None]) + np.array([150, 136, 116], np.float32) * vig[..., None]
        _BASE["p"] = R.to_img(arr).convert("RGBA")
    return _BASE["p"].copy()


def base_charcoal():
    if "c" not in _BASE:
        w2, h2 = W, H
        arr = M.charcoal(w2, h2, 500)
        hgt = R.b_height(w2, h2)
        e, mj = R.b_contours(hgt, 50, w2, h2)
        arr = arr * (1 - (e * .10 + mj * .10)[..., None]) + np.array(BONE, np.float32) * (e * .10 + mj * .10)[..., None]
        xs = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
        ys = np.linspace(-1, 1, H, dtype=np.float32)[:, None]
        vig = np.clip((xs ** 2 * .5 + ys ** 2 * .7) - .2, 0, 1) * .6
        arr = arr * (1 - vig[..., None])
        _BASE["c"] = R.to_img(arr).convert("RGBA")
    return _BASE["c"].copy()


def chapter_card(n, title, act, when=None):
    img = base_paper()
    d = ImageDraw.Draw(img)
    # huge faint numeral
    big = R.font("Gloock-Regular.ttf", 760)
    num = f"{n:02d}"
    nw = d.textlength(num, font=big)
    ghost = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ghost).text((W - nw - 90, 90), num, font=big, fill=INK + (13,))
    img = Image.alpha_composite(img, ghost)
    d = ImageDraw.Draw(img)
    mono = R.font("IBMPlexMono-Regular.ttf", 22)
    x = 220
    R.tracked(d, (x, 400), f"BAB {n}", mono, VERM[:3] + (255,), 8)
    R.tracked(d, (x + (170 if n >= 10 else 150), 400), act, mono, INK + (170,), 6)
    f = fit(d, title, "Gloock-Regular.ttf", 132, 1250)
    lines = wrap(d, title, f, 1250)
    y = 450
    for ln in lines:
        d.text((x - 6, y), ln, font=f, fill=INK + (255,))
        y += int(f.size * 1.08)
    d.line([(x, y + 34), (x + 90, y + 34)], fill=VERM, width=4)
    d.line([(x + 100, y + 34), (x + 560, y + 34)], fill=INK + (90,), width=1)
    foot = f"{when}  ·  BEFORE THE MIST" if when else "1947  ·  BEFORE THE MIST"
    R.tracked(d, (x, y + 60), foot, R.font("IBMPlexMono-Regular.ttf", 16), INK + (140,), 5)
    return img.convert("RGB")


def act_card(n, word, title):
    img = base_charcoal()
    d = ImageDraw.Draw(img)
    mono = R.font("IBMPlexMono-Regular.ttf", 26)
    lab = f"BABAK {word}"
    lw = R.tracked_width(d, lab, mono, 14)
    R.tracked(d, ((W - lw) / 2, 380), lab, mono, VERM[:3] + (255,), 14)
    f = fit(d, title, "Gloock-Regular.ttf", 170, 1500)
    tw = d.textlength(title, font=f)
    d.text(((W - tw) / 2, 430), title, font=f, fill=BONE + (255,))
    y = 430 + f.size + 70
    d.line([(W / 2 - 260, y), (W / 2 - 22, y)], fill=BONE + (120,), width=1)
    d.line([(W / 2 + 22, y), (W / 2 + 260, y)], fill=BONE + (120,), width=1)
    for rr in (14, 9):
        d.ellipse([W / 2 - rr, y - rr * .8, W / 2 + rr, y + rr * .8], outline=BONE + (170,), width=2)
    d.ellipse([W / 2 - 4, y - 4, W / 2 + 4, y + 4], fill=VERM)
    return img.convert("RGB")


def mission_card(kind, icon, day, title, step=None, filled=None, level=None):
    step = step or f"HARI {day}"
    filled = day if filled is None else filled
    level = level or LEVEL[day - 1]
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sw, sh = 1180, 300
    x0, y0 = (W - sw) // 2, (H - sh) // 2 - 40
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle([x0 + 8, y0 + 14, x0 + sw + 8, y0 + sh + 14], fill=(0, 0, 0, 140))
    img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(16)))
    slip = R.a_paper(sw, sh, seed=600 + day).convert("RGBA")
    slip.putalpha(248)
    ds = ImageDraw.Draw(slip)
    ds.rectangle([0, 0, sw - 1, sh - 1], outline=INK + (110,), width=1)
    ds.rectangle([12, 12, sw - 13, sh - 13], outline=INK + (50,), width=1)
    ds.line([(12, 12), (72, 12)], fill=VERM, width=3)
    img.alpha_composite(slip, (x0, y0))
    hub_png = os.path.join(R.OUT, DIR, "hub", f"{icon}_idle.png")
    mk = (Image.open(hub_png) if os.path.exists(hub_png) else M.marker(icon, "idle")).convert("RGBA").resize((170, 170), Image.LANCZOS)
    img.alpha_composite(mk, (x0 + 60, y0 + (sh - 170) // 2))
    d = ImageDraw.Draw(img)
    tx = x0 + 280
    mono = R.font("IBMPlexMono-Regular.ttf", 20)
    R.tracked(d, (tx, y0 + 52), f"{kind}  —  {step}", mono, VERM[:3] + (255,), 5)
    f = fit(d, title, "Gloock-Regular.ttf", 84, sw - 330)
    d.text((tx - 3, y0 + 92), title, font=f, fill=INK + (255,))
    R.tracked(d, (tx, y0 + 222), "KESULITAN", R.font("IBMPlexMono-Regular.ttf", 16), INK + (150,), 4)
    for k in range(3):
        cx = tx + 160 + k * 26
        box = [cx - 8, y0 + 224, cx + 8, y0 + 240]
        if k < filled:
            d.rectangle(box, fill=VERM)
        else:
            d.rectangle(box, outline=INK + (140,), width=2)
    R.tracked(d, (tx + 250, y0 + 222), level, R.font("IBMPlexMono-Regular.ttf", 16), INK + (200,), 4)
    return img


def date_card(title, sub):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # soft dark wash in the corner so bone text reads on any scene
    xs = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    ys = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    wash = np.clip(1 - np.sqrt(((xs - .05) / .55) ** 2 + ((ys - .92) / .35) ** 2), 0, 1) ** 1.4 * .7
    img = Image.alpha_composite(img, R.to_img(np.zeros((H, W, 3), np.float32) + 8, wash))
    d = ImageDraw.Draw(img)
    x, y = 140, 860
    d.rectangle([x, y, x + 5, y + 110], fill=VERM)
    f = R.font("Gloock-Regular.ttf", 70)
    d.text((x + 30, y - 6), title, font=f, fill=BONE + (255,))
    R.tracked(d, (x + 32, y + 88), sub, R.font("IBMPlexMono-Regular.ttf", 18), BONE + (190,), 5)
    return img


def badge(word, col, struck):
    s = 4
    n = 300 * s
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = n / 2
    for rr, wd in ((128, 7), (112, 3)):
        d.ellipse([c - rr * s, c - rr * s, c + rr * s, c + rr * s], outline=col + (255,), width=wd * s)
    mono = R.font("IBMPlexMono-Bold.ttf", 15 * s) if os.path.exists(os.path.join(R.FONTS, "IBMPlexMono-Bold.ttf")) else R.font("IBMPlexMono-Regular.ttf", 15 * s)
    ring_txt = "· HASIL MISI · LAPORAN KOMANDAN "
    rr = 96 * s
    for i, ch in enumerate(ring_txt * 1):
        ang = -math.pi / 2 + i / len(ring_txt) * 2 * math.pi
        ci = Image.new("RGBA", (40 * s, 40 * s), (0, 0, 0, 0))
        ImageDraw.Draw(ci).text((20 * s, 20 * s), ch, font=mono, fill=col + (255,), anchor="mm")
        ci = ci.rotate(-math.degrees(ang) - 90, resample=Image.BICUBIC)
        img.alpha_composite(ci, (int(c + rr * math.cos(ang) - 20 * s), int(c + rr * math.sin(ang) - 20 * s)))
    d = ImageDraw.Draw(img)
    f = fit(d, word, "Gloock-Regular.ttf", 52 * s, 150 * s)
    d.text((c, c - 4 * s), word, font=f, fill=col + (255,), anchor="mm")
    d.line([(c - 52 * s, c + 34 * s), (c + 52 * s, c + 34 * s)], fill=col + (255,), width=3 * s)
    if struck:
        d.line([(c - 100 * s, c + 70 * s), (c + 100 * s, c - 70 * s)], fill=col + (255,), width=8 * s)
    # rubber-stamp wear
    a = np.asarray(img.getchannel("A"), np.float32)
    wear = R.fbm(n, n, 700 + len(word), ((30, .4), (120, .6)))
    a = a * np.clip((wear - .22) * 2.2, 0, 1)
    img.putalpha(Image.fromarray(a.astype(np.uint8)))
    img = img.rotate(-8, resample=Image.BICUBIC)
    return img.resize((300, 300), Image.LANCZOS)


def main():
    out = {}
    for n, title, act, *when in CHAPTERS:
        out[f"bab{n}.png"] = chapter_card(n, title, act, *when)
    for n, word, title in ACTS:
        out[f"babak{n}.png"] = act_card(n, word, title)
    for key, kind, icon, titles in MISSIONS:
        for day, t in enumerate(titles, 1):
            out[f"misi_{key}_hari{day}.png"] = mission_card(kind, icon, day, t)
    for i, (step, t, filled, level) in enumerate(SABOTASE, 1):
        out[f"misi_sabotase_target{i}.png"] = mission_card("SABOTASE · LEDAK", "ledak", i, t, step, filled, level)
    for key, t, sub in DATES:
        out[f"tanggal_{key}.png"] = date_card(t, sub)
    for key, word, col, struck in BADGES:
        out[f"badge_{key}.png"] = badge(word, col, struck)
    for k, v in out.items():
        R.save(v, DIR, "cards", k)
    # contact sheet preview
    night = T.night_scene().convert("RGBA")
    sheet = Image.new("RGB", (1920, 1080), (40, 38, 36))
    thumbs = [out["bab1.png"], out["bab4.png"], out["babak2.png"]]
    m = Image.alpha_composite(night.copy(), out["misi_telik_sandi_hari1.png"])
    dt = Image.alpha_composite(night.copy(), out["tanggal_januari_1948.png"])
    thumbs += [m, dt]
    bd = Image.new("RGBA", (W, H), (233, 225, 209, 255))
    for i, k in enumerate(["sempurna", "cukup", "minim", "gagal"]):
        bd.alpha_composite(out[f"badge_{k}.png"].resize((420, 420)), (60 + i * 460, 330))
    thumbs.append(bd)
    for i, t in enumerate(thumbs):
        sheet.paste(t.convert("RGB").resize((620, 349)), (15 + (i % 3) * 635, 20 + (i // 3) * 364))
    R.save(sheet, DIR, "_preview", "14_kartu_judul.png")


if __name__ == "__main__":
    main()
