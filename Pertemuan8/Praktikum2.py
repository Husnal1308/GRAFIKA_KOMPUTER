import os
import sys
import math
import pygame
from pygame.locals import DOUBLEBUF, OPENGL
from OpenGL.GL import *
from OpenGL.GLU import *

# ============================================================
# PRAKTIKUM 2 - TEXTURE MAPPING
# Python + Pygame + PyOpenGL
# Tekstur berasal dari aset pengguna di folder assets/
# ============================================================

WIDTH, HEIGHT = 1000, 700
FPS = 30
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

TEXTURE_FILES = {
    "bata": "Bata.jpg",
    "batu": "Batu.jpg",
    "kain": "Kain.jpg",
    "kayu": "Kayu.jpg",
}

textures = {}
rotation_x, rotation_y = 18.0, -25.0
zoom = 10.5
dragging = False
last_mouse = (0, 0)


def load_texture(filename):
    """Memuat gambar dan mengubahnya menjadi texture OpenGL."""
    path = os.path.join(ASSET_DIR, filename)
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"File tekstur tidak ditemukan: {path}\n"
            "Pastikan folder assets berada satu folder dengan file program."
        )

    surface = pygame.image.load(path)
    surface = pygame.transform.flip(surface, False, True)
    image = pygame.image.tostring(surface, "RGBA", True)
    width, height = surface.get_size()

    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexImage2D(
        GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0,
        GL_RGBA, GL_UNSIGNED_BYTE, image
    )
    glBindTexture(GL_TEXTURE_2D, 0)
    return tex_id


def setup():
    glViewport(0, 0, WIDTH, HEIGHT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(45.0, WIDTH / float(HEIGHT), 0.1, 100.0)
    glMatrixMode(GL_MODELVIEW)

    glEnable(GL_DEPTH_TEST)
    glDepthFunc(GL_LEQUAL)
    glEnable(GL_TEXTURE_2D)
    glEnable(GL_NORMALIZE)
    glShadeModel(GL_SMOOTH)

    glClearColor(0.10, 0.12, 0.16, 1.0)

    # Pencahayaan sederhana agar tekstur dan bentuk objek terlihat.
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glLightfv(GL_LIGHT0, GL_POSITION, (4.0, 7.0, 8.0, 1.0))
    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.35, 0.35, 0.35, 1.0))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.90, 0.90, 0.90, 1.0))
    glLightfv(GL_LIGHT0, GL_SPECULAR, (0.25, 0.25, 0.25, 1.0))

    glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT, (0.8, 0.8, 0.8, 1.0))
    glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, (1.0, 1.0, 1.0, 1.0))
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (0.15, 0.15, 0.15, 1.0))
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 18.0)


def draw_cube(size=1.65):
    """Kubus dengan UV 0..1 pada setiap sisi."""
    h = size / 2.0
    faces = [
        # normal, empat titik (x,y,z), UV
        ((0, 0, 1),  [(-h,-h,h),(h,-h,h),(h,h,h),(-h,h,h)]),
        ((0, 0,-1),  [(h,-h,-h),(-h,-h,-h),(-h,h,-h),(h,h,-h)]),
        ((1, 0, 0),  [(h,-h,h),(h,-h,-h),(h,h,-h),(h,h,h)]),
        ((-1,0, 0),  [(-h,-h,-h),(-h,-h,h),(-h,h,h),(-h,h,-h)]),
        ((0, 1, 0),  [(-h,h,h),(h,h,h),(h,h,-h),(-h,h,-h)]),
        ((0,-1, 0),  [(-h,-h,-h),(h,-h,-h),(h,-h,h),(-h,-h,h)]),
    ]
    uv = [(0,0),(1,0),(1,1),(0,1)]
    glBegin(GL_QUADS)
    for normal, vertices in faces:
        glNormal3f(*normal)
        for (x,y,z), (u,v) in zip(vertices, uv):
            glTexCoord2f(u, v)
            glVertex3f(x, y, z)
    glEnd()


def draw_sphere(radius=0.92):
    quad = gluNewQuadric()
    gluQuadricTexture(quad, GL_TRUE)
    gluQuadricNormals(quad, GLU_SMOOTH)
    gluSphere(quad, radius, 28, 20)
    gluDeleteQuadric(quad)


def draw_cylinder(radius=0.62, height=1.75):
    quad = gluNewQuadric()
    gluQuadricTexture(quad, GL_TRUE)
    gluQuadricNormals(quad, GLU_SMOOTH)
    # Sisi silinder; koordinat S berulang beberapa kali agar tekstur terbaca.
    gluQuadricTexture(quad, GL_TRUE)
    gluCylinder(quad, radius, radius, height, 32, 4)
    # Tutup bawah dan atas.
    glPushMatrix()
    glRotatef(180, 1, 0, 0)
    disk = gluNewQuadric()
    gluQuadricTexture(disk, GL_TRUE)
    gluDisk(disk, 0, radius, 32, 1)
    gluDeleteQuadric(disk)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, 0, height)
    disk = gluNewQuadric()
    gluQuadricTexture(disk, GL_TRUE)
    gluDisk(disk, 0, radius, 32, 1)
    gluDeleteQuadric(disk)
    glPopMatrix()
    gluDeleteQuadric(quad)


def draw_cone(radius=0.72, height=1.8):
    quad = gluNewQuadric()
    gluQuadricTexture(quad, GL_TRUE)
    gluQuadricNormals(quad, GLU_SMOOTH)
    gluCylinder(quad, radius, 0.0, height, 32, 4)
    glPushMatrix()
    glRotatef(180, 1, 0, 0)
    disk = gluNewQuadric()
    gluQuadricTexture(disk, GL_TRUE)
    gluDisk(disk, 0, radius, 32, 1)
    gluDeleteQuadric(disk)
    glPopMatrix()
    gluDeleteQuadric(quad)


def bind_texture(key):
    glBindTexture(GL_TEXTURE_2D, textures[key])


def draw_floor():
    glDisable(GL_TEXTURE_2D)
    glDisable(GL_LIGHTING)
    glColor3f(0.20, 0.22, 0.26)
    glBegin(GL_QUADS)
    glVertex3f(-5.8, -1.25, -4.0)
    glVertex3f(5.8, -1.25, -4.0)
    glVertex3f(5.8, -1.25, 4.0)
    glVertex3f(-5.8, -1.25, 4.0)
    glEnd()
    glEnable(GL_LIGHTING)
    glEnable(GL_TEXTURE_2D)


def draw_scene():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    gluLookAt(0, 3.2, zoom, 0, 0, 0, 0, 1, 0)

    glRotatef(rotation_x, 1, 0, 0)
    glRotatef(rotation_y, 0, 1, 0)

    draw_floor()

    # Kubus kayu
    glPushMatrix()
    glTranslatef(-3.0, -0.15, 0.0)
    glRotatef(22, 0, 1, 0)
    bind_texture("kayu")
    draw_cube()
    glPopMatrix()

    # Bola bata
    glPushMatrix()
    glTranslatef(-1.0, -0.15, 0.0)
    bind_texture("bata")
    draw_sphere()
    glPopMatrix()

    # Silinder batu
    glPushMatrix()
    glTranslatef(1.15, -1.0, 0.0)
    glRotatef(-90, 1, 0, 0)
    bind_texture("batu")
    draw_cylinder()
    glPopMatrix()

    # Kerucut kain
    glPushMatrix()
    glTranslatef(3.25, -1.0, 0.0)
    glRotatef(-90, 1, 0, 0)
    bind_texture("kain")
    draw_cone()
    glPopMatrix()

    glBindTexture(GL_TEXTURE_2D, 0)
    pygame.display.flip()


def main():
    global rotation_x, rotation_y, zoom, dragging, last_mouse

    pygame.init()
    pygame.display.set_caption("Praktikum 2 - Texture Mapping")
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
                    rotation_x, rotation_y, zoom = 18.0, -25.0, 10.5
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    dragging = True
                    last_mouse = event.pos
                elif event.button == 4:
                    zoom = max(6.0, zoom - 0.5)
                elif event.button == 5:
                    zoom = min(16.0, zoom + 0.5)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = False
            elif event.type == pygame.MOUSEMOTION and dragging:
                dx = event.pos[0] - last_mouse[0]
                dy = event.pos[1] - last_mouse[1]
                rotation_y += dx * 0.5
                rotation_x += dy * 0.5
                last_mouse = event.pos

        draw_scene()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
