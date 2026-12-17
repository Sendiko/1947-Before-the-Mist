# Sound & Audio Production Plan — *1947: Before the Mist*

Minimum viable sound and audio package (~26–29 assets) to make the game atmospheric and responsive across Bab 1–7 and all minigames.

---

## 1. BGM / Music (5–6 Seamless Loops)

Target length: **1.5–2.5 minutes**, instrumental, understated, seamlessly loopable.
Folder: `game/audio/bgm/`

- [ ] **`bgm_main_menu.ogg`** — Melancholic, misty theme (soft strings / suling / acoustic guitar) for the title screen & Babak 2 Map Hub.
- [ ] **`bgm_kehidupan.ogg`** — Warm, gentle daily life (Bab 1 at home, calm Posko Baseh moments, Adik & cangkang keong scenes).
- [ ] **`bgm_api_malam.ogg`** — Urgent, dramatic tension (Bab 2 evacuation, Bab 3 *Malam Lautan Api* Jalur A & B, Bab 4 shelling).
- [ ] **`bgm_kabut_stealth.ogg`** — Low, tense pulse (Bab 5 infiltration, Bab 6 *Telik Sandi* & *Penyergapan*).
- [ ] **`bgm_fajar_harapan.ogg`** — Somber yet resolute reflection (Bab 7 *Kabut Menipis*, Soeprapto/IMAM, dawn ending).
- [ ] **`bgm_aksi_cepat.ogg`** *(Optional)* — Faster percussion/pulse for *Lari Sebelum Subuh* (Bab 3 B3) and *Hujan Meriam* (Bab 6).

---

## 2. Ambient Loops (4 Short Loops)

Target length: **20–40 seconds**, seamless loops played on a dedicated Ren'Py `ambience` channel underneath BGM.
Folder: `game/audio/ambience/`

- [ ] **`amb_malam_desa.ogg`** — Crickets & soft night breeze (Bab 1–2 tahajud, Bab 5 parit bambu).
- [ ] **`amb_api_kota.ogg`** — Crackling fire & low distant rumble (Bab 2–3 burning Purwokerto, Stasiun & Alun-alun).
- [ ] **`amb_kabut_gunung.ogg`** — High-altitude wind & quiet camp murmur (Posko Baseh, Tebing Senja/Subuh).
- [ ] **`amb_kota_sunyi.ogg`** — Eerie empty-street night wind (Bab 6 *Telik Sandi* & *Penyergapan*).

---

## 3. Essential SFX (~15 One-Shots)

Folder: `game/audio/sfx/`

### Story Beats (6)
- [ ] **`sfx_siulan_meriam.ogg`** — Incoming artillery whistle (Bab 3 A2, Bab 4, Bab 6 *Hujan Meriam*).
- [ ] **`sfx_ledakan.ogg`** — Distant/medium explosion (`DUAR!` — Bab 3 A2, Gedung Pemerintahan, Bab 4 & 6 salvos).
- [ ] **`sfx_api_nyala.ogg`** — Match strike + gasoline whoosh (Bab 3 B2 *Jejak Bensin*).
- [ ] **`sfx_burung_hantu.ogg`** — Owl hoot signal, two short + one long (Bab 5 markas, Bab 6 *Telik Sandi* H3).
- [ ] **`sfx_radio_statis.ogg`** — Vintage radio crackle/static (Bab 7 Kolonel Mayer & Paman's radio).
- [ ] **`sfx_konvoi_truk.ogg`** — Distant truck engine / marching boots (Bab 4 konvoi, Bab 5 patrol).

### Minigame Feedback (6)
- [ ] **`sfx_langkah.ogg`** — Footstep on dirt/gravel (Bab 6 *Antar Logistik*, Bab 3 B3 *Lari Sebelum Subuh*).
- [ ] **`sfx_peringatan.ogg`** — Sharp alert cue / rifle cock or whistle (Warning 1/2 & caught/fail states across Bab 3 & 6).
- [ ] **`sfx_sergap_ok.ogg`** — Muffled takedown / thud (Bab 6 *Sergap Penjaga* green hit & struggle win).
- [ ] **`sfx_puing_jatuh.ogg`** — Stumble / falling debris thud (Bab 3 A1 *oleng* & B3 debris hit).
- [ ] **`sfx_burung_kicau.ogg`** — Short bird chirp (Bab 3 A2 *Tunjuk Burung* cue).
- [ ] **`sfx_notifikasi_positif.ogg`** — Soft warm chime (`Semangat Juang++`, `Ikatan Keluarga++`, `Cangkang Keong ditemukan!`).

### UI (3)
- [ ] **`sfx_ui_hover.ogg`** — Subtle paper/wood tick.
- [ ] **`sfx_ui_click.ogg`** — Warm wooden/ink confirm click.
- [ ] **`sfx_ui_token.ogg`** — Soft thump/clack for placing ration tokens (*Bagi Jatah*) or moving units (*Hujan Meriam*).

### Nice-to-Have Bonus
- [ ] **`sfx_dengkuran.ogg`** — Soft snoring cue for the sleeping station guard in Bab 3 B1 (*Kantor Kepala Stasiun*).

---

## 4. Technical Guidelines (Ren'Py)

- **Format:** `.ogg` (Vorbis or Opus, 44.1 kHz, stereo for BGM/ambience, mono or stereo for SFX).
- **Loudness:**
  - BGM: **-16 to -18 LUFS**
  - Ambience: **-22 LUFS**
  - SFX: **-12 to -14 LUFS** (peaks below -1 dBTP)
- **Transitions:** Use `fadeout 1.5 fadein 1.5` when changing BGM between scenes.
- **Separate Ambience Channel:** Register a looping `ambience` channel in `init python:`:
  ```python
  renpy.music.register_channel("ambience", mixer="sfx", loop=True)
  ```
