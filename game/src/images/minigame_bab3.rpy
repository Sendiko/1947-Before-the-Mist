## Kit UI minigame Bab 3 (Referensi C) — untuk desain di
## "game/stories/1_prologue/Bab 3 - Malam Lautan Api (Scene 01A & 01B).md".
## File: game/images/minigame/bab3/. Dibuat dengan design/_tools/render_c_bab3_ui.py.
##
## Ren'Py otomatis membuat image dari nama file (mis. `add "a1_marker"`).
## Screen minigame-nya BELUM dibuat; daftar ini menjelaskan aset mana untuk apa.
##
## UMUM
##   tombol_kiri / tombol_kanan / tombol_a / tombol_d (+ _tekan)   petunjuk tombol 96x96
##   (SPASI pakai "tombol_spasi" dari kit minigame Babak 2)
##
## A1 BEBAN DAN KESEIMBANGAN (Jalur Paman)
##   a1_jalan_samping            latar 1920x1080, jalan menanjak kiri -> kanan (tinggi tanah: bab3_a1_tanah_y)
##   a1_sumarno_badan            siluet Sumarno memanggul pikulan (360x420)
##   a1_sumarno_buntelan_kiri / _kanan   buntelan terpisah, satu kanvas dgn badan -> bisa di-hide saat jatuh
##                               (tampilkan ketiganya di posisi yang sama; miringkan dengan `rotate` saat oleng)
##   a1_bar_keseimbangan         900x70, zona aman 40% tengah = x 270..630 di dalam bar
##   a1_marker                   jarum, xanchor 0.5
##   a1_buntelan_makanan / _pakaian (+ _hilang)   ikon bekal di pojok
##
## A2 ALIHKAN PERHATIAN
##   a2_adegan                   latar dua-shot (Sumarno berjongkok di depan Adik, langit merah di kanan)
##   a2_adik_tenang / a2_adik_takut   ikon di samping meter Ketenangan (pakai `bar` biasa untuk meternya)
##   a2_aksi_burung / a2_aksi_tangan / a2_aksi_telinga (+ _cooldown)   tombol aksi bulat 112x112
##   a2_burung_1 / a2_burung_2   burung di dahan mangga (diam / mengepak), dahan ada di kiri atas latar
##   a2_siulan                   isyarat 1 dtk sebelum dentuman (pakai efek_kilatan + vpunch untuk dentumannya)
##
## B1 PASTIKAN KOSONG & B2 JEJAK BENSIN (denah sama)
##   b1_denah_stasiun            denah Stasiun Barat dari atas, 1920x1080 (koordinat: bab3_denah)
##   b1_cahaya_lampu             overlay gelap 3840x2160 dengan lubang cahaya di tengah;
##                               tampilkan dengan pos (mouse_x - 1920, mouse_y - 1080) supaya lubang mengikuti kursor
##   b1_cek                      tanda ruangan sudah diperiksa
##   b1_karcis, b1_sandal, b1_cahaya_pintu   petunjuk di loket & kantor kepala stasiun
##   b2_denah_mask               putih = lantai yang boleh dilewati jejak, hitam = tembok/perabot
##   b2_sudut_barat, b2_pintu_samping        marker awal & akhir
##   b2_titik_kunci_1 / _2       titik kunci berdenyut (bergantian)
##   b2_jejak_bensin             stempel 40x40, gambar berulang sepanjang jalur kursor
##   b2_api_1 / _2 / _3          api menjalar di sepanjang jejak (animasi 3 frame)
##   b2_ikon_jeriken             ikon meter bensin
##
## B3 LARI SEBELUM SUBUH
##   b3_langit_malam -> b3_langit_fajar     timer fajar: dissolve/alpha dari malam ke fajar selama 30 dtk
##   b3_jalan                    jalan menanjak 3 lajur, transparan di atas cakrawala (taruh di atas langit)
##   b3_sumarno_lari_1 / _2      siluet dari belakang, 2 frame lari; x lajur di bawah layar: 640 / 960 / 1280
##   b3_puing_balok / _genteng / _batu   puing jatuh
##   b3_bayangan                 bayangan peringatan 0,7 dtk sebelum puing jatuh
##   b3_ikon_posko, b3_ikon_pelari          ujung & penanda bar Jarak ke Posko

# Koordinat denah Stasiun Barat (piksel di layar 1920x1080)
define bab3_denah = {
    "ruangan": {
        "Ruang Tunggu": (160, 110, 900, 600),
        "Ruang Tiket": (900, 110, 1340, 470),
        "Gudang": (1340, 110, 1760, 560),
        "Ruang Sinyal": (160, 600, 560, 970),
        "Lorong": (560, 600, 1340, 970),
        "Kantor Kepala Stasiun": (1340, 560, 1760, 970),
    },
    "sudut_barat": (220, 170),
    "pintu_samping": (1020, 970),
    "titik_kunci": {
        "balok_penyangga": (540, 350),
        "meja_loket": (1120, 220),
        "lantai_pintu": (1020, 905),
    },
}

# Tinggi permukaan jalan di a1_jalan_samping, tiap 120 px dari kiri (x = 0, 120, ... 1800)
define bab3_a1_tanah_y = [868, 851, 839, 821, 802, 782, 765, 749, 736, 716, 699, 686, 670, 655, 639, 628]

# Tiga lajur B3 (x pusat di bagian bawah layar)
define bab3_b3_lajur_x = [640, 960, 1280]
