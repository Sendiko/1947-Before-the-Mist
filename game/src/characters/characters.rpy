default _active_right_sprite = None

init -1 python:
    def _make_sprite_callback(tag, side="right"):
        def _cb(event, interact=True, **kwargs):
            global _active_right_sprite
            if event != "begin" or not interact:
                return
            if side == "left":
                if not renpy.showing(tag):
                    renpy.show(tag, at_list=[kiri])
            else:
                if _active_right_sprite and _active_right_sprite != tag and renpy.showing(_active_right_sprite):
                    renpy.hide(_active_right_sprite)
                if not renpy.showing(tag):
                    renpy.show(tag, at_list=[kanan])
                _active_right_sprite = tag
        return _cb

define sumarno = Character("Sumarno", color="#c8ffc8", image="sumarno", callback=_make_sprite_callback("sumarno", "left"))
define ibu = Character("Ibu", color="#ffd6d6", image="ibu", callback=_make_sprite_callback("ibu"))
define adik = Character("Adik", color="#d6e8ff", image="adik", callback=_make_sprite_callback("adik"))
define paman = Character("Paman", color="#e8d6ff", image="paman", callback=_make_sprite_callback("paman"))
define pasukan_laskar = Character("Pasukan Laskar", color="#d6ffd6", image="laskar", callback=_make_sprite_callback("laskar"))
define komandan_laskar = Character("Komandan Laskar", color="#ffe8b3", image="komandan", callback=_make_sprite_callback("komandan"))
define tentara_belanda = Character("Tentara Belanda", color="#d9d9d9", image="soldat", callback=_make_sprite_callback("soldat"))
define kolonel_mayer = Character("Kolonel Mayer", color="#d9d9d9", image="mayer", callback=_make_sprite_callback("mayer"))
define warga_pengungsi = Character("Warga Pengungsi", color="#f0d9b5")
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
define suara_radio = Character("Suara Radio", color="#cccccc")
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
