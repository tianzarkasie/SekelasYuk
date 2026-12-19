import streamlit as st

from src import simpanan, tampilan
from src.data import baca_kelas, baca_peserta
from src.logic import Aturan, alasan_ditolak, buat_simpul, cek_paket, greedy

kelas, peserta = baca_kelas("data/kelas.csv"), baca_peserta("data/peserta.csv")
aturan = Aturan(bobot_pagi=1, bobot_jeda=1, bobot_libur=2)
hasil = greedy(peserta, kelas, "bareng", aturan)
tipe = sorted({k.tipe for k in kelas})

tampilan.hero(
    "War KRS bareng teman, tanpa bentrok",
    "Pilih matkul yang mau diambil, lalu dapatkan jadwal yang tidak bentrok. "
    "Mau sekelas sama teman? Anggap saja berebut kursi di gerbong yang sama.",
    tampilan.isi_gerbong(tipe, hasil, list(peserta)))

kiri, tengah, _ = st.columns([1, 1, 2])
kiri.page_link("halaman/buat_jadwal.py", label="Buat jadwal", width="stretch")
tengah.page_link("halaman/proses.py", label="Lihat prosesnya", width="stretch")

st.header("Contoh: Ani, Budi, dan Citra")
simpul = {s.matkul: s for s in buat_simpul(peserta, "bareng")}
alasan = {k: alasan_ditolak(simpul[k.matkul], k, {}, aturan) for k in kelas}
gagal = cek_paket(peserta, kelas, aturan)
nyaris = min(gagal, key=lambda t: len(gagal[t]))
tampilan.balon(
    f"Kalau semua naik gerbong yang sama, jadwalnya pasti aman. Sayangnya tidak ada yang cukup. "
    f"<b>Kelas {nyaris}</b> paling dekat, cuma gagal di {' dan '.join(m for m, _ in gagal[nyaris])}. "
    "Jadi kelasnya dicampur. Tiket berwarna adalah yang dipilih.")
with st.container(border=True, key="kartu_contoh"):
    tampilan.papan(kelas, peserta, hasil, alasan)

st.header("Mau sedekat apa sama temanmu?")
penjelasan = {
    "bareng": "Matkul yang sama wajib sekelas. Di graf, simpul kalian digabung jadi satu.",
    "fleksibel": "Diusahakan sekelas. Kalau satu matkul buntu, kalian berpisah di matkul itu saja.",
    "terpisah": "Jadwal tiap orang disusun sendiri. Pakai ini juga kalau kamu sendirian.",
}
for kolom, (m, teks) in zip(st.columns(3), penjelasan.items()):
    with kolom.container(border=True, key=f"kartu_{m}", height="stretch"):
        st.subheader(simpanan.NAMA_MODE[m])
        st.write(teks)
st.caption("Aplikasi ini memberi rekomendasi. Pengisian KRS tetap dilakukan di sistem kampus.")
