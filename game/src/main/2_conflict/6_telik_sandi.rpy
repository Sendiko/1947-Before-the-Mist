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
default ts_risk = 10

init python:
    def menguping_risk(base_risk, warnings):
        """Reduce Menguping risk by 20 percentage points when Antar Logistik had 0 warnings (min 5%)."""
        return max(5, base_risk - (20 if warnings == 0 else 0))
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

    frame:
        xalign 0.5
        yalign 0.5
        xsize 940
        padding (40, 30)

        vbox:
            spacing 16
            xfill True

            text "ANTAR LOGISTIK — [state.guard_name]":
                xalign 0.5
                size 32
                bold True

            hbox:
                xalign 0.5
                spacing 24

                if state.guard_state == "away":
                    add "images/minigame/penjaga_membelakangi.png" yalign 0.5
                elif state.guard_state == "turning":
                    add "images/minigame/penjaga_menoleh.png" yalign 0.5 at mg_kedip
                else:
                    add "images/minigame/penjaga_melihat.png" yalign 0.5

                vbox:
                    yalign 0.5
                    spacing 10
                    if state.guard_state == "away":
                        text "PENJAGA MEMBELAKANGI":
                            size 26
                            bold True
                            color "#a9bf8e"
                        text "Tahan SPASI untuk melangkah":
                            size 20
                            color "#c6d4b0"
                    elif state.guard_state == "turning":
                        text "PENJAGA MULAI MENOLEH!":
                            size 26
                            bold True
                            color "#e2b04f"
                        text "Lepas SPASI sekarang!":
                            size 20
                            color "#f0d391"
                    else:
                        text "PENJAGA MENOLEH!":
                            size 28
                            bold True
                            color "#e0563c"
                        text "DIAM! Jangan bergerak!":
                            size 20
                            color "#eaa08e"

            # Jalur langkah dengan pip titik
            fixed:
                xsize 860
                ysize 54
                xalign 0.5
                add "images/minigame/jalur_dasar.png" align (0.5, 0.5)
                hbox:
                    xalign 0.5
                    yalign 0.5
                    spacing 48
                    for i in range(state.target_int):
                        fixed:
                            xsize 40
                            ysize 40
                            xalign 0.5
                            if i < state.progress_int:
                                add "images/minigame/pip_terisi.png" align (0.5, 0.5)
                            elif i == state.progress_int:
                                add "images/minigame/pip_sekarang.png" align (0.5, 0.5)
                            else:
                                add "images/minigame/pip_kosong.png" align (0.5, 0.5)

            bar:
                value state.progress
                range state.target_points
                xfill True
                ysize 16

            hbox:
                xfill True
                text "Titik: [state.progress_int] / [state.target_int]" yalign 0.5 size 22
                hbox:
                    xalign 1.0
                    spacing 10
                    $ _warn_img = "images/minigame/peringatan_{}.png".format(min(2, state.warnings))
                    add _warn_img yalign 0.5
                    text "Peringatan: [state.warnings] / 2" yalign 0.5 size 22

            hbox:
                xalign 0.5
                spacing 18
                if state.is_moving:
                    add "images/minigame/tombol_spasi_tekan.png" yalign 0.5
                    text "Melangkah..." yalign 0.5 size 22 color "#c6d4b0" bold True
                else:
                    add "images/minigame/tombol_spasi.png" yalign 0.5
                    text "Diam (tahan SPASI untuk maju)" yalign 0.5 size 20 color "#bdb3a6"


screen menguping_hud(intel_count, risk_pct):
    zorder 12
    $ _risk_bucket = 15 if risk_pct <= 25 else (40 if risk_pct <= 50 else (65 if risk_pct <= 75 else 90))
    $ _meter_img = "images/minigame/meter_risiko_{}.png".format(_risk_bucket)

    frame:
        xalign 0.5
        ypos 28
        padding (24, 14)
        background "#161412dd"

        hbox:
            spacing 18
            yalign 0.5
            add "images/minigame/ikon_telinga.png" zoom 0.68 yalign 0.5
            vbox:
                spacing 4
                yalign 0.5
                text "MENGUPING  ·  Intel Terkumpul: [intel_count] / 5" size 20 bold True color "#ede6d6"
                hbox:
                    spacing 12
                    yalign 0.5
                    add _meter_img zoom 0.85 yalign 0.5
                    text "Risiko: [risk_pct]%" size 20 bold True color ("#a9bf8e" if risk_pct <= 20 else ("#e2b04f" if risk_pct <= 50 else "#e0563c")) yalign 0.5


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
    $ set_sumarno_kostum("dasar")
    scene bg markas_malam with fade
    show figuran kelompok_laskar at figuran_api
    show efek_vignette zorder 5
    show kartu misi_telik_sandi_hari1 zorder 15 with dissolve
    pause 1.6
    hide kartu with dissolve
    "Hari 1 — Bakul Jamu."
    "Ibu Jamu meletakkan sebuah bakul anyaman di pangkuan Sumarno. Aroma kunyit dan jahe menyengat. Di bawah deretan botol, terselip belasan nasi bungkus."
    ibu_jamu "Botol di atas, nasi di bawah. Kalau ada yang bertanya, kamu anak saya yang bantu jualan."
    sumarno "(Tersenyum kecil) Sudah lama tidak ada yang memanggil saya begitu, Bu."
    komandan_laskar "Dua tugas malam ini, Marno. Antar bakul itu ke rumah Pak Tahu di ujung gang, orang kita di sana belum makan dua hari. Lalu menyusup ke pos jaga di pasar. Di sana kamu hanya mendengar. Tidak lebih."
    sumarno "Siap, Komandan."

    # --- Scene 1A-1 EXT. Gang Belakang Pasar - Malam (Misi Antar Logistik) ---
    $ set_sumarno_kostum("penyusup")
    scene bg gang_pasar with dissolve
    show figuran patroli_tentara at figuran_malam
    show efek_kabut2 at kabut_geser(60.0)
    show efek_vignette zorder 5
    "Kabut menggantung rendah. Di ujung jalan, Soldat Hendrik bersandar pada tiang lampu yang padam, senapannya tersampir malas di bahu. Ia sering menguap, dan sesekali menoleh tanpa pola."
    "{i}(Hendrik membelakangi: tahan SPASI untuk melangkah. Hendrik menoleh: lepas SPASI.){/i}"
    sumarno tegang "(Batin) Jalan saat ia membelakangi, diam saat ia menoleh. Seperti petak umpet dengan Adik, hanya saja yang jaga kali ini membawa senapan."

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
            show efek_vignette zorder 5
            "Tiga ketukan, jeda, satu ketukan. Pintu rumah Pak Tahu terbuka sedikit, lalu tertutup cepat di belakang Sumarno. Di ruang bawah tanah, enam orang berbaju lusuh menatap bakul itu seperti menatap harta karun."
            pak_tahu "Masuk, masuk! Ibu Jamu memang tidak pernah salah memilih orang."
            pejuang "(Mengunyah pelan) Dua hari kami cuma minum air sumur. Terima kasih, Nak."
            "Pak Tahu menepuk bahu Sumarno."
            pak_tahu "Hati-hati pulangnya. Jangan lewat jalan yang sama."
            $ intel += 1
            $ renpy.notify("Intel++ (Logistik berhasil terkirim)")
            if ts_warnings == 0:
                $ kewaspadaan += 10
                $ renpy.notify("Kewaspadaan++ (Antar Logistik tanpa peringatan)")
                pak_tahu "Tidak ketahuan sekali pun? Lama-lama kamu pantas dijuluki Si Kabut."
        else:
            $ ts_warnings += 1
            if ts_warnings == 1:
                "Hendrik berbalik tiba-tiba. Sumarno mematung dengan satu kaki masih terangkat, bakul bergoyang di lengannya."
                hendrik "Hei, kamu! Siapa di sana?"
                sumarno tegang "Jamu, Tuan. Jamu pegal linu, kunyit asam."
                "Hendrik menyipitkan mata, lalu menguap lebar."
                hendrik "Jam segini jual jamu? Pergi sana. Jangan lewat sini lagi."
                $ renpy.notify("Peringatan 1/2")
            elif ts_warnings == 2:
                "Hendrik melangkah mendekat dan mengangkat kain penutup bakul dengan ujung laras. Botol-botol berdenting. Nasi bungkus di dasar bakul tersembunyi tepat di bawah jari-jarinya."
                hendrik "Baunya aneh. Apa ini?"
                sumarno tegang "(Menahan gemetar) Kunyit asam, Tuan. Coba seteguk, bagus untuk perut."
                "Hendrik ragu, lalu mencicipi. Wajahnya langsung mengerut."
                hendrik "Mengerikan! Bawa pergi! Sekali lagi kamu muncul di depan mataku, bakulmu kuperiksa sampai dasar."
                $ renpy.notify("Peringatan 2/2 — Satu kesalahan lagi berarti gagal.")
            else:
                $ ts_logistics_done = True
                "Hendrik tidak bertanya lagi. Ia menyambar bakul dan menyibak seluruh kain penutupnya. Nasi bungkus berhamburan ke tanah basah."
                hendrik "Ini bukan jamu! Berhenti!"
                "Peluit melengking membelah kabut. Sumarno melepas bakul dan menerobos lorong sempit di antara lapak, dadanya berdentum. Satu tembakan peringatan meledak ke udara, tapi langkah sepatu bot di belakangnya berhenti di mulut gang."
                sumarno muram "(Batin, terengah) Nasinya... orang-orang di rumah Pak Tahu masih menunggu."
                $ renpy.notify("Logistik gagal terkirim")

    # --- Scene 1B-1 EXT. Pos Jaga Pasar - Tengah Malam (Misi Menyusup) ---
    scene bg pos_jaga_pasar with dissolve
    show efek_kabut3 at kabut_geser(80.0)
    show efek_vignette zorder 5
    $ ts_day_intel = 0
    $ ts_got_gang_intel = False
    $ ts_infiltration_failed = False

    "Sumarno merayap ke ruang sempit di balik tumpukan keranjang bambu, tiga langkah dari meja jaga. Sersan Willem dan Kopral Pieter duduk mengitari lampu petromaks, bicara dalam bahasa Belanda. Sumarno hampir tak percaya: pelajaran yang dulu ia anggap sia-sia kini menjadi telinganya."

    sersan_willem "Kabut sialan. Aku tidak bisa melihat ujung jalan."
    kopral_pieter "Tenang, Sersan. Pribumi tidak berani keluar kalau kabut begini."
    sersan_willem "Justru itu. Pergantian jaga tepat tengah malam, jangan ada yang tertidur sebelumnya."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Pergantian jaga pasar tepat tengah malam")

    # Menu 1 (base 10%)
    $ ts_risk = menguping_risk(10, ts_warnings)
    show screen menguping_hud(ts_day_intel, ts_risk)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: [ts_risk]%%)":
            if renpy.random.randint(1, 100) <= ts_risk:
                jump telik_sandi_h1_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h1_mundur

    hide screen menguping_hud
    "Sumarno menahan napas. Tidak ada yang menoleh."
    kopral_pieter "Kenapa kita hanya mengawasi jalan raya? Gang belakang pasar tidak pernah diperiksa."
    sersan_willem "Terlalu sempit untuk truk. Biarkan tikus-tikus itu berlarian di sana."
    $ ts_day_intel += 1
    $ ts_got_gang_intel = True
    $ renpy.notify("Intel++: Gang belakang pasar tidak diawasi")

    # Menu 2 (base 20%)
    $ ts_risk = menguping_risk(20, ts_warnings)
    show screen menguping_hud(ts_day_intel, ts_risk)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: [ts_risk]%%)":
            if renpy.random.randint(1, 100) <= ts_risk:
                jump telik_sandi_h1_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h1_mundur

    hide screen menguping_hud
    "Sebatang bambu berderak di bawah lutut Sumarno. Willem melirik sekilas, lalu kembali ke cangkir kopinya."
    kopral_pieter "Truk dari pelabuhan utara datang lagi lusa?"
    sersan_willem "Dua truk dan satu jip pengawal, lewat jalan lingkar timur sebelum subuh. Jangan tanya lagi, aku bukan juru bicara."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Konvoi logistik lusa, jalan lingkar timur sebelum subuh")

    # Menu 3 (base 35%)
    $ ts_risk = menguping_risk(35, ts_warnings)
    show screen menguping_hud(ts_day_intel, ts_risk)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: [ts_risk]%%)":
            if renpy.random.randint(1, 100) <= ts_risk:
                jump telik_sandi_h1_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h1_mundur

    hide screen menguping_hud
    "Keringat dingin menetes ke dagu Sumarno. Ia tidak berani mengusapnya."
    kopral_pieter "(Merendahkan suara) Benar besok pagi kelurahan timur digeledah?"
    sersan_willem "Rumah demi rumah, perintah Kolonel. Kalau ada pemuda bersembunyi, bawa ke sini."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Penggeledahan kelurahan timur besok pagi")

    # Menu 4 (base 50%)
    $ ts_risk = menguping_risk(50, ts_warnings)
    show screen menguping_hud(ts_day_intel, ts_risk)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: [ts_risk]%%)":
            if renpy.random.randint(1, 100) <= ts_risk:
                jump telik_sandi_h1_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h1_mundur

    hide screen menguping_hud
    "Lampu petromaks berdesis. Sumarno nyaris bisa mendengar jantungnya sendiri."
    show prop daftar_buruan zorder 10 at prop_tengah with dissolve
    sersan_willem "(Mengeluarkan selembar kertas) Daftar dari Kolonel. Guru, pegawai kantor pos, kepala stasiun. Semua yang pernah bekerja untuk Republik."
    kopral_pieter "Guru sekolah rakyat dekat alun-alun, yang rumahnya berpagar kayu, sudah kabur ke gunung, Sersan."
    sersan_willem "Tidak masalah. Orang yang lari lebih mudah dicari daripada yang bersembunyi."
    "Sumarno membeku. Rumah berpagar kayu. Pak Guru."
    hide prop with dissolve
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Daftar buruan sipil Republik, termasuk Pak Guru")
    jump telik_sandi_h1_mundur

label telik_sandi_h1_ketahuan:
    hide screen menguping_hud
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
    hide screen menguping_hud
    $ intel += ts_day_intel
    if ts_day_intel >= 1:
        $ babak2_add_intel("Pergantian jaga pasar tepat tengah malam")
    if ts_day_intel >= 2:
        $ babak2_add_intel("Gang belakang pasar tidak diawasi")
    if ts_day_intel >= 3:
        $ babak2_add_intel("Konvoi logistik lusa, jalan lingkar timur sebelum subuh")
    if ts_day_intel >= 4:
        $ babak2_add_intel("Penggeledahan kelurahan timur besok pagi")
        $ babak2_add_keong("telik_sandi", 1)
        show prop keong2 zorder 10 at prop_kecil with dissolve
        "Di tepi parit saat merayap keluar, jemari Sumarno menyentuh sebuah cangkang keong utuh. Ia menyelipkannya ke saku dada."
        hide prop with dissolve
    if ts_day_intel >= 5:
        $ babak2_add_intel("Daftar buruan sipil Republik, termasuk Pak Guru")
    sumarno "(Batin) Cukup. Pulang membawa sedikit lebih baik daripada tidak pulang."
    "Ia merayap mundur lewat sela keranjang sampai bayangan Belanda lenyap di balik kabut."
    jump telik_sandi_h1_laporan

label telik_sandi_h1_laporan:
    # --- Scene 1.9 INT. Markas - Menjelang Subuh ---
    scene bg markas_subuh with dissolve
    if ts_infiltration_failed:
        $ babak2_record_grade("telik_sandi", 1, "Gagal")
        show badge gagal zorder 15 at badge_pojok with dissolve
        komandan_laskar muram "Kamu hidup. Itu kabar paling penting malam ini. Besok kita coba lagi."
        sumarno sedih "(Menunduk) Maaf, Komandan."
    elif ts_day_intel >= 5:
        $ babak2_record_grade("telik_sandi", 1, "Sempurna")
        show badge sempurna zorder 15 at badge_pojok with dissolve
        komandan_laskar "Lima catatan, tak satu pun meleset. Ada apa dengan wajahmu?"
        sumarno muram "Ada nama Pak Guru di daftar mereka, Komandan."
        komandan_laskar muram "Kosongkan setiap rumah yang tercatat sebelum fajar. Malam ini kamu menjadi mata kami, Marno."
    elif ts_day_intel >= 3:
        $ babak2_record_grade("telik_sandi", 1, "Cukup")
        show badge cukup zorder 15 at badge_pojok with dissolve
        komandan_laskar "Cukup. Berhenti di saat yang tepat juga sebuah keahlian. Jalur konvoi dan jadwal penggeledahan ini sangat berguna."
    else:
        $ babak2_record_grade("telik_sandi", 1, "Minim")
        show badge minim zorder 15 at badge_pojok with dissolve
        komandan_laskar "Sedikit, tapi benar. Yang serakah biasanya tidak pulang untuk melapor."

    hide badge with dissolve
    $ set_sumarno_kostum("dasar")
    return


# ==============================================================================
# HARI 2: "Senter di Tengah Kabut" (Sedang)
# ==============================================================================

label telik_sandi_hari_2:

    # --- Scene 2.0 INT. Markas, Bekas Penggilingan Padi - Malam ---
    $ set_sumarno_kostum("dasar")
    scene bg markas_malam with fade
    show figuran kelompok_laskar at figuran_api
    show efek_vignette zorder 5
    show kartu misi_telik_sandi_hari2 zorder 15 with dissolve
    pause 1.6
    hide kartu with dissolve
    "Hari 2 — Senter di Tengah Kabut."
    "Ibu Jamu mengikat bungkusan berisi perban dan kina ke dalam gendongan kain, lalu menimbunnya dengan setandan pisang."
    komandan_laskar "Mantri Karto menunggu di surau tua tepi sungai. Dua orang kita terkena pecahan meriam di lereng. Tanpa perban, lukanya membusuk. Rutenya lebih panjang dari kemarin, dan Belanda sudah mulai memakai senter."
    sumarno "Setelah itu, Komandan?"
    komandan_laskar "Pos komunikasi di bekas rumah dinas Asisten Residen. Dengarkan siapa bicara dengan siapa."

    # --- Scene 2A-1 EXT. Jalan Tepi Sungai - Malam (Misi Antar Logistik) ---
    $ set_sumarno_kostum("penyusup")
    scene bg jalan_sungai with dissolve
    show figuran patroli_tentara at figuran_malam
    show efek_kabut2 at kabut_geser(60.0)
    show efek_vignette zorder 5
    "Kabut lebih tipis malam ini. Kopral Gerrit berjalan mondar-mandir sambil menyapukan senter ke kiri dan kanan. Ia menoleh lebih sering, dan lebih cepat."
    "{i}(Gerrit membelakangi: tahan SPASI. Gerrit menoleh: lepas SPASI. Lima titik menuju surau.){/i}"
    sumarno tegang "(Batin) Lima titik sampai surau. Cahaya itu tidak mengenal ampun."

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
            show efek_vignette zorder 5
            "Surau tua itu hanya diterangi lampu minyak yang redup. Dua laskar terbaring di tikar, satu dengan kaki terbalut kain sarung yang sudah merah."
            mantri_karto "(Membuka bungkusan, mengembuskan napas) Kina dan perban. Tuhan masih menyisakan jalan."
            laskar_terluka "(Meringis, tersenyum) Anak muda, kamu lewat di bawah senter itu seperti bayangan."
            mantri_karto "Kamu membawa lebih dari perban, Nak. Kamu membawa alasan supaya mereka tetap hidup."
            $ intel += 1
            $ renpy.notify("Intel++ (Logistik berhasil terkirim)")
            if ts_warnings == 0:
                $ kewaspadaan += 10
                $ renpy.notify("Kewaspadaan++ (Antar Logistik tanpa peringatan)")
                laskar_terluka "Tak sekali pun senter itu mengenaimu? Setelah lukaku sembuh, ajari aku caranya."
        else:
            $ ts_warnings += 1
            if ts_warnings == 1:
                "Cahaya senter jatuh tepat di wajah Sumarno. Ia mematung, gendongan pisang terasa berat bagai batu."
                kopral_gerrit "Jam malam sudah lewat. Mau ke mana?"
                sumarno tegang "Cari pisang matang untuk Ibu yang sedang sakit, Tuan."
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
                sumarno muram "(Batin, menggigil) Mantri Karto pasti menunggu sampai fajar. Dan orang-orang yang terluka itu..."
                $ renpy.notify("Logistik gagal terkirim")

    # --- Scene 2B-1 EXT. Rumah Dinas Bekas Asisten Residen - Tengah Malam (Misi Menyusup) ---
    scene bg kolong_rumah_dinas with dissolve
    show efek_vignette zorder 5
    $ ts_day_intel = 0
    $ ts_infiltration_failed = False

    "Rumah besar bergaya kolonial itu kini dililit kabel yang merambat dari tiang di jalan lingkar. Sumarno bersembunyi di kolong teras panggung, tepat di bawah kursi tempat Letnan de Vries dan operator Jan duduk. Debu turun dari celah papan setiap kali kursi bergeser."

    soldat_jan "(Memutar engkol telepon) Hanya satu kabel ke Banyumas, Letnan, lewat tiang di jalan lingkar. Kalau putus, kita tuli."
    letnan_de_vries "Maka jangan sampai putus."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Satu-satunya kabel telepon militer lewat tiang jalan lingkar")

    # Menu 1 (base 10%)
    $ ts_risk = menguping_risk(10, ts_warnings)
    show screen menguping_hud(ts_day_intel, ts_risk)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: [ts_risk]%%)":
            if renpy.random.randint(1, 100) <= ts_risk:
                jump telik_sandi_h2_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h2_mundur

    hide screen menguping_hud
    "Sumarno menahan napas. Kursi di atasnya berderit, lalu diam."
    letnan_de_vries "Setelah isya ada dua operator berjaga. Lewat tengah malam tinggal kau seorang, Jan."
    soldat_jan "Dan siapa yang menjagaku?"
    letnan_de_vries "Senapanmu."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Lewat tengah malam hanya satu operator berjaga")

    # Menu 2 (base 20%)
    $ ts_risk = menguping_risk(20, ts_warnings)
    show screen menguping_hud(ts_day_intel, ts_risk)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: [ts_risk]%%)":
            if renpy.random.randint(1, 100) <= ts_risk:
                jump telik_sandi_h2_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h2_mundur

    hide screen menguping_hud
    "Seekor kecoak merayap di lengan Sumarno. Ia membiarkannya."
    soldat_jan "Laporan radio ke Semarang tiap pukul dua. Kolonel Mayer sendiri yang membacakan naskahnya."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Laporan radio harian pukul 02.00")

    # Menu 3 (base 35%)
    $ ts_risk = menguping_risk(35, ts_warnings)
    show screen menguping_hud(ts_day_intel, ts_risk)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: [ts_risk]%%)":
            if renpy.random.randint(1, 100) <= ts_risk:
                jump telik_sandi_h2_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h2_mundur

    hide screen menguping_hud
    "Keringat dingin menuruni punggung Sumarno. Papan di atasnya berderak."
    letnan_de_vries "Kolonel tidak sabar. Ia ingin meriam dipindah lebih dekat ke alun-alun. Dari sana jangkauan ke lereng lebih mudah."
    soldat_jan "Dan para pengungsi?"
    letnan_de_vries "Itu urusan mereka."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Meriam akan dipindah dekat alun-alun")

    # Menu 4 (base 50%)
    $ ts_risk = menguping_risk(50, ts_warnings)
    show screen menguping_hud(ts_day_intel, ts_risk)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: [ts_risk]%%)":
            if renpy.random.randint(1, 100) <= ts_risk:
                jump telik_sandi_h2_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h2_mundur

    hide screen menguping_hud
    "Lampu di atas bergoyang. Bayangan kaki kursi menari di wajah Sumarno."
    letnan_de_vries "(Membuka map) Perintah baru. Mulai fajar besok, tembakkan salvo ke lereng selatan setiap hari pukul lima. Kolonel ingin para pengungsi tak pernah tidur nyenyak."
    soldat_jan "Itu desa, Letnan. Ada anak-anak di sana."
    letnan_de_vries "Perintah Kolonel."
    "Sumarno meremas cangkang keong di saku dadanya sampai terasa sakit. Baseh. Ibu. Adik."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Tembakan artileri ke lereng selatan setiap fajar pukul 05.00")
    jump telik_sandi_h2_mundur

label telik_sandi_h2_ketahuan:
    hide screen menguping_hud
    $ ts_infiltration_failed = True
    "Pena Jan jatuh. Ia membungkuk memungutnya, dan matanya bertemu mata Sumarno lewat celah papan."
    soldat_jan "Letnan! Ada orang di bawah teras!"
    "Sepatu bot menghantam papan. Sebuah tembakan menembus lantai, sejengkal dari kaki Sumarno. Ia merangkak keluar lewat sisi sungai dan terjun ke selokan, menahan napas sampai teriakan di atas sana lenyap."
    $ renpy.notify("Menyusup gagal")
    jump telik_sandi_h2_laporan

label telik_sandi_h2_mundur:
    hide screen menguping_hud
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
        $ babak2_add_keong("telik_sandi", 1)
        show prop keong3 zorder 10 at prop_kecil with dissolve
        "Di tanah lembap dekat kolong teras, sebuah cangkang keong mengintip di antara lumut. Sumarno memungutnya cepat."
        hide prop with dissolve
    if ts_day_intel >= 5:
        $ telik_sandi_got_artileri_intel = True
        $ babak2_add_intel("Tembakan artileri ke lereng selatan setiap fajar pukul 05.00")
    "Sumarno merayap mundur perlahan di sela tiang, tanpa membuat sehelai debu pun jatuh. Di atas, percakapan terus berlanjut tanpa tahu telinga mereka pernah dicuri."
    jump telik_sandi_h2_laporan

label telik_sandi_h2_laporan:
    # --- Scene 2.9 INT. Markas - Menjelang Subuh ---
    scene bg markas_subuh with dissolve
    if ts_infiltration_failed:
        $ babak2_record_grade("telik_sandi", 2, "Gagal")
        show badge gagal zorder 15 at badge_pojok with dissolve
        komandan_laskar muram "Mereka tahu ada telinga di bawah teras mereka. Besok mereka lebih waspada, dan kita pun begitu."
    elif ts_day_intel >= 5:
        $ babak2_record_grade("telik_sandi", 2, "Sempurna")
        show badge sempurna zorder 15 at badge_pojok with dissolve
        komandan_laskar "Kabel, jam jaga, radio. Kita sudah cukup untuk membuat mereka tuli dan buta sekaligus. Tapi wajahmu bukan wajah orang yang senang."
        sumarno muram "Meriam itu menembak Baseh tiap fajar, Komandan. Ibu dan Adik ada di sana."
        komandan_laskar netral "Besok pilihanmu, Marno. Aku tidak akan mengikatmu."
    elif ts_day_intel >= 3:
        $ babak2_record_grade("telik_sandi", 2, "Cukup")
        show badge cukup zorder 15 at badge_pojok with dissolve
        komandan_laskar "Kabel dan jam jaga saja sudah sangat berharga. Kamu tahu kapan harus berhenti."
    else:
        $ babak2_record_grade("telik_sandi", 2, "Minim")
        show badge minim zorder 15 at badge_pojok with dissolve
        komandan_laskar "Satu keping lebih baik daripada nol. Besok kita tambah."

    hide badge with dissolve
    $ set_sumarno_kostum("dasar")
    return


# ==============================================================================
# HARI 3: "Di Bawah Atap yang Runtuh" (Sulit)
# ==============================================================================

label telik_sandi_hari_3:

    # --- Scene 3.0 INT. Markas, Bekas Penggilingan Padi - Malam ---
    $ set_sumarno_kostum("dasar")
    scene bg markas_malam with fade
    show figuran kelompok_laskar at figuran_api
    show efek_vignette zorder 5
    show kartu misi_telik_sandi_hari3 zorder 15 with dissolve
    pause 1.6
    hide kartu with dissolve
    "Hari 3 — Di Bawah Atap yang Runtuh."
    komandan_laskar "Dua karung beras dan garam untuk pejuang di pos hutan. Tiga hari mereka hanya makan daun singkong. Penjaga di jalan raya malam ini Sersan Willem. Ia tidak malas seperti Hendrik dan tidak mudah ditipu seperti Gerrit."
    sumarno "Dan setelahnya?"
    komandan_laskar muram "Tempat paling berbahaya di seluruh kota: Gedung Pemerintahan. Markas Kolonel Mayer."

    if chapter_2_route == "with_laskar":
        sumarno muram "(Pelan) Gedung itu... saya yang menyalakan apinya."
        komandan_laskar netral "Maka kamu tahu setiap sudutnya. Itu keuntungan kita."
    else:
        sumarno "Dulu saya sering lewat di depan gedung itu sepulang sekolah."
        komandan_laskar netral "Kalau begitu kamu hafal lorongnya. Itu keuntungan kita."

    # --- Scene 3A-1 EXT. Jalan Raya Menuju Hutan - Malam (Misi Antar Logistik) ---
    $ set_sumarno_kostum("penyusup")
    scene bg jalan_raya_hutan with dissolve
    show figuran patroli_tentara at figuran_malam
    show efek_kabut2 at kabut_geser(55.0)
    show efek_vignette zorder 5
    "Sersan Willem berdiri tegap di tengah jalan, tidak bersandar, tidak menguap. Kepalanya bergerak cepat ke kiri dan kanan seperti burung hantu, dan ia menoleh dengan jeda yang tak bisa ditebak."
    "{i}(Willem membelakangi: tahan SPASI. Willem menoleh: lepas SPASI. Tujuh titik menuju hutan.){/i}"
    sumarno tegang "(Batin) Tujuh titik. Satu langkah salah dan beras ini jadi umpan, bukan makanan."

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
            show figuran kelompok_laskar at figuran_malam
            show efek_vignette zorder 5
            "Suara burung hantu, dua pendek, satu panjang. Dari balik pepohonan muncul Pasukan Laskar, teman lama Sumarno, bersama seorang prajurit TNI berseragam compang-camping."
            pasukan_laskar "Beras! Tiga hari kami makan daun singkong, No. Rasanya mulai seperti dendam."
            prajurit_tni "Anak kota, hari ini kamu menghidupi satu regu."
            "Sumarno tersenyum lelah. Dalam hati ia teringat bubur encer di dapur umum Baseh, dan semangkuk kecil yang Adik sodorkan ke tangannya."
            $ intel += 1
            $ renpy.notify("Intel++ (Logistik berhasil terkirim)")
            if ts_warnings == 0:
                $ kewaspadaan += 10
                $ renpy.notify("Kewaspadaan++ (Antar Logistik tanpa peringatan)")
                prajurit_tni "Willem terkenal tak bisa dikelabui. Kamu lewat tepat di bawah hidungnya?"
        else:
            $ ts_warnings += 1
            if ts_warnings == 1:
                "Senter Willem menghantam tubuh Sumarno yang terbungkuk memanggul karung."
                sersan_willem "Berhenti! Mau ke mana?"
                sumarno tegang "Selamatan, Tuan. Orang tua saya meninggal, ini beras untuk tahlilan."
                sersan_willem "Di jam segini?"
                sumarno "Kami tak berani siang hari, Tuan."
                "Willem terdiam cukup lama."
                sersan_willem "Jalan. Cepat."
                $ renpy.notify("Peringatan 1/2")
            elif ts_warnings == 2:
                "Willem mengikuti langkah Sumarno dan menusuk karung dengan ujung bayonet. Butir beras berderak jatuh."
                sersan_willem "Selamatan sebanyak ini? Siapa yang meninggal, satu kampung?"
                sumarno tegang "(Menahan suara agar tidak gemetar) Nenek saya, Tuan. Tamunya banyak."
                sersan_willem "(Menatap tajam) Aku mengingat wajahmu, Nak."
                $ renpy.notify("Peringatan 2/2 — Satu kesalahan lagi berarti gagal.")
            else:
                $ ts_logistics_done = True
                sersan_willem "Selamatan tidak membawa karung beras ke arah hutan."
                "Willem menarik pelatuk. Sebuah tembakan peringatan membelah kabut. Sumarno melempar karung dan melompat ke parit, berlari membungkuk di antara semak sampai suara sepatu bot memudar."
                sumarno muram "(Batin, terengah) Tiga hari mereka makan daun singkong... dan aku membiarkan beras itu jatuh."
                $ renpy.notify("Logistik gagal terkirim")

    # --- Scene 3B-1 INT. Gedung Pemerintahan, Lantai Dua - Tengah Malam (Misi Menyusup) ---
    scene bg gedung_lantai2 with dissolve
    show efek_vignette zorder 5
    $ ts_day_intel = 0
    $ ts_infiltration_failed = False

    "Atap gedung itu sudah runtuh sebagian, dan bulan menyorot langsung ke meja besar berisi peta. Sumarno meringkuk di balik rangka tangga hangus, hanya selebar tangan dari kaki Kolonel Mayer. Aroma bensin lama masih melekat di kayu yang gosong."

    kolonel_mayer muram "(Dingin) Dua pekan sudah. Tak satu pun pejuang tertangkap. Kota ini kuburan, tapi kuburan tidak meninggalkan jejak sepatu."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Belanda mencurigai ada jaringan di dalam kota")

    # Menu 1 (base 10%)
    $ ts_risk = menguping_risk(10, ts_warnings)
    show screen menguping_hud(ts_day_intel, ts_risk)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: [ts_risk]%%)":
            if renpy.random.randint(1, 100) <= ts_risk:
                jump telik_sandi_h3_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h3_mundur

    hide screen menguping_hud
    "Sumarno menahan napas. Abu halus turun dari langit-langit dan hinggap di rambutnya."
    kolonel_mayer "Panggil Sersan Willem. Mulai besok ia memeriksa setiap pembawa bakul dan karung di jalan raya. Tidak ada yang lewat tanpa diperiksa."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Pemeriksaan ketat di jalan raya mulai besok")

    # Menu 2 (base 20%)
    $ ts_risk = menguping_risk(20, ts_warnings)
    show screen menguping_hud(ts_day_intel, ts_risk)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: [ts_risk]%%)":
            if renpy.random.randint(1, 100) <= ts_risk:
                jump telik_sandi_h3_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h3_mundur

    hide screen menguping_hud
    "Sebuah kerikil bergulir dari reruntuhan. Mayer berhenti sebentar, lalu kembali menekuni peta."
    kolonel_mayer "(Menunjuk peta dengan tongkat) Baseh dulu. Lalu Karangnangka, Dawuhan Wetan, Windujaya. Satu desa setiap hari, sampai mereka turun sendiri."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Urutan sasaran artileri, dimulai dari Baseh")

    # Menu 3 (base 35%)
    $ ts_risk = menguping_risk(35, ts_warnings)
    show screen menguping_hud(ts_day_intel, ts_risk)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: [ts_risk]%%)":
            if renpy.random.randint(1, 100) <= ts_risk:
                jump telik_sandi_h3_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h3_mundur

    hide screen menguping_hud
    "Sumarno menggenggam cangkang keong di dadanya sampai buku jarinya memutih."
    letnan_de_vries "Amunisi sitaan peninggalan Inggris dan Jepang, dua puluh lima ton, masih di gudang belakang gedung ini."
    kolonel_mayer "Cukup untuk sebulan penuh. Tambah penjagaannya."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Gudang amunisi dua puluh lima ton di belakang gedung")

    # Menu 4 (base 50%)
    $ ts_risk = menguping_risk(50, ts_warnings)
    show screen menguping_hud(ts_day_intel, ts_risk)
    menu:
        "Tetap, dengarkan lagi (Risiko terlihat: [ts_risk]%%)":
            if renpy.random.randint(1, 100) <= ts_risk:
                jump telik_sandi_h3_ketahuan
        "Mundur pelan-pelan":
            jump telik_sandi_h3_mundur

    hide screen menguping_hud
    "Korek api menyala. Bau tembakau memenuhi ruangan. Kolonel Mayer berbicara pelan, hampir seperti bergumam pada dirinya sendiri."
    kolonel_mayer muram "Seorang penjual jamu. Tiga malam berturut-turut ia mengunjungi pos-pos kita. Orang yang hanya membawa botol seharusnya tidak sering duduk dekat meja jaga."
    letnan_de_vries "Kita tangkap, Kolonel?"
    kolonel_mayer "Belum. Awasi saja. Orang seperti itu selalu membawa kita ke sarangnya."
    "Sumarno membeku. Ibu Jamu."
    $ ts_day_intel += 1
    $ renpy.notify("Intel++: Ibu Jamu sedang diawasi Belanda")
    jump telik_sandi_h3_mundur

label telik_sandi_h3_ketahuan:
    hide screen menguping_hud
    $ ts_infiltration_failed = True
    "Tumit Sumarno menyenggol serpihan arang. Bunyinya kecil, tapi cukup."
    kolonel_mayer "(Tanpa menoleh, suaranya datar) Ada tikus di bawah tangga."
    letnan_de_vries "Saya tembak, Kolonel?"
    kolonel_mayer "Tidak. Hidup-hidup. Tikus yang hidup bisa ditanyai."
    "Sumarno melompat dan berlari menyusuri lorong yang ia hafal di luar kepala, melewati pintu yang sudah roboh, menuruni tangga belakang, dan menghilang ke dalam kabut sementara perintah menggema di belakangnya."
    $ renpy.notify("Menyusup gagal")
    jump telik_sandi_h3_laporan

label telik_sandi_h3_mundur:
    hide screen menguping_hud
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
        $ babak2_add_keong("telik_sandi", 1)
        show prop keong3 zorder 10 at prop_kecil with dissolve
        "Di dasar tangga belakang yang lembap, Sumarno melihat sebuah cangkang keong terselip di dekat saluran air dan membawanya pulang."
        hide prop with dissolve
    if ts_day_intel >= 5:
        $ babak2_add_intel("Ibu Jamu sedang diawasi Belanda")
    "Sumarno mundur selangkah demi selangkah, mengikuti bayangan reruntuhan sampai tangga belakang menelannya. Di lantai dua, Mayer masih menunduk di atas peta, tidak pernah tahu betapa dekat telinga musuh dari napasnya."
    jump telik_sandi_h3_laporan

label telik_sandi_h3_laporan:
    # --- Scene 3.9 INT. Markas - Menjelang Subuh ---
    scene bg markas_subuh with dissolve
    if ts_infiltration_failed:
        $ babak2_record_grade("telik_sandi", 3, "Gagal")
        show badge gagal zorder 15 at badge_pojok with dissolve
        komandan_laskar muram "Mayer tahu ada tikus di rumahnya. Ia akan memperketat penjagaan, dan kita harus lebih berhati-hati."
        sumarno sedih "(Pelan, menggenggam cangkang keong) Maaf, Komandan. Marno akan lebih baik."
    elif ts_day_intel >= 5:
        $ babak2_record_grade("telik_sandi", 3, "Sempurna")
        show badge sempurna zorder 15 at badge_pojok with dissolve
        $ telik_sandi_ibu_jamu_warned = True
        komandan_laskar "Dua puluh lima ton amunisi, urutan sasaran meriam, dan pemeriksaan jalan raya. Kamu membawa pulang lebih dari satu orang bisa membawa, Marno."
        sumarno tegang "Ada satu lagi, Komandan. Ibu Jamu sedang diawasi Kolonel Mayer."
        "Ibu Jamu terdiam sejenak, lalu tersenyum tipis sambil membereskan botol-botolnya."
        ibu_jamu "Kalau begitu malam ini penjual jamu pensiun. Terima kasih sudah mengingatkan, Nak."
    elif ts_day_intel >= 3:
        $ babak2_record_grade("telik_sandi", 3, "Cukup")
        show badge cukup zorder 15 at badge_pojok with dissolve
        komandan_laskar "Jalur artileri dan gudang amunisi itu sangat berarti. Berhati-hatilah, mulai besok jalan raya diperiksa lebih ketat."
    else:
        $ babak2_record_grade("telik_sandi", 3, "Minim")
        show badge minim zorder 15 at badge_pojok with dissolve
        komandan_laskar "Cukup untuk tahu mereka curiga. Dan cukup untuk tahu kita harus lebih pintar lagi."

    hide badge with dissolve
    $ set_sumarno_kostum("dasar")
    return
