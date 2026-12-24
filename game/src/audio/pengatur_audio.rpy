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
##   $ musik("bgm_aksi_cepat")     # kunci musik ini (pemilihan otomatis berhenti)
##   $ musik_otomatis()            # kembali ke pemilihan otomatis
##   $ suasana("amb_kota_sunyi")   # kunci suasana;  $ suasana_otomatis()
##   $ efek("sfx_langkah")         # putar efek sekali
##   action Function(efek, "sfx_ui_token")   # di screen

init -10 python:
    renpy.music.register_channel("ambience", mixer="sfx", loop=True, tight=True)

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
        "bab1": "bgm_kehidupan",
        "bab2": "bgm_api_malam",
        "bab3": "bgm_api_malam",
        "bab4": "bgm_kehidupan",
        "bab5": "bgm_kabut_stealth",
        "hub": "bgm_main_menu",
        "bab6_kota": "bgm_kabut_stealth",
        "bab6_baseh": "bgm_kehidupan",
        "bab7": "bgm_fajar_harapan",
        "bab8": "bgm_kabut_stealth",
        "bab9": "bgm_kabut_stealth",
        "bab10": "bgm_fajar_harapan",
        "bab11": "bgm_fajar_harapan",
    }

    # Konteks yang musiknya tidak diganti oleh CG / latar (slide sejarah dan epilog)
    AUDIO_KONTEKS_KUAT = {"bab10", "bab11"}

    # Screen yang memakai musik tertentu selama tampil (paling diutamakan)
    AUDIO_MUSIK_SCREEN = {
        "babak2_map_hub": "bgm_main_menu",
        "bab3_b3_lari_subuh": "bgm_aksi_cepat",
        "hujan_meriam_minigame": "bgm_aksi_cepat",
        "bab8_kabur_screen": "bgm_aksi_cepat",
    }

    # CG yang memakai musik tertentu (awalan nama, jadi "kereta_keong" mencakup _1 s.d. _6)
    AUDIO_MUSIK_CG = {
        "makan_malam": "bgm_kehidupan",
        "pengungsi_obor": "bgm_api_malam",
        "lautan_api": "bgm_api_malam",
        "bumi_hangus": "bgm_api_malam",
        "pelukan_ibu": "bgm_kehidupan",
        "mayer_bambu": "bgm_api_malam",
        "lindungi_adik": "bgm_api_malam",
        "cangkang_keong": "bgm_kehidupan",
        "lambaian_kabut": "bgm_kehidupan",
        "peta_karung": "bgm_kabut_stealth",
        "bakul_jamu": "bgm_fajar_harapan",
        "imam": "bgm_fajar_harapan",
        "penutup": "bgm_fajar_harapan",
        "kereta_keong": "bgm_kehidupan",
    }

    # Latar yang selalu memakai musik tertentu, apa pun babnya (kecuali konteks kuat)
    AUDIO_MUSIK_BG = {}
    for _bg in ("rumah_ruang_tengah_api", "jalan_desa_api", "gudang_tua", "stasiun_tiket_api",
                "stasiun_terbakar", "gedung_pemerintahan_api", "lereng_lautan_api", "lautan_api",
                "alun_alun_konvoi", "baseh_balai_debu", "baseh_lereng_salvo"):
        AUDIO_MUSIK_BG[_bg] = "bgm_api_malam"
    for _bg in ("rumah_dapur", "rumah_teras", "rumah_ruang_tengah", "baseh_dapur", "baseh_dapur_senja",
                "baseh_balai", "baseh_tenda", "baseh_tenda_senja", "baseh_tenda_subuh"):
        AUDIO_MUSIK_BG[_bg] = "bgm_kehidupan"
    for _bg in ("tebing_subuh", "tebing_subuh_siluet", "markas_imam"):
        AUDIO_MUSIK_BG[_bg] = "bgm_fajar_harapan"

    # Suara suasana per latar (SOUND.md bagian 2). Latar yang tidak ada di sini = suasana berhenti.
    AUDIO_SUASANA_BG = {}
    for _bg in ("rumah_teras_senja", "rumah_ruang_tengah_malam", "jalan_setapak_obor", "parit_bambu",
                "markas_malam", "markas_luar", "surau_tua", "rumah_pak_tahu", "tebing_senja",
                "tebing_senja_siluet", "gedung_pemerintahan"):
        AUDIO_SUASANA_BG[_bg] = "amb_malam_desa"
    for _bg in ("rumah_ruang_tengah_api", "jalan_desa_api", "gudang_tua", "stasiun_tiket_api",
                "stasiun_terbakar", "gedung_pemerintahan_api", "lereng_lautan_api", "lautan_api",
                "alun_alun_konvoi"):
        AUDIO_SUASANA_BG[_bg] = "amb_api_kota"
    for _bg in ("baseh_dapur", "baseh_dapur_senja", "baseh_balai", "baseh_balai_debu", "baseh_tenda",
                "baseh_tenda_senja", "baseh_tenda_subuh", "baseh_lereng", "baseh_lereng_salvo",
                "tebing_subuh", "tebing_subuh_siluet", "jalan_berkabut", "kabut_menelan_jalan",
                "markas_subuh", "markas_imam", "pos_hutan"):
        AUDIO_SUASANA_BG[_bg] = "amb_kabut_gunung"
    for _bg in ("gang_pasar", "pos_jaga_pasar", "jalan_sungai", "kolong_rumah_dinas", "jalan_raya_hutan",
                "rel_mati", "emplasemen", "depo_lokomotif", "dalam_gerbong", "gedung_lantai2",
                "kantor_mayer", "rumah_kosong", "stasiun_tiket"):
        AUDIO_SUASANA_BG[_bg] = "amb_kota_sunyi"

    AUDIO_SUASANA_CG = {
        "pengungsi_obor": "amb_malam_desa",
        "lautan_api": "amb_api_kota",
        "bumi_hangus": "amb_api_kota",
        "lindungi_adik": "amb_kabut_gunung",
        "cangkang_keong": "amb_kabut_gunung",
        "lambaian_kabut": "amb_kabut_gunung",
    }

    # Efek suara saat gambar tertentu baru muncul: (tag, awalan atribut atau None) -> efek
    AUDIO_EFEK_GAMBAR = {
        ("efek_kilatan", None): "sfx_ledakan",
        ("bg", "gedung_pemerintahan_api"): "sfx_ledakan",
        ("bg", "baseh_balai_debu"): "sfx_ledakan",
        ("bg", "baseh_lereng_salvo"): "sfx_siulan_meriam",
        ("cg", "bumi_hangus"): "sfx_ledakan",
    }

    # Efek suara dari kata di NARASI. (kata, efek, peka huruf besar). Dicek berurutan;
    # satu baris memutar paling banyak satu efek.
    AUDIO_EFEK_TEKS = [
        ("DUAR!", "sfx_ledakan", True),
        ("ledakan", "sfx_ledakan", False),
        ("dentuman", "sfx_ledakan", False),
        ("siulan", "sfx_siulan_meriam", False),
        ("burung hantu", "sfx_burung_hantu", False),
        ("radio berderak", "sfx_radio_statis", False),
        ("radio kecil", "sfx_radio_statis", False),
        ("menyalakan korek", "sfx_api_nyala", False),
        ("deru mesin", "sfx_konvoi_truk", False),
        ("iring-iringan truk", "sfx_konvoi_truk", False),
        ("truk patroli", "sfx_konvoi_truk", False),
        ("sepatu bot yang berkeliling", "sfx_konvoi_truk", False),
        ("suara sepatu bot", "sfx_konvoi_truk", False),
        ("peluit", "sfx_peringatan", False),
    ]

    # Efek suara dari renpy.notify() (potongan pesan, huruf kecil). Dicek berurutan.
    AUDIO_EFEK_NOTIFY = [
        ("penjaga terbungkam", "sfx_sergap_ok"),
        ("peringatan", "sfx_peringatan"),
        ("belum terpenuhi", "sfx_peringatan"),
        ("gagal", "sfx_peringatan"),
        ("rampasan++", "sfx_notifikasi_positif"),
        ("cangkang keong ditemukan", "sfx_notifikasi_positif"),
        ("+", "sfx_notifikasi_positif"),
    ]

    AUDIO_MENU_UTAMA = "bgm_main_menu"
    AUDIO_FADE_MUSIK = 1.5          # SOUND.md: fadeout 1.5 fadein 1.5
    AUDIO_FADE_SUASANA = 1.5
    AUDIO_JEDA_EFEK_SAMA = 1.0      # efek yang sama tidak diputar dua kali dalam 1 detik

    # --- Fungsi dasar ----------------------------------------------------------------------
    _AUDIO_FOLDER = {"bgm": "bgm", "amb": "ambience", "sfx": "sfx"}

    def audio_file(nama):
        """Jalur file dari nama (awalan bgm_/amb_/sfx_ menentukan foldernya)."""
        jenis = nama.split("_", 1)[0]
        return "audio/%s/%s.ogg" % (_AUDIO_FOLDER.get(jenis, "sfx"), nama)

    def audio_ada(nama):
        return bool(nama) and renpy.loadable(audio_file(nama))

    _audio_efek_waktu = {}

    def efek(nama, channel="audio"):
        import time
        if not audio_ada(nama):
            return
        sekarang = time.time()
        if sekarang - _audio_efek_waktu.get(nama, 0) < AUDIO_JEDA_EFEK_SAMA:
            return
        _audio_efek_waktu[nama] = sekarang
        renpy.music.play(audio_file(nama), channel=channel, loop=False)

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
    if audio_ada("sfx_ui_hover"):
        for _s in (style.button, style.choice_button, style.image_button):
            _s.hover_sound = audio_file("sfx_ui_hover")
    if audio_ada("sfx_ui_click"):
        for _s in (style.button, style.choice_button, style.image_button):
            _s.activate_sound = audio_file("sfx_ui_click")
