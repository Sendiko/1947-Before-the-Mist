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

## Tampilan memakai kit aset di game/images/minigame/bab3/ (lihat src/images/minigame_bab3.rpy).
## Logika permainan ada di kelas state di atas; screen hanya menggambar dan meneruskan input.

screen bab3_a1_keseimbangan(state):
    modal True

    key "K_SPACE" action NullAction()
    key "K_LEFT" action NullAction()
    key "K_RIGHT" action NullAction()
    key "K_a" action NullAction()
    key "K_d" action NullAction()
    timer 0.04 repeat True action Function(b3_a1_tick, state, 0.04)

    $ _keys = _b3_pg.key.get_pressed()
    $ _kiri = bool(_keys[_b3_pg.K_LEFT] or _keys[_b3_pg.K_a])
    $ _kanan = bool(_keys[_b3_pg.K_RIGHT] or _keys[_b3_pg.K_d])
    $ _aman = BAB3_CFG["a1_safe_min"] <= state.marker <= BAB3_CFG["a1_safe_max"]

    # Posisi Sumarno di jalan menanjak mengikuti kemajuan segmen
    $ _prog = min(1.0, state.elapsed / state.duration)
    $ _x = int(260 + _prog * 1400)
    $ _i = min(len(bab3_a1_tanah_y) - 2, _x // 120)
    $ _y = int(bab3_a1_tanah_y[_i] + (bab3_a1_tanah_y[_i + 1] - bab3_a1_tanah_y[_i]) * ((_x - _i * 120) / 120.0))

    add "a1_jalan_samping"

    fixed:
        xysize (360, 420)
        at b3_miring(_x, _y + 8, (state.marker - 0.5) * 36)
        add "a1_sumarno_badan"
        if state.bekal_count >= 1:
            add "a1_sumarno_buntelan_kanan"
        if state.bekal_count >= 2:
            add "a1_sumarno_buntelan_kiri"

    # Bekal yang masih terbawa
    hbox:
        pos (40, 40)
        spacing 8
        add ("a1_buntelan_makanan" if state.bekal_count >= 1 else "a1_buntelan_makanan_hilang")
        add ("a1_buntelan_pakaian" if state.bekal_count >= 2 else "a1_buntelan_pakaian_hilang")

    vbox:
        xalign 0.5
        ypos 36
        spacing 14

        frame:
            style "b3_panel"
            xalign 0.5
            hbox:
                spacing 48
                vbox:
                    text "JALAN SETAPAK  ·  SEGMEN [state.segment]/3" style "b3_label"
                    text "Beban dan Keseimbangan" style "b3_judul"
                vbox:
                    yalign 0.5
                    text "OLENG" style "b3_label"
                    text "[state.oleng_count] / 2" style "b3_judul" size 32 color (gui.menu_hover_color if state.oleng_count >= 2 else gui.menu_ink_color)

        fixed:
            xalign 0.5
            xysize (900, 100)
            add "a1_bar_keseimbangan" yalign 0.5
            if _aman:
                add "a1_marker" xpos int(state.marker * 900) xanchor 0.5 yalign 0.5
            else:
                add "a1_marker" xpos int(state.marker * 900) xanchor 0.5 yalign 0.5 at b3_denyut

        if not _aman:
            text "Oleng! Kembalikan jarum ke tengah." style "b3_info" xalign 0.5 color "#ff9a7a"
        elif state.helped:
            text "Memapah warga: langkah lebih berat (+25% goyangan)" style "b3_info" xalign 0.5

    hbox:
        xalign 0.5
        yalign 0.97
        spacing 18
        imagebutton:
            idle ("tombol_kiri_tekan" if _kiri else "tombol_kiri")
            hover "tombol_kiri_tekan"
            action Function(b3_a1_nudge, state, -1)
        frame:
            style "b3_panel"
            yalign 0.5
            text "Tahan A / D (atau panah kiri / kanan) supaya pikulan tetap seimbang" style "b3_isi"
        imagebutton:
            idle ("tombol_kanan_tekan" if _kanan else "tombol_kanan")
            hover "tombol_kanan_tekan"
            action Function(b3_a1_nudge, state, 1)


screen bab3_a2_alihkan(state):
    modal True

    key "K_SPACE" action NullAction()
    timer 0.05 repeat True action Function(b3_a2_tick, state, 0.05)

    $ _m = int(round(state.meter))
    $ _sisa = max(0, int(state.duration - state.elapsed))

    add "a2_adegan"

    # Adik menoleh ke langit merah: layar sedikit memerah
    if state.looking_at_sky:
        add Solid("#a0281424")

    # Burung di dahan mangga (kiri atas)
    if state.bird_visible:
        imagebutton:
            pos (330, 190)
            anchor (0.5, 0.5)
            idle ("a2_burung_1" if int(state.elapsed * 3) % 2 == 0 else "a2_burung_2")
            hover "a2_burung_2"
            action Function(b3_a2_bird, state)

    # Siulan sebelum dentuman, lalu kilatan saat dentuman
    if state.blast_warning:
        add "a2_siulan" pos (1560, 330) anchor (0.5, 0.5) at b3_denyut
    if state.status_msg.startswith("DUAR") and state.status_timer > 1.7:
        add "efek_kilatan"

    frame:
        style "b3_panel"
        pos (40, 36)
        vbox:
            spacing 6
            text "ALIHKAN PERHATIAN  ·  SISA [_sisa] DTK" style "b3_label"
            hbox:
                spacing 16
                add ("a2_adik_tenang" if _m >= 40 else "a2_adik_takut") yalign 0.5
                vbox:
                    yalign 0.5
                    spacing 6
                    text "Ketenangan Adik  [_m]/100" style "b3_isi"
                    bar value state.meter range 100.0 style "b3_bar" xsize 400

    # Keadaan Adik dan pesan terakhir
    vbox:
        xalign 0.5
        yalign 0.72
        spacing 6
        if state.blast_warning:
            text "Siulan meriam! Tahan SPASI untuk menutup telinga Adik!" style "b3_info" xalign 0.5 size 34 color "#ff9a7a"
        elif state.looking_at_sky:
            text "Adik menoleh ke langit merah..." style "b3_info" xalign 0.5 color "#ffc4a8"
        text "[state.status_msg]" style "b3_info" xalign 0.5 size 24

    $ _hc = int(state.hand_cooldown) + 1
    hbox:
        xalign 0.5
        yalign 0.97
        spacing 40

        vbox:
            spacing 6
            if state.bird_visible:
                imagebutton:
                    xalign 0.5
                    idle "a2_aksi_burung"
                    hover Transform("a2_aksi_burung", matrixcolor=BrightnessMatrix(0.15))
                    action Function(b3_a2_bird, state)
            else:
                add "a2_aksi_burung_cooldown" xalign 0.5
            text ("Tunjuk burung" if state.bird_visible else "Tunggu burung") style "b3_info" size 22 xalign 0.5

        vbox:
            spacing 6
            if state.hand_cooldown <= 0.0:
                imagebutton:
                    xalign 0.5
                    idle "a2_aksi_tangan"
                    hover Transform("a2_aksi_tangan", matrixcolor=BrightnessMatrix(0.15))
                    action Function(b3_a2_hand, state)
                text "Genggam tangan" style "b3_info" size 22 xalign 0.5
            else:
                add "a2_aksi_tangan_cooldown" xalign 0.5
                text "Genggam ([_hc] dtk)" style "b3_info" size 22 xalign 0.5

        vbox:
            spacing 6
            if state.covering_ears or state.blast_warning:
                add "a2_aksi_telinga" xalign 0.5
            else:
                add "a2_aksi_telinga_cooldown" xalign 0.5
            text ("Menutup telinga" if state.covering_ears else "Tahan SPASI") style "b3_info" size 22 xalign 0.5


screen bab3_b1_pastikan_kosong(state):
    modal True

    timer 0.05 repeat True action Function(b3_b1_tick, state, 0.05)

    $ _mx, _my = renpy.get_mouse_pos()
    $ _cnt = state.checked_count()
    $ _panel = state.karcis_msg or state.confirm_early

    add "b1_denah_stasiun"
    if not state.rooms["kantor"]["checked"]:
        add "b1_sandal" pos (1490, 640) anchor (0.5, 0.5)

    # Ruangan yang bisa diklik
    for _rid, _nama in bab3_b1_ruang:
        $ _x1, _y1, _x2, _y2 = bab3_denah["ruangan"][_nama]
        button:
            pos (_x1, _y1)
            xysize (_x2 - _x1, _y2 - _y1)
            background None
            hover_background Solid("#e9c27a26")
            sensitive (not _panel)
            action Function(b3_b1_check, state, _rid)

    # Gelap stasiun, hanya lingkaran lampu minyak yang mengikuti kursor
    add "b1_cahaya_lampu" pos (_mx - 1920, _my - 1080)

    if not state.rooms["kantor"]["checked"]:
        add "b1_cahaya_pintu" pos (1490, 560) anchor (0.5, 0.5) at b3_denyut

    for _rid, _nama in bab3_b1_ruang:
        $ _x1, _y1, _x2, _y2 = bab3_denah["ruangan"][_nama]
        $ _cx = (_x1 + _x2) // 2
        $ _cy = (_y1 + _y2) // 2
        if state.rooms[_rid]["checked"]:
            add "b1_cek" pos (_cx, _cy) anchor (0.5, 0.5)
        elif state.checking_room == _rid:
            vbox:
                pos (_cx, _cy)
                anchor (0.5, 0.5)
                spacing 6
                text "Memeriksa..." style "b3_info" size 22 xalign 0.5
                bar value state.check_progress range BAB3_CFG["b1_check_duration"] style "b3_bar" xsize 220
        elif _rid == "gudang":
            text "Temanmu memeriksa..." style "b3_info" size 20 pos (_cx, _cy) anchor (0.5, 0.5)

    if state.rooms["ruang_tiket"]["checked"] and not state.karcis_clicked:
        imagebutton:
            pos bab3_denah["titik_kunci"]["meja_loket"]
            anchor (0.5, 0.5)
            idle "b1_karcis"
            hover Transform("b1_karcis", matrixcolor=BrightnessMatrix(0.2))
            action Function(b3_b1_karcis, state)

    # Panel bawah
    frame:
        style "b3_panel"
        xalign 0.5
        yalign 1.0
        yoffset -6
        xsize 1500
        hbox:
            spacing 30
            vbox:
                yalign 0.5
                text "STASIUN BARAT  ·  DIPERIKSA [_cnt]/5" style "b3_label"
                text "Pastikan Kosong" style "b3_judul" size 32
            text "[state.status_msg]" style "b3_isi" yalign 0.5 xsize 820
            button:
                style "b3_tombol"
                yalign 0.5
                sensitive (_cnt >= 3 and state.checking_room is None and not _panel)
                action Function(b3_b1_pour, state)
                text ("Siram Sekarang" if _cnt >= 3 else "Siram (min. 3)") style "b3_tombol_text"

    if state.karcis_msg and not state.confirm_early:
        frame:
            style "b3_panel"
            xalign 0.5
            yalign 0.42
            xsize 980
            vbox:
                spacing 14
                hbox:
                    spacing 20
                    add "b1_karcis" yalign 0.5
                    text "Di meja loket masih tergeletak karcis-karcis yang belum terpakai. Sumarno terdiam sebentar, teringat gerbong batubara yang ia susun bersama Adik." style "b3_isi" yalign 0.5 xsize 800
                button:
                    style "b3_tombol"
                    xalign 0.5
                    action SetField(state, "karcis_msg", False)
                    text "Lanjut" style "b3_tombol_text"

    if state.confirm_early:
        frame:
            style "b3_panel"
            xalign 0.5
            yalign 0.42
            vbox:
                spacing 14
                text "Pasukan Laskar: \"Sudah semua dicek, No?\"" style "b3_isi" size 32 xalign 0.5
                hbox:
                    xalign 0.5
                    spacing 24
                    button:
                        style "b3_tombol"
                        action Function(b3_b1_cancel_early, state)
                        text "Periksa lagi" style "b3_tombol_text"
                    button:
                        style "b3_tombol"
                        action Return("done")
                        text "Sudah" style "b3_tombol_text"


screen bab3_b2_jejak_bensin(state):
    modal True

    timer 0.15 repeat True action Function(renpy.restart_interaction)

    $ _x0, _y0, _w, _h = bab3_b2_petak
    $ _api = "b2_api_%d" % (1 + int(renpy.get_game_runtime() * 6) % 3)
    $ _kunci = "b2_titik_kunci_%d" % (1 + int(renpy.get_game_runtime() * 2) % 2)
    $ _fuel = int(round(state.fuel))
    $ _nk = len(state.touched_keys)

    add "b1_denah_stasiun"
    add Solid("#0000005a")

    # Petak lantai
    for r in range(state.rows):
        for c in range(state.cols):
            $ _pos = (c, r)
            $ _px = _x0 + c * _w
            $ _py = _y0 + r * _h
            if _pos in state.obstacles:
                frame:
                    pos (_px + 4, _py + 4)
                    xysize (_w - 8, _h - 8)
                    background Solid("#120f0dd8")
                    text "TERHALANG" style "b3_label" color "#6d655c" xalign 0.5 yalign 0.5
            else:
                $ can_go = state.can_step(c, r)
                button:
                    pos (_px + 4, _py + 4)
                    xysize (_w - 8, _h - 8)
                    background (Solid("#e9c27a1c") if can_go else None)
                    hover_background (Solid("#e9c27a55") if can_go else None)
                    hovered Function(b3_b2_hover, state, c, r)
                    action Function(b3_b2_click, state, c, r)

    # Jejak bensin: stempel di sepanjang garis antarpetak
    for _k in range(len(state.trail) - 1):
        $ _a = state.trail[_k]
        $ _b = state.trail[_k + 1]
        for _s in range(6):
            $ _f = _s / 6.0
            add "b2_jejak_bensin" pos (int(_x0 + (_a[0] + 0.5 + (_b[0] - _a[0]) * _f) * _w), int(_y0 + (_a[1] + 0.5 + (_b[1] - _a[1]) * _f) * _h)) anchor (0.5, 0.5)

    # Penanda awal, titik kunci, pintu
    add "b2_sudut_barat" pos (_x0 + int((state.start[0] + 0.5) * _w), _y0 + int((state.start[1] + 0.5) * _h)) anchor (0.5, 0.5)
    add "b2_pintu_samping" pos (_x0 + int((state.exit_pos[0] + 0.5) * _w), _y0 + int((state.exit_pos[1] + 0.5) * _h)) anchor (0.5, 0.5)
    for _kp, _nama in state.keypoints.items():
        $ _kx = _x0 + int((_kp[0] + 0.5) * _w)
        $ _ky = _y0 + int((_kp[1] + 0.5) * _h)
        if _kp in state.touched_keys:
            add _api pos (_kx, _ky) anchor (0.5, 0.75)
        else:
            add _kunci pos (_kx, _ky) anchor (0.5, 0.5)
        text _nama style "b3_info" size 20 pos (_kx, _ky + 50) xanchor 0.5

    # Ujung jejak
    $ _hd = state.trail[-1]
    add "b2_ikon_jeriken" pos (_x0 + int((_hd[0] + 0.5) * _w), _y0 + int((_hd[1] + 0.5) * _h)) anchor (0.5, 0.5) zoom 0.6

    # Panel bawah
    frame:
        style "b3_panel"
        xalign 0.5
        yalign 1.0
        yoffset -6
        xsize 1500
        hbox:
            spacing 26
            vbox:
                yalign 0.5
                text "LANTAI STASIUN BARAT  ·  TITIK KUNCI [_nk]/3" style "b3_label"
                text "Jejak Bensin" style "b3_judul" size 32
            add "b2_ikon_jeriken" yalign 0.5 zoom 0.7
            vbox:
                yalign 0.5
                spacing 6
                text "Bensin [_fuel]%" style "b3_isi" color (gui.menu_ink_color if _fuel >= 10 else gui.menu_hover_color)
                bar value state.fuel range 100.0 style "b3_bar" xsize 260
            text "[state.status_msg]" style "b3_isi" size 22 yalign 0.5 xsize 640

    if not state.has_valid_moves():
        frame:
            style "b3_panel"
            xalign 0.5
            yalign 0.42
            vbox:
                spacing 14
                text "Jalan buntu! Jejak tidak bisa diteruskan." style "b3_isi" size 32 xalign 0.5 color gui.menu_hover_color
                hbox:
                    xalign 0.5
                    spacing 24
                    button:
                        style "b3_tombol"
                        action Function(b3_b2_reset, state)
                        text "Ulangi Jejak" style "b3_tombol_text"
                    button:
                        style "b3_tombol"
                        action Return("gagal")
                        text "Nyalakan di Sini" style "b3_tombol_text"


screen bab3_b3_lari_subuh(state):
    modal True

    key "K_SPACE" action Function(b3_b3_tap, state)
    key "K_LEFT" action Function(b3_b3_lane, state, -1)
    key "K_RIGHT" action Function(b3_b3_lane, state, 1)
    key "K_a" action Function(b3_b3_lane, state, -1)
    key "K_d" action Function(b3_b3_lane, state, 1)
    timer 0.04 repeat True action Function(b3_b3_tick, state, 0.04)

    $ _keys = _b3_pg.key.get_pressed()
    $ _spasi = bool(_keys[_b3_pg.K_SPACE])
    $ _fajar = min(1.0, state.elapsed / state.dawn_duration)
    $ _sisa = max(0, int(state.dawn_duration - state.elapsed))
    $ _goyah = state.stagger_timer > 0.0

    # Langit malam berangsur menjadi fajar (timer visual)
    add "b3_langit_malam"
    add "b3_langit_fajar" alpha _fajar
    add "b3_jalan"

    # Puing jatuh: bayangan peringatan di lajur, puing turun dari atas
    if state.debris_lane is not None:
        $ _t = max(0.0, min(1.0, 1.0 - state.debris_warn_timer / BAB3_CFG["b3_debris_warn"]))
        $ _dx = bab3_b3_lajur_x[state.debris_lane]
        add "b3_bayangan" pos (_dx, 1000) anchor (0.5, 0.5) zoom (0.6 + 0.6 * _t)
        add bab3_b3_puing[state.debris_lane] pos (_dx, int(-160 + 1120 * _t)) anchor (0.5, 1.0)

    # Sumarno berlari (frame berganti mengikuti jarak tempuh)
    $ _frame = "b3_sumarno_lari_%d" % (1 + int(state.distance * 1.5) % 2)
    add _frame pos (bab3_b3_lajur_x[state.lane], 1090) anchor (0.5, 1.0) rotate (8 if _goyah else 0) alpha (0.6 if _goyah else 1.0)

    # Jarak ke posko
    vbox:
        xalign 0.5
        ypos 30
        spacing 10
        frame:
            style "b3_panel"
            xalign 0.5
            hbox:
                spacing 40
                vbox:
                    text "LERENG GUNUNG SLAMET" style "b3_label"
                    text "Lari Sebelum Subuh" style "b3_judul"
                vbox:
                    yalign 0.5
                    text "FAJAR" style "b3_label"
                    text "[_sisa] dtk" style "b3_judul" size 32
                vbox:
                    yalign 0.5
                    text "TABRAKAN" style "b3_label"
                    text "[state.collisions]" style "b3_judul" size 32
        fixed:
            xalign 0.5
            xysize (1040, 90)
            add Solid("#f3ead8b0") xysize (960, 6) pos (20, 45) yanchor 0.5
            add "b3_ikon_posko" pos (1000, 45) anchor (0.5, 0.5)
            add "b3_ikon_pelari" pos (20 + int(960 * state.distance / state.target_dist), 45) anchor (0.5, 0.5)

    if state.thought_msg:
        text "Sumarno (batin): \"[state.thought_msg]\"" style "b3_info" xalign 0.5 yalign 0.42 size 32 color "#ffc4a8"

    hbox:
        xalign 0.97
        yalign 0.97
        spacing 14
        imagebutton:
            idle "tombol_kiri"
            hover "tombol_kiri_tekan"
            action Function(b3_b3_lane, state, -1)
        imagebutton:
            yalign 0.5
            idle ("tombol_spasi_tekan" if _spasi else "tombol_spasi")
            hover "tombol_spasi_tekan"
            action Function(b3_b3_tap, state)
        imagebutton:
            idle "tombol_kanan"
            hover "tombol_kanan_tekan"
            action Function(b3_b3_lane, state, 1)
    text "Ketuk SPASI untuk berlari\nA / D (atau panah) untuk pindah lajur" style "b3_info" size 22 xalign 0.97 yalign 0.85 text_align 1.0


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
    ibu merona "Makasih ya, No."
    "Ibu mencium kening Sumarno, mengekspresikan cintanya kepada sang anak."

    jump evacuation_route


label evacuation_route:
    call kartu_layar("kartu bab3")
    $ kostum_sumarno = "memikul"

    # --- Scene 01A-1 EXT. Jalan Setapak Menuju Lereng Gunung Slamet - Malam ---
    scene bg jalan_setapak_obor with fade
    show figuran kerumunan_pengungsi at figuran_api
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

    scene cg pengungsi_obor with dissolve
    "Adik berhenti melangkah. Ia menoleh ke belakang, ke arah langit di atas kota yang mulai berwarna jingga kemerahan."
    adik "Kak, kenapa langitnya merah? Kan ini belum pagi."
    "Sumarno terdiam sejenak. Ia berjongkok, lalu merapikan kerudung kecil Adik yang miring."

    scene bg jalan_setapak_obor with dissolve
    show figuran kerumunan_pengungsi at figuran_api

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
        adik sedih "(Suaranya bergetar, matanya basah) Bohong... Lampion tidak bunyi DUAR, Kak."
        "Ibu menggendong Adik. Langkah rombongan melambat dan Paman menoleh dengan wajah tegang."
        paman tegang "Jangan sampai ada yang tertinggal. Cepat sedikit."
        sumarno muram "(Batin) Seharusnya aku bisa menenangkannya."

    "Dari kejauhan terdengar dentuman pelan yang bergema di antara bukit. Ibu mengeratkan genggamannya pada tangan Adik, lalu menarik tangan kecil itu agar kembali berjalan."
    ibu "Sudah, Dik. Jangan menoleh terus. Lihat jalan di depan, nanti kamu jatuh."
    "Sumarno kembali berdiri dan mengejar langkah Paman di depan. Matanya masih tertuju pada cahaya di kejauhan."
    sumarno muram "Paman... apa betul kota kita dibakar oleh kita sendiri?"
    "Paman tidak menoleh. Langkahnya tetap mantap, tapi suaranya terdengar berat."
    paman "Betul, No. Kolonel Gatot yang memberi perintah. Lebih baik kota kita jadi abu di tangan sendiri daripada jadi benteng untuk Belanda."
    sumarno sedih "Tapi itu rumah kita, Paman. Alun-alun, stasiun, pasar... semuanya."
    paman "(Berhenti sebentar, menatap Sumarno) Rumah itu bisa dibangun lagi, No. Tapi kalau ibu dan adikmu yang hilang, tidak ada yang bisa membangunnya kembali. Itu sebabnya Paman minta kamu ikut Paman."
    "Sumarno menunduk. Di dadanya ada rasa lega, tapi juga rasa bersalah yang menyesakkan. Teman-temannya mungkin sedang berada di tengah api itu sekarang."
    "Tiba-tiba Adik berhenti lagi. Tangan kecilnya merogoh saku baju dan mengeluarkan sebuah cangkang keong."
    adik "Kak, aku cuma bawa satu. Yang lain ketinggalan di rumah. Nanti kereta apinya jadi pendek."
    sumarno sedih "(Tersenyum tipis, matanya berkaca-kaca) Nanti Kakak buatkan lagi yang lebih panjang. Sama layangan juga, Kakak janji."
    "Adik mengangguk puas dan menggenggam cangkang keong itu erat-erat. Rombongan kecil itu kembali melangkah menembus gelap."

    # --- Scene 01A-2 EXT. Posko Evakuasi, Lereng Gunung Slamet - Menjelang Subuh ---
    $ kostum_sumarno = "dasar"
    scene bg baseh_tenda_subuh with fade
    show figuran barisan_pengungsi_jauh at figuran_kabut
    "Posko evakuasi berupa deretan tenda terpal dan balai bambu darurat. Beberapa ibu sedang mengaduk bubur di dapur umum, sementara para pengungsi duduk berkelompok dengan tatapan kosong. Kabut tipis mulai turun dari puncak gunung."
    "Ibu menidurkan Adik di atas tikar, berselimutkan jarik. Paman mengambil tiga gelas teh hangat dari dapur umum dan membagikannya."
    ibu "Minum dulu, No. Kamu dari tadi memanggul beban tidak berhenti."
    sumarno "Iya, Bu. Sebentar. Marno mau lihat ke bawah dulu."
    "Sumarno berjalan ke tepi tebing kecil di belakang posko, tempat beberapa warga sudah berdiri menghadap ke arah kota. Paman menyusul dan berdiri di sampingnya."
    scene cg lautan_api with kabut_naik
    "Di bawah sana, Purwokerto terbentang seperti lautan api. Kobaran jingga menjilat langit, dan asap hitam menggulung naik ke arah bulan. Suara ledakan terdengar bersahutan, jauh dan teredam."
    "Seorang warga di dekat mereka terisak pelan. Yang lain hanya menutup mulut dengan tangan."
    sumarno sedih "(Berbisik) Stasiun... alun-alun... Pak Guru dulu mengajar di sebelah sana..."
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
    ibu sedih "Janji, ya, No? Ibu tunggu di posko. Jaga diri baik-baik."
    sumarno "Paman, aku titip Ibu dan Adik, ya. Tolong jaga mereka sampai aku kembali."
    paman "Baiklah, No. Tepati janjimu. Awas kalau matahari terbit kamu belum sampai posko, Paman sendiri yang akan turun dan memukulimu."
    sumarno "Tenang, Paman. Aku akan tepati janjiku."
    pasukan_laskar "Ayo, No! Biar kita tidak telat. Nanti dipukuli Pamanmu, loh!"
    sumarno "Paman, Ibu, Sumarno izin pamit!"

    call kartu_layar("kartu bab3")

    # --- Scene 01B-1 EXT. Titik Kumpul Laskar, Belakang Pasar - Malam ---
    scene bg gudang_tua with fade
    show figuran kelompok_laskar at figuran_malam
    "Di balik reruntuhan gudang tua belakang pasar, belasan pemuda laskar berkumpul mengitari peta kasar yang digambar di atas selembar karung. Lampu minyak kecil menjadi satu-satunya penerangan. Beberapa jerigen bensin berjajar di sudut, ditutupi kain basah."
    "Sumarno dan temannya melangkah masuk, napas keduanya masih terengah setelah berlari dari desa."
    pasukan_laskar "Komandan! Ini Sumarno, yang tadi saya ceritakan. Dia mau ikut."
    "Komandan Laskar menatap Sumarno dari ujung kepala sampai ujung kaki. Ia tidak tersenyum, tapi mengangguk singkat."
    komandan_laskar "Umurmu berapa, Nak?"
    sumarno "Sembilan belas, Komandan!"
    komandan_laskar "Cukup. Dengarkan baik-baik, kita tidak punya waktu panjang."
    "Komandan menunjuk tiga titik di atas peta."
    komandan_laskar "Tiga tempat. Stasiun Barat, Stasiun Timur, dan Gedung Pemerintahan di dekat alun-alun. Kalau tiga ini jatuh utuh ke tangan Belanda, mereka punya jalur kereta, markas, dan kantor sekaligus. Jadi malam ini ketiganya harus jadi abu."
    sumarno tegang "(Menelan ludah) Siap, Komandan."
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

    # Setelah membakar stasiun: baju bernoda jelaga sampai pagi di Baseh
    $ kostum_sumarno = "jelaga"

    if not b1_penjaga_ditemukan:
        "Sebuah batuk keras terdengar dari dalam kantor. Seorang penjaga stasiun tua berlari terhuyung menembus asap."
        penjaga_stasiun "(Terbatuk-batuk) Tolong! Aku di dalam!"
        "Sumarno menjatuhkan jerigen dan melompat masuk. Ia menyeret penjaga itu keluar lewat pintu samping, bajunya hangus di ujung lengan."
        pasukan_laskar kaget "(Pucat) Aku kira sudah kosong... Aku tidak memeriksa kantornya, No."
        sumarno "(Batin, terengah) Hampir saja. Dan itu salahku juga."
        "Penjaga itu tidak berkata apa-apa. Ia hanya menatap Sumarno lama sebelum menghilang ke dalam gelap."

    "Mereka berlari keluar tanpa menoleh ke belakang."
    scene bg stasiun_terbakar with fade
    show efek_langit_api at api_berkedip
    "Di Stasiun Timur, gerakan mereka semakin cepat dan semakin sunyi. Tidak ada kata yang terucap, hanya aba-aba tangan dan suara langkah di atas kerikil rel. Dalam waktu singkat, kobaran kedua menyala di kejauhan."
    scene bg gedung_pemerintahan with fade
    "Terakhir, mereka tiba di alun-alun. Gedung Pemerintahan berdiri megah di bawah sinar bulan. Di bawah pohon beringin, sisa-sisa bambu runcing buatan anak-anak masih tertancap rapi di tanah."
    sumarno "(Menatap bangunan itu) Anak-anak itu mengumpulkan bambu di sini kemarin..."
    pasukan_laskar "Makanya kita lakukan ini, No. Biar bambu-bambu itu nanti punya kota untuk dibela."
    "Sumarno mengangguk. Ia melangkah maju, menyiram bensin di tangga depan, lalu mundur ke belakang bersama pasukan lainnya."
    scene cg bumi_hangus with vpunch
    show efek_kilatan at kilat
    show efek_debu at debu_turun
    "Sebuah ledakan sederhana mengguncang gedung. Api membubung tinggi ke langit malam, menerangi seluruh alun-alun."

    # --- Scene 01B-3 EXT. Jalan Keluar Kota - Menjelang Subuh ---
    scene bg jalan_desa_api with fade
    show efek_langit_api at api_berkedip
    "Di belakang mereka, kota mulai bergemuruh. Atap-atap runtuh, dan kepulan asap tebal mengaburkan bintang-bintang. Wajah Sumarno dan temannya hitam oleh jelaga, napas mereka berat."
    "Langit di timur mulai memucat tipis."
    pasukan_laskar "No! Sudah hampir subuh! Kamu masih ingat janjimu ke ibumu?"
    sumarno kaget "(Tersentak) Astaga... iya! Posko!"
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
        scene cg pelukan_ibu with dissolve
        "Ibu mendongak. Wajahnya yang sembap seketika berubah lega. Ia berdiri dan langsung memeluk Sumarno erat-erat."
        ibu "Alhamdulillah... Ibu hampir saja minta Paman menyusulmu, No."
        sumarno "Maaf, Bu. Marno terlambat."
        "Paman muncul dari balik tenda. Kali ini wajah garangnya tidak dibuat-buat."
        paman "Matahari sudah terbit, No. Paman bilang apa semalam?"
        sumarno sedih "(Menunduk) Maaf, Paman..."
        "Ibu menahan senyum di sela matanya yang masih sembap."
        ibu "Sudah, Mas. Yang penting dia pulang."
        paman "(Mendengus, lalu mengacak rambut Sumarno) Kali ini Paman maafkan. Lain kali Paman benar-benar turun gunung."
        sumarno "(Tersenyum lelah) Terima kasih, Paman."
    else:
        "Sumarno tiba di posko dengan baju kotor dan napas tersengal. Langit mulai berwarna biru keabuan. Dari kejauhan, ia melihat Ibu sedang duduk di depan tenda sambil memeluk Adik yang tertidur."
        sumarno "Bu!"
        scene cg pelukan_ibu with dissolve
        "Ibu mendongak. Wajahnya yang sembap seketika berubah lega. Ia berdiri dan langsung memeluk Sumarno erat-erat."
        ibu "Alhamdulillah... Ibu kira kamu tidak jadi datang, No."
        sumarno "Marno janji, kan Bu. Maaf Marno terlambat."
        "Paman muncul dari balik tenda dengan wajah garang yang dibuat-buat, kedua tangannya bertolak pinggang."
        paman "Matahari belum terbit. Hari ini kamu selamat dari Paman, No."
        sumarno "(Tersenyum lelah) Terima kasih, Paman."

    scene bg baseh_tenda_subuh with dissolve
    "Adik terbangun dan mengucek matanya. Begitu melihat Sumarno, ia langsung menghambur memeluk kaki kakaknya."
    adik merona "Kakak! Kakak bau asap!"
    "Belum sempat Sumarno menjawab, terdengar ledakan besar dari arah kota. Tanah di bawah kaki mereka bergetar pelan. Semua orang di posko serentak menoleh."
    scene cg lautan_api with kabut_naik
    "Sumarno berjalan ke tepi tebing tempat warga lain sudah berdiri. Dari atas sana, Purwokerto terlihat seperti lautan api, kobaran jingga yang membara dari ujung ke ujung kota."
    "Sumarno terdiam. Tangannya yang masih berbau bensin mengepal pelan di sisi tubuhnya. Api itu adalah api yang ia nyalakan dengan tangannya sendiri."
    sumarno sedih "(Berbisik) Purwokerto..."
    "Ibu berdiri di sampingnya dan menggenggam tangannya tanpa berkata apa-apa. Di kejauhan, asap hitam naik menutupi bulan yang perlahan memudar bersama datangnya fajar."

    jump warga_melawan_penjajah_belanda
