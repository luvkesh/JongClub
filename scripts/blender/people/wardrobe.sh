# bash wardrobe.sh [OUT_DIR [she he]] : every part of the wardrobe (wardrobe.py), four at a time; about ten minutes for both.
# PYTHON is one that has Blender's module (bpy). Says what went wrong and stops, or nothing.
cd "$(dirname "$0")"
out=${1:-../../../public/models/people/parts}; who=${2:-she he}; log=$(mktemp -d)
run() { printf '%s\n' "$@" | xargs -P 4 -I{} bash -c 'set -- {}; l='"$log"'/$1-${2//:/-}.log; '"${PYTHON:-python3}"' -W ignore wardrobe.py '"$out"' $1 $2 > $l 2>&1 || { echo "$1 $2 failed:"; tail -n 5 $l; exit 255; }'; }
all() { for w in $who; do for t in "$@"; do echo "$w $t"; done; done; }
styles=$(sed -n "s/^STYLES = (\(.*\))/\1/p" hair.py | tr -d "',")
mapfile -t bodies < <(all body); mapfile -t clothes < <(all blazer sweater kimono qipao kandura)
mapfile -t suits < <(all suit); mapfile -t rest < <(all $(printf 'hair:%s ' $styles) things beards marks $(printf 'skin:%s ' {0..11}))
# Each of these needs what the one before it has made (a suit is the blazer's cloth).
run "${bodies[@]}" && run "${clothes[@]}" && run "${suits[@]}" && run "${rest[@]}" && "${PYTHON:-python3}" -W ignore wardrobe.py "$out" index > "$log/index.log"
