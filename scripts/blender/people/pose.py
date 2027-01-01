"""How each regular sits. The table's edge is EDGE metres in front of the figure's origin and TOP metres above it is where its
top lies (z = 0); wrists are put where they should rest and the elbows follow."""
import math

import bpy                                                                  # noqa: F401  (mathutils comes with it)
from mathutils import Matrix, Vector

EDGE = 0.418                                                                # the table's edge: 1.22 of the room's units at 2.92 a metre
EYES = 0.440                                                                # how high the eyes are over the table's top
FACE = -0.215                                                               # and how far in front of the origin


def rot(degrees, axis):
    return Matrix.Rotation(math.radians(degrees), 3, axis)


def limb(B, s, wrist, pole):
    """Bend one arm so that its wrist comes to rest at a point; `pole` is where the elbow points."""
    a, b = f'upper.{s}', f'lower.{s}'
    S, W = B.at(a), Vector(wrist)
    la, lb = (B.at(a, 1) - B.at(a)).length, (B.at(b, 1) - B.at(b)).length
    d = W - S; L = min(d.length, (la + lb) * 0.985); d.normalize()
    c = (la * la + L * L - lb * lb) / (2 * la * L); h = la * math.sqrt(max(0, 1 - c * c))
    p = Vector(pole); p = (p - d * p.dot(d)).normalized()
    E = S + d * (la * c) + p * h
    B.aim(a, E - S); B.aim(b, S + d * L - E)


def palm(B, s, along, up, share=0.75):
    """Turn a hand so that it points `along` with its back facing `up`; most of the turning happens in the forearm."""
    k = 1 if s == 'l' else -1
    def frame():
        m = (B.at(f'finger-3-1.{s}') - B.at(f'palm.{s}')).normalized(); w = B.at(f'finger-2-1.{s}') - B.at(f'finger-5-1.{s}')
        n = (w.cross(m) * k).normalized()
        return m, n
    d = (B.at(f'lower.{s}', 1) - B.at(f'lower.{s}')).normalized(); m, n = frame()
    f = lambda v: (v - d * v.dot(d)).normalized()
    a = f(n).angle(f(Vector(up))); sgn = 1 if f(n).cross(f(Vector(up))).dot(d) > 0 else -1
    B.twist(f'lower.{s}', math.degrees(a) * sgn * share)
    m, n = frame(); al = Vector(along).normalized(); u = Vector(up); u = (u - al * u.dot(al)).normalized()
    F0 = Matrix((m, n.cross(m), n)).transposed(); n2 = (n - m * n.dot(m)).normalized(); F0 = Matrix((m, n2.cross(m), n2)).transposed()
    F1 = Matrix((al, u.cross(al), u)).transposed()
    B.turn(f'palm.{s}', F1 @ F0.inverted())


def curl(B, s, amounts, spread=0.0, thumb=(8, 10, 12)):
    """Bend the fingers: `amounts` gives (first, middle, last joint) in degrees for index to little finger."""
    k = 1 if s == 'l' else -1
    m = (B.at(f'finger-3-1.{s}') - B.at(f'palm.{s}')).normalized(); w = (B.at(f'finger-2-1.{s}') - B.at(f'finger-5-1.{s}')).normalized(); n = (w.cross(m) * k).normalized()
    for f in range(2, 6):
        A = amounts[f - 2]
        if spread: B.turn(f'finger-{f}-1.{s}', Matrix.Rotation(math.radians(spread * (3.4 - f) * k), 3, n))
        for j in range(1, 4):
            d = (B.at(f'finger-{f}-{j}.{s}', 1) - B.at(f'finger-{f}-{j}.{s}')).normalized(); ax = d.cross(-n).normalized()
            B.turn(f'finger-{f}-{j}.{s}', Matrix.Rotation(math.radians(A[j - 1]), 3, ax))
    for j in range(1, 4):
        d = (B.at(f'finger-1-{j}.{s}', 1) - B.at(f'finger-1-{j}.{s}')).normalized(); t = (m * 0.6 - n * 0.5 - w * 0.2).normalized(); ax = d.cross(t)
        if ax.length > 1e-3: B.turn(f'finger-1-{j}.{s}', Matrix.Rotation(math.radians(thumb[j - 1]), 3, ax.normalized()))


SOFT = ((14, 22, 12), (18, 26, 14), (22, 28, 16), (26, 30, 18))
FLAT = ((4, 10, 6), (5, 12, 7), (7, 14, 8), (9, 16, 10))
FIST = ((52, 78, 40), (58, 82, 42), (62, 84, 44), (64, 84, 44))


def sit(B, lean=13, chin=0.0, tilt=0.0, turned=0.0):
    """The seat: thighs level, trunk leaning to the table, head up again. Moves the figure so that the eyes come to rest over
    the origin's front, at EYES above the table's top (z = 0)."""
    for s, k in (('l', 1), ('r', -1)):
        B.aim(f'thigh.{s}', (0.20 * k, -1, -0.06)); B.aim(f'calf.{s}', (0.02 * k, 0.42, -0.91)); B.scale(f'calf.{s}', 0.70)     # the table is low for them: feet drawn back, out of sight
    B.turn('hips', rot(4, 'X'))
    for b, q in (('waist', 0.24), ('ribs', 0.26), ('chest', 0.28), ('top', 0.22)): B.turn(b, rot(lean * q, 'X') @ rot(turned * q, 'Z'))
    B.turn('neck', rot(-lean * 0.5, 'X') @ rot(-turned * 0.4, 'Z')); B.turn('head', rot(-lean * 0.45 - 4 + chin, 'X') @ rot(-turned * 0.6, 'Z') @ rot(tilt, 'Y'))
    e = (Vector(B.posed()[B.H.corners('joint-l-eye')].mean(0)) + Vector(B.posed()[B.H.corners('joint-r-eye')].mean(0))) / 2
    T = Matrix.Translation(Vector((0, FACE - e.y, EYES - e.z)))
    for k in B.M: B.M[k] = T @ B.M[k]


def rest(B, s, x, y=0.03, z=0.030, along=None, up=(0, 0, 1), fingers=SOFT, pole=None, spread=2.0, thumb=(8, 10, 12)):
    """A wrist on the table: `x` from the middle, `y` past the edge."""
    k = 1 if s == 'l' else -1
    limb(B, s, (x * k, -EDGE - y, z), pole or (0.55 * k, 0.35, -0.75))
    palm(B, s, along or (-0.45 * k, -1, -0.10), up); curl(B, s, fingers, spread, thumb)


def mei(B):          # attentive, forearms on the rail, one hand over the other
    sit(B, 13, chin=1, tilt=2); rest(B, 'l', 0.115, 0.012, along=(-1, -0.42, -0.02)); rest(B, 'r', 0.085, 0.030, z=0.046, along=(1, -0.40, -0.12), fingers=FLAT)



def rex(B):          # at ease: leaning back a little, one forearm along the rail, the other hand loosely closed beside it
    sit(B, 7, chin=-3, tilt=-3, turned=-5); rest(B, 'l', 0.165, 0.020, along=(-0.75, -0.75, -0.06)); rest(B, 'r', 0.150, 0.034, z=0.040, along=(0.55, -0.85, -0.16), up=(-0.35, 0, 1), fingers=LOOSE, thumb=(16, 18, 20))


def hiro(B):         # upright and neat, hands folded
    sit(B, 11, chin=2, tilt=4); rest(B, 'r', 0.080, 0.018, along=(1, -0.50, -0.02)); rest(B, 'l', 0.092, 0.034, z=0.046, along=(-1, -0.36, -0.12), fingers=FLAT)


def lucky(B):        # forward, chin up, both hands open on the felt as if about to clap
    sit(B, 16, chin=-2, tilt=-5, turned=6); rest(B, 'l', 0.185, 0.060, along=(-0.35, -1, -0.05), spread=5); rest(B, 'r', 0.150, 0.045, z=0.036, along=(0.62, -0.80, -0.12), up=(-0.25, 0, 1), spread=4)


def amara(B):        # still, straight-backed, one palm resting on the other
    sit(B, 6, chin=2, tilt=1); rest(B, 'l', 0.100, 0.022, along=(-1, -0.45, -0.02), fingers=FLAT); rest(B, 'r', 0.100, 0.026, z=0.048, along=(1, -0.42, -0.12), fingers=FLAT)


def lau(B):          # settled in: both forearms on the rail, one hand laid over the other wrist, looking over his glasses
    sit(B, 14, chin=3, tilt=-2); rest(B, 'r', 0.105, 0.016, along=(1, -0.46, -0.02)); rest(B, 'l', 0.120, 0.034, z=0.050, along=(-1, -0.34, -0.14), fingers=LOOSE)


def vanessa(B):      # back in her chair, one hand flat on the felt as if on a bet, the other at rest on the rail
    sit(B, 6, chin=-3, tilt=4, turned=7); rest(B, 'l', 0.190, 0.070, along=(-0.30, -1, -0.05), fingers=FLAT, spread=6); rest(B, 'r', 0.130, 0.018, along=(0.80, -0.70, -0.04))


def greta(B):        # square to the table, hands side by side
    sit(B, 10, chin=1, tilt=-4); rest(B, 'l', 0.110, 0.030, along=(-0.70, -0.85, -0.04)); rest(B, 'r', 0.110, 0.030, along=(0.70, -0.85, -0.04))


def dominic(B):      # elbows wide, leaning in, one hand closed round nothing yet
    sit(B, 16, chin=-3, tilt=5, turned=-5); rest(B, 'r', 0.190, 0.045, z=0.038, along=(0.55, -0.85, -0.14), up=(0.35, 0, 1), fingers=LOOSE, thumb=(16, 18, 20)); rest(B, 'l', 0.165, 0.030, along=(-0.75, -0.75, -0.05), spread=4)


def sora(B):         # as if at tea: straight, hands one on the other
    sit(B, 5, chin=4, tilt=0); rest(B, 'r', 0.092, 0.022, along=(1, -0.44, -0.02), fingers=FLAT); rest(B, 'l', 0.092, 0.030, z=0.047, along=(-1, -0.40, -0.12), fingers=FLAT)


def she(B):          # anyone: square to the table, hands side by side, head straight, so that hair parted on the left can be mirrored
    sit(B, 10); rest(B, 'l', 0.112, 0.028, along=(-0.72, -0.82, -0.04)); rest(B, 'r', 0.112, 0.028, along=(0.72, -0.82, -0.04))


def he(B):           # anyone: one hand over the other
    sit(B, 12, chin=-1); rest(B, 'r', 0.100, 0.020, along=(1, -0.46, -0.02)); rest(B, 'l', 0.112, 0.034, z=0.048, along=(-1, -0.38, -0.12), fingers=FLAT)


LOOSE = ((34, 46, 26), (40, 52, 28), (44, 54, 30), (48, 56, 30))
POSES = dict(mei=mei, rex=rex, hiro=hiro, lucky=lucky, amara=amara, lau=lau, vanessa=vanessa, greta=greta, dominic=dominic, sora=sora, she=she, he=he)
