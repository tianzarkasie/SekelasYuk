import csv
import io

import streamlit as st

from src import simpanan, tampilan
from src.logic import HARI, METODE, MODE, SESI, jadwal_per_orang, kosong_bersama
from src.simpanan import NAMA_MODE, catat, kunci_widget

s = st.session_state
st.title("Cari kelas")
st.write("Halaman mahasiswa. Jadwalnya sudah ditetapkan tata usaha, jadi kamu tinggal memilih kelas A sampai D. "
         "Mengulang matkul? Pilih saja matkulnya dari semester mana pun.")
kiri, kanan = st.columns([5, 8], gap="medium")

kelas = simpanan.keadaan().kelas
if not kelas:
    tampilan.balon("<b>Belum ada jadwal.</b> Tata usaha perlu menyusunnya dulu di halaman Susun jadwal.")
    st.stop()
semua_matkul = list({k.matkul: k.semester for k in kelas})
semester = {k.matkul: k.semester for k in kelas}

# ---------- Isian (bisa digulung sendiri, lihat CSS di src/tampilan.py) ----------
with kiri.container(key="gulung_isian"):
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
            catat(f"matkul{i}", st.multiselect(
                "Matkul", semua_matkul, key=k, placeholder="Pilih matkul",
                format_func=lambda m: f"{semester[m]}. {m}", help="Angka di depan adalah semesternya."))
        if len(s.simpan["orang"]) < simpanan.MAKS_ORANG:
            st.button("Tambah teman", on_click=simpanan.tambah_orang, width="stretch")
        a, b = st.columns(2)
        a.button("Sendirian", on_click=simpanan.ulang, args=(True,), width="stretch")
        b.button("Pakai contoh", on_click=simpanan.ulang, width="stretch")

    with st.container(border=True, key="kartu_cara"):
        st.subheader("Cara mencari")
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
        catat("paket", st.slider("Tipe kelas sama, misalnya A semua", 0, 5, key=kunci_widget("paket")))

    dipakai = [m for m in semua_matkul if any(m in s.simpan[f"matkul{i}"] for i in s.simpan["orang"])]
    if dipakai:
        with st.expander("Sudah pasti di kelas tertentu?"):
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
    if not any(d.peserta.values()):
        tampilan.balon("<b>Keretanya masih kosong.</b> Pilih matkul dulu, nanti kelasnya langsung muncul di sini.")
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
            tampilan.pilihan_kelas(l)
        st.page_link("halaman/proses.py", label="Lihat di mana buntunya")
        st.stop()

    per_orang = jadwal_per_orang(hasil.pilihan)
    bersama = [m for m in dipakai if sum(m in x for x in d.peserta.values()) > 1]
    sekelas = sum(len({k for k in hasil.pilihan.values() if k.matkul == m}) == 1 for m in bersama)
    pecah = [l["dipecah"].matkul for l in hasil.langkah if l["dipecah"]]
    teks = ("<b>Semua dapat tempat duduk, tidak ada yang bentrok.</b>" if len(d.nama) > 1 else
            "<b>Kelasmu ketemu, tidak ada yang bentrok.</b>")
    if pecah:
        teks += f" Kalian berpisah di {tampilan.escape(', '.join(pecah))} karena tidak ada kelas yang cocok untuk semua."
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
        tampilan.legenda()
    a, b = st.columns(2)
    a.page_link("halaman/proses.py", label="Lihat prosesnya", width="stretch")
    keluar = io.StringIO()
    tulis = csv.writer(keluar)
    tulis.writerow(["nama", "matkul", "kelas", "dosen", "hari", "sesi", "jam", "ruang"])
    for n, daftar in per_orang.items():
        for k in daftar:
            tulis.writerow([n, k.matkul, k.tipe, k.dosen, k.hari, k.sesi, SESI[k.sesi], k.ruang])
    b.download_button("Unduh pilihan", keluar.getvalue(), "kelas_pilihan.csv", "text/csv", width="stretch")
st.caption("Ini hanya saran kelas. Pengisian KRS tetap dilakukan di sistem kampus.")
