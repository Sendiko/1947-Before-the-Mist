default _active_left_sprite = None
default _active_right_sprite = None
default _sumarno_kostum = "dasar"
default _sprites_suppressed = False

transform sprite_bicara:
    xanchor 0.5
    yanchor 1.0
    easein 0.18 zoom 0.88 matrixcolor TintMatrix("#ffffff") * BrightnessMatrix(0.0)
    block:
        ease 0.35 yoffset -4
        ease 0.35 yoffset 0
        pause 0.12
        repeat

transform sprite_aktif_diam:
    xanchor 0.5
    yanchor 1.0
    ease 0.15 zoom 0.88 yoffset 0 matrixcolor TintMatrix("#ffffff") * BrightnessMatrix(0.0)

transform sprite_diam:
    xanchor 0.5
    yanchor 1.0
    ease 0.18 zoom 0.84 yoffset 0 matrixcolor TintMatrix("#6a6a72") * BrightnessMatrix(-0.12)

init -1 python:
    _SUMARNO_COSTUMES = ("dasar", "jelaga", "penyusup", "memikul")

    def set_sumarno_kostum(kostum="dasar"):
        global _sumarno_kostum
        _sumarno_kostum = kostum
        if renpy.showing("sumarno"):
            renpy.show(("sumarno", kostum))

    def _auto_sprites_blocked():
        return bool(_sprites_suppressed or renpy.showing("cg") or renpy.showing("kartu"))

    def _dim_all_sprites_callback(event, interact=True, **kwargs):
        if event != "begin" or not interact or _auto_sprites_blocked():
            return
        if _active_left_sprite and renpy.showing(_active_left_sprite):
            renpy.show(_active_left_sprite, at_list=[kiri, sprite_diam], zorder=1)
        if _active_right_sprite and renpy.showing(_active_right_sprite):
            renpy.show(_active_right_sprite, at_list=[kanan, sprite_diam], zorder=1)

    def _make_sprite_callback(tag, side="right"):
        def _cb(event, interact=True, **kwargs):
            global _active_left_sprite, _active_right_sprite
            if not interact:
                return
            if _auto_sprites_blocked():
                return
            pos = kiri if side == "left" else kanan

            if event == "begin":
                already_showing = renpy.showing(tag)
                show_spec = tag
                if not already_showing:
                    say_attrs = list(getattr(renpy, "get_say_attributes", lambda: None)() or ())
                    if tag == "sumarno" and _sumarno_kostum and _sumarno_kostum != "dasar":
                        if not any(a in _SUMARNO_COSTUMES for a in say_attrs):
                            say_attrs.insert(0, _sumarno_kostum)
                    if say_attrs:
                        show_spec = (tag,) + tuple(say_attrs)

                if side == "left":
                    if _active_left_sprite and _active_left_sprite != tag and renpy.showing(_active_left_sprite):
                        renpy.hide(_active_left_sprite)
                    renpy.show(show_spec, at_list=[kiri, sprite_bicara], zorder=2)
                    _active_left_sprite = tag
                    if _active_right_sprite and renpy.showing(_active_right_sprite):
                        renpy.show(_active_right_sprite, at_list=[kanan, sprite_diam], zorder=1)
                else:
                    if _active_right_sprite and _active_right_sprite != tag and renpy.showing(_active_right_sprite):
                        renpy.hide(_active_right_sprite)
                    renpy.show(show_spec, at_list=[kanan, sprite_bicara], zorder=2)
                    _active_right_sprite = tag
                    if _active_left_sprite and renpy.showing(_active_left_sprite):
                        renpy.show(_active_left_sprite, at_list=[kiri, sprite_diam], zorder=1)
            elif event == "slow_done":
                if renpy.showing(tag):
                    renpy.show(tag, at_list=[pos, sprite_aktif_diam], zorder=2)
        return _cb

define narrator = Character(None, callback=_dim_all_sprites_callback)
define sumarno = Character("Sumarno", color="#c8ffc8", image="sumarno", callback=_make_sprite_callback("sumarno", "left"))
define ibu = Character("Ibu", color="#ffd6d6", image="ibu", callback=_make_sprite_callback("ibu"))
define adik = Character("Adik", color="#d6e8ff", image="adik", callback=_make_sprite_callback("adik"))
define paman = Character("Paman", color="#e8d6ff", image="paman", callback=_make_sprite_callback("paman"))
define pasukan_laskar = Character("Pasukan Laskar", color="#d6ffd6", image="laskar", callback=_make_sprite_callback("laskar"))
define komandan_laskar = Character("Komandan Laskar", color="#ffe8b3", image="komandan", callback=_make_sprite_callback("komandan"))
define tentara_belanda = Character("Tentara Belanda", color="#d9d9d9", image="soldat", callback=_make_sprite_callback("soldat"))
define kolonel_mayer = Character("Kolonel Mayer", color="#d9d9d9", image="mayer", callback=_make_sprite_callback("mayer"))
define warga_pengungsi = Character("Warga Pengungsi", color="#f0d9b5", callback=_dim_all_sprites_callback)
define ibu_jamu = Character("Ibu Jamu", color="#f5d6a6", image="ibu_jamu", callback=_make_sprite_callback("ibu_jamu"))
define tukang_becak = Character("Tukang Becak", color="#d6f0e8", image="tukang_becak", callback=_make_sprite_callback("tukang_becak"))
define sersan_willem = Character("Sersan Willem", color="#d9d9d9", image="sersan_willem", callback=_make_sprite_callback("sersan_willem"))
define kopral_pieter = Character("Kopral Pieter", color="#d9d9d9", image="kopral_pieter", callback=_make_sprite_callback("kopral_pieter"))
define hendrik = Character("Hendrik", color="#d9d9d9", image="soldat_hendrik", callback=_make_sprite_callback("soldat_hendrik"))
define kopral_gerrit = Character("Kopral Gerrit", color="#d9d9d9", image="kopral_gerrit", callback=_make_sprite_callback("kopral_gerrit"))
define mantri_karto = Character("Mantri Karto", color="#f0d9b5", image="mantri_karto", callback=_make_sprite_callback("mantri_karto"))
define letnan_de_vries = Character("Letnan de Vries", color="#d9d9d9", image="letnan_de_vries", callback=_make_sprite_callback("letnan_de_vries"))
define soldat_jan = Character("Soldat Jan", color="#d9d9d9", image="soldat_jan", callback=_make_sprite_callback("soldat_jan"))
define pak_tahu = Character("Pak Tahu", color="#f0d9b5", image="pak_tahu", callback=_make_sprite_callback("pak_tahu"))
define pejuang = Character("Pejuang", color="#d6ffd6", image="laskar", callback=_make_sprite_callback("laskar"))
define laskar_terluka = Character("Laskar Terluka", color="#f0d9b5", image="laskar", callback=_make_sprite_callback("laskar"))
define prajurit_tni = Character("Prajurit TNI", color="#d6ffd6", image="prajurit_tni", callback=_make_sprite_callback("prajurit_tni"))
define soldat_dirk = Character("Soldat Dirk", color="#d9d9d9", image="soldat", callback=_make_sprite_callback("soldat"))
define soldat_bram = Character("Soldat Bram", color="#d9d9d9", image="soldat", callback=_make_sprite_callback("soldat"))
define kopral_maarten = Character("Kopral Maarten", color="#d9d9d9", image="soldat", callback=_make_sprite_callback("soldat"))
define soldat = Character("Soldat", color="#d9d9d9", image="soldat", callback=_make_sprite_callback("soldat"))
define pak_lurah = Character("Pak Lurah", color="#f0d9b5", image="pak_lurah", callback=_make_sprite_callback("pak_lurah"))
define soeprapto = Character("Soeprapto", color="#b8e6ff", image="soeprapto", callback=_make_sprite_callback("soeprapto"))
define suara_radio = Character("Suara Radio", color="#cccccc", callback=_dim_all_sprites_callback)
define nenek = Character("Nenek", color="#f0d9b5", image="nenek", callback=_make_sprite_callback("nenek"))
define ibu_muda = Character("Ibu Muda", color="#f0d9b5", image="ibu_muda", callback=_make_sprite_callback("ibu_muda"))
define penjaga_stasiun = Character("Penjaga Stasiun", color="#f0d9b5", image="penjaga_stasiun", callback=_make_sprite_callback("penjaga_stasiun"))

transform character_left:
    xalign 0.0
    yoffset 456
    xoffset 156

transform character_right:
    xalign 1.0
    yoffset 456
    xoffset -156
