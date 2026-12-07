default chapter_2_route = "unknown"

label warga_melawan_penjajah_belanda:
    scene kartu bab4 with fade
    pause 1.8

    if chapter_2_route == "with_laskar":
        $ set_sumarno_kostum("jelaga")
    else:
        $ set_sumarno_kostum("dasar")

    scene bg baseh_dapur with fade
    show figuran barisan_pengungsi_jauh at figuran_kabut
    show efek_kabut3 at kabut_geser(90.0)
    "Matahari terbit di balik kabut tebal. Asap hitam dari kota masih terlihat di kejauhan, tipis dan menggantung seperti kain lusuh."
    "Di dapur umum, para ibu membagikan bubur encer. Tidak ada yang berbicara banyak."

    adik "Kak, makan. Kata Ibu kalau tidak makan nanti sakit."
    sumarno "(Tersenyum tipis) Iya, Dik. Terima kasih."
    show prop keong1 zorder 10 at prop_kecil with dissolve
    "Adik duduk di sampingnya, menyusun cangkang keong di atas tanah. Hanya ada satu cangkang, jadi kereta apinya tidak bisa bergerak."
    adik sedih "Kak, kita pulang kapan?"
    sumarno muram "Nanti, Dik. Kalau semuanya sudah aman."
    hide prop with dissolve

    if chapter_2_route == "with_uncle":
        "Tangannya mengepal di atas lutut. Ia selamat, tapi teman-temannya mungkin masih di sana. Rasa bersalah itu belum pergi."
    elif chapter_2_route == "with_laskar":
        "Ia menatap telapak tangannya yang masih menghitam oleh jelaga. Bau bensin belum hilang meski sudah dicuci. Ia tidak berani menatap Ibu terlalu lama."

    paman tegang "Semua kumpul! Ada kabar dari bawah!"

    scene bg alun_alun_konvoi with dissolve
    show figuran barisan_tentara
    "Iring-iringan truk dan jip Belanda memasuki alun-alun Purwokerto. Tidak ada sambutan, tidak ada perlawanan. Yang ada hanya puing hitam, bau hangus, dan asap yang masih mengepul dari Gedung Pemerintahan."
    "Kolonel Jantje Mayer turun dari jipnya. Sepatu botnya menginjak abu. Ia menatap sekeliling tanpa ekspresi."
    tentara_belanda "Kolonel, stasiun, jembatan, dan gedung pemerintahan semuanya hancur. Tidak ada yang bisa dipakai."
    kolonel_mayer muram "(Pelan, dingin) Mereka tidak meninggalkan kita kota. Mereka meninggalkan kita kuburan."
    scene cg mayer_bambu with dissolve
    "Ia mengambil sepotong bambu runcing yang hangus dari tanah, memutarnya di tangan, lalu mematahkannya."
    kolonel_mayer "Orang-orang yang membakar kota ini belum jauh. Geledah setiap rumah. Setiap sumur. Setiap lumbung. Saya mau mereka ditemukan sebelum malam."
    tentara_belanda "Dan para pengungsi di lereng gunung, Kolonel?"
    "Mayer menoleh ke arah Gunung Slamet yang tertutup kabut."
    kolonel_mayer "Artileri kita sudah tiba. Biarkan gunung itu tahu kita ada di sini."

    scene bg baseh_balai with dissolve
    show figuran kerumunan_pengungsi at figuran_kabut
    "Para pengungsi berkerumun di depan balai bambu. Paman naik ke atas bangku kayu, napasnya masih belum teratur. Sumarno berdiri di barisan depan, Adik menggenggam ujung bajunya."
    paman tegang "Dengar semua! Belanda sudah masuk Purwokerto siang ini."
    "Bisik-bisik menyebar di antara kerumunan. Seorang ibu menutup mulutnya dengan jarik."
    warga_pengungsi "Pak, bagaimana rumah kami? Sawah kami?"
    paman muram "Kota sudah jadi abu, Bu. Mereka tidak menemukan apa-apa yang bisa dipakai. Tapi mereka sedang menggeledah rumah-rumah, satu per satu. Dan mereka membawa meriam."
    "Sebuah siulan panjang membelah udara."
    paman kaget "TIARAP! SEMUA MASUK KOLONG BALAI!"
    show efek_kilatan zorder 5 at kilat
    scene bg baseh_balai_debu with vpunch
    show efek_debu zorder 5 at debu_turun
    "DUAR! Tanah di lereng bawah posko meledak. Atap anyaman bambu bergetar, debu berjatuhan. Jeritan pecah di mana-mana. Sumarno menerjang Adik dan menutup tubuh kecil itu dengan badannya."
    scene cg lindungi_adik with dissolve
    "Dua dentuman lagi menyusul, makin dekat, lalu semuanya hening. Hanya ada suara bayi menangis dan batuk-batuk di antara debu."
    adik "Kak... itu bukan lampion lagi ya?"
    sumarno "(Pelan) Bukan, Dik."
    "Ibu merangkak mendekat, memeluk keduanya sekaligus. Tangannya gemetar hebat, tapi ia tidak menangis."

    $ set_sumarno_kostum("dasar")
    scene bg baseh_tenda_senja with dissolve
    show figuran barisan_pengungsi_jauh at figuran_kabut
    show efek_kabut3 at kabut_geser(90.0)
    "Sore menjelang senja. Kabut tipis mulai turun dari puncak gunung."
    "Para pengungsi memperbaiki tenda yang roboh. Sumarno memanggul sebatang bambu patah, tapi pandangannya kosong ke arah kota."
    paman "Ikut Paman sebentar, No."
    scene bg baseh_dapur_senja with dissolve
    show efek_kabut3 at kabut_geser(90.0)
    show efek_kabut2 at kabut_geser(60.0)
    "Mereka berjalan ke belakang dapur umum, tempat kabut lebih pekat dan suara orang jauh teredam."
    paman muram "Semalam Paman bicara dengan Pak Lurah dan seorang utusan TNI. Pasukan kita mundur ke utara, dan mereka sedang membangun pertahanan di perbukitan. Tapi mereka buta soal kota. Tidak ada yang tahu ke mana Belanda bergerak, di mana mereka menaruh pos, kapan patroli lewat."
    sumarno kaget "Maksud Paman...?"
    paman netral "Mereka butuh mata di dalam kota. Orang yang hafal gang, lumbung, dan sumur. Orang yang bisa membawa makanan ke hutan tanpa ketahuan."
    sumarno muram "Paman yang dulu melarang Marno. Paman bilang siapa yang akan melindungi Ibu dan Adik kalau Marno kenapa-kenapa."
    paman muram "Dulu perang itu masih jauh, No. Sekarang perang itu sudah menembaki tenda adikmu. Menyuruhmu diam di sini sama saja menyuruhmu menunggu peluru."

    if chapter_2_route == "with_uncle":
        paman netral "Semalam kamu menahan diri demi ibumu. Itu bukan pengecut, No. Tapi sekarang yang paling melindungi keluargamu adalah memastikan Belanda tidak pernah sampai ke tenda ini."
    elif chapter_2_route == "with_laskar":
        paman netral "Jangan kira Paman tidak tahu ke mana kamu pergi semalam. Bau bensin itu tidak bisa bohong. Kamu sudah menyalakan api itu. Sekarang bantu Paman memastikan api itu tidak sia-sia."

    paman "Paman akan antar kamu lewat jalur tikus sampai tepi kota. Setelah itu kamu sendiri. Tapi bicaralah dulu pada ibumu."
    scene bg baseh_tenda_senja with dissolve
    show efek_kabut3 at kabut_geser(90.0)
    "Ibu sedang menyuapi Adik bubur sisa pagi tadi. Ibu mendongak dan langsung tahu dari raut wajahnya."
    ibu muram "Ibu sudah lihat dari caramu menatap kota itu sejak pagi."
    sumarno tegang "Bu, Marno..."
    ibu "(Memotong lembut) Ibu tidak bisa menahan sungai yang mau mengalir, No. Tapi Ibu mau tanya satu hal. Kamu mau pergi karena marah, atau karena yakin?"
    sumarno netral "Dua-duanya, Bu. Tapi Marno tidak mau kita terus lari."
    "Ibu menatapnya, matanya berkaca-kaca, lalu mengangguk perlahan."
    sumarno sedih "Semalam Marno janji sebelum matahari terbit, dan Marno nyaris telat. Kali ini Marno tidak berani janji soal waktu, Bu. Tapi Marno janji akan pulang."
    ibu sedih "Janji yang bisa kamu tepati saja, No. Itu sudah cukup buat Ibu."
    "Ibu mencium kening Sumarno, lebih lama dari biasanya."
    adik sedih "Kak, mau pergi lagi?"
    sumarno netral "(Berjongkok, tersenyum) Sebentar saja, Dik."
    scene cg cangkang_keong with dissolve
    "Adik menyodorkan satu-satunya cangkang keong yang ia punya."
    adik "Pegang ini. Biar kereta apinya ikut jaga Kakak. Tapi nanti dibalikin ya, soalnya gerbong batubaranya cuma satu ini."
    "Sumarno menerima cangkang itu dengan kedua tangan, lalu menyimpannya di saku dada."
    sumarno "Siap, Dik. Kakak balikin. Sama gerbong-gerbong barunya."

    scene cg lambaian_kabut with kabut_naik
    "Matahari tenggelam di balik punggung gunung. Kabut turun semakin tebal, menelan jalan setapak di belakang posko."
    "Paman sudah menunggu di ujung jalan dengan sebuah buntelan kecil di punggungnya."
    paman "Ayo, No. Kabut ini kawan kita malam ini."
    "Sumarno menoleh sekali lagi. Ibu berdiri di depan tenda dengan Adik di sampingnya, dua sosok kecil yang makin buram diselimuti kabut."
    "Ibu mengangkat tangannya pelan. Sumarno membalas, lalu berbalik, dan keduanya menghilang ke dalam putihnya kabut menuju kota."
    jump tiba_di_kota_untuk_bertarung
