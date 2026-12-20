"""Menyusun jadwal semua kelas dari sisi tata usaha prodi.

Simpul : satu kelas, yaitu satu matkul di kelas A, B, C, atau D.
Sisi   : dua kelas yang diikuti kelompok mahasiswa yang sama, jadi waktunya tidak boleh sama.
Warna  : slot waktu (hari, sesi). Satu warna boleh dipakai sebanyak jumlah ruangan.

Tiap semester dibagi menjadi paket A sampai D. Paket A mengambil semua kelas A di
semesternya, jadi kelas-kelas satu paket tidak boleh bentrok. Mahasiswa yang mengulang
matkul semester bawah tidak membuka kelas baru. Mereka ikut salah satu kelas matkul itu,
dan kelas yang dipilih dihitung sebagai bagian dari paket mereka. Itulah yang dijaga
supaya tidak bentrok dengan matkul wajib semester mereka sendiri.
"""
import random
from dataclasses import dataclass, field, replace

from src.logic import HARI, METODE, SESI, Kelas

TIPE = "ABCD"
POLA = {"rata": "Sebar rata sepanjang minggu", "padat": "Padat di awal minggu"}
METODE_PRODI = {k: METODE[k] for k in ("sedikit_pilihan", "derajat_terbesar")}


@dataclass(frozen=True)
class Matkul:
    nama: str
    semester: int
    kelas: int = 4          # banyak kelas yang dibuka: A sampai D
    mengulang: tuple = ()   # semester asal mahasiswa yang mengulang matkul ini


@dataclass(frozen=True)
class Seksi:
    """Satu kelas yang akan diberi waktu dan ruang."""
    matkul: str
    tipe: str


@dataclass(frozen=True)
class Gabungan:
    """Paket (semester, paket) harus ikut kelas `tipe` untuk matkul ini."""
    semester: int
    paket: str
    matkul: str
    tipe: str
    jenis: str   # "mengulang", atau "tanpa_kelas" kalau matkul semesternya tidak punya kelas paket itu


@dataclass
class AturanProdi:
    ruang: int = 10
    sesi_boleh: tuple = (1, 2, 3, 4)
    hari_boleh: tuple = tuple(HARI)
    tutup: tuple = ()               # slot (hari, sesi) yang tidak boleh dipakai
    pola: str = "rata"
    metode: str = "sedikit_pilihan"
    percobaan: int = 40             # berapa kali boleh mencoba ulang kalau buntu


@dataclass
class HasilProdi:
    berhasil: bool
    kelas: list = field(default_factory=list)     # Kelas lengkap dengan hari, sesi, dan ruang
    gabungan: list = field(default_factory=list)
    langkah: list = field(default_factory=list)
    buntu: Seksi = None
    alasan_buntu: list = field(default_factory=list)   # [(slot, alasan)]
    masalah: list = field(default_factory=list)       # penyebab gagal sebelum mulai
    percobaan: int = 0


# ---------- Bahan dasar ----------

def tipe_kelas(m):
    return TIPE[:m.kelas]


def daftar_seksi(daftar):
    return [Seksi(m.nama, t) for m in daftar for t in tipe_kelas(m)]


def tipe_paket(daftar):
    """{semester: 'ABCD'}. Paket yang ada mengikuti matkul dengan kelas terbanyak."""
    terbanyak = {}
    for m in daftar:
        terbanyak[m.semester] = max(terbanyak.get(m.semester, 0), m.kelas)
    return {t: TIPE[:n] for t, n in sorted(terbanyak.items())}


def daftar_slot(aturan):
    tutup = set(aturan.tutup)
    return [(h, s) for h in HARI if h in aturan.hari_boleh for s in SESI
            if s in aturan.sesi_boleh and (h, s) not in tutup]


def tentukan_gabungan(daftar, geser=0):
    """Kelas mana yang diikuti tiap paket untuk matkul yang bukan 'miliknya'.

    Ada dua sebabnya: paket itu mengulang matkul semester bawah, atau matkul semesternya
    hanya dibuka di 3 kelas sehingga paket D harus numpang. Penunjukan diputar supaya
    pesertanya tersebar, tidak menumpuk di satu kelas.
    """
    paket = tipe_paket(daftar)
    hasil = []
    for urut, m in enumerate(daftar):
        punya = tipe_kelas(m)
        for t, tipe_t in paket.items():
            for i, x in enumerate(tipe_t):
                if t == m.semester and x not in punya:
                    jenis = "tanpa_kelas"
                elif t in m.mengulang:
                    jenis = "mengulang"
                else:
                    continue
                hasil.append(Gabungan(t, x, m.nama, punya[(i + urut + geser) % len(punya)], jenis))
    return hasil


def anggota_paket(daftar, gabungan):
    """{(semester, paket): [Seksi]} yang dihadiri kelompok mahasiswa itu seminggu penuh."""
    anggota = {}
    for t, tipe_t in tipe_paket(daftar).items():
        for x in tipe_t:
            anggota[(t, x)] = [Seksi(m.nama, x) for m in daftar
                               if m.semester == t and x in tipe_kelas(m)]
    for g in gabungan:
        if (g.semester, g.paket) in anggota:
            anggota[(g.semester, g.paket)].append(Seksi(g.matkul, g.tipe))
    return anggota


def buat_sisi(daftar, anggota):
    """{Seksi: {Seksi: alasan}}. Dua kelas bersisi kalau tidak boleh sewaktu."""
    tetangga = {s: {} for s in daftar_seksi(daftar)}

    def hubungkan(kumpulan, alasan):
        for i, a in enumerate(kumpulan):
            for b in kumpulan[i + 1:]:
                if a != b:
                    tetangga[a].setdefault(b, alasan)
                    tetangga[b].setdefault(a, alasan)

    # Kelas-kelas satu matkul dibuat beda waktu: dosennya sama, dan mahasiswa
    # yang mengulang jadi punya pilihan kelas lain.
    for m in daftar:
        hubungkan([Seksi(m.nama, t) for t in tipe_kelas(m)], f"satu matkul {m.nama}")
    for (t, x), kumpulan in anggota.items():
        hubungkan(kumpulan, f"satu paket semester {t} kelas {x}")
    return tetangga


# ---------- Memeriksa sebelum mulai ----------

def cek_awal(daftar, aturan):
    """Penyebab gagal yang sudah kelihatan tanpa perlu mencoba."""
    if not daftar:
        return ["Belum ada matkul di tabel."]
    slot = daftar_slot(aturan)
    if aturan.ruang < 1 or not slot:
        return ["Tidak ada ruang atau slot waktu yang bisa dipakai."]
    masalah = []
    kapasitas = len(slot) * aturan.ruang
    jumlah = len(daftar_seksi(daftar))
    if jumlah > kapasitas:
        masalah.append(f"Ada {jumlah} kelas, padahal ruangnya hanya cukup untuk {kapasitas} "
                       f"({len(slot)} slot waktu x {aturan.ruang} ruang).")
    for (t, x), kumpulan in anggota_paket(daftar, tentukan_gabungan(daftar)).items():
        if len(kumpulan) > len(slot):
            masalah.append(f"Paket semester {t} kelas {x} harus mengikuti {len(kumpulan)} kelas, "
                           f"padahal hanya ada {len(slot)} slot waktu.")
    return masalah


# ---------- Greedy ----------

def warnai(tetangga, slot, aturan, kelompok, rng):
    """Satu kali jalan. Kembalikan (pilihan, langkah, buntu, alasan_buntu)."""
    urut = {c: i for i, c in enumerate(slot)}
    pilihan, langkah = {}, []
    muat = {c: 0 for c in slot}
    terlarang = {s: set() for s in tetangga}   # slot yang sudah dipakai tetangganya
    per_hari = {}                              # (paket, hari) -> banyak kelas paket itu hari itu
    derajat = {s: len(t) for s, t in tetangga.items()}
    belum = list(tetangga)
    if rng:
        rng.shuffle(belum)                     # percobaan ulang: pecah seri dengan urutan lain
    if aturan.metode == "derajat_terbesar":
        belum.sort(key=lambda s: -derajat[s])  # sort stabil, seri tetap mengikuti urutan acak

    def bisa(s):
        return [c for c in slot if c not in terlarang[s] and muat[c] < aturan.ruang]

    def nilai(s, c):
        if aturan.pola == "padat":
            return (urut[c],)
        sehari = sum(per_hari.get((g, c[0]), 0) for g in kelompok[s])
        return (sehari, muat[c], urut[c])

    while belum:
        if aturan.metode == "derajat_terbesar":
            s = belum.pop(0)
            tersedia = bisa(s)
        else:
            semua = {x: bisa(x) for x in belum}
            s = min(belum, key=lambda x: (len(semua[x]), -derajat[x]))
            belum.remove(s)
            tersedia = semua[s]
        if not tersedia:
            alasan = []
            for c in slot:
                lawan = next((t for t, a in tetangga[s].items() if pilihan.get(t) == c), None)
                alasan.append((c, f"bentrok dengan {lawan.matkul} {lawan.tipe} ({tetangga[s][lawan]})"
                               if lawan else "semua ruang terpakai"))
            langkah.append(dict(seksi=s, derajat=derajat[s], jumlah=0, dipilih=None))
            return pilihan, langkah, s, alasan
        c = min(tersedia, key=lambda c: nilai(s, c))
        langkah.append(dict(seksi=s, derajat=derajat[s], jumlah=len(tersedia), dipilih=c))
        pilihan[s] = c
        muat[c] += 1
        for t in tetangga[s]:
            terlarang[t].add(c)
        for g in kelompok[s]:
            per_hari[(g, c[0])] = per_hari.get((g, c[0]), 0) + 1
    return pilihan, langkah, None, []


def bagi_ruang(pilihan, aturan, semester_dari):
    """Tiap slot paling banyak sejumlah ruangan. Paket yang sama diusahakan di ruang yang sama."""
    def asal(s):
        return semester_dari[s.matkul], s.tipe

    suka = {p: i % aturan.ruang for i, p in enumerate(sorted({asal(s) for s in pilihan}))}
    per_slot, ruang = {}, {}
    for s, c in pilihan.items():
        per_slot.setdefault(c, []).append(s)
    for isi in per_slot.values():
        terpakai = set()
        for s in sorted(isi, key=lambda s: (asal(s), s.matkul)):
            r = suka[asal(s)]
            while r in terpakai:
                r = (r + 1) % aturan.ruang
            terpakai.add(r)
            ruang[s] = f"R{r + 1}"
    return ruang


def susun(daftar, aturan=None):
    """Beri hari, sesi, dan ruang pada semua kelas. Mencoba ulang kalau greedy buntu."""
    aturan = aturan or AturanProdi()
    if aturan.metode not in METODE_PRODI:
        raise ValueError(f"Metode tidak dikenal: {aturan.metode}")
    masalah = cek_awal(daftar, aturan)
    if masalah:
        return HasilProdi(False, masalah=masalah)
    slot = daftar_slot(aturan)
    semester_dari = {m.nama: m.semester for m in daftar}
    terjauh = None
    for coba in range(max(1, aturan.percobaan)):
        gabungan = tentukan_gabungan(daftar, geser=coba)
        anggota = anggota_paket(daftar, gabungan)
        kelompok = {s: [] for s in daftar_seksi(daftar)}
        for p, kumpulan in anggota.items():
            for s in kumpulan:
                kelompok[s].append(p)
        pilihan, langkah, buntu, alasan = warnai(
            buat_sisi(daftar, anggota), slot, aturan, kelompok, random.Random(coba) if coba else None)
        if buntu is None:
            ruang = bagi_ruang(pilihan, aturan, semester_dari)
            kelas = sorted((Kelas(s.matkul, s.tipe, c[0], c[1], None, ruang[s]) for s, c in pilihan.items()),
                           key=lambda k: (HARI.index(k.hari), k.sesi, k.ruang))
            return HasilProdi(True, kelas, gabungan, langkah, percobaan=coba + 1)
        if terjauh is None or len(pilihan) > terjauh[0]:
            terjauh = (len(pilihan), langkah, buntu, alasan, gabungan)
    _, langkah, buntu, alasan, gabungan = terjauh
    return HasilProdi(False, [], gabungan, langkah, buntu, alasan, percobaan=max(1, aturan.percobaan))


# ---------- Pemeriksa dan bantuan tampilan ----------

def periksa(daftar, hasil, aturan):
    """Hitung ulang semua aturan dari hasil akhir. Daftar kosong berarti jadwalnya sah."""
    masalah = []
    kelas = {(k.matkul, k.tipe): k for k in hasil.kelas}
    wajib = {(s.matkul, s.tipe) for s in daftar_seksi(daftar)}
    if set(kelas) != wajib or len(kelas) != len(hasil.kelas):
        masalah.append("Kelas yang dijadwalkan tidak sama dengan kelas yang dibuka.")
        return masalah
    slot = set(daftar_slot(aturan))
    per_slot = {}
    for k in hasil.kelas:
        if k.slot not in slot:
            masalah.append(f"{k.matkul} {k.tipe} memakai slot yang tidak boleh.")
        per_slot.setdefault(k.slot, []).append(k)
    for c, isi in per_slot.items():
        ruang = [k.ruang for k in isi]
        if len(ruang) > aturan.ruang or len(set(ruang)) != len(ruang):
            masalah.append(f"Ruang di {c[0]} sesi {c[1]} bertabrakan atau kurang.")
    for m in daftar:
        waktu = [kelas[(m.nama, t)].slot for t in tipe_kelas(m)]
        if len(set(waktu)) != len(waktu):
            masalah.append(f"Kelas {m.nama} ada yang sewaktu.")
    for t, tipe_t in tipe_paket(daftar).items():
        for x in tipe_t:
            punya = [(m.nama, x) for m in daftar if m.semester == t and x in tipe_kelas(m)]
            perlu = {m.nama for m in daftar
                     if (m.semester == t and x not in tipe_kelas(m)) or t in m.mengulang}
            ikut = [g for g in hasil.gabungan if (g.semester, g.paket) == (t, x)]
            if {g.matkul for g in ikut} != perlu or len(ikut) != len(perlu):
                masalah.append(f"Paket semester {t} kelas {x} belum punya kelas untuk semua matkulnya.")
                continue
            if any(g.tipe not in TIPE[:next(m.kelas for m in daftar if m.nama == g.matkul)] for g in ikut):
                masalah.append(f"Paket semester {t} kelas {x} diarahkan ke kelas yang tidak dibuka.")
                continue
            waktu = [kelas[p].slot for p in punya] + [kelas[(g.matkul, g.tipe)].slot for g in ikut]
            if len(set(waktu)) != len(waktu):
                masalah.append(f"Paket semester {t} kelas {x} punya jadwal yang bentrok.")
    return masalah


def jadwal_paket(daftar, hasil, semester, paket):
    """Jadwal lengkap satu paket: [(Kelas, jenis)], jenis = wajib, mengulang, atau pindah.

    'pindah' artinya matkul semester itu tidak punya kelas untuk paket tersebut, jadi ikut kelas lain.
    """
    kelas = {(k.matkul, k.tipe): k for k in hasil.kelas}
    isi = [(kelas[(m.nama, paket)], "wajib") for m in daftar
           if m.semester == semester and paket in tipe_kelas(m)]
    for g in hasil.gabungan:
        if (g.semester, g.paket) == (semester, paket):
            isi.append((kelas[(g.matkul, g.tipe)], "mengulang" if g.jenis == "mengulang" else "pindah"))
    return sorted(isi, key=lambda x: (HARI.index(x[0].hari), x[0].sesi))


def ke_kelas(hasil, kuota=None):
    """Jadwal prodi sebagai daftar kelas, siap dipakai halaman Pilih kelas."""
    return [replace(k, sisa=kuota) for k in hasil.kelas]


def pemakaian(hasil):
    """{slot: banyak ruang yang terpakai}."""
    pakai = {}
    for k in hasil.kelas:
        pakai[k.slot] = pakai.get(k.slot, 0) + 1
    return pakai
