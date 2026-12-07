label night_knock:
    scene kartu bab2 with fade
    pause 1.8

    scene bg rumah_ruang_tengah_malam with fade
    show efek_vignette zorder 5
    "Malam itu, suara jangkrik terdengar di antara kebun yang rimbun. Sumarno terbangun ketika waktu tahajud tiba."
    sumarno "Loh? Paman di mana? Perasaan tadi Paman tidur di ruang tamu."
    sumarno "Ah, mungkin sedang ronda. Nanti juga pulang sendiri. Salat dulu saja."

    scene bg rumah_ruang_tengah_api with Dissolve(2.0)
    show efek_langit_api zorder 5 at api_berkedip
    "Setelah selesai salat, warna oranye tampak di antara gorden jendela. Paman datang tergesa-gesa dari pintu depan."
    paman tegang "Eh, No, sudah bangun?"
    sumarno kaget "Iya, Paman. Baru salat tahajud. Di luar ada apa? Kebakaran?"
    paman muram "No, dengarkan baik-baik. Jangan panik. Belanda sudah mulai mendekati Purwokerto."
    paman tegang "Sekarang bangunkan Ibu dan Adik. Bantu mereka membawa barang berharga. Kita bersiap untuk evakuasi."
    sumarno kaget "Hah, evakuasi? Ke mana, Paman? Terus nanti kota kita bagaimana? Ada pasukan laskar?"
    paman tegang "Sudah tanya-tanya nanti saja! Kita harus pergi sekarang!"

    "Sumarno membangunkan Ibu dan Adik. Di luar, keadaan semakin ricuh dan teriakan terdengar di mana-mana."
    sumarno tegang "Bu, bangun, yuk. Kita harus pergi sekarang."
    ibu kaget "Hah? Pergi? Ada apa? Mau ke mana?"
    sumarno "Belanda, Bu. Kita harus pergi sekarang. Nanti kita dibantu Paman."
    ibu tegang "Adik, ayo bangun. Taruh baju-bajumu di tas."
    adik kaget "Kenapa, Bu?"
    ibu "Nanti Ibu jelaskan. Yuk, bangun dulu. Kita bersiap pergi."

    scene bg jalan_desa_api with fade
    show figuran kerumunan_pengungsi at figuran_api
    show efek_langit_api zorder 5 at api_berkedip
    "Mereka meninggalkan rumah dan menyusuri jalan desa menuju lereng Gunung Slamet."
    paman tegang "Barang-barang sudah semua, Dek? No?"
    ibu tegang "Sudah."
    sumarno tegang "Sudah, Paman."
    paman "Ikuti Paman. Di lereng Gunung Slamet sudah ada posko evakuasi."
    pasukan_laskar tegang "No! Keluarga aman? Sudah tahu arahan evakuasi?"
    sumarno "Iya! Ke arah lereng Gunung Slamet, kan?"
    pasukan_laskar "Iya. Di sana sudah ada papan tanda jalan, ikuti saja. Sekarang kami sedang menyiapkan bumi hangus sebelum pasukan Belanda datang. Mau ikut?"
    paman muram "No! Sudah, tidak usah aneh-aneh kamu!"

    menu:
        "Memastikan Ibu dan Adik selamat sampai posko.":
            $ ikatan_keluarga += 1
            $ renpy.notify("Ikatan Keluarga++")
            jump with_uncle
        "Bergabung dengan pasukan laskar untuk mempertahankan kota.":
            $ semangat_juang += 1
            $ renpy.notify("Semangat Juang++")
            jump with_laskar