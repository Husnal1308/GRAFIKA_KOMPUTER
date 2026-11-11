from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation

from SVGAssets import SVGObjek, translasi, rotasi

# ---------------------------------------------------------------- PARAMETER
# Langkah 4 praktikum: ubah dua angka ini lalu amati perubahannya.
DX = 0.1        # kecepatan bola  : pergeseran sumbu x tiap frame  (x' = x + dx)
DTHETA = 5      # kecepatan roda  : pertambahan sudut tiap frame, dalam derajat
FRAMES = 100
INTERVAL = 30   # milidetik antar frame (30 ms ~ 33 FPS)

Y_BOLA = 3.0             # bola bergerak di baris atas
POS_RODA = (7.0, 0.8)    # roda berputar di tempat (baris bawah, tidak ditabrak bola)

# ---------------------------------------------------------------- KANVAS
fig, ax = plt.subplots(figsize=(8, 4))
ax.set_xlim(-1, 11)
ax.set_ylim(-1.5, 4.5)
ax.set_aspect('equal')
ax.axis('off')

# TUGAS: tambahkan judul pada animasi, contoh:
# ax.set_title("Translasi dan Rotasi", fontsize=14)

# ---------------------------------------------------------------- OBJEK (dari SVG)
bola = SVGObjek(ax, "bola_merah.svg", lebar=0.9, zorder=3)   # objek translasi
roda = SVGObjek(ax, "roda.svg", lebar=2.0, zorder=2)         # objek rotasi

ax.text(-0.8, 4.1, "Translasi: bola", fontsize=10, color='gray')
ax.text(POS_RODA[0], -1.2, "Rotasi: roda", fontsize=10, color='gray', ha='center')


# ---------------------------------------------------------------- ANIMASI
def update(frame):
    # --- Translasi bola:  x' = x + Tx,  y' = y + Ty
    x = frame * DX
    bola.pasang(translasi(x, Y_BOLA))

    # --- Rotasi roda: sudut dihitung langsung dari nomor frame (theta = frame * DTHETA)
    theta = np.deg2rad(frame * DTHETA)
    # rotasi dulu (di pusat roda), baru geser ke posisi roda  ->  T @ R
    roda.pasang(translasi(*POS_RODA) @ rotasi(theta))

    return bola.artists + roda.artists


ani = animation.FuncAnimation(fig, update, frames=FRAMES, interval=INTERVAL)

# Untuk menyimpan hasil (dikumpulkan sebagai tugas), hilangkan tanda # di bawah:
# ani.save("praktikum1.gif", writer="pillow", fps=30)

FOLDER_GAMBAR = Path(__file__).resolve().parent / "Gambar"
FOLDER_GAMBAR.mkdir(exist_ok=True)

print("Menyimpan GIF...")
ani.save(FOLDER_GAMBAR / "PraktikumTranslasi-Rotasi.gif",
         writer="pillow", fps=1000 / INTERVAL)
print("GIF tersimpan di:", FOLDER_GAMBAR)

plt.show()
