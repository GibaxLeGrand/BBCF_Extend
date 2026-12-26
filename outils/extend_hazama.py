"""Hazama pour la version « Extend » (Google Docs de l'utilisateur), appelé par extend.py.

Même méthode que extend_ragna.py : texte de texte.py, chaque changement vérifie d'abord le texte d'origine. Hazama
change aussi son script d'objets (scr_hzea.bin) : deux clones pour le nouveau super aérien.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notes  # noqa: E402,F401
import texte  # noqa: E402
from extend_ragna import Text  # noqa: E402

# j.236236B, Wind Serpent Fang (le doc : « A new Aerial Super, that brings back his old j.214B animation from CPEX
# (along with everything). [...] does like Houtenji(n), stays in a pose, disappear with 2 after image left right, then
# reappears to do the slash down kick that does a HUGE groundbounce allowing for easy conversion »). Le j.214B de CPEX
# est `AirAssault` de Generations Mod (version 8) : sprites hz404_00 à _12, coup sur hz404_04 à _06, effets
# `EffAirAura` et `EffUchiOtoshi` ; le jeu a encore ses sprites, ses boîtes, ses effets et leurs images. Le début
# vient du 236236B (`UltimateAssault`, Jayoku Houtenjin) : pose de 30 frames au flash, Hazama s'efface
# (`setAlphaPercent(-10)`, alpha rendu à la fin du state par `upon(1)`), deux clones partent à gauche et à droite en
# s'effaçant, puis il réapparaît (`setAlphaPercent(150)`). Ici la pose est la première image du j.214B (hz404_00) et
# les clones, nouveaux (`EffAirUltimateBunshinA` / `B`), sont ceux du 236236B avec cette image. Hazama reste en l'air
# pendant la pose (gravité 0). Invincible du flash à sa réapparition, comme le 236236B jusqu'à sa ruée.
# Réaction : celle du coup de pied qui plaque au sol de Naoto (`airHitAction` / `groundHitAction` 17, poussé vers le
# bas comme le j.214B de CPEX), avec un ground bounce : 80, parmi les plus hauts du jeu (35 à 100), mon chiffre pour
# « HUGE ». Untech 60 et 60 après le rebond, pour avoir le temps de continuer. Atterrissage : celui du j.214B de CP2
# (15 frames). Dégâts, proration et Heat : ceux du 236236B (1950, 2100 en Overdrive). Mes chiffres (dégâts, élan,
# rebond, untech), à régler en jeu. Voix : `hz250`, celle du flash du 236236B (**[déduit]** : peut-être le nom du
# 236236B), puis `hz251`, la seconde voix du 236236B. Pas `hz204` (celle du j.214B de CPEX) : le jeu ignore une
# voix de priorité plus basse tant qu'une plus haute joue (`vbtldb_hz_0.pac` : hz250 et hz251 à 500, hz204 à 400 ;
# hz250 dure 134 frames), lu dans le code de `voiceLine` et confirmé en jeu par la voix à poil de Bang.
WSF_DAMAGE, WSF_DAMAGE_OD = 1950, 2100
WSF_HOLD = 30            # pose au flash, comme le 236236B
WSF_SPEED = 20000        # élan à la réapparition (le j.214B de CPEX : 10000 plus 30 % de l'élan du saut), mon chiffre
WSF_BOUNCE = 80
# Freinage (demandé le 26/12/2026 : « il va trop longtemps vers l'avant, fais-le ralentir bien plus tôt ») : dans le
# j.214B de CPEX, l'élan passe à 50 % à hz404_07 et le reste jusqu'au sol (15000 ici, longtemps puisque le super part
# de haut). Ici 30 % dès hz404_05 (2e frame du coup : 30000 -> 9000), puis 25 % à hz404_07 (2250 jusqu'au sol), pour
# retomber près de l'adversaire qui rebondit. Mes chiffres.
WSF_SLOW_HIT, WSF_SLOW_AFTER = 30, 25
# Libre après le retournement (demandé le 26/12/2026) : dans le j.214B de CPEX, Hazama retombe ensuite en boucle
# (hz020_07 / _08) jusqu'au sol et atterrit avec 15 frames de recovery. Ici, dès la fin du retournement (hz404_07 à
# _12), il passe dans la chute normale (`CmnActJumpDown`) et peut agir en l'air, comme Bang rhabillé après son
# j.632146D. S'il touche le sol avant, l'atterrissage reste celui du j.214B (label 1). Untech 60 -> 75 (« augmente le
# untech time du super », même jour, mon chiffre), au hit et après le rebond. (Un essai du même jour gardait la jambe
# tendue, hz404_05, jusqu'au sol : retiré à la demande de l'utilisateur, qui voulait dire « libre ».)
WSF_UNTECH = 75
# Gel du flash (`distortionSuperFlashSettings`, frames gelées après la frame d'appel) : jusqu'à la frame d'avant le
# coup, comme Jubei (gel 40, ruée à la frame 41). Le coup (hz404_04) vient après la pose, hz404_01 (1 + 1), hz404_02 (3)
# et hz404_03 (2). L'effet du coup (`EffUchiOtoshi`) suit le temps d'Hazama (`LinkObjectTimestop`) ; l'aura
# (`EffAirAura`) reçoit `ignoreSuperFreeze(1)`, comme les clones, pour ne pas rester figée.
WSF_FREEZE = WSF_HOLD + 1 + 1 + 3 + 2 - 1

_WSF = f"""startState('UltimateAirAssault')
  upon(0)
    airDistortion()
    attackLevel(5)
    damage({WSF_DAMAGE})
    hitstop(20)
    airHitAction(17)
    groundHitAction(17)
    hitAirPushbackX(8000)
    hitAirPushbackY(-60000)
    groundBounceCount(1)
    groundBounceHeight({WSF_BOUNCE})
    untechDuration({WSF_UNTECH})
    bounceUntech({WSF_UNTECH})
    proration1(50)
    starterRating(2)
    fatalCounter(1)
    punchHitEffect(1)
    AttackAttributes(1, 0, 0, 0, 0)
    if(2, 137)
      damageMultiplier(80)
    endIf()
    haltMomentum(1)
    clearUpon(2)
    gotoLabelUpon(2, 1)
    upon(1)
      setAlpha(255)
    endUpon()
  endUpon()
  sprite('hz404_00', 2)
  setGravity(0)
  setSpeedY(0)
  sprite('hz404_00', {WSF_HOLD})
  enableInvuln(1)
  smartVoiceLine('hz250')
  distortionSuperFlashSettings({WSF_FREEZE}, -1, 0)
  addHeat(-5000)
  createCommonObject('aura', 65535)
  createObject('EMB', -1)
  createObject('EffAirUltimateBunshinA', -1)
  createObject('EffAirUltimateBunshinB', -1)
  BlendMode_Normal()
  setAlphaPercent(-10)
  sprite('hz404_01', 1)
  setAlphaPercent(150)
  enableInvuln(0)
  setSpeedX({WSF_SPEED})
  setSpeedY(9000)
  setGravity(900)
  smartVoiceLine('hz251')
  createObject('EffAirAura', -1)
  runOnObject(1)
    addPosY(320000)
    ignoreSuperFreeze(1)
  endRunOnObject()
  createObject('EffUchiOtoshi', -1)
  sprite('hz404_01', 1)
  sprite('hz404_02', 3)
  addSpeedX(10000)
  commonSfx('004_swing_grap_1_0')
  charaSfx('hzse_06')
  sprite('hz404_03', 2)
  commonSfx('004_swing_grap_1_1')
  sprite('hz404_04', 1)
  sprite('hz404_05', 1)
  setGravity(2000)
  setSpeedXPercent({WSF_SLOW_HIT})
  sprite('hz404_06', 1)
  sprite('hz404_07', 3)
  recoveryState()
  setSpeedXPercent({WSF_SLOW_AFTER})
  sprite('hz404_08', 3)
  sprite('hz404_09', 3)
  sprite('hz404_10', 3)
  setGravity(1500)
  sprite('hz404_11', 3)
  sprite('hz404_12', 3)
  endSprite()
  jumpToState('CmnActJumpDown')
  label(1)
  sprite('hz024_00', 3)
  clearUpon(2)
  haltMomentum(1)
  landingEffect(100, 1, 1)
  sprite('hz024_01', 3)
  sprite('hz024_02', 3)
  sprite('hz024_03', 3)
  sprite('hz024_04', 3)
endState()"""
WSF = _WSF.split('\n')
WSF_OD = [l.replace("startState('UltimateAirAssault')", "startState('UltimateAirAssault_OD')")
          .replace(f'damage({WSF_DAMAGE})', f'damage({WSF_DAMAGE_OD})') for l in WSF]
assert sum(a != b for a, b in zip(WSF, WSF_OD)) == 2

# Enregistrés comme le 236236B (8192 au sol -> 8193 en l'air, comme le Sidewinder d'Azrael), après les supers du jeu.
REGISTER = """  registerMove('UltimateAirAssault', 1542)
    addMoveCondition(8193)
    addMoveCondition(8194)
    moveInput(178)
    moveInput(13)
    DamageStunPriority(1)
  endRegisterMove()
  registerMove('UltimateAirAssault_OD', 1542)
    addMoveCondition(8193)
    addMoveCondition(8194)
    moveInput(178)
    moveInput(13)
    addMoveCondition(12417)
    DamageStunPriority(1)
  endRegisterMove()""".split('\n')

# 236236B (Jayoku Houtenjin) : « Invincibility is back again from frame 1 to 5, both in normal and OD version ». Dans
# le jeu, la version OD est invincible dès la frame 1 jusqu'à la première frame active ; la version normale seulement
# du flash (frame 3) à hz430_03. Les frames gelées du flash ne comptent pas (40, après la frame 3) et Hazama anime
# pendant le gel : le coup (hz430_05, 3 frames) tombe sur la première frame après le gel, la frame 4. Invincible de
# la frame 1 à la frame 5 : de la première image à la fin de la deuxième frame active, dans les deux versions ;
# hz430_05 est coupé en 2 + 1 frames pour finir l'invincibilité sur sa troisième frame (le coup ne touche qu'une fois :
# pas de `enableHit`). **[déduit]** : décompte de effects.md, Dustloop pas lisible ici.


def hazama(data, ea, sizes_path):
    sizes = texte.sizes_of(sizes_path)
    names, kinds = texte.table(sizes)
    t = Text(texte.to_text(data, sizes, names, kinds))
    e = Text(texte.to_text(ea, sizes, names, kinds))

    # 236236B : invincible frames 1 à 5.
    i = t.find('UltimateAssault', "  sprite('hz430_00', 2)")
    t.insert(i + 1, ['  enableInvuln(1)'], 'UltimateAssault : invincible dès la frame 1 (comme UltimateAssault_OD)')
    i = t.find('UltimateAssault', '  enableInvuln(0)')
    del t.lines[i]
    t.log.append('UltimateAssault : enableInvuln(0) retiré de hz430_03')
    i = t.find('UltimateAssault_OD', '  enableInvuln(0)')
    assert t.lines[i - 1] == '  screenShake(10000, 10000)', t.lines[i - 1]
    del t.lines[i]
    t.log.append('UltimateAssault_OD : enableInvuln(0) retiré de la première frame active (hz430_05)')
    for st in ('UltimateAssault', 'UltimateAssault_OD'):
        i = t.find(st, "  sprite('hz430_05', 3)")
        t.lines[i] = "  sprite('hz430_05', 2)"
        j = t.find(st, "  sprite('hz430_06', 5)")
        t.insert(j, ["  sprite('hz430_05', 1)", '  enableInvuln(0)'],
                 f'{st} : hz430_05 3 -> 2 + 1, enableInvuln(0) sur la troisième frame active (invincible frames 1 à 5)')

    # j.236236B : nouveaux states après la version OD du 236236B, enregistrés après le dernier super du jeu.
    start, end = t.span('UltimateAssault_OD')
    t.insert(end + 1, WSF + WSF_OD, 'UltimateAirAssault et UltimateAirAssault_OD : nouveaux states (j.236236B, Wind Serpent Fang)')
    i = [k for k, l in enumerate(t.lines) if l == "  registerMove('UltimateThrow_OD', 1542)"]
    assert len(i) == 1, i
    j = next(k for k in range(i[0], len(t.lines)) if t.lines[k] == '  endRegisterMove()')
    t.insert(j + 1, REGISTER, "registerMove UltimateAirAssault et UltimateAirAssault_OD : 236236 + B en l'air, l'OD avec 12417")

    # Clones de la pose en l'air : ceux du 236236B avec la première image du j.214B, sans chute.
    for side in 'AB':
        start, end = e.span(f'EffUltimateAssaultBunshin{side}')
        body = e.lines[start:end + 1]
        assert body.count("  sprite('hz430_00', 20)") == 1, body
        body = [l.replace(f"startState('EffUltimateAssaultBunshin{side}')", f"startState('EffAirUltimateBunshin{side}')")
                .replace("  sprite('hz430_00', 20)", "  sprite('hz404_00', 20)\n  setGravity(0)\n  setSpeedY(0)") for l in body]
        body = '\n'.join(body).split('\n')
        e.insert(end + 1, body, f'EffAirUltimateBunshin{side} : clone de EffUltimateAssaultBunshin{side}, image hz404_00, gravité 0')

    return (texte.to_binary('\n'.join(t.lines), sizes, names, kinds),
            texte.to_binary('\n'.join(e.lines), sizes, names, kinds), t.log + e.log)
