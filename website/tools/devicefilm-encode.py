"""Frames from devicefilm.cjs -> website/video/screen-learn.mp4 or screen-club.mp4, a small copy for phones, and the poster.
python3 website/tools/devicefilm-encode.py learn|club FRAMES_DIR
60 frames a second, each frame drawn at twice the size and reduced, so slow scrolling moves by less than a pixel.
The last half second dissolves back into the first frame. The poster is that first frame, so film and still line up."""
import io, json, os, subprocess, sys
from PIL import Image
which, src = sys.argv[1:3]
SIZE = {"learn": ((1600, 1000), (960, 600)), "club": ((1440, 1000), (864, 600))}[which]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "video")
fr = json.load(open(os.path.join(src, "frames.json")))
FPS, TAIL = 60, 30
head = Image.open(os.path.join(src, fr[0])).convert("RGB")
cache = {}
def jpeg(i):
    k = (i - (len(fr) - TAIL - 1)) / TAIL
    f = os.path.join(src, fr[i])
    if k > 0:
        key = (fr[i], round(k, 3))
        b = io.BytesIO()
        s = k * k * (3 - 2 * k)
        Image.blend(Image.open(f).convert("RGB"), head, min(1, s)).save(b, "JPEG", quality=96)
        return b.getvalue()
    if f not in cache:
        cache.clear()
        cache[f] = open(f, "rb").read()
    return cache[f]
def enc(name, size, crf):
    # the frames are JPEG (full range, BT.601): turned into the BT.709 every browser expects of a film this size, and marked so
    vf = f"scale={size[0]}:{size[1]}:flags=lanczos:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", "-vf", vf,
                          "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-profile:v", "high", "-g", "240", "-bf", "3", "-movflags", "+faststart", "-an",
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", os.path.join(out, name)], stdin=subprocess.PIPE)
    for i in range(len(fr)):
        p.stdin.write(jpeg(i))
    p.stdin.close()
    if p.wait():
        sys.exit(1)
    print(name, os.path.getsize(os.path.join(out, name)) // 1024, "KB")
head.resize(SIZE[0], Image.LANCZOS).save(os.path.join(out, f"screen-{which}-poster.jpg"), quality=88, progressive=True)
if "poster" not in sys.argv:
    enc(f"screen-{which}.mp4", SIZE[0], 21)
    enc(f"screen-{which}-720.mp4", SIZE[1], 23)
