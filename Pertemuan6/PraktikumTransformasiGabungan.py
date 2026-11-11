from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation

from SVGAssets import SVGObjek

# ---------------------------------------------------------------- PARAMETER AKHIR
S_AKHIR = 0.8                    # faktor skala  (slide: 0.8x)
THETA_AKHIR = np.deg2rad(30)     # sudut rotasi  (slide: 30 derajat)
T_AKHIR = (3.0, 1.0)             # translasi     (slide: T(3, 1))
FRAMES = 61                      # frame 0 ... 60  (F1 ... F60 pada slide)


# ---------------------------------------------------------------- FUNGSI TRANSFORMASI
def transform(P, s, theta, dx, dy):
    """P : array N x 2 berisi titik-titik (vertex). Mengembalikan P' = T . R . S . P"""
    S = np.array([[s, 0, 0], [0, s, 0], [0, 0, 1]])
    R = np.array([[np.cos(theta), -np.sin(theta), 0],
                  [np.sin(theta),  np.cos(theta), 0],
                  [0, 0, 1]])
    T = np.array([[1, 0, dx], [0, 1, dy], [0, 0, 1]])
    P_h = np.hstack([P, np.ones((P.shape[0], 1))])      # ubah ke koordinat homogen
    P_new = (T @ R @ S @ P_h.T).T                       # urutan: S dulu, lalu R, lalu T
    return P_new[:, :2]


# ---------------------------------------------------------------- KANVAS
fig, ax = plt.subplots(figsize=(8, 5.6))
ax.set_xlim(-3, 7)
ax.set_ylim(-2.5, 4.5)
ax.set_aspect('equal')
ax.grid(True, alpha=0.3)
ax.axhline(0, color='gray', lw=0.8)
ax.axvline(0, color='gray', lw=0.8)
ax.set_title("Praktikum 2: Transformasi Gabungan  P' = T . R . S . P")

# ---------------------------------------------------------------- OBJEK (dari SVG)
# Titik pusat rumah ada di (0,0) -> scaling & rotasi terjadi di tengah rumah.
rumah = SVGObjek(ax, "rumah.svg", lebar=2.4, zorder=3)
bayangan = SVGObjek(ax, "rumah.svg", lebar=2.4, zorder=1, alpha=0.18)   # posisi awal (pembanding)

teks = ax.text(-2.8, 4.0, "", fontsize=11, fontweight='bold', color='#1a237e')


# ---------------------------------------------------------------- ANIMASI
def update(frame):
    # progres tiap tahap bernilai 0..1 (np.clip menahan nilainya di 0 dan 1)
    p_skala = np.clip(frame / 20, 0, 1)            # tahap 1: frame 0-20
    p_rotasi = np.clip((frame - 20) / 20, 0, 1)    # tahap 2: frame 20-40
    p_geser = np.clip((frame - 40) / 20, 0, 1)     # tahap 3: frame 40-60

    s = 1 + (S_AKHIR - 1) * p_skala
    theta = THETA_AKHIR * p_rotasi
    dx, dy = T_AKHIR[0] * p_geser, T_AKHIR[1] * p_geser

    rumah.terapkan(lambda P: transform(P, s, theta, dx, dy))

    if frame <= 20:
        teks.set_text(f"Tahap 1: Scaling   (s = {s:.2f})")
    elif frame <= 40:
        teks.set_text(f"Tahap 2: Rotasi   (theta = {np.rad2deg(theta):.0f} derajat)")
    else:
        teks.set_text(f"Tahap 3: Translasi   (dx, dy) = ({dx:.1f}, {dy:.1f})")
    return rumah.artists + [teks]


ani = animation.FuncAnimation(fig, update, frames=FRAMES, interval=60)

# Untuk menyimpan hasil, hilangkan tanda # di bawah:
# ani.save("praktikum2.gif", writer="pillow", fps=15)

FOLDER_GAMBAR = Path(__file__).resolve().parent / "Gambar"
FOLDER_GAMBAR.mkdir(exist_ok=True)

print("Menyimpan GIF...")
ani.save(FOLDER_GAMBAR / "PraktikumTransformasiGabungan.gif",
         writer="pillow", fps=1000 / 50)
print("GIF tersimpan di:", FOLDER_GAMBAR)

plt.show()
