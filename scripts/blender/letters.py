"""Cuts the fonts of the rooms' signs down to the letters that are written in them.

    python letters.py FONTDIR

FONTDIR holds the whole fonts, NAME.ttf as the drawing programs call them (WHOSE below; all from Google Fonts, SIL Open
Font License 1.1). Every letter that stands anywhere in a *_art.py is kept, so run it again after writing a new sign.
The cut fonts go to fonts/ beside this file, without their own names, as the licence asks of a changed font.
"""
import glob
import os
import re
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
WHOSE = {
    'kai': 'LXGW WenKai TC', 'song': 'Noto Serif TC SemiBold', 'songblack': 'Noto Serif TC Black', 'hei': 'Noto Sans TC Medium',
    'heiblack': 'Noto Sans TC Black', 'boku': 'Yuji Boku', 'syuku': 'Yuji Syuku', 'minchobold': 'Noto Serif JP Bold', 'dela': 'Dela Gothic One',
    'reggae': 'Reggae One', 'mashan': 'Ma Shan Zheng', 'limelight': 'Limelight', 'poiret': 'Poiret One', 'bebas': 'Bebas Neue',
    'monoton': 'Monoton', 'neon': 'Tilt Neon', 'playfair': 'Playfair Display',
}


def main(src, out=os.path.join(HERE, 'fonts')):
    text = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(os.path.join(HERE, '*_art.py')))
    letters = set(map(chr, range(32, 127))) | {c for c in text if ord(c) > 127}
    quoted = {w for q in re.findall(r"'([a-z ]+)'", text) for w in q.split()}
    os.makedirs(out, exist_ok=True)
    lines = ['# Letters of the rooms\' signs', '', 'Made by `letters.py` from these fonts (Google Fonts), each cut down to the letters used and left without its name.',
             'They are licensed under the SIL Open Font License 1.1 (OFL.txt).', '', '| File | Font | Copyright |', '| --- | --- | --- |']
    for name in sorted(WHOSE.keys() & quoted):
        f = TTFont(os.path.join(src, name + '.ttf'))
        whose = (f['name'].getDebugName(0) or '').split('\n')[0].strip()
        o = subset.Options()
        o.name_IDs, o.layout_features, o.hinting, o.notdef_outline = [0, 13, 14], ['kern', 'vert', 'vrt2', 'locl'], False, True
        o.drop_tables += ['DSIG', 'BASE', 'STAT', 'MATH']
        s = subset.Subsetter(o)
        s.populate(text=''.join(letters))
        s.subset(f)
        for i, v in ((1, 'JongClub Letters'), (2, 'Regular'), (4, f'JongClub Letters {name}'), (6, f'JongClubLetters-{name}')):
            f['name'].setName(v, i, 3, 1, 0x409)
        p = os.path.join(out, name + '.ttf')
        f.save(p)
        lines.append(f'| `{name}.ttf` | {WHOSE[name]} | {whose} |')
        print(name, len(f.getGlyphOrder()), 'glyphs', os.path.getsize(p) // 1024, 'KB')
    with open(os.path.join(out, 'README.md'), 'w', encoding='utf-8') as g:
        g.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main(sys.argv[1])
