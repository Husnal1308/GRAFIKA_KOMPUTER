# UTS GRAFIKA KOMPUTER
## Animasi 2D Luar Angkasa: Misi Bumi ke Mars
---> Tujuan dari animasi ini untuk menerapkan algoritma garis, lingkaran, dan poligon, transformasi 2D, serta animasi, dalam satu aplikasi grafika 2D dengan Python.

TENTANG PROYEK

Aplikasi animasi 2D dengan Python. Sebuah roket meluncur dari Bumi menuju Mars, berputar 180 derajat di dekat Mars, lalu pulang dan mengulang. Di sekitarnya, Bulan mengorbit Bumi, Phobos dan Deimos mengorbit Mars, Saturnus bercincin punya satelit Titan, satelit buatan melintas di bawah, dan bintang berkedip. Ukuran dan jarak objek tidak sesuai skala nyata, hanya ilustrasi.

Semua objek digambar ke kanvas piksel (200 x 120) memakai algoritma yang ditulis sendiri, tanpa fungsi gambar bawaan.

KONSEP GRAFIKA KOMPUTER
- Sistem koordinat dan representasi piksel
- Algoritma garis DDA
- Algoritma Midpoint Circle
- Poligon (scanline fill)
- Transformasi geometri 2D dengan matriks homogen 3x3
- Animasi 2D (frame, FPS, timeline)
- Pemodelan objek dari geometric primitives dan aset PNG
- Layering dan Z-order

TRANSFORMASI DAN TEKNIK ANIMASI
- Translasi (gerakan utama): roket terbang, satelit melintas, posisi orbit
- Rotasi: Bulan, Phobos, Deimos, dan Titan mengorbit, roket berputar
- Scaling: api roket berdenyut, aset satelit diperbesar 2x
- Refleksi: sirip kanan roket (cermin sirip kiri), satelit dicerminkan saat berbalik arah
- Pengaturan kecepatan: 25 FPS (interval 40 ms), satu putaran 600 frame = 24 detik

LIBRARY

Python 3.10, matplotlib (FuncAnimation), numpy

CARA MENJALANKAN
1. Unduh atau clone repository di atas
2. Pasang matplotlib (di Thonny: Tools > Manage packages)
3. Buka animasiluarangkasa.py, lalu klik Run

===========================================================================

[Animasi 2D Luar Angkasa: Misi Bumi ke Mars](animasiluarangkasa.py)

-->> Hasil dari running Thonny 

![Hasil Animasi 2D Luar Angkasa: Misi Bumi ke Mars](Hasil/animasi.gif)

===========================================================================
