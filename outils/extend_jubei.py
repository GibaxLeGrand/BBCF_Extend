"""Jubei pour la version « Extend » (Google Docs de l'utilisateur), appelé par extend.py.

Même méthode que extend_ragna.py : texte de texte.py, chaque changement vérifie d'abord le texte d'origine.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notes  # noqa: E402,F401
import texte  # noqa: E402
from extend_ragna import Text  # noqa: E402


# 236236B, Super Parry (ajouté au doc le 26/12/2026) : « spends 50 meter right away, but holds his 6A pose. if it lands,
# freeze time, and does the rekka B followup (the upper rising) which sends fullscreen and wallbounce, also fatal.
# Function like Hakumen's Yukikaze, meaning it's fully invul once it starts and freeze the opponent. »
# Le Yukikaze d'Hakumen (`UltimateGrip` de scr_ha, 632146D) : garde (`enableInvuln(1)`, `invulnType(1)`,
# `SpecificInvincibility(1, 1, 1, 1, 0)` : hauts, mids, bas, projectiles, pas les chopes ; pas les imparables ; pare
# le Burst) des frames 1 à 27, `addHeat(-5000)` frame 1, 17 frames de recovery ; le coup paré gèle l'attaquant 48
# frames (`superArmorHitstop(4, 48)`) et `upon(42)` part dans `UltimateGrip2` : `sprite('keep', 20)` (il garde sa pose)
# avec un flash de 36 frames (le temps gelé), puis un coup imparable (`hitOverhead(4)`, `hitLow(4)`,
# `hitAirUnblockable(4)`), Fatal Counter. Ici la même garde, la pose du 6A (jb210_00 à _02, son effet `jbef210_atemi`
# et son bruit), et les mêmes durées. Après la parade : la pose gardée pendant le flash, Jubei apparaît devant
# l'adversaire avec le warp de son 236236D (`MoveTo(22)`, `addPosX`, `faceOpponent`, `jbeff_warp`), pour que l'upper
# touche même après la parade d'un coup de loin ou d'un projectile, puis l'upper du rekka B (`HexaEdge_Upper`,
# jb400_11 à jb401_14, sans ses suites de rekka) : coup à la 11e frame, 5 frames après la fin du flash et avant la fin
# des 48 frames de gel de l'attaquant. Réaction : lancé (10, celle de l'upper), poussé à l'autre bout de l'écran et
# wallbounce comme le 6A paré (`hitAirPushbackX(100000)`, `wallBounceCount(1)`), hauteur de l'upper (32000), untech 60
# (le Yukikaze et le 6A paré). Dégâts 3200, ceux du Yukikaze, sans sa proration de 30 % pour laisser la suite après le
# wallbounce. Voix : celle du 6A paré (jb110) au flash, celle de la ruée du 236236D (jb252) à l'upper. Mes choix :
# les dégâts, la distance du warp (200000 devant l'adversaire, en deçà de la portée de l'upper : 160000 d'élan et une
# hitbox jusqu'à 256 pixels devant), les voix. **[déduit]** : `addPosX` négatif après `MoveTo(22)` le place du côté
# d'où il vient (le 236236D OD met +300000 puis `faceOpponent`).
PARRY_WARP = 200000
# Brillance rouge et aura (demandées le 27/12/2026 : « fait le briller en rouge si possible ? genre même l'aura ») :
# au début de la garde et au début de la contre-attaque, la couleur rouge de l'Exceed Accel d'Azrael en Active Flow
# (`CharacterFlash`, comme le Sidewinder OD d'Extend) et l'aura du 632146A de Jubei (`UltimateChage`,
# `jb432_BodyAuraEff` : elle le suit, s'efface en 80 frames et part au changement de state), dans sa couleur.
# En quittant chaque state (`upon(1)`), la couleur est rendue : celle de son Overdrive s'il y est (slot 110,
# `CharacterFlash(16639, 20, 1)` comme `CmnActOverDriveBegin`), sinon aucune.
PARRY_RED, PARRY_COLOR_OFF, JB_OD_COLOR = -922799616, -16777216, 16639
# Proration (demandée le 27/12/2026 : « le P1/P2 du yukikaze de Jin ») : le Yukikaze de Jin (`UltimateAtemi` de
# scr_jn) ne règle que `proration2(100)`, son P1 reste celui du jeu par défaut ; ici pareil.
# Atterrissage de la contre-attaque 12 -> PARRY_LANDING frames (demandé le même jour : on pouvait continuer le combo
# sans jauge) : jb401_09, _10 et _11 à PARRY_LANDING / 3 chacune. Calcul : après le hitstop (20), Jubei retombe en
# 23 frames environ ; l'adversaire reste untech 60 frames ; avec 36, Jubei est libre à peu près quand l'adversaire
# peut tech, et il est à l'autre bout de l'écran. Mon chiffre, à voir en jeu (plus si on peut encore suivre).
PARRY_LANDING = 36
assert PARRY_LANDING % 3 == 0
PARRY = f"""startState('UltimateParry')
  upon(0)
    standDistortion()
    preventPreGuard(1)
    InertiaPercentage(30)
    upon(42)
      NoDamageAction(1)
      jumpToState('UltimateParryExe')
    endUpon()
    enableInvuln(1)
    invulnType(1)
    SpecificInvincibility(1, 1, 1, 1, 0)
    superArmorUnblockable(0)
    superArmorBurst(1)
    superArmorHitstop(4, 48)
    upon(1)
      if(2, 110)
        CharacterFlash({JB_OD_COLOR}, 20, 1)
      endIf()
      else()
        CharacterFlash({PARRY_COLOR_OFF}, 12, 1)
      endElse()
    endUpon()
  endUpon()
  sprite('jb210_00', 4)
  addHeat(-5000)
  CharacterFlash({PARRY_RED}, 12, 1)
  createObject('jb432_BodyAuraEff', 100)
  createObject('jbef210_atemi', 100)
  charaSfx('jbse_06')
  sprite('jb210_01', 4)
  sprite('jb210_02', 4)
  sprite('jb210_00', 5)
  sprite('jb210_01', 5)
  sprite('jb210_02', 5)
  sprite('jb210_00', 3)
  enableInvuln(0)
  sprite('jb210_01', 6)
  sprite('jb210_11', 4)
  sprite('jb210_11', 4)
endState()
startState('UltimateParryExe')
  upon(0)
    standDistortion()
    attackLevel(4)
    damage(3200)
    groundHitAction(10)
    airHitAction(10)
    hitAirPushbackX(100000)
    hitAirPushbackY(32000)
    wallBounceCount(1)
    untechDuration(60)
    hitstop(20)
    slashHitEffect(1)
    fatalCounter(1)
    hitOverhead(4)
    hitLow(4)
    hitAirUnblockable(4)
    IgnoreClash(1)
    proration2(100)
    enableInvuln(1)
    upon(11)
      screenShake(20000, 10000)
    endUpon()
    upon(1)
      if(2, 110)
        CharacterFlash({JB_OD_COLOR}, 20, 1)
      endIf()
      else()
        CharacterFlash({PARRY_COLOR_OFF}, 12, 1)
      endElse()
    endUpon()
  endUpon()
  sprite('keep', 30)
  CharacterFlash({PARRY_RED}, 12, 1)
  createObject('jb432_BodyAuraEff', 100)
  distortionSuperFlashSettings(36, -1, 0)
  createObject('EMB', -1)
  voiceLine('jb110')
  sprite('jb400_11', 3)
  createObject('jbeff_warp', -1)
  MoveTo(22)
  addPosX(-{PARRY_WARP})
  setPosY(0)
  faceOpponent()
  createObject('jbeff_warp', -1)
  setSpeedX(5000)
  sprite('jb401_00', 3)
  sprite('jb401_01', 3)
  setSpeedXPercent(200)
  sprite('jb401_02', 2)
  voiceLine('jb252')
  setSpeedXPercent(500)
  sprite('jb401_03', 4)
  createObject('jbef401_slash', 100)
  charaSfx('jbse_02')
  setSpeedXPercent(25)
  setSpeedY(20000)
  DefaultToObjectGravity()
  gotoLabelUpon(2, 9)
  sprite('jb401_04', 4)
  setSpeedXPercent(80)
  sprite('jb401_05', 4)
  setSpeedXPercent(50)
  sprite('jb401_06', 4)
  setSpeedXPercent(50)
  sprite('jb401_07', 3)
  sprite('jb401_08', 3)
  sprite('jb401_12', 3)
  sprite('jb401_13', 3)
  sprite('jb401_14', 3)
  sprite('jb020_04', 3)
  sprite('jb020_05', 3)
  sprite('jb020_06', 3)
  label(0)
  sprite('jb020_07', 4)
  sprite('jb020_08', 4)
  endSprite()
  gotoLabel(0)
  label(9)
  sprite('jb401_09', {PARRY_LANDING // 3})
  enableInvuln(0)
  landingEffect(100, 1, 0)
  haltMomentum(1)
  sprite('jb401_10', {PARRY_LANDING // 3})
  sprite('jb401_11', {PARRY_LANDING // 3})
endState()""".split('\n')
# Garde : frames 1 à 27 ; recovery 3 + 6 + 4 + 4 = 17 (le Yukikaze).
_d = [int(l.split(', ')[1].rstrip(')')) for l in PARRY[PARRY.index("  sprite('jb210_00', 4)"):PARRY.index("endState()")] if l.startswith('  sprite(')]
assert sum(_d[:6]) == 27 and sum(_d[6:]) == 17, _d
# Enregistré comme le 236236D (au sol, 50 de Heat), bouton B.
PARRY_REGISTER = """  registerMove('UltimateParry', 1542)
    addMoveCondition(8192)
    addMoveCondition(8194)
    moveInput(178)
    moveInput(13)
    DamageStunPriority(1)
    GuardStunPriority(1)
  endRegisterMove()""".split('\n')


def split_sprite(t, state, name, old, first, after, what):
    """Coupe le sprite `name` (durée `old`) du state en `first` puis `old - first` frames, et met les lignes `after` au
    début de la 2e partie (après les lignes qui suivaient le sprite d'origine)."""
    start, end = t.span(state)
    i = t.find(state, f"  sprite('{name}', {old})")
    t.lines[i] = f"  sprite('{name}', {first})"
    j = next(k for k in range(i + 1, end + 1) if t.lines[k].startswith('  sprite(') or t.lines[k] in ('endState()', '  endSprite()'))
    t.insert(j, [f"  sprite('{name}', {old - first})"] + after, what)


def jubei(data, sizes_path):
    sizes = texte.sizes_of(sizes_path)
    names, kinds = texte.table(sizes)
    t = Text(texte.to_text(data, sizes, names, kinds))

    # Santé : celle du jeu (11000). Le doc demandait 11500, puis « Reverted Health Change back to CF2.0 » (lu le
    # 26/12/2026).
    assert [l for l in t.lines if l.startswith('  health(')] == ['  health(11000)']

    # 6A : le guard point pare aussi les coups hauts. Dans le jeu, `suporArmorOverhead(0)` et `superArmorLow(0)` lui
    # font laisser passer les overheads et les lows : il ne pare que les mids (comme le 5D de Hakumen, qui met
    # `superArmorLow(0)` et ne pare pas les lows, et son 2D `suporArmorOverhead(0)`). Seule `suporArmorOverhead(0)`
    # est retirée : il pare les overheads et les mids, les lows passent toujours (réponse de l'auteur le 27/12/2026,
    # « hauts et moyens » ; du 26 au 27/12 il parait aussi les lows). Les coups imparables restent exclus
    # (`superArmorUnblockable(0)`).
    del t.lines[t.find('NmlAtk6A', '  suporArmorOverhead(0)')]
    t.log.append('NmlAtk6A : suporArmorOverhead(0) retiré (le guard point pare les overheads en plus des mids, pas les lows)')

    # 2A : startup 7 -> 6 (jb230_00 2 -> 1), comme le 2A de Ragna.
    # (le premier jb230_00 : le 2A en finit aussi par un jb230_00 de 2 frames).
    i = t.find('NmlAtk2A', "  sprite('jb230_00', 2)", last=t.find('NmlAtk2A', "  sprite('jb230_01', 2)"))
    t.lines[i] = "  sprite('jb230_00', 1)"
    t.log.append('NmlAtk2A : startup 7 -> 6, premier sprite jb230_00 2 -> 1')

    # j.236D / j.214D : invincible aux projectiles de la frame 4 à la frame 18. jb408_01 commence frame 4 ; jb408_04
    # (frames 17 à 20) coupé en 2 + 2 pour finir l'invincibilité après la frame 18.
    for st in ('AirMoveFront', 'AirMoveBack'):
        i = t.find(st, "  sprite('jb408_01', 3)", last=t.find(st, "  sprite('jb408_02', 3)"))
        t.insert(i + 1, ['  enableInvuln(1)', '  SpecificInvincibility(0, 0, 0, 1, 0)'], f'{st} : invincible aux projectiles dès jb408_01 (frame 4)')
        split_sprite(t, st, 'jb408_04', 4, 2, ['  enableInvuln(0)'], f'{st} : jb408_04 coupé en 2 + 2, fin de l\'invincibilité après la frame 18')

    # 236236D : invincible à tout de la frame 1 à la frame 24. Dans le jeu, rien avant le flash (frame 12), puis
    # `enableInvuln(1)` au flash et `SpecificInvincibility(0, 0, 0, 1, 0)` (projectiles seulement) à jb431_07, juste
    # avant la ruée (jb431_09, 12 frames, la hitbox), jusqu'à `enableInvuln(0)` à jb431_23. Extend : invincible à tout
    # dès la frame 1 (jb431_00) et la ligne « projectiles seulement » retirée, donc invincible à tout jusqu'à la fin de
    # la ruée. 11 frames avant le flash, le flash, puis les 12 de la ruée : 24, si la pose pendant le flash (jb431_04 à
    # _08) ne compte pas, comme dans les frame data. **[déduit]** : à mesurer en jeu. Pareil pour la version OD.
    for st in ('UltimateAssault', 'UltimateAssault_OD'):
        i = t.find(st, "  sprite('jb431_00', 5)")
        t.insert(i + 1, ['  enableInvuln(1)', '  SpecificInvincibility(1, 1, 1, 1, 1)'], f'{st} : invincible à tout dès la frame 1')
        del t.lines[t.find(st, '  SpecificInvincibility(0, 0, 0, 1, 0)')]
        t.log.append(f'{st} : SpecificInvincibility(0, 0, 0, 1, 0) retiré à jb431_07 (invincible à tout jusqu\'à la fin de la ruée)')

    # 236236B (Super Parry) : deux states après les 236236D, enregistré après les supers du jeu (j.236236D OD).
    assert not any(l.startswith("startState('UltimateParry") for l in t.lines)
    start, end = t.span('UltimateAssault_OD')
    t.insert(end + 1, PARRY, 'UltimateParry et UltimateParryExe : nouveau 236236B (Super Parry, comme le Yukikaze d\'Hakumen)')
    i = [n for n, l in enumerate(t.lines) if l == "  registerMove('UltimateAirAssault_OD', 1542)"]
    assert len(i) == 1, i
    j = next(n for n in range(i[0], len(t.lines)) if t.lines[n] == '  endRegisterMove()')
    t.insert(j + 1, PARRY_REGISTER, 'registerMove UltimateParry : 236236 + B au sol, 50 de Heat')

    return texte.to_binary('\n'.join(t.lines), sizes, names, kinds), t.log
