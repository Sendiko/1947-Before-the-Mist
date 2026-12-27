# Bab 8: Sabotase (Babak 3, bab pembuka — Desember 1948 – Januari 1949)

# Flag hasil Bab 8 untuk Bab 9 & Epilog
default t1_grade = "Sempurna"
default t2_grade = "Sempurna"
default t3_grade = "Sempurna"
default targets_destroyed = 0
default imam_hit_total = 0
default clean_run = False
default bab8_summary = "Campuran"

# Stat Babak 3 (skala 0..100, diinisialisasi dari Bab 7 dan diperbarui di Bab 8)
default stat_semangat_juang = 0
default stat_ikatan_keluarga = 0
default stat_kewaspadaan = 0
default _babak3_stats_initialized = False

# Speaker tambahan untuk Babak 3
define pasukan_imam = Character("Pasukan IMAM", color="#b8e6ff", callback=_dim_all_sprites_callback)
define penjaga_belanda_1 = Character("Penjaga Belanda 1", color="#d9d9d9", callback=_dim_all_sprites_callback)
define penjaga_belanda_2 = Character("Penjaga Belanda 2", color="#d9d9d9", callback=_dim_all_sprites_callback)

init python:
    def babak3_ensure_stats():
        """Initialize 0..100 stats from Bab 7 if not yet initialized."""
        global stat_semangat_juang, stat_ikatan_keluarga, stat_kewaspadaan, _babak3_stats_initialized
        if not _babak3_stats_initialized:
            sj, ik, kw = bab7_compute_stats()
            stat_semangat_juang = sj
            stat_ikatan_keluarga = ik
            stat_kewaspadaan = kw
            _babak3_stats_initialized = True

    def babak3_add_stat(key, delta=6):
        global stat_semangat_juang, stat_ikatan_keluarga, stat_kewaspadaan
        babak3_ensure_stats()
        if key == "semangat_juang":
            stat_semangat_juang = max(0, min(100, stat_semangat_juang + delta))
            renpy.notify("Semangat Juang+")
        elif key == "ikatan_keluarga":
            stat_ikatan_keluarga = max(0, min(100, stat_ikatan_keluarga + delta))
            renpy.notify("Ikatan Keluarga+")
        elif key == "kewaspadaan":
            stat_kewaspadaan = max(0, min(100, stat_kewaspadaan + delta))
            renpy.notify("Kewaspadaan+")

    def bab8_has_intel_kabel():
        return bool(babak2_has_intel("Satu-satunya kabel telepon militer lewat tiang jalan lingkar") or getattr(store, "telik_sandi_got_kabel_intel", False))

    def bab8_has_intel_gudang():
        return bool(babak2_has_intel("Gudang amunisi dua puluh lima ton di belakang gedung"))

    def bab8_has_intel_jaringan():
        return bool(babak2_has_intel("Belanda mencurigai ada jaringan di dalam kota") or getattr(store, "telik_sandi_got_jaringan_intel", False))

    def bab8_has_dinamit():
        return bool(babak2_has_loot("dinamit"))

    def bab8_has_dokumen():
        return bool(babak2_has_loot("dokumen"))

    def bab8_varian_bab7():
        """Return 'A' (Ibu Jamu), 'B' (Pak Guru), or 'C' (Desa Hancur)."""
        if getattr(store, "bab7_consequence", None) == "ibu_jamu" or getattr(store, "ibu_jamu_hilang", False):
            return "A"
        if getattr(store, "bab7_consequence", None) == "pak_guru" or getattr(store, "pak_guru_hilang", False):
            return "B"
        return "C"

    def bab8_compute_target_grade(stealth_ok, plant_ok, escape_ok, stealth_warn, plant_warn, escape_hits):
        if not escape_ok:
            return "Gagal"
        if not plant_ok:
            return "Minim"
        if stealth_ok and stealth_warn == 0 and plant_warn == 0 and escape_hits == 0:
            return "Sempurna"
        if stealth_ok and plant_warn <= 1 and escape_hits <= 1:
            return "Cukup"
        return "Minim"

    # --- State Minigame Merayap ---
    def bab8_new_merayap_state(steps_needed, dual_guard=False, erratic=False, fast_turn=False, show_pattern=False, show_warning_icon=False):
        return {
            "step": 0,
            "steps_needed": max(2, int(steps_needed)),
            "warnings": 0,
            "guard_looking": False,
            "guard_soon": False,
            "tick": 0.0,
            "turn_interval": 2.1 if fast_turn else 2.5,
            "dual_guard": dual_guard,
            "erratic": erratic,
            "show_pattern": show_pattern,
            "show_warning_icon": show_warning_icon,
            "msg": "Tahan/tekan MAJU saat penjaga membelakangi.",
            "done": False,
            "success": False,
        }

    def bab8_merayap_tick(st):
        if st["done"]:
            return
        st["tick"] += 0.25
        cycle = st["turn_interval"] + 1.6
        phase = st["tick"] % cycle
        if st["erratic"]:
            # Pola lebih cepat berubah di Target 3
            phase = (st["tick"] * 1.25) % cycle
        if phase < st["turn_interval"] - 0.55:
            st["guard_looking"] = False
            st["guard_soon"] = False
        elif phase < st["turn_interval"]:
            st["guard_looking"] = False
            st["guard_soon"] = True
        else:
            st["guard_looking"] = True
            st["guard_soon"] = False

    def bab8_merayap_step(st):
        if st["done"]:
            return
        if st["guard_looking"]:
            st["warnings"] += 1
            if st["warnings"] >= 3:
                st["done"] = True
                st["success"] = False
                st["msg"] = "Ketahuan! Alarm berbunyi!"
            else:
                st["msg"] = "Hampir ketahuan! Peringatan {}/2.".format(st["warnings"])
        else:
            st["step"] += 1
            st["msg"] = "Maju... ({}/{})".format(st["step"], st["steps_needed"])
            if st["step"] >= st["steps_needed"]:
                st["done"] = True
                st["success"] = True

    # --- State Minigame Pasang ---
    def bab8_new_pasang_state(points_needed, waspada=False, has_dinamit=False):
        return {
            "point": 1,
            "points_needed": points_needed,
            "progress": 100.0,  # 100 -> 0 (Merah: 100..65, Kuning: 65..30, Hijau: 30..8, Habis: <8)
            "speed": 3.45 if waspada else 3.0,
            "warnings": 0,
            "kuning_count": 0,
            "dinamit_used": False,
            "has_dinamit": has_dinamit,
            "msg": "Tekan PASANG saat cincin memasuki zona Hijau.",
            "done": False,
            "success": False,
        }

    def bab8_pasang_tick(st):
        if st["done"]:
            return
        st["progress"] -= st["speed"]
        if st["progress"] <= 0.0:
            # Cincin habis -> Merah
            bab8_pasang_trigger(st, force_red=True)

    def bab8_pasang_trigger(st, force_red=False):
        if st["done"]:
            return
        p = 0.0 if force_red else st["progress"]
        if 8.0 <= p <= 32.0:
            # Hijau
            st["msg"] = "Titik {} terpasang bersih!".format(st["point"])
            st["point"] += 1
            st["progress"] = 100.0
            if st["point"] > st["points_needed"]:
                st["done"] = True
                st["success"] = True
        elif 32.0 < p <= 65.0:
            # Kuning
            st["kuning_count"] += 1
            st["msg"] = "Titik {} terpasang (Kuning, agak berisik)!".format(st["point"])
            st["point"] += 1
            st["progress"] = 100.0
            if st["point"] > st["points_needed"]:
                st["done"] = True
                st["success"] = True
        else:
            # Merah
            if st["has_dinamit"] and not st["dinamit_used"] and st["points_needed"] >= 2:
                st["dinamit_used"] = True
                st["msg"] = "Dinamit jarahan menyelamatkan pemasangan titik {}!".format(st["point"])
                st["point"] += 1
                st["progress"] = 100.0
                if st["point"] > st["points_needed"]:
                    st["done"] = True
                    st["success"] = True
                return
            st["warnings"] += 1
            st["progress"] = 100.0
            if st["points_needed"] == 1 or st["warnings"] >= 3:
                st["done"] = True
                st["success"] = False
                st["msg"] = "Gagal memasang peledak!"
            else:
                st["msg"] = "Peleset! Peringatan {}/2. Coba titik {} lagi!".format(st["warnings"], st["point"])

    # --- State Minigame Kabur (Grid 4x4, gaya Hujan Meriam) ---
    def bab8_new_kabur_state(blue_count, salvos_total, red_min, red_max, base_timer=3.0):
        import random
        cells = list(range(16))
        blues = set(random.sample(cells, min(blue_count, 8)))
        avail = [c for c in cells if c not in blues]
        reds = set(random.sample(avail, min(red_max, len(avail))))
        return {
            "salvo": 1,
            "salvos_total": salvos_total,
            "blue_count": blue_count,
            "red_min": red_min,
            "red_max": red_max,
            "blues": blues,
            "reds": reds,
            "selected_blue": None,
            "hits": 0,
            "timer": max(1.5, float(base_timer)),
            "base_timer": max(1.5, float(base_timer)),
            "explosion_timer": 0.0,
            "exploded_cells": set(),
            "msg": "Klik unit untuk memilih, lalu klik petak aman untuk memindahkan.",
            "done": False,
            "success": False,
        }

    def bab8_kabur_click_cell(st, idx):
        if st["done"]:
            return
        if idx in st["blues"]:
            if st["selected_blue"] == idx:
                st["selected_blue"] = None
            else:
                st["selected_blue"] = idx
        elif st["selected_blue"] is not None:
            src = st["selected_blue"]
            st["blues"].remove(src)
            st["blues"].add(idx)
            st["selected_blue"] = None

    def bab8_kabur_next_salvo(st):
        import random
        if st["done"]:
            return
        st["exploded_cells"] = set(st["reds"])
        st["explosion_timer"] = 0.35
        efek("sfx_tembakan_01")
        overlap = len(st["blues"] & st["reds"])
        if overlap > 0:
            st["hits"] += 1
            st["msg"] = "Terkena tembakan! ({}/3)".format(st["hits"])
        else:
            st["msg"] = "Salvo {} lolos bersih!".format(st["salvo"])

        if st["hits"] >= 3:
            st["done"] = True
            st["success"] = False
            return

        if st["salvo"] >= st["salvos_total"]:
            st["done"] = True
            st["success"] = True
            return

        st["salvo"] += 1
        st["timer"] = st["base_timer"]
        st["selected_blue"] = None
        k = random.randint(st["red_min"], st["red_max"])
        st["reds"] = set(random.sample(range(16), min(k, 16)))

    def bab8_kabur_tick(st, dt=0.05):
        if st["done"]:
            return
        if st["explosion_timer"] > 0.0:
            st["explosion_timer"] = max(0.0, st["explosion_timer"] - dt)
        st["timer"] -= dt
        if st["timer"] <= 0.0:
            bab8_kabur_next_salvo(st)


# ==============================================================================
# SCREENS BAB 8
# ==============================================================================

screen layar_bekal_bab8():
    modal True
    zorder 30
    add Solid("#0d0c0be6")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 1100
        padding (40, 32)
        background "#181614f2"
        vbox:
            spacing 18
            text "LAYAR BEKAL — MALAM SABOTASE" xalign 0.5 size 30 bold True color "#f0e6d2"
            text "Modifier dari Babak 2 & Bab 7 yang memengaruhi misi malam ini:" xalign 0.5 size 19 color "#c8bfb0"

            null height 6

            vbox:
                spacing 10
                $ _c_kabel = "#a8e6a3" if bab8_has_intel_kabel() else "#6e6a63"
                $ _c_gudang = "#a8e6a3" if bab8_has_intel_gudang() else "#6e6a63"
                $ _c_jaringan = "#a8e6a3" if bab8_has_intel_jaringan() else "#6e6a63"
                $ _c_dinamit = "#f5d78e" if bab8_has_dinamit() else "#6e6a63"
                $ _c_dokumen = "#f5d78e" if bab8_has_dokumen() else "#6e6a63"

                text "Intel Telik Sandi:" size 21 bold True color "#d9d0c2"
                text "  • Kabel Jalan Lingkar (Merayap Target 1 -1 titik): [ 'AKTIF' if bab8_has_intel_kabel() else 'Terkunci' ]" size 18 color _c_kabel
                text "  • Gudang Amunisi 25 Ton (Merayap Target 3 -2 titik): [ 'AKTIF' if bab8_has_intel_gudang() else 'Terkunci' ]" size 18 color _c_gudang
                text "  • Jaringan Dalam Kota (Pola penjaga pertama terlihat): [ 'AKTIF' if bab8_has_intel_jaringan() else 'Terkunci' ]" size 18 color _c_jaringan

                text "Rampasan Penyergapan:" size 21 bold True color "#d9d0c2"
                text "  • Dinamit (Abaikan Merah pertama di Target 2 & 3): [ 'AKTIF' if bab8_has_dinamit() else 'Terkunci' ]" size 18 color _c_dinamit
                text "  • Dokumen & Sandi (Peringatan sebelum penjaga menoleh): [ 'AKTIF' if bab8_has_dokumen() else 'Terkunci' ]" size 18 color _c_dokumen

                text "Kondisi Ikatan Keluarga & Bab 7:" size 21 bold True color "#d9d0c2"
                if stat_ikatan_keluarga > 80:
                    text "  • Ikatan Keluarga Tinggi (>80): Waktu Kabur +0,5 detik." size 18 color "#a9bccb"
                elif stat_ikatan_keluarga < 50:
                    text "  • Ikatan Keluarga Rendah (<50): Salvo pertama muncul lebih cepat." size 18 color "#e8988a"
                else:
                    text "  • Ikatan Keluarga Sedang (50–80): Tidak ada pengubah waktu." size 18 color "#c8bfb0"

                $ _v7 = bab8_varian_bab7()
                if _v7 == "A":
                    text "  • Konsekuensi Bab 7 (Ibu Jamu): Target 1 Merayap +1 titik." size 18 color "#e8988a"
                elif _v7 == "B":
                    text "  • Konsekuensi Bab 7 (Pak Guru): Target 3 Merayap -1 titik." size 18 color "#a8e6a3"
                else:
                    text "  • Konsekuensi Bab 7 (Desa Hancur): Target 1 Kabur +1 unit pengungsi." size 18 color "#f5d78e"

            null height 10
            textbutton "Mulai Misi Sabotase":
                xalign 0.5
                padding (36, 14)
                background "#3c5a3e"
                hover_background "#4f7552"
                text_size 22
                text_color "#ffffff"
                action Return(True)


screen bab8_merayap_screen(title, st):
    modal True
    zorder 30
    if not st["done"]:
        timer 0.25 repeat True action Function(bab8_merayap_tick, st)
    else:
        timer 0.8 action Return(st)

    key "K_SPACE" action Function(bab8_merayap_step, st)

    frame:
        xalign 0.5
        yalign 0.5
        xsize 940
        padding (40, 28)

        vbox:
            spacing 16
            xfill True

            text title xalign 0.5 size 30 bold True

            hbox:
                xalign 0.5
                spacing 28

                if st["guard_looking"]:
                    add "images/minigame/penjaga_melihat.png" yalign 0.5
                    vbox:
                        yalign 0.5
                        spacing 6
                        text "PENJAGA MENOLEH!" size 28 bold True color "#e0563c"
                        text "DIAM! Jangan bergerak!" size 20 color "#eaa08e"
                elif st["guard_soon"] and st["show_warning_icon"]:
                    add "images/minigame/penjaga_menoleh.png" yalign 0.5
                    vbox:
                        yalign 0.5
                        spacing 6
                        text "PENJAGA MULAI MENOLEH!" size 26 bold True color "#e2b04f"
                        text "Tahan langkah sekarang!" size 20 color "#f0d391"
                else:
                    add "images/minigame/penjaga_membelakangi.png" yalign 0.5
                    vbox:
                        yalign 0.5
                        spacing 6
                        text "PENJAGA MEMBELAKANGI" size 26 bold True color "#a9bf8e"
                        text "Tekan SPASI untuk merayap maju" size 20 color "#c6d4b0"

            # Jalur langkah dengan pip titik
            fixed:
                xsize 860
                ysize 54
                xalign 0.5
                add "images/minigame/jalur_dasar.png" align (0.5, 0.5)
                hbox:
                    xalign 0.5
                    yalign 0.5
                    spacing 42
                    for i in range(st["steps_needed"]):
                        fixed:
                            xsize 40
                            ysize 40
                            xalign 0.5
                            if i < st["step"]:
                                add "images/minigame/pip_terisi.png" align (0.5, 0.5)
                            elif i == st["step"]:
                                add "images/minigame/pip_sekarang.png" align (0.5, 0.5)
                            else:
                                add "images/minigame/pip_kosong.png" align (0.5, 0.5)

            bar value st["step"] range st["steps_needed"] xfill True ysize 16

            hbox:
                xfill True
                text "Titik: [st['step']] / [st['steps_needed']]" yalign 0.5 size 22
                hbox:
                    xalign 1.0
                    spacing 10
                    $ _warn_img = "images/minigame/peringatan_{}.png".format(min(2, st["warnings"]))
                    add _warn_img yalign 0.5
                    text "Peringatan: [st['warnings']] / 2" yalign 0.5 size 22

            hbox:
                xalign 0.5
                spacing 18
                textbutton "Merayap Maju [[SPASI]":
                    padding (28, 12)
                    text_size 20
                    action Function(bab8_merayap_step, st)
                textbutton "Tunggu":
                    padding (28, 12)
                    text_size 20
                    action NullAction()


screen bab8_pasang_screen(title, st):
    modal True
    zorder 30
    if not st["done"]:
        timer 0.05 repeat True action Function(bab8_pasang_tick, st)
    else:
        timer 0.8 action Return(st)

    key "K_SPACE" action Function(bab8_pasang_trigger, st)

    frame:
        xalign 0.5
        yalign 0.5
        xsize 940
        padding (40, 28)

        vbox:
            spacing 16
            xfill True

            text title xalign 0.5 size 30 bold True

            hbox:
                xfill True
                text "Titik Peledak: [min(st['point'], st['points_needed'])] / [st['points_needed']]" yalign 0.5 size 22 color "#f0d391"
                hbox:
                    xalign 1.0
                    spacing 10
                    $ _warn_img = "images/minigame/peringatan_{}.png".format(min(2, st["warnings"]))
                    add _warn_img yalign 0.5
                    text "Peringatan: [st['warnings']] / 2" yalign 0.5 size 22

            $ _ring_color = "hijau" if 8.0 <= st["progress"] <= 32.0 else ("kuning" if 32.0 < st["progress"] <= 65.0 else "merah")
            $ _ring_img = "images/minigame/cincin_{}.png".format(_ring_color)

            hbox:
                xalign 0.5
                spacing 28

                fixed:
                    xsize 180
                    ysize 180
                    yalign 0.5
                    add _ring_img:
                        align (0.5, 0.5)
                        zoom (0.35 + 0.55 * max(0.0, min(1.0, st["progress"] / 100.0)))

                vbox:
                    yalign 0.5
                    spacing 10
                    if _ring_color == "merah":
                        text "CINCIN MERAH" size 26 bold True color "#e0563c"
                        text "Terlalu dini! Tunggu..." size 20 color "#eaa08e"
                    elif _ring_color == "kuning":
                        text "CINCIN KUNING" size 26 bold True color "#e2b04f"
                        text "Bisa dipasang (agak berisik)" size 20 color "#f0d391"
                    else:
                        text "CINCIN HIJAU" size 26 bold True color "#a9bf8e"
                        text "TEPAT! Tekan SPASI sekarang!" size 20 color "#c6d4b0"

            text st["msg"] xalign 0.5 size 18 color "#bdb3a6"

            textbutton "Pasang Peledak [[SPASI]":
                xalign 0.5
                padding (32, 14)
                text_size 21
                action Function(bab8_pasang_trigger, st)


screen bab8_kabur_screen(title, st):
    modal True
    zorder 30
    if not st["done"]:
        timer 0.05 repeat True action Function(bab8_kabur_tick, st, 0.05)
    else:
        timer 0.8 action Return(st)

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
                text "[title] — Salvo [st['salvo']] / [st['salvos_total']]":
                    yalign 0.5
                    size 28
                    bold True

            hbox:
                xfill True
                text "Pindahkan unit IMAM dari petak bahaya!" yalign 0.5 size 21 color "#e0563c"
                hbox:
                    xalign 1.0
                    spacing 8
                    add "images/minigame/ikon_terkena.png" zoom 0.50 yalign 0.5
                    text "Terkena: [st['hits']] / 2" yalign 0.5 size 22

            bar:
                value max(0.0, st["timer"])
                range st["base_timer"]
                xfill True
                ysize 18

            grid 4 4:
                xalign 0.5
                spacing 10

                for idx in range(16):
                    $ _has_unit = idx in st["blues"]
                    $ _is_red = idx in st["reds"]
                    $ _is_sel = (st["selected_blue"] == idx)
                    $ _is_boom = (st["explosion_timer"] > 0.0 and idx in st["exploded_cells"])

                    if _is_boom:
                        fixed:
                            xsize 175
                            ysize 88
                            add "images/minigame/ledakan_petak.png" align (0.5, 0.5)
                    elif _has_unit:
                        $ _cell_bg = "images/minigame/petak_terpilih.png" if _is_sel else ("images/minigame/petak_bahaya.png" if _is_red else "images/minigame/petak_aman.png")
                        $ _cell_hover = "images/minigame/petak_terpilih.png" if _is_sel else ("images/minigame/petak_bahaya.png" if _is_red else "images/minigame/petak_aman_hover.png")
                        button:
                            xsize 175
                            ysize 88
                            padding (0, 0)
                            background _cell_bg
                            hover_background _cell_hover
                            action Function(bab8_kabur_click_cell, st, idx)
                            hbox:
                                align (0.5, 0.5)
                                spacing 6
                                add "images/minigame/token_warga.png" zoom 0.78 yalign 0.5
                                vbox:
                                    yalign 0.5
                                    text "IMAM" size 17 bold True color "#ede6d6"
                                    if _is_red:
                                        text "BAHAYA!" size 14 bold True color "#ffb4a2"
                    elif _is_red:
                        button:
                            xsize 175
                            ysize 88
                            padding (0, 0)
                            background "images/minigame/petak_target.png"
                            hover_background "images/minigame/petak_bahaya.png"
                            action Function(bab8_kabur_click_cell, st, idx)
                            text "SASARAN" align (0.5, 0.5) size 17 bold True color "#eaa08e"
                    else:
                        button:
                            xsize 175
                            ysize 88
                            padding (0, 0)
                            background "images/minigame/petak_aman.png"
                            hover_background "images/minigame/petak_aman_hover.png"
                            action Function(bab8_kabur_click_cell, st, idx)
                            text "Aman" align (0.5, 0.5) size 17 color "#a39a8d"

            hbox:
                xfill True
                text "Klik unit untuk memilih, lalu klik petak aman untuk memindahkan." yalign 0.5 size 18 color "#bdb3a6"
                textbutton "Lanjut Salvo":
                    xalign 1.0
                    padding (18, 8)
                    text_size 18
                    action Function(bab8_kabur_next_salvo, st)


# ==============================================================================
# BAB 8: SABOTASE
# ==============================================================================

label sabotase:
    $ babak3_ensure_stats()
    $ targets_destroyed = 0
    $ imam_hit_total = 0
    $ set_sumarno_kostum("penyusup")
    $ _sprites_suppressed = False

    scene kartu bab8 with fade
    pause 1.8

    # --- Scene 8.0 INT. Markas Baru, Rumah Tua di Pinggir Kota - Malam ---
    $ _sprites_suppressed = True
    scene prop peta_karung_menyala with fade
    show efek_kabut1 zorder 5 at kabut_geser(55.0)
    "{i}(Peta karung dari Bab 5 diletakkan berdampingan dengan peta militer Belanda hasil jarahan. Tiga titik arang menyala satu per satu: Jalan Lingkar Timur, Rel Kereta, dan Gedung Pemerintahan.){/i}"

    $ _sprites_suppressed = False
    scene bg markas_imam with dissolve
    show figuran kelompok_laskar at figuran_api
    show efek_vignette zorder 5
    "Lampu minyak diletakkan di tengah lantai papan. Belasan anggota IMAM duduk rapat mengelilingi peta, beberapa memegang pensil tumpul, yang lain memeriksa sumbu peledak rakitan."
    "Soeprapto mengetukkan ujung tongkat bambu pada tiga titik yang baru dilingkari arang."
    soeprapto "Yogya sedang dikepung. Belanda mengira kita di daerah akan diam menunggu giliran. Malam ini kita buktikan mereka salah."
    komandan_laskar "Tiga sasaran, satu malam, berurutan. Tidak ada yang boleh terlewat, dan tidak ada yang boleh tertinggal."
    "Soeprapto menunjuk titik pertama di sisi timur kota."
    soeprapto "Pertama, kabel telepon di Jalan Lingkar Timur. Satu-satunya jalur kawat mereka ke Banyumas. Putus itu, mereka tuli."
    "Tongkatnya bergeser ke garis hitam di tengah peta."
    soeprapto "Kedua, percabangan rel kereta. Logistik dan bantuan mereka masuk lewat jalur itu."
    "Akhirnya, ujung bambu berhenti di kotak besar di jantung kota—Gedung Pemerintahan."
    soeprapto "Ketiga, gudang amunisi di belakang markas Mayer. Dua puluh lima ton peluru dan mortir. Kalau itu meledak, meriam mereka di alun-alun cuma jadi besi tua."
    "Sumarno menatap garis-garis di atas karung itu. Tangannya tanpa sadar meraba saku dadanya—kosong, cangkang keongnya sudah ia kembalikan pada Adik di Baseh."
    sumarno "(Batin) Dulu aku mengerjakan tiga hal secara terpisah. Mata, taring, rumah. Malam ini ketiganya harus berjalan bersamaan."
    komandan_laskar "Kamu yang paling hafal sudut kota ini, Marno. Kamu yang merayap di depan dan memasang sumbu. Kami yang menutup jalan keluar."
    sumarno "Siap, Komandan."

    call screen layar_bekal_bab8

    # ==========================================================================
    # TARGET 1: Kabel Jalan Lingkar (Sedang)
    # ==========================================================================
    scene bg jalan_lingkar with fade
    show efek_kabut2 zorder 5 at kabut_geser(65.0)
    show kartu misi_sabotase_target1 zorder 15 with dissolve
    pause 1.6
    hide kartu with dissolve

    "Kabut menggantung rendah di sepanjang parit jalan lingkar. Di ujung deretan tiang kayu, seorang prajurit Belanda berdiri di bawah lampu jalan yang redup, menyapukan senter ke arah sawah dan semak."
    if bab8_varian_bab7() == "A":
        "Di pinggir parit dekat pos jaga, tergeletak sebuah bakul anyaman yang sudah penyok dan kosong. Sumarno membuang muka, menahan napas."
    sumarno "(Batin) Lima tiang lagi sampai tiang utama. Jangan sampai cahaya itu menyentuh punggungku."

    $ _t1_steps = 5 - (1 if bab8_has_intel_kabel() else 0) + (1 if bab8_varian_bab7() == "A" else 0)
    $ _m1 = bab8_new_merayap_state(_t1_steps, dual_guard=False, erratic=False, fast_turn=bab8_has_intel_jaringan(), show_pattern=bab8_has_intel_jaringan(), show_warning_icon=bab8_has_dokumen())
    call screen bab8_merayap_screen("TARGET 1: Merayap ke Tiang Kabel", _m1)
    $ _m1 = _return

    if _m1["warnings"] >= 1:
        "Cahaya senter menyapu tepi parit. Sumarno menjatuhkan diri ke rumput basah tepat sebelum sorot lampu berhenti di atas kepalanya."
        tentara_belanda "{i}Een kat...{/i} Cuma kucing liar."
    if _m1["warnings"] >= 2:
        "Kerikil di bawah sepatu Sumarno bergeser. Penjaga itu berbalik cepat dan menyorotkan senter lurus ke arah semak tempat Sumarno membeku."
        tentara_belanda "{i}Wie is daar?!{/i} Siapa di situ?!"
        sumarno "(Batin, jantung berdentum) Satu kali lagi dan seluruh jalan lingkar akan bangun."

    if not _m1["success"]:
        tentara_belanda "{i}Alarm! Infiltranten!{/i}"
        "Tembakan peringatan meledak ke udara. Peluit bersahutan dari arah pos pasar. Sumarno merunduk dan berlari menyusuri selokan kering menuju pangkal tiang kabel."
    else:
        "Sumarno merapat ke pangkal tiang kayu yang dililit kawat tebal menuju utara. Penjaga di ujung jalan masih membelakanginya."
        if _m1["warnings"] == 0:
            sumarno "(Batin) Bersih. Seperti bayangan di dalam kabut."
            $ babak3_add_stat("kewaspadaan")

    # --- Scene 8.1B: Pasang Target 1 ---
    "Soeprapto dan dua anggota IMAM merayap keluar dari balik rimbun bambu, membawakan gulungan sumbu dan bahan peledak."
    soeprapto "Pasang di sambungan kotak besinya, Marno. Begitu api menyala, kita langsung lari ke parit timur."
    if not _m1["success"]:
        soeprapto "Cepat, No! Mereka sudah curiga!"

    $ _p1 = bab8_new_pasang_state(1, waspada=(not _m1["success"]), has_dinamit=False)
    call screen bab8_pasang_screen("TARGET 1: Pasang Peledak Kabel", _p1)
    $ _p1 = _return

    if _p1["success"]:
        if _p1["kuning_count"] == 0:
            "Sumarno menyelipkan peledak ke celah kotak sambungan dan menyalakan sumbu dalam satu gerakan hening."
            $ babak3_add_stat("semangat_juang")
        else:
            "Kotak sambungan berkarat dan macet. Sumarno memaksa tuasnya terbuka hingga peledak terpasang. Sumbu menyala, meski percikannya sedikit terlalu terang."
    else:
        "Tangan Sumarno tergelincir, kotak besi itu berdentang keras!"
        tentara_belanda "{i}Halt! Schieten!{/i}"

    # --- Scene 8.1C: Kabur Target 1 ---
    if _p1["success"]:
        show efek_kilatan zorder 5 at kilat
        "DUAR! Kilatan biru-oranye membelah kabut. Tiang kayu itu patah dua, memuntahkan percikan api ke jalan raya." with vpunch
        $ targets_destroyed += 1
    else:
        "Peluit meraung dari segala penjuru tanpa ledakan—kabel masih utuh, tapi posisi mereka sudah terkepung!"

    scene bg parit_bambu with dissolve
    show efek_kabut2 zorder 5 at kabut_geser(65.0)
    "Lampu sorot truk patroli menyapu jalan lingkar, disusul rentetan tembakan senapan mesin yang menghantam tanah di sekitar parit!"
    soeprapto "Berpencar di parit! Jangan sampai terkunci sorot lampu!"

    $ _t1_timer = 3.0 + (0.5 if stat_ikatan_keluarga > 80 else 0.0) - (0.5 * _p1["kuning_count"]) - (0.5 if stat_ikatan_keluarga < 50 else 0.0)
    $ _t1_units = 4 if bab8_varian_bab7() == "C" else 3
    $ _k1 = bab8_new_kabur_state(_t1_units, 3, 1, 2, base_timer=_t1_timer)
    call screen bab8_kabur_screen("TARGET 1: Kabur dari Parit Jalan Lingkar", _k1)
    $ _k1 = _return
    $ imam_hit_total += _k1["hits"]

    if _k1["hits"] >= 1:
        "Peluru menyerempet bahu seorang anggota IMAM. Ia terjatuh ke lumpur sebelum ditarik rekannya."
        soeprapto "Terus bergerak! Jangan berhenti di tempat terbuka!"
    if _k1["hits"] >= 2:
        "Sorot lampu mengunci posisi satu anggota lagi; tembakan menghantam tanggul tanah di sampingnya."
        sumarno "Ke kiri! Masuk ke cekungan sawah!"

    if not _k1["success"]:
        "Rentetan peluru menghujani parit. Tiga anggota IMAM terkapar menahan luka. Sumarno dan Soeprapto menyeret mereka paksa ke dalam gorong-gorong air yang dalam."
        sumarno "Maaf... aku terlambat memberi aba-aba."
    else:
        "Mereka melompati tanggul irigasi dan menghilang ke dalam kabut sawah yang pekat."
        if _k1["hits"] == 0:
            soeprapto "Semua utuh! Terus ke titik kedua!"
            $ babak3_add_stat("ikatan_keluarga")

    # --- Scene 8.1.9: Laporan 1 ---
    $ t1_grade = bab8_compute_target_grade(_m1["success"], _p1["success"], _k1["success"], _m1["warnings"], _p1["warnings"], _k1["hits"])
    if t1_grade == "Sempurna":
        show badge sempurna at badge_pojok with dissolve
        soeprapto "Kabel putus, tidak ada yang tergores. Mayer sekarang buta dan tuli ke arah Banyumas."
        sumarno "Baru satu, Prap. Masih ada dua lagi."
    elif t1_grade == "Cukup":
        show badge cukup at badge_pojok with dissolve
        soeprapto "Kabelnya putus, itu yang utama. Tarik napas sebentar, di rel penjaganya jauh lebih rapat."
    elif t1_grade == "Minim":
        show badge minim at badge_pojok with dissolve
        soeprapto "Kita terlalu berisik tadi. Untung semua masih bisa lari. Fokus di sasaran berikutnya, Marno."
    else:
        show badge gagal at badge_pojok with dissolve
        soeprapto "Kabel itu masih utuh, dan orang kita terluka. Kita tidak boleh mengulang kesalahan yang sama di rel."
    hide badge with dissolve

    # ==========================================================================
    # TARGET 2: Rel Kereta (Sulit)
    # ==========================================================================
    scene bg rel_mati with fade
    show efek_kabut2 zorder 5 at kabut_geser(65.0)
    show kartu misi_sabotase_target2 zorder 15 with dissolve
    pause 1.6
    hide kartu with dissolve

    "Sisa-sisa stasiun yang dulu hangus berdiri seperti kerangka hitam di tepi rel. Dua prajurit Belanda berpatroli berlawanan arah di sepanjang bantalan besi."
    sumarno "(Batin) Dua penjaga, arah berlawanan. Aku harus membaca jeda saat keduanya sama-sama membelakangi wesel."

    $ _m2 = bab8_new_merayap_state(7, dual_guard=True, erratic=False, fast_turn=bab8_has_intel_jaringan(), show_pattern=bab8_has_intel_jaringan(), show_warning_icon=bab8_has_dokumen())
    call screen bab8_merayap_screen("TARGET 2: Merayap ke Percabangan Rel", _m2)
    $ _m2 = _return

    if _m2["warnings"] >= 1:
        "Ujung sepatu Sumarno menyentuh besi rel yang dingin, menimbulkan denting tipis."
        penjaga_belanda_1 "{i}Hoorde je dat?{/i} Kau dengar itu?"
        penjaga_belanda_2 "{i}Alleen de wind.{/i} Cuma angin di seng bekas kebakaran."
    if _m2["warnings"] >= 2:
        "Cahaya senter kedua penjaga hampir bersilangan tepat di tempat Sumarno merunduk di balik roda gerbong rusak."
        penjaga_belanda_1 "{i}Ik zweer dat ik iets zag...{/i} Rasanya aku melihat bayangan bergerak."
        sumarno "(Batin) Hampir saja... satu gerakan gegabah lagi dan habis sudah."

    if not _m2["success"]:
        penjaga_belanda_2 "{i}Saboteurs! Op het spoor!{/i}"
        "Tembakan beruntun memercikkan api di atas besi rel! Sumarno berguling menuruni tanggul kerikil menuju titik wesel."
    else:
        "Sumarno menyelinap tepat ke bawah tuas wesel utama tanpa menimbulkan suara sedikit pun di atas kerikil."
        if _m2["warnings"] == 0:
            sumarno "(Batin) Tujuh langkah di antara dua pasang mata, dan tak satu pun sadar."
            $ babak3_add_stat("kewaspadaan")

    # --- Scene 8.2B: Pasang Target 2 ---
    "Soeprapto dan tiga anggota IMAM merapat dari balik semak alang-alang, membawa dua bungkus peledak rakitan."
    soeprapto "Dua titik, Marno! Satu di sambungan wesel utama, satu lagi di bantalan jembatan kecil di depan."
    if not _m2["success"]:
        soeprapto "Mereka sudah tahu kita di rel! Cepat pasang!"

    $ _p2 = bab8_new_pasang_state(2, waspada=(not _m2["success"]), has_dinamit=bab8_has_dinamit())
    call screen bab8_pasang_screen("TARGET 2: Pasang 2 Peledak Rel", _p2)
    $ _p2 = _return

    if _p2["success"]:
        if _p2["warnings"] == 0:
            soeprapto "Dua-duanya terpasang! Sumbu menyala—lari!"
            $ babak3_add_stat("semangat_juang")
        else:
            "Bungkusan peledak sempat terselip, namun berkat kesigapan regu IMAM kedua muatan berhasil terpasang."
    else:
        soeprapto "Tinggalkan! Sudah ketahuan, mundur sekarang!"

    # --- Scene 8.2C: Kabur Target 2 ---
    if _p2["success"]:
        show efek_kilatan zorder 5 at kilat
        "BLAR! BLAR! Dua ledakan beruntun mengguncang bumi! Potongan rel baja melenting ke udara!" with vpunch
        $ targets_destroyed += 1
    else:
        "Suara senapan mesin dari menara pantau stasiun menyalak tanpa henti, memaksa seluruh regu merunduk di balik gundukan tanah!"

    scene bg tanggul_rel with dissolve
    show efek_kabut2 zorder 5 at kabut_geser(65.0)
    sumarno "Awas pecahan besi! Ikuti parit irigasi!"

    $ _t2_timer = 3.0 + (0.5 if stat_ikatan_keluarga > 80 else 0.0) - (0.5 * _p2["kuning_count"]) - (0.5 if stat_ikatan_keluarga < 50 else 0.0)
    $ _k2 = bab8_new_kabur_state(4, 4, 2, 3, base_timer=_t2_timer)
    call screen bab8_kabur_screen("TARGET 2: Kabur dari Tanggul Rel", _k2)
    $ _k2 = _return
    $ imam_hit_total += _k2["hits"]

    if _k2["hits"] >= 1:
        "Ledakan susulan melemparkan batu kerikil tajam; seorang anggota IMAM terjatuh memegangi kakinya."
        soeprapto "Papah dia! Jangan tinggalkan satu pun!"
    if _k2["hits"] >= 2:
        "Tembakan menyapu bibir tanggul, memaksa satu anggota lagi tiarap di lumpur."
        sumarno "Kanan! Masuk ke saluran air!"

    if not _k2["success"]:
        "Hujan serpihan dan peluru mengurung regu di balik gundukan tanah. Sumarno dan Soeprapto menarik rekan-rekan yang terluka masuk ke terowongan air bawah rel."
        soeprapto "Kita tertahan terlalu lama di tanggul..."
    else:
        "Mereka menuruni tanggul curam dan masuk ke rimbun kebun pisang di pinggir kota."
        if _k2["hits"] == 0:
            pasukan_imam "Tidak ada yang kena, Prap! Marno mengarahkan kita persis lewat celahnya!"
            $ babak3_add_stat("ikatan_keluarga")

    # --- Scene 8.2.9: Laporan 2 ---
    scene bg kebun_pisang with fade
    show efek_kabut1 zorder 5 at kabut_geser(70.0)
    $ t2_grade = bab8_compute_target_grade(_m2["success"], _p2["success"], _k2["success"], _m2["warnings"], _p2["warnings"], _k2["hits"])
    if t2_grade == "Sempurna":
        show badge sempurna at badge_pojok with dissolve
        soeprapto "Rel ke barat putus total. Bantuan mereka dari Cilacap tidak akan masuk malam ini."
        sumarno "Tinggal jantungnya, Prap. Gedung Pemerintahan."
    elif t2_grade == "Cukup":
        show badge cukup at badge_pojok with dissolve
        soeprapto "Relnya hancur, meski kita sempat bikin gaduh. Markas Mayer pasti sudah siaga penuh sekarang."
    elif t2_grade == "Minim":
        show badge minim at badge_pojok with dissolve
        soeprapto "Kita lolos dengan susah payah. Di belakang markas Mayer tidak ada ruang untuk ragu."
    else:
        show badge gagal at badge_pojok with dissolve
        soeprapto "Jalur kereta mereka masih hidup. Artinya gudang amunisi itu harus meledak malam ini, apa pun harganya."
    hide badge with dissolve

    # ==========================================================================
    # TARGET 3: Gudang Amunisi (Sangat Sulit)
    # ==========================================================================
    scene bg belakang_gudang with fade
    show efek_kabut2 zorder 5 at kabut_geser(65.0)
    show kartu misi_sabotase_target3 zorder 15 with dissolve
    pause 1.6
    hide kartu with dissolve

    "Langit mulai memucat tipis di ufuk timur, tetapi kabut di sekitar reruntuhan Gedung Pemerintahan masih menggantung tebal. Di balik tembok bata yang sebagian runtuh berdiri gudang beratap seng tebal—tempat dua puluh lima ton amunisi sitaan disimpan."
    if bab8_has_intel_gudang():
        "Sumarno menyelinap lewat celah saluran air lama di sisi samping yang ia ketahui dari laporan mata-mata, memangkas separuh jarak terbuka."
    if bab8_varian_bab7() == "B":
        "Sumarno sempat melirik catatan rute pergantian jaga di buku kecil peninggalan Pak Guru sebelum bergerak, menghafal jeda langkah penjaga."
    sumarno "(Batin) Dua puluh lima ton di balik pintu itu. Penjaga ini tidak mengantuk seperti yang di pasar."

    $ _t3_steps = 7 - (2 if bab8_has_intel_gudang() else 0) - (1 if bab8_varian_bab7() == "B" else 0)
    $ _m3 = bab8_new_merayap_state(_t3_steps, dual_guard=False, erratic=True, fast_turn=bab8_has_intel_jaringan(), show_pattern=bab8_has_intel_jaringan(), show_warning_icon=bab8_has_dokumen())
    call screen bab8_merayap_screen("TARGET 3: Merayap ke Gudang Amunisi", _m3)
    $ _m3 = _return

    if _m3["warnings"] >= 1:
        "Bayangan Sumarno berkelebat di dekat tumpukan peti kayu kosong. Penjaga itu langsung memutar tubuh."
        tentara_belanda "{i}Stil blijven staan! Wie daar?!{/i} Diam di tempat! Siapa di situ?!"
    if _m3["warnings"] >= 2:
        "Atap seng di atas berderak tertiup angin, membuat penjaga itu menoleh jauh lebih cepat dari perkiraan."
        tentara_belanda "{i}Verdomme... Alles rustig daar?!{/i}"
        sumarno "(Batin) Jantungku hampir berhenti. Satu kesalahan lagi dan seluruh markas Mayer akan tumpah ke halaman ini."

    if not _m3["success"]:
        tentara_belanda "{i}AANVAL! BIJ HET MUNITIEDEPOT!{/i}"
        "Tembakan meledak beruntun memecah kesunyian dini hari! Lonceng darurat di depan Gedung Pemerintahan dipukul bertalu-talu."
    else:
        "Sumarno merapat sempurna di sudut buta dinding gudang, tepat di bawah ventilasi besi."
        if _m3["warnings"] == 0:
            sumarno "(Batin) Aku berada tepat di bawah hidung Kolonel Mayer, dan ia tidak tahu apa-apa."
            $ babak3_add_stat("kewaspadaan")

    # --- Scene 8.3B: Pasang Target 3 ---
    "Soeprapto dan empat anggota IMAM merayap menyusul lewat bayangan tembok runtuh."
    soeprapto "Tiga titik, Marno! Pintu baja, ventilasi tengah, dan sudut penyimpanan mortir!"
    if not _m3["success"]:
        soeprapto "Mereka sudah mengepung halaman! Pasang sekarang, jangan pedulikan apa-apa lagi!"

    $ _p3 = bab8_new_pasang_state(3, waspada=(not _m3["success"]), has_dinamit=bab8_has_dinamit())
    call screen bab8_pasang_screen("TARGET 3: Pasang 3 Peledak Gudang Amunisi", _p3)
    $ _p3 = _return

    if _p3["success"]:
        if _p3["warnings"] == 0:
            soeprapto "Tiga titik menyala! Sumbu pendek—lari sekuat tenaga!"
            $ babak3_add_stat("semangat_juang")
        else:
            "Dengan bantuan rekan-rekan IMAM yang menahan sorot lampu dan mengganjal muatan, ketiga titik peledak berhasil terpasang!"
    else:
        soeprapto "Sumbunya putus! Mundur semua, mereka sudah turun dari gedung!"

    # --- Scene 8.3C: Kabur Target 3 ---
    if _p3["success"]:
        show efek_kilatan zorder 5 at kilat
        scene bg gedung_pemerintahan_api with vpunch
        show efek_langit_api zorder 5 at api_berkedip
        "BUM—DUARRRRRRR!! Bumi Purwokerto seolah terbelah! Ledakan raksasa memuntahkan bola api ke langit dini hari, disusul rentetan ledakan amunisi!"
        $ targets_destroyed += 1
    else:
        "Rentetan senapan mesin dari balkon Gedung Pemerintahan menghujani halaman belakang!"

    if _p3["success"]:
        scene bg lorong_reruntuhan with dissolve
        show efek_langit_api zorder 5 at api_berkedip
    soeprapto "Jangan menoleh ke belakang! Terus lari ke arah jalur tikus!"

    $ _t3_timer = 3.0 + (0.5 if stat_ikatan_keluarga > 80 else 0.0) - (0.5 * _p3["kuning_count"]) - (0.5 if stat_ikatan_keluarga < 50 else 0.0)
    $ _k3 = bab8_new_kabur_state(5, 5, 3, 4, base_timer=_t3_timer)
    call screen bab8_kabur_screen("TARGET 3: Kabur dari Gedung Pemerintahan", _k3)
    $ _k3 = _return
    $ imam_hit_total += _k3["hits"]

    if _k3["hits"] >= 1:
        "Balok kayu terbakar jatuh tepat di depan regu; satu anggota IMAM terpental menghantam dinding lorong."
        sumarno "Bangun! Pegang bahuku!"
    if _k3["hits"] >= 2:
        "Ledakan mortir di dalam gudang mengguncang tanah hingga seorang anggota lagi terjatuh terkena serpihan."
        soeprapto "Tarik dia! Tinggal sedikit lagi sampai parit luar!"

    if not _k3["success"]:
        "Gelombang ledakan dan rentetan peluru menghantam ujung lorong. Sumarno dan Soeprapto menyeret rekan-rekan mereka masuk ke saluran pembuangan air bawah tanah."
        sumarno "Bertahan... sebentar lagi kita sampai di rumpun bambu..."
    else:
        "Seluruh regu melompati tembok pembatas kota dan terjun ke parit sawah yang diselimuti kabut tebal."
        if _k3["hits"] == 0:
            soeprapto "Lima orang masuk, lima orang keluar! Tidak satu pun tertinggal!"
            $ babak3_add_stat("ikatan_keluarga")

    # --- Scene 8.3.9: Laporan 3 (Penutup Bab 8) ---
    $ t3_grade = bab8_compute_target_grade(_m3["success"], _p3["success"], _k3["success"], _m3["warnings"], _p3["warnings"], _k3["hits"])
    $ clean_run = (t1_grade == "Sempurna" and t2_grade == "Sempurna" and t3_grade == "Sempurna")
    if clean_run:
        $ bab8_summary = "Bersih"
    elif targets_destroyed <= 1 or imam_hit_total >= 3:
        $ bab8_summary = "Berat"
    else:
        $ bab8_summary = "Campuran"

    scene bg jalur_tikus with fade
    show efek_kabut3 zorder 5 at kabut_geser(85.0)
    "Dari balik rimbun bambu di luar kota, asap hitam membubung tinggi ke langit fajar yang mulai memucat. Suara peluit dan teriakan panik pasukan Belanda masih terdengar samar dari arah alun-alun."

    if clean_run:
        show badge sempurna at badge_pojok with dissolve
        soeprapto "Tiga sasaran rata, dan tidak satu pun dari kita tergores. Kolonel Mayer akan mengingat malam ini seumur hidupnya."
        sumarno "Ini baru permulaan, Prap."
    elif bab8_summary == "Campuran":
        show badge cukup at badge_pojok with dissolve
        soeprapto "Tidak semuanya berjalan mulus, tapi kota ini baru saja mengingatkan Belanda bahwa mereka tidak pernah benar-benar menguasainya. Kita kembali ke markas dan rawat yang terluka."
        sumarno "Ya. Sebelum patroli mereka menyisir sampai ke pinggir sawah."
    else:
        show badge gagal at badge_pojok with dissolve
        "Beberapa anggota IMAM duduk bersandar di tanggul sambil membalut luka masing-masing dengan kain seadanya. Napas mereka berat."
        soeprapto "Harga malam ini terlalu mahal, Marno. Kita mundur ke markas sebelum fajar membuka posisi kita."
        sumarno "Maaf, Prap..."
    hide badge with dissolve

    jump tikus_yang_hidup
