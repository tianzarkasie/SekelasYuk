import streamlit as st

from src import simpanan, tampilan
from src.logic import METODE
from src.simpanan import catat, kunci_widget
from src.susun import METODE_SUSUN

s = st.session_state
st.title("Lihat prosesnya")


def mulai_lagi():
    s.langkah, s.putar = 0, False


NAMA = {"cari": "Cari kelas (mahasiswa)", "susun": "Susun jadwal (TU)"}
lihat = catat("lihat", st.segmented_control("Proses yang mana?", list(NAMA), format_func=NAMA.get, required=True,
                                            key=kunci_widget("lihat"), on_change=mulai_lagi))
if lihat == "susun":
    j = simpanan.jadwal_tu()
    kosong, hasil, metode = not j.daftar, j.hasil, s.simpan["tu_metode"]
    st.write("Tiap kotak kecil adalah satu kelas. Garis biasa berarti satu paket, garis putus-putus berarti "
             "dosennya sama. Dua kotak yang tersambung tidak boleh di waktu yang sama.")
else:
    d = simpanan.keadaan()
    kosong, metode = not any(d.peserta.values()), d.metode
    hasil = d.jalankan()
    st.write("Tiap kotak adalah matkul. Garis berarti ada orang yang mengambil keduanya, jadi waktunya "
             "tidak boleh sama. Warna adalah waktunya.")
if kosong:
    tampilan.balon("<b>Belum ada data.</b> Isi dulu di halaman Susun jadwal atau Cari kelas.")
    st.stop()

total = len(hasil.langkah)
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


def gambar_graf(n):
    if lihat == "susun":
        tampilan.graf_susun(j.daftar, hasil, n)
    else:
        tampilan.graf(hasil, n, d.nama, d.peserta, d.mode, {k.matkul: k.kode for k in d.kelas})


def jelaskan_susun(n):
    l = hasil.langkah[n - 1]
    a, x = l["simpul"], l["dipilih"]
    awal = f"<b>Langkah {n} dari {total}: {tampilan.escape(a.matkul)} kelas {tampilan.escape(a.kelas)}.</b> "
    if x is None:
        tampilan.balon(awal + "Semua slot sudah dipakai tetangganya, jadi kelas ini gagal.")
    else:
        tampilan.balon(awal + f"Diajar {tampilan.escape(a.dosen)}. Dari {l['jumlah']} slot yang bisa, "
                       f"dipilih <b>{x[0]} sesi {x[1]}</b>, di ruang {hasil.ruang[a]}.")
    with st.container(border=True, key="kartu_pilihan"):
        st.subheader("Slot yang bisa dipakai")
        tampilan.kisi_slot(l)
        st.caption("Tulisan dosen, paket, atau ruang adalah alasan slot itu ditolak. Di antara yang bisa, dipilih yang "
                   "paling merata.")


def jelaskan_cari(n):
    l = hasil.langkah[n - 1]
    m, k = tampilan.escape(l["simpul"].matkul), l["dipilih"]
    awal = f"<b>Langkah {n} dari {total}: {m}.</b> "
    if l["dipecah"]:
        tampilan.balon(awal + "Buntu, jadi rombongan "
                       f"<b>{tampilan.escape(l['dipecah'].matkul)}</b> dipecah dan dicari ulang satu per satu.")
    elif k is None:
        tampilan.balon(awal + "Buntu. Semua kelasnya sudah tidak bisa dipakai.")
    else:
        jumlah = "Tinggal 1 kelas yang bisa." if l["jumlah"] == 1 else f"Ada {l['jumlah']} kelas yang bisa."
        tampilan.balon(awal + f"{jumlah} Dapat <b>kelas {tampilan.escape(k.tipe)}, {k.hari} sesi {k.sesi}</b>.")
    with st.container(border=True, key="kartu_pilihan"):
        st.subheader("Kelas yang dibuka")
        tampilan.pilihan_kelas(l)


def baris_urutan(l):
    if lihat == "susun":
        a, x = l["simpul"], l["dipilih"]
        label, w = f"{a.kode} {a.kelas}", tampilan.WARNA_SLOT.get(x, "#FFFFFF")
        ket = f"{l['derajat']} garis, {tampilan.slot_pendek(x) if x else 'gagal'}"
    else:
        k = l["dipilih"]
        label, w = l["cek"][0][0].kode, tampilan.WARNA_SLOT[k.slot] if k else "#FFFFFF"
        ket = f"{l['jumlah']} pilihan, {l['derajat']} garis"
        if d.mode == "terpisah" and len(d.nama) > 1:
            ket += f" ({', '.join(l['simpul'].anggota)})"
    return (f'<div class="sk-alasan" style="padding:5px 0"><span class="sk-label" style="background:{w}">'
            f"{tampilan.escape(label)}</span><span>{tampilan.escape(ket)}</span></div>")


@st.fragment(run_every=(0.7 if lihat == "susun" else 1.4) if s.putar else None)
def pertunjukan():
    if s.putar and s.get("sudah_tampil"):
        s.langkah += 1
        if s.langkah >= total:
            s.langkah, s.putar, s.sudah_tampil = total, False, False
            st.rerun()
    s.sudah_tampil = s.putar
    n = s.langkah
    if lihat == "susun":     # grafnya besar, jadi penjelasannya ditaruh di bawah
        graf_, kanan = st.container(), st.container()
    else:
        graf_, kanan = st.columns([8, 5], gap="medium")
    with graf_:
        with st.container(border=True, key="kartu_graf"):
            gambar_graf(n)
            tampilan.legenda()
        tombol = st.columns(5)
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
        tombol[4].button("Ke akhir", on_click=pindah, args=(total,), disabled=n == total, width="stretch")
    with kanan:
        penjelasan, urutan = st.columns([8, 5], gap="medium") if lihat == "susun" else (st.container(), st.container())
        with penjelasan:
            if n == 0:
                tampilan.balon(f"<b>Siap berangkat.</b> Ada {total} langkah. Tekan Lanjut untuk mulai.")
            elif lihat == "susun":
                jelaskan_susun(n)
            else:
                jelaskan_cari(n)
        with urutan.container(border=True, key="kartu_urutan"):
            st.subheader("Siapa duluan?")
            st.write(ATURAN_URUT[metode])
            terakhir = hasil.langkah[max(0, n - 6):n]
            tampilan.html("".join(baris_urutan(l) for l in terakhir) or "<span>Belum ada yang diproses.</span>")
            if n > 6:
                st.caption(f"6 langkah terakhir dari {n}.")


pertunjukan()
nama_metode = METODE_SUSUN[metode] if lihat == "susun" else METODE[metode]
st.caption(f"Metode: {nama_metode}.")
