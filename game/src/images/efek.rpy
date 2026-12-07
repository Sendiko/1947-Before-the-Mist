## Overlay efek (Referensi C — Peta Kota Terbakar)
## File ada di game/images/efek/. Dibuat dengan design/_tools/render_c_effects.py.
##
## Dipakai di adegan api, ledakan, dan kabut (src/main/). Tampilkan setelah `scene`.
## Contoh pemakaian:
##
##   # Kabut berlapis yang bergeser pelan (urutan: jauh -> dekat)
##   show efek_kabut3 at kabut_geser(90.0)
##   show efek_kabut2 at kabut_geser(60.0)
##   show efek_kabut1 at kabut_geser(40.0)
##   show efek_vignette
##
##   # Langit merah malam bumi hangus, berkedip pelan
##   show efek_langit_api at api_berkedip
##
##   # Tembakan meriam: kilatan + guncangan + debu
##   show efek_kilatan at kilat
##   with vpunch
##   show efek_debu at debu_turun
##
##   # Lepas semua efek
##   hide efek_kabut1
##   hide efek_kabut2
##   hide efek_kabut3

# --- 29. Kabut berlapis -------------------------------------------------------
# Tiap PNG tersambung mulus di kiri-kanan (lebar 1920), jadi dipasang dua kali
# berdampingan lalu digeser 1920px dalam loop.
image efek_kabut1 = Composite((3840, 1080), (0, 0), "images/efek/kabut_1.png", (1920, 0), "images/efek/kabut_1.png")
image efek_kabut2 = Composite((3840, 1080), (0, 0), "images/efek/kabut_2.png", (1920, 0), "images/efek/kabut_2.png")
image efek_kabut3 = Composite((3840, 1080), (0, 0), "images/efek/kabut_3.png", (1920, 0), "images/efek/kabut_3.png")

transform kabut_geser(durasi=60.0):
    xpos 0
    xoffset 0
    linear durasi xoffset -1920
    repeat

# --- 30. Langit oranye / cahaya api -------------------------------------------
image efek_langit_api = "images/efek/langit_api.png"

transform api_berkedip:
    alpha 0.8
    linear 0.9 alpha 1.0
    linear 1.3 alpha 0.75
    linear 0.7 alpha 0.95
    repeat

# --- 31. Debu ledakan ------------------------------------------------------------
image efek_debu = "images/efek/debu_ledakan.png"

transform debu_turun:
    alpha 0.0 yoffset -20
    linear 0.15 alpha 1.0
    easeout 3.0 alpha 0.0 yoffset 40

# --- 32. Vignette malam ------------------------------------------------------------
image efek_vignette = "images/efek/vignette_malam.png"

# --- 33. Tekstur kertas & karung (latar polos untuk kartu, peta, transisi) -------
image efek_kertas = "images/efek/tekstur_kertas.png"
image efek_karung = "images/efek/tekstur_karung.png"

# --- 34. Kilatan meriam ------------------------------------------------------------
image efek_kilatan = "images/efek/kilatan_meriam.png"

transform kilat:
    alpha 0.0
    linear 0.05 alpha 1.0
    linear 0.45 alpha 0.0
