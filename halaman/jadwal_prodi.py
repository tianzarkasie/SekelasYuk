import csv
import io
from dataclasses import replace

import pandas as pd
import streamlit as st

from src import simpanan, tampilan
from src.data import ubah_matkul
from src.logic import HARI, SESI
from src.prodi import (METODE_PRODI, POLA, AturanProdi, daftar_seksi, daftar_slot, jadwal_paket,
                       ke_kelas, pemakaian, periksa, susun, tipe_paket)
from src.simpanan import catat, kunci_widget

s = st.session_state
TUTUP = {f"{h} sesi {n}": (h, n) for h in HARI for n in SESI}

st.title("Jadwal prodi")
tampilan.balon("<b>Ini sisi tata usaha.</b> Isi matkul wajib tiap semester dan siapa yang mengulang. "
               "Hari, sesi, dan ruang untuk semua kelas A sampai D disusun otomatis, "
               "dan mahasiswa yang mengulang tetap tidak bentrok dengan matkul wajibnya.")

# ---------- Tabel matkul ----------
with st.container(border=True, key="kartu_matkul"):
    st.subheader("Matkul wajib dan yang mengulang")
    st.write("Satu baris satu matkul. Kolom *Mengulang dari semester* diisi semester asal mahasiswa yang ikut "
             "mengulang matkul itu. Contoh: KAL1 adalah matkul semester 1, dan ada mahasiswa semester 3 dan 5 "
             "yang mengulangnya, jadi isi 3 dan 5. Pakai singkatan pendek supaya muat di tabel jadwal.")
    # Halaman yang ditinggalkan membuang state editor, jadi mulai lagi dari isian terakhir.
    if "tabel_prodi" not in s:
        s.matkul_dasar = s.matkul_prodi
    s.matkul_prodi = st.data_editor(
        s.matkul_dasar, key="tabel_prodi", num_rows="dynamic", hide_index=True, width="stretch", height=300,
        column_config={
            "matkul": st.column_config.TextColumn("Matkul", required=True),
            "semester": st.column_config.NumberColumn("Semester", min_value=1, max_value=14, step=1, required=True),
            "kelas": st.column_config.SelectboxColumn("Jumlah kelas", options=[1, 2, 3, 4], default=4, required=True,
                                                      help="Kelas A sampai D. Biasanya 3 atau 4."),
            "mengulang": st.column_config.MultiselectColumn(
                "Mengulang dari semester", options=[str(i) for i in range(2, 15)],
                help="Semester asal mahasiswa yang mengulang matkul ini."),
        })
    a, b = st.columns(2)
    berkas = a.file_uploader("Unggah CSV dengan kolom matkul, semester, kelas, mengulang", type="csv")
    if berkas and s.get("berkas_matkul") != berkas.file_id:
        s.berkas_matkul = berkas.file_id
        try:
            baris = list(csv.DictReader(io.StringIO(berkas.getvalue().decode("utf-8-sig"))))
        except UnicodeDecodeError:
            baris = []
        baru, masalah_berkas = ubah_matkul(baris)
        if baru and not masalah_berkas:
            simpanan.ganti_matkul(simpanan.tabel_matkul(baru))
            st.rerun()
        a.error("\n\n".join(masalah_berkas[:5]) or "Tidak ada matkul yang bisa dibaca dari file ini.")
    unduh = s.matkul_prodi.assign(mengulang=s.matkul_prodi["mengulang"].map(lambda x: ",".join(x or [])))
    b.download_button("Unduh tabel ini", unduh.to_csv(index=False), "matkul_prodi.csv", "text/csv")

daftar, masalah = ubah_matkul(s.matkul_prodi.to_dict("records"))
paket_ada = tipe_paket(daftar)
kiri, kanan = st.columns([5, 8], gap="medium")

# ---------- Isian ----------
with kiri:
    with st.container(border=True, key="kartu_ruang"):
        st.subheader("Ruang dan waktu")
        catat("prodi_ruang", st.number_input("Jumlah ruangan", 1, 40, step=1, required=True,
                                             key=kunci_widget("prodi_ruang", "prodi")), "prodi")
        catat("prodi_hari", st.pills("Hari kuliah", HARI, selection_mode="multi",
                                     key=kunci_widget("prodi_hari", "prodi")), "prodi")
        catat("prodi_sesi", st.pills("Sesi yang dipakai", list(SESI), selection_mode="multi",
                                     format_func=lambda x: f"Sesi {x}", key=kunci_widget("prodi_sesi", "prodi")), "prodi")
        catat("prodi_tutup", st.multiselect("Slot yang ditutup", list(TUTUP), placeholder="Misalnya waktu salat Jumat",
                                            key=kunci_widget("prodi_tutup", "prodi")), "prodi")
        catat("prodi_kuota", st.number_input("Kuota tiap kelas (boleh kosong)", 0, 500, step=5, required=True,
                                             key=kunci_widget("prodi_kuota", "prodi"),
                                             help="Dibawa ke halaman Pilih kelas sebagai sisa kursi. 0 berarti tidak diisi."),
              "prodi")

    with st.container(border=True, key="kartu_cara_prodi"):
        st.subheader("Cara menyusun")
        catat("prodi_pola", st.segmented_control("Pola", list(POLA), format_func=POLA.get, required=True, width="stretch",
                                                 key=kunci_widget("prodi_pola", "prodi")), "prodi")
        catat("prodi_metode", st.selectbox("Metode", list(METODE_PRODI), format_func=METODE_PRODI.get,
                                           key=kunci_widget("prodi_metode", "prodi")), "prodi")

p = s.prodi
aturan = AturanProdi(ruang=int(p["prodi_ruang"] or 1), sesi_boleh=tuple(p["prodi_sesi"]),
                     hari_boleh=tuple(p["prodi_hari"]), tutup=tuple(TUTUP[x] for x in p["prodi_tutup"]),
                     pola=p["prodi_pola"], metode=p["prodi_metode"])
slot = daftar_slot(aturan)
mati = {(h, n) for h in HARI for n in SESI} - set(slot)

# ---------- Hasil ----------
with kanan:
    if masalah:
        st.warning("Ada baris yang dilewati di tabel matkul.\n\n" + "\n\n".join(masalah[:5]))
    tanpa_paket = sorted({t for m in daftar for t in m.mengulang} - set(paket_ada))
    if tanpa_paket:
        st.info("Semester " + ", ".join(map(str, tanpa_paket)) + " belum punya matkul wajib di tabel, jadi "
                "mahasiswa yang mengulang dari semester itu belum ada yang perlu dihindari bentroknya.")
    if not daftar:
        tampilan.balon("<b>Tabelnya masih kosong.</b> Isi matkul wajib dulu, nanti jadwalnya muncul di sini.")
        st.stop()
    st.caption(f"{len(daftar)} matkul di {len(paket_ada)} semester, {len(daftar_seksi(daftar))} kelas. "
               f"Ruang yang tersedia {len(slot)} slot x {aturan.ruang} ruang = {len(slot) * aturan.ruang} tempat.")

    hasil = susun(daftar, aturan)
    if not hasil.berhasil:
        if hasil.masalah:
            tampilan.balon("<b>Belum bisa disusun.</b> " + tampilan.escape(" ".join(hasil.masalah)) +
                           " Tambah ruang, buka sesi atau hari lain, atau kurangi jumlah kelas.")
        else:
            b = hasil.buntu
            lain = [METODE_PRODI[m] for m in METODE_PRODI
                    if m != aturan.metode and susun(daftar, replace(aturan, metode=m)).berhasil]
            saran = (f"Coba metode <b>{tampilan.escape(lain[0].removeprefix('Greedy, '))}</b>." if lain else
                     "Metode lain juga gagal. Tambah ruang, buka sesi atau hari lain, atau kurangi yang mengulang.")
            tampilan.balon(f"<b>{tampilan.escape(b.matkul)} kelas {b.tipe} buntu</b> setelah {hasil.percobaan} kali "
                           f"mencoba. Semua slotnya bentrok atau ruangnya penuh. {saran}")
            with st.expander("Kenapa buntu"):
                st.dataframe(pd.DataFrame([dict(Slot=f"{c[0]} sesi {c[1]}", Alasan=a) for c, a in hasil.alasan_buntu]),
                             hide_index=True, width="stretch")
        st.stop()

    salah = periksa(daftar, hasil, aturan)
    if salah:
        st.error("Pemeriksa menemukan masalah, jadwal ini jangan dipakai dulu.\n\n" + "\n\n".join(salah[:5]))
    ulang = [g for g in hasil.gabungan if g.jenis == "mengulang"]
    tampilan.balon(
        f"<b>{len(hasil.kelas)} kelas sudah dapat hari, sesi, dan ruang. Tidak ada yang bentrok.</b> "
        f"{len(ulang)} penempatan mahasiswa mengulang sudah dicek terhadap paket semesternya."
        + (f" Butuh {hasil.percobaan} kali mencoba." if hasil.percobaan > 1 else ""))

    sem_dari = {m.nama: m.semester for m in daftar}
    warna = {m.nama: tampilan.WARNA[i % len(tampilan.WARNA)] for i, m in enumerate(daftar)}
    kelas_dari = {(k.matkul, k.tipe): k for k in hasil.kelas}
    pakai = pemakaian(hasil)

    with st.container(border=True, key="kartu_hasil_prodi"):
        tampilan.angka([(len(salah), "bentrok"), (len(hasil.kelas), "kelas terjadwal"),
                        (f"{len(pakai)} dari {len(slot)}", "slot terpakai"), (len(ulang), "penempatan mengulang")])
        t_paket, t_ulang, t_ruang, t_pakai, t_semua = st.tabs(
            ["Jadwal paket", "Kelas mengulang", "Per ruang", "Pemakaian ruang", "Semua kelas"])

        with t_paket:
            a, b = st.columns(2)
            sem = a.selectbox("Semester", list(paket_ada), format_func=lambda t: f"Semester {t}")
            paket = b.selectbox("Paket", list(paket_ada[sem]), format_func=lambda x: f"Paket {x}")
            isi = {}
            for k, jenis in jadwal_paket(daftar, hasil, sem, paket):
                ket = k.ruang + ("" if jenis == "wajib" else " · mengulang" if jenis == "mengulang"
                                 else f" · ikut kelas {k.tipe}")
                isi[k.slot] = dict(judul=f"{k.matkul} {k.tipe}", ket=ket, latar=warna[k.matkul], putus=jenis != "wajib")
            tampilan.minggu(isi, mati)
            st.caption("Garis putus-putus adalah kelas yang bukan milik paket ini: matkul yang diulang, atau matkul "
                       "semester ini yang hanya dibuka 3 kelas.")

        with t_ulang:
            if not hasil.gabungan:
                st.write("Tidak ada mahasiswa yang mengulang di tabel.")
            else:
                if ulang:
                    g = sorted(ulang, key=lambda g: (sem_dari[g.matkul], g.matkul, g.semester, g.paket))[0]
                    k = kelas_dari[(g.matkul, g.tipe)]
                    st.write(f"Contoh: mahasiswa semester {g.semester} paket {g.paket} yang mengulang {g.matkul} "
                             f"masuk ke {g.matkul} kelas {g.tipe}, {k.hari} {SESI[k.sesi]}, ruang {k.ruang}. "
                             f"Di jam itu paket mereka memang kosong.")
                baris = []
                for g in sorted(hasil.gabungan, key=lambda g: (g.jenis, sem_dari[g.matkul], g.matkul, g.semester, g.paket)):
                    k = kelas_dari[(g.matkul, g.tipe)]
                    baris.append({"Matkul": g.matkul, "Semester matkul": sem_dari[g.matkul],
                                  "Mahasiswa semester": g.semester, "Paket": g.paket, "Ikut kelas": g.tipe,
                                  "Hari": k.hari, "Jam": SESI[k.sesi], "Ruang": k.ruang,
                                  "Keterangan": "Mengulang" if g.jenis == "mengulang" else "Matkul tidak buka kelas paket ini"})
                st.dataframe(pd.DataFrame(baris), hide_index=True, width="stretch")

        with t_ruang:
            r = st.selectbox("Ruang", [f"R{i}" for i in range(1, aturan.ruang + 1)])
            isi = {k.slot: dict(judul=f"{k.matkul} {k.tipe}", ket=f"semester {sem_dari[k.matkul]}", latar=warna[k.matkul])
                   for k in hasil.kelas if k.ruang == r}
            tampilan.minggu(isi, mati)
            st.caption(f"{r} dipakai {len(isi)} dari {len(slot)} slot.")

        with t_pakai:
            isi = {c: dict(judul=f"{pakai.get(c, 0)}/{aturan.ruang}", ket="ruang terpakai",
                           latar=tampilan.campur(pakai.get(c, 0) / aturan.ruang)) for c in slot}
            tampilan.minggu(isi, mati)
            st.caption("Makin oranye makin penuh. Kalau ada slot yang penuh sekali, coba pola sebar rata.")

        with t_semua:
            semua = pd.DataFrame([{"Matkul": k.matkul, "Semester": sem_dari[k.matkul], "Kelas": k.tipe, "Hari": k.hari,
                                   "Sesi": k.sesi, "Jam": SESI[k.sesi], "Ruang": k.ruang} for k in hasil.kelas]
                                 ).sort_values(["Semester", "Matkul", "Kelas"])
            st.dataframe(semua, hide_index=True, width="stretch")

    with st.expander("Cara greedy menyusunnya"):
        st.write("Tiap kelas, misalnya KAL1 kelas C, adalah satu simpul. Dua simpul disambung kalau ada mahasiswa "
                 "yang harus mengikuti keduanya: kelas-kelas satu paket, kelas-kelas satu matkul, dan kelas yang "
                 "dimasuki mahasiswa mengulang dengan kelas paket mereka sendiri. Warna simpul adalah slot waktu.")
        st.write("Bedanya dengan pewarnaan graf biasa, satu warna boleh dipakai berkali-kali selama ruangannya "
                 "masih ada. Pada satu slot, paling banyak sejumlah ruangan. Karena itu dua kelas yang tidak "
                 "bersisi pun belum tentu boleh sewaktu kalau ruangnya sudah habis.")
        st.write("Kelas yang slot pilihannya paling sedikit dikerjakan lebih dulu, karena kelas itu paling mudah "
                 "kehabisan tempat. Kalau seri, yang sisinya paling banyak. Kalau buntu, penunjukan kelas mengulang "
                 "dan urutan seri diubah, lalu dicoba lagi.")
        st.dataframe(pd.DataFrame([{"Urutan": i, "Kelas": f"{l['seksi'].matkul} {l['seksi'].tipe}", "Sisi": l["derajat"],
                                    "Slot yang masih bisa": l["jumlah"],
                                    "Dipilih": f"{l['dipilih'][0]} sesi {l['dipilih'][1]}" if l["dipilih"] else "buntu"}
                                   for i, l in enumerate(hasil.langkah, 1)]),
                     hide_index=True, width="stretch", height=300)

    a, b = st.columns(2)
    keluar = io.StringIO()
    tulis = csv.writer(keluar)
    tulis.writerow(["matkul", "semester", "kelas", "hari", "sesi", "jam", "ruang"])
    for k in hasil.kelas:
        tulis.writerow([k.matkul, sem_dari[k.matkul], k.tipe, k.hari, k.sesi, SESI[k.sesi], k.ruang])
    a.download_button("Unduh jadwal prodi", keluar.getvalue(), "jadwal_prodi.csv", "text/csv", width="stretch")
    if b.button("Lanjut ke Pilih kelas", type="primary", width="stretch",
                help="Jadwal ini dipakai sebagai kelas yang dibuka, lalu mahasiswa memilih kelas A sampai D."):
        simpanan.pakai_jadwal_prodi(ke_kelas(hasil, p["prodi_kuota"] or None), sem_dari)
        st.switch_page("halaman/buat_jadwal.py")
