# 1947: Before The Mist – Story Flowcharts

Flowcharts for the visual novel storyline (Bab 1 – Bab 11). Render in any Mermaid-compatible viewer (Obsidian, GitHub, VS Code, mermaid.live).

---

## 1. Main Story Flow (Overview)

```mermaid
flowchart TD
    START([Start]) --> B1

    subgraph BABAK1["Babak 1: Taktik Bumi Hangus"]
        B1["Bab 1: Suasana Keseharian Sumarno<br/>Dapur, Paman bawa singkong, ruang tengah"]
        B1 --> B2["Bab 2: Ketukan Pintu Malam<br/>Paman: Belanda mendekat, evakuasi"]
        B2 --> C1{{"PILIHAN 1<br/>Ikut siapa?"}}
        C1 -->|"Pergi bersama Paman"| B3A["Bab 3A: Jalan Setapak ke Lereng<br/>Adik: kenapa langit merah?"]
        C1 -->|"Pergi bersama Pasukan Laskar"| B3B["Bab 3B: Bumi Hangus<br/>Bakar Stasiun Barat, Timur, Gedung Pemerintahan"]
        B3A --> P3A["Posko Evakuasi: Sumarno melihat kota jadi lautan api"]
        B3B --> P3B["Posko Evakuasi: Sumarno tiba menjelang subuh,<br/>menepati janji pada Ibu"]
    end

    P3A --> B4
    P3B --> B4

    subgraph BABAK2["Babak 2: Warga Melawan Penjajah Belanda"]
        B4["Bab 4: Warga Melawan Penjajah<br/>Belanda masuk kota 31 Juli 1947<br/>Hujan meriam di Baseh"]
        B4 --> B4D["Paman mengajak Sumarno jadi mata di kota<br/>Ibu merestui, Adik memberi cangkang keong"]
        B4D --> B5["Bab 5: Tiba di Kota untuk Bertarung<br/>Jalur tikus, markas penggilingan padi"]
        B5 --> MAP{{"PILIHAN 2: Peta Karung<br/>Pilih aktivitas malam ini"}}
        MAP -->|"Jalan-jalan Kota"| B6A["Bab 6A: Telik Sandi"]
        MAP -->|"Jalur Truk"| B6B["Bab 6B: Penyergapan"]
        MAP -->|"Lereng Baseh"| B6C["Bab 6C: Lindungi Keluarga"]
        B6A --> LOOP{"Slot aktivitas<br/>tersisa?"}
        B6B --> LOOP
        B6C --> LOOP
        LOOP -->|"Ya (maks 6 slot)"| MAP
        LOOP -->|"Tidak"| B7
        B7["Bab 7: Kabut Menipis<br/>Jembatan Agustus 1947 - Desember 1948"]
    end

    B7 --> BABAK3

    subgraph BABAK3["Babak 3: Konsolidasi & Kemerdekaan"]
        B8["Bab 8: Sabotase<br/>Layar Bekal, 3 Target berurutan:<br/>Kabel Lingkar, Rel Kereta, Gudang Amunisi"]
        B8 --> B9["Bab 9: Tikus yang Hidup<br/>Penyelamatan sandera, Interogasi Mayer (3 Babak),<br/>pelarian & pulang ke Baseh"]
        B9 --> B10["Bab 10: Kabut Terangkat<br/>10 slide non-interaktif Jan–Des 1949<br/>(Agresi II, Serangan Umum, KMB, Kedaulatan)"]
        B10 --> B11["Bab 11: Epilog<br/>Pulang ke Purwokerto, 4 Cameo Callback"]
    end

    B11 --> END{{"Penentuan Ending<br/>(lihat Diagram 7)"}}
    END --> FIN([Tamat])
```

---

## 2. Babak 2 Gameplay Loop (Bab 5 – Bab 6)

Setiap aktivitas terdiri dari 3 hari, dan setiap hari punya 2 misi. Kesulitan naik tiap hari. Gagal bukan game over.

```mermaid
flowchart TD
    M["Peta Karung (Bab 5 Scene 03)<br/>Pilih 1 dari 3 aktivitas"]

    M --> TS
    M --> PY
    M --> LK

    subgraph TS["Bab 6A: Telik Sandi (stat: Kewaspadaan)"]
        direction TB
        TS1["Hari 1 Mudah: Bakul Jamu"] --> TS1a["Antar Logistik: rumah Pak Tahu<br/>3 titik, tahan SPASI"]
        TS1a --> TS1b["Menyusup: Pos Jaga Pasar<br/>5 dialog, menu Tetap/Mundur"]
        TS1b --> TS2["Hari 2 Sedang: Senter di Tengah Kabut"]
        TS2 --> TS2a["Antar Logistik: surau Mantri Karto<br/>5 titik"]
        TS2a --> TS2b["Menyusup: Pos Komunikasi<br/>Rumah Dinas Asisten Residen"]
        TS2b --> TS3["Hari 3 Sulit: Di Bawah Atap yang Runtuh"]
        TS3 --> TS3a["Antar Logistik: pos hutan<br/>7 titik, Sersan Willem"]
        TS3a --> TS3b["Menyusup: Gedung Pemerintahan<br/>Markas Kolonel Mayer"]
    end

    subgraph PY["Bab 6B: Penyergapan (stat: Semangat Juang)"]
        direction TB
        PY1["Hari 1 Mudah: Rel Mati"] --> PY1a["Sergap Penjaga: 2 penjaga<br/>Cincin Merah/Kuning/Hijau"]
        PY1a --> PY1b["Jarah Gerbong: 5 gerbong<br/>risiko 15/40/65/90%"]
        PY1b --> PY2["Hari 2 Sedang: Cahaya Senter"]
        PY2 --> PY2a["Sergap Penjaga: 4 penjaga"]
        PY2a --> PY2b["Jarah Gerbong: beras, obat,<br/>kabel, peluru, senapan"]
        PY2b --> PY3["Hari 3 Sulit: Depo Lokomotif"]
        PY3 --> PY3a["Sergap Penjaga: 6 penjaga"]
        PY3a --> PY3b["Jarah Gerbong: minyak, jaket,<br/>peluru, dinamit, dokumen"]
    end

    subgraph LK["Bab 6C: Lindungi Keluarga (stat: Ikatan Keluarga)"]
        direction TB
        LK1["Hari 1 Mudah: Petak Kebun"] --> LK1a["Hujan Meriam: grid 4x4<br/>4 unit, 4 salvo"]
        LK1a --> LK1b["Bagi Jatah: 3 kebutuhan, 3 jatah"]
        LK1b --> LK2["Hari 2 Sedang: Siulan di Atas Kabut"]
        LK2 --> LK2a["Hujan Meriam: 6 unit, 5 salvo"]
        LK2a --> LK2b["Bagi Jatah: 4 kebutuhan, 3 jatah"]
        LK2b --> LK3["Hari 3 Sulit: Salvo Penutup"]
        LK3 --> LK3a["Hujan Meriam: 8 unit, 6 salvo"]
        LK3a --> LK3b["Bagi Jatah: 5 kebutuhan, 4 jatah"]
    end

    TS3b --> BACK["Scene Laporan (x.9)<br/>Sempurna / Cukup / Minim / Gagal"]
    PY3b --> BACK
    LK3b --> BACK
    BACK --> M

    PY2b -.->|"Rampasan: obat, perban, selimut, garam<br/>menambah token jatah"| LK2b
    TS2b -.->|"Intel: tembakan artileri pukul 05.00<br/>timer marker pertama jadi 4 detik"| LK2a
    TS2b -.->|"Intel: kabel telepon di jalan lingkar"| PY2
```

---

## 3. Bab 7 – Kabut Menipis (Variabel & Percabangan)

```mermaid
flowchart TD
    IN["Masuk Bab 7<br/>Data dibaca: hitungan aktivitas, cangkang keong, 3 stat"]

    IN --> S1["Scene 01: Markas Penggilingan Padi<br/>Komandan merangkum pilihan pemain"]

    S1 --> V1{"Aktivitas<br/>TERBANYAK?"}
    V1 -->|"Telik Sandi"| V1A["Dialog: Kota ini mendengarkan mereka"]
    V1 -->|"Penyergapan"| V1B["Dialog: Gudang kita penuh, gudang mereka kosong"]
    V1 -->|"Lindungi Keluarga"| V1C["Dialog: Baseh masih berdiri"]
    V1 -->|"Seimbang 2-2-2"| V1D["Dialog: Ketiganya menyala sama terang"]

    V1A --> S2
    V1B --> S2
    V1C --> S2
    V1D --> S2

    S2{"Scene 02: Harga<br/>Aktivitas PALING SEDIKIT?<br/>Tie-break: stat terkait terendah"}
    S2 -->|"Telik Sandi"| VA["Varian A: Ibu Jamu hilang<br/>Bakul kosong ditemukan"]
    S2 -->|"Penyergapan"| VB["Varian B: Pak Guru hilang<br/>Rombongan pengungsi disergap"]
    S2 -->|"Lindungi Keluarga"| VC["Varian C: Karangnangka dan Dawuhan Wetan rata<br/>Pak Lurah gendong anak-anak"]

    VA --> S3
    VB --> S3
    VC --> S3

    S3["Scene 03: Posko Baseh<br/>Sumarno mengembalikan cangkang keong ke Adik"]
    S3 --> V3{"Jumlah cangkang<br/>keong?"}
    V3 -->|"0 - 1"| V3A["Kereta pendek, 2 gerbong"]
    V3 -->|"2 - 3"| V3B["Kereta cukup panjang untuk jalan"]
    V3 -->|"4 - 5"| V3C["Kereta melewati tikar"]
    V3 -->|"6 (sempurna)"| V3D["Kereta sampai pohon mangga<br/>KUNCI Ending Emosional"]

    V3A --> S4
    V3B --> S4
    V3C --> S4
    V3D --> S4

    S4["Scene 04: Refleksi di Tebing<br/>Panel 3 stat tampil"]
    S4 --> V4{"Kondisi stat?"}
    V4 -->|"Semangat Juang terendah"| V4A["Monolog: lebih banyak menghindar"]
    V4 -->|"Ikatan Keluarga terendah"| V4B["Monolog: lama tak dekat Ibu dan Adik"]
    V4 -->|"Kewaspadaan terendah"| V4C["Monolog: masih buta pada banyak hal"]
    V4 -->|"Semua stat di bawah 50"| V4D["Monolog gelap + petunjuk 'Masih ada waktu'"]
    V4 -->|"Ada stat di atas 80"| V4E["Monolog: tangan ini cukup kuat"]

    V4A --> S5
    V4B --> S5
    V4C --> S5
    V4D --> S5
    V4E --> S5

    S5["Scene 05: Januari 1948, Markas Baru<br/>Perjanjian Renville. Bertemu Soeprapto dan Pasukan IMAM"]
    S5 --> S6["Scene 06: 19 Desember 1948<br/>Kolonel Mayer mendengar Agresi Militer II<br/>Memerintahkan jaga ketat, 'Tikus yang hidup bisa ditanyai'"]
    S6 --> S7["Scene 07: Posko Baseh, Subuh<br/>Paman bawa kabar Yogya dikepung<br/>Ibu: 'Janji yang bisa ditepati saja, No'"]
    S7 --> B3["BABAK 3: Kabut Menipis"]
```

---

## 4. Bab 8 – Sabotase (Alur Misi & Modifier)

```mermaid
flowchart TD
    B8S0["Scene 8.0: Markas Baru IMAM<br/>Briefing Soeprapto & Komandan Laskar"] --> BEKAL["Layar Bekal UI<br/>Cek Intel Telik Sandi, Rampasan Penyergapan,<br/>Ikatan Keluarga, & Konsekuensi Bab 7"]

    BEKAL --> T1["TARGET 1: Kabel Jalan Lingkar (Sedang)<br/>Merayap (5 titik) -> Pasang (1 titik) -> Kabur (3 salvo)"]
    T1 --> L1["Laporan 1: t1_grade<br/>(Sempurna / Cukup / Minim / Gagal)"]

    L1 --> T2["TARGET 2: Rel Kereta (Sulit)<br/>Merayap (7 titik, 2 penjaga) -> Pasang (2 titik) -> Kabur (4 salvo)"]
    T2 --> L2["Laporan 2: t2_grade"]

    L2 --> T3["TARGET 3: Gudang Amunisi 25 Ton (Sangat Sulit)<br/>Merayap (7 titik) -> Pasang (3 titik) -> Kabur (5 salvo)"]
    T3 --> L3{"Laporan 3: Penutup Bab 8<br/>Evaluasi targets_destroyed & imam_hit_total"}

    L3 -->|"Semua Sempurna"| R1["Bersih (clean_run = True)"]
    L3 -->|"Sebagian hancur / luka ringan"| R2["Campuran"]
    L3 -->|"<=1 sasaran atau >=3 luka"| R3["Berat"]

    R1 --> NEXT9(["Lanjut ke Bab 9"])
    R2 --> NEXT9
    R3 --> NEXT9
```

---

## 5. Bab 9 – Tikus yang Hidup (Percabangan & Interogasi)

```mermaid
flowchart TD
    B9S1["Scene 9.1: Kantor Kolonel Mayer<br/>Reaksi terhadap hasil Bab 8 (Bersih/Campuran/Berat)<br/>Mayer pasang umpan sandera di lantai 2"] --> B9S2

    B9S2{"Scene 9.2: Markas Baru<br/>Siapa sandera (Konsekuensi Bab 7)?"}
    B9S2 -->|"Varian A"| H1["Ibu Jamu"]
    B9S2 -->|"Varian B"| H2["Pak Guru"]
    B9S2 -->|"Varian C"| H3["Pak Lurah"]

    H1 --> P1
    H2 --> P1
    H3 --> P1

    P1{{"Scene 9.3: PILIHAN 1<br/>Metode Penyelamatan"}}
    P1 -->|"1. Masuk sendirian"| M1["rescue_method = 1<br/>IMAM aman di luar kota"]
    P1 -->|"2. Perlindungan IMAM"| M2["rescue_method = 2<br/>Tarjo terluka saat pengalihan<br/>(imam_wounded_in_rescue = True)"]
    P1 -->|"3. Rencana Komandan"| M3["rescue_method = 3<br/>Jeda pergantian jaga 3 menit"]

    M1 --> S94["Scene 9.4: Lantai 2 Gedung Pemerintahan<br/>Sandera lolos, Sumarno tertangkap Mayer"]
    M2 --> S94
    M3 --> S94

    S94 --> IQ{{"Scene 9.5: PILIHAN 2 — Interogasi 3 Babak<br/>Menyesatkan (Kewaspadaan >= 50) /<br/>Bertahan (Selalu ada) /<br/>Mengingat keluarga (Ikatan >= 50)"}}
    IQ --> IQM["Catat interrogation_main<br/>(mayoritas pilihan, tie-break stat tertinggi)"]

    IQM --> S96["Scene 9.6: Lorong Belakang<br/>Sandera kembali menolong Sumarno kabur<br/>+ Callback rute Bab 2 (Laskar vs Paman)"]
    S96 --> S97["Scene 9.7: Posko Baseh Subuh<br/>Sumarno kembali ke Paman, Ibu, dan Adik"]
    S97 --> NEXT10(["Lanjut ke Bab 10"])
```

---

## 6. Bab 10 & Bab 11 – Kabut Terangkat & Epilog

```mermaid
flowchart TD
    B10["Bab 10: Kabut Terangkat (Non-interaktif)<br/>Slide 10.1 – 10.10 (Januari – Desember 1949)<br/>Kabut menipis dari Tebal -> Hilang 0%"] --> B11S1

    B11S1["Bab 11 Scene 11.1: Jalan Raya ke Purwokerto<br/>4 Cameo Callback: Bab 2 (rute), Bab 7/9 (sandera),<br/>Bab 9 (Tarjo/IMAM), Bab 9 (interrogation_main)"]
    B11S1 --> END_NODE(["Penentuan Core & Emotional Ending<br/>(lihat Diagram 7)"])
```

---

## 7. Ending Conditions

Berdasarkan implementasi Bab 11 (`11_epilog.rpy`). Kondisi Emotional Ending (Scene 11.3) dapat berjalan setelah salah satu Core Ending (Scene 11.2A/B/C).

```mermaid
flowchart TD
    A(["Purwokerto kembali ke Republik<br/>Bab 11 Scene 11.2"]) --> Q1{"Semua stat > 80?<br/>Semangat Juang, Ikatan Keluarga, Kewaspadaan"}

    Q1 -->|"Ya"| FIERY["11.2A: FIERY ENDING<br/>Alun-alun Purwokerto, kebanggaan & nasionalisme Sumarno"]
    Q1 -->|"Tidak"| Q2{"Semua stat < 50?"}

    Q2 -->|"Ya"| BAD["11.2B: BAD ENDING<br/>Halaman rumah roboh, penyesalan Sumarno"]
    Q2 -->|"Tidak"| NORMAL["11.2C: STANDARD ENDING<br/>Rumah lama, tekad menata hidup kembali"]

    FIERY --> Q3{"6 cangkang keong<br/>terkumpul?"}
    BAD --> Q3
    NORMAL --> Q3

    Q3 -->|"Ya"| EMO["11.3: EMOTIONAL ENDING ADD-ON<br/>Bawah pohon mangga, 6 cangkang keong lengkap<br/>(+ baris penenang jika dari Bad Ending)"]
    Q3 -->|"Tidak"| NOEMO["Gambar Penutup standar<br/>(halaman rumah terang tanpa kabut)"]

    EMO --> Z([TAMAT — 1947: Before The Mist])
    NOEMO --> Z
```

---

## Catatan

- **Pilihan 1 (Bab 2)** memengaruhi dialog di Bab 4, 5, 6, Bab 7 Scene 05, Bab 9 Scene 9.6, dan Bab 11 Cameo 1.
- **Pilihan 2 (Bab 5)** diulang hingga slot aktivitas habis (maks 6 slot: 2 aktivitas x 3 hari, sesuai Bab 7), serta menentukan modifier **Layar Bekal** di Bab 8.
- **Bab 8–11** telah diimplementasikan di `game/src/main/3_consolidation/`.
