# Bab 9: Tikus yang Hidup (Babak 3, bab kedua — Januari 1949)

default rescue_method = 1
default imam_wounded_in_rescue = False
default hostage = "Ibu Jamu"
default interrogation_main = "Bertahan"

# Speaker tambahan untuk Bab 9 & 11
define kontak_sandera = Character("Kontak Sandera", color="#f0d9b5", callback=_dim_all_sprites_callback)
define pak_guru = Character("Pak Guru", color="#f0d9b5", callback=_dim_all_sprites_callback)
define tarjo = Character("Tarjo", color="#b8e6ff", callback=_dim_all_sprites_callback)

init python:
    def bab9_determine_hostage():
        v = bab8_varian_bab7()
        if v == "A":
            return "Ibu Jamu"
        elif v == "B":
            return "Pak Guru"
        return "Pak Lurah"

    def bab9_compute_interrogation_main(counts):
        # counts: dict with keys "Menyesatkan", "Bertahan", "Mengingat keluarga"
        best_count = max(counts.values())
        tied = [k for k, v in counts.items() if v == best_count]
        if len(tied) == 1:
            return tied[0]
        stat_map = {
            "Menyesatkan": stat_kewaspadaan,
            "Bertahan": stat_semangat_juang,
            "Mengingat keluarga": stat_ikatan_keluarga,
        }
        tied.sort(key=lambda k: stat_map[k], reverse=True)
        return tied[0]


screen interogasi_choice_screen(prompt_text, kw, ik):
    modal True
    zorder 30
    frame:
        xalign 0.5
        yalign 0.65
        xsize 900
        padding (32, 24)
        background "#141312eb"
        vbox:
            spacing 14
            text prompt_text xalign 0.5 size 21 color "#f0e6d2"

            textbutton ("A. Menyesatkan" + ("" if kw >= 50 else " [[Terkunci: butuh Kewaspadaan >= 50]")):
                xfill True
                padding (20, 12)
                background ("#2b3d2e" if kw >= 50 else "#242321")
                hover_background ("#3d5741" if kw >= 50 else "#242321")
                text_size 20
                text_color ("#ffffff" if kw >= 50 else "#77736d")
                sensitive (kw >= 50)
                action Return("Menyesatkan")

            textbutton "B. Bertahan (Diam)":
                xfill True
                padding (20, 12)
                background "#3d3326"
                hover_background "#574836"
                text_size 20
                text_color "#ffffff"
                action Return("Bertahan")

            textbutton ("C. Mengingat keluarga" + ("" if ik >= 50 else " [[Terkunci: butuh Ikatan Keluarga >= 50]")):
                xfill True
                padding (20, 12)
                background ("#263442" if ik >= 50 else "#242321")
                hover_background ("#364a5e" if ik >= 50 else "#242321")
                text_size 20
                text_color ("#ffffff" if ik >= 50 else "#77736d")
                sensitive (ik >= 50)
                action Return("Mengingat keluarga")


# ==============================================================================
# BAB 9: TIKUS YANG HIDUP
# ==============================================================================

label tikus_yang_hidup:
    $ babak3_ensure_stats()
    $ hostage = bab9_determine_hostage()
    $ imam_wounded_in_rescue = False
    $ set_sumarno_kostum("dasar")
    $ _sprites_suppressed = False

    scene black with fade
    centered "{size=42}{b}BAB 9 — TIKUS YANG HIDUP{/b}{/size}\n{size=24}Januari 1949{/size}"
    pause 1.8

    # --- Scene 9.1 INT. Kantor Kolonel Mayer, Gedung Pemerintahan - Pagi ---
    scene bg kantor_mayer with fade
    show efek_vignette zorder 5
    "Cahaya matahari pagi menembus celah atap seng tambalan dan daun jendela yang hangus di lantai dua Gedung Pemerintahan. Debu halus melayang di atas meja peta kayu."
    "Kolonel Jantje Mayer berdiri membungkuk di atas peta Purwokerto. Letnan de Vries masuk sambil membawa papan jalan berisi laporan kerusakan."
    letnan_de_vries "Laporan kerusakan dari regu patroli pagi, Kolonel."

    if clean_run:
        letnan_de_vries "Kabel jalan lingkar putus total, percabangan rel hancur, dan gudang amunisi belakang meledak habis. Tidak ada mayat pemberontak yang ditemukan. Tidak satu pun."
        kolonel_mayer muram "Tiga sasaran dalam satu malam, dan mereka keluar tanpa meninggalkan setetes darah pun."
    elif bab8_summary == "Campuran":
        letnan_de_vries "Sebagian instalasi kita masih bisa diperbaiki dalam beberapa hari, Kolonel. Tapi mereka berhasil menembus sampai ke halaman belakang gedung ini."
        kolonel_mayer "Kerusakannya tidak penting, Letnan. Yang penting adalah bagaimana mereka bisa berjalan di kota ini seperti berjalan di halaman rumah sendiri."
    else:
        letnan_de_vries "Mereka mundur dengan banyak korban luka, Kolonel. Sebagian besar sasaran kita masih utuh."
        kolonel_mayer muram "Jangan bodoh, de Vries. Mereka memang babak belur, tapi mereka berani menyentuh dinding belakang markasku sendiri. Anak-anak gunung tidak mungkin tahu celah saluran air itu tanpa penunjuk jalan dari dalam kota."

    kolonel_mayer "Kalau tikus tidak mau keluar dari lubangnya, kita taruh umpan di depan pintu."
    letnan_de_vries "Umpan, Kolonel?"
    kolonel_mayer "Pindahkan tahanan itu ke kamar lantai dua. Beri penjagaan yang terlihat dari jalan, tapi sisakan satu celah di sisi lorong timur."
    letnan_de_vries "Anda yakin dia akan datang?"
    kolonel_mayer "Anak-anak muda Republik ini punya satu kelemahan yang sama, Letnan. Mereka terlalu mudah merasa bersalah. Dan kali ini, aku mau tikus itu hidup-hidup."

    # --- Scene 9.2 INT. Markas Baru, Rumah Tua di Pinggir Kota - Sore ---
    scene bg markas_imam with fade
    show efek_vignette zorder 5
    "Cahaya senja berwarna jingga tua menyelinap lewat celah papan rumah tua di balik rimbun kebun pisang. Lampu minyak menyala redup di atas peta karung."

    if clean_run:
        "Suasana di dalam ruangan terasa lebih hidup. Beberapa anggota IMAM membersihkan laras senapan sambil berbisik pelan."
    elif bab8_summary == "Campuran":
        "Beberapa pejuang duduk bersandar di dinding papan, membalut luka gores ringan dari malam sabotase, sementara Soeprapto mencatat sisa peluru."
    else:
        "Bau obat merah dan kain perban memenuhi ruangan. Tiga anggota IMAM berbaring di tikar sudut ruangan dengan napas berat."

    "Pintu belakang diketuk tiga kali cepat. Seorang kurir kota masuk dengan napas tersengal."
    kontak_sandera "Komandan... Prap... ada kabar dari dalam kota."

    if hostage == "Ibu Jamu":
        kontak_sandera "Penjual jamu yang biasa keliling pos pasar... Ibu Jamu. Tadi pagi dia terlihat dipindahkan dari pos pasar ke Gedung Pemerintahan dengan tangan terikat."
        sumarno kaget "Ibu Jamu... Dia masih hidup?"
        kontak_sandera "Masih, Marno. Tapi mereka menahannya di lantai dua markas Mayer."
    elif hostage == "Pak Guru":
        kontak_sandera "Guru sekolah rakyat yang tertangkap waktu rombongan pengungsi disergap bulan lalu. Pak Guru. Belanda memindahkannya ke ruang tahanan lantai dua Gedung Pemerintahan pagi ini."
        sumarno muram "Dia tidak tahu apa-apa soal pasukan kita. Dia cuma mengajar membaca."
        kontak_sandera "Justru karena dia pernah mengajar di kota ini, Mayer menjadikannya tontonan."
    else:
        kontak_sandera "Pak Lurah Baseh dan beberapa pengungsi dari Karangnangka yang tertangkap waktu penyisiran lereng. Pagi tadi Pak Lurah dipisahkan dan dibawa naik ke lantai dua Gedung Pemerintahan."
        paman muram "Mereka tahu Pak Lurah orang yang dituakan di lereng."

    paman "Jangan bergerak dulu, No. Pikir pakai kepala. Gedung Pemerintahan itu sarang ular. Kenapa Mayer menaruh tahanan di lantai dua, tepat setelah gudangnya diserang?"
    soeprapto "Pamanmu benar, Marno. Ini umpan. Mayer memancing orang yang menuntun kita masuk ke belakang markasnya kemarin."
    komandan_laskar "Kalau kita masuk ke sana malam ini, kita berjalan langsung ke mulut senapan mereka."

    # --- Scene 9.3 INT. Markas Baru, Rumah Tua - Malam ---
    scene bg markas_malam with dissolve
    "Malam turun pekat. Kabut putih kembali menekan celah-celah dinding papan. Sumarno menatap titik Gedung Pemerintahan di atas peta karung."
    sumarno "Saya tahu ini jebakan, Komandan. Prap. Saya tahu Mayer menunggu saya di sana."
    soeprapto "Lalu kenapa masih menatap peta itu?"
    sumarno "Karena dia ditahan di sana gara-gara saya. Kalau saya diam di sini sementara dia disiksa demi memancing saya keluar, apa bedanya saya dengan pengecut?"
    komandan_laskar "Anak ini keras kepalanya persis pamannya."
    soeprapto "Baik. Kita tidak pernah meninggalkan orang yang berjuang bersama kita. Sekarang, bagaimana cara kita masuk sebelum tengah malam?"

    menu:
        "Masuk sendirian (IMAM tetap aman di luar kota)":
            $ rescue_method = 1
            sumarno "Cukup saya sendiri yang masuk, Prap. Makin sedikit orang, makin kecil kemungkinan tercium. Kalian tunggu di pinggir jalur tikus."
            soeprapto "Hati-hati, Marno. Kalau sampai lewat pukul dua belum keluar, kami menyusul."

        "Dengan perlindungan IMAM (Pengalihan di halaman luar)":
            $ rescue_method = 2
            sumarno "Saya butuh pengalihan di halaman depan supaya penjaga lorong bergeser, Prap."
            if bab8_summary == "Berat":
                "Soeprapto menoleh sekilas ke arah Tarjo yang lengan kirinya masih terbalut perban, lalu mengangguk tegas."
                soeprapto "Regu kita memang belum pulih betul, tapi peluru kami masih cukup untuk bikin gaduh di halaman. Tarjo, kamu ikut jaga sisi timur."
                tarjo "Siap, Prap!"
            else:
                soeprapto "Regu kita siap, Marno. Tarjo dan dua orang lainnya akan memancing patroli ke pagar depan begitu kamu naik ke lantai dua."
                tarjo "Kami tutup jalan pulangmu, No."

        "Ikuti rencana Komandan (Jeda pergantian jaga tengah malam)":
            $ rescue_method = 3
            komandan_laskar "Kita pakai cara lama. Pergantian jaga mereka selalu menyisakan jeda tiga menit di tangga belakang. Kamu masuk, ambil orangnya, keluar sebelum lonceng berbunyi."
            sumarno "Mengerti, Komandan."

    # --- Scene 9.4 INT. Gedung Pemerintahan, Lantai Dua - Tengah Malam ---
    $ set_sumarno_kostum("penyusup")
    scene bg gedung_lantai2 with fade
    show efek_kabut2 zorder 5 at kabut_geser(70.0)

    "Lantai dua Gedung Pemerintahan sunyi dan dingin. Sumarno mengendap di balik tiang kayu, melumpuhkan satu prajurit yang berjaga di ujung lorong, dan membuka pintu kamar penyimpanan."

    if hostage == "Ibu Jamu":
        "Ibu Jamu duduk di lantai dengan kedua tangan terikat tali rami, wajahnya lebam tapi matanya tetap tajam."
        ibu_jamu "Marno... Nak, ini jebakan. Kamu tidak seharusnya datang."
        sumarno "Ibu terlalu banyak membantu kami. Sekarang giliran Marno."
    elif hostage == "Pak Guru":
        "Pak Guru duduk bersandar di dinding dengan kacamata retak dan baju lusuh."
        pak_guru "Sumarno? Anak yang duduk di bangku belakang itu..."
        sumarno "Jangan banyak bicara dulu, Pak. Kita keluar lewat tangga belakang."
    else:
        "Pak Lurah duduk di sudut ruangan bersama dua warga pengungsi lain. Ia langsung membantu Sumarno melepas ikatan warga yang lain."
        pak_lurah "Baseh aman, No?"
        sumarno "Ibu dan warga aman, Pak. Ayo, kita turun sekarang."

    "Mereka melangkah keluar ke lorong gelap. Namun baru lima langkah berjalan, bunyi kokang senapan terdengar serentak dari arah tangga depan dan ujung lorong!"
    letnan_de_vries "{i}Stil staan! Jullie zijn omsingeld!{/i} (Berhenti! Kalian sudah terkepung!)"

    if rescue_method == 1:
        "Sumarno mendorong sandera masuk ke celah pintu tangga servis dan menarik palang kayunya dari luar, memblokir jalan masuk dengan tubuhnya sendiri."
        sumarno "Lari ke parit belakang! Jangan menoleh!"
        "Popor senapan menghantam punggung Sumarno hingga ia tersungkur ke lantai kayu." with vpunch
    elif rescue_method == 2:
        "Tembakan balasan meledak dari luar jendela! Di ujung lorong, Tarjo merangsek naik untuk menarik sandera turun, tetapi peluru Belanda menyerempet bahu kanannya!" with vpunch
        tarjo "Aku kena, No—tapi mereka sudah aman di tangga!"
        sumarno "Bawa mereka pergi, Jo! Mundur!"
        "Sumarno menendang tumpukan peti ke arah prajurit Belanda, sengaja menarik seluruh sorot senter ke arah dirinya sendiri."
        $ imam_wounded_in_rescue = True
    else:
        "Sesuai hitungan Komandan, penjaga tangga belakang sempat bergeser tiga langkah—cukup bagi sandera untuk menyelinap turun. Sumarno sengaja melangkah keluar ke cahaya bulan dan menjatuhkan peti kayu dengan keras."
        "Empat laras senapan berbayonet langsung mengurung Sumarno di lantai."

    "Dari balik bayangan tiang yang hangus, Kolonel Jantje Mayer melangkah keluar dengan tenang."
    kolonel_mayer "Akhirnya. Tikus yang hidup. Bawa dia ke bawah."

    # --- Scene 9.5 INT. Gedung Pemerintahan, Ruang Interogasi - Dini Hari ---
    scene bg kantor_mayer with fade
    show efek_vignette zorder 5
    "Sebuah ruangan pengap di lantai bawah yang hanya diterangi satu bola lampu gantung redup. Sumarno duduk di kursi kayu dengan kedua tangan terikat di belakang sandaran."
    kolonel_mayer "Akhirnya aku melihat wajahmu. Bukan komandan tua dari gunung, bukan prajurit terlatih—hanya anak sekolah yang hafal jalan tikus."
    sumarno "Saya hanya warga kota ini, Tuan."
    kolonel_mayer "Warga kota tidak meledakkan gudang amunisi dan memutus kabel militerku. Di mana markas komandanmu? Ke mana Soeprapto membawa pasukannya? Dan lewat jalan setapak mana beras dari gunung turun ke kota?"

    $ _iq_counts = {"Menyesatkan": 0, "Bertahan": 0, "Mengingat keluarga": 0}

    # Babak Interogasi 1
    kolonel_mayer "Mulai dari yang paling mudah. Rumah tua atau bekas penggilingan padi? Di mana Soeprapto bersembunyi malam ini?"
    call screen interogasi_choice_screen("Babak 1: Soal Markas & Soeprapto", stat_kewaspadaan, stat_ikatan_keluarga)
    $ _c1 = _return
    $ _iq_counts[_c1] += 1

    if _c1 == "Menyesatkan":
        if stat_kewaspadaan > 80:
            sumarno "{i}De oude rijstmolen...{/i} Penggilingan padi tua di tepi sungai, Kolonel. Tapi mereka sudah mengosongkannya sejak subuh kemarin. Katanya mereka bergerak ke selatan, ke arah Ajibarang."
            if bab8_has_intel_jaringan():
                sumarno "Lagi pula, bukan orang gunung yang memberi tahu jadwal patroli Anda. Coba periksa juru tulis Anda sendiri di balai kota."
                kolonel_mayer "De Vries, catat itu. Periksa staf sipil kita besok pagi."
        else:
            sumarno "Mereka tidak punya markas tetap, Kolonel. Tiap malam pindah di antara kebun singkong di kaki gunung sebelah barat."
    elif _c1 == "Bertahan":
        if stat_semangat_juang > 80:
            "Sumarno menatap wajah Mayer tanpa berkedip sedikit pun. Mayer bangkit dan menampar pipinya keras, namun Sumarno hanya meludahkan darah ke lantai kayu."
            kolonel_mayer "Keras kepala."
        elif stat_semangat_juang >= 50:
            "Sumarno mengatupkan gigi rapat-rapat, menahan rasa perih di rusuknya saat de Vries menghantam bahunya dengan gagang pistol."
        else:
            "Pukulan de Vries membuat napas Sumarno tercekat, tetapi ia menggigit bibirnya sendiri sampai berdarah agar tidak ada satu nama pun yang terucap."
    else:
        if stat_ikatan_keluarga > 80:
            sumarno "Anda bisa menahan saya sampai pagi, Tuan. Tapi saya tidak akan menjual orang-orang yang menjaga rumah saya."
        else:
            "Sumarno mengingat pesan Ibu—{i}janji yang bisa kamu tepati saja, No{/i}—dan menahan seluruh rasa sakitnya dalam diam."

    # Babak Interogasi 2
    kolonel_mayer "Baik. Kalau begitu bicara soal lereng gunung. Jalur mana yang kalian pakai untuk menyelundupkan obat dan makanan ke Baseh?"
    call screen interogasi_choice_screen("Babak 2: Soal Jalur Logistik & Baseh", stat_kewaspadaan, stat_ikatan_keluarga)
    $ _c2 = _return
    $ _iq_counts[_c2] += 1

    if _c2 == "Menyesatkan":
        if stat_kewaspadaan > 80:
            sumarno "Lewat jalan setapak di atas Windujaya, Kolonel. Truk Anda terlalu berat untuk naik ke sana, jadi pengangkut berjalan kaki tiap pukul dua dini hari."
            kolonel_mayer "Windujaya... Terlalu jauh dari jangkauan meriam kita di alun-alun."
        else:
            sumarno "Tidak ada jalur tetap, Tuan. Begitu kabut turun, semua parit sawah bisa dilewati."
    elif _c2 == "Bertahan":
        if stat_semangat_juang > 80:
            sumarno "Meriam Anda menembaki lereng itu sejak Juli empat tujuh, Kolonel. Kalau Anda masih belum tahu jalannya, jangan tanya saya."
        elif stat_semangat_juang >= 50:
            "Sumarno menunduk, membiarkan keheningan menggantung di bawah lampu gantung hingga detak jam dinding terdengar nyaring."
        else:
            "Keringat dingin menetes di pelipis Sumarno, tetapi ia terus menatap ujung sepatu botnya dan menolak menjawab."
    else:
        if stat_ikatan_keluarga > 80:
            sumarno "Yang naik ke gunung itu cuma bubur encer untuk anak-anak dan orang tua, Kolonel. Bukan sesuatu yang perlu ditakuti tentara bersenjata lengkap."
        else:
            "Sumarno membayangkan wajah Paman yang menunggunya di tepi hutan, lalu menggeleng pelan tanpa suara."

    # Babak Interogasi 3
    kolonel_mayer "Satu kesempatan terakhir sebelum matahari terbit. Beri aku satu nama—komandanmu, atau penunjuk jalanmu. Sebagai gantinya, keluargamu di Baseh tidak akan disentuh peluru meriam lagi."
    call screen interogasi_choice_screen("Babak 3: Tawaran Terakhir Mayer", stat_kewaspadaan, stat_ikatan_keluarga)
    $ _c3 = _return
    $ _iq_counts[_c3] += 1

    if _c3 == "Menyesatkan":
        if stat_kewaspadaan > 80:
            sumarno "Namanya Sersan Willem, Kolonel. Dia yang selalu meloloskan bakul dan karung di jalan raya tiap malam. Tanyakan saja kenapa posnya tidak pernah menangkap satu orang pun."
            "Mayer membeku di tempat. De Vries langsung menoleh kaget ke arah komandannya—benih keraguan sudah tertanam di kepala mereka berdua."
        else:
            sumarno "Orang yang Anda cari sudah gugur waktu stasiun dibakar tahun lalu, Kolonel. Yang tersisa sekarang cuma anak-anak desa."
    elif _c3 == "Bertahan":
        if stat_semangat_juang > 80:
            sumarno "Katanya tikus yang hidup bisa ditanyai, Tuan. Sayangnya tikus yang ini tidak mau bicara."
            "Wajah Mayer merah padam. Ia menggebrak meja kayu hingga lampu di atas mereka bergoyang liar." with vpunch
        elif stat_semangat_juang >= 50:
            "Sumarno menarik napas dalam-dalam, menegakkan punggungnya yang memar, dan menutup mulutnya rapat-rapat."
        else:
            sumarno "Tidak ada... nama."
    else:
        if stat_ikatan_keluarga > 80:
            sumarno "Ibu saya cuma berpesan satu hal sebelum saya turun ke kota, Tuan: jangan pernah berjanji hal yang tidak bisa ditepati. Dan saya tidak pernah berjanji membantu Anda."
        else:
            sumarno "Keluarga saya tahu cara bertahan hidup tanpa belas kasihan Anda, Kolonel."

    $ interrogation_main = bab9_compute_interrogation_main(_iq_counts)

    kolonel_mayer "{i}Sluit hem op in de achtergang. Om zes uur gaat hij op transport naar het hoofdkwartier.{/i} (Kunci dia di lorong belakang. Pukul enam pagi bawa dia ke markas besar.)"
    letnan_de_vries "{i}Ja, Kolonel!{/i}"
    "Dua prajurit menyeret Sumarno keluar dari ruang interogasi menuju sayap belakang gedung yang gelap, mengunci pintu terali besi di ujung lorong sempit."

    # --- Scene 9.6 INT./EXT. Lorong dan Tangga Belakang - Menjelang Subuh ---
    scene bg gedung_lantai2 with dissolve
    show efek_kabut2 zorder 5 at kabut_geser(70.0)
    "Tiba-tiba terdengar bunyi gemerisik pelan dari balik pintu tangga belakang, diikuti suara engsel yang ditarik hati-hati."

    if hostage == "Ibu Jamu":
        "Sosok berbaju kebaya gelap menyelinap masuk sambil membawa sebatang linggis kecil dari dapur belakang. Ibu Jamu!"
        sumarno kaget "Ibu Jamu?! Kenapa Ibu belum pergi?!"
        ibu_jamu "Penjaga di pos belakang ini biasa beli jamu ke Ibu tiap malam, No. Ibu tahu persis pukul berapa dia pergi ke dapur mencari kopi. Ayo cepat, sebelum dia kembali!"
    elif hostage == "Pak Guru":
        "Pintu samping di ujung lorong terbuka perlahan dari luar. Pak Guru berdiri di sana dengan napas memburu, memegang kunci cadangan."
        sumarno kaget "Pak Guru... bagaimana Bapak bisa—"
        pak_guru "Tulisan di papan piket mereka pakai bahasa Belanda, Marno. Bapak masih bisa membacanya. Dan bapak tahu pintu gudang arsip lama ini selotnya rusak sejak zaman Jepang. Ayo, cepat!"
    else:
        "Dari arah halaman tahanan bawah terdengar keributan besar warga pengungsi yang mengalihkan penjaga! Detik berikutnya, Pak Lurah muncul dari balik tangga gelap dan membuka selot terali."
        pak_lurah "Warga Karangnangka masih punya utang nyawa padamu, No! Cepat keluar selagi mereka sibuk di depan!"

    if getattr(store, "chapter_2_route", "with_uncle") == "with_laskar":
        sumarno "Lewat sini. Saya hafal tiap sudut lorong ini—karena dulu saya sendiri yang menyalakan apinya."
    else:
        sumarno "Lewat sini. Dulu saya hafal tiap sudut gedung ini karena selalu lewat di depannya sepulang sekolah."

    "Mereka melompati tembok rendah di belakang gedung dan terjun ke parit kering yang tertutup kabut putih pekat. Peluit alarm meraung di belakang mereka, tetapi kabut pagi telah menelan jejak mereka sepenuhnya."

    # --- Scene 9.7 EXT. Posko Evakuasi, Desa Baseh - Subuh ---
    $ set_sumarno_kostum("dasar")
    scene bg baseh_tenda_subuh with fade
    show efek_kabut3 zorder 5 at kabut_geser(95.0)

    "Langit timur di atas Gunung Slamet mulai berubah biru pucat. Untuk pertama kalinya sejak Juli 1947, kabut yang menyelimuti lembah tampak jauh lebih tipis."
    "Dari balik jalan setapak hutan, Sumarno muncul dengan langkah tertatih. Paman yang sedang berjaga di dekat balai bambu langsung berdiri tegak."
    paman "Kamu terlambat lima menit dari subuh, No. Paman hampir saja turun membawa pentungan."
    sumarno "Maaf, Paman. Jalannya agak macet di bawah."

    "Ibu keluar dari tenda terpal sambil membawa semangkuk air hangat dan kain bersih, mengusap luka di pelipis anaknya dengan lembut."
    ibu "Kamu menepati janjimu lagi, No."
    sumarno "Marno sudah janji pulang sebelum pagi, Bu."

    "Di depan tikar pandan, Adik duduk bersila di hadapan barisan cangkang keong yang disusun rapi menyerupai kereta api."
    adik "Kak... lihat. Kereta apinya sudah bisa lihat jalan ke stasiun."
    "Sumarno duduk bersandar di dekat keluarganya, menggenggam cangkang gerbong batubara itu bersama tangan kecil adiknya."

    jump kabut_terangkat
