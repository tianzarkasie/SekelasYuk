import random

import pytest

from src.data import baca_kelas, baca_peserta, ubah_kelas
from src.logic import (METODE, Aturan, Kelas, Simpul, bertetangga, buat_simpul, cek_paket,
                       coba_semua, greedy, jadwal_per_orang, penalti)
from src.uji import ATURAN, data_acak

# Contoh kecil di docs/konsep.md
P = {"Ani": ["KAL", "FIS", "LOG"], "Budi": ["KAL", "LOG", "SD"]}
K = [Kelas("KAL", "A", "Senin", 1, 5), Kelas("KAL", "B", "Selasa", 2, 5),
     Kelas("FIS", "A", "Senin", 1, 5),
     Kelas("LOG", "A", "Senin", 2, 5), Kelas("LOG", "B", "Selasa", 2, 5),
     Kelas("SD", "A", "Senin", 2, 5), Kelas("SD", "B", "Rabu", 1, 5)]


def periksa(hasil, peserta, aturan=Aturan()):
    """Jadwal benar-benar sah: lengkap, tidak bentrok, dan kursinya cukup."""
    jadwal = jadwal_per_orang(hasil.pilihan)
    for nama, matkul in peserta.items():
        assert sorted(k.matkul for k in jadwal[nama]) == sorted(matkul)
        assert len({k.slot for k in jadwal[nama]}) == len(matkul)
        for hari in {k.hari for k in jadwal[nama]}:
            assert sum(k.hari == hari for k in jadwal[nama]) <= aturan.maks_per_hari
    for k in set(hasil.pilihan.values()):
        if k.sisa is not None:
            assert sum(len(s.anggota) for s, x in hasil.pilihan.items() if x == k) <= k.sisa


def test_contoh_hitungan_manual():
    h = greedy(P, K)
    assert {s.matkul: k.slot for s, k in h.pilihan.items()} == {
        "FIS": ("Senin", 1), "KAL": ("Selasa", 2),
        "LOG": ("Senin", 2), "SD": ("Rabu", 1)}
    assert h.langkah[0]["simpul"].matkul == "FIS"
    assert coba_semua(P, K).jumlah == 1


def test_urut_data_bisa_buntu():
    h = greedy(P, K, metode="urutan_data")
    assert not h.berhasil and h.buntu.matkul == "FIS"


def test_simpul_digabung_atau_dipisah():
    assert len(buat_simpul(P, "bareng")) == 4
    assert len(buat_simpul(P, "terpisah")) == 6
    assert not bertetangga(Simpul("FIS", ("Ani",)), Simpul("SD", ("Budi",)))


def test_kursi_kurang():
    kelas = [Kelas("KAL", "A", "Senin", 1, 1), Kelas("KAL", "B", "Senin", 2, 1)]
    orang = {"Ani": ["KAL"], "Budi": ["KAL"]}
    assert not greedy(orang, kelas, "bareng").berhasil
    h = greedy(orang, kelas, "fleksibel")
    assert h.berhasil and h.langkah[0]["dipecah"]
    periksa(h, orang)


def test_batasan_dipatuhi():
    a = Aturan(sesi_boleh=(2,), hari_dihindari=("Senin",))
    h = greedy({"Ani": ["KAL"]}, K, aturan=a)
    assert [k.slot for k in h.pilihan.values()] == [("Selasa", 2)]


def test_penalti():
    s = lambda m: Simpul(m, ("Ani",))
    pilihan = {s("KAL"): Kelas("KAL", "A", "Senin", 1, 1),
               s("LOG"): Kelas("LOG", "A", "Senin", 2, 1)}
    assert penalti(pilihan, Aturan(bobot_pagi=1, bobot_jeda=10, bobot_libur=100)) == 111


def test_data_contoh():
    kelas, orang = baca_kelas("data/kelas.csv"), baca_peserta("data/peserta.csv")
    assert all(cek_paket(orang, kelas).values())   # tidak ada paket utuh yang bisa
    for mode in ("bareng", "fleksibel", "terpisah"):
        h = greedy(orang, kelas, mode, ATURAN)
        assert h.berhasil
        periksa(h, orang)


def test_derajat_terbesar_seperti_ppt():
    """Contoh 7 matkul di PPT: hasil Welsh-Powell harus 4 slot dan tidak bentrok."""
    orang = {"Andi": ["KAL", "FIS", "LOG"], "Budi": ["KAL", "KIM", "ING"],
             "Citra": ["FIS", "ING", "SD"], "Dewi": ["LOG", "SD", "DP"],
             "Eka": ["KIM", "DP"]}
    matkul = ["KAL", "FIS", "LOG", "ING", "SD", "KIM", "DP"]
    hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat"]
    kelas = [Kelas(m, t, h, 1) for m in matkul for t, h in zip("ABCDE", hari)]
    h = greedy(orang, kelas, metode="derajat_terbesar")
    periksa(h, orang)
    assert len({k.slot for k in h.pilihan.values()}) == 4


def test_kunci_kelas():
    h = greedy(P, K, aturan=Aturan(kunci={"KAL": "B"}))
    assert {s.matkul: k.tipe for s, k in h.pilihan.items()}["KAL"] == "B"
    assert not greedy(P, K, aturan=Aturan(kunci={"KAL": "A"})).berhasil


def test_sendirian_tanpa_sisa_kursi():
    kelas, masalah = ubah_kelas([
        dict(matkul="kal", kelas="a", hari="senin", sesi="1", sisa_kursi=""),
        dict(matkul="FIS", kelas="A", hari="Senin", sesi=1, sisa_kursi=None),
        dict(matkul="FIS", kelas="B", hari="Rabu", sesi=2.0, sisa_kursi=float("nan"))])
    assert not masalah and kelas[0].sisa is None
    h = greedy({"Ani": ["KAL", "FIS"]}, kelas)
    periksa(h, {"Ani": ["KAL", "FIS"]})


def test_data_salah_dilaporkan():
    _, masalah = ubah_kelas([
        dict(matkul="KAL", kelas="A", hari="Minggu", sesi=1, sisa_kursi=1),
        dict(matkul="KAL", kelas="A", hari="Senin", sesi=9, sisa_kursi=1),
        dict(matkul="KAL", kelas="A", hari="Senin", sesi="x", sisa_kursi=1)])
    assert len(masalah) == 3


def test_coba_semua_bisa_dihentikan():
    orang, kelas = baca_peserta("data/peserta.csv"), baca_kelas("data/kelas.csv")
    h = coba_semua(orang, kelas, batas=20)
    assert not h.selesai and h.jumlah < 26
    assert coba_semua(orang, kelas).jumlah == 26


@pytest.mark.parametrize("metode", list(METODE))
@pytest.mark.parametrize("mode", ["bareng", "fleksibel", "terpisah"])
def test_data_acak_selalu_sah(mode, metode):
    rng = random.Random(7)
    a = Aturan(maks_per_hari=2, bobot_libur=2)
    for _ in range(200):
        orang, kelas = data_acak(rng)
        h = greedy(orang, kelas, mode, a, metode)
        if h.berhasil:
            periksa(h, orang, a)
            if mode == "bareng":
                terbaik = coba_semua(orang, kelas, mode, a).pilihan
                assert penalti(terbaik, a) <= penalti(h.pilihan, a)
