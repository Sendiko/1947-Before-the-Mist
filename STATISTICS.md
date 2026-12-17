# 1947: Before The Mist – Game Statistics Guide

Summary of every story point and gameplay outcome that affects the **3 core statistics** (`Semangat Juang`, `Ikatan Keluarga`, and `Kewaspadaan`), based on the implemented Ren'Py scripts.

---

## How Stats Are Calculated (`0–100` Scale)

At the start of **Bab 7** (`bab7_compute_stats()` in [7_kabut_menipis.rpy](game/src/main/3_consolidation/7_kabut_menipis.rpy)) and initialized into **Babak 3** (`stat_semangat_juang`, `stat_ikatan_keluarga`, `stat_kewaspadaan` in [8_sabotase.rpy](game/src/main/3_consolidation/8_sabotase.rpy)), raw points from Bab 2–6 are normalized to `0..100` so a strong Prologue puts you around `~50` and Bab 6 + Bab 8 carry you past `80`:

* **`stat_semangat_juang`** = `min(100, int(round(semangat_juang * 15 + rampasan * 5)))`
* **`stat_ikatan_keluarga`** = `min(100, int(round(ikatan_keluarga * 18 + babak2_total_keong() * 7)))`
* **`stat_kewaspadaan`** = `min(100, int(round(kewaspadaan + intel * 8)))`

In **Bab 8**, each bonus adds directly to the `0–100` stat (`+6` per trigger, clamped to `0..100`).

---

## 1. `Semangat Juang` (`semangat_juang` & `rampasan` → `stat_semangat_juang`)

| Chapter / Scene | Condition / Choice | Raw Change | Normalized (`0–100`) Impact |
| :--- | :--- | :--- | :--- |
| **Bab 2** ([2_ketukan_pintu_malam.rpy](game/src/main/1_prologue/2_ketukan_pintu_malam.rpy)) | Choose **"Bergabung dengan pasukan laskar"** | `semangat_juang +1` | `+15` |
| **Bab 3B** — *B1: Pastikan Kosong* ([3_malam_lautan_api.rpy](game/src/main/1_prologue/3_malam_lautan_api.rpy)) | Rescue the sleeping station guard (`b1_penjaga_ditemukan`) | `semangat_juang +0.5` | `+7.5` |
| **Bab 3B** — *B2: Jejak Bensin* ([3_malam_lautan_api.rpy](game/src/main/1_prologue/3_malam_lautan_api.rpy)) | Complete with `sempurna` / `cukup` | `semangat_juang +1` / `+0.5` | `+15` / `+7.5` |
| **Bab 3B** — *B3: Lari Sebelum Subuh* ([3_malam_lautan_api.rpy](game/src/main/1_prologue/3_malam_lautan_api.rpy)) | Complete with `sempurna` / `cukup` | `semangat_juang +1` / `+0.5` | `+15` / `+7.5` |
| **Bab 6B** — *Penyergapan* (Days 1–3) ([6_guerilla_warfare.rpy](game/src/main/2_conflict/6_guerilla_warfare.rpy)) | *Sergap Penjaga* with `0` warnings and all guards silenced | `semangat_juang +1` per day (max `+3`) | `+15` per day |
| **Bab 6B** — *Jarah Gerbong* (Days 1–3) ([6_guerilla_warfare.rpy](game/src/main/2_conflict/6_guerilla_warfare.rpy)) | Each item looted (`gw_day_loot`, up to 5 items/day) | `rampasan +1` per item | `+5` per item |
| **Bab 8** — *Pasang* (Targets 1, 2, 3) ([8_sabotase.rpy](game/src/main/3_consolidation/8_sabotase.rpy)) | Plant explosives cleanly (`kuning_count == 0` on T1; `warnings == 0` on T2/T3) | — | `+6` per target (max `+18`) |

---

## 2. `Ikatan Keluarga` (`ikatan_keluarga` & `keong` → `stat_ikatan_keluarga`)

| Chapter / Scene | Condition / Choice | Raw Change | Normalized (`0–100`) Impact |
| :--- | :--- | :--- | :--- |
| **Bab 2** ([2_ketukan_pintu_malam.rpy](game/src/main/1_prologue/2_ketukan_pintu_malam.rpy)) | Choose **"Memastikan Ibu dan Adik selamat sampai posko"** | `ikatan_keluarga +1` | `+18` |
| **Bab 3A** — *A1: Beban & Keseimbangan* ([3_malam_lautan_api.rpy](game/src/main/1_prologue/3_malam_lautan_api.rpy)) | Help **Nenek** (Segment 2) and/or **Ibu Muda** (Segment 3) | `ikatan_keluarga +0.25` each | `+4.5` each |
| **Bab 3A** — *A1: Beban & Keseimbangan* ([3_malam_lautan_api.rpy](game/src/main/1_prologue/3_malam_lautan_api.rpy)) | Finish with `0` stumbles (`sempurna`) / `1–2` stumbles (`cukup`) | `ikatan_keluarga +1` / `+0.5` | `+18` / `+9` |
| **Bab 3A** — *A2: Alihkan Perhatian* ([3_malam_lautan_api.rpy](game/src/main/1_prologue/3_malam_lautan_api.rpy)) | Score `>= 70` (`tenang`) / `>= 40` (`cukup`) | `ikatan_keluarga +1` / `+0.5` | `+18` / `+9` |
| **Bab 6C** — *Hujan Meriam* (Days 1–3) ([6_lindungi_keluarga.rpy](game/src/main/2_conflict/6_lindungi_keluarga.rpy)) | Survive all salvos with `0` hits (`lk_hits == 0`) | `ikatan_keluarga +1` per day (max `+3`) | `+18` per day |
| **Bab 6 (All)** — *Cangkang Keong* ([6_babak2_hub.rpy](game/src/main/2_conflict/6_babak2_hub.rpy)) | Each snail shell collected (max 2 per activity, `6` total) | `keong +1` per shell | `+7` per shell (max `+42`) |
| **Bab 8** — *Kabur* (Targets 1, 2, 3) ([8_sabotase.rpy](game/src/main/3_consolidation/8_sabotase.rpy)) | Escape with `0` hits (`hits == 0`) | — | `+6` per target (max `+18`) |

---

## 3. `Kewaspadaan` (`kewaspadaan` & `intel` → `stat_kewaspadaan`)

| Chapter / Scene | Condition / Choice | Raw Change | Normalized (`0–100`) Impact |
| :--- | :--- | :--- | :--- |
| **Bab 3A** — *A1 & A2* ([3_malam_lautan_api.rpy](game/src/main/1_prologue/3_malam_lautan_api.rpy)) | `a1_hasil == "sempurna"` (`+10`) and `a2_hasil == "tenang"` (`+10`) | `kewaspadaan +10` each | `+10` each (max `+20`) |
| **Bab 3B** — *B1 & B2* ([3_malam_lautan_api.rpy](game/src/main/1_prologue/3_malam_lautan_api.rpy)) | Rescue station guard (`+10`) and `b2_hasil == "sempurna"` (`+10`) | `kewaspadaan +10` each | `+10` each (max `+20`) |
| **Bab 6A** — *Antar Logistik* (Days 1–3) ([6_telik_sandi.rpy](game/src/main/2_conflict/6_telik_sandi.rpy)) | Complete stealth delivery (`intel +1`), plus `0` warnings (`kewaspadaan +10`) | `intel +1`, `kewaspadaan +10` | `+8` (`+18` total on 0-warn) |
| **Bab 6A** — *Menguping* (Days 1–3) ([6_telik_sandi.rpy](game/src/main/2_conflict/6_telik_sandi.rpy)) | Stay and eavesdrop (`ts_day_intel`, up to 5 intel/day) | `intel +1` per intel piece | `+8` per intel piece |
| **Bab 8** — *Merayap* (Targets 1, 2, 3) ([8_sabotase.rpy](game/src/main/3_consolidation/8_sabotase.rpy)) | Reach target with `0` warnings (`warnings == 0`) | — | `+6` per target (max `+18`) |

---

## 4. `Cangkang Keong` (Snail Shells — Max 6 Total)

You can collect up to **2 shells per Babak 2 activity** (capped at **2** for `telik_sandi`, **2** for `penyergapan`, and **2** for `lindungi_keluarga`, for **6 total** via `babak2_add_keong()` in [6_babak2_hub.rpy](game/src/main/2_conflict/6_babak2_hub.rpy)). Each activity gives **3 opportunities** (Days 1–3) to reach its 2-shell cap:

| Activity | How to Get It (Days 1–3) | Risk Curve & Reduction | Cap |
| :--- | :--- | :--- | :--- |
| **Bab 6A — Telik Sandi** ([6_telik_sandi.rpy](game/src/main/2_conflict/6_telik_sandi.rpy)) | Reach **`ts_day_intel >= 4`** (4 of 5) in *Menguping* | Base `10% / 20% / 35% / 50%`; **`-20%`** (min `5%`) if *Antar Logistik* had `0` warnings (`5% / 5% / 15% / 30%`) | Max **2** |
| **Bab 6B — Penyergapan** ([6_guerilla_warfare.rpy](game/src/main/2_conflict/6_guerilla_warfare.rpy)) | Reach **`gw_day_loot >= 4`** (4 of 5) in *Jarah Gerbong* | Base `10% / 20% / 35% / 50%`; **`-5%` per silenced guard** + **`-15%`** if *Sergap Penjaga* had `0` warnings (min `5%`) | Max **2** |
| **Bab 6C — Lindungi Keluarga** ([6_lindungi_keluarga.rpy](game/src/main/2_conflict/6_lindungi_keluarga.rpy)) | Click the glowing shell cell that spawns on an empty grid tile during a **3.0s** pause between salvos in *Hujan Meriam* | Deterministic skill check (3.0s reaction window) | Max **2** |

**Effects of Cangkang Keong:**
* Adds **`+7` per shell** to `stat_ikatan_keluarga` (up to **`+42`** at 6 shells).
* **Bab 7 (Scene 03)**: Determines the length of Adik's snail-shell train CG (`0–1`, `2–3`, `4–5`, or `6`).
* **Bab 11 (Scene 11.3)**: Collecting all **6** unlocks the **Emotional Ending Add-on**.

---

## Where These Stats Are Used

* **Bab 7 (Scene 02 & 04)**: Tie-breaks the least-played activity when activity counts are equal; triggers low/high stat reflection monologues (`< 50` or `> 80`).
* **Bab 8 (Kabur)**: `stat_ikatan_keluarga > 80` adds `+0.5s` to the escape timer; `< 50` subtracts `0.5s`.
* **Bab 9 (Interogasi)**: `>= 50` unlocks **Menyesatkan** (`Kewaspadaan`) and **Mengingat keluarga** (`Ikatan Keluarga`); `> 80` vs `50–80` vs `< 50` determines dialogue variants and tie-breaks `interrogation_main`.
* **Bab 11 (Epilog)**:
  * **Fiery Ending**: All three stats `> 80`
  * **Bad Ending**: All three stats `< 50`
  * **Standard Ending**: All other combinations (plus **Emotional Ending Add-on** if `6` shells collected)
