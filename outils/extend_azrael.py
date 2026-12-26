"""Azrael pour la version « Extend » (Google Docs de l'utilisateur), appelé par extend.py.

Même méthode que extend_ragna.py : texte de texte.py, chaque changement vérifie d'abord le texte d'origine. Le 623B de
CF1 est le state `DunkCF1` du script d'Azrael de Generations Mod, lu dans son archive à chaque construction.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notes  # noqa: E402,F401
import texte  # noqa: E402
from extend_ragna import Text, generations_state  # noqa: E402

# Normaux au sol annulables en dash avant ou arrière au contact, en Overdrive.
OD_DASH = ('NmlAtk5A', 'NmlAtk5B', 'Atk5B_2nd', 'NmlAtk5C', 'NmlAtk5D', 'NmlAtk2A', 'NmlAtk2B', 'NmlAtk2C', 'NmlAtk3C',
           'NmlAtk2D', 'NmlAtk6A', 'NmlAtk6B', 'NmlAtk6C', 'NmlAtk6D', 'NmlAtk3D')

# Napalm Death (j.214B) : la plongée du Panzer Strike (623B, `Dunk`) depuis l'air, avec le ground bounce de CF2 (le
# `Dunk` d'Extend est celui de CF1, sans rebond). Réglages du coup, sprites az409_14 / _15 et atterrissage : ceux du
# `Dunk` du jeu à partir de la plongée. Démarrage : la partie en l'air du `Dunk` (az409_07 à _13, 18 frames : _08 et
# _09 ont une frame de plus que dans le `Dunk`, demandé ; avant vers l'avant possible), avec un élan vers le haut à la
# place de celui de l'uppercut (RISE, 30000 demandé). Ground bounce de CF2 (35), plus grand en Overdrive
# (OD_BOUNCE). Le rebond selon la hauteur a été retiré (demandé). Mes chiffres, à régler en jeu.
# Voix et son du Panzer Strike (demandés le 26/12/2026) : `az213` au début (le `Dunk` la dit à az409_04, au début de
# l'uppercut) et `charaSfx('azse_07')` à l'atterrissage. Le `Dunk` dit aussi `az219` à la plongée, mais cette voix
# n'existe dans aucune banque d'Azrael (`vbtl_az_0` / `_1`) : muette dans le jeu, retirée ici.
RISE, OD_BOUNCE = 30000, 50

NAPALM_DEATH = f"""startState('NapalmDeath')
  upon(0)
    airSpecial()
    attackLevel(4)
    damage(1000)
    proration1(80)
    untechDuration(60)
    hitstop(14)
    enemyHitstopAddition(0, 0, 0)
    groundHitAction(11)
    airHitAction(11)
    hitAirPushbackX(3000)
    hitAirPushbackY(-80000)
    hitPushbackX(12000)
    hitGravity(0)
    groundBounceCount(1)
    groundBounceHeight(35)
    if(2, 110)
      groundBounceHeight({OD_BOUNCE})
    endIf()
    hitAirUnblockable(2)
    AttackAttributes(1, 0, 0, 0, 0)
    upon(12)
      screenShake(2000, 12000)
    endUpon()
    clearUpon(2)
    upon(2)
      uponGotoLabel(9)
    endUpon()
    callSubroutine('BoostCancel')
    if(2, 137)
      damageMultiplier(80)
    endIf()
  endUpon()
  sprite('az409_07', 2)
  voiceLine('az213')
  haltMomentum(1)
  setSpeedX(4000)
  setSpeedY({RISE})
  setGravity(2000)
  upon(3)
    checkInput(121)
    if(2, 0)
      addSpeedX(200)
    endIf()
  endUpon()
  sprite('az409_08', 3)
  sprite('az409_09', 3)
  sprite('az409_10', 3)
  sprite('az409_11', 3)
  sprite('az409_12', 2)
  sprite('az409_13', 2)
  sprite('az409_14', 3)
  clearUpon(3)
  createObject('azef_409_fall', 0)
  setSpeedX(10000)
  setSpeedY(-38000)
  setGravity(3000)
  enableHit()
  sprite('az409_15', 3)
  label(2)
  sprite('az409_14', 3)
  sprite('az409_15', 3)
  endSprite()
  gotoLabel(2)
  label(9)
  sprite('az409_16', 4)
  charaSfx('azse_07')
  deactivateObjectByName('azef_409_fall')
  createObject('azef_409_rock', -1)
  haltMomentum(1)
  screenShake(10000, 20000)
  damage(1000)
  hitAirPushbackY(40000)
  resetHitGravity()
  groundBounceCount(-1)
  hitstop(2)
  enemyHitstopAddition(12, 12, 17)
  directionCheck(1000000, 0, -1, -1)
  if(2, 137)
    damageMultiplier(80)
  endIf()
  sprite('az409_17', 4)
  sprite('az409_18', 4)
  sprite('az409_19', 4)
  sprite('az409_17', 4)
  sprite('az409_18', 4)
  sprite('az409_19', 4)
  sprite('az409_20', 3)
  sprite('az409_21', 3)
endState()""".split('\n')


# Sentinel Dump en l'air (j.214C) : la première version de Napalm Death, gardée à la demande de l'utilisateur. La chute
# du 214C (`Shinkyaku`, az406_05 à _09) depuis l'air, puis l'atterrissage du 214C : c'est l'objet `az406_dummy` posé à
# l'atterrissage qui touche (les sprites de la chute n'ont pas de hitbox). L'adversaire monte plus ou moins selon la
# hauteur de départ (variable 23 gardée dans la variable 67, comme `Oiuchi`) : sous SD_LOW, `hitAirPushbackY`
# SD_BOUNCE_LOW sur l'objet ; au-dessus de SD_HIGH, SD_BOUNCE_HIGH ; entre les deux, celui du jeu. Pas de changement
# sous boost (variable 4). Recovery à l'atterrissage : 22 frames (10 dans le 214C), demandé. Mes chiffres,
# à régler en jeu. Voix `az206` et son `azse_07` aux mêmes images que le 214C (demandés le 26/12/2026).
SD_LOW, SD_HIGH = 100000, 200000
SD_BOUNCE_LOW, SD_BOUNCE_HIGH = 16000, 30000

SENTINEL_DUMP_AIR = f"""startState('Air_Shinkyaku')
  upon(0)
    airSpecial()
    attackLevel(3)
    damage(600)
    clearUpon(2)
    gotoLabelUpon(2, 9)
  endUpon()
  sprite('az406_05', 5)
  haltMomentum(1)
  setSpeedX(3000)
  setSpeedY(6000)
  setGravity(1200)
  sprite('az406_06', 2)
  voiceLine('az206')
  storeValue(2, 67, 2, 23)
  setSpeedY(0)
  setGravity(2800)
  GravityPercent(200)
  sprite('az406_07', 2)
  sprite('az406_08', 2)
  sprite('az406_09', 32767)
  GravityPercent(400)
  endSprite()
  label(9)
  sprite('az406_10', 2)
  charaSfx('azse_07')
  haltMomentum(1)
  setCrouch(1)
  createObject('az406_dummy', -1)
  ifNot(2, 4)
    modifyVar2(11, 2, 67, 0, {SD_LOW})
    if(2, 0)
      runOnObject(1)
        hitAirPushbackY({SD_BOUNCE_LOW})
      endRunOnObject()
    endIf()
    modifyVar2(10, 2, 67, 0, {SD_HIGH})
    if(2, 0)
      runOnObject(1)
        hitAirPushbackY({SD_BOUNCE_HIGH})
      endRunOnObject()
    endIf()
  endIfNot()
  createObject('rocktest', -1)
  sprite('az406_11', 2)
  sprite('az406_12', 4)
  sprite('az406_13', 6)
  sprite('az406_14', 8)
endState()""".split('\n')


# Sidewinder (j.236236D, Distortion Drive) : le coup de poing aérien de l'Exceed Accel (`BurstDDAdd`, az440_11 à _21),
# qui fait wallbounce. Dans l'Exceed Accel, Azrael apparaît de l'autre côté de l'adversaire et frappe derrière lui
# (la hitbox d'az440_17 est derrière, l'effet `BrustDD_SlashEff3` se retourne lui-même) : ici `flipSprite()` au début le
# retourne pour que le coup parte vers l'adversaire, `faceOpponent()` le remet en tombant. Flash, Heat (-5000) et objet
# `EMB` comme le 236236D au sol (`SuperPunch`). Invincible jusqu'à la frame d'avant le coup. Atterrissage : celui de
# l'Exceed Accel. Version Overdrive (`Sidewinder_OD`, demandée) : plus de dégâts, dans le même rapport que le 236236D au
# sol (`SuperPunch` 3000 et minimum 35 %, `SuperPunch_OD` 3700 et minimum 40 %). Mes chiffres (dégâts, wallbounce).
#
# Réglages du 26/12/2026, à la demande de l'utilisateur :
# - attente après le flash (« une bonne seconde avant de lancer le coup de poing ») : az440_13, la pose du flash,
#   6 -> 51, le coup part 60 frames après le flash au lieu de 15 (le 236236D au sol charge environ 2 s) ;
# - plus d'élan (« fais pas avancer Azrael ») : l'élan de 40000 partait avant l'adversaire, qui ne réagissait qu'au coup.
#   L'effet du coup revient donc où l'Exceed Accel le crée, à az440_14 (5 frames avant le coup), avec son son ; les deux
#   sons du coup de l'Exceed Accel à az440_17. Le flottement après le coup ne change pas (validé tel quel) ;
# - le cri de l'Exceed Accel en Active Flow (`az282`, « motto da » d'après l'utilisateur, **[déduit]** : l'Exceed Accel
#   normal dit `az281`) au flash, dans les deux versions ;
# - en Overdrive, la brillance rouge de l'Exceed Accel en Active Flow : `CharacterFlash(-922799616, 12, 1)` et l'aura
#   `440Aura` au flash, effet du coup `BrustDD_SlashEff3Ex` (plus grand), l'aura arrêtée (`TriggerUponForState(32)`) et
#   la couleur rendue (`CharacterFlash(-16777216, 12, 1)`) pendant le flottement, aux mêmes moments que lui.
SW_DAMAGE, SW_DAMAGE_OD = 2400, 2950
SW_HOLD = 51
# Gel du flash : `distortionSuperFlashSettings` gèle l'adversaire (et les objets créés pendant le gel) autant de frames
# que son premier argument, juste après la frame d'appel (effects.md du skill). 122, repris du 236236D au sol où il
# couvre la charge, gelait l'adversaire 62 frames après le coup (l'utilisateur, 26/12/2026 : l'adversaire ne part
# qu'après, l'effet s'arrête, « un freeze gênant »). Jubei s'arrête une frame avant son coup (40, ruée à la frame 41).
# Ici : jusqu'à la frame d'avant l'effet (az440_12 3 frames, puis az440_13), pour qu'il ne soit pas gelé ; l'adversaire
# repart 6 frames avant le coup, en même temps que l'effet.
SW_FREEZE = 3 + SW_HOLD - 1
SW_VOICE = 'az282'
# Au hit, l'adversaire ne peut plus tech jusqu'au sol, aussi après le wallbounce (demandé le 26/12/2026 : « longer
# hitstun » et « untechable state ») : untech 60 -> 999 et bounceUntech 40 -> 999, comme les coups « untechables »
# du jeu (999 à 9999, des Astral Heats). En Overdrive, en plus, hard knockdown forcé à l'atterrissage :
# `hardKnockdownDuration(1)`, 24 frames (effects.md du skill), comme le coup de poing de l'Exceed Accel.
SW_UNTECH = 999
# En Overdrive, l'écran tremble pendant le super flash (demandé le 26/12/2026) : comme l'Exceed Accel en Active Flow,
# `screenShake(1000, 5000)` et `commonSfx('019_quake_1')` au flash, puis la pose (az440_13) coupée en images de
# 3 frames, chacune avec `screenShake(1000, 5000)` ; même durée totale (SW_HOLD).
assert SW_HOLD % 3 == 0
SW_SHAKE = [x for _ in range(SW_HOLD // 3) for x in ("@OD  sprite('az440_13', 3)", '@OD  screenShake(1000, 5000)')]
# Atterrissage 20 -> 6 frames (demandé le 26/12/2026 : « tu cut son landing lag à 5-6 frames pour qu'il puisse
# followup », au choix avec un adversaire plus longtemps en l'air) : az024_00, _02 et _04, 2 frames chacune, au lieu
# des 5 images de 4 frames de l'Exceed Accel.

_SIDEWINDER = f"""startState('Sidewinder')
  upon(0)
    airDistortion()
    attackLevel(5)
    damage({SW_DAMAGE})
    proration1(70)
    hitstop(20)
    airHitAction(12)
    groundHitAction(12)
    hitAirPushbackX(60000)
    hitAirPushbackY(15000)
    wallBounceSpeed(30)
    untechDuration({SW_UNTECH})
    bounceUntech({SW_UNTECH})
@OD    hardKnockdownDuration(1)
    setMinimumDamagePercent(35)
    starterRating(2)
    if(2, 137)
      damageMultiplier(80)
    endIf()
    enableInvuln(1)
    haltMomentum(1)
    clearUpon(2)
    gotoLabelUpon(2, 9)
  endUpon()
  sprite('az440_11', 3)
  flipSprite()
  setGravity(0)
  setSpeedY(0)
  Afterimage(1)
  sprite('az440_12', 3)
  distortionSuperFlashSettings({SW_FREEZE}, -1, 0)
  addHeat(-5000)
  createObject('EMB', 0)
  voiceLine('{SW_VOICE}')
@OD  CharacterFlash(-922799616, 12, 1)
@OD  createObject('440Aura', -1)
@OD  screenShake(1000, 5000)
@OD  commonSfx('019_quake_1')
@NO  sprite('az440_13', {SW_HOLD})
@SHAKE
  sprite('az440_14', 2)
  createObject('@EFFECT', -1)
  commonSfx('016_explode_2')
  sprite('az440_15', 2)
  sprite('az440_16', 2)
  enableInvuln(0)
  sprite('az440_17', 3)
  commonSfx('025_cleanhit_grap')
  commonSfx('025_cleanhit_grap')
  sprite('az440_18', 3)
  haltMomentum(1)
@OD  TriggerUponForState('440Aura', 32)
  sprite('az440_19', 3)
  sprite('az440_18', 3)
  sprite('az440_19', 3)
@OD  CharacterFlash(-16777216, 12, 1)
  sprite('az440_20', 3)
  sprite('az440_21', 3)
  Afterimage(0)
  sprite('az020_04', 4)
  faceOpponent()
  setSpeedY(0)
  setGravity(1500)
  sprite('az020_05', 4)
  sprite('az020_06', 4)
  label(1)
  sprite('az020_07', 3)
  sprite('az020_08', 3)
  endSprite()
  gotoLabel(1)
  label(9)
  sprite('az024_00', 2)
  clearUpon(2)
  landingEffect(100, 1, 0)
  haltMomentum(1)
  sprite('az024_02', 2)
  sprite('az024_04', 2)
endState()""".split('\n')

_SIDEWINDER = [x for l in _SIDEWINDER for x in (SW_SHAKE if l == '@SHAKE' else [l])]
SIDEWINDER = [l.replace('@NO', '').replace('@EFFECT', 'BrustDD_SlashEff3') for l in _SIDEWINDER if not l.startswith('@OD')]
SIDEWINDER_OD = [l.replace('@OD', '').replace('@EFFECT', 'BrustDD_SlashEff3Ex')
                 .replace("startState('Sidewinder')", "startState('Sidewinder_OD')")
                 .replace(f'damage({SW_DAMAGE})', f'damage({SW_DAMAGE_OD})')
                 .replace('setMinimumDamagePercent(35)', 'setMinimumDamagePercent(40)') for l in _SIDEWINDER if not l.startswith('@NO')]
assert len(SIDEWINDER_OD) - len(SIDEWINDER) == 5 + 2 + len(SW_SHAKE) - 1
assert sum(int(l.split(', ')[1][:-1]) for l in SIDEWINDER_OD if l.startswith("  sprite('az440_13'")) == SW_HOLD


def azrael(data, sizes_path, generations):
    sizes = texte.sizes_of(sizes_path)
    names, kinds = texte.table(sizes)
    t = Text(texte.to_text(data, sizes, names, kinds))

    # 6A : invincible tête et corps (le jeu : corps seulement), même fenêtre (az210_02 au 3e az210_05).
    t.replace('NmlAtk6A', '  SpecificInvincibility(0, 1, 0, 0, 0)', '  SpecificInvincibility(1, 1, 0, 0, 0)',
              'NmlAtk6A : SpecificInvincibility corps -> tête et corps', inside_upon0=False)

    # j.2C : hard knockdown au hit en l'air (24 frames), avant les subroutines comme les autres réglages du coup.
    t.replace('NmlAtkAIR2C', '    hitAirPushbackY(-58000)', ['    hitAirPushbackY(-58000)', '    hardKnockdownDuration(1)'],
              'NmlAtkAIR2C : hardKnockdownDuration 1')
    # j.2C sans special cancel, toujours annulable en super (l'utilisateur, 26/12/2026) : enableSpecialCancel(0), comme son 2C
    # et son 6C dans le jeu ; ses seuls supers en l'air (Sidewinder et sa version OD) ajoutés en addChainCancelOption pour
    # que le super cancel reste sûr. Ses annulations de weakpoint (HomingCancel, BoostCancel) ne changent pas.
    t.replace('NmlAtkAIR2C', '    hardKnockdownDuration(1)', ['    hardKnockdownDuration(1)', '    enableSpecialCancel(0)',
              "    addChainCancelOption('Sidewinder')", "    addChainCancelOption('Sidewinder_OD')"],
              'NmlAtkAIR2C : enableSpecialCancel 0, super cancel en Sidewinder / Sidewinder_OD')

    # j.C (demandé le 26/12/2026) : startup 12 -> 10 (coup sur az252_04 ; az252_01 et _02 3 -> 2 frames, az252_03 et
    # son bruit gardés juste avant le coup) ; untech 30 -> 34 (36 d'abord, mon chiffre ; puis 40, 45 (mon chiffre sur
    # « augmente le hitstun en l'air »), 50, 44 et 34 pour essayer, demandés le 26/12/2026) ; hauteur au hit en l'air plus basse (demandée le même
    # jour) : hitAirPushbackY 36000 -> 30000 (32000 d'abord, mon chiffre ; 30000 demandé le même jour).
    for old, new in (("  sprite('az252_01', 3)", "  sprite('az252_01', 2)"), ("  sprite('az252_02', 3)", "  sprite('az252_02', 2)")):
        t.replace('NmlAtkAIR5C', old, new, f'NmlAtkAIR5C : {old.strip()} -> {new.strip()} (startup 12 -> 10)', inside_upon0=False)
    t.replace('NmlAtkAIR5C', '    untechDuration(30)', '    untechDuration(34)', 'NmlAtkAIR5C : untechDuration 30 -> 34')
    t.replace('NmlAtkAIR5C', '    hitAirPushbackY(36000)', '    hitAirPushbackY(30000)', 'NmlAtkAIR5C : hitAirPushbackY 36000 -> 30000')
    # Recovery 15 -> 14 (le 26/12/2026 : 14, 13, 15 puis 14 pour essayer, demandés) : après le coup (az252_04 et _05),
    # az252_06 à _10 durent 3 frames ; la dernière passe à 2.
    t.replace('NmlAtkAIR5C', "  sprite('az252_10', 3)", "  sprite('az252_10', 2)", "NmlAtkAIR5C : sprite('az252_10', 3) -> 2 (recovery 15 -> 14)", inside_upon0=False)

    # 214B : version CF1 (branche var 11 = 8 de Generations) : P1 80 au lieu de 70, pas de haltMomentum au début du
    # guard point.
    t.replace('ShotAtemi', '    proration1(70)', '    proration1(80)', 'ShotAtemi : proration1 70 -> 80 (CF1)')
    i = t.find('ShotAtemi', '  invulnType(1)')
    assert t.lines[i + 1] == '  haltMomentum(1)', t.lines[i + 1]
    del t.lines[i + 1]
    t.log.append('ShotAtemi : haltMomentum retiré après le guard point (CF1)')

    # 623B : version CF1, le state DunkCF1 de Generations à la place de Dunk.
    start, end = t.span('Dunk')
    body = generations_state(generations, 'DunkCF1', 'Dunk', sizes, names, kinds, tag='az')
    t.lines[start:end + 1] = body
    t.log.append(f'Dunk : remplacé par DunkCF1 de Generations Mod ({len(body)} lignes)')

    # Commandes (choisies par l'utilisateur le 25/12/2026) : j.214C = Sentinel Dump en l'air (chute du 214C), j.214B =
    # Napalm Death. Les deux states vont après Shinkyaku (214C), enregistrés comme lui mais en l'air (8193) ; Napalm
    # Death sur B (moveInput 13 = B pressé, 22 = C pressé).
    t.insert(t.span('Shinkyaku')[1] + 1, [''] + SENTINEL_DUMP_AIR + [''] + NAPALM_DEATH,
             "Air_Shinkyaku et NapalmDeath : nouveaux states (Sentinel Dump en l'air ; plongée du 623B, ground bounce de CF2, "
             "plus grand en Overdrive)")
    i = t.lines.index("  registerMove('Shinkyaku', 2)")
    j = next(k for k in range(i, len(t.lines)) if t.lines[k] == '  endRegisterMove()')
    reg = t.lines[i:j + 1]
    assert reg.count('    addMoveCondition(8192)') == 1 and reg.count('    moveInput(22)') == 1
    air = [l.replace('addMoveCondition(8192)', 'addMoveCondition(8193)') for l in reg]
    sd = [l.replace("'Shinkyaku'", "'Air_Shinkyaku'") for l in air]
    nd = [l.replace("'Shinkyaku'", "'NapalmDeath'").replace('moveInput(22)', 'moveInput(13)') for l in air]
    t.insert(j + 1, sd + nd, "registerMove Air_Shinkyaku (214 + C en l'air) et NapalmDeath (214 + B en l'air), comme Shinkyaku")

    # Nouveau j.236236D : Sidewinder et sa version OD, après SuperPunch_OD, enregistré comme le 236236D au sol (SuperPunch) mais en l'air.
    t.insert(t.span('SuperPunch_OD')[1] + 1, [''] + SIDEWINDER + [''] + SIDEWINDER_OD,
             "Sidewinder et Sidewinder_OD : nouveaux states, j.236236D (coup de poing aérien de l'Exceed Accel, wallbounce ; "
             f"OD : {SW_DAMAGE_OD} et minimum 40 % au lieu de {SW_DAMAGE} et 35 %)")
    i = t.lines.index("  registerMove('SuperPunch_OD', 1542)")
    j = next(k for k in range(i, len(t.lines)) if t.lines[k] == '  endRegisterMove()')
    t.insert(j + 1, ["  registerMove('Sidewinder', 1542)", '    addMoveCondition(8193)', '    addMoveCondition(8194)',
                     '    moveInput(178)', '    moveInput(31)', '  endRegisterMove()',
                     "  registerMove('Sidewinder_OD', 1542)", '    addMoveCondition(8193)', '    addMoveCondition(8194)',
                     '    moveInput(178)', '    moveInput(31)', '    addMoveCondition(12417)', '  endRegisterMove()'],
             "registerMove Sidewinder et Sidewinder_OD : 236236 + D en l'air, conditions du 236236D au sol avec 8193 (en l'air) "
             "au lieu de 8192 ; l'OD avec 12417 comme SuperPunch_OD")

    # Overdrive : backdash annulable en saut (variable 110 = Overdrive actif).
    a, b = t.upon0('CmnActBDash')
    t.insert(b, ['    if(2, 110)', '      enableJump(1)', '    endIf()'], 'CmnActBDash : en Overdrive, enableJump 1')

    # Overdrive : normaux au sol annulables en dash avant ou arrière au contact. Un upon(10) déjà là reçoit les lignes.
    lines = ['if(2, 110)', '  enableFDash(1)', '  enableBDash(1)', 'endIf()']
    for st in OD_DASH:
        start, end = t.span(st)
        own = [i for i in range(start, end) if t.lines[i].strip() == 'upon(10)']
        for i in reversed(own):
            pad = t.lines[i][:len(t.lines[i]) - len(t.lines[i].lstrip())] + '  '
            t.insert(i + 1, [pad + l for l in lines], f'{st} : upon(10) existant, en Overdrive dash avant et arrière')
        if not own:
            a, b = t.upon0(st)
            t.insert(b, ['    upon(10)'] + ['      ' + l for l in lines] + ['    endUpon()'],
                     f'{st} : upon(10), en Overdrive dash avant et arrière au contact')

    return texte.to_binary('\n'.join(t.lines), sizes, names, kinds), t.log
