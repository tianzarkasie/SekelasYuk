"""Menyimpan isian pengguna supaya tidak hilang saat pindah halaman."""
from dataclasses import dataclass

import pandas as pd
import streamlit as st

from src.data import KOLOM, baca_csv, baca_peserta, jadi_kelas, ubah_mengajar
from src.logic import HARI, METODE, MODE, SESI, Aturan, greedy
from src.susun import susun

MAKS_ORANG = 4
NAMA_MODE = {"bareng": "Bareng", "fleksibel": "Fleksibel", "terpisah": "Terpisah"}


def tabel(baris):
    df = pd.DataFrame(baris, columns=KOLOM)
    df["semester"] = pd.to_numeric(df["semester"], errors="coerce").astype("Int64")
    return df


def isi_awal(sendirian=False):
    """Isian awal halaman Cari kelas."""
    contoh = {"Aku": []} if sendirian else baca_peserta("data/peserta.csv")
    simpan = dict(orang=list(range(len(contoh))), mode="terpisah" if sendirian else "bareng",
                  metode="sedikit_pilihan", sesi=list(SESI), hari=[], maks=4,
                  pagi=1, jeda=1, libur=2, paket=1, kunci={})
    for i, (n, m) in enumerate(contoh.items()):
        simpan[f"nama{i}"], simpan[f"matkul{i}"] = n, m
    return simpan


def mulai():
    s = st.session_state
    if "simpan" not in s:
        s.simpan = isi_awal() | dict(tu_metode="derajat_terbesar", tu_hari=list(HARI), tu_ruang=6, lihat="cari")
        s.mengajar = s.mengajar_dasar = tabel(baca_csv("data/mengajar.csv"))
        s.data_contoh = True
        s.langkah, s.putar = 0, False


def _lupakan_widget():
    for k in [k for k in st.session_state if str(k).startswith("w_")]:
        del st.session_state[k]


def ulang(sendirian=False):
    """Kembalikan isian mahasiswa. Jadwal dari tata usaha tidak berubah."""
    st.session_state.simpan |= isi_awal(sendirian)
    st.session_state.langkah = 0
    _lupakan_widget()


def ganti_mengajar(df, contoh=False):
    """Pakai data mengajar baru, misalnya dari file yang diunggah."""
    s = st.session_state
    s.mengajar = s.mengajar_dasar = df
    s.data_contoh = contoh
    s.simpan["kunci"] = {}
    s.langkah = 0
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
class Jadwal:
    """Data tata usaha beserta jadwal yang dihasilkan."""
    daftar: list
    masalah: list
    hasil: object
    slot: tuple
    ruang: int


def jadwal_tu():
    s = st.session_state.simpan
    daftar, masalah = ubah_mengajar(st.session_state.mengajar.to_dict("records"))
    slot = tuple((h, x) for h in HARI if h in s["tu_hari"] for x in SESI)
    ruang = s["tu_ruang"]
    return Jadwal(daftar, masalah, susun(daftar, s["tu_metode"], slot, ruang), slot, ruang)


@dataclass
class Keadaan:
    """Isian mahasiswa yang siap dihitung."""
    kelas: list
    peserta: dict     # {nama: [matkul]}
    nama: list
    mode: str
    metode: str
    aturan: Aturan

    def jalankan(self, mode=None, metode=None):
        return greedy(self.peserta, self.kelas, mode or self.mode, self.aturan, metode or self.metode)


def keadaan():
    s = st.session_state.simpan
    hasil = jadwal_tu().hasil
    kelas = jadi_kelas(hasil.pilihan, hasil.ruang)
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
                    bobot_libur=s["libur"], bobot_paket=s["paket"],
                    kunci={m: t for m, t in s["kunci"].items() if t})
    assert s["mode"] in MODE and s["metode"] in METODE
    return Keadaan(kelas, peserta, nama, s["mode"], s["metode"], aturan)
