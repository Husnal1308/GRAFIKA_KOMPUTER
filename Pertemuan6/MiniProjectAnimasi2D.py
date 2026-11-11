from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Rectangle

from SVGAssets import SVGObjek, translasi, rotasi, skala

# ---------------------------------------------------------------- PARAMETER UMUM
FPS = 30
DURASI = 10                      # detik
N_FRAME = FPS * DURASI           # 300 frame  (syarat: >= 150)
SIMPAN = "gif"                    # None = hanya tampil | "gif" | "mp4" (mp4 butuh ffmpeg)

# ---------------------------------------------------------------- KANVAS (dunia 16 x 9)
fig = plt.figure(figsize=(9.6, 5.4))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 16)
ax.set_ylim(0, 9)
ax.set_aspect('equal')
ax.axis('off')

# ---------------------------------------------------------------- LATAR (tidak bergerak)
ax.add_patch(Rectangle((0, 0), 16, 9, color='#cfe9ff', zorder=0))        # langit
ax.add_patch(Rectangle((0, 0), 16, 3.0, color='#9ccc65', zorder=1))      # rumput
ax.add_patch(Rectangle((0, 0.25), 16, 1.5, color='#546e7a', zorder=1.5)) # jalan
for x in np.arange(0.3, 16, 2.0):                                        # marka jalan
    ax.add_patch(Rectangle((x, 0.98), 1.0, 0.07, color='white', zorder=1.6))

for x in (1.5, 4.2, 7.0):                                                # pohon
    pohon = SVGObjek(ax, "pohon.svg", lebar=1.1, zorder=2)
    px, py = pohon.titik(60, 196)                                        # titik pangkal batang
    pohon.pasang(translasi(x - px, 3.0 - py))

# ---------------------------------------------------------------- OBJEK BERGERAK
# --- Matahari: rotasi sinar + scaling berdenyut
matahari = SVGObjek(ax, "matahari.svg", lebar=1.7, zorder=3)
POS_MATAHARI = (14.6, 7.8)

# --- Awan: translasi (x0, y, lebar, kecepatan per frame)
daftar_awan = [(2.0, 7.7, 2.6, 0.020), (8.0, 6.6, 2.0, 0.014), (12.0, 8.2, 1.8, 0.017)]
awan = [SVGObjek(ax, "awan.svg", lebar=w, zorder=4) for (_, _, w, _) in daftar_awan]

# --- Kincir: menara diam, baling-baling berputar (rotasi)
POS_KINCIR_X, DASAR_KINCIR_Y = 12.3, 3.0
menara = SVGObjek(ax, "kincir_menara.svg", lebar=1.6, zorder=2.5)
baling = SVGObjek(ax, "kincir_baling.svg", lebar=3.0, zorder=2.6)
bx, by = menara.titik(100, 292)                      # dasar menara
y_menara = DASAR_KINCIR_Y - by
hx, hy = menara.titik(100, 90)                       # poros baling-baling
POROS = (POS_KINCIR_X + hx, y_menara + hy)
menara.pasang(translasi(POS_KINCIR_X, y_menara))

# --- Bola basket: translasi + scaling (gepeng saat menyentuh tanah)
bola = SVGObjek(ax, "bola_basket.svg", lebar=1.0, zorder=5)
R_BOLA = 0.47                                        # jari-jari bola di satuan dunia
TANAH_BOLA = 2.1
PERIODE_PANTUL = 60                                  # frame per satu pantulan (2 detik)
TINGGI_PANTUL = 1.8

# --- Mobil: badan translasi, roda translasi + rotasi
LEBAR_MOBIL = 3.2
mobil = SVGObjek(ax, "mobil_badan.svg", lebar=LEBAR_MOBIL, zorder=6)
LEBAR_RODA = 2 * 32 * mobil.k                        # roda berjari-jari 32 satuan SVG
R_RODA = LEBAR_RODA / 2
roda_dpn = SVGObjek(ax, "roda.svg", lebar=LEBAR_RODA, zorder=7)
roda_blk = SVGObjek(ax, "roda.svg", lebar=LEBAR_RODA, zorder=7)
off_dpn = mobil.titik(300, 152)                      # posisi pusat roda terhadap pusat mobil
off_blk = mobil.titik(100, 152)
Y_JALAN = 0.62                                       # garis tempat roda menyentuh jalan
y_mobil = Y_JALAN - (mobil.titik(300, 184)[1])       # roda bawah (y_svg=184) tepat di jalan
X_AWAL_MOBIL, X_AKHIR_MOBIL = -2.5, 18.5

# --- Pesawat: translasi + rotasi (kemiringan mengikuti lintasan)
pesawat = SVGObjek(ax, "pesawat.svg", lebar=2.2, zorder=8)

# --- Teks keterangan
judul = ax.text(0.25, 8.75, "Mini Project: Animasi 2D", fontsize=11, fontweight='bold',
                color='#263238', va='top', zorder=20)
info = ax.text(0.25, 8.35, "", fontsize=8.5, color='#37474f', va='top', zorder=20)


# ---------------------------------------------------------------- ANIMASI
def update(frame):
    t = frame / N_FRAME                              # waktu ternormalisasi 0..1

    # Matahari: rotasi 1 derajat/frame + scaling berdenyut (0.94 - 1.06)
    s = 1 + 0.06 * np.sin(2 * np.pi * frame / 60)
    matahari.pasang(translasi(*POS_MATAHARI) @ rotasi(np.deg2rad(frame)) @ skala(s))

    # Awan: translasi ke kanan, muncul kembali dari kiri (operator %)
    for objek, (x0, y, _, v) in zip(awan, daftar_awan):
        x = (x0 + v * frame + 3) % 21 - 3
        objek.pasang(translasi(x, y))

    # Kincir: rotasi 3 derajat/frame di sekitar poros
    baling.pasang(translasi(*POROS) @ rotasi(np.deg2rad(3 * frame)))

    # Bola basket: T @ S @ R  (putar -> gepeng -> geser)
    p = (frame % PERIODE_PANTUL) / PERIODE_PANTUL
    tinggi = 4 * TINGGI_PANTUL * p * (1 - p)         # parabola: 0 -> maks -> 0
    gepeng = np.clip(1 - tinggi / 0.5, 0, 1)         # 1 saat menyentuh tanah, 0 saat di udara
    sx, sy = 1 + 0.30 * gepeng, 1 - 0.30 * gepeng
    x_bola = 2.0 + 5.0 * t                           # sambil bergeser pelan ke kanan
    y_bola = TANAH_BOLA + R_BOLA * sy + tinggi       # alas bola selalu di atas tanah
    bola.pasang(translasi(x_bola, y_bola) @ skala(sx, sy) @ rotasi(np.deg2rad(-6 * frame)))

    # Mobil: translasi badan; roda ikut bergeser dan berputar (menggelinding)
    x_mobil = X_AWAL_MOBIL + (X_AKHIR_MOBIL - X_AWAL_MOBIL) * t
    getar = 0.015 * np.sin(frame * 0.9)              # getaran kecil agar hidup
    theta_roda = -(x_mobil - X_AWAL_MOBIL) / R_RODA  # jarak tempuh / jari-jari (searah jarum jam)
    mobil.pasang(translasi(x_mobil, y_mobil + getar))
    roda_dpn.pasang(translasi(x_mobil + off_dpn[0], y_mobil + off_dpn[1] + getar) @ rotasi(theta_roda))
    roda_blk.pasang(translasi(x_mobil + off_blk[0], y_mobil + off_blk[1] + getar) @ rotasi(theta_roda))

    # Pesawat: translasi + rotasi; sudut = arah gerak (kemiringan lintasan)
    x_p = -3 + 22 * t
    y_p = 6.9 + 0.6 * np.sin(2 * np.pi * frame / 150)
    dx_dt = 22 / N_FRAME
    dy_dt = 0.6 * (2 * np.pi / 150) * np.cos(2 * np.pi * frame / 150)
    pesawat.pasang(translasi(x_p, y_p) @ rotasi(np.arctan2(dy_dt, dx_dt)))

    info.set_text(f"Frame {frame + 1}/{N_FRAME}   |   {FPS} FPS   |   t = {frame / FPS:0.1f} s")
    return []


ani = animation.FuncAnimation(fig, update, frames=N_FRAME, interval=1000 / FPS)

FOLDER_GAMBAR = Path(__file__).resolve().parent / "Gambar"
FOLDER_GAMBAR.mkdir(exist_ok=True)

if SIMPAN in ("gif", "keduanya"):
    print("Menyimpan GIF... (butuh beberapa saat)")
    ani.save(FOLDER_GAMBAR / "MiniProjectAnimasi2D.gif", writer="pillow", fps=FPS)
    print("Tersimpan:", FOLDER_GAMBAR / "MiniProjectAnimasi2D.gif")

if SIMPAN in ("mp4", "keduanya"):
    try:
        print("Menyimpan MP4...")
        ani.save(FOLDER_GAMBAR / "MiniProjectAnimasi2D.mp4", writer="ffmpeg", fps=FPS)
        print("Tersimpan:", FOLDER_GAMBAR / "MiniProjectAnimasi2D.mp4")
    except Exception as err:
        print("MP4 dilewati (ffmpeg belum terpasang atau gagal):", err)
        
plt.show()
