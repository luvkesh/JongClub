H = 'hair/'; CL = 'clothes/'
def woman(race='asian', age='young', weight=0.45, extra=None):
    t = {f'macrodetails/{race}-female-{age}': 1.0,
         f'macrodetails/universal-female-{age}-averagemuscle-averageweight': 1.0,
         f'macrodetails/universal-female-{age}-averagemuscle-minweight': weight}
    t.update(extra or {}); return t
def face(race, smile=0.4, **kw):
    t = {'head/head-oval': 0.5, 'head/head-fat-decr': 0.5, 'cheek/l-cheek-volume-decr': 0.3, 'cheek/r-cheek-volume-decr': 0.3,
         'nose/nose-scale-horiz-decr': 0.3, 'eyes/l-eye-scale-incr': 0.35, 'eyes/r-eye-scale-incr': 0.35, 'chin/chin-width-decr': 0.3,
         f'expression/units/{race}/mouth-corner-puller': smile}
    t.update(kw); return t
COMMON = {
    'eyes': dict(kind='eyes', path='eyes/high-poly/high-poly.mhclo', mhmat='eyes/materials/brown.mhmat', rough=0.08, size=512, mul=(0.72, 0.62, 0.6)),
    'brows': dict(kind='eyebrows', path='eyebrows/eyebrow001/eyebrow001.mhclo', size=512),
    'lashes': dict(kind='eyelashes', path='eyelashes/eyelashes01/eyelashes01.mhclo', size=512),
}
# x: the figure's left is +x; -y is forward (towards the table); z is up
SEATED = [('upperarm_l', (0.22, -0.30, -1)), ('upperarm_r', (-0.22, -0.30, -1)),
          ('lowerarm_l', (-0.55, -1, -0.12)), ('lowerarm_r', (0.55, -1, -0.12)),
          ('hand_l', (-0.6, -1, -0.25)), ('hand_r', (0.6, -1, -0.25))]
def glasses(frame, lens=0.05, lens_rgb=(200, 215, 225), metal=0.85):
    # shrink: the asset's lenses are a fifth too big for these faces; offset seats them just clear of the brow.
    return dict(shrink=0.8, offset=(0, -0.02, 0.03), kind='clothes', path=CL+'toigo_round_glasses_leopard/toigo_round_glasses_leopard.mhclo', hide_body=False, bone='head', alpha=True, metal=metal, rough=0.3, frame=frame, lens=lens, lens_rgb=lens_rgb)
def hair(path, rgb, **kw):
    # the asset's own strand texture, recoloured; its soft alpha gives wispy tips
    return dict(kind='hair', path=H+path, colour=rgb, rough=0.5, spec=0.3, **kw)
GOLD = (0.83, 0.62, 0.28)
CHESTNUT = (0.20, 0.105, 0.06); BLACK = (0.045, 0.04, 0.04); DARK = (0.10, 0.06, 0.04); SILVER = (0.62, 0.61, 0.59); GREY = (0.42, 0.41, 0.40)
CAST = {
 # The Teacher: chestnut bob with a blunt fringe, side bun, round gold glasses, navy blazer over white.
 'Mei': dict(
    targets=woman('asian', extra=face('asian', **{'head/head-age-decr': 0.3, 'mouth/mouth-scale-horiz-decr': 0.2})),
    skin='skins/young_asian_female/young_asian_female.mhmat', skin_mul=(0.98, 0.9, 0.84), scalp=(0.20, 0.11, 0.07),
    assets={**COMMON,
      'hair': hair('toigo_inverted_bob_with_bangs/toigo_inverted_bob_with_bangs.mhclo', CHESTNUT),
      'suit': dict(kind='clothes', path=CL+'toigo_female_suit/toigo_female_suit.mhclo', colour=(0.11, 0.14, 0.24), keep_bright=0.62, rough=0.8),
      'glasses': glasses(GOLD)},
    bun=dict(pos=(0.075, 0.06, -0.045), r=0.05),
    pose=SEATED),
 # The Shark: silver bob, small black round shades, charcoal blazer over white.
 'Rex': dict(
    targets=woman('caucasian', weight=0.3, extra=face('caucasian', smile=0.15, **{'chin/chin-width-decr': 0.0, 'head/head-square': 0.25})),
    skin='skins/middleage_caucasian_female/middleage_caucasian_female.mhmat', skin_mul=(0.9, 0.78, 0.66), scalp=(0.55, 0.54, 0.52),
    assets={**COMMON,
      'hair': hair('toigo_curled_under_bob/toigo_curled_under_bob.mhclo', SILVER),
      'suit': dict(kind='clothes', path=CL+'toigo_female_double-breasted_suit/toigo_female_double-breasted_suit.mhclo', colour=(0.10, 0.10, 0.10), keep_bright=0.62, rough=0.8),
      'glasses': glasses((0.03, 0.03, 0.03), lens=0.94, lens_rgb=(8, 8, 10), metal=0.2)},
    pose=SEATED),
 # The Wall: black bob with a blunt fringe, orange cap, round gold glasses, cream knit.
 'Hiro': dict(
    targets=woman('asian', extra=face('asian', smile=0.3)),
    skin='skins/young_asian_female/young_asian_female.mhmat', skin_mul=(1.0, 0.93, 0.88), scalp=(0.05, 0.045, 0.045),
    cover_all=True, neckline=0.0, collar=-0.9,
    assets={**COMMON,
      'hair': hair('toigo_blunt_bob_with_bangs/toigo_blunt_bob_with_bangs.mhclo', BLACK),
      'knit': dict(kind='clothes', path=CL+'toigo_fisherman_sweater/toigo_fisherman_sweater.mhclo', colour=(0.86, 0.80, 0.68), rough=0.9),
      'cap': dict(kind='clothes', path=CL+'jujube_newsboy_cap/jujube_newsboy_cap.mhclo', hide_body=False, bone='head', flat_only=True, flat=(0.72, 0.15, 0.01), rough=0.9, inflate=(1.12, 1.12, 1.1), offset=(0, 0.12, 0)),
      'glasses': glasses(GOLD)},
    pose=SEATED),
 # The Gambler: dark bob with a fringe, brown fedora, rust-red blazer over white.
 'Lucky': dict(
    targets=woman('asian', extra=face('asian', smile=0.75, **{'expression/units/asian/mouth-elevation': 0.2})),
    skin='skins/cutoff3d_indian_female_skin/cutoff3d_indian_female_skin.mhmat', skin_mul=(0.80, 0.66, 0.56), scalp=(0.09, 0.055, 0.04),
    assets={**COMMON,
      'hair': hair('toigo_blunt_bob_with_bangs/toigo_blunt_bob_with_bangs.mhclo', DARK),
      'suit': dict(kind='clothes', path=CL+'toigo_female_suit_2/toigo_female_suit_2.mhclo', colour=(0.40, 0.09, 0.06), keep_bright=0.7, rough=0.8),
      'fedora': dict(kind='clothes', path=CL+'fedora_cocked/fedora_cocked.mhclo', hide_body=False, bone='head', flat_only=True, flat=(0.075, 0.04, 0.024), rough=0.85, inflate=(1.27, 1.25, 1.27), offset=(0, 0.14, 0))},
    pose=SEATED),
 # The Zen Player: short grey hair with a top bun, eyes closed, olive knit.
 'Amara': dict(
    targets=woman('asian', age='old', weight=0.3, extra=face('asian', smile=0.3, **{
        'macrodetails/asian-female-old': 0.45, 'macrodetails/asian-female-young': 0.55,
        'macrodetails/universal-female-old-averagemuscle-averageweight': 0.45, 'macrodetails/universal-female-young-averagemuscle-averageweight': 0.55,
        'expression/units/asian/eye-left-closure': 1.0, 'expression/units/asian/eye-right-closure': 1.0})),
    skin='skins/middleage_asian_female/middleage_asian_female.mhmat', skin_mul=(0.97, 0.88, 0.8), scalp=(0.40, 0.39, 0.38),
    cover_all=True, neckline=0.0, collar=-0.9,
    assets={**COMMON,
      'hair': hair('short02/short02.mhclo', GREY),
      'knit': dict(kind='clothes', path=CL+'toigo_fisherman_sweater/toigo_fisherman_sweater.mhclo', colour=(0.36, 0.31, 0.15), rough=0.9)},
    bun=dict(pos=(0.0, 0.035, 0.0), r=0.048),
    pose=SEATED),
}
