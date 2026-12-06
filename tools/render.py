"""Draw the 5 December 2026 world front page to entry.png (1024 x 1024).

Run locally with Pillow:  python tools/render.py [out.png]
Everything is drawn at 2x and downsampled, so lines and text are smooth.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stories as ST  # noqa: E402
import worldmap  # noqa: E402

S = 2                      # supersampling factor
W = H = 1024
FONT_DIR = "/usr/share/fonts/truetype/liberation"

INK = (24, 28, 38)
PAPER = (250, 247, 240)
NAVY = (18, 32, 58)
MUTED = (88, 92, 104)
RED = (196, 30, 36)
STATUS = {
    "CONFIRMED": (26, 122, 62),
    "REPORTED": (36, 92, 170),
    "OFFICIAL": (104, 70, 150),
    "CLAIM": (204, 104, 0),
}

_fonts = {}
PROBLEMS = []


def font(kind, size):
    names = {"b": "LiberationSans-Bold.ttf", "r": "LiberationSans-Regular.ttf",
             "nb": "LiberationSansNarrow-Bold.ttf", "nr": "LiberationSansNarrow-Regular.ttf",
             "sb": "LiberationSerif-Bold.ttf"}
    key = (kind, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(os.path.join(FONT_DIR, names[kind]), int(size * S))
    return _fonts[key]


class Canvas:
    def __init__(self, w=W, h=H):
        self.img = Image.new("RGB", (round(w * S), round(h * S)), PAPER)
        self.d = ImageDraw.Draw(self.img)

    # all coordinates in 1024-space
    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=1, r=0):
        box = [x0 * S, y0 * S, x1 * S, y1 * S]
        if r:
            self.d.rounded_rectangle(box, radius=r * S, fill=fill, outline=outline, width=int(width * S))
        else:
            self.d.rectangle(box, fill=fill, outline=outline, width=int(width * S))

    def poly(self, pts, fill=None, outline=None, width=1):
        p = [(x * S, y * S) for x, y in pts]
        self.d.polygon(p, fill=fill, outline=outline, width=int(width * S) if outline else 0)

    def line(self, pts, fill, width=1):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=max(1, int(width * S)), joint="curve")

    def ellipse(self, x0, y0, x1, y1, fill=None, outline=None, width=1):
        self.d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=fill, outline=outline, width=int(width * S))

    def circle(self, cx, cy, r, fill=None, outline=None, width=1):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, fill, outline, width)

    def text(self, x, y, s, f, fill=INK, anchor="la"):
        self.d.text((x * S, y * S), s, font=f, fill=fill, anchor=anchor)

    def tw(self, s, f):
        return self.d.textlength(s, font=f) / S


# --------------------------------------------------------------------------- scenes
class Box:
    """Maps unit coordinates (0..1) inside a picture box to the page."""

    def __init__(self, c, x, y, w, h):
        self.c, self.x, self.y, self.w, self.h = c, x, y, w, h

    def p(self, u, v):
        return (self.x + u * self.w, self.y + v * self.h)

    def poly(self, pts, fill, outline=None, width=1):
        self.c.poly([self.p(u, v) for u, v in pts], fill=fill, outline=outline, width=width)

    def rect(self, u0, v0, u1, v1, fill, outline=None, width=1):
        a, b = self.p(u0, v0), self.p(u1, v1)
        self.c.rect(a[0], a[1], b[0], b[1], fill=fill, outline=outline, width=width)

    def line(self, pts, fill, width=1):
        self.c.line([self.p(u, v) for u, v in pts], fill=fill, width=width)

    def circ(self, u, v, r, fill, outline=None, width=1):
        cx, cy = self.p(u, v)
        rr = r * self.h
        self.c.circle(cx, cy, rr, fill=fill, outline=outline, width=width)

    def oval(self, u0, v0, u1, v1, fill):
        a, b = self.p(u0, v0), self.p(u1, v1)
        self.c.ellipse(a[0], a[1], b[0], b[1], fill=fill)

    def sky(self, top, bottom, v1=1.0):
        steps = 24
        for i in range(steps):
            t = i / (steps - 1)
            col = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
            self.rect(0, v1 * i / steps, 1, v1 * (i + 1) / steps + 0.002, col)


def person(b, u, v, hgt, col, arms=None):
    """A simple standing figure, feet at (u, v), height hgt (unit of box height)."""
    hr = hgt * 0.12
    b.circ(u, v - hgt + hr, hr, col)
    bw = hgt * 0.22 * b.h / b.w
    b.poly([(u - bw, v - hgt + 2.1 * hr), (u + bw, v - hgt + 2.1 * hr), (u + bw * 0.8, v - hgt * 0.45),
            (u - bw * 0.8, v - hgt * 0.45)], col)
    b.line([(u - bw * 0.45, v - hgt * 0.46), (u - bw * 0.55, v)], col, width=max(2, b.h * hgt * 0.07))
    b.line([(u + bw * 0.45, v - hgt * 0.46), (u + bw * 0.55, v)], col, width=max(2, b.h * hgt * 0.07))
    if arms:
        b.line([(u, v - hgt * 0.72), arms], col, width=max(2, b.h * hgt * 0.05))


def smoke(b, u, v, size, col=(90, 90, 96), n=5, drift=0.08):
    for i in range(n):
        t = i / max(1, n - 1)
        r = size * (0.6 + 0.9 * t)
        b.circ(u + drift * t, v - size * 2.2 * t, r, col)


def flames(b, u, v, s):
    b.poly([(u - s * 0.5, v), (u - s * 0.25, v - s * 1.2), (u, v - s * 0.7), (u + s * 0.2, v - s * 1.6),
            (u + s * 0.5, v)], (236, 92, 24))
    b.poly([(u - s * 0.25, v), (u - s * 0.05, v - s * 0.8), (u + s * 0.25, v)], (255, 200, 60))


def scene_forthood(b):
    b.sky((236, 196, 150), (250, 228, 196), 0.72)
    b.rect(0, 0.72, 1, 1, (164, 146, 110))
    # base building and gate sign
    b.rect(0.05, 0.42, 0.62, 0.74, (196, 178, 150), outline=(120, 104, 84))
    for i in range(6):
        b.rect(0.08 + i * 0.09, 0.50, 0.13 + i * 0.09, 0.60, (120, 130, 150))
    b.rect(0.20, 0.30, 0.48, 0.40, (40, 70, 40))
    b.c.text(b.p(0.34, 0.35)[0], b.p(0.34, 0.35)[1], "FORT HOOD", font("b", 11), fill=(255, 255, 255), anchor="mm")
    b.line([(0.20, 0.40), (0.20, 0.44)], (60, 60, 60), 2)
    b.line([(0.48, 0.40), (0.48, 0.44)], (60, 60, 60), 2)
    # flag at half-staff
    b.line([(0.78, 0.18), (0.78, 0.76)], (80, 80, 80), 2.5)
    fx, fy = 0.79, 0.36
    for i in range(7):
        col = RED if i % 2 == 0 else (255, 255, 255)
        b.rect(fx, fy + i * 0.022, fx + 0.17, fy + (i + 1) * 0.022, col)
    b.rect(fx, fy, fx + 0.075, fy + 0.077, (30, 50, 120))
    # line of riflemen at port arms
    for i in range(5):
        u = 0.12 + i * 0.105
        person(b, u, 0.95, 0.30, (52, 62, 44))
        b.line([(u - 0.02, 0.86), (u + 0.035, 0.70)], (30, 30, 30), 2)


def scene_ukraine(b):
    b.sky((14, 20, 44), (60, 48, 70), 0.78)
    # missile streaks
    for u0, v0, u1, v1 in [(0.05, 0.02, 0.32, 0.40), (0.40, 0.0, 0.55, 0.30), (0.95, 0.04, 0.72, 0.36)]:
        b.line([(u0, v0), (u1, v1)], (255, 214, 120), 2.2)
        b.circ(u1, v1, 0.025, (255, 240, 180))
    b.circ(0.55, 0.30, 0.07, (255, 170, 60))
    b.circ(0.55, 0.30, 0.04, (255, 236, 160))
    # apartment blocks, one burning
    for u, top in [(0.04, 0.38), (0.20, 0.30), (0.33, 0.44)]:
        b.rect(u, top, u + 0.13, 0.66, (70, 74, 92))
        for r in range(int((0.64 - top) / 0.06)):
            for k in range(3):
                lit = (r + k + int(u * 10)) % 3 == 0
                b.rect(u + 0.015 + k * 0.04, top + 0.03 + r * 0.06, u + 0.04 + k * 0.04, top + 0.06 + r * 0.06,
                       (250, 210, 110) if lit else (40, 44, 60))
    smoke(b, 0.27, 0.32, 0.05, (110, 100, 104), 4, 0.06)
    flames(b, 0.265, 0.36, 0.09)
    # the Kaniv dam across the Dnipro
    b.rect(0, 0.66, 1, 1, (40, 80, 120))
    b.rect(0.48, 0.60, 1.0, 0.70, (150, 150, 146))
    for i in range(7):
        b.rect(0.50 + i * 0.07, 0.70, 0.53 + i * 0.07, 0.82, (130, 130, 126))
    for i in range(6):
        b.rect(0.535 + i * 0.07, 0.72, 0.565 + i * 0.07, 0.96, (200, 224, 240))
    b.circ(0.78, 0.60, 0.07, (255, 150, 50))
    smoke(b, 0.80, 0.52, 0.04, (90, 86, 90), 4, 0.05)


def scene_rekodiq(b):
    b.sky((180, 206, 226), (236, 222, 196), 0.6)
    b.poly([(0, 0.6), (0.15, 0.30), (0.32, 0.55), (0.5, 0.24), (0.7, 0.52), (0.86, 0.32), (1, 0.5), (1, 0.62),
            (0, 0.62)], (150, 116, 84))
    b.rect(0, 0.6, 1, 1, (204, 172, 124))
    # mine headframe + camp
    b.line([(0.12, 0.70), (0.20, 0.30), (0.28, 0.70)], (70, 70, 76), 3)
    b.line([(0.16, 0.50), (0.24, 0.50)], (70, 70, 76), 2)
    b.circ(0.20, 0.30, 0.04, (70, 70, 76))
    for i in range(3):
        b.rect(0.34 + i * 0.13, 0.58, 0.45 + i * 0.13, 0.72, (226, 226, 220), outline=(120, 120, 120))
        b.rect(0.34 + i * 0.13, 0.555, 0.45 + i * 0.13, 0.585, (60, 110, 160))
    smoke(b, 0.56, 0.52, 0.045, (110, 108, 110), 4, 0.07)
    # soldiers advancing
    for i, u in enumerate([0.70, 0.80, 0.90]):
        person(b, u, 0.96, 0.30, (70, 84, 56), arms=(u - 0.07, 0.78))
    # truck
    b.rect(0.06, 0.78, 0.30, 0.90, (232, 180, 40))
    b.rect(0.24, 0.73, 0.33, 0.90, (220, 160, 30))
    b.circ(0.11, 0.92, 0.04, (40, 40, 40))
    b.circ(0.27, 0.92, 0.04, (40, 40, 40))


def scene_tunnel(b):
    b.sky((150, 160, 172), (196, 196, 196), 0.5)
    b.poly([(0, 0.18), (0.3, 0.06), (0.7, 0.10), (1, 0.22), (1, 0.75), (0, 0.75)], (82, 110, 70))
    b.oval(0.22, 0.28, 0.78, 1.10, (60, 60, 64))
    b.oval(0.27, 0.36, 0.73, 1.10, (20, 18, 20))
    flames(b, 0.40, 0.80, 0.16)
    flames(b, 0.58, 0.80, 0.20)
    smoke(b, 0.48, 0.40, 0.08, (70, 70, 74), 4, -0.10)
    b.rect(0, 0.80, 1, 1, (90, 90, 94))
    b.line([(0, 0.90), (1, 0.90)], (230, 210, 80), 2)
    # bus silhouette
    b.rect(0.68, 0.70, 0.98, 0.86, (60, 90, 140))
    for i in range(4):
        b.rect(0.70 + i * 0.07, 0.72, 0.75 + i * 0.07, 0.77, (180, 210, 230))


def scene_tankers(b):
    b.sky((246, 186, 120), (250, 220, 170), 0.55)
    b.rect(0, 0.55, 1, 1, (40, 96, 130))
    for u, v, s in [(0.05, 0.70, 0.40), (0.55, 0.62, 0.36)]:
        b.poly([(u, v), (u + s, v), (u + s * 0.92, v + 0.12), (u + s * 0.06, v + 0.12)], (120, 40, 36))
        b.rect(u + s * 0.75, v - 0.12, u + s * 0.92, v, (230, 230, 226))
        b.rect(u + s * 0.1, v - 0.03, u + s * 0.7, v, (90, 90, 90))
    flames(b, 0.22, 0.70, 0.16)
    smoke(b, 0.24, 0.50, 0.06, (60, 56, 60), 4, 0.1)
    flames(b, 0.68, 0.62, 0.12)
    smoke(b, 0.70, 0.46, 0.05, (70, 66, 70), 4, 0.1)
    b.c.text(b.p(0.88, 0.20)[0], b.p(0.88, 0.20)[1], "?", font("b", 26), fill=(150, 40, 30), anchor="mm")


def scene_saudi(b):
    # Farasan island port: sea, pier, a crane, a missile strike on the pier end
    b.sky((120, 150, 200), (236, 200, 160), 0.62)
    b.rect(0, 0.62, 1, 1, (36, 100, 140))
    b.poly([(0, 0.62), (0.12, 0.48), (0.30, 0.58), (0.30, 0.64), (0, 0.66)], (210, 190, 140))
    b.rect(0.10, 0.66, 0.92, 0.74, (170, 168, 160))
    for i in range(8):
        b.rect(0.13 + i * 0.1, 0.74, 0.15 + i * 0.1, 0.90, (120, 118, 112))
    b.line([(0.34, 0.66), (0.34, 0.24), (0.58, 0.24)], (230, 160, 30), 3)
    b.line([(0.52, 0.24), (0.52, 0.50)], (60, 60, 60), 1)
    b.rect(0.48, 0.50, 0.56, 0.58, (40, 110, 160))
    b.line([(0.92, 0.0), (0.70, 0.52)], (255, 230, 170), 1.8)
    smoke(b, 0.72, 0.40, 0.07, (90, 86, 90), 4, -0.08)
    b.circ(0.70, 0.56, 0.14, (255, 150, 50))
    b.circ(0.70, 0.56, 0.08, (255, 236, 170))
    # coalition jets heading out
    for u, v in [(0.10, 0.20), (0.20, 0.12)]:
        b.poly([(u, v), (u + 0.09, v + 0.02), (u, v + 0.04)], (40, 44, 56))


def scene_doha(b):
    b.rect(0, 0, 1, 1, (232, 226, 214))
    b.rect(0, 0, 1, 0.52, (120, 26, 60))  # maroon stage wall
    b.rect(0, 0.52, 1, 0.56, (200, 180, 140))
    # panel table with speakers
    b.rect(0.08, 0.62, 0.92, 0.80, (250, 250, 250), outline=(160, 160, 160))
    for u, col in [(0.22, (40, 40, 50)), (0.42, (60, 60, 70)), (0.62, (40, 40, 50)), (0.80, (90, 70, 60))]:
        person(b, u, 0.64, 0.32, col)
        b.line([(u + 0.03, 0.62), (u + 0.05, 0.56)], (30, 30, 30), 1.5)
    b.rect(0.0, 0.84, 1, 1, (90, 60, 50))


def scene_gambia(b):
    b.rect(0, 0, 1, 1, (238, 230, 210))
    # flag stripes background
    for i, col in enumerate([(206, 17, 38), (255, 255, 255), (12, 28, 140), (255, 255, 255), (58, 119, 40)]):
        h = [0.15, 0.03, 0.12, 0.03, 0.15][i]
        v0 = sum([0.15, 0.03, 0.12, 0.03, 0.15][:i])
        b.rect(0.62, 0.06 + v0, 0.98, 0.06 + v0 + h, col)
    # voting drum with marble chute
    b.rect(0.18, 0.40, 0.52, 0.92, (200, 160, 30), outline=(120, 90, 20), width=1.5)
    b.oval(0.18, 0.34, 0.52, 0.46, (220, 180, 50))
    b.rect(0.33, 0.30, 0.37, 0.40, (80, 70, 60))
    b.rect(0.24, 0.58, 0.46, 0.70, (255, 255, 255))
    # hand dropping a marble
    b.oval(0.30, 0.06, 0.44, 0.16, (110, 70, 46))
    b.circ(0.35, 0.22, 0.04, (90, 150, 220))
    # queue of voters
    for u in [0.66, 0.78, 0.90]:
        person(b, u, 0.98, 0.34, (60, 60, 70))


def scene_knesset(b):
    b.sky((140, 186, 230), (210, 230, 244), 0.7)
    b.rect(0, 0.70, 1, 1, (200, 190, 160))
    # Knesset: long low block with columns
    b.rect(0.10, 0.42, 0.90, 0.72, (226, 216, 190))
    b.rect(0.08, 0.38, 0.92, 0.44, (210, 198, 170))
    for i in range(10):
        b.rect(0.13 + i * 0.077, 0.46, 0.16 + i * 0.077, 0.72, (170, 160, 136))
    # the scales of a 27-27 tie
    b.line([(0.5, 0.08), (0.5, 0.36)], (60, 60, 60), 2)
    b.line([(0.30, 0.12), (0.70, 0.12)], (60, 60, 60), 2)
    for u, lab in [(0.30, "27"), (0.70, "27")]:
        b.line([(u, 0.12), (u - 0.06, 0.24)], (60, 60, 60), 1)
        b.line([(u, 0.12), (u + 0.06, 0.24)], (60, 60, 60), 1)
        b.rect(u - 0.08, 0.24, u + 0.08, 0.34, (30, 60, 140))
        b.c.text(b.p(u, 0.29)[0], b.p(u, 0.29)[1], lab, font("b", 12), fill=(255, 255, 255), anchor="mm")


def scene_f1(b):
    b.sky((30, 40, 90), (220, 120, 120), 0.6)
    # hotel arch spanning the track
    b.oval(0.30, 0.18, 0.95, 0.60, (90, 130, 190))
    b.oval(0.34, 0.24, 0.91, 0.60, (40, 50, 100))
    b.rect(0, 0.55, 1, 1, (70, 70, 74))
    b.line([(0, 0.62), (1, 0.62)], (255, 255, 255), 1.5)
    # an F1 car
    b.poly([(0.12, 0.84), (0.20, 0.74), (0.62, 0.74), (0.80, 0.80), (0.86, 0.86), (0.12, 0.88)], (24, 40, 110))
    b.rect(0.08, 0.72, 0.14, 0.86, (230, 30, 40))
    b.rect(0.80, 0.82, 0.90, 0.88, (230, 30, 40))
    b.circ(0.24, 0.89, 0.07, (20, 20, 20))
    b.circ(0.70, 0.89, 0.07, (20, 20, 20))
    b.circ(0.42, 0.72, 0.035, (250, 200, 40))
    # chequered flag
    for i in range(4):
        for k in range(3):
            if (i + k) % 2 == 0:
                b.rect(0.05 + i * 0.04, 0.10 + k * 0.06, 0.09 + i * 0.04, 0.16 + k * 0.06, (255, 255, 255))
            else:
                b.rect(0.05 + i * 0.04, 0.10 + k * 0.06, 0.09 + i * 0.04, 0.16 + k * 0.06, (20, 20, 20))


def scene_burial(b):
    b.sky((176, 210, 200), (226, 238, 226), 0.6)
    b.rect(0, 0.6, 1, 1, (84, 130, 70))
    # palms
    for u in [0.08, 0.90]:
        b.line([(u, 0.62), (u + 0.02, 0.18)], (100, 76, 50), 3)
        for a in range(5):
            ang = math.pi * (0.1 + a * 0.2)
            b.line([(u + 0.02, 0.18), (u + 0.02 + 0.14 * math.cos(ang), 0.18 + 0.16 * (0.5 - math.sin(ang)))],
                   (40, 110, 50), 2.5)
    # six small coffins under a shelter
    b.poly([(0.20, 0.36), (0.50, 0.18), (0.80, 0.36)], (150, 96, 60))
    b.line([(0.24, 0.36), (0.24, 0.62)], (110, 80, 50), 2)
    b.line([(0.76, 0.36), (0.76, 0.62)], (110, 80, 50), 2)
    for i in range(6):
        u = 0.27 + i * 0.08
        b.rect(u, 0.52, u + 0.06, 0.64, (180, 120, 70), outline=(110, 70, 40))
    for u in [0.18, 0.30, 0.44, 0.58, 0.72]:
        person(b, u, 0.97, 0.30, (60, 46, 40))


def scene_nauru(b):
    b.sky((110, 180, 230), (200, 230, 246), 0.6)
    b.rect(0, 0.6, 1, 1, (40, 120, 170))
    b.oval(0.05, 0.55, 0.60, 0.75, (226, 210, 150))
    b.poly([(0.15, 0.62), (0.30, 0.46), (0.45, 0.62)], (60, 130, 70))
    # plane
    b.poly([(0.40, 0.30), (0.92, 0.18), (0.96, 0.20), (0.46, 0.34)], (240, 240, 244))
    b.poly([(0.62, 0.25), (0.72, 0.08), (0.76, 0.09), (0.70, 0.26)], (220, 220, 228))
    b.poly([(0.60, 0.27), (0.66, 0.40), (0.70, 0.40), (0.68, 0.26)], (220, 220, 228))
    # test tube with red ribbon
    b.rect(0.74, 0.46, 0.84, 0.90, (255, 255, 255), outline=(90, 90, 100), width=1.5)
    b.rect(0.745, 0.66, 0.835, 0.895, (200, 40, 50))
    b.line([(0.58, 0.70), (0.64, 0.52), (0.70, 0.70)], RED, 3)


def scene_convoy(b):
    b.sky((150, 190, 220), (220, 230, 236), 0.55)
    b.poly([(0, 0.55), (0.25, 0.32), (0.5, 0.50), (0.78, 0.30), (1, 0.48), (1, 0.6), (0, 0.6)], (90, 130, 90))
    b.rect(0, 0.6, 1, 1, (120, 116, 110))
    for u in [0.08, 0.40, 0.70]:
        b.rect(u, 0.66, u + 0.24, 0.84, (30, 30, 34))
        b.rect(u + 0.04, 0.60, u + 0.18, 0.68, (60, 70, 90))
        b.circ(u + 0.05, 0.86, 0.045, (10, 10, 10))
        b.circ(u + 0.19, 0.86, 0.045, (10, 10, 10))
    # stones in the air
    for u, v in [(0.30, 0.30), (0.48, 0.22), (0.62, 0.36), (0.20, 0.44)]:
        b.circ(u, v, 0.03, (110, 90, 70))
        b.line([(u + 0.04, v - 0.04), (u + 0.08, v - 0.08)], (110, 90, 70), 1)


SCENES = {k[6:]: v for k, v in globals().items() if k.startswith("scene_")}


def picture(c, x, y, w, h, scene, tag):
    tile = Canvas(w, h)  # own tile, so a drawing never spills past its frame
    SCENES[scene](Box(tile, 0, 0, w, h))
    c.img.paste(tile.img, (round(x * S), round(y * S)))
    c.rect(x, y, x + w, y + h, outline=(60, 60, 60), width=0.75)
    # corner tag
    f = font("b", 14)
    tw = c.tw(tag, f)
    c.rect(x + 4, y + 4, x + 12 + tw, y + 24, fill=RED, r=2)
    c.text(x + 8, y + 14, tag, f, fill=(255, 255, 255), anchor="lm")


# --------------------------------------------------------------------------- text helpers
def fit_line(c, s, f, width, label):
    if c.tw(s, f) > width + 0.5:
        PROBLEMS.append(f"too wide ({c.tw(s, f):.0f} > {width:.0f}): {label}: {s!r}")


def chip(c, x, y, status, size=14, right=False):
    f = font("b", size)
    w = c.tw(status, f) + 10
    if right:
        x = x - w
    c.rect(x, y, x + w, y + size + 5, fill=STATUS[status], r=3)
    c.text(x + 5, y + (size + 5) / 2, status, f, fill=(255, 255, 255), anchor="lm")
    return w


def num_badge(c, cx, cy, n, r=10, fill=NAVY):
    c.circle(cx, cy, r, fill=fill, outline=(255, 255, 255), width=1.2)
    c.text(cx, cy + 0.5, str(n), font("b", 13 if n < 10 else 12), fill=(255, 255, 255), anchor="mm")


def card(c, x, y, w, h, s, large):
    c.rect(x, y, x + w, y + h, fill=(255, 255, 255), outline=(196, 190, 178), width=1)
    pad = 7 if large else 5
    ph = 100 if large else 62
    picture(c, x + pad, y + pad, w - 2 * pad, ph, s["scene"], s["tag"])
    num_badge(c, x + w - pad - 13, y + pad + 13, s["n"], r=12 if large else 11)
    iw = w - 2 * pad
    ty = y + pad + ph + 4
    pf = font("nb", 15)
    fit_line(c, s["place"], pf, iw, "place")
    c.text(x + pad, ty, s["place"], pf, fill=RED)
    ty += 18
    hs = 38 if large else 26
    hf = font("nb", hs)
    for ln in s["head"]:
        fit_line(c, ln, hf, iw, "head")
        c.text(x + pad, ty, ln, hf, fill=INK)
        ty += hs + 1
    ty += 2
    bf = font("nr", 16 if large else 15)
    for ln in s["body"]:
        fit_line(c, ln, bf, iw, "body")
        c.text(x + pad, ty, ln, bf, fill=(50, 52, 60))
        ty += 18 if large else 16.5
    if large:
        ty += 2
        wf, wr = font("nb", 16), font("nr", 16)
        lab = "WHY IT MATTERS: "
        c.text(x + pad, ty, lab, wf, fill=NAVY)
        words, cur, lines = s["why"].split(), "", []
        first = iw - c.tw(lab, wf)
        for wd in words:
            t = (cur + " " + wd).strip()
            lim = first if not lines else iw
            if c.tw(t, wr) <= lim:
                cur = t
            else:
                lines.append(cur)
                cur = wd
        lines.append(cur)
        if len(lines) > 2:
            PROBLEMS.append(f"why too long: {s['why']}")
        for i, ln in enumerate(lines):
            c.text(x + pad + (c.tw(lab, wf) if i == 0 else 0), ty + i * 18, ln, wr, fill=NAVY)
    # source line (+ status chip beside it on large cards, on the picture corner on small ones)
    sf = font("nr", 15)
    sy = y + h - pad - 19
    if large:
        cw = chip(c, x + w - pad, sy, s["status"], 15, right=True)
    else:
        cw = 0
        cwid = c.tw(s["status"], font("b", 14)) + 10
        chip(c, x + w - pad - 3 - cwid, y + pad + ph - 22, s["status"], 14)
    fit_line(c, s["src"], sf, iw - cw - 4, "src")
    c.text(x + pad, sy + 1, s["src"], sf, fill=MUTED)


# --------------------------------------------------------------------------- page
def main(out):
    c = Canvas()
    stories = ST.LARGE + ST.SMALL
    n_stories = len(stories) + len(ST.ALSO)

    # title bar
    c.rect(0, 0, W, 78, fill=NAVY)
    c.text(14, 8, ST.DAY, font("b", 31), fill=(255, 255, 255))
    c.text(14 + c.tw(ST.DAY, font("b", 31)) + 12, 15, "THE WORLD IN ONE DAY", font("nb", 22), fill=(255, 196, 80))
    fit_line(c, ST.TOP_LINE, font("nr", 16), 1000, "topline")
    c.text(14, 50, ST.TOP_LINE, font("nr", 16), fill=(226, 232, 244))
    counts = [f"{n_stories} STORIES · {ST.CONTINENTS} CONTINENTS · {len(stories)} PICTURED",
              "ALL DATED 5 DEC 2026 · TIMES UTC"]
    for i, ln in enumerate(counts):
        c.text(W - 14, 10 + i * 18, ln, font("nb", 16), fill=(255, 196, 80), anchor="ra")

    # day in numbers
    y0 = 80
    c.rect(0, y0, W, y0 + 40, fill=(234, 228, 214))
    c.text(10, y0 + 12, "THE DAY IN", font("nb", 15), fill=RED, anchor="lm")
    c.text(10, y0 + 29, "NUMBERS", font("nb", 15), fill=RED, anchor="lm")
    x = 92
    cell = (W - x - 6) / len(ST.NUMBERS)
    for i, (big, l1, l2, n) in enumerate(ST.NUMBERS):
        cx = x + i * cell
        bf = font("b", 24)
        num_badge(c, cx + 9, y0 + 20, n, r=9, fill=RED)
        c.text(cx + 22, y0 + 21, big, bf, fill=NAVY, anchor="lm")
        tx = cx + 26 + c.tw(big, bf)
        fit_line(c, l1, font("nr", 15), cell - (tx - cx) - 4, "num")
        fit_line(c, l2, font("nr", 15), cell - (tx - cx) - 4, "num")
        c.text(tx, y0 + 3, l1, font("nr", 15), fill=INK)
        c.text(tx, y0 + 20, l2, font("nr", 15), fill=INK)

    # large cards
    gy = y0 + 46
    gap = 8
    lw = (W - 2 * 10 - 2 * gap) / 3
    lh = 308
    for i, s in enumerate(ST.LARGE):
        card(c, 10 + i * (lw + gap), gy, lw, lh, s, True)

    # small cards, 2 rows of 5
    sy = gy + lh + gap
    sw = (W - 2 * 10 - 4 * gap) / 5
    sh = 186
    for i, s in enumerate(ST.SMALL):
        r, k = divmod(i, 5)
        card(c, 10 + k * (sw + gap), sy + r * (sh + gap), sw, sh, s, False)

    # bottom band: map + also-on list, then the date check and the legend, full width
    by = sy + 2 * sh + gap + 2
    mw, mh = 340, 152
    worldmap.draw(c, 10, by + 2, mw, mh, [(s["n"], s["pin"]) for s in stories], num_badge)
    ax = 10 + mw + 10
    aw = W - ax - 10
    c.text(ax, by - 1, f"ALSO ON 5 DEC · {len(ST.ALSO)} MORE", font("nb", 16), fill=RED)
    colw = (aw - 10) / 2
    rows = math.ceil(len(ST.ALSO) / 2)
    lf = font("nr", 15)
    wf = font("nb", 15)
    for i, (where, what, status) in enumerate(ST.ALSO):
        col, row = divmod(i, rows)
        tx = ax + col * (colw + 10)
        ty = by + 18 + row * 16.5
        c.rect(tx, ty + 4, tx + 9, ty + 13, fill=STATUS[status])
        lab = where + ": "
        c.text(tx + 13, ty, lab, wf, fill=INK)
        fit_line(c, lab + what, lf, colw - 13, "also")
        c.text(tx + 13 + c.tw(lab, wf), ty, what, lf, fill=(40, 42, 50))
    dy = max(by + 18 + rows * 16.5, by + 2 + mh) + 3
    c.rect(10, dy - 1, W - 10, dy + 17, fill=(252, 234, 206))
    fit_line(c, ST.DATE_CHECK, font("nr", 15), W - 28, "datecheck")
    c.text(16, dy, ST.DATE_CHECK, font("nr", 15), fill=(130, 50, 10))
    ly = dy + 20
    lx = 10
    for st in ["CONFIRMED", "REPORTED", "OFFICIAL", "CLAIM"]:
        lx += chip(c, lx, ly, st, 13) + 4
    legend = ("= 2+ outlets · one outlet · official statement or data · one side, unverified.   "
              "Pictures are drawings, not photos.  Times UTC.")
    fit_line(c, legend, font("nr", 15), W - lx - 12, "legend")
    c.text(lx + 2, ly + 1, legend, font("nr", 15), fill=MUTED)
    if ly + 18 > H:
        PROBLEMS.append(f"bottom overflow {ly + 18}")
    if PROBLEMS:
        raise SystemExit("\n".join(PROBLEMS))
    img = c.img.resize((W, H), Image.LANCZOS)
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes; stories", n_stories)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "entry.png"))
