# File untuk mencoba fitur Susun jadwal

Unggah satu per satu di bagian **Data mengajar**. Pembagian mengajarnya karangan.
Hasil di bawah memakai pengaturan awal: 5 hari dan 6 ruangan.

| File | Yang diuji | Hasil yang benar |
|---|---|---|
| `1_semester_genap.csv` | Data normal, semester 2 dan 4 | Semua 40 kelas dapat jadwal, 0 bentrok |
| `2_tanpa_kolom_semester.csv` | Pemisah titik koma, tanpa kolom semester | Semua 14 kelas dapat jadwal, semester terisi otomatis |
| `3_dosen_terlalu_sibuk.csv` | Prof. Heri Kuswanto mengajar 22 kelas, padahal hanya ada 20 slot | 46 kelas dapat jadwal, 2 kelas gagal |
| `4_data_salah.csv` | Dosen kosong, semester bukan angka, semester 9, baris kembar, matkul tidak dikenal | File ditolak dengan 5 pesan kesalahan |
