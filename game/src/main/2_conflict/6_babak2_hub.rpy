# Babak 2 Hub: Struktur 3 Hari (Malam) x 2 Aksi = 6 Slot
# Mengatur perpindahan antar aktivitas, tier kesulitan per aktivitas, dan state global Babak 2 -> Bab 7.

default babak2_day = 1
default babak2_action = 1
default babak2_slots_completed = 0
default _babak2_intro_shown = False

default activity_play_count = {
    "telik_sandi": 0,
    "penyergapan": 0,
    "lindungi_keluarga": 0,
}

# Outcome grade per aktivitas per tier (1..3): "Sempurna" | "Cukup" | "Minim" | "Gagal"
default activity_grades = {
    "telik_sandi": {},
    "penyergapan": {},
    "lindungi_keluarga": {},
}

# Flags berbasis string (lintas aktivitas, tidak bergantung pada nomor hari kalender)
default intel_flags = set()
default loot_flags = set()

# Cangkang keong per aktivitas (maks 2 per aktivitas, total maks 6)
default keong_by_activity = {
    "telik_sandi": 0,
    "penyergapan": 0,
    "lindungi_keluarga": 0,
}

init python:
    BABAK2_MATCHING_LOOT = ("ransum", "obat", "selimut", "garam")

    # Penanda di peta hub (Referensi C): (aktivitas, nama tempat, jenis tugas, ikon, x, y, sisi label).
    # Posisi x/y harus sama dengan SPOTS di design/_tools/render_c_minigame.py.
    BABAK2_HUB_SPOTS = (
        ("telik_sandi", "Jalan-jalan Kota", "TELIK SANDI · MATA", "mata", 1157, 576, "right"),
        ("penyergapan", "Jalur Truk, Pinggir Kota", "PENYERGAPAN · TARING", "taring", 1695, 863, "left"),
        ("lindungi_keluarga", "Lereng Slamet, Baseh", "LINDUNGI KELUARGA · RUMAH", "rumah", 1243, 294, "right"),
    )

    def babak2_next_tier(activity):
        """Return next difficulty tier (1..3) for an activity based on its play count."""
        return min(3, activity_play_count.get(activity, 0) + 1)

    def babak2_is_completed(activity):
        """An activity has 3 authored tiers and can be played at most 3 times."""
        return activity_play_count.get(activity, 0) >= 3

    def babak2_has_available_activity():
        return any(not babak2_is_completed(act) for act in ("telik_sandi", "penyergapan", "lindungi_keluarga"))

    def babak2_record_grade(activity, tier, grade):
        """Store outcome grade ('Sempurna', 'Cukup', 'Minim', 'Gagal') for an activity tier."""
        if activity not in activity_grades:
            activity_grades[activity] = {}
        activity_grades[activity][int(tier)] = grade

    def babak2_add_intel(flag_key):
        intel_flags.add(flag_key)

    def babak2_has_intel(flag_key):
        return flag_key in intel_flags

    def babak2_add_loot(loot_key):
        loot_flags.add(loot_key)

    def babak2_has_loot(loot_key):
        return loot_key in loot_flags

    def babak2_matching_loot_bonus():
        """+1 ration token per matching loot type from Penyergapan (ransum, obat, selimut, garam)."""
        return sum(1 for item in BABAK2_MATCHING_LOOT if item in loot_flags)

    def babak2_add_keong(activity, amount=1):
        """Add snail shells to an activity (capped at 2 per activity, 6 total)."""
        global cangkang_keong
        cur = keong_by_activity.get(activity, 0)
        keong_by_activity[activity] = min(2, cur + int(amount))
        cangkang_keong = babak2_total_keong()

    def babak2_total_keong():
        return min(6, sum(keong_by_activity.values()))

    def babak2_advance_slot(activity):
        """Increment activity play count and advance the 3-day / 2-action calendar."""
        global babak2_day, babak2_action, babak2_slots_completed
        global count_telik_sandi, count_penyergapan, count_lindungi_keluarga

        activity_play_count[activity] = min(3, activity_play_count.get(activity, 0) + 1)
        count_telik_sandi = activity_play_count["telik_sandi"]
        count_penyergapan = activity_play_count["penyergapan"]
        count_lindungi_keluarga = activity_play_count["lindungi_keluarga"]

        babak2_slots_completed += 1
        if babak2_action == 1:
            babak2_action = 2
        else:
            babak2_action = 1
            babak2_day += 1


screen babak2_map_hub():
    modal True

    ## Peta operasi Babak 2 (Referensi C — Peta Kota Terbakar).
    ## Latar sudah berisi peta, panel kertas kiri, dan jalur dari markas.
    add "gui/hub/peta_hub.png"

    $ _slots_left = max(0, 6 - babak2_slots_completed)

    # Panel judul di kiri
    vbox:
        xpos 70
        ypos 130
        xmaximum 400
        spacing 6

        text "Babak 2" font gui.menu_title_font size 64 color gui.menu_ink_color
        text "Peta Kota Purwokerto" font "fonts/InstrumentSerif-Italic.ttf" size 34 color gui.menu_ink_color
        null height 36
        text "MALAM [babak2_day]/3  ·  AKSI [babak2_action]/2" size 18 kerning 3 color gui.menu_hover_color
        text "SISA SLOT: [_slots_left]" size 18 kerning 3 color gui.menu_ink_color
        null height 40
        text "Kabut tipis bergerak di atas tiga titik arang. Pilih ke mana Marno pergi malam ini.":
            font gui.menu_text_font
            size 32
            color gui.menu_ink_color

    # Tiga penanda tugas: Mata (Telik Sandi), Taring (Penyergapan), Rumah (Lindungi Keluarga)
    for _key, _name, _kind, _icon, _mx, _my, _side in BABAK2_HUB_SPOTS:
        $ _count = activity_play_count[_key]
        $ _done = babak2_is_completed(_key)
        $ _tier = babak2_next_tier(_key)

        imagebutton:
            xpos _mx
            ypos _my
            anchor (0.5, 0.5)
            idle "gui/hub/{}_idle.png".format(_icon)
            hover "gui/hub/{}_hover.png".format(_icon)
            insensitive "gui/hub/{}_done.png".format(_icon)
            sensitive (not _done)
            action Return(_key)

        frame:
            background Frame("gui/hub/label.png", 18, 18)
            padding (22, 14, 26, 14)
            xpos (_mx + 80 if _side == "right" else _mx - 80)
            xanchor (0.0 if _side == "right" else 1.0)
            ypos _my
            yanchor 0.5

            vbox:
                spacing 2
                text _kind size 14 kerning 2 color gui.menu_hover_color
                text _name font gui.menu_text_font size 32 color gui.menu_ink_color
                if _done:
                    text "Selesai (3/3)" size 16 color gui.menu_idle_color
                else:
                    text "Dimainkan {}/3  ·  Hari {}".format(_count, _tier) size 16 color gui.menu_ink_color


label babak2_hub:
    if not _babak2_intro_shown:
        $ _babak2_intro_shown = True
        scene kartu babak2 with fade
        pause 1.8
        scene kartu bab6 with dissolve
        pause 1.8

    while babak2_slots_completed < 6 and babak2_has_available_activity():
        $ set_sumarno_kostum("dasar")
        $ _sprites_suppressed = False
        scene black with dissolve
        call screen babak2_map_hub
        $ _hub_choice = _return
        $ chapter_5_choice = _hub_choice
        $ _hub_tier = babak2_next_tier(_hub_choice)

        if _hub_choice == "telik_sandi":
            if _hub_tier == 1:
                call telik_sandi_hari_1
            elif _hub_tier == 2:
                call telik_sandi_hari_2
            else:
                call telik_sandi_hari_3
        elif _hub_choice == "penyergapan":
            if _hub_tier == 1:
                call penyergapan_hari_1
            elif _hub_tier == 2:
                call penyergapan_hari_2
            else:
                call penyergapan_hari_3
        elif _hub_choice == "lindungi_keluarga":
            if _hub_tier == 1:
                call lindungi_keluarga_hari_1
            elif _hub_tier == 2:
                call lindungi_keluarga_hari_2
            else:
                call lindungi_keluarga_hari_3

        $ babak2_advance_slot(_hub_choice)

    jump kabut_menipis
