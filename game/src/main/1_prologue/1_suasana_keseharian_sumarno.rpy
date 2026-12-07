
label before_conflict:

    $ set_sumarno_kostum("dasar")
    scene kartu babak1 with fade
    pause 1.8
    scene kartu bab1 with dissolve
    pause 1.8

    scene gedung soetedja with fade
    show kartu tanggal_purwokerto_1947 zorder 15 with dissolve
    "Suatu hari yang indah di Purwokerto, tahun 1947."
    "Warga-warga sibuk dengan keperluan mereka sendiri: berjualan, berangkat ke kantor, membeli barang di pasar, dan lainnya."
    hide kartu with dissolve

    scene bg rumah_dapur with dissolve
    "Di dapur sederhana rumahnya, Sumarno membantu Ibu sebelum memulai hari."

    ibu "Sudah pulang kamu, No? Taruh kayunya di pojok situ. Adikmu dari tadi menanyakan kapan kamu mau buatkan layangan."
    adik merona "Yeyyy kakak sudah pulanggg!"
    show prop koran_nica zorder 10 at prop_tengah with dissolve
    sumarno muram "Bu... koran hari ini bilang perundingan gagal lagi. NICA sudah mendarat di pelabuhan utara. Anak-anak di alun-alun mulai mengumpulkan bambu runcing."
    hide prop with dissolve
    ibu muram "Biar orang-orang di pusat yang mengurus itu, No. Sekarang tugasmu adalah membantu Ibu. Temani adik main, Ibu mau menyelesaikan makanan untuk dagangan besok."
    show prop keong1 zorder 10 at prop_kecil with dissolve
    sumarno netral "Maaf, Dik. Ayo, Mas Marno bantu bikin kereta apinya lagi. Yang ini gerbong batubaranya, ya?"
    adik netral "Iya, Kak!"
    hide prop with dissolve

    scene bg rumah_teras with dissolve
    "Siang harinya, Paman datang membawa persediaan dari desa sebelah."
    paman "No! Kamu di mana? Bantu Paman angkat ini, No."
    sumarno "Apa ini, Paman? Beras lagi?"
    paman "Singkong dan sedikit gula merah dari desa sebelah. Buat persediaan ibumu. Keadaan di pasar sudah mulai tidak karuan. Banyak pedagang yang tutup lebih awal."
    sumarno tegang "Paman habis dari alun-alun kota? Apa iya pendaftaran laskar pelajar sudah dibuka?"
    paman muram "Buang jauh-jauh pikiran itu, No. Kasihan ibumu, adikmu masih kecil. Kalau kamu kenapa-kenapa di garis depan, siapa yang melindungi mereka di sini?"
    paman netral "Berikan ini pada adikmu. Paman mau bicara sebentar dengan ibumu di dalam."

    scene cg makan_malam with dissolve
    "Menjelang senja, mereka duduk di tikar pandan sambil menikmati teh hangat, singkong rebus, dan mendoan."
    ibu "Gimana, Mas, tadi di pasar? Sumarno bilang Mas sampai ke pasar desa sebelah?"
    paman "Lumayan capek, Dek. Agak sulit mencari beras dan gula merah. Banyak yang sudah habis, jadi harus cari ke desa sebelah. Harganya pun ikut naik."
    sumarno "Tadi Paman sampai ke pasar mana? Ajibarang?"
    paman "Iya, No. Paman baru ketemu beras di sana."
    adik "Wih, Paman asyik ya bisa jalan-jalan ke desa sebelah. Adik mau juga dongggg."
    paman "Besok ya, kalau Adik sudah besar kita jalan-jalan keliling kota bersama."
    ibu "Gimana, Mas? Kurang tidak singkongnya? Aku rebuskan lagi kalau mau."
    paman "Tidak usah, Dek, Mas sudah kenyang. Enak sekali mendoan dan sambal kecapnya. No, bantu Paman membereskan barang-barang di luar. Kita siap-siap menutup rumah malam ini."
    scene bg rumah_teras_senja with dissolve
    sumarno netral "Oke, Paman!"

    jump night_knock