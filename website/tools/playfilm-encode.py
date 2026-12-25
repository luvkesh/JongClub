"""Frames from playfilm.cjs -> website/video/play.mp4 (1920 x 960), play-720.mp4 (1280 x 640)
python3 website/tools/playfilm-encode.py FRAMES_DIR [NAME=play]
No grade: it is the game's own picture. The last half second dissolves back into the first frame, so the loop
returns to the start of the hand without a jump."""
import os, subprocess, sys, tempfile
from PIL import Image
src = sys.argv[1]
name = sys.argv[2] if len(sys.argv) > 2 else "play"
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "video")
fr = sorted(f for f in os.listdir(src) if f.endswith(".jpg"))
tmp = tempfile.mkdtemp(prefix="playfilm-")
head = Image.open(os.path.join(src, fr[0])).convert("RGB")
TAIL = 15
for i, f in enumerate(fr):
    a = os.path.join(src, f)
    k = (i - (len(fr) - TAIL - 1)) / TAIL
    if k > 0:
        Image.blend(Image.open(a).convert("RGB"), head, min(1, k)).save(os.path.join(tmp, f"{i:04d}.jpg"), quality=95)
    else:
        os.symlink(os.path.abspath(a), os.path.join(tmp, f"{i:04d}.jpg"))
def enc(dst, scale, crf):
    subprocess.run(["nice", "-n", "10", "ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(tmp, "%04d.jpg"), "-vf", f"{scale}format=yuv420p",
                    "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-profile:v", "high", "-g", "60", "-movflags", "+faststart", "-an", "-threads", "2", dst], check=True)
enc(os.path.join(out, name + ".mp4"), "", 25)
enc(os.path.join(out, name + "-720.mp4"), "scale=1280:640:flags=lanczos,", 27)
# The page keeps its sharper 3600 px still under the film (shots/play*.jpg), so no poster is written.
for f in (name + ".mp4", name + "-720.mp4"):
    print(f, os.path.getsize(os.path.join(out, f)) // 1024, "KB")
