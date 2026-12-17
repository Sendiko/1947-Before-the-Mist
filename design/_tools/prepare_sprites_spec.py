"""Salinan SPEC dari prepare_sprites.py + folder sprite di game/images/characters/."""
SPEC = {
    "sumarno": (110, 1250),   # head to knees
    "ibu": (170, 1150),       # full body, a bit shorter
    "adik": (450, 690),       # child, full body
    "paman": (95, 1290),      # head to knees, broad
    "komandan": (100, 1420),  # head to shins
    "laskar": (140, 1500),    # full body (feet fall off-screen)
    "mayer": (70, 1720),      # full body, tall
    # Gelombang C
    "ibu_jamu": (160, 1260),
    "pak_tahu": (130, 1290),
    "mantri_karto": (105, 1390),
    "pak_lurah": (110, 1330),
    "prajurit_tni": (115, 1560),
    "tukang_becak": (110, 1560),
    "soeprapto": (110, 1300),
    "nenek": (250, 1130),
    "ibu_muda": (175, 1330),
    "penjaga_stasiun": (110, 1400),
    # Bab 9
    "tarjo": (110, 1560),
    "pak_guru": (125, 1500),
    # Gelombang D — tentara Belanda
    "sersan_willem": (95, 1190),
    "kopral_pieter": (105, 1150),
    "soldat_hendrik": (110, 1320),
    "kopral_gerrit": (100, 1280),
    "letnan_de_vries": (85, 1380),
    "soldat_jan": (105, 1330),
    "soldat": (95, 1300),
}

FOLDER = {'sumarno': 'keluarga', 'ibu': 'keluarga', 'adik': 'keluarga', 'paman': 'keluarga', 'komandan': 'laskar', 'laskar': 'laskar', 'mayer': 'belanda', 'sersan_willem': 'belanda', 'kopral_pieter': 'belanda', 'soldat_hendrik': 'belanda', 'kopral_gerrit': 'belanda', 'letnan_de_vries': 'belanda', 'soldat_jan': 'belanda', 'soldat': 'belanda', 'ibu_jamu': 'pendukung', 'pak_tahu': 'pendukung', 'mantri_karto': 'pendukung', 'pak_lurah': 'pendukung', 'prajurit_tni': 'pendukung', 'tukang_becak': 'pendukung', 'soeprapto': 'pendukung', 'nenek': 'pendukung', 'ibu_muda': 'pendukung', 'penjaga_stasiun': 'pendukung', 'tarjo': 'pendukung', 'pak_guru': 'pendukung'}

# Varian kostum Sumarno (dibuat dengan prepare_sumarno_varian.py, bukan prepare_sprites.py)
SPEC.update({"sumarno_jelaga": (110, None), "sumarno_penyusup": (150, None), "sumarno_memikul": (110, None)})
FOLDER.update({"sumarno_jelaga": "keluarga", "sumarno_penyusup": "keluarga", "sumarno_memikul": "keluarga"})
