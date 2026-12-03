# animasiluarangkasa.py
# UTS Grafika Komputer - Animasi 2D "Luar Angkasa"
# Roket terbang dari Bumi menuju Mars. Semua objek digambar ke kanvas piksel (array) memakai algoritma buatan sendiri:
# DDA (garis), Midpoint Circle (lingkaran), scanline fill (poligon).
# Library: matplotlib (tampilan + FuncAnimation) dan numpy (bawaan matplotlib).
import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# ======================================================================
# 1. PENGATURAN KANVAS DAN ANIMASI (frame, FPS, timeline)
# ======================================================================
LEBAR, TINGGI = 200, 120          # resolusi kanvas (piksel)
FPS = 25                          # frame per detik
INTERVAL = 1000 // FPS            # jeda antar frame (milidetik) = 40 ms
TOTAL_FRAME = 600                 # 600 frame / 25 FPS = 24 detik per putaran
SIMPAN_GIF = False                # ganti True kalau mau menyimpan animasi sebagai GIF

LATAR = (6, 8, 28)                # warna langit (R, G, B)

# ======================================================================
# 2. ASET GAMBAR (PNG hasil buatasset.py)
# ======================================================================
try:
    FOLDER = os.path.dirname(os.path.abspath(__file__))
except NameError:                 # file belum disimpan di Thonny
    FOLDER = os.getcwd()


def muat_aset(nama):
    path = os.path.join(FOLDER, 'Assets', nama)
    if not os.path.exists(path):
        raise FileNotFoundError('Aset ' + nama + ' belum ada. Jalankan buatasset.py dulu.')
    return (plt.imread(path) * 255).astype(np.uint8)   # nilai 0-1 -> 0-255


IMG_SATELIT = muat_aset('satelit.png')

# ======================================================================
# 3. ALGORITMA GRAFIKA (ditulis sendiri)
# ======================================================================
def dda(x1, y1, x2, y2):
    """Algoritma DDA: menghitung piksel yang dilewati garis (x1,y1)-(x2,y2)."""
    dx, dy = x2 - x1, y2 - y1
    langkah = int(max(abs(dx), abs(dy)))
    if langkah == 0:
        return [(int(np.floor(x1 + 0.5)), int(np.floor(y1 + 0.5)))]
    x_tambah, y_tambah = dx / langkah, dy / langkah     # kenaikan per langkah
    x, y = x1, y1
    hasil = []
    for _ in range(langkah + 1):
        hasil.append((int(np.floor(x + 0.5)), int(np.floor(y + 0.5))))
        x += x_tambah
        y += y_tambah
    return hasil


def midpoint_circle(xc, yc, r):
    """Algoritma Midpoint Circle: titik tepi lingkaran (pencerminan 8 arah)."""
    x, y = 0, r
    d = 1 - r
    titik = []
    while x <= y:
        for px, py in [(x, y), (y, x), (-x, y), (-y, x),
                       (x, -y), (y, -x), (-x, -y), (-y, -x)]:
            titik.append((xc + px, yc + py))
        if d < 0:
            d = d + 2 * x + 3
        else:
            d = d + 2 * (x - y) + 5
            y -= 1
        x += 1
    return list(set(titik))


# ----------------------------------------------------------------------
# Fungsi menulis piksel ke kanvas.
# Kita pakai koordinat MATEMATIKA (y ke atas), lalu diubah ke koordinat
# LAYAR/array (baris 0 ada di atas): baris = TINGGI - 1 - y
# ----------------------------------------------------------------------
def piksel(k, x, y, warna):
    baris = TINGGI - 1 - int(y)
    x = int(x)
    if 0 <= x < LEBAR and 0 <= baris < TINGGI:
        k[baris, x] = warna


def garis(k, x1, y1, x2, y2, warna):
    for (x, y) in dda(x1, y1, x2, y2):
        piksel(k, x, y, warna)


def isi_baris(k, y, xa, xb, warna):
    """Mewarnai satu baris horizontal dari xa sampai xb."""
    baris = TINGGI - 1 - int(y)
    if not 0 <= baris < TINGGI:
        return
    xa, xb = max(0, int(xa)), min(LEBAR - 1, int(xb))
    if xa <= xb:
        k[baris, xa:xb + 1] = warna


def lingkaran_isi(k, xc, yc, r, warna):
    """Lingkaran penuh: ambil tepi dari Midpoint Circle, isi tiap barisnya."""
    batas = {}
    for px, py in midpoint_circle(0, 0, r):
        if py not in batas:
            batas[py] = [px, px]
        else:
            batas[py][0] = min(batas[py][0], px)
            batas[py][1] = max(batas[py][1], px)
    for py, (xa, xb) in batas.items():
        isi_baris(k, int(yc) + py, int(xc) + xa, int(xc) + xb, warna)


def lingkaran_tepi(k, xc, yc, r, warna, putus=1):
    """Hanya garis tepi lingkaran. putus=3 artinya titik-titik (setiap 3 piksel)."""
    titik = sorted(midpoint_circle(int(xc), int(yc), r),
                   key=lambda p: np.arctan2(p[1] - yc, p[0] - xc))
    for (x, y) in titik[::putus]:
        piksel(k, x, y, warna)


def poligon_isi(k, titik, warna):
    """Mewarnai poligon dengan metode scanline (baris demi baris)."""
    n = len(titik)
    ys = [p[1] for p in titik]
    for y in range(int(np.floor(min(ys))), int(np.ceil(max(ys))) + 1):
        potong = []
        for i in range(n):
            x1, y1 = titik[i]
            x2, y2 = titik[(i + 1) % n]
            if y1 != y2 and min(y1, y2) <= y < max(y1, y2):
                potong.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        potong.sort()
        for i in range(0, len(potong) - 1, 2):
            isi_baris(k, y, round(potong[i]), round(potong[i + 1]), warna)


def poligon_garis(k, titik, warna):
    """Garis tepi poligon, tiap sisi digambar dengan DDA."""
    n = len(titik)
    for i in range(n):
        x1, y1 = titik[i]
        x2, y2 = titik[(i + 1) % n]
        garis(k, x1, y1, x2, y2, warna)


def tempel_gambar(k, img, cx, cy, skala=1, cermin=False):
    """Menempel aset PNG (RGBA). skala = pembesaran, cermin = refleksi horizontal."""
    if cermin:
        img = img[:, ::-1]                                   # REFLEKSI
    if skala > 1:                                            # SCALING (kelipatan bulat)
        img = np.repeat(np.repeat(img, skala, axis=0), skala, axis=1)
    h, w = img.shape[:2]
    x0 = int(cx) - w // 2
    b0 = (TINGGI - 1 - int(cy)) - h // 2
    xa, xb = max(0, x0), min(LEBAR, x0 + w)
    ba, bb = max(0, b0), min(TINGGI, b0 + h)
    if xa >= xb or ba >= bb:
        return
    bagian = img[ba - b0:bb - b0, xa - x0:xb - x0]
    area = k[ba:bb, xa:xb].astype(float)
    alfa = bagian[..., 3:4] / 255.0                          # transparansi PNG
    k[ba:bb, xa:xb] = (alfa * bagian[..., :3] + (1 - alfa) * area).astype(np.uint8)

# ======================================================================
# 4. TRANSFORMASI 2D (matriks homogen 3x3)
# ======================================================================
def translasi(tx, ty):
    return np.array([[1, 0, tx], [0, 1, ty], [0, 0, 1]], dtype=float)


def rotasi(derajat):
    a = np.radians(derajat)
    return np.array([[np.cos(a), -np.sin(a), 0],
                     [np.sin(a),  np.cos(a), 0],
                     [0, 0, 1]], dtype=float)


def skala(sx, sy):
    return np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]], dtype=float)


def refleksi_sumbu_y():
    """Cermin terhadap sumbu Y: x menjadi -x."""
    return np.array([[-1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float)


def transformasi(titik, M):
    """Mengalikan matriks M dengan daftar titik (x, y)."""
    P = np.array([[x, y, 1] for (x, y) in titik], dtype=float).T
    Q = M @ P
    return [(Q[0, i], Q[1, i]) for i in range(Q.shape[1])]

# ======================================================================
# 5. OBJEK-OBJEK (setiap fungsi menggambar satu objek ke kanvas)
# ======================================================================
def gambar_bintang(k, bintang, frame):
    for (x, y, fase) in bintang:
        terang = 0.5 + 0.5 * np.sin(frame * 0.15 + fase)
        warna = (int(120 + 135 * terang),) * 3
        piksel(k, x, y, warna)
        if terang > 0.85:                       # bintang "membesar" (scaling) jadi tanda plus
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                piksel(k, x + dx, y + dy, (200, 200, 220))


def gambar_bumi(k, xc, yc):
    lingkaran_isi(k, xc, yc, 20, (35, 100, 210))                 # laut
    for (dx, dy, r) in [(-6, 6, 5), (5, 4, 4), (-2, -8, 4), (8, -9, 3)]:
        lingkaran_isi(k, xc + dx, yc + dy, r, (50, 170, 80))     # benua
    lingkaran_tepi(k, xc, yc, 20, (140, 200, 255))               # lapisan atmosfer


def gambar_bulan(k, xc, yc):
    lingkaran_isi(k, xc, yc, 5, (200, 200, 205))
    lingkaran_isi(k, xc - 2, yc + 1, 1, (150, 150, 160))         # kawah
    lingkaran_isi(k, xc + 2, yc - 2, 1, (150, 150, 160))


def gambar_saturnus(k, xc, yc):
    lingkaran_isi(k, xc, yc, 12, (225, 185, 115))
    for dy in (-5, 1, 6):                                        # pita warna di planet
        lebar = int(np.sqrt(12 ** 2 - dy ** 2)) - 1
        garis(k, xc - lebar, yc + dy, xc + lebar, yc + dy, (190, 140, 80))


def gambar_mars(k, xc, yc):
    lingkaran_isi(k, xc, yc, 8, (200, 90, 50))
    lingkaran_isi(k, xc - 2, yc - 2, 2, (150, 60, 35))          # dataran gelap
    lingkaran_isi(k, xc + 3, yc + 1, 1, (150, 60, 35))
    garis(k, xc - 3, yc + 7, xc + 3, yc + 7, (240, 235, 230))   # tudung es kutub


def gambar_satelit_mars(k, xc, yc):
    """Phobos / Deimos: satelit kecil Mars (1 piksel inti + tepi)."""
    lingkaran_isi(k, xc, yc, 1, (190, 175, 160))


def titik_cincin(xc, yc):
    """Titik-titik elips cincin Saturnus (diputar -20 derajat)."""
    sudut = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    lokal = [(23 * np.cos(a), 5 * np.sin(a)) for a in sudut]
    M = translasi(xc, yc) @ rotasi(-20)
    return list(zip(transformasi(lokal, M), [p[1] for p in lokal]))


def gambar_cincin(k, xc, yc, bagian):
    """bagian = 'belakang' (y lokal >= 0) atau 'depan' (y lokal < 0)."""
    pts = titik_cincin(xc, yc)
    n = len(pts)
    for i in range(n):
        (x1, y1), yl1 = pts[i]
        (x2, y2), yl2 = pts[(i + 1) % n]
        di_belakang = (yl1 + yl2) / 2 >= 0
        if (bagian == 'belakang') == di_belakang:
            garis(k, x1, y1, x2, y2, (215, 175, 105))


def gambar_orbit_elips(k, xc, yc, rx, ry, miring):
    sudut = np.linspace(0, 2 * np.pi, 60, endpoint=False)
    lokal = [(rx * np.cos(a), ry * np.sin(a)) for a in sudut]
    pts = transformasi(lokal, translasi(xc, yc) @ rotasi(miring))
    for i in range(0, len(pts), 2):                              # selang-seling = putus-putus
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        garis(k, x1, y1, x2, y2, (60, 60, 85))


def gambar_titan(k, xc, yc):
    lingkaran_isi(k, xc, yc, 3, (235, 150, 55))


def gambar_roket(k, pos, sudut, skala_api):
    # Transformasi global: putar dulu (rotasi), baru digeser ke posisi (translasi)
    M = translasi(pos[0], pos[1]) @ rotasi(sudut)

    badan = [(0, 10), (3, 5), (3, -5), (-3, -5), (-3, 5)]
    hidung = [(0, 10), (3, 5), (-3, 5)]
    sirip_kiri = [(-3, 0), (-7, -7), (-3, -5)]
    sirip_kanan = transformasi(sirip_kiri, refleksi_sumbu_y())   # REFLEKSI sirip kiri
    api_luar = [(-2.5, 0), (2.5, 0), (0, -8)]
    api_dalam = [(-1.2, 0), (1.2, 0), (0, -5)]

    # Api: SCALING pada sumbu y (berdenyut), lalu dipasang di ekor roket
    M_api = M @ translasi(0, -5) @ skala(1, skala_api)
    poligon_isi(k, transformasi(api_luar, M_api), (255, 120, 20))
    poligon_isi(k, transformasi(api_dalam, M_api), (255, 230, 90))

    for sirip in (sirip_kiri, sirip_kanan):
        titik = transformasi(sirip, M)
        poligon_isi(k, titik, (210, 50, 50))
    titik_badan = transformasi(badan, M)
    poligon_isi(k, titik_badan, (235, 235, 245))
    poligon_garis(k, titik_badan, (90, 90, 110))
    poligon_isi(k, transformasi(hidung, M), (210, 50, 50))
    xj, yj = transformasi([(0, 1)], M)[0]                        # jendela roket
    lingkaran_isi(k, round(xj), round(yj), 2, (120, 200, 255))

# ======================================================================
# 6. LINTASAN GERAK (timeline animasi)
# ======================================================================
P_BUMI = (45, 40)          # pusat Bumi
P_SATURNUS = (150, 82)     # pusat Saturnus
P_MARS = (135, 32)         # pusat Mars
TITIK_A = (72, 44)         # roket berangkat dari dekat Bumi
TITIK_B = (108, 36)        # roket berbalik dekat Mars
ARAH = np.degrees(np.arctan2(TITIK_B[1] - TITIK_A[1], TITIK_B[0] - TITIK_A[0])) - 90


def posisi_roket(frame):
    """Roket: pergi ke Mars (translasi) -> berputar 180 derajat (rotasi) -> pulang -> berputar."""
    u = (frame % TOTAL_FRAME) / TOTAL_FRAME
    ax, ay = TITIK_A
    bx, by = TITIK_B
    if u < 0.4:
        s = u / 0.4
        return (ax + (bx - ax) * s, ay + (by - ay) * s), ARAH, 1.0
    if u < 0.5:
        s = (u - 0.4) / 0.1
        return (bx, by), ARAH + 180 * s, 0.4
    if u < 0.9:
        s = (u - 0.5) / 0.4
        return (bx + (ax - bx) * s, by + (ay - by) * s), ARAH + 180, 1.0
    s = (u - 0.9) / 0.1
    return (ax, ay), ARAH + 180 + 180 * s, 0.4


def posisi_satelit(frame):
    """Satelit buatan bolak-balik di bawah; saat balik arah, gambar dicerminkan (refleksi)."""
    u = (frame % TOTAL_FRAME) / TOTAL_FRAME
    if u < 0.5:
        return -10 + 220 * (u / 0.5), False
    return 210 - 220 * ((u - 0.5) / 0.5), True

# ======================================================================
# 7. MERAKIT SATU FRAME (layering dan Z-order)
# ======================================================================
rng = np.random.RandomState(7)
BINTANG = [(rng.randint(0, LEBAR), rng.randint(0, TINGGI), rng.uniform(0, 6.28))
           for _ in range(70)]


def gambar_frame(frame):
    k = np.zeros((TINGGI, LEBAR, 3), dtype=np.uint8)
    k[:, :] = LATAR

    # Sudut gerak benda langit (dalam derajat)
    sudut_bulan = 360 * frame / 200             # 1 putaran = 200 frame
    sudut_titan = 360 * frame / 150

    # Posisi Bulan: translasi + rotasi terhadap pusat Bumi
    bulan = transformasi([(38, 0)], translasi(*P_BUMI) @ rotasi(sudut_bulan))[0]

    # Posisi Titan: orbit elips miring mengelilingi Saturnus
    a = np.radians(sudut_titan)
    titan = transformasi([(32 * np.cos(a), 11 * np.sin(a))],
                         translasi(*P_SATURNUS) @ rotasi(-20))[0]
    titan_di_belakang = np.sin(a) > 0           # setengah orbit atas = di belakang planet

    pos_roket, sudut_roket, s_api = posisi_roket(frame)
    s_api = s_api * (0.8 + 0.4 * abs(np.sin(frame * 0.6)))      # api berkedip
    sat_x, sat_cermin = posisi_satelit(frame)

    # Satelit Mars: Phobos (cepat, dekat) dan Deimos (lebih lambat, lebih jauh)
    phobos = transformasi([(12, 0)], translasi(*P_MARS) @ rotasi(360 * frame / 60))[0]
    deimos = transformasi([(17, 0)], translasi(*P_MARS) @ rotasi(360 * frame / 120))[0]

    # Daftar layer: (nomor Z, fungsi, argumen). Urutan penulisan di sini
    # sengaja diacak, yang menentukan tumpukan hanya nomor Z.
    lapisan = [
        (9,  gambar_roket, (pos_roket, sudut_roket, s_api)),
        (3.5, gambar_mars, P_MARS),
        (1,  lambda k_, *a: lingkaran_tepi(k_, *P_MARS, 12, (60, 60, 85), 3), ()),
        (1,  lambda k_, *a: lingkaran_tepi(k_, *P_MARS, 17, (60, 60, 85), 3), ()),
        (5.5, gambar_satelit_mars, (int(phobos[0]), int(phobos[1]))),
        (5.5, gambar_satelit_mars, (int(deimos[0]), int(deimos[1]))),
        (6,  gambar_bumi, P_BUMI),
        (0,  gambar_bintang, (BINTANG, frame)),
        (7,  gambar_bulan, (int(bulan[0]), int(bulan[1]))),
        (3,  gambar_saturnus, P_SATURNUS),
        (2,  gambar_cincin, (*P_SATURNUS, 'belakang')),
        (4,  gambar_cincin, (*P_SATURNUS, 'depan')),
        (1,  lambda k_, *a: gambar_orbit_elips(k_, *P_SATURNUS, 32, 11, -20), ()),
        (1,  lambda k_, *a: lingkaran_tepi(k_, *P_BUMI, 38, (60, 60, 85), 3), ()),
        (2.5 if titan_di_belakang else 5, gambar_titan, (int(titan[0]), int(titan[1]))),
        (8,  lambda k_, *a: tempel_gambar(k_, IMG_SATELIT, sat_x, 9, 2, sat_cermin), ()),
    ]
    for z, fungsi, argumen in sorted(lapisan, key=lambda l: l[0]):
        fungsi(k, *argumen)                    # gambar dari Z terkecil (belakang) ke terbesar (depan)
    return k

# ======================================================================
# 8. MENAMPILKAN ANIMASI
# ======================================================================
fig, ax = plt.subplots(figsize=(10, 6))
fig.patch.set_facecolor('#05061a')
ax.axis('off')
gambar = ax.imshow(gambar_frame(0), interpolation='nearest')
ax.set_title('Animasi 2D: Luar Angkasa', color='white')
teks = ax.text(0.01, 0.98, '', transform=ax.transAxes, color='white',
               va='top', family='monospace', fontsize=9)
fig.text(0.5, 0.02, 'Bumi + Bulan  |  Mars + Phobos, Deimos  |  Saturnus + Titan  |  Roket  |  Satelit',
         color='gray', ha='center', fontsize=9)


def perbarui(frame):
    gambar.set_data(gambar_frame(frame))
    teks.set_text('Frame {:3d}/{}   FPS {}   t = {:4.1f} detik'.format(
        frame + 1, TOTAL_FRAME, FPS, frame / FPS))
    return [gambar, teks]

def simpan_gif(nama='animasi.gif', pembesaran=3, lompat=2):
    """Menyimpan animasi sebagai GIF di folder Hasil.
    pembesaran = tiap piksel dibesarkan N kali, lompat = ambil 1 dari tiap N frame
    (supaya ukuran file kecil). Lama tiap frame = INTERVAL x lompat milidetik."""
    from PIL import Image                     # Pillow, ikut terpasang bersama matplotlib
    folder_hasil = os.path.join(FOLDER, 'Hasil')
    os.makedirs(folder_hasil, exist_ok=True)
    daftar = []
    for f in range(0, TOTAL_FRAME, lompat):
        k = gambar_frame(f)
        k = np.repeat(np.repeat(k, pembesaran, axis=0), pembesaran, axis=1)
        daftar.append(Image.fromarray(k))
    path = os.path.join(folder_hasil, nama)
    daftar[0].save(path, save_all=True, append_images=daftar[1:],
                   duration=INTERVAL * lompat, loop=0, optimize=True)
    print('GIF tersimpan di:', path)


# Variabel 'animasi' WAJIB disimpan, kalau tidak animasi dihapus Python dan tidak jalan
animasi = FuncAnimation(fig, perbarui, frames=TOTAL_FRAME,
                        interval=INTERVAL, blit=True, repeat=True)

if SIMPAN_GIF:
    simpan_gif()

plt.show()
