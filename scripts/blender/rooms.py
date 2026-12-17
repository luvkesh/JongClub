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


def coffered_ceiling(B, beam, field, metal, y=CEIL, a=A, drop=0.7, cells=3, rose=True, glow=None):
    """A ceiling of deep coffers: the field above, a grid of beams below it, a rose over the table."""
    pts = octagon(a, y)
    B.face(field, pts, [(p[0] * 0.2, p[2] * 0.2) for p in pts], minor=True)
    span = a * 2
    step = span / cells
    bw = 0.7
    for i in range(1, cells):
        c = -a + i * step
        # beams run the full width; the corners are hidden behind the cornice and columns
        ext = a - 0.2
        B.box(beam, IDENT, -ext, ext, y - drop, y, c - bw / 2, c + bw / 2, grain='x', skip='y+', minor=True)
        B.box(beam, IDENT, c - bw / 2, c + bw / 2, y - drop, y, -ext, ext, grain='z', skip='y+', minor=True)
        for j in range(1, cells):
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


def wainscot_wall(B, F, wood, field, metal, panels=5, y_rail=1.4, y_frieze=9.7, y_top=CEIL, upper=None, upper_mat=None, cut=None):
    """The dressing every club wall shares: skirting, a wainscot of fielded panels, a dado rail, the
    upper wall (plain or panelled, optionally with a hole `cut` = (x0, x1, y0, y1) left for a niche),
    a frieze with a brass line and the cornice."""
    upper_mat = upper_mat or wood
    x0, x1 = -HW, HW
    zf = 0.07
    baseboard(B, F, wood, x0, x1)
    B.quad(wood, F, (x0, FLOOR_Y, 0), (x1, FLOOR_Y, 0), (x1, FLOOR_Y + 0.6, 0), (x0, FLOOR_Y + 0.6, 0))
    panelling(B, F, wood, x0, x1, FLOOR_Y + 0.55, y_rail - 0.1, zf, panels, field, inlay=metal)
    rail(B, F, wood, x0, x1, y_rail)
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
        self.dress(F, upper_mat=self.wall, cut=(-dx, dx, 1.0, dy))
        for s in (-1, 1):
            a, b = (0.03, dx) if s > 0 else (-dx, -0.03)
            B.quad(leaf, F, (a, FLOOR_Y, -0.12), (b, FLOOR_Y, -0.12), (b, dy, -0.12), (a, dy, -0.12), grain='y')
            for (ya, yb) in ((FLOOR_Y + 0.5, 1.6), (2.0, dy - 0.5)):
                raised_panel(B, F, leaf, a + 0.35, b - 0.35, ya, yb, -0.12, self.field, depth=0.07, inlay=self.metal)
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


ROOMS = {'private-club': club}
