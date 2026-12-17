H = 'hair/'; CL = 'clothes/'
def female_young(race='asian', extra=None):
    t = {f'macrodetails/{race}-female-young': 1.0,
         'macrodetails/universal-female-young-averagemuscle-averageweight': 1.0,
         }
    t.update(extra or {}); return t
COMMON = {
    'eyes': dict(kind='eyes', path='eyes/high-poly/high-poly.mhclo', mhmat='eyes/materials/brown.mhmat', rough=0.08, size=512),
    'brows': dict(kind='eyebrows', path='eyebrows/eyebrow001/eyebrow001.mhclo', size=512),
    'lashes': dict(kind='eyelashes', path='eyelashes/eyelashes01/eyelashes01.mhclo', size=512),
}
# x: the figure's left is +x; -y is forward (towards the table); z is up
SEATED = [('upperarm_l', (0.22, -0.30, -1)), ('upperarm_r', (-0.22, -0.30, -1)),
          ('lowerarm_l', (-0.55, -1, -0.12)), ('lowerarm_r', (0.55, -1, -0.12)),
          ('hand_l', (-0.6, -1, -0.25)), ('hand_r', (0.6, -1, -0.25))]
CAST = {
 'Mei': dict(
    targets=female_young('asian', {'head/head-oval': 0.5, 'head/head-fat-decr': 0.5, 'head/head-age-decr': 0.3, 'cheek/l-cheek-volume-decr': 0.3, 'cheek/r-cheek-volume-decr': 0.3, 'nose/nose-scale-horiz-decr': 0.3, 'mouth/mouth-scale-horiz-decr': 0.2, 'eyes/l-eye-scale-incr': 0.35, 'eyes/r-eye-scale-incr': 0.35, 'expression/units/asian/mouth-corner-puller': 0.4, 'chin/chin-width-decr': 0.3, 'macrodetails/universal-female-young-averagemuscle-minweight': 0.45}),
    skin='skins/young_asian_female/young_asian_female.mhmat',
    assets={**COMMON,
      'hair': dict(kind='hair', path=H+'cortu_straight_bangs/cortu_straight_bangs.mhclo', strands=(0.20, 0.105, 0.06), rough=0.55, spec=0.25, offset=(0, 0.12, 0)),
      'hairback': dict(kind='hair', path=H+'long01/long01.mhclo', strands=(0.20, 0.105, 0.06), rough=0.55, spec=0.25),
      'suit': dict(kind='clothes', path=CL+'toigo_female_suit/toigo_female_suit.mhclo', colour=(0.11, 0.14, 0.24), keep_bright=0.62, rough=0.8),
      'glasses': dict(kind='clothes', path=CL+'toigo_round_glasses_leopard/toigo_round_glasses_leopard.mhclo', hide_body=False, bone='head', alpha=True, metal=0.85, rough=0.3, frame=(0.83, 0.62, 0.28), lens=0.06),
    },
    skin_mul=(0.98, 0.9, 0.84),
    scalp=(0.20, 0.11, 0.07),
    pose=SEATED),
}
