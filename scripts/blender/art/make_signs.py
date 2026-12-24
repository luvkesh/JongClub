"""Draws the lettered pieces on the teahouse and parlour walls: menu slips, a results board and
yakuman plaques. The fonts (SIL Open Font License) come from npm and are not kept here:

    npm pack @fontsource/lxgw-wenkai-tc @fontsource/yuji-syuku @fontsource/klee-one   # then unpack each
    python make_signs.py DIR_WITH_THE_UNPACKED_PACKAGES      # needs pillow, fonttools, brotli

Writes menu.png (14 slips side by side), scoreboard.png and plaques.png (8 side by side)."""
import glob
import io
import os
import random
import sys
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = sys.argv[1]


def font(name, size):
    path = glob.glob(os.path.join(FONTS, '**', name + '.woff2'), recursive=True)[0]
    f = TTFont(path)
    f.flavor = None
    buf = io.BytesIO()
    f.save(buf)
    buf.seek(0)
    return ImageFont.truetype(buf, size)


def paper(im, amount=7, seed=1):
    """A little fibre and unevenness, so a flat fill reads as paper or paint."""
    noise = Image.effect_noise(im.size, amount * 4).filter(ImageFilter.GaussianBlur(1.2)).convert('RGB')
    return Image.blend(im, Image.composite(im, noise, Image.new('L', im.size, 235)), 0.8)


def column(d, text, f, cx, y0, y1, fill):
    """Text set vertically, spread evenly between y0 and y1."""
    step = (y1 - y0) / len(text)
    for i, ch in enumerate(text):
        d.text((cx, y0 + (i + 0.5) * step), ch, font=f, fill=fill, anchor='mm')


# ---- the teahouse's menu slips: red ink on cream, cream on red
SLIPS = ['蝦餃', '燒賣', '叉燒包', '鳳爪', '腸粉', '蛋撻', '普洱', '糯米雞', '春卷', '馬拉糕', '排骨', '奶茶', '菠蘿包', '鐵觀音']
SW, SH = 150, 284
kai = font('lxgw-wenkai-tc-chinese-traditional-700-normal', 84)
menu = Image.new('RGB', (SW * len(SLIPS), SH))
for i, t in enumerate(SLIPS):
    red = i % 2 == 1
    s = Image.new('RGB', (SW, SH), '#8c1d14' if red else '#eee2bf')
    d = ImageDraw.Draw(s)
    ink = '#f3e2b4' if red else '#8c1410'
    d.rectangle((9, 9, SW - 10, SH - 10), outline=ink, width=3)
    column(d, t, kai, SW / 2, 22, SH - 22, ink)
    menu.paste(paper(s, seed=i), (i * SW, 0))
menu.save(os.path.join(HERE, 'menu.png'))

# ---- the parlour's results board: chalk, the four winds across, hands down
random.seed(8)
klee = font('klee-one-japanese-600-normal', 58)
num = font('klee-one-latin-600-normal', 44)
W, H = 1000, 880
b = Image.new('RGB', (W, H), '#1d2f27')
d = ImageDraw.Draw(b)
chalk, yellow, pink = '#e6e9df', '#f0d878', '#f0a8a0'
d.text((W / 2, 66), '本日の成績', font=klee, fill=yellow, anchor='mm')
xs = [90, 290, 480, 670, 860]
for x, w in zip(xs[1:], '東南西北'):
    d.text((x, 168), w, font=klee, fill=chalk, anchor='mm')
d.line((40, 214, W - 40, 214), fill=chalk, width=3)
d.line((180, 130, 180, H - 40), fill=chalk, width=3)
rows, total = 6, [0, 0, 0, 0]
for r in range(rows):
    y = 268 + r * 84
    d.text((xs[0] + 5, y), str(r + 1), font=num, fill=chalk, anchor='mm')
    a = [random.randrange(-30, 45) for _ in range(3)]
    a.append(-sum(a))                      # every hand settles to nothing, as a table's must
    random.shuffle(a)
    for x, v, i in zip(xs[1:], a, range(4)):
        total[i] += v
        d.text((x, y), ('+' if v > 0 else '') + str(v), font=num, fill=chalk if v >= 0 else pink, anchor='mm')
y = 268 + rows * 84
d.line((40, y - 38, W - 40, y - 38), fill=chalk, width=3)
d.text((xs[0] + 5, y + 14), '計', font=font('klee-one-japanese-600-normal', 48), fill=yellow, anchor='mm')
for x, v in zip(xs[1:], total):
    d.text((x, y + 14), ('+' if v > 0 else '') + str(v), font=num, fill=yellow, anchor='mm')
dust = Image.effect_noise((W // 4, H // 4), 60).resize((W, H)).filter(ImageFilter.GaussianBlur(14)).convert('RGB')
b = Image.blend(b, dust, 0.07)
b.save(os.path.join(HERE, 'scoreboard.png'))

# ---- yakuman plaques: brush lettering on gilt or pale wood, as parlours hang for great hands
NAMES = ['国士無双', '大三元', '四暗刻', '九蓮宝燈', '字一色', '緑一色', '清老頭', '大四喜']
PW, PH = 400, 200
yuji = font('yuji-syuku-japanese-400-normal', 84)
pl = Image.new('RGB', (PW * len(NAMES), PH))
for i, t in enumerate(NAMES):
    gilt = i % 3 == 0
    s = Image.new('RGB', (PW, PH), '#c79a3c' if gilt else '#dcc292')
    d = ImageDraw.Draw(s)
    if not gilt:
        for y in range(0, PH, 7):
            d.line((0, y + random.randrange(3), PW, y + random.randrange(3)), fill='#cfb27e', width=2)
    d.rectangle((8, 8, PW - 9, PH - 9), outline='#4a2a12', width=4)
    d.text((PW / 2, PH / 2 - 2), t, font=yuji, fill='#1c120c', anchor='mm')
    pl.paste(s, (i * PW, 0))
pl.save(os.path.join(HERE, 'plaques.png'))
