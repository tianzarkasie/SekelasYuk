"""Tes Fitur 2: mahasiswa mencari kelas."""
import random

import pytest

from src.data import baca_mengajar, baca_peserta, jadi_kelas
from src.logic import (METODE, Aturan, Kelas, Simpul, bertetangga, buat_simpul, coba_semua,
                       greedy, jadwal_per_orang, penalti)
from src.susun import susun
from src.uji import data_acak, mahasiswa_acak

# Contoh kecil di docs/konsep.md
P = {"Tian": ["KAL", "FIS", "LOG"], "Tisna": ["KAL", "LOG", "SD"]}
K = [Kelas("KAL", "A", "Senin", 1), Kelas("KAL", "B", "Selasa", 2),
     Kelas("FIS", "A", "Senin", 1),
     Kelas("LOG", "A", "Senin", 2), Kelas("LOG", "B", "Selasa", 2),
     Kelas("SD", "A", "Senin", 2), Kelas("SD", "B", "Rabu", 1)]


def periksa(hasil, peserta, aturan=Aturan()):
    """Pilihan benar-benar sah: lengkap dan tidak bentrok."""
    jadwal = jadwal_per_orang(hasil.pilihan)
    for nama, matkul in peserta.items():
        assert sorted(k.matkul for k in jadwal[nama]) == sorted(matkul)
        assert len({k.slot for k in jadwal[nama]}) == len(matkul)
        for hari in {k.hari for k in jadwal[nama]}:
            assert sum(k.hari == hari for k in jadwal[nama]) <= aturan.maks_per_hari


def test_contoh_hitungan_manual():
    h = greedy(P, K)
    assert {s.matkul: k.slot for s, k in h.pilihan.items()} == {
        "FIS": ("Senin", 1), "KAL": ("Selasa", 2), "LOG": ("Senin", 2), "SD": ("Rabu", 1)}
    assert h.langkah[0]["simpul"].matkul == "FIS"
    assert coba_semua(P, K).jumlah == 1


def test_urut_data_bisa_buntu():
    h = greedy(P, K, metode="urutan_data")
    assert not h.berhasil and h.buntu.matkul == "FIS"


def test_simpul_digabung_atau_dipisah():
    assert len(buat_simpul(P, "bareng")) == 4
    assert len(buat_simpul(P, "terpisah")) == 6
    assert not bertetangga(Simpul("FIS", ("Tian",)), Simpul("SD", ("Tisna",)))


def test_fleksibel_memecah_kalau_buntu():
    kelas = [Kelas("X", "A", "Senin", 1), Kelas("X", "B", "Senin", 2),
             Kelas("Y", "A", "Senin", 1), Kelas("Z", "A", "Senin", 2)]
    orang = {"Tian": ["X", "Y"], "Tisna": ["X", "Z"]}
    assert not greedy(orang, kelas, "bareng").berhasil
    h = greedy(orang, kelas, "fleksibel")
    assert h.berhasil and any(l["dipecah"] for l in h.langkah)
    periksa(h, orang)


def test_kunci_dan_batasan():
    h = greedy(P, K, aturan=Aturan(kunci={"KAL": "B"}))
    assert {s.matkul: k.tipe for s, k in h.pilihan.items()}["KAL"] == "B"
    h = greedy({"Tian": ["KAL"]}, K, aturan=Aturan(sesi_boleh=(2,), hari_dihindari=("Senin",)))
    assert [k.slot for k in h.pilihan.values()] == [("Selasa", 2)]


def test_penalti():
    s = lambda m: Simpul(m, ("Tian",))
    pilihan = {s("KAL"): Kelas("KAL", "A", "Senin", 1), s("LOG"): Kelas("LOG", "B", "Senin", 2)}
    assert penalti(pilihan, Aturan(bobot_pagi=1, bobot_jeda=10, bobot_libur=100, bobot_paket=1000)) == 1111


def test_mahasiswa_mengulang_di_data_contoh():
    kelas = jadi_kelas(susun(baca_mengajar("data/mengajar.csv")).pilihan)
    orang = baca_peserta("data/peserta.csv")
    assert "Kalkulus 1" in orang["Tisna"] and "Matematika Diskrit" in orang["Tisna"]
    for mode in ("bareng", "fleksibel", "terpisah"):
        h = greedy(orang, kelas, mode)
        assert h.berhasil
        periksa(h, orang)


def test_satu_paket_selalu_aman():
    """Mahasiswa yang mengambil matkul semesternya sendiri selalu bisa."""
    mengajar = baca_mengajar("data/mengajar.csv")
    kelas = jadi_kelas(susun(mengajar).pilihan)
    for smt in {a.semester for a in mengajar}:
        for tipe in "ABCD":
            slot = [k.slot for k in kelas if k.semester == smt and k.tipe == tipe]
            assert len(slot) == len(set(slot)) == 5


@pytest.mark.parametrize("metode", list(METODE))
@pytest.mark.parametrize("mode", ["bareng", "fleksibel", "terpisah"])
def test_data_acak_selalu_sah(mode, metode):
    rng = random.Random(7)
    a = Aturan(maks_per_hari=2, bobot_libur=2)
    for _ in range(25):
        kelas = jadi_kelas(susun(data_acak(rng)).pilihan)
        orang = mahasiswa_acak(rng, kelas)
        h = greedy(orang, kelas, mode, a, metode)
        if h.berhasil:
            periksa(h, orang, a)
