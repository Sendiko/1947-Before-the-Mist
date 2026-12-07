"""Perbesar CG (Figma AI, 1536x864) ke 1920x1080 untuk game.
Pemakaian: python process_cg.py <folder_raw> <folder_kereta> <game/images/cg>"""
import sys, os, glob
from PIL import Image, ImageFilter

RAW, KERETA, OUT = sys.argv[1:4]
NAMA = {  # file mentah -> nama di game
    "01_makan_malam": "cg_makan_malam", "02_pengungsi_obor": "cg_pengungsi_obor",
    "03_lautan_api": "cg_lautan_api", "04_bumi_hangus": "cg_bumi_hangus",
    "05_pelukan_ibu": "cg_pelukan_ibu", "06_mayer_bambu": "cg_mayer_bambu",
    "07_lindungi_adik": "cg_lindungi_adik", "08_cangkang_keong": "cg_cangkang_keong",
    "09_lambaian_kabut": "cg_lambaian_kabut", "10_peta_karung": "cg_peta_karung",
    "11_bakul_jamu": "cg_bakul_jamu", "13_imam": "cg_imam", "14_penutup": "cg_penutup",
}
src = [(os.path.join(RAW, k + ".png"), v) for k, v in NAMA.items()]
src += [(p, "cg_" + os.path.splitext(os.path.basename(p))[0]) for p in sorted(glob.glob(os.path.join(KERETA, "kereta_keong_*.png")))]
for p, name in src:
    im = Image.open(p).convert("RGB").resize((1920, 1080), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
    im.save(os.path.join(OUT, name + ".png"), optimize=True)
    print(name)
