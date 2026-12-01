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
| `render_c_cards.py` | Kartu judul: 7 bab, 3 babak, 9 hari misi, 3 tanggal, 4 badge → `ref_C_*/cards/` (salin ke `game/images/cards/`; nama image ada di `game/src/images/kartu.rpy`) |
| `render_c_effects.py` | Overlay efek: kabut 3 lapis (tileable), langit api, debu ledakan, vignette, kilatan meriam, tekstur kertas & karung → `ref_C_*/efek/` (salin ke `game/images/efek/`; image & transform ada di `game/src/images/efek.rpy`) |
| `render_c_minigame_ui.py` | Kit UI minigame (aset 38–57, 75 file) + 4 mockup & lembar ikon → `ref_C_*/minigame/` (salin ke `game/images/minigame/`; daftar pemakaian di `game/src/images/minigame_ui.rpy`) |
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
