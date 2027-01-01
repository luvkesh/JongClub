"""Parts for everyone who has no figure of their own: the game puts a figure together from them (src/render/everyone.ts).
    python wardrobe.py OUT_DIR she|he TASK…
TASK is body (first: the others stand on it), an outfit (blazer suit sweater kimono qipao kandura), hair:STYLE (hair.STYLES),
things (glasses, hats, earrings, fan), beards, marks (brows, scalp, beard shadow) or skin:N (one of the twelve tones).
wardrobe.sh runs them all, four at a time."""
import json
import math
import os
import pickle
import random
import sys
import time

import bpy
import numpy as np
from mathutils import Vector

import beards
import body
import cast
import gowns
import hair
import human
import people
import pose
import props
import skin as painter
import wear
from people import Part, as_part, cloth_part, light, ordered, three, tris

WORK = os.environ.get('WORK', '/tmp/people/ward')
OUTFITS = ('blazer', 'suit', 'sweater', 'kimono', 'qipao', 'kandura')
WIDEST = dict(neck=-0.150, nape=-0.035, wrist=0.22, wide=0.125)             # the skin that one outfit or another leaves bare
EDGES = {'blazer': {}, 'suit': {}, 'sweater': dict(neck=-0.045, nape=0.002), 'kimono': dict(neck=-0.150, nape=-0.035, wrist=0.45), 'qipao': dict(neck=-0.030, nape=0.004, wrist=0.34), 'kandura': dict(neck=-0.030, nape=0.004, wrist=0.80)}
TONES = ['#e8c4ac', '#d6a98a', '#c69373', '#a57352', '#7d5139', '#513224', '#edcbb8', '#dfb698', '#b98766', '#97664a', '#653f2c', '#3a241a']     # by the game's numbers for them
BROWS = {'she': {'soft': dict(wide=.90, arch=-.15, thick=.95, fill=.34), 'straight': dict(wide=.92, arch=-1.35, thick=1.0, fill=.34), 'arched': dict(wide=.82, arch=1.15, thick=.95, fill=.34), 'thick': dict(wide=1.28, arch=-.35, thick=1.5, fill=.42)},
         'he': {'soft': dict(wide=1.12, arch=-.55, thick=1.2, fill=.36), 'straight': dict(wide=1.12, arch=-1.5, thick=1.25, fill=.36), 'arched': dict(wide=1.05, arch=.35, thick=1.2, fill=.36), 'thick': dict(wide=1.50, arch=-.6, thick=1.8, fill=.44)}}
t0 = time.time(); say = lambda *a: print(f'{time.time() - t0:6.1f}', *a, flush=True)


class Ground:
    """The body that every part is made for, seated, and where its eyes are."""

    def __init__(self, who):
        bpy.ops.wm.read_factory_settings(use_empty=True); self.who = who; self.H = H = human.Human(); self.lay = painter.Layout(H); self.F = F = cast.FACES[who]; self.B = B = body.Body(H, cast.shape(H, F), pose.POSES[who])
        wear.plain(B); B.pose(); self.p = B.posed(); self.R = np.array(B.M['head'].to_3x3()); self.eyes = people.eyeballs(B, self.p); self.race = max(F['race'], key=F['race'].get)

    def head(self): return people.head_of(self.H, self.lay, self.p, self.eyes)

    def skin(self):
        """The body's skin as the body task left it."""
        D = pickle.load(open(f'{WORK}/{self.who}-body.pkl', 'rb')); s = Part(D['v'], D['n'], D['f'], D['uv'], D['head'], D['id'], **D['offsets']); s.ao, s.lamp, s.corner = D['ao'], D['lamp'], D['corner']; return s


def shapes(g):
    """How far each corner of the whole body moves for what a player can choose of a face: nothing where hair, ears and clothes begin."""
    P = g.lay.neutral; B = g.B; a, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; s = painter.smooth; out = {}
    face = (1 - s(z, .768, .790)) * (1 - s(y, -.066, -.046)) * s(z, .585, .612) * (B.W[:, B.names.index('head')] > 0.3)
    for k, t in cast.SHAPES.items():
        w = {n.replace('*', e): x for n, x in t.items() for e in (('l', 'r') if '*' in n else ('',))}; d = people.change(B, w, g.F if k[:4] in ('face', 'lips') else None); out[k] = d * face[:, None]
    return out


def body_task(g, out):
    B, p, F = g.B, g.p, g.F; S = ordered(people.skin_part(B, g.lay, p, [], **WIDEST)); say('skin', len(S.f), 'triangles')
    lid = F['e'].get('eye-*-closure', 0); u = f'expression/units/{g.race}/'; lids = {u + f'eye-{s}-closure': 1 - lid for s in ('left', 'right')}; near = (B.W[:, B.names.index('head')] > 0.5)[:, None]; blink = people.change(B, lids) * near
    joy = people.change(B, {u + k.replace('*', s): w - F['e'].get(k, 0) * (k[:5] == 'mouth') for k, w in cast.JOY.items() for s in (('left', 'right') if '*' in k else ('',))}, F) * near; ch = shapes(g); k = S.corner
    S.offsets = dict(blink=blink[k], joy=joy[k], **{n: d[k] for n, d in ch.items()}); long = cast.LOOKS[g.who].get('lash', 0.0070); fringe = Part.join(people.lashes(B, p, p + blink, g.eyes, False, long))
    # eyes of another shape close by another amount
    import landmarks as L
    mir = L.Mirror(g.H.base); mid = [(L.UPPER_LID[len(L.UPPER_LID) // 2], L.LOWER_LID[len(L.LOWER_LID) // 2])]; gap = lambda q: float(np.mean([abs(q[a][2] - q[b][2]) for a, b in mid])); g0, g1 = gap(p), gap(p + blink); close = {}
    for n, d in ch.items():
        if n[:4] != 'eyes': continue
        close[n] = round(float(np.clip((gap(p + d) - g1) / max(1e-6, g0 - g1), 0.3, 1.8)), 3); b = blink * close[n]; fringe.offsets[n] = Part.join(people.lashes(B, p + d, p + d + b, g.eyes, False, long)).v - fringe.v
    light([S], [S], []); light([fringe], [S], [], rays=6); fringe.ao = np.maximum(fringe.ao, 0.8); eye = people.balls(g.eyes); light([eye], [S], [], rays=40, reach=0.05, off=0.0002); say('light; lids close by', close)
    os.makedirs(WORK, exist_ok=True); pickle.dump(dict(v=S.v, n=S.n, f=S.f, uv=S.uv, head=S.head, id=S.id, offsets=S.offsets, ao=S.ao, lamp=S.lamp, corner=S.corner), open(f'{WORK}/{g.who}-body.pkl', 'wb'))
    E = [dict(c=np.round(three(e['c']), 5).tolist(), r=round(e['r'], 5), d=np.round(three(e['d']), 4).tolist()) for e in g.eyes]; S.kept = True
    from scipy.spatial import cKDTree
    far, other = cKDTree(np.c_[S.v, S.uv[:, 1:] * 0.02]).query(np.c_[S.v * [-1, 1, 1], S.uv[:, 1:] * 0.02]); say('the other side is at most', round(float(np.percentile(far, 99)) * 1000, 2), 'mm off')
    size = people.write(f'{out}/{g.who}-body.json', [('skin', S, 32000, 1), ('eyes', eye, 32000, 1), ('hair', fringe, 32000, 1)], dict(name=g.who, eyes=E, pivot=np.round(three(np.array(B.at('head'))), 4).tolist(), close=close), dict(mirror=np.stack([other & 255, other >> 8], 1))); say('body written', size // 1024, 'KB')


def dress(g, what):
    """One outfit, settled and finished: its pieces, and what a string of pearls lies on."""
    B, she = g.B, g.who == 'she'; keep = f'{WORK}/{g.who}-{what}.cloth.pkl'; even = 20 if she else 30; stamp = [os.path.getmtime(os.path.join(human.HERE, f)) for f in ('wear.py', 'pose.py', 'body.py', 'gowns.py')] + [json.dumps(g.F, sort_keys=True)]
    cut = dict(blazer=lambda: wear.blazer(B, 24, neck_x=None), suit=lambda: wear.blazer(B, 24, neck_x=None), sweater=lambda: wear.sweater(B, 24), kimono=lambda: wear.kimono(B, 34), qipao=lambda: gowns.qipao(B, she, frames=24), kandura=lambda: gowns.kandura(B, frames=28))
    if what == 'suit' and not os.path.exists(keep) and os.path.exists(f'{WORK}/{g.who}-blazer.cloth.pkl'): keep = f'{WORK}/{g.who}-blazer.cloth.pkl'        # the same jacket
    if os.path.exists(keep) and (pickle.load(open(keep, 'rb'))[0] == stamp or os.environ.get('KEEP')): S = pickle.load(open(keep, 'rb'))[1]
    else: S = cut[what](); pickle.dump((stamp, S), open(keep, 'wb'))
    wear.chest(S[0], B)
    if what in ('sweater', 'qipao', 'kandura'): wear.ring(S[0], S[1], 0.050)
    if what != 'kimono':
        for c in S[2]: wear.ring(S[0], c, 0.030)
    say(what, 'has settled')
    if what == 'blazer': out = wear.suit(*S, B, badge=props.BADGES['pin'], even=even)
    elif what == 'suit': out = wear.suit(*S, B, tie='bow', even=even); out += studs(B, out)
    elif what == 'kimono': out = wear.wrapped(*S, B)
    elif what == 'qipao': out = gowns.piped(*S, B, she)
    elif what == 'kandura': out = gowns.pressed(*S, B)
    else:
        out = wear.knitted(*S, B, collar='plain', high=0.019); collar = wear.shirt(B, high=0.040, tie=False, tucked=True); c = B.at('neck'); mid = collar[0].v[collar[0].f].mean(1) - np.array(c); collar[0] = collar[0].only((np.hypot(mid[:, 0], mid[:, 1]) < 0.112) & (mid[:, 2] > -0.090)); wear.cling(collar[0], B, 0.0004)      # of the shirt itself only what may show inside the neckline
        for x in collar: x.cloth = 'tee'
        out += collar
    return out + people.legs(B)


def joined(pieces):
    at = np.cumsum([0] + [len(x.v) for x in pieces]); return np.concatenate([x.v for x in pieces]), np.concatenate([np.asarray(x.f) + a for x, a in zip(pieces, at)])


def studs(B, out):
    """The little black buttons down the front of a dress shirt."""
    T = wear.tree(*joined([x for x in out if x.cloth == 'tee'][:1])); zn = B.at('neck').z; done = []
    for z in (-0.052, -0.104, -0.156):
        h = T.ray_cast(Vector((0.0, -0.8, zn + z)), Vector((0, 1, 0)), 1.0)
        if h[0] is not None: done.append(props.ball(np.array(h[0]) + np.array([0, -0.0006, 0]), 0.0030, 10, 'dark', 1.0))
    return done


def outfit(g, what, out):
    B, p = g.B, g.p; pieces = dress(g, what); share = dict(main=0.335, turn=0.8, tee=0.4, legs=0.45, shoe=0.35); body_ = wear.tree(p, g.H.quads[g.H.faces('body')]); C = [cloth_part(x, share.get(x.cloth, 1.0), skin=body_, B=B) for x in pieces if len(x.f)]
    say('cloth', sum(len(x.f) for x in C), 'triangles:', ' '.join(f'{k} {sum(len(x.f) for x in C if x.id[0] == i)}' for i, k in enumerate(people.CLOTHS) if any(x.id[0] == i for x in C)))
    S = g.skin(); show = wear.bare(B, **EDGES[what])[S.corner]; under = [x for x in pieces if x.cloth in (('tee', 'rib', 'tie') if what in ('blazer', 'suit') else ('main', 'turn', 'tee', 'rib', 'band'))]; T = wear.tree(*joined([wear.Piece(S.v, np.c_[S.f, S.f[:, 2]], S.uv, 'x')] + under)); string = Part.join([cloth_part(x) for x in gowns.pearls(B, T, drop=dict(qipao=0.068, kandura=0.055, suit=0.062, kimono=0.050).get(what, 0.056))])
    sub = S.keep(np.nonzero(show[S.f].any(1))[0]); light([sub], [S] + C, []); light(C, [S] + C, [], rays=30); light([string], [S] + C, [], rays=8); say('light')
    used = np.unique(S.f[show[S.f].any(1)]); seen = np.zeros((len(S.v), 3)); seen[used, 0], seen[used, 1] = sub.ao, sub.lamp; seen[:, 2] = show
    cloth = Part.join(C); cloth.ao, cloth.lamp = np.concatenate([c.ao for c in C]), np.concatenate([c.lamp for c in C]); dark = people.shade([S.keep(np.nonzero(show[S.f].all(1))[0])] + C, pose.EDGE)
    size = people.write(f'{out}/{g.who}-{what}.json', [('cloth', cloth, 4096, 1 / 15), ('shade', dark, 32000, 1), ('pearls', string, 4096, 1 / 15)], dict(name=what), dict(skin=np.round(np.clip(seen, 0, 1) * 255).astype('i8')))
    pickle.dump(joined([x for x in pieces if x.cloth in ('main', 'turn', 'tee', 'rib')]), open(f'{WORK}/{g.who}-{what}.surface.pkl', 'wb')); say(what, 'written', size // 1024, 'KB')


LIES = {'all': OUTFITS, '': ('blazer', 'suit'), 'lie-close': ('qipao', 'sweater'), 'lie-wide': ('kimono', 'kandura')}


def on_clothes(g, which):
    """What long hair lies on: a pair of outfits at once, clear of both."""
    found = [pickle.load(open(f'{WORK}/{g.who}-{w}.surface.pkl', 'rb')) for w in LIES[which]]; at = np.cumsum([0] + [len(v) for v, _ in found]); return wear.tree(np.concatenate([v for v, _ in found]), np.concatenate([f + a for (_, f), a in zip(found, at)])), np.array(g.B.at('neck'))


def under_hat(g, K, band=False):
    """Where a hat of the wardrobe sits: one place for all of them."""
    return (props.visor if band else props.cap)(K, g.R)[1]


def hair_task(g, name, out):
    K, tree, chin = g.head(); S = g.skin(); cut = lambda w: hair.style(name, K, random.Random(5), g.who == 'she', on_clothes(g, w)); L = cut('all' if name == 'braids' else ''); say(name, len(L.f), 'triangles'); curly = name in ('curly', 'afro'); curly or L.shade(K)
    locks = as_part(L, chin); used = np.unique(np.array(L.f)); ao = locks.ao.copy(); still = np.array([tuple(q) for q in L.p])[used]
    for k, band in (('hat-full', False), ('hat-band', True)):               # pressed down under a hat, or only where a visor's band runs
        M = hair.Locks(); M.p, M.f = [q.copy() for q in L.p], list(L.f); at, up = under_hat(g, K, band)
        if band:
            at, up = Vector(at), Vector(up)
            for i, q in enumerate(M.p):
                h = abs((q - at).dot(up))
                if h < 0.045: s, nr, d = K.near(q); most = 0.0045 + 0.55 * max(0.0, h - 0.020); M.p[i] = s + nr * most if d > most else q
        else: hair.press(M, K, at, up)
        locks.offsets[k] = np.array([tuple(q) for q in M.p])[used] - still
    if name.partition('-')[0] in ('wavy', 'long', 'ponytail'):
        for k in ('lie-close', 'lie-wide'): M = cut(k); assert len(M.p) == len(L.p) and M.f == L.f, k; locks.offsets[k] = np.array([tuple(q) for q in M.p])[used] - still
    head = S.v[:, 2] > chin - 0.16; part = S.keep(np.nonzero(head[S.f].all(1))[0]); u = np.unique(S.f[head[S.f].all(1)]); a0, l0 = part.ao.copy(), part.lamp.copy(); light([part], [S], [locks]); dim = np.ones((len(S.v), 2)); dim[u, 0], dim[u, 1] = np.clip(part.ao / np.maximum(a0, 0.02), 0, 1), np.clip(part.lamp / np.maximum(l0, 0.05), 0, 1)
    light([locks], [S], [locks], rays=10, through=0.62); locks.ao = ao * (0.35 + 0.65 * locks.ao); q = ordered(locks); size = people.write(f'{out}/{g.who}-hair-{name}.json', [('hair', q, 16000 if curly else 32000, 1)], dict(name=name, **(dict(curly=True) if curly else {})), dict(skin=np.round(dim * 255).astype('i8'))); say(name, 'written', size // 1024, 'KB')


def beard_task(g, out):
    S = g.skin(); K, tree, chin = g.head(); S.corner = np.asarray(S.corner)
    for kind in beards.KINDS:
        L, root, spans = beards.grown(kind, S, g.lay.neutral, tree); A = L.arrays(); q = Part(A['v'], A['n'], A['f'], A['uv'], 1.0, A['id'] * 0.9); light([q], [S], [], rays=8); q.ao = A['ao'] * (0.45 + 0.55 * q.ao); q.corner = np.zeros(len(q.v), int)
        for r, (a, b) in zip(root, spans): q.corner[a:b] = r              # each lock goes where the skin under its root goes
        q = ordered(q); q.kept = True; size = people.write(f'{out}/{g.who}-{kind}.json', [('hair', q, 32000, 1)], dict(name=kind), dict(root=np.stack([q.corner & 255, q.corner >> 8], 1))); say(kind, len(q.f), 'triangles', size // 1024, 'KB')


GLASSES = {
    'glasses': dict(shape=props.outline('panto', .0222, .0192), wire=.00115, r=.0222), 'acetate': dict(shape=props.outline('square', .0248, .0168), wire=.00185, metal='dark', r=.0235), 'round': dict(shape=None, wire=.00085, r=.0218),
    'sunglasses': dict(shape=props.outline('wayfarer', .0258, .0188), wire=.00205, metal='dark', tint=True, r=.0240), 'aviators': dict(shape=props.outline('tear', .0278, .0240), wire=.00105, r=.0250, bars=2, drop=.0035)}
HATS = {'fedora': lambda K, R: props.fedora(K, R, tilt=(-7, 0)), 'cap': props.cap, 'beanie': props.beanie, 'beret': lambda K, R: props.beret(K, R, tilt=(-9, 7), low=26, hair_=0.013), 'visor': props.visor}


def things(g, out):
    K, tree, chin = g.head(); S = g.skin(); made = {}; face = S.v[:, 2] > chin - 0.10; part = S.keep(np.nonzero(face[S.f].all(1))[0]); u = np.unique(S.f[face[S.f].all(1)]); a0, l0 = part.ao.copy(), part.lamp.copy()
    def save(name, pieces, lens=(), head=1.0, shadow=False, **info):
        C = Part.join([cloth_part(x, 1.0, head) for x in pieces]); light([C], [S, C], [], rays=20); parts = [('cloth', C, 4096, 1 / 15)]; extra = {}
        if lens: parts.append(('lens', Part.join([Part(x.v, wear.normals(x.v, x.f), tris(x.f), x.uv, 1.0) for x in lens]), 4096, 1))
        if shadow: light([part], [S, C], []); dim = np.ones((len(S.v), 2)); dim[u, 0], dim[u, 1] = np.clip(part.ao / np.maximum(a0, 0.02), 0, 1), np.clip(part.lamp / np.maximum(l0, 0.05), 0, 1); extra['skin'] = np.round(dim * 255).astype('i8')
        if name == 'fan': parts.append(('shade', people.shade([C], pose.EDGE), 32000, 1))
        size = people.write(f'{out}/{g.who}-{name}.json', parts, dict(name=name, **info), extra); say(name, len(C.f), 'triangles', size // 1024, 'KB')
    for k, how in GLASSES.items(): save(k, *props.glasses(g.eyes, g.R, tree, **how))
    save('pixel', *props.pixel(g.eyes, g.R, tree))
    for k, f in HATS.items(): hat, rim = f(K, g.R); save(k, hat, shadow=True, rim=dict(at=np.round(three(np.array(rim[0])), 4).tolist(), up=np.round(three(np.array(rim[1])), 4).tolist()))
    save('earrings', props.earrings(g.B, g.p, 'drop')); save('fan', props.fan(g.B), head=0.0)


def grey(a): return (np.clip(a, 0, 1) * 255 + 0.5).astype('u1').reshape(painter.S // 2, 2, painter.S // 2, 2).mean((1, 3)) if a.shape[0] == painter.S else a


def marks(g, out):
    """What is laid over a skin in the colour of the hair: brows of four kinds, where hair grows, and the shadow of a beard; grey pictures in one file, with a list of where each goes."""
    from PIL import Image
    fc = painter.Face(g.lay); G = {}; S = painter.S; mm = sum(g.lay.mm) / 2; from scipy import ndimage as nd
    for k, b in BROWS[g.who].items():
        ground, _, a, _, _ = painter.brows(fc, dict(b, colour='#808080'), random.Random(31)); G['brows-' + k] = 1 - (1 - ground * b['fill']) * (1 - a)
    line = hair.hairline if g.who == 'she' else hair.man
    head = (g.p, np.array(g.head()[0].c)); fore = lambda a: (0.0, 0.35, -0.9) if abs(a) > 40 else (0.25, 0.9, 0.2)
    for k, comb, how in (('down', fore, {}), ('back', lambda a: (180, 50), {}), ('short', lambda a: (0.1, 0.5 if abs(a) > 30 else -0.9, -0.8), dict(n=15000, below=3.0, rise=(-1.0, 5.0), long=(0.0025, 0.0045), wide=(0.22, 0.36)))):
        m, short = people.scalp(g.lay, line, comb, head=head, **{**dict(n=9500, below=4.2, rise=(-1.5, 9), long=(0.007, 0.014), wide=(0.18, 0.30)), **how}); s_, cv = painter.layer(); r = random.Random(7)
        for pts, w, k_ in short: painter.stroke(cv, pts, w * mm, (1, 1, 1), k_, taper=(0.5, 0.2))
        if k == 'short': m = m * np.clip(0.90 + 0.16 * painter.noise(0.55 * mm, 79, 2), 0.70, 1)
        m = 1 - (1 - m * 0.93) * (1 - painter.pixels(s_)[1]); far, (y_, x_) = nd.distance_transform_edt(~fc.on, return_indices=True); edge = (far > 0) & (far < 12); m[edge] = m[y_[edge], x_[edge]]; G['scalp-' + k] = m        # and a little over the seam, which was a dark line in white hair
    dots = np.clip(painter.noise(0.34 * mm, 77) - 0.55, 0, 1.6) / 1.6; cloud = 0.80 + 0.20 * np.clip(painter.noise(6 * mm, 78), -1, 1)
    for k in (*beards.KINDS, 'stubble'): m = nd.gaussian_filter((beards.region(k, fc.p) * fc.on).astype('f4'), 0.7 * mm); G['shadow-' + k] = np.clip(m * (cloud * (0.50 + 0.62 * dots) if k == 'stubble' else 0.84 + 0.20 * dots), 0, 1)
    parts, info, y = [], {}, 0
    for k, a in G.items():
        a = grey(a); on = a > 3; ys = np.nonzero(on.any(1))[0]; y0, y1 = max(0, ys[0] - 3), min(len(a), ys[-1] + 4); parts.append(a[y0:y1]); info[k] = [y, int(y0), int(y1 - y0)]; y += int(y1 - y0)
    im = np.concatenate(parts).astype('u1'); Image.fromarray(im).save(f'{out}/{g.who}-marks.webp', quality=74, method=6); json.dump(info, open(f'{WORK}/{g.who}-marks.json', 'w')); say('marks', im.shape, os.path.getsize(f'{out}/{g.who}-marks.webp') // 1024, 'KB')


def skin_task(g, i, out):
    """One of the twelve tones, without brows or hair. The relief is the same for all, so it is a picture of its own."""
    from PIL import Image
    fc = painter.Face(g.lay); tone = painter.srgb(TONES[i]); t = np.clip((float(tone @ [0.3, 0.59, 0.11]) - 0.22) / 0.55, 0, 1); she = g.who == 'she'; mix = lambda a, b: np.array(a) * (1 - t) + np.array(b) * t
    lips = np.clip(tone * (mix((1.06, .84, 1.00), (.84, .635, .70)) if she else mix((1.02, .95, 1.08), (.86, .705, .76))), 0, 1); code = lambda c: '#' + ''.join(f'{int(round(x * 255)):02x}' for x in c)
    look = dict({k: v for k, v in cast.LOOKS[g.who].items() if k != 'brows'}, seed=23, tone=TONES[i], lips=code(lips), flush=tuple(mix((1.0, .82, .76), (1.0, .795, .765))), liner=(.9 if she else .45)); a = painter.paint(fc, look); Image.fromarray(a[..., :3], 'RGB').save(f'{out}/{g.who}-skin-{i}.webp', quality=87, method=6)
    if i == 0: Image.fromarray(a[..., 3], 'L').save(f'{out}/{g.who}-relief.webp', quality=82, method=6)
    # where the lips begin: how much redder than green they are than the rest of the face
    c = np.where(a[..., :3] / 255 <= 0.04045, a[..., :3] / 255 / 12.92, ((a[..., :3] / 255 + 0.055) / 1.055) ** 2.4); ratio = c[..., 0] / np.maximum(c[..., 1], 0.01); p = fc.p[::2, ::2]; on = fc.on[::2, ::2]; lip = on & (np.abs(p[..., 0]) < .014) & (p[..., 2] > .652) & (p[..., 2] < .6665); rest = on & (p[..., 2] > .672) & (p[..., 2] < .78) & (p[..., 1] < -.10) & (np.abs(p[..., 2] - .7305) > .016)
    lo, hi = np.percentile(ratio[rest], 98.5), np.percentile(ratio[lip], 35); json.dump([round(float(lo), 3), round(float(hi), 3)], open(f'{WORK}/{g.who}-skin-{i}.json', 'w')); say('skin', i, 'redness', round(float(lo), 2), round(float(hi), 2), os.path.getsize(f'{out}/{g.who}-skin-{i}.webp') // 1024, 'KB')


def index(out):
    """The list of what is in the pictures, for the game."""
    L = lambda f: json.load(open(f'{WORK}/{f}.json')); d = {w: dict(marks=L(f'{w}-marks'), lips=[round(a + 0.35 * max(0.04, b - a), 3) for a, b in (L(f'{w}-skin-{i}') for i in range(len(TONES)))]) for w in ('she', 'he')}; json.dump(d, open(f'{out}/wardrobe.json', 'w'), separators=(',', ':')); print('wardrobe.json', d)


if __name__ == '__main__':
    out, who, tasks = sys.argv[1], sys.argv[2], sys.argv[3:]; os.makedirs(out, exist_ok=True); os.makedirs(WORK, exist_ok=True)
    if who == 'index': index(out); sys.exit()
    g = Ground(who); say(who, 'sits')
    for t in tasks:
        k, _, x = t.partition(':'); dict(body=lambda: body_task(g, out), hair=lambda: hair_task(g, x, out), things=lambda: things(g, out), beards=lambda: beard_task(g, out), marks=lambda: marks(g, out), skin=lambda: skin_task(g, int(x), out)).get(k, lambda: outfit(g, k, out))()
