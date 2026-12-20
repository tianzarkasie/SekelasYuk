"""Memastikan semua halaman terbuka dan tombolnya jalan."""
import pytest
from streamlit.testing.v1 import AppTest


def buka(halaman=None):
    at = AppTest.from_file("../app.py", default_timeout=90).run()
    if halaman:
        at.switch_page(f"halaman/{halaman}.py").run()
    assert not at.exception, at.exception
    return at


def klik(at, label):
    next(b for b in at.button if b.label == label).click().run()
    assert not at.exception, at.exception


@pytest.mark.parametrize("halaman", [None, "susun_jadwal", "cari_kelas", "proses", "uji"])
def test_halaman_terbuka(halaman):
    buka(halaman)


def test_sendirian_lalu_pilih_matkul():
    at = buka("cari_kelas")
    klik(at, "Sendirian")
    at.multiselect[0].set_value(["Kalkulus 1", "Matematika Diskrit", "Text Mining"]).run()
    assert not at.exception and [t.label for t in at.tabs] == ["Aku"]


def test_isian_tidak_hilang_saat_pindah():
    at = buka("cari_kelas")
    at.selectbox(key="w_metode").set_value("urutan_data").run()
    at.switch_page("halaman/proses.py").run()
    for _ in range(3):
        klik(at, "Lanjut")
    at.switch_page("halaman/cari_kelas.py").run()
    assert at.selectbox(key="w_metode").value == "urutan_data"


def test_tambah_dan_hapus_teman():
    at = buka("cari_kelas")
    klik(at, "Tambah teman")
    assert len(at.text_input) == 4
    at.button(key="hapus0").click().run()
    assert len(at.text_input) == 3 and not at.exception


def test_aturan_tu_memengaruhi_semua_halaman():
    at = buka("susun_jadwal")
    at.number_input(key="w_tu_ruang").set_value(1).run()     # 60 kelas tidak muat di 20 slot
    assert not at.exception
    for h in ("cari_kelas", "proses", "uji"):
        at.switch_page(f"halaman/{h}.py").run()
        assert not at.exception, (h, at.exception)


def test_proses_menyusun_jadwal():
    at = buka("proses")
    at.segmented_control(key="w_lihat").set_value("susun").run()
    assert not at.exception
    klik(at, "Lanjut")
    klik(at, "Ke akhir")


def test_jadwal_tampil_per_hari():
    at = buka("susun_jadwal")
    assert [t.label for t in at.tabs] == ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Per dosen"]
    at.pills(key="w_tu_hari").set_value(["Senin", "Rabu"]).run()
    assert not at.exception and [t.label for t in at.tabs] == ["Senin", "Rabu", "Per dosen"]
    at.pills(key="w_tu_hari").set_value([]).run()     # tidak ada hari sama sekali
    assert not at.exception


def test_filter_jadwal():
    at = buka("susun_jadwal")
    at.pills(key="filter_semester").set_value([3]).run()
    at.pills(key="filter_kelas").set_value(["A", "C"]).run()
    at.number_input(key="w_tu_ruang").set_value(12).run()
    assert not at.exception
