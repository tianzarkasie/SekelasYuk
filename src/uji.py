"""Uji kedua fitur pada data acak.

Jalankan: python -m src.uji
Hasilnya disimpan ke src/hasil_uji.py dan ditampilkan di halaman Uji algoritma.
"""
import pprint
import random

from src.data import KURIKULUM, beri_kode, jadi_kelas
from src.logic import METODE, Aturan, coba_semua, greedy, penalti
from src.susun import METODE_SUSUN, Ajar, batas_bawah, derajat_terbesar, hitung_bentrok, susun

ATURAN = Aturan(bobot_pagi=1, bobot_jeda=1, bobot_libur=2, bobot_paket=1)


def data_acak(rng, dosen=20):
    """Semester 1, 3, 5 dengan 5 matkul dan 4 kelas, dosennya diacak."""
    matkul = [(m, s) for s in (1, 3, 5) for m in rng.sample(KURIKULUM[s], 5)]
    kode = beri_kode(m for m, _ in matkul)
    return [Ajar(f"Dosen {rng.randrange(dosen) + 1}", m, s, k, kode[m]) for m, s in matkul for k in "ABCD"]


def mahasiswa_acak(rng, kelas):
    """Tiga orang. Masing-masing mengambil 5 matkul dari semester campuran."""
    matkul = sorted({k.matkul for k in kelas})
    bersama = rng.sample(matkul, 7)
    return {n: rng.sample(bersama, 5) for n in ("Tian", "Tisna", "Cepe")}


def uji_susun(n=200, benih=2026):
    """Berapa slot yang dipakai kalau selalu memilih slot paling awal?"""
    rng = random.Random(benih)
    r = dict(data=n, bentrok=0, gagal=0, slot=dict.fromkeys(METODE_SUSUN, 0), minimum=0, jaminan=0)
    for _ in range(n):
        data = data_acak(rng)
        r["minimum"] += batas_bawah(data)
        r["jaminan"] += derajat_terbesar(data) + 1
        for m in METODE_SUSUN:
            r["slot"][m] += len(set(susun(data, m, sebar=False).pilihan.values()))
            h = susun(data, m)
            r["bentrok"] += hitung_bentrok(h.pilihan)
            r["gagal"] += len(h.gagal)
    for k in ("minimum", "jaminan"):
        r[k] /= n
    r["slot"] = {m: v / n for m, v in r["slot"].items()}
    return r


def uji_cari(n=200, benih=2026):
    """Seberapa sering greedy menemukan kelas, dan seberapa sering hasilnya terbaik?"""
    rng = random.Random(benih)
    r = dict(data=n, ada_solusi=0, ketemu=dict.fromkeys(METODE, 0), setara=dict.fromkeys(METODE, 0),
             lebih=dict.fromkeys(METODE, 0))
    for _ in range(n):
        kelas = jadi_kelas(susun(data_acak(rng)).pilihan)
        # Sebagian kelas dianggap tutup supaya pencariannya tidak terlalu mudah.
        kelas = [k for k in kelas if rng.random() > 0.35]
        peserta = mahasiswa_acak(rng, kelas)
        terbaik = coba_semua(peserta, kelas, "bareng", ATURAN).pilihan
        if terbaik is None:
            continue
        r["ada_solusi"] += 1
        for m in METODE:
            g = greedy(peserta, kelas, "bareng", ATURAN, m)
            r["ketemu"][m] += g.berhasil
            if g.berhasil:
                nilai, batas = penalti(g.pilihan, ATURAN), penalti(terbaik, ATURAN)
                r["setara"][m] += nilai == batas
                r["lebih"][m] += nilai / batas - 1
    r["lebih"] = {m: v / r["ketemu"][m] for m, v in r["lebih"].items()}
    return r


if __name__ == "__main__":
    hasil = dict(susun=uji_susun(), cari=uji_cari())
    isi = pprint.pformat(hasil, sort_dicts=False)
    with open("src/hasil_uji.py", "w", encoding="utf-8") as f:
        f.write(f'"""Dibuat otomatis oleh python -m src.uji. Jangan diubah manual."""\nHASIL = {isi}\n')
    print(isi)
