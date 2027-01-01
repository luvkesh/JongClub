"""Places on the face, by the corners of the base mesh. Each line is given on the figure's own left (+x), from the middle
of the face outwards or from the nose outwards; `other` gives the same corner on the right."""
import numpy as np

UPPER_LIP = [455, 7214, 7210, 7215, 7169, 11956, 7170, 7171, 7168, 7167]      # just above the red of the upper lip
UPPER_RED = [466, 7222, 7219, 7216, 7211, 11953, 7207, 7173, 7172, 7184]      # and just inside it
LOWER_RED = [492, 7241, 7235, 7166, 7165, 7164, 10370, 7163, 7162]            # the lower edge of the red
LOWER_LIP = [5337, 11940, 11939, 7130, 7131, 7133, 11941, 7122, 7129]
MOUTH_LINE = [537, 7282, 7283, 7276, 7277, 11961, 7278, 7270, 7269, 7273]     # the last of the upper lip, where it has turned in
UPPER_LID = [11487, 11490, 11485, 11484, 11483, 11465, 11466, 11467, 11468, 11469, 11470, 11471]   # the edge the lashes stand on
LOWER_LID = [6854, 6856, 6837, 11695, 6834, 6831, 6828, 6825, 6820, 6817, 6814]
CREASE = [6880, 6892, 6935, 6934, 6933, 6930, 6929, 6931, 6932, 6922]         # the fold over the upper lid


class Mirror:
    """`other[i]`: the corner on the far side of the face from corner i."""

    def __init__(self, base):
        from mathutils import kdtree
        k = kdtree.KDTree(len(base))
        for i, p in enumerate(base): k.insert(p, i)
        k.balance()
        self.other = np.array([k.find((-p[0], p[1], p[2]))[1] for p in base], 'i4')

    def both(self, line):
        """A line from the right through the middle to the left, when it starts in the middle of the face."""
        r = [int(self.other[i]) for i in line[::-1]]
        return r[:-1] + list(line) if r[-1] == line[0] else r + list(line)


def inside(quads, border, start):
    """The faces reached from corner `start` without crossing the closed line `border`."""
    wall = set()
    n = len(border)
    for i in range(n): wall.add(frozenset((border[i], border[(i + 1) % n])))
    at = {}
    for k, q in enumerate(quads):
        for a in range(4):
            e = frozenset((int(q[a]), int(q[(a + 1) % 4])))
            if len(e) == 2: at.setdefault(e, []).append(k)
    seen = {k for k, q in enumerate(quads) if start in q}
    todo = list(seen)
    while todo:
        q = quads[todo.pop()]
        for a in range(4):
            e = frozenset((int(q[a]), int(q[(a + 1) % 4])))
            if e in wall: continue
            for k in at.get(e, ()):
                if k not in seen: seen.add(k); todo.append(k)
    return np.array(sorted(seen), 'i4')
