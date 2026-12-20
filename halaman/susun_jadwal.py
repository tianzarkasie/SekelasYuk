import pandas as pd
import streamlit as st

from src import simpanan, tampilan
from src.data import baca_csv, baca_unggahan, ubah_mengajar
from src.logic import HARI, SESI
from src.simpanan import catat, kunci_widget
from src.susun import METODE_SUSUN, derajat_terbesar, hitung_bentrok, pasti_bisa, slot_penuh

s = st.session_state
st.title("Susun jadwal")
st.write("Halaman tata usaha. Satu baris data berarti satu dosen mengajar satu matkul di satu kelas.")
ringkasan, kanan = st.columns(2, gap="medium")
jadwal, bawah = st.container(), st.container()

# ---------- Data mengajar (tampil di bawah jadwal, tapi dibaca lebih dulu) ----------
with bawah.container(border=True, key="kartu_unggah"):
    st.subheader("Data mengajar")
    berkas = st.file_uploader("File CSV atau Excel dengan kolom dosen, matkul, semester, kelas", type=["csv", "xlsx"])
    st.caption("Kolom semester boleh tidak ada untuk matkul wajib S1 Sains Data ITS.")
    if berkas and s.get("berkas_terakhir") != berkas.file_id:
        s.berkas_terakhir = berkas.file_id
        try:
            baru, masalah = ubah_mengajar(baca_unggahan(berkas.name, berkas.getvalue()))
        except Exception as e:  # file rusak atau kolomnya tidak sesuai
            baru, masalah = [], [f"File tidak bisa dibaca. {e}"]
        s.masalah_unggah = masalah
        if baru and not masalah:
            simpanan.ganti_mengajar(simpanan.tabel([vars(a) for a in baru]))
            s.pesan = f"{berkas.name} dipakai: {len(baru)} kelas. Jadwal di atas sudah diperbarui."
            st.rerun()
    if berkas and s.get("masalah_unggah"):
        st.error("File ini belum dipakai. Perbaiki dulu:\n\n" + "\n\n".join(s.masalah_unggah[:6]))
    if s.get("pesan"):
        st.toast(s.pop("pesan"))
    a, b, _ = st.columns([1, 1, 2])
    a.download_button("Unduh format", s.mengajar.to_csv(index=False), "mengajar.csv", "text/csv", width="stretch")
    b.button("Pakai contoh", width="stretch", on_click=simpanan.ganti_mengajar,
             args=(simpanan.tabel(baca_csv("data/mengajar.csv")), True))
    st.write("**Lihat dan ubah data mengajar**")
    s.mengajar = st.data_editor(
        s.mengajar_dasar, key="w_tabel", num_rows="dynamic", hide_index=True, width="stretch", height=360,
        column_config={
            "dosen": st.column_config.TextColumn("Dosen"),
            "matkul": st.column_config.TextColumn("Matkul"),
            "semester": st.column_config.NumberColumn("Semester", min_value=1, max_value=8, step=1),
            "kelas": st.column_config.TextColumn("Kelas"),
        })

with kanan.container(border=True, key="kartu_aturan"):
    st.subheader("Aturan")
    st.markdown("- Satu dosen tidak mengajar dua kelas di jam yang sama.\n"
                "- Semester dan kelas yang sama tidak boleh bentrok.\n"
                "- Satu ruang hanya dipakai satu kelas di jam yang sama.")
    a, b = st.columns([5, 3])
    with a:
        catat("tu_metode", st.selectbox("Metode", list(METODE_SUSUN), format_func=METODE_SUSUN.get,
                                        key=kunci_widget("tu_metode")))
    with b:
        catat("tu_ruang", st.number_input("Jumlah ruangan", 1, 50, key=kunci_widget("tu_ruang")))
    catat("tu_hari", st.pills("Hari kuliah", HARI, selection_mode="multi", key=kunci_widget("tu_hari")))

# ---------- Hasil ----------
j = simpanan.jadwal_tu()
h = j.hasil
with ringkasan:
    if j.masalah:
        st.warning("Ada baris yang dilewati.\n\n" + "\n\n".join(j.masalah[:6]))
    if not j.daftar:
        tampilan.balon("<b>Belum ada data.</b> Unggah file di bagian bawah halaman, atau tekan Pakai contoh.")
        st.stop()
    if h.gagal:
        daftar = ", ".join(f"{a.kode} {a.kelas}" for a in h.gagal[:8])
        tampilan.balon(f"<b>{len(h.gagal)} kelas belum dapat jadwal:</b> {tampilan.escape(daftar)}. "
                       "Tambah hari kuliah atau ruangan, atau kurangi beban dosennya.")
    else:
        teks = f"<b>Semua {len(j.daftar)} kelas dapat jadwal, tidak ada yang bentrok.</b> "
        if pasti_bisa(j.daftar, j.slot, j.ruang):
            d, p = derajat_terbesar(j.daftar), slot_penuh(j.daftar, j.ruang)
            teks += (f"Ini sudah dijamin: untuk satu kelas, paling banyak {d} slot terhalang bentrok dan {p} slot "
                     f"ruangannya penuh. Totalnya {d + p}, masih di bawah {len(j.slot)} slot yang tersedia.")
        tampilan.balon(teks)
    with st.container(border=True, key="kartu_hasil"):
        tampilan.angka([(hitung_bentrok(h.pilihan, h.ruang), "bentrok"), (len(h.pilihan), "kelas terjadwal"),
                        (len({a.dosen for a in j.daftar}), "dosen"), (len(set(h.ruang.values())), "ruang terpakai")])
    tabel = pd.DataFrame([dict(semester=a.semester, matkul=a.matkul, kelas=a.kelas, dosen=a.dosen,
                               hari=x[0], sesi=x[1], jam=SESI[x[1]], ruang=h.ruang[a]) for a, x in
                          sorted(h.pilihan.items(), key=lambda t: (t[0].semester, t[0].matkul, t[0].kelas))])
    a, b = st.columns(2)
    a.page_link("halaman/cari_kelas.py", label="Lanjut cari kelas", width="stretch")
    b.download_button("Unduh jadwal", tabel.to_csv(index=False), "jadwal_kuliah.csv", "text/csv", width="stretch")

with jadwal.container(border=True, key="kartu_jadwal"):
    st.subheader("Jadwal kuliah")
    semua_semester, semua_tipe = sorted({a.semester for a in j.daftar}), sorted({a.kelas for a in j.daftar})
    a, b = st.columns(2)
    semester = a.pills("Filter semester", semua_semester, selection_mode="multi", key="filter_semester",
                       format_func=lambda x: f"Semester {x}")
    tipe = b.pills("Filter kelas", semua_tipe, selection_mode="multi", key="filter_kelas",
                   format_func=lambda x: f"Kelas {x}")
    st.caption("Tanpa filter, semua semester dan semua kelas ditampilkan. Geser ke samping untuk melihat ruang lainnya.")
    hari = [x for x in HARI if x in s.simpan["tu_hari"]]
    tab = st.tabs(hari + ["Per dosen"])
    for t, x in zip(tab, hari):
        with t:
            tampilan.jadwal_hari(h, x, j.ruang, semester or semua_semester, tipe or semua_tipe)
    with tab[-1]:
        n = st.selectbox("Dosen", sorted({a.dosen for a in j.daftar}))
        tampilan.jadwal_dosen(h, n)
        st.caption("Singkatan: " + ", ".join(
            f"{k} = {m}" for k, m in {a.kode: a.matkul for a in j.daftar if a.dosen == n}.items()))

    with st.expander("Lihat semua jadwal dalam tabel"):
        st.dataframe(tabel, hide_index=True, width="stretch")
st.caption("Jadwal ini langsung dipakai di halaman Cari kelas, selama browser ini tidak dimuat ulang."
           + (" Pembagian mengajar di data contoh adalah karangan." if s.data_contoh else ""))
