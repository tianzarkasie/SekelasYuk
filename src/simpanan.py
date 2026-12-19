"""Menyimpan isian pengguna supaya tidak hilang saat pindah halaman."""
from dataclasses import dataclass

import pandas as pd
import streamlit as st

from src.data import KOLOM_KELAS, baca_csv, baca_peserta, ubah_kelas
from src.logic import METODE, MODE, Aturan, greedy

MAKS_ORANG = 4
NAMA_MODE = {"bareng": "Bareng", "fleksibel": "Fleksibel", "terpisah": "Terpisah"}


def tabel(baris):
    df = pd.DataFrame(baris, columns=KOLOM_KELAS)
    for kolom in ("sesi", "sisa_kursi"):
        df[kolom] = pd.to_numeric(df[kolom], errors="coerce").astype("Int64")
    return df


def isi_awal(sendirian=False):
    contoh = baca_peserta("data/peserta.csv")
    if sendirian:
        contoh = {"Aku": []}
    simpan = dict(orang=list(range(len(contoh))), mode="terpisah" if sendirian else "bareng",
                  metode="sedikit_pilihan", sesi=[1, 2, 3, 4], hari=[], maks=4,
                  pagi=1, jeda=1, libur=2, kunci={})
    for i, (n, m) in enumerate(contoh.items()):
        simpan[f"nama{i}"], simpan[f"matkul{i}"] = n, m
    return simpan


def mulai():
    s = st.session_state
    if "simpan" not in s:
        s.simpan = isi_awal()
        s.kelas = s.kelas_dasar = tabel(baca_csv("data/kelas.csv"))
        s.langkah, s.putar = 0, False


def _lupakan_widget():
    for k in [k for k in st.session_state if str(k).startswith("w_")]:
        del st.session_state[k]


def ulang(sendirian=False):
    st.session_state.simpan = isi_awal(sendirian)
    st.session_state.langkah = 0
    if not sendirian:  # data contoh butuh tabel kelas contoh
        st.session_state.kelas = st.session_state.kelas_dasar = tabel(baca_csv("data/kelas.csv"))
    _lupakan_widget()


def ganti_kelas(df):
    s = st.session_state
    s.kelas = s.kelas_dasar = df
    s.simpan["kunci"] = {}
    _lupakan_widget()


def tambah_orang():
    simpan = st.session_state.simpan
    i = next(i for i in range(MAKS_ORANG) if i not in simpan["orang"])
    simpan["orang"] = simpan["orang"] + [i]
    simpan[f"nama{i}"], simpan[f"matkul{i}"] = f"Teman {i + 1}", []
    for k in (f"w_nama{i}", f"w_matkul{i}"):
        st.session_state.pop(k, None)


def hapus_orang(i):
    simpan = st.session_state.simpan
    simpan["orang"] = [x for x in simpan["orang"] if x != i]


def kunci_widget(nama):
    """Kunci widget yang isinya dipulihkan dari simpanan."""
    k = "w_" + nama
    if k not in st.session_state:
        st.session_state[k] = st.session_state.simpan[nama]
    return k


def catat(nama, nilai):
    st.session_state.simpan[nama] = nilai
    return nilai


@dataclass
class Keadaan:
    kelas: list
    masalah: list
    peserta: dict     # {nama: [matkul]}
    nama: list
    mode: str
    metode: str
    aturan: Aturan

    def jalankan(self, mode=None, metode=None):
        return greedy(self.peserta, self.kelas, mode or self.mode, self.aturan, metode or self.metode)


def keadaan():
    """Gabungkan semua isian menjadi data yang siap dihitung."""
    s = st.session_state.simpan
    kelas, masalah = ubah_kelas(st.session_state.kelas.to_dict("records"))
    ada = {k.matkul for k in kelas}
    nama, peserta = [], {}
    for i in s["orang"]:
        n = dasar = s[f"nama{i}"].strip() or f"Orang {i + 1}"
        ke = 2
        while n in nama:
            n, ke = f"{dasar} {ke}", ke + 1
        nama.append(n)
        peserta[n] = [m for m in s[f"matkul{i}"] if m in ada]
    aturan = Aturan(sesi_boleh=tuple(s["sesi"]), hari_dihindari=tuple(s["hari"]),
                    maks_per_hari=s["maks"], bobot_pagi=s["pagi"], bobot_jeda=s["jeda"],
                    bobot_libur=s["libur"], kunci={m: t for m, t in s["kunci"].items() if t})
    assert s["mode"] in MODE and s["metode"] in METODE
    return Keadaan(kelas, masalah, peserta, nama, s["mode"], s["metode"], aturan)
