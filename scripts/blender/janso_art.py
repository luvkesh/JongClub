"""What hangs on the walls of the Tokyo mahjong parlour, and the city in the rain beyond its windows.

    python janso_art.py OUTDIR [art view plan]     tokyo-janso-art.webp, -art-a.webp, -view.webp and -plan.webp

The hands on the chart of scoring hands are real ones; the shops outside are any shops (sushi, noodles, a chemist), never
a real name. `view` shines by itself: the night, the signs, the train, the drinks machine and the television.
"""
import math
import os
import random
import sys

GOLD, GOLD2 = '#d9b05c', '#b98c3e'
INK, RED, PAPER = '#1a1512', '#b8301f', '#f2e6cb'
GREEN = '#1f5a40'

YAKU = (                                       # a hand's name, how it is said, its tiles, what it counts
    ('立直', 'リーチ', 'm234 p567 s345 s789 p22', '一飜'), ('断么九', 'タンヤオ', 'm234 p456 p678 s333 s55', '一飜'), ('平和', 'ピンフ', 'm234 m678 p345 s567 s99', '一飜'),
    ('一盃口', 'イーペーコー', 'm223344 p567 s888 s22', '一飜'), ('役牌', 'ヤクハイ', 'zCCC m234 p567 s345 p99', '一飜'), ('七対子', 'チートイツ', 'm22 m77 p33 p88 s11 s66 zEE', '二飜'),
    ('対々和', 'トイトイ', 'm222 p777 s444 zNNN p55', '二飜'), ('三色同順', 'サンショク', 'm345 p345 s345 m888 p22', '二飜'), ('一気通貫', 'イッツー', 's123 s456 s789 m567 p44', '二飜'),
    ('二盃口', 'リャンペーコー', 'm223344 p556677 s88', '三飜'), ('混一色', 'ホンイツ', 's234 s678 s999 zEEE zPP', '三飜'), ('清一色', 'チンイツ', 'p123 p345 p567 p888 p99', '六飜'),
)
YAKUMAN = ('天和', '国士無双', '大三元', '四暗刻', '大四喜', '字一色', '緑一色', '清老頭', '九蓮宝燈', '四槓子', '小四喜', '地和')
MENU = (('コーヒー', '百五十円'), ('クリームソーダ', '二百円'), ('ナポリタン', '三百円'), ('たまごサンド', '二百円'), ('ミルクセーキ', '二百円'), ('カレーライス', '三百円'),
        ('プリン', '百五十円'), ('レモンスカッシュ', '二百円'), ('焼きそば', '二百五十円'), ('おにぎり', '百円'), ('ラーメン', '二百五十円'), ('緑茶', '無料'))
NUM = '〇一二三四五六七八九'


def small_tile(p, x, y, w, code):
    """One tile no bigger than a fingernail: `m3`, `p5`, `s7`, `zE`."""
    from art_kit import letters, skia
    h = w * 1.36
    kind, n = code[0], code[1]
    p.rect(x + .9, y + 1.3, x + w + 1.1, y + h + 1.7, '#6a5a40', .55, r=2)
    p.rect(x, y, x + w, y + h, '#fdfaf0', r=1.9)
    p.line(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(x + .3, y + .3, x + w - .3, y + h - .3), 1.8, 1.8)), .6, '#b9a988')
    cx = x + w / 2
    if kind == 'm':
        p.fill(letters(NUM[int(n)], 'minchobold', h * .42, cx, y + h * .46), '#1d2430')
        p.fill(letters('萬', 'minchobold', h * .42, cx, y + h * .90), '#b3281d')
    elif kind == 'z':
        if n == 'P':
            p.line(skia.Path().addRect(skia.Rect(x + w * .2, y + h * .18, x + w * .8, y + h * .82)), 1.3, '#2c5f9c')
        else:
            c, col = dict(E=('東', INK), S=('南', INK), W=('西', INK), N=('北', INK), F=('發', '#1d7a46'), C=('中', '#c02a1e'))[n]
            p.fill(letters(c, 'minchobold', h * .66, cx, y + h * .74), col)
    else:
        n = int(n)
        spots = {1: [(.5, .5)], 2: [(.5, .26), (.5, .74)], 3: [(.26, .22), (.5, .5), (.74, .78)], 4: [(.3, .28), (.7, .28), (.3, .72), (.7, .72)], 5: [(.27, .24), (.73, .24), (.5, .5), (.27, .76), (.73, .76)],
                 6: [(.3, .2), (.7, .2), (.3, .52), (.7, .52), (.3, .8), (.7, .8)], 7: [(.24, .16), (.5, .25), (.76, .34), (.3, .58), (.7, .58), (.3, .82), (.7, .82)],
                 8: [(.3, .15), (.7, .15), (.3, .38), (.7, .38), (.3, .61), (.7, .61), (.3, .84), (.7, .84)], 9: [(a, b) for b in (.2, .5, .8) for a in (.22, .5, .78)]}[n]
        for i, (a, b) in enumerate(spots):
            q = (x + a * w, y + b * h)
            if kind == 'p':
                r = {1: .36, 2: .22, 3: .18, 4: .17, 5: .16}.get(n, .135) * w
                col = '#b3281d' if n == 1 or n in (5, 7) and i == 2 or n == 9 and 3 <= i < 6 or n == 6 and i > 1 else ('#1c6a48' if (i + n) % 2 else '#24477e')
                p.dot(*q, r, col)
                p.dot(*q, r * .42, '#fdfaf0')
            elif n == 1:
                p.dot(cx, y + h * .52, w * .27, '#1d7a46')
                p.dot(cx + w * .12, y + h * .30, w * .14, '#b3281d')
            else:
                l = {2: .17, 3: .15, 4: .16, 5: .15, 6: .13}.get(n, .1) * h
                p.line(skia.Path().moveTo(q[0], q[1] - l).lineTo(q[0], q[1] + l), w * .13, '#b3281d' if n in (5, 7) and i == 2 or n == 9 and i % 3 == 1 else '#1d7a46')


def hand(p, x, y, w, text, gap=.32):
    for part in text.split():
        for c in part[1:]:
            small_tile(p, x, y, w, part[0] + c)
            x += w + .8
        x += w * gap
    return x


def yaku(size):
    """The chart of scoring hands: each with its name, a hand that has it, and what it counts."""
    from art_kit import Pen, letters, skia
    w, h = size
    p = Pen(w, h, PAPER)
    p.rect(0, 0, w, h, PAPER, 1, ('lin', [(0, 0), (w, h)], ['#f4e9d0', '#e6d5b0']))
    p.line(skia.Path().addRect(skia.Rect(12, 12, w - 12, h - 12)), 4, GREEN)
    p.line(skia.Path().addRect(skia.Rect(19, 19, w - 19, h - 19)), 1.2, GREEN)
    p.fill(letters('役一覧', 'boku', 46, w / 2, 67, gap=.35), INK)
    for s in (-1, 1):
        p.line(skia.Path().moveTo(w / 2 + s * 120, 52).lineTo(w / 2 + s * 390, 52), 2, RED)
        p.dot(w / 2 + s * 120, 52, 4, RED)
    cw, rh = (w - 60) / 2, (h - 104) / 6
    for i, (name, say, tiles, han) in enumerate(YAKU):
        x, y = 34 + (i // 6) * cw, 86 + (i % 6) * rh
        if i % 6:
            p.line(skia.Path().moveTo(x, y).lineTo(x + cw - 12, y), .9, '#9c8558', .9)
        p.fill(letters(name, 'minchobold', 24 if len(name) < 4 else 21, x + 46, y + 32), INK)
        p.fill(letters(say, 'heiblack', 9.6, x + 46, y + 49), RED)
        hand(p, x + 96, y + 19, 15.2, tiles, .30)
        p.fill(letters(han, 'minchobold', 22, x + cw - 37, y + 40), RED)
    p.line(skia.Path().moveTo(w / 2, 92).lineTo(w / 2, h - 28), 1.2, GREEN)
    return p.image()


def score(size):
    """Today's results in chalk; each row comes to nothing, as it must."""
    from art_kit import Image, Pen, letters, np, random, skia
    from room_art import noise
    w, h = size
    p = Pen(w, h, '#24372e')
    r = random.Random(6)
    for i in range(16):                          # old chalk, wiped away
        x, y = r.uniform(20, w - 20), r.uniform(60, h - 20)
        p.line(skia.Path().moveTo(x, y).quadTo(x + 60, y + r.uniform(-16, 16), x + 120, y + r.uniform(-20, 20)), 16, '#6f8478', .10, blur=6)
    q = Pen(w, h)
    c = '#eef0e2'
    q.fill(letters('本日の成績', 'boku', 32, w / 2, 40, gap=.12), '#f3d98a')
    xs = [54 + (w - 78) * (i + .5) / 4 for i in range(4)]
    for x, t in zip(xs, '東南西北'):
        q.fill(letters(t, 'boku', 25, x, 77), c)
    q.line(skia.Path().moveTo(16, 88).quadTo(w / 2, 86, w - 14, 89), 2.2, c)
    q.line(skia.Path().moveTo(56, 54).quadTo(54, h / 2, 57, h - 14), 2.0, c)
    rows, total = 7, [0] * 4
    dy = (h - 104) / (rows + 1)
    for j in range(rows):
        y = 88 + dy * (j + .76)
        v = [r.randint(-38, 40) for _ in range(3)]
        v.append(-sum(v))
        q.fill(letters(NUM[j + 1], 'boku', 21, 36, y), c)
        for i, t in enumerate(v):
            total[i] += t
            q.fill(letters(('+' if t > 0 else '\u2212' if t else '') + str(abs(t)), 'syuku kai', 21, xs[i] + r.uniform(-3, 3), y + r.uniform(-1.5, 1.5)), c if t >= 0 else '#f0a698')
    y = 88 + dy * (rows + .74)
    q.line(skia.Path().moveTo(18, y - dy * .72).quadTo(w / 2, y - dy * .75, w - 16, y - dy * .70), 1.6, c)
    q.fill(letters('計', 'boku', 21, 36, y), c)
    for i, t in enumerate(total):
        q.fill(letters(('+' if t > 0 else '\u2212' if t else '') + str(abs(t)), 'syuku kai', 22, xs[i], y), '#f3d98a')
    best = max(range(4), key=lambda i: total[i])   # a flower for the day's best
    q.rosette(xs[best] + 41, y - 7, 9, '#f0a698', '#d86a5a', 5, rings=1)
    a = np.asarray(q.image()).copy()
    n = noise(w, h, 180, 4, 2)
    a[..., 3] = (a[..., 3] * np.clip(.55 + (n - .35) * 1.6, .35, 1)).astype(np.uint8)
    im = p.image()
    im.alpha_composite(Image.fromarray(a, 'RGBA'))
    return im


def grain(p, w, h, light, dark, seed, n=26):
    """A plank seen close: long lines that swing round a knot or two."""
    from art_kit import random, skia
    r = random.Random(seed)
    p.rect(0, 0, w, h, light, 1, ('lin', [(0, 0), (w, 0)], [light, dark, light]))
    for i in range(n):
        x = w * (i + r.uniform(.1, .9)) / n
        p.line(skia.Path().moveTo(x, -4).cubicTo(x + r.uniform(-5, 5), h * .3, x + r.uniform(-7, 7), h * .7, x + r.uniform(-4, 4), h + 4), r.uniform(.5, 1.5), dark, r.uniform(.25, .7))


def fuda(i):
    def draw(size):
        """A wooden slip with the name of one of the great hands."""
        from art_kit import Pen, letters
        w, h = size
        p = Pen(w, h)
        grain(p, w, h, ('#e0c08a', '#d8b47a', '#e6c896')[i % 3], ('#c89a5c', '#bd8c4e', '#cfa468')[i % 3], 30 + i)
        p.dot(w / 2, 13, 3.6, '#3a2a1a')
        name = YAKUMAN[i]
        s = {2: 46, 3: 43}.get(len(name), 40)
        gap = {2: .75, 3: .14}.get(len(name), -.02)
        top = 25 + (h - 34 - len(name) * s * (1 + gap) + gap * s) / 2
        p.fill(letters(name, 'boku kai', s, w / 2, top, down=True, gap=gap), INK)
        return p.image()
    return draw


def menu(i):
    def draw(size):
        """A strip of paper with something to eat or drink."""
        from art_kit import Pen, letters, skia
        w, h = size
        p = Pen(w, h, '#f6eed8')
        p.rect(0, 0, w, h, '#f6eed8', 1, ('lin', [(0, 0), (0, h)], ['#f8f1de', '#ecdfbe']))
        for y in (7, h - 7):
            p.line(skia.Path().moveTo(4, y).lineTo(w - 4, y), 5, RED)
        name, price = MENU[i]
        s = min(32, (h - 74) / len(name) / .98)
        gap = 0.0 if len(name) > 3 else .25
        x = w / 2
        col = (INK, '#8a2418', '#1d4a36')[i % 3]
        yy = 19
        for c in name:                          # the long sound's stroke stands upright when the letters run down
            if c == 'ー':
                p.swell(skia.Path().moveTo(x, yy + s * .10).quadTo(x + s * .06, yy + s * .5, x - s * .02, yy + s * .92), s * .12, s * .06, col)
            else:
                p.fill(letters(c, 'reggae minchobold', s, x, yy, down=True), col)
            yy += s * (1 + gap)
        for k, c in enumerate(price):
            p.fill(letters(c, 'minchobold', 10.6, w / 2, h - 13 - (len(price) - k) * 10.6, down=True), RED)
        return p.image()
    return draw


def promise(size):
    """The house's promise, as parlours for a healthy game have it on the wall."""
    from art_kit import Pen, letters, skia
    w, h = size
    p = Pen(w, h)
    grain(p, w, h, '#4a2f1c', '#2f1c10', 8, 34)
    p.line(skia.Path().addRect(skia.Rect(9, 9, w - 9, h - 9)), 2.4, GOLD)
    for i, (t, s) in enumerate((('お約束', 42), ('一、賭けない', 34), ('一、飲まない', 34), ('一、吸わない', 34), ('楽しく健康麻雀', 27))):
        p.fill(letters(t, 'boku', s, w - 46 - i * (w - 84) / 4.05, 30, down=True, gap=.10), GOLD if i in (0, 4) else '#f3e6c4')
    return p.image()


def board(size):
    """The house's name, cut in a plank and gilded: the sparrows' inn (a sparrow is what the game is named after)."""
    from art_kit import Pen, letters
    w, h = size
    p = Pen(w, h)
    grain(p, h, w, '#5d3a20', '#3a2212', 3, 20)
    grain(p, w, h, '#5f3b21', '#3c2413', 3, 60)
    for i, c in enumerate('雀のお宿'):
        x = w * (.17 + .22 * i)
        s = 118 if c in '雀宿' else 98
        p.fill(letters(c, 'boku', s, x + 2.4, h * .5 + s * .36 + 2.4), '#1c0f07', .8)
        p.fill(letters(c, 'boku', s, x, h * .5 + s * .36), GOLD)
    return p.image()


def soda(size):
    """A poster for melon soda with ice cream on it."""
    from art_kit import Pen, blend, letters, math, poly, random, skia, tone
    w, h = size
    p = Pen(w, h, '#f4c24a')
    c = (w / 2, h * .46)
    for i in range(24):
        a0, a1 = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24
        p.fill(poly([c, (c[0] + 420 * math.cos(a0), c[1] + 420 * math.sin(a0)), (c[0] + 420 * math.cos(a1), c[1] + 420 * math.sin(a1))]), ('#f6cf62', '#ee9a34')[i % 2])
    p.dot(*c, 96, '#fbf0d0')
    x, y0, y1 = w / 2, h * .335, h * .70           # the glass
    glass = skia.Path().moveTo(x - 48, y0).cubicTo(x - 46, y0 + 60, x - 38, y1 - 22, x - 20, y1).lineTo(x + 20, y1).cubicTo(x + 38, y1 - 22, x + 46, y0 + 60, x + 48, y0).close()
    p.fill(glass, '#36b45c', 1, ('lin', [(x - 48, 0), (x + 48, 0)], ['#1f9a4c', '#6fe08a', '#2bae58', '#148040']))
    r = random.Random(2)
    with p.clip(glass):
        for i in range(60):
            q = (r.uniform(x - 44, x + 44), r.uniform(y0 + 8, y1))
            p.dot(*q, r.uniform(1, 3.2), '#d8ffd8', .7)
        for i, (a, b) in enumerate(((-24, 26), (14, 34), (-8, 58))):
            with p.at(x + a, y0 + b, .3 + i):
                p.rect(-13, -13, 13, 13, '#c9f6cf', .55, r=4)
                p.line(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(-13, -13, 13, 13), 4, 4)), 1.4, '#f2fff0', .8)
        p.rect(x - 36, y0, x - 28, y1, '#ffffff', .45, blur=2)
    p.line(glass, 2.2, '#0f5c2e')
    for a, rr, col in ((-20, 30, '#fff3d2'), (17, 32, '#fdeabc'), (-2, 34, '#fff7dc')):
        p.dot(x + a, y0 - 12, rr, col, 1, ('rad', [(x + a - 9, y0 - 24), rr * 1.5], ['#fffdf2', col, '#e8c88a']))
    p.fill(skia.Path().moveTo(x - 50, y0 - 2).quadTo(x - 40, y0 + 14, x - 26, y0 + 3).quadTo(x - 10, y0 + 18, x + 6, y0 + 3).quadTo(x + 22, y0 + 16, x + 36, y0 + 2).quadTo(x + 46, y0 + 9, x + 50, y0 - 3).close(), '#fdeabc')
    p.dot(x + 10, y0 - 48, 12, '#d8242e', 1, ('rad', [(x + 6, y0 - 53), 17], ['#ff8a8a', '#d8242e', '#8e0f1c']))
    p.line(skia.Path().moveTo(x + 12, y0 - 58).quadTo(x + 20, y0 - 84, x + 40, y0 - 90), 2.2, '#4a6a2c')
    for s, col in ((-1, '#e8413a'), (1, '#f7f2e6')):   # straws
        p.line(skia.Path().moveTo(x + 24, y0 - 8).lineTo(x + 52 + s * 4, y0 - 78), 6.4, '#e8413a' if s < 0 else '#f7f2e6')
    p.rect(x - 44, y1, x + 44, y1 + 7, '#0f5c2e', r=3)
    p.fill(letters('クリーム', 'dela', 44, w / 2, 48, gap=.02), '#c22a20')
    p.rect(0, h * .765, w, h, '#1f7a46')
    p.fill(letters('ソーダ', 'dela', 58, w / 2, h * .765 + 60, gap=.02), '#fff3cf')
    p.fill(letters('MELON CREAM SODA', 'bebas', 17, w / 2, h - 9, gap=.05), '#f4c24a')
    p.line(skia.Path().addRect(skia.Rect(4, 4, w - 4, h - 4)), 4, '#fbf0d0')
    return p.image()


def express(size):
    """A railway poster: the mountain, blossom, and a white train with a blue stripe."""
    from art_kit import Pen, letters, math, poly, random, skia, spline
    w, h = size
    p = Pen(w, h, '#8fc0d8')
    p.rect(0, 0, w, h * .62, '#8fc0d8', 1, ('lin', [(0, 0), (0, h * .58)], ['#3f8fc0', '#f7d9b8']))
    x = w * .5
    m = spline([(-20, h * .60), (w * .18, h * .50), (w * .34, h * .30), (w * .43, h * .185)])
    m.lineTo(w * .57, h * .185)
    m.cubicTo(w * .68, h * .32, w * .82, h * .50, w + 20, h * .60)
    m.lineTo(w + 20, h * .7).lineTo(-20, h * .7).close()
    p.fill(m, '#4f7fa8', 1, ('lin', [(0, h * .2), (0, h * .62)], ['#5f8cb4', '#8fb4c8']))
    with p.clip(m):                                # snow, running down in fingers
        s = skia.Path().moveTo(0, h * .1).lineTo(w, h * .1).lineTo(w, h * .32)
        n = 13
        for i in range(n + 1):
            a = w * (1 - i / n)
            s.lineTo(a, h * (.36 if i % 2 else .27) + 6 * math.sin(i * 2.1))
        s.close()
        p.fill(s, '#ffffff', 1, ('lin', [(w * .3, 0), (w * .75, 0)], ['#ffffff', '#cfe0ec']))
    p.fill(spline([(-10, h * .58), (w * .25, h * .54), (w * .5, h * .57), (w * .75, h * .53), (w + 10, h * .57), (w + 10, h * .8), (-10, h * .8)], True), '#4f8a5c')
    p.fill(poly([(-10, h * .70), (w + 10, h * .60), (w + 10, h * .66), (-10, h * .78)]), '#8a8478')
    body = skia.Path().moveTo(w * .10, h * .655).cubicTo(w * .13, h * .60, w * .24, h * .565, w * .38, h * .55).lineTo(w + 20, h * .455).lineTo(w + 20, h * .605).lineTo(w * .26, h * .705).cubicTo(w * .14, h * .715, w * .08, h * .69, w * .10, h * .655)
    p.fill(body, '#f7f6f0', 1, ('lin', [(0, h * .50), (0, h * .71)], ['#ffffff', '#c9d2d8']))
    with p.clip(body):
        p.line(skia.Path().moveTo(w * .08, h * .672).lineTo(w * .30, h * .640).lineTo(w + 20, h * .545), 11, '#1f4f9c')
        for i in range(9):
            a = .44 + i * .075
            with p.at(w * a, h * (.565 - (a - .44) * .155), -.155 * h / w):
                p.rect(-6, -7, 6, 4, '#24344a', r=2)
        p.fill(poly([(w * .22, h * .604), (w * .34, h * .572), (w * .36, h * .602), (w * .25, h * .628)]), '#1c2a3c')
    p.dot(w * .125, h * .655, 9, '#f2c23e')
    p.dot(w * .125, h * .655, 5, '#fff6d8')
    r = random.Random(5)
    for i in range(46):                            # blossom across the top corner
        t = r.random() ** .8
        a, b = w * (1.02 - t * .74), h * (.02 + r.random() * .17 * (1 - t * .5))
        p.rosette(a, b, r.uniform(7, 11.5), r.choice(('#f7c4d2', '#f2a6bc', '#fbdde4')), '#d8809a', 5, '#d8506a', .2, 1, r.uniform(0, 2))
    p.rect(0, h * .80, w, h, '#f7efdc')
    p.fill(letters('春の旅', 'dela', 49, w / 2, h * .80 + 48, gap=.12), '#c22a20')
    p.fill(letters('ゆっくり、遠くまで', 'minchobold', 15.5, w / 2, h - 9, gap=.06), '#1f4f9c')
    p.line(skia.Path().addRect(skia.Rect(4, 4, w - 4, h - 4)), 4, '#f7efdc')
    return p.image()


def calendar(size):
    """A tear-off calendar."""
    from art_kit import Pen, letters
    w, h = size
    p = Pen(w, h, '#f7f1e0')
    p.rect(0, 0, w, 26, RED)
    p.fill(letters('十二月', 'minchobold', 17, w / 2, 19, gap=.2), '#fff3da')
    p.fill(letters('25', 'playfair', 84, w / 2, 112), '#1f5a40')
    p.fill(letters('金曜日', 'minchobold', 21, w / 2, 144, gap=.15), INK)
    p.fill(letters('大安吉日', 'minchobold', 13, w / 2, h - 16, gap=.2), RED)
    for i in range(4):
        p.rect(0, h - 5 + i * 1.3, w, h - 4.2 + i * 1.3, '#b8a884')
    return p.image()


def clock(size):
    """A plain station clock."""
    from art_kit import Pen, letters, math, skia
    w, h = size
    p = Pen(w, h, '#f4eedd')
    c = w / 2
    p.dot(c, c, c, '#f4eedd', 1, ('rad', [(c, c), c], ['#fbf7ea', '#e6dcc2']))
    for i in range(60):
        a = math.tau * i / 60
        k = i % 5 == 0
        p.line(skia.Path().moveTo(c + c * .92 * math.cos(a), c + c * .92 * math.sin(a)).lineTo(c + c * (.80 if k else .87) * math.cos(a), c + c * (.80 if k else .87) * math.sin(a)), 3.2 if k else 1.1, INK, cap='butt')
    for i in range(1, 13):
        a = math.tau * (i - 3) / 12
        p.fill(letters(str(i), 'bebas', 25, c + c * .64 * math.cos(a), c + c * .64 * math.sin(a) + 9), INK)
    for a, l, t in ((-2.05, .46, 6), (-.42, .74, 4)):
        p.line(skia.Path().moveTo(c - c * .12 * math.cos(a), c - c * .12 * math.sin(a)).lineTo(c + c * l * math.cos(a), c + c * l * math.sin(a)), t, INK)
    p.line(skia.Path().moveTo(c, c).lineTo(c + c * .78 * math.cos(2.2), c + c * .78 * math.sin(2.2)), 1.5, RED)
    p.dot(c, c, 5, INK)
    return p.image()


def noren(size):
    """The short curtain in the kitchen door: indigo cloth in three widths, a sparrow in a ring."""
    from art_kit import Pen, letters, random, skia
    w, h = size
    p = Pen(w, h)
    r = random.Random(1)
    n = 3
    for i in range(n):
        a, b = i * w / n + (1.5 if i else 0), (i + 1) * w / n - (1.5 if i < n - 1 else 0)
        s = r.uniform(-3, 3)
        q = skia.Path().moveTo(a, 0).lineTo(b, 0).lineTo(b + s, h - 3 - i % 2 * 3).lineTo(a + s, h - 2).close()
        p.fill(q, '#22365c', 1, ('lin', [(a, 0), (b, 0)], ['#1b2c4e', '#2c4674', '#1f3258', '#2a4470', '#1a2a4a']))
    img = skia.Path()
    c, R = (w / 2, h * .52), h * .33
    p.line(skia.Path().addCircle(*c, R), 7, '#ece4d0')
    p.fill(letters('雀', 'boku', R * 1.42, c[0], c[1] + R * .50), '#ece4d0')
    for i in (0, 2):
        x = w * (i + .5) / n
        p.fill(letters(('お', '', '宿')[i], 'boku', 62, x, h * .52 + 22), '#ece4d0')
    for i in range(1, n):
        p.wipe(skia.Path().addRect(skia.Rect(i * w / n - 1.5, 20, i * w / n + 1.5, h)))
    return p.image()


def manga(k):
    def draw(size):
        """A shelf of comics: long rows of one story, every back numbered."""
        from art_kit import Pen, letters, random, tone
        w, h = size
        p = Pen(w, h, '#1c140e')
        r = random.Random(50 + k)
        x = 2
        names = ('天に鳴く雀', '東風物語', '牌の道', '夜の卓', '白い牌', '風と雀', '最後の一枚', '北の親番')
        i = k * 3
        while x < w - 12:
            c, ink = (('#f2ead6', '#b8301f'), ('#24477e', '#f6f0dc'), ('#e8b83a', '#2a1c10'), ('#b8301f', '#fff3da'), ('#1f6a48', '#f6f0dc'), ('#2a2a30', '#e8c25a'), ('#e88a9a', '#3a1420'), ('#7a4f94', '#f6ecfa'))[i % 8]
            tall = h * r.uniform(.84, .95)
            for v in range(r.randint(5, 13)):
                t = r.uniform(9.6, 11.4)
                if x + t > w - 2:
                    break
                p.rect(x, h - tall, x + t - .7, h, c, 1, ('lin', [(x, 0), (x + t, 0)], [tone(c, .8), tone(c, 1.12), tone(c, .74)]))
                p.fill(letters(names[i % 8], 'heiblack', 6.6, x + t / 2, h - tall + 7, down=True, gap=.04), ink)
                p.dot(x + t / 2, h - 14, 4.1, ink)
                p.fill(letters(str(v + 1), 'bebas', 7.4, x + t / 2, h - 11.4), c)
                x += t
            x += r.choice((0, 0, 2, 9))
            i += 1
        return p.image()
    return draw


def mat(size):
    """The top of a parlour's table: green cloth, a plate in the middle for the dice and the winds."""
    from art_kit import Pen, letters, math, skia
    w, h = size
    p = Pen(w, h, '#1c6446')
    c = w / 2
    for d, t, col in ((26, 1.6, '#d8c890'), (31, .8, '#d8c890')):
        p.line(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(d, d, w - d, h - d), 9, 9)), t, col, .8)
    p.rect(c - 34, c - 34, c + 34, c + 34, '#20242a', r=8)
    p.rect(c - 30, c - 30, c + 30, c + 30, '#333a42', r=6)
    for i, t in enumerate('東南西北'):
        with p.at(c, c, math.pi / 2 * -i):
            p.rect(-13, 15, 13, 27, '#14181c', r=2)
            p.fill(letters(t, 'heiblack', 10, -6, 24.8), '#e8643a')
            p.dot(7, 21, 2.2, '#f2c23e')
    p.dot(c, c, 13, '#8fb4b8', .8)
    p.rect(c - 7, c - 5, c - 1, c + 1, '#fbf7ea', r=1)
    p.rect(c + 1, c, c + 7, c + 6, '#fbf7ea', r=1)
    return p.image()


def pond(k):
    def draw(size):
        """What has been thrown away on one of the other tables: rows of six before each seat."""
        from art_kit import Pen, math, random
        w, h = size
        p = Pen(w, h)
        r = random.Random(90 + k)
        deck = [s + str(n) for s in 'mps' for n in range(1, 10)] * 4 + ['z' + c for c in 'ESWNPFC'] * 4
        r.shuffle(deck)
        t = w * .043
        for side in range(4):
            with p.at(w / 2, h / 2, side * math.pi / 2):
                for i in range(r.randint(8, 15)):
                    small_tile(p, -3 * t * 1.08 + (i % 6) * t * 1.08, w * .165 + (i // 6) * t * 1.45, t, deck.pop())
        return p.image()
    return draw


def held(k):
    def draw(size):
        """A hand of thirteen on its edge, as its owner sees it."""
        from art_kit import Pen, random
        w, h = size
        p = Pen(w, h, '#5a4a34')
        r = random.Random(70 + k)
        deck = sorted(r.sample([s + str(n) for s in 'mps' for n in range(1, 10)] * 3 + ['z' + c for c in 'ESWNPFC'], 13), key=lambda c: ('mpsz'.index(c[0]), c[1]))
        for i, c in enumerate(deck):
            small_tile(p, i * w / 13 + .3, 0, w / 13 - .9, c)
        return p.image()
    return draw


def bricks(size):
    """Seventeen tiles side by side: their backs from above (the upper strip), their long sides (the lower)."""
    from art_kit import Pen, tone
    w, h = size
    p = Pen(w, h, '#0f0d0a')
    t = w / 17
    for i in range(17):
        a = i * t
        p.rect(a + .6, 0, a + t - .6, h * .48, '#e8a428', 1, ('lin', [(a, 0), (a + t, 0)], [tone('#e8a428', .86), '#f2b43c', tone('#e8a428', .8)]), r=1.4)
        for y0, y1 in ((.52, .755), (.765, 1.0)):
            p.rect(a + .6, h * y0, a + t - .6, h * (y0 + .08), '#d8942a')
            p.rect(a + .6, h * (y0 + .08), a + t - .6, h * y1, '#f2ead6')
    return p.image()


def sparrows(size):
    """Three sparrows on bamboo under snow, on a ground of gold leaf."""
    from art_kit import Pen, letters, math, random, skia, spline, tone
    w, h = size
    p = Pen(w, h, '#c79b45')
    r = random.Random(14)
    s = 78
    for i in range(w // s + 1):                    # squares of leaf, never quite alike
        for j in range(h // s + 1):
            p.rect(i * s, j * s, (i + 1) * s, (j + 1) * s, tone('#cda24c', r.uniform(.90, 1.12)))
            p.rect(i * s, j * s, (i + 1) * s, j * s + 1.4, '#a87c30', .55)
            p.rect(i * s, j * s, i * s + 1.4, (j + 1) * s, '#a87c30', .55)
    for x0, y0, x1, y1, t in ((70, h + 10, 176, -20, 15), (w * .50, h + 10, w * .60, -20, 11), (w * .86, h + 10, w * .78, -20, 17)):
        n = 5                                      # canes in lengths, with light on one side
        for i in range(n):
            a, b = i / n, (i + 1) / n - .008
            q = lambda u: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
            p.line(skia.Path().moveTo(*q(a)).lineTo(*q(b)), t, '#4f7a3c', cap='butt')
            p.line(skia.Path().moveTo(q(a)[0] - t * .2, q(a)[1]).lineTo(q(b)[0] - t * .2, q(b)[1]), t * .3, '#9cc06a', .8, cap='butt')
            p.line(skia.Path().moveTo(q(b)[0] - t * .62, q(b)[1]).lineTo(q(b)[0] + t * .62, q(b)[1]), 3, '#2f5426')
    def leaves(x, y, n, a0, L):
        for i in range(n):
            a = a0 + (i / max(1, n - 1) - .5) * 1.7 + r.uniform(-.1, .1)
            p.leaf(x, y, a, L * r.uniform(.8, 1.1), L * .19, r.choice(('#3f6e38', '#54863f', '#2f5a34')), .12, '#24482a', True, .8)
    for x, y, n, a, L in ((150, 78, 5, .5, 76), (118, 190, 4, 2.7, 66), (w * .57, 66, 5, 2.5, 74), (w * .55, 150, 4, .45, 60), (w * .80, 92, 5, 2.7, 78), (w * .83, 214, 4, 2.9, 66), (92, 262, 4, .3, 60)):
        leaves(x, y, n, a, L)
    bough = spline([(60, h * .80), (w * .3, h * .70), (w * .62, h * .74), (w * .94, h * .63)])
    p.swell(bough, 13, 7, '#5a4028')
    p.swell(spline([(60, h * .80 - 8), (w * .3, h * .70 - 8), (w * .62, h * .74 - 7), (w * .94, h * .63 - 6)]), 9, 5, '#fbf7ec')

    def bird(x, y, k, look=0.0, flip=False):
        with p.at(x, y, 0, k):
            if flip:
                p.c.scale(-1, 1)
            p.fill(spline([(-34, 6), (-62, 20), (-66, 28), (-34, 24)], True), '#5a3a24')       # tail
            p.fill(spline([(-38, 2), (-22, -24), (8, -34), (34, -22), (40, 4), (26, 28), (0, 36), (-26, 26)], True), '#efe4cc', 1, ('lin', [(0, -30), (0, 36)], ['#d8c4a0', '#fbf4e2']))
            p.fill(spline([(-46, 8), (-30, -18), (0, -26), (16, -10), (2, 12), (-24, 20)], True), '#8a5a34')                        # wing
            for i in range(6):
                p.line(skia.Path().moveTo(-40 + i * 7, 13 - i * 2).lineTo(-20 + i * 5.4, -12 - i * 1.6), 2.4, '#3a2414')
            p.line(skia.Path().moveTo(-30, 12).quadTo(-10, 6, 8, -12), 2.2, '#f2e6cc')
            with p.at(24, -30, look):
                p.dot(0, 0, 23, '#f4ead4')
                p.fill(skia.Path().addArc(skia.Rect(-23.4, -23.4, 23.4, 23.4), 176, 176), '#8a4a28')
                p.dot(-2, 7, 7.6, '#2a1c14')
                p.dot(9, -3, 3.7, '#17100c')
                p.dot(10.2, -4.2, 1.2, '#ffffff')
                p.fill(skia.Path().moveTo(20, 0).lineTo(33, 5).lineTo(19, 9).close(), '#3a3230')
                p.fill(spline([(12, 14), (19, 22), (8, 25), (2, 20)], True), '#2a1c14')
            for a in (-4, 8):
                p.line(skia.Path().moveTo(a, 34).lineTo(a + 2, 46), 2.6, '#9a6a4a')
    bird(w * .30, h * .70 - 52, 1.02)
    bird(w * .43, h * .715 - 52, .96, .12, True)
    bird(w * .70, h * .715 - 52, 1.08, -.18)
    for i in range(70):
        p.dot(r.uniform(0, w), r.uniform(0, h), r.uniform(1.2, 3.8), '#fffdf4', .9)
    p.fill(letters('雪中群雀', 'boku', 24, w - 30, 22, down=True, gap=.02), INK)
    p.rect(w - 42, 128, w - 18, 152, RED, r=3)
    p.fill(letters('雀', 'boku', 19, w - 30, 147), PAPER)
    return p.image()


def paper(size):
    """The evening's newspaper, folded."""
    from art_kit import Pen, letters, random
    w, h = size
    p = Pen(w, h, '#e6dfcb')
    r = random.Random(3)
    p.fill(letters('夕刊', 'songblack', 20, w - 17, 8, down=True), INK)
    p.fill(letters('今夜は雨', 'heiblack', 17, w - 44, 10, down=True, gap=.04), INK)
    for c in range(9):
        x = w - 62 - c * 10
        for k in range(26):
            y = 9 + k * (h - 18) / 26
            if c > 5 and k < 12:
                continue
            p.rect(x - 6, y, x, y + (h - 18) / 26 * .6, '#4a443a', r.uniform(.45, .8))
    p.rect(8, 10, 46, 64, '#8a8472')
    p.rect(8, 44, 46, 64, '#4c4a42')
    return p.image()


# ------------------------------------------------------------ what shines by itself

NIGHT = '#0c0f18'


def tube(p, path, t, color, a=1.0):
    """A neon tube: its glow on the board behind, its colour, its white heart."""
    from art_kit import tone
    p.line(path, t * 7, color, .16 * a, blur=t * 3.2)
    p.line(path, t * 3, color, .42 * a, blur=t * 1.1)
    p.line(path, t * 1.15, color, a)
    p.line(path, t * .42, tone(color, 3.2), .96 * a)


def neon(words, color, frame, latin=None, font='reggae heiblack', across=False, ground='#0f1016', size_=None):
    def draw(size):
        """A shop's name in tubes."""
        from art_kit import Pen, letters, skia
        w, h = size
        p = Pen(w, h, ground)
        d = 9
        tube(p, skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(d, d, w - d, h - d), 10, 10)), 3.2, frame)
        room = (h if not across else w) - 34 - (26 if latin and not across else 0)
        n = len(words)
        s = size_ or min((w if not across else h) * .66, room / n * .96)
        if across:
            q = letters(words, font, s, w / 2, h / 2 + s * .36 - (9 if latin else 0), gap=max(0, (room / n - s) / s * .6))
        else:
            g = max(0.0, (room / n - s) / s * .75)
            q = letters(words, font, s, w / 2, 17 + (room - n * s * (1 + g) + g * s) / 2, down=True, gap=g)
        p.fill(q, color, .20)
        p.fill(q, color, .55, blur=7)
        tube(p, q, 2.4, color)
        if latin:
            q = letters(latin, 'bebas', 19, w / 2, h - (19 if not across else 15), gap=.10)
            p.fill(q, frame, .7, blur=4)
            p.fill(q, '#fff6ea')
        return p.image()
    return draw


def lit(words, ground, ink, latin=None, font='dela', across=False):
    def draw(size):
        """A box of milk glass with a lamp in it."""
        from art_kit import Pen, letters, skia, tone
        w, h = size
        p = Pen(w, h, '#1a1a1c')
        p.rect(4, 4, w - 4, h - 4, ground, 1, ('lin', [(0, 0), (0, h)], [tone(ground, .80), tone(ground, 1.25), tone(ground, 1.05), tone(ground, 1.3), tone(ground, .82)]), r=5)
        room = (w if across else h) - 26 - (24 if latin and not across else 0)
        n = len(words)
        s = min((h if across else w) * (.62 if across and latin else .76), room / n * .98)
        g = max(0.0, (room / n - s) / s * .6)
        if across:
            p.fill(letters(words, font, s, w / 2, h * (.44 if latin else .5) + s * .37, gap=g), ink)
        else:
            y = 13 + (room - n * s * (1 + g) + g * s) / 2
            for c in words:
                if c == 'ー':
                    p.rect(w / 2 - s * .07, y + s * .06, w / 2 + s * .07, y + s * .94, ink, r=3)
                else:
                    p.fill(letters(c, font, s, w / 2, y, down=True), ink)
                y += s * (1 + g)
        if latin:
            p.fill(letters(latin, 'bebas', 18, w / 2, h - 12, gap=.12), ink)
        p.line(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(4, 4, w - 4, h - 4), 5, 5)), 2, tone(ground, .5))
        return p.image()
    return draw


def cider(size):
    """A great sign on a roof: a bottle of lemonade and its bubbles in tubes."""
    from art_kit import Pen, letters, random, skia, spline
    w, h = size
    p = Pen(w, h, '#0d0f16')
    for i in range(12):
        p.rect(i * w / 11 - 1, 0, i * w / 11 + 1, h, '#1c202a')
    for i in range(7):
        p.rect(0, i * h / 6 - 1, w, i * h / 6 + 1, '#1c202a')
    q = letters('サイダー', 'reggae', 82, w * .60, h * .50, gap=.02)
    p.fill(q, '#ff3a5c', .22)
    p.fill(q, '#ff3a5c', .55, blur=9)
    tube(p, q, 3, '#ff4468')
    q = letters('REFRESHING', 'bebas', 30, w * .60, h * .78, gap=.18)
    p.fill(q, '#38d6ff', .6, blur=5)
    p.fill(q, '#d8faff')
    b = spline([(46, h - 20), (40, h * .52), (58, h * .36), (62, 26), (88, 26), (92, h * .36), (110, h * .52), (104, h - 20)], True)
    p.fill(b, '#2ad8a0', .12)
    tube(p, b, 3, '#3af0b0')
    r = random.Random(4)
    for i in range(13):
        tube(p, skia.Path().addCircle(r.uniform(54, 100), r.uniform(h * .5, h - 32), r.uniform(3, 7)), 1.6, '#aef6ff')
    for d, c in ((7, '#ffe36e'), (16, '#38d6ff')):
        tube(p, skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(d, d, w - d, h - d), 12, 12)), 2.4, c, .9)
    return p.image()


def facade(k):
    def draw(size):
        """The front of a building at night: some offices still at work, some curtains, a stair."""
        from art_kit import Pen, blend, random, skia, tone
        w, h = size
        r = random.Random(20 + k)
        wall = ('#1b1f2b', '#241f26', '#172126')[k]
        p = Pen(w, h, wall)
        for _ in range(60):
            x, y = r.uniform(0, w), r.uniform(0, h)
            p.rect(x, y, x + r.uniform(1, 5), y + r.uniform(20, 90), '#0a0c12', .25, blur=2)
        rows, cols = (8, 8, 7)[k], (5, 4, 6)[k]
        ch, cw = h / rows, w / cols
        for j in range(rows):
            p.rect(0, j * ch, w, j * ch + 3, tone(wall, 1.5))
            floor_on = r.random()
            for i in range(cols):
                a, b, c, d = i * cw + 5, j * ch + 11, (i + 1) * cw - 5, (j + 1) * ch - 8
                on = r.random() < (.75 if floor_on < .35 else .30)
                p.rect(a - 1.6, b - 1.6, c + 1.6, d + 1.6, tone(wall, .6))
                if not on:
                    p.rect(a, b, c, d, '#141a26', 1, ('lin', [(a, b), (c, d)], ['#26334a', '#10141e', '#1c2438']))
                    continue
                col = r.choice(('#ffd48a', '#ffe2ae', '#d8ecff', '#ffc26a', '#fff0cc'))
                p.rect(a, b, c, d, col, 1, ('lin', [(0, b), (0, d)], [tone(col, 1.3), tone(col, .72)]))
                what = r.random()
                if what < .3:                     # blinds
                    for q in range(int((d - b) / 4)):
                        p.rect(a, b + q * 4, c, b + q * 4 + 1.5, tone(col, .55), .8)
                elif what < .55:                  # curtains
                    for q in range(5):
                        x = a + q * (c - a) / 5
                        p.rect(x, b, x + (c - a) / 9, d, tone(col, .66), .7)
                elif what < .8:                   # someone late, a plant, a lamp
                    x = r.uniform(a + 6, c - 6)
                    p.dot(x, d - 17, 4, '#2a2018', .9)
                    p.rect(x - 7, d - 12, x + 7, d, '#2a2018', .9, r=3)
                p.rect((a + c) / 2 - .9, b, (a + c) / 2 + .9, d, tone(wall, .8))
                p.rect(a, b, c, b + 4, '#ffffff', .25)
        return p.image()
    return draw


def train(size):
    """A carriage of the loop line in the evening rush, lit from end to end."""
    from art_kit import Pen, letters, random, skia, tone
    w, h = size
    p = Pen(w, h, '#0a0c10')
    r = random.Random(33)
    body = '#4f8f3a'
    p.rect(0, 8, w, h - 20, body, 1, ('lin', [(0, 8), (0, h - 20)], ['#6a7a5c', '#5c9a42', '#3f7a30', '#1c3a18']), r=5)
    p.rect(0, 4, w, 14, '#3a4046', r=4)
    x = 14
    k = 0
    while x < w - 40:
        door = k % 3 == 1
        b = x + (46 if door else 74)
        y0, y1 = 30, h - (56 if not door else 40)
        if door:
            p.rect(x - 3, 22, b + 3, h - 22, tone(body, .8))
        p.rect(x, y0, b, y1, '#fff2cf', 1, ('lin', [(0, y0), (0, y1)], ['#fffaf0', '#ffe7b0', '#e0b872']))
        p.rect(x, y0, b, y0 + 5, '#ffffff', .8)
        p.c.save()
        p.c.clipRect(skia.Rect(x, y0, b, y1))
        for i in range(2 if door else 4):          # people going home
            if r.random() < .82:
                c = x + 10 + i * (18 if not door else 22) + r.uniform(-2, 2)
                coat = r.choice(('#2a2c38', '#4a3426', '#5c2a2a', '#38423a', '#6a6250'))
                q = r.uniform(-4, 5)
                p.fill(skia.Path().moveTo(c - 12, y1).cubicTo(c - 11, y1 - 22 + q, c + 11, y1 - 22 + q, c + 12, y1).close(), coat)
                p.dot(c, y1 - 25 + q, 6.6, r.choice(('#c99a78', '#b98864', '#d8ac88')))
                p.fill(skia.Path().addArc(skia.Rect(c - 7.4, y1 - 33 + q, c + 7.4, y1 - 18 + q), 175, 190), '#1c1612')
                if r.random() < .4:
                    p.line(skia.Path().moveTo(c + 9, y1 - 14 + q).lineTo(c + 11, y0 + 14), 2.6, coat)
                    p.line(skia.Path().addCircle(c + 11, y0 + 11, 3.4), 1.4, '#e8e2d0')
        p.c.restore()
        if door:
            p.rect((x + b) / 2 - 1.2, 24, (x + b) / 2 + 1.2, h - 24, '#24301c')
        p.line(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(x, y0, b, y1), 3, 3)), 2, '#24301c')
        x = b + 11
        k += 1
    p.rect(0, h - 20, w, h - 14, '#16181a')
    for i in range(5):
        x = w * (.08 + .21 * i)
        p.rect(x - 26, h - 15, x + 26, h - 3, '#101214', r=3)
        p.dot(x - 14, h - 7, 6.5, '#24282c')
        p.dot(x + 14, h - 7, 6.5, '#24282c')
    return p.image()


def vend(size):
    """A drinks machine: three rows of tins behind lit glass, hot ones below in the winter."""
    from art_kit import Pen, letters, random, skia, tone
    w, h = size
    p = Pen(w, h, '#c22a26')
    p.rect(0, 0, w, h, '#c22a26', 1, ('lin', [(0, 0), (w, 0)], ['#8e1c1a', '#d8342e', '#a8221e']))
    p.rect(10, 10, w - 10, 52, '#fff3da', 1, ('lin', [(0, 10), (0, 52)], ['#fffdf4', '#ffe9b8']), r=4)
    p.fill(letters('つめたい飲みもの', 'dela', 19.5, w / 2, 38), '#c22a26')
    y0, rh = 60, 66
    r = random.Random(12)
    p.rect(10, y0, w - 10, y0 + rh * 3 + 6, '#f4fbff', 1, ('lin', [(0, y0), (0, y0 + rh * 3)], ['#ffffff', '#d8ecf8']))
    cans = (('#1f8a4c', '茶'), ('#e8762a', '柑'), ('#c22a26', 'コ'), ('#2a62b8', '水'), ('#5a3420', '珈'), ('#e8c22e', '檸'), ('#f2eee2', '乳'), ('#8e2a5c', '葡'))
    for j in range(3):
        y = y0 + 6 + j * rh
        for i in range(7):
            x = 18 + i * (w - 36) / 7
            c, t = cans[(i * 3 + j * 5) % 8]
            q = (w - 36) / 7 - 5
            p.rect(x, y, x + q, y + 40, c, 1, ('lin', [(x, 0), (x + q, 0)], [tone(c, .75), tone(c, 1.35), tone(c, .7)]), r=2.5)
            p.rect(x + .5, y, x + q - .5, y + 3, '#c9ced2')
            p.dot(x + q / 2, y + 21, q * .36, '#fff8ea' if c != '#f2eee2' else '#2a62b8')
            p.fill(letters(t, 'heiblack', q * .46, x + q / 2, y + 21 + q * .18), c if c != '#f2eee2' else '#f2eee2')
            p.rect(x, y + 44, x + q, y + 52, '#2a62b8' if j < 2 else '#c22a26', r=1.5)
            p.dot(x + q / 2, y + 57, 2.6, '#7af08a' if r.random() < .85 else '#ff4a3a')
        p.rect(10, y + 60, w - 10, y + 61.6, '#9ab0bc')
    y = y0 + rh * 3 + 16
    p.rect(14, y, w * .60, y + 74, '#fff3da', 1, ('lin', [(14, 0), (w * .6, 0)], ['#ffe9b8', '#fffaf0']), r=3)
    p.fill(letters('あったか', 'dela', 24, 14 + (w * .6 - 14) / 2, y + 34), '#c22a26')
    p.fill(letters('コーヒー・お茶', 'dela', 12, 14 + (w * .6 - 14) / 2, y + 58), '#5a3420')
    p.rect(w * .66, y, w - 14, y + 74, '#d8d4c8', r=3)
    p.rect(w * .72, y + 10, w - 26, y + 24, '#101418')
    p.fill(letters('100', 'bebas', 12, w * .83, y + 21), '#ff5a3a')
    p.rect(w * .74, y + 34, w * .77, y + 50, '#101418')
    p.dot(w * .88, y + 44, 7, '#8a867a')
    p.rect(20, h - 62, w - 20, h - 22, '#1c1210', r=4)
    p.rect(24, h - 58, w - 24, h - 40, '#3a2a26', .9, r=3)
    return p.image()


def tv(size):
    """The weather on the television: rain over the capital, tomorrow as well."""
    from art_kit import Pen, letters, skia, spline
    w, h = size
    p = Pen(w, h, '#3f7fb8')
    p.rect(0, 0, w, h, '#3f7fb8', 1, ('lin', [(0, 0), (0, h)], ['#2f6ea8', '#6aa6d0']))
    p.fill(spline([(20, h * .92), (44, h * .70), (70, h * .62), (92, h * .44), (118, h * .36), (134, h * .16), (150, h * .22), (142, h * .44), (128, h * .60), (104, h * .74), (74, h * .84), (44, h * .96)], True), '#5fae5a')

    def brolly(x, y, k, c):
        with p.at(x, y, 0, k):
            q = skia.Path().moveTo(-15, 0).cubicTo(-14, -18, 14, -18, 15, 0).quadTo(10, -4, 5, 0).quadTo(0, -4, -5, 0).quadTo(-10, -4, -15, 0)
            p.fill(q, c)
            p.line(skia.Path().moveTo(0, -14).lineTo(0, 11).quadTo(0, 16, -5, 14), 2, '#ffffff')
    for x, y, c in ((58, h * .56, '#e8413a'), (100, h * .34, '#f2c23e'), (126, h * .72, '#e8413a')):
        brolly(x, y, 1, c)
    p.rect(0, 0, w, 20, '#14304e', .9)
    p.fill(letters('明日の天気', 'dela', 13, w / 2, 15, gap=.1), '#ffffff')
    for y in range(0, h, 3):
        p.rect(0, y, w, y + 1, '#0a1828', .16)
    p.rect(0, 0, w, h, '#ffffff', .0, ('rad', [(w / 2, h / 2), w * .62], [('#ffffff', .10), ('#000000', .0), ('#000814', .55)]))
    return p.image()


def panes(size):
    """Patterned glass of the day, stars pressed into it, with the stair's lamp behind."""
    from art_kit import Pen, math, random, skia
    w, h = size
    p = Pen(w, h, '#e8c98a')
    p.rect(0, 0, w, h, '#e8c98a', 1, ('rad', [(w * .5, h * .22), h * .85], ['#fff0c4', '#e6bc74', '#8a6236']))
    r = random.Random(8)
    at = []
    for i in range(1500):                          # as close as they go without touching
        x, y, s = r.uniform(0, w), r.uniform(0, h), (13, 10, 7, 5)[min(3, i // 260)]
        if all(math.hypot(x - a, y - b) > (s + c) * .92 for a, b, c in at):
            at.append((x, y, s))
    for x, y, s in at:
        with p.at(x, y, r.uniform(0, 1)):
            for k in range(4):
                a = math.pi * k / 4
                l = s * (1 if k % 2 == 0 else .6)
                p.line(skia.Path().moveTo(-l * math.cos(a), -l * math.sin(a)).lineTo(l * math.cos(a), l * math.sin(a)), 1.3, '#fff8e0', .75)
                p.line(skia.Path().moveTo(-l * math.cos(a) + 1, -l * math.sin(a) + 1.2).lineTo(l * math.cos(a) + 1, l * math.sin(a) + 1.2), .9, '#7a5428', .5)
            p.dot(0, 0, s * .22, '#fffdf0')
    return p.image()


def fridge(size):
    """Bottles in a cold case, lit from the side."""
    from art_kit import Pen, letters, random, skia, tone
    w, h = size
    p = Pen(w, h, '#dff0f6')
    p.rect(0, 0, w, h, '#dff0f6', 1, ('lin', [(0, 0), (w, 0)], ['#ffffff', '#c4dce6', '#f4fbff']))
    r = random.Random(7)
    for j in range(4):
        y = (j + 1) * h / 4 - 6
        for i in range(8):
            x = 14 + i * (w - 28) / 7.4
            c = (('#2f8a3a', '#d8e8d0'), ('#7a3a14', '#f2dcb0'), ('#e8a22e', '#fff3da'), ('#bfe0dc', '#2a62b8'))[(j + i // 4) % 4]
            b = h / 4 * r.uniform(.72, .78)
            q = skia.Path().moveTo(x - 7, y).lineTo(x - 7, y - b * .58).cubicTo(x - 7, y - b * .72, x - 2.8, y - b * .72, x - 2.8, y - b * .92).lineTo(x + 2.8, y - b * .92).cubicTo(x + 2.8, y - b * .72, x + 7, y - b * .72, x + 7, y - b * .58).lineTo(x + 7, y).close()
            p.fill(q, c[0], 1, ('lin', [(x - 7, 0), (x + 7, 0)], [tone(c[0], .7), tone(c[0], 1.6), tone(c[0], .75)]))
            p.rect(x - 3.4, y - b, x + 3.4, y - b * .92, '#e8c22e')
            p.rect(x - 7, y - b * .46, x + 7, y - b * .16, c[1])
        p.rect(0, y, w, y + 3, '#8fa6b0')
    return p.image()


ART_ = dict(yaku=(yaku, 900, 500), score=(score, 480, 340), sparrows=(sparrows, 760, 330), board=(board, 720, 150), promise=(promise, 300, 330), soda=(soda, 250, 360), express=(express, 250, 360),
            calendar=(calendar, 130, 190), clock=(clock, 170, 170), noren=(noren, 390, 200), mat=(mat, 300, 300), pond0=(pond(0), 300, 300), pond1=(pond(1), 300, 300), bricks=(bricks, 408, 72), held0=(held(0), 330, 34), held1=(held(1), 330, 34), paper=(paper, 150, 110),
            manga0=(manga(0), 560, 96), manga1=(manga(1), 560, 96), **{f'fuda{i}': (fuda(i), 62, 206) for i in range(12)}, **{f'menu{i}': (menu(i), 58, 206) for i in range(12)})
W = 2048
SHINE = dict(sky=(None, 2048, 400), train=(train, 960, 176), cider=(cider, 520, 210), facade0=(facade(0), 300, 400), facade1=(facade(1), 240, 400), facade2=(facade(2), 340, 380), vend=(vend, 236, 440), tv=(tv, 176, 132), panes=(panes, 190, 330), fridge=(fridge, 190, 330),
             mahjong=(neon('麻雀', '#ff3a4e', '#ffd45a', 'MAHJONG'), 118, 330), cafe=(lit('喫茶', '#f4ead0', '#7a2a1c', 'COFFEE', 'minchobold'), 110, 300), noodles=(lit('ラーメン', '#f2c02e', '#b8201a'), 96, 330), sushi=(neon('寿司', '#ffffff', '#3a8cff', 'SUSHI'), 116, 300),
             chemist=(lit('薬', '#2fae5a', '#ffffff', None, 'dela'), 116, 116), pool=(neon('玉突', '#46e08a', '#ff7ab0', 'BILLIARDS'), 110, 300), photo=(lit('写真館', '#2f6ac8', '#ffffff', 'PHOTO'), 96, 330), inn=(lit('旅館', '#f7f3e8', '#1f3a6a', 'INN', 'minchobold'), 96, 290),
             records=(neon('名曲喫茶', '#ff5ab4', '#5ad8ff', 'MUSIC', across=True), 330, 124), bath=(lit('ゆ', '#2a6ab8', '#ffffff', None, 'dela'), 110, 110), curry=(lit('カレー', '#c8321e', '#ffe9a8'), 92, 280), books=(neon('古書', '#ffd45a', '#ff7a3a', 'BOOKS'), 104, 290))


def layout(which=None):
    """Where each picture lies on its sheet: (pixels, height, shares) of the painted sheet, or of the one that shines."""
    from art_kit import regions, shelves
    of = which or ART_
    at, h = shelves({k: v[1:] for k, v in of.items()}, W, 8 if of is ART_ else 0)
    h = math.ceil(h / 64) * 64
    return at, h, regions(at, W, h)


SKY = (86.0, 62, -14.0, 21.0)                  # the picture of the city: how far off, how many degrees to each side, its foot and its top


def sky(w, h):
    """The city under low cloud: its own light on the underside, towers with red lamps, rain between."""
    import numpy as np
    from PIL import Image
    from art_kit import Pen, blend, math, random, tone
    from room_art import noise
    y = np.linspace(0, 1, h, dtype=np.float32)
    stops = [(0.0, (14, 16, 30)), (.30, (26, 24, 42)), (.55, (52, 38, 56)), (.75, (84, 52, 58)), (1, (92, 60, 58))]
    g = np.stack([np.interp(y, [a for a, _ in stops], [c[k] for _, c in stops]) for k in range(3)], -1)[:, None].repeat(w, 1).astype(np.float32)
    n = noise(w, h, 6, 5, 6, .55, 3.0)
    g *= (.62 + .8 * n)[..., None]
    x = np.linspace(-1, 1, w, dtype=np.float32)[None]
    for c, s, col in ((-.35, .16, (70, 10, 36)), (.12, .14, (12, 44, 66)), (.55, .2, (66, 34, 8))):      # the great streets glow
        g += (np.exp(-((x - c) / s) ** 2) * np.exp(-((y[:, None] - .85) / .45) ** 2))[..., None] * np.array(col, np.float32)
    im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA')
    p = Pen(w, h, ss=2)
    r = random.Random(41)
    line = lambda t: h * (1 - (t - SKY[2]) / (SKY[3] - SKY[2]))
    for row, (n_, tall, base, haze, wide) in enumerate(((52, 13, '#2a2438', .62, 34), (44, 10.5, '#1e1c2c', .36, 40), (34, 7.6, '#14141e', .10, 54))):
        for i in range(n_):
            t = (i + r.uniform(-.35, .35)) / n_
            top = tall * r.uniform(.40, 1.0) + (4.5 if r.random() < .13 else 0) - row
            b = wide * r.uniform(.6, 1.25)
            c = blend(base, '#5c3e50', haze * .6)
            x0, y0 = t * w, line(top)
            p.rect(x0, y0, x0 + b, h, c)
            p.rect(x0, y0, x0 + 1.4, h, tone(c, 1.8), .6)
            step, cols = (4.6, 5.6, 7.4)[row], max(3, int(b / (4.4, 5.4, 7.2)[row]))
            hue = r.choice(('#ffd48a', '#ffe6b8', '#cfe6ff', '#ffc26a'))
            for j in range(int((h - y0) / step)):
                if r.random() < .25:
                    continue
                on = r.random()
                for k in range(cols):
                    if r.random() < (.75 if on < .25 else .26):
                        a = x0 + b * (k + .2) / cols
                        p.rect(a, y0 + 4 + j * step, a + b / cols * .58, y0 + 4 + j * step + step * .5, blend(hue, c, haze * .55), .95)
            if top > tall * .85:
                p.dot(x0 + b / 2, y0 - 2, 1.7, '#ff4a3a')
                p.dot(x0 + b / 2, y0 - 2, 6, '#ff4a3a', .30, blur=3)
            elif row and r.random() < .34:       # a sign on the roof, too far to read
                c2 = r.choice(('#ff3a5c', '#38d6ff', '#ffd45a', '#46e08a', '#ff7ab0', '#ffffff'))
                a, q = x0 + b * .16, r.uniform(7, 13)
                p.rect(a, y0 - q, a + b * .68, y0 - 1, c2, .55, blur=5)
                p.rect(a, y0 - q, a + b * .68, y0 - 1, '#14141e')
                for k in range(4):
                    p.rect(a + 2 + k * b * .16, y0 - q + 2, a + 2 + k * b * .16 + b * .11, y0 - 3, c2)
            if row == 2 and r.random() < .5:     # and one down its side
                c2 = r.choice(('#ff3a5c', '#38d6ff', '#ffd45a', '#46e08a', '#ff7ab0'))
                q = y0 + r.uniform(4, 20)
                p.rect(x0 + b - 4, q, x0 + b + 3, q + 44, c2, .5, blur=5)
                for k in range(5):
                    p.rect(x0 + b - 3, q + k * 9, x0 + b + 2, q + k * 9 + 7, c2)
        p.rect(0, line(tall * .7), w, h, '#6a4452', 1, ('lin', [(0, line(tall * .7)), (0, h)], [('#6a4452', 0.0), ('#7a4e54', .34)]))
    # a mast on the hill with red lamps up its length
    x0, y1, y0 = w * .555, line(3), line(18.5)
    for s in (-1, 1):
        p.line(__import__('skia').Path().moveTo(x0 + s * 15, y1).quadTo(x0 + s * 4, (y0 + y1) / 2, x0 + s * 1.2, y0), 1.5, '#a0705c')
    for i in range(11):
        t = i / 11
        y_ = y1 + (y0 - y1) * t
        a = 15 * (1 - t) ** 1.7 + 1.2
        p.rect(x0 - a, y_ - .6, x0 + a, y_ + .6, '#a0705c')
        if i % 3 == 0 or i == 10:
            p.dot(x0, y_, 2, '#ff5a3a')
            p.dot(x0, y_, 8, '#ff5a3a', .4, blur=4)
    im.alpha_composite(p.image())
    return im


def view(out):
    """The sheet of everything that shines by itself."""
    from PIL import Image
    at, h, _ = layout(SHINE)
    im = Image.new('RGB', (W, h), NIGHT)
    for k, (draw, a, b) in SHINE.items():
        q = sky(a, b) if draw is None else draw((a, b))
        im.paste(q.convert('RGB'), at[k][:2])
    im.save(f'{out}/tokyo-janso-view.webp', 'WEBP', quality=88, method=6)
    print('tokyo-janso-view', im.size, os.path.getsize(f'{out}/tokyo-janso-view.webp') // 1024, 'KB')


def plan(out):
    """The floor, one dot a tile of linoleum: a quiet chequer of two greens, a border of dark ones along the walls."""
    import numpy as np
    from PIL import Image
    n = PLAN
    v = np.abs(np.arange(n) - (n - 1) / 2)
    u, w = np.meshgrid(v, v)
    far = np.maximum(u, w)
    i, j = np.meshgrid(np.arange(n), np.arange(n))
    a, b, dark, brass = (np.array([int(c[k:k + 2], 16) for k in (1, 3, 5)], np.uint8) for c in ('#2f4a3e', '#4e5b49', '#1d2a26', '#8a7038'))
    im = np.where(((i + j) % 2 == 0)[..., None], a, b)
    im[far > n / 2 - 2] = dark
    im[(far > n / 2 - 3.01) & (far < n / 2 - 2)] = brass
    Image.fromarray(im.astype(np.uint8)).save(f'{out}/tokyo-janso-plan.webp', 'WEBP', lossless=True, method=6)
    print('tokyo-janso-plan', im.shape)


PLAN = 58                                      # tiles of a foot across the room
CELL = 37.5 / PLAN


def art(out):
    from art_kit import sheet
    at, h, _ = layout()
    return sheet({k: f((a, b)) for k, (f, a, b) in ART_.items()}, at, W, h, f'{out}/tokyo-janso-art', 88)


if __name__ == '__main__':
    out, what = sys.argv[1], sys.argv[2:] or ['art', 'view', 'plan']
    os.makedirs(out, exist_ok=True)
    for w in what:
        globals()[w](out)
