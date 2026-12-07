## Overlay ekspresi + kostum (layeredimage)
## Sprite hanya punya satu wajah netral, jadi ekspresi ditambahkan sebagai lapisan di atasnya:
##   sedih  = air mata        merona = pipi merona      tegang = keringat dingin
##   muram  = bayangan gelap di dahi                    kaget  = garis kaget di samping kepala
## File: game/images/ekspresi/<tokoh>/. Dibuat dengan design/_tools/make_ekspresi.py.
##
## Contoh:
##   show sumarno sedih at kiri
##   sumarno muram "Kita tidak punya pilihan lain."     # ganti ekspresi sambil bicara
##   show sumarno jelaga tegang at kiri                 # kostum + ekspresi bisa digabung
##   show sumarno -sedih                                # hapus ekspresi (atau: show sumarno netral)
##
## Catatan: wajah dasarnya tetap sama (mis. Adik tetap tersenyum), jadi pilih ekspresi
## yang tidak bertentangan dengan dialog.


layeredimage sumarno:
    group kostum:
        attribute dasar default "images/characters/keluarga/sumarno.png"
        attribute jelaga "images/characters/keluarga/sumarno_jelaga.png"
        attribute penyusup "images/characters/keluarga/sumarno_penyusup.png"
        attribute memikul "images/characters/keluarga/sumarno_memikul.png"
    group ekspresi:
        attribute netral default null
        attribute sedih when dasar "images/ekspresi/sumarno/sumarno_sedih.png"
        attribute merona when dasar "images/ekspresi/sumarno/sumarno_merona.png"
        attribute tegang when dasar "images/ekspresi/sumarno/sumarno_tegang.png"
        attribute muram when dasar "images/ekspresi/sumarno/sumarno_muram.png"
        attribute kaget when dasar "images/ekspresi/sumarno/sumarno_kaget.png"
        attribute sedih when jelaga "images/ekspresi/sumarno/sumarno_jelaga_sedih.png"
        attribute merona when jelaga "images/ekspresi/sumarno/sumarno_jelaga_merona.png"
        attribute tegang when jelaga "images/ekspresi/sumarno/sumarno_jelaga_tegang.png"
        attribute muram when jelaga "images/ekspresi/sumarno/sumarno_jelaga_muram.png"
        attribute kaget when jelaga "images/ekspresi/sumarno/sumarno_jelaga_kaget.png"
        attribute sedih when penyusup "images/ekspresi/sumarno/sumarno_penyusup_sedih.png"
        attribute merona when penyusup "images/ekspresi/sumarno/sumarno_penyusup_merona.png"
        attribute tegang when penyusup "images/ekspresi/sumarno/sumarno_penyusup_tegang.png"
        attribute muram when penyusup "images/ekspresi/sumarno/sumarno_penyusup_muram.png"
        attribute kaget when penyusup "images/ekspresi/sumarno/sumarno_penyusup_kaget.png"
        attribute sedih when memikul "images/ekspresi/sumarno/sumarno_memikul_sedih.png"
        attribute merona when memikul "images/ekspresi/sumarno/sumarno_memikul_merona.png"
        attribute tegang when memikul "images/ekspresi/sumarno/sumarno_memikul_tegang.png"
        attribute muram when memikul "images/ekspresi/sumarno/sumarno_memikul_muram.png"
        attribute kaget when memikul "images/ekspresi/sumarno/sumarno_memikul_kaget.png"

layeredimage ibu:
    always "images/characters/keluarga/ibu.png"
    group ekspresi:
        attribute netral default null
        attribute sedih "images/ekspresi/ibu/ibu_sedih.png"   # air mata
        attribute merona "images/ekspresi/ibu/ibu_merona.png"   # pipi merona
        attribute tegang "images/ekspresi/ibu/ibu_tegang.png"   # keringat dingin
        attribute muram "images/ekspresi/ibu/ibu_muram.png"   # bayangan muram di dahi
        attribute kaget "images/ekspresi/ibu/ibu_kaget.png"   # garis kaget di samping kepala

layeredimage adik:
    always "images/characters/keluarga/adik.png"
    group ekspresi:
        attribute netral default null
        attribute sedih "images/ekspresi/adik/adik_sedih.png"   # air mata
        attribute merona "images/ekspresi/adik/adik_merona.png"   # pipi merona
        attribute tegang "images/ekspresi/adik/adik_tegang.png"   # keringat dingin
        attribute muram "images/ekspresi/adik/adik_muram.png"   # bayangan muram di dahi
        attribute kaget "images/ekspresi/adik/adik_kaget.png"   # garis kaget di samping kepala

layeredimage paman:
    always "images/characters/keluarga/paman.png"
    group ekspresi:
        attribute netral default null
        attribute sedih "images/ekspresi/paman/paman_sedih.png"   # air mata
        attribute merona "images/ekspresi/paman/paman_merona.png"   # pipi merona
        attribute tegang "images/ekspresi/paman/paman_tegang.png"   # keringat dingin
        attribute muram "images/ekspresi/paman/paman_muram.png"   # bayangan muram di dahi
        attribute kaget "images/ekspresi/paman/paman_kaget.png"   # garis kaget di samping kepala

layeredimage komandan:   # Komandan Laskar
    always "images/characters/laskar/komandan.png"
    group ekspresi:
        attribute netral default null
        attribute sedih "images/ekspresi/komandan/komandan_sedih.png"   # air mata
        attribute merona "images/ekspresi/komandan/komandan_merona.png"   # pipi merona
        attribute tegang "images/ekspresi/komandan/komandan_tegang.png"   # keringat dingin
        attribute muram "images/ekspresi/komandan/komandan_muram.png"   # bayangan muram di dahi
        attribute kaget "images/ekspresi/komandan/komandan_kaget.png"   # garis kaget di samping kepala

layeredimage laskar:   # Pasukan Laskar (teman Sumarno)
    always "images/characters/laskar/laskar.png"
    group ekspresi:
        attribute netral default null
        attribute sedih "images/ekspresi/laskar/laskar_sedih.png"   # air mata
        attribute merona "images/ekspresi/laskar/laskar_merona.png"   # pipi merona
        attribute tegang "images/ekspresi/laskar/laskar_tegang.png"   # keringat dingin
        attribute muram "images/ekspresi/laskar/laskar_muram.png"   # bayangan muram di dahi
        attribute kaget "images/ekspresi/laskar/laskar_kaget.png"   # garis kaget di samping kepala

layeredimage mayer:   # Kolonel Jantje Mayer
    always "images/characters/belanda/mayer.png"
    group ekspresi:
        attribute netral default null
        attribute sedih "images/ekspresi/mayer/mayer_sedih.png"   # air mata
        attribute merona "images/ekspresi/mayer/mayer_merona.png"   # pipi merona
        attribute tegang "images/ekspresi/mayer/mayer_tegang.png"   # keringat dingin
        attribute muram "images/ekspresi/mayer/mayer_muram.png"   # bayangan muram di dahi
        attribute kaget "images/ekspresi/mayer/mayer_kaget.png"   # garis kaget di samping kepala


## Kostum Sumarno yang sedang dipakai: "dasar", "jelaga", "penyusup", atau "memikul".
## Sprite muncul otomatis lewat callback di characters.rpy, dan setiap `scene` menghapus
## atribut gambar. Karena itu kostum disimpan di variabel ini dan dipasang ulang setiap kali
## sprite Sumarno ditampilkan, termasuk side image-nya.
##   $ kostum_sumarno = "memikul"
##   sumarno sedih "..."           # ekspresi lewat atribut dialog, kostum ikut otomatis
default kostum_sumarno = "dasar"

init python:
    _KOSTUM_SUMARNO = ("dasar", "jelaga", "penyusup", "memikul")

    def _pasang_kostum_sumarno(name):
        if not any(a in _KOSTUM_SUMARNO for a in name[1:]):
            name = tuple(name) + (getattr(store, "kostum_sumarno", "dasar"),)
        return name

    config.adjust_attributes["sumarno"] = _pasang_kostum_sumarno
