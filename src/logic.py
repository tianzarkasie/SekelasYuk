"""Penjadwalan KRS bareng teman dengan pewarnaan graf secara greedy.

Simpul : satu mata kuliah yang diambil satu orang atau satu rombongan.
Sisi   : dua simpul yang punya anggota sama, jadi tidak boleh di waktu yang sama.
Warna  : slot waktu (hari, sesi). Tiap simpul hanya boleh memakai slot dari
         kelas A, B, C, D yang dibuka untuk mata kuliah itu.
"""
from dataclasses import dataclass, field

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat"]
SESI = {1: "07.00-09.30", 2: "09.40-11.20", 3: "12.30-15.00", 4: "15.30-18.00"}
MODE = ("bareng", "fleksibel", "terpisah")
METODE = {
    "sedikit_pilihan": "Greedy, pilihan paling sedikit dulu",
    "derajat_terbesar": "Greedy, derajat terbesar dulu (Welsh-Powell)",
    "urutan_data": "Greedy, sesuai urutan data",
}


@dataclass(frozen=True)
class Kelas:
    matkul: str
    tipe: str   # A, B, C, atau D
    hari: str
    sesi: int
    sisa: int = None   # sisa kursi, None kalau tidak diketahui

    @property
    def slot(self):
        return (self.hari, self.sesi)


@dataclass(frozen=True)
class Simpul:
    matkul: str
    anggota: tuple


@dataclass
class Aturan:
    """Batasan yang wajib dipatuhi, dan bobot keinginan (0 = tidak penting)."""
    sesi_boleh: tuple = (1, 2, 3, 4)
    hari_dihindari: tuple = ()
    maks_per_hari: int = 4
    kunci: dict = field(default_factory=dict)  # {matkul: tipe kelas}
    bobot_pagi: int = 0    # hindari sesi 1
    bobot_jeda: int = 0    # hindari dua kelas berturut-turut
    bobot_libur: int = 0   # kumpulkan kelas di sedikit hari


@dataclass
class Hasil:
    berhasil: bool
    pilihan: dict                                # Simpul -> Kelas
    langkah: list = field(default_factory=list)  # catatan tiap langkah
    buntu: Simpul = None


@dataclass
class HasilSemua:
    pilihan: dict    # jadwal dengan penalti terkecil, None kalau tidak ada
    jumlah: int      # banyaknya jadwal yang valid
    selesai: bool    # False kalau dihentikan karena terlalu banyak


# ---------- Graf ----------

def buat_simpul(peserta, mode):
    """peserta: {nama: [matkul, ...]}. Mode terpisah tidak menggabung simpul."""
    if mode not in MODE:
        raise ValueError(f"Mode tidak dikenal: {mode}")
    pengambil = {}
    for nama, daftar in peserta.items():
        for m in dict.fromkeys(daftar):
            pengambil.setdefault(m, []).append(nama)
    if mode == "terpisah":
        return [Simpul(m, (n,)) for m, orang in pengambil.items() for n in orang]
    return [Simpul(m, tuple(orang)) for m, orang in pengambil.items()]


def bertetangga(a, b):
    return a != b and bool(set(a.anggota) & set(b.anggota))


def buat_graf(simpul):
    return {a: [b for b in simpul if bertetangga(a, b)] for a in simpul}


# ---------- Penilaian ----------

def penalti(pilihan, aturan):
    """Makin kecil makin sesuai keinginan. Dihitung per orang, lalu dijumlah."""
    jadwal = {}
    for s, k in pilihan.items():
        for nama in s.anggota:
            jadwal.setdefault(nama, {}).setdefault(k.hari, []).append(k.sesi)
    total = 0
    for per_hari in jadwal.values():
        total += aturan.bobot_libur * len(per_hari)
        for sesi in per_hari.values():
            total += aturan.bobot_pagi * (1 in sesi)
            total += aturan.bobot_jeda * sum(x + 1 in sesi for x in sesi)
    return total


# ---------- Memeriksa kelas ----------

def alasan_ditolak(simpul, kelas, pilihan, aturan):
    """Kembalikan teks alasan, atau None kalau kelas ini boleh dipilih."""
    terkunci = aturan.kunci.get(kelas.matkul)
    if terkunci and terkunci != kelas.tipe:
        return f"dikunci ke {terkunci}"
    if kelas.sisa is not None:
        terpakai = sum(len(s.anggota) for s, k in pilihan.items()
                       if (k.matkul, k.tipe) == (kelas.matkul, kelas.tipe))
        sisa = kelas.sisa - terpakai
        if sisa <= 0:
            return "penuh"
        if sisa < len(simpul.anggota):
            return f"sisa {sisa}, butuh {len(simpul.anggota)}"
    if kelas.sesi not in aturan.sesi_boleh:
        return "sesi tidak dipilih"
    if kelas.hari in aturan.hari_dihindari:
        return "hari dihindari"
    for lain, k in pilihan.items():
        if k.slot == kelas.slot and bertetangga(simpul, lain):
            return f"bentrok {lain.matkul}"
    for nama in simpul.anggota:
        sehari = sum(nama in s.anggota and k.hari == kelas.hari
                     for s, k in pilihan.items())
        if sehari >= aturan.maks_per_hari:
            return "hari sudah padat"
    return None


def kelas_tersedia(simpul, kelas, pilihan, aturan):
    return [k for k in kelas if k.matkul == simpul.matkul
            and alasan_ditolak(simpul, k, pilihan, aturan) is None]


# ---------- Greedy ----------

def urutan_berikutnya(belum, pilihan, tersedia, metode):
    """Simpul mana yang diproses sekarang?"""
    if metode == "urutan_data":
        return belum[0]
    graf = buat_graf(belum + list(pilihan))
    if metode == "derajat_terbesar":
        return max(belum, key=lambda s: len(graf[s]))
    # Sisa pilihan paling sedikit. Kalau sama, derajat terbesar.
    return min(belum, key=lambda s: (len(tersedia[s]), -len(graf[s])))


def greedy(peserta, kelas, mode="bareng", aturan=None, metode="sedikit_pilihan"):
    if metode not in METODE:
        raise ValueError(f"Metode tidak dikenal: {metode}")
    aturan = aturan or Aturan()
    belum = buat_simpul(peserta, mode)
    pilihan, langkah = {}, []
    while belum:
        tersedia = {s: kelas_tersedia(s, kelas, pilihan, aturan) for s in belum}
        s = urutan_berikutnya(belum, pilihan, tersedia, metode)
        tetangga = buat_graf(belum + list(pilihan))[s]
        catatan = dict(
            simpul=s, derajat=len(tetangga), jumlah=len(tersedia[s]),
            cek=[(k, alasan_ditolak(s, k, pilihan, aturan))
                 for k in kelas if k.matkul == s.matkul],
            dipilih=None, dipecah=False)
        langkah.append(catatan)
        belum.remove(s)
        if not tersedia[s]:
            if mode == "fleksibel" and len(s.anggota) > 1:
                catatan["dipecah"] = True
                belum = [Simpul(s.matkul, (n,)) for n in s.anggota] + belum
                continue
            return Hasil(False, pilihan, langkah, s)
        # Penalti terkecil, lalu slot paling awal dalam seminggu.
        k = min(tersedia[s], key=lambda k: (penalti({**pilihan, s: k}, aturan),
                                            HARI.index(k.hari), k.sesi))
        pilihan[s] = k
        catatan["dipilih"] = k
    return Hasil(True, pilihan, langkah)


# ---------- Coba semua kemungkinan (pembanding) ----------

def coba_semua(peserta, kelas, mode="bareng", aturan=None, batas=None):
    """Mencoba semua jadwal. batas = banyaknya percobaan sebelum dihentikan.

    Mode fleksibel tidak didukung karena simpulnya bisa berubah di tengah jalan.
    """
    if mode == "fleksibel":
        raise ValueError("coba_semua hanya untuk mode bareng dan terpisah")
    aturan = aturan or Aturan()
    simpul = buat_simpul(peserta, mode)
    hasil = HasilSemua(None, 0, True)
    nilai_terbaik, percobaan = None, 0

    def lanjut(i, pilihan):
        nonlocal nilai_terbaik, percobaan
        percobaan += 1
        if batas and percobaan > batas:
            hasil.selesai = False
            return
        if i == len(simpul):
            hasil.jumlah += 1
            nilai = penalti(pilihan, aturan)
            if nilai_terbaik is None or nilai < nilai_terbaik:
                nilai_terbaik, hasil.pilihan = nilai, dict(pilihan)
            return
        for k in kelas_tersedia(simpul[i], kelas, pilihan, aturan):
            pilihan[simpul[i]] = k
            lanjut(i + 1, pilihan)
            del pilihan[simpul[i]]

    lanjut(0, {})
    return hasil


# ---------- Bantuan untuk tampilan ----------

def cek_paket(peserta, kelas, aturan=None):
    """Bisakah semua anggota mengambil satu paket utuh? {tipe: [masalah]}."""
    aturan = aturan or Aturan()
    simpul = buat_simpul(peserta, "bareng")
    hasil = {}
    for tipe in sorted({k.tipe for k in kelas}):
        masalah, pilihan = [], {}
        for s in simpul:
            k = next((k for k in kelas if (k.matkul, k.tipe) == (s.matkul, tipe)), None)
            alasan = "tidak dibuka" if k is None else alasan_ditolak(s, k, pilihan, aturan)
            if alasan:
                masalah.append((s.matkul, alasan))
            else:
                pilihan[s] = k
        hasil[tipe] = masalah
    return hasil


def jadwal_per_orang(pilihan):
    jadwal = {}
    for s, k in pilihan.items():
        for nama in s.anggota:
            jadwal.setdefault(nama, []).append(k)
    return {n: sorted(d, key=lambda k: (HARI.index(k.hari), k.sesi))
            for n, d in jadwal.items()}


def kosong_bersama(pilihan, peserta):
    terisi = {k.slot for k in pilihan.values()}
    return [(h, s) for h in HARI for s in SESI if (h, s) not in terisi]
