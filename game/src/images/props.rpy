## Props (58–64) & background siluet (65–68) — Referensi C "Peta Kota Terbakar"
## File: game/images/props/ dan game/images/backgrounds/siluet/.
## Dibuat dengan design/_tools/render_c_props.py.
##
## File ini HANYA mendefinisikan image, transform, dan transisi; belum dipakai di alur cerita.
## Contoh pemakaian:
##
##   scene bg lautan_api with kabut_naik       # Bab 3: kota terbakar dilihat dari lereng
##   show prop koran_nica at prop_tengah        # Bab 1: koran NICA mendarat
##   show prop keong1 at prop_kecil             # cangkang keong milik Adik
##   scene prop peta_karung_menyala with dissolve   # Bab 5: tiga titik arang menyala

# --- 58. Cangkang keong (320x320, transparan) -------------------------------------
image prop keong1 = "images/props/keong_1.png"   # milik Adik ("gerbong batubara")
image prop keong2 = "images/props/keong_2.png"
image prop keong3 = "images/props/keong_3.png"
image prop keong4 = "images/props/keong_4.png"
image prop keong5 = "images/props/keong_5.png"
image prop keong6 = "images/props/keong_6.png"

# --- 59. Peta karung bertanda arang (1920x1080, layar penuh) ----------------------
image prop peta_karung = "images/props/peta_karung.png"
image prop peta_karung_menyala = "images/props/peta_karung_menyala.png"

# --- 60. Peta besar Soeprapto / IMAM (1920x1080, layar penuh) ---------------------
image prop peta_soeprapto = "images/props/peta_soeprapto.png"

# --- 61–64. Dokumen & benda (transparan, dengan bayangan) -------------------------
image prop koran_nica = "images/props/koran_nica.png"                 # 1280x1680
image prop daftar_buruan = "images/props/daftar_buruan.png"           # 1280x1680
image prop dokumen_merah = "images/props/dokumen_merah.png"           # map tertutup
image prop dokumen_merah_terbuka = "images/props/dokumen_merah_terbuka.png"
image prop lencana_imam = "images/props/lencana_imam.png"

# --- 65–68. Background siluet (1920x1080) ----------------------------------------
image bg lautan_api = "images/backgrounds/siluet/lautan_api.png"
image bg tebing_senja_siluet = "images/backgrounds/siluet/tebing_senja.png"
image bg tebing_subuh_siluet = "images/backgrounds/siluet/tebing_subuh.png"
image bg jalan_berkabut = "images/backgrounds/siluet/jalan_berkabut.png"
image bg kabut_menelan_jalan = "images/backgrounds/siluet/kabut_menelan_jalan.png"

# Transisi kabut: kabut naik dari bawah layar.
# Kalau arahnya terbalik di Ren'Py versi kalian, ganti reverse=True menjadi False.
define kabut_naik = ImageDissolve("images/backgrounds/siluet/transisi_kabut_mask.png", 2.5, 64, reverse=True)

# Posisi untuk props yang ditampilkan di atas adegan
transform prop_tengah:
    xalign 0.5
    yalign 0.5
    zoom 0.55

transform prop_kecil:
    xalign 0.5
    yalign 0.45
    zoom 0.8

transform prop_mendekat:
    xalign 0.5
    yalign 0.5
    zoom 0.45
    easein 1.2 zoom 0.6
