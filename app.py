import streamlit as st

from src import simpanan, tampilan

st.set_page_config(page_title="Sekelas", page_icon="static/logo.svg", layout="wide")
st.logo("static/logo.svg", size="large")
simpanan.mulai()
tampilan.html(tampilan.CSS)

halaman = st.navigation([
    st.Page("halaman/beranda.py", title="Beranda", default=True),
    st.Page("halaman/buat_jadwal.py", title="Buat jadwal"),
    st.Page("halaman/proses.py", title="Lihat prosesnya"),
    st.Page("halaman/uji.py", title="Uji algoritma"),
], position="top")
halaman.run()
