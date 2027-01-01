"""The five regulars: what shapes each face, how the skin is made up, and what they wear. Shapes are weights of MakeHuman's
targets; the painted portraits (public/... in the game's cards) are what they were matched to."""
import human
import landmarks as L


def cheeks(full, bones=0):
    return {('cheek/*-cheek-volume-incr' if full > 0 else 'cheek/*-cheek-volume-decr'): abs(full), ('cheek/*-cheek-bones-incr' if bones > 0 else 'cheek/*-cheek-bones-decr'): abs(bones)}


def mouth(wide=0, thin=.3, flat=.25, bow=.3):
    """How wide a mouth is, how thin its lips and how little it stands forward."""
    return {('mouth/mouth-scale-horiz-incr' if wide > 0 else 'mouth/mouth-scale-horiz-decr'): abs(wide), 'mouth/mouth-upperlip-height-decr': thin, 'mouth/mouth-lowerlip-height-decr': thin, 'mouth/mouth-scale-depth-decr': flat, 'mouth/mouth-cupidsbow-incr': bow}


# a face whose owner has won: the mouth goes to this from where it rests, and brows and lower lids go up by this. A mouth pulled
# back as much as up smiles; pulled only up, it sneers
JOY = {'mouth-corner-puller': .70, 'mouth-retraction': .52, 'mouth-elevation': .13, 'eyebrows-*-up': .26, 'eye-*-slit': .32}

FACES = {
    # a soft oval that ends in a small chin, big round eyes, a small nose turned up a little, coral lips in a warm smile
    'mei': dict(race={'asian': .7, 'caucasian': .3}, fat=-.25, slim=.55, t={'head/head-oval': .7, 'head/head-scale-horiz-decr': .25, 'chin/chin-width-decr': .55, 'chin/chin-bones-decr': .3, **cheeks(-.1, .1),
        'eyes/*-eye-scale-incr': .85, 'eyes/*-eye-height2-incr': .4, 'eyes/*-eye-corner2-up': .15, 'eyes/*-eye-epicanthus-in': .2,
        'nose/nose-scale-horiz-decr': .6, 'nose/nose-scale-vert-decr': .35, 'nose/nose-scale-depth-decr': .2, 'nose/nose-point-up': .35, 'nose/nose-point-width-decr': .5, 'nose/nose-nostrils-width-decr': .3, 'nose/nose-hump-decr': .3,
        **mouth(-.25, .35, .3, .4), 'head/head-age-decr': .3}, e={'mouth-corner-puller': .30, 'eye-*-closure': .04}),
    # lean, high cheekbones, a strong chin, a small knowing smile
    'rex': dict(race={'caucasian': .65, 'asian': .35}, old=.12, fat=-.35, slim=.35, t={'head/head-square': .12, 'head/head-oval': .4, 'head/head-scale-horiz-decr': .2, 'chin/chin-prominent-incr': .3, 'chin/chin-height-incr': .2, **cheeks(-.35, .7),
        'eyes/*-eye-scale-incr': .3, 'nose/nose-scale-horiz-decr': .4, 'nose/nose-greek-incr': .2, 'nose/nose-point-width-decr': .35, **mouth(.0, .45, .35, .2)}, e={'mouth-corner-puller': .24, 'eye-*-closure': .12}),
    # the roundest face of them, a small mouth with a quiet smile
    'hiro': dict(race={'asian': .9, 'caucasian': .1}, fat=-.15, slim=.5, t={'head/head-round': .15, 'head/head-oval': .5, 'head/head-scale-horiz-decr': .15, 'chin/chin-width-decr': .5, 'chin/chin-height-decr': .1, 'chin/chin-bones-decr': .35, **cheeks(.1, -.05),
        'eyes/*-eye-scale-incr': .75, 'eyes/*-eye-height2-incr': .35, 'nose/nose-scale-horiz-decr': .55, 'nose/nose-scale-vert-decr': .4, 'nose/nose-point-up': .2, 'nose/nose-point-width-decr': .45, 'nose/nose-nostrils-width-decr': .3,
        **mouth(-.35, .3, .3, .5), 'head/head-age-decr': .3}, e={'mouth-corner-puller': .26, 'eye-*-closure': .04}),
    # brown, bright, a wide smile that has something up its sleeve, and one brow up
    'lucky': dict(race={'caucasian': .5, 'african': .3, 'asian': .2}, fat=-.2, slim=.5, t={'head/head-oval': .7, 'head/head-scale-horiz-decr': .2, 'chin/chin-width-decr': .5, **cheeks(-.05, .4),
        'eyes/*-eye-scale-incr': .7, 'eyes/*-eye-corner2-up': .3, 'nose/nose-scale-horiz-decr': .6, 'nose/nose-point-width-decr': .45, 'nose/nose-nostrils-width-decr': .4, 'nose/nose-point-up': .15,
        **mouth(.15, .3, .3, .3), 'head/head-age-decr': .2}, e={'mouth-corner-puller': .45, 'eyebrows-left-up': .45, 'eye-*-closure': .08}),
    # sixty, soft and calm, eyes closed
    'amara': dict(race={'asian': .55, 'caucasian': .25, 'african': .2}, old=.28, fat=-.15, slim=.35, t={'head/head-oval': .65, 'head/head-scale-horiz-decr': .15, 'chin/chin-width-decr': .45, **cheeks(.0, .3),
        'eyes/*-eye-scale-incr': .45, 'nose/nose-scale-horiz-decr': .5, 'nose/nose-scale-vert-decr': .15, 'nose/nose-point-width-decr': .35, **mouth(-.1, .3, .25, .2)}, e={'mouth-corner-puller': .32, 'eye-*-closure': 1}),
    # sixty-five and amused by it: a long face, pouches under kind eyes
    'lau': dict(sex='male', race={'asian': 1}, old=.42, fat=-.2, slim=.3, t={'head/head-oval': .4, 'head/head-rectangular': .15, 'head/head-scale-horiz-decr': .15, **cheeks(-.1, .25),
        'eyes/*-eye-scale-incr': .45, 'eyes/*-eye-bag-incr': .3, 'nose/nose-scale-horiz-decr': .3, 'nose/nose-point-width-decr': .2, 'ears/*-ear-scale-incr': .2, **mouth(.0, .35, .3, .2)}, e={'mouth-corner-puller': .34, 'eye-*-closure': .12}),
    # sharp: high cheekbones, a narrow chin, full lips with half a smile
    'vanessa': dict(race={'caucasian': .9, 'asian': .1}, fat=-.3, slim=.5, t={'head/head-oval': .6, 'head/head-scale-horiz-decr': .3, 'chin/chin-width-decr': .5, 'chin/chin-prominent-incr': .2, **cheeks(-.3, .6),
        'eyes/*-eye-scale-incr': .6, 'eyes/*-eye-corner2-up': .45, 'nose/nose-scale-horiz-decr': .55, 'nose/nose-point-width-decr': .45, 'nose/nose-nostrils-width-decr': .3, **mouth(.0, .12, .3, .35)}, e={'mouth-corner-puller': .26, 'eyebrows-left-up': .3, 'eye-*-closure': .10}),
    # fair, freckled and in no hurry: round cheeks, a small nose
    'greta': dict(race={'caucasian': 1}, fat=-.05, slim=.5, t={'head/head-round': .2, 'head/head-oval': .45, 'head/head-scale-horiz-decr': .15, 'chin/chin-width-decr': .4, 'chin/chin-bones-decr': .3, **cheeks(.1, .05),
        'eyes/*-eye-scale-incr': .7, 'eyes/*-eye-height2-incr': .25, 'nose/nose-scale-horiz-decr': .55, 'nose/nose-scale-vert-decr': .3, 'nose/nose-point-up': .3, 'nose/nose-point-width-decr': .4, 'nose/nose-hump-decr': .4,
        **mouth(-.15, .3, .3, .35), 'head/head-age-decr': .2}, e={'mouth-corner-puller': .30, 'eye-*-closure': .05}),
    # forty, broad and easy, a strong jaw and a grin he is keeping back
    'dominic': dict(sex='male', race={'african': .8, 'caucasian': .2}, old=.12, fat=-.2, slim=.3, t={'head/head-square': .15, 'head/head-oval': .35, 'head/head-scale-horiz-decr': .1, 'chin/chin-prominent-incr': .2, 'chin/chin-bones-incr': .15, **cheeks(-.15, .35),
        'eyes/*-eye-scale-incr': .5, 'nose/nose-scale-horiz-decr': .35, 'nose/nose-nostrils-width-decr': .25, **mouth(-.05, .2, .3, .2)}, e={'mouth-corner-puller': .42, 'eyebrows-right-up': .35, 'eye-*-closure': .10}),
    # twenty-five and quiet: a narrow face, long lowered eyes
    'sora': dict(sex='male', race={'asian': .95, 'caucasian': .05}, fat=-.3, slim=.5, t={'head/head-oval': .65, 'head/head-scale-horiz-decr': .3, 'chin/chin-width-decr': .4, 'chin/chin-bones-decr': .2, **cheeks(-.2, .25),
        'eyes/*-eye-scale-incr': .75, 'eyes/*-eye-corner2-up': .3, 'nose/nose-scale-horiz-decr': .5, 'nose/nose-point-width-decr': .4, 'nose/nose-nostrils-width-decr': .25, 'nose/nose-greek-incr': .1, **mouth(-.15, .3, .3, .35), 'head/head-age-decr': .3}, e={'mouth-corner-puller': .24, 'eye-*-closure': .10}),
    # everyone else at the club is one of these two, with a face that they choose (SHAPES) over an even mixture
    'she': dict(race={'caucasian': .45, 'asian': .35, 'african': .20}, fat=-.2, slim=.5, t={'head/head-oval': .6, 'head/head-scale-horiz-decr': .2, 'chin/chin-width-decr': .45, 'chin/chin-bones-decr': .2, **cheeks(-.1, .25),
        'eyes/*-eye-scale-incr': .65, 'eyes/*-eye-height2-incr': .15, 'eyes/*-eye-corner2-up': .15, 'nose/nose-scale-horiz-decr': .55, 'nose/nose-point-width-decr': .4, 'nose/nose-nostrils-width-decr': .3, **mouth(-.1, .22, .3, .35), 'head/head-age-decr': .2},
        e={'mouth-corner-puller': .28, 'eye-*-closure': .06}),
    'he': dict(sex='male', race={'caucasian': .45, 'asian': .35, 'african': .20}, old=.05, fat=-.25, slim=.4, t={'head/head-oval': .45, 'head/head-square': .08, 'head/head-scale-horiz-decr': .2, 'head/head-fat-decr': .3, 'chin/chin-prominent-incr': .15, 'chin/chin-width-decr': .2, 'neck/neck-scale-horiz-decr': .3, 'neck/neck-double-decr': .3, **cheeks(-.22, .45),
        'eyes/*-eye-scale-incr': .7, 'eyes/*-eye-height2-incr': .2, 'eyes/*-eye-corner2-up': .12, 'nose/nose-scale-horiz-decr': .45, 'nose/nose-point-width-decr': .3, 'nose/nose-nostrils-width-decr': .25, **mouth(-.05, .25, .3, .25), 'head/head-age-decr': .1},
        e={'mouth-corner-puller': .26, 'eye-*-closure': .03}),
}

# what a player can choose for their face, as changes to the plain one of the two above
SHAPES = {
    'face-round': {'head/head-round': .36, 'head/head-oval': -.28, 'cheek/*-cheek-volume-incr': .28, 'chin/chin-width-incr': .12, 'chin/chin-height-decr': .28, 'chin/chin-bones-decr': .15},
    'face-long': {'head/head-rectangular': .16, 'chin/chin-height-incr': .34, 'cheek/*-cheek-volume-decr': .22, 'head/head-scale-vert-incr': .22},
    'face-square': {'head/head-square': .32, 'head/head-oval': -.2, 'chin/chin-width-incr': .36, 'chin/chin-bones-incr': .28, 'chin/chin-prominent-incr': .1},
    'face-heart': {'head/head-invertedtriangular': .38, 'chin/chin-width-decr': .4, 'cheek/*-cheek-bones-incr': .35, 'chin/chin-height-incr': .08},
    'eyes-round': {'eyes/*-eye-height2-incr': .55, 'eyes/*-eye-height3-incr': .3, 'eyes/*-eye-height1-incr': .3, 'eyes/*-eye-corner2-down': .12},
    'eyes-narrow': {'eyes/*-eye-height2-decr': .6, 'eyes/*-eye-height1-decr': .35, 'eyes/*-eye-height3-decr': .35},
    'eyes-hooded': {'eyes/*-eye-eyefold-down': .75, 'eyes/*-eye-eyefold-convex': .6, 'eyes/*-eye-height2-decr': .15},
    'eyes-upturned': {'eyes/*-eye-corner2-up': .7, 'eyes/*-eye-corner1-down': .2, 'eyes/*-eye-eyefold-angle-up': .35},
    'nose-button': {'nose/nose-scale-vert-decr': .45, 'nose/nose-point-up': .4, 'nose/nose-hump-decr': .35, 'nose/nose-scale-depth-decr': .2},
    'nose-broad': {'nose/nose-scale-horiz-incr': .6, 'nose/nose-nostrils-width-incr': .35, 'nose/nose-flaring-incr': .25, 'nose/nose-point-width-incr': .4},
    'nose-aquiline': {'nose/nose-hump-incr': .42, 'nose/nose-curve-convex': .28, 'nose/nose-point-down': .18, 'nose/nose-scale-depth-incr': .22, 'nose/nose-greek-incr': .15},
    'lips-thin': {'mouth/mouth-upperlip-height-decr': .4, 'mouth/mouth-lowerlip-height-decr': .4, 'mouth/mouth-upperlip-volume-decr': .3, 'mouth/mouth-lowerlip-volume-decr': .3},
    'lips-full': {'mouth/mouth-upperlip-height-incr': .45, 'mouth/mouth-lowerlip-height-incr': .45, 'mouth/mouth-upperlip-volume-incr': .45, 'mouth/mouth-lowerlip-volume-incr': .45},
}

LOOKS = {
    'mei': dict(roots='#1c100b', seed=3, tone='#e6bea6', lips='#bd7a7a', rosy=1.0, tired=.4, liner=1.0, brows=dict(colour='#3a251a', wide=.85, arch=1.1, thick=.95, fill=.32)),
    'rex': dict(roots='#8f8a84', seed=5, tone='#c4967a', lips='#a06a62', rosy=.7, tired=.7, liner=.9, years=.18, brows=dict(colour='#8d877f', wide=1.05, arch=.7, thick=1.1, fill=.35)),
    'hiro': dict(roots='#0c0a0a', seed=7, tone='#edcbb6', lips='#c07c7c', rosy=1.25, tired=.3, liner=.8, brows=dict(colour='#1d1613', wide=1.1, arch=.55, thick=1.05, fill=.38)),
    'lucky': dict(roots='#100b09', seed=9, tone='#a4735a', lips='#8e5550', flush=(1.0, .78, .72), rosy=.8, tired=.55, liner=1.15, freckles=.5, brows=dict(colour='#1a110c', wide=1.0, arch=1.4, thick=1.15, fill=.40)),
    'amara': dict(roots='#6e6964', seed=11, tone='#d0a487', lips='#ab726d', rosy=.8, tired=.75, liner=.7, rim=.05, years=.7, brows=dict(colour='#77716b', wide=.8, arch=1.2, thick=.8, fill=.30)),
    'lau': dict(lash=0.0042, roots='#85817b', seed=13, tone='#dfb999', lips='#b98578', lip_k=.62, rosy=.7, tired=.95, liner=.45, rim=.3, years=.95, pores=1.4, brows=dict(colour='#6f6b66', wide=1.25, arch=.5, thick=1.5, fill=.34)),
    'vanessa': dict(roots='#4a1d0e', seed=15, tone='#e3b79c', lips='#a4453f', rosy=.8, tired=.4, liner=1.2, brows=dict(colour='#5f2c18', wide=.95, arch=1.5, thick=1.1, fill=.38)),
    'greta': dict(lash=0.0058, roots='#a98a5e', seed=17, tone='#f0cdb8', lips='#c98581', rosy=1.35, tired=.4, liner=.55, freckles=.7, brows=dict(colour='#a5845a', wide=1.0, arch=.8, thick=.95, fill=.34)),
    'dominic': dict(lash=0.0046, roots='#0c0908', seed=19, tone='#7a4f38', lips='#7d4e43', lip_k=.6, flush=(1.0, .80, .74), rosy=.5, tired=.6, liner=.5, rim=.3, pores=1.5, years=.15, brows=dict(colour='#120c0a', wide=1.3, arch=.7, thick=1.6, fill=.46)),
    'sora': dict(lash=0.0050, roots='#0d0a09', seed=21, tone='#eccbb2', lips='#c48a80', lip_k=.66, rosy=.8, tired=.45, liner=.6, rim=.4, brows=dict(colour='#1a1310', wide=1.1, arch=-1.25, thick=1.05, fill=.40)),
    'she': dict(lash=0.0060, roots='#170d08', seed=23, tone='#dfb698', lips='#b9736e', rosy=.9, tired=.4, liner=.95, brows=dict(colour='#3a251a', wide=.9, arch=1.0, thick=.95, fill=.34)),
    'he': dict(lash=0.0038, roots='#170d08', seed=25, tone='#dfb698', lips='#b57f72', lip_k=.62, rosy=.7, tired=.6, liner=.5, rim=.35, pores=1.3, brows=dict(colour='#2c1c13', wide=1.2, arch=.5, thick=1.35, fill=.40)),
}


def weights(F, still=False):
    """A face's shape as target weights. `still` leaves the expression out."""
    race, age, fat, sex = F.get('race', {'asian': 1}), F.get('old', 0), F.get('fat', 0), F.get('sex', 'female'); w = {}
    for r, k in race.items(): w[f'macrodetails/{r}-{sex}-young'] = k * (1 - age); w[f'macrodetails/{r}-{sex}-old'] = k * age
    for a, k in (('young', 1 - age), ('old', age)):
        u = f'macrodetails/universal-{sex}-{a}-averagemuscle-'
        w[u + 'averageweight'] = k * (1 - abs(fat)); w[u + ('max' if fat > 0 else 'min') + 'weight'] = k * abs(fat)
    e = max(race, key=race.get)
    for k, x in F.get('t', {}).items():
        for s in ('l', 'r') if '*' in k else ('',): w[k.replace('*', s)] = w.get(k.replace('*', s), 0) + x
    if not still:
        for k, x in F.get('e', {}).items():
            for s in ('left', 'right') if '*' in k else ('',): w[f'expression/units/{e}/' + k.replace('*', s)] = x
    return w


def closed(H, v):
    """Lips that meet: wherever one could look between them, the upper comes down and the lower up until they touch."""
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    q = H.quads[H.faces('body')]; c = v[L.UPPER_RED[0]] * 0.5 + v[L.LOWER_RED[0]] * 0.5; half = abs(v[L.LOWER_RED[-1]][0]) + 0.04; top = v[L.UPPER_RED[0]][1]; low = v[L.LOWER_RED[0]][1]      # decimetres, y up, z to the front
    near = np.linalg.norm(v[q].mean(1) - c, axis=1) < 0.7; T = BVHTree.FromPolygons([tuple(p) for p in v], [tuple(int(i) for i in f) for f in q[near]]); xs = np.linspace(-half, half, 73); hs = np.arange(low - 0.02, top + 0.02, 0.003); up, dn, mid = np.zeros(73), np.zeros(73), np.full(73, np.nan)
    for i, x in enumerate(xs):
        z = np.array([(lambda h: h[0].z if h[0] is not None else -9)(T.ray_cast(Vector((x, y, c[2] + 0.6)), Vector((0, 0, -1)), 1.2)) for y in hs]); front = np.array([min(z[max(0, k - 16):k + 1].max(), z[k:k + 17].max()) for k in range(len(hs))])      # what stands both under and over it
        gap = np.nonzero(z < front - 0.030)[0]
        if len(gap): a, b = hs[gap.min()] - 0.003, hs[gap.max()] + 0.003; mid[i] = (a + b) / 2; up[i], dn[i] = b - mid[i] + 0.004, mid[i] - a + 0.004
    if np.isnan(mid).all(): return v
    ok = ~np.isnan(mid); mid = np.interp(xs, xs[ok], mid[ok]); s = lambda a: np.convolve(np.pad(a, 3, 'edge'), [1, 3, 5, 6, 5, 3, 1], 'valid') / 24; up, dn = np.maximum(up, s(up)), np.maximum(dn, s(dn)); v = v.copy()
    i = np.nonzero((np.linalg.norm(v - c, axis=1) < 0.6) & (np.abs(v[:, 0]) < half + 0.02))[0]; x, y = v[i, 0], v[i, 1]; m, u, d = (np.interp(x, xs, a) for a in (mid, up, dn)); e = np.where(y > m, y - m - u, m - d - y); w = np.exp(-(np.clip(e, 0, None) / 0.050) ** 2) * np.clip((v[i, 2] - c[2] + 0.30) / 0.12, 0, 1); v[i, 1] += np.where(y > m, -u, d) * w; return v


def shape(H, F, still=False):
    """The body of one of them. Below the chin it is slimmer than its face alone would make it (`slim`)."""
    v = H.shape(weights(F, still)); k = F.get('slim', 0)
    if k:
        a, b = H.joint('neck', v), H.joint('head', v); t = ((v - a) @ (b - a)) / ((b - a) @ (b - a)); m = 1 - _smooth(t, 0.1, 0.75)
        hands = _smooth(abs(v[:, 0]) - abs(H.joint('l-hand', v)[0]), -0.4, 0.05)                  # decimetres
        u = f"macrodetails/universal-{F.get('sex', 'female')}-young-averagemuscle-"
        thin, usual = H.shape({u + 'minweight': 1}), H.shape({u + 'averageweight': 1}); v = v + (thin - usual) * (k * m * (1 - 0.6 * hands))[:, None]
    return v if still else closed(H, v)


def _smooth(x, a, b):
    t = ((x - a) / (b - a)).clip(0, 1); return t * t * (3 - 2 * t)


def lips(H):
    """The faces of the red of the lips."""
    m = L.Mirror(H.base); half = L.UPPER_RED + [10404, 7182] + L.LOWER_RED[::-1]
    return L.inside(H.quads[H.faces('body')], half + [int(m.other[i]) for i in half[::-1][1:-1]], 468)
