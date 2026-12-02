# Bab 3 – Malam Lautan Api

*1947: Before The Mist*

## Catatan Desain Gameplay

Bab 3 kini punya 5 misi interaktif pendek (2 di Jalur A, 3 di Jalur B), masing-masing 30 sampai 75 detik, supaya pemain tidak hanya menekan SPASI atau klik. Total gameplay sekitar 2 sampai 3 menit per jalur. Semua misi bersifat opsional-lunak: gagal tidak pernah game over.

| Jalur | Scene | Misi | Input | Durasi | Stat yang dipengaruhi |
| --- | --- | --- | --- | --- | --- |
| A (Paman) | 01A-1 | A1. Beban dan Keseimbangan | Tahan ←/→ atau A/D | ±75 dtk | Ikatan Keluarga |
| A (Paman) | 01A-1 | A2. Alihkan Perhatian | Klik, tahan SPASI | ±40 dtk | Ikatan Keluarga |
| B (Laskar) | 01B-2 | B1. Pastikan Kosong | Klik ruangan | ±45 dtk | Semangat Juang |
| B (Laskar) | 01B-2 | B2. Jejak Bensin | Tahan dan seret mouse | ±40 dtk | Semangat Juang |
| B (Laskar) | 01B-3 | B3. Lari Sebelum Subuh | Ketuk SPASI, ←/→ | ±30 dtk | Semangat Juang |

### Aturan umum

- **Gagal bukan game over.** Sumarno selalu lolos. Hasil misi hanya mengubah varian dialog, stat, dan variabel (lihat bagian Variabel di akhir dokumen). Tidak ada tombol ulang.
- **Tiga tingkat hasil:** Sempurna, Cukup, Gagal. Sempurna memberi stat ++, Cukup memberi stat +, Gagal tidak memberi stat. Angka pastinya mengikuti tabel stat proyek (usulan awal: ++ = +10, + = +5).
- **Konsisten dengan Bab 6:** pola "peringatan 1, peringatan 2, ketiga berarti gagal" dipakai di A1. Teks dalam *(kurung miring)* adalah isyarat UI atau percabangan, bukan dialog.
- **Kontrol diperkenalkan pelan:** SPASI, klik, seret mouse, dan tombol panah masing-masing muncul pertama kali di Bab 3. Setiap misi hanya punya satu baris petunjuk di layar, tanpa layar tutorial.
- **Tidak memakai ulang mekanik Bab 6:** tidak ada stealth patroli, cincin menyusut, atau drag ke grid di Bab 3.
- **Cangkang keong:** cangkang Adik di Bab 3 hanya benda narasi. Tidak dihitung ke batas 6 cangkang di Bab 7.
- **Opsional:** pengaturan "Mode Cerita" yang membuat semua misi otomatis berhasil Sempurna, untuk pemain yang hanya ingin membaca.

## Jalur A – Pergi Bersama Paman

### **Scene 01A-1** EXT. Jalan Setapak Menuju Lereng Gunung Slamet - Malam

#### Pemain: Sumarno, Ibu, Adik, Paman

Jalan setapak itu dipenuhi warga yang berduyun-duyun naik ke lereng. Obor-obor kecil bergoyang di tangan mereka, bayi menangis, dan roda gerobak berderit di atas tanah berbatu. Tidak ada yang berbicara keras. Semua orang hanya melangkah, terus melangkah.

Sumarno berjalan paling belakang, memanggul dua buntelan besar di punggungnya. Ibu menggandeng Adik di depannya, sementara Paman memimpin rombongan kecil mereka.

#### Misi Gameplay A1: Beban dan Keseimbangan

*(Dipicu setelah paragraf "Sumarno berjalan paling belakang, memanggul dua buntelan". Dialog berhenti, layar beralih ke tampilan samping.)*

**Tampilan:** jalan setapak menanjak dari kiri ke kanan, dibagi 3 segmen (±20 dtk per segmen). Di atas layar ada **batang keseimbangan** horizontal dengan satu marker. Di pojok ada 2 ikon buntelan (Makanan, Pakaian). Petunjuk UI: "Tahan ← / → untuk menyeimbangkan".

**Aturan:**

- Marker bergeser sendiri ke kiri atau kanan (drift) mengikuti tanah miring dan berbatu. Pemain menahan ← atau → (atau A/D) untuk menariknya kembali ke tengah. Zona aman = 40% tengah batang.
- Marker di luar zona aman lebih dari 0,6 dtk berarti **oleng**. Oleng pertama dan kedua memunculkan dialog peringatan. **Oleng ketiga:** satu buntelan jatuh dan menggelinding hilang (`bekal_terbawa` berkurang 1).
- Tingkat kesulitan: Segmen 1 drift lambat. Segmen 2 drift sedang. Segmen 3 drift lebih cepat dan arah berganti lebih sering.
- **Pertemuan warga** di akhir Segmen 2 dan Segmen 3. Jalan berhenti dan muncul pilihan **Bantu** atau **Lanjut**.
  - **Bantu:** Sumarno meletakkan satu buntelan di tepi jalan (hilang) dan memapah warga sampai akhir segmen. Drift segmen itu 25% lebih cepat. Efek: `bekal_terbawa` −1 (jika masih ada), `warga_dibantu` +1, Ikatan Keluarga + (kecil).
  - **Lanjut:** tidak ada efek angka. Ibu menoleh sebentar tanpa bicara.
- Pemain tidak bisa gagal total. Semua oleng hanya mengubah dialog dan hasil.

#### Dialog A1

*(Pertemuan warga 1, Segmen 2: seorang nenek terduduk di batu)*

**Nenek** Nak... kakiku tidak kuat lagi.

*(Pertemuan warga 2, Segmen 3: ibu muda menggendong bayi)*

**Ibu Muda** Nak, bisa bantu kami sampai posko? Bayiku demam.

*(Jika Bantu)*

**Paman** (Mendengus, tapi tidak melarang) Bantu, tapi jangan sampai kamu sendiri yang ambruk.

**Ibu** (Pelan, tersenyum) Ibu bangga sama kamu, No.

*(Peringatan 1: oleng pertama)*

**Ibu** Hati-hati, No!

**Paman** (Tanpa menoleh) Jaga langkahmu. Tanah ini tidak mengenal kasihan.

*(Peringatan 1/2)*

*(Peringatan 2: oleng kedua)*

**Paman** (Menoleh) Dua kali, No. Kalau buntelan itu jatuh, ibumu yang kehilangan selimut.

*(Peringatan 2/2. Satu oleng lagi berarti satu buntelan jatuh.)*

*(Gagal: oleng ketiga)*

Salah satu buntelan terlepas dari bahu dan menggelinding ke lereng gelap.

**Adik** Kak, bungkusnya lari!

**Sumarno** (Batin) Maaf, Bu...

**Ibu** Sudah, No. Biarkan. Yang penting kamu masih di sini.

*(Sempurna: tanpa oleng sama sekali)*

**Paman** (Sekilas menoleh) Punggungmu lumayan juga, No.

#### Hasil A1

| Hasil | Syarat | Stat |
| --- | --- | --- |
| Sempurna | 0 oleng | Ikatan Keluarga++ |
| Cukup | 1 sampai 2 oleng | Ikatan Keluarga+ |
| Gagal | 3 oleng | Tidak ada |

Bonus terpisah: setiap warga yang dibantu memberi Ikatan Keluarga + (kecil). Variabel yang disimpan: `a1_hasil`, `bekal_terbawa` (0 sampai 2, awal 2), `warga_dibantu` (0 sampai 2).

Adik berhenti melangkah. Ia menoleh ke belakang, ke arah langit di atas kota yang mulai berwarna jingga kemerahan.

**Adik** Kak, kenapa langitnya merah? Kan ini belum pagi.

Sumarno terdiam sejenak. Ia berjongkok, lalu merapikan kerudung kecil Adik yang miring.

#### Misi Gameplay A2: Alihkan Perhatian

*(Dipicu setelah paragraf "Ia berjongkok, lalu merapikan kerudung kecil Adik yang miring", sebelum Sumarno menjawab "Itu... lampion besar, Dik".)*

**Tampilan:** dua-shot dekat, Sumarno berjongkok di depan Adik, langit merah di latar kanan. Ada **meter Ketenangan Adik** (0 sampai 100, awal 60) dan tiga ikon aksi. Petunjuk UI: "Klik untuk mengalihkan perhatian Adik". Durasi tetap 40 dtk.

**Aturan:**

- Adik **menoleh ke langit** secara acak setiap 4 sampai 7 dtk (menoleh selama ±3 dtk). Selama menoleh, meter turun 6 per dtk.
- Ada **3 dentuman jauh** pada detik ke-8, 18, dan 28. Setiap dentuman memotong meter 15, kecuali pemain berhasil menutup telinga Adik (kurangi menjadi 3).
- Meter tidak pernah di bawah 0. Tidak ada kondisi gagal selama misi.

| Aksi | Cara | Efek | Catatan |
| --- | --- | --- | --- |
| Tunjuk Burung | Klik burung yang melintas di dahan pohon mangga | Meter +20, Adik berhenti menoleh 4 dtk | Burung muncul tiap ±8 dtk dan terlihat 3 dtk |
| Genggam Tangan | Klik tangan Adik | Meter +10 | Cooldown 5 dtk |
| Tutup Telinga | Tahan SPASI saat ikon telinga muncul (1 dtk sebelum dentuman) | Dentuman hanya −3 | Siulan visual mengisyaratkan waktunya |

*(Catatan: aksi "beri cangkang" sengaja tidak dipakai di sini karena cangkang keong baru muncul di akhir Scene 01A-1. Kemunculan itu tetap menjadi momen hadiah emosional.)*

#### Hasil A2 dan varian dialog

*(Setelah 40 dtk, nilai meter menentukan varian. Dialog asli "Itu... lampion besar, Dik" tetap dipakai di semua varian.)*

*(Tenang, meter 70 atau lebih)* Baris asli Adik "Bohong. Lampion kok bunyinya DUAR?" diucapkan dengan nada usil. Tambahkan setelahnya:

**Adik** (Menahan senyum, menggenggam tangan Sumarno) Tapi nggak apa-apa. Aku ikut Kakak aja.

*(Cukup, meter 40 sampai 69)* Tidak ada perubahan, naskah asli berjalan apa adanya.

*(Cemas, meter di bawah 40)* Ganti baris Adik "Bohong. Lampion kok bunyinya DUAR?" dengan:

**Adik** (Suaranya bergetar, matanya basah) Bohong... Lampion tidak bunyi DUAR, Kak.

Ibu menggendong Adik. Langkah rombongan melambat dan Paman menoleh dengan wajah tegang.

**Paman** Jangan sampai ada yang tertinggal. Cepat sedikit.

**Sumarno** (Batin) Seharusnya aku bisa menenangkannya.

| Hasil | Syarat | Stat |
| --- | --- | --- |
| Tenang | Meter 70 atau lebih | Ikatan Keluarga++ |
| Cukup | Meter 40 sampai 69 | Ikatan Keluarga+ |
| Cemas | Meter di bawah 40 | Tidak ada |

Variabel yang disimpan: `a2_hasil` (tenang, cukup, cemas).

**Sumarno** Itu... lampion besar, Dik. Orang-orang di kota lagi bikin lampion besar buat menyambut kita pulang nanti.

**Adik** Bohong. Lampion kok bunyinya DUAR?

Dari kejauhan terdengar dentuman pelan yang bergema di antara bukit. Ibu mengeratkan genggamannya pada tangan Adik, lalu menarik tangan kecil itu agar kembali berjalan.

**Ibu** Sudah, Dik. Jangan menoleh terus. Lihat jalan di depan, nanti kamu jatuh.

Sumarno kembali berdiri dan mengejar langkah Paman di depan. Matanya masih tertuju pada cahaya di kejauhan.

**Sumarno** Paman... apa betul kota kita dibakar oleh kita sendiri?

Paman tidak menoleh. Langkahnya tetap mantap, tapi suaranya terdengar berat.

**Paman** Betul, No. Kolonel Gatot yang memberi perintah. Lebih baik kota kita jadi abu di tangan sendiri daripada jadi benteng untuk Belanda.

**Sumarno** Tapi itu rumah kita, Paman. Alun-alun, stasiun, pasar... semuanya.

**Paman** (Berhenti sebentar, menatap Sumarno) Rumah itu bisa dibangun lagi, No. Tapi kalau ibu dan adikmu yang hilang, tidak ada yang bisa membangunnya kembali. Itu sebabnya Paman minta kamu ikut Paman.

Sumarno menunduk. Di dadanya ada rasa lega, tapi juga rasa bersalah yang menyesakkan. Teman-temannya mungkin sedang berada di tengah api itu sekarang.

Tiba-tiba Adik berhenti lagi. Tangan kecilnya merogoh saku baju dan mengeluarkan sebuah cangkang keong.

**Adik** Kak, aku cuma bawa satu. Yang lain ketinggalan di rumah. Nanti kereta apinya jadi pendek.

**Sumarno** (Tersenyum tipis, matanya berkaca-kaca) Nanti Kakak buatkan lagi yang lebih panjang. Sama layangan juga, Kakak janji.

Adik mengangguk puas dan menggenggam cangkang keong itu erat-erat. Rombongan kecil itu kembali melangkah menembus gelap.

### **Scene 01A-2** EXT. Posko Evakuasi, Lereng Gunung Slamet - Menjelang Subuh

#### Pemain: Sumarno, Ibu, Adik, Paman

Posko evakuasi berupa deretan tenda terpal dan balai bambu darurat. Beberapa ibu sedang mengaduk bubur di dapur umum, sementara para pengungsi duduk berkelompok dengan tatapan kosong. Kabut tipis mulai turun dari puncak gunung.

Ibu menidurkan Adik di atas tikar, berselimutkan jarik. Paman mengambil tiga gelas teh hangat dari dapur umum dan membagikannya.

**Ibu** Minum dulu, No. Kamu dari tadi memanggul beban tidak berhenti.

**Sumarno** Iya, Bu. Sebentar. Marno mau lihat ke bawah dulu.

Sumarno berjalan ke tepi tebing kecil di belakang posko, tempat beberapa warga sudah berdiri menghadap ke arah kota. Paman menyusul dan berdiri di sampingnya.

Di bawah sana, Purwokerto terbentang seperti lautan api. Kobaran jingga menjilat langit, dan asap hitam menggulung naik ke arah bulan. Suara ledakan terdengar bersahutan, jauh dan teredam.

Seorang warga di dekat mereka terisak pelan. Yang lain hanya menutup mulut dengan tangan.

**Sumarno** (Berbisik) Stasiun... alun-alun... Pak Guru dulu mengajar di sebelah sana...

Paman menaruh tangannya di pundak Sumarno, tanpa berkata apa-apa untuk beberapa saat.

**Paman** Kamu lihat baik-baik, No. Ingat malam ini. Suatu hari kota itu akan kembali ke tangan kita, tapi bukan dengan tangan yang diam saja.

Sumarno mengepalkan tangannya. Air matanya menetes, memantulkan cahaya api dari kejauhan.

**Sumarno** (Pelan, nyaris tak terdengar) Aku akan kembali, Purwokerto.

## Jalur B – Pergi Bersama Pasukan Laskar

### **Scene 01B-1** EXT. Titik Kumpul Laskar, Belakang Pasar - Malam

#### Pemain: Sumarno, Pasukan Laskar, Komandan Laskar

Di balik reruntuhan gudang tua belakang pasar, belasan pemuda laskar berkumpul mengitari peta kasar yang digambar di atas selembar karung. Lampu minyak kecil menjadi satu-satunya penerangan. Beberapa jerigen bensin berjajar di sudut, ditutupi kain basah.

Sumarno dan temannya melangkah masuk, napas keduanya masih terengah setelah berlari dari desa.

**Pasukan Laskar** Komandan! Ini Sumarno, yang tadi saya ceritakan. Dia mau ikut.

Komandan Laskar menatap Sumarno dari ujung kepala sampai ujung kaki. Ia tidak tersenyum, tapi mengangguk singkat.

**Komandan Laskar** Umurmu berapa, Nak?

**Sumarno** Sembilan belas, Komandan!

**Komandan Laskar** Cukup. Dengarkan baik-baik, kita tidak punya waktu panjang.

Komandan menunjuk tiga titik di atas peta.

**Komandan Laskar** Tiga tempat. Stasiun Barat, Stasiun Timur, dan Gedung Pemerintahan di dekat alun-alun. Kalau tiga ini jatuh utuh ke tangan Belanda, mereka punya jalur kereta, markas, dan kantor sekaligus. Jadi malam ini ketiganya harus jadi abu.

**Sumarno** (Menelan ludah) Siap, Komandan.

**Komandan Laskar** Bensin dan peledak sederhana sudah disiapkan. Pastikan gedung kosong sebelum dibakar. Kita membakar bangunan, bukan menyakiti warga sendiri. Mengerti?

**Pasukan Laskar** Mengerti!

Sumarno menerima satu jerigen kecil dan sebuah bungkusan kain dari tangan temannya. Tangannya sedikit gemetar, tapi pandangannya mantap.

### **Scene 01B-2** EXT. Stasiun Barat, Stasiun Timur, dan Alun-alun Kota - Malam

#### Pemain: Sumarno, Pasukan Laskar

Stasiun Barat terlihat sunyi. Rel-rel kosong membentang, dan lonceng stasiun tergantung diam tanpa suara. Dua laskar berjaga di ujung peron, sementara Sumarno dan temannya menyusup masuk lewat pintu samping.

**Pasukan Laskar** Pastikan kosong dulu, No. Cek ruang tiket, aku cek gudang.

#### Misi Gameplay B1: Pastikan Kosong

*(Dipicu setelah baris Pasukan Laskar "Pastikan kosong dulu, No. Cek ruang tiket, aku cek gudang.")*

**Tampilan:** denah Stasiun Barat dari atas, gelap, dengan lingkaran cahaya lampu minyak mengikuti kursor. Ada 5 ruangan. Petunjuk UI: "Klik ruangan untuk memeriksa". Misi ini bersifat observasi, tanpa timer, dan sengaja berkesulitan rendah.

| Ruangan | Isi | Catatan |
| --- | --- | --- |
| Ruang Tiket | Meja loket dengan karcis | Karcis bisa diklik (lihat di bawah) |
| Gudang | Kosong | Diperiksa otomatis oleh teman Sumarno, ditandai ✓ setelah ±8 dtk |
| Ruang Tunggu | Kosong |  |
| Ruang Sinyal | Kosong |  |
| Kantor Kepala Stasiun | **Penjaga stasiun yang tertidur** | Posisi tetap supaya hasil konsisten |

**Aturan:**

- Klik ruangan: Sumarno berjalan otomatis ke sana, memeriksa 2 dtk (bar kecil terisi), lalu ruangan ditandai ✓.
- **Petunjuk Kantor Kepala Stasiun:** dengkuran halus (audio), cahaya lampu minyak redup di bawah pintu, dan sepasang sandal di depan pintu. Pemain yang jeli akan mencurigainya.
- **Karcis:** klik karcis di meja loket untuk memunculkan kenangan: *"Di meja loket masih tergeletak karcis-karcis yang belum terpakai. Ia terdiam sebentar, teringat gerbong batubara yang ia susun bersama Adik."* Tidak ada hadiah angka. Jika pemain tidak mengklik sampai misi selesai, teks ini tetap ditampilkan sebagai narasi singkat.
- Tombol **Siram Sekarang** aktif setelah minimal 3 ruangan diperiksa. Jika ditekan sebelum semua ruangan diperiksa, teman Sumarno bertanya: "Sudah semua dicek, No?" dengan pilihan **Periksa lagi** atau **Sudah**.
- Setelah semua ruangan diperiksa (atau pemain memilih Sudah), baris asli Pasukan Laskar "Kosong, No! Siram sekarang!" diputar dan misi B2 dimulai.

#### Dialog B1

*(Saat Kantor Kepala Stasiun diperiksa)*

Seorang penjaga stasiun tua tertidur di kursi dengan topi menutupi wajah.

**Sumarno** (Berbisik, mengguncang bahunya pelan) Pak... Pak, bangun. Stasiun mau dibakar.

**Penjaga Stasiun** (Terbangun, terkejut) Dibakar? Jadi benar kabar itu...

**Sumarno** Lewat pintu samping, Pak. Jangan lewat jalan raya, Belanda sudah dekat.

**Penjaga Stasiun** (Menepuk bahu Sumarno, suaranya parau) Nak, kalau memang harus abu, jadilah abu yang tidak sia-sia.

#### Hasil B1

| Hasil | Syarat | Stat |
| --- | --- | --- |
| Berhasil | Penjaga stasiun ditemukan | Semangat Juang+ |
| Gagal | Penjaga tidak ditemukan saat bensin disiram | Tidak ada |

Jika **Gagal**, konsekuensinya ditampilkan setelah api menyala di akhir B2 (lihat "Varian penjaga tidak ditemukan" di B2). Variabel yang disimpan: `b1_penjaga_ditemukan` (true atau false).

Sumarno menyusuri ruangan gelap itu dengan hati-hati. Di meja loket masih tergeletak karcis-karcis yang belum terpakai. Ia terdiam sebentar, teringat gerbong batubara yang ia susun bersama Adik.

**Pasukan Laskar** (Berbisik dari kejauhan) Kosong, No! Siram sekarang!

#### Misi Gameplay B2: Jejak Bensin

*(Dipicu setelah baris Pasukan Laskar "Kosong, No! Siram sekarang!", sebelum paragraf "Sumarno menarik napas dalam-dalam dan menuang bensin...". Paragraf itu menjadi narasi penutup setelah misi.)*

**Tampilan:** denah atas Stasiun Barat (lantai kayu). Ada marker **Sudut Barat** (titik awal, paling jauh dari pintu) dan marker **Pintu Samping** (titik akhir). Di pojok ada **meter bensin** 100%. Petunjuk UI: "Tahan klik dan seret untuk menuang bensin sampai ke pintu".

**Aturan:**

- Pemain menahan klik kiri di Sudut Barat lalu menyeret kursor. Jejak bensin tergambar mengikuti kursor. Melepas klik berarti jeda (meter tidak turun). Melanjutkan harus dari ujung jejak terakhir, tidak boleh melompat.
- Tembok dan perabot menghalangi. Jejak hanya bisa di lantai kosong.
- Meter turun sebanding dengan panjang jejak. **Anggaran bensin** = 1,25 kali panjang rute minimal yang melewati ketiga titik kunci lalu ke pintu (rute efisien memakai ±80% meter; nilai final disetel saat playtest).
- **3 titik kunci** (lingkaran redup berdenyut): **Balok Penyangga** (Ruang Tunggu), **Meja Loket** (kayu dan tumpukan karcis), **Lantai dekat Pintu**. Titik dianggap tersentuh jika jejak lewat dalam radius 40 px.
- Jejak harus menyentuh marker Pintu Samping. Begitu tersentuh, misi selesai dan teman Sumarno menyalakan korek secara otomatis (sesuai narasi). Api menjalar di sepanjang jejak. Titik kunci yang tersentuh menyala lebih besar sebagai umpan balik visual.

#### Dialog B2

*(Sempurna)*

**Pasukan Laskar** (Berbisik) Rapi sekali, No. Seperti sudah biasa.

**Sumarno** (Batin) Biasa? Ini kali pertama.

*(Cukup)*

**Pasukan Laskar** (Berbisik) Cukup, No. Semoga api itu mau menurut.

*(Gagal: bensin habis sebelum pintu, atau kurang dari 2 titik kunci)*

**Pasukan Laskar** (Berbisik, tajam) Bensinnya habis, No! Nyalakan dari sini, lalu lari!

Sumarno menyalakan sisa jejak dari jarak dekat dan melompat keluar lewat pintu samping. Api hanya merambat setengah jalan.

**Pasukan Laskar** Tidak habis terbakar. Biar yang lain menyelesaikan. Ayo!

#### Varian penjaga tidak ditemukan (`b1_penjaga_ditemukan` = false)

*(Diputar setelah api menyala, sebelum "Mereka berlari keluar tanpa menoleh ke belakang.")*

Sebuah batuk keras terdengar dari dalam kantor. Seorang penjaga stasiun tua berlari terhuyung menembus asap.

**Penjaga Stasiun** (Terbatuk-batuk) Tolong! Aku di dalam!

Sumarno menjatuhkan jerigen dan melompat masuk. Ia menyeret penjaga itu keluar lewat pintu samping, bajunya hangus di ujung lengan.

**Pasukan Laskar** (Pucat) Aku kira sudah kosong... Aku tidak memeriksa kantornya, No.

**Sumarno** (Batin, terengah) Hampir saja. Dan itu salahku juga.

Penjaga itu tidak berkata apa-apa. Ia hanya menatap Sumarno lama sebelum menghilang ke dalam gelap.

#### Hasil B2

| Hasil | Syarat | Stat |
| --- | --- | --- |
| Sempurna | 3 titik kunci tersentuh, sampai pintu dengan meter 10% atau lebih | Semangat Juang++ |
| Cukup | Minimal 2 titik kunci, sampai pintu | Semangat Juang+ |
| Gagal | Meter habis sebelum pintu, atau kurang dari 2 titik kunci | Tidak ada |

Variabel yang disimpan: `b2_hasil` (sempurna, cukup, gagal).

*(Scene Stasiun Timur dan Alun-alun tidak punya mekanik. Keduanya diputar sebagai montase narasi ±10 dtk. Lihat Backlog di akhir dokumen.)*

Sumarno menarik napas dalam-dalam dan menuang bensin sepanjang lantai kayu. Temannya menyalakan korek. Api menjalar cepat, menjilat dinding, lalu naik ke atap seng.

Mereka berlari keluar tanpa menoleh ke belakang.

Di Stasiun Timur, gerakan mereka semakin cepat dan semakin sunyi. Tidak ada kata yang terucap, hanya aba-aba tangan dan suara langkah di atas kerikil rel. Dalam waktu singkat, kobaran kedua menyala di kejauhan.

Terakhir, mereka tiba di alun-alun. Gedung Pemerintahan berdiri megah di bawah sinar bulan. Di bawah pohon beringin, sisa-sisa bambu runcing buatan anak-anak masih tertancap rapi di tanah.

**Sumarno** (Menatap bangunan itu) Anak-anak itu mengumpulkan bambu di sini kemarin...

**Pasukan Laskar** Makanya kita lakukan ini, No. Biar bambu-bambu itu nanti punya kota untuk dibela.

Sumarno mengangguk. Ia melangkah maju, menyiram bensin di tangga depan, lalu mundur ke belakang bersama pasukan lainnya. Sebuah ledakan sederhana mengguncang gedung. Api membubung tinggi ke langit malam, menerangi seluruh alun-alun.

### **Scene 01B-3** EXT. Jalan Keluar Kota - Menjelang Subuh

#### Pemain: Sumarno, Pasukan Laskar

Di belakang mereka, kota mulai bergemuruh. Atap-atap runtuh, dan kepulan asap tebal mengaburkan bintang-bintang. Wajah Sumarno dan temannya hitam oleh jelaga, napas mereka berat.

Langit di timur mulai memucat tipis.

**Pasukan Laskar** No! Sudah hampir subuh! Kamu masih ingat janjimu ke ibumu?

**Sumarno** (Tersentak) Astaga... iya! Posko!

**Pasukan Laskar** Cepat naik ke lereng sekarang! Biar sisanya kami yang urus. Jangan sampai Pamanmu benar-benar turun gunung buat memukulimu!

**Sumarno** (Tertawa kecil di tengah napas yang tersengal) Terima kasih, Kawan. Hati-hati!

Keduanya saling menepuk bahu. Sumarno berbalik dan berlari menaiki jalan setapak menuju lereng, sementara temannya menghilang kembali ke dalam asap.

#### Misi Gameplay B3: Lari Sebelum Subuh

*(Dipicu setelah paragraf "Sumarno berbalik dan berlari menaiki jalan setapak menuju lereng...".)*

**Tampilan:** pandangan dari belakang Sumarno, jalan setapak menanjak dengan 3 lajur (kiri, tengah, kanan). Langit di atas berubah perlahan dari gelap ke pucat sebagai **timer fajar**. Di atas ada bar **Jarak ke Posko**. Petunjuk UI: "Ketuk SPASI untuk berlari, ← / → untuk berpindah lajur".

**Aturan:**

- **Lari:** setiap ketukan SPASI menambah kecepatan. Kecepatan turun perlahan jika berhenti mengetuk. Mengetuk stabil ±5 kali per dtk cukup untuk sampai dalam ±25 dtk.
- **Puing jatuh:** 10 sampai 12 puing sepanjang misi, selang 1,5 sampai 2,5 dtk, jatuh di satu lajur acak. Bayangan peringatan muncul 0,7 dtk sebelum jatuh. Pemain menghindar dengan ← / →.
- **Tabrakan:** Sumarno terhuyung 0,8 dtk (kecepatan menjadi 0) dan `lari_tabrakan` bertambah 1. Tidak ada gagal karena tabrakan.
- **Timer fajar:** 30 dtk. Jika Sumarno tiba di posko sebelum langit terang penuh, hasilnya Tepat Waktu. Jika tidak, hasilnya Terlambat dan Scene 01B-4 memakai varian.

#### Dialog B3

*(Setiap tabrakan, pilih satu acak)*

**Sumarno** (Batin, terengah) Jangan berhenti.

**Sumarno** (Batin, terengah) Satu langkah lagi.

*(Sempurna: tiba tepat waktu tanpa tabrakan)*

**Sumarno** (Batin, terengah) Janji, Bu. Marno sampai sebelum matahari.

*(Terlambat: langit terang sebelum tiba)*

**Sumarno** (Batin, terengah) Terlambat... Paman pasti marah.

#### Hasil B3

| Hasil | Syarat | Stat | Scene 01B-4 |
| --- | --- | --- | --- |
| Sempurna | Tepat Waktu, 0 tabrakan | Semangat Juang++ | Naskah asli |
| Cukup | Tepat Waktu, 1 tabrakan atau lebih | Semangat Juang+ | Naskah asli |
| Terlambat | Tiba setelah langit terang | Tidak ada | Varian Terlambat (lihat Scene 01B-4) |

Variabel yang disimpan: `b3_hasil` (sempurna, cukup, terlambat), `lari_tabrakan`.

### **Scene 01B-4** EXT. Posko Evakuasi, Lereng Gunung Slamet - Subuh

#### Pemain: Sumarno, Ibu, Adik, Paman

Sumarno tiba di posko dengan baju kotor dan napas tersengal. Langit mulai berwarna biru keabuan. Dari kejauhan, ia melihat Ibu sedang duduk di depan tenda sambil memeluk Adik yang tertidur.

**Sumarno** Bu!

Ibu mendongak. Wajahnya yang sembap seketika berubah lega. Ia berdiri dan langsung memeluk Sumarno erat-erat.

**Ibu** Alhamdulillah... Ibu kira kamu tidak jadi datang, No.

**Sumarno** Marno janji, kan Bu. Maaf Marno terlambat.

Paman muncul dari balik tenda dengan wajah garang yang dibuat-buat, kedua tangannya bertolak pinggang.

**Paman** Matahari belum terbit. Hari ini kamu selamat dari Paman, No.

**Sumarno** (Tersenyum lelah) Terima kasih, Paman.

#### Varian Terlambat (`b3_hasil` = terlambat)

*(Ganti rangkaian baris dari Ibu "Alhamdulillah... Ibu kira kamu tidak jadi datang, No." sampai Sumarno "Terima kasih, Paman." dengan versi di bawah. Langit sudah terang oranye keemasan, bukan biru keabuan. Adegan Adik "Kakak bau asap!" dan seterusnya tetap sama.)*

**Ibu** Alhamdulillah... Ibu hampir saja minta Paman menyusulmu, No.

**Sumarno** Maaf, Bu. Marno terlambat.

Paman muncul dari balik tenda. Kali ini wajah garangnya tidak dibuat-buat.

**Paman** Matahari sudah terbit, No. Paman bilang apa semalam?

**Sumarno** (Menunduk) Maaf, Paman...

Ibu menahan senyum di sela matanya yang masih sembap.

**Ibu** Sudah, Mas. Yang penting dia pulang.

**Paman** (Mendengus, lalu mengacak rambut Sumarno) Kali ini Paman maafkan. Lain kali Paman benar-benar turun gunung.

**Sumarno** (Tersenyum lelah) Terima kasih, Paman.

Adik terbangun dan mengucek matanya. Begitu melihat Sumarno, ia langsung menghambur memeluk kaki kakaknya.

**Adik** Kakak! Kakak bau asap!

Belum sempat Sumarno menjawab, terdengar ledakan besar dari arah kota. Tanah di bawah kaki mereka bergetar pelan. Semua orang di posko serentak menoleh.

Sumarno berjalan ke tepi tebing tempat warga lain sudah berdiri. Dari atas sana, Purwokerto terlihat seperti lautan api, kobaran jingga yang membara dari ujung ke ujung kota.

Sumarno terdiam. Tangannya yang masih berbau bensin mengepal pelan di sisi tubuhnya. Api itu adalah api yang ia nyalakan dengan tangannya sendiri.

**Sumarno** (Berbisik) Purwokerto...

Ibu berdiri di sampingnya dan menggenggam tangannya tanpa berkata apa-apa. Di kejauhan, asap hitam naik menutupi bulan yang perlahan memudar bersama datangnya fajar.

## Variabel dan Integrasi

Prasyarat: `jalur_bab2` (paman atau laskar) dibaca dari pilihan Bab 2. Jalur A hanya memainkan A1 dan A2. Jalur B hanya memainkan B1, B2, dan B3.

| Variabel | Nilai | Diset di | Dipakai di |
| --- | --- | --- | --- |
| `a1_hasil` | sempurna, cukup, gagal | A1 | Stat Ikatan Keluarga |
| `bekal_terbawa` | 0 sampai 2 (awal 2) | A1 | Usulan: jumlah token jatah Bagi Jatah Hari 1 (Bab 6, Lindungi Keluarga) |
| `warga_dibantu` | 0 sampai 2 | A1 | Stat kecil; opsional untuk dialog Warga Pengungsi di Bab 4 |
| `a2_hasil` | tenang, cukup, cemas | A2 | Varian dialog Scene 01A-1, Stat Ikatan Keluarga |
| `b1_penjaga_ditemukan` | true atau false | B1 | Varian akhir B2, Stat Semangat Juang |
| `b2_hasil` | sempurna, cukup, gagal | B2 | Dialog B2, Stat Semangat Juang |
| `b3_hasil` | sempurna, cukup, terlambat | B3 | Varian Scene 01B-4, Stat Semangat Juang |
| `lari_tabrakan` | angka | B3 | Hanya statistik |

### Catatan untuk implementasi

- Dokumen ini hanya berisi naskah. Engine game dan kode yang sudah ada belum dilihat, jadi struktur di bawah bersifat engine-agnostik dan perlu disesuaikan.
- Buat setiap misi sebagai **modul mandiri**: `start(params)` menampilkan layar misi di atas scene (dialog dijeda), dan `onComplete(hasil)` mengembalikan objek `{ tingkat, statDelta, flags }`. Contoh: `{ tingkat: "sempurna", statDelta: { semangatJuang: +2 }, flags: { b3_hasil: "sempurna" } }`.
- Dialog dan varian dijalankan oleh sistem visual novel yang sudah ada, bukan oleh modul misi.
- Semua parameter angka (drift, anggaran bensin, selang puing, ambang meter) ditaruh di satu objek konfigurasi agar mudah disetel saat playtest.
- Input: keyboard dan mouse. Semua misi bisa dijeda (tombol Esc).
- "Mode Cerita" (opsional) memanggil `onComplete` langsung dengan tingkat Sempurna tanpa menampilkan layar misi.

### Keputusan terbuka

- **Nilai angka stat:** apakah ++ = +10 dan + = +5 sesuai skala 0 sampai 100 di Bab 7?
- **Efek `bekal_terbawa` ke Bab 6:** usulan Jalur A: token Bagi Jatah Hari 1 = 2 + `bekal_terbawa`, sedangkan Jalur B tetap 3. Perlu dicek supaya Jalur A tidak terlalu diuntungkan.
- **Bab 4, Scene 01:** baris Sumarno "Marno nyaris telat" cukup cocok untuk kedua varian 01B-4. Tidak perlu diubah, tetapi boleh dipertimbangkan.

### Backlog (di luar scope Bab 3)

- **Aba-aba Tangan** (Stasiun Timur): meniru urutan sinyal tangan dengan tombol panah, gaya Simon. Mistake hanya menambah bunyi.
- **Sumbu dan Bambu** (Alun-alun): klik bambu runcing buatan anak-anak untuk memunculkan kenangan, lalu tahan SPASI menyalakan sumbu dan lari berlindung.
- **Bagi Selimut** (Posko, Jalur A): seret token selimut dan air ke Ibu, Adik, dan Paman sebagai pratinjau Bagi Jatah di Bab 6.
