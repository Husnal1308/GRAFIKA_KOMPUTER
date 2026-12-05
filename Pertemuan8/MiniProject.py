import os
import sys
import math
import pygame
from pygame.locals import DOUBLEBUF, OPENGL
from OpenGL.GL import *
from OpenGL.GLU import *

# MINI PROJECT: MATERIAL DAN TEXTURE SHOWCASE
# Python + Pygame + PyOpenGL
# Aset tekstur menggunakan file gambar dari pengguna.

WIDTH, HEIGHT = 1000, 700
FPS = 30
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

TEXTURE_FILES = {
    "kayu": "Kayu.jpg",
    "bata": "Bata.jpg",
    "batu": "Batu.jpg",
    "kain": "Kain.jpg",
}

textures = {}
rot_x, rot_y = 22.0, -28.0
zoom = 12.0
dragging = False
last_mouse = (0, 0)


def load_texture(filename):
    path = os.path.join(ASSET_DIR, filename)
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"Tekstur tidak ditemukan: {path}\n"
            "Pastikan folder assets berada di samping file Python."
        )
    surface = pygame.image.load(path).convert_alpha()
    surface = pygame.transform.flip(surface, False, True)
    image = pygame.image.tostring(surface, "RGBA", True)
    w, h = surface.get_size()

    tex = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex)
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0,
                 GL_RGBA, GL_UNSIGNED_BYTE, image)
    glBindTexture(GL_TEXTURE_2D, 0)
    return tex


def set_material(ambient, diffuse, specular, shininess):
    glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT, ambient)
    glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, diffuse)
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, specular)
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, shininess)


def bind_tex(name):
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, textures[name])


def unbind_tex():
    glBindTexture(GL_TEXTURE_2D, 0)
    glDisable(GL_TEXTURE_2D)


def setup():
    glViewport(0, 0, WIDTH, HEIGHT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(42.0, WIDTH / float(HEIGHT), 0.1, 100.0)
    glMatrixMode(GL_MODELVIEW)

    glEnable(GL_DEPTH_TEST)
    glDepthFunc(GL_LEQUAL)
    glEnable(GL_NORMALIZE)
    glShadeModel(GL_SMOOTH)
    glClearColor(0.12, 0.15, 0.19, 1.0)

    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glLightfv(GL_LIGHT0, GL_POSITION, (3.5, 8.0, 7.0, 1.0))
    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.32, 0.32, 0.32, 1.0))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.95, 0.92, 0.86, 1.0))
    glLightfv(GL_LIGHT0, GL_SPECULAR, (0.8, 0.8, 0.8, 1.0))


def cube(size_x, size_y, size_z):
    """Kubus/balok dengan koordinat UV eksplisit pada setiap sisi."""
    x, y, z = size_x / 2, size_y / 2, size_z / 2
    faces = [
        ((0, 0, 1), [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]),
        ((0, 0, -1), [(x, -y, -z), (-x, -y, -z), (-x, y, -z), (x, y, -z)]),
        ((1, 0, 0), [(x, -y, z), (x, -y, -z), (x, y, -z), (x, y, z)]),
        ((-1, 0, 0), [(-x, -y, -z), (-x, -y, z), (-x, y, z), (-x, y, -z)]),
        ((0, 1, 0), [(-x, y, z), (x, y, z), (x, y, -z), (-x, y, -z)]),
        ((0, -1, 0), [(-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z)]),
    ]
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    glBegin(GL_QUADS)
    for normal, points in faces:
        glNormal3f(*normal)
        for p, t in zip(points, uv):
            glTexCoord2f(*t)
            glVertex3f(*p)
    glEnd()


def sphere(radius=0.7, slices=24, stacks=18):
    q = gluNewQuadric()
    gluQuadricTexture(q, GL_TRUE)
    gluQuadricNormals(q, GLU_SMOOTH)
    gluSphere(q, radius, slices, stacks)
    gluDeleteQuadric(q)


def cylinder(radius=0.45, height=1.0, slices=24):
    q = gluNewQuadric()
    gluQuadricTexture(q, GL_TRUE)
    gluQuadricNormals(q, GLU_SMOOTH)
    gluCylinder(q, radius, radius, height, slices, 2)
    # Tutup atas dan bawah.
    glPushMatrix()
    glRotatef(180, 1, 0, 0)
    d = gluNewQuadric()
    gluQuadricTexture(d, GL_TRUE)
    gluDisk(d, 0, radius, slices, 1)
    gluDeleteQuadric(d)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, 0, height)
    d = gluNewQuadric()
    gluQuadricTexture(d, GL_TRUE)
    gluDisk(d, 0, radius, slices, 1)
    gluDeleteQuadric(d)
    glPopMatrix()
    gluDeleteQuadric(q)


def hollow_cylinder(outer_r=0.48, inner_r=0.39, height=1.05, floor_h=0.14, slices=32):
    """Silinder berongga (bagian atas cekung/berlubang) sepanjang sumbu +Z."""
    angles = [2.0 * math.pi * i / slices for i in range(slices + 1)]
    cos_a = [math.cos(a) for a in angles]
    sin_a = [math.sin(a) for a in angles]

    # 1. Dinding luar (normal mengarah keluar)
    glBegin(GL_QUAD_STRIP)
    for ca, sa in zip(cos_a, sin_a):
        glNormal3f(ca, sa, 0.0)
        glVertex3f(outer_r * ca, outer_r * sa, 0.0)
        glVertex3f(outer_r * ca, outer_r * sa, height)
    glEnd()

    # 2. Dinding dalam (normal mengarah ke dalam/pusat silinder)
    glBegin(GL_QUAD_STRIP)
    for ca, sa in zip(cos_a, sin_a):
        glNormal3f(-ca, -sa, 0.0)
        glVertex3f(inner_r * ca, inner_r * sa, floor_h)
        glVertex3f(inner_r * ca, inner_r * sa, height)
    glEnd()

    # 3. Bibir atas (menghubungkan dinding luar dan dalam di z = height)
    glBegin(GL_QUAD_STRIP)
    for ca, sa in zip(cos_a, sin_a):
        glNormal3f(0.0, 0.0, 1.0)
        glVertex3f(inner_r * ca, inner_r * sa, height)
        glVertex3f(outer_r * ca, outer_r * sa, height)
    glEnd()

    # 4. Dasar dalam cekungan (di z = floor_h, menghadap ke atas)
    glBegin(GL_TRIANGLE_FAN)
    glNormal3f(0.0, 0.0, 1.0)
    glVertex3f(0.0, 0.0, floor_h)
    for ca, sa in zip(cos_a, sin_a):
        glVertex3f(inner_r * ca, inner_r * sa, floor_h)
    glEnd()

    # 5. Alas bawah luar (di z = 0.0, menghadap ke bawah)
    glBegin(GL_TRIANGLE_FAN)
    glNormal3f(0.0, 0.0, -1.0)
    glVertex3f(0.0, 0.0, 0.0)
    for ca, sa in zip(reversed(cos_a), reversed(sin_a)):
        glVertex3f(outer_r * ca, outer_r * sa, 0.0)
    glEnd()


def torus_handle():
    """Gagang cangkir melengkung di bidang XY (sebelum dirotasi ke vertikal)."""
    major, minor = 0.34, 0.068
    glBegin(GL_QUAD_STRIP)
    for i in range(49):
        a = -math.pi * 0.56 + (i / 48.0) * (math.pi * 1.12)
        ca, sa = math.cos(a), math.sin(a)
        for j in range(13):
            b = (j / 12.0) * 2.0 * math.pi
            cb, sb = math.cos(b), math.sin(b)
            r = major + minor * cb
            x = r * ca
            y = r * sa
            z = minor * sb
            glNormal3f(cb * ca, cb * sa, sb)
            glVertex3f(x, y, z)
    glEnd()


def draw_table():
    # Permukaan meja dari kayu dan empat kaki meja.
    set_material((0.35, 0.22, 0.12, 1), (0.9, 0.9, 0.9, 1),
                 (0.12, 0.10, 0.08, 1), 12)
    bind_tex("kayu")
    glPushMatrix()
    glTranslatef(0, -0.65, 0)
    cube(7.8, 0.28, 4.0)
    glPopMatrix()
    unbind_tex()

    glDisable(GL_TEXTURE_2D)
    for x in [-3.45, 3.45]:
        for z in [-1.65, 1.65]:
            glPushMatrix()
            glTranslatef(x, -1.55, z)
            set_material((0.25, 0.15, 0.08, 1), (0.42, 0.25, 0.13, 1),
                         (0.08, 0.06, 0.04, 1), 8)
            cube(0.28, 1.8, 0.28)
            glPopMatrix()


def draw_wood_block():
    glPushMatrix()
    glTranslatef(-2.55, -0.05, -0.35)
    glRotatef(12, 0, 1, 0)
    set_material((0.4, 0.25, 0.12, 1), (1, 1, 1, 1), (0.12, 0.1, 0.07, 1), 14)
    bind_tex("kayu")
    cube(1.25, 1.15, 1.15)
    unbind_tex()
    glPopMatrix()


def draw_metal_sphere():
    glPushMatrix()
    glTranslatef(-0.75, 0.12, -0.25)
    set_material((0.22, 0.23, 0.25, 1), (0.55, 0.58, 0.62, 1),
                 (1.0, 1.0, 1.0, 1), 92)
    glDisable(GL_TEXTURE_2D)
    sphere(0.68, 28, 20)
    glPopMatrix()


def draw_glass():
    # Gelas berongga/cekung di atas dengan transparansi sederhana (bukan refraksi fisik).
    glPushMatrix()
    glTranslatef(0.75, -0.51, -0.25)
    glRotatef(-90, 1, 0, 0)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glDepthMask(GL_FALSE)
    set_material((0.55, 0.65, 0.72, 0.25), (0.72, 0.84, 0.92, 0.28),
                 (0.95, 0.98, 1.0, 0.65), 80)
    glColor4f(0.75, 0.88, 0.98, 0.28)
    glDisable(GL_TEXTURE_2D)
    hollow_cylinder(outer_r=0.42, inner_r=0.36, height=1.05, floor_h=0.12, slices=32)
    glDepthMask(GL_TRUE)
    glDisable(GL_BLEND)
    glColor4f(1, 1, 1, 1)
    glPopMatrix()


def draw_ceramic_mug():
    glPushMatrix()
    glTranslatef(1.75, -0.51, -0.25)
    glRotatef(-90, 1, 0, 0)
    set_material((0.28, 0.025, 0.02, 1), (0.78, 0.045, 0.035, 1),
                 (0.95, 0.85, 0.82, 1), 75)
    glDisable(GL_TEXTURE_2D)
    hollow_cylinder(outer_r=0.48, inner_r=0.39, height=1.05, floor_h=0.14, slices=32)

    # Pegangan cangkir berdiri tegak di sisi +X
    glPushMatrix()
    glTranslatef(0.46, 0.0, 0.56)
    glRotatef(90, 1, 0, 0)
    torus_handle()
    glPopMatrix()
    glPopMatrix()


def draw_stone():
    glPushMatrix()
    glTranslatef(3.25, 0.21, -0.25)
    set_material((0.42, 0.39, 0.34, 1), (1, 1, 1, 1),
                 (0.12, 0.11, 0.09, 1), 10)
    bind_tex("batu")
    sphere(0.72, 24, 18)
    unbind_tex()
    glPopMatrix()


def draw_fabric():
    # Kain berupa bidang persegi panjang dengan sedikit kemiringan.
    glPushMatrix()
    glTranslatef(0.65, -0.46, 1.15)
    glRotatef(-7, 1, 0, 0)
    set_material((0.28, 0.32, 0.48, 1), (1, 1, 1, 1),
                 (0.08, 0.08, 0.12, 1), 8)
    bind_tex("kain")
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)
    glTexCoord2f(0, 0); glVertex3f(-1.35, 0, -0.55)
    glTexCoord2f(2, 0); glVertex3f(1.35, 0, -0.55)
    glTexCoord2f(2, 1); glVertex3f(1.35, 0, 0.55)
    glTexCoord2f(0, 1); glVertex3f(-1.35, 0, 0.55)
    glEnd()
    unbind_tex()
    glPopMatrix()


def draw_brick_panel():
    # Panel bata di belakang sebagai objek tekstur tambahan.
    glPushMatrix()
    glTranslatef(0, 0.65, -2.05)
    set_material((0.45, 0.25, 0.18, 1), (1, 1, 1, 1),
                 (0.08, 0.06, 0.05, 1), 8)
    bind_tex("bata")
    glBegin(GL_QUADS)
    glNormal3f(0, 0, 1)
    glTexCoord2f(0, 0); glVertex3f(-3.6, -0.85, 0)
    glTexCoord2f(2, 0); glVertex3f(3.6, -0.85, 0)
    glTexCoord2f(2, 1); glVertex3f(3.6, 0.85, 0)
    glTexCoord2f(0, 1); glVertex3f(-3.6, 0.85, 0)
    glEnd()
    unbind_tex()
    glPopMatrix()


def render():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    gluLookAt(0, 3.4, zoom, 0, -0.15, 0, 0, 1, 0)
    glRotatef(rot_x, 1, 0, 0)
    glRotatef(rot_y, 0, 1, 0)

    # Dinding latar dan meja.
    draw_brick_panel()
    draw_table()

    # Enam elemen showcase: balok kayu, bola logam, gelas kaca,
    # cangkir keramik, batu, dan kain; ditambah panel bata.
    draw_wood_block()
    draw_metal_sphere()
    draw_glass()
    draw_ceramic_mug()
    draw_stone()
    draw_fabric()

    pygame.display.flip()


def main():
    global rot_x, rot_y, zoom, dragging, last_mouse

    pygame.init()
    pygame.display.set_caption("Mini Project - Material dan Texture Showcase")
    pygame.display.set_mode((WIDTH, HEIGHT), DOUBLEBUF | OPENGL)
    setup()

    for key, filename in TEXTURE_FILES.items():
        textures[key] = load_texture(filename)

    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    rot_x, rot_y, zoom = 22.0, -28.0, 12.0
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    dragging = True
                    last_mouse = event.pos
                elif event.button == 4:
                    zoom = max(8.0, zoom - 0.5)
                elif event.button == 5:
                    zoom = min(18.0, zoom + 0.5)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = False
            elif event.type == pygame.MOUSEMOTION and dragging:
                dx = event.pos[0] - last_mouse[0]
                dy = event.pos[1] - last_mouse[1]
                rot_y += dx * 0.45
                rot_x += dy * 0.45
                last_mouse = event.pos

        render()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()