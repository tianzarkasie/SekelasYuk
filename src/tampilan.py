"""Potongan tampilan (HTML) yang dipakai di semua halaman."""
import math
from html import escape

import streamlit as st

from src import gambar
from src.logic import HARI, SESI, bertetangga, buat_simpul
from src.susun import SEMUA_SLOT, alasan_sisi

TINTA = gambar.TINTA
# Satu warna untuk tiap slot: warnanya menandai hari, makin tua makin sore.
_HARI = {"Senin": ["#FFF0A6", "#FFDF66", "#FBC82F", "#E8AE12"],
         "Selasa": ["#FFD6C2", "#FFB594", "#FF9468", "#F07A4A"],
         "Rabu": ["#CFEAFC", "#A3D8FA", "#74C3F5", "#4FABE6"],
         "Kamis": ["#CFF3D6", "#A2E5AF", "#78D48B", "#52BE6C"],
         "Jumat": ["#E6DBFC", "#CFBBF8", "#B79BF2", "#A183E8"]}
WARNA_SLOT = {(h, s): _HARI[h][s - 1] for h, s in SEMUA_SLOT}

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
.sk-gulir{padding-bottom:10px}
.sk-tepi{position:sticky;left:0;z-index:1;background:#fff;display:flex;flex-direction:column;justify-content:center;line-height:1.3}
.sk-tepi br{display:none}
.sk-ruas{border-radius:14px;min-height:96px;background:#EEF4FB}
.sk-kuliah{box-sizing:border-box;min-height:96px;border:3px solid #1D2244;border-radius:14px;box-shadow:inset 0 -4px 0 rgba(29,34,68,.16);padding:9px 12px 12px;line-height:1.3}
.sk-kuliah span{display:block;font-size:.88rem}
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
.stApp [data-testid="stMultiSelect"] div{max-height:none !important}
@media(min-width:641px){
.stApp [data-testid="stColumn"]:has(.st-key-gulung_isian){position:sticky;top:4.5rem;align-self:flex-start}
.st-key-gulung_isian{max-height:calc(100vh - 6rem);overflow-y:auto;padding-right:10px;scrollbar-width:thin;scrollbar-color:#1D2244 #D5E3F2}
.st-key-gulung_isian>*{flex-shrink:0}}
.sk-kisi{display:grid;gap:6px;text-align:center}
.sk-kisi div{border-radius:9px;min-height:38px;display:flex;align-items:center;justify-content:center;font-size:.84rem;line-height:1.1}
.sk-sel small{display:block;font-size:.78rem;line-height:1.25;margin-top:3px;overflow-wrap:anywhere}
.sk-legenda{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.9rem}
.sk-legenda i{display:inline-block;width:16px;height:16px;border:2px solid #1D2244;border-radius:5px;margin-right:6px;vertical-align:-3px}
</style>"""


def html(isi):
    st.html(isi)


def slot_pendek(slot):
    return f"{slot[0][:3]} {slot[1]}"


def legenda():
    html('<div class="sk-legenda">' + "".join(
        f'<span><i style="background:{w[2]}"></i>{h}</span>' for h, w in _HARI.items())
        + "<span>Makin tua warnanya, makin sore sesinya.</span></div>")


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


def papan(kelas, hasil):
    """Tabel matkul x kelas. Tiket berwarna adalah kelas yang dipilih."""
    tipe = sorted({k.tipe for k in kelas})
    isi = "<div></div>" + "".join(f'<div class="sk-px" style="font-size:1.5rem">Kelas {escape(t)}</div>' for t in tipe)
    for l in hasil.langkah:
        cek = dict(l["cek"])
        contoh = next(iter(cek))
        isi += (f'<div style="align-self:center;line-height:1.2"><b>{escape(contoh.matkul)}</b><br>'
                f'<span style="font-size:.88rem">{escape(", ".join(l["simpul"].anggota))}</span></div>')
        for t in tipe:
            k = next((k for k in cek if k.tipe == t), None)
            if k is None:
                isi += '<div class="sk-tiket tolak"><span>tidak dibuka</span></div>'
            elif k == l["dipilih"]:
                isi += (f'<div class="sk-tiket pilih" style="background:{WARNA_SLOT[k.slot]}">'
                        f"<b>{k.hari} {k.sesi}</b><span>dipilih</span></div>")
            else:
                isi += (f'<div class="sk-tiket {"tolak" if cek[k] else "bisa"}"><b>{k.hari} {k.sesi}</b>'
                        f"<span>{escape(cek[k] or '')}</span></div>")
    html(f'<div class="sk-gulir"><div class="sk-papan" style="min-width:{200 + 160 * len(tipe)}px;'
         f'grid-template-columns:190px repeat({len(tipe)},minmax(0,1fr))">{isi}</div></div>')


def minggu(isi_slot):
    """Jadwal seminggu. isi_slot: {(hari, sesi): (judul, html tambahan)}"""
    isi = "<div></div>" + "".join(f'<div class="sk-px" style="font-size:1.4rem">{h}</div>' for h in HARI)
    for sesi, jam in SESI.items():
        isi += (f'<div style="align-self:center;line-height:1.3"><b>Sesi {sesi}</b><br>'
                f'<span style="font-size:.86rem">{jam.replace("-", "–")}</span></div>')
        for h in HARI:
            if (h, sesi) in isi_slot:
                judul, tambahan = isi_slot[(h, sesi)]
                isi += (f'<div class="sk-sel isi" style="background:{WARNA_SLOT[(h, sesi)]}">'
                        f"<b>{escape(judul)}</b>{tambahan}</div>")
            else:
                isi += '<div class="sk-sel"></div>'
    html('<div class="sk-gulir"><div class="sk-minggu" style="min-width:580px;'
         f'grid-template-columns:96px repeat(5,minmax(0,1fr))">{isi}</div></div>')


def jadwal_hari(hasil, hari, ruang, semester, tipe):
    """Jadwal satu hari: baris adalah sesi, kolom adalah ruang. Bisa digeser ke samping."""
    isi = '<div class="sk-tepi"></div>' + "".join(
        f'<div class="sk-px" style="font-size:1.5rem">Ruang {r}</div>' for r in range(1, ruang + 1))
    for sesi, jam in SESI.items():
        isi += (f'<div class="sk-tepi"><b>Sesi {sesi}</b><br>'
                f'<span style="font-size:.86rem">{jam.replace("-", "–")}</span></div>')
        di_ruang = {hasil.ruang[a]: a for a, s in hasil.pilihan.items()
                    if s == (hari, sesi) and a.semester in semester and a.kelas in tipe}
        for r in range(1, ruang + 1):
            a = di_ruang.get(r)
            isi += '<div class="sk-ruas"></div>' if a is None else (
                f'<div class="sk-kuliah" style="background:{WARNA_SLOT[(hari, sesi)]}"><b>{escape(a.matkul)}</b>'
                f"<span>Semester {a.semester}, kelas {escape(a.kelas)}</span><span>{escape(a.dosen)}</span></div>")
    html(f'<div class="sk-gulir" tabindex="0"><div class="sk-papan" style="min-width:{104 + 214 * ruang}px;'
         f'grid-template-columns:104px repeat({ruang},minmax(0,1fr))">{isi}</div></div>')


def jadwal_dosen(hasil, dosen):
    minggu({s: (f"{a.kode} {a.kelas}", f"<small>Semester {a.semester}<br>Ruang {hasil.ruang[a]}</small>")
            for a, s in hasil.pilihan.items() if a.dosen == dosen})


def jadwal(nama, semua_nama, hasil):
    """Jadwal satu mahasiswa, dengan wajah teman yang sekelas."""
    isi = {}
    for s, k in hasil.pilihan.items():
        if nama not in s.anggota:
            continue
        sekelas = [i for i, n in enumerate(semua_nama)
                   if any(n in x.anggota and y == k for x, y in hasil.pilihan.items())]
        wajah = "".join(gambar.kepala(i, {3: 22, 4: 17}.get(len(sekelas), 26)) for i in sekelas)
        isi[k.slot] = (f"{k.kode} {k.tipe}", f'<div class="sk-wajah">{wajah}</div>')
    minggu(isi)


def kalimat_alasan(langkah):
    k = langkah["dipilih"]
    tolak = [f"{x.tipe} {a}" for x, a in langkah["cek"] if a]
    lain = [x.tipe for x, a in langkah["cek"] if a is None and x != k]
    teks = ("; ".join(tolak) + ". ") if tolak else ""
    if lain:
        return teks + f"Kelas {', '.join(lain)} juga bisa, tapi {k.tipe} lebih cocok."
    return teks + "Cuma ini yang tersisa."


def alasan_orang(nama, hasil):
    isi = ""
    for l in hasil.langkah:
        k = l["dipilih"]
        if k and nama in l["simpul"].anggota and hasil.pilihan.get(l["simpul"]) == k:
            isi += (f'<div class="sk-alasan"><span class="sk-label" style="background:{WARNA_SLOT[k.slot]}">'
                    f"{escape(k.kode)} {escape(k.tipe)}</span><span><b>{escape(k.matkul)}, {k.hari} sesi {k.sesi}.</b> "
                    f"{escape(k.dosen)}{f', ruang {k.ruang}' if k.ruang else ''}. "
                    f"{escape(kalimat_alasan(l))}</span></div>")
    html(isi)


def graf(hasil, sampai, semua_nama, peserta, mode, kode):
    """Graf konflik setelah `sampai` langkah. Simpul yang sedang diproses melompat."""
    jalan = hasil.langkah[:sampai]
    simpul = buat_simpul(peserta, mode)
    for l in jalan:
        if l["dipecah"]:
            i = simpul.index(l["dipecah"])
            simpul[i:i + 1] = [type(l["dipecah"])(l["dipecah"].matkul, (n,)) for n in l["dipecah"].anggota]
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
        isian = WARNA_SLOT[k.slot] if k else "#FFFFFF"
        waktu = f"{k.tipe}, {k.hari} {k.sesi}" if k else "buntu" if buntu else "belum"
        muka = "".join(gambar.kepala_svg(semua_nama.index(o), x - 16 * len(s.anggota) + 32 * j + 2, y - h / 2 - 17, 2.4)
                       for j, o in enumerate(s.anggota))
        isi += (f'<g class="{"sk-lompat" if s == kini else ""}">{muka}'
                f'<rect x="{x - w / 2:.0f}" y="{y - h / 2:.0f}" width="{w}" height="{h}" rx="16" fill="{isian}" '
                f'stroke="{"#D23F2C" if buntu else TINTA}" stroke-width="{6 if s == kini else 3}"/>'
                f'<text x="{x:.0f}" y="{y + 1:.0f}" text-anchor="middle" font-family="Jersey,sans-serif" '
                f'font-size="30" fill="{TINTA}">{escape(kode[s.matkul])}</text>'
                f'<text x="{x:.0f}" y="{y + 21:.0f}" text-anchor="middle" font-family="Jakarta,sans-serif" '
                f'font-size="15" font-weight="600" fill="{TINTA}">{escape(waktu)}</text></g>')
    gambar_graf = gambar.jadi_img(W, T, isi, "width:100%;min-width:540px;max-height:640px",
                                  f"Graf konflik dengan {n} simpul", kotak=False)
    html(f'<div class="sk-gulir">{gambar_graf}</div>')


def graf_susun(daftar, hasil, sampai):
    """Graf semua kelas. Satu kotak besar adalah satu paket, garis putus-putus adalah dosen yang sama."""
    jalan = hasil.langkah[:sampai]
    dapat = {l["simpul"]: l["dipilih"] for l in jalan}
    kini = jalan[-1]["simpul"] if jalan else None
    semester, tipe = sorted({a.semester for a in daftar}), sorted({a.kelas for a in daftar})
    terbanyak = max(sum(a.paket == p for a in daftar) for p in {a.paket for a in daftar})
    rx, ry = max(84, terbanyak * 15), max(62, terbanyak * 12)
    w, h = 76, 42
    LK, TK = 2 * rx + w + 44, 2 * ry + h + 66
    pos, isi = {}, ""
    for baris, smt in enumerate(semester):
        for kolom, t in enumerate(tipe):
            anggota = [a for a in daftar if a.paket == (smt, t)]
            if not anggota:
                continue
            x0, y0 = kolom * LK + 10, baris * TK + 10
            isi += (f'<rect x="{x0}" y="{y0}" width="{LK - 16}" height="{TK - 16}" rx="20" fill="#F3F8FD"/>'
                    f'<text x="{x0 + 16}" y="{y0 + 27}" font-family="Jersey,sans-serif" font-size="25" '
                    f'fill="{TINTA}">Semester {smt}, kelas {escape(t)}</text>')
            for i, a in enumerate(anggota):
                sudut, n = 2 * math.pi * i / len(anggota), len(anggota)
                pos[a] = (x0 + (LK - 16) / 2 + rx * math.sin(sudut) * (n > 1),
                          y0 + (TK + 18) / 2 - ry * math.cos(sudut) * (n > 1))
    biasa, aktif = "", ""
    for i, a in enumerate(daftar):
        for b in daftar[i + 1:]:
            sebab = alasan_sisi(a, b)
            if not sebab:
                continue
            (x1, y1), (x2, y2) = pos[a], pos[b]
            putus = ' stroke-dasharray="9 7"' if sebab == "dosen" else ""
            garis = f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}"{putus}'
            if kini in (a, b):
                aktif += garis + f' stroke="{"#D23F2C" if sebab == "dosen" else TINTA}" stroke-width="5"/>'
            else:
                biasa += garis + ' stroke="#BECBE0" stroke-width="2"/>'
    isi += biasa + aktif
    for a in sorted(daftar, key=lambda a: a == kini):
        x, y = pos[a]
        s = dapat.get(a)
        waktu = slot_pendek(s) if s else "gagal" if a in dapat else ""
        isi += (f'<g class="{"sk-lompat" if a == kini else ""}"><rect x="{x - w / 2:.0f}" y="{y - h / 2:.0f}" '
                f'width="{w}" height="{h}" rx="12" fill="{WARNA_SLOT[s] if s else "#FFFFFF"}" '
                f'stroke="{TINTA}" stroke-width="{6 if a == kini else 2.5}"/>'
                f'<text x="{x:.0f}" y="{y + (0 if waktu else 7):.0f}" text-anchor="middle" '
                f'font-family="Jersey,sans-serif" font-size="23" fill="{TINTA}">{escape(a.kode)}</text>'
                f'<text x="{x:.0f}" y="{y + 15:.0f}" text-anchor="middle" font-family="Jakarta,sans-serif" '
                f'font-size="13" font-weight="600" fill="{TINTA}">{waktu}</text></g>')
    W, T = len(tipe) * LK + 10, len(semester) * TK + 10
    html('<div class="sk-gulir">' + gambar.jadi_img(
        W, T, isi, "width:100%;min-width:760px", f"Graf konflik dengan {len(daftar)} kelas", kotak=False) + "</div>")


def kisi_slot(langkah):
    """Kisi kecil hari x sesi yang menunjukkan slot mana yang ditolak dan sebabnya."""
    isi = "<div></div>" + "".join(f"<div><b>{h[:3]}</b></div>" for h in HARI)
    for s in SESI:
        isi += f"<div><b>Sesi {s}</b></div>"
        for h in HARI:
            sebab = langkah["cek"].get((h, s), "libur")
            if langkah["dipilih"] == (h, s):
                isi += f'<div style="background:{WARNA_SLOT[(h, s)]};border:3px solid {TINTA}"><b>dipilih</b></div>'
            elif sebab:
                isi += f'<div style="background:#E3E6EE;color:#4C5575">{sebab}</div>'
            else:
                isi += '<div style="background:#EAF3FC">bisa</div>'
    html(f'<div class="sk-kisi" style="grid-template-columns:58px repeat(5,minmax(0,1fr))">{isi}</div>')


def pilihan_kelas(langkah):
    isi = ""
    for k, a in langkah["cek"]:
        if k == langkah["dipilih"]:
            jenis, ket, gaya = "pilih", "dipilih", f"background:{WARNA_SLOT[k.slot]}"
        else:
            jenis, ket, gaya = ("tolak", a, "") if a else ("bisa", "bisa, tapi kalah cocok", "")
        isi += (f'<div class="sk-tiket {jenis}" style="{gaya}"><b>Kelas {escape(k.tipe)}, {k.hari} {k.sesi}</b>'
                f"<span>{escape(ket)}</span></div>")
    html(f'<div style="display:grid;gap:8px">{isi}</div>')


def batang(daftar, total, tulis):
    isi = ""
    for label, nilai, w in daftar:
        isi += (f'<div style="display:flex;justify-content:space-between;gap:16px;margin:12px 0 5px"><b>{escape(label)}</b>'
                f'<span class="sk-px" style="font-size:1.5rem;white-space:nowrap">{escape(tulis(nilai))}</span></div>'
                f'<div class="sk-batang"><i style="width:{nilai / max(total, 1) * 100:.1f}%;background:{w}"></i></div>')
    html(isi)
