"""Gambar pixel: orang, kereta, dan pemandangan. Semuanya dibuat sendiri sebagai SVG.

Streamlit menyaring tag <svg>, jadi gambar dikirim sebagai <img> dengan data URI.
Karena itu animasi dan font harus ikut disimpan di dalam SVG-nya.
"""
import base64
import math
import random
from functools import lru_cache
from pathlib import Path

TINTA = "#1D2244"
LANGIT = "#8CCBF5"

PENDEK = """
...HHHHHH...
..HHHHHHHH..
..HHHHHHHH..
..HSSSSSSH..
..SSESSESS..
..SSESSESS..
..SSSSSSSS..
..SSSMMSSS..
...SSSSSS...
..TTTTTTTT..
.TTTTTTTTTT.
.TTTTYYTTTT.
.SSTTTTTTSS.
...TTTTTT...
...PPPPPP...
...PP..PP...
...PP..PP...
...WW..WW..."""
JILBAB = """
...HHHHHH...
..HHHHHHHH..
.HHHHHHHHHH.
.HHSSSSSSHH.
.HHSESSESHH.
.HHSESSESHH.
.HHSSSSSSHH.
.HHHSMMSHHH.
..HHHHHHHH..
..HHHHHHHH..
.TTHHHHHHTT.
.TTTHHHHTTT.
.SSTTTTTTSS.
...TTTTTT...
..PPPPPPPP..
..PPPPPPPP..
..PPPPPPPP..
...WW..WW..."""
PANJANG = """
...HHHHHH...
..HHHHHHHH..
.HHHHHHHHHH.
.HHHSSSSHHH.
.HHSESSESHH.
.HHSESSESHH.
.HHSSSSSSHH.
.HHSSMMSSHH.
.HH.SSSS.HH.
.HHTTTTTTHH.
.TTTTTTTTTT.
.TTTTTTTTTT.
.SSTTTTTTSS.
...TTTTTT...
...PPPPPP...
...PP..PP...
...PP..PP...
...WW..WW..."""
KONDEKTUR = """
...HHHHHH...
..HHHYYHHH..
..HHHHHHHH..
.EEEEEEEEEE.
..SSESSESS..
..SSESSESS..
..SSSSSSSS..
..SEEEEEES..
...SSMMSS...
..TTTYYTTT..
.TTTTYYTTTT.
.TTTTYYTTTT.
.WWTTYYTTWW.
...TTTTTT...
...PPPPPP...
...PP..PP...
...PP..PP...
...EE..EE..."""

# Penampilan untuk anggota ke-1 sampai ke-4.
ORANG = [
    (JILBAB, dict(H="#F2A33A", S="#E3AC7E", T="#2F9E8F", P="#3A3F7A")),
    (PENDEK, dict(H="#2E2A3F", S="#C98A5E", T="#E8503A", P="#34508F", Y="#FFD447")),
    (PANJANG, dict(H="#5B3424", S="#F0C29A", T="#F7D54A", P="#8B4FA8")),
    (PENDEK, dict(H="#8A4B2A", S="#EBB98C", T="#7A5BD0", P="#2F6B57", Y="#FFFFFF")),
]
PETUGAS = (KONDEKTUR, dict(H="#22376B", S="#D79B6C", T="#2C4A8C", P="#22376B", Y="#FFD447"))


def _kotak(x, y, w, h, warna):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{warna}"/>'


def _sprite(orang, x=0, y=0, baris=18, garis=True):
    """Gambar sprite 12x18. baris=8 hanya menggambar kepala."""
    peta, warna = orang
    warna = {"E": TINTA, "M": "#B4493C", "W": "#FFFFFF", **warna}
    peta = peta.strip("\n").split("\n")[:baris]
    isi = {(i, j): warna[c] for j, b in enumerate(peta) for i, c in enumerate(b) if c != "."}
    if garis:
        for i, j in list(isi):
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                isi.setdefault((i + a, j + b), TINTA)
    hasil = []
    for j in sorted({b for _, b in isi}):
        kolom = sorted(i for i, b in isi if b == j)
        awal = sebelum = kolom[0]
        for i in kolom[1:] + [None]:
            if i is None or i != sebelum + 1 or isi[(i, j)] != isi[(awal, j)]:
                hasil.append(_kotak(x + awal, y + j, sebelum - awal + 1, 1, isi[(awal, j)]))
                awal = i
            sebelum = i
    return "".join(hasil)


ANIMASI = """
.sk-awan{animation:awan 26s ease-in-out infinite alternate}
.sk-kereta{animation:goyang .5s steps(2,jump-none) infinite alternate}
.sk-asap{animation:asap 2.7s linear infinite;transform-origin:20px 22px}
.sk-lompat{animation:lompat .5s ease-out}
@keyframes awan{from{transform:translateX(-8px)}to{transform:translateX(16px)}}
@keyframes goyang{from{transform:translateY(0)}to{transform:translateY(.7px)}}
@keyframes asap{from{opacity:1;transform:translate(-4px,0)}to{opacity:0;transform:translate(14px,-18px) scale(1.5)}}
@keyframes lompat{0%{transform:translateY(0)}40%{transform:translateY(-14px)}100%{transform:translateY(0)}}
@media (prefers-reduced-motion:reduce){.sk-awan,.sk-kereta,.sk-asap,.sk-lompat{animation:none}}
"""


@lru_cache
def _font():
    isi = ""
    for nama, berkas in (("Jersey", "Jersey15.woff2"), ("Jakarta", "PlusJakartaSans.woff2")):
        data = base64.b64encode(Path("static", berkas).read_bytes()).decode()
        isi += (f"@font-face{{font-family:{nama};font-weight:200 800;"
                f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")
    return isi


def jadi_img(lebar, tinggi, isi, gaya="", label="", kotak=True):
    """Bungkus isi SVG menjadi tag <img>."""
    css = (ANIMASI if "sk-" in isi else "") + (_font() if "<text" in isi else "")
    tajam = ' shape-rendering="crispEdges"' if kotak else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{lebar * 5:.0f}" height="{tinggi * 5:.0f}" '
           f'viewBox="0 0 {lebar:.0f} {tinggi:.0f}"{tajam}><style>{css}</style>{isi}</svg>')
    data = base64.b64encode(svg.encode()).decode()
    return f'<img alt="{label}" src="data:image/svg+xml;base64,{data}" style="display:block;{gaya}">'


@lru_cache
def kepala(nomor, ukuran=30):
    isi = _sprite(ORANG[nomor % 4], 1, 1, baris=8)
    return jadi_img(14, 10, isi, f"width:{ukuran}px;height:{ukuran * 10 // 14}px;flex:none")


def kepala_svg(nomor, x, y, skala):
    """Kepala untuk ditempel di dalam SVG lain."""
    return (f'<g transform="translate({x} {y}) scale({skala})" shape-rendering="crispEdges">'
            f'{_sprite(ORANG[nomor % 4], 0, 0, baris=8)}</g>')


@lru_cache
def petugas(tinggi=92):
    return jadi_img(14, 20, _sprite(PETUGAS, 1, 1), f"height:{tinggi}px;width:{tinggi * 14 // 20}px;flex:none")


def _roda(x, y, r):
    d = 2 * r
    return (_kotak(x + 1, y, d - 2, d, TINTA) + _kotak(x, y + 1, d, d - 2, TINTA)
            + _kotak(x + r - 1, y + r - 1, 2, 2, "#FFD447"))


def _lokomotif(x, y, mini=False):
    k = lambda a, b, c, d, w: _kotak(x + a, y + b, c, d, w)
    if mini:
        return (k(4, 0, 4, 5, TINTA) + k(5, 1, 2, 4, "#FFD447") + k(13, 0, 8, 13, TINTA)
                + k(14, 1, 6, 11, "#E8503A") + k(15, 3, 4, 3, "#BFE9FF") + k(1, 4, 13, 9, TINTA)
                + k(2, 5, 11, 7, "#E8503A") + k(2, 9, 18, 1, "#FFD447") + k(0, 10, 2, 3, TINTA)
                + _roda(x + 3, y + 11, 2) + _roda(x + 9, y + 11, 2) + _roda(x + 15, y + 11, 2))
    return (
        k(9, 1, 8, 9, TINTA) + k(10, 4, 6, 6, "#3C4A86") + k(8, 1, 10, 3, TINTA) + k(9, 2, 8, 1, "#FFD447")
        + k(20, 5, 5, 4, TINTA) + k(21, 6, 3, 3, "#FFD447")
        + k(27, 0, 15, 24, TINTA) + k(26, 0, 17, 3, TINTA) + k(27, 1, 15, 1, "#FF8B5E")
        + k(28, 3, 13, 20, "#E8503A") + k(30, 5, 9, 8, TINTA) + k(31, 6, 7, 6, "#BFE9FF") + k(31, 6, 3, 2, "#FFFFFF")
        + k(5, 8, 23, 16, TINTA) + k(6, 9, 21, 14, "#E8503A") + k(6, 9, 21, 2, "#FF8B5E")
        + k(6, 18, 35, 2, "#FFD447") + k(13, 9, 1, 14, "#B93524") + k(20, 9, 1, 14, "#B93524")
        + k(3, 11, 3, 6, TINTA) + k(3, 12, 2, 4, "#FFF3B8")
        + k(1, 22, 5, 4, TINTA) + k(-1, 25, 6, 3, TINTA)
        + _roda(x + 6, y + 21, 4) + _roda(x + 16, y + 21, 4) + _roda(x + 29, y + 19, 5))


def _gerbong(x, y, tipe, penumpang):
    k = lambda a, b, c, d, w: _kotak(x + a, y + b, c, d, w)
    isi = (k(-3, 20, 4, 2, TINTA) + k(1, 0, 46, 26, TINTA) + k(0, 1, 48, 24, TINTA)
           + k(1, 1, 46, 24, "#FFF6E0") + k(2, -2, 44, 2, TINTA) + k(3, -1, 42, 1, "#9FB3C8")
           + k(1, 15, 46, 10, "#E8503A") + k(1, 14, 46, 1, "#FFD447") + k(1, 23, 46, 2, "#B93524"))
    for j in range(4):
        a = 3 + j * 11
        isi += k(a - 1, 2, 11, 11, TINTA) + k(a, 3, 9, 9, "#BFE9FF") + k(a, 3, 4, 1, "#FFFFFF")
        if j < len(penumpang):
            isi += (f'<svg x="{x + a}" y="{y + 3}" width="9" height="9" viewBox="1.5 -1 9 9">'
                    f'{_sprite(ORANG[penumpang[j] % 4], 0, 0, baris=8, garis=False)}</svg>')
    isi += (f'<text x="{x + 24}" y="{y + 22.4}" text-anchor="middle" font-family="Jersey, sans-serif" '
            f'font-size="10" fill="#FFFFFF">Kelas {tipe}</text>')
    return isi + "".join(_roda(x + a, y + 24, 3) for a in (5, 12, 30, 37))


def _awan(x, y, w):
    return (_kotak(x + 2, y, w - 6, 2, "#FFFFFF") + _kotak(x, y + 2, w, 3, "#FFFFFF")
            + _kotak(x + 5, y - 2, w // 3, 2, "#FFFFFF") + _kotak(x, y + 4, w, 1, "#CFE6FA"))


def _bukit(dasar, tinggi, panjang, geser, warna, tepi, W):
    isi = ""
    for x in range(0, W, 4):
        h = round((math.sin((x + geser) / panjang) + 1) * tinggi / 2) + 3
        isi += _kotak(x, dasar - h, 4, h, warna) + _kotak(x, dasar - h, 4, 1, tepi)
    return isi


def adegan(gerbong):
    """Kereta dengan satu gerbong per kelas. gerbong: {"A": [nomor orang, ...]}"""
    n = max(len(gerbong), 1)
    W, T, rel = 48 + 51 * n, 62, 55
    acak = random.Random(4)
    isi = _kotak(0, 0, W, T, LANGIT) + _kotak(0, 26, W, 30, "#A9DBF8")
    isi += f'<g class="sk-awan">{_awan(18, 9, 20)}{_awan(W // 2, 5, 24)}{_awan(W - 46, 12, 18)}</g>'
    isi += _bukit(50, 22, 31, 20, "#7FC7A0", "#9ADBB4", W) + _bukit(52, 12, 17, 60, "#5DB35A", "#8BD67A", W)
    isi += _kotak(0, 50, W, 4, "#5DB35A") + _kotak(0, rel - 1, W, 8, "#C98F54")
    for _ in range(W // 5):
        isi += _kotak(acak.randrange(W), acak.randrange(rel + 2, T), acak.choice([1, 2]), 1, "#A87042")
    isi += "".join(_kotak(x, rel, 4, 2, "#7A5236") for x in range(0, W, 7)) + _kotak(0, rel - 1, W, 1, "#4A5578")
    asap = "".join(f'<g class="sk-asap" style="animation-delay:{-i * .9:.1f}s">{_kotak(17, 20, 6, 4, "#FFFFFF")}'
                   f'{_kotak(18, 19, 4, 6, "#FFFFFF")}</g>' for i in range(3))
    kereta = _lokomotif(2, 26) + "".join(_gerbong(47 + i * 51, 24, t, p)
                                          for i, (t, p) in enumerate(gerbong.items()))
    isi += asap + f'<g class="sk-kereta">{kereta}</g>'
    return jadi_img(W, T, isi, "width:100%;height:auto", "Kereta pixel dengan gerbong kelas " + ", ".join(gerbong))
