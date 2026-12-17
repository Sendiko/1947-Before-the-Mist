## Background lokasi (dibuat dengan Figma AI, lalu dirapikan dengan design/_tools/process_bg.py)
## File: game/images/backgrounds/<lokasi>/. Sumber mentah ada di design/backgrounds/<lokasi>/raw/.
##
## File ini HANYA mendefinisikan image; adegan masih memakai `scene black` sampai diganti.
## Contoh pemakaian (Bab 5 & setiap awal/akhir misi Babak 2):
##
##   scene bg markas_luar with fade      # eksterior penggilingan padi di ujung parit, kabut
##   scene bg markas_malam with dissolve # di dalam markas, lampu minyak berselubung kain hitam
##   scene bg markas_subuh with dissolve # laporan ke Komandan menjelang subuh

# --- Markas: bekas penggilingan padi ------------------------------------------------
image bg markas_malam = "images/backgrounds/markas/markas_interior_malam.png"
image bg markas_subuh = "images/backgrounds/markas/markas_interior_subuh.png"
image bg markas_luar = "images/backgrounds/markas/markas_eksterior_malam.png"

# --- Rumah Sumarno, Purwokerto -------------------------------------------------------
# Bab 1–2.
image bg rumah_dapur = "images/backgrounds/rumah_sumarno/rumah_dapur_pagi.png"                # pawon, pagi (Marno membantu Ibu)
image bg rumah_teras = "images/backgrounds/rumah_sumarno/rumah_teras_siang.png"               # teras & halaman, siang (Paman datang)
image bg rumah_teras_senja = "images/backgrounds/rumah_sumarno/rumah_teras_senja.png"         # menutup rumah menjelang malam
image bg rumah_ruang_tengah = "images/backgrounds/rumah_sumarno/rumah_ruang_tengah_senja.png" # tikar pandan, teh & mendoan
image bg rumah_ruang_tengah_malam = "images/backgrounds/rumah_sumarno/rumah_ruang_tengah_malam.png"  # lampu teplok menyala (tahajud)
image bg rumah_ruang_tengah_api = "images/backgrounds/rumah_sumarno/rumah_ruang_tengah_api.png"      # cahaya oranye di balik gorden
image bg jalan_desa_api = "images/backgrounds/rumah_sumarno/jalan_desa_malam_api.png"         # evakuasi, kota terbakar di kejauhan

# Contoh Bab 2:
#   scene bg rumah_ruang_tengah_malam with fade
#   "Setelah selesai salat, warna oranye tampak di antara gorden jendela."
#   scene bg rumah_ruang_tengah_api with Dissolve(2.0)

# --- Malam bumi hangus (Bab 3) -------------------------------------------------------
image bg gudang_tua = "images/backgrounds/bumi_hangus/bh_gudang_malam.png"                 # laskar berkumpul di balik reruntuhan gudang
image bg stasiun_tiket = "images/backgrounds/bumi_hangus/bh_stasiun_tiket_malam.png"       # Stasiun Barat, ruang tiket kosong
image bg stasiun_tiket_api = "images/backgrounds/bumi_hangus/bh_stasiun_tiket_terbakar.png" # api mulai dari gudang samping
image bg stasiun_terbakar = "images/backgrounds/bumi_hangus/bh_stasiun_terbakar.png"       # Stasiun Timur terbakar, dari peron
image bg gedung_pemerintahan = "images/backgrounds/bumi_hangus/bh_gedung_malam.png"        # di bawah sinar bulan, dekat alun-alun
image bg gedung_pemerintahan_api = "images/backgrounds/bumi_hangus/bh_gedung_terbakar.png" # ledakan & kobaran api
image bg jalan_setapak_obor = "images/backgrounds/bumi_hangus/bh_jalan_setapak_obor.png"   # rute Paman: menuju lereng, langit merah
image bg lereng_lautan_api = "images/backgrounds/bumi_hangus/bh_lereng_lautan_api.png"     # posko Baseh, kota jadi lautan api

# Contoh rute laskar:
#   scene bg gedung_pemerintahan with fade
#   "Di alun-alun, Gedung Pemerintahan berdiri di bawah sinar bulan."
#   show efek_kilatan at kilat
#   scene bg gedung_pemerintahan_api with vpunch
#   show efek_langit_api at api_berkedip

# --- Bab 4–7 --------------------------------------------------------------------------
image bg alun_alun_konvoi = "images/backgrounds/bab4_7/b4_alun_alun_konvoi.png"  # Bab 4: konvoi Belanda di alun-alun hangus
image bg parit_bambu = "images/backgrounds/bab4_7/b5_parit_bambu.png"            # Bab 5: parit kering, kabut pekat
image bg rumah_kosong = "images/backgrounds/bab4_7/b5_rumah_kosong.png"          # Bab 5: rumah-rumah kosong, rumah Pak Guru
image bg tebing_senja = "images/backgrounds/bab4_7/b7_tebing_senja.png"          # Bab 7: refleksi di tebing belakang posko
image bg tebing_subuh = "images/backgrounds/bab4_7/b7_tebing_subuh.png"          # Bab 7: penutup, kabut menipis
image bg markas_imam = "images/backgrounds/bab4_7/b7_markas_imam.png"            # Bab 7: Januari 1948, pasukan pelajar IMAM
image bg kantor_mayer = "images/backgrounds/bab4_7/b7_kantor_mayer.png"          # Bab 7: 19 Desember 1948, subuh
# Versi siluet lama tetap ada sebagai `bg tebing_senja_siluet` / `bg tebing_subuh_siluet` (props.rpy).

# --- Bab 8: Sabotase -------------------------------------------------------------------
image bg jalan_lingkar = "images/backgrounds/bab8/b8_jalan_lingkar.png"            # 8.1A-B: tiang kabel & pos jaga jalan lingkar timur, malam
image bg tanggul_rel = "images/backgrounds/bab8/b8_tanggul_rel.png"                # 8.2C: tanggul rel & sawah gelap, menara pantau
image bg kebun_pisang = "images/backgrounds/bab8/b8_kebun_pisang.png"              # 8.2.9: kebun pisang pinggir kota, dini hari
image bg belakang_gudang = "images/backgrounds/bab8/b8_belakang_gudang.png"        # 8.3A-B: gudang amunisi di belakang Gedung Pemerintahan
image bg lorong_reruntuhan = "images/backgrounds/bab8/b8_lorong_reruntuhan.png"    # 8.3C: lorong reruntuhan, gudang meledak di kejauhan
image bg jalur_tikus = "images/backgrounds/bab8/b8_jalur_tikus.png"                # 8.3.9: jalur tikus menjelang subuh

# --- Bab 9: Tikus yang Hidup --------------------------------------------------------
image bg ruang_interogasi = "images/backgrounds/bab9/b9_ruang_interogasi.png"      # 9.5: ruang interogasi lantai bawah, satu bola lampu
image bg lorong_belakang = "images/backgrounds/bab9/b9_lorong_belakang.png"        # 9.6: lorong servis & tangga belakang, menjelang subuh

# --- Bab 10: Kabut Terangkat (slide sejarah) ------------------------------------------
image bg slide_radio_agresi = "images/backgrounds/bab10/b10_radio_agresi.png"            # 10.2 radio & peta Jawa dilingkari merah
image bg slide_imam_hutan = "images/backgrounds/bab10/b10_imam_hutan.png"                # 10.3 barisan pelajar IMAM di hutan Slamet
image bg slide_peta_sabotase = "images/backgrounds/bab10/b10_peta_sabotase.png"          # 10.4 peta Banyumas, kabel & rel diputus
image bg slide_peta_yogya = "images/backgrounds/bab10/b10_peta_yogya.png"                # 10.5 peta Yogyakarta, panah Serangan Umum
image bg slide_koran_pbb = "images/backgrounds/bab10/b10_koran_pbb.png"                  # 10.6 koran 1949, sidang PBB
image bg slide_meja_bundar = "images/backgrounds/bab10/b10_meja_bundar.png"              # 10.7 Konferensi Meja Bundar, Den Haag
image bg slide_merah_putih = "images/backgrounds/bab10/b10_merah_putih.png"              # 10.8 Merah Putih di atas peta Jawa
image bg slide_purwokerto_terang = "images/backgrounds/bab10/b10_purwokerto_terang.png"  # 10.9 Purwokerto pagi, tanpa kabut
image bg slide_tebing_jernih = "images/backgrounds/bab10/b10_tebing_jernih.png"          # 10.10 Sumarno di tebing, lembah jernih

# --- Bab 11: Epilog -------------------------------------------------------------------
image bg jalan_pulang = "images/backgrounds/bab11/b11_jalan_pulang.png"                  # 11.1 jalan raya ke kota, pengungsi pulang
image bg gedung_perancah = "images/backgrounds/bab11/b11_gedung_perancah.png"            # 11.1 Gedung Pemerintahan berperancah bambu
image bg alun_alun_merdeka = "images/backgrounds/bab11/b11_alun_alun_merdeka.png"        # 11.2A alun-alun, Merah Putih berkibar
image bg halaman_rumah_lama = "images/backgrounds/bab11/b11_halaman_rumah_lama.png"      # 11.2B/C rumah lama, pagar roboh & ilalang
image bg pohon_mangga_sore = "images/backgrounds/bab11/b11_pohon_mangga_sore.png"        # 11.3 bawah pohon mangga, sore

# --- Lokasi misi Babak 2 ---------------------------------------------------------------
# Telik Sandi
image bg gang_pasar = "images/backgrounds/misi_babak2/ts_gang_pasar.png"                 # H1 antar logistik (Soldat Hendrik)
image bg rumah_pak_tahu = "images/backgrounds/misi_babak2/ts_rumah_pak_tahu.png"         # H1 ruang bawah tanah
image bg pos_jaga_pasar = "images/backgrounds/misi_babak2/ts_pos_jaga_pasar.png"         # H1 menguping Willem & Pieter
image bg jalan_sungai = "images/backgrounds/misi_babak2/ts_jalan_sungai.png"             # H2 antar logistik (Kopral Gerrit)
image bg surau_tua = "images/backgrounds/misi_babak2/ts_surau.png"                       # H2 Mantri Karto & laskar terluka
image bg kolong_rumah_dinas = "images/backgrounds/misi_babak2/ts_kolong_rumah_dinas.png" # H2 menguping de Vries & Jan
image bg jalan_raya_hutan = "images/backgrounds/misi_babak2/ts_jalan_raya_hutan.png"     # H3 antar logistik (Sersan Willem)
image bg pos_hutan = "images/backgrounds/misi_babak2/ts_pos_hutan.png"                   # H3 pejuang di hutan
image bg gedung_lantai2 = "images/backgrounds/misi_babak2/ts_gedung_lantai2.png"         # H3 markas Mayer (juga Bab 7)
# Penyergapan
image bg rel_mati = "images/backgrounds/misi_babak2/gw_rel_mati.png"                     # H1 rel bekas Pabrik Gula
image bg emplasemen = "images/backgrounds/misi_babak2/gw_emplasemen.png"                 # H2 emplasemen jalan lingkar timur
image bg depo_lokomotif = "images/backgrounds/misi_babak2/gw_depo.png"                   # H3 depo lokomotif
image bg dalam_gerbong = "images/backgrounds/misi_babak2/gw_gerbong_dalam.png"           # semua hari: jarah gerbong

# --- Posko evakuasi Desa Baseh, lereng Gunung Slamet ---------------------------------
# Bab 3–4, Lindungi Keluarga (Babak 2), Bab 7.
image bg baseh_dapur = "images/backgrounds/posko_baseh/baseh_dapur_pagi.png"               # dapur umum, pagi berkabut
image bg baseh_dapur_senja = "images/backgrounds/posko_baseh/baseh_dapur_senja_kabut.png"  # belakang dapur, senja kabut pekat (Bab 4)
image bg baseh_balai = "images/backgrounds/posko_baseh/baseh_balai_pagi.png"               # balai bambu tempat warga berkumpul
image bg baseh_balai_debu = "images/backgrounds/posko_baseh/baseh_balai_debu.png"          # balai setelah posko ditembaki
image bg baseh_tenda = "images/backgrounds/posko_baseh/baseh_tenda_pagi.png"               # tenda-tenda pengungsi, pagi
image bg baseh_tenda_senja = "images/backgrounds/posko_baseh/baseh_tenda_senja.png"
image bg baseh_tenda_subuh = "images/backgrounds/posko_baseh/baseh_tenda_subuh.png"
image bg baseh_lereng = "images/backgrounds/posko_baseh/baseh_lereng_fajar.png"            # lereng berpetak, fajar (Hujan Meriam)
image bg baseh_lereng_salvo = "images/backgrounds/posko_baseh/baseh_lereng_salvo.png"      # kilatan meriam di kota yang jauh

# Contoh salvo Hujan Meriam:
#   scene bg baseh_lereng
#   "Siulan panjang membelah fajar."
#   scene bg baseh_lereng_salvo with Dissolve(0.15)
#   show efek_kilatan at kilat
#   with vpunch
#   show efek_debu at debu_turun

# --- Pewarnaan sprite agar menyatu dengan cahaya adegan ------------------------------
# Sprite karakter digambar dengan cahaya netral/siang. Di adegan malam, tambahkan:
#   show sumarno at character_right, cahaya_lampu     # di bawah lampu minyak markas
#   show sumarno at character_left, cahaya_malam      # di luar, cahaya bulan
#   show sumarno at character_left, cahaya_subuh      # menjelang subuh
transform cahaya_malam:
    matrixcolor TintMatrix("#7f90b8") * BrightnessMatrix(-0.08)

transform cahaya_lampu:
    matrixcolor TintMatrix("#e0b07a") * BrightnessMatrix(-0.12)

transform cahaya_subuh:
    matrixcolor TintMatrix("#a9b6cc") * BrightnessMatrix(-0.04)
