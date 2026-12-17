# Skrip render aset desain

Skrip Python (Pillow + NumPy) yang dipakai untuk membuat aset di `design/` dengan skill *canvas-design*.

| Skrip | Hasil |
|---|---|
| `render_menu.py` | Referensi A (Kabut Arang) & B (Kartografi Bara) → `design/main_menu/ref_A_*`, `ref_B_*` |
| `render_c.py` | Referensi C (Peta Kota Terbakar) → `design/main_menu/ref_C_*` (mengimpor `render_menu.py`) |
| `render_c_textbox.py` | Textbox & namebox gaya C + preview in-game → `ref_C_*/textbox.png`, `namebox.png`, `_preview/4-6_*.png`. Argumen ke-3: folder `game/` |
| `render_c_choice.py` | Tombol pilihan gaya C (idle/hover) + preview → `ref_C_*/button/choice_*_background.png`, `_preview/7-8_*.png`. Butuh `textbox.png` sudah dirender |
| `render_c_minigame.py` | Frame minigame (arang), bar, peta hub Babak 2 + penanda Mata/Taring/Rumah + label → `ref_C_*/frame.png`, `bar/`, `hub/`, `_preview/9-10_*.png`. Posisi penanda (`SPOTS`) harus sama dengan `BABAK2_HUB_SPOTS` di `6_babak2_hub.rpy` |
| `render_c_gui.py` | Elemen GUI sisa gaya C (tombol menu, quick menu, slot save, checkbox/radio, slider, scrollbar, notify, skip, NVL, bubble) → `ref_C_*/gui_extra/` (struktur sama dengan `game/gui/`, tinggal disalin) + `_preview/11-13_*.png` |
| `render_c_cards.py` | Kartu judul: 11 bab, 3 babak, 9 hari misi, 3 target sabotase Bab 8, 3 tanggal, 4 badge → `ref_C_*/cards/` (salin ke `game/images/cards/`; nama image ada di `game/src/images/kartu.rpy`) |
| `render_c_effects.py` | Overlay efek: kabut 3 lapis (tileable), langit api, debu ledakan, vignette, kilatan meriam, tekstur kertas & karung → `ref_C_*/efek/` (salin ke `game/images/efek/`; image & transform ada di `game/src/images/efek.rpy`) |
| `render_c_minigame_ui.py` | Kit UI minigame (aset 38–57, 75 file) + 4 mockup & lembar ikon → `ref_C_*/minigame/` (salin ke `game/images/minigame/`; daftar pemakaian di `game/src/images/minigame_ui.rpy`) |
| `render_c_props.py` | Props 58–64 (6 cangkang keong, peta karung + versi menyala, peta Soeprapto, koran NICA, daftar buruan, dokumen merah tertutup/terbuka, lencana IMAM) & BG siluet 65–68 (lautan api, tebing senja/subuh, jalan berkabut, kabut menelan jalan, mask transisi) → `ref_C_*/props/`, `ref_C_*/bg_siluet/` (salin ke `game/images/props/` & `game/images/backgrounds/siluet/`; nama image di `game/src/images/props.rpy`). Butuh `efek/` sudah dirender |
| `process_bg.py` | Merapikan background hasil Figma AI: upscale ke 1920x1080, unsharp, grain, dan membuat varian "menjelang subuh" lewat color grading → `design/backgrounds/<lokasi>/` (input: `raw/`). Hasil dipakai di `game/images/backgrounds/<lokasi>/`, nama image di `game/src/images/backgrounds.rpy` |
| `process_baseh.py` | Background posko Baseh: merapikan 4 gambar AI (dapur umum, balai bambu, tenda, lereng) dan menurunkan varian senja/subuh/debu/salvo dengan color grading + overlay `game/images/efek/` → `design/backgrounds/posko_baseh/` (argumen: raw, out, folder efek) |
| `process_rumah.py` | Background rumah Sumarno: merapikan 4 gambar AI (dapur, teras, ruang tengah, jalan desa) dan membuat teras senja + ruang tengah malam (disinari ulang dari lampu teplok) + ruang tengah dengan cahaya api di jendela → `design/backgrounds/rumah_sumarno/`. Mengimpor `process_baseh.py` (argumen sama: raw, out, folder efek) |
| `process_bumi_hangus.py` | Background malam bumi hangus (Bab 3): merapikan 6 gambar AI (gudang, ruang tiket, stasiun terbakar, Gedung Pemerintahan malam/terbakar, jalan setapak berobor), membuat ruang tiket mulai terbakar, dan lereng Baseh memandang kota lautan api (dari `baseh_lereng_fajar.png`) → `design/backgrounds/bumi_hangus/`. Argumen: raw, out, folder efek, path lereng |
| `process_misi.py` | Background lokasi misi Babak 2: merapikan 13 gambar AI (9 Telik Sandi `ts_*`, 4 Penyergapan `gw_*`) → `design/backgrounds/misi_babak2/`. Mengimpor `process_baseh.py` |
| `process_bab4_7.py` | Background Bab 4–7: merapikan 6 gambar AI (alun-alun & konvoi, parit bambu, rumah kosong Pak Guru, tebing, markas IMAM, kantor Mayer) + varian tebing subuh berkabut → `design/backgrounds/bab4_7/`. Mengimpor `process_baseh.py` |
| `process_bab8.py` | Background Bab 8 (Sabotase): merapikan 6 gambar AI (jalan lingkar & tiang kabel, tanggul rel, kebun pisang, belakang gudang amunisi, lorong reruntuhan, jalur tikus) + kabut tipis → `design/backgrounds/bab8/`. Juga Bab 9 (ruang interogasi, lorong belakang) → `design/backgrounds/bab9/`. |
| `process_bab10.py` | Gambar slide Bab 10 (Kabut Terangkat): merapikan 9 gambar AI (radio Agresi II, barisan IMAM, peta sabotase Banyumas, peta Yogyakarta, koran PBB, Meja Bundar, Merah Putih, Purwokerto terang, tebing jernih) + vinyet ringan → `design/backgrounds/bab10/`. Juga Bab 11 (jalan pulang, gedung berperancah, alun-alun, rumah lama, pohon mangga, CG keong & CG memandang kota) → `design/backgrounds/bab11/`. Mengimpor `process_baseh.py` |
| `prepare_sprites.py` | Menyiapkan sprite dari `design/characters/base/` menjadi PNG setinggi 1080 px (posisi kepala & skala per karakter sudah diatur) → `game/images/characters/keluarga/`. Nama image & posisi ada di `game/src/images/sprites.rpy` |
| `defringe.py`, `clean_hair.py` | Membersihkan sisa latar putih di tepi sprite dan di sela helai rambut (hanya kantong putih yang bersentuhan dengan area transparan, jadi putih mata tetap utuh) |
| `render_c_bab3_ui.py` | Kit UI 5 minigame Bab 3 (A1 Keseimbangan, A2 Alihkan Perhatian, B1 Pastikan Kosong, B2 Jejak Bensin, B3 Lari Sebelum Subuh) + 5 mockup → `ref_C_*/minigame_bab3/` (salin ke `game/images/minigame/bab3/`; panduan di `game/src/images/minigame_bab3.rpy`). Argumen ke-4: gambar AI adegan A2 (`design/minigame_bab3/raw/a2_adegan_raw.png`) |
| `process_cg.py` | Perbesar 13 CG event (Figma AI, `design/cg/raw/`) + 4 versi kereta keong (`design/cg/kereta/`) ke 1920x1080 → `game/images/cg/`. Definisi image di `game/src/images/cg.rpy` |
| `make_kereta_keong.py` | Buat versi 1/3/5/6 keong dari `design/cg/raw/12_kereta_keong_6.png` dengan menutup keong di ekor pakai tambalan tanah → `design/cg/kereta/` |
| `make_side_images.py` | Potret side image 324x374 (kartu kertas gaya C) dipotong dari sprite di `game/images/characters/` → `design/side_image/` (salin ke `game/images/side/`; definisi di `game/src/images/side_images.rpy`). Butuh `prepare_sprites_spec.py` || `mockup_side_image.py` | Mockup side image di textbox → `_preview/31_side_image.png` |
| `prepare_sumarno_varian.py` | Varian kostum Sumarno (jelaga, penyusup, memikul) dari `design/characters/base/` → `game/images/characters/keluarga/sumarno_<varian>.png`, kepala diskalakan sama dengan sprite dasar |
| `make_figuran.py` | Siluet figuran dari sprite: 20 siluet satuan + 5 kelompok (pengungsi, tentara, laskar) → `design/figuran/` (salin ke `game/images/figuran/`; definisi di `game/src/images/figuran.rpy`) |
| `make_ekspresi.py` | Overlay ekspresi (sedih, merona, tegang, muram, kaget) seukuran kanvas sprite untuk Sumarno (4 kostum), Ibu, Adik, Paman, Komandan, Laskar, Mayer → `design/ekspresi/` (salin ke `game/images/ekspresi/`; layeredimage di `game/src/images/ekspresi.rpy`). Titik mata/mulut diisi manual di `FACE` |
| `remove_bg.py` | Menghapus latar putih polos dari sprite (dipakai untuk `sumarno_1947.png`) |

## Cara pakai

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install pillow numpy
.venv\Scripts\python design\_tools\render_c.py <folder_font> design\main_menu
```

`<folder_font>` = folder berisi `Gloock-Regular.ttf`, `InstrumentSerif-*.ttf`, `IBMPlexMono-Regular.ttf`,
`DMMono-Regular.ttf`, `BigShoulders-Bold.ttf`, `CrimsonPro-Regular.ttf` (semua font Google Fonts, lisensi OFL).

Setelah render ulang, salin file yang dipakai game dari `design/main_menu/ref_C_peta_kota_terbakar/`
ke `game/gui/` (main_menu.png, game_menu.png, logo.png, window_icon.png, textbox.png, namebox.png, overlay/*.png) `button/choice_*.png` ke `game/gui/button/`, `frame.png` ke `game/gui/`, `bar/*.png` ke `game/gui/bar/`, dan `hub/*.png` ke `game/gui/hub/`.
