# Audio 1947 — Before the Mist

Daftar file, ciri-ciri, dan aturan teknis ada di **[SOUND.md](../../SOUND.md)**. File ini hanya mencatat **kapan tiap file diputar otomatis** dan **sumber serta lisensinya**.

Taruh file `.ogg` dengan nama persis seperti di bawah. Game memutarnya otomatis lewat `game/src/audio/pengatur_audio.rpy`. File yang belum ada dilewati tanpa error. Setiap file yang masuk, isi kolom **Sumber & lisensi** (CC0, CC-BY dengan atribusi, atau rekaman sendiri).

## bgm/

| File | Diputar otomatis saat | Sumber & lisensi |
|---|---|---|
| `bgm_main_menu.ogg` | Menu utama, peta hub Babak 2 | Dibuat dengan AI (Claude), 22 Des 2026: komposisi dan sintesis dari kode, tanpa sampel luar |
| `bgm_kehidupan.ogg` | Bab 1, rumah siang, posko Baseh tenang (Bab 4, Lindungi Keluarga, akhir Bab 9), CG keluarga & cangkang keong | Dibuat dengan AI (Claude), 22 Des 2026: komposisi dan sintesis dari kode, tanpa sampel luar |
| `bgm_api_malam.ogg` | Bab 2, Bab 3 kedua rute, latar terbakar, konvoi alun-alun, posko ditembaki, CG lautan api / bumi hangus / Mayer / lindungi Adik | Dibuat dengan AI (Claude), 22 Des 2026: komposisi dan sintesis dari kode, tanpa sampel luar |
| `bgm_kabut_stealth.ogg` | Bab 5, Telik Sandi, Penyergapan, Bab 8, Bab 9, CG peta karung | Dibuat dengan AI (Claude), 22 Des 2026: komposisi dan sintesis dari kode, tanpa sampel luar |
| `bgm_fajar_harapan.ogg` | Bab 7, markas IMAM, tebing subuh, Bab 10, Bab 11, CG IMAM / bakul jamu / penutup | Dibuat dengan AI (Claude), 22 Des 2026: komposisi dan sintesis dari kode, tanpa sampel luar |
| `bgm_aksi_cepat.ogg` | Selama minigame Lari Sebelum Subuh, Hujan Meriam, dan Kabur (Bab 8). Kalau file belum ada, musik sebelumnya tetap jalan. | Dibuat dengan AI (Claude), 22 Des 2026: komposisi dan sintesis dari kode, tanpa sampel luar |
| `bgm_penutup.ogg` | Akhir Bab 11 (Scene 11.3) sampai layar TAMAT, diputar sekali tanpa diulang | Dibuat dengan AI (Claude), 22 Des 2026: komposisi dan sintesis dari kode, tanpa sampel luar |

## ambience/

| File | Diputar di latar | Sumber & lisensi |
|---|---|---|
| `amb_malam_desa.ogg` | Rumah malam, jalan setapak obor, parit bambu, markas malam, surau, rumah Pak Tahu, tebing senja, gedung pemerintahan (malam) | |
| `amb_api_kota.ogg` | Rumah dengan cahaya api, jalan desa terbakar, gudang tua, stasiun terbakar, gedung terbakar, lereng lautan api, konvoi alun-alun | |
| `amb_kabut_gunung.ogg` | Semua latar posko Baseh, tebing subuh, jalan berkabut, markas subuh, markas IMAM, pos hutan | |
| `amb_kota_sunyi.ogg` | Gang & pos jaga pasar, jalan sungai, kolong rumah dinas, jalan raya hutan, rel mati, emplasemen, depo, dalam gerbong, markas Mayer, rumah kosong, ruang tiket stasiun | |

Rumah siang (dapur, teras, ruang tengah), prop, dan layar hitam tidak memakai ambience.

## sfx/

| File | Dipicu otomatis oleh | Sumber & lisensi |
|---|---|---|
| `sfx_siulan_meriam.ogg` | Narasi berisi "siulan"; latar lereng saat salvo | |
| `sfx_ledakan.ogg` | Narasi berisi "DUAR!", "ledakan", "dentuman"; efek kilatan; gedung pemerintahan terbakar; balai berdebu; CG bumi hangus | |
| `sfx_api_nyala.ogg` | Narasi berisi "menyalakan korek" (Bab 3 Jejak Bensin) | |
| `sfx_burung_hantu.ogg` | Narasi berisi "burung hantu" | |
| `sfx_radio_statis.ogg` | Narasi berisi "radio berderak" / "radio kecil" (Bab 7) | |
| `sfx_konvoi_truk.ogg` | Narasi berisi "deru mesin", "iring-iringan truk", "truk patroli", "suara sepatu bot" | |
| `sfx_peringatan.ogg` | Notifikasi Peringatan / Belum terpenuhi / gagal; narasi berisi "peluit" | |
| `sfx_sergap_ok.ogg` | Notifikasi "Penjaga terbungkam" | |
| `sfx_notifikasi_positif.ogg` | Notifikasi stat naik (+ / ++), Rampasan++, Intel++, Cangkang Keong ditemukan | |
| `sfx_ui_hover.ogg` | Kursor di atas tombol | |
| `sfx_ui_click.ogg` | Tombol diklik | |
| `sfx_langkah.ogg` | Belum otomatis (perlu dipasang di screen minigame) | |
| `sfx_puing_jatuh.ogg` | Belum otomatis (perlu dipasang di screen minigame) | |
| `sfx_burung_kicau.ogg` | Belum otomatis (perlu dipasang di screen minigame) | |
| `sfx_ui_token.ogg` | Belum otomatis (perlu dipasang di screen minigame) | |
| `sfx_dengkuran.ogg` | Belum otomatis (perlu dipasang di screen minigame) | |

Efek yang belum otomatis bisa dipasang di screen minigame dengan `Function(efek, "sfx_langkah")`.
Efek dari narasi hanya dipicu oleh baris tanpa pembicara, jadi dialog tokoh tidak ikut memicu.
