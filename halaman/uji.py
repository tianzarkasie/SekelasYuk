import pandas as pd
import streamlit as st

from src import simpanan, tampilan
from src.logic import METODE, coba_semua, jadwal_per_orang, penalti
from src.uji import jalankan

BATAS = 15000
d = simpanan.keadaan()

st.title("Uji algoritma")
st.header("Data kamu, dikerjakan dengan cara berbeda")
if not any(d.peserta.values()):
    tampilan.balon("<b>Belum ada matkul.</b> Pilih dulu di halaman Buat jadwal.")
else:
    def baris(nama, pilihan, catatan=""):
        hari = sum(len({k.hari for k in x}) for x in jadwal_per_orang(pilihan).values()) if pilihan else "-"
        return {"Metode": nama, "Dapat jadwal": "Ya" if pilihan else "Tidak",
                "Penalti": str(penalti(pilihan, d.aturan)) if pilihan else "-",
                "Total hari ke kampus": str(hari), "Catatan": catatan}

    tabel = []
    for m, nama in METODE.items():
        h = d.jalankan(metode=m)
        tabel.append(baris(nama, h.pilihan if h.berhasil else None,
                           "" if h.berhasil else f"Buntu di {h.buntu.matkul}"))
    if d.mode != "fleksibel":
        semua = coba_semua(d.peserta, d.kelas, d.mode, d.aturan, BATAS)
        tabel.append(baris("Coba semua kemungkinan", semua.pilihan,
                           f"{semua.jumlah} jadwal valid" if semua.selesai else
                           "Dihentikan setelah 15.000 percobaan, belum tentu terbaik"))
    st.dataframe(pd.DataFrame(tabel), hide_index=True, width="stretch")
    st.write("Penalti makin kecil berarti makin sesuai keinginan. "
             + ("Coba semua kemungkinan tidak tersedia di mode fleksibel, karena simpulnya bisa berubah di tengah jalan."
                if d.mode == "fleksibel" else ""))

st.header("Diuji pada 500 data acak")


@st.cache_data(show_spinner="Menguji 500 data acak...")
def uji():
    return jalankan()


r = uji()
total = r["ada_solusi"]
utama = r["setara"]["sedikit_pilihan"]
tampilan.balon(f"Greedy <b>hampir selalu dapat jadwal</b>, tapi belum tentu yang terbaik. Cara kita setara dengan "
               f"jadwal terbaik di {utama} dari {total} data ({utama / total:.0%}).")
a, b = st.columns(2, gap="medium")
warna = ["#86DE97", "#7CCBF7", "#FFD447"]
for kolom, judul, isi, k in ((a, "Dapat jadwal yang tidak bentrok", "ketemu", "kartu_ketemu"),
                             (b, "Setara dengan jadwal terbaik", "setara", "kartu_setara")):
    with kolom.container(border=True, key=k):
        st.subheader(judul)
        tampilan.batang([(METODE[m], r[isi][m], w) for m, w in zip(METODE, warna)], total)
st.caption(f"Tiap data berisi 3 orang, 6 matkul, dan 4 kelas, dengan mode bareng. {total} dari {r['data']} data "
           "memang punya jadwal yang mungkin.")

st.header("Kenapa tidak coba semua saja?")
st.write("Kalau tiap matkul punya 4 kelas, jumlah kombinasinya dikali 4 setiap tambah satu matkul. "
         "Greedy cukup satu langkah per matkul.")
st.dataframe(pd.DataFrame({"Matkul": ["4", "6", "8", "10"], "Langkah greedy": ["4", "6", "8", "10"],
                           "Kombinasi": [f"{4 ** n:,}".replace(",", ".") for n in (4, 6, 8, 10)]}), hide_index=True, width="stretch")
