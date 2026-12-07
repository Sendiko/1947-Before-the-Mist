# Bab 7: Kabut Menipis (Jembatan Babak 2 ke Babak 3)

# Hitungan aktivitas Bab 6 (total hingga 6 slot)
default count_telik_sandi = 0
default count_penyergapan = 0
default count_lindungi_keluarga = 0

# Stat tambahan untuk refleksi (skala 0..100 dihitung otomatis dari progres Bab 6)
default kewaspadaan = 0

# Konsekuensi Bab 7 untuk Babak 3
default bab7_consequence = None
default ibu_jamu_hilang = False
default pak_guru_hilang = False
default desa_lereng_hancur = False
default bab7_mayer_pos_hint = False

init python:
    def bab7_compute_stats():
        """Compute normalized 0..100 stats (semangat_juang, ikatan_keluarga, kewaspadaan)."""
        sj = min(100, semangat_juang * 25 + rampasan * 5)
        ik = min(100, ikatan_keluarga * 30 + babak2_total_keong() * 8)
        kw = min(100, kewaspadaan + intel * 8)
        return sj, ik, kw

    def bab7_most_activity(c_ts, c_gw, c_lk, sj, ik, kw):
        """Return 'balanced', 'telik_sandi', 'penyergapan', or 'lindungi_keluarga'."""
        if c_ts == c_gw == c_lk:
            return "balanced"
        candidates = [
            (c_ts, kw, "telik_sandi"),
            (c_gw, sj, "penyergapan"),
            (c_lk, ik, "lindungi_keluarga"),
        ]
        candidates.sort(key=lambda item: (item[0], item[1]), reverse=True)
        return candidates[0][2]

    def bab7_least_activity(c_ts, c_gw, c_lk, sj, ik, kw):
        """Return least chosen activity; tie-break by lowest related stat."""
        candidates = [
            (c_ts, kw, "telik_sandi"),
            (c_gw, sj, "penyergapan"),
            (c_lk, ik, "lindungi_keluarga"),
        ]
        # Lowest count first; if tied (including 2-2-2 balanced), lowest related stat wins.
        candidates.sort(key=lambda item: (item[0], item[1]))
        return candidates[0][2]

    def bab7_lowest_stat(sj, ik, kw):
        """Return key of the lowest stat among the three."""
        items = [
            (sj, "semangat_juang"),
            (ik, "ikatan_keluarga"),
            (kw, "kewaspadaan"),
        ]
        items.sort(key=lambda item: item[0])
        return items[0][1]


screen keong_train_panel(shell_count):
    ## Tampilan: kit minigame (lokomotif + gerbong cangkang keong)
    $ _cars = max(1, min(6, int(shell_count)))
    frame:
        style "mg_panel"
        xalign 0.5
        yalign 0.1
        vbox:
            spacing 10
            text "KERETA API CANGKANG KEONG ADIK" style "mg_label" xalign 0.5
            hbox:
                xalign 0.5
                spacing -6
                add "lokomotif" yalign 1.0
                for _i in range(_cars):
                    add ("gerbong_keong_%d" % (_i + 1)) yalign 1.0


screen refleksi_stat_panel(sj, ik, kw, show_hint=False):
    ## Tampilan: kit minigame (ikon stat)
    frame:
        style "mg_panel"
        xalign 0.96
        yalign 0.30
        xsize 400
        vbox:
            spacing 14
            xfill True
            text "Refleksi Diri" style "mg_judul" size 32 xalign 0.5

            for _ikon, _nama, _nilai, _warna in [("stat_semangat", "Semangat Juang", sj, "#eaa08e"), ("stat_keluarga", "Ikatan Keluarga", ik, "#a9bccb"), ("stat_kewaspadaan", "Kewaspadaan", kw, "#c6d4b0")]:
                hbox:
                    spacing 14
                    add _ikon yalign 0.5 zoom 0.8
                    vbox:
                        yalign 0.5
                        spacing 4
                        text _nama style "mg_isi" size 22 color _warna
                        bar value _nilai range 100 style "mg_bar" xsize 250

            if show_hint:
                text "Masih ada waktu" style "mg_isi" size 20 italic True xalign 0.5 color "#d9d0c2"


# ==============================================================================
# BAB 7: KABUT MENIPIS
# ==============================================================================

label kabut_menipis:
    $ _b7_ts = activity_play_count.get("telik_sandi", count_telik_sandi)
    $ _b7_gw = activity_play_count.get("penyergapan", count_penyergapan)
    $ _b7_lk = activity_play_count.get("lindungi_keluarga", count_lindungi_keluarga)
    $ cangkang_keong = babak2_total_keong()
    $ _b7_sj, _b7_ik, _b7_kw = bab7_compute_stats()
    $ _b7_most = bab7_most_activity(_b7_ts, _b7_gw, _b7_lk, _b7_sj, _b7_ik, _b7_kw)
    $ _b7_least = bab7_least_activity(_b7_ts, _b7_gw, _b7_lk, _b7_sj, _b7_ik, _b7_kw)
    $ _b7_low_stat = bab7_lowest_stat(_b7_sj, _b7_ik, _b7_kw)

    $ kostum_sumarno = "dasar"
    call kartu_layar("kartu bab7")

    # --- Scene 01 INT. Markas, Bekas Penggilingan Padi - Malam ---
    scene bg markas_malam with fade
    show figuran kelompok_laskar
    "{i}(Peta karung dari Bab 5 terbentang. Tiga titik arang menyala bergantian. Kabut di atas peta tampak lebih tipis dari terakhir kali.){/i}"
    "Tiga pekan telah lewat sejak malam pertama di penggilingan ini. Lampu minyak masih berselubung kain hitam, tapi lingkaran orang di sekeliling peta kini lebih besar, dan wajah-wajahnya lebih keras."
    "Komandan Laskar menyentuh peta dengan ujung rantingnya. Tiga titik arang kini dikelilingi coretan yang tak ada di malam pertama."
    komandan_laskar "Dulu kita bilang butuh mata, taring, dan rumah. Lihat peta ini, Marno. Itu semua sudah ada, walau tidak sama besar."

    if _b7_most == "telik_sandi":
        komandan_laskar "Kamu banyak menjadi telinga. Kita tahu jam jaga mereka, jalur konvoi mereka, bahkan kebiasaan Willem minum kopi. Belanda mengira kota ini kosong. Padahal kota ini mendengarkan mereka."
    elif _b7_most == "penyergapan":
        komandan_laskar "Kamu banyak menjadi taring. Gudang kita penuh, dan gudang mereka kosong. Tiap gerbong yang hilang adalah satu pos yang kelaparan peluru."
    elif _b7_most == "lindungi_keluarga":
        komandan_laskar "Kamu banyak pulang ke lereng, dan jangan minta maaf untuk itu. Baseh masih berdiri, dan pejuang yang tahu keluarganya hidup bertarung dengan kepala yang lebih tenang."
    else:
        komandan_laskar "Ketiganya menyala sama terang. Jarang ada yang bisa begitu. Kebanyakan orang memilih satu dan melupakan dua lainnya."

    "Paman, yang bersandar di dekat pintu, hanya mendengus pelan."
    paman "Anak ini baru tiga pekan jadi prajurit, Komandan. Jangan dipuji dulu, nanti kepalanya besar."
    komandan_laskar "Aku tidak memuji. Aku menghitung."
    "Komandan menatap Sumarno lama."
    komandan_laskar "Tapi menghitung saja tidak cukup. Ada sesuatu yang tidak kita hitung. Malam ini sebuah kabar sampai ke meja ini."

    # --- Scene 02 INT. Markas - Menjelang Subuh (Harga) ---
    scene bg markas_subuh with dissolve
    "{i}(Peta meredup. Satu titik arang padam.){/i}"

    if _b7_least == "telik_sandi":
        $ bab7_consequence = "ibu_jamu"
        $ ibu_jamu_hilang = True
        scene cg bakul_jamu with dissolve
        "Seorang laskar menerobos masuk lewat pintu belakang, bajunya basah oleh embun dan keringat. Ia meletakkan sesuatu di atas peta: sebuah bakul anyaman, kosong. Tutupnya hilang."
        pasukan_laskar "Ditemukan di depan pos pasar, Komandan. Botol-botolnya pecah. Ibu Jamu tidak ada."
        "Sumarno merasa lantai bergeser di bawah kakinya."
        sumarno kaget "Dia... dia duduk terlalu dekat meja jaga. Kolonel Mayer sudah lama memperhatikan itu."
        komandan_laskar "Kita tahu, Marno. Hanya saja kabar itu sampai terlambat."
        sumarno sedih "(Pelan) Kalau saja Marno lebih sering mendengar. Kalau saja Marno yang menyampaikannya lebih dulu..."
        komandan_laskar "Dia tahu risikonya. Setiap orang di ruangan ini tahu risikonya."
        "Komandan mengangkat bakul kosong itu dan meletakkannya di sudut, seperti meletakkan sesuatu yang suci."
        komandan_laskar "Tapi telinga terbaik kita sudah hilang. Mulai sekarang kita tuli separuh, dan hanya kamu yang bisa belajar mendengar lagi."

    elif _b7_least == "penyergapan":
        $ bab7_consequence = "pak_guru"
        $ pak_guru_hilang = True
        "Mantri Karto tiba di markas pada dini hari. Jubah putihnya yang kotor oleh lumpur kini lebih mirip jubah orang berkabung."
        mantri_karto "Rombongan pengungsi dari sebelah utara disergap di tikungan jalur tikus. Dua orang tertinggal. Satu di antaranya Pak Guru."
        "Sumarno berdiri terlalu cepat, kursinya terguling."
        sumarno kaget "Pak Guru? Yang rumahnya berpagar kayu?"
        mantri_karto "Mereka tidak punya senjata untuk melawan, Nak. Rombongan itu hanya membawa tongkat dan buntelan. Kalau saja ada satu dua senapan..."
        "Sumarno teringat lembar daftar di meja Sersan Willem. Nama itu bukan sekadar nama. Itu orang yang mengajarinya membaca, dan juga membaca bahasa para penjajah."
        sumarno "(Batin) Pelajaran yang kukira sia-sia. Pelajaran itu yang membuatku bisa menguping Willem. Dan Pak Guru sendiri tidak bisa diselamatkan."
        komandan_laskar "Kita tidak pernah menjanjikan semua orang pulang, Marno. Tapi kita bisa memilih siapa yang kita bekali untuk pulang."

    else:
        $ bab7_consequence = "desa_dibom"
        $ desa_lereng_hancur = True
        "Dari tepi hutan, asap tebal naik dari tiga arah. Bukan dari kota. Dari lereng."
        "Paman tiba di markas dengan napas memburu, tangannya menghitam."
        paman "Karangnangka. Dawuhan Wetan. Dua-duanya sudah rata. Urutan di meja Mayer... mereka menepati daftar itu."
        "Sumarno merasakan dingin merambat dari tengkuk."
        sumarno kaget "Baseh?"
        paman "Baseh selamat, No. Kali ini. Tapi Pak Lurah sendiri yang menggendong anak-anak turun ke parit. Lima puluh orang kehilangan rumah dalam satu pagi."
        sumarno sedih "Marno... tidak ada di sana."
        paman "Memang tidak. Tapi kamu juga tidak bisa ada di mana-mana."
        "Pak Lurah masuk, debu menempel di janggutnya. Ia menatap Sumarno tanpa kemarahan, hanya kelelahan yang dalam."
        pak_lurah "Yang hidup butuh tempat tinggal, Nak. Jangan lupakan lereng ini."

    # --- Scene 03 EXT. Posko Evakuasi, Desa Baseh - Pagi ---
    scene bg baseh_tenda with dissolve
    "Kabut pagi merayap pelan di antara tenda terpal. Sumarno tiba dengan langkah yang lebih lambat dari biasanya, satu tangan menutupi saku dada."
    "Adik duduk di depan tenda, menyusun sesuatu di atas tanah. Ia menoleh. Matanya melebar, lalu ia berlari."
    adik "Kakak pulang!"
    "Sumarno berjongkok, menangkap tubuh kecil itu dengan kedua tangan. Dari saku dadanya, ia mengeluarkan satu cangkang keong yang telah lama menemaninya."
    sumarno "Kakak balikin, Dik. Gerbong batubaranya sehat. Tidak lecet."
    "Adik menerima cangkang itu dan menatapnya serius, seperti memeriksa barang dagangan."
    adik "Tidak lecet. Bagus."

    # CG kereta keong: panjang kereta mengikuti jumlah cangkang yang dikumpulkan
    $ renpy.scene()
    $ renpy.show(cg_kereta_keong(cangkang_keong))
    with dissolve
    show screen keong_train_panel(cangkang_keong)

    if cangkang_keong <= 1:
        "Sumarno hanya punya sedikit yang bisa ia berikan. Kereta Adik di tanah hanya dua gerbong, pendek dan hampir tidak bisa disebut kereta."
        adik sedih "(Menatap kereta pendeknya) Kakak, kok cuma sedikit?"
        sumarno "(Pelan) Kakak sibuk, Dik. Maaf. Kakak janji bawa lebih banyak."
        adik "(Mengangguk, lalu tersenyum kecil) Kereta pendek juga kereta kok, Kak."
    elif cangkang_keong <= 3:
        "Adik menyusun cangkang-cangkang itu berjajar. Keretanya cukup panjang untuk bisa \"berjalan\", meski belum sampai ujung tikar."
        adik "Nah, sudah bisa jalan. Tut tut!"
        sumarno "(Tersenyum) Masih bisa lebih panjang, Dik."
    elif cangkang_keong <= 5:
        "Kereta itu memanjang melewati tikar, adik berlari mengelilinginya dengan tangan terentang."
        adik "Kereta panjang! Kakak, ini lokomotifnya Kakak!"
    else:
        "Begitu melihat Sumarno membuka telapak tangannya, Adik berhenti bernapas."
        "Sumarno membuka kain kecil berisi enam cangkang keong dengan berbagai bentuk dan warna. Ia memungutnya satu demi satu dari jalan-jalan kota, parit, dan rel."
        adik kaget "(Berbisik) Banyaaak sekali..."
        "Kereta yang dibangun Adik hari itu memanjang dari ujung tikar sampai mendekati akar pohon mangga. Ibu, yang berdiri di dekat tungku, diam-diam menyeka sudut matanya."
        ibu merona "(Pelan) Panjangnya sampai pohon itu, Dik."
        adik "(Berbinar) Sampai stasiun! Kakak, sampai stasiun!"

    hide screen keong_train_panel

    # --- Scene 04 EXT. Tebing Kecil, Belakang Posko - Senja (Refleksi) ---
    scene bg tebing_senja with dissolve
    $ _all_low = (_b7_sj < 50 and _b7_ik < 50 and _b7_kw < 50)
    show screen refleksi_stat_panel(_b7_sj, _b7_ik, _b7_kw, _all_low)

    "Senja turun. Dari tebing kecil di belakang posko, Purwokerto kembali terlihat di kejauhan, tanpa nyala api kali ini, hanya garis gelap yang menunggu."
    "Sumarno duduk sendirian, cangkang-cangkang kecil yang tersisa berderak di sakunya."
    sumarno "(Batin) Tiga pekan. Terlalu cepat berlalu, tapi malam-malamnya terlalu panjang."

    if _b7_low_stat == "semangat_juang":
        sumarno "(Batin) Aku lebih banyak menghindar daripada melawan. Apa gunanya bersembunyi kalau kota ini tak pernah kita rebut kembali?"
    elif _b7_low_stat == "ikatan_keluarga":
        sumarno "(Batin) Aku sudah lama tak duduk di dekat Ibu dan Adik. Kalau perang ini selesai tanpa mereka, buat apa juga?"
    else:
        sumarno "(Batin) Ada hal yang lolos dari mataku. Orang-orang yang kutolong, orang-orang yang tidak sempat kutolong. Aku masih buta pada banyak hal."

    if _all_low:
        "Sumarno menatap telapak tangannya lama. Tidak ada jelaga, tidak ada darah. Tapi rasanya ada sesuatu yang berat melekat di sana."
        sumarno "(Batin, pelan) Apa aku sungguh membantu? Atau aku hanya sibuk supaya tidak merasa takut?"
        "Kabut turun lebih awal malam itu."
        sumarno "(Batin) Kalau aku terus seperti ini, apa yang tersisa untuk dikembalikan saat Purwokerto pulang?"

    if _b7_sj > 80 or _b7_ik > 80 or _b7_kw > 80:
        sumarno "(Batin) Aku mulai merasa tangan ini cukup kuat. Tinggal memastikan aku tidak lupa untuk apa."

    hide screen refleksi_stat_panel

    "Paman muncul dari belakang, duduk di sebelahnya tanpa suara. Beberapa menit mereka diam bersama."
    paman "Perang itu panjang, No. Kamu tidak harus menang semuanya sekarang. Tapi tiap malam kamu harus tahu kenapa kamu melakukannya."
    sumarno "Marno tahu, Paman."
    paman "Bagus. Karena sebentar lagi, kamu tidak akan melakukannya sendirian."

    # --- Scene 05 INT. Markas Baru, Rumah Tua di Pinggir Kota - Malam, Januari 1948 ---
    scene bg markas_imam with fade
    show kartu tanggal_januari_1948 with dissolve
    pause 2.0
    hide kartu with dissolve
    "{i}Januari 1948. Perjanjian Renville ditandatangani. Garis demarkasi memotong Banyumas, dan Purwokerto tetap di tangan Belanda.{/i}"
    "Markas berpindah dari penggilingan ke sebuah rumah tua yang hampir tertutup rimbun pisang. Di dalamnya, belasan remaja duduk bersila di lantai. Beberapa masih mengenakan seragam sekolah yang pudar, lengkap dengan lencana yang sudah hampir lepas."
    scene cg imam with dissolve
    "Seorang pemuda bertubuh tegap berdiri di depan peta, tidak lebih tua dari dua puluh."
    soeprapto "Nama kami IMAM. Indonesia Merdeka atau Mati."
    "Sumarno memandang wajah-wajah itu. Terlalu muda, terlalu bersih, terlalu mirip dirinya beberapa bulan lalu."
    komandan_laskar "Marno, ini Soeprapto. Pemimpin pasukan pelajar. Mereka sudah bekerja bersama TNI di lereng, dan sekarang mereka butuh anak yang tahu kota."
    soeprapto "Kudengar kamu yang membaca rencana jaga Belanda di pasar. Mengerti bahasa mereka?"
    sumarno "Sedikit. Dari sekolah."
    soeprapto "Sedikit itu lebih dari kami semua."
    "Soeprapto tersenyum, lalu menatap Komandan."
    soeprapto "Aku butuh orang yang bisa mendengar, orang yang bisa menyergap, dan orang yang mau tetap ingat keluarganya. Katanya satu anak ini bisa ketiganya."
    sumarno "(Batin) Mata, taring, rumah. Tiga pekerjaan yang pernah kulakukan sendirian, kini dititipkan ke belasan orang."
    komandan_laskar "Berapa umurmu sekarang, Marno?"
    sumarno "(Tersenyum kecil) Sembilan belas, Komandan. Kali ini sungguhan."
    komandan_laskar "Aku tahu. Kebohongan yang bagus pada akhirnya jadi kenyataan."

    if chapter_2_route == "with_laskar":
        "Komandan mengangkat alis, setengah tersenyum."
    else:
        "Komandan hanya mengangguk, seperti orang yang lama menunggu sebuah janji ditepati."

    "Soeprapto membentangkan peta yang lebih besar dari peta karung. Di atasnya, selain tiga titik lama, ada garis baru: kabel telepon, rel, gudang."
    soeprapto "Dinamit dan dokumen dari depo itu, kami pakai. Kabel di jalan lingkar, kami potong. Dan kalau suatu hari Belanda melanggar perjanjian ini..."
    paman "(Dari pojok ruangan) Mereka akan melanggarnya."
    soeprapto "...kita sudah siap."
    "Sumarno menggenggam cangkang keong di sakunya."

    # --- Scene 06 EXT. Alun-alun Purwokerto, Kantor Belanda - Subuh, 19 Desember 1948 ---
    scene bg kantor_mayer with fade
    show kartu tanggal_desember_1948 with dissolve
    pause 2.0
    hide kartu with dissolve
    "{i}Desember 1948. Hampir satu tahun setelah Renville.{/i}"
    "Sebuah radio berderak di atas meja peta Kolonel Mayer. Suara penyiar menggema di antara dinding gosong yang telah ditambal seng."
    suara_radio "...pasukan Belanda telah memulai aksi polisionil terhadap Republik Indonesia. Yogyakarta, ibu kota Republik, sedang dikepung..."
    "Mayer mematikan radio dengan satu sentuhan. Ia berdiri lama menghadap jendela."
    letnan_de_vries "Perjanjian Renville batal, Kolonel."
    kolonel_mayer "(Dingin) Perjanjian itu hanya kertas yang ditulis orang-orang yang tidak pernah menginjak abu kota ini."
    "Ia menoleh ke peta di meja. Tiga lingkaran merah mengelilingi sebuah titik kecil di pinggir kota, bekas penggilingan padi."
    kolonel_mayer "Orang-orang yang membakar kota ini tidak pernah benar-benar pergi. Mereka hanya berhenti terlihat."
    letnan_de_vries "Kita perketat jaga, Kolonel?"
    kolonel_mayer "Perketat. Tapi jangan tembak. Tikus yang hidup bisa ditanyai."

    if babak2_has_intel("Belanda mencurigai ada jaringan di dalam kota") or telik_sandi_got_jaringan_intel:
        $ bab7_mayer_pos_hint = True
        kolonel_mayer "Gandakan penjagaan di pos pasar dan jalan lingkar. Jaringan mereka bergerak di antara dua tempat itu."

    # --- Scene 07 EXT. Tebing Kecil, Belakang Posko - Subuh ---
    scene bg baseh_tenda_subuh with dissolve
    show efek_kabut3 at kabut_geser(90.0)
    "Sumarno terbangun oleh suara langkah. Paman berdiri di pintu tenda dengan napas berat, di tangannya sebuah radio kecil yang baterainya hampir habis."
    paman "Yogya dikepung, No. Belanda menyerang lagi."
    "Sumarno bangun perlahan. Di luar tenda, kabut sudah mulai menipis. Bukan menghilang, hanya lebih tipis dari biasanya, seperti tirai yang sebentar lagi diangkat."
    ibu "(Dari belakang, tenang) Kamu akan pergi."
    sumarno "Bukan pergi, Bu. Marno akan pulang."
    scene cg penutup with dissolve
    "Ibu menyentuh pipinya."
    ibu "Janji yang bisa ditepati saja, No."
    "Adik, setengah tertidur, memeluk cangkang-cangkangnya."
    adik "Kakak... kereta apinya mau sampai stasiun, ya?"
    sumarno sedih "(Berjongkok, menahan tangis) Sebentar lagi, Dik. Sebentar lagi."
    scene bg tebing_subuh with dissolve
    "Sumarno menatap Purwokerto di kejauhan. Garis kota yang gelap itu tampak lebih jelas dari biasanya."

    call kartu_layar("kartu babak3", 3.0)
    scene black with fade

    return
