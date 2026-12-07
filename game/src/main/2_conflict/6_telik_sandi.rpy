# Bab 6: Telik Sandi (Narasi, Dialog, dan Mekanik Gameplay)

default intel = 0
default telik_sandi_ibu_jamu_warned = False
default telik_sandi_got_kabel_intel = False
default telik_sandi_got_artileri_intel = False
default telik_sandi_got_jaringan_intel = False
default ts_warnings = 0
default ts_progress = 0.0
default ts_logistics_done = False
default ts_day_intel = 0
default ts_got_gang_intel = False
default ts_infiltration_failed = False

init python:
    try:
        import pygame_sdl2 as _pg
    except ImportError:
        import pygame as _pg

    class AntarLogistikState:
        """Minimal state machine for the Antar Logistik stealth minigame."""

        def __init__(self, guard_name, target_points, difficulty="mudah", startts_progress=0.0, warnings=0):
            self.guard_name = guard_name
            self.target_points = float(target_points)
            self.target_int = int(target_points)
            self.progress = float(startts_progress)
            self.progress_int = int(startts_progress)
            self.warnings = warnings
            self.is_moving = False
            self.result = None

            # Difficulty tuning: (away_min, away_max, warn_time, look_min, look_max, move_speed)
            presets = {
                "mudah":  (2.4, 3.8, 0.80, 1.8, 2.5, 0.50),
                "sedang": (1.6, 2.8, 0.55, 1.6, 2.3, 0.58),
                "sulit":  (1.0, 2.2, 0.40, 1.4, 2.2, 0.65),
            }
            (
                self.away_min,
                self.away_max,
                self.warn_time,
                self.look_min,
                self.look_max,
                self.move_speed,
            ) = presets.get(difficulty, presets["mudah"])

            # Always start with guard facing away so the player isn't caught immediately on resume.
            self.guard_state = "away"
            self.state_timer = max(1.8, renpy.random.uniform(self.away_min, self.away_max))

        def tick(self, dt):
            if self.result is not None:
                return self.result

            keys = _pg.key.get_pressed()
            self.is_moving = bool(keys[_pg.K_SPACE])

            # Advance guard state timer
            self.state_timer -= dt
            if self.state_timer <= 0.0:
                if self.guard_state == "away":
                    self.guard_state = "turning"
                    self.state_timer = self.warn_time
                elif self.guard_state == "turning":
                    self.guard_state = "looking"
                    self.state_timer = renpy.random.uniform(self.look_min, self.look_max)
                else:
                    self.guard_state = "away"
                    self.state_timer = renpy.random.uniform(self.away_min, self.away_max)

            # Check movement and detection
            if self.is_moving:
                if self.guard_state == "looking":
                    self.result = "caught"
                    return self.result
                self.progress = min(self.target_points, self.progress + self.move_speed * dt)
                self.progress_int = int(self.progress)
                if self.progress >= self.target_points:
                    self.result = "success"
                    return self.result

            return None

    def antar_logistik_tick(state, dt=0.05):
        res = state.tick(dt)
        if res is not None:
            renpy.end_interaction(res)
        else:
            renpy.restart_interaction()


screen antar_logistik_minigame(state):
    modal True

    # Prevent Space from activating UI buttons or advancing dialogue
    key "K_SPACE" action NullAction()

    timer 0.05 repeat True action Function(antar_logistik_tick, state, 0.05)

    ## Tampilan: kit minigame (src/images/minigame_ui.rpy)
    $ _penjaga = {"away": "penjaga_membelakangi", "turning": "penjaga_menoleh"}.get(state.guard_state, "penjaga_melihat")
    $ _langkah = 800.0 / max(1, state.target_int)

    frame:
        style "mg_panel"
        xalign 0.5
        yalign 0.55
        xsize 1240

        vbox:
            spacing 18
            xfill True

            hbox:
                xfill True
                vbox:
                    text "TELIK SANDI  ·  ANTAR LOGISTIK" style "mg_label"
                    text "Melewati [state.guard_name]" style "mg_judul"
                add ("peringatan_%d" % min(2, state.warnings)) xalign 1.0 yalign 0.5

            hbox:
                spacing 30
                if state.guard_state == "away":
                    add _penjaga yalign 0.5
                else:
                    add _penjaga yalign 0.5 at mg_kedip
                vbox:
                    yalign 0.5
                    spacing 14
                    if state.guard_state == "away":
                        text "Penjaga membelakangi. Tahan SPASI untuk melangkah." style "mg_isi" color "#c6d4b0"
                    elif state.guard_state == "turning":
                        text "Penjaga mulai menoleh! Lepas SPASI!" style "mg_isi" color "#e9c27a"
                    else:
                        text "Penjaga melihat! Diam!" style "mg_isi" size 30 color "#ff8a6a"

                    # Jalur menuju titik tujuan
                    fixed:
                        xysize (860, 48)
                        add "jalur_dasar"
                        for _i in range(1, state.target_int + 1):
                            add ("pip_terisi" if _i <= state.progress_int else "pip_kosong") pos (int(30 + _i * _langkah), 24) anchor (0.5, 0.5)
                        add "pip_sekarang" pos (int(30 + state.progress * _langkah), 24) anchor (0.5, 0.5)

                    hbox:
                        spacing 24
                        add ("tombol_spasi_tekan" if state.is_moving else "tombol_spasi") yalign 0.5
                        text ("Melangkah..." if state.is_moving else "Diam") style "mg_isi" yalign 0.5
                        text "Titik [state.progress_int] / [state.target_int]" style "mg_isi" yalign 0.5


# ==============================================================================
# ENTRY POINT BAB 6: TELIK SANDI
# ==============================================================================

label telik_sandi:
    jump babak2_hub


# ==============================================================================
# HARI 1: "Bakul Jamu" (Mudah)
# ==============================================================================

label telik_sandi_hari_1:

    # --- Scene 1.0 INT. Markas, Bekas Penggilingan Padi - Malam ---
    $ kostum_sumarno = "dasar"
    scene bg markas_malam with fade
    show kartu misi_telik_sandi_hari1 with dissolve
    pause 2.0
    hide kartu with dissolve
    "Ibu Jamu meletakkan sebuah bakul anyaman di pangkuan Sumarno. Aroma kunyit dan jahe menyengat. Di bawah deretan botol, terselip belasan nasi bungkus."
    ibu_jamu "Botol di atas, nasi di bawah. Kalau ada yang bertanya, kamu anak saya yang bantu jualan."
    sumarno "(Tersenyum kecil) Sudah lama tidak ada yang memanggil saya begitu, Bu."
    komandan_laskar "Dua tugas malam ini, Marno. Antar bakul itu ke rumah Pak Tahu di ujung gang, orang kita di sana belum makan dua hari. Lalu menyusup ke pos jaga di pasar. Di sana kamu hanya mendengar. Tidak lebih."
    sumarno "Siap, Komandan."

    # --- Scene 1A-1 EXT. Gang Belakang Pasar - Malam (Misi Antar Logistik) ---
    scene bg gang_pasar with dissolve
    "Kabut menggantung rendah. Di ujung jalan, Soldat Hendrik bersandar pada tiang lampu yang padam, senapannya tersampir malas di bahu. Ia sering menguap, dan sesekali menoleh tanpa pola."
    "{i}(Hendrik membelakangi: tahan SPASI untuk melangkah. Hendrik menoleh: lepas SPASI.){/i}"
    sumarno "(Batin) Jalan saat ia membelakangi, diam saat ia menoleh. Seperti petak umpet dengan Adik, hanya saja yang jaga kali ini membawa senapan."

    $ ts_warnings = 0
    $ ts_progress = 0.0
    $ ts_logistics_done = False

    while not ts_logistics_done:
        $ _state = AntarLogistikState("Soldat Hendrik", 3, "mudah", ts_progress, ts_warnings)
        call screen antar_logistik_minigame(_state)
        $ _res = _return
        $ ts_progress = _state.progress

        if _res == "success":
            $ ts_logistics_done = True
            scene bg rumah_pak_tahu with dissolve
            "Tiga ketukan, jeda, satu ketukan. Pintu rumah Pak Tahu terbuka sedikit, lalu tertutup cepat di belakang Sumarno. Di ruang bawah tanah, enam orang berbaju lusuh menatap bakul itu seperti menatap harta karun."
            pak_tahu "Masuk, masuk! Ibu Jamu memang tidak pernah salah memilih orang."
            pejuang "(Mengunyah pelan) Dua hari kami cuma minum air sumur. Terima kasih, Nak."
            "Pak Tahu menepuk bahu Sumarno."
            pak_tahu "Hati-hati pulangnya. Jangan lewat jalan yang sama."
            $ intel += 1
            $ renpy.notify("Intel++ (Logistik berhasil terkirim)")
            if ts_warnings == 0:
                pak_tahu "Tidak ketahuan sekali pun? Lama-lama kamu pantas dijuluki Si Kabut."
        else:
            $ ts_warnings += 1
            if ts_warnings == 1:
                "Hendrik berbalik tiba-tiba. Sumarno mematung dengan satu kaki masih terangkat, bakul bergoyang di lengannya."
                hendrik "Hei, kamu! Siapa di sana?"
                sumarno "Jamu, Tuan. Jamu pegal linu, kunyit asam."
                "Hendrik menyipitkan mata, lalu menguap lebar."
                hendrik "Jam segini jual jamu? Pergi sana. Jangan lewat sini lagi."
                $ renpy.notify("Peringatan 1/2")
            elif ts_warnings == 2:
                "Hendrik melangkah mendekat dan mengangkat kain penutup bakul dengan ujung laras. Botol-botol berdenting. Nasi bungkus di dasar bakul tersembunyi tepat di bawah jari-jarinya."
                hendrik "Baunya aneh. Apa ini?"
                sumarno "(Menahan gemetar) Kunyit asam, Tuan. Coba seteguk, bagus untuk perut."
                "Hendrik ragu, lalu mencicipi. Wajahnya langsung mengerut."
                hendrik "Mengerikan! Bawa pergi! Sekali lagi kamu muncul di depan mataku, bakulmu kuperiksa sampai dasar."
                $ renpy.notify("Peringatan 2/2 — Satu kesalahan lagi berarti gagal.")
            else:
                $ ts_logistics_done = True
                "Hendrik tidak bertanya lagi. Ia menyambar bakul dan menyibak seluruh kain penutupnya. Nasi bungkus berhamburan ke tanah basah."
                hendrik "Ini bukan jamu! Berhenti!"
                "Peluit melengking membelah kabut. Sumarno melepas bakul dan menerobos lorong sempit di antara lapak, dadanya berdentum. Satu tembakan peringatan meledak ke udara, tapi langkah sepatu bot di belakangnya berhenti di mulut gang."
                sumarno "(Batin, terengah) Nasinya... orang-orang di rumah Pak Tahu masih menunggu."
                $ renpy.notify("Logistik gagal terkirim")

    # --- Scene 1B-1 EXT. Pos Jaga Pasar - Tengah Malam (Misi Menyusup) ---
    $ kostum_sumarno = "penyusup"
    scene bg pos_jaga_pasar with dissolve
    show figuran patroli_tentara at figuran_malam
    $ ts_day_intel = 0
    $ ts_got_gang_intel = False
    $ ts_infiltration_failed = False

    "Sumarno merayap ke ruang sempit di balik tumpukan keranjang bambu, tiga langkah dari meja jaga. Sersan Willem dan Kopral Pieter duduk mengitari lampu petromaks, bicara dalam bahasa Belanda. Sumarno hampir tak percaya: pelajaran yang dulu ia anggap sia-sia kini menjadi telinganya."

    sersan_willem "Kabut sialan. Aku tidak bisa melihat ujung jalan."
    kopral_pieter "Tenang, Sersan. Pribumi tidak berani keluar kalau kabut begini."
    sersan_willem "Justru itu. Pergantian jaga tepat tengah malam, jangan ada yang tertidur sebelumnya."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Pergantian jaga pasar tepat tengah malam")

    # Menu 1 (risiko 15%)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: 15%%)":
            if renpy.random.randint(1, 100) <= 15:
                jump telik_sandi_h1_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h1_mundur

    "Sumarno menahan napas. Tidak ada yang menoleh."
    kopral_pieter "Kenapa kita hanya mengawasi jalan raya? Gang belakang pasar tidak pernah diperiksa."
    sersan_willem "Terlalu sempit untuk truk. Biarkan tikus-tikus itu berlarian di sana."
    $ ts_day_intel += 1
    $ ts_got_gang_intel = True
    $ renpy.notify("Intel++: Gang belakang pasar tidak diawasi")

    # Menu 2 (risiko 40%)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: 40%%)":
            if renpy.random.randint(1, 100) <= 40:
                jump telik_sandi_h1_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h1_mundur

    "Sebatang bambu berderak di bawah lutut Sumarno. Willem melirik sekilas, lalu kembali ke cangkir kopinya."
    kopral_pieter "Truk dari pelabuhan utara datang lagi lusa?"
    sersan_willem "Dua truk dan satu jip pengawal, lewat jalan lingkar timur sebelum subuh. Jangan tanya lagi, aku bukan juru bicara."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Konvoi logistik lusa, jalan lingkar timur sebelum subuh")

    # Menu 3 (risiko 65%)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: 65%%)":
            if renpy.random.randint(1, 100) <= 65:
                jump telik_sandi_h1_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h1_mundur

    "Keringat dingin menetes ke dagu Sumarno. Ia tidak berani mengusapnya."
    kopral_pieter "(Merendahkan suara) Benar besok pagi kelurahan timur digeledah?"
    sersan_willem "Rumah demi rumah, perintah Kolonel. Kalau ada pemuda bersembunyi, bawa ke sini."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Penggeledahan kelurahan timur besok pagi")

    # Menu 4 (risiko 90%)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: 90%%)":
            if renpy.random.randint(1, 100) <= 90:
                jump telik_sandi_h1_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h1_mundur

    "Lampu petromaks berdesis. Sumarno nyaris bisa mendengar jantungnya sendiri."
    sersan_willem "(Mengeluarkan selembar kertas) Daftar dari Kolonel. Guru, pegawai kantor pos, kepala stasiun. Semua yang pernah bekerja untuk Republik."
    kopral_pieter "Guru sekolah rakyat dekat alun-alun, yang rumahnya berpagar kayu, sudah kabur ke gunung, Sersan."
    sersan_willem "Tidak masalah. Orang yang lari lebih mudah dicari daripada yang bersembunyi."
    "Sumarno membeku. Rumah berpagar kayu. Pak Guru."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Daftar buruan sipil Republik, termasuk Pak Guru")
    jump telik_sandi_h1_mundur

label telik_sandi_h1_ketahuan:
    $ ts_infiltration_failed = True
    "Siku Sumarno menyenggol tumpukan keranjang. Satu keranjang jatuh dan berguling nyaring di atas aspal."
    sersan_willem "Siapa di sana?!"
    "Senter menyapu kabut. Sumarno melompat keluar dan berlari."
    if ts_got_gang_intel:
        "Ia membelok ke gang yang tadi mereka bicarakan. Benar saja, tak seorang pun menunggu. Langkah sepatu bot menghilang di belakangnya."
    else:
        "Ia berlari buta di antara lapak dan meringkuk di kolong sampai suara sepatu bot menjauh."
    "Sumarno tiba di markas dengan tangan kosong dan paru-paru terbakar."
    $ renpy.notify("Menyusup gagal")
    jump telik_sandi_h1_laporan

label telik_sandi_h1_mundur:
    $ intel += ts_day_intel
    if ts_day_intel >= 1:
        $ babak2_add_intel("Pergantian jaga pasar tepat tengah malam")
    if ts_day_intel >= 2:
        $ babak2_add_intel("Gang belakang pasar tidak diawasi")
    if ts_day_intel >= 3:
        $ babak2_add_intel("Konvoi logistik lusa, jalan lingkar timur sebelum subuh")
    if ts_day_intel >= 4:
        $ babak2_add_intel("Penggeledahan kelurahan timur besok pagi")
    if ts_day_intel >= 5:
        $ babak2_add_intel("Daftar buruan sipil Republik, termasuk Pak Guru")
        $ babak2_add_keong("telik_sandi", 1)
    sumarno "(Batin) Cukup. Pulang membawa sedikit lebih baik daripada tidak pulang."
    "Ia merayap mundur lewat sela keranjang sampai bayangan Belanda lenyap di balik kabut."
    jump telik_sandi_h1_laporan

label telik_sandi_h1_laporan:
    # --- Scene 1.9 INT. Markas - Menjelang Subuh ---
    scene bg markas_subuh with dissolve
    if ts_infiltration_failed:
        $ babak2_record_grade("telik_sandi", 1, "Gagal")
        komandan_laskar "Kamu hidup. Itu kabar paling penting malam ini. Besok kita coba lagi."
        sumarno "(Menunduk) Maaf, Komandan."
    elif ts_day_intel >= 5:
        $ babak2_record_grade("telik_sandi", 1, "Sempurna")
        komandan_laskar "Lima catatan, tak satu pun meleset. Ada apa dengan wajahmu?"
        sumarno "Ada nama Pak Guru di daftar mereka, Komandan."
        komandan_laskar "Kosongkan setiap rumah yang tercatat sebelum fajar. Malam ini kamu menjadi mata kami, Marno."
    elif ts_day_intel >= 3:
        $ babak2_record_grade("telik_sandi", 1, "Cukup")
        komandan_laskar "Cukup. Berhenti di saat yang tepat juga sebuah keahlian. Jalur konvoi dan jadwal penggeledahan ini sangat berguna."
    else:
        $ babak2_record_grade("telik_sandi", 1, "Minim")
        komandan_laskar "Sedikit, tapi benar. Yang serakah biasanya tidak pulang untuk melapor."

    return


# ==============================================================================
# HARI 2: "Senter di Tengah Kabut" (Sedang)
# ==============================================================================

label telik_sandi_hari_2:

    # --- Scene 2.0 INT. Markas, Bekas Penggilingan Padi - Malam ---
    $ kostum_sumarno = "dasar"
    scene bg markas_malam with fade
    show kartu misi_telik_sandi_hari2 with dissolve
    pause 2.0
    hide kartu with dissolve
    "Ibu Jamu mengikat bungkusan berisi perban dan kina ke dalam gendongan kain, lalu menimbunnya dengan setandan pisang."
    komandan_laskar "Mantri Karto menunggu di surau tua tepi sungai. Dua orang kita terkena pecahan meriam di lereng. Tanpa perban, lukanya membusuk. Rutenya lebih panjang dari kemarin, dan Belanda sudah mulai memakai senter."
    sumarno "Setelah itu, Komandan?"
    komandan_laskar "Pos komunikasi di bekas rumah dinas Asisten Residen. Dengarkan siapa bicara dengan siapa."

    # --- Scene 2A-1 EXT. Jalan Tepi Sungai - Malam (Misi Antar Logistik) ---
    scene bg jalan_sungai with dissolve
    "Kabut lebih tipis malam ini. Kopral Gerrit berjalan mondar-mandir sambil menyapukan senter ke kiri dan kanan. Ia menoleh lebih sering, dan lebih cepat."
    "{i}(Gerrit membelakangi: tahan SPASI. Gerrit menoleh: lepas SPASI. Lima titik menuju surau.){/i}"
    sumarno "(Batin) Lima titik sampai surau. Cahaya itu tidak mengenal ampun."

    $ ts_warnings = 0
    $ ts_progress = 0.0
    $ ts_logistics_done = False

    while not ts_logistics_done:
        $ _state = AntarLogistikState("Kopral Gerrit", 5, "sedang", ts_progress, ts_warnings)
        call screen antar_logistik_minigame(_state)
        $ _res = _return
        $ ts_progress = _state.progress

        if _res == "success":
            $ ts_logistics_done = True
            scene bg surau_tua with dissolve
            "Surau tua itu hanya diterangi lampu minyak yang redup. Dua laskar terbaring di tikar, satu dengan kaki terbalut kain sarung yang sudah merah."
            mantri_karto "(Membuka bungkusan, mengembuskan napas) Kina dan perban. Tuhan masih menyisakan jalan."
            laskar_terluka "(Meringis, tersenyum) Anak muda, kamu lewat di bawah senter itu seperti bayangan."
            mantri_karto "Kamu membawa lebih dari perban, Nak. Kamu membawa alasan supaya mereka tetap hidup."
            $ intel += 1
            $ renpy.notify("Intel++ (Logistik berhasil terkirim)")
            if ts_warnings == 0:
                laskar_terluka "Tak sekali pun senter itu mengenaimu? Setelah lukaku sembuh, ajari aku caranya."
        else:
            $ ts_warnings += 1
            if ts_warnings == 1:
                "Cahaya senter jatuh tepat di wajah Sumarno. Ia mematung, gendongan pisang terasa berat bagai batu."
                kopral_gerrit "Jam malam sudah lewat. Mau ke mana?"
                sumarno "Cari pisang matang untuk Ibu yang sedang sakit, Tuan."
                kopral_gerrit "Pisang, jam segini? Pulang sebelum kesabaranku habis."
                $ renpy.notify("Peringatan 1/2")
            elif ts_warnings == 2:
                "Gerrit menghampiri, merogoh gendongan, mengambil sebuah pisang dan mengupasnya. Jarinya hanya terpaut selapis kain dari bungkusan perban."
                kopral_gerrit "(Mengunyah) Pajak jalanan. Ini terakhir kali aku bermurah hati, Nak."
                $ renpy.notify("Peringatan 2/2 — Satu kesalahan lagi berarti gagal.")
            else:
                $ ts_logistics_done = True
                "Gerrit mengerutkan dahi. Gendongan itu terlalu berat untuk sekadar pisang. Ia menyobek kainnya, dan perban serta kina terguling ke lumpur."
                kopral_gerrit "Perban! Pemberontak!"
                "Peluit. Senter menyorot liar. Sumarno terjun ke parit dan merangkak dalam air dingin sampai suara sepatu hilang di kejauhan."
                sumarno "(Batin, menggigil) Mantri Karto pasti menunggu sampai fajar. Dan orang-orang yang terluka itu..."
                $ renpy.notify("Logistik gagal terkirim")

    # --- Scene 2B-1 EXT. Rumah Dinas Bekas Asisten Residen - Tengah Malam (Misi Menyusup) ---
    $ kostum_sumarno = "penyusup"
    scene bg kolong_rumah_dinas with dissolve
    $ ts_day_intel = 0
    $ ts_infiltration_failed = False

    "Rumah besar bergaya kolonial itu kini dililit kabel yang merambat dari tiang di jalan lingkar. Sumarno bersembunyi di kolong teras panggung, tepat di bawah kursi tempat Letnan de Vries dan operator Jan duduk. Debu turun dari celah papan setiap kali kursi bergeser."

    soldat_jan "(Memutar engkol telepon) Hanya satu kabel ke Banyumas, Letnan, lewat tiang di jalan lingkar. Kalau putus, kita tuli."
    letnan_de_vries "Maka jangan sampai putus."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Satu-satunya kabel telepon militer lewat tiang jalan lingkar")

    # Menu 1 (risiko 15%)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: 15%%)":
            if renpy.random.randint(1, 100) <= 15:
                jump telik_sandi_h2_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h2_mundur

    "Sumarno menahan napas. Kursi di atasnya berderit, lalu diam."
    letnan_de_vries "Setelah isya ada dua operator berjaga. Lewat tengah malam tinggal kau seorang, Jan."
    soldat_jan "Dan siapa yang menjagaku?"
    letnan_de_vries "Senapanmu."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Lewat tengah malam hanya satu operator berjaga")

    # Menu 2 (risiko 40%)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: 40%%)":
            if renpy.random.randint(1, 100) <= 40:
                jump telik_sandi_h2_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h2_mundur

    "Seekor kecoak merayap di lengan Sumarno. Ia membiarkannya."
    soldat_jan "Laporan radio ke Semarang tiap pukul dua. Kolonel Mayer sendiri yang membacakan naskahnya."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Laporan radio harian pukul 02.00")

    # Menu 3 (risiko 65%)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: 65%%)":
            if renpy.random.randint(1, 100) <= 65:
                jump telik_sandi_h2_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h2_mundur

    "Keringat dingin menuruni punggung Sumarno. Papan di atasnya berderak."
    letnan_de_vries "Kolonel tidak sabar. Ia ingin meriam dipindah lebih dekat ke alun-alun. Dari sana jangkauan ke lereng lebih mudah."
    soldat_jan "Dan para pengungsi?"
    letnan_de_vries "Itu urusan mereka."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Meriam akan dipindah dekat alun-alun")

    # Menu 4 (risiko 90%)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: 90%%)":
            if renpy.random.randint(1, 100) <= 90:
                jump telik_sandi_h2_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h2_mundur

    "Lampu di atas bergoyang. Bayangan kaki kursi menari di wajah Sumarno."
    letnan_de_vries "(Membuka map) Perintah baru. Mulai fajar besok, tembakkan salvo ke lereng selatan setiap hari pukul lima. Kolonel ingin para pengungsi tak pernah tidur nyenyak."
    soldat_jan "Itu desa, Letnan. Ada anak-anak di sana."
    letnan_de_vries "Perintah Kolonel."
    "Sumarno meremas cangkang keong di saku dadanya sampai terasa sakit. Baseh. Ibu. Adik."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Tembakan artileri ke lereng selatan setiap fajar pukul 05.00")
    jump telik_sandi_h2_mundur

label telik_sandi_h2_ketahuan:
    $ ts_infiltration_failed = True
    "Pena Jan jatuh. Ia membungkuk memungutnya, dan matanya bertemu mata Sumarno lewat celah papan."
    soldat_jan "Letnan! Ada orang di bawah teras!"
    "Sepatu bot menghantam papan. Sebuah tembakan menembus lantai, sejengkal dari kaki Sumarno. Ia merangkak keluar lewat sisi sungai dan terjun ke selokan, menahan napas sampai teriakan di atas sana lenyap."
    $ renpy.notify("Menyusup gagal")
    jump telik_sandi_h2_laporan

label telik_sandi_h2_mundur:
    $ intel += ts_day_intel
    $ telik_sandi_got_kabel_intel = True
    if ts_day_intel >= 1:
        $ babak2_add_intel("Satu-satunya kabel telepon militer lewat tiang jalan lingkar")
    if ts_day_intel >= 2:
        $ babak2_add_intel("Lewat tengah malam hanya satu operator berjaga")
    if ts_day_intel >= 3:
        $ babak2_add_intel("Laporan radio harian pukul 02.00")
    if ts_day_intel >= 4:
        $ babak2_add_intel("Meriam akan dipindah dekat alun-alun")
    if ts_day_intel >= 5:
        $ telik_sandi_got_artileri_intel = True
        $ babak2_add_intel("Tembakan artileri ke lereng selatan setiap fajar pukul 05.00")
        $ babak2_add_keong("telik_sandi", 1)
    "Sumarno merayap mundur perlahan di sela tiang, tanpa membuat sehelai debu pun jatuh. Di atas, percakapan terus berlanjut tanpa tahu telinga mereka pernah dicuri."
    jump telik_sandi_h2_laporan

label telik_sandi_h2_laporan:
    # --- Scene 2.9 INT. Markas - Menjelang Subuh ---
    scene bg markas_subuh with dissolve
    if ts_infiltration_failed:
        $ babak2_record_grade("telik_sandi", 2, "Gagal")
        komandan_laskar "Mereka tahu ada telinga di bawah teras mereka. Besok mereka lebih waspada, dan kita pun begitu."
    elif ts_day_intel >= 5:
        $ babak2_record_grade("telik_sandi", 2, "Sempurna")
        komandan_laskar "Kabel, jam jaga, radio. Kita sudah cukup untuk membuat mereka tuli dan buta sekaligus. Tapi wajahmu bukan wajah orang yang senang."
        sumarno "Meriam itu menembak Baseh tiap fajar, Komandan. Ibu dan Adik ada di sana."
        komandan_laskar "Besok pilihanmu, Marno. Aku tidak akan mengikatmu."
    elif ts_day_intel >= 3:
        $ babak2_record_grade("telik_sandi", 2, "Cukup")
        komandan_laskar "Kabel dan jam jaga saja sudah sangat berharga. Kamu tahu kapan harus berhenti."
    else:
        $ babak2_record_grade("telik_sandi", 2, "Minim")
        komandan_laskar "Satu keping lebih baik daripada nol. Besok kita tambah."

    return


# ==============================================================================
# HARI 3: "Di Bawah Atap yang Runtuh" (Sulit)
# ==============================================================================

label telik_sandi_hari_3:

    # --- Scene 3.0 INT. Markas, Bekas Penggilingan Padi - Malam ---
    $ kostum_sumarno = "dasar"
    scene bg markas_malam with fade
    show kartu misi_telik_sandi_hari3 with dissolve
    pause 2.0
    hide kartu with dissolve
    komandan_laskar "Dua karung beras dan garam untuk pejuang di pos hutan. Tiga hari mereka hanya makan daun singkong. Penjaga di jalan raya malam ini Sersan Willem. Ia tidak malas seperti Hendrik dan tidak mudah ditipu seperti Gerrit."
    sumarno "Dan setelahnya?"
    komandan_laskar "Tempat paling berbahaya di seluruh kota: Gedung Pemerintahan. Markas Kolonel Mayer."

    if chapter_2_route == "with_laskar":
        sumarno "(Pelan) Gedung itu... saya yang menyalakan apinya."
        komandan_laskar "Maka kamu tahu setiap sudutnya. Itu keuntungan kita."
    else:
        sumarno "Dulu saya sering lewat di depan gedung itu sepulang sekolah."
        komandan_laskar "Kalau begitu kamu hafal lorongnya. Itu keuntungan kita."

    # --- Scene 3A-1 EXT. Jalan Raya Menuju Hutan - Malam (Misi Antar Logistik) ---
    scene bg jalan_raya_hutan with dissolve
    "Sersan Willem berdiri tegap di tengah jalan, tidak bersandar, tidak menguap. Kepalanya bergerak cepat ke kiri dan kanan seperti burung hantu, dan ia menoleh dengan jeda yang tak bisa ditebak."
    "{i}(Willem membelakangi: tahan SPASI. Willem menoleh: lepas SPASI. Tujuh titik menuju hutan.){/i}"
    sumarno "(Batin) Tujuh titik. Satu langkah salah dan beras ini jadi umpan, bukan makanan."

    $ ts_warnings = 0
    $ ts_progress = 0.0
    $ ts_logistics_done = False

    while not ts_logistics_done:
        $ _state = AntarLogistikState("Sersan Willem", 7, "sulit", ts_progress, ts_warnings)
        call screen antar_logistik_minigame(_state)
        $ _res = _return
        $ ts_progress = _state.progress

        if _res == "success":
            $ ts_logistics_done = True
            scene bg pos_hutan with dissolve
            "Suara burung hantu, dua pendek, satu panjang. Dari balik pepohonan muncul Pasukan Laskar, teman lama Sumarno, bersama seorang prajurit TNI berseragam compang-camping."
            pasukan_laskar "Beras! Tiga hari kami makan daun singkong, No. Rasanya mulai seperti dendam."
            prajurit_tni "Anak kota, hari ini kamu menghidupi satu regu."
            "Sumarno tersenyum lelah. Dalam hati ia teringat bubur encer di dapur umum Baseh, dan semangkuk kecil yang Adik sodorkan ke tangannya."
            $ intel += 1
            $ renpy.notify("Intel++ (Logistik berhasil terkirim)")
            if ts_warnings == 0:
                prajurit_tni "Willem terkenal tak bisa dikelabui. Kamu lewat tepat di bawah hidungnya?"
        else:
            $ ts_warnings += 1
            if ts_warnings == 1:
                "Senter Willem menghantam tubuh Sumarno yang terbungkuk memanggul karung."
                sersan_willem "Berhenti! Mau ke mana?"
                sumarno "Selamatan, Tuan. Orang tua saya meninggal, ini beras untuk tahlilan."
                sersan_willem "Di jam segini?"
                sumarno "Kami tak berani siang hari, Tuan."
                "Willem terdiam cukup lama."
                sersan_willem "Jalan. Cepat."
                $ renpy.notify("Peringatan 1/2")
            elif ts_warnings == 2:
                "Willem mengikuti langkah Sumarno dan menusuk karung dengan ujung bayonet. Butir beras berderak jatuh."
                sersan_willem "Selamatan sebanyak ini? Siapa yang meninggal, satu kampung?"
                sumarno "(Menahan suara agar tidak gemetar) Nenek saya, Tuan. Tamunya banyak."
                sersan_willem "(Menatap tajam) Aku mengingat wajahmu, Nak."
                $ renpy.notify("Peringatan 2/2 — Satu kesalahan lagi berarti gagal.")
            else:
                $ ts_logistics_done = True
                sersan_willem "Selamatan tidak membawa karung beras ke arah hutan."
                "Willem menarik pelatuk. Sebuah tembakan peringatan membelah kabut. Sumarno melempar karung dan melompat ke parit, berlari membungkuk di antara semak sampai suara sepatu bot memudar."
                sumarno "(Batin, terengah) Tiga hari mereka makan daun singkong... dan aku membiarkan beras itu jatuh."
                $ renpy.notify("Logistik gagal terkirim")

    # --- Scene 3B-1 INT. Gedung Pemerintahan, Lantai Dua - Tengah Malam (Misi Menyusup) ---
    $ kostum_sumarno = "penyusup"
    scene bg gedung_lantai2 with dissolve
    $ ts_day_intel = 0
    $ ts_infiltration_failed = False

    "Atap gedung itu sudah runtuh sebagian, dan bulan menyorot langsung ke meja besar berisi peta. Sumarno meringkuk di balik rangka tangga hangus, hanya selebar tangan dari kaki Kolonel Mayer. Aroma bensin lama masih melekat di kayu yang gosong."

    kolonel_mayer "(Dingin) Dua pekan sudah. Tak satu pun pejuang tertangkap. Kota ini kuburan, tapi kuburan tidak meninggalkan jejak sepatu."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Belanda mencurigai ada jaringan di dalam kota")

    # Menu 1 (risiko 15%)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: 15%%)":
            if renpy.random.randint(1, 100) <= 15:
                jump telik_sandi_h3_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h3_mundur

    "Sumarno menahan napas. Abu halus turun dari langit-langit dan hinggap di rambutnya."
    kolonel_mayer "Panggil Sersan Willem. Mulai besok ia memeriksa setiap pembawa bakul dan karung di jalan raya. Tidak ada yang lewat tanpa diperiksa."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Pemeriksaan ketat di jalan raya mulai besok")

    # Menu 2 (risiko 40%)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: 40%%)":
            if renpy.random.randint(1, 100) <= 40:
                jump telik_sandi_h3_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h3_mundur

    "Sebuah kerikil bergulir dari reruntuhan. Mayer berhenti sebentar, lalu kembali menekuni peta."
    kolonel_mayer "(Menunjuk peta dengan tongkat) Baseh dulu. Lalu Karangnangka, Dawuhan Wetan, Windujaya. Satu desa setiap hari, sampai mereka turun sendiri."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Urutan sasaran artileri, dimulai dari Baseh")

    # Menu 3 (risiko 65%)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: 65%%)":
            if renpy.random.randint(1, 100) <= 65:
                jump telik_sandi_h3_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h3_mundur

    "Sumarno menggenggam cangkang keong di dadanya sampai buku jarinya memutih."
    letnan_de_vries "Amunisi sitaan peninggalan Inggris dan Jepang, dua puluh lima ton, masih di gudang belakang gedung ini."
    kolonel_mayer "Cukup untuk sebulan penuh. Tambah penjagaannya."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Gudang amunisi dua puluh lima ton di belakang gedung")

    # Menu 4 (risiko 90%)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: 90%%)":
            if renpy.random.randint(1, 100) <= 90:
                jump telik_sandi_h3_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h3_mundur

    "Korek api menyala. Bau tembakau memenuhi ruangan. Kolonel Mayer berbicara pelan, hampir seperti bergumam pada dirinya sendiri."
    kolonel_mayer "Seorang penjual jamu. Tiga malam berturut-turut ia mengunjungi pos-pos kita. Orang yang hanya membawa botol seharusnya tidak sering duduk dekat meja jaga."
    letnan_de_vries "Kita tangkap, Kolonel?"
    kolonel_mayer "Belum. Awasi saja. Orang seperti itu selalu membawa kita ke sarangnya."
    "Sumarno membeku. Ibu Jamu."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Ibu Jamu sedang diawasi Belanda")
    jump telik_sandi_h3_mundur

label telik_sandi_h3_ketahuan:
    $ ts_infiltration_failed = True
    "Tumit Sumarno menyenggol serpihan arang. Bunyinya kecil, tapi cukup."
    kolonel_mayer "(Tanpa menoleh, suaranya datar) Ada tikus di bawah tangga."
    letnan_de_vries "Saya tembak, Kolonel?"
    kolonel_mayer "Tidak. Hidup-hidup. Tikus yang hidup bisa ditanyai."
    "Sumarno melompat dan berlari menyusuri lorong yang ia hafal di luar kepala, melewati pintu yang sudah roboh, menuruni tangga belakang, dan menghilang ke dalam kabut sementara perintah menggema di belakangnya."
    $ renpy.notify("Menyusup gagal")
    jump telik_sandi_h3_laporan

label telik_sandi_h3_mundur:
    $ intel += ts_day_intel
    $ telik_sandi_got_jaringan_intel = True
    if ts_day_intel >= 1:
        $ babak2_add_intel("Belanda mencurigai ada jaringan di dalam kota")
    if ts_day_intel >= 2:
        $ babak2_add_intel("Pemeriksaan ketat di jalan raya mulai besok")
    if ts_day_intel >= 3:
        $ babak2_add_intel("Urutan sasaran artileri, dimulai dari Baseh")
    if ts_day_intel >= 4:
        $ babak2_add_intel("Gudang amunisi dua puluh lima ton di belakang gedung")
    if ts_day_intel >= 5:
        $ babak2_add_intel("Ibu Jamu sedang diawasi Belanda")
        $ babak2_add_keong("telik_sandi", 1)
    "Sumarno mundur selangkah demi selangkah, mengikuti bayangan reruntuhan sampai tangga belakang menelannya. Di lantai dua, Mayer masih menunduk di atas peta, tidak pernah tahu betapa dekat telinga musuh dari napasnya."
    jump telik_sandi_h3_laporan

label telik_sandi_h3_laporan:
    # --- Scene 3.9 INT. Markas - Menjelang Subuh ---
    scene bg markas_subuh with dissolve
    if ts_infiltration_failed:
        $ babak2_record_grade("telik_sandi", 3, "Gagal")
        komandan_laskar "Mayer tahu ada tikus di rumahnya. Ia akan memperketat penjagaan, dan kita harus lebih berhati-hati."
        sumarno "(Pelan, menggenggam cangkang keong) Maaf, Komandan. Marno akan lebih baik."
    elif ts_day_intel >= 5:
        $ babak2_record_grade("telik_sandi", 3, "Sempurna")
        $ telik_sandi_ibu_jamu_warned = True
        komandan_laskar "Dua puluh lima ton amunisi, urutan sasaran meriam, dan pemeriksaan jalan raya. Kamu membawa pulang lebih dari satu orang bisa membawa, Marno."
        sumarno "Ada satu lagi, Komandan. Ibu Jamu sedang diawasi Kolonel Mayer."
        "Ibu Jamu terdiam sejenak, lalu tersenyum tipis sambil membereskan botol-botolnya."
        ibu_jamu "Kalau begitu malam ini penjual jamu pensiun. Terima kasih sudah mengingatkan, Nak."
    elif ts_day_intel >= 3:
        $ babak2_record_grade("telik_sandi", 3, "Cukup")
        komandan_laskar "Jalur artileri dan gudang amunisi itu sangat berarti. Berhati-hatilah, mulai besok jalan raya diperiksa lebih ketat."
    else:
        $ babak2_record_grade("telik_sandi", 3, "Minim")
        komandan_laskar "Cukup untuk tahu mereka curiga. Dan cukup untuk tahu kita harus lebih pintar lagi."

    return
