## Side image: potret kecil di kiri textbox saat tokoh bicara.
## File: game/images/side/side_<nama>.png (324x374, kartu kertas gaya C + bayangan).
## Dibuat dari sprite dengan design/_tools/make_side_images.py.
##
## Cara kerja: tiap Character dihubungkan ke tag sprite-nya (bagian init di bawah), jadi
## characters.rpy tidak perlu diubah. Side image hanya muncul kalau sprite tokoh itu
## TIDAK sedang tampil di layar (mis. saat CG, minigame, narasi gelap, atau tokoh di luar layar).
## Kalau ingin selalu tampil, ubah config.side_image_only_not_showing menjadi False.

# Potret Sumarno mengikuti kostum yang sedang dipakai (variabel kostum_sumarno, lihat ekspresi.rpy)
image side sumarno = ConditionSwitch(
    "kostum_sumarno == 'jelaga'", "images/side/side_sumarno_jelaga.png",
    "kostum_sumarno == 'penyusup'", "images/side/side_sumarno_penyusup.png",
    "kostum_sumarno == 'memikul'", "images/side/side_sumarno_memikul.png",
    "True", "images/side/side_sumarno.png",
    predict_all=True)
image side sumarno jelaga = "images/side/side_sumarno_jelaga.png"      # ikut varian kostum yang sedang dipakai
image side sumarno penyusup = "images/side/side_sumarno_penyusup.png"
image side sumarno memikul = "images/side/side_sumarno_memikul.png"
image side ibu = "images/side/side_ibu.png"
image side adik = "images/side/side_adik.png"
image side paman = "images/side/side_paman.png"
image side komandan = "images/side/side_komandan.png"
image side laskar = "images/side/side_laskar.png"
image side mayer = "images/side/side_mayer.png"
image side ibu_jamu = "images/side/side_ibu_jamu.png"
image side pak_tahu = "images/side/side_pak_tahu.png"
image side mantri_karto = "images/side/side_mantri_karto.png"
image side pak_lurah = "images/side/side_pak_lurah.png"
image side prajurit_tni = "images/side/side_prajurit_tni.png"
image side tukang_becak = "images/side/side_tukang_becak.png"
image side soeprapto = "images/side/side_soeprapto.png"
image side nenek = "images/side/side_nenek.png"
image side ibu_muda = "images/side/side_ibu_muda.png"
image side penjaga_stasiun = "images/side/side_penjaga_stasiun.png"
image side sersan_willem = "images/side/side_sersan_willem.png"
image side kopral_pieter = "images/side/side_kopral_pieter.png"
image side soldat_hendrik = "images/side/side_soldat_hendrik.png"
image side kopral_gerrit = "images/side/side_kopral_gerrit.png"
image side letnan_de_vries = "images/side/side_letnan_de_vries.png"
image side soldat_jan = "images/side/side_soldat_jan.png"
image side soldat = "images/side/side_soldat.png"

define config.side_image_only_not_showing = True

transform side_image_pos:
    xanchor 0.0 xpos 30
    yanchor 1.0 ypos 1064

# Hubungkan Character (characters.rpy) ke tag sprite. Berjalan setelah semua `define`.
init 1 python:
    _side_tag = {
        "sumarno": "sumarno", "ibu": "ibu", "adik": "adik", "paman": "paman",
        "pasukan_laskar": "laskar", "pejuang": "laskar", "komandan_laskar": "komandan",
        "kolonel_mayer": "mayer", "ibu_jamu": "ibu_jamu", "pak_tahu": "pak_tahu",
        "mantri_karto": "mantri_karto", "pak_lurah": "pak_lurah", "prajurit_tni": "prajurit_tni",
        "tukang_becak": "tukang_becak", "soeprapto": "soeprapto", "nenek": "nenek",
        "ibu_muda": "ibu_muda", "penjaga_stasiun": "penjaga_stasiun",
        "sersan_willem": "sersan_willem", "kopral_pieter": "kopral_pieter", "hendrik": "soldat_hendrik",
        "kopral_gerrit": "kopral_gerrit", "letnan_de_vries": "letnan_de_vries", "soldat_jan": "soldat_jan",
        "tentara_belanda": "soldat", "soldat": "soldat", "soldat_dirk": "soldat",
        "soldat_bram": "soldat", "kopral_maarten": "soldat",
    }
    # Selama CG tampil, callback sprite (characters.rpy) dilewati supaya sprite tidak menutupi
    # ilustrasi. Tokoh yang bicara tampil sebagai side image.
    def _lewati_saat_cg(f):
        def _cb(event, *args, **kwargs):
            if renpy.showing("cg"):
                return
            return f(event, *args, **kwargs)
        return _cb

    for _var, _tag in _side_tag.items():
        _c = getattr(store, _var, None)
        if _c is None:
            continue
        if getattr(_c, "image_tag", None) is None:
            _c.image_tag = _tag
        _cb_asli = _c.display_args.get("callback")
        if callable(_cb_asli) and not getattr(_cb_asli, "_lewati_cg", False):
            _baru = _lewati_saat_cg(_cb_asli)
            _baru._lewati_cg = True
            _c.display_args["callback"] = _baru
