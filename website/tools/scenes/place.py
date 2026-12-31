"""Where a film lies in a scene: the CSS that lays a flat 16:10 (or any) sheet exactly over a screen seen at an angle.
    python place.py SCENE.json WIDTH HEIGHT [out=1.6]
Prints left, top, width, height and the transform, in the scene's own pixels (--k in the page), for src/parts/45-scenes.css.
The corners are pushed `out` pixels past the glass, under the bezel of the picture that lies over the film."""
import json
import sys

import numpy as np


def homography(w, h, quad):
    """(0,0) (w,0) (w,h) (0,h) to the quad: x' = (a x + b y + c) / (g x + h y + 1)."""
    A, B = [], []
    for (x, y), (u, v) in zip(((0, 0), (w, 0), (w, h), (0, h)), quad):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float))


def main(path, w, h, out=1.6):
    q = np.array(json.load(open(path))['screen'], float)
    m = q.mean(0)
    q = q + out * np.sqrt(2) * (q - m) / np.linalg.norm(q - m, axis=1, keepdims=True)
    o = q[0].copy()
    a, b, c, d, e, f, g, k = homography(w, h, q - o)
    print(f'left {o[0]:.2f}  top {o[1]:.2f}  width {w}  height {h}')
    print(f'transform: matrix({a:.6f}, {d:.6f}, {b:.6f}, {e:.6f}, 0, 0) perspective(calc(1000 * var(--k))) matrix3d(1, 0, {-1000 * g:.6f}, 0, 0, 1, {-1000 * k:.6f}, 0, 0, 0, 1, 0, 0, 0, 0, 1);')


if __name__ == '__main__':
    o = dict(v.split('=') for v in sys.argv[4:])
    main(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(o.get('out', 1.6)))
