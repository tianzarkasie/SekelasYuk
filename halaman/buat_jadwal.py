import csv
import io

import streamlit as st

from src import simpanan, tampilan
from src.data import ubah_kelas
from src.logic import HARI, METODE, MODE, SESI, jadwal_per_orang, kosong_bersama
from src.simpanan import NAMA_MODE, catat, kunci_widget

s = st.session_state
st.title("Pilih kelas")
kiri, kanan = st.columns([5, 8], gap="medium")
bawah = st.container()

# ---------- Data kelas (ditulis di bawah, tapi dibaca lebih dulu) ----------
with bawah.expander("Kelas yang dibuka"):
    st.write("Isi sesuai jadwal kampusmu, atau ambil dari jadwal yang disusun tata usaha. "
             "Sisa kursi dan ruang boleh dikosongkan kalau tidak tahu.")
    st.page_link("halaman/jadwal_prodi.py", label="Susun jadwal di Jadwal prodi")
    # Halaman yang ditinggalkan membuang state editor, jadi mulai lagi dari isian terakhir.
    if "w_tabel" not in s:
        s.kelas_dasar = s.kelas
    s.kelas = st.data_editor(
        s.kelas_dasar, key="w_tabel", num_rows="dynamic", hide_index=True, width="stretch",
        column_config={
            "matkul": st.column_config.TextColumn("Matkul", required=True),
            "kelas": st.column_config.TextColumn("Kelas", required=True),
            "hari": st.column_config.SelectboxColumn("Hari", options=HARI, required=True),
            "sesi": st.column_config.SelectboxColumn("Sesi", options=list(SESI), required=True),
            "sisa_kursi": st.column_config.NumberColumn("Sisa kursi", min_value=0, step=1),
            "ruang": st.column_config.TextColumn("Ruang"),
        })
    berkas = st.file_uploader("Unggah CSV dengan kolom matkul, kelas, hari, sesi, sisa_kursi", type="csv")
    if berkas and s.get("berkas_terakhir") != berkas.file_id:
        s.berkas_terakhir = berkas.file_id
        try:
            baris = list(csv.DictReader(io.StringIO(berkas.getvalue().decode("utf-8-sig"))))
        except UnicodeDecodeError:
            baris = []
        baru, masalah = ubah_kelas(baris)
        if baru and not masalah:
            simpanan.ganti_kelas(simpanan.tabel(
                [dict(matkul=k.matkul, kelas=k.tipe, hari=k.hari, sesi=k.sesi, sisa_kursi=k.sisa, ruang=k.ruang)
                 for k in baru]))
            st.rerun()
        st.error("\n\n".join(masalah[:5]) or "Tidak ada data kelas yang bisa dibaca dari file ini.")
    st.download_button("Unduh tabel ini", s.kelas.to_csv(index=False), "kelas.csv", "text/csv")

kelas, _ = ubah_kelas(s.kelas.to_dict("records"))
semua_matkul = list(dict.fromkeys(k.matkul for k in kelas))
semester = s.get("semester_matkul", {})   # terisi kalau kelas berasal dari Jadwal prodi


def label_matkul(m):
    return f"{m} (semester {semester[m]})" if m in semester else m


# ---------- Isian ----------
with kiri:
    with st.container(border=True, key="kartu_orang"):
        st.subheader("Matkul apa saja?")
        for i in s.simpan["orang"]:
            a, b = st.columns([4, 1], vertical_alignment="bottom")
            catat(f"nama{i}", a.text_input("Nama", key=kunci_widget(f"nama{i}"), max_chars=14))
            if len(s.simpan["orang"]) > 1:
                b.button("", icon=":material/close:", key=f"hapus{i}", help=f"Hapus {s.simpan[f'nama{i}']}",
                         on_click=simpanan.hapus_orang, args=(i,))
            k = kunci_widget(f"matkul{i}")
            s[k] = [m for m in s[k] if m in semua_matkul]
            catat(f"matkul{i}", st.multiselect("Matkul", semua_matkul, key=k, format_func=label_matkul,
                                            placeholder="Pilih matkul"))
        if len(s.simpan["orang"]) < simpanan.MAKS_ORANG:
            st.button("Tambah teman", on_click=simpanan.tambah_orang, width="stretch")
        a, b = st.columns(2)
        a.button("Sendirian", on_click=simpanan.ulang, args=(True,), width="stretch")
        b.button("Pakai contoh", on_click=simpanan.ulang, width="stretch")

    with st.container(border=True, key="kartu_cara"):
        st.subheader("Cara menyusun")
        if len(s.simpan["orang"]) > 1:
            catat("mode", st.segmented_control("Mode", MODE, format_func=NAMA_MODE.get, required=True,
                                               key=kunci_widget("mode"), width="stretch"))
        catat("metode", st.selectbox("Metode", list(METODE), format_func=METODE.get, key=kunci_widget("metode")))

    with st.container(border=True, key="kartu_ingin"):
        st.subheader("Keinginan")
        catat("sesi", st.pills("Sesi yang mau diambil", list(SESI), selection_mode="multi",
                               format_func=lambda x: f"Sesi {x}", key=kunci_widget("sesi")))
        catat("hari", st.pills("Hari yang dihindari", HARI, selection_mode="multi", key=kunci_widget("hari")))
        catat("maks", st.slider("Maksimal kelas per hari", 1, 4, key=kunci_widget("maks")))
        st.caption("Seberapa penting? 0 berarti tidak penting.")
        catat("pagi", st.slider("Hindari kelas pagi", 0, 5, key=kunci_widget("pagi")))
        catat("jeda", st.slider("Ada jeda antar kelas", 0, 5, key=kunci_widget("jeda")))
        catat("libur", st.slider("Hari libur lebih banyak", 0, 5, key=kunci_widget("libur")))

    dipakai = [m for m in semua_matkul if any(m in s.simpan[f"matkul{i}"] for i in s.simpan["orang"])]
    if dipakai:
        with st.expander("Kunci kelas tertentu"):
            kunci = {}
            for m in dipakai:
                pilihan = [None] + [k.tipe for k in kelas if k.matkul == m]
                w = f"w_kunci_{m}"
                if w not in s or s[w] not in pilihan:
                    lama = s.simpan["kunci"].get(m)
                    s[w] = lama if lama in pilihan else None
                kunci[m] = st.selectbox(m, pilihan, key=w, format_func=lambda t: f"Kelas {t}" if t else "Bebas")
            catat("kunci", kunci)

# ---------- Hasil ----------
d = simpanan.keadaan()
with kanan:
    if d.masalah:
        st.warning("Ada baris yang dilewati di tabel kelas.\n\n" + "\n\n".join(d.masalah[:5]))
    if not any(d.peserta.values()):
        tampilan.balon("<b>Keretanya masih kosong.</b> Pilih matkul dulu, nanti jadwalnya langsung muncul di sini.")
        st.stop()

    hasil = d.jalankan()
    if not hasil.berhasil:
        l = hasil.langkah[-1]
        coba = [f"mode {NAMA_MODE[m]}, metode {METODE[t].removeprefix('Greedy, ')}" for m in MODE for t in METODE
                if (m, t) != (d.mode, d.metode) and (len(d.nama) > 1 or m == d.mode) and d.jalankan(m, t).berhasil]
        saran = ("Coba ganti ke <b>" + "</b> atau <b>".join(coba[:2]) + "</b>." if coba else
                 "Cara lain juga gagal. Longgarkan sesi, hari, atau kunci kelasnya.")
        tampilan.balon(f"<b>{tampilan.escape(l['simpul'].matkul)} buntu.</b> Semua kelasnya tidak bisa dipakai "
                       f"untuk {tampilan.escape(', '.join(l['simpul'].anggota))}. {saran}")
        with st.container(border=True, key="kartu_buntu"):
            tampilan.pilihan_kelas(l, {})
        st.page_link("halaman/proses.py", label="Lihat di mana buntunya")
        st.stop()

    per_orang = jadwal_per_orang(hasil.pilihan)
    bersama = [m for m in dipakai if sum(m in x for x in d.peserta.values()) > 1]
    sekelas = sum(len({k for k in hasil.pilihan.values() if k.matkul == m}) == 1 for m in bersama)
    pecah = [l["simpul"].matkul for l in hasil.langkah if l["dipecah"]]
    teks = ("<b>Semua dapat tempat duduk, tidak ada yang bentrok.</b>" if len(d.nama) > 1 else
            "<b>Jadwalmu siap, tidak ada yang bentrok.</b>")
    if pecah:
        teks += f" Kalian berpisah di {tampilan.escape(', '.join(pecah))} karena tidak ada kelas yang muat."
    tampilan.balon(teks)
    with st.container(border=True, key="kartu_hasil"):
        info = [("0", "bentrok")]
        if bersama:
            info.append((f"{sekelas} dari {len(bersama)}", "matkul sekelas"))
        info.append((len(kosong_bersama(hasil.pilihan, d.peserta)), "sesi kosong bersama" if len(d.nama) > 1 else "sesi kosong"))
        tampilan.angka(info)
        ada = [n for n in d.nama if n in per_orang]
        for tab, n in zip(st.tabs(ada), ada):
            with tab:
                tampilan.jadwal(n, d.nama, hasil)
                st.subheader(f"Kenapa {n} dapat kelas ini?")
                tampilan.alasan_orang(n, hasil)
    a, b = st.columns(2)
    a.page_link("halaman/proses.py", label="Lihat prosesnya", width="stretch")
    keluar = io.StringIO()
    tulis = csv.writer(keluar)
    tulis.writerow(["nama", "matkul", "kelas", "hari", "sesi", "jam", "ruang"])
    for n, daftar in per_orang.items():
        for k in daftar:
            tulis.writerow([n, k.matkul, k.tipe, k.hari, k.sesi, SESI[k.sesi], k.ruang or ""])
    b.download_button("Unduh jadwal", keluar.getvalue(), "jadwal.csv", "text/csv", width="stretch")
