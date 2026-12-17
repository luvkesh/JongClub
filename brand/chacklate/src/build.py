"""Chacklate LLP mark and logo, as chacklate.com shows them (2026-12-11).

Usage: python3 brand/chacklate/src/build.py <Cinzel-Bold.ttf> <Jost-SemiBold.ttf>
The mark is the studio's gold badge with three bites out of its top-right corner, a
chocolate panel and a gold play button pressed into it (the same geometry as the badge in
the chacklate.com header). The logo sets CHACKLATE (Cinzel Bold, gold foil) over
DIGITAL EXPERIENCES (Jost SemiBold, spaced caps between two short gold rules), both as
paths, so the files look the same in every browser with no web fonts. Needs fontTools
(and brotli for .woff2 input).
"""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
GOLD = "#e3b766"
GOLD_LO = "#8f5c22"
FOIL = ("#fff0c2", "#ecc171", "#b9813a")
INK = "#2a170d"

# The badge on a 100 box: a rounded square with three bites, its chocolate panel, the play button.
TILE = ("M26 4 L74 4 A6.799 6.799 0 0 0 78.421 13.908 A6.799 6.799 0 0 0 86.092 21.579 A6.799 6.799 0 0 0 96 26 "
        "L96 74 A22 22 0 0 1 74 96 L26 96 A22 22 0 0 1 4 74 L4 26 A22 22 0 0 1 26 4 Z")
PANEL = ("M26.7 11 L64.552 11 A3 3 0 0 1 67.411 13.091 A30 30 0 0 0 86.909 32.589 A3 3 0 0 1 89 35.448 "
         "L89 73.3 A15.7 15.7 0 0 1 73.3 89 L26.7 89 A15.7 15.7 0 0 1 11 73.3 L11 26.7 A15.7 15.7 0 0 1 26.7 11 Z")
PLAY = "M40.5 33 L40.5 67 L69.5 50 Z"


def run(fontfile, text, size, tracking=0.0):
    f = TTFont(fontfile)
    gs, cmap, upm = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
    s, x, cmds, bp = size / upm, 0.0, [], BoundsPen(f.getGlyphSet())
    for ch in text:
        g = cmap[ord(ch)]
        pen = SVGPathPen(gs, ntos=lambda v: ("%.2f" % v).rstrip("0").rstrip("."))
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x, 0)))
        gs[g].draw(TransformPen(bp, (s, 0, 0, -s, x, 0)))
        cmds.append(pen.getCommands())
        x += gs[g].width * s + tracking * size
    return " ".join(c for c in cmds if c), bp.bounds


def placed(fontfile, text, height, tracking, left, cy):
    """The text as one path whose capitals are `height` tall, starting at `left`, centred on `cy`."""
    _, (x0, y0, x1, y1) = run(fontfile, text, 1000, tracking)
    k = height / (y1 - y0)
    d, (x0, y0, x1, y1) = run(fontfile, text, 1000 * k, tracking)
    return d, left - x0, cy - (y0 + y1) / 2, x1 - x0


def badge(uid, size=240, mono=None):
    """The badge drawn on a `size` box at the origin."""
    k = size / 100
    if mono:
        return (f'<g transform="scale({k:g})"><path fill="{mono}" fill-rule="evenodd" d="{TILE} {PANEL}"/>'
                f'<path fill="{mono}" fill-opacity=".35" d="{PANEL}"/><path fill="{mono}" d="{PLAY}"/></g>')
    return f'''<defs>
<linearGradient id="{uid}g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff0c2"/><stop offset=".28" stop-color="#f1c873"/><stop offset=".62" stop-color="#d39a45"/><stop offset="1" stop-color="#8f5c22"/></linearGradient>
<linearGradient id="{uid}h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6d8" stop-opacity=".9"/><stop offset=".5" stop-color="#fff6d8" stop-opacity="0"/></linearGradient>
<radialGradient id="{uid}c" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#4a2a17"/><stop offset=".7" stop-color="#2a170c"/><stop offset="1" stop-color="#1a0d06"/></radialGradient>
<linearGradient id="{uid}p" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe9a8"/><stop offset=".5" stop-color="#eab35a"/><stop offset="1" stop-color="#b67a2c"/></linearGradient>
<clipPath id="{uid}k"><path d="{TILE}"/></clipPath>
</defs>
<g transform="scale({k:g})">
<path d="{TILE}" fill="url(#{uid}g)"/><rect x="4" y="4" width="92" height="46" fill="url(#{uid}h)" opacity=".35" clip-path="url(#{uid}k)"/>
<path d="{PANEL}" fill="url(#{uid}c)"/>
<path d="{PLAY}" fill="url(#{uid}p)" stroke="url(#{uid}p)" stroke-width="7" stroke-linejoin="round"/>
</g>'''


def lockup(cinzel, jost, uid, word=None, line=GOLD, mono=None):
    """Badge on the left; CHACKLATE over DIGITAL EXPERIENCES, the line set between two short rules,
    in the proportions of the chacklate.com header (line about 0.89 of the name's width)."""
    left, name_h = 288, 66
    _, _, _, w1 = placed(cinzel, "CHACKLATE", name_h, 0.06, 0, 0)
    _, _, _, w_unit = placed(jost, "DIGITAL EXPERIENCES", 100, 0.3, 0, 0)
    tag_h = 100 * 0.89 * w1 / w_unit
    gap, rule = 0.03 * w1, 0.06 * w1
    top = 120 - (name_h + 0.8 * name_h + tag_h) / 2
    name_cy, tag_cy = top + name_h / 2, top + 1.8 * name_h + tag_h / 2
    d1, tx1, ty1, w1 = placed(cinzel, "CHACKLATE", name_h, 0.06, left, name_cy)
    x2 = left + rule + gap
    d2, tx2, ty2, w2 = placed(jost, "DIGITAL EXPERIENCES", tag_h, 0.3, x2, tag_cy)
    span = w2 + 2 * (gap + rule)
    W = int(left + max(w1, span) + 12)
    fill = word or f"url(#{uid}f)"
    # the foil runs down the capitals' own height, as on the site (in the path's own, translated, space)
    defs = "" if word else (f'<defs><linearGradient id="{uid}f" gradientUnits="userSpaceOnUse" x1="0" y1="{name_cy - ty1 - name_h / 2:.1f}" x2="0" y2="{name_cy - ty1 + name_h / 2:.1f}">'
                            f'<stop offset="0" stop-color="{FOIL[0]}"/><stop offset=".48" stop-color="{FOIL[1]}"/>'
                            f'<stop offset="1" stop-color="{FOIL[2]}"/></linearGradient></defs>')
    name = f'<path fill="{fill}" transform="translate({tx1:.2f} {ty1:.2f})" d="{d1}"/>'
    rule_y = tag_cy - 0.9
    return W, f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 240" width="{W}" height="240" role="img" aria-label="Chacklate LLP, digital experiences">
{defs}
{badge(uid, 240, mono)}
{name}
<rect x="{left:.1f}" y="{rule_y:.2f}" width="{rule:.1f}" height="1.8" fill="{line}" opacity=".85"/>
<path fill="{line}" transform="translate({tx2:.2f} {ty2:.2f})" d="{d2}"/>
<rect x="{left + span - rule:.1f}" y="{rule_y:.2f}" width="{rule:.1f}" height="1.8" fill="{line}" opacity=".85"/>
</svg>'''


def main(cinzel, jost):
    def w(name, s):
        open(os.path.join(OUT, name), "w").write(s.strip() + "\n")
        print("wrote", name)
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" width="240" height="240" role="img" aria-label="Chacklate LLP"'
    w("chacklate-mark.svg", f'{svg}>{badge("m")}</svg>')
    w("chacklate-mark-mono.svg", f'{svg} style="color:{GOLD}">{badge("mm", mono="currentColor")}</svg>')
    w("chacklate-logo-dark-bg.svg", lockup(cinzel, jost, "d")[1])
    w("chacklate-logo-light-bg.svg", lockup(cinzel, jost, "l", word=INK, line=GOLD_LO)[1])
    _, s = lockup(cinzel, jost, "o", word="currentColor", line="currentColor", mono="currentColor")
    w("chacklate-logo-mono.svg", s.replace('role="img"', f'role="img" style="color:{GOLD}"', 1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
