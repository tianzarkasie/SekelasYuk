import json

import pandas as pd
import streamlit as st

from src import simpanan, tampilan
from src.logic import METODE, coba_semua, penalti
from src.susun import METODE_SUSUN, batas_bawah, derajat_terbesar, hitung_bentrok, susun

BATAS = 15000
WARNA = ["#86DE97", "#7CCBF7", "#FFD447"]
with open("data/hasil_uji.json", encoding="utf-8") as f:
    uji = json.load(f)


def koma(x, digit=1):
    return f"{x:.{digit}f}".replace(".", ",")


st.title("Uji algoritma")

st.header("Menyusun jadwal")
j = simpanan.jadwal_tu()
if j.daftar:
    baris = []
    for m, nama in METODE_SUSUN.items():
        h, padat = susun(j.daftar, m, j.slot, j.ruang), susun(j.daftar, m, j.slot, j.ruang, sebar=False)
        baris.append({"Metode": nama, "Bentrok": str(hitung_bentrok(h.pilihan)), "Gagal": str(len(h.gagal)),
                      "Slot kalau dipadatkan": str(len(set(padat.pilihan.values())))})
    st.dataframe(pd.DataFrame(baris), hide_index=True, width="stretch")
    st.write(f"Untuk data ini, minimal butuh {batas_bawah(j.daftar)} slot karena itu jumlah kelas di paket terbesar "
             f"atau milik dosen tersibuk. Greedy dijamin tidak lebih dari {derajat_terbesar(j.daftar) + 1} slot.")

u = uji["susun"]
with st.container(border=True, key="kartu_susun"):
    st.subheader(f"Rata-rata slot pada {u['data']} data acak")
    atas = u["jaminan"]
    tampilan.batang([(METODE_SUSUN[m], u["slot"][m], w) for m, w in zip(METODE_SUSUN, WARNA)]
                    + [("Batas bawah", u["minimum"], "#C9D2E3"), ("Jaminan teorema", atas, "#C9D2E3")],
                    atas, lambda x: f"{koma(x)} slot")
st.caption(f"Makin sedikit makin baik. Di semua data itu ada {u['bentrok']} bentrok dan {u['gagal']} kelas gagal. "
           "Tiap data berisi 60 kelas dan 20 dosen.")

st.header("Mencari kelas")
d = simpanan.keadaan()
if any(d.peserta.values()):
    baris = []
    for m, nama in METODE.items():
        h = d.jalankan(metode=m)
        baris.append({"Metode": nama, "Ketemu": "Ya" if h.berhasil else "Tidak",
                      "Penalti": str(penalti(h.pilihan, d.aturan)) if h.berhasil else "-",
                      "Catatan": "" if h.berhasil else f"Buntu di {h.buntu.matkul}"})
    if d.mode != "fleksibel":
        x = coba_semua(d.peserta, d.kelas, d.mode, d.aturan, BATAS)
        baris.append({"Metode": "Coba semua kemungkinan", "Ketemu": "Ya" if x.pilihan else "Tidak",
                      "Penalti": str(penalti(x.pilihan, d.aturan)) if x.pilihan else "-",
                      "Catatan": f"{x.jumlah} kombinasi valid" if x.selesai else
                      "Dihentikan setelah 15.000 percobaan, belum tentu terbaik"})
    st.dataframe(pd.DataFrame(baris), hide_index=True, width="stretch")
    st.write("Penalti makin kecil berarti makin sesuai keinginan.")

u = uji["cari"]
utama = "sedikit_pilihan"
tampilan.balon(f"Greedy <b>hampir selalu menemukan kelas</b>, tapi sering bukan yang paling ideal. "
               f"Hasilnya persis sebagus yang terbaik di {u['setara'][utama]} dari {u['ada_solusi']} data. "
               f"Rata-rata penaltinya {koma(u['lebih'][utama] * 100, 0)}% lebih besar.")
a, b = st.columns(2, gap="medium")
for kolom, judul, isi, k in ((a, "Menemukan kelas tanpa bentrok", "ketemu", "kartu_ketemu"),
                             (b, "Setara dengan pilihan terbaik", "setara", "kartu_setara")):
    with kolom.container(border=True, key=k):
        st.subheader(judul)
        tampilan.batang([(METODE[m], u[isi][m], w) for m, w in zip(METODE, WARNA)], u["ada_solusi"],
                        lambda x: f"{x} dari {u['ada_solusi']}")
st.caption(f"Dari {u['data']} data acak, {u['ada_solusi']} punya kombinasi yang mungkin. Tiap data berisi 3 orang yang "
           "masing-masing mengambil 5 matkul dari semester campuran, dan sekitar 35% kelas ditutup supaya lebih sulit.")

st.header("Kenapa tidak coba semua saja?")
st.write("Tiap matkul punya 4 kelas, jadi jumlah kombinasinya dikali 4 setiap tambah satu matkul. "
         "Greedy cukup satu langkah per matkul.")
st.dataframe(pd.DataFrame({"Matkul": ["4", "6", "8", "10"], "Langkah greedy": ["4", "6", "8", "10"],
                           "Kombinasi": [f"{4 ** n:,}".replace(",", ".") for n in (4, 6, 8, 10)]}),
             hide_index=True, width="stretch")
