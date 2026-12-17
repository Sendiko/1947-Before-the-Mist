# Bab 10: Kabut Terangkat (Babak 3, bab ketiga — Januari 1949 – Desember 1949)
# Non-interaktif: 10 slide bergambar dengan narasi dan keterangan layar.

screen bab10_caption(slide_title, caption_text):
    zorder 20
    frame:
        xalign 0.5
        ypos 28
        xsize 1520
        padding (32, 16)
        background "#121110d9"
        vbox:
            spacing 6
            text slide_title xalign 0.5 size 20 bold True color "#f5d78e"
            text caption_text xalign 0.5 size 19 color "#ede6d6"


# ==============================================================================
# BAB 10: KABUT TERANGKAT
# ==============================================================================

label kabut_terangkat:
    $ _sprites_suppressed = True

    scene black with fade
    centered "{size=42}{b}BAB 10 — KABUT TERANGKAT{/b}{/size}\n{size=24}Januari 1949 – Desember 1949{/size}"
    pause 1.8

    # --- Slide 10.1: Dari Tebing Baseh (Kabut: Tebal) ---
    scene bg tebing_subuh with fade
    show efek_kabut3 zorder 5 at kabut_geser(90.0)
    show efek_kabut2 zorder 6 at kabut_geser(60.0)
    show efek_kabut1 zorder 7 at kabut_geser(40.0)
    show screen bab10_caption("Slide 10.1 — Dari Tebing Baseh", "Januari 1949 — Lereng Gunung Slamet, Desa Baseh.")
    pause 1.5
    sumarno "Januari seribu sembilan ratus empat puluh sembilan. Dari tebing Baseh ini, Purwokerto masih terlihat seperti garis gelap di bawah kabut."
    sumarno "Sudah lebih dari satu setengah tahun kami menunggu di lereng ini. Tapi untuk pertama kalinya sejak api malam itu padam, kabut di lembah terasa mulai bergerak."

    # --- Slide 10.2: Agresi Militer II (Kabut: Tebal) ---
    scene bg kantor_mayer with dissolve
    show efek_kabut2 zorder 6 at kabut_geser(60.0)
    show efek_kabut1 zorder 7 at kabut_geser(40.0)
    show screen bab10_caption("Slide 10.2 — Agresi Militer II", "19 Desember 1948 — Belanda melancarkan Agresi Militer II, melanggar Perjanjian Renville, dan mengepung Yogyakarta.")
    "Sembilan belas Desember seribu sembilan ratus empat puluh delapan. Belanda melanggar Perjanjian Renville dan menyerbu ibu kota Republik di Yogyakarta."
    "Mereka mengira dengan menahan para pemimpin negara, perlawanan di daerah akan ikut mati. Yang terjadi justru sebaliknya."

    # --- Slide 10.3: Pasukan IMAM (Kabut: Tebal) ---
    scene cg imam with dissolve
    show efek_kabut2 zorder 6 at kabut_geser(60.0)
    show efek_kabut1 zorder 7 at kabut_geser(40.0)
    show screen bab10_caption("Slide 10.3 — Pasukan IMAM", "1948–1949, Purwokerto — Pasukan pelajar IMAM (Indonesia Merdeka atau Mati) pimpinan Soeprapto bergerak dalam gerilya Banyumas di bawah komando Kolonel Gatot Subroto.")
    "Sepanjang tahun seribu sembilan ratus empat puluh delapan hingga empat puluh sembilan. Di lereng Banyumas, para pelajar bersatu dalam pasukan IMAM—Indonesia Merdeka atau Mati."
    "Dipimpin Soeprapto, anak-anak muda ini bertempur di garis gerilya sekaligus mengawal Kolonel Gatot Subroto. Mereka bukan tentara bayaran, melainkan murid sekolah yang menolak menyerahkan kotanya."

    # --- Slide 10.4: Kota yang Tak Bisa Dikuasai (Kabut: Sedang) ---
    scene prop peta_karung with dissolve
    show efek_kabut3 zorder 5 at kabut_geser(90.0)
    show efek_kabut2 zorder 6 at kabut_geser(60.0)
    show screen bab10_caption("Slide 10.4 — Kota yang Tak Bisa Dikuasai", "Awal hingga Pertengahan 1949, Karesidenan Banyumas — Aksi sabotase jaringan komunikasi dan rel kereta membuat patroli Belanda kewalahan menguasai pedalaman.")
    "Memasuki tahun seribu sembilan ratus empat puluh sembilan. Setiap malam, kabel telepon diputus, rel kereta dipatahkan, dan pos penjagaan diganggu dari balik kabut."
    "Laporan militer Belanda di Banyumas mencatat frustrasi yang sama berulang kali. Mereka menguasai jalan raya di siang hari, tetapi kehilangan seluruh kota begitu matahari terbenam."

    # --- Slide 10.5: Serangan Umum 1 Maret (Kabut: Sedang) ---
    scene prop peta_soeprapto with dissolve
    show efek_kabut3 zorder 5 at kabut_geser(90.0)
    show efek_kabut2 zorder 6 at kabut_geser(60.0)
    show screen bab10_caption("Slide 10.5 — Serangan Umum 1 Maret", "1 Maret 1949, Yogyakarta — Serangan Umum enam jam membuktikan kepada dunia bahwa TNI dan Republik Indonesia masih berdiri.")
    "Satu Maret seribu sembilan ratus empat puluh sembilan. Pasukan Republik merebut kembali Yogyakarta selama enam jam di siang hari."
    "Serangan itu mengirim satu pesan jelas ke seluruh dunia. Republik Indonesia belum runtuh, dan tentaranya masih sanggup menyerang balik."

    # --- Slide 10.6: Tekanan dan Diplomasi (Kabut: Sedang) ---
    scene prop koran_nica with dissolve
    show efek_kabut3 zorder 5 at kabut_geser(90.0)
    show screen bab10_caption("Slide 10.6 — Tekanan dan Diplomasi", "7 Mei 1949, Jakarta — Tekanan Dewan Keamanan PBB dan Amerika Serikat mendorong penandatanganan Perjanjian Roem–Royen.")
    "Tujuh Mei seribu sembilan ratus empat puluh sembilan. Perlawanan di medan gerilya memaksa dunia internasional menekan pemerintah Belanda."
    "Lewat Perjanjian Roem–Royen, Belanda setuju menghentikan tembakan dan membebaskan pemimpin Republik. Perang tidak lagi hanya ditentukan oleh peluru, tetapi juga di meja perundingan."

    # --- Slide 10.7: Konferensi Meja Bundar (Kabut: Tipis) ---
    scene bg gedung_pemerintahan with dissolve
    show efek_kabut3 zorder 5 at kabut_geser(90.0)
    show screen bab10_caption("Slide 10.7 — Konferensi Meja Bundar", "23 Agustus – 2 November 1949, Den Haag — Delegasi Indonesia yang dipimpin Mohammad Hatta menyepakati pengakuan kedaulatan melalui Konferensi Meja Bundar.")
    "Dua puluh tiga Agustus hingga dua November seribu sembilan ratus empat puluh sembilan. Di Den Haag, delegasi Indonesia yang dipimpin Mohammad Hatta duduk sejajar di Konferensi Meja Bundar."
    "Setelah empat tahun perang dan pengungsian, Belanda akhirnya sepakat menyerahkan kedaulatan penuh. Harapan yang dulu dijaga di lereng gunung kini tinggal menunggu hari."

    # --- Slide 10.8: Kedaulatan (Kabut: Tipis) ---
    scene bg alun_alun_konvoi with dissolve
    show efek_kabut3 zorder 5 at kabut_geser(100.0)
    show screen bab10_caption("Slide 10.8 — Kedaulatan", "27 Desember 1949 — Penyerahan kedaulatan resmi ditandatangani di Amsterdam dan Jakarta; pasukan Belanda mulai ditarik mundur.")
    "Dua puluh tujuh Desember seribu sembilan ratus empat puluh sembilan. Kedaulatan Indonesia akhirnya diakui secara resmi."
    "Di seluruh Jawa, pasukan Belanda menurunkan bendera mereka dan bersiap meninggalkan pos-pos pendudukan. Bagi rakyat di pengungsian, penantian panjang itu akhirnya menemukan ujungnya."

    # --- Slide 10.9: Purwokerto Kembali (Kabut: Sangat tipis) ---
    scene bg tebing_senja with dissolve
    show screen bab10_caption("Slide 10.9 — Purwokerto Kembali", "Akhir Desember 1949, Purwokerto — Pasukan Belanda ditarik keluar; pemerintahan dan rakyat Republik kembali memasuki kota.")
    "Akhir Desember seribu sembilan ratus empat puluh sembilan. Truk-truk militer Belanda terakhir meninggalkan alun-alun Purwokerto."
    "Warga turun dari lereng Gunung Slamet, kembali ke jalan-jalan yang dulu mereka bakar dengan tangan sendiri. Kota itu hangus oleh perang, tetapi berdiri kembali sebagai milik bangsanya sendiri."

    # --- Slide 10.10: Kabut Terangkat (Kabut: Hilang 0%) ---
    scene bg tebing_subuh with dissolve
    show screen bab10_caption("Slide 10.10 — Kabut Terangkat", "Akhir Desember 1949 — Desa Baseh, Lereng Gunung Slamet.")
    pause 1.0
    sumarno "Akhir Desember seribu sembilan ratus empat puluh sembilan. Kabut di tebing Baseh akhirnya terangkat sepenuhnya."
    sumarno "Tidak ada lagi suara meriam di pukul lima pagi, dan tidak ada lagi jalan tikus yang harus kami tempuh dalam gelap. Waktunya pulang ke Purwokerto."
    pause 1.5

    hide screen bab10_caption
    $ _sprites_suppressed = False
    jump epilog
