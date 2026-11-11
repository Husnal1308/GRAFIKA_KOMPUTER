import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from matplotlib.patches import Polygon

# Folder aset_svg berada di samping file ini
ASET_DIR = Path(__file__).resolve().parent / "Assets"


# ----------------------------------------------------------------------------
# 1. Matriks transformasi 2D (koordinat homogen 3x3) - sama dengan slide 10
# ----------------------------------------------------------------------------
def translasi(dx, dy):
    return np.array([[1, 0, dx],
                     [0, 1, dy],
                     [0, 0, 1]], dtype=float)


def rotasi(theta):
    """theta dalam RADIAN, positif = berlawanan arah jarum jam."""
    c, s = np.cos(theta), np.sin(theta)
    return np.array([[c, -s, 0],
                     [s,  c, 0],
                     [0,  0, 1]], dtype=float)


def skala(sx, sy=None):
    sy = sx if sy is None else sy
    return np.array([[sx, 0, 0],
                     [0, sy, 0],
                     [0,  0, 1]], dtype=float)


# ----------------------------------------------------------------------------
# 2. Pembaca bentuk SVG -> daftar poligon (koordinat SVG, sumbu y ke BAWAH)
# ----------------------------------------------------------------------------
_TOKEN = re.compile(r"[MLHVCQZ]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_PERINTAH = set("MLHVCQZ")


def _kurva(p0, kontrol, langkah=14):
    """Ambil sampel kurva Bezier (kuadratik atau kubik)."""
    t = np.linspace(0, 1, langkah + 1)[1:, None]
    pts = [np.array(p0)] + [np.array(k) for k in kontrol]
    if len(pts) == 3:    # kuadratik
        return (1 - t) ** 2 * pts[0] + 2 * (1 - t) * t * pts[1] + t ** 2 * pts[2]
    return ((1 - t) ** 3 * pts[0] + 3 * (1 - t) ** 2 * t * pts[1]
            + 3 * (1 - t) * t ** 2 * pts[2] + t ** 3 * pts[3])


def _baca_path(d):
    tok = _TOKEN.findall(d)
    i, cmd = 0, None
    pos = np.zeros(2)
    awal = np.zeros(2)
    sub, hasil = [], []

    def angka(k):
        nonlocal i
        v = [float(t) for t in tok[i:i + k]]
        i += k
        return v

    while i < len(tok):
        if tok[i] in _PERINTAH:
            cmd = tok[i]
            i += 1
            if cmd == "Z":
                if sub:
                    hasil.append(np.array(sub))
                sub, pos = [], awal.copy()
                continue
        if cmd == "M":
            if sub:
                hasil.append(np.array(sub))
            pos = np.array(angka(2))
            awal, sub = pos.copy(), [tuple(pos)]
            cmd = "L"                      # pasangan berikutnya dianggap garis
        elif cmd == "L":
            pos = np.array(angka(2)); sub.append(tuple(pos))
        elif cmd == "H":
            pos = np.array([angka(1)[0], pos[1]]); sub.append(tuple(pos))
        elif cmd == "V":
            pos = np.array([pos[0], angka(1)[0]]); sub.append(tuple(pos))
        elif cmd == "Q":
            v = angka(4)
            sub += [tuple(p) for p in _kurva(pos, [v[0:2], v[2:4]])]
            pos = np.array(v[2:4])
        elif cmd == "C":
            v = angka(6)
            sub += [tuple(p) for p in _kurva(pos, [v[0:2], v[2:4], v[4:6]])]
            pos = np.array(v[4:6])
        else:
            raise ValueError(f"Perintah path tidak didukung: {cmd!r} (pakai M L H V C Q Z huruf besar)")
    if sub:
        hasil.append(np.array(sub))
    return hasil


def _baca_bentuk(akar):
    """Kembalikan daftar dict(verts, warna, alpha) dalam urutan gambar (belakang -> depan)."""
    daftar = []
    for el in akar.iter():
        tag = el.tag.split("}")[-1]
        fill = el.get("fill", "#000000")
        if fill == "none" or tag not in ("circle", "ellipse", "rect", "polygon", "path"):
            continue
        alpha = float(el.get("opacity", 1)) * float(el.get("fill-opacity", 1))
        f = lambda k, d=0.0: float(el.get(k, d))

        if tag in ("circle", "ellipse"):
            rx = f("r") if tag == "circle" else f("rx")
            ry = f("r") if tag == "circle" else f("ry")
            a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
            daftar_verts = [np.column_stack([f("cx") + rx * np.cos(a), f("cy") + ry * np.sin(a)])]
        elif tag == "rect":
            x, y, w, h = f("x"), f("y"), f("width"), f("height")
            daftar_verts = [np.array([[x, y], [x + w, y], [x + w, y + h], [x, y + h]])]
        elif tag == "polygon":
            v = [float(t) for t in re.findall(r"[-+]?\d*\.?\d+", el.get("points"))]
            daftar_verts = [np.array(v).reshape(-1, 2)]
        else:  # path
            daftar_verts = _baca_path(el.get("d"))

        for V in daftar_verts:
            daftar.append({"verts": V, "warna": fill, "alpha": alpha})
    return daftar


# ----------------------------------------------------------------------------
# 3. Kelas objek SVG yang bisa ditransformasi
# ----------------------------------------------------------------------------
class SVGObjek:
    def __init__(self, ax, file_svg, lebar=1.0, zorder=2, alpha=1.0):
        p = Path(file_svg)
        if not p.exists():
            p = ASET_DIR / file_svg
        if not p.exists():
            raise FileNotFoundError(f"File SVG tidak ditemukan: {file_svg}\n(dicari di {ASET_DIR})")

        akar = ET.parse(p).getroot()
        vx, vy, vw, vh = [float(v) for v in akar.get("viewBox").replace(",", " ").split()]
        self.cx, self.cy = vx + vw / 2, vy + vh / 2      # pusat kanvas SVG
        self.k = lebar / vw                              # faktor skala SVG -> dunia
        self.lebar, self.tinggi = lebar, vh * self.k

        self.dasar, self.patches = [], []
        for b in _baca_bentuk(akar):
            V = self._ke_lokal(b["verts"])
            self.dasar.append(V)
            patch = Polygon(V, closed=True, facecolor=b["warna"], edgecolor="none",
                            linewidth=0, alpha=b["alpha"] * alpha, zorder=zorder)
            ax.add_patch(patch)
            self.patches.append(patch)

    # -- konversi koordinat SVG (y ke bawah) -> koordinat lokal (y ke atas, pusat di 0,0)
    def _ke_lokal(self, V):
        V = np.asarray(V, dtype=float)
        return np.column_stack([(V[:, 0] - self.cx) * self.k, -(V[:, 1] - self.cy) * self.k])

    def titik(self, x_svg, y_svg):
        """Koordinat lokal (satuan dunia) dari sebuah titik pada kanvas SVG."""
        return (x_svg - self.cx) * self.k, -(y_svg - self.cy) * self.k

    @property
    def artists(self):
        return self.patches

    # -- cara 1: pakai matriks 3x3 (koordinat homogen)
    def pasang(self, M):
        """Terapkan matriks 3x3 ke semua titik objek (dihitung dari bentuk awal)."""
        for patch, V in zip(self.patches, self.dasar):
            Vh = np.hstack([V, np.ones((len(V), 1))])          # (x, y, 1)
            patch.set_xy((M @ Vh.T).T[:, :2])
        return self.patches

    # -- cara 2: pakai fungsi buatan sendiri, mis. transform(P, s, theta, dx, dy)
    def terapkan(self, fungsi):
        """Terapkan fungsi(P) -> P' dengan P berupa array N x 2 (dari bentuk awal)."""
        for patch, V in zip(self.patches, self.dasar):
            patch.set_xy(fungsi(V.copy()))
        return self.patches

    def tampil(self, terlihat=True):
        for patch in self.patches:
            patch.set_visible(terlihat)
