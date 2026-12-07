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
            self.timer -= dt
            if self.timer > 0.0:
                return None

            if self.phase == "salvo":
                # Resolve explosion
                hit_units = [self.units[c] for c in self.red_cells if c in self.units]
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

    ## Tampilan: kit minigame (src/images/minigame_ui.rpy)
    $ _ledak = state.phase == "salvo" and state.timer < 0.35

    frame:
        style "mg_panel"
        xalign 0.5
        yalign 0.5
        xsize 900

        vbox:
            spacing 14
            xfill True

            hbox:
                xfill True
                vbox:
                    text "LINDUNGI KELUARGA  ·  LERENG BASEH" style "mg_label"
                    text "Hujan Meriam" style "mg_judul"
                hbox:
                    xalign 1.0
                    yalign 0.5
                    spacing 12
                    add "ikon_salvo" yalign 0.5
                    text "[state.current_salvo]/[state.total_salvos]" style "mg_judul" size 30 yalign 0.5
                    null width 16
                    add "ikon_terkena" yalign 0.5
                    text "[state.hits]/2" style "mg_judul" size 30 yalign 0.5 color ("#ff8a6a" if state.hits else "#f3ead8")

            if state.phase == "salvo":
                text "Siulan peluru! Pindahkan warga dari petak sasaran!" style "mg_isi" color "#ff8a6a"
            else:
                text "Jeda antarsalvo. Rapikan posisi, ambil keong kalau muncul." style "mg_isi" color "#c6d4b0"

            bar value max(0.0, state.timer) range state.timer_max style "mg_bar" xfill True

            grid 4 4:
                xalign 0.5
                spacing 10

                for idx in range(16):
                    $ _unit = state.units.get(idx)
                    $ _is_red = idx in state.red_cells
                    $ _is_sel = (state.selected_cell == idx)

                    if state.keong_cell == idx:
                        $ _bg = "petak_aman"
                    elif _is_sel:
                        $ _bg = "petak_terpilih"
                    elif _is_red and _unit:
                        $ _bg = "petak_bahaya"
                    elif _is_red:
                        $ _bg = "petak_target"
                    else:
                        $ _bg = "petak_aman"

                    button:
                        xysize (175, 88)
                        background _bg
                        hover_background ("petak_aman_hover" if _bg == "petak_aman" else _bg)
                        action Function(hujan_meriam_click, state, idx)

                        if state.keong_cell == idx:
                            add "keong_bercahaya" align (0.5, 0.5) zoom 0.85 at mg_kedip
                        elif _unit:
                            $ _tok = "token_ibu" if _unit == "Ibu" else ("token_adik" if _unit == "Adik" else "token_warga")
                            hbox:
                                align (0.5, 0.5)
                                spacing 6
                                add _tok zoom 0.95 yalign 0.5
                                text _unit style "mg_isi" size 20 yalign 0.5
                        if _ledak and _is_red:
                            add "ledakan_petak"

            text "Klik warga untuk memilih, lalu klik petak aman untuk memindahkan." style "mg_isi" size 22 xalign 0.5 color "#bdb3a6"


screen bagi_jatah_minigame(state):
    modal True

    ## Tampilan: kit minigame (src/images/minigame_ui.rpy)
    frame:
        style "mg_panel"
        xalign 0.5
        yalign 0.5
        xsize 860

        vbox:
            spacing 16
            xfill True

            vbox:
                text "LINDUNGI KELUARGA  ·  DAPUR UMUM BASEH" style "mg_label"
                text "Bagi Jatah" style "mg_judul"

            hbox:
                spacing 8
                text "Token jatah" style "mg_isi" yalign 0.5
                null width 10
                for _i in range(state.total_tokens):
                    add ("token_jatah" if _i < state.tokens_left else "token_jatah_pakai") yalign 0.5

            vbox:
                spacing 10
                xfill True
                for need in state.needs:
                    $ _done = need in state.fulfilled
                    hbox:
                        xfill True
                        hbox:
                            spacing 18
                            yalign 0.5
                            add mg_ikon_kebutuhan(need) yalign 0.5 zoom 0.8
                            text "[need]" style "mg_isi" yalign 0.5 color ("#c6d4b0" if _done else "#e6dccb")
                        button:
                            style "mg_tombol"
                            xalign 1.0
                            yalign 0.5
                            selected _done
                            sensitive (_done or state.tokens_left > 0)
                            action Function(bagi_jatah_toggle, state, need)
                            text ("Terpenuhi" if _done else "Beri Jatah") style "mg_tombol_text"

            button:
                style "mg_tombol"
                xalign 0.5
                sensitive state.can_finish()
                action Return("done")
                text "Selesai Membagi" style "mg_tombol_text"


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
    $ kostum_sumarno = "dasar"
    scene bg baseh_tenda_subuh with fade
    show kartu misi_lindungi_keluarga_hari1 with dissolve
    pause 2.0
    hide kartu with dissolve
    "Kabut turun pekat. Sumarno dan Paman muncul dari jalur tikus, napas mengepul. Ibu yang sedang menyalakan tungku di dapur umum menoleh, lalu menjatuhkan sendok kayunya."
    ibu kaget "Marno? Kamu kembali?"
    sumarno "Marno ikut Paman, Bu. Marno tidak mau jauh dari Ibu dan Adik."

    if chapter_2_route == "with_laskar":
        ibu "(Menyentuh baju Sumarno) Bau bensinnya sudah hilang. Tapi Ibu tahu kamu masih membawa api itu di dadamu."
    else:
        ibu "(Memeluknya erat) Ibu lega kamu kembali. Tapi Ibu juga tahu kamu tidak datang untuk duduk diam."

    "Adik berlari dan memeluk kaki Sumarno. Tangannya menunjuk saku dada kakaknya."
    adik "Kak, kereta apinya masih ikut jaga Kakak?"
    sumarno "(Menepuk saku) Masih, Dik. Dia rajin sekali."
    "Paman menarik Pak Lurah ke tengah balai bambu. Dengan ranting, ia menggambar kotak-kotak di tanah: empat kali empat."
    paman "Semalam Paman hitung. Meriam mereka menembak tiap pukul lima. Dari kilatan di kota sampai pelurunya jatuh di sini, siulannya tiga hitungan. Tiga hitungan, itu waktu kita."
    pak_lurah "Lereng ini kita bagi jadi enam belas petak. Satu petak, satu keluarga. Yang berdiri di petak yang ditunjuk, pindah."
    paman "No, kamu paling gesit. Kamu pengawas petak. Teriakkan yang terancam, bantu mereka berpindah."
    sumarno "(Menatap kotak-kotak itu) Seperti main petak umpet dengan Adik. Hanya saja yang jaga membawa meriam."
    "{i}(Tutorial: klik unit biru di petak merah lalu klik petak aman sebelum waktu habis.){/i}"

    # --- Scene 1A-1 EXT. Lereng Baseh - Subuh, Pukul 05.00 (Hujan Meriam) ---
    scene bg baseh_lereng with dissolve
    "Siulan panjang membelah fajar. Dari kejauhan, kilatan oranye berkedip di arah kota."
    scene bg baseh_lereng_salvo with Dissolve(0.15)
    show efek_kilatan at kilat
    show efek_debu at debu_turun
    "{i}(Total 4 salvo. Marker merah muncul 1 sampai 2 per salvo. Timer 3 detik. Pindahkan unit biru ke petak aman.){/i}"
    paman "(Berteriak) Petak merah! Pindah! Pindah!"
    sumarno "(Batin) Tiga hitungan. Satu, dua..."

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
            "Salvo terakhir jatuh di lereng kosong. Yang tersisa hanya debu, bau mesiu, dan hening."
            paman "(Menghela napas) Empat salvo, semuanya selamat. Kamu belajar cepat, No."
            if lk_hits == 0:
                $ ikatan_keluarga += 1
                $ renpy.notify("Ikatan Keluarga++ (Hujan Meriam sempurna)")
                pak_lurah "Tidak ada yang tergores? Marno, kamu ini anak lurah atau anak malaikat?"
        else:
            if lk_hits == 1:
                if _hm_family:
                    "Debu menutup mata Sumarno. Saat ia berkedip, Ibu terjatuh dengan lutut berdarah, Adik menjerit di sampingnya."
                    sumarno "(Panik) Ibu! Adik!"
                    ibu "(Menahan sakit) Ibu tidak apa-apa, No. Selamatkan yang lain dulu!"
                else:
                    "Dentuman mengguncang lereng. Seorang warga terpental dan memegangi lengannya yang berdarah. Debu dan serpihan bambu berhamburan."
                    warga_pengungsi "(Meringis) Pecahan! Saya tidak apa-apa, cepat pindah ke yang lain!"
                    paman "(Tajam) Jangan melamun, No! Lihat cincinnya, jangan dengar tangisnya!"
                $ renpy.notify("Peringatan 1/2")
            elif lk_hits == 2:
                "Peluru kedua jatuh lebih dekat. Seorang nenek terhuyung dan dipapah dua warga ke kolong balai."
                paman "(Berbisik, rahangnya mengeras) Dua kali, No. Kalau tiga, kita tidak sempat mengevakuasi semuanya."
                $ renpy.notify("Peringatan 2/2 — Satu terkena lagi berarti gagal.")
            else:
                $ lk_hujan_failed = True
                $ _hm_done = True
                if _hm_state.keong_collected:
                    $ babak2_add_keong("lindungi_keluarga", 1)
                "Sebuah ledakan menghantam petak di dekat dapur umum. Warga berhamburan tanpa arah."
                pak_lurah "(Berteriak) Semua masuk parit! Sekarang!"
                "Sumarno menarik Adik dan Ibu ke parit, menutup tubuh mereka dengan badannya sampai dentuman terakhir mereda."
                sumarno "(Batin, terengah) Aku terlalu lambat... Aku tidak bisa menyelamatkan semua."
                $ renpy.notify("Hujan Meriam gagal — kebutuhan Obat bertambah")

            if not _hm_done:
                if _hm_state.current_salvo >= _hm_state.total_salvos:
                    $ _hm_done = True
                    if _hm_state.keong_collected:
                        $ babak2_add_keong("lindungi_keluarga", 1)
                    "Salvo terakhir jatuh di lereng kosong. Yang tersisa hanya debu, bau mesiu, dan hening."
                    paman "(Menghela napas) Empat salvo, semuanya selamat. Kamu belajar cepat, No."
                else:
                    $ _hm_state.start_next_salvo()

    # --- Scene 1B-1 EXT. Dapur Umum, Balai Bambu - Pagi (Bagi Jatah) ---
    scene bg baseh_dapur with dissolve
    "Pagi merayap di antara kabut. Bubur encer mengepul di panci besar. Ibu dan para ibu lain menunggu keputusan Sumarno. Di meja, ada tiga token jatah."
    ibu "Biar Ibu yang bagi, No. Kamu cukup bilang mana yang paling mendesak."
    sumarno "(Menimbang) Adik dan anak-anak dulu. Setelah itu air, lalu obat untuk yang terluka tadi."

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
        ibu "(Pelan) Besok kita cari lebih banyak, No. Sisanya kita bagi rata."

    # --- Scene 1.9 EXT. Balai Bambu, Posko Baseh - Senja ---
    if lk_hujan_failed:
        scene bg baseh_balai_debu with dissolve
        show efek_debu at debu_turun
    else:
        scene bg baseh_balai with dissolve
    if lk_hujan_failed:
        $ babak2_record_grade("lindungi_keluarga", 1, "Gagal")
        ibu "(Mengusap kepala Sumarno) Kamu sudah berusaha, No. Besok kita coba lagi."
        sumarno "(Menunduk) Maaf, Bu."
    elif lk_hits == 0 and lk_jatah_penuh:
        $ babak2_record_grade("lindungi_keluarga", 1, "Sempurna")
        paman "Tidak ada yang hilang hari ini. Tapi besok mereka akan menembak lebih dekat."
        sumarno "(Menatap Adik yang menyusun batu kecil) Marno siap, Paman."
    elif lk_hits <= 1:
        $ babak2_record_grade("lindungi_keluarga", 1, "Cukup")
        paman "Satu luka kecil, itu harga yang bisa kita bayar. Besok lebih baik lagi."
    else:
        $ babak2_record_grade("lindungi_keluarga", 1, "Minim")
        paman "Dua orang terluka, No. Tapi mereka masih hidup. Itu yang paling penting."

    return


# ==============================================================================
# HARI 2: "Siulan di Atas Kabut" (Sedang)
# ==============================================================================

label lindungi_keluarga_hari_2:

    # --- Scene 2.0 EXT. Posko Evakuasi, Desa Baseh - Malam ---
    $ kostum_sumarno = "dasar"
    scene bg baseh_tenda_senja with fade
    show kartu misi_lindungi_keluarga_hari2 with dissolve
    pause 2.0
    hide kartu with dissolve
    show figuran barisan_pengungsi_jauh
    "Tenda-tenda lebih padat. Beberapa pengungsi baru datang dari Karangnangka dengan wajah penuh debu."
    pak_lurah "Kemarin cuma enam petak yang dipakai. Besok bisa dua belas. Peluru mereka makin berani turun ke lembah."
    mantri_karto "(Mengusap peluh) Saya butuh obat lebih banyak, Pak. Luka kemarin sudah mulai bernanah."

    if babak2_has_loot("obat") or penyergapan_got_obat_h2:
        sumarno "Mantri, ini dari kawan-kawan di rel. Perban dan kina untuk lukanya."
        mantri_karto "(Terkejut) Kamu membawa ini dari kota? Tuhan masih menyisakan jalan."

    paman "Besok pukul lima, No. Siulannya tetap tiga hitungan, tapi kali ini lebih banyak yang harus kamu pindahkan."

    # --- Scene 2A-1 EXT. Lereng Baseh - Subuh, Pukul 05.00 (Hujan Meriam) ---
    scene bg baseh_lereng with dissolve
    "Kabut tipis tak lagi cukup menyembunyikan tenda. Siulan pertama membelah langit."
    scene bg baseh_lereng_salvo with Dissolve(0.15)
    show efek_kilatan at kilat
    show efek_debu at debu_turun
    "{i}(Total 5 salvo. Marker merah muncul 2 sampai 3 per salvo. 6 unit biru. Timer 3 detik.){/i}"
    sumarno "(Batin) Enam orang di enam petak. Aku tidak boleh salah menghitung."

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
            "Setelah salvo terakhir, lereng Baseh kembali senyap. Para warga keluar dari parit dan saling memeriksa."
            paman "(Mengangguk pelan) Bagus, No. Mayer mulai kehilangan kesabaran."
            if lk_hits == 0:
                $ ikatan_keluarga += 1
                $ renpy.notify("Ikatan Keluarga++ (Hujan Meriam sempurna)")
                pak_lurah "Lima salvo tanpa luka. Kalau semua pengawas seperti kamu, kami bisa tidur nyenyak."
        else:
            if lk_hits == 1:
                "Sebuah peluru jatuh tepat di tepi kebun. Seorang bapak jatuh tersungkur dan dipapah ke kolong balai."
                paman "(Berteriak) Fokus, No! Satu lagi dan mereka tidak akan berhenti!"
                $ renpy.notify("Peringatan 1/2")
            elif lk_hits == 2:
                "Serpihan bambu menggores wajah seorang ibu muda. Bayinya menjerit."
                ibu "(Memeluk bayi itu, lirih) Marno, jangan lihat kami. Lihat petaknya."
                $ renpy.notify("Peringatan 2/2 — Satu terkena lagi berarti gagal.")
            else:
                $ lk_hujan_failed = True
                $ _hm_done = True
                if _hm_state.keong_collected:
                    $ babak2_add_keong("lindungi_keluarga", 1)
                "Sebuah dentuman besar mengguncang balai bambu. Atapnya miring dan debu menutup pandangan."
                pak_lurah "Masuk parit! Cepat!"
                "Sumarno menyeret anak-anak ke dalam parit, menutup telinga mereka dengan telapak tangannya."
                sumarno "(Batin) Kenapa tiga hitungan begitu pendek?"
                $ renpy.notify("Hujan Meriam gagal — kebutuhan Obat bertambah")

            if not _hm_done:
                if _hm_state.current_salvo >= _hm_state.total_salvos:
                    $ _hm_done = True
                    if _hm_state.keong_collected:
                        $ babak2_add_keong("lindungi_keluarga", 1)
                    "Setelah salvo terakhir, lereng Baseh kembali senyap. Para warga keluar dari parit dan saling memeriksa."
                    paman "(Mengangguk pelan) Bagus, No. Mayer mulai kehilangan kesabaran."
                else:
                    $ _hm_state.start_next_salvo()

    # --- Scene 2B-1 EXT. Dapur Umum, Balai Bambu - Pagi (Bagi Jatah) ---
    scene bg baseh_dapur with dissolve
    "Persediaan menipis. Panci bubur sudah terlihat dasarnya. Ada empat kebutuhan, tapi hanya tiga token jatah."
    mantri_karto "(Pelan) Kita tidak bisa memenuhi semuanya, Marno. Siapa yang kamu pilih?"
    sumarno "(Menarik napas) Mereka yang paling lemah dulu. Sisanya kita cari lagi."

    if babak2_matching_loot_bonus() > 0:
        ibu "(Menatap Sumarno) Ada yang lebih dari yang Ibu kira. Dari mana?"
        sumarno "Dari teman-teman, Bu."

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
        show efek_debu at debu_turun
    else:
        scene bg baseh_balai with dissolve
    if lk_hujan_failed:
        $ babak2_record_grade("lindungi_keluarga", 2, "Gagal")
        ibu "Besok kita bangun lagi, No. Kamu tidak sendirian."
    elif lk_hits == 0:
        $ babak2_record_grade("lindungi_keluarga", 2, "Sempurna")
        pak_lurah "Dua hari berturut-turut tanpa korban. Orang-orang mulai percaya pada petak-petakmu, No."
        paman "Besok yang terberat. Kolonel Mayer tidak suka kalah."
    elif lk_hits == 1:
        $ babak2_record_grade("lindungi_keluarga", 2, "Cukup")
        paman "Satu orang terluka. Tapi masih ada kesempatan besok."
    else:
        $ babak2_record_grade("lindungi_keluarga", 2, "Minim")
        pak_lurah "Dua orang terluka, tapi kita masih berdiri. Itu cukup."

    return


# ==============================================================================
# HARI 3: "Salvo Penutup" (Sulit)
# ==============================================================================

label lindungi_keluarga_hari_3:

    # --- Scene 3.0 EXT. Posko Evakuasi, Desa Baseh - Malam ---
    $ kostum_sumarno = "dasar"
    scene bg baseh_balai with fade
    show kartu misi_lindungi_keluarga_hari3 with dissolve
    pause 2.0
    hide kartu with dissolve
    show figuran kerumunan_pengungsi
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
    "Siulan paling nyaring terdengar dari kota. Kali ini bukan satu, melainkan beruntun."
    scene bg baseh_lereng_salvo with Dissolve(0.15)
    show efek_kilatan at kilat
    show efek_debu at debu_turun
    "{i}(Total 6 salvo. Marker merah muncul 3 sampai 4 per salvo. 8 unit biru. Timer 3 detik.){/i}"
    paman "(Berteriak) Semua petak! Jangan berhenti bergerak!"
    sumarno "(Batin) Delapan. Empat petak merah. Satu, dua, tiga..."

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
            "Salvo terakhir jatuh. Hening panjang menyelimuti lereng. Perlahan, para warga keluar dari parit."
            pak_lurah "(Terisak) Semuanya selamat. Semuanya."
            sumarno "(Batin, menatap telapak tangannya) Aku tidak menyalakan api kali ini. Aku memadamkannya."
            if lk_hits == 0:
                $ ikatan_keluarga += 1
                $ renpy.notify("Ikatan Keluarga++ (Hujan Meriam sempurna)")
                paman "(Menepuk bahu Sumarno) Kamu bukan lagi keponakan Paman, No. Kamu penjaga mereka semua."
        else:
            if lk_hits == 1:
                "Tanah bergetar hebat. Seorang bapak terjatuh, dan warga lain segera menariknya ke parit."
                pak_lurah "(Berteriak) Marno! Jangan berhenti!"
                $ renpy.notify("Peringatan 1/2")
            elif lk_hits == 2:
                "Dua peluru jatuh nyaris bersamaan. Debu menutup langit, dan terdengar jeritan di antara kabut."
                paman "(Parau) Satu lagi, No, dan semuanya hancur!"
                $ renpy.notify("Peringatan 2/2 — Satu terkena lagi berarti gagal.")
            else:
                $ lk_hujan_failed = True
                $ _hm_done = True
                if _hm_state.keong_collected:
                    $ babak2_add_keong("lindungi_keluarga", 1)
                "Sebuah ledakan menyapu seluruh petak bawah. Warga berhamburan masuk parit tanpa aba-aba."
                sumarno "(Batin, tersengal) Aku tidak sanggup... mereka terlalu banyak."
                "Ibu menarik Sumarno ke dalam parit, memeluknya erat."
                ibu "Cukup, No. Kamu sudah berjuang. Biarkan sisanya kita hadapi bersama."
                $ renpy.notify("Hujan Meriam gagal — kebutuhan Obat bertambah")

            if not _hm_done:
                if _hm_state.current_salvo >= _hm_state.total_salvos:
                    $ _hm_done = True
                    if _hm_state.keong_collected:
                        $ babak2_add_keong("lindungi_keluarga", 1)
                    "Salvo terakhir jatuh. Hening panjang menyelimuti lereng. Perlahan, para warga keluar dari parit."
                    pak_lurah "(Terisak) Semuanya selamat. Semuanya."
                    sumarno "(Batin, menatap telapak tangannya) Aku tidak menyalakan api kali ini. Aku memadamkannya."
                else:
                    $ _hm_state.start_next_salvo()

    # --- Scene 3B-1 EXT. Dapur Umum, Balai Bambu - Pagi (Bagi Jatah) ---
    scene bg baseh_dapur with dissolve
    "Tak ada yang bicara. Dapur umum nyaris kosong. Ada lima kebutuhan dan hanya empat token jatah."
    ibu "(Pelan) Kita punya sedikit, tapi kita punya satu sama lain."
    sumarno "(Mengambil token terakhir) Biar yang paling lemah makan dulu."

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
        show efek_debu at debu_turun
    else:
        scene bg baseh_balai with dissolve
    if lk_hujan_failed:
        $ babak2_record_grade("lindungi_keluarga", 3, "Gagal")
        ibu "(Lembut) Mereka tidak menyalahkanmu, No. Kami semua masih di sini."
        sumarno "(Menunduk) Marno akan lebih baik, Bu."
    elif lk_hits == 0:
        $ babak2_record_grade("lindungi_keluarga", 3, "Sempurna")
        ibu "(Mengusap pipi Sumarno) Tiga hari, tidak ada yang hilang. Ibu bangga, No."
        adik "(Menyodorkan batu kecil) Kak, ini gerbong baru. Tapi masih belum sepanjang yang dulu."
        sumarno "(Tersenyum, menahan tangis) Nanti Kakak buatkan yang lebih panjang, Dik."
    elif lk_hits == 1:
        $ babak2_record_grade("lindungi_keluarga", 3, "Cukup")
        paman "Satu luka kecil dari tiga hari yang panjang. Kamu sudah melakukan yang terbaik."
    else:
        $ babak2_record_grade("lindungi_keluarga", 3, "Minim")
        paman "Dua orang terluka, No. Tapi mereka masih hidup. Itu yang paling penting."

    return
