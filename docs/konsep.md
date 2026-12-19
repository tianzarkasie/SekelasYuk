# Konsep FP: Sekelas, Generator Jadwal Kuliah Bareng Teman

**Intinya:** pilih matkul yang mau diambil, lalu dapatkan jadwal yang tidak bentrok. Bisa sendirian atau bareng teman.

**Mata kuliah:** Matematika Diskrit, tugas aplikasi teori graf
**Deadline:** Rabu, 23 Desember 2026, 23.59
**Yang dikumpulkan:** link dashboard, PPT, dan video penjelasan

## 1. Idenya

Setiap mata kuliah dibuka dalam 4 kelas: A, B, C, dan D. Kalau semua mata kuliah diambil dari satu tipe, misalnya semua kelas A, jadwalnya pasti tidak bentrok karena sudah dipaketkan.

Masalahnya muncul saat war KRS:

- Kursi di satu paket habis, jadi harus campur kelas.
- Ingin sekelas dengan teman, tapi sisa kursinya tidak cukup untuk semua.
- Begitu kelasnya dicampur, jadwal **bisa bentrok**.

Aplikasi ini mencari campuran kelas A, B, C, D yang tidak bentrok, kursinya cukup, dan sebisa mungkin membuat kalian sekelas.

Tipe kelas **bukan** sesi. Kelas A Kalkulus dan kelas A Fisika bisa berada di hari dan sesi yang berbeda.

Aplikasi ini hanya memberi rekomendasi. Pengisian KRS tetap dilakukan di sistem kampus.

## 2. Cara pakainya

1. **Isi kelas yang dibuka**: mata kuliah, tipe kelas, hari, dan sesi. Bisa lewat tabel atau CSV. Sisa kursi boleh dikosongkan.
2. **Pilih matkul** yang mau diambil. Jadwalnya langsung muncul beserta alasannya.
3. **Kalau mau, tambahkan**: teman, mode bareng, keinginan (sesi, hari, jeda), atau kunci kelas tertentu.
4. **Pilih metode** dan lihat prosesnya langkah demi langkah.

Temanya kereta: kelas A sampai D adalah gerbong, dan sisa kursi adalah tempat duduk.

Untuk versi pertama, satu perwakilan memasukkan data semua anggota, jadi tidak perlu login atau database.

### Sesi yang tersedia

| Sesi | Jam |
|---|---|
| 1 | 07.00–09.30 |
| 2 | 09.40–11.20 |
| 3 | 12.30–15.00 |
| 4 | 15.30–18.00 |

Satu kelas dianggap memakai satu sesi penuh, supaya tidak terlalu rumit.

### Tiga mode

| Mode | Artinya |
|---|---|
| **Bareng** | Mata kuliah yang sama harus diambil di kelas yang sama. Kalau tidak mungkin, aplikasi memberi tahu penyebabnya. |
| **Fleksibel** | Diusahakan sekelas. Kalau satu mata kuliah buntu, rombongannya dipecah di mata kuliah itu saja. |
| **Terpisah** | Jadwal tiap orang disusun sendiri-sendiri, tanpa harus sekelas. |

## 3. Algoritmanya

Dasarnya adalah materi kuliah: **penjadwalan dengan pewarnaan graf secara greedy**.

| Di teori graf | Di aplikasi kita |
|---|---|
| Simpul | Mata kuliah yang diambil seseorang |
| Sisi | Dua mata kuliah yang diambil orang yang sama, jadi tidak boleh di waktu yang sama |
| Warna | Hari dan sesi, misalnya Senin sesi 1 |

**Bedanya dengan contoh di PPT:** di PPT, mata kuliah boleh ditaruh di slot mana saja. Di sini, pilihannya hanya waktu kelas A, B, C, dan D yang dibuka. Di teori graf ini disebut *list coloring*.

**Mode bareng juga dijelaskan dengan graf.** Kalau Ani dan Budi ingin sekelas Kalkulus, dua simpul Kalkulus mereka **digabung menjadi satu**. Simpul gabungan ini butuh 2 kursi. Di mode terpisah, simpulnya tidak digabung.

### Langkah greedy

1. Buat graf konflik dari mata kuliah semua anggota, lalu gabungkan simpul sesuai mode.
2. Untuk setiap simpul yang belum diproses, hitung kelas yang masih bisa dipilih. Coret kelas yang kursinya kurang, bentrok dengan tetangganya, atau melanggar batasan.
3. Dahulukan simpul yang **sisa pilihannya paling sedikit**. Kalau sama, dahulukan yang **derajatnya terbesar**.
4. Dari kelas yang tersisa, pilih yang **penaltinya terkecil**. Kalau sama, pilih yang paling awal dalam seminggu.
5. Kunci pilihan itu, lalu ulangi dari langkah 2.

Penalti bertambah kalau ada kelas pagi, dua kelas berturut-turut, atau hari kuliah tambahan. Besarnya diatur pengguna lewat slider.

Di PPT, urutannya memakai derajat terbesar. Kita mendahulukan sisa pilihan, karena mata kuliah yang tinggal punya satu kelas bisa kehabisan tempat kalau diproses belakangan.

### Metode yang bisa dipilih

| Metode | Urutan mengerjakan |
|---|---|
| **Pilihan paling sedikit dulu** | Metode utama kita, seperti langkah di atas |
| **Derajat terbesar dulu** | Welsh-Powell, seperti di PPT |
| **Sesuai urutan data** | Hanya untuk pembanding |

Ketiganya greedy dan hanya berbeda di urutannya. Hasilnya dicek dengan mencoba semua kemungkinan.

### Contoh hitungan kecil

Contoh ini sengaja dibuat kecil dan kursinya dianggap cukup, supaya bisa dihitung manual.

Ani mengambil KAL, FIS, LOG. Budi mengambil KAL, LOG, SD. Keduanya memilih mode **bareng**, tanpa preferensi lain.

| Mata kuliah | Kelas yang dibuka |
|---|---|
| KAL | Senin sesi 1, Selasa sesi 2 |
| FIS | Senin sesi 1 |
| LOG | Senin sesi 2, Selasa sesi 2 |
| SD | Senin sesi 2, Rabu sesi 1 |

```mermaid
graph LR
    KAL["KAL (Ani + Budi)"] --- LOG["LOG (Ani + Budi)"]
    KAL --- FIS["FIS (Ani)"]
    LOG --- FIS
    KAL --- SD["SD (Budi)"]
    LOG --- SD
```

| Urutan | Mata kuliah | Jumlah pilihan | Derajat | Tidak bisa dipakai | Dipilih |
|---|---|---|---|---|---|
| 1 | FIS | 1 | 2 | – | Senin sesi 1 |
| 2 | KAL | 2 | 3 | Senin sesi 1 (FIS) | Selasa sesi 2 |
| 3 | LOG | 2 | 3 | Selasa sesi 2 (KAL) | Senin sesi 2 |
| 4 | SD | 2 | 2 | Senin sesi 2 (LOG) | Rabu sesi 1 |

Hasilnya tidak bentrok, dan Ani serta Budi sekelas di KAL dan LOG.

Kalau KAL diproses lebih dulu, ia akan mengambil Senin sesi 1 dan FIS jadi tidak kebagian. Itulah alasan mata kuliah dengan pilihan paling sedikit didahulukan.

Contoh lengkap dengan 3 orang dan kelas A sampai D ada di folder `data/` dan di mockup.

## 4. Fitur yang sudah jalan

| Fitur | Hubungannya dengan algoritma |
|---|---|
| Pilih matkul, sendirian atau bareng | Membentuk simpul dan sisi |
| Mode bareng, fleksibel, terpisah | Menentukan simpul mana yang digabung |
| Sisa kursi (boleh kosong) | Membuang kelas yang tidak cukup untuk rombongan |
| Kunci kelas, pilih sesi, hindari hari | Membuang warna yang tidak boleh dipakai |
| Slider keinginan | Mengubah penalti saat memilih kelas |
| Alasan tiap kelas | Menampilkan kelas yang ditolak dan penyebabnya |
| Graf langkah demi langkah | Menunjukkan pewarnaan graf satu per satu |
| Saran saat buntu | Mencoba mode dan metode lain |
| Perbandingan metode | Menunjukkan kelebihan dan batas greedy |
| Unduh jadwal (CSV) | Menyimpan hasil |

**Tidak dikerjakan:** login, sinkronisasi ke Google Calendar, pengatur tugas, dan Dijkstra. Dijkstra dilewati karena di sini tidak ada masalah jarak atau rute.

## 5. Hasil uji dan keterbatasan

Algoritma diuji pada 500 data acak (3 orang, 6 mata kuliah, mode bareng). Dari 326 data yang memang punya jadwal yang mungkin:

| Metode | Dapat jadwal | Setara jadwal terbaik |
|---|---|---|
| Pilihan paling sedikit dulu | 325 | 207 (63%) |
| Derajat terbesar dulu (Welsh-Powell) | 300 | 160 (49%) |
| Sesuai urutan data | 296 | 149 (46%) |

Angka ini berlaku untuk data acak yang kita buat, bukan data KRS asli. Ulangi dengan `python -m src.uji`.

Yang harus bisa kita jelaskan:

- **Greedy tidak selalu optimal.** Pilihan yang sudah dikunci tidak ditinjau lagi.
- **Greedy bisa buntu** walaupun sebenarnya ada jadwal yang valid, meskipun jarang.
- **Mencoba semua kemungkinan cepat jadi berat.** Dengan 4 kelas dan 8 mata kuliah, sudah ada 4⁸ = 65.536 kombinasi.
- **Sisa kursi adalah angka saat data dimasukkan.** Saat war berlangsung, angkanya bisa berubah.

## 6. Pembagian kerja

| Hari | Orang 1: Algoritma | Orang 2: Web | Orang 3: Design dan PPT |
|---|---|---|---|
| Sabtu 19 | Baca `src/logic.py` | Push ke GitHub, deploy ke Streamlit | Cek tampilan, catat revisi |
| Minggu 20 | Isi data kelas asli | Baca `halaman/` dan `src/simpanan.py` | Baca `src/gambar.py`, revisi tampilan |
| Senin 21 | Slide algoritma dan contoh hitungan | Slide cara pakai, perbaiki bug | Susun PPT |
| Selasa 22 | Latihan tanya jawab bersama | Cek link dari HP dan laptop lain | Rekam video bersama |
| Rabu 23 | Cek akhir | Bangunkan aplikasi | Kumpulkan sebelum malam |

## 7. Yang perlu disepakati dulu

1. Apakah satu mata kuliah cukup satu pertemuan per minggu? Konsep ini menganggap iya.
2. Apakah semua kelas memakai satu sesi penuh? Konsep ini menganggap iya.
3. Sisa kursi dimasukkan manual atau lewat CSV. Tidak ada sambungan langsung ke sistem kampus.
4. Dashboard dibuat dengan Streamlit. Cek apakah dosen punya ketentuan lain.
