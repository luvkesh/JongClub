"""Frames from playfilm.cjs -> website/video/play.mp4 (1920 x 960), play-720.mp4 (1600 x 800: only tablets take it, and
they show it 1490 of their own pixels wide; the tiles must stay crisp)
python3 website/tools/playfilm-encode.py FRAMES_DIR [NAME=play]
play-phone: one film, 900 x 1948 (300 px wide on a 3x phone), and its still, website/shots/play-phone.jpg.
No grade: it is the game's own picture. At the end the lights go down on the table and come up again on the start of the
hand: a hand cannot run back to its beginning, and a dissolve would show two tables, one through the other."""
import io, os, subprocess, sys
from PIL import Image
src = sys.argv[1]
name = sys.argv[2] if len(sys.argv) > 2 else "play"
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "video")
fr = sorted(f for f in os.listdir(src) if f.endswith(".jpg"))
head = Image.open(os.path.join(src, fr[0])).convert("RGB")
need = {"play": (1920, 960), "play-phone": (975, 2110)}[name]
if head.size != need:
    sys.exit(f"the frames are {head.size}, not {need}")
dark = Image.new("RGB", head.size, (4, 10, 8))
DOWN, HOLD, UP = 12, 3, 14
smooth = lambda k: k * k * (3 - 2 * k)
def frames():
    for i, f in enumerate(fr):
        k = (i - (len(fr) - DOWN - 1)) / DOWN
        if k <= 0:
            yield open(os.path.join(src, f), "rb").read()
        else:
            yield jpeg(Image.blend(Image.open(os.path.join(src, f)).convert("RGB"), dark, smooth(min(1, k))))
    for i in range(HOLD):
        yield jpeg(dark)
    for i in range(1, UP + 1):
        yield jpeg(Image.blend(dark, head, smooth(i / (UP + 1))))
def jpeg(im):
    b = io.BytesIO()
    im.save(b, "JPEG", quality=95)
    return b.getvalue()
def enc(file, size, crf):
    # the frames are JPEG (full range, BT.601): turned into the BT.709 every browser expects of a film this size, and marked so
    vf = f"scale={size[0]}:{size[1]}:flags=lanczos:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p"
    p = subprocess.Popen(["nice", "-n", "10", "ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", "30", "-i", "-", "-vf", vf,
                          "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-profile:v", "high", "-g", "60", "-movflags", "+faststart", "-an", "-threads", "2",
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", os.path.join(out, file)], stdin=subprocess.PIPE)
    for b in frames():
        p.stdin.write(b)
    p.stdin.close()
    if p.wait():
        sys.exit(1)
    print(file, os.path.getsize(os.path.join(out, file)) // 1024, "KB")
if name == "play-phone":
    enc("play-phone.mp4", (900, 1948), 25)
    head.resize((900, 1948), Image.LANCZOS).save(os.path.join(out, "..", "shots", "play-phone.jpg"), quality=88, progressive=True)
else:
    enc("play.mp4", (1920, 960), 24)
    enc("play-720.mp4", (1600, 800), 25)
    # The page keeps its sharper 3600 px still under the film (shots/play*.jpg), so no poster is written.
