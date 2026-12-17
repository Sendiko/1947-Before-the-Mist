## Sprite karakter — Gelombang A (keluarga Sumarno), satu ekspresi netral per karakter.
## File: game/images/characters/keluarga/<nama>.png (sudah berukuran tampil, tinggi 1080 px).
## Sumber: design/characters/base/, disiapkan dengan design/_tools/prepare_sprites.py.
##
## Karena gambar sudah setinggi layar, sprite cukup diberi posisi horizontal.
## Transform lama `character_left` / `character_right` (characters.rpy) memakai yoffset 456
## untuk sprite lama, jadi untuk sprite ini pakai posisi di bawah:
##
##   show sumarno at kiri
##   show ibu at kanan
##   show adik at tengah_kanan
##   show paman at kanan, cahaya_lampu      # tambahkan pewarnaan cahaya di adegan malam
##   hide ibu
##
## Sumarno, Ibu, Adik, Paman, Komandan, Laskar, dan Mayer didefinisikan sebagai layeredimage
## di game/src/images/ekspresi.rpy (kostum + overlay ekspresi).


## Varian kostum Sumarno (atribut dari tag `sumarno`, ukuran sama dengan sprite dasar)
##   show sumarno jelaga at kiri      # rute Laskar setelah membakar: baju bernoda jelaga, ban lengan merah-putih
##   show sumarno penyusup at kiri    # misi malam (Telik Sandi, Penyergapan): baju gelap, ikat kepala, belati
##   show sumarno memikul at kiri     # evakuasi Bab 3 (jalur Paman): memikul pikulan dan bakul
##   show sumarno at kiri             # kembali ke baju rumah biasa

## Gelombang B — laskar & antagonis

## Gelombang C — tokoh pendukung
image ibu_jamu = "images/characters/pendukung/ibu_jamu.png"
image pak_tahu = "images/characters/pendukung/pak_tahu.png"
image mantri_karto = "images/characters/pendukung/mantri_karto.png"
image pak_lurah = "images/characters/pendukung/pak_lurah.png"
image prajurit_tni = "images/characters/pendukung/prajurit_tni.png"
image tukang_becak = "images/characters/pendukung/tukang_becak.png"
image soeprapto = "images/characters/pendukung/soeprapto.png"            # Bab 7, pemimpin IMAM
image nenek = "images/characters/pendukung/nenek.png"                    # Bab 3 (jalan setapak)
image ibu_muda = "images/characters/pendukung/ibu_muda.png"              # Bab 3, menggendong bayi
image penjaga_stasiun = "images/characters/pendukung/penjaga_stasiun.png"  # Bab 3, Stasiun Barat
image tarjo = "images/characters/pendukung/tarjo.png"                    # Bab 9 & 11, anggota IMAM (lengan diperban)
image pak_guru = "images/characters/pendukung/pak_guru.png"              # Bab 9 & 11, guru sekolah rakyat (sandera varian B)

## Gelombang D — tentara Belanda
image sersan_willem = "images/characters/belanda/sersan_willem.png"      # pos pasar, jalan raya (stealth H3)
image kopral_pieter = "images/characters/belanda/kopral_pieter.png"      # pos pasar
image soldat_hendrik = "images/characters/belanda/soldat_hendrik.png"    # gang pasar (stealth H1)
image kopral_gerrit = "images/characters/belanda/kopral_gerrit.png"      # jalan tepi sungai (stealth H2)
image letnan_de_vries = "images/characters/belanda/letnan_de_vries.png"  # ajudan Mayer
image soldat_jan = "images/characters/belanda/soldat_jan.png"            # operator radio
image soldat = "images/characters/belanda/soldat.png"                    # tentara generik: Dirk, Bram, Maarten, dll.

transform kiri:
    xanchor 0.5 xpos 0.24 yalign 1.0

transform tengah_kiri:
    xanchor 0.5 xpos 0.38 yalign 1.0

transform tengah:
    xanchor 0.5 xpos 0.5 yalign 1.0

transform tengah_kanan:
    xanchor 0.5 xpos 0.62 yalign 1.0

transform kanan:
    xanchor 0.5 xpos 0.76 yalign 1.0
