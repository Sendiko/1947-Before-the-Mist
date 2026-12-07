# Bab 6: Penyergapan / Guerilla Warfare (Narasi, Dialog, dan Mekanik Gameplay)

default semangat_juang = 0
default rampasan = 0
default penyergapan_got_obat_h2 = False
default penyergapan_bonus_tokens = 0

default gw_warnings = 0
default gw_silenced = 0
default gw_sergap_failed = False
default gw_day_loot = 0
default gw_jarah_failed = False
default gw_guard_idx = 0
default gw_risk = 15

init python:
    def jarah_risk(base_risk, silenced_count):
        """Reduce base risk by 5 percentage points per guard silenced by Sumarno (min 5%)."""
        return max(5, base_risk - silenced_count * 5)

    class SergapPenjagaState:
        """Minimal state machine for the Sergap Penjaga timing + struggle minigame."""

        def __init__(self, guard_index, total_guards, difficulty="mudah", warnings=0, silenced=0):
            self.guard_index = guard_index
            self.total_guards = total_guards
            self.warnings = warnings
            self.silenced = silenced
            self.phase = "approach"  # "approach" or "struggle"
            self.result = None

            # Random direction: 1 (left -> right) or -1 (right -> left)
            self.direction = renpy.random.choice([1, -1])

            # Difficulty presets: (approach_duration, struggle_duration, struggle_gain)
            presets = {
                "mudah":  (3.4, 3.0, 18.0),
                "sedang": (2.6, 2.5, 15.0),
                "sulit":  (2.0, 2.2, 13.0),
            }
            self.approach_duration, self.struggle_max, self.struggle_gain = presets.get(
                difficulty, presets["mudah"]
            )

            self.elapsed = 0.0
            self.ring_remaining = 1.0
            self.guard_xalign = 0.05 if self.direction == 1 else 0.95
            self.zone = "red"  # "red", "yellow", "green"

            self.struggle_progress = 0.0
            self.struggle_timer = self.struggle_max

        def _update_zone(self):
            ratio = self.elapsed / self.approach_duration
            if ratio < 0.45:
                self.zone = "red"
            elif ratio < 0.72:
                self.zone = "yellow"
            else:
                self.zone = "green"

        def tick(self, dt):
            if self.result is not None:
                return self.result

            if self.phase == "approach":
                self.elapsed += dt
                ratio = min(1.0, self.elapsed / self.approach_duration)
                self.ring_remaining = max(0.0, 1.0 - ratio)
                if self.direction == 1:
                    self.guard_xalign = 0.05 + 0.90 * ratio
                else:
                    self.guard_xalign = 0.95 - 0.90 * ratio
                self._update_zone()

                if self.elapsed >= self.approach_duration:
                    self.result = "missed"
                    return self.result

            elif self.phase == "struggle":
                self.struggle_timer -= dt
                if self.struggle_timer <= 0.0:
                    self.struggle_timer = 0.0
                    self.result = "yellow_fail"
                    return self.result

            return None

        def press_space(self):
            if self.result is not None:
                return self.result

            if self.phase == "approach":
                if self.zone == "red":
                    self.result = "red"
                    return self.result
                elif self.zone == "green":
                    self.result = "green"
                    return self.result
                else:
                    # Enter struggle phase on yellow
                    self.phase = "struggle"
                    self.struggle_progress = self.struggle_gain
                    self.struggle_timer = self.struggle_max
                    return None

            elif self.phase == "struggle":
                self.struggle_progress = min(100.0, self.struggle_progress + self.struggle_gain)
                if self.struggle_progress >= 100.0:
                    self.result = "yellow_win"
                    return self.result
                return None

            return None

    def sergap_tick(state, dt=0.04):
        res = state.tick(dt)
        if res is not None:
            renpy.end_interaction(res)
        else:
            renpy.restart_interaction()

    def sergap_press_space(state):
        res = state.press_space()
        if res is not None:
            renpy.end_interaction(res)
        else:
            renpy.restart_interaction()


screen sergap_penjaga_minigame(state):
    modal True

    key "K_SPACE" action Function(sergap_press_space, state)
    timer 0.04 repeat True action Function(sergap_tick, state, 0.04)

    ## Tampilan: kit minigame (src/images/minigame_ui.rpy)
    $ _spasi = bool(_pg.key.get_pressed()[_pg.K_SPACE])
    $ _senter = state.approach_duration < 3.0
    $ _arah = "kanan" if state.direction == 1 else "kiri"
    $ _penjaga = "penjaga_jalan_%s%s" % (_arah, "_senter" if _senter else "")
    $ _cincin = {"red": "cincin_merah", "yellow": "cincin_kuning", "green": "cincin_hijau"}[state.zone]

    frame:
        style "mg_panel"
        xalign 0.5
        yalign 0.55
        xsize 1000

        vbox:
            spacing 16
            xfill True

            hbox:
                xfill True
                vbox:
                    text "PENYERGAPAN  ·  PENJAGA [state.guard_index]/[state.total_guards]" style "mg_label"
                    text "Sergap Penjaga" style "mg_judul"
                hbox:
                    xalign 1.0
                    yalign 0.5
                    spacing 18
                    add "ikon_terbungkam" zoom 0.6 yalign 0.5
                    text "[state.silenced]" style "mg_judul" yalign 0.5
                    add ("peringatan_%d" % min(2, state.warnings)) yalign 0.5

            if state.phase == "approach":
                # Jalur patroli: penjaga melintas, cincin menyusut di atasnya
                fixed:
                    xalign 0.5
                    xysize (840, 240)
                    add "jalur_patroli" yalign 1.0
                    add _cincin pos (int(state.guard_xalign * 840), 130) anchor (0.5, 0.5) zoom (0.35 + 0.65 * state.ring_remaining)
                    add _penjaga pos (int(state.guard_xalign * 840), 200) anchor (0.5, 1.0) zoom 1.4

                if state.zone == "red":
                    text "Cincin merah: terlalu dini. Tunggu..." style "mg_isi" xalign 0.5 color "#ff8a6a"
                elif state.zone == "yellow":
                    text "Cincin kuning: SPASI sekarang berarti pergumulan" style "mg_isi" xalign 0.5 color "#e9c27a"
                else:
                    text "Cincin hijau: TEKAN SPASI SEKARANG!" style "mg_isi" size 32 xalign 0.5 color "#c6d4b0"

                hbox:
                    xalign 0.5
                    spacing 20
                    add ("tombol_spasi_tekan" if _spasi else "tombol_spasi") yalign 0.5
                    text "Biarkan lewat kalau ragu" style "mg_isi" size 22 yalign 0.5 color "#bdb3a6"

            else:
                text "Pergumulan! Tekan SPASI berkali-kali!" style "mg_isi" size 34 xalign 0.5 color "#e9c27a"
                hbox:
                    xalign 0.5
                    spacing 30
                    add "cincin_kuning" zoom 0.6 yalign 0.5 at mg_kedip
                    vbox:
                        yalign 0.5
                        spacing 10
                        text "Kekuatan" style "mg_label"
                        bar value state.struggle_progress range 100.0 style "mg_bar" xsize 560 ysize 22
                        text "Waktu" style "mg_label"
                        bar value state.struggle_timer range state.struggle_max style "mg_bar" xsize 560
                add ("tombol_spasi_tekan" if _spasi else "tombol_spasi") xalign 0.5


# ==============================================================================
# ENTRY POINT BAB 6: PENYERGAPAN (GUERILLA WARFARE)
# ==============================================================================

label penyergapan:
    jump babak2_hub


# ==============================================================================
# HARI 1: "Rel Mati" (Mudah)
# ==============================================================================

label penyergapan_hari_1:

    # --- Scene 1.0 INT. Markas, Bekas Penggilingan Padi - Malam ---
    $ kostum_sumarno = "dasar"
    scene bg markas_malam with fade
    show kartu misi_penyergapan_hari1 with dissolve
    pause 2.0
    hide kartu with dissolve
    "Komandan Laskar membentangkan peta karung di atas mesin penggiling. Ujung rantingnya berhenti di sebuah garis hitam di pinggir kota, bekas rel cabang Pabrik Gula."
    komandan_laskar "Belanda memarkir lima gerbong di rel mati ini. Menunggu truk dari pos pasar untuk mengangkutnya. Penjaganya cuma dua, dan mereka bosan."
    pasukan_laskar "Aku yang menemanimu malam ini, No. Kita kerjakan dalam dua tahap. Sunyikan dulu penjaganya, baru jarah gerbongnya."
    "Komandan menyodorkan sebilah belati bersarung kain. Sumarno menerimanya dengan kedua tangan, tapi tidak langsung menggenggam gagangnya."
    sumarno "(Pelan) Saya belum pernah..."
    komandan_laskar "Tidak ada yang pernah, Marno. Dan tidak ada yang siap. Kita tidak merayakan ini. Kita menyelesaikannya."
    komandan_laskar "Ingat satu hal. Semakin sedikit penjaga yang berdiri, semakin sedikit mata yang melihatmu di gerbong. Kerjakan yang pertama dengan baik, yang kedua jadi lebih mudah."
    "Sumarno menyelipkan belati ke ikat pinggangnya. Tangannya yang lain menyentuh cangkang keong di saku dada."
    $ kostum_sumarno = "penyusup"
    sumarno "(Batin) Janji yang bisa kamu tepati saja, No."

    # --- Scene 1A-1 EXT. Rel Mati, Bekas Pabrik Gula - Malam (Misi Sergap Penjaga) ---
    scene bg rel_mati with dissolve
    "Kabut menggantung rendah di antara rangka pabrik yang hangus. Dari balik tumpukan bantalan rel, Sumarno dan temannya mengintip. Dua siluet penjaga berjalan bergantian di sepanjang rel, senapan tersampir malas."
    "{i}(Siluet penjaga melintas dari kiri atau kanan secara acak. Lingkaran menyusut di atas kepalanya: Merah, Kuning, Hijau. Tekan SPASI. Total 2 penjaga.){/i}"
    pasukan_laskar "(Berbisik) Tunggu sampai ia lewat di depan kita. Jangan bergerak waktu cincinnya masih merah."
    sumarno "(Batin) Seperti menunggu angin untuk layangan Adik. Terlalu cepat, jatuh. Terlalu lambat, putus."

    $ gw_warnings = 0
    $ gw_silenced = 0
    $ gw_sergap_failed = False
    $ gw_guard_idx = 0

    while gw_guard_idx < 2 and not gw_sergap_failed:
        $ gw_guard_idx += 1
        $ _gw_state = SergapPenjagaState(gw_guard_idx, 2, "mudah", gw_warnings, gw_silenced)
        call screen sergap_penjaga_minigame(_gw_state)
        $ _gw_res = _return

        if _gw_res == "green":
            $ gw_silenced += 1
            "Sumarno melangkah tepat di belakang bayangan itu. Satu gerakan, satu tangan membekap, satu tarikan napas. Tubuh itu merosot pelan ke tanah tanpa suara. Sumarno memejamkan mata sejenak, lalu menariknya ke balik bantalan rel."
            $ renpy.notify("Penjaga terbungkam. Risiko jarah -5%")
        elif _gw_res == "yellow_win":
            $ gw_silenced += 1
            "Penjaga itu sempat menyikut perutnya. Sumarno menggertakkan gigi, mengunci leher lawannya dengan seluruh tenaganya sampai perlawanan itu mereda. Napasnya terengah, kedua tangannya gemetar."
            $ renpy.notify("Penjaga terbungkam. Risiko jarah -5%")
        elif _gw_res == "missed":
            "Penjaga itu melintas begitu saja di balik kabut tanpa sempat disergap."
        else:
            $ gw_warnings += 1
            if gw_warnings == 1:
                "Sumarno melompat terlalu cepat, penjaga itu berbalik dan hampir berteriak. Dari kegelapan, Pasukan Laskar menerjang dan membekap mulutnya sampai tubuh itu lemas."
                pasukan_laskar "(Berbisik, tajam) Tunggu cincinnya hijau, No! Kali ini aku bantu. Jangan ulangi."
                $ renpy.notify("Peringatan 1/2")
            elif gw_warnings == 2:
                "Lagi-lagi Sumarno bergerak sebelum waktunya. Penjaga itu terhuyung dan menarik napas untuk berteriak. Pasukan Laskar sekali lagi muncul di belakangnya."
                pasukan_laskar "(Berbisik, rahangnya mengeras) Dua kali, No. Kalau terjadi sekali lagi, kita mundur. Aku tidak mau mati di rel ini."
                $ renpy.notify("Peringatan 2/2 — Satu kesalahan lagi berarti gagal.")
            else:
                $ gw_sergap_failed = True
                "Penjaga itu berteriak sebelum tangan siapa pun sempat membungkamnya."
                soldat_dirk "Alarm! Ada orang di rel!"
                "Peluit meraung. Senapan dikokang. Pasukan Laskar menarik lengan Sumarno dan menyeretnya ke dalam kabut. Mereka berlari di antara reruntuhan pabrik sampai suara sepatu bot menjauh."
                pasukan_laskar "(Terengah) Gerbong itu tidak mungkin kita sentuh malam ini. Bagaimana, No?"
                sumarno "(Batin) Marno terlalu terburu-buru..."
                $ renpy.notify("Sergap gagal")

    if not gw_sergap_failed:
        "Kedua siluet sudah tidak ada. Rel mati itu hening, hanya terdengar embusan angin di antara besi hangus. Lima gerbong berdiri berjajar dalam kabut, bagai barisan hantu."
        pasukan_laskar "(Menepuk bahu Sumarno) Bagus, No. Sekarang giliran gerbongnya."
        if gw_warnings == 0 and gw_silenced == 2:
            $ semangat_juang += 1
            $ renpy.notify("Semangat Juang++ (Sergap sempurna)")
            pasukan_laskar "Tanpa satu pun kesalahan? Hari pertama? Aku mulai takut padamu, No."

    # --- Scene 1B-1 EXT. Gerbong Kereta, Rel Mati - Tengah Malam (Misi Jarah Gerbong) ---
    scene bg dalam_gerbong with dissolve
    $ gw_day_loot = 0
    $ gw_jarah_failed = False

    "Sumarno memanjat ke atas gerbong pertama. Pasukan Laskar berjaga di bawah, mengawasi kabut. Gerbong kayu itu berbau besi dan debu arang."
    if gw_sergap_failed:
        "Dari kejauhan masih terdengar peluit dan langkah sepatu bot yang berkeliling. Sumarno bergerak lebih berhati-hati."

    # Gerbong 1 (gratis)
    "Gerbong pertama berisi tumpukan batubara. Sumarno terdiam. Cangkang keong, kereta api, gerbong batubara. Ia hampir tersenyum. Di bawah batu hitam itu, terselip berpeti-peti ransum biskuit."
    sumarno "(Batin) Seandainya Adik melihat ini. Gerbong batubaranya akhirnya ada isinya."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Ransum biskuit")

    # Menu 1 (base 15%)
    $ gw_risk = jarah_risk(15, gw_silenced)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h1_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h1_mundur

    "Gerbong kedua berderit ketika pintunya digeser. Di dalamnya, kaleng-kaleng susu dan sarden tersusun rapi. Tidak ada yang menoleh."
    pasukan_laskar "(Berbisik dari bawah) Cepat, No. Jangan serakah di satu tempat."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Kaleng susu dan sarden")

    # Menu 2 (base 40%)
    $ gw_risk = jarah_risk(40, gw_silenced)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h1_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h1_mundur

    "Di gerbong ketiga, Sumarno menemukan gulungan selimut wol. Ia mengusap bahannya, teringat para pengungsi yang menggigil di bawah tenda terpal Baseh."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Selimut wol")

    # Menu 3 (base 65%)
    $ gw_risk = jarah_risk(65, gw_silenced)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h1_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h1_mundur

    "Gerbong keempat lebih sempit. Karung garam dan gula merah ditumpuk sampai atap. Sebatang bambu bergeser di bawah kakinya, berderak pelan."
    sumarno "(Batin) Jangan sekarang. Jangan sekarang."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Garam dan gula")

    # Menu 4 (base 90%)
    $ gw_risk = jarah_risk(90, gw_silenced)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h1_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h1_mundur

    "Gerbong kelima dikunci dengan gembok besar. Sumarno mengganjal pengungkit di antara palang dan menekannya perlahan, menahan bunyi. Gembok itu terlepas. Di dalam, peti-peti kayu bertuliskan huruf asing berjajar rapat. Satu peti terbuka sedikit, menampakkan kilau laras senapan."
    sumarno "(Batin, nyaris tak bersuara) Dua penjaga untuk ini? Mereka benar-benar remeh pada kita."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Peti senapan dan amunisi")
    jump penyergapan_h1_mundur

label penyergapan_h1_ketahuan:
    $ gw_jarah_failed = True
    "Sebuah peti terlepas dari tumpukan dan menghantam lantai gerbong. Bunyinya seperti dentuman."
    soldat_bram "(Dari kejauhan) Wie is daar? Siapa di sana?"
    if gw_silenced < 2:
        "Senter menyapu rel. Pasukan Laskar menarik Sumarno turun dan keduanya berlari menyusuri parit."
    else:
        "Truk patroli yang baru datang menyoroti rel dengan lampu depannya. Pasukan Laskar menarik Sumarno turun dan keduanya berlari menyusuri parit."
    "Sumarno tiba di markas dengan tangan kosong dan jantung berdentum."
    $ renpy.notify("Jarah gagal. Rampasan hilang")
    jump penyergapan_h1_laporan

label penyergapan_h1_mundur:
    $ rampasan += gw_day_loot
    if gw_day_loot >= 1:
        $ babak2_add_loot("ransum")
    if gw_day_loot >= 2:
        $ babak2_add_loot("susu_sarden")
    if gw_day_loot >= 3:
        $ babak2_add_loot("selimut")
    if gw_day_loot >= 4:
        $ babak2_add_loot("garam")
    if gw_day_loot >= 5:
        $ babak2_add_loot("senjata")
        $ babak2_add_keong("penyergapan", 1)
    sumarno "(Batin) Cukup. Yang sudah di tangan lebih baik daripada yang masih di gerbong."
    "Ia melompat turun dan memberi isyarat. Keduanya memanggul hasil rampasan dan menghilang bersama kabut sebelum truk pengangkut tiba."
    jump penyergapan_h1_laporan

label penyergapan_h1_laporan:
    # --- Scene 1.9 INT. Markas - Menjelang Subuh ---
    scene bg markas_subuh with dissolve
    if gw_jarah_failed:
        $ babak2_record_grade("penyergapan", 1, "Gagal")
        komandan_laskar "Kamu hidup, itu yang terpenting. Besok kita coba lagi."
        sumarno "(Menunduk) Maaf, Komandan."
    elif gw_day_loot >= 5:
        $ babak2_record_grade("penyergapan", 1, "Sempurna")
        komandan_laskar "Lima gerbong, tak satu pun tersisa. Truk mereka besok akan mengangkut angin."
        sumarno "(Menunduk) Tapi dua orang itu, Komandan..."
        komandan_laskar "Aku tahu, Marno. Besok malam, jumlahnya lebih banyak. Kamu boleh membenci ini. Jangan sampai kamu terbiasa."
    elif gw_day_loot >= 3:
        $ babak2_record_grade("penyergapan", 1, "Cukup")
        komandan_laskar "Cukup. Tahu kapan berhenti adalah bagian dari bertarung."
    else:
        $ babak2_record_grade("penyergapan", 1, "Minim")
        komandan_laskar "Sedikit, tapi cukup untuk makan beberapa hari. Yang serakah biasanya tidak pulang."

    return


# ==============================================================================
# HARI 2: "Cahaya Senter" (Sedang)
# ==============================================================================

label penyergapan_hari_2:

    # --- Scene 2.0 INT. Markas, Bekas Penggilingan Padi - Malam ---
    $ kostum_sumarno = "penyusup"
    scene bg markas_malam with fade
    show kartu misi_penyergapan_hari2 with dissolve
    pause 2.0
    hide kartu with dissolve
    komandan_laskar "Malam ini Emplasemen Darurat di Jalan Lingkar Timur. Lima gerbong baru dari pelabuhan utara, empat penjaga, dan semuanya membawa senter."
    pasukan_laskar "Mereka jalan lebih cepat dan lebih rapat. Kalau salah menghitung, kita dikepung dari dua sisi."
    sumarno "Dan gerbongnya, Komandan?"
    komandan_laskar "Obat, kabel, peluru. Kita butuh semuanya. Empat penjaga, empat kali kesempatan. Gunakan dengan benar."

    if babak2_has_intel("Satu-satunya kabel telepon militer lewat tiang jalan lingkar") or telik_sandi_got_kabel_intel:
        sumarno "Kabel di jalan lingkar itu, Komandan. Satu-satunya jalur telepon mereka ke Banyumas."
        komandan_laskar "Dan sekarang kita punya kesempatan mencuri gulungan cadangannya. Tanpa cadangan, kalau kabel itu putus, mereka tuli."

    # --- Scene 2A-1 EXT. Emplasemen Darurat, Jalan Lingkar Timur - Malam (Misi Sergap Penjaga) ---
    scene bg emplasemen with dissolve
    "Kabut lebih tipis dari semalam. Empat siluet berjalan bolak-balik di antara gerbong, cahaya senter menyapu ke segala arah. Jarak antar penjaga lebih rapat, dan langkah mereka lebih cepat."
    "{i}(Total 4 penjaga. Lingkaran menyusut lebih cepat dari Hari 1.){/i}"
    pasukan_laskar "(Berbisik) Dengar baik-baik. Mereka tidak akan memberi kita waktu panjang. Perhatikan cincinnya."
    sumarno "(Batin) Empat. Aku tidak mau menghitungnya, tapi aku harus."

    $ gw_warnings = 0
    $ gw_silenced = 0
    $ gw_sergap_failed = False
    $ gw_guard_idx = 0

    while gw_guard_idx < 4 and not gw_sergap_failed:
        $ gw_guard_idx += 1
        $ _gw_state = SergapPenjagaState(gw_guard_idx, 4, "sedang", gw_warnings, gw_silenced)
        call screen sergap_penjaga_minigame(_gw_state)
        $ _gw_res = _return

        if _gw_res == "green":
            $ gw_silenced += 1
            "Cahaya senter bergeser ke kiri. Sumarno menyelinap dari kanan, membekap, dan menahan tubuh itu agar senter di tangannya tidak jatuh menghantam batu."
            $ renpy.notify("Penjaga terbungkam. Risiko jarah -5%")
        elif _gw_res == "yellow_win":
            $ gw_silenced += 1
            "Penjaga itu melawan lebih keras dari yang Sumarno bayangkan. Senter terlempar dan berguling, cahayanya berputar liar. Sumarno menahan sampai semuanya berhenti. Prajurit TNI menyambar senter dan mematikannya sebelum ada yang sempat menoleh."
            $ renpy.notify("Penjaga terbungkam. Risiko jarah -5%")
        elif _gw_res == "missed":
            "Penjaga itu berlalu dengan sorot senternya tanpa sempat disergap."
        else:
            $ gw_warnings += 1
            if gw_warnings == 1:
                "Penjaga itu berbalik tepat saat Sumarno menerjang. Prajurit TNI dan Pasukan Laskar menyergap dari dua sisi dan membungkamnya sebelum sempat berteriak."
                pasukan_laskar "(Berbisik) Sabar, Nak. Tunggu waktunya. Jangan sampai kita yang membayar kesalahanmu."
                $ renpy.notify("Peringatan 1/2")
            elif gw_warnings == 2:
                "Senter berputar ke arah semak tempat mereka bersembunyi. Pasukan Laskar menarik Sumarno merunduk, sementara Prajurit TNI menyelesaikan tugas yang gagal dikerjakan."
                pasukan_laskar "(Berbisik) Kamu terlalu gugup, No. Tarik napas. Satu kali lagi, dan senter itu menemukan kita."
                $ renpy.notify("Peringatan 2/2 — Satu kesalahan lagi berarti gagal.")
            else:
                $ gw_sergap_failed = True
                kopral_maarten "(Berteriak) Hij is hier! Mereka di sini!"
                "Senter menyorot ke segala arah. Tembakan pertama pecah di udara. Prajurit TNI menarik Sumarno, dan mereka berlari menembus kabut menuju parit."
                pasukan_laskar "(Terengah) Gerbong itu hilang malam ini. Pulang."
                $ renpy.notify("Sergap gagal")

    if not gw_sergap_failed:
        "Satu per satu senter padam. Emplasemen itu kembali gelap, hanya diterangi pantulan bulan di atas rel."
        pasukan_laskar "(Menghela napas) Empat. Bersih. Kamu tumbuh cepat, Nak."
        if gw_warnings == 0 and gw_silenced == 4:
            $ semangat_juang += 1
            $ renpy.notify("Semangat Juang++ (Sergap sempurna)")
            pasukan_laskar "Tidak ada satu pun senter yang jatuh ke arahmu? Ajari aku cara bernapas seperti itu."

    # --- Scene 2B-1 EXT. Gerbong Kereta, Emplasemen Darurat - Tengah Malam (Misi Jarah Gerbong) ---
    scene bg dalam_gerbong with dissolve
    $ gw_day_loot = 0
    $ gw_jarah_failed = False

    "Gerbong-gerbong baru itu masih berbau cat. Sumarno memanjat gerbong pertama sementara Prajurit TNI berjaga di ujung rel."
    if gw_sergap_failed:
        "Dari kejauhan terdengar suara anjing pelacak. Sumarno harus bergerak cepat."

    # Gerbong 1 (gratis)
    "Karung beras dan garam menumpuk sampai atap. Sumarno menarik napas lega."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Beras dan garam")

    # Menu 1 (base 15%)
    $ gw_risk = jarah_risk(15, gw_silenced)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h2_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h2_mundur

    "Gerbong kedua penuh peti kayu bergambar palang merah. Perban, kina, dan botol-botol kecil berjajar rapi. Sumarno teringat laskar yang terluka di surau tua."
    pasukan_laskar "(Berbisik) Jangan terlalu lama melamun, No."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Obat dan perban")

    # Menu 2 (base 40%)
    $ gw_risk = jarah_risk(40, gw_silenced)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h2_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h2_mundur

    "Gerbong ketiga menyimpan gulungan kabel telepon militer dan peralatan penyambung. Sumarno menggulungnya perlahan agar tidak berbunyi."
    sumarno "(Batin) Kalau ini hilang, mereka tidak bisa menyambung yang putus."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Kabel telepon dan peralatan sambung")

    # Menu 3 (base 65%)
    $ gw_risk = jarah_risk(65, gw_silenced)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h2_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h2_mundur

    "Pintu gerbong keempat tersangkut. Sumarno menggesernya sedikit demi sedikit, menahan bunyi besi yang bergesek. Di dalamnya, peti-peti peluru karabin tersusun rapi."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Peluru karabin")

    # Menu 4 (base 90%)
    $ gw_risk = jarah_risk(90, gw_silenced)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h2_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h2_mundur

    "Gerbong kelima memiliki dua lapis kunci. Sumarno menekan pengungkit sampai tangannya gemetar. Kunci pertama terbuka, lalu kedua. Di dalamnya, peti-peti senapan tersusun bagai tulang rusuk raksasa."
    pasukan_laskar "(Berbisik dari bawah, nyaris tak percaya) Pakai tanganmu sendiri, No. Jangan tunggu aku."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Peti senapan")
    jump penyergapan_h2_mundur

label penyergapan_h2_ketahuan:
    $ gw_jarah_failed = True
    "Pintu gerbong menghantam rangka besi dengan suara menggema. Senter menyapu dari kejauhan."
    kopral_maarten "(Dari kejauhan) Siapa itu? Berhenti!"
    "Sumarno meloncat turun dan berlari bersama Pasukan Laskar, melewati parit, melewati tiang telepon, dan menghilang ke dalam kabut."
    $ renpy.notify("Jarah gagal. Rampasan hilang")
    jump penyergapan_h2_laporan

label penyergapan_h2_mundur:
    $ rampasan += gw_day_loot
    if gw_day_loot >= 1:
        $ babak2_add_loot("garam")
    if gw_day_loot >= 2:
        $ penyergapan_got_obat_h2 = True
        $ penyergapan_bonus_tokens += 1
        $ babak2_add_loot("obat")
    if gw_day_loot >= 3:
        $ babak2_add_loot("kabel")
    if gw_day_loot >= 4:
        $ babak2_add_loot("peluru")
    if gw_day_loot >= 5:
        $ babak2_add_loot("senapan")
        $ babak2_add_keong("penyergapan", 1)
    "Sumarno melompat turun dengan hati-hati. Pasukan Laskar memanggul hasil jarahan, dan mereka berdua menghilang di antara rel sebelum senter berikutnya datang."
    jump penyergapan_h2_laporan

label penyergapan_h2_laporan:
    # --- Scene 2.9 INT. Markas - Menjelang Subuh ---
    scene bg markas_subuh with dissolve
    if gw_jarah_failed:
        $ babak2_record_grade("penyergapan", 2, "Gagal")
        komandan_laskar "Mereka tahu ada orang di rel. Besok mereka lebih waspada, dan kita pun begitu."
    elif gw_day_loot >= 5:
        $ babak2_record_grade("penyergapan", 2, "Sempurna")
        komandan_laskar "Beras, obat, kabel, peluru, senapan. Satu gerbong lagi, dan aku mulai curiga kamu mencuri dari kantor Kolonel."
        sumarno "(Pelan) Mereka akan menembaki Baseh setiap fajar, Komandan. Setiap peluru yang kita curi, satu peluru yang tidak sampai ke sana."
        komandan_laskar "Itu alasan yang baik untuk bertarung, Marno."
    elif gw_day_loot >= 3:
        $ babak2_record_grade("penyergapan", 2, "Cukup")
        komandan_laskar "Obat dan kabel sudah cukup banyak. Pasukan kita bisa bernapas."
    else:
        $ babak2_record_grade("penyergapan", 2, "Minim")
        komandan_laskar "Sedikit, tapi cukup untuk beberapa orang bertahan. Besok kita tambah."

    return


# ==============================================================================
# HARI 3: "Depo Lokomotif" (Sulit)
# ==============================================================================

label penyergapan_hari_3:

    # --- Scene 3.0 INT. Markas, Bekas Penggilingan Padi - Malam ---
    $ kostum_sumarno = "penyusup"
    scene bg markas_malam with fade
    show kartu misi_penyergapan_hari3 with dissolve
    pause 2.0
    hide kartu with dissolve
    komandan_laskar "Depo Lokomotif tua di ujung kota. Kolonel Mayer menyimpan lima gerbong terakhirnya di sana, dengan enam penjaga yang mereka sebut \"terbaik\"."
    pasukan_laskar "Mereka tidak seceroboh dua malam sebelumnya. Mereka berjalan rapat dan menoleh bergantian."
    sumarno "Dan isinya?"
    komandan_laskar "Dinamit, peluru, dan sesuatu yang disebut Kolonel sebagai \"dokumen penting\". Dua gerbong pertama akan membantu kita bertahan, dua berikutnya mempersiapkan kita menyerang, dan yang terakhir bisa mengubah segalanya."

    if chapter_2_route == "with_laskar":
        sumarno "(Pelan) Saya yang dulu membakar stasiun itu. Sekarang saya harus mencuri dari sisa-sisanya."
        komandan_laskar "Dan kamu tahu setiap sudutnya. Itu keuntungan kita."
    else:
        sumarno "Dulu saya sering melihat kereta berhenti di sana, sepulang sekolah."
        komandan_laskar "Kalau begitu kamu hafal sudutnya. Itu keuntungan kita."

    # --- Scene 3A-1 EXT. Depo Lokomotif Tua - Malam (Misi Sergap Penjaga) ---
    scene bg depo_lokomotif with dissolve
    "Atap seng depo itu berderak ditiup angin. Enam siluet berjalan dengan jarak rapat, bergantian menyapukan senter dari kiri ke kanan. Tidak ada celah yang jelas."
    "{i}(Total 6 penjaga. Lingkaran menyusut paling cepat. Siluet lebih sering bersilangan.){/i}"
    pasukan_laskar "(Berbisik) Ini yang paling sulit, Nak. Kalau salah, kita tidak akan sempat mundur."
    sumarno "(Batin) Enam. Ya Allah, kuatkan tanganku. Dan maafkan aku."

    $ gw_warnings = 0
    $ gw_silenced = 0
    $ gw_sergap_failed = False
    $ gw_guard_idx = 0

    while gw_guard_idx < 6 and not gw_sergap_failed:
        $ gw_guard_idx += 1
        $ _gw_state = SergapPenjagaState(gw_guard_idx, 6, "sulit", gw_warnings, gw_silenced)
        call screen sergap_penjaga_minigame(_gw_state)
        $ _gw_res = _return

        if _gw_res == "green":
            $ gw_silenced += 1
            "Sumarno menunggu sampai cahaya senter benar-benar membelakanginya. Satu langkah, satu gerakan. Penjaga itu jatuh tanpa suara."
            $ renpy.notify("Penjaga terbungkam. Risiko jarah -5%")
        elif _gw_res == "yellow_win":
            $ gw_silenced += 1
            "Tubuh Sumarno menegang. Penjaga itu mencengkeram lengannya, tapi akhirnya terkulai juga. Sumarno bersandar pada dinding, menahan napas yang tersengal."
            $ renpy.notify("Penjaga terbungkam. Risiko jarah -5%")
        elif _gw_res == "missed":
            "Penjaga itu melintas di bawah cahaya senter tanpa sempat disergap."
        else:
            $ gw_warnings += 1
            if gw_warnings == 1:
                "Penjaga itu menoleh seketika. Prajurit TNI menjatuhkannya sebelum ia sempat membuka mulut."
                prajurit_tni "(Berbisik, dingin) Tidak ada kesempatan kedua di tempat ini. Tunggu hijau."
                $ renpy.notify("Peringatan 1/2")
            elif gw_warnings == 2:
                "Dua senter bertemu di tempat Sumarno bersembunyi. Pasukan Laskar menarik tubuhnya ke belakang tiang, sementara Prajurit TNI menyelesaikan tugasnya dalam hitungan detik."
                pasukan_laskar "(Berbisik, gemetar) Kalau begini terus kita mati semua, No!"
                $ renpy.notify("Peringatan 2/2 — Satu kesalahan lagi berarti gagal.")
            else:
                $ gw_sergap_failed = True
                "Sebuah teriakan membelah malam."
                soldat "Alarm! Alarm! Ada penyusup di depo!"
                "Peluit meraung dari segala arah. Tembakan menghantam seng atap. Prajurit TNI menarik Sumarno, dan ketiganya berlari menyusuri rel sampai suara-suara itu mengecil."
                prajurit_tni "(Terengah) Mereka tahu kita di sini. Pulang, sekarang."
                $ renpy.notify("Sergap gagal")

    if not gw_sergap_failed:
        "Depo itu sunyi. Enam senter padam di enam tempat berbeda. Sumarno berdiri terpaku, menatap telapak tangannya yang gemetar dalam cahaya bulan."
        sumarno "(Batin, nyaris tak terdengar) Enam. Mereka juga punya ibu."
        "Prajurit TNI menepuk bahunya tanpa berkata apa-apa."
        if gw_warnings == 0 and gw_silenced == 6:
            $ semangat_juang += 1
            $ renpy.notify("Semangat Juang++ (Sergap sempurna)")
            prajurit_tni "Tanpa satu kesalahan melawan enam penjaga terbaik? Kalau semua anak muda sepertimu, Belanda sudah lama pulang."

    # --- Scene 3B-1 EXT. Gerbong Kereta, Depo Lokomotif - Tengah Malam (Misi Jarah Gerbong) ---
    scene bg dalam_gerbong with dissolve
    $ gw_day_loot = 0
    $ gw_jarah_failed = False

    "Lima gerbong berdiri di bawah atap depo yang setengah runtuh. Sumarno memanjat gerbong pertama dengan hati-hati. Debu arang menempel di tangannya."
    if gw_sergap_failed:
        "Alarm masih meraung dari kejauhan. Setiap langkah Sumarno terasa seperti hitungan mundur."

    # Gerbong 1 (gratis)
    "Gerbong pertama dipenuhi jerigen minyak tanah. Sumarno mengangkat satu, mengendusnya, dan menahan bau yang mengingatkannya pada malam di stasiun."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Minyak tanah")

    # Menu 1 (base 15%)
    $ gw_risk = jarah_risk(15, gw_silenced)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h3_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h3_mundur

    "Gerbong kedua menyimpan jaket kulit dan sepatu bot. Sumarno memikirkan para pejuang di hutan yang bertelanjang kaki."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Jaket dan sepatu")

    # Menu 2 (base 40%)
    $ gw_risk = jarah_risk(40, gw_silenced)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h3_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h3_mundur

    "Di gerbong ketiga, peti-peti peluru tersusun sampai atap. Debu dari peti itu membuat Sumarno hampir bersin. Ia menahannya, mata berair."
    pasukan_laskar "(Berbisik dari bawah) Jangan sekarang, Nak. Tahan."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Peluru")

    # Menu 3 (base 65%)
    $ gw_risk = jarah_risk(65, gw_silenced)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h3_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h3_mundur

    "Gerbong keempat dikunci dari luar dengan rantai. Sumarno memotongnya perlahan dengan gunting besi. Di dalamnya, peti kayu bertuliskan peringatan dalam huruf merah: dinamit."
    sumarno "(Batin) Cukup untuk meledakkan satu rel kereta. Atau satu jembatan."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Dinamit")

    # Menu 4 (base 90%)
    $ gw_risk = jarah_risk(90, gw_silenced)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h3_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h3_mundur

    "Gerbong kelima adalah gerbong baja berpintu tebal. Sumarno meraba engselnya dan menemukan sebuah celah. Di dalamnya terdapat peti baja kecil berisi tumpukan dokumen bersampul merah. Ia membuka satu lembar. Peta, daftar pos jaga, jadwal konvoi, dan sandi radio."
    sumarno "(Batin, terkejut) Ini bukan sekadar rampasan. Ini peta mereka."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Dokumen dan sandi militer Belanda")
    jump penyergapan_h3_mundur

label penyergapan_h3_ketahuan:
    $ gw_jarah_failed = True
    "Sebuah jerigen terlepas dari genggamannya dan menghantam lantai baja. Gaungnya memenuhi depo."
    soldat "Siapa itu?! Cari ke seluruh gerbong!"
    "Senter dan suara sepatu bot datang dari semua arah. Sumarno melompat dari pintu belakang, menembus lorong yang ia hafal di luar kepala, dan menghilang ke dalam kabut sementara perintah menggema di belakangnya."
    $ renpy.notify("Jarah gagal. Rampasan hilang")
    jump penyergapan_h3_laporan

label penyergapan_h3_mundur:
    $ rampasan += gw_day_loot
    if gw_day_loot >= 1:
        $ babak2_add_loot("minyak")
    if gw_day_loot >= 2:
        $ babak2_add_loot("jaket")
    if gw_day_loot >= 3:
        $ babak2_add_loot("peluru")
    if gw_day_loot >= 4:
        $ babak2_add_loot("dinamit")
    if gw_day_loot >= 5:
        $ babak2_add_loot("dokumen")
        $ babak2_add_keong("penyergapan", 1)
    "Sumarno mundur selangkah demi selangkah, mengikuti bayangan tiang. Prajurit TNI dan Pasukan Laskar menunggunya di pintu belakang, memanggul hasil jarahan yang sudah mereka kumpulkan."
    jump penyergapan_h3_laporan

label penyergapan_h3_laporan:
    # --- Scene 3.9 INT. Markas - Menjelang Subuh ---
    scene bg markas_subuh with dissolve
    if gw_jarah_failed:
        $ babak2_record_grade("penyergapan", 3, "Gagal")
        komandan_laskar "Mayer akan memperketat depo itu, dan kita harus lebih berhati-hati."
        sumarno "(Pelan, menggenggam cangkang keong) Maaf, Komandan. Marno akan lebih baik."
    elif gw_day_loot >= 5:
        $ babak2_record_grade("penyergapan", 3, "Sempurna")
        komandan_laskar "Minyak, jaket, peluru, dinamit, dan dokumen mereka. Kolonel Mayer akan bangun besok pagi dan mendapati depo kosong."
        pasukan_laskar "Dan dengan dinamit dan peta itu, Komandan, kita bisa mulai bicara soal rel mereka."
        sumarno "(Pelan) Enam penjaga, Komandan. Saya tidak ingin ini menjadi mudah."
        komandan_laskar "Tidak akan, Marno. Dan jangan sampai."
    elif gw_day_loot >= 3:
        $ babak2_record_grade("penyergapan", 3, "Cukup")
        komandan_laskar "Dinamit saja sudah cukup berharga. Kamu tahu kapan harus berhenti, Marno."
    else:
        $ babak2_record_grade("penyergapan", 3, "Minim")
        komandan_laskar "Sedikit, tapi benar. Cukup untuk tahu mereka menyembunyikan sesuatu di depo itu."

    return
