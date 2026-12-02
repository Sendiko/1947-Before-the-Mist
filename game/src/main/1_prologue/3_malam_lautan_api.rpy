# Bab 3: Malam Lautan Api (Narasi, Dialog, dan Mekanik Gameplay)

# Variabel hasil Bab 3
default a1_hasil = None
default bekal_terbawa = 2
default warga_dibantu = 0
default a2_hasil = None
default b1_penjaga_ditemukan = False
default b2_hasil = None
default b3_hasil = None
default lari_tabrakan = 0

# Variabel bantu internal Bab 3
default _b3_a1_oleng = 0
default _b3_a1_seg = 1
default _b3_a1_helped_seg = False
default _b3_a1_seg_elapsed = 0.0
default _b3_b1_karcis_read = False

init python:
    try:
        import pygame_sdl2 as _b3_pg
    except ImportError:
        import pygame as _b3_pg

    # Konfigurasi parameter gameplay Bab 3 agar mudah disetel saat playtest
    BAB3_CFG = {
        # A1: Beban dan Keseimbangan
        "a1_seg_duration": 18.0,
        "a1_safe_min": 0.30,
        "a1_safe_max": 0.70,
        "a1_oleng_grace": 0.60,
        "a1_player_force": 0.62,
        "a1_drift_speeds": {1: 0.22, 2: 0.30, 3: 0.38},
        "a1_drift_intervals": {1: (2.2, 3.6), 2: (1.6, 2.8), 3: (1.1, 2.0)},
        "a1_help_drift_mult": 1.25,

        # A2: Alihkan Perhatian
        "a2_duration": 40.0,
        "a2_start_meter": 60.0,
        "a2_look_drain": 6.0,
        "a2_look_interval": (4.0, 7.0),
        "a2_look_duration": 3.0,
        "a2_blast_times": [8.0, 18.0, 28.0],
        "a2_blast_warn": 1.0,
        "a2_blast_dmg": 15.0,
        "a2_blast_dmg_covered": 3.0,
        "a2_bird_interval": 8.0,
        "a2_bird_duration": 3.0,
        "a2_bird_gain": 20.0,
        "a2_bird_calm_lock": 4.0,
        "a2_hand_gain": 10.0,
        "a2_hand_cooldown": 5.0,

        # B1: Pastikan Kosong
        "b1_check_duration": 2.0,
        "b1_gudang_auto_time": 8.0,

        # B2: Jejak Bensin (denah 8x5)
        "b2_cols": 8,
        "b2_rows": 5,
        "b2_fuel_per_step": 5.5,
        "b2_start": (0, 0),
        "b2_exit": (7, 3),
        "b2_obstacles": {(1, 1), (1, 2), (3, 2), (4, 2), (4, 3), (6, 1)},
        "b2_keypoints": {
            (2, 3): "Balok Penyangga",
            (5, 1): "Meja Loket",
            (6, 3): "Lantai dekat Pintu",
        },

        # B3: Lari Sebelum Subuh
        "b3_dawn_duration": 30.0,
        "b3_target_dist": 100.0,
        "b3_tap_boost": 2.1,
        "b3_max_speed": 6.5,
        "b3_speed_decay": 4.2,
        "b3_debris_interval": (1.5, 2.5),
        "b3_debris_warn": 0.70,
        "b3_stagger_duration": 0.80,
    }

    # ------------------------------------------------------------------
    # A1: Beban dan Keseimbangan
    # ------------------------------------------------------------------
    class BebanKeseimbanganState:
        def __init__(self, segment, oleng_count, bekal_count, helped=False, start_elapsed=0.0):
            self.segment = segment
            self.oleng_count = oleng_count
            self.bekal_count = bekal_count
            self.helped = helped

            self.duration = BAB3_CFG["a1_seg_duration"]
            self.elapsed = float(start_elapsed)
            self.marker = 0.5
            self.outside_timer = 0.0
            self.result = None

            base_drift = BAB3_CFG["a1_drift_speeds"].get(segment, 0.25)
            self.drift_speed = base_drift * (BAB3_CFG["a1_help_drift_mult"] if helped else 1.0)
            self.drift_dir = renpy.random.choice([-1, 1])
            lo, hi = BAB3_CFG["a1_drift_intervals"].get(segment, (1.8, 3.0))
            self.drift_timer = renpy.random.uniform(lo, hi)

        def nudge(self, direction):
            self.marker = max(0.0, min(1.0, self.marker + direction * 0.07))

        def tick(self, dt):
            if self.result is not None:
                return self.result

            self.elapsed += dt
            if self.elapsed >= self.duration:
                self.elapsed = self.duration
                self.result = "segment_done"
                return self.result

            # Update drift direction
            self.drift_timer -= dt
            if self.drift_timer <= 0.0:
                self.drift_dir *= -1
                lo, hi = BAB3_CFG["a1_drift_intervals"].get(self.segment, (1.8, 3.0))
                self.drift_timer = renpy.random.uniform(lo, hi)

            # Poll held keys: Left/Right or A/D
            keys = _b3_pg.key.get_pressed()
            move = 0.0
            if keys[_b3_pg.K_LEFT] or keys[_b3_pg.K_a]:
                move -= 1.0
            if keys[_b3_pg.K_RIGHT] or keys[_b3_pg.K_d]:
                move += 1.0

            delta = (self.drift_dir * self.drift_speed + move * BAB3_CFG["a1_player_force"]) * dt
            self.marker = max(0.0, min(1.0, self.marker + delta))

            if self.marker < BAB3_CFG["a1_safe_min"] or self.marker > BAB3_CFG["a1_safe_max"]:
                self.outside_timer += dt
                if self.outside_timer >= BAB3_CFG["a1_oleng_grace"]:
                    self.result = "oleng"
                    return self.result
            else:
                self.outside_timer = max(0.0, self.outside_timer - dt * 1.5)

            return None

    def b3_a1_tick(state, dt=0.04):
        res = state.tick(dt)
        if res is not None:
            renpy.end_interaction(res)
        else:
            renpy.restart_interaction()

    def b3_a1_nudge(state, direction):
        state.nudge(direction)
        renpy.restart_interaction()

    # ------------------------------------------------------------------
    # A2: Alihkan Perhatian
    # ------------------------------------------------------------------
    class AlihkanPerhatianState:
        def __init__(self):
            self.duration = BAB3_CFG["a2_duration"]
            self.elapsed = 0.0
            self.meter = BAB3_CFG["a2_start_meter"]
            self.result = None

            self.looking_at_sky = False
            self.look_timer = renpy.random.uniform(*BAB3_CFG["a2_look_interval"])
            self.calm_lock = 0.0

            self.bird_visible = False
            self.bird_timer = 4.5
            self.hand_cooldown = 0.0

            self.blast_times = list(BAB3_CFG["a2_blast_times"])
            self.blast_idx = 0
            self.blast_warning = False
            self.covering_ears = False
            self.status_msg = "Alihkan perhatian Adik dari langit merah."
            self.status_timer = 0.0

        def set_status(self, msg, duration=2.0):
            self.status_msg = msg
            self.status_timer = duration

        def click_bird(self):
            if not self.bird_visible or self.result is not None:
                return
            self.bird_visible = False
            self.bird_timer = BAB3_CFG["a2_bird_interval"]
            self.meter = min(100.0, self.meter + BAB3_CFG["a2_bird_gain"])
            self.looking_at_sky = False
            self.calm_lock = BAB3_CFG["a2_bird_calm_lock"]
            self.look_timer = renpy.random.uniform(*BAB3_CFG["a2_look_interval"])
            self.set_status("Adik tertawa melihat burung melintas! (+20)", 2.2)

        def click_hand(self):
            if self.hand_cooldown > 0.0 or self.result is not None:
                return
            self.meter = min(100.0, self.meter + BAB3_CFG["a2_hand_gain"])
            self.hand_cooldown = BAB3_CFG["a2_hand_cooldown"]
            self.set_status("Adik menggenggam tanganmu lebih erat. (+10)", 1.8)

        def tick(self, dt):
            if self.result is not None:
                return self.result

            self.elapsed += dt
            if self.elapsed >= self.duration:
                self.elapsed = self.duration
                self.result = int(round(self.meter))
                return self.result

            keys = _b3_pg.key.get_pressed()
            self.covering_ears = bool(keys[_b3_pg.K_SPACE])

            if self.status_timer > 0.0:
                self.status_timer -= dt
                if self.status_timer <= 0.0:
                    self.status_msg = "Jaga ketenangan Adik."

            if self.hand_cooldown > 0.0:
                self.hand_cooldown = max(0.0, self.hand_cooldown - dt)

            if self.calm_lock > 0.0:
                self.calm_lock = max(0.0, self.calm_lock - dt)

            # Adik menoleh ke langit
            if self.looking_at_sky:
                self.meter = max(0.0, self.meter - BAB3_CFG["a2_look_drain"] * dt)
                self.look_timer -= dt
                if self.look_timer <= 0.0:
                    self.looking_at_sky = False
                    self.look_timer = renpy.random.uniform(*BAB3_CFG["a2_look_interval"])
            elif self.calm_lock <= 0.0:
                self.look_timer -= dt
                if self.look_timer <= 0.0:
                    self.looking_at_sky = True
                    self.look_timer = BAB3_CFG["a2_look_duration"]

            # Burung di dahan pohon mangga
            self.bird_timer -= dt
            if self.bird_timer <= 0.0:
                if self.bird_visible:
                    self.bird_visible = False
                    self.bird_timer = BAB3_CFG["a2_bird_interval"]
                else:
                    self.bird_visible = True
                    self.bird_timer = BAB3_CFG["a2_bird_duration"]

            # 3 dentuman jauh (detik ke-8, 18, 28)
            self.blast_warning = False
            if self.blast_idx < len(self.blast_times):
                t_blast = self.blast_times[self.blast_idx]
                if t_blast - self.elapsed <= BAB3_CFG["a2_blast_warn"] and self.elapsed < t_blast:
                    self.blast_warning = True
                if self.elapsed >= t_blast:
                    if self.covering_ears:
                        self.meter = max(0.0, self.meter - BAB3_CFG["a2_blast_dmg_covered"])
                        self.set_status("DUAR! Telinga Adik sempat tertutup! (-3)", 2.2)
                    else:
                        self.meter = max(0.0, self.meter - BAB3_CFG["a2_blast_dmg"])
                        self.set_status("DUAR! Adik tersentak kaget! (-15)", 2.2)
                    self.blast_idx += 1
                    self.blast_warning = False

            return None

    def b3_a2_tick(state, dt=0.05):
        res = state.tick(dt)
        if res is not None:
            renpy.end_interaction(res)
        else:
            renpy.restart_interaction()

    def b3_a2_bird(state):
        state.click_bird()
        renpy.restart_interaction()

    def b3_a2_hand(state):
        state.click_hand()
        renpy.restart_interaction()

    # ------------------------------------------------------------------
    # B1: Pastikan Kosong
    # ------------------------------------------------------------------
    class PastikanKosongState:
        def __init__(self):
            self.rooms = {
                "ruang_tiket": {"name": "Ruang Tiket", "checked": False, "clue": "Meja loket dengan tumpukan karcis."},
                "gudang": {"name": "Gudang", "checked": False, "clue": "Sedang diperiksa Pasukan Laskar..."},
                "ruang_tunggu": {"name": "Ruang Tunggu", "checked": False, "clue": "Bangku kayu panjang dalam gelap."},
                "ruang_sinyal": {"name": "Ruang Sinyal", "checked": False, "clue": "Tuas rel dan kabel sunyi."},
                "kantor": {"name": "Kantor Kepala Stasiun", "checked": False, "clue": "Cahaya redup di bawah pintu, sandal di depan, dengkuran halus..."},
            }
            self.checking_room = None
            self.check_progress = 0.0
            self.gudang_timer = BAB3_CFG["b1_gudang_auto_time"]
            self.karcis_clicked = False
            self.karcis_msg = False
            self.guard_found = False
            self.confirm_early = False
            self.status_msg = "Klik ruangan pada denah Stasiun Barat untuk memeriksa."

        def checked_count(self):
            return sum(1 for r in self.rooms.values() if r["checked"])

        def all_checked(self):
            return self.checked_count() == len(self.rooms)

        def start_check(self, room_id):
            if self.checking_room is not None or self.confirm_early:
                return
            if room_id == "gudang":
                self.status_msg = "Gudang sedang diperiksa oleh temanmu."
                return
            if self.rooms[room_id]["checked"]:
                self.status_msg = self.rooms[room_id]["name"] + " sudah diperiksa."
                return
            self.checking_room = room_id
            self.check_progress = 0.0
            self.status_msg = "Memeriksa " + self.rooms[room_id]["name"] + "..."

        def click_karcis(self):
            self.karcis_clicked = True
            self.karcis_msg = True

        def request_pour(self):
            if self.checked_count() < 3 or self.checking_room is not None:
                return None
            if self.all_checked():
                return "done"
            self.confirm_early = True
            return None

        def tick(self, dt):
            # Teman memeriksa gudang otomatis setelah 8 dtk
            if not self.rooms["gudang"]["checked"]:
                self.gudang_timer -= dt
                if self.gudang_timer <= 0.0:
                    self.rooms["gudang"]["checked"] = True
                    self.rooms["gudang"]["clue"] = "Kosong (diperiksa Pasukan Laskar)."
                    self.status_msg = "Pasukan Laskar: Gudang kosong!"

            if self.checking_room is not None:
                self.check_progress += dt
                if self.check_progress >= BAB3_CFG["b1_check_duration"]:
                    rid = self.checking_room
                    self.rooms[rid]["checked"] = True
                    self.checking_room = None
                    self.check_progress = 0.0
                    if rid == "kantor":
                        self.guard_found = True
                        self.rooms[rid]["clue"] = "Penjaga stasiun dievakuasi."
                        return "found_guard"
                    else:
                        self.status_msg = self.rooms[rid]["name"] + " kosong."
            return None

    def b3_b1_tick(state, dt=0.05):
        res = state.tick(dt)
        if res is not None:
            renpy.end_interaction(res)
        else:
            renpy.restart_interaction()

    def b3_b1_check(state, room_id):
        state.start_check(room_id)
        renpy.restart_interaction()

    def b3_b1_karcis(state):
        state.click_karcis()
        renpy.restart_interaction()

    def b3_b1_pour(state):
        res = state.request_pour()
        if res is not None:
            renpy.end_interaction(res)
        else:
            renpy.restart_interaction()

    def b3_b1_cancel_early(state):
        state.confirm_early = False
        renpy.restart_interaction()

    # ------------------------------------------------------------------
    # B2: Jejak Bensin (Denah 8x5)
    # ------------------------------------------------------------------
    class JejakBensinState:
        def __init__(self):
            self.cols = BAB3_CFG["b2_cols"]
            self.rows = BAB3_CFG["b2_rows"]
            self.start = BAB3_CFG["b2_start"]
            self.exit_pos = BAB3_CFG["b2_exit"]
            self.obstacles = BAB3_CFG["b2_obstacles"]
            self.keypoints = BAB3_CFG["b2_keypoints"]

            self.trail = [self.start]
            self.trail_set = {self.start}
            self.touched_keys = set()
            self.fuel = 100.0
            self.result = None
            self.status_msg = "Tahan klik kiri dan seret (atau klik petak bersebelahan) dari Sudut Barat ke Pintu Samping."

        def can_step(self, col, row):
            pos = (col, row)
            if pos in self.obstacles or pos in self.trail_set:
                return False
            last_c, last_r = self.trail[-1]
            return abs(col - last_c) + abs(row - last_r) == 1

        def has_valid_moves(self):
            last_c, last_r = self.trail[-1]
            for dc, dr in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nc, nr = last_c + dc, last_r + dr
                if 0 <= nc < self.cols and 0 <= nr < self.rows and self.can_step(nc, nr):
                    return True
            return False

        def reset_trail(self):
            self.trail = [self.start]
            self.trail_set = {self.start}
            self.touched_keys = set()
            self.fuel = 100.0
            self.status_msg = "Jejak diulang. Mulai lagi dari Sudut Barat menuju Pintu Samping."

        def step_to(self, col, row):
            if self.result is not None or not self.can_step(col, row):
                return None

            pos = (col, row)
            self.trail.append(pos)
            self.trail_set.add(pos)
            self.fuel = max(0.0, self.fuel - BAB3_CFG["b2_fuel_per_step"])

            if pos in self.keypoints:
                self.touched_keys.add(pos)
                self.status_msg = "Titik kunci tersiram: " + self.keypoints[pos] + "!"

            if pos == self.exit_pos:
                n_keys = len(self.touched_keys)
                if n_keys >= 3 and self.fuel >= 10.0:
                    self.result = "sempurna"
                elif n_keys >= 2:
                    self.result = "cukup"
                else:
                    self.result = "gagal"
                return self.result

            if self.fuel <= 0.0:
                self.result = "gagal"
                return self.result

            return None

    def b3_b2_hover(state, col, row):
        if _b3_pg.mouse.get_pressed()[0]:
            res = state.step_to(col, row)
            if res is not None:
                renpy.end_interaction(res)
            else:
                renpy.restart_interaction()

    def b3_b2_click(state, col, row):
        res = state.step_to(col, row)
        if res is not None:
            renpy.end_interaction(res)
        else:
            renpy.restart_interaction()

    def b3_b2_reset(state):
        state.reset_trail()
        renpy.restart_interaction()

    # ------------------------------------------------------------------
    # B3: Lari Sebelum Subuh
    # ------------------------------------------------------------------
    class LariSubuhState:
        def __init__(self):
            self.dawn_duration = BAB3_CFG["b3_dawn_duration"]
            self.target_dist = BAB3_CFG["b3_target_dist"]
            self.elapsed = 0.0
            self.distance = 0.0
            self.speed = 0.0
            self.lane = 1  # 0=Kiri, 1=Tengah, 2=Kanan
            self.stagger_timer = 0.0
            self.collisions = 0
            self.result = None

            self.debris_lane = None
            self.debris_warn_timer = 0.0
            self.next_debris_timer = renpy.random.uniform(*BAB3_CFG["b3_debris_interval"])
            self.thought_msg = ""
            self.thought_timer = 0.0

        def sky_color(self):
            ratio = min(1.0, self.elapsed / self.dawn_duration)
            if ratio < 0.35:
                return "#141926"
            elif ratio < 0.70:
                return "#3a3548"
            elif ratio < 0.90:
                return "#8a5c4a"
            else:
                return "#d99b66"

        def tap_space(self):
            if self.result is not None or self.stagger_timer > 0.0:
                return
            self.speed = min(BAB3_CFG["b3_max_speed"], self.speed + BAB3_CFG["b3_tap_boost"])

        def move_lane(self, delta):
            if self.result is not None or self.stagger_timer > 0.0:
                return
            self.lane = max(0, min(2, self.lane + delta))

        def tick(self, dt):
            if self.result is not None:
                return self.result

            self.elapsed += dt
            if self.thought_timer > 0.0:
                self.thought_timer -= dt
                if self.thought_timer <= 0.0:
                    self.thought_msg = ""

            if self.stagger_timer > 0.0:
                self.stagger_timer = max(0.0, self.stagger_timer - dt)
                self.speed = 0.0
            else:
                self.distance = min(self.target_dist, self.distance + self.speed * dt)
                self.speed = max(0.0, self.speed - BAB3_CFG["b3_speed_decay"] * dt)

            if self.distance >= self.target_dist:
                self.result = "sempurna" if self.collisions == 0 else "cukup"
                return self.result

            if self.elapsed >= self.dawn_duration:
                self.result = "terlambat"
                return self.result

            # Puing jatuh
            if self.debris_lane is not None:
                self.debris_warn_timer -= dt
                if self.debris_warn_timer <= 0.0:
                    if self.lane == self.debris_lane:
                        self.collisions += 1
                        self.stagger_timer = BAB3_CFG["b3_stagger_duration"]
                        self.speed = 0.0
                        self.thought_msg = renpy.random.choice(["Jangan berhenti.", "Satu langkah lagi."])
                        self.thought_timer = 1.6
                    self.debris_lane = None
                    self.next_debris_timer = renpy.random.uniform(*BAB3_CFG["b3_debris_interval"])
            else:
                self.next_debris_timer -= dt
                if self.next_debris_timer <= 0.0:
                    self.debris_lane = renpy.random.randint(0, 2)
                    self.debris_warn_timer = BAB3_CFG["b3_debris_warn"]

            return None

    def b3_b3_tick(state, dt=0.04):
        res = state.tick(dt)
        if res is not None:
            renpy.end_interaction(res)
        else:
            renpy.restart_interaction()

    def b3_b3_tap(state):
        state.tap_space()
        renpy.restart_interaction()

    def b3_b3_lane(state, delta):
        state.move_lane(delta)
        renpy.restart_interaction()


# ======================================================================
# SCREENS MINIGAME BAB 3
# ======================================================================

screen bab3_a1_keseimbangan(state):
    modal True

    key "K_SPACE" action NullAction()
    key "K_LEFT" action NullAction()
    key "K_RIGHT" action NullAction()
    key "K_a" action NullAction()
    key "K_d" action NullAction()
    timer 0.04 repeat True action Function(b3_a1_tick, state, 0.04)

    frame:
        xalign 0.5
        yalign 0.5
        xsize 940
        padding (40, 32)

        vbox:
            spacing 18
            xfill True

            text "BEBAN DAN KESEIMBANGAN — Segmen [state.segment] / 3":
                xalign 0.5
                size 32
                bold True

            hbox:
                xfill True
                text "Buntelan tersisa: [state.bekal_count] / 2" size 22 color "#e8c37a"
                text "Oleng: [state.oleng_count] / 2" xalign 1.0 size 22 color ("#e0563c" if state.oleng_count >= 2 else "#d9d0c2")

            if state.helped:
                text "Memapah warga — langkah terasa lebih berat (+25% goyangan)" xalign 0.5 size 20 color "#a9bccb"

            # Batang keseimbangan dengan zona aman 40% di tengah
            frame:
                xfill True
                ysize 76
                background "#1b1917"
                fixed:
                    xfill True
                    yfill True
                    # Zona aman tengah (30% - 70%)
                    frame:
                        xalign 0.5
                        yalign 0.5
                        xsize 344
                        ysize 56
                        background "#2f4a32"
                    # Marker keseimbangan
                    frame:
                        xalign state.marker
                        yalign 0.5
                        xsize 22
                        ysize 66
                        background ("#a9bf8e" if (state.marker >= 0.30 and state.marker <= 0.70) else "#e0563c")

            text "Tahan ← / → (atau A / D) untuk menjaga marker di zona hijau":
                xalign 0.5
                size 22
                color "#d9d0c2"

            hbox:
                xalign 0.5
                spacing 24
                textbutton "<-- Tahan/Klik Kiri" action Function(b3_a1_nudge, state, -1)
                textbutton "Tahan/Klik Kanan -->" action Function(b3_a1_nudge, state, 1)

            vbox:
                spacing 6
                text "Kemajuan Segmen [state.segment]" size 18 color "#bfb5a6"
                bar:
                    value state.elapsed
                    range state.duration
                    xfill True
                    ysize 22


screen bab3_a2_alihkan(state):
    modal True

    key "K_SPACE" action NullAction()
    timer 0.05 repeat True action Function(b3_a2_tick, state, 0.05)

    frame:
        xalign 0.5
        yalign 0.5
        xsize 960
        padding (40, 32)

        vbox:
            spacing 16
            xfill True

            hbox:
                xfill True
                text "ALIHKAN PERHATIAN ADIK" size 30 bold True
                $ _a2_left = max(0, int(state.duration - state.elapsed))
                text "Sisa waktu: [_a2_left] dtk" xalign 1.0 size 24 color "#e8c37a"

            vbox:
                spacing 6
                $ _a2_m = int(round(state.meter))
                text "Ketenangan Adik: [_a2_m] / 100" size 22 color ("#a9bf8e" if _a2_m >= 70 else ("#e8c37a" if _a2_m >= 40 else "#e0563c"))
                bar:
                    value state.meter
                    range 100.0
                    xfill True
                    ysize 28

            frame:
                xfill True
                ysize 130
                background ("#3b1c1c" if state.blast_warning else ("#2c211d" if state.looking_at_sky else "#1b1917"))
                vbox:
                    xalign 0.5
                    yalign 0.5
                    spacing 8
                    if state.blast_warning:
                        text "SIULAN LEDAKAN JAUH! TAHAN SPASI SEKARANG!":
                            xalign 0.5
                            size 26
                            bold True
                            color "#ff7b5c"
                    elif state.looking_at_sky:
                        text "Adik menoleh ke langit merah... (Ketenangan turun!)":
                            xalign 0.5
                            size 24
                            color "#eaa08e"
                    else:
                        text "Adik menatap Sumarno.":
                            xalign 0.5
                            size 24
                            color "#a9bf8e"
                    text "[state.status_msg]" xalign 0.5 size 20 color "#d9d0c2"

            hbox:
                xalign 0.5
                spacing 20

                if state.bird_visible:
                    textbutton "Tunjuk Burung di Dahan (+20)":
                        action Function(b3_a2_bird, state)
                else:
                    textbutton "Tunjuk Burung (Menunggu...)" action NullAction() sensitive False

                if state.hand_cooldown <= 0.0:
                    textbutton "Genggam Tangan Adik (+10)":
                        action Function(b3_a2_hand, state)
                else:
                    $ _hc = int(state.hand_cooldown) + 1
                    textbutton "Genggam Tangan ([_hc] dtk)" action NullAction() sensitive False

            frame:
                xfill True
                padding (16, 12)
                background ("#2f4a32" if state.covering_ears else "#23201d")
                if state.covering_ears:
                    text "MENUTUP TELINGA ADIK (SPASI ditahan)" xalign 0.5 size 22 color "#a9bf8e" bold True
                else:
                    text "Tahan SPASI saat siulan muncul untuk menutup telinga Adik" xalign 0.5 size 20 color "#bfb5a6"


screen bab3_b1_pastikan_kosong(state):
    modal True

    timer 0.05 repeat True action Function(b3_b1_tick, state, 0.05)

    frame:
        xalign 0.5
        yalign 0.5
        xsize 980
        padding (36, 28)

        vbox:
            spacing 16
            xfill True

            hbox:
                xfill True
                text "PASTIKAN KOSONG — Denah Stasiun Barat" size 30 bold True
                $ _b1_cnt = state.checked_count()
                text "Diperiksa: [_b1_cnt] / 5" xalign 1.0 size 22 color "#e8c37a"

            text "[state.status_msg]" size 20 color "#d9d0c2"

            grid 3 2:
                xfill True
                spacing 14

                for rid in ["ruang_tiket", "ruang_tunggu", "ruang_sinyal", "gudang", "kantor"]:
                    $ r = state.rooms[rid]
                    frame:
                        xfill True
                        ysize 138
                        padding (14, 12)
                        background ("#243527" if r["checked"] else ("#3a3122" if state.checking_room == rid else "#1b1917"))
                        vbox:
                            spacing 6
                            xfill True
                            hbox:
                                xfill True
                                text r["name"] size 21 bold True color "#f0e6d6"
                                if r["checked"]:
                                    text "✓" xalign 1.0 size 24 bold True color "#a9bf8e"
                            text r["clue"] size 16 color "#bfb5a6"
                            if state.checking_room == rid:
                                bar:
                                    value state.check_progress
                                    range BAB3_CFG["b1_check_duration"]
                                    xfill True
                                    ysize 12
                            elif not r["checked"] and rid != "gudang":
                                textbutton "Periksa":
                                    action Function(b3_b1_check, state, rid)
                            elif rid == "ruang_tiket" and r["checked"] and not state.karcis_clicked:
                                textbutton "Lihat Karcis":
                                    action Function(b3_b1_karcis, state)

                # Slot ke-6: tombol Siram Sekarang
                frame:
                    xfill True
                    ysize 138
                    padding (14, 12)
                    background "#261e1a"
                    vbox:
                        xalign 0.5
                        yalign 0.5
                        spacing 8
                        if state.checked_count() >= 3:
                            textbutton "Siram Sekarang":
                                xalign 0.5
                                action Function(b3_b1_pour, state)
                        else:
                            textbutton "Siram Sekarang (Min. 3)":
                                xalign 0.5
                                action NullAction()
                                sensitive False

            if state.karcis_msg:
                frame:
                    xfill True
                    padding (16, 12)
                    background "#25211c"
                    text "Di meja loket masih tergeletak karcis-karcis yang belum terpakai. Sumarno terdiam sebentar, teringat gerbong batubara yang ia susun bersama Adik." size 19 color "#e8c37a"

            if state.confirm_early:
                frame:
                    xfill True
                    padding (18, 14)
                    background "#3b231e"
                    vbox:
                        spacing 10
                        text "Pasukan Laskar: \"Sudah semua dicek, No?\"" xalign 0.5 size 22 bold True color "#f5d6a6"
                        hbox:
                            xalign 0.5
                            spacing 24
                            textbutton "Periksa lagi" action Function(b3_b1_cancel_early, state)
                            textbutton "Sudah" action Return("done")


screen bab3_b2_jejak_bensin(state):
    modal True

    frame:
        xalign 0.5
        yalign 0.5
        xsize 980
        padding (36, 28)

        vbox:
            spacing 14
            xfill True

            hbox:
                xfill True
                text "JEJAK BENSIN — Lantai Stasiun Barat" size 30 bold True
                $ _b2_keys = len(state.touched_keys)
                text "Titik Kunci: [_b2_keys] / 3" xalign 1.0 size 22 color "#e8c37a"

            hbox:
                xfill True
                spacing 16
                $ _b2_fuel = int(round(state.fuel))
                text "Bensin: [_b2_fuel]%" size 22 color ("#a9bf8e" if _b2_fuel >= 10 else "#e0563c")
                bar:
                    value state.fuel
                    range 100.0
                    xfill True
                    ysize 24

            text "[state.status_msg]" size 18 color "#d9d0c2"

            grid state.cols state.rows:
                xalign 0.5
                spacing 6

                for r in range(state.rows):
                    for c in range(state.cols):
                        $ pos = (c, r)
                        $ is_obs = pos in state.obstacles
                        $ is_trail = pos in state.trail_set
                        $ is_head = pos == state.trail[-1]
                        $ is_key = pos in state.keypoints
                        $ is_exit = pos == state.exit_pos
                        $ can_go = state.can_step(c, r)

                        if is_obs:
                            frame:
                                xsize 102
                                ysize 68
                                background "#2a2623"
                                text "TEMBOK" xalign 0.5 yalign 0.5 size 14 color "#665e57"
                        else:
                            $ _bg = "#d4882a" if is_head else ("#8c5820" if is_trail else ("#2f4a32" if is_exit else ("#4a3a1f" if is_key else ("#2e2b27" if can_go else "#1b1917"))))
                            $ _lbl = "PINTU" if is_exit else ("AWAL" if pos == state.start else ("KUNCI ✓" if (is_key and is_trail) else ("KUNCI" if is_key else ("●" if is_head else ("~" if is_trail else "")))))
                            button:
                                xsize 102
                                ysize 68
                                background _bg
                                hover_background ("#b8732a" if can_go else _bg)
                                hovered Function(b3_b2_hover, state, c, r)
                                action Function(b3_b2_click, state, c, r)
                                text _lbl xalign 0.5 yalign 0.5 size 15 bold (is_key or is_exit or pos == state.start) color "#f5ebd6"

            text "Legenda: AWAL (Sudut Barat) -> sentuh 3 KUNCI (Balok, Loket, Lantai) -> PINTU (Pintu Samping)":
                xalign 0.5
                size 17
                color "#bfb5a6"

            if not state.has_valid_moves():
                hbox:
                    xalign 0.5
                    spacing 20
                    text "Jalan buntu!" yalign 0.5 size 20 color "#ff7b5c" bold True
                    textbutton "Ulangi Jejak" action Function(b3_b2_reset, state)
                    textbutton "Nyalakan dari Sini" action Return("gagal")


screen bab3_b3_lari_subuh(state):
    modal True

    key "K_SPACE" action Function(b3_b3_tap, state)
    key "K_LEFT" action Function(b3_b3_lane, state, -1)
    key "K_RIGHT" action Function(b3_b3_lane, state, 1)
    key "K_a" action Function(b3_b3_lane, state, -1)
    key "K_d" action Function(b3_b3_lane, state, 1)
    timer 0.04 repeat True action Function(b3_b3_tick, state, 0.04)

    frame:
        xalign 0.5
        yalign 0.5
        xsize 940
        padding (36, 28)

        vbox:
            spacing 16
            xfill True

            # Langit fajar sebagai timer visual
            frame:
                xfill True
                ysize 54
                background state.sky_color()
                hbox:
                    xfill True
                    yalign 0.5
                    $ _b3_left = max(0, int(state.dawn_duration - state.elapsed))
                    text "LARI SEBELUM SUBUH" size 26 bold True color "#f5ebd6"
                    text "Fajar: [_b3_left] dtk | Tabrakan: [state.collisions]" xalign 1.0 size 22 color "#f5ebd6"

            vbox:
                spacing 6
                $ _b3_pct = int(round(state.distance))
                text "Jarak ke Posko: [_b3_pct]%" size 20 color "#e8c37a"
                bar:
                    value state.distance
                    range state.target_dist
                    xfill True
                    ysize 24

            # 3 Lajur jalan setapak
            hbox:
                xfill True
                spacing 16
                for idx, lname in [(0, "LAJUR KIRI"), (1, "LAJUR TENGAH"), (2, "LAJUR KANAN")]:
                    $ has_debris = (state.debris_lane == idx)
                    $ has_player = (state.lane == idx)
                    frame:
                        xfill True
                        ysize 160
                        padding (12, 12)
                        background ("#59251e" if has_debris else ("#263829" if has_player else "#1b1917"))
                        vbox:
                            xalign 0.5
                            yalign 0.5
                            spacing 10
                            text lname xalign 0.5 size 18 color "#bfb5a6"
                            if has_debris:
                                text "⚠ PUING JATUH!" xalign 0.5 size 20 bold True color "#ff7b5c"
                            if has_player:
                                if state.stagger_timer > 0.0:
                                    text "SUMARNO (TERHUYUNG)" xalign 0.5 size 20 bold True color "#eaa08e"
                                else:
                                    text "▲ SUMARNO ▲" xalign 0.5 size 22 bold True color "#a9bf8e"

            if state.thought_msg:
                text "Sumarno (Batin): \"[state.thought_msg]\"" xalign 0.5 size 20 color "#eaa08e"
            else:
                text "Ketuk SPASI cepat untuk berlari, ← / → (atau A / D) untuk menghindar":
                    xalign 0.5
                    size 20
                    color "#d9d0c2"

            hbox:
                xalign 0.5
                spacing 20
                textbutton "← Kiri" action Function(b3_b3_lane, state, -1)
                textbutton "KETUK SPASI (LARI)" action Function(b3_b3_tap, state)
                textbutton "Kanan →" action Function(b3_b3_lane, state, 1)


screen stat_hud():
    zorder 10
    $ _hud_sj, _hud_ik, _hud_kw = bab7_compute_stats()
    $ _hud_sj_i = int(round(_hud_sj))
    $ _hud_ik_i = int(round(_hud_ik))
    $ _hud_kw_i = int(round(_hud_kw))

    frame:
        xpos 24
        ypos 24
        xsize 260
        padding (16, 12)
        background "#161412cc"

        vbox:
            spacing 8
            xfill True

            text "STATISTIK" size 15 bold True color "#ede6d6" kerning 1.5

            vbox:
                spacing 3
                hbox:
                    xfill True
                    text "Semangat Juang" size 15 color "#eaa08e"
                    text "[_hud_sj_i]" xalign 1.0 size 15 bold True color "#eaa08e"
                bar value _hud_sj range 100 xfill True ysize 8

            vbox:
                spacing 3
                hbox:
                    xfill True
                    text "Ikatan Keluarga" size 15 color "#a9bccb"
                    text "[_hud_ik_i]" xalign 1.0 size 15 bold True color "#a9bccb"
                bar value _hud_ik range 100 xfill True ysize 8

            vbox:
                spacing 3
                hbox:
                    xfill True
                    text "Kewaspadaan" size 15 color "#c6d4b0"
                    text "[_hud_kw_i]" xalign 1.0 size 15 bold True color "#c6d4b0"
                bar value _hud_kw range 100 xfill True ysize 8


# ======================================================================
# JALUR A — PERGI BERSAMA PAMAN
# ======================================================================

label with_uncle:
    $ chapter_2_route = "with_uncle"
    show screen stat_hud
    sumarno "Maaf! Aku harus memastikan Ibu dan Adik selamat sampai posko. Pertahankan kota tercinta kita!"
    pasukan_laskar "Baiklah, No. Kamu tak perlu khawatir. Segera pergi ke posko evakuasi."
    paman "Ayo, No! Kita tidak punya banyak waktu."
    sumarno "Iya, Paman! Ibu, mari kubantu bawakan barangnya."
    ibu "Makasih ya, No."
    "Ibu mencium kening Sumarno, mengekspresikan cintanya kepada sang anak."

    jump evacuation_route


label evacuation_route:
    # --- Scene 01A-1 EXT. Jalan Setapak Menuju Lereng Gunung Slamet - Malam ---
    scene bg jalan_setapak_obor with fade
    "Jalan setapak itu dipenuhi warga yang berduyun-duyun naik ke lereng. Obor-obor kecil bergoyang di tangan mereka, bayi menangis, dan roda gerobak berderit di atas tanah berbatu. Tidak ada yang berbicara keras. Semua orang hanya melangkah, terus melangkah."
    "Sumarno berjalan paling belakang, memanggul dua buntelan besar di punggungnya. Ibu menggandeng Adik di depannya, sementara Paman memimpin rombongan kecil mereka."

    # --- Misi Gameplay A1: Beban dan Keseimbangan ---
    $ _b3_a1_oleng = 0
    $ bekal_terbawa = 2
    $ warga_dibantu = 0
    $ _b3_a1_seg = 1

    while _b3_a1_seg <= 3:
        $ _b3_a1_helped_seg = False
        $ _b3_a1_seg_elapsed = 0.0

        # Pertemuan warga sebelum Segmen 2 dan Segmen 3
        if _b3_a1_seg == 2:
            "Di tepi jalan setapak, seorang nenek terduduk lemah di atas batu."
            nenek "Nak... kakiku tidak kuat lagi."
            menu:
                "Bantu memapah Nenek (letakkan 1 buntelan, drift +25%%)":
                    $ _b3_a1_helped_seg = True
                    $ warga_dibantu += 1
                    if bekal_terbawa > 0:
                        $ bekal_terbawa -= 1
                    $ ikatan_keluarga += 0.25
                    $ renpy.notify("Ikatan Keluarga+ (Membantu warga)")
                    paman "(Mendengus, tapi tidak melarang) Bantu, tapi jangan sampai kamu sendiri yang ambruk."
                    ibu "(Pelan, tersenyum) Ibu bangga sama kamu, No."
                "Lanjut melangkah":
                    "Ibu menoleh sebentar tanpa bicara, lalu kembali melangkah."

        elif _b3_a1_seg == 3:
            "Di tanjakan berbatu, seorang ibu muda berhenti sambil menggendong bayinya."
            ibu_muda "Nak, bisa bantu kami sampai posko? Bayiku demam."
            menu:
                "Bantu memapah Ibu Muda (letakkan 1 buntelan, drift +25%%)":
                    $ _b3_a1_helped_seg = True
                    $ warga_dibantu += 1
                    if bekal_terbawa > 0:
                        $ bekal_terbawa -= 1
                    $ ikatan_keluarga += 0.25
                    $ renpy.notify("Ikatan Keluarga+ (Membantu warga)")
                    paman "(Mendengus, tapi tidak melarang) Bantu, tapi jangan sampai kamu sendiri yang ambruk."
                    ibu "(Pelan, tersenyum) Ibu bangga sama kamu, No."
                "Lanjut melangkah":
                    "Ibu menoleh sebentar tanpa bicara, lalu kembali melangkah."

        $ _a1_seg_done = False
        while not _a1_seg_done:
            $ _a1_state = BebanKeseimbanganState(_b3_a1_seg, _b3_a1_oleng, bekal_terbawa, _b3_a1_helped_seg, _b3_a1_seg_elapsed)
            call screen bab3_a1_keseimbangan(_a1_state)
            $ _a1_seg_elapsed = _a1_state.elapsed

            if _return == "segment_done":
                $ _a1_seg_done = True
            elif _return == "oleng":
                $ _b3_a1_oleng += 1
                if _b3_a1_oleng == 1:
                    ibu "Hati-hati, No!"
                    paman "(Tanpa menoleh) Jaga langkahmu. Tanah ini tidak mengenal kasihan."
                    $ renpy.notify("Peringatan 1/2")
                elif _b3_a1_oleng == 2:
                    paman "(Menoleh) Dua kali, No. Kalau buntelan itu jatuh, ibumu yang kehilangan selimut."
                    $ renpy.notify("Peringatan 2/2 — Satu oleng lagi berarti satu buntelan jatuh.")
                elif _b3_a1_oleng == 3:
                    if bekal_terbawa > 0:
                        $ bekal_terbawa -= 1
                    "Salah satu buntelan terlepas dari bahu dan menggelinding ke lereng gelap."
                    adik "Kak, bungkusnya lari!"
                    sumarno "(Batin) Maaf, Bu..."
                    ibu "Sudah, No. Biarkan. Yang penting kamu masih di sini."
                    $ _a1_seg_done = True

        $ _b3_a1_seg += 1

    # Evaluasi hasil A1
    if _b3_a1_oleng == 0:
        $ a1_hasil = "sempurna"
        $ ikatan_keluarga += 1
        $ renpy.notify("Ikatan Keluarga++ (Beban dan Keseimbangan sempurna)")
        paman "(Sekilas menoleh) Punggungmu lumayan juga, No."
    elif _b3_a1_oleng <= 2:
        $ a1_hasil = "cukup"
        $ ikatan_keluarga += 0.5
        $ renpy.notify("Ikatan Keluarga+ (Beban dan Keseimbangan)")
    else:
        $ a1_hasil = "gagal"

    "Adik berhenti melangkah. Ia menoleh ke belakang, ke arah langit di atas kota yang mulai berwarna jingga kemerahan."
    adik "Kak, kenapa langitnya merah? Kan ini belum pagi."
    "Sumarno terdiam sejenak. Ia berjongkok, lalu merapikan kerudung kecil Adik yang miring."

    # --- Misi Gameplay A2: Alihkan Perhatian ---
    $ _a2_state = AlihkanPerhatianState()
    call screen bab3_a2_alihkan(_a2_state)
    $ _a2_score = _return

    if _a2_score >= 70:
        $ a2_hasil = "tenang"
        $ ikatan_keluarga += 1
        $ renpy.notify("Ikatan Keluarga++ (Adik tetap tenang)")
    elif _a2_score >= 40:
        $ a2_hasil = "cukup"
        $ ikatan_keluarga += 0.5
        $ renpy.notify("Ikatan Keluarga+ (Alihkan Perhatian)")
    else:
        $ a2_hasil = "cemas"

    sumarno "Itu... lampion besar, Dik. Orang-orang di kota lagi bikin lampion besar buat menyambut kita pulang nanti."

    if a2_hasil == "tenang":
        adik "(Usil) Bohong. Lampion kok bunyinya DUAR?"
        adik "(Menahan senyum, menggenggam tangan Sumarno) Tapi nggak apa-apa. Aku ikut Kakak aja."
    elif a2_hasil == "cukup":
        adik "Bohong. Lampion kok bunyinya DUAR?"
    else:
        adik "(Suaranya bergetar, matanya basah) Bohong... Lampion tidak bunyi DUAR, Kak."
        "Ibu menggendong Adik. Langkah rombongan melambat dan Paman menoleh dengan wajah tegang."
        paman "Jangan sampai ada yang tertinggal. Cepat sedikit."
        sumarno "(Batin) Seharusnya aku bisa menenangkannya."

    "Dari kejauhan terdengar dentuman pelan yang bergema di antara bukit. Ibu mengeratkan genggamannya pada tangan Adik, lalu menarik tangan kecil itu agar kembali berjalan."
    ibu "Sudah, Dik. Jangan menoleh terus. Lihat jalan di depan, nanti kamu jatuh."
    "Sumarno kembali berdiri dan mengejar langkah Paman di depan. Matanya masih tertuju pada cahaya di kejauhan."
    sumarno "Paman... apa betul kota kita dibakar oleh kita sendiri?"
    "Paman tidak menoleh. Langkahnya tetap mantap, tapi suaranya terdengar berat."
    paman "Betul, No. Kolonel Gatot yang memberi perintah. Lebih baik kota kita jadi abu di tangan sendiri daripada jadi benteng untuk Belanda."
    sumarno "Tapi itu rumah kita, Paman. Alun-alun, stasiun, pasar... semuanya."
    paman "(Berhenti sebentar, menatap Sumarno) Rumah itu bisa dibangun lagi, No. Tapi kalau ibu dan adikmu yang hilang, tidak ada yang bisa membangunnya kembali. Itu sebabnya Paman minta kamu ikut Paman."
    "Sumarno menunduk. Di dadanya ada rasa lega, tapi juga rasa bersalah yang menyesakkan. Teman-temannya mungkin sedang berada di tengah api itu sekarang."
    "Tiba-tiba Adik berhenti lagi. Tangan kecilnya merogoh saku baju dan mengeluarkan sebuah cangkang keong."
    adik "Kak, aku cuma bawa satu. Yang lain ketinggalan di rumah. Nanti kereta apinya jadi pendek."
    sumarno "(Tersenyum tipis, matanya berkaca-kaca) Nanti Kakak buatkan lagi yang lebih panjang. Sama layangan juga, Kakak janji."
    "Adik mengangguk puas dan menggenggam cangkang keong itu erat-erat. Rombongan kecil itu kembali melangkah menembus gelap."

    # --- Scene 01A-2 EXT. Posko Evakuasi, Lereng Gunung Slamet - Menjelang Subuh ---
    scene bg baseh_tenda_subuh with fade
    "Posko evakuasi berupa deretan tenda terpal dan balai bambu darurat. Beberapa ibu sedang mengaduk bubur di dapur umum, sementara para pengungsi duduk berkelompok dengan tatapan kosong. Kabut tipis mulai turun dari puncak gunung."
    "Ibu menidurkan Adik di atas tikar, berselimutkan jarik. Paman mengambil tiga gelas teh hangat dari dapur umum dan membagikannya."
    ibu "Minum dulu, No. Kamu dari tadi memanggul beban tidak berhenti."
    sumarno "Iya, Bu. Sebentar. Marno mau lihat ke bawah dulu."
    "Sumarno berjalan ke tepi tebing kecil di belakang posko, tempat beberapa warga sudah berdiri menghadap ke arah kota. Paman menyusul dan berdiri di sampingnya."
    scene bg lereng_lautan_api with dissolve
    "Di bawah sana, Purwokerto terbentang seperti lautan api. Kobaran jingga menjilat langit, dan asap hitam menggulung naik ke arah bulan. Suara ledakan terdengar bersahutan, jauh dan teredam."
    "Seorang warga di dekat mereka terisak pelan. Yang lain hanya menutup mulut dengan tangan."
    sumarno "(Berbisik) Stasiun... alun-alun... Pak Guru dulu mengajar di sebelah sana..."
    "Paman menaruh tangannya di pundak Sumarno, tanpa berkata apa-apa untuk beberapa saat."
    paman "Kamu lihat baik-baik, No. Ingat malam ini. Suatu hari kota itu akan kembali ke tangan kita, tapi bukan dengan tangan yang diam saja."
    "Sumarno mengepalkan tangannya. Air matanya menetes, memantulkan cahaya api dari kejauhan."
    sumarno "(Pelan, nyaris tak terdengar) Aku akan kembali, Purwokerto."

    jump warga_melawan_penjajah_belanda


# ======================================================================
# JALUR B — PERGI BERSAMA PASUKAN LASKAR
# ======================================================================

label with_laskar:
    $ chapter_2_route = "with_laskar"
    show screen stat_hud
    scene bg jalan_desa_api with fade
    sumarno "Maafkan aku, Bu. Aku janji akan menyusul Ibu ke posko sebelum matahari terbit."
    ibu "Janji, ya, No? Ibu tunggu di posko. Jaga diri baik-baik."
    sumarno "Paman, aku titip Ibu dan Adik, ya. Tolong jaga mereka sampai aku kembali."
    paman "Baiklah, No. Tepati janjimu. Awas kalau matahari terbit kamu belum sampai posko, Paman sendiri yang akan turun dan memukulimu."
    sumarno "Tenang, Paman. Aku akan tepati janjiku."
    pasukan_laskar "Ayo, No! Biar kita tidak telat. Nanti dipukuli Pamanmu, loh!"
    sumarno "Paman, Ibu, Sumarno izin pamit!"

    # --- Scene 01B-1 EXT. Titik Kumpul Laskar, Belakang Pasar - Malam ---
    scene bg gudang_tua with fade
    "Di balik reruntuhan gudang tua belakang pasar, belasan pemuda laskar berkumpul mengitari peta kasar yang digambar di atas selembar karung. Lampu minyak kecil menjadi satu-satunya penerangan. Beberapa jerigen bensin berjajar di sudut, ditutupi kain basah."
    "Sumarno dan temannya melangkah masuk, napas keduanya masih terengah setelah berlari dari desa."
    pasukan_laskar "Komandan! Ini Sumarno, yang tadi saya ceritakan. Dia mau ikut."
    "Komandan Laskar menatap Sumarno dari ujung kepala sampai ujung kaki. Ia tidak tersenyum, tapi mengangguk singkat."
    komandan_laskar "Umurmu berapa, Nak?"
    sumarno "Sembilan belas, Komandan!"
    komandan_laskar "Cukup. Dengarkan baik-baik, kita tidak punya waktu panjang."
    "Komandan menunjuk tiga titik di atas peta."
    komandan_laskar "Tiga tempat. Stasiun Barat, Stasiun Timur, dan Gedung Pemerintahan di dekat alun-alun. Kalau tiga ini jatuh utuh ke tangan Belanda, mereka punya jalur kereta, markas, dan kantor sekaligus. Jadi malam ini ketiganya harus jadi abu."
    sumarno "(Menelan ludah) Siap, Komandan."
    komandan_laskar "Bensin dan peledak sederhana sudah disiapkan. Pastikan gedung kosong sebelum dibakar. Kita membakar bangunan, bukan menyakiti warga sendiri. Mengerti?"
    pasukan_laskar "Mengerti!"
    "Sumarno menerima satu jerigen kecil dan sebuah bungkusan kain dari tangan temannya. Tangannya sedikit gemetar, tapi pandangannya mantap."

    # --- Scene 01B-2 EXT. Stasiun Barat, Stasiun Timur, dan Alun-alun Kota - Malam ---
    scene bg stasiun_tiket with fade
    "Stasiun Barat terlihat sunyi. Rel-rel kosong membentang, dan lonceng stasiun tergantung diam tanpa suara. Dua laskar berjaga di ujung peron, sementara Sumarno dan temannya menyusup masuk lewat pintu samping."
    pasukan_laskar "Pastikan kosong dulu, No. Cek ruang tiket, aku cek gudang."

    # --- Misi Gameplay B1: Pastikan Kosong ---
    $ b1_penjaga_ditemukan = False
    $ _b3_b1_karcis_read = False
    $ _b1_state = PastikanKosongState()
    $ _b1_done = False

    while not _b1_done:
        call screen bab3_b1_pastikan_kosong(_b1_state)
        if _return == "found_guard":
            $ b1_penjaga_ditemukan = True
            "Seorang penjaga stasiun tua tertidur di kursi dengan topi menutupi wajah."
            sumarno "(Berbisik, mengguncang bahunya pelan) Pak... Pak, bangun. Stasiun mau dibakar."
            penjaga_stasiun "(Terbangun, terkejut) Dibakar? Jadi benar kabar itu..."
            sumarno "Lewat pintu samping, Pak. Jangan lewat jalan raya, Belanda sudah dekat."
            penjaga_stasiun "(Menepuk bahu Sumarno, suaranya parau) Nak, kalau memang harus abu, jadilah abu yang tidak sia-sia."
        elif _return == "done":
            $ _b1_done = True

    $ _b3_b1_karcis_read = _b1_state.karcis_clicked

    if b1_penjaga_ditemukan:
        $ semangat_juang += 0.5
        $ renpy.notify("Semangat Juang+ (Penjaga stasiun diselamatkan)")

    if not _b3_b1_karcis_read:
        "Sumarno menyusuri ruangan gelap itu dengan hati-hati. Di meja loket masih tergeletak karcis-karcis yang belum terpakai. Ia terdiam sebentar, teringat gerbong batubara yang ia susun bersama Adik."

    pasukan_laskar "(Berbisik dari kejauhan) Kosong, No! Siram sekarang!"

    # --- Misi Gameplay B2: Jejak Bensin ---
    $ _b2_state = JejakBensinState()
    call screen bab3_b2_jejak_bensin(_b2_state)
    $ b2_hasil = _return

    if b2_hasil == "sempurna":
        $ semangat_juang += 1
        $ renpy.notify("Semangat Juang++ (Jejak Bensin sempurna)")
        pasukan_laskar "(Berbisik) Rapi sekali, No. Seperti sudah biasa."
        sumarno "(Batin) Biasa? Ini kali pertama."
        scene bg stasiun_tiket_api with dissolve
        "Sumarno menarik napas dalam-dalam dan menuang bensin sepanjang lantai kayu. Temannya menyalakan korek. Api menjalar cepat, menjilat dinding, lalu naik ke atap seng."
    elif b2_hasil == "cukup":
        $ semangat_juang += 0.5
        $ renpy.notify("Semangat Juang+ (Jejak Bensin)")
        pasukan_laskar "(Berbisik) Cukup, No. Semoga api itu mau menurut."
        scene bg stasiun_tiket_api with dissolve
        "Sumarno menarik napas dalam-dalam dan menuang bensin sepanjang lantai kayu. Temannya menyalakan korek. Api menjalar cepat, menjilat dinding, lalu naik ke atap seng."
    else:
        pasukan_laskar "(Berbisik, tajam) Bensinnya habis, No! Nyalakan dari sini, lalu lari!"
        scene bg stasiun_tiket_api with dissolve
        "Sumarno menyalakan sisa jejak dari jarak dekat dan melompat keluar lewat pintu samping. Api hanya merambat setengah jalan."
        pasukan_laskar "Tidak habis terbakar. Biar yang lain menyelesaikan. Ayo!"

    if not b1_penjaga_ditemukan:
        "Sebuah batuk keras terdengar dari dalam kantor. Seorang penjaga stasiun tua berlari terhuyung menembus asap."
        penjaga_stasiun "(Terbatuk-batuk) Tolong! Aku di dalam!"
        "Sumarno menjatuhkan jerigen dan melompat masuk. Ia menyeret penjaga itu keluar lewat pintu samping, bajunya hangus di ujung lengan."
        pasukan_laskar "(Pucat) Aku kira sudah kosong... Aku tidak memeriksa kantornya, No."
        sumarno "(Batin, terengah) Hampir saja. Dan itu salahku juga."
        "Penjaga itu tidak berkata apa-apa. Ia hanya menatap Sumarno lama sebelum menghilang ke dalam gelap."

    "Mereka berlari keluar tanpa menoleh ke belakang."
    scene bg stasiun_terbakar with fade
    "Di Stasiun Timur, gerakan mereka semakin cepat dan semakin sunyi. Tidak ada kata yang terucap, hanya aba-aba tangan dan suara langkah di atas kerikil rel. Dalam waktu singkat, kobaran kedua menyala di kejauhan."
    scene bg gedung_pemerintahan with fade
    "Terakhir, mereka tiba di alun-alun. Gedung Pemerintahan berdiri megah di bawah sinar bulan. Di bawah pohon beringin, sisa-sisa bambu runcing buatan anak-anak masih tertancap rapi di tanah."
    sumarno "(Menatap bangunan itu) Anak-anak itu mengumpulkan bambu di sini kemarin..."
    pasukan_laskar "Makanya kita lakukan ini, No. Biar bambu-bambu itu nanti punya kota untuk dibela."
    "Sumarno mengangguk. Ia melangkah maju, menyiram bensin di tangga depan, lalu mundur ke belakang bersama pasukan lainnya."
    scene bg gedung_pemerintahan_api with vpunch
    "Sebuah ledakan sederhana mengguncang gedung. Api membubung tinggi ke langit malam, menerangi seluruh alun-alun."

    # --- Scene 01B-3 EXT. Jalan Keluar Kota - Menjelang Subuh ---
    scene bg jalan_desa_api with fade
    "Di belakang mereka, kota mulai bergemuruh. Atap-atap runtuh, dan kepulan asap tebal mengaburkan bintang-bintang. Wajah Sumarno dan temannya hitam oleh jelaga, napas mereka berat."
    "Langit di timur mulai memucat tipis."
    pasukan_laskar "No! Sudah hampir subuh! Kamu masih ingat janjimu ke ibumu?"
    sumarno "(Tersentak) Astaga... iya! Posko!"
    pasukan_laskar "Cepat naik ke lereng sekarang! Biar sisanya kami yang urus. Jangan sampai Pamanmu benar-benar turun gunung buat memukulimu!"
    sumarno "(Tertawa kecil di tengah napas yang tersengal) Terima kasih, Kawan. Hati-hati!"
    "Keduanya saling menepuk bahu. Sumarno berbalik dan berlari menaiki jalan setapak menuju lereng, sementara temannya menghilang kembali ke dalam asap."

    # --- Misi Gameplay B3: Lari Sebelum Subuh ---
    $ _b3_state = LariSubuhState()
    call screen bab3_b3_lari_subuh(_b3_state)
    $ b3_hasil = _return
    $ lari_tabrakan = _b3_state.collisions

    if b3_hasil == "sempurna":
        $ semangat_juang += 1
        $ renpy.notify("Semangat Juang++ (Lari Sebelum Subuh sempurna)")
        sumarno "(Batin, terengah) Janji, Bu. Marno sampai sebelum matahari."
    elif b3_hasil == "cukup":
        $ semangat_juang += 0.5
        $ renpy.notify("Semangat Juang+ (Tiba sebelum fajar)")
    else:
        sumarno "(Batin, terengah) Terlambat... Paman pasti marah."

    # --- Scene 01B-4 EXT. Posko Evakuasi, Lereng Gunung Slamet - Subuh ---
    scene bg baseh_tenda_subuh with fade
    if b3_hasil == "terlambat":
        "Sumarno tiba di posko dengan baju kotor dan napas tersengal. Langit sudah terang oranye keemasan. Dari kejauhan, ia melihat Ibu sedang duduk di depan tenda sambil memeluk Adik yang tertidur."
        sumarno "Bu!"
        "Ibu mendongak. Wajahnya yang sembap seketika berubah lega. Ia berdiri dan langsung memeluk Sumarno erat-erat."
        ibu "Alhamdulillah... Ibu hampir saja minta Paman menyusulmu, No."
        sumarno "Maaf, Bu. Marno terlambat."
        "Paman muncul dari balik tenda. Kali ini wajah garangnya tidak dibuat-buat."
        paman "Matahari sudah terbit, No. Paman bilang apa semalam?"
        sumarno "(Menunduk) Maaf, Paman..."
        "Ibu menahan senyum di sela matanya yang masih sembap."
        ibu "Sudah, Mas. Yang penting dia pulang."
        paman "(Mendengus, lalu mengacak rambut Sumarno) Kali ini Paman maafkan. Lain kali Paman benar-benar turun gunung."
        sumarno "(Tersenyum lelah) Terima kasih, Paman."
    else:
        "Sumarno tiba di posko dengan baju kotor dan napas tersengal. Langit mulai berwarna biru keabuan. Dari kejauhan, ia melihat Ibu sedang duduk di depan tenda sambil memeluk Adik yang tertidur."
        sumarno "Bu!"
        "Ibu mendongak. Wajahnya yang sembap seketika berubah lega. Ia berdiri dan langsung memeluk Sumarno erat-erat."
        ibu "Alhamdulillah... Ibu kira kamu tidak jadi datang, No."
        sumarno "Marno janji, kan Bu. Maaf Marno terlambat."
        "Paman muncul dari balik tenda dengan wajah garang yang dibuat-buat, kedua tangannya bertolak pinggang."
        paman "Matahari belum terbit. Hari ini kamu selamat dari Paman, No."
        sumarno "(Tersenyum lelah) Terima kasih, Paman."

    "Adik terbangun dan mengucek matanya. Begitu melihat Sumarno, ia langsung menghambur memeluk kaki kakaknya."
    adik "Kakak! Kakak bau asap!"
    "Belum sempat Sumarno menjawab, terdengar ledakan besar dari arah kota. Tanah di bawah kaki mereka bergetar pelan. Semua orang di posko serentak menoleh."
    scene bg lereng_lautan_api with dissolve
    "Sumarno berjalan ke tepi tebing tempat warga lain sudah berdiri. Dari atas sana, Purwokerto terlihat seperti lautan api, kobaran jingga yang membara dari ujung ke ujung kota."
    "Sumarno terdiam. Tangannya yang masih berbau bensin mengepal pelan di sisi tubuhnya. Api itu adalah api yang ia nyalakan dengan tangannya sendiri."
    sumarno "(Berbisik) Purwokerto..."
    "Ibu berdiri di sampingnya dan menggenggam tangannya tanpa berkata apa-apa. Di kejauhan, asap hitam naik menutupi bulan yang perlahan memudar bersama datangnya fajar."

    jump warga_melawan_penjajah_belanda
