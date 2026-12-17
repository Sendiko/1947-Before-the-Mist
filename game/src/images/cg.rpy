## CG event (ilustrasi layar penuh, 1920x1080)
## File: game/images/cg/. Sumber mentah: design/cg/raw/ (Figma AI), diperbesar dengan design/_tools/process_cg.py.
## Varian kereta keong dibuat dari satu gambar dengan design/_tools/make_kereta_keong.py.
##
## Contoh:
##   scene cg makan_malam with fade
##   "Malam itu kami makan bersama di atas tikar pandan."
##   scene bg rumah_ruang_tengah with dissolve    # kembali ke latar biasa

# Bab 1
image cg makan_malam = "images/cg/cg_makan_malam.png"          # keluarga makan di tikar pandan saat senja (Paman ikut)
# Bab 3
image cg pengungsi_obor = "images/cg/cg_pengungsi_obor.png"    # iring-iringan pengungsi berobor, Adik menunjuk langit merah
image cg lautan_api = "images/cg/cg_lautan_api.png"            # Purwokerto lautan api dari lereng (ending kedua rute)
image cg bumi_hangus = "images/cg/cg_bumi_hangus.png"          # rute Laskar: stasiun dibakar, Gedung Pemerintahan meledak
image cg pelukan_ibu = "images/cg/cg_pelukan_ibu.png"          # rute Laskar: Ibu memeluk Marno yang bau asap di posko
# Bab 4
image cg mayer_bambu = "images/cg/cg_mayer_bambu.png"          # Mayer menginjak abu dan mematahkan bambu runcing
image cg lindungi_adik = "images/cg/cg_lindungi_adik.png"      # Marno melindungi Adik saat posko ditembaki
image cg cangkang_keong = "images/cg/cg_cangkang_keong.png"    # Adik menyerahkan cangkang keong
image cg lambaian_kabut = "images/cg/cg_lambaian_kabut.png"    # Ibu & Adik melambai di kabut saat Marno pergi
# Bab 5–6
image cg peta_karung = "images/cg/cg_peta_karung.png"          # lingkaran orang di markas mengelilingi peta karung
image cg bakul_jamu = "images/cg/cg_bakul_jamu.png"            # konsekuensi Ibu Jamu: bakul kosong di atas peta
# Bab 7
image cg imam = "images/cg/cg_imam.png"                        # pertemuan dengan Soeprapto & pasukan IMAM
image cg penutup = "images/cg/cg_penutup.png"                  # Ibu menyentuh pipi Marno, kabut menipis

# Kereta cangkang keong Adik (Bab 7): panjangnya tergantung jumlah keong yang dikumpulkan.
image cg kereta_keong_1 = "images/cg/cg_kereta_keong_1.png"    # 0–1 keong
image cg kereta_keong_3 = "images/cg/cg_kereta_keong_3.png"    # 2–3 keong
image cg kereta_keong_5 = "images/cg/cg_kereta_keong_5.png"    # 4–5 keong
image cg kereta_keong_6 = "images/cg/cg_kereta_keong_6.png"    # 6 keong

## Gambar penutup Bab 11 (Epilog)
image cg keong_mangga = "images/cg/cg_keong_mangga.png"        # 6 keong di bawah pohon mangga, keluarga memandang kota
image cg memandang_kota = "images/cg/cg_memandang_kota.png"    # Sumarno sendiri di pagar, memandang kota (keong < 6)

init python:
    def cg_kereta_keong(jumlah):
        """Nama image kereta keong sesuai jumlah keong, mis. renpy.show(cg_kereta_keong(jumlah_keong))."""
        if jumlah <= 1:
            return "cg kereta_keong_1"
        elif jumlah <= 3:
            return "cg kereta_keong_3"
        elif jumlah <= 5:
            return "cg kereta_keong_5"
        return "cg kereta_keong_6"

# Contoh Bab 7 (variabel jumlah_keong dibuat oleh penulis cerita):
#   $ renpy.scene()
#   $ renpy.show(cg_kereta_keong(jumlah_keong))
#   with fade
