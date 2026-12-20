import streamlit as st

from src import tampilan
from src.data import baca_mengajar, baca_peserta, jadi_kelas
from src.logic import Aturan, greedy
from src.susun import hitung_bentrok, susun

mengajar, peserta = baca_mengajar("data/mengajar.csv"), baca_peserta("data/peserta.csv")
jadwal = susun(mengajar)
kelas = jadi_kelas(jadwal.pilihan)
hasil = greedy(peserta, kelas, "bareng", Aturan(bobot_pagi=1, bobot_jeda=1, bobot_libur=2, bobot_paket=1))

tampilan.hero(
    "Jadwal kuliah tanpa bentrok",
    "Tata usaha menyusun jadwal dari data dosen. Mahasiswa tinggal mencari kelas A sampai D "
    "yang cocok, sendirian atau bareng teman.",
    tampilan.isi_gerbong(sorted({k.tipe for k in kelas}), hasil, list(peserta)))

kiri, kanan = st.columns(2, gap="medium")
with kiri.container(border=True, key="kartu_tu", height="stretch"):
    st.subheader("Untuk tata usaha")
    st.write("Unggah daftar dosen, matkul, dan kelas. Jadwalnya disusun otomatis, "
             "tanpa dosen yang mengajar dua kelas di jam yang sama.")
    st.page_link("halaman/susun_jadwal.py", label="Susun jadwal", width="stretch")
with kanan.container(border=True, key="kartu_mhs", height="stretch"):
    st.subheader("Untuk mahasiswa")
    st.write("Pilih matkul yang kamu dan temanmu ambil. Kamu akan disarankan kelas yang tidak bentrok "
             "dari jadwal yang sudah ada.")
    st.page_link("halaman/cari_kelas.py", label="Cari kelas", width="stretch")

st.header("Contohnya begini")
tampilan.balon(
    f"Tata usaha punya {len(mengajar)} kelas dari {len({a.dosen for a in mengajar})} dosen. "
    f"Setelah disusun, ada <b>{hitung_bentrok(jadwal.pilihan)} bentrok</b>. "
    "Lalu Tisna dari semester 3 mengulang Kalkulus 1, dan ingin tetap sekelas dengan Tian dan Cepe. "
    "Tiket berwarna adalah kelas yang disarankan.")
with st.container(border=True, key="kartu_contoh"):
    tampilan.papan(kelas, hasil)
st.caption("Data contoh. Nama dosen diambil dari situs Departemen Statistika ITS, tetapi pembagian "
           "mengajarnya karangan.")
