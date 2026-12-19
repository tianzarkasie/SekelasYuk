"""Membaca data kelas dan peserta dari CSV."""
import csv

from src.logic import HARI, SESI, Kelas

KOLOM_KELAS = ["matkul", "kelas", "hari", "sesi", "sisa_kursi"]


def ubah_kelas(baris):
    """Ubah baris tabel menjadi Kelas. Kembalikan (daftar kelas, daftar masalah)."""
    kelas, masalah, sudah = [], [], set()
    for i, b in enumerate(baris, 1):
        isi = {k: "" if b.get(k) is None or str(b.get(k)) in ("nan", "None", "<NA>")
               else str(b.get(k)).strip() for k in KOLOM_KELAS}
        if not any(isi.values()):
            continue
        try:
            sisa = int(float(isi["sisa_kursi"])) if isi["sisa_kursi"] else None
            k = Kelas(isi["matkul"].upper(), isi["kelas"].upper(),
                      isi["hari"].capitalize(), int(float(isi["sesi"])), sisa)
        except ValueError:
            masalah.append(f"Baris {i}: sesi dan sisa kursi harus angka.")
            continue
        if not k.matkul or not k.tipe:
            masalah.append(f"Baris {i}: matkul dan kelas harus diisi.")
        elif k.hari not in HARI:
            masalah.append(f"Baris {i}: hari harus Senin sampai Jumat.")
        elif k.sesi not in SESI:
            masalah.append(f"Baris {i}: sesi harus 1 sampai 4.")
        elif sisa is not None and sisa < 0:
            masalah.append(f"Baris {i}: sisa kursi tidak boleh negatif.")
        elif (k.matkul, k.tipe) in sudah:
            masalah.append(f"Baris {i}: {k.matkul} kelas {k.tipe} sudah ada.")
        else:
            sudah.add((k.matkul, k.tipe))
            kelas.append(k)
    return kelas, masalah


def baca_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def baca_kelas(path):
    kelas, masalah = ubah_kelas(baca_csv(path))
    if masalah:
        raise ValueError("\n".join(masalah))
    return kelas


def baca_peserta(path):
    peserta = {}
    for b in baca_csv(path):
        peserta.setdefault(b["nama"].strip(), []).append(b["matkul"].strip().upper())
    return peserta
