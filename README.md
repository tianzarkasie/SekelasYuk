# Sekelas

Pilih matkul, lalu dapatkan jadwal yang tidak bentrok. Bisa sendirian atau bareng teman, memakai pewarnaan graf secara greedy.

## Menjalankan di laptop

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Menjalankan tes

```bash
pip install -r requirements-dev.txt
python -m pytest
python -m src.uji       # bandingkan metode pada 500 data acak
```

## Isi folder

| File | Isi |
|---|---|
| `app.py` | Pintu masuk dan menu |
| `halaman/` | Empat halaman aplikasi |
| `src/logic.py` | Graf konflik, greedy, dan pembanding |
| `src/data.py` | Membaca dan memeriksa data kelas |
| `src/uji.py` | Pengujian data acak |
| `src/simpanan.py` | Menyimpan isian pengguna |
| `src/tampilan.py`, `src/gambar.py` | Tampilan dan gambar pixel |
| `data/` | Contoh kelas dan peserta |
| `docs/konsep.md` | Konsep lengkap |

Font Jersey 15 dan Plus Jakarta Sans memakai lisensi SIL OFL, lihat folder `static/`.
