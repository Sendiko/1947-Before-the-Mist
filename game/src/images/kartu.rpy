## Kartu judul & badge (Referensi C — Peta Kota Terbakar)
## File ada di game/images/cards/. Dibuat dengan design/_tools/render_c_cards.py.
##
## File ini hanya mendefinisikan image; pemakaiannya ada di file cerita (src/main).
## Contoh pemakaian:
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
image kartu bab8 = "images/cards/bab8.png"
image kartu bab9 = "images/cards/bab9.png"
image kartu bab10 = "images/cards/bab10.png"
image kartu bab11 = "images/cards/bab11.png"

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

# Kartu target sabotase Bab 8 (1920x1080 transparan, slip kertas di tengah)
image kartu misi_sabotase_target1 = "images/cards/misi_sabotase_target1.png"
image kartu misi_sabotase_target2 = "images/cards/misi_sabotase_target2.png"
image kartu misi_sabotase_target3 = "images/cards/misi_sabotase_target3.png"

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
