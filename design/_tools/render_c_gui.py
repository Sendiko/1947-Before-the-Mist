"""Reference C — remaining Ren'Py GUI elements + Save/Preferences previews.

Buttons, quick menu, save slots, check/radio, sliders, scrollbars, notify, skip,
NVL page and speech/thought bubbles.

Usage: python render_c_gui.py <fonts_dir> <out_root> <game_dir>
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
INK = (35, 33, 31)
BONE = (237, 230, 214)
VERM = R.A_VERM
PAPER = tuple(int(v) for v in R.A_PAPER)
SS = 4


def canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def down(img, w, h):
    return img.resize((w, h), Image.LANCZOS)


def paper(w, h, seed, alpha=.95, tone=0):
    img = R.a_paper(w, h, seed=seed).convert("RGBA")
    if tone:
        arr = np.asarray(img, np.float32)
        arr[..., :3] = arr[..., :3] * (1 - tone) + np.array(INK, np.float32) * tone
        img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    img.putalpha(int(alpha * 255))
    return img


def charcoal(w, h, seed, alpha=.95):
    return R.to_img(M.charcoal(w, h, seed), np.ones((h, w), np.float32) * alpha)


# ----------------------------------------------------------------------------- buttons
def button_bg(hover):
    w, h = 450, 49
    img = canvas(w, h)
    if hover:
        d = ImageDraw.Draw(img)
        d.rectangle([0, 10 * SS, 3 * SS, (h - 10) * SS], fill=VERM)
        d.line([(10 * SS, (h - 6) * SS), ((w - 10) * SS, (h - 6) * SS)], fill=INK + (60,), width=SS)
    return down(img, w, h)


def quick_bg(hover):
    w, h = 150, 45
    img = canvas(w, h)
    if hover:
        d = ImageDraw.Draw(img)
        d.line([(18 * SS, 38 * SS), ((w - 18) * SS, 38 * SS)], fill=VERM, width=2 * SS)
    return down(img, w, h)


def slot_bg(hover):
    w, h = 414, 309
    img = paper(w, h, 400 + hover, alpha=.97, tone=.05 if not hover else 0)
    d = ImageDraw.Draw(img)
    col = VERM[:3] + (230,) if hover else INK + (110,)
    d.rectangle([0, 0, w - 1, h - 1], outline=col, width=2 if hover else 1)
    # photo-mount for the 384x216 thumbnail (starts at border 15)
    d.rectangle([13, 13, 15 + 384 + 1, 15 + 216 + 1], outline=INK + (80,), width=1)
    for (x, y, sx, sy) in ((13, 13, 1, 1), (400, 13, -1, 1), (13, 233, 1, -1), (400, 233, -1, -1)):
        d.line([(x, y), (x + 14 * sx, y)], fill=INK + (170,), width=2)
        d.line([(x, y), (x, y + 14 * sy)], fill=INK + (170,), width=2)
    if hover:
        d.line([(16, h - 10), (60, h - 10)], fill=VERM, width=3)
    return img


def check_fg(selected):
    w, h = 27, 49
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 3 * SS, 16 * SS, 20 * SS, 33 * SS
    d.rectangle([x0, y0, x1, y1], outline=INK + (220,), width=2 * SS)
    if selected:
        d.rectangle([x0 + 4 * SS, y0 + 4 * SS, x1 - 4 * SS, y1 - 4 * SS], fill=VERM)
    return down(img, w, h)


def radio_fg(selected):
    w, h = 27, 49
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    c, r = (11.5 * SS, 24.5 * SS), 8.5 * SS
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=INK + (220,), width=2 * SS)
    if selected:
        rr = 4 * SS
        d.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=VERM)
    return down(img, w, h)


# ----------------------------------------------------------------------------- slider / scrollbar
def slider_bar(hover, length=525, thick=38, vertical=False):
    w, h = (thick, length) if vertical else (length, thick)
    L, Tk = length, thick
    img = canvas(L, Tk)
    d = ImageDraw.Draw(img)
    col = VERM[:3] + (220,) if hover else INK + (170,)
    y = Tk * SS / 2
    d.line([(4 * SS, y), ((L - 4) * SS, y)], fill=col, width=2 * SS)
    for x in range(4, L - 3, 26):
        tall = 7 if (x - 4) % 104 == 0 else 4
        d.line([(x * SS, y - tall * SS), (x * SS, y + tall * SS)], fill=INK + (90,), width=SS)
    out = down(img, L, Tk)
    return out.rotate(90, expand=True) if vertical else out


def slider_thumb(hover, vertical=False):
    w, h = 15, 38
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    fill = VERM if hover else INK + (255,)
    d.rectangle([2 * SS, 4 * SS, 13 * SS, 34 * SS], fill=fill)
    d.line([(7.5 * SS, 9 * SS), (7.5 * SS, 29 * SS)], fill=BONE + (160,), width=SS)
    out = down(img, w, h)
    return out.rotate(90, expand=True) if vertical else out


def scroll_bar(hover, vertical=False):
    L, Tk = 1050, 18
    img = canvas(L, Tk)
    d = ImageDraw.Draw(img)
    y = Tk * SS / 2
    d.line([(2 * SS, y), ((L - 2) * SS, y)], fill=INK + (110 if hover else 70,), width=SS)
    out = down(img, L, Tk)
    return out.rotate(90, expand=True) if vertical else out


def scroll_thumb(hover, vertical=False):
    L, Tk = 1050, 18
    img = canvas(L, Tk)
    d = ImageDraw.Draw(img)
    fill = VERM if hover else INK + (220,)
    d.rounded_rectangle([2 * SS, 5 * SS, (L - 2) * SS, 13 * SS], radius=4 * SS, fill=fill)
    out = down(img, L, Tk)
    return out.rotate(90, expand=True) if vertical else out


# ----------------------------------------------------------------------------- notify / skip
def tab(w, h, fade_right):
    img = charcoal(w, h, 410)
    a = np.ones((h, w), np.float32) * .94
    xs = np.arange(w, dtype=np.float32)
    nz = R.fbm(1, h, 411, ((8, .6), (20, .4)))[:, 0]
    edge = w - fade_right * .55 + (nz[:, None] - .5) * 14
    a *= np.clip((edge - xs[None, :]) / (fade_right * .45), 0, 1)
    img.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 5, h], fill=VERM)
    d.line([(14, 6), (w - fade_right, 6)], fill=BONE + (60,), width=1)
    d.line([(14, h - 7), (w - fade_right, h - 7)], fill=BONE + (60,), width=1)
    return img


# ----------------------------------------------------------------------------- NVL / bubbles
def nvl_page():
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shade = Image.new("RGBA", (w, h), (12, 10, 9, 150))
    img = Image.alpha_composite(img, shade)
    pw, ph = 1360, 980
    page = paper(pw, ph, 420, alpha=.97)
    d = ImageDraw.Draw(page)
    d.rectangle([24, 24, pw - 25, ph - 25], outline=INK + (70,), width=1)
    for (x, y, sx, sy) in ((24, 24, 1, 1), (pw - 25, 24, -1, 1), (24, ph - 25, 1, -1), (pw - 25, ph - 25, -1, -1)):
        d.line([(x, y), (x + 20 * sx, y)], fill=INK + (160,), width=2)
        d.line([(x, y), (x, y + 20 * sy)], fill=INK + (160,), width=2)
    d.line([(60, 24), (110, 24)], fill=VERM, width=3)
    mono = R.font("IBMPlexMono-Regular.ttf", 13)
    R.tracked(d, (60, ph - 60), "CATATAN  ·  PURWOKERTO 1947", mono, INK + (140,), 3)
    sh = Image.new("RGBA", (pw + 60, ph + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([30, 36, pw + 30, ph + 36], fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    img.alpha_composite(sh, ((w - pw) // 2 - 30, (h - ph) // 2 - 30))
    img.alpha_composite(page, ((w - pw) // 2, (h - ph) // 2))
    return img


def bubble(thought):
    w, h = (200, 133) if thought else (200, 155)
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    body = (6 * SS, 6 * SS, (w - 6) * SS, (h - 40) * SS) if not thought else (6 * SS, 6 * SS, (w - 6) * SS, (h - 36) * SS)
    fillc = PAPER + (245,)
    if thought:
        d.rounded_rectangle(body, radius=40 * SS, fill=fillc, outline=INK + (200,), width=2 * SS)
        for (cx, cy, r) in ((60, h - 24, 9), (44, h - 10, 5)):
            d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], fill=fillc, outline=INK + (200,), width=2 * SS)
    else:
        d.rounded_rectangle(body, radius=14 * SS, fill=fillc, outline=INK + (200,), width=2 * SS)
        tail = [(46 * SS, (h - 41) * SS), (40 * SS, (h - 8) * SS), (76 * SS, (h - 41) * SS)]
        d.polygon(tail, fill=fillc)
        d.line([tail[0], tail[1], tail[2]], fill=INK + (200,), width=2 * SS)
        d.line([(16 * SS, 6 * SS), (40 * SS, 6 * SS)], fill=VERM, width=3 * SS)
    return down(img, w, h)


# ----------------------------------------------------------------------------- previews
def game_menu_base():
    base = os.path.join(R.OUT, DIR)
    bg = Image.open(os.path.join(base, "game_menu.png")).convert("RGBA")
    ov = Image.open(os.path.join(base, "overlay", "game_menu.png")).convert("RGBA")
    img = Image.alpha_composite(bg, ov)
    d = ImageDraw.Draw(img)
    nav = R.font("InstrumentSerif-Regular.ttf", 44)
    items = ["History", "Save", "Load", "Preferences", "Main Menu", "About", "Help", "Quit"]
    y = 300
    return img, d, nav, items, y


def nav(img, d, nav_f, items, y, current, hover_bg):
    for it in items:
        if it == current:
            img.alpha_composite(hover_bg, (60, int(y)))
            d.text((66, y - 2), it, font=nav_f, fill=INK + (255,))
        else:
            d.text((66, y - 2), it, font=nav_f, fill=(92, 84, 76, 255))
        y += 55


def preview_save(slot_i, slot_h, thumbs, btn_h):
    img, d, nav_f, items, y = game_menu_base()
    nav(img, d, nav_f, items, y, "Save", btn_h)
    title = R.font("Gloock-Regular.ttf", 72)
    d.text((540, 70), "Save", font=title, fill=INK + (255,))
    small = R.font("WorkSans-Regular.ttf", 21)
    lab = R.font("InstrumentSerif-Italic.ttf", 40)
    tw = d.textlength("Page 1", font=lab)
    d.text((540 + (1300 - tw) / 2, 200), "Page 1", font=lab, fill=VERM[:3] + (255,))
    x0, y0 = 540, 270
    texts = ["Sel, 1 Des 2026, 21:04\nBab 3 · Malam Lautan Api", "Sel, 1 Des 2026, 21:40\nBab 6 · Rel Mati", "Rab, 2 Des 2026, 19:12\nBab 6 · Petak Kebun"]
    for k in range(6):
        cx, cy = x0 + (k % 3) * (414 + 15), y0 + (k // 3) * (309 + 15)
        st = slot_h if k == 1 else slot_i
        img.alpha_composite(st, (cx, cy))
        if k < 3:
            th = thumbs[k].resize((384, 216), Image.LANCZOS).convert("RGBA")
            img.alpha_composite(th, (cx + 15, cy + 15))
            txt = texts[k]
        else:
            txt = "empty slot"
        for j, line in enumerate(txt.split("\n")):
            tw = d.textlength(line, font=small)
            col = VERM[:3] + (255,) if k == 1 else (92, 84, 76, 255)
            d.text((cx + (414 - tw) / 2, cy + 240 + j * 28), line, font=small, fill=col)
    pages = ["<", "{#auto_page}A", "{#quick_page}Q", "1", "2", "3", "4", "5", "6", ">"]
    pf = R.font("InstrumentSerif-Regular.ttf", 36)
    labels = ["<", "A", "Q", "1", "2", "3", "4", "5", "6", ">"]
    total = sum(d.textlength(t, font=pf) + 30 for t in labels)
    px = 540 + (1300 - total) / 2
    for t in labels:
        col = INK + (255,) if t == "1" else (92, 84, 76, 255)
        d.text((px + 15, 950), t, font=pf, fill=col)
        if t == "1":
            d.line([(px + 12, 996), (px + 15 + d.textlength(t, font=pf) + 3, 996)], fill=VERM, width=3)
        px += d.textlength(t, font=pf) + 30
    return img.convert("RGB")


def preview_prefs(btn_h, chk, chk_s, rad, rad_s, bar_i, bar_h, th_i, th_h):
    img, d, nav_f, items, y = game_menu_base()
    nav(img, d, nav_f, items, y, "Preferences", btn_h)
    title = R.font("Gloock-Regular.ttf", 72)
    d.text((540, 70), "Preferences", font=title, fill=INK + (255,))
    lab = R.font("InstrumentSerif-Italic.ttf", 36)
    opt = R.font("InstrumentSerif-Regular.ttf", 34)

    def group(x, y, label, rows, kind):
        d.text((x, y), label, font=lab, fill=VERM[:3] + (255,))
        y += 56
        for name, sel in rows:
            fg = (rad_s if sel else rad) if kind == "radio" else (chk_s if sel else chk)
            img.alpha_composite(fg, (x, int(y)))
            d.text((x + 36, y + 4), name, font=opt, fill=INK + (255,) if sel else (92, 84, 76, 255))
            y += 50
    group(560, 220, "Display", [("Window", False), ("Fullscreen", True)], "radio")
    group(900, 220, "Rollback Side", [("Disable", False), ("Left", False), ("Right", True)], "radio")
    group(1260, 220, "Skip", [("Unseen Text", False), ("After Choices", True), ("Transitions", False)], "check")

    def slider(x, y, label, val, hover=False):
        d.text((x, y), label, font=lab, fill=VERM[:3] + (255,))
        bar = bar_h if hover else bar_i
        img.alpha_composite(bar, (x, y + 60))
        th = th_h if hover else th_i
        img.alpha_composite(th, (int(x + val * (525 - 15)), y + 60))
    slider(560, 600, "Text Speed", .55)
    slider(560, 760, "Auto-Forward Time", .3, hover=True)
    slider(1200, 600, "Music Volume", .7)
    slider(1200, 760, "Sound Volume", .85)
    return img.convert("RGB")


def preview_notify(nt, sk):
    scene = T.night_scene().convert("RGBA")
    tb = Image.open(os.path.join(R.OUT, DIR, "textbox.png")).convert("RGBA")
    scene.alpha_composite(tb, (0, 1080 - 278))
    d = ImageDraw.Draw(scene)
    f = R.font("WorkSans-Regular.ttf", 24)
    msg = "Intel++: Gang belakang pasar tidak diawasi"
    w = int(d.textlength(msg, font=f)) + 24 + 60 + 10
    scene.alpha_composite(T.nine_slice(nt, w, 56, (24, 8, 60, 8)), (0, 68))
    d.text((30, 80), msg, font=f, fill=BONE + (255,))
    msg2 = "Skipping  ›››"
    w2 = int(d.textlength(msg2, font=f)) + 24 + 75 + 10
    scene.alpha_composite(T.nine_slice(sk, w2, 56, (24, 8, 75, 8)), (0, 15 + 0 if False else 150))
    d.text((30, 162), msg2, font=f, fill=BONE + (255,))
    df = R.font("CrimsonPro-Regular.ttf", 36)
    d.text((402, 1080 - 278 + 92), "Sumarno menahan napas. Tidak ada yang menoleh.", font=df, fill=INK + (255,))
    return scene.convert("RGB")


def main():
    out = {}
    out["button/idle_background.png"] = button_bg(False)
    out["button/hover_background.png"] = button_bg(True)
    out["button/quick_idle_background.png"] = quick_bg(False)
    out["button/quick_hover_background.png"] = quick_bg(True)
    out["button/slot_idle_background.png"] = slot_bg(False)
    out["button/slot_hover_background.png"] = slot_bg(True)
    out["button/check_foreground.png"] = check_fg(False)
    out["button/check_selected_foreground.png"] = check_fg(True)
    out["button/radio_foreground.png"] = radio_fg(False)
    out["button/radio_selected_foreground.png"] = radio_fg(True)
    for st, hv in (("idle", False), ("hover", True)):
        out[f"slider/horizontal_{st}_bar.png"] = slider_bar(hv)
        out[f"slider/horizontal_{st}_thumb.png"] = slider_thumb(hv)
        out[f"slider/vertical_{st}_bar.png"] = slider_bar(hv, vertical=True)
        out[f"slider/vertical_{st}_thumb.png"] = slider_thumb(hv, vertical=True)
        out[f"scrollbar/horizontal_{st}_bar.png"] = scroll_bar(hv)
        out[f"scrollbar/horizontal_{st}_thumb.png"] = scroll_thumb(hv)
        out[f"scrollbar/vertical_{st}_bar.png"] = scroll_bar(hv, vertical=True)
        out[f"scrollbar/vertical_{st}_thumb.png"] = scroll_thumb(hv, vertical=True)
    out["notify.png"] = tab(1383, 64, 60)
    out["skip.png"] = tab(360, 64, 75)
    out["nvl.png"] = nvl_page()
    out["bubble.png"] = bubble(False)
    out["thoughtbubble.png"] = bubble(True)
    for k, v in out.items():
        R.save(v, DIR, "gui_extra", *k.split("/"))
    base = os.path.join(R.OUT, DIR, "_preview")
    thumbs = [Image.open(os.path.join(base, n)) for n in ("5_textbox_narasi_malam.png", "10_minigame_antar_logistik.png", "9_peta_hub.png")]
    R.save(preview_save(out["button/slot_idle_background.png"], out["button/slot_hover_background.png"], thumbs, out["button/hover_background.png"]), DIR, "_preview", "11_save.png")
    R.save(preview_prefs(out["button/hover_background.png"], out["button/check_foreground.png"], out["button/check_selected_foreground.png"],
                         out["button/radio_foreground.png"], out["button/radio_selected_foreground.png"],
                         out["slider/horizontal_idle_bar.png"], out["slider/horizontal_hover_bar.png"],
                         out["slider/horizontal_idle_thumb.png"], out["slider/horizontal_hover_thumb.png"]), DIR, "_preview", "12_preferences.png")
    R.save(preview_notify(out["notify.png"], out["skip.png"]), DIR, "_preview", "13_notify_skip.png")


if __name__ == "__main__":
    main()
