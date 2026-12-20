# Konsep FP: SekelasYuk

**Intinya:** tata usaha menyusun jadwal tanpa bentrok, lalu mahasiswa mencari kelas yang cocok dari jadwal itu.

**Mata kuliah:** Matematika Diskrit, tugas aplikasi teori graf
**Deadline:** Rabu, 23 Desember 2026, 23.59
**Yang dikumpulkan:** link dashboard, PPT, dan video penjelasan

## 1. Alurnya

| | Fitur 1: Susun jadwal | Fitur 2: Cari kelas |
|---|---|---|
| Pengguna | Tata usaha | Mahasiswa |
| Isian | Dosen, matkul, semester, kelas | Matkul sendiri dan matkul teman |
| Hasil | Hari dan sesi untuk tiap kelas | Saran kelas A sampai D |

Mahasiswa **tidak bisa mengubah jadwal**, hanya memilih dari kelas yang sudah ada.

**Kenapa Fitur 2 dibutuhkan?** Kalau semua matkul diambil dari satu paket, misalnya semester 3 kelas A, jadwalnya pasti aman. Masalah muncul saat ada yang mengulang matkul semester lain. Kelasnya harus dicampur, dan di situlah bisa bentrok.

Sesi yang tersedia, Senin sampai Jumat: **1** (07.00-09.30), **2** (09.40-11.20), **3** (12.30-15.00), **4** (15.30-18.00). Jadi ada 5 x 4 = **20 slot**. Satu matkul dianggap satu sesi per minggu.

## 2. Fitur 1: menyusun jadwal

| Di teori graf | Di aplikasi |
|---|---|
| Simpul | Satu kelas, misalnya Kalkulus 1 kelas A |
| Sisi | Dosennya sama, **atau** satu paket (semester dan kelasnya sama) |
| Warna | Slot, misalnya Senin sesi 1 |

Aturan paket diperlukan karena mahasiswa semester 1 kelas A mengikuti semua matkul semester 1 kelas A.

### Langkah greedy

1. Buat graf konflik.
2. Urutkan simpul dari derajat terbesar (Welsh-Powell).
3. Untuk tiap simpul, coret slot yang sudah dipakai tetangganya.
4. Dari slot yang tersisa, pilih yang penaltinya terkecil.
5. Beri ruang yang masih kosong di slot itu, dahulukan ruang yang paling jarang dipakai.
6. Ulangi sampai semua kelas dapat slot dan ruang.

Di PPT, slot yang dipilih selalu yang paling awal. Kalau begitu, jadwalnya menumpuk di Senin dan Selasa. Karena itu kita memakai penalti supaya:

- satu paket dan satu dosen paling banyak 2 kelas sehari,
- kelas A sampai D untuk matkul yang sama ada di jam berbeda, jadi mahasiswa mengulang punya lebih banyak pilihan,
- kelas tersebar merata selama seminggu.

Ini hanya keinginan, bukan larangan. Yang wajib hanya dosen, paket, dan ruang.

### Kenapa jadwalnya dijamin ada?

Satu simpul dengan derajat d hanya bisa dihalangi paling banyak d slot. Jadi greedy butuh paling banyak **derajat terbesar + 1** slot.

Di data contoh (60 kelas, 20 dosen), derajat terbesarnya 7. Artinya paling banyak butuh 8 slot, sedangkan tersedia 20. Jadwalnya **pasti ada**.

**Kalau ruangnya terbatas**, sebagian slot bisa penuh. Dengan 60 kelas dan 6 ruang, saat kelas terakhir ditempatkan paling banyak ada 59 : 6 = 9 slot yang penuh (dibulatkan ke bawah). Jadi satu kelas terhalang paling banyak di 7 + 9 = 16 slot, masih di bawah 20. Jadwalnya tetap **pasti ada**.

Jaminan ini hilang kalau ruang atau hari kuliahnya terlalu sedikit, misalnya hanya 4 ruang. Jadwalnya mungkin tetap ketemu, tapi tidak dijamin. Kalau ada kelas yang tidak kebagian, aplikasi menyebutkan kelasnya.

## 3. Fitur 2: mencari kelas

| Di teori graf | Di aplikasi |
|---|---|
| Simpul | Satu matkul yang diambil satu orang atau satu rombongan |
| Sisi | Ada orang yang mengambil keduanya |
| Warna | Waktu kelas A, B, C, atau D yang dibuka |

Bedanya dengan Fitur 1, tiap simpul hanya boleh memakai waktu kelas yang memang ada. Ini disebut *list coloring*.

| Mode | Artinya |
|---|---|
| **Bareng** | Matkul yang sama wajib sekelas. Simpulnya digabung. |
| **Fleksibel** | Diusahakan sekelas. Kalau buntu, rombongannya dipecah. |
| **Terpisah** | Tiap orang dicari sendiri-sendiri. |

### Langkah greedy

1. Hitung kelas yang masih bisa dipilih untuk tiap simpul.
2. Dahulukan simpul yang sisa pilihannya paling sedikit. Kalau sama, yang derajatnya terbesar.
3. Pilih kelas dengan penalti terkecil, sesuai keinginan pengguna (hindari pagi, ada jeda, banyak hari libur, tipe kelas sama).
4. Ulangi sampai selesai atau buntu.

### Contoh hitungan manual

Tian mengambil KAL, FIS, LOG. Tisna mengambil KAL, LOG, SD. Keduanya memilih mode **bareng**, tanpa preferensi lain.

| Mata kuliah | Kelas yang dibuka |
|---|---|
| KAL | Senin sesi 1, Selasa sesi 2 |
| FIS | Senin sesi 1 |
| LOG | Senin sesi 2, Selasa sesi 2 |
| SD | Senin sesi 2, Rabu sesi 1 |

```mermaid
graph LR
    KAL["KAL (Tian + Tisna)"] --- LOG["LOG (Tian + Tisna)"]
    KAL --- FIS["FIS (Tian)"]
    LOG --- FIS
    KAL --- SD["SD (Tisna)"]
    LOG --- SD
```

| Urutan | Mata kuliah | Jumlah pilihan | Derajat | Tidak bisa dipakai | Dipilih |
|---|---|---|---|---|---|
| 1 | FIS | 1 | 2 | - | Senin sesi 1 |
| 2 | KAL | 2 | 3 | Senin sesi 1 (FIS) | Selasa sesi 2 |
| 3 | LOG | 2 | 3 | Selasa sesi 2 (KAL) | Senin sesi 2 |
| 4 | SD | 2 | 2 | Senin sesi 2 (LOG) | Rabu sesi 1 |

Hasilnya tidak bentrok, dan Tian serta Tisna sekelas di KAL dan LOG.

Kalau KAL diproses lebih dulu, ia akan mengambil Senin sesi 1 dan FIS jadi tidak kebagian. Itulah alasan mata kuliah dengan pilihan paling sedikit didahulukan.

## 4. Hasil uji

**Fitur 1**, pada 200 data acak (60 kelas, 20 dosen): **0 bentrok dan 0 kelas gagal**. Kalau jadwalnya dipadatkan, rata-rata slot yang dipakai:

| Metode | Slot |
|---|---|
| Sisa slot paling sedikit dulu | 6,5 |
| Derajat terbesar dulu (Welsh-Powell) | 6,8 |
| Sesuai urutan data | 7,0 |
| *Batas bawah (tidak mungkin kurang dari ini)* | 6,4 |

**Fitur 2**, dari 197 data acak yang punya solusi (3 orang, matkul campuran semester, 35% kelas ditutup):

| Metode | Ketemu | Setara yang terbaik |
|---|---|---|
| Pilihan paling sedikit dulu | 197 | 69 (35%) |
| Derajat terbesar dulu (Welsh-Powell) | 183 | 53 (27%) |
| Sesuai urutan data | 182 | 51 (26%) |

Penalti metode utama rata-rata 7% lebih besar daripada yang terbaik. Semua angka ini dari data acak, bukan data asli.

## 5. Keterbatasan yang harus bisa kita jelaskan

- **Greedy tidak selalu optimal.** Pilihan yang sudah dikunci tidak ditinjau lagi. Di Fitur 2, hanya 35% yang persis sebagus pilihan terbaik.
- **Semua ruang dianggap sama.** Kapasitas dan jenis ruang, misalnya lab, tidak diperhitungkan.
- **SKS diabaikan.** Matkul 4 SKS seharusnya butuh lebih dari satu sesi.
- **Tidak ada database.** Jadwal dari file yang diunggah hanya terlihat di browser itu dan hilang saat dimuat ulang. Yang dilihat semua orang adalah `data/mengajar.csv`.
- **Tidak ada login**, jadi halaman tata usaha bisa dibuka siapa saja.

## 6. Pertanyaan yang mungkin muncul

| Pertanyaan | Jawaban singkat |
|---|---|
| Di mana greedy-nya? | Tiap kelas langsung dikunci ke slot terbaik saat itu dan tidak diubah lagi |
| Kenapa tidak coba semua? | 60 kelas dan 20 slot berarti 20^60 kemungkinan |
| Kenapa paling banyak 8 slot? | Derajat terbesar 7, ditambah 1, kalau ruangnya tidak dibatasi |
| Kenapa urutannya penting? | Yang paling banyak konfliknya paling sulit ditempatkan kalau belakangan |
| Data dosennya asli? | Namanya asli, pembagian mengajarnya karangan |

## 7. Pembagian kerja

| Hari | Orang 1: Algoritma | Orang 2: Web | Orang 3: Design dan PPT |
|---|---|---|---|
| Minggu 20 | Baca `src/susun.py` dan `src/logic.py` | Push dan cek aplikasi online | Cek tampilan, catat revisi |
| Senin 21 | Slide algoritma dan hitungan manual | Slide cara pakai, perbaiki bug | Susun PPT |
| Selasa 22 | Latihan tanya jawab bersama | Cek link dari HP dan laptop lain | Rekam video bersama |
| Rabu 23 | Cek akhir | Bangunkan aplikasi | Kumpulkan sebelum malam |
