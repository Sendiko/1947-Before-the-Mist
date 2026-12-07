## Kartu judul & badge (Referensi C — Peta Kota Terbakar)
## File ada di game/images/cards/. Dibuat dengan design/_tools/render_c_cards.py.
##
## Dipakai di awal tiap bab/babak dan hari misi (src/main/).
## Contoh pemakaian:
##
##   call kartu_layar("kartu bab1")      # kartu layar penuh, HUD statistik disembunyikan sementara
##   call kartu_layar("kartu babak3", 3.0)
##
##   scene kartu bab1 with fade          # kartu bab (layar penuh)
##   pause 2.0
##
##   scene kartu babak2 with dissolve    # kartu babak (layar penuh)
##
##   show kartu misi_telik_sandi_hari1 with dissolve   # kartu hari misi (overlay transparan)
##   pause 1.5
##   hide kartu with dissolve
##
##   show kartu tanggal_januari_1948 with dissolve     # kartu tanggal (overlay pojok kiri bawah)
##
##   show badge sempurna at badge_pojok with dissolve  # badge hasil misi

# Kartu bab (1920x1080, layar penuh)
image kartu bab1 = "images/cards/bab1.png"
image kartu bab2 = "images/cards/bab2.png"
image kartu bab3 = "images/cards/bab3.png"
image kartu bab4 = "images/cards/bab4.png"
image kartu bab5 = "images/cards/bab5.png"
image kartu bab6 = "images/cards/bab6.png"
image kartu bab7 = "images/cards/bab7.png"

# Kartu babak (1920x1080, layar penuh)
image kartu babak1 = "images/cards/babak1.png"
image kartu babak2 = "images/cards/babak2.png"
image kartu babak3 = "images/cards/babak3.png"

# Kartu hari misi (1920x1080 transparan, slip kertas di tengah)
image kartu misi_telik_sandi_hari1 = "images/cards/misi_telik_sandi_hari1.png"
image kartu misi_telik_sandi_hari2 = "images/cards/misi_telik_sandi_hari2.png"
image kartu misi_telik_sandi_hari3 = "images/cards/misi_telik_sandi_hari3.png"
image kartu misi_penyergapan_hari1 = "images/cards/misi_penyergapan_hari1.png"
image kartu misi_penyergapan_hari2 = "images/cards/misi_penyergapan_hari2.png"
image kartu misi_penyergapan_hari3 = "images/cards/misi_penyergapan_hari3.png"
image kartu misi_lindungi_keluarga_hari1 = "images/cards/misi_lindungi_keluarga_hari1.png"
image kartu misi_lindungi_keluarga_hari2 = "images/cards/misi_lindungi_keluarga_hari2.png"
image kartu misi_lindungi_keluarga_hari3 = "images/cards/misi_lindungi_keluarga_hari3.png"

# Kartu tanggal (1920x1080 transparan, teks di kiri bawah)
image kartu tanggal_purwokerto_1947 = "images/cards/tanggal_purwokerto_1947.png"
image kartu tanggal_januari_1948 = "images/cards/tanggal_januari_1948.png"
image kartu tanggal_desember_1948 = "images/cards/tanggal_desember_1948.png"

# Badge hasil misi (300x300 transparan, gaya cap stempel)
image badge sempurna = "images/cards/badge_sempurna.png"
image badge cukup = "images/cards/badge_cukup.png"
image badge minim = "images/cards/badge_minim.png"
image badge gagal = "images/cards/badge_gagal.png"

transform badge_pojok:
    xalign 0.92
    yalign 0.18
    zoom 0.8

# Kartu bab/babak layar penuh. HUD statistik (stat_hud) disembunyikan selama kartu tampil
# lalu dimunculkan lagi kalau tadinya tampil.
label kartu_layar(gambar, durasi=2.5):
    $ _hud_tampil = renpy.get_screen("stat_hud") is not None
    hide screen stat_hud
    $ renpy.scene()
    $ renpy.show(gambar)
    with fade
    $ renpy.pause(durasi)
    if _hud_tampil:
        show screen stat_hud
    return
