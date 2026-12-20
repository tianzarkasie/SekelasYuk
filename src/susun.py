"""Fitur 1: tata usaha menyusun jadwal kuliah dengan pewarnaan graf secara greedy.

Simpul : satu kelas yang diajar, misalnya Kalkulus 1 kelas A.
Sisi   : dua kelas yang tidak boleh di waktu yang sama, karena dosennya sama
         atau satu paket (semester dan tipe kelasnya sama).
Warna  : slot waktu (hari, sesi).

Setelah dapat slot, tiap kelas diberi ruang yang masih kosong di slot itu.
"""
from collections import Counter
from dataclasses import dataclass, field

from src.logic import HARI, SESI

SEMUA_SLOT = tuple((h, s) for h in HARI for s in SESI)
METODE_SUSUN = {
    "derajat_terbesar": "Greedy, derajat terbesar dulu (Welsh-Powell)",
    "sedikit_pilihan": "Greedy, sisa slot paling sedikit dulu",
    "urutan_data": "Greedy, sesuai urutan data",
}


@dataclass(frozen=True)
class Ajar:
    """Satu baris data: satu dosen mengajar satu matkul di satu kelas."""
    dosen: str
    matkul: str
    semester: int
    kelas: str
    kode: str = ""

    @property
    def paket(self):
        return (self.semester, self.kelas)


@dataclass
class HasilSusun:
    pilihan: dict                                # Ajar -> (hari, sesi)
    langkah: list = field(default_factory=list)  # catatan tiap langkah
    gagal: list = field(default_factory=list)    # kelas yang tidak kebagian slot
    ruang: dict = field(default_factory=dict)    # Ajar -> nomor ruang


def alasan_sisi(a, b):
    """Kenapa a dan b tidak boleh bersamaan? None kalau boleh."""
    if a == b:
        return None
    if a.dosen == b.dosen:
        return "dosen"
    if a.paket == b.paket:
        return "paket"
    return None


def buat_graf(daftar):
    return {a: [b for b in daftar if alasan_sisi(a, b)] for a in daftar}


def cek_slot(simpul, slot, graf, pilihan, isi_slot, ruang):
    """Alasan slot ini tidak bisa dipakai, atau None kalau bisa."""
    for b in graf[simpul]:
        if pilihan.get(b) == slot:
            return alasan_sisi(simpul, b)
    if ruang and isi_slot[slot] >= ruang:
        return "ruang"
    return None


def penalti_slot(simpul, slot, pilihan, isi_slot):
    """Makin kecil makin enak. Hanya dipakai untuk memilih di antara slot yang sah."""
    hari = slot[0]
    paket = sum(a.paket == simpul.paket and s[0] == hari for a, s in pilihan.items())
    dosen = sum(a.dosen == simpul.dosen and s[0] == hari for a, s in pilihan.items())
    kembar = sum(a.matkul == simpul.matkul and s == slot for a, s in pilihan.items())
    return (4 * max(0, paket - 1)     # satu paket maksimal 2 kelas sehari
            + 4 * max(0, dosen - 1)   # satu dosen maksimal 2 kelas sehari
            + 3 * kembar              # kelas A-D matkul yang sama di jam berbeda
            + isi_slot[slot])         # sebar merata selama seminggu


def pilih_ruang(slot, hasil, ruang):
    """Ruang kosong di slot ini. Kalau jumlahnya dibatasi, pilih yang paling jarang dipakai."""
    terisi = {hasil.ruang[a] for a, s in hasil.pilihan.items() if s == slot and a in hasil.ruang}
    kosong = [r for r in range(1, (ruang or len(terisi) + 1) + 1) if r not in terisi]
    pakai = Counter(hasil.ruang.values())
    return min(kosong, key=lambda r: (pakai[r] if ruang else 0, r))


def susun(daftar, metode="derajat_terbesar", slot=SEMUA_SLOT, ruang=None, sebar=True):
    """Beri slot ke tiap kelas. sebar=False selalu memakai slot paling awal."""
    if metode not in METODE_SUSUN:
        raise ValueError(f"Metode tidak dikenal: {metode}")
    graf = buat_graf(daftar)
    hasil, isi_slot = HasilSusun({}), Counter()
    belum = list(daftar)
    if metode == "derajat_terbesar":
        belum.sort(key=lambda a: -len(graf[a]))
    while belum:
        if metode == "sedikit_pilihan":
            terpakai = {a: len({hasil.pilihan[b] for b in graf[a] if b in hasil.pilihan}) for a in belum}
            simpul = max(belum, key=lambda a: (terpakai[a], len(graf[a])))
        else:
            simpul = belum[0]
        belum.remove(simpul)
        cek = {s: cek_slot(simpul, s, graf, hasil.pilihan, isi_slot, ruang) for s in slot}
        bisa = [s for s in slot if cek[s] is None]
        dipilih = None
        if bisa:
            dipilih = min(bisa, key=lambda s: penalti_slot(simpul, s, hasil.pilihan, isi_slot)) if sebar else bisa[0]
            hasil.ruang[simpul] = pilih_ruang(dipilih, hasil, ruang)
            hasil.pilihan[simpul] = dipilih
            isi_slot[dipilih] += 1
        else:
            hasil.gagal.append(simpul)
        hasil.langkah.append(dict(simpul=simpul, derajat=len(graf[simpul]), jumlah=len(bisa),
                                  cek=cek, dipilih=dipilih))
    return hasil


# ---------- Pemeriksaan ----------

def hitung_bentrok(pilihan, ruang=None):
    """Diperiksa ulang dari hasil jadi, tidak percaya begitu saja pada greedy."""
    isi, ruang = list(pilihan), ruang or {}
    return sum(pilihan[a] == pilihan[b] and
               (alasan_sisi(a, b) is not None or (a in ruang and ruang[a] == ruang.get(b)))
               for i, a in enumerate(isi) for b in isi[i + 1:])


def derajat_terbesar(daftar):
    return max((len(x) for x in buat_graf(daftar).values()), default=0)


def batas_bawah(daftar):
    """Slot minimum yang pasti dibutuhkan: paket terbesar atau dosen tersibuk."""
    return max(max(Counter(a.paket for a in daftar).values(), default=0),
               max(Counter(a.dosen for a in daftar).values(), default=0))


def slot_penuh(daftar, ruang):
    """Paling banyak berapa slot yang ruangannya habis, saat kelas terakhir ditempatkan?"""
    return (len(daftar) - 1) // ruang if ruang and daftar else 0


def pasti_bisa(daftar, slot=SEMUA_SLOT, ruang=None):
    """Satu kelas terhalang paling banyak oleh: slot tetangganya + slot yang ruangannya penuh.

    Kalau jumlahnya masih di bawah banyaknya slot, greedy pasti berhasil. Tanpa batas ruang,
    ini sama dengan teorema: warna yang dibutuhkan paling banyak derajat terbesar + 1.
    """
    return derajat_terbesar(daftar) + slot_penuh(daftar, ruang) < len(slot)
