import math
import sys

import pygame
from pygame.locals import DOUBLEBUF, OPENGL, QUIT, KEYDOWN, K_ESCAPE, K_r
from OpenGL.GL import *
from OpenGL.GLU import *


# ----------------------------- KONFIGURASI -----------------------------

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 650
FPS_LIMIT = 30

CAMERA_DISTANCE = 10.8
CAMERA_ROT_X = 17.0
CAMERA_ROT_Y = -18.0

LIGHT_POSITION = ( -3.5, 7.0, 5.0, 1.0 )


# ----------------------------- MATERIAL -------------------------------

def set_material(ambient, diffuse, specular, shininess):
    """Mengatur properti material OpenGL."""
    glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT, ambient)
    glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, diffuse)
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, specular)
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, shininess)


def setup_lighting():
    """Pencahayaan sederhana dengan satu sumber cahaya utama dan fill light."""
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)
    glEnable(GL_NORMALIZE)

    glLightfv(GL_LIGHT0, GL_POSITION, LIGHT_POSITION)
    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.22, 0.22, 0.24, 1.0))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.95, 0.91, 0.84, 1.0))
    glLightfv(GL_LIGHT0, GL_SPECULAR, (1.0, 1.0, 1.0, 1.0))

    glLightfv(GL_LIGHT1, GL_POSITION, (4.0, 3.5, -4.0, 1.0))
    glLightfv(GL_LIGHT1, GL_AMBIENT, (0.06, 0.07, 0.10, 1.0))
    glLightfv(GL_LIGHT1, GL_DIFFUSE, (0.30, 0.38, 0.55, 1.0))
    glLightfv(GL_LIGHT1, GL_SPECULAR, (0.18, 0.20, 0.28, 1.0))

    glLightModeli(GL_LIGHT_MODEL_LOCAL_VIEWER, GL_TRUE)
    glLightModeli(GL_LIGHT_MODEL_TWO_SIDE, GL_TRUE)


# ----------------------------- GEOMETRI --------------------------------

def make_quadric():
    quad = gluNewQuadric()
    gluQuadricNormals(quad, GLU_SMOOTH)
    gluQuadricOrientation(quad, GLU_OUTSIDE)
    return quad


def draw_sphere(quad, radius=0.72):
    gluSphere(quad, radius, 36, 24)


def draw_cube(size=1.35):
    """Kubus dengan normal per sisi."""
    h = size / 2.0
    faces = [
        ((0, 0, 1),  [(-h,-h,h), (h,-h,h), (h,h,h), (-h,h,h)]),
        ((0, 0,-1),  [(h,-h,-h), (-h,-h,-h), (-h,h,-h), (h,h,-h)]),
        ((1, 0, 0),  [(h,-h,h), (h,-h,-h), (h,h,-h), (h,h,h)]),
        ((-1,0, 0),  [(-h,-h,-h), (-h,-h,h), (-h,h,h), (-h,h,-h)]),
        ((0, 1, 0),  [(-h,h,h), (h,h,h), (h,h,-h), (-h,h,-h)]),
        ((0,-1, 0),  [(-h,-h,-h), (h,-h,-h), (h,-h,h), (-h,-h,h)]),
    ]

    glBegin(GL_QUADS)
    for normal, vertices in faces:
        glNormal3f(*normal)
        for vertex in vertices:
            glVertex3f(*vertex)
    glEnd()


def draw_wood_cylinder(radius=0.59, height=1.55, segments=48):
    """
    Silinder kayu dengan variasi warna tipis pada beberapa pita vertikal.
    Ini merupakan variasi warna geometri, bukan file tekstur eksternal.
    """
    bands = 18
    glBegin(GL_QUADS)
    for i in range(segments):
        a1 = 2.0 * math.pi * i / segments
        a2 = 2.0 * math.pi * (i + 1) / segments
        mid = (a1 + a2) * 0.5

        grain = 0.035 * math.sin(mid * 13.0) + 0.018 * math.sin(mid * 29.0)
        for j in range(bands):
            y0 = height * j / bands
            y1 = height * (j + 1) / bands
            shade = 1.0 + grain + 0.018 * math.sin(j * 1.7)
            color = (
                min(1.0, 0.48 * shade),
                min(1.0, 0.25 * shade),
                min(1.0, 0.105 * shade),
                1.0
            )
            glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT, (0.20, 0.095, 0.035, 1.0))
            glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, color)
            glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (0.10, 0.07, 0.04, 1.0))
            glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 12.0)

            x1, z1 = radius * math.cos(a1), radius * math.sin(a1)
            x2, z2 = radius * math.cos(a2), radius * math.sin(a2)
            glNormal3f(math.cos(mid), 0.0, math.sin(mid))
            glVertex3f(x1, y0, z1)
            glVertex3f(x2, y0, z2)
            glVertex3f(x2, y1, z2)
            glVertex3f(x1, y1, z1)
    glEnd()

    # Tutup atas dan bawah
    set_material((0.20, 0.095, 0.035, 1), (0.43, 0.22, 0.09, 1),
                 (0.08, 0.05, 0.03, 1), 10)
    quad = make_quadric()
    glPushMatrix()
    glRotatef(-90, 1, 0, 0)
    gluDisk(quad, 0, radius, segments, 1)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, height, 0)
    glRotatef(-90, 1, 0, 0)
    gluDisk(quad, 0, radius, segments, 1)
    glPopMatrix()
    gluDeleteQuadric(quad)


def draw_cone(quad, radius=0.66, height=1.65):
    """Kerucut dengan alas tertutup."""
    gluCylinder(quad, radius, 0.0, height, 40, 12)
    glPushMatrix()
    glRotatef(180, 1, 0, 0)
    gluDisk(quad, 0.0, radius, 40, 1)
    glPopMatrix()


# ----------------------------- LANTAI ----------------------------------

def draw_floor():
    glDisable(GL_LIGHTING)

    # Bidang lantai abu-abu gelap
    glColor3f(0.105, 0.12, 0.15)
    glBegin(GL_QUADS)
    glVertex3f(-8, -0.025, -5)
    glVertex3f( 8, -0.025, -5)
    glVertex3f( 8, -0.025,  5)
    glVertex3f(-8, -0.025,  5)
    glEnd()

    # Garis grid tipis sebagai penanda ruang
    glColor3f(0.16, 0.18, 0.22)
    glLineWidth(1.0)
    glBegin(GL_LINES)
    for x in range(-8, 9):
        glVertex3f(x, -0.018, -5)
        glVertex3f(x, -0.018, 5)
    for z in range(-5, 6):
        glVertex3f(-8, -0.018, z)
        glVertex3f(8, -0.018, z)
    glEnd()

    glEnable(GL_LIGHTING)


def draw_shadow(x, z, radius_x, radius_z, alpha=0.20):
    """Bayangan oval transparan sederhana di lantai."""
    glDisable(GL_LIGHTING)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glDepthMask(GL_FALSE)

    glColor4f(0.015, 0.02, 0.03, alpha)
    glBegin(GL_TRIANGLE_FAN)
    glVertex3f(x, -0.008, z)
    for i in range(49):
        angle = 2.0 * math.pi * i / 48
        glVertex3f(
            x + math.cos(angle) * radius_x,
            -0.008,
            z + math.sin(angle) * radius_z
        )
    glEnd()

    glDepthMask(GL_TRUE)
    glDisable(GL_BLEND)
    glEnable(GL_LIGHTING)


# ----------------------------- OBJEK -----------------------------------

def draw_matte_sphere(quad, x, z):
    draw_shadow(x, z, 0.82, 0.48, 0.24)
    glPushMatrix()
    glTranslatef(x, 0.73, z)
    set_material(
        (0.22, 0.025, 0.035, 1.0),
        (0.85, 0.055, 0.075, 1.0),
        (0.12, 0.08, 0.08, 1.0),
        10.0
    )
    draw_sphere(quad, 0.73)
    glPopMatrix()


def draw_metal_sphere(quad, x, z):
    draw_shadow(x, z, 0.82, 0.48, 0.25)
    glPushMatrix()
    glTranslatef(x, 0.73, z)
    set_material(
        (0.20, 0.21, 0.23, 1.0),
        (0.48, 0.51, 0.56, 1.0),
        (1.0, 1.0, 1.0, 1.0),
        100.0
    )
    draw_sphere(quad, 0.73)
    glPopMatrix()


def draw_glass_cube(x, z):
    draw_shadow(x, z, 0.82, 0.50, 0.20)

    glPushMatrix()
    glTranslatef(x, 0.70, z)

    # Permukaan transparan
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glDepthMask(GL_FALSE)

    set_material(
        (0.10, 0.16, 0.19, 0.30),
        (0.55, 0.78, 0.88, 0.24),
        (0.90, 0.97, 1.0, 0.55),
        90.0
    )
    draw_cube(1.35)

    glDepthMask(GL_TRUE)
    glDisable(GL_BLEND)

    # Garis tepi untuk memperjelas bentuk kaca
    glDisable(GL_LIGHTING)
    glColor3f(0.72, 0.88, 0.96)
    glLineWidth(2.0)
    h = 0.675
    vertices = [
        (-h,-h,-h), (h,-h,-h), (h,h,-h), (-h,h,-h),
        (-h,-h,h),  (h,-h,h),  (h,h,h),  (-h,h,h)
    ]
    edges = [
        (0,1),(1,2),(2,3),(3,0),
        (4,5),(5,6),(6,7),(7,4),
        (0,4),(1,5),(2,6),(3,7)
    ]
    glBegin(GL_LINES)
    for a, b in edges:
        glVertex3f(*vertices[a])
        glVertex3f(*vertices[b])
    glEnd()
    glEnable(GL_LIGHTING)

    glPopMatrix()


def draw_wood_object(x, z):
    draw_shadow(x, z, 0.75, 0.48, 0.23)
    glPushMatrix()
    glTranslatef(x, 0.0, z)
    draw_wood_cylinder()
    glPopMatrix()


def draw_glossy_cone(quad, x, z):
    draw_shadow(x, z, 0.78, 0.48, 0.24)
    glPushMatrix()
    glTranslatef(x, 0.0, z)
    glRotatef(-90, 1, 0, 0)

    set_material(
        (0.015, 0.035, 0.22, 1.0),
        (0.035, 0.16, 0.90, 1.0),
        (0.85, 0.90, 1.0, 1.0),
        85.0
    )
    draw_cone(quad, 0.66, 1.65)
    glPopMatrix()


# ----------------------------- TEKS HUD --------------------------------

def draw_text(x, y, text, font, color=(235, 239, 245)):
    surface = font.render(text, True, color)
    data = pygame.image.tostring(surface, "RGBA", True)
    glWindowPos2d(x, y)
    glDrawPixels(surface.get_width(), surface.get_height(),
                 GL_RGBA, GL_UNSIGNED_BYTE, data)


def draw_hud(font, small_font):
    """Label sederhana di bagian bawah jendela."""
    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)

    # Panel bawah
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glColor4f(0.035, 0.045, 0.065, 0.90)
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(WINDOW_WIDTH, 0)
    glVertex2f(WINDOW_WIDTH, 66)
    glVertex2f(0, 66)
    glEnd()

    glColor3f(0.35, 0.62, 0.90)
    glBegin(GL_QUADS)
    glVertex2f(0, 65)
    glVertex2f(WINDOW_WIDTH, 65)
    glVertex2f(WINDOW_WIDTH, 67)
    glVertex2f(0, 67)
    glEnd()

    draw_text(18, 42, "PRAKTIKUM 1 - MATERIAL DAN WARNA OBJEK", font)
    draw_text(18, 18, "Drag: rotasi  |  Scroll: zoom  |  R: reset  |  ESC: keluar",
              small_font, (185, 198, 215))

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)


# ----------------------------- RENDER ----------------------------------

def setup_opengl():
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(42.0, WINDOW_WIDTH / float(WINDOW_HEIGHT), 0.1, 60.0)
    glMatrixMode(GL_MODELVIEW)

    glEnable(GL_DEPTH_TEST)
    glDepthFunc(GL_LEQUAL)
    glShadeModel(GL_SMOOTH)
    # Material dikendalikan melalui glMaterial; color material tidak diaktifkan.
    glClearColor(0.055, 0.065, 0.085, 1.0)

    setup_lighting()


def render_scene(quad, font, small_font, camera_x, camera_y, distance):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    gluLookAt(
        0.0, 3.7, distance,
        0.0, 0.65, 0.0,
        0.0, 1.0, 0.0
    )

    glRotatef(camera_x, 1, 0, 0)
    glRotatef(camera_y, 0, 1, 0)

    draw_floor()

    # Bayangan digambar sebelum objek
    draw_matte_sphere(quad, -3.15, 0.0)
    draw_metal_sphere(quad, -1.55, 0.0)
    draw_glass_cube(0.15, 0.0)
    draw_wood_object(1.95, 0.0)
    draw_glossy_cone(quad, 3.55, 0.0)

    draw_hud(font, small_font)


def main():
    global CAMERA_DISTANCE, CAMERA_ROT_X, CAMERA_ROT_Y

    pygame.init()
    pygame.display.set_caption("Praktikum 1 - Material dan Warna Objek")

    pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)
    pygame.display.gl_set_attribute(pygame.GL_DOUBLEBUFFER, 1)

    pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), DOUBLEBUF | OPENGL)

    setup_opengl()

    quad = make_quadric()
    font = pygame.font.SysFont("Arial", 20, bold=True)
    small_font = pygame.font.SysFont("Arial", 15)

    clock = pygame.time.Clock()
    camera_x = CAMERA_ROT_X
    camera_y = CAMERA_ROT_Y
    distance = CAMERA_DISTANCE

    dragging = False
    last_mouse = (0, 0)
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == QUIT:
                running = False

            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    running = False
                elif event.key == K_r:
                    camera_x = CAMERA_ROT_X
                    camera_y = CAMERA_ROT_Y
                    distance = CAMERA_DISTANCE

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    dragging = True
                    last_mouse = event.pos
                elif event.button == 4:
                    distance = max(7.0, distance - 0.45)
                elif event.button == 5:
                    distance = min(16.0, distance + 0.45)

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    dragging = False

            elif event.type == pygame.MOUSEMOTION and dragging:
                mx, my = event.pos
                dx = mx - last_mouse[0]
                dy = my - last_mouse[1]
                camera_y += dx * 0.45
                camera_x = max(-5.0, min(55.0, camera_x + dy * 0.35))
                last_mouse = event.pos

        render_scene(quad, font, small_font, camera_x, camera_y, distance)
        pygame.display.flip()
        clock.tick(FPS_LIMIT)

    gluDeleteQuadric(quad)
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
