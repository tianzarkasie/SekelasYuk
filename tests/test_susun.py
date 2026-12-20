"""Tes Fitur 1: tata usaha menyusun jadwal."""
import io
import random

import pandas as pd
import pytest

from src.data import baca_mengajar, baca_unggahan, beri_kode, ubah_mengajar
from src.susun import (METODE_SUSUN, SEMUA_SLOT, Ajar, batas_bawah, derajat_terbesar, hitung_bentrok,
                       pasti_bisa, susun)
from src.uji import data_acak

CONTOH = baca_mengajar("data/mengajar.csv")


@pytest.mark.parametrize("metode", list(METODE_SUSUN))
def test_data_contoh(metode):
    h = susun(CONTOH, metode)
    assert len(h.pilihan) == len(CONTOH) == 60 and not h.gagal
    assert hitung_bentrok(h.pilihan) == 0
    for dosen in {a.dosen for a in CONTOH}:
        slot = [s for a, s in h.pilihan.items() if a.dosen == dosen]
        assert len(slot) == len(set(slot))


def test_pemeriksa_bentrok_memang_bekerja():
    a, b, c = Ajar("X", "M1", 1, "A"), Ajar("X", "M2", 3, "B"), Ajar("Y", "M3", 1, "A")
    sama = ("Senin", 1)
    assert hitung_bentrok({a: sama, b: sama, c: sama}) == 2   # a-b dosen, a-c paket


def test_contoh_ppt():
    """Graf 7 matkul di PPT: Welsh-Powell dengan slot paling awal memakai 4 slot."""
    sisi = {("KAL", "ING"), ("KAL", "FIS"), ("KAL", "KIM"), ("KAL", "LOG"), ("FIS", "ING"), ("FIS", "LOG"),
            ("FIS", "SD"), ("LOG", "DP"), ("LOG", "SD"), ("KIM", "ING"), ("KIM", "DP"), ("ING", "SD"), ("SD", "DP")}
    matkul = ["KAL", "FIS", "LOG", "KIM", "ING", "SD", "DP"]
    tetangga = {m: {b if a == m else a for a, b in sisi if m in (a, b)} for m in matkul}
    warna = {}
    for m in sorted(matkul, key=lambda m: -len(tetangga[m])):
        warna[m] = next(w for w in range(9) if w not in {warna.get(t) for t in tetangga[m]})
    assert len(set(warna.values())) == 4


def test_teorema_derajat_ditambah_satu():
    rng = random.Random(1)
    for _ in range(40):
        data = data_acak(rng, dosen=12)
        for m in METODE_SUSUN:
            h = susun(data, m, sebar=False)
            assert batas_bawah(data) <= len(set(h.pilihan.values())) <= derajat_terbesar(data) + 1
        if pasti_bisa(data):
            assert not susun(data).gagal


def test_slot_kurang_dilaporkan():
    h = susun(CONTOH, slot=SEMUA_SLOT[:4])
    assert h.gagal and len(h.gagal) + len(h.pilihan) == 60
    assert hitung_bentrok(h.pilihan) == 0
    assert not pasti_bisa(CONTOH, SEMUA_SLOT[:4])


def test_batas_ruangan():
    h = susun(CONTOH, ruang=3)
    slot = list(h.pilihan.values())
    assert max(slot.count(s) for s in set(slot)) <= 3 and hitung_bentrok(h.pilihan) == 0


def test_ruang_tidak_dipakai_ganda():
    for ruang in (4, 6, 12, None):
        h = susun(CONTOH, ruang=ruang)
        assert len({(s, h.ruang[a]) for a, s in h.pilihan.items()}) == len(h.pilihan) == 60
        assert hitung_bentrok(h.pilihan, h.ruang) == 0
        assert max(h.ruang.values()) <= (ruang or 60)
    a, b = Ajar("X", "M1", 1, "A"), Ajar("Y", "M2", 3, "B")
    assert hitung_bentrok({a: ("Senin", 1), b: ("Senin", 1)}, {a: 1, b: 1}) == 1


def test_jaminan_dengan_ruang_terbatas():
    assert pasti_bisa(CONTOH, ruang=6)
    rng = random.Random(3)
    terbukti = 0
    for _ in range(60):
        data, ruang = data_acak(rng), rng.randint(3, 9)
        if pasti_bisa(data, ruang=ruang):
            terbukti += 1
            for m in METODE_SUSUN:
                assert not susun(data, m, ruang=ruang).gagal
    assert terbukti > 10


def test_semester_diisi_otomatis():
    data, masalah = ubah_mengajar([dict(dosen="X", matkul="kalkulus 1", kelas="a")])
    assert not masalah and data[0].semester == 1 and data[0].kelas == "A"
    _, masalah = ubah_mengajar([dict(dosen="X", matkul="Memasak", kelas="A")])
    assert len(masalah) == 1


def test_baris_salah_dilaporkan():
    _, masalah = ubah_mengajar([
        dict(dosen="", matkul="Kalkulus 1", semester=1, kelas="A"),
        dict(dosen="X", matkul="Kalkulus 1", semester="satu", kelas="A"),
        dict(dosen="X", matkul="Kalkulus 1", semester=9, kelas="A"),
        dict(dosen="X", matkul="Kalkulus 1", semester=1, kelas="A"),
        dict(dosen="Y", matkul="KALKULUS 1", semester=1, kelas="a")])
    assert len(masalah) == 4


def test_unggah_csv_dan_excel():
    isi = "Dosen;Mata Kuliah;Kelas\nX;Kalkulus 1;A\n"
    assert ubah_mengajar(baca_unggahan("a.csv", isi.encode("utf-8-sig")))[0][0].matkul == "Kalkulus 1"
    tampung = io.BytesIO()
    pd.DataFrame([dict(dosen="X", matkul="Text Mining", semester=5, kelas="B")]).to_excel(tampung, index=False)
    data, masalah = ubah_mengajar(baca_unggahan("a.xlsx", tampung.getvalue()))
    assert not masalah and data[0].semester == 5
    with pytest.raises(ValueError):
        baca_unggahan("a.csv", b"nama,nilai\nx,1\n")


def test_kode_tidak_kembar():
    kode = beri_kode(["Statistika Dasar", "Sains Data", "Kalkulus 1", "Kalkulus 2"])
    assert len(set(kode.values())) == 4


@pytest.mark.parametrize("nama, kelas, gagal, salah", [
    ("1_semester_genap.csv", 40, 0, 0), ("2_tanpa_kolom_semester.csv", 14, 0, 0),
    ("3_dosen_terlalu_sibuk.csv", 48, 2, 0), ("4_data_salah.csv", 2, 0, 5)])
def test_file_uji_coba(nama, kelas, gagal, salah):
    """Hasilnya harus sama dengan yang ditulis di data/uji_coba/BACA_DULU.md."""
    with open(f"data/uji_coba/{nama}", "rb") as f:
        data, masalah = ubah_mengajar(baca_unggahan(nama, f.read()))
    assert (len(data), len(masalah)) == (kelas, salah)
    for m in METODE_SUSUN:
        h = susun(data, m, ruang=6)
        assert len(h.gagal) == gagal and hitung_bentrok(h.pilihan, h.ruang) == 0
