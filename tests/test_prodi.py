import random

import pytest

from src.data import baca_matkul, ubah_matkul
from src.prodi import (METODE_PRODI, POLA, AturanProdi, Matkul, daftar_seksi, jadwal_paket, ke_kelas,
                       periksa, susun, tentukan_gabungan)


def acak(rng, semester):
    daftar, n = [], 0
    for t in range(1, semester + 1):
        for _ in range(rng.choice([4, 5, 5, 6])):
            n += 1
            ulang = tuple(sorted(rng.sample(range(t + 1, semester + 1), rng.randint(0, min(3, semester - t)))))
            daftar.append(Matkul(f"M{n}", t, rng.choice([3, 4, 4]), ulang))
    return daftar


def test_data_contoh_prodi():
    daftar = baca_matkul("data/matkul_prodi.csv")
    for metode in METODE_PRODI:
        for pola in POLA:
            a = AturanProdi(metode=metode, pola=pola)
            h = susun(daftar, a)
            assert h.berhasil and not periksa(daftar, h, a)
            assert len(h.kelas) == len(daftar_seksi(daftar))


def test_mahasiswa_mengulang_tidak_bentrok_dengan_paketnya():
    daftar = baca_matkul("data/matkul_prodi.csv")
    h = susun(daftar)
    kelas = {(k.matkul, k.tipe): k for k in h.kelas}
    ulang = [g for g in h.gabungan if g.jenis == "mengulang"]
    assert ulang
    for g in ulang:
        waktu = [k.slot for k, _ in jadwal_paket(daftar, h, g.semester, g.paket)]
        assert len(waktu) == len(set(waktu))
        assert kelas[(g.matkul, g.tipe)].slot in waktu


def test_matkul_tiga_kelas_dilayani_paket_d():
    daftar = [Matkul("A1", 1, 4), Matkul("A2", 1, 3), Matkul("A3", 1, 4)]
    g = [x for x in tentukan_gabungan(daftar) if x.jenis == "tanpa_kelas"]
    assert [(x.matkul, x.paket) for x in g] == [("A2", "D")]
    h = susun(daftar)
    assert h.berhasil and not periksa(daftar, h, AturanProdi())


def test_ruang_tidak_melebihi_jumlah():
    daftar = baca_matkul("data/matkul_prodi.csv")
    a = AturanProdi(ruang=6)
    h = susun(daftar, a)
    assert h.berhasil
    per_slot = {}
    for k in h.kelas:
        per_slot.setdefault(k.slot, []).append(k.ruang)
    assert all(len(r) == len(set(r)) <= 6 for r in per_slot.values())


def test_slot_ditutup_dan_sesi_dibatasi():
    daftar = baca_matkul("data/matkul_prodi.csv")
    a = AturanProdi(sesi_boleh=(1, 2, 3), tutup=(("Jumat", 3), ("Jumat", 2)))
    h = susun(daftar, a)
    assert h.berhasil
    assert all(k.sesi <= 3 and k.slot not in {("Jumat", 3), ("Jumat", 2)} for k in h.kelas)


def test_kapasitas_kurang_dijelaskan():
    daftar = baca_matkul("data/matkul_prodi.csv")
    h = susun(daftar, AturanProdi(ruang=2))
    assert not h.berhasil and "106 kelas" in h.masalah[0]
    h = susun([Matkul(f"M{i}", 1) for i in range(5)], AturanProdi(sesi_boleh=(1,), hari_boleh=("Senin", "Selasa")))
    assert not h.berhasil and "slot waktu" in h.masalah[0]


def test_kuota_dibawa_ke_pilih_kelas():
    h = susun(baca_matkul("data/matkul_prodi.csv"))
    assert all(k.sisa == 30 and k.ruang for k in ke_kelas(h, 30))


@pytest.mark.parametrize("metode", list(METODE_PRODI))
def test_data_acak_selalu_sah(metode):
    rng = random.Random(3)
    berhasil = 0
    for _ in range(120):
        daftar = acak(rng, rng.choice([2, 4, 6]))
        a = AturanProdi(ruang=rng.choice([4, 6, 10]), metode=metode, pola=rng.choice(list(POLA)))
        h = susun(daftar, a)
        if h.berhasil:
            berhasil += 1
            assert not periksa(daftar, h, a)
    assert berhasil > 40


def test_baca_matkul_memeriksa_isian():
    daftar, masalah = ubah_matkul([
        dict(matkul="kal1", semester=1, kelas=4, mengulang=["3", "5"]),
        dict(matkul="ALPRO", semester="2", kelas="", mengulang="1"),       # harus semester setelah 2
        dict(matkul="KAL1", semester=1, kelas=4, mengulang=None),          # dobel
        dict(matkul="X", semester=1, kelas=5, mengulang=[]),               # kelas > 4
        dict(matkul="Y", semester="a", kelas=4, mengulang=[]),
        dict(matkul=None, semester=None, kelas=None, mengulang=[])])       # baris kosong dilewati
    assert [m.nama for m in daftar] == ["KAL1"] and daftar[0].mengulang == (3, 5)
    assert len(masalah) == 4
    d, m = ubah_matkul([dict(matkul="Z", semester=1, kelas=3, mengulang="2, 4;5")])
    assert not m and d[0].mengulang == (2, 4, 5)
