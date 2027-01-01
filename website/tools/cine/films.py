"""The website's films: shot in the game's own 3D room (shot.ts, capture.cjs), graded, and packed into website/video and website/rooms.

  npx vite --port 4437 &        (best from a git worktree of its own: the film must not see the game's source half edited)
  python3 website/tools/cine/films.py WORK FILM SHAPE [ROOM ...] [--shoot | --pack | --stills]

FILM   opening (one turn in each room), win (the hand that is won), club (friends sit down opposite), last (Mei, the page's last
       picture), rooms (the cards in the row of rooms)
SHAPE  up (held upright: a phone, an iPad; the page's words lie on the lower third) or wide (a computer, an iPad on its side; the
       words lie on the left, so the middle of the picture stands right of centre). The rooms' cards are only upright.
ROOM   films only these rooms anew, then packs the whole film again. To film everything anew, give it an empty WORK folder.

Each film is written with its own first frame as its still: any other picture would jump when the film comes in. WORK keeps the
frames (a gigabyte or two for a film); what is there already is not shot again. Without a graphics card a frame takes 2 to 3 seconds
a worker: 10 to 15 minutes for the opening. WORKERS=3 in front says how many to run at once. --shoot leaves the packing for later
(--pack): packing writes into the website. --stills writes only the stills again, from the same frames.

The films are shot at 1440 lines and come in three sizes: NAME-1440 for large screens that play it smoothly, NAME for every screen,
NAME-720 for slow lines (src/parts/10-films.js chooses).
"""
import os, queue, shutil, subprocess, sys, tempfile, threading
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.normpath(os.path.join(HERE, "..", ".."))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if len(args) < 3: sys.exit(__doc__)
WORK, FILM, SHAPE, ONLY = os.path.abspath(args[0]), args[1], args[2], args[3:]
# room, table, tiles, who sits there; in the order the opening goes through them
ROOMS = [(*l.split("|")[0].split(), l.split("|")[1].strip()) for l in open(os.path.join(HERE, "opening.txt"), encoding="utf-8") if l.strip() and not l.startswith("#")]
# How each room is developed: gamma (the sunlit ones are held back, the night ones lifted) and how much the lights glow.
LIGHT = {"jaipur": 1.06, "tokyo": 1.06, "hk-teahouse": 0.98, "new-york": 1.12, "modern-luxury": 0.84, "taipei": 1.02, "shanghai": 1.08, "al-fahidi-majlis": 0.94, "tokyo-janso": 1.12, "private-club": 1.06}
GLOW = {"modern-luxury": 0.3}
BEAT = 2  # seconds in each room of the opening (shot.ts has the same)
# shot, room, table, tiles, company (right, opposite, left; people.ts), seconds, pictures a second, of those seconds dissolved into the beginning, gamma, glow, corners, quality, the lamp goes down at, moment for those who see no film
ONE = {
    "win": ("win", "jaipur", "calcutta-club", "classic-ivory", "-, Kavya Iyer, -", 9, 60, 0, 1.04, 0.5, 6.5, 27, 8.5, 7.4),
    "club": ("club", "private-club", "classic-green", "classic-ivory", "", 10, 60, 0, 1.0, 0.45, 6, 27, 9.5, 8.9),
    "last": ("last", "dubai", "season-dubai", "sapphire", "", 9, 30, 1, 1.0, 0.5, 6.5, 28, None, None),
}
if FILM == "rooms": W, H = 720, 1160
elif SHAPE == "up": W, H = 1440, 2560
else: W, H = 2560, 1440
NAME = f"{FILM}-{SHAPE}"; DIR = os.path.join(WORK, NAME); os.makedirs(DIR, exist_ok=True)
run = lambda *a, **k: subprocess.run([str(x) for x in a], check=True, **k)


# ---- shooting
def part(name, *capture, roll=False):
    """One worker's share of a film: capture.cjs ... into DIR/name, unless it is there."""
    def go():
        if os.path.exists(f"{DIR}/{name}.ok"): return
        out = f"{DIR}/{name.split('.')[0]}"
        with open(f"{DIR}/{name}.log", "w") as log:
            subprocess.run(["node", os.path.join(HERE, "capture.cjs"), capture[0], out, *map(str, capture[1:])], check=True, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                           env={**os.environ, **({"ROLL": "1"} if roll else {})})
        open(f"{DIR}/{name}.ok", "w").close(); print("shot", NAME, name, flush=True)
    return go


def shoot(parts):
    todo, lost = queue.Queue(), []
    for p in parts: todo.put(p)
    def worker():
        while True:
            try: p = todo.get_nowait()
            except queue.Empty: return
            try: p()
            except Exception as e: lost.append(e)
    crew = [threading.Thread(target=worker) for _ in range(int(os.environ.get("WORKERS", 3)))]
    for t in crew: t.start()
    for t in crew: t.join()
    if lost: sys.exit(f"{len(lost)} parts failed, see {DIR}/*.log: {lost[0]}")


STILLS = "--stills" in sys.argv
if "--pack" not in sys.argv and not STILLS:
    for i, (room, *_) in enumerate(ROOMS):
        if room in ONLY:
            shutil.rmtree(f"{DIR}/{i}", ignore_errors=True)
            if os.path.exists(f"{DIR}/{i}.ok"): os.remove(f"{DIR}/{i}.ok")
    if FILM == "opening":
        shoot([part(f"{i}", "open", room, W, H, 30, 0, BEAT * 30, 1, i, table, tiles, "rack-table", i * BEAT, who) for i, (room, table, tiles, who) in enumerate(ROOMS)])
    elif FILM == "rooms":
        shoot([part(f"{i}", "deck", room, W, H, 30, 1, "", 1, 0, table, tiles) for i, (room, table, tiles, _) in enumerate(ROOMS) if not ONLY or room in ONLY])
    else:
        # three workers shoot a third of it each; what comes before their own part they only play through
        shot, room, table, tiles, who, secs, fps = ONE[FILM][:7]
        shoot([part(f"0.{i}", shot, room, W, H, fps, 0, secs * fps // 3, 1, 0, table, tiles, "rack-table", i * secs / 3, who, roll=True) for i in range(3)])

if "--shoot" in sys.argv: sys.exit()

# ---- developing: a soft glow round the lights, a little contrast, darker corners
TAG = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]  # without them a film is a shade off its still
# every step between RGB and YUV says which colours it means: left to itself ffmpeg takes bt601, and the cloth turns a shade darker
EXACT = "flags=lanczos+accurate_rnd+full_chroma_int"
YUV = f"scale=iw:ih:{EXACT}:out_color_matrix=bt709:out_range=tv,format=yuv420p"
RGB = f"scale={{}}:{EXACT}:in_color_matrix=bt709:in_range=tv,format=gbrp"
grade = lambda gamma, glow, corners: ("format=gbrp,split[a][b];[b]curves=all='0/0 0.6/0 1/1',gblur=sigma=%d[g];[a][g]blend=all_mode=screen:all_opacity=%s,eq=contrast=1.06:saturation=1.08:gamma=%s,vignette=angle=PI/%s,setsar=1"
                                      % (round(20 * min(W, H) / 1080) if FILM != "rooms" else 20, glow, gamma, corners))
tmp = tempfile.mkdtemp(prefix="film-", dir=WORK)


def develop(frames, fps, master, look, dissolve=0, at=0):
    """at: the one moment wanted when only the stills are made."""
    fr = sorted(f for f in os.listdir(frames) if f.endswith(".jpg")); n = len(fr) - dissolve
    seq = tempfile.mkdtemp(dir=tmp); first = round(at * fps)
    for i in range(first, first + 1 if STILLS else n):
        a, o = os.path.join(frames, fr[i]), f"{seq}/{i:04d}.jpg"
        if i < dissolve: Image.blend(Image.open(os.path.join(frames, fr[n + i])), Image.open(a), (i + 1) / (dissolve + 1)).save(o, quality=96)
        else: os.symlink(a, o)
    run("nice", "ffmpeg", "-v", "error", "-y", "-framerate", fps, "-start_number", first, "-i", f"{seq}/%04d.jpg", "-vf", f"{look},{YUV}", "-c:v", "libx264", "-preset", "ultrafast", "-qp", 8, *TAG, master)


def still(master, out, at=0, size=None, q=82):
    run("ffmpeg", "-v", "error", "-y", "-ss", at, "-i", master, "-frames:v", 1, "-vf", RGB.format(size or "iw:ih"), f"{tmp}/still.png")
    Image.open(f"{tmp}/still.png").convert("RGB").save(out, quality=q, method=6); print(out, os.path.getsize(out) // 1024, "KB")


def pack(master, outs, crf, fade=None):
    """outs: file, size (None: as shot), pictures a second (None: as shot)."""
    jobs = []
    for out, size, fps in outs:
        f = [RGB.format("iw:ih"), f"fade=t=out:st={fade}:d=0.42:color=0x04110c", YUV] if fade else []
        f += ([f"fps={fps}"] if fps else []) + ([f"scale={size}:flags=lanczos"] if size else []) + ["format=yuv420p"]
        jobs.append((out, subprocess.Popen([str(x) for x in ["nice", "ffmpeg", "-v", "error", "-y", "-i", master, "-vf", ",".join(f), "-c:v", "libx264", "-preset", "slow", "-crf", crf, "-profile:v", "high", "-g", 120, *TAG,
                                                             "-movflags", "+faststart", "-an", "-threads", 2, out]])))
    for out, j in jobs:
        if j.wait(): sys.exit(f"{out} was not written")
        mb = os.path.getsize(out) / 1048576; print(out, f"{mb:.1f} MB")
        if mb >= 25: sys.exit("Cloudflare Pages takes no file over 25 MB")


if FILM == "rooms":
    for i, (room, *_) in enumerate(ROOMS):
        if ONLY and room not in ONLY: continue
        develop(f"{DIR}/{i}", 30, f"{tmp}/m.mkv", grade(LIGHT.get(room, 1), GLOW.get(room, 0.5), 7), 30)
        if not STILLS: pack(f"{tmp}/m.mkv", [(f"{SITE}/rooms/up-{room}.mp4", None, None)], 30 if room == "jaipur" else 27)
        still(f"{tmp}/m.mkv", f"{SITE}/rooms/up-{room}.webp", q=80)
else:
    master, crf, fade, rest = f"{tmp}/m.mkv", 27, None, None
    if FILM == "opening":
        # hard cuts: when the room changes, only the world does
        rooms = ROOMS[:1] if STILLS else ROOMS
        for i, (room, *_) in enumerate(rooms): develop(f"{DIR}/{i}", 30, f"{tmp}/{i}.mkv", grade(LIGHT.get(room, 1), GLOW.get(room, 0.5), 6.5))
        open(f"{tmp}/list.txt", "w").write("".join(f"file '{tmp}/{i}.mkv'\n" for i in range(len(rooms))))
        run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", 0, "-i", f"{tmp}/list.txt", "-c", "copy", master)
    else:
        fps, over, gamma, glow, corners, crf, fade, rest = ONE[FILM][6:]
        develop(f"{DIR}/0", fps, master, grade(gamma, glow, corners), over * fps)
    half = 30 if FILM in ("win", "club") else None
    to = f"{SITE}/video/{NAME}"
    size, small = ("1080:1920", "720:1280") if SHAPE == "up" else ("1920:1080", "1280:720")
    if not STILLS: pack(master, [(f"{to}-1440.mp4", None, None), (f"{to}.mp4", size, None), (f"{to}-720.mp4", small, half)], crf, fade)
    still(master, f"{to}.webp", size=size)
    if rest:
        if STILLS: develop(f"{DIR}/0", fps, master, grade(gamma, glow, corners), over * fps, rest)
        still(master, f"{to}-rest.webp", 0 if STILLS else rest, size)
shutil.rmtree(tmp)
