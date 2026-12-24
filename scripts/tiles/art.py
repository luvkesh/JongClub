"""The drawn faces: the bird on the 1 of Bamboo, the flowers and seasons, the jokers and the animals.

All of it is drawn here, stroke by stroke, so nothing in the set depends on anyone else's artwork.
`bold` draws the heavier version that is shown when a tile is small on the screen.
"""
import math

from kit import Plate, along, circle, leaf, polar, ribbon, rot, rrect, spline

INK, RED, GREEN, BLUE = 'ink', 'red', 'green', 'blue'


def bird(bold=False):
    """A peacock on a bamboo perch, his train raised behind him."""
    P = Plate()
    base = (53, 84)
    # The train: nine feathers, the outer ones first so that each lies over the last.
    rays = [(-70, 57), (69, 44), (-51, 56), (50, 44), (-32, 46.5), (31, 42), (-13, 41), (9, 39.5)]
    for deg, ln in rays:
        tip = polar(base, ln, deg)
        body = [base, along(base, tip, 0.35), along(base, tip, 0.7), tip]
        P.stroke(GREEN, body, [3.0, 4.6, 8.6, 13.2, 11.6] if not bold else [4, 6, 10.5, 14.4, 12.6], rim=1.05 if not bold else 0.9)
        eye = along(base, tip, 0.93)
        if bold:
            P.cut(circle(*eye, 4.9))
            P.fill(BLUE, circle(*eye, 3.5))
            continue
        # Barbs: short ridges swept back from the quill.
        for t in (0.42, 0.52, 0.62, 0.72):
            q = along(base, tip, t)
            half = 2.0 + 3.6 * (t - 0.3)
            for sg in (-1, 1):
                P.ridge([along(base, tip, t - 0.03), polar(q, half + 1.9, deg + sg * 52)], 0.85)
        P.ridge([along(base, tip, 0.16), along(base, tip, 0.78)], 0.8)
        P.cut(circle(*eye, 5.0))
        P.fill(BLUE, circle(*eye, 4.0))
        P.cut(circle(*eye, 2.55))
        P.fill(RED, circle(*eye, 1.75))
    # Legs and the perch.
    for x0, x1 in ((40.5, 38.5), (48.5, 48)):
        P.stroke(RED, [(x0, 96), (x1, 104.5), (x1 - 0.5, 111)], [2.6, 2.1, 2.3] if not bold else 3.4, rim=0.9)
    P.stroke(GREEN, [(8, 115.6), (30, 114.6)], 6.4, rim=1)
    P.stroke(GREEN, [(33.2, 114.5), (60, 113.4)], 6.4, rim=1)
    if not bold:
        P.ridge([(11, 114.6), (27, 113.9)], 0.8)
        P.ridge([(36, 113.5), (57, 112.6)], 0.8)
    for x, y, tx, ty in ((14, 119, 7, 129.5), (17, 119, 20.5, 131), (22, 118.4, 33, 128.5)):
        P.fill(GREEN, leaf((x, y), (tx, ty), 5.4, 0.8), rim=0.9)
    # The body.
    P.fill(GREEN, spline([(30.5, 72), (35, 63), (46, 61), (57, 68), (66, 80), (62, 90), (52, 96.5), (41, 95), (32.5, 85)], True), rim=1.2)
    # The neck and head.
    neck = spline([(37.5, 40), (39.5, 47), (37.5, 55), (36, 62), (38, 70), (43, 77.5)])
    P.stroke(BLUE, neck, [9.5, 8.6, 9.4, 12.6, 17.5, 14], rim=1.2)
    P.fill(BLUE, circle(36.4, 38.6, 7.1, ry=6.3), rim=0)
    P.fill(RED, spline([(30.4, 36.2), (26, 37.2), (21.6, 40.6), (26.6, 41.2), (30.6, 41.4)], True), rim=0.9)
    # Crest: three plumes.
    for dx, dy, sx in ((-4.2, -10.5, -1.2), (1.4, -12.4, 0.2), (7.2, -10.8, 1.7)):
        a, b = (36.6 + sx, 32.4), (36.8 + dx, 34.6 + dy)
        P.stroke(BLUE, [a, along(a, b, 0.5, 0.5), b], 1.25 if not bold else 1.8)
        P.fill(RED if dx == 1.4 else BLUE, circle(*b, 1.9 if not bold else 2.3), rim=0.6)
    P.cut(circle(35.1, 37.7, 2.2))
    P.fill(INK, circle(34.9, 37.7, 1.15))
    if not bold:
        P.ridge(spline([(39.6, 34.8), (41, 38.6), (39.8, 42.6)]), 0.8)
        # Scale feathers on the breast.
        for y, x0, x1 in ((59.5, 32.5, 41.5), (65.5, 31, 43), (71.5, 31.5, 45)):
            n = 3
            for k in range(n):
                a = x0 + (x1 - x0) * k / n
                b = x0 + (x1 - x0) * (k + 1) / n
                P.ridge(spline([(a, y), ((a + b) / 2, y + 2.6), (b, y)]), 0.75)
    # The wing.
    P.fill(RED, spline([(45.5, 72), (54, 70.6), (63, 76), (70.5, 86.5), (60, 88.6), (50, 84.5)], True), rim=1.15)
    if not bold:
        for k in range(3):
            y = 75.6 + k * 3.4
            P.ridge(spline([(49.5 + k * 1.6, y), (57.5 + k * 1.2, y + 0.8), (66 + k * 0.4, y + 6.6 - k * 1.3)]), 0.8)
    return P


def blossom(P, ink, c, r, turn=0.0, bold=False, heart=GREEN):
    """An open five-petal flower."""
    for k in range(5):
        a = turn + k * 72 - 90
        q = polar(c, r * 0.60, a)
        P.fill(ink, circle(*q, r * 0.43, ry=r * 0.40, a=math.radians(a)), rim=0.55 if not bold else 0.4)
    if bold:
        P.cut(circle(*c, r * 0.27))
        P.fill(heart, circle(*c, r * 0.17))
        return
    P.cut(circle(*c, r * 0.24))
    for k in range(5):
        for off in (-13, 0, 13):
            a = turn + k * 72 - 90 + off
            ln = 0.62 if off == 0 else 0.52
            P.ridge([polar(c, r * 0.2, a), polar(c, r * ln, a)], 0.55)
            P.cut(circle(*polar(c, r * ln, a), 0.62))
    P.fill(heart, circle(*c, r * 0.155))


def bud(P, ink, c, r, deg, cup=GREEN):
    P.fill(ink, circle(*c, r, ry=r * 0.86, a=math.radians(deg)), rim=0.7)
    b = polar(c, r * 0.95, deg + 180)
    P.fill(cup, circle(*b, r * 0.42), rim=0.5)


def plum(P, bold):
    trunk = spline([(8, 129), (13, 116), (10, 103), (19, 90), (24, 76), (35, 66), (38, 55)])
    P.stroke(INK, trunk, [8.5, 7.6, 8, 6, 5.4, 4, 2.4] if not bold else [9.5, 9, 9, 7.4, 6.6, 5, 3.4])
    P.stroke(INK, spline([(19, 90), (33, 93), (46, 88), (60, 91), (76, 84), (92, 85)]), [5.6, 5, 4.6, 3.8, 3, 1.8] if not bold else [6.6, 6, 5.6, 5, 4, 3])
    P.stroke(INK, spline([(46, 88), (54, 77), (66, 70), (74, 60)]), [4, 3.2, 2.6, 1.6] if not bold else [5, 4.2, 3.6, 2.6])
    P.stroke(INK, spline([(12, 110), (24, 113), (38, 121), (52, 122)]), [5, 4, 3.4, 1.8] if not bold else [6, 5, 4.4, 3])
    if not bold:
        P.ridge(spline([(12, 124), (15.4, 114), (12.6, 104)]), 0.9)
        P.ridge(spline([(22, 88), (26, 77.5), (34, 69.6)]), 0.8)
    blossom(P, RED, (68, 99.5), 16.5, 8, bold)
    blossom(P, RED, (28, 68), 13.5, -20, bold)
    blossom(P, RED, (40, 106), 11, 30, bold)
    bud(P, RED, (74.5, 59), 4.6, -60)
    bud(P, RED, (91, 83), 4.4, 8)
    bud(P, RED, (55, 124), 4.2, 12)


def orchid(P, bold):
    k = 1.25 if bold else 1.0
    root = (44, 125.5)
    blades = [((8, 72), -13, 5.6), ((22, 53), -9, 6.4), ((93, 84), 14, 6.4), ((95, 107), 9, 5.4), ((7, 104), -10, 5.2), ((62, 60), 7, 6.0)]
    for tip, bend, w in blades:
        pts = [along(root, tip, t / 16, bend) for t in range(17)]
        P.stroke(GREEN, pts, [3.2 * k, w * k, w * 0.86 * k, w * 0.6 * k, 0.9 * k], rim=0.9)
        if not bold:
            P.ridge(pts[3:12], 0.65)
    P.stroke(GREEN, spline([(44.5, 123), (47, 106), (44, 90), (45, 78)]), [3, 2.4, 2, 1.8] if not bold else 3.4, rim=0.7)
    P.stroke(GREEN, spline([(47, 112), (56, 103), (68, 100)]), [2.4, 2, 1.8] if not bold else 3.2, rim=0.7)
    for c, r, tilt in (((44.5, 76), 19.5, -4), ((75, 97), 18, 16)):
        # Three sepals, two petals and a lip.
        for a, ln, w in ((-90, 1.0, 0.40), (-162, 0.98, 0.36), (-18, 0.98, 0.36), (-128, 0.72, 0.42), (-52, 0.72, 0.42)):
            P.fill(BLUE, leaf(polar(c, r * 0.12, a + tilt), polar(c, r * ln, a + tilt), r * w * k, 0, 0.55), rim=0.7)
            if not bold:
                P.ridge([polar(c, r * 0.3, a + tilt), polar(c, r * ln * 0.78, a + tilt)], 0.55)
        lip = polar(c, r * 0.44, 90 + tilt)
        P.fill(RED, spline([rot(q, math.radians(tilt), c) for q in ((c[0] - 1.6, c[1] + 0.6), (c[0] - r * 0.33, c[1] + r * 0.5), (c[0] - r * 0.16, c[1] + r * 0.82), (c[0] + r * 0.16, c[1] + r * 0.82), (c[0] + r * 0.33, c[1] + r * 0.5), (c[0] + 1.6, c[1] + 0.6))], True), rim=0.8)
        if not bold:
            P.cut(circle(*lip, 0.95))


def chrysanthemum(P, bold):
    c = (52, 82)
    P.stroke(GREEN, spline([(52, 100), (46, 114), (44, 127)]), [3.6, 3.4, 4] if not bold else 5)
    # Lobed leaves.
    for root, tip, sg in (((45, 116), (11, 112), -1), ((46, 117.5), (84, 120), 1)):
        for t, w, ln in ((0.0, 9, 1.0),):
            P.fill(GREEN, leaf(root, tip, 13 if not bold else 15, 1.5 * sg, 0.55), rim=0.9)
        dx, dy = tip[0] - root[0], tip[1] - root[1]
        base = math.degrees(math.atan2(dy, dx))
        for t, a in ((0.32, 46), (0.32, -46), (0.6, 40), (0.6, -40)):
            q = along(root, tip, t)
            P.fill(GREEN, leaf(q, polar(q, 11.5, base + a), 7 if not bold else 8.4, 0, 0.6))
        if not bold:
            P.ridge([along(root, tip, 0.04), along(root, tip, 0.86)], 0.8)
            for t, a in ((0.34, 46), (0.34, -46), (0.6, 40), (0.6, -40)):
                q = along(root, tip, t)
                P.ridge([q, polar(q, 7.8, base + a)], 0.65)
    rings = [(18, 34.5, 18, 9.4, 0), (18, 27.0, 13, 8.2, 10), (13, 19.5, 8, 7.4, 4), (8, 12.6, 3, 6.4, 0)]
    if bold:
        rings = [(14, 34.5, 14, 12.6, 0), (10, 23.5, 8, 11.5, 14), (6, 12.6, 2, 8.6, 0)]
    for n, r1, r0, w, off in rings:
        for k in range(n):
            a = k * 360 / n + off
            P.fill(RED, leaf(polar(c, r0 * 0.55, a), polar(c, r1, a), w, 0, 0.74), rim=0.62 if not bold else 0.7)
            if not bold and r1 > 15:
                P.ridge([polar(c, r1 - 7.5, a), polar(c, r1 - 2.6, a)], 0.5)
    P.cut(circle(*c, 4.4 if not bold else 5.4))
    P.fill(GREEN, circle(*c, 3.2 if not bold else 4.0))


def bamboo(P, bold):
    k = 1.2 if bold else 1.0
    # Two canes, each in jointed lengths.
    for x0, y0, x1, y1, w, cuts in ((17, 130, 27, 46, 9.4, (0.0, 0.27, 0.55, 0.80, 1.0)), (38, 130, 44, 62, 7.2, (0.0, 0.3, 0.64, 1.0))):
        for a, b in zip(cuts, cuts[1:]):
            p, q = along((x0, y0), (x1, y1), a + 0.012), along((x0, y0), (x1, y1), b - 0.012)
            P.fill(GREEN, ribbon([p, along(p, q, 0.06), along(p, q, 0.5), along(p, q, 0.94), q], [w * 1.18, w * 0.98, w * 0.92, w * 0.98, w * 1.18], cap=False), rim=0.6)
            if not bold:
                P.ridge([along(p, q, 0.16), along(p, q, 0.84)], 0.9)
    # Twigs with their leaves in fans.
    for root, joint, deg, n, ln in (((42.5, 82), (56, 72), 24, 5, 38), ((40.5, 104), (54, 104), 26, 5, 37)):
        P.stroke(GREEN, [root, joint], [2.4 * k, 1.8 * k], rim=0.6)
        for j in range(n):
            a = deg + (j - (n - 1) / 2) * 27
            L = ln * (1.0 - 0.11 * abs(j - (n - 1) / 2)) * (1.12 if j == 2 else 1)
            tip = polar(joint, L, a)
            if tip[0] > 95:
                tip = along(joint, tip, (95 - joint[0]) / (tip[0] - joint[0]))
            P.fill(GREEN, leaf(joint, tip, 8.8 * k, 1.2 * (1 if j < 2 else -1), 0.38), rim=0.8)
            if not bold:
                P.ridge([along(joint, tip, 0.12), along(joint, tip, 0.74)], 0.6)


def swallow(P, c, s, turn, bold):
    """A swallow in flight, seen from the side, heading right."""
    def T(pts):
        return [rot((c[0] + x * s, c[1] + y * s), math.radians(turn), c) for x, y in pts]

    # Far wing, forked tail, near wing, body, throat, beak.
    P.fill(BLUE, T(spline([(4, -3), (3, -16), (10, -33), (15, -18), (14, -5), (10, 1)], True)), rim=0.9)
    P.fill(BLUE, T(spline([(-9, 1), (-22, 1), (-40, -5), (-26, 6), (-12, 8)], True)), rim=0.9)
    P.fill(BLUE, T(spline([(-9, 4), (-20, 10), (-35, 19), (-18, 15.5), (-7, 9)], True)), rim=0.9)
    P.fill(BLUE, T(spline([(-12, 5), (-6, -1.4), (4, -5.4), (14, -7), (20.4, -5), (21.4, 0), (15, 5.6), (4, 8.4), (-6, 8.6)], True)), rim=1.0)
    P.fill(BLUE, T(spline([(8, -1), (1, -12), (-11, -23), (-27, -30), (-19, -17), (-10, -5), (0, 4)], True)), rim=1.0)
    P.fill(RED, T(spline([(20, 0.6), (16.4, 5), (10.6, 6.6), (13.6, 1.8), (17, -0.6)], True)), rim=0.8)
    P.fill(INK, T([(21, -4.4), (28, -2.4), (21.2, -0.6)]), rim=0.7)
    P.cut(T(circle(17, -3.6, 1.25)))
    if not bold:
        for a, b in (((3.4, -1), (-20.5, -25)), ((0, 1.2), (-14.5, -14)), ((9.6, -7), (10.6, -25)), ((-13, 4), (-31, -1.6)), ((-12, 7.6), (-27, 14.6))):
            P.ridge(T([a, b]), 0.8)


def spring(P, bold):
    swallow(P, (47, 73), 1.12, -12, bold)
    k = 1.25 if bold else 1.0
    P.stroke(INK, spline([(95, 101), (80, 106), (66, 113), (50, 114), (34, 121), (12, 124)]), [5.4 * k, 4.4 * k, 3.8 * k, 3 * k, 2.2 * k, 1.3 * k])
    P.stroke(INK, spline([(66, 113), (60, 121), (57, 129)]), [3 * k, 2.4 * k, 1.5 * k])
    blossom(P, RED, (79, 103.5), 13.5, 14, bold)
    blossom(P, RED, (45, 117.5), 9.4, -12, bold)
    bud(P, RED, (57, 129), 3.4, 100)
    bud(P, RED, (20, 122), 3.6, 200)
    for a, b in (((66, 113), (72, 127)), ((32, 121), (25, 131)), ((62, 112), (59, 101))):
        P.fill(GREEN, leaf(a, b, 5.4 * k, 1, 0.45), rim=0.7)


def summer(P, bold):
    """A lotus over its leaf and the water."""
    c = (50, 101)
    k = 1.2 if bold else 1.0
    P.fill(GREEN, spline([(6, 108), (20, 101), (50, 98.5), (80, 101), (94, 108), (82, 116.5), (50, 119.5), (18, 116.5)], True), rim=0.8)
    if not bold:
        for x in (-34, -21, -8, 8, 21, 34):
            P.ridge([(50 + x * 0.22, 108.5), (50 + x * 1.16, 116.6 - abs(x) * 0.13)], 0.8)
    # Petals from the back row to the front.
    rows = [((-58, -29, 0, 29, 58), 50, 15), ((-78, -45, -15, 15, 45, 78), 41, 15.5), ((-62, -30, 30, 62), 31, 14.5), ((0,), 36, 17)]
    for n, (angs, ln, w) in enumerate(rows):
        for a in angs:
            tip = polar(c, ln, a - 90)
            P.fill(BLUE if n % 2 == 0 else RED, leaf(polar(c, 1, a - 90), tip, w * (1.06 if bold else 1), 0, 0.56), rim=0.85)
            if not bold:
                for o in (-0.16, 0, 0.16):
                    b = polar(c, ln * 0.86 * math.cos(o * 1.4), a - 90 + math.degrees(o) * 0.75)
                    P.ridge([polar(c, ln * 0.62, a - 90 + math.degrees(o) * 0.55), b], 0.6)
    for y, x0, x1 in ((124.5, 14, 64), (129.5, 40, 88)):
        P.stroke(BLUE, spline([(x0, y), (x0 + (x1 - x0) * 0.25, y - 1.3), (x0 + (x1 - x0) * 0.5, y), (x0 + (x1 - x0) * 0.75, y + 1.3), (x1, y)]), [1 * k, 2.2 * k, 2.4 * k, 2.2 * k, 1 * k], rim=0.5)


MAPLE = ((0, 30, 9.6), (-37, 27, 9.0), (37, 27, 9.0), (-74, 21.5, 7.8), (74, 21.5, 7.8), (-116, 12.5, 6.0), (116, 12.5, 6.0))


def maple(P, ink, c, s, turn, bold):
    """The seven-lobed leaf of a Japanese maple, its stalk at `c`, pointing `turn` degrees from upright."""
    stalk = [polar(c, 0, 0), polar(c, 9 * s, turn + 96), polar(c, 17 * s, turn + 104)]
    P.stroke(ink, spline(stalk), [2.2 * s + 0.5, 1.7 * s + 0.4, 1.7 * s + 0.6], rim=0.7)
    lobes = [leaf(polar(c, 3.0 * s, a + turn + 90), polar(c, ln * s, a + turn - 90), w * s * (1.12 if bold else 1), 0, 0.46) for a, ln, w in MAPLE]
    for q in lobes:
        P.ridge(q, 2.0, True)
    for q in lobes:
        P.fill(ink, q)
    P.fill(ink, circle(*c, 5.2 * s))
    if not bold:
        for a, ln, w in MAPLE:
            P.ridge([polar(c, 0.6, a + turn - 90), polar(c, ln * s * 0.80, a + turn - 90)], 0.8 if s > 0.8 else 0.65)


def autumn(P, bold):
    k = 1.25 if bold else 1.0
    P.stroke(INK, spline([(5, 73), (18, 66), (33, 62), (47, 64), (62, 71), (78, 73), (95, 67)]), [4.6 * k, 3.8 * k, 3.4 * k, 3 * k, 2.6 * k, 2.2 * k, 1.3 * k])
    maple(P, RED, (32, 91), 1.18, 188, bold)
    maple(P, RED, (74, 98), 1.02, 160, bold)
    maple(P, GREEN, (17, 52), 0.62, -14, bold)


def winter(P, bold):
    """A pine bough under snow."""
    k = 1.25 if bold else 1.0
    P.stroke(INK, spline([(9, 126.5), (20, 119), (33, 113), (52, 98), (70, 93), (93, 78)]), [7.4 * k, 7 * k, 5.6 * k, 4.4 * k, 3.4 * k, 1.8 * k])
    P.stroke(INK, spline([(33, 113), (50, 117), (66, 114)]), [4 * k, 3.4 * k, 2.4 * k])
    P.stroke(INK, spline([(30, 114), (26, 99), (30, 86)]), [4.4 * k, 3.4 * k, 2.4 * k])
    for c, r, deg in (((30, 87), 24, -90), ((63, 95), 25, -74), ((65, 114.5), 20.5, -34)):
        n = 11 if not bold else 7
        for j in range(n):
            a = deg + (j - (n - 1) / 2) * (170 / (n - 1))
            P.stroke(GREEN, [c, polar(c, r * (1 - 0.10 * abs(j - (n - 1) / 2) / n), a)], [2.3, 2.1, 1.0] if not bold else [4.4, 4.0, 2.2], rim=0.35)
        P.fill(INK, circle(*c, 2.6 * k), rim=0.7)
    for c, r in (((16, 66), 9.5), ((86, 62), 8.0)):
        for a in (0, 60, 120):
            P.stroke(BLUE, [polar(c, r, a - 90), polar(c, r, a + 90)], 1.7 * k)
        if not bold:
            for a in range(0, 360, 60):
                q = polar(c, r * 0.58, a - 90)
                for sg in (-52, 52):
                    P.stroke(BLUE, [q, polar(q, r * 0.32, a - 90 + sg)], 1.3)


PLANTS = {34: ('梅', RED, plum), 35: ('蘭', GREEN, orchid), 36: ('菊', RED, chrysanthemum), 37: ('竹', GREEN, bamboo), 38: ('春', BLUE, spring), 39: ('夏', BLUE, summer), 40: ('秋', BLUE, autumn), 41: ('冬', BLUE, winter)}


def flower(kind, bold=False):
    P = Plate()
    ch, ink, art = PLANTS[kind]
    art(P, bold)
    box = (52, 5.5, 95, 47)
    P.cut(rrect(51, 3, 98, 48.5, 3))
    P.glyph(ink, ch, box, 'kai')
    return P


def joker(bold=False):
    """A jester's cap over the word."""
    P = Plate()
    horns = [(RED, [(30, 74), (24, 55), (12, 45), (5.5, 55), (10, 63)], [26, 21, 13, 7, 4.4]), (GREEN, [(70, 74), (76, 55), (88, 45), (94.5, 55), (90, 63)], [26, 21, 13, 7, 4.4]), (BLUE, [(50, 74), (50, 52), (52, 34), (57, 21), (66, 19)], [30, 25, 15, 8, 4.4])]
    for ink, pts, w in horns:
        path = spline(pts)
        P.stroke(ink, path, w, rim=1.3)
        if not bold:
            m = len(path)
            P.ridge(path[int(m * 0.10) : int(m * 0.80)], 1.0)
    for x, y in ((10.6, 68.6), (89.4, 68.6), (71.6, 20.4)):
        P.fill(RED if x != 71.6 else INK, circle(x, y, 5.2), rim=1.0)
        P.cut(circle(x, y, 1.6))
        if not bold:
            P.ridge([(x, y), (x, y + 4.6)], 1.0)
    P.fill(INK, rrect(14, 75, 86, 87.5, 3.4), rim=1.4)
    for k in range(6 if not bold else 5):
        n = 6 if not bold else 5
        x = 14 + 72 * (k + 0.5) / n
        P.cut([(x, 77.2), (x + 4.1, 81.2), (x, 85.2), (x - 4.1, 81.2)])
        P.fill(RED if k % 2 else GREEN, [(x, 78.6), (x + 2.7, 81.2), (x, 83.8), (x - 2.7, 81.2)])
    P.words(RED, 'JOKER', 50, 96, 88, 29)
    return P


TYPED = {43: ('花', RED, 'FLOWER'), 44: ('喜', BLUE, 'WINDS'), 45: ('元', GREEN, 'DRAGONS'), 46: ('合', INK, 'NUMBERS')}


def typed(kind, bold=False):
    """The four Vietnamese jokers: their character in a double frame, with the group they stand for."""
    P = Plate()
    ch, ink, word = TYPED[kind]
    P.fill(RED, rrect(9, 31, 91, 129, 7))
    t = 4.4 if not bold else 5.4
    P.cut(rrect(9 + t, 31 + t, 91 - t, 129 - t, 4.6))
    if not bold:
        P.fill(RED, rrect(16, 38, 84, 122, 3))
        P.cut(rrect(17.7, 39.7, 82.3, 120.3, 2.2))
    P.glyph(ink, ch, (25, 43, 75, 96), 'brush' if ch not in '元合' else 'kai')
    P.words(ink, word, 50, 101.5, 57, 14.4)
    return P


def cat(P, bold):
    """A lucky cat, one paw up."""
    k = 1.2 if bold else 1
    P.stroke(INK, spline([(66, 112), (82, 110), (88, 97), (80, 88), (74, 95)]), [8, 8, 7, 6, 4.4], rim=1.1)
    P.fill(INK, spline([(33, 78), (24, 92), (22, 107), (30, 113.5), (52, 114.5), (72, 113), (76, 104), (72, 90), (64, 78)], True), rim=1.1)
    P.fill(INK, spline([(24, 88), (17, 74), (14, 60), (19, 52.5), (27, 54.5), (28, 64), (33, 76)], True), rim=1.0)
    head = spline([(27, 60), (28, 44), (30, 33), (41, 39), (52, 38), (62, 39), (73, 33), (75, 45), (76, 60), (68, 71), (52, 75), (35, 71)], True)
    P.fill(INK, head, rim=1.3)
    for sg in (-1, 1):
        x = 51.5 + sg * 11.6
        P.cut(leaf((x - 5.4, 55), (x + 5.4, 55), 7.4, 0, 0.5))
        P.fill(GREEN, circle(x, 55, 2.3 if not bold else 2.6))
        P.cut([(51.5 + sg * 15, 43.6), (51.5 + sg * 20.4, 38.4), (51.5 + sg * 21, 47)])
    P.cut([(48.6, 60.6), (54.4, 60.6), (51.5, 64)])
    if not bold:
        P.ridge(spline([(43.5, 66), (47.5, 68), (51.5, 64.5), (55.5, 68), (59.5, 66)]), 0.9)
        for sg in (-1, 1):
            for y0, y1 in ((61, 58.8), (64, 64.6), (67, 70)):
                P.ridge([(51.5 + sg * 13, y0), (51.5 + sg * 24.6, y1)], 0.75)
        P.ridge(spline([(42, 113), (41, 104), (46, 98)]), 1.0)
        P.ridge(spline([(61, 113), (62, 104), (57, 98)]), 1.0)
        for x in (18, 22.4):
            P.ridge([(x, 54.5), (x + 0.4, 59)], 0.8)
    P.stroke(RED, spline([(34, 75.5), (44, 80), (54, 81), (64, 79), (71, 74.5)]), 4.4 * k, rim=0.9)
    P.fill(RED, circle(52, 86.4, 5.2), rim=1.0)
    if not bold:
        P.cut(circle(52, 85.4, 1.3))
        P.ridge([(52, 86), (52, 90.6)], 0.9)


def mouse(P, bold):
    P.stroke(RED, spline([(74, 106), (88, 108), (93, 96), (84, 86), (74, 80), (79, 69), (90, 70)]), [4.4, 3.8, 3.4, 3, 2.6, 2.2, 1.6] if not bold else 4.4, rim=0.9)
    P.fill(BLUE, spline([(7, 97.5), (15, 90), (24, 82), (34, 74), (48, 68), (62, 70), (74, 80), (79, 95), (75, 107), (60, 112), (40, 112), (24, 109), (12, 102)], True), rim=1.1)
    P.fill(BLUE, circle(33, 65.5, 12.2, ry=13), rim=1.3)
    P.cut(circle(33, 66.5, 7.6, ry=8.4))
    P.fill(RED, circle(33, 67, 6.1, ry=6.9))
    P.fill(BLUE, circle(19.5, 71, 6.4, ry=8.8, a=-0.5), rim=1.0)
    P.fill(BLUE, spline([(7, 97.5), (15, 88.5), (25, 80), (37, 78.5), (44, 88), (40, 101), (24, 106), (12, 102)], True), rim=1.0)
    P.fill(RED, circle(8.2, 97.2, 3.0), rim=0.8)
    P.cut(circle(23.5, 89, 3.1))
    P.fill(INK, circle(23.2, 89.2, 1.9))
    for x in (33, 62):
        P.fill(BLUE, spline([(x - 8, 111), (x - 2, 107.5), (x + 6, 109), (x + 6.5, 114.5), (x - 7, 114.8)], True), rim=0.9)
    if not bold:
        for y0, y1 in ((96, 91.5), (98.4, 97), (100.6, 102.4)):
            P.ridge([(16, y0 + 1), (35, y1)], 0.75)
        P.ridge(spline([(56, 108), (50, 97), (56, 85), (68, 84)]), 1.0)


def rooster(P, bold):
    # Tail: sickle feathers, the far ones first.
    for pts, ink in (([(58, 88), (74, 78), (92, 82), (95, 99)], GREEN), ([(57, 86), (72, 66), (91, 66), (96, 84)], BLUE), ([(55, 84), (66, 57), (83, 51), (94, 66)], GREEN), ([(52, 82), (58, 56), (70, 48), (80, 49)], BLUE)):
        P.stroke(ink, spline(pts), [5, 9.5, 8.4, 2.6] if not bold else [6, 11, 10, 4], rim=1.0)
        if not bold:
            q = spline(pts)
            P.ridge(q[4 : int(len(q) * 0.8)], 0.8)
    for x0, x1 in ((44, 42), (54, 55)):
        P.stroke(INK, [(x0, 100), (x1, 111)], 3 if not bold else 4)
        for dx in (-6.4, 0.6, 5.4):
            P.stroke(INK, [(x1, 110.4), (x1 + dx, 114.4)], [2.6, 1.8] if not bold else 3.2)
    P.fill(RED, spline([(25, 78), (28, 64), (30, 52), (40, 51), (47, 62), (57, 73), (68, 80), (66, 92), (56, 101), (42, 103), (30, 95)], True), rim=1.1)
    # Neck hackle and head.
    P.fill(INK, spline([(28, 45), (36, 39), (43, 46), (45, 58), (50, 70), (42, 74), (34, 73), (26, 74), (28, 60)], True), rim=1.0)
    if not bold:
        for x0, x1 in ((31.5, 30), (36, 37), (40.2, 44)):
            P.ridge(spline([(x0, 54), ((x0 + x1) / 2 - 0.4, 63), (x1, 70.6)]), 0.85)
    P.fill(RED, spline([(28, 41), (27, 33.5), (32, 36), (33.6, 28.6), (37.8, 34.4), (42.4, 29.6), (43, 37), (47.6, 38.4), (43, 45), (35, 40)], True), rim=0.8)
    P.fill(RED, spline([(27, 51), (23.6, 57), (26, 63), (30, 59), (30.4, 52)], True), rim=0.8)
    P.fill(BLUE, [(28.4, 44.6), (17.4, 49.2), (28, 51.2)], rim=0.8)
    P.cut(circle(33.4, 46.4, 2.2))
    P.fill(GREEN, circle(33.2, 46.4, 1.3))
    P.fill(BLUE, spline([(40, 80), (52, 77), (64, 84), (69, 91), (56, 95), (45, 91)], True), rim=1.1)
    if not bold:
        for k in range(2):
            P.ridge(spline([(45 + 2 * k, 82.6 + 3.8 * k), (55, 82.8 + 3.6 * k), (64.6, 88.4 + 1.8 * k)]), 0.85)


def centipede(P, bold):
    path = spline([(78, 43), (60, 38), (39, 41), (27, 52), (34, 64), (52, 69), (70, 74), (78, 86), (68, 98), (48, 102), (27, 100), (12, 104)], n=40)
    ln = [0.0]
    for p, q in zip(path, path[1:]):
        ln.append(ln[-1] + math.dist(p, q))
    n = 21 if not bold else 17

    def at(d):
        i = min(range(len(ln)), key=lambda j: abs(ln[j] - d))
        a, b = path[max(0, i - 6)], path[min(len(path) - 1, i + 6)]
        return path[i], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))

    step = ln[-1] / (n - 0.4)
    seg = [at(step * i) for i in range(n)]
    for i in range(1, n):
        c, d = seg[i]
        for sg in (-1, 1):
            r = 11.6 if i < n - 3 else 9.6
            P.stroke(RED, [polar(c, 3, d + sg * 90), polar(c, r * 0.72, d + sg * 80), polar(c, r, d + sg * 62)], [2.4, 2.0, 1.1] if not bold else [3.2, 3, 2], rim=0.3)
    e, d = seg[-1]
    for sg in (-1, 1):
        P.stroke(RED, [polar(e, 3, d), polar(e, 12, d + sg * 22)], [2.4, 1.2] if not bold else 2.8)
    for i in range(n - 1, 0, -1):
        c, d = seg[i]
        P.fill(GREEN, circle(*c, step * 0.56, ry=6.0 if i < n - 3 else 5.0, a=math.radians(d)), rim=0.75)
        if not bold:
            P.ridge([polar(c, 2.7, d + 90), polar(c, 2.7, d - 90)], 0.75)
    h, d = seg[0]
    d += 180
    for sg in (-1, 1):
        P.stroke(RED, spline([polar(h, 5, d + sg * 28), polar(h, 13, d + sg * 30), polar(h, 17.5, d + sg * 50)]), [2.2, 1.8, 1.2] if not bold else 2.8)
    P.fill(RED, circle(*h, 7.4, ry=7.8, a=math.radians(d)), rim=1.0)
    for sg in (-1, 1):
        P.cut(circle(*polar(h, 4.1, d + sg * 44), 1.5))


ANIMALS = {47: ('貓', INK, 'CAT', cat), 48: ('鼠', BLUE, 'MOUSE', mouse), 49: ('雞', RED, 'ROOSTER', rooster), 50: ('蜈', GREEN, 'CENTIPEDE', centipede)}


def animal(kind, bold=False):
    P = Plate()
    ch, ink, word, art = ANIMALS[kind]
    art(P, bold)
    P.words(ink, word, 50, 118.6, 72, 9.6)
    return P


def back(bold=False):
    """The back of the tile: a gilt frame with the club's key fret in its corners round a lotus, over a faint engraved trellis.

    Here 'ink' is a tone-on-tone cut and 'red' is gold laid into the cut. The far version (`bold`) is plainer but no
    heavier: seen small, the backs should stay quiet beside the faces.
    """
    P = Plate()
    GOLD, TONE = RED, INK
    H = 133.33
    k = 1.0
    m = 6.0  # the frame's distance from the edge of the face

    def ring(d, w, r, gap):
        """A gold frame `d` in from the edge, `w` wide, with an uncut margin of `gap` round it."""
        P.cut(rrect(d - gap, d - gap, 100 - d + gap, H - d + gap, r + gap))
        P.fill(GOLD, rrect(d, d, 100 - d, H - d, r))
        P.cut(rrect(d + w, d + w, 100 - d - w, H - d - w, max(0.6, r - w)))

    ring(m - 1.0, 2.1 * k, 6, 6)
    inside = m - 1.0 + 2.1 * k
    if not bold:
        ring(inside + 2.0, 0.95, 3.4, 1.9)
        inside += 2.95 + 1.6
        # The trellis: fine crossed lines inside the frame.
        def clipped(x, s):
            """The part of the line x + s*0.75*y that lies inside the frame."""
            ys = [inside + (H - 2 * inside) * t / 400 for t in range(401)]
            pts = [(x + s * y * 0.75, y) for y in ys if inside <= x + s * y * 0.75 <= 100 - inside]
            return [pts[0], pts[-1]] if len(pts) > 6 else None
        for i in range(-12, 24):
            for x, d in ((i * 9.09 + 4.5, 1), (i * 9.09 - 4.5, -1)):
                q = clipped(x, d)
                if q:
                    P.stroke(TONE, q, 0.95)
    # A key fret in every corner.
    fret = [(0, 18.5), (0, 0), (18.5, 0), (18.5, 13), (6.7, 13), (6.7, 6.5), (12.2, 6.5)]
    o = 14.4
    w = 1.75 * k
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        cx = o if sx > 0 else 100 - o
        cy = o if sy > 0 else H - o
        pts = [(cx + sx * x, cy + sy * y) for x, y in fret]
        if not bold:
            lo, hi = -3.4, 21.2
            box = [(cx + sx * x, cy + sy * y) for x, y in ((lo, lo), (hi, lo), (hi, 15.7), (2.7, 15.7), (2.7, hi), (lo, hi))]
            P.cut(box)
        # Square corners: every bar runs half its width past the turn.
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            e = w / 2
            P.fill(GOLD, [(min(x0, x1) - e, min(y0, y1) - e), (max(x0, x1) + e, min(y0, y1) - e), (max(x0, x1) + e, max(y0, y1) + e), (min(x0, x1) - e, max(y0, y1) + e)])
    # The lotus medallion.
    c = (50, H / 2)
    R = 25.0
    P.cut(circle(*c, R + 2.6))
    P.fill(GOLD, circle(*c, R))
    P.cut(circle(*c, R - 2.0 * k))
    if bold:
        for j in range(8):
            P.fill(GOLD, leaf(polar(c, 7.6, j * 45), polar(c, R - 4.4, j * 45), 10.4, 0, 0.52), rim=1.1)
        P.cut(circle(*c, 6.6))
        P.fill(GOLD, circle(*c, 4.6))
        return P
    P.fill(GOLD, circle(*c, R - 3.4))
    P.cut(circle(*c, R - 4.3))
    # Three rows of petals, the back row first, each with its midrib.
    for n, r0, r1, wide, turn, rib in ((12, 8.0, R - 5.4, 8.2, 15, 1), (12, 5.0, 15.2, 6.6, 0, 1), (8, 2.4, 9.8, 5.0, 22.5, 0)):
        for j in range(n):
            t = j * 360 / n + turn
            P.fill(GOLD, leaf(polar(c, r0, t), polar(c, r1, t), wide, 0, 0.6), rim=0.75)
            if rib:
                P.ridge([polar(c, r0 + (r1 - r0) * 0.42, t), polar(c, r1 - 2.6, t)], 0.7)
    P.cut(circle(*c, 3.7))
    P.fill(GOLD, circle(*c, 2.7))
    return P


def face(kind, bold=False):
    if kind == 18:
        return bird(bold)
    if kind < 42:
        return flower(kind, bold)
    if kind == 42:
        return joker(bold)
    if kind < 47:
        return typed(kind, bold)
    return animal(kind, bold)
