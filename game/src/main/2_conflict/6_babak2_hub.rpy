# Babak 2 Hub: Struktur 3 Hari (Malam) x 2 Aksi = 6 Slot
# Mengatur perpindahan antar aktivitas, tier kesulitan per aktivitas, dan state global Babak 2 -> Bab 7.

default babak2_day = 1
default babak2_action = 1
default babak2_slots_completed = 0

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

    frame:
        xalign 0.5
        yalign 0.5
        xsize 920
        padding (40, 32)

        vbox:
            spacing 20
            xfill True

            hbox:
                xfill True
                text "PETA KOTA PURWOKERTO — BABAK 2":
                    size 28
                    bold True
                    color "#f0e6d2"
                text "Malam [babak2_day]/3  |  Aksi [babak2_action]/2":
                    xalign 1.0
                    yalign 0.5
                    size 24
                    bold True
                    color "#ffee99"

            $ _slots_left = max(0, 6 - babak2_slots_completed)
            text "Peta karung terbentang di atas meja. Kabut tipis bergerak di atas tiga titik arang. (Sisa slot: [_slots_left])":
                size 19
                color "#cccccc"

            # 1. Telik Sandi
            $ _ts_count = activity_play_count["telik_sandi"]
            $ _ts_done = babak2_is_completed("telik_sandi")
            $ _ts_tier = babak2_next_tier("telik_sandi")
            if _ts_done:
                textbutton "Jalan-jalan Kota (Telik Sandi)  —  Selesai (3/3)":
                    xfill True
                    sensitive False
                    text_color "#777777"
                    action NullAction()
            else:
                textbutton "Jalan-jalan Kota (Telik Sandi)  —  Dimainkan: [_ts_count]/3 (Hari [_ts_tier])":
                    xfill True
                    action Return("telik_sandi")

            # 2. Penyergapan
            $ _gw_count = activity_play_count["penyergapan"]
            $ _gw_done = babak2_is_completed("penyergapan")
            $ _gw_tier = babak2_next_tier("penyergapan")
            if _gw_done:
                textbutton "Jalur Truk, Pinggir Kota (Penyergapan)  —  Selesai (3/3)":
                    xfill True
                    sensitive False
                    text_color "#777777"
                    action NullAction()
            else:
                textbutton "Jalur Truk, Pinggir Kota (Penyergapan)  —  Dimainkan: [_gw_count]/3 (Hari [_gw_tier])":
                    xfill True
                    action Return("penyergapan")

            # 3. Lindungi Keluarga
            $ _lk_count = activity_play_count["lindungi_keluarga"]
            $ _lk_done = babak2_is_completed("lindungi_keluarga")
            $ _lk_tier = babak2_next_tier("lindungi_keluarga")
            if _lk_done:
                textbutton "Lereng Gunung Slamet, Baseh (Lindungi Keluarga)  —  Selesai (3/3)":
                    xfill True
                    sensitive False
                    text_color "#777777"
                    action NullAction()
            else:
                textbutton "Lereng Gunung Slamet, Baseh (Lindungi Keluarga)  —  Dimainkan: [_lk_count]/3 (Hari [_lk_tier])":
                    xfill True
                    action Return("lindungi_keluarga")


label babak2_hub:
    while babak2_slots_completed < 6 and babak2_has_available_activity():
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
