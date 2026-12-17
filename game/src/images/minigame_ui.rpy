## Kit UI minigame (Referensi C — Peta Kota Terbakar), aset nomor 38–57.
## File ada di game/images/minigame/. Dibuat dengan design/_tools/render_c_minigame_ui.py.
##
## Ren'Py otomatis membuat nama image dari nama file di folder images/, jadi
## semua aset bisa langsung dipakai di screen dengan nama file-nya, misalnya:
##
##   add "penjaga_menoleh"            # ikon status penjaga
##   add "meter_risiko_40"            # meter risiko
##   imagebutton idle "petak_aman" hover "petak_aman_hover" action ...
##
## Screen minigame Babak 2 memakai aset ini langsung (src/main/2_conflict/).
## Fungsi mg_ikon_notify di bawah dipakai screen notify di screens.rpy (ikon rampasan / intel).
## Daftar & saran pemakaian per minigame:
##
## ANTAR LOGISTIK (6_telik_sandi.rpy, screen antar_logistik_minigame)
##   penjaga_membelakangi / penjaga_menoleh / penjaga_melihat  -> state.guard_state away / turning / looking
##   jalur_dasar + pip_kosong / pip_terisi / pip_sekarang      -> state.progress vs state.target_int
##   peringatan_0 / _1 / _2                                    -> state.warnings
##   tombol_spasi / tombol_spasi_tekan                         -> state.is_moving
##
## MENGUPING (menu Tetap/Mundur di Telik Sandi)
##   ikon_telinga, meter_risiko_15 / 40 / 65 / 90
##
## SERGAP PENJAGA (6_guerilla_warfare.rpy, screen sergap_penjaga_minigame)
##   jalur_patroli, penjaga_jalan_kanan(_senter) / penjaga_jalan_kiri(_senter) -> state.direction
##   cincin_merah / cincin_kuning / cincin_hijau  -> state.zone, diperkecil dengan zoom state.ring_remaining
##   ikon_terbungkam, peringatan_*, tombol_spasi
##
## JARAH GERBONG (menu Tetap/Mundur di Penyergapan)
##   gerbong_terkunci / gerbong_terbuka / gerbong_dijarah, meter_risiko_*
##   loot_ransum, loot_susu_sarden, loot_selimut, loot_garam_gula, loot_peti_senapan,
##   loot_beras, loot_obat, loot_kabel, loot_peluru, loot_minyak, loot_jaket_bot,
##   loot_dinamit, loot_dokumen
##
## HUJAN MERIAM (6_lindungi_keluarga.rpy, screen hujan_meriam_minigame)
##   petak_aman / petak_aman_hover / petak_target / petak_terpilih / petak_bahaya (175x88, sama dengan tombol grid)
##   token_ibu / token_adik / token_warga, keong_bercahaya, ledakan_petak
##   ikon_salvo (timer), ikon_terkena (counter Terkena x/2)
##
## BAGI JATAH (screen bagi_jatah_minigame)
##   need_makanan_anak, need_air_bersih, need_obat_luka, need_selimut, need_makanan_lansia, need_obat_darurat
##   token_jatah / token_jatah_pakai, tombol_idle / tombol_hover / tombol_aktif (240x60, untuk Frame)
##
## BAB 7 (7_kabut_menipis.rpy)
##   lokomotif + gerbong_keong_1 .. gerbong_keong_6   -> screen keong_train_panel(shell_count)
##   stat_semangat / stat_keluarga / stat_kewaspadaan -> screen refleksi_stat_panel

# Cincin Sergap: dipakai dengan zoom dinamis, contoh di screen:
#   add ("cincin_" + {"red": "merah", "yellow": "kuning", "green": "hijau"}[state.zone]):
#       align (0.5, 0.5)
#       zoom (0.35 + 0.65 * state.ring_remaining)

transform mg_kedip:
    alpha 1.0
    linear 0.35 alpha 0.45
    linear 0.35 alpha 1.0
    repeat

init python:
    _MG_RAMPASAN = [
        ("ransum", "loot_ransum"), ("susu", "loot_susu_sarden"), ("selimut", "loot_selimut"),
        ("beras", "loot_beras"), ("garam", "loot_garam_gula"), ("senapan", "loot_peti_senapan"),
        ("peluru", "loot_peluru"), ("obat", "loot_obat"), ("kabel", "loot_kabel"),
        ("minyak", "loot_minyak"), ("jaket", "loot_jaket_bot"), ("dinamit", "loot_dinamit"),
        ("dokumen", "loot_dokumen"),
    ]

    def mg_ikon_notify(pesan):
        """Ikon untuk notifikasi Rampasan++/Intel++, atau None."""
        p = pesan.lower()
        if p.startswith("rampasan"):
            for kata, img in _MG_RAMPASAN:
                if kata in p:
                    return img
        elif p.startswith("intel"):
            return "ikon_telinga"
        return None
