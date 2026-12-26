"""Terumi (tm) pour la version « Extend » (Google Docs de l'utilisateur), appelé par extend.py.

Même méthode que extend_ragna.py : texte de texte.py, chaque changement vérifie d'abord le texte d'origine.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notes  # noqa: E402,F401
import texte  # noqa: E402
from extend_ragna import Text, generations_state  # noqa: E402

# Durées d'images changées : (state, ancienne ligne, nouvelle ligne). Le coup actif est donné par les boîtes
# (char_tm_col.pac) ; startup = première frame active.
SPRITES = [
    # 2A : 7 -> 6 frames, comme Hazama (hz230_00 dure 1 frame, coup sur hz230_03 ; chez Terumi sur tm230_03).
    ('NmlAtk2A', "  sprite('tm230_00', 2)", "  sprite('tm230_00', 1)"),
    # 2B : recovery 19 -> 15 (coup sur tm231_03 ; après : _04 à _08 2 frames, _09 à _11 3 frames).
    ('NmlAtk2B', "  sprite('tm231_08', 2)", "  sprite('tm231_08', 1)"),
    ('NmlAtk2B', "  sprite('tm231_09', 3)", "  sprite('tm231_09', 2)"),
    ('NmlAtk2B', "  sprite('tm231_10', 3)", "  sprite('tm231_10', 2)"),
    ('NmlAtk2B', "  sprite('tm231_11', 3)", "  sprite('tm231_11', 2)"),
    # 214D (CommandThrow, chope) : 25 -> 22 frames (coup sur tm401_06 après six images de 4 frames). Les trois premières
    # images perdent 1 frame : avant l'élan (setSpeedX à tm401_03), la distance ne change pas.
    ('CommandThrow', "  sprite('tm401_00', 4)", "  sprite('tm401_00', 3)"),
    ('CommandThrow', "  sprite('tm401_01', 4)", "  sprite('tm401_01', 3)"),
    ('CommandThrow', "  sprite('tm401_02', 4)", "  sprite('tm401_02', 3)"),
]

# Counter Assault : « takes after Hazama : [...] using 5B animation and hitbox, along with Hazama frame data ». Celui
# d'Hazama est son 5B (hz201_00 à _07) avec ses propres durées : coup sur hz201_03 à la frame 13 (4 frames), puis 15,
# 6, 6 et 6 frames. Le 5B de Terumi (tm201_00 à _07) a son coup au même endroit (tm201_03) : mêmes durées. Le
# reste est celui de Terumi (`deadAngle()`, `hitAirPushbackY(45000)`, son du coup) ; les effets du couteau de son 6A
# (`EffKnifeSignal`, `Eff6AZanzo`) et son bruit de couteau partent avec l'animation.
DEAD_ANGLE_OLD = """  sprite('tm210_00', 3)
  createObject('EffKnifeSignal', 0)
  sprite('tm210_01', 3)
  sprite('tm210_02', 3)
  sprite('tm210_03', 3)
  commonSfx('003_swing_grap_0_2')
  commonSfx('007_swing_knife_0')
  sprite('tm210_04', 2)
  createObject('Eff6AZanzo', -1)
  sprite('tm210_05', 4)
  sprite('tm210_06', 4)
  sprite('tm210_07', 4)
  sprite('tm210_08', 4)
  sprite('tm210_09', 4)
  sprite('tm210_10', 4)
  sprite('tm210_11', 4)
  sprite('tm210_12', 4)""".split('\n')
DEAD_ANGLE_NEW = """  sprite('tm201_00', 4)
  sprite('tm201_01', 4)
  sprite('tm201_02', 4)
  sprite('tm201_03', 4)
  commonSfx('003_swing_grap_0_2')
  sprite('tm201_04', 15)
  disableHitForState()
  sprite('tm201_05', 6)
  sprite('tm201_06', 6)
  sprite('tm201_07', 6)
  footstepEffect(100, 1, 1)""".split('\n')

# j.214B, Wind Serpent Fang (« Terumi takes Hazama old j.214B from back in CPEX. this kick sends down into a hard
# knockdown, and also grants some good heat for Terumi. is an overhead but since it can't be special », la phrase
# s'arrête là). Le j.214B de CPEX est `AirAssault` de Generations Mod (version 8), lu dans l'archive à chaque
# construction comme le j.214A de Ragna : son upon(0) est repris tel quel (700, P1 75, réaction 10 poussée vers le bas,
# untech 50, Heat x2, atterrissage 13 frames, ground bounce sur counter hit, élan de départ), avec en plus le hard
# knockdown demandé (`hardKnockdownDuration(1)`, 24 frames). Overhead : c'est un coup aérien, qui se garde debout ; le
# j.2D de Terumi, lui, s'en écarte par `hitOverhead(0)`. Les sprites de CPEX (hz404) ne sont pas dans les fichiers de
# Terumi, et le fork ne change pas les archives d'images. Mais Terumi a le même coup de pied (l'auteur, le 26/12/2026) :
# le dernier coup du 623B en Overdrive (`UltimateAntiAir_OD`, label(10), tm432_09 à _24, coup sur _16 et _17, des
# boîtes presque celles de hz404_04 à _06). Ces images, mises au temps de CPEX : coup à la frame 10, 3 frames actives,
# 18 frames de pose après, avec ses élans et sa gravité aux mêmes frames. Sons du 623B ; l'aura d'Hazama (`EffAirAura`)
# et sa voix ne sont pas reprises. Effet : voir EFFECT plus bas. Pas de special
# cancel (aucun coup spécial de Terumi ne s'annule en spécial), super cancel par `SuperCancel`, comme ses autres coups
# spéciaux : lecture de la fin de phrase **[déduit]**.
AIR_214B_SPRITES = """  sprite('tm432_09', 1)
  randomNarratorVoiceLine(3)
  sprite('tm432_10', 1)
  sprite('tm432_11', 2)
  createObject('tmef_AirAssault', -1)
  sprite('tm432_12', 1)
  addSpeedX(10000)
  commonSfx('004_swing_grap_1_0')
  sprite('tm432_13', 1)
  sprite('tm432_14', 1)
  sprite('tm432_15', 2)
  commonSfx('004_swing_grap_1_1')
  charaSfx('tmse_02')
  sprite('tm432_16', 1)
  sprite('tm432_16', 1)
  setGravity(2000)
  sprite('tm432_17', 1)
  sprite('tm432_18', 3)
  recoveryState()
  setSpeedXPercent(50)
  sprite('tm432_19', 3)
  sprite('tm432_20', 3)
  setGravity(1500)
  sprite('tm432_21', 3)
  sprite('tm432_22', 2)
  sprite('tm432_23', 2)
  sprite('tm432_24', 2)
  label(0)
  sprite('tm020_07', 3)
  sprite('tm020_08', 3)
  endSprite()
  gotoLabel(0)
endState()""".split('\n')
# Le coup à la frame 10, 3 frames actives, 18 de pose, comme le j.214B de CPEX (hz404_00 à _12).
_d = [int(l.split(', ')[1][:-1]) for l in AIR_214B_SPRITES if l.startswith("  sprite('tm432_")]
assert sum(_d[:7]) == 9 and sum(_d[7:10]) == 3 and sum(_d[10:]) == 18, _d
# Effet du coup de pied (demandé le 26/12/2026 : celui de CPEX, « timing, vitesse et placement », « vole l'effet
# d'Hazama ») : `EffUchiOtoshi` du script d'objets d'Hazama (le jeu l'a encore), lu à chaque construction et copié
# dans celui de Terumi sous le nom `tmef_AirAssault`, créé à la même frame (3, sur tm432_11 comme sur hz404_01). Ses
# images (vrhzef404, dans char_hz_vri.pac) ne sont pas chargées avec Terumi et le fork ne change pas ces archives :
# celles de Terumi (vrtmef254, dans char_tm_vri.pac, l'effet de son j.2D) sont le même découpage en 7 images, avec
# les mêmes auras ; ses auras à lui (`tmef_Aura`, `tmef_AuraDelete`, particules à ses couleurs). Durées, suivi
# d'Hazama puis arrêt sur l'image 04 : ceux de CPEX. Placement : CPEX met l'effet à (64, 280) px d'Hazama, son image
# dessinée à (-256, -320) de l'effet, devant et en haut de hz404_04 (dessinée à (-255, -533)) de (-65, -67). Les
# images de Terumi sont dessinées à (-256, -256) et tm432_16 à (-268, -521) : (77, 332) px donnent le même écart
# avec le coup de pied. Le j.2D de Terumi met le sien à (-63, -58) de tm254_04 : même convention, à quelques pixels.
EFFECT = 'tmef_AirAssault'
EFFECT_SWAP = [('vrhzef404_', 'vrtmef254_'), ('HZEF_Aura', 'tmef_Aura'),
               ('    addPosX(64000)', '    addPosX(77000)'), ('    addPosY(280000)', '    addPosY(332000)')]

# Ce que l'upon(0) de CPEX doit contenir pour que la reprise soit celle décrite plus haut.
CPEX_UPON = ['    airSpecial()', '    damage(700)', '    proration1(75)', '    airHitAction(10)',
             '    hitAirPushbackY(-60000)', '    untechDuration(50)', '    heatGainMultiplier(200)',
             '    landingStiffTime(13, 1)', '    counterGroundBounceCount(1)']

REGISTER = """  registerMove('AirAssault', 2)
    addMoveCondition(8193)
    moveInput(174)
    moveInput(13)
    MovePriority(1)
  endRegisterMove()""".split('\n')


def terumi(data, ea, hz_ea, sizes_path, generations):
    """(scr_tm.bin, scr_tmea.bin, log) ; hz_ea = scr_hzea.bin du jeu (l'effet du j.214B de CPEX)."""
    sizes = texte.sizes_of(sizes_path)
    names, kinds = texte.table(sizes)
    t = Text(texte.to_text(data, sizes, names, kinds))
    e = Text(texte.to_text(ea, sizes, names, kinds))
    h = Text(texte.to_text(hz_ea, sizes, names, kinds))

    # Santé : « Health : 10,500 > 11,000 » (la ligne de MatchInit ; 14000 sous `if(2, 116)` est un autre mode).
    i = [n for n, l in enumerate(t.lines) if l == '  health(10500)']
    assert len(i) == 1, i
    t.lines[i[0]] = '  health(11000)'
    t.log.append('MatchInit : health 10500 -> 11000')

    for st, old, new in SPRITES:
        i = t.find(st, old)
        t.lines[i] = new
        t.log.append(f'{st} : {old.strip()} -> {new.strip()}')

    start, end = t.span('NmlAtkDeadAngle')
    i = t.find('NmlAtkDeadAngle', DEAD_ANGLE_OLD[0])
    assert t.lines[i:end] == DEAD_ANGLE_OLD, t.lines[i:end]
    t.lines[i:end] = DEAD_ANGLE_NEW
    t.log.append("NmlAtkDeadAngle : animation du 5B (tm201) avec les durées du Counter Assault d'Hazama (coup à la frame 13)")

    # j.214B : upon(0) de CPEX, animation du j.2D, après le 214C (MidAssault).
    cpex = generations_state(generations, 'AirAssault', 'AirAssault', sizes, names, kinds, tag='hz')
    end_upon = cpex.index('  endUpon()')
    assert cpex[1] == '  upon(0)' and all(l in cpex[2:end_upon] for l in CPEX_UPON), cpex[:end_upon + 1]
    assert cpex[end_upon + 1] == "  sprite('hz404_00', 2)", cpex[end_upon + 1]
    new = cpex[:end_upon] + ['    hardKnockdownDuration(1)', "    callSubroutine('SuperCancel')", '  endUpon()'] + AIR_214B_SPRITES
    start, end = t.span('MidAssault')
    t.insert(end + 1, new, 'AirAssault : nouveau state (j.214B, Wind Serpent Fang), upon(0) du j.214B de CPEX, animation du j.2D')
    i = [n for n, l in enumerate(t.lines) if l == "  registerMove('MidAssault', 2)"]
    assert len(i) == 1, i
    j = next(n for n in range(i[0], len(t.lines)) if t.lines[n] == '  endRegisterMove()')
    t.insert(j + 1, REGISTER, "registerMove AirAssault : 214 + B en l'air")

    start, end = h.span('EffUchiOtoshi')
    effect = h.lines[start:end + 1]
    effect[0] = f"startState('{EFFECT}')"
    for old, new in EFFECT_SWAP:
        hits = [n for n, l in enumerate(effect) if old in l]
        assert hits and (old.startswith('    ') is False or len(hits) == 1), (old, hits)
        effect = [l.replace(old, new) for l in effect]
    assert sum(l.startswith("  sprite('vrtmef254_") for l in effect) == 7, effect
    start, end = e.span('tmef254')
    e.insert(end + 1, [''] + effect, f"{EFFECT} : EffUchiOtoshi d'Hazama (effet du j.214B de CPEX) avec les images et les auras de Terumi")
    t.log += ['scr_tmea.bin : ' + x for x in e.log]

    return texte.to_binary('\n'.join(t.lines), sizes, names, kinds), texte.to_binary('\n'.join(e.lines), sizes, names, kinds), t.log
