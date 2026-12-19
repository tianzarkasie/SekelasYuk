import streamlit as st

from src import simpanan, tampilan
from src.logic import METODE

s = st.session_state
st.title("Lihat prosesnya")
st.write("Tiap kotak adalah matkul. Garis berarti ada orang yang mengambil keduanya, jadi waktunya "
         "tidak boleh sama. Warna adalah waktunya.")

d = simpanan.keadaan()
if not any(d.peserta.values()):
    tampilan.balon("<b>Belum ada matkul.</b> Pilih dulu di halaman Buat jadwal.")
    st.stop()

hasil = d.jalankan()
total = len(hasil.langkah)
warna = tampilan.peta_warna(hasil.langkah)
ATURAN_URUT = {
    "sedikit_pilihan": "Yang sisa pilihannya paling sedikit. Kalau sama, yang garisnya paling banyak.",
    "derajat_terbesar": "Yang garisnya paling banyak, seperti algoritma Welsh-Powell.",
    "urutan_data": "Sesuai urutan data. Ini hanya untuk pembanding.",
}


def pindah(ke, putar=False):
    s.langkah, s.putar = max(0, min(total, ke)), putar


s.langkah = min(s.langkah, total)
if s.langkah >= total:
    s.putar = False


@st.fragment(run_every=1.4 if s.putar else None)
def pertunjukan():
    if s.putar and s.get("sudah_tampil"):
        s.langkah += 1
        if s.langkah >= total:
            s.langkah, s.putar, s.sudah_tampil = total, False, False
            st.rerun()
    s.sudah_tampil = s.putar
    n = s.langkah
    kiri, kanan = st.columns([8, 5], gap="medium")
    with kiri:
        with st.container(border=True, key="kartu_graf"):
            tampilan.graf(hasil, n, d.nama, d.peserta, d.mode)
        tombol = st.columns(4)
        tombol[0].button("Kembali", on_click=pindah, args=(n - 1,), disabled=n == 0, width="stretch")
        tombol[1].button("Lanjut", on_click=pindah, args=(n + 1,), disabled=n == total, type="primary", width="stretch")
        # Jalan otomatis baru berlaku setelah seluruh halaman dijalankan ulang.
        if tombol[2].button("Berhenti" if s.putar else "Putar", key="tombol_putar", width="stretch"):
            s.putar = not s.putar
            s.sudah_tampil = False
            if s.putar and n == total:
                s.langkah = 0
            st.rerun()
        tombol[3].button("Ulangi", on_click=pindah, args=(0,), disabled=n == 0, width="stretch")
    with kanan:
        if n == 0:
            tampilan.balon(f"<b>Siap berangkat.</b> Ada {total} langkah. Tekan Lanjut untuk mulai.")
        else:
            l = hasil.langkah[n - 1]
            m, k = tampilan.escape(l["simpul"].matkul), l["dipilih"]
            awal = f"<b>Langkah {n} dari {total}: {m}.</b> "
            if l["dipecah"]:
                tampilan.balon(awal + "Tidak ada kelas yang muat untuk semua, jadi rombongannya dipecah.")
            elif k is None:
                tampilan.balon(awal + "Buntu. Semua kelasnya sudah tidak bisa dipakai.")
            else:
                jumlah = "Tinggal 1 kelas yang bisa." if l["jumlah"] == 1 else f"Masih ada {l['jumlah']} kelas yang bisa."
                tampilan.balon(awal + f"{jumlah} Dapat <b>kelas {tampilan.escape(k.tipe)}, {k.hari} sesi {k.sesi}</b>.")
            with st.container(border=True, key="kartu_pilihan"):
                st.subheader(f"Kelas {l['simpul'].matkul}")
                tampilan.pilihan_kelas(l, warna)
        with st.container(border=True, key="kartu_urutan"):
            st.subheader("Siapa duluan?")
            st.write(ATURAN_URUT[d.metode])
            isi = ""
            for l in hasil.langkah[:n]:
                w = warna[l["dipilih"].slot] if l["dipilih"] else "#FFFFFF"
                siapa = f" ({', '.join(l['simpul'].anggota)})" if d.mode == "terpisah" and len(d.nama) > 1 else ""
                isi += (f'<div class="sk-alasan" style="padding:5px 0"><span class="sk-label" style="background:{w}">'
                        f'{tampilan.escape(l["simpul"].matkul)}</span><span>{l["jumlah"]} pilihan, {l["derajat"]} garis'
                        f'{tampilan.escape(siapa)}</span></div>')
            tampilan.html(isi or "<span>Belum ada yang diproses.</span>")


pertunjukan()
st.caption(f"Metode: {METODE[d.metode]}. Mode: {simpanan.NAMA_MODE[d.mode]}. Ubah di halaman Buat jadwal.")
