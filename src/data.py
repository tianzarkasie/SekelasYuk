"""Membaca data mengajar dari CSV atau Excel, lalu memeriksanya."""
import csv
import io
import re

import pandas as pd

from src.logic import Kelas
from src.susun import Ajar

KOLOM = ["dosen", "matkul", "semester", "kelas"]

# Matkul wajib S1 Sains Data ITS, dari handbook.its.ac.id. Dipakai untuk mengisi
# semester kalau kolom itu kosong di file yang diunggah.
KURIKULUM = {
    1: ["Biologi", "Aljabar Linier", "Statistika Dasar", "Dasar Pemrograman", "Pengantar Sains Data",
        "Fisika Mekanika", "Kalkulus 1"],
    2: ["Teori Statistika I", "Metode Numerik", "Manajemen Basis Data", "Pemrograman Open Source",
        "Visualisasi Data Eksploratori", "Kalkulus 2"],
    3: ["Matematika Diskrit", "Teori Statistika II", "Data Warehouse", "Teknik Sampling dan Data Wrangling",
        "Pengantar Struktur Data dan Algoritma", "Pemodelan Statistika"],
    4: ["Data Privacy and Security", "Komputasi Sains Data", "Pemodelan Stokastik", "Analisis Data Multivariat",
        "Data Mining", "Desain dan Analisis Simulasi", "Metode Optimasi"],
    5: ["Pengolahan Citra dan Suara", "Unsupervised Machine Learning", "Metode Optimasi Metaheuristik",
        "Supervised Machine Learning", "Analisis Big Data", "Text Mining"],
    6: ["Proyek Sains Data", "Analitika Bisnis"],
}
SEMESTER = {m.lower(): s for s, daftar in KURIKULUM.items() for m in daftar}
ROMAWI = {"i": "1", "ii": "2", "iii": "3", "iv": "4"}


def singkatan(matkul):
    """Kalkulus 1 -> KAL1, Matematika Diskrit -> MD, Teori Statistika II -> TS2."""
    kata = [k for k in re.findall(r"\w+", matkul) if k.lower() not in ("dan", "and", "untuk")]
    angka = "".join(ROMAWI.get(k.lower(), k) for k in kata if k.isdigit() or k.lower() in ROMAWI)
    kata = [k for k in kata if not k.isdigit() and k.lower() not in ROMAWI]
    huruf = kata[0][:3] if len(kata) == 1 else "".join(k[0] for k in kata[:5])
    return (huruf + angka).upper()


def beri_kode(matkul):
    """Singkatan yang dijamin tidak kembar. {nama matkul: kode}"""
    kode = {}
    for m in dict.fromkeys(matkul):
        k = dasar = singkatan(m) or "MK"
        ke = 2
        while k in kode.values():
            k, ke = f"{dasar}-{ke}", ke + 1
        kode[m] = k
    return kode


def _teks(nilai):
    teks = "" if nilai is None else re.sub(r"\s+", " ", str(nilai)).strip()
    return "" if teks.lower() in ("nan", "none", "<na>") else teks


def ubah_mengajar(baris):
    """Ubah baris tabel menjadi Ajar. Kembalikan (daftar, masalah)."""
    data, masalah, sudah, ejaan = [], [], set(), {}
    for i, b in enumerate(baris, 1):
        isi = {k: _teks(b.get(k)) for k in KOLOM}
        if not any(isi.values()):
            continue
        # Beda huruf besar-kecil dianggap sama, memakai ejaan yang pertama muncul.
        dosen = ejaan.setdefault(("d", isi["dosen"].lower()), isi["dosen"])
        matkul = ejaan.setdefault(("m", isi["matkul"].lower()), isi["matkul"])
        kelas = isi["kelas"].upper()
        if not (dosen and matkul and kelas):
            masalah.append(f"Baris {i}: dosen, matkul, dan kelas harus diisi.")
            continue
        try:
            semester = int(float(isi["semester"])) if isi["semester"] else SEMESTER.get(matkul.lower())
        except ValueError:
            masalah.append(f"Baris {i}: semester harus angka.")
            continue
        if semester is None:
            masalah.append(f"Baris {i}: semester {matkul} tidak diketahui, isi kolom semester.")
        elif not 1 <= semester <= 8:
            masalah.append(f"Baris {i}: semester harus 1 sampai 8.")
        elif (matkul, kelas) in sudah:
            masalah.append(f"Baris {i}: {matkul} kelas {kelas} sudah ada.")
        else:
            sudah.add((matkul, kelas))
            data.append((dosen, matkul, semester, kelas))
    kode = beri_kode(m for _, m, _, _ in data)
    return [Ajar(*d, kode[d[1]]) for d in data], masalah


def baca_unggahan(nama, isi):
    """Baca file CSV atau Excel yang diunggah. Kembalikan daftar baris."""
    if nama.lower().endswith(".xlsx"):
        df = pd.read_excel(io.BytesIO(isi), dtype=str)
    else:
        try:
            teks = isi.decode("utf-8-sig")
        except UnicodeDecodeError:
            teks = isi.decode("cp1252", errors="replace")
        # Excel berbahasa Indonesia memakai titik koma sebagai pemisah.
        judul = teks.split("\n", 1)[0]
        df = pd.read_csv(io.StringIO(teks), dtype=str, sep=";" if judul.count(";") > judul.count(",") else ",")
    df.columns = [str(k).strip().lower() for k in df.columns]
    df = df.rename(columns={"mata kuliah": "matkul", "nama dosen": "dosen", "smt": "semester"})
    kurang = [k for k in ("dosen", "matkul", "kelas") if k not in df.columns]
    if kurang:
        raise ValueError("Kolom yang belum ada: " + ", ".join(kurang))
    return df.to_dict("records")


def baca_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def baca_mengajar(path):
    data, masalah = ubah_mengajar(baca_csv(path))
    if masalah:
        raise ValueError("\n".join(masalah))
    return data


def baca_peserta(path):
    peserta = {}
    for b in baca_csv(path):
        peserta.setdefault(b["nama"].strip(), []).append(b["matkul"].strip())
    return peserta


def jadi_kelas(pilihan, ruang=None):
    """Hasil Fitur 1 menjadi daftar kelas untuk Fitur 2."""
    return sorted((Kelas(a.matkul, a.kelas, h, s, a.dosen, a.semester, a.kode, (ruang or {}).get(a, 0))
                   for a, (h, s) in pilihan.items()),
                  key=lambda k: (k.semester, k.matkul, k.tipe))
