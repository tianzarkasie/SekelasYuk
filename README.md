# SekelasYuk

Jadwal kuliah tanpa bentrok dengan pewarnaan graf secara greedy.

1. **Susun jadwal (tata usaha):** unggah data dosen, matkul, dan kelas. Jadwalnya disusun otomatis.
2. **Cari kelas (mahasiswa):** pilih matkul sendiri dan matkul teman, lalu dapat saran kelas A sampai D.

## Menjalankan di laptop

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Menjalankan tes

```bash
pip install -r requirements-dev.txt
python -m pytest
python -m src.uji       # uji ulang pada data acak, hasilnya masuk ke src/hasil_uji.py
```

## Format data mengajar

Satu baris berarti satu dosen mengajar satu matkul di satu kelas. File CSV atau Excel.

| dosen | matkul | semester | kelas |
|---|---|---|---|
| Prof. Purhadi | Aljabar Linier | 1 | B |

Kolom `semester` boleh tidak ada untuk matkul wajib S1 Sains Data ITS.
Untuk mengganti data bawaan aplikasi, ganti isi `data/mengajar.csv`.

File untuk mencoba fitur unggah ada di `data/uji_coba/`.

## Isi folder

| File | Isi |
|---|---|
| `app.py` | Pintu masuk dan menu |
| `halaman/` | Lima halaman aplikasi |
| `src/susun.py` | Fitur 1: menyusun jadwal |
| `src/logic.py` | Fitur 2: mencari kelas |
| `src/data.py` | Membaca dan memeriksa data |
| `src/uji.py` | Pengujian data acak |
| `src/simpanan.py` | Menyimpan isian pengguna |
| `src/tampilan.py`, `src/gambar.py` | Tampilan dan gambar pixel |
| `docs/konsep.md` | Konsep lengkap |

## Sumber

- Nama dosen: situs Departemen Statistika ITS. **Pembagian mengajarnya karangan.**
- Matkul per semester: handbook.its.ac.id, S1 Sains Data.
- Font Jersey 15 dan Plus Jakarta Sans memakai lisensi SIL OFL, lihat folder `static/`.
