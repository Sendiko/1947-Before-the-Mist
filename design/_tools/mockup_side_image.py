"""Mockup side image di textbox gaya C. Pemakaian: python mockup_side_image.py <game_dir> <out_png>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
G, OUT = sys.argv[1], sys.argv[2]
F = lambda n, s: ImageFont.truetype(os.path.join(G, "fonts", n), s)


def frame9(img, w, h, b=(26, 12, 26, 12)):
    l, t, r, bt = b
    W, H = img.size
    out = Image.new("RGBA", (w, h))
    xs = [(0, l, 0, l), (l, W - r, l, w - r), (W - r, W, w - r, w)]
    ys = [(0, t, 0, t), (t, H - bt, t, h - bt), (H - bt, H, h - bt, h)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            if dx1 > dx0 and dy1 > dy0:
                out.paste(img.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0)), (dx0, dy0))
    return out


def scene(bg, side, who, what):
    im = Image.open(os.path.join(G, bg)).convert("RGBA").resize((1920, 1080))
    tb = Image.open(os.path.join(G, "gui/textbox.png")).convert("RGBA")
    im.alpha_composite(tb, ((1920 - tb.width) // 2, 1080 - tb.height))
    sd = Image.open(os.path.join(G, "images/side", f"side_{side}.png"))
    im.alpha_composite(sd, (30, 1064 - sd.height))
    nf = F("InstrumentSerif-Regular.ttf", 40)
    tw = int(nf.getlength(who))
    nb = frame9(Image.open(os.path.join(G, "gui/namebox.png")).convert("RGBA"), tw + 52, 64)
    top = 1080 - 278
    im.alpha_composite(nb, (360, top - 6))
    d = ImageDraw.Draw(im)
    d.text((386, top - 6 + 8), who, font=nf, fill=(236, 230, 216))
    d.multiline_text((402, top + 92), what, font=F("CrimsonPro-Regular.ttf", 36), fill=(35, 33, 31), spacing=10)
    return im.convert("RGB")


a = scene("images/cg/cg_lambaian_kabut.png", "ibu", "Ibu", "Jaga dirimu, Le. Ibu dan Adik menunggu di sini.")
b = scene("images/backgrounds/bab4_7/b7_kantor_mayer.png", "mayer", "Kolonel Mayer", "Mereka tidak meninggalkan kita kota.\nMereka meninggalkan kita kuburan.")
sheet = Image.new("RGB", (1920, 2160))
sheet.paste(a, (0, 0)); sheet.paste(b, (0, 1080))
sheet.save(OUT)
