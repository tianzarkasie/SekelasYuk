"""Uji greedy pada data acak. Jalankan: python -m src.uji"""
import random

from src.logic import HARI, METODE, SESI, Aturan, Kelas, coba_semua, greedy, penalti

MATKUL = ["KAL", "FIS", "LOG", "KIM", "SD", "DP"]
ATURAN = Aturan(bobot_pagi=1, bobot_jeda=1, bobot_libur=2)


def data_acak(rng, peluang_penuh=0.35):
    """Empat paket A-D. Di dalam satu paket dijamin tidak ada yang bentrok."""
    slot = [(h, s) for h in HARI for s in SESI]
    kelas = []
    for tipe in "ABCD":
        for m, (h, s) in zip(MATKUL, rng.sample(slot, len(MATKUL))):
            sisa = 0 if rng.random() < peluang_penuh else rng.randint(1, 6)
            kelas.append(Kelas(m, tipe, h, s, sisa))
    peserta = {n: rng.sample(MATKUL, 4) for n in ("Ani", "Budi", "Citra")}
    return peserta, kelas


def jalankan(n=500, benih=2026):
    """Bandingkan ketiga urutan greedy dengan jadwal terbaik yang sebenarnya."""
    rng = random.Random(benih)
    r = dict(data=n, ada_solusi=0,
             ketemu=dict.fromkeys(METODE, 0), setara=dict.fromkeys(METODE, 0))
    for _ in range(n):
        peserta, kelas = data_acak(rng)
        terbaik = coba_semua(peserta, kelas, "bareng", ATURAN).pilihan
        if terbaik is None:
            continue
        r["ada_solusi"] += 1
        for m in METODE:
            g = greedy(peserta, kelas, "bareng", ATURAN, m)
            r["ketemu"][m] += g.berhasil
            r["setara"][m] += (g.berhasil and
                               penalti(g.pilihan, ATURAN) == penalti(terbaik, ATURAN))
    return r


if __name__ == "__main__":
    r = jalankan()
    print(f"{r['ada_solusi']} dari {r['data']} data punya jadwal yang mungkin")
    for m, nama in METODE.items():
        print(f"{nama:46} ketemu {r['ketemu'][m]}, setara terbaik {r['setara'][m]}")
