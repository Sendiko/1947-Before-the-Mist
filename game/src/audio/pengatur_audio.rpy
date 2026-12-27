## Pengatur audio otomatis
##
## Daftar file & ciri-cirinya: SOUND.md (rencana audio tim). Sumber & lisensi: game/audio/KREDIT.md.
##   audio/bgm/<nama>.ogg        musik latar (diulang, channel "music")
##   audio/ambience/<nama>.ogg   suara suasana (diulang, channel "ambience")
##   audio/sfx/<nama>.ogg        efek suara cerita, minigame, dan UI (sekali putar)
##
## File yang belum ada dilewati tanpa error, jadi audio bisa ditambah satu per satu.
## Skrip cerita tidak perlu diubah: musik & suasana dipilih dari bab (nama label), screen,
## CG, dan latar (bg); efek suara dipicu dari kata di NARASI (bukan dialog), dari gambar
## tertentu yang muncul, dan dari renpy.notify().
##
## Untuk adegan khusus, bisa dipakai langsung di skrip atau screen:
##   $ musik("bgm_aksi_cepat_01")     # kunci musik ini (pemilihan otomatis berhenti)
##   $ musik_otomatis()            # kembali ke pemilihan otomatis
##   $ suasana("amb_kota_sunyi_01")   # kunci suasana;  $ suasana_otomatis()
##   $ efek("sfx_langkah_01")         # putar efek sekali
##   action Function(efek, "ui_token_01")   # di screen

init -10 python:
    renpy.music.register_channel("ambience", mixer="sfx", loop=True, tight=True)
    renpy.music.register_channel("langkah", mixer="sfx", loop=True)

    # --- Bab / konteks dari nama label (dicek berurutan, awalan pertama yang cocok) ------
    AUDIO_LABEL_KONTEKS = [
        ("before_conflict", "bab1"),
        ("night_knock", "bab2"),
        ("with_uncle", "bab3"),
        ("evacuation_route", "bab3"),
        ("with_laskar", "bab3"),
        ("warga_melawan", "bab4"),
        ("tiba_di_kota", "bab5"),
        ("babak2_hub", "hub"),
        ("telik_sandi", "bab6_kota"),
        ("penyergapan", "bab6_kota"),
        ("lindungi_keluarga", "bab6_baseh"),
        ("kabut_menipis", "bab7"),
        ("sabotase", "bab8"),
        ("tikus_yang_hidup", "bab9"),
        ("kabut_terangkat", "bab10"),
        ("epilog", "bab11"),
    ]

    # Musik bawaan tiap konteks (lihat SOUND.md bagian 1)
    AUDIO_MUSIK_KONTEKS = {
        "bab1": "bgm_kehidupan_01",
        "bab2": "bgm_api_malam_01",
        "bab3": "bgm_api_malam_01",
        "bab4": "bgm_kehidupan_01",
        "bab5": "bgm_kabut_stealth_01",
        "hub": "bgm_main_menu_01",
        "bab6_kota": "bgm_kabut_stealth_01",
        "bab6_baseh": "bgm_kehidupan_01",
        "bab7": "bgm_fajar_harapan_01",
        "bab8": "bgm_kabut_stealth_01",
        "bab9": "bgm_kabut_stealth_01",
        "bab10": "bgm_fajar_harapan_01",
        "bab11": "bgm_fajar_harapan_01",
    }

    # Konteks yang musiknya tidak diganti oleh CG / latar (slide sejarah dan epilog)
    AUDIO_KONTEKS_KUAT = {"bab10", "bab11"}

    # Screen yang memakai musik tertentu selama tampil (paling diutamakan)
    AUDIO_MUSIK_SCREEN = {
        "babak2_map_hub": "bgm_main_menu_01",
        "bab3_b3_lari_subuh": "bgm_aksi_cepat_01",
        "hujan_meriam_minigame": "bgm_aksi_cepat_01",
        "bab8_kabur_screen": "bgm_aksi_cepat_01",
    }

    # CG yang memakai musik tertentu (awalan nama, jadi "kereta_keong" mencakup _1 s.d. _6)
    AUDIO_MUSIK_CG = {
        "makan_malam": "bgm_kehidupan_01",
        "pengungsi_obor": "bgm_api_malam_01",
        "lautan_api": "bgm_api_malam_01",
        "bumi_hangus": "bgm_api_malam_01",
        "pelukan_ibu": "bgm_kehidupan_01",
        "mayer_bambu": "bgm_api_malam_01",
        "lindungi_adik": "bgm_api_malam_01",
        "cangkang_keong": "bgm_kehidupan_01",
        "lambaian_kabut": "bgm_kehidupan_01",
        "peta_karung": "bgm_kabut_stealth_01",
        "bakul_jamu": "bgm_fajar_harapan_01",
        "imam": "bgm_fajar_harapan_01",
        "penutup": "bgm_fajar_harapan_01",
        "kereta_keong": "bgm_kehidupan_01",
    }

    # Latar yang selalu memakai musik tertentu, apa pun babnya (kecuali konteks kuat)
    AUDIO_MUSIK_BG = {}
    for _bg in ("rumah_ruang_tengah_api", "jalan_desa_api", "gudang_tua", "stasiun_tiket_api",
                "stasiun_terbakar", "gedung_pemerintahan_api", "lereng_lautan_api", "lautan_api",
                "alun_alun_konvoi", "baseh_balai_debu", "baseh_lereng_salvo"):
        AUDIO_MUSIK_BG[_bg] = "bgm_api_malam_01"
    for _bg in ("rumah_dapur", "rumah_teras", "rumah_ruang_tengah", "baseh_dapur", "baseh_dapur_senja",
                "baseh_balai", "baseh_tenda", "baseh_tenda_senja", "baseh_tenda_subuh"):
        AUDIO_MUSIK_BG[_bg] = "bgm_kehidupan_01"
    for _bg in ("tebing_subuh", "tebing_subuh_siluet", "markas_imam"):
        AUDIO_MUSIK_BG[_bg] = "bgm_fajar_harapan_01"

    # Suara suasana per latar (SOUND.md bagian 2). Latar yang tidak ada di sini = suasana berhenti.
    AUDIO_SUASANA_BG = {}
    for _bg in ("rumah_teras_senja", "rumah_ruang_tengah_malam", "jalan_setapak_obor", "parit_bambu",
                "markas_malam", "markas_luar", "surau_tua", "rumah_pak_tahu", "tebing_senja",
                "tebing_senja_siluet", "gedung_pemerintahan"):
        AUDIO_SUASANA_BG[_bg] = "amb_malam_desa_01"
    for _bg in ("rumah_ruang_tengah_api", "jalan_desa_api", "gudang_tua", "stasiun_tiket_api",
                "stasiun_terbakar", "gedung_pemerintahan_api", "lereng_lautan_api", "lautan_api",
                "alun_alun_konvoi"):
        AUDIO_SUASANA_BG[_bg] = "amb_api_kota_01"
    for _bg in ("baseh_dapur", "baseh_dapur_senja", "baseh_balai", "baseh_balai_debu", "baseh_tenda",
                "baseh_tenda_senja", "baseh_tenda_subuh", "baseh_lereng", "baseh_lereng_salvo",
                "tebing_subuh", "tebing_subuh_siluet", "jalan_berkabut", "kabut_menelan_jalan",
                "markas_subuh", "markas_imam", "pos_hutan"):
        AUDIO_SUASANA_BG[_bg] = "amb_kabut_gunung_01"
    for _bg in ("gang_pasar", "pos_jaga_pasar", "jalan_sungai", "kolong_rumah_dinas", "jalan_raya_hutan",
                "rel_mati", "emplasemen", "depo_lokomotif", "dalam_gerbong", "gedung_lantai2",
                "kantor_mayer", "rumah_kosong", "stasiun_tiket"):
        AUDIO_SUASANA_BG[_bg] = "amb_kota_sunyi_01"
    for _bg in ("rumah_dapur", "rumah_teras", "rumah_ruang_tengah", "jalan_pulang", "gedung_perancah",
                "alun_alun_merdeka", "halaman_rumah_lama", "pohon_mangga_sore"):
        AUDIO_SUASANA_BG[_bg] = "amb_desa_siang_01"

    AUDIO_SUASANA_CG = {
        "pengungsi_obor": "amb_malam_desa_01",
        "lautan_api": "amb_api_kota_01",
        "bumi_hangus": "amb_api_kota_01",
        "lindungi_adik": "amb_kabut_gunung_01",
        "cangkang_keong": "amb_kabut_gunung_01",
        "lambaian_kabut": "amb_kabut_gunung_01",
    }

    # Efek suara saat gambar tertentu baru muncul: (tag, awalan atribut atau None) -> efek
    AUDIO_EFEK_GAMBAR = {
        ("efek_kilatan", None): "sfx_ledakan_01",
        ("bg", "gedung_pemerintahan_api"): "sfx_ledakan_01",
        ("bg", "baseh_balai_debu"): "sfx_ledakan_01",
        ("bg", "baseh_lereng_salvo"): "sfx_siulan_meriam_01",
        ("cg", "bumi_hangus"): "sfx_ledakan_01",
        # Peluit kereta keong Adik (Bab 7 dan epilog). Kereta pendek (kereta_keong_1) sengaja tanpa bunyi.
        ("cg", "kereta_keong_3"): "sfx_keong_01",
        ("cg", "kereta_keong_5"): "sfx_keong_01",
        ("cg", "kereta_keong_6"): "sfx_keong_01",
    }
    # Stinger saat kartu bab muncul ("bab1" juga mencakup bab10 dan bab11; kartu babak tidak ikut)
    for _n in range(1, 10):
        AUDIO_EFEK_GAMBAR[("kartu", "bab%d" % _n)] = "stg_bab_01"

    # Volume khusus (1.0 = asli) untuk efek yang diputar di adegan pelan
    AUDIO_VOLUME_EFEK = {"sfx_keong_01": 0.45}

    # Efek suara dari kata di NARASI. (kata, efek, peka huruf besar). Dicek berurutan;
    # satu baris memutar paling banyak satu entri. Efek berupa tuple diputar berurutan; None = tanpa efek.
    AUDIO_EFEK_TEKS = [
        ("menghentikan tembakan", None, False),
        ("satu tembakan peringatan", ("sfx_peringatan_01", "sfx_tembakan_01"), False),
        ("tembakan menghantam seng", ("sfx_peringatan_01", "sfx_tembakan_01"), False),
        ("tembakan", "sfx_tembakan_01", False),
        ("tiga ketukan", ("sfx_ketuk_pintu_01", "sfx_pintu_engsel_01"), False),
        ("diketuk tiga kali", "sfx_ketuk_pintu_01", False),
        ("DUAR!", "sfx_ledakan_01", True),
        ("ledakan", "sfx_ledakan_01", False),
        ("dentuman", "sfx_ledakan_01", False),
        ("siulan", "sfx_siulan_meriam_01", False),
        ("burung hantu", "sfx_burung_hantu_01", False),
        ("radio berderak", "sfx_radio_statis_01", False),
        ("radio kecil", "sfx_radio_statis_01", False),
        ("menyalakan korek", "sfx_api_nyala_01", False),
        ("deru mesin", "sfx_konvoi_truk_01", False),
        ("iring-iringan truk", "sfx_konvoi_truk_01", False),
        ("truk patroli", "sfx_konvoi_truk_01", False),
        ("sepatu bot yang berkeliling", "sfx_konvoi_truk_01", False),
        ("suara sepatu bot", "sfx_konvoi_truk_01", False),
        ("peluit", "sfx_peringatan_01", False),
        ("suara engsel", "sfx_pintu_engsel_01", False),
        ("berderit ketika pintunya", "sfx_pintu_engsel_01", False),
        ("pintu rumah pak tahu terbuka", "sfx_pintu_engsel_01", False),
    ]

    # Efek suara dari renpy.notify() (potongan pesan, huruf kecil). Dicek berurutan.
    AUDIO_EFEK_NOTIFY = [
        ("penjaga terbungkam", "sfx_sergap_ok_01"),
        ("peringatan", "sfx_peringatan_01"),
        ("belum terpenuhi", "sfx_peringatan_01"),
        ("gagal", "sfx_peringatan_01"),
        ("rampasan++", "sfx_notifikasi_positif_01"),
        ("cangkang keong ditemukan", "sfx_notifikasi_positif_01"),
        ("+", "sfx_notifikasi_positif_01"),
        ("quick save complete", "ui_simpan_01"),
    ]

    AUDIO_MENU_UTAMA = "bgm_main_menu_01"
    AUDIO_FADE_MUSIK = 1.5          # SOUND.md: fadeout 1.5 fadein 1.5
    AUDIO_FADE_SUASANA = 1.5
    AUDIO_JEDA_EFEK_SAMA = 1.0      # efek yang sama tidak diputar dua kali dalam 1 detik

    # --- Fungsi dasar ----------------------------------------------------------------------
    _AUDIO_FOLDER = {"bgm": "bgm", "amb": "ambience"}    # sfx_, ui_, dan stg_ di folder sfx

    def audio_file(nama):
        """Jalur file dari nama (awalan jenisnya menentukan folder)."""
        jenis = nama.split("_", 1)[0]
        return "audio/%s/%s.ogg" % (_AUDIO_FOLDER.get(jenis, "sfx"), nama)

    # Save lama masih menyimpan nama berkas tanpa nomor (sebelum 25 Des 2026).
    def _audio_nama_lama(berkas):
        if isinstance(berkas, str) and berkas.startswith("audio/") and not renpy.loadable(berkas):
            baru = berkas.replace("/sfx_ui_click.", "/ui_klik.").replace("/sfx_ui_", "/ui_").replace(".ogg", "_01.ogg")
            if renpy.loadable(baru):
                return baru
        return berkas

    config.audio_filename_callback = _audio_nama_lama

    def audio_ada(nama):
        return bool(nama) and renpy.loadable(audio_file(nama))

    def suara_tombol(nama):
        """Untuk activate_sound tombol. None (tanpa suara) kalau filenya belum ada."""
        return audio_file(nama) if audio_ada(nama) else None

    _audio_efek_waktu = {}

    def efek(nama, channel="audio"):
        import time
        daftar = [n for n in (nama if isinstance(nama, tuple) else (nama,)) if audio_ada(n)]
        if not daftar:
            return
        sekarang = time.time()
        if sekarang - _audio_efek_waktu.get(nama, 0) < AUDIO_JEDA_EFEK_SAMA:
            return
        _audio_efek_waktu[nama] = sekarang
        renpy.music.play([audio_file(n) for n in daftar], channel=channel, loop=False,
                         relative_volume=AUDIO_VOLUME_EFEK.get(daftar[0], 1.0))

    # Langkah kaki minigame: berulang selama bergerak, berhenti saat diam.
    AUDIO_LANGKAH_SCREEN = ("bab3_b3_lari_subuh", "antar_logistik_minigame")
    AUDIO_JEDA_LANGKAH = 0.29       # jeda di akhir berkas supaya irama 4 langkahnya tetap rata

    def langkah(bergerak):
        main = renpy.music.get_playing(channel="langkah")
        if bergerak and not main and audio_ada("sfx_langkah_01"):
            renpy.music.play([audio_file("sfx_langkah_01"), "<silence %.2f>" % AUDIO_JEDA_LANGKAH],
                             channel="langkah", loop=True)
        elif main and not bergerak:
            renpy.music.stop(channel="langkah", fadeout=0.12)

    def _putar_musik(nama, fade, loop=True):
        if audio_ada(nama):
            renpy.music.play(audio_file(nama), channel="music", loop=loop,
                             fadein=fade, fadeout=fade, if_changed=True)

    def _putar_suasana(nama, fade):
        if audio_ada(nama):
            renpy.music.play(audio_file(nama), channel="ambience", loop=True,
                             fadein=fade, fadeout=fade, if_changed=True)
        else:
            renpy.music.stop(channel="ambience", fadeout=fade)

    def musik(nama, fadein=AUDIO_FADE_MUSIK, loop=True):
        """Kunci musik ke `nama` sampai musik_otomatis() dipanggil. loop=False: putar sekali."""
        store._audio_musik_kunci = nama
        store._audio_musik_terakhir = nama
        _putar_musik(nama, fadein, loop)

    def musik_otomatis():
        store._audio_musik_kunci = None
        _audio_perbarui()

    def suasana(nama, fadein=AUDIO_FADE_SUASANA):
        store._audio_suasana_kunci = nama
        store._audio_suasana_terakhir = nama
        _putar_suasana(nama, fadein)

    def suasana_otomatis():
        store._audio_suasana_kunci = None
        _audio_perbarui()

    # --- Pemilihan otomatis ------------------------------------------------------------------
    def _nama_gambar(tag):
        if not renpy.showing(tag):
            return None
        attrs = renpy.get_attributes(tag) or ()
        return "_".join(attrs)

    def _cari_awalan(peta, nama):
        if not nama:
            return None
        if nama in peta:
            return peta[nama]
        for k, v in peta.items():
            if nama.startswith(k):
                return v
        return None

    def _pilih_musik(bg, cg):
        if store._audio_musik_kunci:
            return store._audio_musik_kunci
        for s, nama in AUDIO_MUSIK_SCREEN.items():
            if renpy.get_screen(s):
                return nama
        konteks = store._audio_konteks
        if konteks in AUDIO_KONTEKS_KUAT:
            return AUDIO_MUSIK_KONTEKS.get(konteks)
        return (_cari_awalan(AUDIO_MUSIK_CG, cg)
                or AUDIO_MUSIK_BG.get(bg)
                or AUDIO_MUSIK_KONTEKS.get(konteks))

    def _audio_perbarui():
        # Langkah kaki tidak boleh tertinggal setelah minigame selesai atau menu dibuka
        if not any(renpy.get_screen(s) for s in AUDIO_LANGKAH_SCREEN):
            langkah(False)
        # Lewati di menu utama dan menu game (preferensi, simpan, dll. berjalan di konteks baru)
        if store.main_menu or renpy.context_nesting_level() > 0:
            return
        bg = _nama_gambar("bg")
        cg = _nama_gambar("cg")

        m = _pilih_musik(bg, cg)
        if m and m != store._audio_musik_terakhir:
            store._audio_musik_terakhir = m
            _putar_musik(m, AUDIO_FADE_MUSIK)

        if store._audio_suasana_kunci:
            a = store._audio_suasana_kunci
        elif cg is not None:
            a = _cari_awalan(AUDIO_SUASANA_CG, cg)
        else:
            a = AUDIO_SUASANA_BG.get(bg)
        if a != store._audio_suasana_terakhir:
            store._audio_suasana_terakhir = a
            _putar_suasana(a, AUDIO_FADE_SUASANA)

        tampil = set()
        for (tag, nama), sfx in AUDIO_EFEK_GAMBAR.items():
            sekarang = _nama_gambar(tag)
            if sekarang is not None and (nama is None or sekarang.startswith(nama)):
                kunci = (tag, sekarang)
                tampil.add(kunci)
                if kunci not in store._audio_gambar_tampil:
                    efek(sfx)
        store._audio_gambar_tampil = tampil

    def _audio_label(nama, abnormal):
        for awalan, konteks in AUDIO_LABEL_KONTEKS:
            if nama.startswith(awalan):
                store._audio_konteks = konteks
                break

    def _audio_narasi(event, interact=True, **kwargs):
        # Dipanggil untuk setiap baris say. Hanya narasi (tanpa pembicara) yang memicu efek.
        if event != "begin" or not interact:
            return
        if getattr(store, "_last_say_who", None) is not None:
            return
        teks = getattr(store, "_last_say_what", None) or ""
        if teks == store._audio_teks_terakhir:
            return
        store._audio_teks_terakhir = teks
        kecil = teks.lower()
        for kata, sfx, persis in AUDIO_EFEK_TEKS:
            if (kata in teks) if persis else (kata.lower() in kecil):
                efek(sfx)
                break

    def _audio_notify(pesan):
        kecil = str(pesan).lower()
        for kata, sfx in AUDIO_EFEK_NOTIFY:
            if kata in kecil:
                efek(sfx, channel="sound")
                break
        renpy.display_notify(pesan)

    config.start_interact_callbacks.append(_audio_perbarui)
    config.label_callbacks.append(_audio_label)
    config.all_character_callbacks.append(_audio_narasi)
    config.notify = _audio_notify

    if audio_ada(AUDIO_MENU_UTAMA):
        config.main_menu_music = audio_file(AUDIO_MENU_UTAMA)

default _audio_konteks = None
default _audio_musik_kunci = None
default _audio_suasana_kunci = None
default _audio_musik_terakhir = None
default _audio_suasana_terakhir = None
default _audio_gambar_tampil = set()
default _audio_teks_terakhir = None

# Suara antarmuka (SOUND.md bagian 3 UI): dipasang hanya kalau filenya ada
init 1 python:
    if audio_ada("ui_hover_01"):
        for _s in (style.button, style.choice_button, style.image_button):
            _s.hover_sound = audio_file("ui_hover_01")
    if audio_ada("ui_klik_01"):
        for _s in (style.button, style.choice_button, style.image_button):
            _s.activate_sound = audio_file("ui_klik_01")
    if audio_ada("ui_menu_01"):
        config.enter_sound = audio_file("ui_menu_01")     # saat menu game dibuka (tombol, Esc, klik kanan)
