import streamlit as st

from src import simpanan, tampilan

st.set_page_config(page_title="SekelasYuk", page_icon="static/logo.svg", layout="wide")
st.logo("static/logo.svg", size="large")
simpanan.mulai()
tampilan.html(tampilan.CSS)

halaman = st.navigation([
    st.Page("halaman/beranda.py", title="Beranda", default=True),
    st.Page("halaman/susun_jadwal.py", title="Susun jadwal (TU)"),
    st.Page("halaman/cari_kelas.py", title="Cari kelas (mahasiswa)"),
    st.Page("halaman/proses.py", title="Lihat prosesnya"),
    st.Page("halaman/uji.py", title="Uji algoritma"),
], position="top")
halaman.run()
