"""Memastikan semua halaman terbuka tanpa error."""
import pytest
from streamlit.testing.v1 import AppTest


def buka(halaman=None):
    at = AppTest.from_file("../app.py", default_timeout=60).run()
    if halaman:
        at.switch_page(f"halaman/{halaman}.py").run()
    assert not at.exception, at.exception
    return at


@pytest.mark.parametrize("halaman", [None, "buat_jadwal", "proses", "uji"])
def test_halaman_terbuka(halaman):
    buka(halaman)


def test_sendirian_lalu_pilih_matkul():
    at = buka("buat_jadwal")
    next(b for b in at.button if b.label == "Sendirian").click().run()
    assert not at.exception
    at.multiselect[0].set_value(["KAL", "FIS", "SD"]).run()
    assert not at.exception
    assert [t.label for t in at.tabs] == ["Aku"]


def test_isian_tidak_hilang_saat_pindah():
    at = buka("buat_jadwal")
    at.selectbox(key="w_metode").set_value("urutan_data").run()
    at.switch_page("halaman/proses.py").run()
    for _ in range(3):
        next(b for b in at.button if b.label == "Lanjut").click().run()
        assert not at.exception
    at.switch_page("halaman/buat_jadwal.py").run()
    assert at.selectbox(key="w_metode").value == "urutan_data"


def test_tambah_dan_hapus_teman():
    at = buka("buat_jadwal")
    next(b for b in at.button if b.label == "Tambah teman").click().run()
    assert len(at.text_input) == 4 and not at.exception
    at.button(key="hapus0").click().run()
    assert len(at.text_input) == 3 and not at.exception
