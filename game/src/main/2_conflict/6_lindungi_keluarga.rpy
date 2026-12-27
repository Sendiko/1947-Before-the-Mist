# Bab 6: Lindungi Keluarga (Narasi, Dialog, dan Mekanik Gameplay)

default ikatan_keluarga = 0
default cangkang_keong = 0

default lk_hits = 0
default lk_hujan_failed = False
default lk_jatah_penuh = False
default lk_unmet_text = ""

init python:
    class HujanMeriamState:
        """Minimal 4x4 grid stealth/evacuation minigame for Hujan Meriam."""

        def __init__(self, num_units, total_salvos, min_red, max_red, salvo_time=4.5):
            self.total_salvos = total_salvos
            self.min_red = min_red
            self.max_red = max_red
            self.salvo_time = float(salvo_time)
            self.current_salvo = 0
            self.hits = 0
            self.selected_cell = None
            self.phase = "salvo"  # "salvo" or "pause"
            self.timer = self.salvo_time
            self.timer_max = self.salvo_time
            self.red_cells = set()
            self.exploded_cells = set()
            self.explosion_timer = 0.0
            self.keong_cell = None
            self.keong_spawned = False
            self.keong_collected = False
            self.keong_salvo = renpy.random.randint(1, max(1, total_salvos - 1))

            # Place blue units randomly on 4x4 grid (indices 0..15)
            names = ["Ibu", "Adik"] + ["Warga {}".format(i) for i in range(1, max(1, num_units - 1))]
            positions = renpy.random.sample(range(16), num_units)
            self.units = {}
            for pos, name in zip(positions, names):
                self.units[pos] = name

            self.start_next_salvo()

        def start_next_salvo(self):
            self.current_salvo += 1
            self.phase = "salvo"
            self.timer = self.salvo_time
            self.timer_max = self.salvo_time
            self.keong_cell = None
            self.selected_cell = None
            self.exploded_cells = set()
            self.explosion_timer = 0.0

            count = renpy.random.randint(self.min_red, self.max_red)
            # Ensure at least one red marker targets an occupied cell when possible
            unit_cells = list(self.units.keys())
            chosen = set()
            if unit_cells:
                chosen.add(renpy.random.choice(unit_cells))
            remaining = [i for i in range(16) if i not in chosen]
            while len(chosen) < count and remaining:
                pick = renpy.random.choice(remaining)
                chosen.add(pick)
                remaining.remove(pick)
            self.red_cells = chosen

        def start_pause(self):
            self.phase = "pause"
            self.red_cells = set()
            self.selected_cell = None
            # Spawn glowing snail shell on an empty cell during one pause per day (3s window)
            if not self.keong_spawned and self.current_salvo >= self.keong_salvo:
                empty = [i for i in range(16) if i not in self.units]
                if empty:
                    self.keong_cell = renpy.random.choice(empty)
                    self.keong_spawned = True
                    self.timer = 3.0
                    self.timer_max = 3.0
                    return
            self.timer = 1.5
            self.timer_max = 1.5

        def click_cell(self, idx):
            # Collect snail shell if clicked
            if self.keong_cell == idx:
                self.keong_cell = None
                self.keong_collected = True
                return "keong"

            # Select a blue unit
            if idx in self.units:
                if self.selected_cell == idx:
                    self.selected_cell = None
                else:
                    self.selected_cell = idx
                return None

            # Move selected blue unit to empty cell
            if self.selected_cell is not None and idx not in self.units:
                unit_name = self.units.pop(self.selected_cell)
                self.units[idx] = unit_name
                self.selected_cell = None
                return None

            return None

        def tick(self, dt):
            if self.explosion_timer > 0.0:
                self.explosion_timer = max(0.0, self.explosion_timer - dt)
                if self.explosion_timer <= 0.0:
                    self.exploded_cells = set()

            self.timer -= dt
            if self.timer > 0.0:
                return None

            if self.phase == "salvo":
                # Resolve explosion
                hit_units = [self.units[c] for c in self.red_cells if c in self.units]
                self.exploded_cells = set(self.red_cells)
                self.explosion_timer = 0.65
                self.red_cells = set()
                self.selected_cell = None

                if hit_units:
                    self.hits += len(hit_units)
                    hit_family = ("Ibu" in hit_units) or ("Adik" in hit_units)
                    return ("hit", len(hit_units), hit_family)

                if self.current_salvo >= self.total_salvos:
                    return ("success", 0, False)

                self.start_pause()
                return None

            else:
                # Pause finished
                self.keong_cell = None
                if self.current_salvo >= self.total_salvos:
                    return ("success", 0, False)
                self.start_next_salvo()
                return None

    def hujan_meriam_tick(state, dt=0.05):
        res = state.tick(dt)
        if res is not None:
            renpy.end_interaction(res)
        else:
            renpy.restart_interaction()

    def hujan_meriam_click(state, idx):
        res = state.click_cell(idx)
        if res == "keong":
            renpy.notify("Cangkang Keong ditemukan! (+1)")
        renpy.restart_interaction()

    class BagiJatahState:
        """Minimal token allocation state for Bagi Jatah."""

        def __init__(self, needs, tokens):
            self.needs = list(needs)
            self.fulfilled = set()
            self.total_tokens = int(tokens)
            self.tokens_left = int(tokens)

        def toggle(self, need):
            if need in self.fulfilled:
                self.fulfilled.remove(need)
                self.tokens_left += 1
            elif self.tokens_left > 0:
                self.fulfilled.add(need)
                self.tokens_left -= 1

        def all_fulfilled(self):
            return len(self.fulfilled) >= len(self.needs)

        def can_finish(self):
            return self.tokens_left == 0 or self.all_fulfilled()

        def unfulfilled_list(self):
            return [n for n in self.needs if n not in self.fulfilled]

    def bagi_jatah_toggle(state, need):
        state.toggle(need)
        renpy.restart_interaction()


screen hujan_meriam_minigame(state):
    modal True

    timer 0.05 repeat True action Function(hujan_meriam_tick, state, 0.05)

    frame:
        xalign 0.5
        yalign 0.5
        xsize 860
        padding (32, 24)

        vbox:
            spacing 14
            xfill True

            hbox:
                xalign 0.5
                spacing 12
                add "images/minigame/ikon_salvo.png" zoom 0.55 yalign 0.5
                text "HUJAN MERIAM — Salvo [state.current_salvo] / [state.total_salvos]":
                    yalign 0.5
                    size 30
                    bold True

            hbox:
                xfill True
                if state.phase == "salvo":
                    text "SIULAN PELURU! Pindahkan unit biru dari petak merah!" yalign 0.5 size 21 color "#e0563c"
                else:
                    text "Jeda antar salvo — rapikan posisi (ambil keong jika muncul)" yalign 0.5 size 21 color "#a9bf8e"
                hbox:
                    xalign 1.0
                    spacing 8
                    add "images/minigame/ikon_terkena.png" zoom 0.50 yalign 0.5
                    text "Terkena: [state.hits] / 2" yalign 0.5 size 22

            bar:
                value max(0.0, state.timer)
                range state.timer_max
                xfill True
                ysize 18

            grid 4 4:
                xalign 0.5
                spacing 10

                for idx in range(16):
                    $ _has_unit = idx in state.units
                    $ _is_red = idx in state.red_cells
                    $ _is_sel = (state.selected_cell == idx)
                    $ _is_keong = (state.keong_cell == idx)
                    $ _is_boom = (state.explosion_timer > 0.0 and idx in state.exploded_cells)

                    if _is_boom:
                        fixed:
                            xsize 175
                            ysize 88
                            add "images/minigame/ledakan_petak.png" align (0.5, 0.5)
                    elif _is_keong:
                        button:
                            xsize 175
                            ysize 88
                            padding (0, 0)
                            background "images/minigame/petak_aman.png"
                            hover_background "images/minigame/petak_aman_hover.png"
                            action Function(hujan_meriam_click, state, idx)
                            hbox:
                                align (0.5, 0.5)
                                spacing 6
                                add "images/minigame/keong_bercahaya.png" zoom 0.66 yalign 0.5 at mg_kedip
                                text "KEONG!" yalign 0.5 size 18 bold True color "#f0d391"
                    elif _has_unit:
                        $ _unit_label = state.units[idx]
                        $ _unit_icon = "images/minigame/token_ibu.png" if _unit_label == "Ibu" else ("images/minigame/token_adik.png" if _unit_label == "Adik" else "images/minigame/token_warga.png")
                        $ _cell_bg = "images/minigame/petak_terpilih.png" if _is_sel else ("images/minigame/petak_bahaya.png" if _is_red else "images/minigame/petak_aman.png")
                        $ _cell_hover = "images/minigame/petak_terpilih.png" if _is_sel else ("images/minigame/petak_bahaya.png" if _is_red else "images/minigame/petak_aman_hover.png")
                        button:
                            xsize 175
                            ysize 88
                            padding (0, 0)
                            background _cell_bg
                            hover_background _cell_hover
                            action Function(hujan_meriam_click, state, idx)
                            hbox:
                                align (0.5, 0.5)
                                spacing 6
                                add _unit_icon zoom 0.78 yalign 0.5
                                vbox:
                                    yalign 0.5
                                    text "[_unit_label]" size 17 bold True color "#ede6d6"
                                    if _is_red:
                                        text "BAHAYA!" size 14 bold True color "#ffb4a2"
                    elif _is_red:
                        button:
                            xsize 175
                            ysize 88
                            padding (0, 0)
                            background "images/minigame/petak_target.png"
                            hover_background "images/minigame/petak_bahaya.png"
                            action Function(hujan_meriam_click, state, idx)
                            text "SASARAN" align (0.5, 0.5) size 17 bold True color "#eaa08e"
                    else:
                        button:
                            xsize 175
                            ysize 88
                            padding (0, 0)
                            background "images/minigame/petak_aman.png"
                            hover_background "images/minigame/petak_aman_hover.png"
                            action Function(hujan_meriam_click, state, idx)
                            text "Aman" align (0.5, 0.5) size 17 color "#a39a8d"

            text "Klik unit untuk memilih, lalu klik petak aman untuk memindahkan.":
                xalign 0.5
                size 18
                color "#bdb3a6"


screen bagi_jatah_minigame(state):
    modal True

    $ _need_icons = {
        "Makanan Anak-anak": "images/minigame/need_makanan_anak.png",
        "Air Bersih": "images/minigame/need_air_bersih.png",
        "Obat Luka": "images/minigame/need_obat_luka.png",
        "Selimut": "images/minigame/need_selimut.png",
        "Makanan Lansia": "images/minigame/need_makanan_lansia.png",
        "Obat Darurat (Korban Meriam)": "images/minigame/need_obat_darurat.png",
    }

    frame:
        xalign 0.5
        yalign 0.5
        xsize 820
        padding (36, 28)

        vbox:
            spacing 16
            xfill True

            text "BAGI JATAH — Dapur Umum Baseh":
                xalign 0.5
                size 30
                bold True

            vbox:
                xalign 0.5
                spacing 6
                text "Token Jatah Tersisa: [state.tokens_left] / [state.total_tokens]":
                    xalign 0.5
                    size 22
                    color "#e9c27a"
                hbox:
                    xalign 0.5
                    spacing 8
                    for _ti in range(state.total_tokens):
                        if _ti < state.tokens_left:
                            add "images/minigame/token_jatah.png" zoom 0.65
                        else:
                            add "images/minigame/token_jatah_pakai.png" zoom 0.65

            vbox:
                spacing 10
                xfill True
                for need in state.needs:
                    $ _done = need in state.fulfilled
                    $ _n_icon = _need_icons.get(need, "images/minigame/need_makanan_anak.png")
                    hbox:
                        xfill True
                        hbox:
                            spacing 12
                            yalign 0.5
                            add _n_icon zoom 0.52 yalign 0.5
                            text "[need]" yalign 0.5 size 21
                        if _done:
                            textbutton "Terpenuhi (Batalkan)":
                                xalign 1.0
                                yalign 0.5
                                xsize 250
                                ysize 52
                                background Frame("images/minigame/tombol_aktif.png", 16, 12)
                                hover_background Frame("images/minigame/tombol_hover.png", 16, 12)
                                text_align (0.5, 0.5)
                                text_size 18
                                text_color "#ede6d6"
                                activate_sound suara_tombol("ui_token_01")
                                action Function(bagi_jatah_toggle, state, need)
                        else:
                            textbutton "Beri Jatah":
                                xalign 1.0
                                yalign 0.5
                                xsize 250
                                ysize 52
                                background Frame("images/minigame/tombol_idle.png", 16, 12)
                                hover_background Frame("images/minigame/tombol_hover.png", 16, 12)
                                text_align (0.5, 0.5)
                                text_size 18
                                text_color "#ede6d6"
                                sensitive (state.tokens_left > 0)
                                activate_sound suara_tombol("ui_token_01")
                                action Function(bagi_jatah_toggle, state, need)

            textbutton "Selesai Membagi":
                xalign 0.5
                xsize 260
                ysize 56
                background Frame("images/minigame/tombol_idle.png", 16, 12)
                hover_background Frame("images/minigame/tombol_hover.png", 16, 12)
                text_align (0.5, 0.5)
                text_size 20
                text_color "#ede6d6"
                sensitive state.can_finish()
                action Return("done")


# ==============================================================================
# ENTRY POINT BAB 6: LINDUNGI KELUARGA
# ==============================================================================

label lindungi_keluarga:
    jump babak2_hub


# ==============================================================================
# HARI 1: "Petak Kebun" (Mudah)
# ==============================================================================

label lindungi_keluarga_hari_1:

    # --- Scene 1.0 EXT. Posko Evakuasi, Desa Baseh - Menjelang Subuh ---
    $ set_sumarno_kostum("dasar")
    scene bg baseh_tenda_subuh with fade
    show figuran barisan_pengungsi_jauh at figuran_kabut
    show efek_kabut3 at kabut_geser(90.0)
    show kartu misi_lindungi_keluarga_hari1 zorder 15 with dissolve
    pause 1.6
    hide kartu with dissolve
    "Hari 1 — Petak Kebun."
    "Kabut turun pekat. Sumarno dan Paman muncul dari jalur tikus, napas mengepul. Ibu yang sedang menyalakan tungku di dapur umum menoleh, lalu menjatuhkan sendok kayunya."
    ibu kaget "Marno? Kamu kembali?"
    sumarno "Marno ikut Paman, Bu. Marno tidak mau jauh dari Ibu dan Adik."

    if chapter_2_route == "with_laskar":
        ibu netral "(Menyentuh baju Sumarno) Bau bensinnya sudah hilang. Tapi Ibu tahu kamu masih membawa api itu di dadamu."
    else:
        ibu netral "(Memeluknya erat) Ibu lega kamu kembali. Tapi Ibu juga tahu kamu tidak datang untuk duduk diam."

    "Adik berlari dan memeluk kaki Sumarno. Tangannya menunjuk saku dada kakaknya."
    adik "Kak, kereta apinya masih ikut jaga Kakak?"
    sumarno "(Menepuk saku) Masih, Dik. Dia rajin sekali."
    "Paman menarik Pak Lurah ke tengah balai bambu. Dengan ranting, ia menggambar kotak-kotak di tanah: empat kali empat."
    paman muram "Semalam Paman hitung. Meriam mereka menembak tiap pukul lima. Dari kilatan di kota sampai pelurunya jatuh di sini, siulannya tiga hitungan. Tiga hitungan, itu waktu kita."
    pak_lurah "Lereng ini kita bagi jadi enam belas petak. Satu petak, satu keluarga. Yang berdiri di petak yang ditunjuk, pindah."
    paman netral "No, kamu paling gesit. Kamu pengawas petak. Teriakkan yang terancam, bantu mereka berpindah."
    sumarno tegang "(Menatap kotak-kotak itu) Seperti main petak umpet dengan Adik. Hanya saja yang jaga membawa meriam."
    "{i}(Tutorial: klik unit biru di petak merah lalu klik petak aman sebelum waktu habis.){/i}"

    # --- Scene 1A-1 EXT. Lereng Baseh - Subuh, Pukul 05.00 (Hujan Meriam) ---
    scene bg baseh_lereng with dissolve
    show efek_kabut3 at kabut_geser(85.0)
    "Siulan panjang membelah fajar. Dari kejauhan, kilatan oranye berkedip di arah kota."
    scene bg baseh_lereng_salvo with Dissolve(0.15)
    show efek_kilatan zorder 5 at kilat
    with vpunch
    "{i}(Total 4 salvo. Marker merah muncul 1 sampai 2 per salvo. Timer 3 detik. Pindahkan unit biru ke petak aman.){/i}"
    paman tegang "(Berteriak) Petak merah! Pindah! Pindah!"
    sumarno tegang "(Batin) Tiga hitungan. Satu, dua..."

    $ lk_hits = 0
    $ lk_hujan_failed = False
    $ _salvo_time = 5.5 if (babak2_has_intel("Tembakan artileri ke lereng selatan setiap fajar pukul 05.00") or telik_sandi_got_artileri_intel) else 4.5
    $ _hm_state = HujanMeriamState(4, 4, 1, 2, _salvo_time)
    $ _hm_done = False

    while not _hm_done:
        call screen hujan_meriam_minigame(_hm_state)
        $ _hm_kind, _hm_count, _hm_family = _return
        $ lk_hits = _hm_state.hits

        if _hm_kind == "success":
            $ _hm_done = True
            if _hm_state.keong_collected:
                $ babak2_add_keong("lindungi_keluarga", 1)
                show prop keong6 zorder 10 at prop_kecil with dissolve
                "Di tepi parit, sebuah cangkang keong masih utuh di antara tanah basah. Sumarno memungutnya untuk Adik."
                hide prop with dissolve
            show efek_debu zorder 5 at debu_turun
            "Salvo terakhir jatuh di lereng kosong. Yang tersisa hanya debu, bau mesiu, dan hening."
            paman netral "(Menghela napas) Empat salvo, semuanya selamat. Kamu belajar cepat, No."
            if lk_hits == 0:
                $ ikatan_keluarga += 1
                $ renpy.notify("Ikatan Keluarga++ (Hujan Meriam sempurna)")
                pak_lurah "Tidak ada yang tergores? Marno, kamu ini anak lurah atau anak malaikat?"
        else:
            show efek_kilatan zorder 5 at kilat
            with vpunch
            show efek_debu zorder 5 at debu_turun
            if lk_hits == 1:
                if _hm_family:
                    "Debu menutup mata Sumarno. Saat ia berkedip, Ibu terjatuh dengan lutut berdarah, Adik menjerit di sampingnya."
                    sumarno kaget "(Panik) Ibu! Adik!"
                    ibu tegang "(Menahan sakit) Ibu tidak apa-apa, No. Selamatkan yang lain dulu!"
                else:
                    "Dentuman mengguncang lereng. Seorang warga terpental dan memegangi lengannya yang berdarah. Debu dan serpihan bambu berhamburan."
                    warga_pengungsi "(Meringis) Pecahan! Saya tidak apa-apa, cepat pindah ke yang lain!"
                    paman tegang "(Tajam) Jangan melamun, No! Lihat cincinnya, jangan dengar tangisnya!"
                $ renpy.notify("Peringatan 1/2")
            elif lk_hits == 2:
                "Peluru kedua jatuh lebih dekat. Seorang nenek terhuyung dan dipapah dua warga ke kolong balai."
                paman muram "(Berbisik, rahangnya mengeras) Dua kali, No. Kalau tiga, kita tidak sempat mengevakuasi semuanya."
                $ renpy.notify("Peringatan 2/2 — Satu terkena lagi berarti gagal.")
            else:
                $ lk_hujan_failed = True
                $ _hm_done = True
                if _hm_state.keong_collected:
                    $ babak2_add_keong("lindungi_keluarga", 1)
                "Sebuah ledakan menghantam petak di dekat dapur umum. Warga berhamburan tanpa arah."
                pak_lurah "(Berteriak) Semua masuk parit! Sekarang!"
                "Sumarno menarik Adik dan Ibu ke parit, menutup tubuh mereka dengan badannya sampai dentuman terakhir mereda."
                sumarno sedih "(Batin, terengah) Aku terlalu lambat... Aku tidak bisa menyelamatkan semua."
                $ renpy.notify("Hujan Meriam gagal — kebutuhan Obat bertambah")

            if not _hm_done:
                if _hm_state.current_salvo >= _hm_state.total_salvos:
                    $ _hm_done = True
                    if _hm_state.keong_collected:
                        $ babak2_add_keong("lindungi_keluarga", 1)
                    "Salvo terakhir jatuh di lereng kosong. Yang tersisa hanya debu, bau mesiu, dan hening."
                    paman netral "(Menghela napas) Empat salvo, semuanya selamat. Kamu belajar cepat, No."
                else:
                    $ _hm_state.start_next_salvo()

    # --- Scene 1B-1 EXT. Dapur Umum, Balai Bambu - Pagi (Bagi Jatah) ---
    scene bg baseh_dapur with dissolve
    show efek_kabut3 at kabut_geser(95.0)
    "Pagi merayap di antara kabut. Bubur encer mengepul di panci besar. Ibu dan para ibu lain menunggu keputusan Sumarno. Di meja, ada tiga token jatah."
    ibu netral "Biar Ibu yang bagi, No. Kamu cukup bilang mana yang paling mendesak."
    sumarno netral "(Menimbang) Adik dan anak-anak dulu. Setelah itu air, lalu obat untuk yang terluka tadi."

    $ _needs = ["Makanan Anak-anak", "Air Bersih", "Obat Luka"]
    if lk_hujan_failed:
        $ _needs.append("Obat Darurat (Korban Meriam)")
    $ _bj_state = BagiJatahState(_needs, 3 + babak2_matching_loot_bonus())
    call screen bagi_jatah_minigame(_bj_state)
    $ lk_jatah_penuh = _bj_state.all_fulfilled()

    if lk_jatah_penuh:
        ibu "(Tersenyum) Hari ini cukup untuk semuanya. Syukurlah."
    else:
        $ lk_unmet_text = ", ".join(_bj_state.unfulfilled_list())
        $ renpy.notify("Belum terpenuhi: " + lk_unmet_text)
        ibu muram "(Pelan) Besok kita cari lebih banyak, No. Sisanya kita bagi rata."

    # --- Scene 1.9 EXT. Balai Bambu, Posko Baseh - Senja ---
    if lk_hujan_failed:
        scene bg baseh_balai_debu with dissolve
    else:
        scene bg baseh_balai with dissolve
    show figuran barisan_pengungsi_jauh at figuran_kabut
    if lk_hujan_failed:
        $ babak2_record_grade("lindungi_keluarga", 1, "Gagal")
        show badge gagal zorder 15 at badge_pojok with dissolve
        ibu sedih "(Mengusap kepala Sumarno) Kamu sudah berusaha, No. Besok kita coba lagi."
        sumarno sedih "(Menunduk) Maaf, Bu."
    elif lk_hits == 0 and lk_jatah_penuh:
        $ babak2_record_grade("lindungi_keluarga", 1, "Sempurna")
        show badge sempurna zorder 15 at badge_pojok with dissolve
        paman "Tidak ada yang hilang hari ini. Tapi besok mereka akan menembak lebih dekat."
        sumarno "(Menatap Adik yang menyusun batu kecil) Marno siap, Paman."
    elif lk_hits <= 1:
        $ babak2_record_grade("lindungi_keluarga", 1, "Cukup")
        show badge cukup zorder 15 at badge_pojok with dissolve
        paman "Satu luka kecil, itu harga yang bisa kita bayar. Besok lebih baik lagi."
    else:
        $ babak2_record_grade("lindungi_keluarga", 1, "Minim")
        show badge minim zorder 15 at badge_pojok with dissolve
        paman "Dua orang terluka, No. Tapi mereka masih hidup. Itu yang paling penting."

    hide badge with dissolve
    return


# ==============================================================================
# HARI 2: "Siulan di Atas Kabut" (Sedang)
# ==============================================================================

label lindungi_keluarga_hari_2:

    # --- Scene 2.0 EXT. Posko Evakuasi, Desa Baseh - Malam ---
    $ set_sumarno_kostum("dasar")
    scene bg baseh_tenda_senja with fade
    show figuran barisan_pengungsi_jauh at figuran_kabut
    show efek_kabut3 at kabut_geser(90.0)
    show kartu misi_lindungi_keluarga_hari2 zorder 15 with dissolve
    pause 1.6
    hide kartu with dissolve
    "Hari 2 — Siulan di Atas Kabut."
    "Tenda-tenda lebih padat. Beberapa pengungsi baru datang dari Karangnangka dengan wajah penuh debu."
    pak_lurah "Kemarin cuma enam petak yang dipakai. Besok bisa dua belas. Peluru mereka makin berani turun ke lembah."
    mantri_karto "(Mengusap peluh) Saya butuh obat lebih banyak, Pak. Luka kemarin sudah mulai bernanah."

    if babak2_has_loot("obat") or penyergapan_got_obat_h2:
        sumarno "Mantri, ini dari kawan-kawan di rel. Perban dan kina untuk lukanya."
        mantri_karto "(Terkejut) Kamu membawa ini dari kota? Tuhan masih menyisakan jalan."

    paman muram "Besok pukul lima, No. Siulannya tetap tiga hitungan, tapi kali ini lebih banyak yang harus kamu pindahkan."

    # --- Scene 2A-1 EXT. Lereng Baseh - Subuh, Pukul 05.00 (Hujan Meriam) ---
    scene bg baseh_lereng with dissolve
    show efek_kabut3 at kabut_geser(85.0)
    "Kabut tipis tak lagi cukup menyembunyikan tenda. Siulan pertama membelah langit."
    scene bg baseh_lereng_salvo with Dissolve(0.15)
    show efek_kilatan zorder 5 at kilat
    with vpunch
    "{i}(Total 5 salvo. Marker merah muncul 2 sampai 3 per salvo. 6 unit biru. Timer 3 detik.){/i}"
    sumarno tegang "(Batin) Enam orang di enam petak. Aku tidak boleh salah menghitung."

    $ lk_hits = 0
    $ lk_hujan_failed = False
    $ _salvo_time = 5.5 if (babak2_has_intel("Tembakan artileri ke lereng selatan setiap fajar pukul 05.00") or telik_sandi_got_artileri_intel) else 4.5
    $ _hm_state = HujanMeriamState(6, 5, 2, 3, _salvo_time)
    $ _hm_done = False

    while not _hm_done:
        call screen hujan_meriam_minigame(_hm_state)
        $ _hm_kind, _hm_count, _hm_family = _return
        $ lk_hits = _hm_state.hits

        if _hm_kind == "success":
            $ _hm_done = True
            if _hm_state.keong_collected:
                $ babak2_add_keong("lindungi_keluarga", 1)
                show prop keong6 zorder 10 at prop_kecil with dissolve
                "Sebuah cangkang keong terguling ke tepi parit saat tanah bergetar. Sumarno menyimpannya ke dalam saku."
                hide prop with dissolve
            show efek_debu zorder 5 at debu_turun
            "Setelah salvo terakhir, lereng Baseh kembali senyap. Para warga keluar dari parit dan saling memeriksa."
            paman netral "(Mengangguk pelan) Bagus, No. Mayer mulai kehilangan kesabaran."
            if lk_hits == 0:
                $ ikatan_keluarga += 1
                $ renpy.notify("Ikatan Keluarga++ (Hujan Meriam sempurna)")
                pak_lurah "Lima salvo tanpa luka. Kalau semua pengawas seperti kamu, kami bisa tidur nyenyak."
        else:
            show efek_kilatan zorder 5 at kilat
            with vpunch
            show efek_debu zorder 5 at debu_turun
            if lk_hits == 1:
                "Sebuah peluru jatuh tepat di tepi kebun. Seorang bapak jatuh tersungkur dan dipapah ke kolong balai."
                paman tegang "(Berteriak) Fokus, No! Satu lagi dan mereka tidak akan berhenti!"
                $ renpy.notify("Peringatan 1/2")
            elif lk_hits == 2:
                "Serpihan bambu menggores wajah seorang ibu muda. Bayinya menjerit."
                ibu sedih "(Memeluk bayi itu, lirih) Marno, jangan lihat kami. Lihat petaknya."
                $ renpy.notify("Peringatan 2/2 — Satu terkena lagi berarti gagal.")
            else:
                $ lk_hujan_failed = True
                $ _hm_done = True
                if _hm_state.keong_collected:
                    $ babak2_add_keong("lindungi_keluarga", 1)
                "Sebuah dentuman besar mengguncang balai bambu. Atapnya miring dan debu menutup pandangan."
                pak_lurah "Masuk parit! Cepat!"
                "Sumarno menyeret anak-anak ke dalam parit, menutup telinga mereka dengan telapak tangannya."
                sumarno sedih "(Batin) Kenapa tiga hitungan begitu pendek?"
                $ renpy.notify("Hujan Meriam gagal — kebutuhan Obat bertambah")

            if not _hm_done:
                if _hm_state.current_salvo >= _hm_state.total_salvos:
                    $ _hm_done = True
                    if _hm_state.keong_collected:
                        $ babak2_add_keong("lindungi_keluarga", 1)
                    "Setelah salvo terakhir, lereng Baseh kembali senyap. Para warga keluar dari parit dan saling memeriksa."
                    paman netral "(Mengangguk pelan) Bagus, No. Mayer mulai kehilangan kesabaran."
                else:
                    $ _hm_state.start_next_salvo()

    # --- Scene 2B-1 EXT. Dapur Umum, Balai Bambu - Pagi (Bagi Jatah) ---
    scene bg baseh_dapur with dissolve
    show efek_kabut3 at kabut_geser(95.0)
    "Persediaan menipis. Panci bubur sudah terlihat dasarnya. Ada empat kebutuhan, tapi hanya tiga token jatah."
    mantri_karto "(Pelan) Kita tidak bisa memenuhi semuanya, Marno. Siapa yang kamu pilih?"
    sumarno muram "(Menarik napas) Mereka yang paling lemah dulu. Sisanya kita cari lagi."

    if babak2_matching_loot_bonus() > 0:
        ibu "(Menatap Sumarno) Ada yang lebih dari yang Ibu kira. Dari mana?"
        sumarno netral "Dari teman-teman, Bu."

    $ _needs = ["Makanan Anak-anak", "Air Bersih", "Obat Luka", "Selimut"]
    if lk_hujan_failed:
        $ _needs.append("Obat Darurat (Korban Meriam)")
    $ _bj_state = BagiJatahState(_needs, 3 + babak2_matching_loot_bonus())
    call screen bagi_jatah_minigame(_bj_state)
    $ lk_jatah_penuh = _bj_state.all_fulfilled()
    if not lk_jatah_penuh:
        $ lk_unmet_text = ", ".join(_bj_state.unfulfilled_list())
        $ renpy.notify("Belum terpenuhi: " + lk_unmet_text)

    # --- Scene 2.9 EXT. Balai Bambu, Posko Baseh - Senja ---
    if lk_hujan_failed:
        scene bg baseh_balai_debu with dissolve
    else:
        scene bg baseh_balai with dissolve
    show figuran barisan_pengungsi_jauh at figuran_kabut
    if lk_hujan_failed:
        $ babak2_record_grade("lindungi_keluarga", 2, "Gagal")
        show badge gagal zorder 15 at badge_pojok with dissolve
        ibu sedih "Besok kita bangun lagi, No. Kamu tidak sendirian."
    elif lk_hits == 0:
        $ babak2_record_grade("lindungi_keluarga", 2, "Sempurna")
        show badge sempurna zorder 15 at badge_pojok with dissolve
        pak_lurah "Dua hari berturut-turut tanpa korban. Orang-orang mulai percaya pada petak-petakmu, No."
        paman muram "Besok yang terberat. Kolonel Mayer tidak suka kalah."
    elif lk_hits == 1:
        $ babak2_record_grade("lindungi_keluarga", 2, "Cukup")
        show badge cukup zorder 15 at badge_pojok with dissolve
        paman "Satu orang terluka. Tapi masih ada kesempatan besok."
    else:
        $ babak2_record_grade("lindungi_keluarga", 2, "Minim")
        show badge minim zorder 15 at badge_pojok with dissolve
        pak_lurah "Dua orang terluka, tapi kita masih berdiri. Itu cukup."

    hide badge with dissolve
    return


# ==============================================================================
# HARI 3: "Salvo Penutup" (Sulit)
# ==============================================================================

label lindungi_keluarga_hari_3:

    # --- Scene 3.0 EXT. Posko Evakuasi, Desa Baseh - Malam ---
    $ set_sumarno_kostum("dasar")
    scene bg baseh_balai with fade
    show figuran kerumunan_pengungsi at figuran_kabut
    show efek_kabut3 at kabut_geser(90.0)
    show kartu misi_lindungi_keluarga_hari3 zorder 15 with dissolve
    pause 1.6
    hide kartu with dissolve
    "Hari 3 — Salvo Penutup."
    "Pak Lurah mengumpulkan semua warga di balai. Wajah-wajah lelah, tapi tak ada yang beranjak."
    pak_lurah "Besok mereka menembak dengan semua yang mereka punya. Delapan petak harus berpindah dalam satu napas."
    sumarno "Marno yang mengomando, Pak. Marno janji tidak akan ada yang tertinggal."
    adik sedih "(Menarik baju Sumarno) Kak, kalau besok Kakak tidak pulang, kereta apinya ikut tidak pulang?"
    sumarno "(Berjongkok, tersenyum) Kereta apinya akan pulang bersama Kakak. Dengan gerbong-gerbong baru."

    if chapter_2_route == "with_laskar":
        paman "Kamu menyalakan api di kota. Besok, kamu padamkan ketakutan di sini."
    else:
        paman "Kamu menahan diri demi mereka. Besok, buktikan itu bukan sia-sia."

    # --- Scene 3A-1 EXT. Lereng Baseh - Subuh, Pukul 05.00 (Hujan Meriam) ---
    scene bg baseh_lereng with dissolve
    show efek_kabut3 at kabut_geser(85.0)
    "Siulan paling nyaring terdengar dari kota. Kali ini bukan satu, melainkan beruntun."
    scene bg baseh_lereng_salvo with Dissolve(0.15)
    show efek_kilatan zorder 5 at kilat
    with vpunch
    "{i}(Total 6 salvo. Marker merah muncul 3 sampai 4 per salvo. 8 unit biru. Timer 3 detik.){/i}"
    paman tegang "(Berteriak) Semua petak! Jangan berhenti bergerak!"
    sumarno tegang "(Batin) Delapan. Empat petak merah. Satu, dua, tiga..."

    $ lk_hits = 0
    $ lk_hujan_failed = False
    $ _salvo_time = 5.5 if (babak2_has_intel("Tembakan artileri ke lereng selatan setiap fajar pukul 05.00") or telik_sandi_got_artileri_intel) else 4.5
    $ _hm_state = HujanMeriamState(8, 6, 3, 4, _salvo_time)
    $ _hm_done = False

    while not _hm_done:
        call screen hujan_meriam_minigame(_hm_state)
        $ _hm_kind, _hm_count, _hm_family = _return
        $ lk_hits = _hm_state.hits

        if _hm_kind == "success":
            $ _hm_done = True
            if _hm_state.keong_collected:
                $ babak2_add_keong("lindungi_keluarga", 1)
                show prop keong6 zorder 10 at prop_kecil with dissolve
                "Di sela rumput basah di bibir parit, Sumarno memungut sebuah cangkang keong lagi untuk gerbong Adik."
                hide prop with dissolve
            show efek_debu zorder 5 at debu_turun
            "Salvo terakhir jatuh. Hening panjang menyelimuti lereng. Perlahan, para warga keluar dari parit."
            pak_lurah "(Terisak) Semuanya selamat. Semuanya."
            sumarno netral "(Batin, menatap telapak tangannya) Aku tidak menyalakan api kali ini. Aku memadamkannya."
            if lk_hits == 0:
                $ ikatan_keluarga += 1
                $ renpy.notify("Ikatan Keluarga++ (Hujan Meriam sempurna)")
                paman netral "(Menepuk bahu Sumarno) Kamu bukan lagi keponakan Paman, No. Kamu penjaga mereka semua."
        else:
            show efek_kilatan zorder 5 at kilat
            with vpunch
            show efek_debu zorder 5 at debu_turun
            if lk_hits == 1:
                "Tanah bergetar hebat. Seorang bapak terjatuh, dan warga lain segera menariknya ke parit."
                pak_lurah "(Berteriak) Marno! Jangan berhenti!"
                $ renpy.notify("Peringatan 1/2")
            elif lk_hits == 2:
                "Dua peluru jatuh nyaris bersamaan. Debu menutup langit, dan terdengar jeritan di antara kabut."
                paman tegang "(Parau) Satu lagi, No, dan semuanya hancur!"
                $ renpy.notify("Peringatan 2/2 — Satu terkena lagi berarti gagal.")
            else:
                $ lk_hujan_failed = True
                $ _hm_done = True
                if _hm_state.keong_collected:
                    $ babak2_add_keong("lindungi_keluarga", 1)
                "Sebuah ledakan menyapu seluruh petak bawah. Warga berhamburan masuk parit tanpa aba-aba."
                sumarno sedih "(Batin, tersengal) Aku tidak sanggup... mereka terlalu banyak."
                "Ibu menarik Sumarno ke dalam parit, memeluknya erat."
                ibu sedih "Cukup, No. Kamu sudah berjuang. Biarkan sisanya kita hadapi bersama."
                $ renpy.notify("Hujan Meriam gagal — kebutuhan Obat bertambah")

            if not _hm_done:
                if _hm_state.current_salvo >= _hm_state.total_salvos:
                    $ _hm_done = True
                    if _hm_state.keong_collected:
                        $ babak2_add_keong("lindungi_keluarga", 1)
                    "Salvo terakhir jatuh. Hening panjang menyelimuti lereng. Perlahan, para warga keluar dari parit."
                    pak_lurah "(Terisak) Semuanya selamat. Semuanya."
                    sumarno netral "(Batin, menatap telapak tangannya) Aku tidak menyalakan api kali ini. Aku memadamkannya."
                else:
                    $ _hm_state.start_next_salvo()

    # --- Scene 3B-1 EXT. Dapur Umum, Balai Bambu - Pagi (Bagi Jatah) ---
    scene bg baseh_dapur with dissolve
    show efek_kabut3 at kabut_geser(95.0)
    "Tak ada yang bicara. Dapur umum nyaris kosong. Ada lima kebutuhan dan hanya empat token jatah."
    ibu "(Pelan) Kita punya sedikit, tapi kita punya satu sama lain."
    sumarno netral "(Mengambil token terakhir) Biar yang paling lemah makan dulu."

    $ _needs = ["Makanan Anak-anak", "Air Bersih", "Obat Luka", "Selimut", "Makanan Lansia"]
    if lk_hujan_failed:
        $ _needs.append("Obat Darurat (Korban Meriam)")
    $ _bj_state = BagiJatahState(_needs, 4 + babak2_matching_loot_bonus())
    call screen bagi_jatah_minigame(_bj_state)
    $ lk_jatah_penuh = _bj_state.all_fulfilled()

    if lk_jatah_penuh:
        mantri_karto "(Tersenyum lelah) Tiga hari berturut-turut, tak ada yang kelaparan. Ini keajaiban kecil."
    else:
        $ lk_unmet_text = ", ".join(_bj_state.unfulfilled_list())
        $ renpy.notify("Belum terpenuhi: " + lk_unmet_text)
        mantri_karto "Kita akan bertahan, Nak. Dengan cara kita sendiri."

    # --- Scene 3.9 EXT. Balai Bambu, Posko Baseh - Senja ---
    if lk_hujan_failed:
        scene bg baseh_balai_debu with dissolve
    else:
        scene bg baseh_balai with dissolve
    show figuran barisan_pengungsi_jauh at figuran_kabut
    if lk_hujan_failed:
        $ babak2_record_grade("lindungi_keluarga", 3, "Gagal")
        show badge gagal zorder 15 at badge_pojok with dissolve
        ibu sedih "(Lembut) Mereka tidak menyalahkanmu, No. Kami semua masih di sini."
        sumarno sedih "(Menunduk) Marno akan lebih baik, Bu."
    elif lk_hits == 0:
        $ babak2_record_grade("lindungi_keluarga", 3, "Sempurna")
        show badge sempurna zorder 15 at badge_pojok with dissolve
        ibu "(Mengusap pipi Sumarno) Tiga hari, tidak ada yang hilang. Ibu bangga, No."
        adik "(Menyodorkan batu kecil) Kak, ini gerbong baru. Tapi masih belum sepanjang yang dulu."
        sumarno sedih "(Tersenyum, menahan tangis) Nanti Kakak buatkan yang lebih panjang, Dik."
    elif lk_hits == 1:
        $ babak2_record_grade("lindungi_keluarga", 3, "Cukup")
        show badge cukup zorder 15 at badge_pojok with dissolve
        paman "Satu luka kecil dari tiga hari yang panjang. Kamu sudah melakukan yang terbaik."
    else:
        $ babak2_record_grade("lindungi_keluarga", 3, "Minim")
        show badge minim zorder 15 at badge_pojok with dissolve
        paman "Dua orang terluka, No. Tapi mereka masih hidup. Itu yang paling penting."

    hide badge with dissolve
    return
