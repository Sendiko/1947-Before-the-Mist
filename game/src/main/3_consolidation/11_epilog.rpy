# Bab 11: Epilog (Babak 3, bab penutup — Akhir Desember 1949)

# ==============================================================================
# BAB 11: EPILOG
# ==============================================================================

label epilog:
    $ babak3_ensure_stats()
    $ _shells = babak2_total_keong()
    $ _epilog_ending = "standard"
    $ set_sumarno_kostum("dasar")
    $ _sprites_suppressed = False

    scene kartu bab11 with fade
    pause 1.8

    # --- Scene 11.1 EXT. Jalan Raya Menuju Purwokerto - Pagi ---
    scene bg jalan_pulang with fade
    "Untuk pertama kalinya sejak Juli 1947, langit di atas Purwokerto bersih tanpa kabut dan tanpa asap hitam."
    "Jalan raya dari arah Baseh menuju kota ramai oleh langkah kaki. Puluhan keluarga pengungsi berjalan turun sambil memikul buntelan kain, peti kayu, dan alat dapur yang sempat mereka selamatkan dua tahun lalu."
    "Sumarno berjalan di sisi Paman yang menuntun sepeda ontel tuanya, sementara Ibu menggandeng tangan Adik di sebelah mereka."

    adik "Kak... langitnya bersih sekali. Tidak ada asap lagi."
    sumarno "Iya, Dik. Sudah selesai."

    # Cameo 1 — Callback Pilihan 1 Bab 2 (chapter_2_route)
    scene bg gedung_perancah with dissolve
    "Mereka melewati persimpangan menuju pusat kota. Di depan mereka berdiri rangka bangunan Stasiun dan Gedung Pemerintahan yang dinding batanya masih menyisakan bekas jelaga hitam, kini dikelilingi perancah bambu dan warga yang bergotong royong membersihkan puing."

    if getattr(store, "chapter_2_route", "with_uncle") == "with_laskar":
        "Sumarno berhenti sejenak, menatap dinding batu yang dulu ia sulut dengan tangannya sendiri."
        sumarno "Dulu aku membakarnya supaya mereka tidak bisa tinggal. Sekarang waktunya kita bangun lagi."
        paman "Dan kali ini, apinya cuma di tungku dapur."
    else:
        "Sumarno memandang perancah bambu yang mulai tegak di atas puing-puing itu."
        paman "Kamu ingat ucapan Paman malam itu, No? Rumah dan bangunan bisa dibangun lagi. Yang penting orang-orangnya pulang dengan utuh."
        sumarno "Iya, Paman."

    # Cameo 2 — Callback Sandera Bab 7 & Bab 9 (hostage)
    "Tak jauh dari mulut pasar yang mulai kembali ramai oleh suara pedagang, seseorang memanggil nama Sumarno dari pinggir jalan."

    if hostage == "Ibu Jamu":
        "Ibu Jamu berdiri di dekat lapak bambu baru dengan bakul jamu yang sudah terisi botol-botol kaca bening."
        ibu_jamu "Marno! Akhirnya kamu turun juga dari gunung. Sini, Ibu buatkan beras kencur gratis buat yang baru pulang."
        sumarno "Ibu sudah buka lagi? Sehat-sehat saja, Bu?"
        ibu_jamu "Berkat kamu nekat masuk ke sarang macan malam itu, Nak. Kota ini butuh jamu biar cepat pulih."
    elif hostage == "Pak Guru":
        "Pak Guru berjalan pelan sambil menenteng tas kulit lusuh berisi buku tulis, kacamatanya sudah diganti dengan bingkai kawat sederhana."
        pak_guru "Sumarno! Sekolah rakyat di dekat alun-alun dibuka lagi minggu depan. Kalau kamu belum bosan belajar, mampirlah."
        sumarno "Pasti, Pak. Terima kasih sudah membantu kami keluar malam itu."
        pak_guru "Murid yang baik selalu tahu jalan pulang, No."
    else:
        "Pak Lurah tampak sedang mengatur pembagian kayu bangunan bersama beberapa warga Karangnangka dan Dawuhan Wetan di tepi jalan."
        pak_lurah "No! Paman! Warga Karangnangka sudah mulai mendirikan tiang rumah lagi pagi ini!"
        paman "Bagus, Pak Lurah! Sebentar lagi giliran Baseh yang turun gunung!"
        pak_lurah "Lereng gunung tidak akan lupa siapa yang menjaganya, Nak."

    # Cameo 3 — Callback Metode Penyelamatan Bab 9 (imam_wounded_in_rescue)
    "Di dekat sudut jalan menuju alun-alun, beberapa pemuda berseragam sekolah pudar dengan ban lengan merah putih sedang membantu mengatur barisan pedati. Soeprapto menoleh dan mengangkat tangan begitu melihat Sumarno."

    if imam_wounded_in_rescue:
        "Di samping Soeprapto berdiri Tarjo, lengan kanannya masih digendong kain putih bersih, namun senyumnya lebar."
        tarjo "Hei, No! Lihat, bahuku sudah hampir pulih! Kata dokter, bulan depan sudah bisa angkat karung beras lagi!"
        sumarno "Syukurlah, Jo. Aku kira lukamu masih berat."
        soeprapto "Anak-anak IMAM tidak gampang tumbang, Marno. Sekarang tugas kita bukan lagi memutus kabel, tapi menyambung hidup kota ini."
    else:
        "Soeprapto melangkah mendekat bersama Tarjo yang memanggul papan kayu di pundaknya."
        soeprapto "Akhirnya kita bisa berjalan di jalan besar tanpa harus sembunyi di parit, Marno."
        tarjo "Tidak ada lagi lembur tengah malam di jalur tikus, No!"
        sumarno "Kalian jaga baik-baik kota ini, Prap."

    # Cameo 4 — Callback Interogasi Bab 9 (interrogation_main)
    "Rombongan kecil Sumarno berhenti di tepi Alun-alun Purwokerto. Di seberang lapangan rumput yang luas, Gedung Pemerintahan berdiri sunyi. Tidak ada lagi bendera asing di tiang depannya."

    if interrogation_main == "Menyesatkan":
        sumarno "(Batin) Kolonel Mayer pergi dengan kepala penuh peta palsu dan nama-nama yang tidak pernah ada. Ia mengira ia memegang semua kuncinya, padahal pintu keluarnya selalu ada di tangan kami."
    elif interrogation_main == "Bertahan":
        sumarno "(Batin) Ia pernah bilang tikus yang hidup bisa ditanyai. Pada akhirnya, ia pulang menyeberangi lautan tanpa pernah mendapatkan satu pun jawaban yang ia cari."
    else:
        sumarno "(Batin) Ia mencoba menakut-nakutiku dengan meriam dan ancaman. Ia tidak pernah mengerti bahwa justru demi merekalah aku tidak pernah goyah."

    # --- Scene 11.2 EXT. Alun-alun & Halaman Rumah Lama - Siang (Core Ending) ---
    if stat_semangat_juang > 80 and stat_ikatan_keluarga > 80 and stat_kewaspadaan > 80:
        # Cabang 11.2A: FIERY ENDING
        $ _epilog_ending = "fiery"
        scene bg alun_alun_merdeka with fade
        "Siang hari memuncak di atas Alun-alun Purwokerto. Di tengah lapangan, warga berkumpul menyaksikan Sang Saka Merah Putih berkibar penuh tertiup angin Gunung Slamet tanpa satu pun bayangan penjajah tersisa."
        "Sumarno berdiri tegak di barisan depan bersama Paman, Ibu, dan Adik."
        paman "Dulu di lereng gunung, Paman bilang kota ini tidak akan kembali dengan tangan yang diam saja. Kamu membuktikannya, No."
        ibu "Kamu menjaga kota ini, dan kamu tetap pulang ke pelukan Ibu. Tidak ada yang lebih membanggakan dari itu."
        sumarno "(Batin) Dua tahun lalu kami meninggalkan Purwokerto dalam lautan api dan kabut. Hari ini kami berdiri kembali di tanah ini dengan kepala tegak. Selama napas ini masih ada, tidak akan ada lagi yang bisa merampas rumah kami."

    elif stat_semangat_juang < 50 and stat_ikatan_keluarga < 50 and stat_kewaspadaan < 50:
        # Cabang 11.2B: BAD ENDING
        $ _epilog_ending = "bad"
        scene bg halaman_rumah_lama with fade
        "Mereka tiba di depan halaman rumah lama mereka di pinggir kota. Pagar kayunya roboh, atap dapurnya bocor tertimpa dahan patah, dan ilalang tumbuh tinggi di antara bekas pecahan genteng."
        "Warga di sekitar jalan tampak bersorak menyambut kemerdekaan, namun Sumarno hanya berdiri mematung di depan pagar yang miring itu."
        paman "Kita mulai dari nol lagi, No. Yang penting perang sudah selesai."
        sumarno "Selesai... tapi berapa banyak yang tidak sempat pulang bersama kita, Paman? Berapa kali aku terlambat memberi tanda, berapa kali aku ragu di dalam gelap?"
        ibu "Jangan menyalahkan dirimu sendiri, Nak. Perang ini terlalu besar untuk dipikul satu anak muda."
        sumarno "(Batin) Purwokerto sudah merdeka. Seharusnya aku senang. Tapi setiap kali melihat puing-puing ini, yang kuingat hanyalah betapa sedikit yang mampu kulakukan untuk menyelamatkan kota dan orang-orang di sekitarku."

    else:
        # Cabang 11.2C: STANDARD ENDING
        $ _epilog_ending = "standard"
        scene bg halaman_rumah_lama with fade
        "Mereka melangkah masuk ke halaman rumah lama mereka. Dindingnya penuh bekas lumut dan goresan peluru nyasar, dan kebun singkong di samping rumah sudah berubah menjadi semak belukar."
        "Ibu meletakkan buntelan kainnya di atas bangku kayu yang masih utuh, lalu menarik napas panjang sambil memandang sekeliling."
        ibu "Atapnya masih ada. Dapur di belakang juga masih bisa dipakai kalau dibersihkan sore ini."
        paman "Kalau begitu jangan cuma berdiri, No! Ambil sapu lidi di gudang, sebelum matahari keburu tinggi!"
        sumarno "Siap, Paman."
        sumarno "(Batin) Kami bukan pahlawan besar yang namanya ditulis di buku sejarah. Kami hanya warga biasa yang menolak menyerah sampai kabut itu benar-benar pergi. Dan itu sudah cukup."

    # --- Scene 11.3 EXT. Halaman Rumah Lama, Bawah Pohon Mangga - Sore (Emotional Add-on) ---
    # Musik penutup diputar sekali sampai layar TAMAT
    $ musik("bgm_penutup_01", loop=False)
    if _shells >= 6:
        scene bg pohon_mangga_sore with fade
        "Cahaya sore keemasan jatuh miring di halaman rumah lama, menyinari pohon mangga besar di sudut pekarangan yang daunnya masih rimbun seperti dua tahun lalu."
        "Sementara Ibu dan Paman membereskan bagian dalam rumah, Adik berjongkok di atas tanah berpasir di bawah pohon mangga dan membuka bungkusan kain kecilnya."
        "Satu per satu, enam cangkang keong diletakkan berjajar memanjang di atas tanah—mulai dari cangkang kecil berwarna pucat hingga cangkang gelap paling depan."
        adik "Satu, dua, tiga, empat, lima, enam. Semuanya lengkap, Kak. Tidak ada satu pun yang hilang di gunung."

        if _epilog_ending == "bad":
            "Sumarno menatap barisan kecil itu. Rasa sesak di dadanya perlahan melonggar; mungkin ia merasa gagal menyelamatkan banyak hal di luar sana, tetapi janji kecil yang satu ini benar-benar ia tepati."

        scene cg kereta_keong_6 with dissolve
        "Adik mendorong cangkang paling belakang perlahan-lahan hingga seluruh barisan bergerak maju menyentuh akar pohon mangga."
        adik "Tut... tut... Kereta apinya sudah sampai stasiun terakhir, Kak. Tidak perlu lari lagi."
        sumarno "Iya, Dik. Kereta apinya sudah pulang."
        ibu "Kamu menepati janjimu, No. Semuanya."

        $ renpy.scene()
        $ renpy.show("cg keong_mangga")
        with dissolve
        window hide
        pause 3.0
        window auto
        "Di bawah pohon mangga, barisan enam cangkang keong milik Adik terbentang rapi di atas tanah yang hangat, sementara Sumarno, Ibu, Adik, dan Paman memandang Kota Purwokerto yang kembali hidup."
    else:
        scene cg memandang_kota with dissolve
        "Sumarno berdiri di halaman depan rumah mereka yang terang benderang oleh cahaya sore, memandang atap-atap Kota Purwokerto yang mulai dibangun kembali di bawah langit bersih tanpa kabut."

    scene black with fade
    centered "{size=48}{b}TAMAT{/b}{/size}\n{size=26}1947: Before The Mist{/size}"
    pause 3.0

    return
