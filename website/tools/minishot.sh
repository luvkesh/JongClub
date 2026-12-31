#!/bin/bash
# The three featured mini-games (website/minigames/feat-*.webp), taken in the game as it is today, then sized for the page.
#   npx vite --port 5311 &  then  bash website/tools/minishot.sh [WORKDIR]
set -e
cd "$(dirname "$0")/../.."
W=${1:-/tmp/minishot}; mkdir -p "$W"
shot() { node website/tools/minishot.cjs "$@"; }
shot solitaire "$W/solitaire.png" w=1200 h=633 dpr=4 set=gilt-porcelain "view=-32,24,0.87,5.5,-7.5"
# The phone's card is nearly square: its own picture, so no tile is cut.
shot solitaire "$W/solitaire-sm.png" w=800 h=660 dpr=3 set=gilt-porcelain "view=30,33,0.93,-1.5,-11"
shot dimensions "$W/dimensions.png" w=1200 h=633 dpr=2.4 set=obsidian "view=-35,17,0.8,3,-9"
shot triple "$W/triple.png" w=1200 h=633 dpr=2.4 set=jade pick=30,30,31,12,10 "view=-26,30,0.82,2,-6"
python3 - "$W" <<'PY'
import sys
from PIL import Image
W = sys.argv[1]
for src, name, size in [("solitaire", "feat-solitaire", 2400), ("solitaire", "feat-solitaire-1400", 1400), ("solitaire-sm", "feat-solitaire-sm", 1200), ("dimensions", "feat-dimensions", 1400), ("triple", "feat-triple", 1400)]:
    im = Image.open(f"{W}/{src}.png").convert("RGB")
    im = im.resize((size, round(size * im.height / im.width)), Image.LANCZOS)
    out = f"website/minigames/{name}.webp"
    im.save(out, quality=88, method=6)
    import os
    print(out, im.size, os.path.getsize(out) // 1024, "KB")
PY
