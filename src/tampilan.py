"""Potongan tampilan (HTML) yang dipakai di semua halaman."""
import math
from html import escape

import streamlit as st

from src import gambar
from src.logic import HARI, SESI, bertetangga, buat_simpul

TINTA = gambar.TINTA
WARNA = ["#FF9468", "#FFD447", "#7CCBF7", "#86DE97", "#FFA6C1", "#C3ABF7",
         "#C9DE58", "#E8B98A", "#8FE0DC", "#F2B7F0", "#B9C6E8", "#F5E6A8"]

CSS = """<style>
.stApp .block-container{padding-top:5rem;max-width:1240px}
.stApp h1{font-size:3.5rem;line-height:1;padding:.2rem 0 .4rem;font-weight:400}
.stApp h2{font-size:2.1rem;font-weight:400}.stApp h3{font-size:1.7rem;font-weight:400}
.stApp [data-testid="stVerticalBlockBorderWrapper"],.stApp [class*="st-key-kartu"]{background:#fff;border:3px solid #1D2244 !important;border-radius:18px}
.stApp .stButton button,.stApp .stDownloadButton button,.stApp [data-testid="stPageLink"] a{font-family:Jersey,sans-serif;border:3px solid #1D2244;border-radius:14px;min-height:46px;box-shadow:inset 0 -4px 0 rgba(29,34,68,.16)}
.stApp .stButton button p,.stApp .stDownloadButton button p,.stApp [data-testid="stPageLink"] a p{font-family:Jersey,sans-serif;font-size:1.4rem}
.stApp [data-testid="stPageLink"] a{justify-content:center;background:#FFD447;padding:.35rem 1rem}
.stApp [data-testid="stPageLink"] a p{color:#1D2244}
.sk-hero{background:#8CCBF5;border:3px solid #1D2244;border-radius:22px;overflow:hidden}
.sk-hero .teks{padding:30px 36px 4px;max-width:760px}
.sk-hero h1{margin:0;padding:0 0 10px;font-family:Jersey,sans-serif;font-size:clamp(2.6rem,5.4vw,4.6rem);line-height:.98;font-weight:400}
.sk-hero p{margin:0;font-size:1.08rem;line-height:1.6;font-weight:500;max-width:38em}
.sk-gulir{overflow-x:auto}
.sk-papan,.sk-minggu{display:grid;gap:8px}
.sk-px{font-family:Jersey,sans-serif}
.sk-tiket{position:relative;border-radius:12px;min-height:52px;box-sizing:border-box;padding:6px 16px;display:flex;align-items:center;justify-content:space-between;gap:10px;line-height:1.25}
.sk-tiket.pilih{border:3px solid #1D2244;box-shadow:inset 0 -4px 0 rgba(29,34,68,.16)}
.sk-tiket.pilih:before,.sk-tiket.pilih:after{content:"";position:absolute;top:50%;width:8px;height:14px;margin-top:-7px;background:#fff;border:3px solid #1D2244}
.sk-tiket.pilih:before{left:-3px;border-left:0;border-radius:0 8px 8px 0}
.sk-tiket.pilih:after{right:-3px;border-right:0;border-radius:8px 0 0 8px}
.sk-tiket.bisa{background:#EAF3FC}
.sk-tiket.tolak{color:#59617F}.sk-tiket.tolak b{text-decoration:line-through}
.sk-tiket span{font-size:.88rem;text-align:right}
.sk-sel{border-radius:12px;min-height:74px;box-sizing:border-box;padding:8px 10px;background:#EEF4FB}
.sk-sel.isi{border:3px solid #1D2244;box-shadow:inset 0 -5px 0 rgba(29,34,68,.16)}
.sk-sel b{font-family:Jersey,sans-serif;font-size:1.5rem;line-height:1;font-weight:400}
.sk-wajah{display:flex;gap:2px;margin-top:4px}
.sk-balon{display:flex;align-items:flex-end;gap:20px}
.sk-balon>div{position:relative;flex:1;min-width:0;background:#fff;border:3px solid #1D2244;border-radius:20px;padding:16px 20px;line-height:1.55}
.sk-balon>div:before{content:"";position:absolute;left:-13px;bottom:22px;width:20px;height:20px;background:#fff;border-left:3px solid #1D2244;border-bottom:3px solid #1D2244;transform:rotate(45deg)}
.sk-angka{display:flex;flex-wrap:wrap;gap:10px 34px}
.sk-angka b{display:block;font-family:Jersey,sans-serif;font-size:2.7rem;line-height:1;font-weight:400}
.sk-alasan{display:flex;gap:14px;align-items:baseline;padding:9px 0}
.sk-label{flex:none;min-width:74px;text-align:center;border:2px solid #1D2244;border-radius:10px;padding:1px 8px;font-family:Jersey,sans-serif;font-size:1.35rem}
.sk-batang{height:24px;border:3px solid #1D2244;border-radius:12px;background:#fff;overflow:hidden}
.sk-batang i{display:block;height:100%}
</style>"""


def html(isi):
    st.html(isi)


def peta_warna(langkah):
    """Tiap slot waktu mendapat satu warna, sesuai urutan dipakai algoritma."""
    slot = list(dict.fromkeys(l["dipilih"].slot for l in langkah if l["dipilih"]))
    return {s: WARNA[i % len(WARNA)] for i, s in enumerate(slot)}


def isi_gerbong(tipe, hasil, nama):
    """Siapa saja yang mendapat minimal satu matkul di kelas A, B, C, D."""
    return {escape(t): [i for i, n in enumerate(nama) if any(
        k.tipe == t and n in s.anggota for s, k in hasil.pilihan.items())] for t in tipe}


def hero(judul, teks, gerbong):
    html(f'<div class="sk-hero"><div class="teks"><h1>{judul}</h1><p>{teks}</p></div>'
         f'{gambar.adegan(gerbong)}</div>')


def balon(teks):
    html(f'<div class="sk-balon">{gambar.petugas()}<div>{teks}</div></div>')


def angka(daftar):
    html('<div class="sk-angka">' + "".join(
        f"<div><b>{escape(str(a))}</b>{escape(b)}</div>" for a, b in daftar) + "</div>")


def sisa(kelas):
    return "" if kelas.sisa is None else "kursi habis" if kelas.sisa == 0 else f"sisa {kelas.sisa}"


def papan(kelas, peserta, hasil, alasan):
    """Tabel matkul x kelas. Tiket berwarna adalah kelas yang dipilih."""
    warna = peta_warna(hasil.langkah)
    tipe = sorted({k.tipe for k in kelas})
    matkul = list(dict.fromkeys(m for d in peserta.values() for m in d))
    isi = "<div></div>" + "".join(f'<div class="sk-px" style="font-size:1.5rem">Kelas {escape(t)}</div>' for t in tipe)
    for m in matkul:
        isi += f'<div class="sk-px" style="font-size:1.7rem;align-self:center">{escape(m)}</div>'
        for t in tipe:
            k = next((k for k in kelas if (k.matkul, k.tipe) == (m, t)), None)
            if k is None:
                isi += '<div class="sk-tiket tolak"><span>tidak dibuka</span></div>'
            elif k in hasil.pilihan.values():
                isi += (f'<div class="sk-tiket pilih" style="background:{warna[k.slot]}">'
                        f"<b>{k.hari} {k.sesi}</b><span>{sisa(k)}</span></div>")
            else:
                a = alasan.get(k)
                isi += (f'<div class="sk-tiket {"tolak" if a else "bisa"}"><b>{k.hari} {k.sesi}</b>'
                        f"<span>{escape(a or sisa(k))}</span></div>")
    html(f'<div class="sk-gulir"><div class="sk-papan" style="min-width:{90 + 170 * len(tipe)}px;'
         f'grid-template-columns:76px repeat({len(tipe)},minmax(0,1fr))">{isi}</div></div>')


def jadwal(nama, semua_nama, hasil):
    warna = peta_warna(hasil.langkah)
    isi = "<div></div>" + "".join(f'<div class="sk-px" style="font-size:1.4rem">{h}</div>' for h in HARI)
    for sesi, jam in SESI.items():
        isi += (f'<div style="align-self:center;line-height:1.3"><b>Sesi {sesi}</b><br>'
                f'<span style="font-size:.86rem">{jam.replace("-", "–")}</span></div>')
        for h in HARI:
            k = next((k for s, k in hasil.pilihan.items() if nama in s.anggota and k.slot == (h, sesi)), None)
            if k is None:
                isi += '<div class="sk-sel"></div>'
                continue
            sekelas = [i for i, n in enumerate(semua_nama)
                       if any(n in s.anggota and x == k for s, x in hasil.pilihan.items())]
            wajah = "".join(gambar.kepala(i, {3: 22, 4: 17}.get(len(sekelas), 26)) for i in sekelas)
            isi += (f'<div class="sk-sel isi" style="background:{warna[k.slot]}"><b>{escape(k.matkul)} '
                    f'{escape(k.tipe)}</b><div class="sk-wajah">{wajah}</div></div>')
    html('<div class="sk-gulir"><div class="sk-minggu" style="min-width:560px;'
         f'grid-template-columns:96px repeat(5,minmax(0,1fr))">{isi}</div></div>')


def kalimat_alasan(langkah):
    k = langkah["dipilih"]
    tolak = [f"{x.tipe} {a}" for x, a in langkah["cek"] if a]
    lain = [x.tipe for x, a in langkah["cek"] if a is None and x != k]
    teks = ("; ".join(tolak) + ". ") if tolak else ""
    if lain:
        return teks + f"Kelas {', '.join(lain)} juga bisa, tapi {k.tipe} lebih cocok."
    return teks + "Cuma ini yang tersisa."


def alasan_orang(nama, hasil):
    warna = peta_warna(hasil.langkah)
    isi = ""
    for l in hasil.langkah:
        k = l["dipilih"]
        if k and nama in l["simpul"].anggota:
            isi += (f'<div class="sk-alasan"><span class="sk-label" style="background:{warna[k.slot]}">'
                    f"{escape(k.matkul)} {escape(k.tipe)}</span><span><b>{k.hari} sesi {k.sesi}.</b> "
                    f"{escape(kalimat_alasan(l))}</span></div>")
    html(isi)


def graf(hasil, sampai, semua_nama, peserta, mode):
    """Graf konflik setelah `sampai` langkah. Simpul yang sedang diproses melompat."""
    warna = peta_warna(hasil.langkah)
    jalan = hasil.langkah[:sampai]
    simpul = buat_simpul(peserta, mode)
    for l in jalan:
        if l["dipecah"]:
            i = simpul.index(l["simpul"])
            simpul[i:i + 1] = [type(l["simpul"])(l["simpul"].matkul, (n,)) for n in l["simpul"].anggota]
    if mode == "terpisah":
        simpul.sort(key=lambda s: semua_nama.index(s.anggota[0]))
    n = len(simpul)
    w, h = 138, 64
    rx, ry = max(270, n * 27), max(165, n * 19)
    W, T = 2 * rx + w + 20, 2 * ry + h + 60
    pos = {s: (W / 2 + rx * math.sin(2 * math.pi * i / n) * (n > 1),
               T / 2 + 14 - ry * math.cos(2 * math.pi * i / n) * (n > 1)) for i, s in enumerate(simpul)}
    kini = jalan[-1]["simpul"] if jalan else None
    pilih = {l["simpul"]: l["dipilih"] for l in jalan}
    isi = ""
    for i, a in enumerate(simpul):
        for b in simpul[i + 1:]:
            if bertetangga(a, b):
                (x1, y1), (x2, y2) = pos[a], pos[b]
                aktif = kini in (a, b)
                isi += (f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="'
                        f'{TINTA if aktif else "#B4C1D8"}" stroke-width="{5 if aktif else 3}"/>')
    for s in sorted(simpul, key=lambda s: s == kini):
        x, y = pos[s]
        k = pilih.get(s)
        buntu = s == kini and k is None
        isian = warna[k.slot] if k else "#FFFFFF"
        waktu = f"{k.tipe}, {k.hari} {k.sesi}" if k else "buntu" if buntu else "belum"
        muka = "".join(gambar.kepala_svg(semua_nama.index(o), x - 16 * len(s.anggota) + 32 * j + 2, y - h / 2 - 17, 2.4)
                       for j, o in enumerate(s.anggota))
        isi += (f'<g class="{"sk-lompat" if s == kini else ""}">{muka}'
                f'<rect x="{x - w / 2:.0f}" y="{y - h / 2:.0f}" width="{w}" height="{h}" rx="16" fill="{isian}" '
                f'stroke="{"#D23F2C" if buntu else TINTA}" stroke-width="{6 if s == kini else 3}"/>'
                f'<text x="{x:.0f}" y="{y + 1:.0f}" text-anchor="middle" font-family="Jersey,sans-serif" '
                f'font-size="30" fill="{TINTA}">{escape(s.matkul)}</text>'
                f'<text x="{x:.0f}" y="{y + 21:.0f}" text-anchor="middle" font-family="Jakarta,sans-serif" '
                f'font-size="15" font-weight="600" fill="{TINTA}">{escape(waktu)}</text></g>')
    gambar_graf = gambar.jadi_img(W, T, isi, "width:100%;min-width:540px;max-height:640px",
                                  f"Graf konflik dengan {n} simpul", kotak=False)
    html(f'<div class="sk-gulir">{gambar_graf}</div>')


def pilihan_kelas(langkah, warna):
    isi = ""
    for k, a in langkah["cek"]:
        if k == langkah["dipilih"]:
            jenis, ket, gaya = "pilih", "dipilih", f"background:{warna[k.slot]}"
        else:
            jenis, ket, gaya = ("tolak", a, "") if a else ("bisa", "bisa, tapi kalah cocok", "")
        isi += (f'<div class="sk-tiket {jenis}" style="{gaya}"><b>Kelas {escape(k.tipe)}, {k.hari} {k.sesi}</b>'
                f"<span>{escape(ket)}</span></div>")
    html(f'<div style="display:grid;gap:8px">{isi}</div>')


def batang(daftar, total):
    isi = ""
    for label, nilai, w in daftar:
        isi += (f'<div style="display:flex;justify-content:space-between;gap:16px;margin:12px 0 5px"><b>{escape(label)}</b>'
                f'<span class="sk-px" style="font-size:1.5rem;white-space:nowrap">{nilai} dari {total}</span></div>'
                f'<div class="sk-batang"><i style="width:{nilai / max(total, 1) * 100:.1f}%;background:{w}"></i></div>')
    html(isi)
