"""The JongClub rooms, one function each, built from room_kit.py. Each returns a dict:
    builder   the room shell (walls, ceiling, joinery, lamps, porcelain) ready to bake
    floor     (color hex, rug hex or None, rug half-size) for the bounce floor in the Cycles scene
    exposure  stops applied to the bake before it is saved
    pendant   (color hex, power) of the lamp over the table in the Cycles scene
    glows     soft halos the game draws over the brightest lamps: (x, y, z, size, hex)
"""
import math, os, random
from room_kit import *

A = 18.0                      # the walls stand this far from the table's centre
HW = A * math.tan(math.pi / 8)  # half the width of each of the eight walls
CEIL = 12.4
ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art')


def wall(k, a=A):
    """Frame of wall k (0 = the wall the player faces, then clockwise seen from above)."""
    yaw = k * math.pi / 4
    n = (math.sin(yaw), 0, math.cos(yaw))
    return Frame((-n[0] * a, 0, -n[2] * a), yaw)


def octagon(a=A, y=0.0):
    pts = []
    r = a / math.cos(math.pi / 8)
    for k in range(8):
        ang = math.pi / 8 + k * math.pi / 4
        pts.append((r * math.sin(ang), y, -r * math.cos(ang)))
    return pts


def corner_columns(B, shaft, metal, r=0.42, a=A, y1=CEIL - 1.1):
    """An engaged round column at each of the eight corners, on a plinth, with brass collars."""
    rr = a / math.cos(math.pi / 8) - 0.25
    for k in range(8):
        ang = math.pi / 8 + k * math.pi / 4
        x, z = rr * math.sin(ang), -rr * math.cos(ang)
        y0 = FLOOR_Y
        B.lathe(shaft, IDENT, [(0, 0), (r * 1.5, 0), (r * 1.5, 0.5), (r * 1.3, 0.62), (r * 1.3, 0.9), (r * 1.08, 1.0)], x, y0, z, 20)
        B.lathe(metal, IDENT, [(r * 1.08, 0), (r * 1.2, 0.05), (r * 1.2, 0.13), (r * 1.02, 0.18)], x, y0 + 1.0, z, 20)
        n = 14
        prof = [(r * (1.0 - 0.1 * (i / n)), 1.18 + (y1 - y0 - 1.18 - 0.75) * i / n) for i in range(n + 1)]
        B.lathe(shaft, IDENT, prof, x, y0, z, 20)
        yc = y1 - 0.75
        B.lathe(metal, IDENT, [(r * 0.9, 0), (r * 1.05, 0.05), (r * 1.05, 0.12), (r * 0.92, 0.17)], x, yc, z, 20)
        B.lathe(shaft, IDENT, [(r * 0.92, 0.17), (r * 1.0, 0.3), (r * 1.35, 0.5), (r * 1.5, 0.56), (r * 1.5, 0.75), (0, 0.75)], x, yc, z, 20, minor=True)


def coffered_ceiling(B, beam, field, metal, y=CEIL, a=A, drop=0.7, cells=3, rose=True, glow=None, bw=0.7, bosses=True):
    """A ceiling of deep coffers: the field above, a grid of beams below it, a rose over the table."""
    pts = octagon(a, y)
    B.face(field, pts, [(p[0] * 0.2, p[2] * 0.2) for p in pts], minor=True)
    span = a * 2
    step = span / cells
    for i in range(1, cells):
        c = -a + i * step
        # beams run the full width; the corners are hidden behind the cornice and columns
        ext = a - 0.2
        B.box(beam, IDENT, -ext, ext, y - drop, y, c - bw / 2, c + bw / 2, grain='x', skip='y+', minor=True)
        # the cross beams hang a hair higher: two faces in one plane would bake black where they meet
        B.box(beam, IDENT, c - bw / 2, c + bw / 2, y - drop + 0.012, y, -ext, ext, grain='z', skip='y+', minor=True)
        for j in range(1, cells if bosses else 0):
            cz = -a + j * step
            B.lathe(metal, IDENT, [(0, 0), (0.2, 0.02), (0.26, 0.08), (0.2, 0.12), (0, 0.12)], c, y - drop - 0.12, cz, 12, minor=True)
    if rose:
        prof = [(0.0, 0.0), (0.35, 0.0), (0.5, 0.06), (0.9, 0.1), (1.0, 0.16), (1.5, 0.2), (1.62, 0.28), (1.9, 0.3), (2.0, 0.4), (2.0, 0.46)]
        B.lathe(beam, IDENT, [(r, -h) for r, h in reversed(prof)], 0, y - 0.0 + 0.46 - 0.46, 0, 40, minor=True)
        B.lathe(metal, IDENT, [(0.0, -0.62), (0.16, -0.6), (0.2, -0.5), (0.1, -0.46), (0.0, -0.46)], 0, y, 0, 16, minor=True)
    if glow:
        for i in range(cells):
            for j in range(cells):
                if i == cells // 2 and j == cells // 2:
                    continue
                cx, cz = -a + (i + 0.5) * step, -a + (j + 0.5) * step
                if math.hypot(cx, cz) > a * 0.95:
                    continue
                B.area(IDENT, (cx, y - 0.05, cz), (cx, y - 5, cz), glow[0], glow[1], step * 0.6, step * 0.6)


def display_niche(B, F, x0, x1, y0, y1, depth, wood, back, shelf, metal, led, shelves, fill, led_power=26, led_color='#ffc890'):
    """A lit alcove cut into the wall: lined, shelved, with a brass edge and a hidden strip of light
    under the head and under every shelf. `fill(shelf_index, y)` dresses each shelf."""
    z1 = 0.0
    # lining: back, sides, top, bottom
    B.quad(back, F, (x0, y0, -depth), (x1, y0, -depth), (x1, y1, -depth), (x0, y1, -depth), grain='y')
    B.quad(wood, F, (x0, y0, 0), (x0, y0, -depth), (x0, y1, -depth), (x0, y1, 0), grain='y')
    B.quad(wood, F, (x1, y0, -depth), (x1, y0, 0), (x1, y1, 0), (x1, y1, -depth), grain='y')
    B.quad(wood, F, (x0, y1, -depth), (x1, y1, -depth), (x1, y1, 0), (x0, y1, 0))
    B.quad(wood, F, (x0, y0, 0), (x1, y0, 0), (x1, y0, -depth), (x0, y0, -depth))
    ys = [y0] + shelves
    for i, sy in enumerate(shelves):
        B.box(shelf, F, x0, x1, sy - 0.12, sy, -depth, -0.06, grain='x', skip='z-')
        B.box(metal, F, x0, x1, sy - 0.12, sy - 0.02, -0.06, -0.035, grain='x', skip='z-')
    tops = shelves + [y1]
    for i, base in enumerate(ys):
        top = tops[i] - (0.12 if i < len(shelves) else 0.0)
        # the strip: a thin glowing bar behind a lip, and a real light just below it
        B.box(led, F, x0 + 0.15, x1 - 0.15, top - 0.05, top - 0.02, -0.34, -0.2, grain='x')
        B.box(wood, F, x0, x1, top - 0.16, top, -0.14, -0.08, grain='x') if i == len(ys) - 1 else None
        n = max(2, int((x1 - x0) / 1.6))
        for k in range(n):
            lx = x0 + (x1 - x0) * (k + 0.5) / n
            B.light(F, (lx, top - 0.2, -0.3), led_color, led_power / n, 0.1, kind='SPOT', spot=(math.radians(150), 0.8), target=(lx, base, -depth * 0.55))
        fill(i, base)
    # the brass edge round the opening and an architrave in wood
    B.frame_rect(metal, F, x0 - 0.07, x1 + 0.07, y0 - 0.07, y1 + 0.07, 0.07, 0.0, 0.05)
    B.frame_rect(wood, F, x0 - 0.42, x1 + 0.42, y0 - 0.42, y1 + 0.42, 0.35, 0.0, 0.14,
                 profile=[(0.0, 0.0), (0.08, 0.0), (0.14, 0.06), (0.14, 0.16), (0.09, 0.22), (0.09, 0.3), (0.05, 0.35)])


def wainscot_wall(B, F, wood, field, metal, panels=5, y_rail=1.4, y_frieze=9.7, y_top=CEIL, upper=None, upper_mat=None, cut=None, door=None):
    """The dressing every club wall shares: skirting, a wainscot of fielded panels, a dado rail, the
    upper wall (plain or panelled, optionally with a hole `cut` = (x0, x1, y0, y1) left for a niche),
    a frieze with a brass line and the cornice. The wainscot stops at x = -door and door for a doorway."""
    upper_mat = upper_mat or wood
    x0, x1 = -HW, HW
    zf = 0.07
    for a, b in ((x0, -door), (door, x1)) if door else ((x0, x1),):
        baseboard(B, F, wood, a, b)
        B.quad(wood, F, (a, FLOOR_Y, 0), (b, FLOOR_Y, 0), (b, FLOOR_Y + 0.6, 0), (a, FLOOR_Y + 0.6, 0))
        panelling(B, F, wood, a, b, FLOOR_Y + 0.55, y_rail - 0.1, zf, 2 if door else panels, field, inlay=metal)
        rail(B, F, wood, a, b, y_rail)
    # the upper wall as up to four quads round the cut
    ya, yb = y_rail + 0.12, y_frieze
    if cut:
        cx0, cx1, cy0, cy1 = cut
        B.quad(upper_mat, F, (x0, ya, 0), (cx0, ya, 0), (cx0, yb, 0), (x0, yb, 0), grain='y')
        B.quad(upper_mat, F, (cx1, ya, 0), (x1, ya, 0), (x1, yb, 0), (cx1, yb, 0), grain='y')
        B.quad(upper_mat, F, (cx0, ya, 0), (cx1, ya, 0), (cx1, cy0, 0), (cx0, cy0, 0)) if cy0 > ya else None
        B.quad(upper_mat, F, (cx0, cy1, 0), (cx1, cy1, 0), (cx1, yb, 0), (cx0, yb, 0))
    else:
        B.quad(upper_mat, F, (x0, ya, 0), (x1, ya, 0), (x1, yb, 0), (x0, yb, 0), grain='y')
    if upper:
        upper(ya, yb)
    rail(B, F, wood, x0, x1, y_frieze, h=0.3, d=0.22, minor=True)
    B.quad(wood, F, (x0, y_frieze, 0), (x1, y_frieze, 0), (x1, y_top, 0), (x0, y_top, 0), minor=True)
    B.box(metal, F, x0, x1, y_frieze + 0.62, y_frieze + 0.68, 0, 0.02, grain='x', skip='z-', minor=True)
    cornice(B, F, wood, x0, x1, y_top)


def gilt_frame(B, F, metal, x0, x1, y0, y1, w=0.3, z=0.0, d=0.2):
    B.frame_rect(metal, F, x0 - w, x1 + w, y0 - w, y1 + w, w, z, z + d,
                 profile=[(z, 0.0), (z + d * 0.6, 0.0), (z + d, w * 0.2), (z + d, w * 0.38), (z + d * 0.55, w * 0.55), (z + d * 0.7, w * 0.72), (z + d * 0.7, w * 0.86), (z + d * 0.3, w)])


class Kit:
    """A room in the making: the builder, its palette and the bays every room draws on. A palette has
    wood, field, dark, metal, wall (the upper wall's covering), back (cabinet lining), led, shade,
    screen (a glowing pane), glazes (porcelain) and books."""

    def __init__(self, seed, **pal):
        self.B = Builder()
        self.rnd = random.Random(seed)
        self.glows = []
        self.__dict__.update(pal)
        self.kinds = ['meiping', 'jar', 'bottle', 'gu', 'moon']

    # -- small things
    def glow(self, F, p, size, color):
        q = F(p)
        self.glows.append((q.x, q.y, q.z, size, color))

    def sconces(self, F, xs, y=4.9, power=55, arms=2, color='#ffc98a', halo='#ffb463'):
        for x in xs:
            sconce(self.B, F, x, y, self.metal, self.shade, power=power, arms=arms, color=color)
            self.glow(F, (x, y + 0.35, 0.5), 1.5, halo)

    def pot(self, F, x, y, z, h, kind=None, glaze=None):
        vase(self.B, F, kind or self.rnd.choice(self.kinds), glaze or self.rnd.choice(self.glazes), x, y, z, h, stand=self.dark)

    def dress(self, F, **kw):
        wainscot_wall(self.B, F, self.wood, self.field, self.metal, **kw)

    # -- bays
    def bay_screen(self, F, sx=3.3, sy0=2.6, sy1=8.6, cell=0.75, console=True, halo='#ffb25c', power=220):
        B = self.B
        self.dress(F, upper_mat=self.wall, cut=(-sx, sx, sy0, sy1))
        B.quad(self.screen, F, (-sx, sy0, -0.3), (sx, sy0, -0.3), (sx, sy1, -0.3), (-sx, sy1, -0.3))
        for (a, b, c, d) in (((-sx, sy0, 0), (-sx, sy0, -0.3), (-sx, sy1, -0.3), (-sx, sy1, 0)), ((sx, sy0, -0.3), (sx, sy0, 0), (sx, sy1, 0), (sx, sy1, -0.3)),
                             ((-sx, sy1, -0.3), (sx, sy1, -0.3), (sx, sy1, 0), (-sx, sy1, 0)), ((-sx, sy0, 0), (sx, sy0, 0), (sx, sy0, -0.3), (-sx, sy0, -0.3))):
            B.quad(self.dark, F, a, b, c, d)
        lattice_fret(B, F, self.dark, -sx, sx, sy0, sy1, -0.12, cell=cell, bar=0.085, depth=0.1)
        gilt_frame(B, F, self.metal, -sx, sx, sy0, sy1, w=0.26, d=0.16)
        B.frame_rect(self.wood, F, -sx - 0.75, sx + 0.75, sy0 - 0.75, sy1 + 0.75, 0.45, 0.0, 0.16)
        B.area(F, (0, (sy0 + sy1) / 2, 0.4), (0, (sy0 + sy1) / 2, 6), halo, power, sx * 1.6, (sy1 - sy0) * 0.8)
        self.glow(F, (0, (sy0 + sy1) / 2, 0), sx * 2.2, halo)
        if console:
            console_table(B, F, 0, 6.2, self.dark, self.metal, y_top=1.0, d=1.25, z=0.2)
            self.pot(F, -2.2, 1.0, 0.85, 1.5, 'jar')
            vase(B, F, 'bowl', self.glazes[1], 0.0, 1.0, 0.85, 1.0, stand=self.dark)
            self.pot(F, 2.2, 1.0, 0.85, 1.6, 'meiping')

    def bay_cabinet(self, F, big=False, nx=3.4, ny0=2.0, ny1=8.9, dp=1.35, shelves=(4.3, 6.6), led_power=26, fill=None, led_color='#ffc890'):
        rnd = self.rnd
        self.dress(F, cut=(-nx, nx, ny0, ny1))
        def default(i, y):
            n = 2 if (i % 2 == 0) == big else 3
            for k in range(n):
                x = -nx + 2 * nx * (k + 0.5) / n + rnd.uniform(-0.15, 0.15)
                self.pot(F, x, y, -dp * 0.5 + rnd.uniform(-0.1, 0.1), rnd.uniform(1.5, 1.85) if n == 2 else rnd.uniform(1.2, 1.6))
        display_niche(self.B, F, -nx, nx, ny0, ny1, dp, self.wood, self.back, self.dark, self.metal, self.led, list(shelves), fill or default, led_power=led_power, led_color=led_color)

    def bay_library(self, F, nx=3.4, ny0=2.0, ny1=8.9, dp=1.2):
        B, rnd = self.B, self.rnd
        def fill(i, y):
            if i == 1:
                book_row(B, F, -nx + 0.15, -0.6, y, -dp + 0.1, 0.8, self.books, rnd)
                self.pot(F, 1.6, y, -dp * 0.5, 1.3)
            else:
                book_row(B, F, -nx + 0.15, -nx + 2.6, y, -dp + 0.1, 0.8, self.books, rnd)
                book_row(B, F, nx - 2.9, nx - 0.15, y, -dp + 0.1, 0.8, self.books, rnd)
                vase(B, F, 'bowl' if i == 0 else 'bottle', rnd.choice(self.glazes), 0.0, y, -dp * 0.5, 0.8 if i == 0 else 1.2, stand=self.dark)
        self.bay_cabinet(F, nx=nx, ny0=ny0, ny1=ny1, dp=dp, led_power=20, fill=fill)

    def bay_picture(self, F, img, name, px=3.5, py0=3.3, py1=8.1, lamp_glaze=None, panels=True, console=True, emit=0.0):
        B = self.B
        def upper(ya, yb):
            if panels:
                for (a, b) in ((-HW + 0.5, -px - 1.0), (px + 1.0, HW - 0.5)):
                    raised_panel(B, F, self.wood, a, b, ya + 0.5, yb - 0.5, 0.0, self.field, depth=0.08, inlay=self.metal)
        self.dress(F, upper=upper, upper_mat=self.wood if panels else self.wall)
        pic = mat_image(name, os.path.join(ART, img), rough=0.85, emit=emit)
        B.quad(pic, F, (-px, py0, 0.05), (px, py0, 0.05), (px, py1, 0.05), (-px, py1, 0.05), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        gilt_frame(B, F, self.metal, -px, px, py0, py1, w=0.34, z=0.0, d=0.22)
        for sx in (-1.2, 1.2):
            B.tube(self.metal, F, [(sx, py1 + 0.5, 0.0), (sx, py1 + 0.75, 0.5), (sx, py1 + 0.62, 0.75)], 0.035, 6)
        B.tube(self.metal, F, [(-2.4, py1 + 0.6, 0.78), (2.4, py1 + 0.6, 0.78)], 0.11, 10)
        B.area(F, (0, py1 + 0.48, 0.78), (0, (py0 + py1) / 2 - 0.5, 0.05), '#ffd9a8', 160, 4.4, 0.12)
        if console:
            console_table(B, F, 0, 5.4, self.dark, self.metal, y_top=0.9, d=1.2, z=0.2)
            table_lamp(B, F, -1.9, 0.9, 0.8, lamp_glaze or self.glazes[-1], self.shade, h=1.7, power=30)
            self.glow(F, (-1.9, 2.1, 0.8), 1.6, '#ffb463')
            self.pot(F, 1.6, 0.9, 0.8, 1.35)
            vase(B, F, 'bowl', self.glazes[0], 0.1, 0.9, 0.85, 0.7)

    def bay_door(self, F, dx=2.1, dy=7.4, leaf=None):
        B = self.B
        leaf = leaf or self.dark
        self.dress(F, upper_mat=self.wall, cut=(-dx, dx, 1.0, dy), door=dx + 0.48)
        B.quad(self.dark, F, (-0.2, FLOOR_Y, -0.2), (0.2, FLOOR_Y, -0.2), (0.2, dy, -0.2), (-0.2, dy, -0.2))  # the dark between the leaves
        for s in (-1, 1):
            a, b = (0.03, dx) if s > 0 else (-dx, -0.03)
            # The leaf's stiles and rails, with a low and a tall fielded panel sunk between them.
            pa, pb, z = a + 0.35, b - 0.35, -0.12
            low, tall = (FLOOR_Y + 0.5, 1.4), (1.8, dy - 0.5)
            for xa, xb in ((a, pa), (pb, b)):
                B.quad(leaf, F, (xa, FLOOR_Y, z), (xb, FLOOR_Y, z), (xb, dy, z), (xa, dy, z), grain='y')
            for ya, yb in ((FLOOR_Y, low[0]), (low[1], tall[0]), (tall[1], dy)):
                B.quad(leaf, F, (pa, ya, z), (pb, ya, z), (pb, yb, z), (pa, yb, z))
            for ya, yb in (low, tall):
                raised_panel(B, F, leaf, pa, pb, ya, yb, z, depth=0.07, inlay=self.metal, inlay_gap=0.12)
            B.tube(self.metal, F, [(s * 0.3, 1.7, -0.12), (s * 0.3, 1.75, 0.08), (s * 0.3, 3.0, 0.08), (s * 0.3, 3.05, -0.12)], 0.045, 8)
        B.frame_rect(self.wood, F, -dx - 0.5, dx + 0.5, FLOOR_Y - 0.5, dy + 0.5, 0.5, -0.12, 0.2,
                     profile=[(0.0, 0.0), (0.12, 0.0), (0.2, 0.08), (0.2, 0.22), (0.12, 0.3), (0.12, 0.42), (-0.12, 0.5)])

    def bay_window(self, F, wall_mat, frame, ox=3.6, oy0=0.6, spring=7.0, kind='flat', rise=None, grid=(3, 4), depth=0.7, drapes=None, base=True,
                   y_top=CEIL, sill=None, crown=True, light=None, grille=None):
        """A window through the wall to the view beyond: reveals, a frame, glazing bars or a pierced
        grille, optional curtains, and the light that comes in through it."""
        B = self.B
        head = wall_with_opening(B, F, wall_mat, -HW, HW, FLOOR_Y, y_top, -ox, ox, oy0, spring, kind, rise, depth=depth, jamb=frame)
        top = max(p[1] for p in head)
        if base:
            baseboard(B, F, self.wood, -HW, -ox) if oy0 <= FLOOR_Y + 0.01 else baseboard(B, F, self.wood, -HW, HW)
            if oy0 <= FLOOR_Y + 0.01:
                baseboard(B, F, self.wood, ox, HW)
        if crown:
            cornice(B, F, self.wood, -HW, HW, y_top)
        if sill is not None:
            B.box(sill, F, -ox - 0.25, ox + 0.25, oy0 - 0.14, oy0, -0.1, 0.32, grain='x')
        zb = -depth * 0.55
        if grille:
            grille(F, -ox, ox, oy0, top, zb)
        elif grid:
            nx, ny = grid
            lattice_grid(B, F, frame, -ox, ox, oy0, spring, zb, nx, ny, bar=0.09, depth=0.09)
            if kind != 'flat':
                for i in range(1, nx):
                    x = -ox + 2 * ox * i / nx
                    yt = min(p[1] for p in head if abs(p[0] - x) < 2 * ox / 14 + 1e-6)
                    B.box(frame, F, x - 0.045, x + 0.045, spring, yt, zb, zb + 0.09, grain='y', skip='z-')
        if drapes:
            for s in (-1, 1):
                a, b = (ox - 0.2, ox + 1.5) if s > 0 else (-ox - 1.5, -ox + 0.2)
                drape(B, F, drapes, a, b, FLOOR_Y + 0.05, top + 0.5, z=0.22)
            B.tube(self.metal, F, [(-ox - 1.7, top + 0.55, 0.3), (ox + 1.7, top + 0.55, 0.3)], 0.05, 8)
        if light:
            col, power = light
            B.area(F, (0, (oy0 + top) / 2, -depth - 0.6), (0, (oy0 + top) / 2 - 1.0, 6), col, power, ox * 1.8, (top - oy0) * 0.9)
        return head


    def plain_wall(self, F, mat, base=True, crown=True, y_top=CEIL, rail_y=None):
        B = self.B
        B.quad(mat, F, (-HW, FLOOR_Y, 0), (HW, FLOOR_Y, 0), (HW, y_top, 0), (-HW, y_top, 0), grain='y')
        if base:
            baseboard(B, F, self.wood, -HW, HW)
        if rail_y is not None:
            rail(B, F, self.wood, -HW, HW, rail_y)
        if crown:
            cornice(B, F, self.wood, -HW, HW, y_top)

    def bay_shoji(self, F, post, papers, panels=4, y1=7.2, open_panels=(), plaster=None, grid=(3, 6), light=None, ranma=True):
        """A wall of sliding paper screens between timber posts, under a lintel and a transom."""
        B = self.B
        plaster = plaster or self.wall
        pw = 2 * HW / panels
        B.box(post, F, -HW, HW, FLOOR_Y, FLOOR_Y + 0.14, 0, 0.3, grain='x', skip='z-y-')          # sill
        B.box(post, F, -HW, HW, y1, y1 + 0.42, 0, 0.3, grain='x', skip='z-')                        # lintel
        for i in range(panels):
            a, b = -HW + i * pw, -HW + (i + 1) * pw
            if i in open_panels:
                continue
            m = papers[i % len(papers)]
            B.quad(m, F, (a, FLOOR_Y + 0.14, 0.06), (b, FLOOR_Y + 0.14, 0.06), (b, y1, 0.06), (a, y1, 0.06), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
            for (x0, x1, ya, yb) in ((a, a + 0.1, FLOOR_Y + 0.14, y1), (b - 0.1, b, FLOOR_Y + 0.14, y1), (a, b, FLOOR_Y + 0.14, FLOOR_Y + 0.4), (a, b, y1 - 0.14, y1)):
                B.box(post, F, x0, x1, ya, yb, 0.06, 0.16, skip='z-')
            lattice_grid(B, F, post, a + 0.1, b - 0.1, FLOOR_Y + 0.4, y1 - 0.14, 0.07, grid[0], grid[1], bar=0.035, depth=0.04)
            # a low wooden skirt panel on each screen
            B.quad(post, F, (a + 0.1, FLOOR_Y + 0.4, 0.1), (b - 0.1, FLOOR_Y + 0.4, 0.1), (b - 0.1, FLOOR_Y + 1.2, 0.1), (a + 0.1, FLOOR_Y + 1.2, 0.1))
        for i in range(panels + 1):
            x = -HW + i * pw
            if 0 < i < panels and (i in open_panels or i - 1 in open_panels) and not (i in open_panels and i - 1 in open_panels):
                B.box(post, F, x - 0.16, x + 0.16, FLOOR_Y, y1, 0, 0.32, grain='y', skip='z-y-y+')
        # the wall above: plaster, with a pierced transom
        # (it runs on a little past each corner, so no sky shows between it and a wall set further back)
        e = HW + 0.08
        B.quad(plaster, F, (-e, y1 + 0.42, 0.05), (e, y1 + 0.42, 0.05), (e, CEIL, 0.05), (-e, CEIL, 0.05))
        if ranma:
            for sx in (-HW / 2, HW / 2):
                x0, x1, ya, yb = sx - 2.6, sx + 2.6, y1 + 1.0, y1 + 2.6
                B.quad(papers[0], F, (x0, ya, 0.07), (x1, ya, 0.07), (x1, yb, 0.07), (x0, yb, 0.07), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
                lattice_fret(B, F, post, x0, x1, ya, yb, 0.08, cell=0.55, bar=0.05, depth=0.05)
                B.frame_rect(post, F, x0 - 0.14, x1 + 0.14, ya - 0.14, yb + 0.14, 0.14, 0.05, 0.16)
        B.box(post, F, -HW, HW, CEIL - 0.5, CEIL, 0, 0.36, grain='x', skip='z-y+', minor=True)
        if light:
            col, power = light
            B.area(F, (0, 3.0, 0.5), (0, 2.5, 6), col, power, HW * 1.6, 6.0)

    def bay_tokonoma(self, F, post, plaster, scroll_img, name, tatami, spot=60, shelf_light=0, warm='#ffe2b8'):
        """The alcove of honour: a raised floor, a hanging scroll, a flower vessel and staggered shelves."""
        B = self.B
        ax0, ax1, dp, ytop = -5.2, 0.8, 1.5, 8.0
        B.quad(plaster, F, (-HW, FLOOR_Y, 0), (ax0, FLOOR_Y, 0), (ax0, CEIL, 0), (-HW, CEIL, 0))
        B.quad(plaster, F, (ax1, FLOOR_Y, 0), (HW, FLOOR_Y, 0), (HW, CEIL, 0), (ax1, CEIL, 0))
        B.quad(plaster, F, (ax0, ytop, 0), (ax1, ytop, 0), (ax1, CEIL, 0), (ax0, CEIL, 0))
        # the alcove
        B.quad(plaster, F, (ax0, FLOOR_Y, -dp), (ax1, FLOOR_Y, -dp), (ax1, ytop, -dp), (ax0, ytop, -dp))
        B.quad(plaster, F, (ax0, FLOOR_Y, 0), (ax0, FLOOR_Y, -dp), (ax0, ytop, -dp), (ax0, ytop, 0))
        B.quad(plaster, F, (ax1, FLOOR_Y, -dp), (ax1, FLOOR_Y, 0), (ax1, ytop, 0), (ax1, ytop, -dp))
        B.quad(plaster, F, (ax0, ytop, -dp), (ax1, ytop, -dp), (ax1, ytop, 0), (ax0, ytop, 0))
        B.box(post, F, ax0, ax1, FLOOR_Y, FLOOR_Y + 0.45, -dp, 0.05, grain='x', skip='z-y-')
        B.quad(tatami, F, (ax0 + 0.1, FLOOR_Y + 0.455, -0.05), (ax1 - 0.1, FLOOR_Y + 0.455, -0.05), (ax1 - 0.1, FLOOR_Y + 0.455, -dp), (ax0 + 0.1, FLOOR_Y + 0.455, -dp))
        B.lathe(post, F, [(0, 0), (0.22, 0), (0.2, ytop - FLOOR_Y), (0, ytop - FLOOR_Y)], ax1, FLOOR_Y, 0.05, 14)     # the alcove post
        B.box(post, F, ax0, ax1, ytop - 0.4, ytop, -0.02, 0.14, grain='x', skip='z-')
        sx = (ax0 + ax1) / 2 - 0.6
        pic = mat_image(name, os.path.join(ART, scroll_img), rough=0.9)
        B.quad(pic, F, (sx - 0.9, 1.6, -dp + 0.04), (sx + 0.9, 1.6, -dp + 0.04), (sx + 0.9, 7.0, -dp + 0.04), (sx - 0.9, 7.0, -dp + 0.04), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        B.tube(post, F, [(sx - 1.0, 1.55, -dp + 0.07), (sx + 1.0, 1.55, -dp + 0.07)], 0.05, 8)
        B.tube(post, F, [(sx - 1.0, 7.05, -dp + 0.07), (sx + 1.0, 7.05, -dp + 0.07)], 0.035, 8)
        self.pot(F, ax1 - 1.4, FLOOR_Y + 0.46, -dp * 0.5, 1.5, 'bottle')
        B.light(F, (sx, ytop - 0.5, -0.3), warm, spot, 0.2, kind='SPOT', spot=(math.radians(100), 0.7), target=(sx, 3.0, -dp))
        # staggered shelves beside the alcove
        for (x0, x1, y) in ((1.6, 5.0, 4.6), (3.4, HW - 0.4, 3.2)):
            B.box(post, F, x0, x1, y - 0.1, y, 0, 0.9, grain='x', skip='z-')
            if shelf_light:
                B.box(self.led, F, x0 + 0.1, x1 - 0.1, y - 0.13, y - 0.1, 0.06, 0.12, skip='z-y+')
                B.area(F, ((x0 + x1) / 2, y - 0.16, 0.16), ((x0 + x1) / 2, y - 2.5, 0.0), warm, shelf_light, x1 - x0, 0.1)
        self.pot(F, 2.6, 4.6, 0.45, 1.2)
        vase(B, F, 'bowl', self.glazes[0], 5.4, 3.2, 0.45, 0.7)
        B.box(post, F, 1.4, HW, FLOOR_Y, 1.0, 0, 1.0, grain='x', skip='z-y-')          # a low cupboard
        for k in range(3):
            a = 1.5 + k * (HW - 1.5) / 3
            B.quad(self.field, F, (a + 0.08, FLOOR_Y + 0.2, 1.005), (a + (HW - 1.5) / 3 - 0.08, FLOOR_Y + 0.2, 1.005), (a + (HW - 1.5) / 3 - 0.08, 0.8, 1.005), (a + 0.08, 0.8, 1.005))
        B.box(post, F, -HW, HW, CEIL - 0.5, CEIL, 0, 0.36, grain='x', skip='z-y+', minor=True)

    def andon(self, F, x, z, frame, paper, h=2.6, w=0.95, power=60, color='#ffd9a0', halo='#ffc890'):
        """A standing paper lamp: four papered sides in a slim timber frame, open at the top."""
        B = self.B
        y0, y1, r = FLOOR_Y + 0.3, FLOOR_Y + h, w / 2
        for (ax, az, bx, bz) in ((-r, r, r, r), (r, r, r, -r), (r, -r, -r, -r), (-r, -r, -r, r)):
            B.quad(paper, F, (x + ax * 0.96, y0, z + az * 0.96), (x + bx * 0.96, y0, z + bz * 0.96), (x + bx * 0.96, y1, z + bz * 0.96), (x + ax * 0.96, y1, z + az * 0.96),
                   uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        for sx in (-1, 1):
            for sz in (-1, 1):
                B.box(frame, F, x + sx * r - 0.045, x + sx * r + 0.045, FLOOR_Y, y1 + 0.08, z + sz * r - 0.045, z + sz * r + 0.045, grain='y', skip='y-', minor=True)
        for y in (y0, (y0 + y1) / 2, y1):
            for s in (-1, 1):
                B.box(frame, F, x - r, x + r, y - 0.03, y + 0.03, z + s * r - 0.03, z + s * r + 0.03, grain='x', minor=True)
                B.box(frame, F, x + s * r - 0.03, x + s * r + 0.03, y - 0.03, y + 0.03, z - r, z + r, minor=True)
        B.light(F, (x, y1 + 0.25, z), color, power, 0.3)
        p = F((x, (y0 + y1) / 2, z + r))
        self.glows.append((p[0], p[1], p[2], 3.4, halo))

    def lanterns(self, frame, shade, n=8, r=11.5, y=7.4, h=1.5, rad=0.55, power=22, color='#ff8a4a', sides=8, halo='#ff7a3a'):
        for i in range(n):
            a = (i + 0.5) / n * 2 * math.pi
            x, z = r * math.sin(a), -r * math.cos(a)
            pendant_lantern(self.B, IDENT, x, y, z, frame, shade, h=h, r=rad, sides=sides, power=power, color=color)
            self.glows.append((x, y + h / 2, z, rad * 5, halo))


    def tile_dado(self, F, mats, grout, spans, y1=1.3, size=0.48, cap=None):
        for (a, b) in spans:
            tile_wall(self.B, F, mats, grout, a, b, FLOOR_Y, y1, 0.0, size)
            self.B.box(cap or self.metal, F, a, b, y1, y1 + 0.1, 0, 0.07, grain='x', skip='z-')

    def blind_arch(self, F, wall_mat, back, x, w, y0, spring, kind='pointed', depth=0.55, rise=None, light=None, put=None):
        """A shallow arched recess with something standing in it and a small light in its head."""
        B = self.B
        head = arch_points(x - w / 2, x + w / 2, spring, kind, rise=rise)
        c = B.new_chart()
        path = [(x - w / 2, y0), (x - w / 2, spring)] + head[1:-1] + [(x + w / 2, spring), (x + w / 2, y0), (x - w / 2, y0)]
        d = 0.0
        for k in range(len(path) - 1):
            (xa, ya), (xb, yb) = path[k], path[k + 1]
            st = math.hypot(xb - xa, yb - ya)
            B.face(wall_mat, [F((xa, ya, 0)), F((xa, ya, -depth)), F((xb, yb, -depth)), F((xb, yb, 0))], None, chart=(c, [(d, 0), (d, depth), (d + st, depth), (d + st, 0)]))
            d += st
        fill_arch(B, F, back, head, y0, -depth)
        top = max(p[1] for p in head)
        if light:
            B.light(F, (x, top - 0.25, -depth * 0.4), light[0], light[1], 0.08)
        if put:
            put(x, y0, -depth * 0.5)
        return head

    def wall_with_niches(self, F, wall_mat, back, niches, y_top=CEIL, base=True, crown=False):
        """A plain wall pierced by blind arches: niches = [(x, w, y0, spring, kind, put)] left to right."""
        B = self.B
        xs = -HW
        for (x, w, y0, spring, kind, put) in niches:
            a, b = x - w / 2, x + w / 2
            head = arch_points(a, b, spring, kind)
            B.quad(wall_mat, F, (xs, FLOOR_Y, 0), (a, FLOOR_Y, 0), (a, y_top, 0), (xs, y_top, 0), grain='y')
            B.quad(wall_mat, F, (a, FLOOR_Y, 0), (b, FLOOR_Y, 0), (b, y0, 0), (a, y0, 0))
            for k in range(len(head) - 1):
                (xa, ya), (xb, yb) = head[k], head[k + 1]
                B.face(wall_mat, [F((xa, ya, 0)), F((xb, yb, 0)), F((xb, y_top, 0)), F((xa, y_top, 0))], None)
            self.blind_arch(F, wall_mat, back, x, w, y0, spring, kind, light=('#ffc080', 14), put=put)
            xs = b
        B.quad(wall_mat, F, (xs, FLOOR_Y, 0), (HW, FLOOR_Y, 0), (HW, y_top, 0), (xs, y_top, 0), grain='y')
        if base:
            baseboard(B, F, self.wood, -HW, HW)
        if crown:
            cornice(B, F, self.wood, -HW, HW, y_top)

    def banquette(self, F, frame, seat, bolster, x0=-HW + 0.6, x1=HW - 0.6, depth=1.7, n=4):
        """Low seating along a wall: a plinth, a long seat pad, a back pad and bolsters."""
        B = self.B
        B.box(frame, F, x0, x1, FLOOR_Y, FLOOR_Y + 0.45, 0, depth, grain='x', skip='z-y-')
        cushion(B, F, seat, x0 + 0.05, x1 - 0.05, FLOOR_Y + 0.45, FLOOR_Y + 0.95, 0.5, depth - 0.02, r=0.16)
        cushion(B, F, seat, x0 + 0.05, x1 - 0.05, FLOOR_Y + 0.45, FLOOR_Y + 2.1, 0.02, 0.52, r=0.14)
        w = (x1 - x0) / n
        for k in range(n):
            cx = x0 + (k + 0.5) * w
            B.lathe(bolster, Frame(F((cx - 0.6, FLOOR_Y + 1.25, 0.85)), F.yaw), [(0, 0), (0.24, 0.02), (0.28, 0.2), (0.28, 1.0), (0.24, 1.18), (0, 1.2)], 0, 0, 0, 12) if False else \
                cushion(B, F, bolster, cx - 0.62, cx + 0.62, FLOOR_Y + 0.95, FLOOR_Y + 1.75, 0.5, 0.9, r=0.14)

    def plain_door(self, F, wall_mat, leaf, dx=2.0, dy=7.2, kind='flat', frame=None, studs=True):
        """A pair of doors set in a plain wall: plank leaves with iron or brass studs."""
        B = self.B
        frame = frame or self.wood
        head = wall_with_opening(B, F, wall_mat, -HW, HW, FLOOR_Y, CEIL, -dx, dx, FLOOR_Y, dy if kind == 'flat' else dy - dx * 0.75, kind, depth=0.4, jamb=frame)
        fill_arch(B, F, leaf, head if kind != 'flat' else [(-dx, dy), (dx, dy)], FLOOR_Y, -0.3)
        B.box(frame, F, -0.05, 0.05, FLOOR_Y, dy - (0 if kind == 'flat' else dx * 0.2), -0.3, -0.22, grain='y', skip='z-')
        if studs:
            for sx in (-1, 1):
                for j in range(5):
                    for i in range(3):
                        B.sphere(self.metal, F, sx * (0.45 + i * 0.6), FLOOR_Y + 0.9 + j * 1.25, -0.28, 0.07, 8, 5)
        baseboard(B, F, self.wood, -HW, -dx)
        baseboard(B, F, self.wood, dx, HW)

    def bay_bar(self, F, wall_mat, shelf, glass_mats, counter, x=0.0, w=9.0, mirror=None):
        """A back bar: a mirror, lit shelves of bottles, and a counter in front."""
        B, rnd = self.B, self.rnd
        x0, x1 = x - w / 2, x + w / 2
        if mirror is not None:
            B.quad(mirror, F, (x0, 2.2, 0.03), (x1, 2.2, 0.03), (x1, 8.2, 0.03), (x0, 8.2, 0.03))
            B.frame_rect(self.metal, F, x0 - 0.12, x1 + 0.12, 2.08, 8.32, 0.12, 0.0, 0.1)
        for y in (2.2, 4.2, 6.2):
            B.box(shelf, F, x0, x1, y - 0.1, y, 0.03, 0.75, grain='x', skip='z-')
            B.box(self.led, F, x0 + 0.1, x1 - 0.1, y - 0.14, y - 0.1, 0.5, 0.6, grain='x')
            for k in range(3):
                lx = x0 + w * (k + 0.5) / 3
                B.light(F, (lx, y - 0.25, 0.55), '#ffd0a0', 6, 0.1)
            xx = x0 + 0.3
            while xx < x1 - 0.3:
                bottle(B, F, rnd.choice(glass_mats), xx, y, 0.4 + rnd.uniform(-0.1, 0.1), h=rnd.uniform(0.9, 1.4), r=rnd.uniform(0.11, 0.16))
                xx += rnd.uniform(0.34, 0.6)
        B.box(counter, F, x0 - 0.3, x1 + 0.3, FLOOR_Y, 1.3, 1.6, 2.7, grain='x', skip='y-')
        B.box(self.metal, F, x0 - 0.36, x1 + 0.36, 1.3, 1.42, 1.5, 2.8, grain='x')
        B.tube(self.metal, F, [(x0 - 0.2, FLOOR_Y + 0.45, 2.9), (x1 + 0.2, FLOOR_Y + 0.45, 2.9)], 0.05, 8)

    def sunburst(self, F, x, y, r, mirror, rays=28, z=0.06):
        B = self.B
        B.lathe(mirror, Frame(F((x, y, z)), F.yaw), [(0, 0), (r * 0.42, 0), (r * 0.42, 0.04), (0, 0.04)], 0, 0, 0, 28) if False else None
        c = B.new_chart()
        n = 28
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            pts = [(x, y, z + 0.05), (x + r * 0.42 * math.cos(a0), y + r * 0.42 * math.sin(a0), z + 0.05), (x + r * 0.42 * math.cos(a1), y + r * 0.42 * math.sin(a1), z + 0.05)]
            B.face(mirror, [F(p) for p in pts], None, chart=(c, [(p[0], p[1]) for p in pts]))
        for k in range(rays):
            a = 2 * math.pi * k / rays
            L = r * (1.0 if k % 2 == 0 else 0.72)
            hw = 0.05
            ca, sa = math.cos(a), math.sin(a)
            p = lambda rr, t: (x + rr * ca - t * sa, y + rr * sa + t * ca, z + 0.03)
            B.face(self.metal, [F(p(r * 0.44, -hw)), F(p(L, -hw * 0.2)), F(p(L, hw * 0.2)), F(p(r * 0.44, hw))], None)
        ring = [(r * 0.42 + 0.0, 0.0), (r * 0.42 + 0.06, 0.03), (r * 0.42 + 0.06, 0.09), (r * 0.42, 0.11)]
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            for q in range(len(ring) - 1):
                (ra, za), (rb, zb) = ring[q], ring[q + 1]
                B.face(self.metal, [F((x + ra * math.cos(a0), y + ra * math.sin(a0), z + za)), F((x + ra * math.cos(a1), y + ra * math.sin(a1), z + za)),
                                    F((x + rb * math.cos(a1), y + rb * math.sin(a1), z + zb)), F((x + rb * math.cos(a0), y + rb * math.sin(a0), z + zb))], None)


    def wash(self, F, color, power, y=CEIL - 1.0, z=2.2, aim_y=4.5):
        """A hidden strip near the ceiling washing the wall with light."""
        self.B.area(F, (0, y, z), (0, aim_y, 0), color, power, HW * 1.6, 0.3)

    def blinds(self, F, mat, x0, x1, y0, y1, z, slat=0.22):
        y = y0
        c = self.B.new_chart()
        while y < y1:
            self.B.face(mat, [F((x0, y, z + 0.1)), F((x1, y, z + 0.1)), F((x1, y + slat * 0.8, z)), F((x0, y + slat * 0.8, z))], None,
                        chart=(c, [(0, y * 0.9), (x1 - x0, y * 0.9), (x1 - x0, y * 0.9 + slat * 0.8), (0, y * 0.9 + slat * 0.8)]))
            y += slat

    def globe(self, F, x, y, z, mat, r=0.34, power=40, color='#fff0d0', halo='#fff0d0'):
        self.B.sphere(mat, F, x, y, z + r + 0.25, r, 14, 8)
        self.B.tube(self.metal, F, [(x, y, z), (x, y, z + 0.25)], 0.04, 6)
        self.B.light(F, (x, y, z + r + 0.75), color, power, r)
        self.glow(F, (x, y, z + r + 0.25), r * 5, halo)


def finish(K, floor, pendant, exposure=0.0, world=None, sun=None):
    return dict(builder=K.B, floor=floor, exposure=exposure, pendant=pendant, glows=K.glows, world=world, sun=sun)


def club(seed=7):
    """The Private Club: a walnut-panelled octagon at night. Facing you, a back-lit lattice screen
    over a sideboard; to either side lit cabinets of porcelain; ink landscapes under picture lights on
    the side walls; a library behind, and the double door."""
    ebony = mat_wood('ebony', '#0a0605', '#1c120c', rough=0.22, coat=0.7)
    blue = mat_porcelain('blue_white', '#eef1f5', '#2456c8', bands=1.6)
    celadon = mat_porcelain('celadon', '#9cc4ae')
    oxblood = mat_porcelain('oxblood', '#7a1410')
    ivoryp = mat_porcelain('white', '#eee8dc')
    gold_black = mat_porcelain('gold_black', '#16120e', '#d0a040', bands=5, stripes=True)
    K = Kit(seed,
            wood=mat_wood('walnut', '#26130a', '#6e3f1d', rough=0.3, coat=0.5),
            field=mat_wood('walnut_field', '#2e170b', '#7d4a22', rough=0.26, coat=0.6, scale=0.8),
            dark=ebony, metal=mat_metal('brass', '#d8b064', 0.24),
            wall=mat_fabric('silk_wall', '#3a1512', '#4a1c16', scale=0.55),
            back=mat_fabric('niche_back', '#5a4226', '#6b5030', scale=0.9, rough=0.8),
            led=mat_emit('led', '#ffc078', 26), shade=mat_emit('shade', '#ffb463', 9, base='#c9a070'),
            screen=mat_emit('screen', '#ff8a38', 1.25, base='#d8b078'),
            glazes=[blue, celadon, oxblood, ivoryp, gold_black, blue],
            books=[mat_plain('book%d' % i, c, 0.55) for i, c in enumerate(('#4a1612', '#16302a', '#1b2238', '#5a4520', '#2b1a12', '#6b5a3a'))])
    B = K.B
    F = wall(0)
    K.bay_screen(F)
    K.sconces(F, (-5.4, 5.4))
    for k in (1, 7):
        K.bay_cabinet(wall(k), big=k == 1)
        K.sconces(wall(k), (-5.6, 5.6))
    for k, img in ((2, 'ink-landscape-a.png'), (6, 'ink-landscape-b.png')):
        K.bay_picture(wall(k), img, 'pic%d' % k, lamp_glaze=gold_black if k == 2 else celadon)
        K.sconces(wall(k), (-5.6, 5.6), y=5.3)
    for k in (3, 5):
        K.bay_library(wall(k))
        K.sconces(wall(k), (-5.6, 5.6))
    K.bay_door(wall(4))
    K.sconces(wall(4), (-4.2, 4.2))
    corner_columns(B, ebony, K.metal)
    coffered_ceiling(B, K.wood, mat_plain('ceiling', '#2a1a10', 0.85), K.metal)
    for k in range(8):       # a low warm wash from the cove above the cornice
        B.area(wall(k), (0, CEIL - 1.25, 1.1), (0, CEIL, 3.5), '#ffb878', 70, HW * 1.7, 0.2)
    return finish(K, ('#4a3524', '#3a1716', 7.5), ('#ffd9a6', 1400))


def scroll_art():
    """A hanging scroll for the alcoves: brushed mountains on paper (made once, beside the others)."""
    path = os.path.join(ART, 'scroll.png')
    if not os.path.exists(path):
        from PIL import Image
        im = Image.open(os.path.join(ART, 'ink-landscape-a.png')).convert('RGB')
        w, h = im.size
        im = im.crop((int(w * 0.12), 0, int(w * 0.12) + int(h * 0.42), h)).resize((420, 1260))
        im.save(path)
    return 'scroll.png'


def porcelain():
    return [mat_porcelain('blue_white', '#eef1f5', '#2456c8', bands=1.6), mat_porcelain('celadon', '#9cc4ae'), mat_porcelain('oxblood', '#7a1410'),
            mat_porcelain('white', '#eee8dc'), mat_porcelain('gold_black', '#16120e', '#d0a040', bands=5, stripes=True)]


def tokyo(seed=11):
    """Tokyo by night: a tatami room of cedar and paper. The screens glow with the city's neon behind
    them; two stand open to the street; an alcove holds a scroll and a single vessel."""
    cedar = mat_wood('cedar', '#24170f', '#5a3d27', rough=0.45, coat=0.15)
    plaster = mat_plain('juraku', '#9a8e78', 0.95)
    # white paper with the street's signs glowing through it, each panel lit from a different spot
    pink = mat_paper('paper_pink', '#d8d0e0', '#ff86bc', at=(0.35, 0.42), strength=0.62)
    cyan = mat_paper('paper_cyan', '#ccd4e4', '#8fdcff', at=(0.7, 0.3), strength=0.62)
    white = mat_paper('paper_white', '#d6d2dc', '#fff0d8', at=(0.5, 0.55), strength=0.56)
    violet = mat_paper('paper_violet', '#d0cce4', '#c6a4ff', at=(0.25, 0.6), strength=0.56)
    lamp = mat_paper('andon', '#ffcf96', '#ffe6bc', at=(0.5, 0.4), strength=1.7, low=0.5)
    K = Kit(seed, wood=cedar, field=mat_wood('cedar_field', '#2e1f14', '#6b4a30', rough=0.45, coat=0.15), dark=cedar, metal=mat_metal('iron', '#8a7a62', 0.4),
            wall=plaster, back=plaster, led=mat_emit('led', '#ffd8a0', 10), shade=mat_emit('shade', '#f4f0ff', 7, base='#e8e2d8'),
            screen=white, glazes=porcelain(), books=[])
    B = K.B
    K.bay_tokonoma(wall(0), cedar, plaster, scroll_art(), 'scroll', mat_plain('tatami', '#8a8a56', 0.9), spot=300, shelf_light=26, warm='#ffdcae')
    K.wash(wall(0), '#ffd2a0', 190, y=CEIL - 0.9, z=2.4, aim_y=5.0)
    K.andon(wall(0), -6.4, 1.5, cedar, lamp)
    sets = {1: [white, pink, white, cyan], 7: [cyan, white, violet, white], 3: [violet, white, cyan, white], 5: [white, pink, white, violet]}
    for k, col in ((1, '#ff9cc8'), (7, '#9adfff'), (3, '#b898ff'), (5, '#ff9cc8')):
        K.bay_shoji(wall(k), cedar, sets[k], light=(col, 110))
        K.wash(wall(k), '#ffd2a0', 90, y=CEIL - 0.9, z=2.4, aim_y=8.5)
    for k, col in ((2, '#7ad8ff'), (6, '#ff7ab8')):
        K.bay_shoji(wall(k), cedar, [white, white, white, white], open_panels=(1, 2), light=(col, 240))
        K.wash(wall(k), '#ffd2a0', 90, y=CEIL - 0.9, z=2.4, aim_y=8.5)
    K.andon(wall(3), 6.2, 1.5, cedar, lamp)
    K.andon(wall(5), -6.2, 1.5, cedar, lamp)
    K.bay_shoji(wall(4), cedar, [mat_plain('fusuma', '#5a5460', 0.8), mat_plain('fusuma2', '#645e6a', 0.8)], grid=(1, 1), ranma=False)
    K.wash(wall(4), '#ffd2a0', 120, y=CEIL - 0.9, z=2.4, aim_y=5.0)
    corner_columns(B, cedar, K.metal, r=0.3)
    coffered_ceiling(B, cedar, mat_wood('ceiling_board', '#3a2a1c', '#6b4e36', rough=0.6, coat=0.0), K.metal, cells=7, bw=0.22, drop=0.3, rose=False, bosses=False)
    return finish(K, ('#6a6a44', None, 0), ('#f4f0ff', 1700))


def kyoto(seed=12):
    """Kyoto by day: an open pavilion of pale cypress. The screens stand open to the garden and the
    sun lies across the mats; the alcove holds a scroll."""
    hinoki = mat_wood('hinoki', '#8a6a44', '#c9a878', rough=0.55, coat=0.05, contrast=0.6)
    plaster = mat_plain('sand_wall', '#e2d6b8', 0.95)
    paper = [mat_paper('paper', '#f4ecd8', '#fffaf0', at=(0.5, 0.6), strength=0.62, low=0.72, reach=0.9)]
    K = Kit(seed, wood=hinoki, field=mat_wood('hinoki_field', '#9a7a50', '#d6b888', rough=0.55, coat=0.05, contrast=0.5), dark=mat_wood('keyaki', '#3a2616', '#6a4526', rough=0.4, coat=0.2),
            metal=mat_metal('bronze', '#8a6a3a', 0.4), wall=plaster, back=plaster, led=mat_emit('led', '#fff2d6', 8), shade=mat_emit('shade', '#fff2d6', 4, base='#f2ecdc'),
            screen=paper[0], glazes=porcelain(), books=[])
    B = K.B
    K.bay_tokonoma(wall(0), K.dark, plaster, scroll_art(), 'scroll', mat_plain('tatami', '#a8a86a', 0.9), spot=160)
    K.wash(wall(0), '#fff0d8', 260, y=CEIL - 0.9, z=3.0, aim_y=4.0)
    for k in (1, 7):
        K.bay_shoji(wall(k), hinoki, paper, open_panels=(1, 2), plaster=plaster)
    for k in (2, 6):
        K.bay_shoji(wall(k), hinoki, paper, open_panels=(0, 1, 2, 3), plaster=plaster)
    for k in (3, 5):
        K.bay_shoji(wall(k), hinoki, paper, open_panels=(1,), plaster=plaster)
    K.bay_shoji(wall(4), hinoki, [mat_plain('fusuma', '#d8cfb4', 0.85), mat_plain('fusuma2', '#cfc5a6', 0.85)], grid=(1, 1), ranma=False, plaster=plaster)
    corner_columns(B, hinoki, K.metal, r=0.3)
    coffered_ceiling(B, hinoki, mat_wood('ceiling_board', '#a88a5c', '#d0b484', rough=0.6, coat=0.0, contrast=0.5), K.metal, cells=7, bw=0.22, drop=0.3, rose=False, bosses=False)
    return finish(K, ('#a8a86a', None, 0), ('#fff2d6', 250), exposure=0.0, world=('#dfeaf2', 2.2), sun=((14, 9, -8), '#fff0d0', 4.0))


def taipei(seed=13):
    """Taipei on a festival night: red lacquer and dark rosewood, round-headed lattice windows onto the
    lantern street, tea cabinets, and silk lanterns hung round the room."""
    rosewood = mat_wood('rosewood', '#1c0a08', '#4a1a12', rough=0.28, coat=0.6)
    lacquer = mat_plain('red_lacquer', '#7a1410', 0.18, coat=1.0)
    K = Kit(seed, wood=rosewood, field=mat_wood('rosewood_field', '#2a0e0a', '#5e2216', rough=0.25, coat=0.6), dark=mat_wood('blackwood', '#0c0706', '#1e120e', rough=0.22, coat=0.7),
            metal=mat_metal('gold', '#e0b050', 0.25), wall=mat_fabric('red_silk', '#4a100c', '#5e1810', scale=0.6), back=mat_fabric('gold_silk', '#6a4a20', '#7c5a28', scale=0.9, rough=0.8),
            led=mat_emit('led', '#ffb070', 24), shade=mat_emit('shade', '#ff8a4a', 8, base='#c05030'), screen=mat_emit('screen', '#ff6a2a', 1.2, base='#d09060'),
            glazes=porcelain(), books=[])
    B = K.B
    def grille(F, x0, x1, y0, y1, z):
        lattice_fret(B, F, lacquer, x0, x1, y0, y1, z, cell=0.8, bar=0.09, depth=0.1)
    for k in (0, 2, 6):
        K.bay_window(wall(k), K.wall, lacquer, ox=3.2, oy0=1.4, spring=5.6, kind='round', grille=grille, sill=rosewood, light=('#ff7a3a', 240))
        K.sconces(wall(k), (-5.6, 5.6), color='#ffb070', halo='#ff8a4a')
    for k in (1, 7):
        K.bay_cabinet(wall(k), big=k == 1, led_color='#ffb880')
    for k in (3, 5):
        K.bay_screen(wall(k), sx=2.6, sy0=2.4, sy1=8.2, console=True, halo='#ff7a3a', power=160)
    K.bay_door(wall(4), leaf=lacquer)
    corner_columns(B, lacquer, K.metal, r=0.5)
    coffered_ceiling(B, rosewood, mat_plain('ceiling', '#2a0f0a', 0.85), K.metal, cells=3)
    K.lanterns(K.metal, mat_emit('lantern_silk', '#ff5a2a', 5, base='#b02a18'))
    return finish(K, ('#6a3a26', '#7a1810', 7.5), ('#ff9a5a', 1300))


def imperial(seed=14):
    """The Imperial hall: vermilion columns, walls of imperial yellow silk, gilded lattice screens lit
    from behind, cabinets of porcelain, and a painted caisson ceiling."""
    red = mat_plain('vermilion', '#8a1a10', 0.2, coat=1.0)
    gold = mat_metal('gold', '#e6b84a', 0.22)
    K = Kit(seed, wood=mat_plain('palace_red', '#6a120c', 0.3, coat=0.8), field=mat_metal('gold_leaf', '#c99a34', 0.42), dark=mat_wood('zitan', '#140806', '#32140e', rough=0.22, coat=0.7),
            metal=gold, wall=mat_fabric('yellow_silk', '#9a6a14', '#b8841e', scale=0.6), back=mat_fabric('red_silk', '#5a100c', '#6e1810', scale=0.9, rough=0.8),
            led=mat_emit('led', '#ffc070', 26), shade=mat_emit('shade', '#ffb050', 9, base='#c9a060'), screen=mat_emit('screen', '#ffaa3a', 1.5, base='#e0b060'),
            glazes=porcelain() + [mat_porcelain('imperial_yellow', '#d8a81e')], books=[])
    B = K.B
    for k in (0, 2, 6):
        K.bay_screen(wall(k), sx=3.6, sy0=2.4, sy1=9.0, cell=0.9, halo='#ffb040', power=240)
        K.sconces(wall(k), (-5.7, 5.7), halo='#ffb050')
    for k in (1, 7, 3, 5):
        K.bay_cabinet(wall(k), big=k in (1, 5))
    K.bay_door(wall(4), leaf=red)
    corner_columns(B, red, gold, r=0.6)
    coffered_ceiling(B, red, mat_plain('caisson', '#0f4a46', 0.5), gold, cells=5, bw=0.5, drop=0.5)
    K.lanterns(gold, mat_emit('palace_silk', '#ffb040', 5, base='#c98a2a'), n=8, r=12, y=7.6, h=1.7, rad=0.6, sides=6, color='#ffc070', halo='#ffb050')
    for k in range(8):
        B.area(wall(k), (0, CEIL - 1.25, 1.1), (0, CEIL, 3.5), '#ffc070', 80, HW * 1.7, 0.2)
    return finish(K, ('#8a6a2a', '#c8961e', 7.5), ('#ffc878', 1400))


def dubai(seed=15):
    """Dubai at dusk: a hall of sandstone arches open to the desert, a dado of glazed tiles, pierced
    screens, brass lanterns and silk at the openings."""
    stone = mat_plain('sandstone', '#b08a5c', 0.9)
    teak = mat_wood('teak', '#2e1a0c', '#6a3e1c', rough=0.4, coat=0.2)
    brass = mat_metal('brass', '#d8a850', 0.3)
    tiles = [mat_plain('zellige_blue', '#1f4f7a', 0.15, coat=1.0), mat_plain('zellige_teal', '#1f7a6a', 0.15, coat=1.0), mat_plain('zellige_cream', '#e6dcc0', 0.15, coat=1.0)]
    grout = mat_plain('grout', '#8a7a60', 0.9)
    silk = mat_fabric('drape', '#6a3a1a', '#7c4620', scale=1.2)
    K = Kit(seed, wood=teak, field=mat_wood('teak_field', '#3a2010', '#7a4a24', rough=0.4, coat=0.2), dark=teak, metal=brass, wall=stone,
            back=mat_plain('niche_blue', '#1f3f5a', 0.7), led=mat_emit('led', '#ffc070', 20), shade=mat_emit('shade', '#ffc06a', 8, base='#c9a060'),
            screen=mat_emit('screen', '#ffb050', 1.3, base='#d8b078'), glazes=[brass, mat_metal('copper', '#b86a3a', 0.3), mat_porcelain('turquoise', '#2a9a9a')] + porcelain()[:2], books=[])
    B = K.B
    def grille(F, x0, x1, y0, y1, z):
        lattice_fret(B, F, teak, x0, x1, y0, y1, z, cell=0.6, bar=0.07, depth=0.08)
    for k in (0, 2, 6):
        K.bay_window(wall(k), stone, stone, ox=3.4, oy0=FLOOR_Y, spring=5.2, kind='pointed', grid=None, drapes=silk, crown=False, base=False, light=('#ffa060', 420))
        K.tile_dado(wall(k), tiles, grout, [(-HW, -3.4), (3.4, HW)])
    for k in (1, 7):
        K.bay_window(wall(k), stone, stone, ox=2.6, oy0=1.5, spring=5.4, kind='pointed', grille=grille, crown=False, base=False, sill=teak, light=('#ffa060', 200))
        K.tile_dado(wall(k), tiles, grout, [(-HW, HW)])
        K.sconces(wall(k), (-5.4, 5.4), color='#ffc070', halo='#ffc06a')
    for k in (3, 5):
        F = wall(k)
        put = lambda x, y, z, F=F: K.pot(F, x, y, z, 1.5)
        K.wall_with_niches(F, stone, K.back, [(-4.2, 2.4, 2.2, 5.0, 'pointed', put), (0, 2.4, 2.2, 5.0, 'pointed', put), (4.2, 2.4, 2.2, 5.0, 'pointed', put)], base=False)
        K.tile_dado(F, tiles, grout, [(-HW, HW)])
    K.plain_door(wall(4), stone, teak, kind='pointed', dy=7.6)
    corner_columns(B, stone, brass, r=0.5)
    coffered_ceiling(B, teak, mat_plain('ceiling', '#5a4028', 0.8), brass, cells=5, bw=0.45, drop=0.5)
    K.lanterns(brass, mat_emit('lantern_glass', '#ffb050', 6, base='#c98a3a'), n=8, r=12, y=7.3, h=1.6, rad=0.5, sides=8, color='#ffc070', halo='#ffc06a')
    return finish(K, ('#7a6a50', '#7a1f1a', 7.5), ('#ffc070', 1300), world=('#ff9a60', 0.25))


def majlis(seed=16):
    """The Al Fahidi majlis: coral-stone and gypsum, low cushioned seating round the walls with red
    bolsters, arched niches for coffee pots and lamps, a studded teak door and a pole ceiling."""
    gypsum = mat_plain('gypsum', '#dcc8a2', 0.92)
    sadu = mat_image('sadu', os.path.join(ART, 'sadu.png'), rough=0.95)
    teak = mat_wood('teak', '#2a170b', '#63381a', rough=0.45, coat=0.15)
    brass = mat_metal('brass', '#d8a850', 0.3)
    red = mat_fabric('sadu_red', '#7a1414', '#8e2018', scale=1.6)
    cream = mat_fabric('cream_pad', '#b8a078', '#c4ac84', scale=1.4)
    K = Kit(seed, wood=teak, field=teak, dark=teak, metal=brass, wall=gypsum, back=mat_plain('niche', '#a8906a', 0.9), led=mat_emit('led', '#ffc070', 18),
            shade=mat_emit('shade', '#ffc06a', 8, base='#c9a060'), screen=mat_emit('screen', '#ffb050', 1.3, base='#d8b078'),
            glazes=[brass, mat_metal('copper', '#b86a3a', 0.3), brass, mat_porcelain('turquoise', '#2a9a9a')], books=[])
    B = K.B
    def grille(F, x0, x1, y0, y1, z):
        lattice_grid(B, F, gypsum, x0, x1, y0, y1, z, 7, 9, bar=0.12, depth=0.12)
    K.bay_window(wall(0), gypsum, gypsum, ox=2.8, oy0=2.6, spring=6.0, kind='pointed', grille=grille, crown=False, base=False, light=('#ffa060', 220))
    K.banquette(wall(0), teak, cream, red)
    # woven Sadu hangings either side of the window, each lit from above
    F0 = wall(0)
    for x in (-5.3, 5.3):
        B.quad(sadu, F0, (x - 1.0, 1.7, 0.09), (x + 1.0, 1.7, 0.09), (x + 1.0, 6.4, 0.09), (x - 1.0, 6.4, 0.09), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        B.tube(teak, F0, [(x - 1.2, 6.45, 0.12), (x + 1.2, 6.45, 0.12)], 0.06, 8)
        for i in range(17):          # the fringe
            fx = x - 0.96 + i * 0.12
            B.box(cream, F0, fx - 0.02, fx + 0.02, 1.35, 1.7, 0.06, 0.09, minor=True, skip='z-y+')
        B.light(F0, (x, 8.2, 1.3), '#ffe4c0', 130, 0.15, kind='SPOT', spot=(math.radians(62), 0.6), target=(x, 4.0, 0))
    for k in range(8):               # the glow of lamps standing on the wall-head
        K.wash(wall(k), '#ffe2bc', 150, y=CEIL - 0.9, z=2.0, aim_y=6.0)
    def carved(F, x0, x1, y0, y1):   # a panel of pierced gypsum over a warm recess
        B.quad(K.back, F, (x0, y0, 0.02), (x1, y0, 0.02), (x1, y1, 0.02), (x0, y1, 0.02))
        lattice_fret(B, F, gypsum, x0, x1, y0, y1, 0.03, cell=0.42, bar=0.09, depth=0.07)
        B.frame_rect(gypsum, F, x0 - 0.16, x1 + 0.16, y0 - 0.16, y1 + 0.16, 0.16, 0.02, 0.14)
    for k in (1, 7, 2, 6, 3, 5):
        F = wall(k)
        put = lambda x, y, z, F=F: K.pot(F, x, y, z, 1.3, K.rnd.choice(['bottle', 'jar', 'gu']))
        K.wall_with_niches(F, gypsum, K.back, [(-4.4, 2.0, 3.2, 5.2, 'pointed', put), (0, 2.0, 3.2, 5.2, 'pointed', put), (4.4, 2.0, 3.2, 5.2, 'pointed', put)], base=False)
        K.banquette(F, teak, cream, red)
        for x in (-2.2, 2.2):
            carved(F, x - 0.8, x + 0.8, 3.0, 6.6)
        carved(F, -HW + 0.9, HW - 0.9, 9.1, 10.2)
        # a teak band above the niches
        B.box(teak, F, -HW, HW, 8.3, 8.75, 0, 0.1, grain='x', skip='z-', minor=True)
    K.plain_door(wall(4), gypsum, teak, kind='flat', dy=7.0)
    corner_columns(B, gypsum, brass, r=0.45)
    coffered_ceiling(B, teak, mat_plain('palm_mat', '#8a6a40', 0.9), brass, cells=9, bw=0.3, drop=0.35, rose=False, bosses=False)
    K.lanterns(brass, mat_emit('lantern_glass', '#ffb050', 6, base='#c98a3a'), n=6, r=11, y=7.2, h=1.5, rad=0.5, sides=6, power=60, color='#ffd9a4', halo='#ffc06a')
    return finish(K, ('#8a7a5c', '#7a1414', 7.5), ('#ffc888', 1300), world=('#ffb890', 0.1), exposure=0.15)


def new_york(seed=17):
    """A Manhattan loft at night: old brick, black steel factory windows full of the skyline, cast-iron
    columns, a bar along one wall and a beamed ceiling with ducts."""
    rnd = random.Random(seed)
    bricks = [mat_plain('brick%d' % i, c, 0.85) for i, c in enumerate(('#6a2e22', '#7a3a2a', '#5a261c', '#84422e'))]
    mortar = mat_plain('mortar', '#5a5048', 0.95)
    steel = mat_plain('steel', '#141416', 0.4, metal=0.8)
    oak = mat_wood('oak', '#3a2616', '#7a5430', rough=0.5, coat=0.1)
    K = Kit(seed, wood=oak, field=oak, dark=steel, metal=mat_metal('aged_brass', '#b8935a', 0.35), wall=mortar, back=mortar, led=mat_emit('led', '#ffd9a0', 20),
            shade=mat_emit('shade', '#ffd27a', 9, base='#3a3a3a'), screen=mat_emit('screen', '#ffd27a', 1.0), glazes=porcelain(),
            books=[mat_plain('book%d' % i, c, 0.6) for i, c in enumerate(('#2a2a30', '#5a3a26', '#1b2238', '#6b5a3a', '#3a1a16'))])
    B = K.B
    glass = [mat_plain('amber_glass', '#7a4a14', 0.08, coat=1.0), mat_plain('green_glass', '#1c4a2a', 0.08, coat=1.0), mat_plain('clear_glass', '#b8c4c8', 0.06, coat=1.0), mat_plain('dark_glass', '#1a1410', 0.08, coat=1.0)]
    for k in (0, 1, 7, 2, 6):
        F = wall(k)
        head = wall_with_opening(B, F, mortar, -HW, HW, FLOOR_Y, CEIL, -4.6, 4.6, 0.8, 9.2, 'flat', depth=0.8, jamb=bricks[0])
        for (a, b) in ((-HW, -4.6), (4.6, HW)):
            brick_wall(B, F, bricks, mortar, a, b, FLOOR_Y, CEIL, 0.0, rnd=rnd)
        brick_wall(B, F, bricks, mortar, -4.6, 4.6, FLOOR_Y, 0.8, 0.0, rnd=rnd)
        brick_wall(B, F, bricks, mortar, -4.6, 4.6, 9.2, CEIL, 0.0, rnd=rnd)
        lattice_grid(B, F, steel, -4.6, 4.6, 0.8, 9.2, -0.45, 6, 5, bar=0.1, depth=0.1)
        B.box(oak, F, -4.8, 4.8, 0.66, 0.8, -0.5, 0.3, grain='x')
        B.area(F, (0, 5, -1.3), (0, 3.5, 6), '#8fb4ff' if k % 2 == 0 else '#ffd27a', 260, 8, 7)
        K.wash(F, '#ffd9a0', 260)
    for k in (3, 5):
        F = wall(k)
        brick_wall(B, F, bricks, mortar, -HW, HW, FLOOR_Y, CEIL, 0.0, rnd=rnd)
        if k == 3:
            K.bay_bar(F, mortar, oak, glass, oak, w=9.0)
        else:
            for y in (1.2, 3.4, 5.6):
                B.box(oak, F, -4.5, 4.5, y - 0.12, y, 0.03, 0.9, grain='x', skip='z-')
                book_row(B, F, -4.3, 0.4, y, 0.1, 0.7, K.books, K.rnd)
                K.pot(F, 2.6, y, 0.5, 1.3)
            for x in (-4.5, 0, 4.5):
                B.box(steel, F, x - 0.06, x + 0.06, FLOOR_Y, 7.4, 0.03, 0.95, grain='y', skip='z-')
        K.sconces(F, (-6.0, 6.0), y=6.2, arms=1, color='#ffd27a')
        K.wash(F, '#ffd9a0', 340)
    F = wall(4)
    brick_wall(B, F, bricks, mortar, -HW, HW, FLOOR_Y, CEIL, 0.0, rnd=rnd)
    B.box(steel, F, -2.6, 2.6, FLOOR_Y, 7.6, 0.05, 0.2, grain='y', skip='z-')
    for y in (0.4, 3.0, 5.6):
        B.box(K.metal, F, -2.6, 2.6, y, y + 0.14, 0.2, 0.24, grain='x', skip='z-')
    B.tube(steel, F, [(-HW + 0.5, 7.9, 0.3), (HW - 0.5, 7.9, 0.3)], 0.07, 8)
    K.wash(F, '#ffd9a0', 200)
    corner_columns(B, steel, K.metal, r=0.36)
    coffered_ceiling(B, steel, mat_plain('concrete', '#3a3836', 0.9), K.metal, cells=4, bw=0.5, drop=0.9, rose=False, bosses=False)
    for z in (-9, 9):
        B.tube(mat_plain('duct', '#6a6c70', 0.35, metal=0.9), IDENT, [(-15, CEIL - 1.6, z), (15, CEIL - 1.6, z)], 0.55, 14)
    return finish(K, ('#4a3a2a', '#2b2b30', 7.5), ('#fff0d8', 1300))


def shanghai(seed=18):
    """Shanghai, the deco years: black lacquer and gold, teal velvet at tall windows onto the harbour,
    sunburst mirrors over the bars, and a stepped ceiling."""
    black = mat_plain('black_lacquer', '#0c0b0c', 0.12, coat=1.0)
    gold = mat_metal('gold', '#e0b85a', 0.22)
    teal = mat_fabric('teal_velvet', '#0d4a4a', '#125c5a', scale=1.4, rough=0.95)
    mirror = mat_plain('mirror', '#d8dde0', 0.03, metal=1.0)
    K = Kit(seed, wood=black, field=mat_wood('macassar', '#1a0f0a', '#5a3a22', rough=0.2, coat=0.8, scale=1.6), dark=black, metal=gold,
            wall=mat_fabric('rose_silk', '#3a1a24', '#4a2230', scale=0.6), back=mat_fabric('teal_back', '#0f3a3a', '#144646', scale=0.9, rough=0.8),
            led=mat_emit('led', '#ffd0b0', 24), shade=mat_emit('shade', '#ffc8a0', 9, base='#e0c0a0'), screen=mat_emit('screen', '#ff9a70', 1.2, base='#d8b0a0'),
            glazes=porcelain(), books=[])
    B = K.B
    glass = [mat_plain('amber_glass', '#7a4a14', 0.08, coat=1.0), mat_plain('ruby_glass', '#5a1018', 0.08, coat=1.0), mat_plain('clear_glass', '#b8c4c8', 0.06, coat=1.0)]
    for k in (0, 2, 6):
        K.bay_window(wall(k), black, gold, ox=3.0, oy0=0.4, spring=9.4, kind='flat', grid=(3, 5), drapes=teal, light=('#6be1ff' if k else '#ff6b8a', 240))
        K.sconces(wall(k), (-5.9, 5.9), y=5.6, arms=1, color='#ffc8a0', halo='#ffc8a0')
    for k in (1, 7):
        F = wall(k)
        K.dress(F, upper_mat=K.wall)
        K.sunburst(F, 0, 6.3, 2.4, mirror)
        K.bay_bar(F, K.wall, black, glass, black, w=7.0, mirror=None) if False else None
        console_table(B, F, 0, 6.0, black, gold, y_top=1.1, d=1.3, z=0.2)
        for x in (-2.2, -1.6, 1.5, 2.1):
            bottle(B, F, K.rnd.choice(glass), x, 1.1, 0.8, h=1.2, r=0.14)
        table_lamp(B, F, 0.0, 1.1, 0.85, gold, K.shade, h=1.6, power=30)
        K.glow(F, (0, 2.2, 0.85), 1.6, '#ffc8a0')
        K.sconces(F, (-4.6, 4.6), y=5.4, arms=1, color='#ffc8a0', halo='#ffc8a0')
    for k in (3, 5):
        K.bay_cabinet(wall(k), big=k == 3)
    K.bay_door(wall(4), leaf=black)
    corner_columns(B, black, gold, r=0.5)
    coffered_ceiling(B, black, mat_plain('ceiling', '#1a1418', 0.7), gold, cells=3, bw=1.0, drop=0.8)
    for k in range(8):
        B.area(wall(k), (0, CEIL - 1.25, 1.1), (0, CEIL, 3.5), '#ffc8a0', 60, HW * 1.7, 0.2)
        K.wash(wall(k), '#ffc8a0', 90)
    return finish(K, ('#3a3438', '#0f4a4a', 7.5), ('#ffd0c4', 1300))


def modern(seed=19):
    """Modern luxury by the sea, in daylight: white marble, floor-to-ceiling glass on five sides, slim
    bronze lines, lit niches for a few perfect pieces and a floating plaster ceiling."""
    marble = mat_stone('white_marble', '#efece6', '#d2cec6', rough=0.15, scale=0.16)
    bronze = mat_metal('bronze', '#a8895a', 0.3)
    oak = mat_wood('pale_oak', '#b8a078', '#d8c4a0', rough=0.5, coat=0.1, contrast=0.5)
    K = Kit(seed, wood=marble, field=marble, dark=oak, metal=bronze, wall=marble, back=mat_plain('niche', '#cfc8ba', 0.8), led=mat_emit('led', '#fff4e0', 14),
            shade=mat_emit('shade', '#ffffff', 5, base='#f0f0f0'), screen=mat_emit('screen', '#ffffff', 1.0),
            glazes=[mat_porcelain('white', '#f2efe8'), mat_porcelain('celadon', '#9cc4ae'), mat_porcelain('ink', '#1a1c20'), mat_metal('gold', '#d8b060', 0.25)], books=[])
    B = K.B
    for k in (0, 1, 7, 2, 6):
        K.bay_window(wall(k), marble, bronze, ox=5.6, oy0=FLOOR_Y, spring=10.6, kind='flat', grid=(3, 1), depth=0.5, base=False, crown=False)
    for k in (3, 5):
        F = wall(k)
        put = lambda x, y, z, F=F: K.pot(F, x, y, z, 1.7)
        K.wall_with_niches(F, marble, K.back, [(-4.0, 2.6, 2.4, 6.4, 'flat', put), (0, 2.6, 2.4, 6.4, 'flat', put), (4.0, 2.6, 2.4, 6.4, 'flat', put)], base=False)
        B.box(bronze, F, -HW, HW, 1.2, 1.26, 0, 0.03, grain='x', skip='z-')
        console_table(B, F, 0, 7.0, oak, bronze, y_top=0.6, d=1.3, z=0.2)
    K.plain_door(wall(4), marble, mat_plain('bronze_door', '#5a4a34', 0.35, metal=0.8), dy=8.0, studs=False, frame=bronze)
    coffered_ceiling(B, mat_plain('plaster', '#f0ede6', 0.9), mat_plain('plaster_field', '#e6e2da', 0.9), bronze, cells=3, bw=1.2, drop=0.5, rose=False, bosses=False)
    return finish(K, ('#d8d4cc', '#d9d4cc', 7.5), ('#ffffff', 200), exposure=-0.55, world=('#d0e4f4', 2.6), sun=((-12, 10, -9), '#fff4e0', 4.5))


def teahouse(seed=20):
    """A Hong Kong teahouse: mint and white tiles to shoulder height, cream walls, coloured glass in
    the window heads, teak booths under bevelled mirrors, and opal globes."""
    teak = mat_wood('teak', '#3a2212', '#7a4a26', rough=0.4, coat=0.3)
    cream = mat_plain('cream_wall', '#d8c9a0', 0.9)
    tiles = [mat_plain('tile_mint', '#7fc8b0', 0.12, coat=1.0), mat_plain('tile_white', '#f0ece0', 0.12, coat=1.0)]
    grout = mat_plain('grout', '#9a9480', 0.9)
    green = mat_plain('booth_leather', '#1f4a3a', 0.45)
    mirror = mat_plain('mirror', '#d8dde0', 0.03, metal=1.0)
    opal = mat_emit('opal', '#fff0d0', 6, base='#f0e8d8')
    panes = [mat_emit('glass_red', '#ff4a3a', 1.6), mat_emit('glass_green', '#3ad07a', 1.4), mat_emit('glass_amber', '#ffb030', 1.8), mat_emit('glass_blue', '#3a8aff', 1.4)]
    K = Kit(seed, wood=teak, field=teak, dark=teak, metal=mat_metal('brass', '#c8a050', 0.3), wall=cream, back=cream, led=mat_emit('led', '#fff0d0', 16),
            shade=opal, screen=opal, glazes=porcelain(), books=[])
    B = K.B
    menu = mat_image('menu', os.path.join(ART, 'menu.png'), rough=0.8)
    for k in (0, 2, 6):
        F = wall(k)
        K.bay_window(F, cream, teak, ox=3.6, oy0=2.6, spring=6.2, kind='flat', grid=(4, 2), crown=True, base=False, sill=teak, light=('#ff8a6a' if k else '#6ae0ff', 200))
        # coloured panes above the clear ones, lit by the street
        for i in range(8):
            a = -3.6 + i * 0.9
            B.quad(panes[i % 4], F, (a + 0.05, 6.4, 0.02), (a + 0.85, 6.4, 0.02), (a + 0.85, 7.5, 0.02), (a + 0.05, 7.5, 0.02))
        B.frame_rect(teak, F, -3.75, 3.75, 6.25, 7.65, 0.15, 0.0, 0.1)
        lattice_grid(B, F, teak, -3.6, 3.6, 6.4, 7.5, 0.03, 8, 1, bar=0.07, depth=0.05)
        K.tile_dado(F, tiles, grout, [(-HW, HW)], y1=2.4, size=0.5, cap=teak)
        for x in (-5.6, 5.6):
            K.globe(F, x, 6.6, 0.0, opal)
    for k in (1, 7, 3, 5):
        F = wall(k)
        K.plain_wall(F, cream, base=False)
        K.tile_dado(F, tiles, grout, [(-HW, HW)], y1=2.4, size=0.5, cap=teak)
        B.quad(mirror, F, (-4.6, 3.0, 0.03), (4.6, 3.0, 0.03), (4.6, 6.6, 0.03), (-4.6, 6.6, 0.03))
        B.frame_rect(teak, F, -4.8, 4.8, 2.8, 6.8, 0.2, 0.0, 0.12)
        K.banquette(F, teak, green, green, x0=-5.4, x1=5.4, depth=1.5, n=3)
        # the menu, a slip for each dish, above the mirror
        for i in range(7):
            a, n = -4.4 + i * 1.3, (i + (7 if k in (3, 7) else 0)) % 14
            B.box(teak, F, a - 0.03, a + 0.93, 7.27, 9.03, 0.0, 0.03, grain='y', skip='z-')
            B.picture(menu, F, a, a + 0.9, 7.3, 9.0, 0.034, n / 14, (n + 1) / 14)
        K.globe(F, 0.0, 9.6, 0.0, opal, power=50)
    K.plain_door(wall(4), cream, teak, dy=7.2, studs=False)
    K.tile_dado(wall(4), tiles, grout, [(-HW, -2.0), (2.0, HW)], y1=2.4, size=0.5, cap=teak)
    corner_columns(B, teak, K.metal, r=0.32)
    coffered_ceiling(B, teak, mat_plain('ceiling', '#cfc19a', 0.9), K.metal, cells=4, bw=0.3, drop=0.3, rose=False, bosses=False)
    return finish(K, ('#6a6a5a', None, 0), ('#ffe2b4', 1300), exposure=0.35)


def janso(seed=21):
    """A Tokyo mahjong parlour: pale veneer, a strip-lit ceiling, blinds half-drawn on the neon street,
    a rules board and league plaques, shelves of manga and a curtain over the door."""
    veneer = mat_wood('veneer', '#8a6a48', '#b89468', rough=0.45, coat=0.2, contrast=0.5)
    grey = mat_plain('office_wall', '#c9c4b4', 0.9)
    alu = mat_plain('aluminium', '#9a9ca0', 0.35, metal=0.9)
    tube = mat_emit('fluoro', '#f2f5ff', 14)
    board = mat_image('board', os.path.join(ART, 'scoreboard.png'), rough=0.8)
    plaques = mat_image('plaques', os.path.join(ART, 'plaques.png'), rough=0.5)
    K = Kit(seed, wood=veneer, field=mat_wood('veneer_field', '#9a7a54', '#c4a070', rough=0.45, coat=0.2, contrast=0.4), dark=mat_plain('black', '#1a1a1c', 0.5), metal=alu,
            wall=grey, back=grey, led=mat_emit('led', '#f2f5ff', 14), shade=tube, screen=tube, glazes=[mat_metal('trophy_gold', '#d8b050', 0.25), mat_metal('trophy_silver', '#c8ccd0', 0.25)],
            books=[mat_plain('manga%d' % i, c, 0.6) for i, c in enumerate(('#c8402a', '#2a5ac8', '#e8c030', '#f0f0f0', '#2a2a30', '#3aa060'))])
    B = K.B
    for k in (0, 2, 6):
        F = wall(k)
        K.bay_window(F, grey, alu, ox=4.4, oy0=1.4, spring=7.4, kind='flat', grid=(4, 1), sill=veneer, base=True, crown=False, light=('#ff4f6a' if k == 0 else '#38d6ff', 200))
        K.blinds(F, mat_plain('blind', '#d8d8d0', 0.6), -4.4, 4.4, 4.6, 7.4, -0.2)
        panelling(B, F, veneer, -HW, HW, FLOOR_Y + 0.5, 1.2, 0.05, 6, K.field)
    for k in (1, 7):
        F = wall(k)
        K.dress(F, upper_mat=grey)
        # today's results in chalk, and the plaques hung for great hands
        B.picture(board, F, -4.2, 0.8, 3.0, 7.4, 0.04, detail=2.0)
        B.frame_rect(veneer, F, -4.4, 1.0, 2.8, 7.6, 0.2, 0.0, 0.1)
        B.box(veneer, F, -4.4, 1.0, 2.72, 2.8, 0.0, 0.3, grain='x', skip='z-')
        for j in range(4):
            for i in range(2):
                n, a, y = j * 2 + i, 1.9 + i * 2.1, 6.2 - j * 1.12
                B.box(K.dark, F, a - 0.04, a + 1.84, y - 0.04, y + 0.94, 0.0, 0.05, grain='x', skip='z-')
                B.picture(plaques, F, a, a + 1.8, y, y + 0.9, 0.054, n / 8, (n + 1) / 8)
    for k in (3, 5):
        K.bay_library(wall(k))
    F = wall(4)
    K.plain_door(F, grey, veneer, dy=7.0, studs=False)
    drape(B, F, mat_fabric('noren', '#1c2a54', '#24346a', scale=1.5), -2.0, 2.0, 5.2, 7.0, z=0.12, folds=5, amp=0.05)
    coffered_ceiling(B, alu, mat_plain('ceiling_tile', '#d8d8d2', 0.9), alu, cells=6, bw=0.12, drop=0.08, rose=False, bosses=False)
    for (x, z) in ((-9, -6), (9, -6), (-9, 6), (9, 6), (0, -11), (0, 11)):
        B.box(tube, IDENT, x - 2.2, x + 2.2, CEIL - 0.12, CEIL - 0.04, z - 0.5, z + 0.5, grain='x', skip='y+', minor=True)
        B.area(IDENT, (x, CEIL - 0.3, z), (x, 0, z), '#f2f5ff', 500, 4.2, 0.9)
    return finish(K, ('#3a4a44', None, 0), ('#eef2ff', 900))


ROOMS = {'private-club': club, 'tokyo': tokyo, 'kyoto': kyoto, 'taipei': taipei, 'imperial': imperial, 'dubai': dubai, 'al-fahidi-majlis': majlis,
         'new-york': new_york, 'shanghai': shanghai, 'modern-luxury': modern, 'hk-teahouse': teahouse, 'tokyo-janso': janso}
