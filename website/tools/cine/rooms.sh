#!/bin/bash
# Every room of the club, filmed in the game as it is today, each at a table and with a set that suit it: the Atelier's slow sway
# (video/orbit-ROOM.mp4 with its still rooms/room-ROOM-1800.jpg) and the World Tour's clip (video/room-ROOM*.mp4, -poster.jpg).
#   npx vite --port 4437 &  then  bash website/tools/cine/rooms.sh WORKDIR [ROOM ...]     (about 5 to 14 minutes a room without a GPU)
# Columns: room, table, tiles, tour variant (1 sweeps the other way), CRF, gamma, vignette divisor, how far the painted view is out of focus.
cd "$(dirname "$0")/../../.."
W=$1; shift; ONLY=" $* "; mkdir -p "$W"
while read -r room table tiles var crf gamma vig soft; do
  [ -z "$room" ] && continue
  [ "$ONLY" != "  " ] && [[ "$ONLY" != *" $room "* ]] && continue
  for shot in orbit room; do
    d="$W/$shot-$room"; [ -f "$d.jpg" ] && continue      # already shot in this WORKDIR
    rm -rf "$d"
    n=$([ $shot = orbit ] && echo 240 || echo 168)
    v=$([ $shot = orbit ] && echo 0 || echo "$var")
    node website/tools/cine/capture.cjs $shot "$d" "$room" 1920 1080 30 0 $n 1 "$v" "$table" "$tiles" rack-table "$soft" < /dev/null || { echo "FAILED $shot $room"; continue; }
    python3 website/tools/cine/encode.py "$d" "$shot-$room" 30 0 "$crf" "$crf" "$gamma" "$vig" < /dev/null && mv "$d/f0000.jpg" "$W/$shot-$room.jpg" && rm -rf "$d"
  done
  echo "DONE $room $(date -u +%H:%M)"
done <<'LIST'
jaipur calcutta-club sapphire 1 28 1.1 9 0
imperial jade-palace cinnabar 0 27 1.16 9 0
kyoto ocean bone-bamboo 1 27 1.04 10 1.6
shanghai art-deco emerald 1 27 1.16 9 0
modern-luxury marina-teal crystal 1 27 0.84 7 1.6
new-york manhattan noyer 0 27 1.22 10 0.35
tokyo-janso tokyo-night season-tokyo 0 27 1.1 10 0.6
hk-teahouse season-hongkong jade 1 27 1.16 10 0.6
taipei season-taipei season-taipei 0 27 1.32 10 0
al-fahidi-majlis dubai-gold gilt-porcelain 0 27 1.12 10 0
dubai season-dubai royal-gold 1 27 1.24 10 0.5
tokyo midnight-club amethyst 0 27 1.1 10 0
private-club classic-green classic-ivory 1 28 1.12 10 0
LIST
