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
## Ekspresi tambahan bisa ditambahkan nanti sebagai `image sumarno sedih = ...`, dst.

image sumarno = "images/characters/keluarga/sumarno.png"
image ibu = "images/characters/keluarga/ibu.png"
image adik = "images/characters/keluarga/adik.png"
image paman = "images/characters/keluarga/paman.png"

## Gelombang B — laskar & antagonis
image komandan = "images/characters/laskar/komandan.png"   # Komandan Laskar
image laskar = "images/characters/laskar/laskar.png"       # Pasukan Laskar (teman Sumarno)
image mayer = "images/characters/belanda/mayer.png"        # Kolonel Jantje Mayer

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
