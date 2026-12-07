## Figuran: siluet orang di latar (pengungsi, tentara Belanda, laskar) tanpa dialog.
## File: game/images/figuran/ (kelompok 1920x1080) dan game/images/figuran/satuan/ (siluet satu orang, tinggi 720).
## Dibuat dari sprite dengan design/_tools/make_figuran.py, jadi bentuknya cocok dengan tokoh yang ada.
##
## Tampilkan SETELAH `scene` dan SEBELUM sprite tokoh, supaya figuran berada di belakang tokoh:
##   scene bg jalan_setapak_obor
##   show figuran kerumunan_pengungsi at figuran_api       # diwarnai cahaya obor/api
##   show sumarno memikul at kiri
##
##   scene bg alun_alun_konvoi
##   show figuran barisan_tentara
##
##   show siluet soldat at figuran_malam, Transform(xpos=0.7, yalign=1.0, zoom=0.8)   # satu orang saja

# Kelompok (kaki barisan belakang memudar seperti tertutup kabut/rumput)
image figuran kerumunan_pengungsi = "images/figuran/figuran_kerumunan_pengungsi.png"        # 3 baris, menutupi sepertiga bawah layar
image figuran barisan_pengungsi_jauh = "images/figuran/figuran_barisan_pengungsi_jauh.png"  # rombongan kecil di kejauhan (lereng, posko)
image figuran barisan_tentara = "images/figuran/figuran_barisan_tentara.png"                # Bab 4: tentara di alun-alun
image figuran patroli_tentara = "images/figuran/figuran_patroli_tentara.png"                # 3 tentara di sisi kanan (gang, pos jaga)
image figuran kelompok_laskar = "images/figuran/figuran_kelompok_laskar.png"                # laskar berkumpul (markas, gudang tua)

# Siluet satuan
image siluet adik = "images/figuran/satuan/siluet_adik.png"
image siluet ibu = "images/figuran/satuan/siluet_ibu.png"
image siluet ibu_jamu = "images/figuran/satuan/siluet_ibu_jamu.png"
image siluet ibu_muda = "images/figuran/satuan/siluet_ibu_muda.png"
image siluet komandan = "images/figuran/satuan/siluet_komandan.png"
image siluet kopral_gerrit = "images/figuran/satuan/siluet_kopral_gerrit.png"
image siluet kopral_pieter = "images/figuran/satuan/siluet_kopral_pieter.png"
image siluet laskar = "images/figuran/satuan/siluet_laskar.png"
image siluet mantri_karto = "images/figuran/satuan/siluet_mantri_karto.png"
image siluet nenek = "images/figuran/satuan/siluet_nenek.png"
image siluet pak_lurah = "images/figuran/satuan/siluet_pak_lurah.png"
image siluet pak_tahu = "images/figuran/satuan/siluet_pak_tahu.png"
image siluet paman = "images/figuran/satuan/siluet_paman.png"
image siluet penjaga_stasiun = "images/figuran/satuan/siluet_penjaga_stasiun.png"
image siluet prajurit_tni = "images/figuran/satuan/siluet_prajurit_tni.png"
image siluet sersan_willem = "images/figuran/satuan/siluet_sersan_willem.png"
image siluet soldat = "images/figuran/satuan/siluet_soldat.png"
image siluet soldat_hendrik = "images/figuran/satuan/siluet_soldat_hendrik.png"
image siluet soldat_jan = "images/figuran/satuan/siluet_soldat_jan.png"
image siluet tukang_becak = "images/figuran/satuan/siluet_tukang_becak.png"

# Pewarnaan sesuai suasana (siluet aslinya hitam kecokelatan dengan tepi oranye tipis)
transform figuran_malam:
    matrixcolor TintMatrix("#6f82b0")            # malam berbulan: tepi jadi kebiruan

transform figuran_api:
    matrixcolor TintMatrix("#ffb070") * BrightnessMatrix(0.03)   # dekat obor / kota terbakar

transform figuran_kabut:
    alpha 0.75
    matrixcolor TintMatrix("#c9ced6") * BrightnessMatrix(0.12)   # pagi berkabut, lebih pudar
