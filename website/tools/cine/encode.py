"""Frames from capture.cjs -> the site's films.
python3 website/tools/cine/encode.py FRAMES_DIR NAME FPS LOOP_FRAMES [CRF] [CRF720] [GAMMA] [VIGNETTE]
LOOP_FRAMES > 0: the frames after it are dissolved into the head, so the film loops without a seam.
Writes website/video/NAME.mp4 (1080p), NAME-720.mp4 and NAME-poster.jpg; a light grade (bloom, vignette) on all three.
An Atelier room (NAME = orbit-ROOM) needs only the 1080p film and its still, website/rooms/room-ROOM-1800.jpg.
Every still is its film's own first frame: with any other, two pictures show through each other while the film comes in.
GAMMA (default 0.98) lifts the picture when above 1; VIGNETTE (default 5.2) is the divisor of the vignette angle, larger = lighter corners.
The hero is encoded with 1.12 and 7: a warm, bright room behind the title (1.22 and 8 for the older, darker room)."""
import os, subprocess, sys, tempfile
from PIL import Image
src, name, fps, loop = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
crf, crf720 = (sys.argv[5] if len(sys.argv) > 5 else "23"), (sys.argv[6] if len(sys.argv) > 6 else "25")
gamma, vig = (sys.argv[7] if len(sys.argv) > 7 else "0.98"), (sys.argv[8] if len(sys.argv) > 8 else "5.2")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "video")
fr = sorted(f for f in os.listdir(src) if f.endswith(".jpg"))
n = loop or len(fr)
tmp = tempfile.mkdtemp(prefix="cine-")
for i in range(n):
    a = os.path.join(src, fr[i])
    if loop and n + i < len(fr):
        k = (i + 1) / (len(fr) - n + 1)
        Image.blend(Image.open(os.path.join(src, fr[n + i])), Image.open(a), k).save(os.path.join(tmp, f"{i:04d}.jpg"), quality=96)
    else:
        os.symlink(os.path.abspath(a), os.path.join(tmp, f"{i:04d}.jpg"))
GRADE = ("format=gbrp,split[a][b];[b]curves=all='0/0 0.55/0 1/1',gblur=sigma=22[g];[a][g]blend=all_mode=screen:all_opacity=0.55,"
         f"eq=contrast=1.07:saturation=1.1:gamma={gamma},vignette=angle=PI/{vig}")
# BT.709 and marked so: a film without the mark is shown a shade off its still (up to 5 levels, seen as a jump)
TAG = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
def enc(dst, size, c):
    subprocess.run(["nice", "-n", "10", "ffmpeg", "-v", "error", "-y", "-framerate", fps, "-i", os.path.join(tmp, "%04d.jpg"),
                    "-vf", f"{GRADE},scale={size}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p",
                    "-c:v", "libx264", "-preset", "slow", "-crf", c, "-profile:v", "high", "-g", str(int(float(fps) * 2)), "-movflags", "+faststart", "-an", "-threads", "2", *TAG, dst], check=True)
enc(os.path.join(out, name + ".mp4"), "iw:ih", crf)
if name.startswith("orbit-"):
    still = os.path.join(out, "..", "rooms", f"room-{name[6:]}-1800.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "0000.jpg"), "-vf", f"{GRADE},scale=1800:-2:flags=lanczos", "-q:v", "3", still], check=True)
    for f in (os.path.join(out, name + ".mp4"), still):
        print(os.path.basename(f), os.path.getsize(f) // 1024, "KB")
    sys.exit()
enc(os.path.join(out, name + "-720.mp4"), "1280:720", crf720)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "0000.jpg"), "-vf", GRADE, "-q:v", "3", os.path.join(out, name + "-poster.jpg")], check=True)
for f in (name + ".mp4", name + "-720.mp4", name + "-poster.jpg"):
    print(f, os.path.getsize(os.path.join(out, f)) // 1024, "KB")
