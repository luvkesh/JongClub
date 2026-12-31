"""Steam over the tea, written out as a film that loops without a seam.
python3 website/tools/scenes/steam.py OUT.mp4 [kind=cup|spout] [seconds=9] [still=OUT.png]      (needs numpy and scipy)
The steam is carried up through moving air: a slow draught that rises, and curls in it that grow with height. Every
curl comes round again in exactly the film's length, so the last frame runs into the first by itself.
Warm white on black, laid over a scene with mix-blend-mode: screen (parts/45-scenes.css). Every wisp has gone before it
could reach an edge of the film, so nothing is ever cut off."""
import subprocess, sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

out = sys.argv[1]
opt = dict(a.split("=", 1) for a in sys.argv[2:])
cup = opt.get("kind", "cup") == "cup"
secs, FPS = float(opt.get("seconds", 9)), 30
W, H = (384, 576) if cup else (240, 480)
R = W * (0.31 if cup else 0.03)                     # the mouth's half width
UP = H * (0.17 if cup else 0.24)                    # how fast the draught climbs, pixels a second
rng = np.random.default_rng(int(opt.get("seed", 7)))
y, x = np.arange(H, dtype=np.float32), np.arange(W, dtype=np.float32)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)        # y = 0 at the tea, upwards
cx = (W - 1) / 2
turn = 2 * np.pi / secs

# the curls: broad ones first, then finer and weaker
curls = []
for n, (size, push) in enumerate([(1.15, 0.34), (0.8, 0.34), (0.8, 0.3), (0.55, 0.32), (0.55, 0.3), (0.4, 0.27), (0.4, 0.26), (0.28, 0.22), (0.28, 0.2), (0.2, 0.15), (0.2, 0.14), (0.14, 0.09)]):
    kx = 2 * np.pi / (size * W * rng.uniform(0.85, 1.15))
    ky = 2 * np.pi / (size * W * rng.uniform(1.0, 1.7))
    beats = max(1, round(UP * rng.uniform(0.5, 0.85) * ky / turn))
    curls.append((kx, ky, beats * turn, rng.uniform(0, 6.28), rng.uniform(0, 6.28), push * UP / max(kx, ky)))
kx, ky, wt, px, py, amp = (np.array(c, np.float32) for c in zip(*curls))
Xs, Xc = np.sin(np.outer(x, kx) + px).T, (np.cos(np.outer(x, kx) + px) * kx).T
g = np.clip(y / H / 0.55, 0, 1)
grow, dgrow = 0.12 + 1.25 * g ** 1.3, np.gradient(0.12 + 1.25 * g ** 1.3)   # still at the tea, lively above it
lift = np.exp(-((x - cx) / (0.42 * W)) ** 2)[None, :]

def air(t):
    ph = np.outer(y, ky) - wt * t + py
    s, c = np.sin(ph), np.cos(ph) * ky
    u = ((c * grow[:, None] + s * dgrow[:, None]) * amp) @ Xs
    v = -((s * grow[:, None]) * amp) @ Xc + UP * (0.55 + 0.65 * lift)
    # drawn gently together as it climbs
    return u.astype(np.float32) - (X - cx) * 0.10 * np.clip(1 - Y / H * 1.5, 0, 1), v.astype(np.float32)

# where the steam leaves the tea: patches that drift about the surface and breathe
puffs = [(rng.uniform(-0.8, 0.8), rng.uniform(0.07, 0.2), int(rng.integers(1, 4)), rng.uniform(0, 6.28), int(rng.integers(1, 3)), rng.uniform(0.6, 1)) for _ in range(11)]
near = np.exp(-(Y / (0.035 * H)) ** 2)
def mouth(t):
    q = (X - cx) / R
    if not cup:
        return np.exp(-q ** 2) * (1 + 0.35 * np.sin(turn * 3 * t) + 0.2 * np.sin(turn * 7 * t + 1))
    s = 0
    for a, w, f, p, d, h in puffs:
        s = s + h * np.exp(-((q - a - 0.16 * np.sin(d * turn * t + p * 2)) / w) ** 2) * np.clip(0.25 + np.sin(f * turn * t + p), 0, None)
    return s * np.clip(1 - np.abs(q) ** 6, 0, 1)

def sample(f, a, b):
    return map_coordinates(f, [a, b], order=1, mode="constant", prefilter=False)

den = np.zeros((H, W), np.float32)
keen = np.clip(Y / H / 0.25 - 0.2, 0, 1)
dt, N, LIFE = 1 / FPS, round(secs * FPS), 4.4 if cup else 2.8
frames = []
for i in range(-round(8 * FPS), N):
    t = i * dt
    u, v = air(t)
    u, v = u * dt, v * dt
    # there and back once, so the fine threads stay fine
    fwd = sample(den, Y - v, X - u)
    sharp = fwd + 0.5 * keen * (den - sample(fwd, Y + v, X + u))
    den = np.clip(sharp, fwd * 0.75, fwd * 1.25 + 0.001) * np.exp(-dt / LIFE) + near * mouth(t).astype(np.float32) * dt * (4.2 if cup else 7)
    if i >= 0:
        frames.append(den.copy())

h01 = Y / H
top = np.clip((0.96 - h01) / 0.75, 0, 1)
side = np.clip(np.minimum(X, W - 1 - X) / (0.2 * W), 0, 1)
root = np.clip(h01 / (0.06 if cup else 0.01), 0, 1)
mask = (top * side * side * (3 - 2 * side) * root * root * (3 - 2 * root)).astype(np.float32)
f = np.clip(h01 * 1.25, 0, 1)
def picture(d):
    # crisp near the tea, softer as it thins
    d = (gaussian_filter(d, 1.0) * (1 - f * 0.8) + gaussian_filter(d, 7.0) * (0.18 + f * 0.8)) * mask
    return (1 - np.exp(-d * (1.25 if cup else 1.4))) ** 1.05 * 0.66
seq = [picture(d) for d in frames]
tint = np.array([255, 247, 232], np.float32)
noise = rng.random((H, W)).astype(np.float32) - 0.5
def rgb(a):
    a = a[::-1, :, None]
    return np.clip(a * tint + noise[:, :, None] * (a > 0.004) + 0.5, 0, 255).astype(np.uint8)
print("at the edges", max(max(a[-1].max(), a[0].max(), a[:, 0].max(), a[:, -1].max()) for a in seq), "brightest", round(float(max(a.max() for a in seq)), 2),
      "seam", round(float(np.abs(seq[0] - seq[-1]).mean() / np.abs(seq[1] - seq[0]).mean()), 2))
if "still" in opt:
    from PIL import Image
    Image.fromarray(np.concatenate([rgb(seq[int(k * N / 7)]) for k in range(7)], axis=1)).save(opt["still"])
if out != "-":
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-profile:v", "high", "-g", "150", "-movflags", "+faststart", "-an", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", out], stdin=subprocess.PIPE)
    for a in seq:
        p.stdin.write(rgb(a).tobytes())
    p.stdin.close()
    sys.exit(p.wait())
