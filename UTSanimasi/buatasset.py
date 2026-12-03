# buatasset.py
# Membuat aset gambar PNG (satelit buatan) lewat kode.
# Jalankan SEKALI saja (tombol Run di Thonny). Hasil: Assets/satelit.png
import os
import numpy as np
import matplotlib.pyplot as plt

try:
    FOLDER = os.path.dirname(os.path.abspath(__file__))
except NameError:               # kalau file belum disimpan di Thonny
    FOLDER = os.getcwd()
FOLDER_ASSETS = os.path.join(FOLDER, 'Assets')
os.makedirs(FOLDER_ASSETS, exist_ok=True)


def buat_satelit():
    """Satelit 14 x 8 piksel, latar transparan (RGBA)."""
    w, h = 14, 8
    g = np.zeros((h, w, 4), dtype=np.uint8)
    g[2:6, 5:9] = (230, 190, 70, 255)            # badan emas
    for x0 in (0, 10):                           # dua panel surya
        g[2:6, x0:x0 + 4] = (50, 90, 200, 255)
        g[2:6, x0 + 2] = (140, 180, 255, 255)    # garis kisi
        g[4, x0:x0 + 4] = (140, 180, 255, 255)
    g[1, 6] = (200, 200, 200, 255)               # antena
    g[0, 6] = (255, 80, 80, 255)
    return g


plt.imsave(os.path.join(FOLDER_ASSETS, 'satelit.png'), buat_satelit())
print('Aset dibuat di:', FOLDER_ASSETS)
