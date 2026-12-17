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
        """Reduce base risk by 5% per guard silenced and 15% if Sergap Penjaga had 0 warnings (min 5%)."""
        clean_bonus = 15 if gw_warnings == 0 else 0
        return max(5, base_risk - silenced_count * 5 - clean_bonus)

    class SergapPenjagaState:
        """Minimal state machine for the Sergap Penjaga timing + struggle minigame."""

        def __init__(self, guard_index, total_guards, difficulty="mudah", warnings=0, silenced=0):
            self.guard_index = guard_index
            self.total_guards = total_guards
            self.warnings = warnings
            self.silenced = silenced
            self.has_flashlight = (difficulty != "mudah")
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

    frame:
        xalign 0.5
        yalign 0.5
        xsize 940
        padding (40, 28)

        vbox:
            spacing 14
            xfill True

            text "SERGAP PENJAGA — Penjaga [state.guard_index] / [state.total_guards]":
                xalign 0.5
                size 30
                bold True

            hbox:
                xfill True
                hbox:
                    spacing 8
                    add "images/minigame/ikon_terbungkam.png" zoom 0.42 yalign 0.5
                    text "Terbungkam: [state.silenced]" yalign 0.5 size 22 color "#a9bf8e"
                hbox:
                    xalign 1.0
                    spacing 10
                    $ _gw_warn_img = "images/minigame/peringatan_{}.png".format(min(2, state.warnings))
                    add _gw_warn_img yalign 0.5
                    text "Peringatan: [state.warnings] / 2" yalign 0.5 size 22

            if state.phase == "approach":
                # Guard patrol lane with walking soldier sprite
                fixed:
                    xsize 840
                    ysize 88
                    xalign 0.5
                    add "images/minigame/jalur_patroli.png" align (0.5, 0.5)
                    $ _dir_key = "kanan" if state.direction == 1 else "kiri"
                    $ _senter_suffix = "_senter" if state.has_flashlight else ""
                    $ _guard_img = "images/minigame/penjaga_jalan_{}{}.png".format(_dir_key, _senter_suffix)
                    add _guard_img:
                        xalign state.guard_xalign
                        yalign 0.5

                # Shrinking timing ring + zone status
                hbox:
                    xalign 0.5
                    spacing 28

                    fixed:
                        xsize 180
                        ysize 180
                        yalign 0.5
                        $ _ring_color = {"red": "merah", "yellow": "kuning", "green": "hijau"}[state.zone]
                        $ _ring_img = "images/minigame/cincin_{}.png".format(_ring_color)
                        add _ring_img:
                            align (0.5, 0.5)
                            zoom (0.35 + 0.55 * state.ring_remaining)

                    vbox:
                        yalign 0.5
                        spacing 12
                        if state.zone == "red":
                            text "CINCIN MERAH":
                                size 26
                                bold True
                                color "#e0563c"
                            text "Terlalu dini! Tunggu...":
                                size 20
                                color "#eaa08e"
                        elif state.zone == "yellow":
                            text "CINCIN KUNING":
                                size 26
                                bold True
                                color "#e2b04f"
                            text "Hati-hati (tekan SPASI = pergumulan)":
                                size 20
                                color "#f0d391"
                        else:
                            text "CINCIN HIJAU":
                                size 28
                                bold True
                                color "#a9bf8e"
                            text "TEKAN SPASI SEKARANG!":
                                size 22
                                bold True
                                color "#c6d4b0"

                        if state.zone == "green":
                            add "images/minigame/tombol_spasi.png" zoom 0.85 at mg_kedip
                        else:
                            add "images/minigame/tombol_spasi.png" zoom 0.85

                bar:
                    value state.ring_remaining
                    range 1.0
                    xfill True
                    ysize 16

                text "Tekan SPASI saat cincin berwarna HIJAU (biarkan lewat jika ragu)":
                    xalign 0.5
                    size 18
                    color "#bdb3a6"

            else:
                text "PERGUMULAN! TEKAN SPASI BERKALI-KALI!":
                    xalign 0.5
                    size 28
                    bold True
                    color "#e2b04f"

                add "images/minigame/tombol_spasi_tekan.png" xalign 0.5 at mg_kedip

                text "Progres Pergumulan:":
                    size 20
                bar:
                    value state.struggle_progress
                    range 100.0
                    xfill True
                    ysize 30

                text "Waktu Tersisa:":
                    size 20
                bar:
                    value state.struggle_timer
                    range state.struggle_max
                    xfill True
                    ysize 18


screen jarah_gerbong_hud(loot_count, risk_pct, day_items):
    zorder 12
    $ _risk_bucket = 15 if risk_pct <= 25 else (40 if risk_pct <= 50 else (65 if risk_pct <= 75 else 90))
    $ _meter_img = "images/minigame/meter_risiko_{}.png".format(_risk_bucket)

    frame:
        xalign 0.5
        ypos 20
        padding (24, 14)
        background "#161412dd"

        vbox:
            spacing 10
            xalign 0.5

            hbox:
                xalign 0.5
                spacing 14
                for idx in range(5):
                    $ _item_key = day_items[idx]
                    vbox:
                        spacing 2
                        xalign 0.5
                        fixed:
                            xsize 116
                            ysize 72
                            if idx < loot_count:
                                add "images/minigame/gerbong_dijarah.png" zoom 0.62 align (0.5, 0.5)
                                add "images/minigame/loot_{}.png".format(_item_key) zoom 0.44 align (0.5, 0.45)
                            elif idx == loot_count:
                                add "images/minigame/gerbong_terbuka.png" zoom 0.62 align (0.5, 0.5) at mg_kedip
                            else:
                                add "images/minigame/gerbong_terkunci.png" zoom 0.62 align (0.5, 0.5)
                        text "Gerbong [idx + 1]" xalign 0.5 size 14 color ("#a9bf8e" if idx < loot_count else ("#e9c27a" if idx == loot_count else "#8f857a"))

            hbox:
                xalign 0.5
                spacing 16
                yalign 0.5
                text "JARAH GERBONG: [loot_count] / 5" size 19 bold True color "#ede6d6" yalign 0.5
                add _meter_img zoom 0.78 yalign 0.5
                text "Risiko: [risk_pct]%" size 19 bold True color ("#a9bf8e" if risk_pct <= 20 else ("#e2b04f" if risk_pct <= 50 else "#e0563c")) yalign 0.5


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
    $ set_sumarno_kostum("dasar")
    scene bg markas_malam with fade
    show figuran kelompok_laskar at figuran_api
    show efek_vignette zorder 5
    show kartu misi_penyergapan_hari1 zorder 15 with dissolve
    pause 1.6
    hide kartu with dissolve
    "Hari 1 — Rel Mati."
    "Komandan Laskar membentangkan peta karung di atas mesin penggiling. Ujung rantingnya berhenti di sebuah garis hitam di pinggir kota, bekas rel cabang Pabrik Gula."
    komandan_laskar "Belanda memarkir lima gerbong di rel mati ini. Menunggu truk dari pos pasar untuk mengangkutnya. Penjaganya cuma dua, dan mereka bosan."
    pasukan_laskar "Aku yang menemanimu malam ini, No. Kita kerjakan dalam dua tahap. Sunyikan dulu penjaganya, baru jarah gerbongnya."
    "Komandan menyodorkan sebilah belati bersarung kain. Sumarno menerimanya dengan kedua tangan, tapi tidak langsung menggenggam gagangnya."
    sumarno tegang "(Pelan) Saya belum pernah..."
    komandan_laskar muram "Tidak ada yang pernah, Marno. Dan tidak ada yang siap. Kita tidak merayakan ini. Kita menyelesaikannya."
    komandan_laskar netral "Ingat satu hal. Semakin sedikit penjaga yang berdiri, semakin sedikit mata yang melihatmu di gerbong. Kerjakan yang pertama dengan baik, yang kedua jadi lebih mudah."
    "Sumarno menyelipkan belati ke ikat pinggangnya. Tangannya yang lain menyentuh cangkang keong di saku dada."
    sumarno muram "(Batin) Janji yang bisa kamu tepati saja, No."

    # --- Scene 1A-1 EXT. Rel Mati, Bekas Pabrik Gula - Malam (Misi Sergap Penjaga) ---
    $ set_sumarno_kostum("penyusup")
    scene bg rel_mati with dissolve
    show figuran patroli_tentara at figuran_malam
    show efek_kabut2 at kabut_geser(60.0)
    show efek_vignette zorder 5
    "Kabut menggantung rendah di antara rangka pabrik yang hangus. Dari balik tumpukan bantalan rel, Sumarno dan temannya mengintip. Dua siluet penjaga berjalan bergantian di sepanjang rel, senapan tersampir malas."
    "{i}(Siluet penjaga melintas dari kiri atau kanan secara acak. Lingkaran menyusut di atas kepalanya: Merah, Kuning, Hijau. Tekan SPASI. Total 2 penjaga.){/i}"
    pasukan_laskar tegang "(Berbisik) Tunggu sampai ia lewat di depan kita. Jangan bergerak waktu cincinnya masih merah."
    sumarno tegang "(Batin) Seperti menunggu angin untuk layangan Adik. Terlalu cepat, jatuh. Terlalu lambat, putus."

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
                pasukan_laskar tegang "(Berbisik, tajam) Tunggu cincinnya hijau, No! Kali ini aku bantu. Jangan ulangi."
                $ renpy.notify("Peringatan 1/2")
            elif gw_warnings == 2:
                "Lagi-lagi Sumarno bergerak sebelum waktunya. Penjaga itu terhuyung dan menarik napas untuk berteriak. Pasukan Laskar sekali lagi muncul di belakangnya."
                pasukan_laskar muram "(Berbisik, rahangnya mengeras) Dua kali, No. Kalau terjadi sekali lagi, kita mundur. Aku tidak mau mati di rel ini."
                $ renpy.notify("Peringatan 2/2 — Satu kesalahan lagi berarti gagal.")
            else:
                $ gw_sergap_failed = True
                "Penjaga itu berteriak sebelum tangan siapa pun sempat membungkamnya."
                soldat_dirk "Alarm! Ada orang di rel!"
                "Peluit meraung. Senapan dikokang. Pasukan Laskar menarik lengan Sumarno dan menyeretnya ke dalam kabut. Mereka berlari di antara reruntuhan pabrik sampai suara sepatu bot menjauh."
                pasukan_laskar tegang "(Terengah) Gerbong itu tidak mungkin kita sentuh malam ini. Bagaimana, No?"
                sumarno muram "(Batin) Marno terlalu terburu-buru..."
                $ renpy.notify("Sergap gagal")

    if not gw_sergap_failed:
        hide figuran with dissolve
        "Kedua siluet sudah tidak ada. Rel mati itu hening, hanya terdengar embusan angin di antara besi hangus. Lima gerbong berdiri berjajar dalam kabut, bagai barisan hantu."
        pasukan_laskar netral "(Menepuk bahu Sumarno) Bagus, No. Sekarang giliran gerbongnya."
        if gw_warnings == 0 and gw_silenced == 2:
            $ semangat_juang += 1
            $ renpy.notify("Semangat Juang++ (Sergap sempurna)")
            pasukan_laskar "Tanpa satu pun kesalahan? Hari pertama? Aku mulai takut padamu, No."

    # --- Scene 1B-1 EXT. Gerbong Kereta, Rel Mati - Tengah Malam (Misi Jarah Gerbong) ---
    scene bg dalam_gerbong with dissolve
    show efek_vignette zorder 5
    $ gw_day_loot = 0
    $ gw_jarah_failed = False
    $ _gw_h1_items = ("ransum", "susu_sarden", "selimut", "garam_gula", "peti_senapan")

    "Sumarno memanjat ke atas gerbong pertama. Pasukan Laskar berjaga di bawah, mengawasi kabut. Gerbong kayu itu berbau besi dan debu arang."
    if gw_sergap_failed:
        "Dari kejauhan masih terdengar peluit dan langkah sepatu bot yang berkeliling. Sumarno bergerak lebih berhati-hati."

    # Gerbong 1 (gratis)
    "Gerbong pertama berisi tumpukan batubara. Sumarno terdiam. Cangkang keong, kereta api, gerbong batubara. Ia hampir tersenyum. Di bawah batu hitam itu, terselip berpeti-peti ransum biskuit."
    sumarno netral "(Batin) Seandainya Adik melihat ini. Gerbong batubaranya akhirnya ada isinya."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Ransum biskuit")

    # Menu 1 (base 10%)
    $ gw_risk = jarah_risk(10, gw_silenced)
    show screen jarah_gerbong_hud(gw_day_loot, gw_risk, _gw_h1_items)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h1_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h1_mundur

    hide screen jarah_gerbong_hud
    "Gerbong kedua berderit ketika pintunya digeser. Di dalamnya, kaleng-kaleng susu dan sarden tersusun rapi. Tidak ada yang menoleh."
    pasukan_laskar "(Berbisik dari bawah) Cepat, No. Jangan serakah di satu tempat."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Kaleng susu dan sarden")

    # Menu 2 (base 20%)
    $ gw_risk = jarah_risk(20, gw_silenced)
    show screen jarah_gerbong_hud(gw_day_loot, gw_risk, _gw_h1_items)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h1_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h1_mundur

    hide screen jarah_gerbong_hud
    "Di gerbong ketiga, Sumarno menemukan gulungan selimut wol. Ia mengusap bahannya, teringat para pengungsi yang menggigil di bawah tenda terpal Baseh."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Selimut wol")

    # Menu 3 (base 35%)
    $ gw_risk = jarah_risk(35, gw_silenced)
    show screen jarah_gerbong_hud(gw_day_loot, gw_risk, _gw_h1_items)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h1_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h1_mundur

    hide screen jarah_gerbong_hud
    "Gerbong keempat lebih sempit. Karung garam dan gula merah ditumpuk sampai atap. Sebatang bambu bergeser di bawah kakinya, berderak pelan."
    sumarno tegang "(Batin) Jangan sekarang. Jangan sekarang."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Garam dan gula")

    # Menu 4 (base 50%)
    $ gw_risk = jarah_risk(50, gw_silenced)
    show screen jarah_gerbong_hud(gw_day_loot, gw_risk, _gw_h1_items)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h1_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h1_mundur

    hide screen jarah_gerbong_hud
    "Gerbong kelima dikunci dengan gembok besar. Sumarno mengganjal pengungkit di antara palang dan menekannya perlahan, menahan bunyi. Gembok itu terlepas. Di dalam, peti-peti kayu bertuliskan huruf asing berjajar rapat. Satu peti terbuka sedikit, menampakkan kilau laras senapan."
    sumarno kaget "(Batin, nyaris tak bersuara) Dua penjaga untuk ini? Mereka benar-benar remeh pada kita."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Peti senapan dan amunisi")
    jump penyergapan_h1_mundur

label penyergapan_h1_ketahuan:
    hide screen jarah_gerbong_hud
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
    hide screen jarah_gerbong_hud
    $ rampasan += gw_day_loot
    if gw_day_loot >= 1:
        $ babak2_add_loot("ransum")
    if gw_day_loot >= 2:
        $ babak2_add_loot("susu_sarden")
    if gw_day_loot >= 3:
        $ babak2_add_loot("selimut")
    if gw_day_loot >= 4:
        $ babak2_add_loot("garam")
        $ babak2_add_keong("penyergapan", 1)
        show prop keong4 zorder 10 at prop_kecil with dissolve
        "Di sela bantalan rel dekat gerbong terakhir, sebuah cangkang keong berkilau tipis oleh embun. Sumarno menyimpannya untuk Adik."
        hide prop with dissolve
    if gw_day_loot >= 5:
        $ babak2_add_loot("senjata")
    sumarno netral "(Batin) Cukup. Yang sudah di tangan lebih baik daripada yang masih di gerbong."
    "Ia melompat turun dan memberi isyarat. Keduanya memanggul hasil rampasan dan menghilang bersama kabut sebelum truk pengangkut tiba."
    jump penyergapan_h1_laporan

label penyergapan_h1_laporan:
    # --- Scene 1.9 INT. Markas - Menjelang Subuh ---
    scene bg markas_subuh with dissolve
    if gw_jarah_failed:
        $ babak2_record_grade("penyergapan", 1, "Gagal")
        show badge gagal zorder 15 at badge_pojok with dissolve
        komandan_laskar muram "Kamu hidup, itu yang terpenting. Besok kita coba lagi."
        sumarno sedih "(Menunduk) Maaf, Komandan."
    elif gw_day_loot >= 5:
        $ babak2_record_grade("penyergapan", 1, "Sempurna")
        show badge sempurna zorder 15 at badge_pojok with dissolve
        komandan_laskar "Lima gerbong, tak satu pun tersisa. Truk mereka besok akan mengangkut angin."
        sumarno muram "(Menunduk) Tapi dua orang itu, Komandan..."
        komandan_laskar muram "Aku tahu, Marno. Besok malam, jumlahnya lebih banyak. Kamu boleh membenci ini. Jangan sampai kamu terbiasa."
    elif gw_day_loot >= 3:
        $ babak2_record_grade("penyergapan", 1, "Cukup")
        show badge cukup zorder 15 at badge_pojok with dissolve
        komandan_laskar "Cukup. Tahu kapan berhenti adalah bagian dari bertarung."
    else:
        $ babak2_record_grade("penyergapan", 1, "Minim")
        show badge minim zorder 15 at badge_pojok with dissolve
        komandan_laskar "Sedikit, tapi cukup untuk makan beberapa hari. Yang serakah biasanya tidak pulang."

    hide badge with dissolve
    $ set_sumarno_kostum("dasar")
    return


# ==============================================================================
# HARI 2: "Cahaya Senter" (Sedang)
# ==============================================================================

label penyergapan_hari_2:

    # --- Scene 2.0 INT. Markas, Bekas Penggilingan Padi - Malam ---
    $ set_sumarno_kostum("dasar")
    scene bg markas_malam with fade
    show figuran kelompok_laskar at figuran_api
    show efek_vignette zorder 5
    show kartu misi_penyergapan_hari2 zorder 15 with dissolve
    pause 1.6
    hide kartu with dissolve
    "Hari 2 — Cahaya Senter."
    komandan_laskar "Malam ini Emplasemen Darurat di Jalan Lingkar Timur. Lima gerbong baru dari pelabuhan utara, empat penjaga, dan semuanya membawa senter."
    pasukan_laskar tegang "Mereka jalan lebih cepat dan lebih rapat. Kalau salah menghitung, kita dikepung dari dua sisi."
    sumarno "Dan gerbongnya, Komandan?"
    komandan_laskar "Obat, kabel, peluru. Kita butuh semuanya. Empat penjaga, empat kali kesempatan. Gunakan dengan benar."

    if babak2_has_intel("Satu-satunya kabel telepon militer lewat tiang jalan lingkar") or telik_sandi_got_kabel_intel:
        sumarno "Kabel di jalan lingkar itu, Komandan. Satu-satunya jalur telepon mereka ke Banyumas."
        komandan_laskar "Dan sekarang kita punya kesempatan mencuri gulungan cadangannya. Tanpa cadangan, kalau kabel itu putus, mereka tuli."

    # --- Scene 2A-1 EXT. Emplasemen Darurat, Jalan Lingkar Timur - Malam (Misi Sergap Penjaga) ---
    $ set_sumarno_kostum("penyusup")
    scene bg emplasemen with dissolve
    show figuran patroli_tentara at figuran_malam
    show efek_kabut2 at kabut_geser(55.0)
    show efek_vignette zorder 5
    "Kabut lebih tipis dari semalam. Empat siluet berjalan bolak-balik di antara gerbong, cahaya senter menyapu ke segala arah. Jarak antar penjaga lebih rapat, dan langkah mereka lebih cepat."
    "{i}(Total 4 penjaga. Lingkaran menyusut lebih cepat dari Hari 1.){/i}"
    pasukan_laskar tegang "(Berbisik) Dengar baik-baik. Mereka tidak akan memberi kita waktu panjang. Perhatikan cincinnya."
    sumarno tegang "(Batin) Empat. Aku tidak mau menghitungnya, tapi aku harus."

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
                pasukan_laskar tegang "(Berbisik) Sabar, Nak. Tunggu waktunya. Jangan sampai kita yang membayar kesalahanmu."
                $ renpy.notify("Peringatan 1/2")
            elif gw_warnings == 2:
                "Senter berputar ke arah semak tempat mereka bersembunyi. Pasukan Laskar menarik Sumarno merunduk, sementara Prajurit TNI menyelesaikan tugas yang gagal dikerjakan."
                pasukan_laskar muram "(Berbisik) Kamu terlalu gugup, No. Tarik napas. Satu kali lagi, dan senter itu menemukan kita."
                $ renpy.notify("Peringatan 2/2 — Satu kesalahan lagi berarti gagal.")
            else:
                $ gw_sergap_failed = True
                kopral_maarten "(Berteriak) Hij is hier! Mereka di sini!"
                "Senter menyorot ke segala arah. Tembakan pertama pecah di udara. Prajurit TNI menarik Sumarno, dan mereka berlari menembus kabut menuju parit."
                pasukan_laskar muram "(Terengah) Gerbong itu hilang malam ini. Pulang."
                $ renpy.notify("Sergap gagal")

    if not gw_sergap_failed:
        hide figuran with dissolve
        "Satu per satu senter padam. Emplasemen itu kembali gelap, hanya diterangi pantulan bulan di atas rel."
        pasukan_laskar netral "(Menghela napas) Empat. Bersih. Kamu tumbuh cepat, Nak."
        if gw_warnings == 0 and gw_silenced == 4:
            $ semangat_juang += 1
            $ renpy.notify("Semangat Juang++ (Sergap sempurna)")
            pasukan_laskar "Tidak ada satu pun senter yang jatuh ke arahmu? Ajari aku cara bernapas seperti itu."

    # --- Scene 2B-1 EXT. Gerbong Kereta, Emplasemen Darurat - Tengah Malam (Misi Jarah Gerbong) ---
    scene bg dalam_gerbong with dissolve
    show efek_vignette zorder 5
    $ gw_day_loot = 0
    $ gw_jarah_failed = False
    $ _gw_h2_items = ("beras", "obat", "kabel", "peluru", "peti_senapan")

    "Gerbong-gerbong baru itu masih berbau cat. Sumarno memanjat gerbong pertama sementara Prajurit TNI berjaga di ujung rel."
    if gw_sergap_failed:
        "Dari kejauhan terdengar suara anjing pelacak. Sumarno harus bergerak cepat."

    # Gerbong 1 (gratis)
    "Karung beras dan garam menumpuk sampai atap. Sumarno menarik napas lega."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Beras dan garam")

    # Menu 1 (base 10%)
    $ gw_risk = jarah_risk(10, gw_silenced)
    show screen jarah_gerbong_hud(gw_day_loot, gw_risk, _gw_h2_items)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h2_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h2_mundur

    hide screen jarah_gerbong_hud
    "Gerbong kedua penuh peti kayu bergambar palang merah. Perban, kina, dan botol-botol kecil berjajar rapi. Sumarno teringat laskar yang terluka di surau tua."
    pasukan_laskar "(Berbisik) Jangan terlalu lama melamun, No."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Obat dan perban")

    # Menu 2 (base 20%)
    $ gw_risk = jarah_risk(20, gw_silenced)
    show screen jarah_gerbong_hud(gw_day_loot, gw_risk, _gw_h2_items)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h2_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h2_mundur

    hide screen jarah_gerbong_hud
    "Gerbong ketiga menyimpan gulungan kabel telepon militer dan peralatan penyambung. Sumarno menggulungnya perlahan agar tidak berbunyi."
    sumarno "(Batin) Kalau ini hilang, mereka tidak bisa menyambung yang putus."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Kabel telepon dan peralatan sambung")

    # Menu 3 (base 35%)
    $ gw_risk = jarah_risk(35, gw_silenced)
    show screen jarah_gerbong_hud(gw_day_loot, gw_risk, _gw_h2_items)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h2_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h2_mundur

    hide screen jarah_gerbong_hud
    "Pintu gerbong keempat tersangkut. Sumarno menggesernya sedikit demi sedikit, menahan bunyi besi yang bergesek. Di dalamnya, peti-peti peluru karabin tersusun rapi."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Peluru karabin")

    # Menu 4 (base 50%)
    $ gw_risk = jarah_risk(50, gw_silenced)
    show screen jarah_gerbong_hud(gw_day_loot, gw_risk, _gw_h2_items)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h2_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h2_mundur

    hide screen jarah_gerbong_hud
    "Gerbong kelima memiliki dua lapis kunci. Sumarno menekan pengungkit sampai tangannya gemetar. Kunci pertama terbuka, lalu kedua. Di dalamnya, peti-peti senapan tersusun bagai tulang rusuk raksasa."
    pasukan_laskar kaget "(Berbisik dari bawah, nyaris tak percaya) Pakai tanganmu sendiri, No. Jangan tunggu aku."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Peti senapan")
    jump penyergapan_h2_mundur

label penyergapan_h2_ketahuan:
    hide screen jarah_gerbong_hud
    $ gw_jarah_failed = True
    "Pintu gerbong menghantam rangka besi dengan suara menggema. Senter menyapu dari kejauhan."
    kopral_maarten "(Dari kejauhan) Siapa itu? Berhenti!"
    "Sumarno meloncat turun dan berlari bersama Pasukan Laskar, melewati parit, melewati tiang telepon, dan menghilang ke dalam kabut."
    $ renpy.notify("Jarah gagal. Rampasan hilang")
    jump penyergapan_h2_laporan

label penyergapan_h2_mundur:
    hide screen jarah_gerbong_hud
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
        $ babak2_add_keong("penyergapan", 1)
        show prop keong5 zorder 10 at prop_kecil with dissolve
        "Di bawah rel gerbong kelima, sebuah cangkang keong bergulir mengenai sepatu Sumarno. Ia memungutnya sebelum mundur."
        hide prop with dissolve
    if gw_day_loot >= 5:
        $ babak2_add_loot("senapan")
    "Sumarno melompat turun dengan hati-hati. Pasukan Laskar memanggul hasil jarahan, dan mereka berdua menghilang di antara rel sebelum senter berikutnya datang."
    jump penyergapan_h2_laporan

label penyergapan_h2_laporan:
    # --- Scene 2.9 INT. Markas - Menjelang Subuh ---
    scene bg markas_subuh with dissolve
    if gw_jarah_failed:
        $ babak2_record_grade("penyergapan", 2, "Gagal")
        show badge gagal zorder 15 at badge_pojok with dissolve
        komandan_laskar muram "Mereka tahu ada orang di rel. Besok mereka lebih waspada, dan kita pun begitu."
    elif gw_day_loot >= 5:
        $ babak2_record_grade("penyergapan", 2, "Sempurna")
        show badge sempurna zorder 15 at badge_pojok with dissolve
        komandan_laskar "Beras, obat, kabel, peluru, senapan. Satu gerbong lagi, dan aku mulai curiga kamu mencuri dari kantor Kolonel."
        sumarno muram "(Pelan) Mereka akan menembaki Baseh setiap fajar, Komandan. Setiap peluru yang kita curi, satu peluru yang tidak sampai ke sana."
        komandan_laskar netral "Itu alasan yang baik untuk bertarung, Marno."
    elif gw_day_loot >= 3:
        $ babak2_record_grade("penyergapan", 2, "Cukup")
        show badge cukup zorder 15 at badge_pojok with dissolve
        komandan_laskar "Obat dan kabel sudah cukup banyak. Pasukan kita bisa bernapas."
    else:
        $ babak2_record_grade("penyergapan", 2, "Minim")
        show badge minim zorder 15 at badge_pojok with dissolve
        komandan_laskar "Sedikit, tapi cukup untuk beberapa orang bertahan. Besok kita tambah."

    hide badge with dissolve
    $ set_sumarno_kostum("dasar")
    return


# ==============================================================================
# HARI 3: "Depo Lokomotif" (Sulit)
# ==============================================================================

label penyergapan_hari_3:

    # --- Scene 3.0 INT. Markas, Bekas Penggilingan Padi - Malam ---
    $ set_sumarno_kostum("dasar")
    scene bg markas_malam with fade
    show figuran kelompok_laskar at figuran_api
    show efek_vignette zorder 5
    show kartu misi_penyergapan_hari3 zorder 15 with dissolve
    pause 1.6
    hide kartu with dissolve
    "Hari 3 — Depo Lokomotif."
    komandan_laskar muram "Depo Lokomotif tua di ujung kota. Kolonel Mayer menyimpan lima gerbong terakhirnya di sana, dengan enam penjaga yang mereka sebut \"terbaik\"."
    pasukan_laskar tegang "Mereka tidak seceroboh dua malam sebelumnya. Mereka berjalan rapat dan menoleh bergantian."
    sumarno "Dan isinya?"
    komandan_laskar netral "Dinamit, peluru, dan sesuatu yang disebut Kolonel sebagai \"dokumen penting\". Dua gerbong pertama akan membantu kita bertahan, dua berikutnya mempersiapkan kita menyerang, dan yang terakhir bisa mengubah segalanya."

    if chapter_2_route == "with_laskar":
        sumarno muram "(Pelan) Saya yang dulu membakar stasiun itu. Sekarang saya harus mencuri dari sisa-sisanya."
        komandan_laskar "Dan kamu tahu setiap sudutnya. Itu keuntungan kita."
    else:
        sumarno "Dulu saya sering melihat kereta berhenti di sana, sepulang sekolah."
        komandan_laskar "Kalau begitu kamu hafal sudutnya. Itu keuntungan kita."

    # --- Scene 3A-1 EXT. Depo Lokomotif Tua - Malam (Misi Sergap Penjaga) ---
    $ set_sumarno_kostum("penyusup")
    scene bg depo_lokomotif with dissolve
    show figuran patroli_tentara at figuran_malam
    show efek_kabut2 at kabut_geser(55.0)
    show efek_vignette zorder 5
    "Atap seng depo itu berderak ditiup angin. Enam siluet berjalan dengan jarak rapat, bergantian menyapukan senter dari kiri ke kanan. Tidak ada celah yang jelas."
    "{i}(Total 6 penjaga. Lingkaran menyusut paling cepat. Siluet lebih sering bersilangan.){/i}"
    pasukan_laskar tegang "(Berbisik) Ini yang paling sulit, Nak. Kalau salah, kita tidak akan sempat mundur."
    sumarno tegang "(Batin) Enam. Ya Allah, kuatkan tanganku. Dan maafkan aku."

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
                pasukan_laskar tegang "(Berbisik, gemetar) Kalau begini terus kita mati semua, No!"
                $ renpy.notify("Peringatan 2/2 — Satu kesalahan lagi berarti gagal.")
            else:
                $ gw_sergap_failed = True
                "Sebuah teriakan membelah malam."
                soldat "Alarm! Alarm! Ada penyusup di depo!"
                "Peluit meraung dari segala arah. Tembakan menghantam seng atap. Prajurit TNI menarik Sumarno, dan ketiganya berlari menyusuri rel sampai suara-suara itu mengecil."
                prajurit_tni "(Terengah) Mereka tahu kita di sini. Pulang, sekarang."
                $ renpy.notify("Sergap gagal")

    if not gw_sergap_failed:
        hide figuran with dissolve
        "Depo itu sunyi. Enam senter padam di enam tempat berbeda. Sumarno berdiri terpaku, menatap telapak tangannya yang gemetar dalam cahaya bulan."
        sumarno sedih "(Batin, nyaris tak terdengar) Enam. Mereka juga punya ibu."
        "Prajurit TNI menepuk bahunya tanpa berkata apa-apa."
        if gw_warnings == 0 and gw_silenced == 6:
            $ semangat_juang += 1
            $ renpy.notify("Semangat Juang++ (Sergap sempurna)")
            prajurit_tni "Tanpa satu kesalahan melawan enam penjaga terbaik? Kalau semua anak muda sepertimu, Belanda sudah lama pulang."

    # --- Scene 3B-1 EXT. Gerbong Kereta, Depo Lokomotif - Tengah Malam (Misi Jarah Gerbong) ---
    scene bg dalam_gerbong with dissolve
    show efek_vignette zorder 5
    $ gw_day_loot = 0
    $ gw_jarah_failed = False
    $ _gw_h3_items = ("minyak", "jaket_bot", "peluru", "dinamit", "dokumen")

    "Lima gerbong berdiri di bawah atap depo yang setengah runtuh. Sumarno memanjat gerbong pertama dengan hati-hati. Debu arang menempel di tangannya."
    if gw_sergap_failed:
        "Alarm masih meraung dari kejauhan. Setiap langkah Sumarno terasa seperti hitungan mundur."

    # Gerbong 1 (gratis)
    "Gerbong pertama dipenuhi jerigen minyak tanah. Sumarno mengangkat satu, mengendusnya, dan menahan bau yang mengingatkannya pada malam di stasiun."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Minyak tanah")

    # Menu 1 (base 10%)
    $ gw_risk = jarah_risk(10, gw_silenced)
    show screen jarah_gerbong_hud(gw_day_loot, gw_risk, _gw_h3_items)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h3_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h3_mundur

    hide screen jarah_gerbong_hud
    "Gerbong kedua menyimpan jaket kulit dan sepatu bot. Sumarno memikirkan para pejuang di hutan yang bertelanjang kaki."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Jaket dan sepatu")

    # Menu 2 (base 20%)
    $ gw_risk = jarah_risk(20, gw_silenced)
    show screen jarah_gerbong_hud(gw_day_loot, gw_risk, _gw_h3_items)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h3_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h3_mundur

    hide screen jarah_gerbong_hud
    "Di gerbong ketiga, peti-peti peluru tersusun sampai atap. Debu dari peti itu membuat Sumarno hampir bersin. Ia menahannya, mata berair."
    pasukan_laskar "(Berbisik dari bawah) Jangan sekarang, Nak. Tahan."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Peluru")

    # Menu 3 (base 35%)
    $ gw_risk = jarah_risk(35, gw_silenced)
    show screen jarah_gerbong_hud(gw_day_loot, gw_risk, _gw_h3_items)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h3_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h3_mundur

    hide screen jarah_gerbong_hud
    "Gerbong keempat dikunci dari luar dengan rantai. Sumarno memotongnya perlahan dengan gunting besi. Di dalamnya, peti kayu bertuliskan peringatan dalam huruf merah: dinamit."
    sumarno tegang "(Batin) Cukup untuk meledakkan satu rel kereta. Atau satu jembatan."
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Dinamit")

    # Menu 4 (base 50%)
    $ gw_risk = jarah_risk(50, gw_silenced)
    show screen jarah_gerbong_hud(gw_day_loot, gw_risk, _gw_h3_items)
    menu:
        "Tetap, jarah gerbong berikutnya (Risiko terlihat: [gw_risk]%%)":
            if renpy.random.randint(1, 100) <= gw_risk:
                jump penyergapan_h3_ketahuan
        "Mundur pelan-pelan":
            jump penyergapan_h3_mundur

    hide screen jarah_gerbong_hud
    show prop dokumen_merah zorder 10 at prop_tengah with dissolve
    "Gerbong kelima adalah gerbong baja berpintu tebal. Sumarno meraba engselnya dan menemukan sebuah celah. Di dalamnya terdapat peti baja kecil berisi tumpukan dokumen bersampul merah."
    show prop dokumen_merah_terbuka zorder 10 at prop_tengah with dissolve
    "Ia membuka satu lembar. Peta, daftar pos jaga, jadwal konvoi, dan sandi radio."
    sumarno kaget "(Batin, terkejut) Ini bukan sekadar rampasan. Ini peta mereka."
    hide prop with dissolve
    $ gw_day_loot += 1
    $ renpy.notify("Rampasan++: Dokumen dan sandi militer Belanda")
    jump penyergapan_h3_mundur

label penyergapan_h3_ketahuan:
    hide screen jarah_gerbong_hud
    $ gw_jarah_failed = True
    "Sebuah jerigen terlepas dari genggamannya dan menghantam lantai baja. Gaungnya memenuhi depo."
    soldat "Siapa itu?! Cari ke seluruh gerbong!"
    "Senter dan suara sepatu bot datang dari semua arah. Sumarno melompat dari pintu belakang, menembus lorong yang ia hafal di luar kepala, dan menghilang ke dalam kabut sementara perintah menggema di belakangnya."
    $ renpy.notify("Jarah gagal. Rampasan hilang")
    jump penyergapan_h3_laporan

label penyergapan_h3_mundur:
    hide screen jarah_gerbong_hud
    $ rampasan += gw_day_loot
    if gw_day_loot >= 1:
        $ babak2_add_loot("minyak")
    if gw_day_loot >= 2:
        $ babak2_add_loot("jaket")
    if gw_day_loot >= 3:
        $ babak2_add_loot("peluru")
    if gw_day_loot >= 4:
        $ babak2_add_loot("dinamit")
        $ babak2_add_keong("penyergapan", 1)
        show prop keong5 zorder 10 at prop_kecil with dissolve
        "Di dekat pintu belakang depo, sebuah cangkang keong terselip di tepi parit hujan. Sumarno menyimpannya ke dalam saku."
        hide prop with dissolve
    if gw_day_loot >= 5:
        $ babak2_add_loot("dokumen")
    "Sumarno mundur selangkah demi selangkah, mengikuti bayangan tiang. Prajurit TNI dan Pasukan Laskar menunggunya di pintu belakang, memanggul hasil jarahan yang sudah mereka kumpulkan."
    jump penyergapan_h3_laporan

label penyergapan_h3_laporan:
    # --- Scene 3.9 INT. Markas - Menjelang Subuh ---
    scene bg markas_subuh with dissolve
    if gw_jarah_failed:
        $ babak2_record_grade("penyergapan", 3, "Gagal")
        show badge gagal zorder 15 at badge_pojok with dissolve
        komandan_laskar muram "Mayer akan memperketat depo itu, dan kita harus lebih berhati-hati."
        sumarno sedih "(Pelan, menggenggam cangkang keong) Maaf, Komandan. Marno akan lebih baik."
    elif gw_day_loot >= 5:
        $ babak2_record_grade("penyergapan", 3, "Sempurna")
        show badge sempurna zorder 15 at badge_pojok with dissolve
        komandan_laskar "Minyak, jaket, peluru, dinamit, dan dokumen mereka. Kolonel Mayer akan bangun besok pagi dan mendapati depo kosong."
        pasukan_laskar "Dan dengan dinamit dan peta itu, Komandan, kita bisa mulai bicara soal rel mereka."
        sumarno muram "(Pelan) Enam penjaga, Komandan. Saya tidak ingin ini menjadi mudah."
        komandan_laskar muram "Tidak akan, Marno. Dan jangan sampai."
    elif gw_day_loot >= 3:
        $ babak2_record_grade("penyergapan", 3, "Cukup")
        show badge cukup zorder 15 at badge_pojok with dissolve
        komandan_laskar "Dinamit saja sudah cukup berharga. Kamu tahu kapan harus berhenti, Marno."
    else:
        $ babak2_record_grade("penyergapan", 3, "Minim")
        show badge minim zorder 15 at badge_pojok with dissolve
        komandan_laskar "Sedikit, tapi benar. Cukup untuk tahu mereka menyembunyikan sesuatu di depo itu."

    hide badge with dissolve
    $ set_sumarno_kostum("dasar")
    return
