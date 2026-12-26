"""Naoto pour la version « Extend » (Google Docs de l'utilisateur, section ajoutée le 26/12/2026), appelé par extend.py.

Même méthode que extend_ragna.py : texte de texte.py, chaque changement vérifie d'abord le texte d'origine. Le j.4C a
une hitbox devant en plus : boîtes copiées sous un autre nom dans char_nt_col.pac (BOXES, fait par extend.py avec
sprite_bis.copy_sprites).
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notes  # noqa: E402,F401
import texte  # noqa: E402
from extend_ragna import Text  # noqa: E402

# j.4C : le coup de pied du 6C touche au-dessus et derrière Naoto (hitboxes de nt212_07 et _08 de x -3 à 149, x négatif
# = devant). « Comme dans BBTAG, une petite hitbox devant » : la plus reculée de chaque sprite est remplacée par une
# boîte de 100 x 160 devant lui, à hauteur du buste (mes chiffres : à comparer à BBTAG, à régler dans « Edit boxes »).
FRONT = (-100, -280, 100, 160)
BOXES = [('nt212_07', 'nt212_07ex01', [(3, *FRONT)]), ('nt212_08', 'nt212_08ex01', [(1, *FRONT)])]
OD_BOUNCE_J2C = 30       # j.2C en Overdrive : ground bounce (mon chiffre)
SUPER_BOUNCE = 40        # j.632146B après un air dash : ground bounce (mon chiffre ; 214B de Ragna : 50)

AIR_4C = """startState('NmlAtkAIR4C')
  upon(0)
    airNormal()
    attackLevel(4)
    proration1(80)
    damage(800)
    untechDuration(30)
    hitstunDuration(25)
  endUpon()
  sprite('nt212_04', 3)
  sprite('nt212_05', 3)
  commonSfx('004_swing_grap_1_2')
  sprite('nt212_06', 3)
  sprite('nt212_07ex01', 2)
  sprite('nt212_08ex01', 2)
  sprite('nt212_09', 3)
  recoveryState()
  op2063()
  sprite('nt212_10', 3)
  sprite('nt212_11', 3)
  sprite('nt212_12', 3)
endState()"""

AIR_2C = f"""startState('NmlAtkAIR2C')
  upon(0)
    airNormal()
    attackLevel(4)
    proration1(80)
    damage(900)
    airHitAction(17)
    untechDuration(40)
    hitAirPushbackY(-40000)
    if(2, 110)
      groundBounceCount(1)
      groundBounceHeight({OD_BOUNCE_J2C})
    endIf()
  endUpon()
  sprite('nt406_00', 2)
  sprite('nt406_01', 2)
  sprite('nt406_02', 2)
  sprite('nt406_03', 2)
  commonSfx('004_swing_grap_1_2')
  sprite('nt406_04', 2)
  sprite('nt406_05', 3)
  sprite('nt406_06', 3)
  sprite('nt406_07', 3)
  recoveryState()
  op2063()
  sprite('nt406_08', 3)
  sprite('nt406_09', 3)
  sprite('nt406_10', 3)
endState()"""

AIR_DASH_VAR = 60        # variable libre (59 à 63 : par objet ; Naoto ne se sert pas de 60, ni ses effets)
AFTER_AIR_DASH = [
    f'    if(2, {AIR_DASH_VAR})',
    '      groundBounceCount(1)',
    f'      groundBounceHeight({SUPER_BOUNCE})',
    '    endIf()',
]


def naoto(data, sizes_path):
    sizes = texte.sizes_of(sizes_path)
    names, kinds = texte.table(sizes)
    t = Text(texte.to_text(data, sizes, names, kinds))

    # Nouveaux j.4C (coup de pied du 6C en l'air, sans le saut du 6C ; 6C : 800, niveau 4, untech 30, hitstun 25) et
    # j.2C (coup de pied qui met au sol d'Inferno Divider, `AntiAir2nd` : 1000 -> 900 comme le j.C, airHitAction 17,
    # untech 40, poussé vers le bas ; sans son `groundHitAction(17)` : au sol, réaction normale, pas de knockdown ;
    # sans ses vitesses : il suit le saut). Startup 9 (j.4C, au lieu de 20 depuis nt212_04 dans le 6C) et 10 (j.2C) :
    # mes chiffres. Après NmlAtkAIR5C.
    start, end = t.span('NmlAtkAIR5C')
    t.insert(end + 1, AIR_4C.split('\n') + AIR_2C.split('\n'),
             'NmlAtkAIR4C et NmlAtkAIR2C : nouveaux states (j.4C : coup de pied du 6C, hitbox devant en plus ; j.2C : '
             f'coup de pied d\'Inferno Divider, pas de knockdown au sol, ground bounce {OD_BOUNCE_J2C} en Overdrive)')
    # Enregistrés (sous-routine MatchInit) après le j.C, comme le j.4C et le j.2C d'Amane (codes 780 et 778 : 768 + direction - 1 + 9 en l'air).
    i = [k for k, l in enumerate(t.lines) if l == "  registerMove('NmlAtkAIR5C', 781)"]
    assert len(i) == 1, i
    i = i[0]
    j = next(k for k in range(i, len(t.lines)) if t.lines[k] == '  endRegisterMove()')
    t.insert(j + 1, ["  registerMove('NmlAtkAIR4C', 780)", '    SkillEstimateRange(-50000, 300000, -300000, 100000, 1000, 0)',
                     '  endRegisterMove()', "  registerMove('NmlAtkAIR2C', 778)",
                     '    SkillEstimateRange(-50000, 300000, -100000, 300000, 1000, 0)', '  endRegisterMove()'],
             'registerMove NmlAtkAIR4C (780) et NmlAtkAIR2C (778) après le j.C')
    # Chaînes : là où j.A et j.B s'annulent en j.C, aussi en j.4C et j.2C.
    for st in ('NmlAtkAIR5A', 'NmlAtkAIR5B'):
        i = t.find(st, "    addChainCancelOption('NmlAtkAIR5C')")
        t.insert(i + 1, ["    addChainCancelOption('NmlAtkAIR4C')", "    addChainCancelOption('NmlAtkAIR2C')"],
                 f'{st} : chaîne aussi en j.4C et j.2C')
    # Gatling j.C > j.4C et j.C > j.2C (demandé le 26/12/2026), à côté de son j.C > j.D.
    i = t.find('NmlAtkAIR5C', "    addChainCancelOption('NmlAtkAIR5D')")
    t.insert(i + 1, ["    addChainCancelOption('NmlAtkAIR4C')", "    addChainCancelOption('NmlAtkAIR2C')"],
             'NmlAtkAIR5C : gatling en j.4C et j.2C (en plus du j.D)')

    # j.632146B : si Naoto a fait un air dash (avant ou arrière) dans ce saut, même avec des coups entre (choix de
    # l'utilisateur le 26/12/2026), le coup qui plaque au sol fait un ground bounce. L'air dash met la variable 60 à 1 ;
    # elle revient à 0 dès qu'il est au sol : OnFrameStep (chaque frame) avec la variable 37 (au sol), comme le
    # OnFrameStep de Hakumen remet ses variables 65 et 66 à 0 à l'atterrissage.
    for st, first in (('CmnActAirFDash', 'nt035_00'), ('CmnActAirBDash', 'nt036_00')):
        i = t.find(st, f"  sprite('{first}', 3)")
        t.insert(i + 1, [f'  storeValue(2, {AIR_DASH_VAR}, 0, 1)'], f'{st} : variable {AIR_DASH_VAR} = 1 (air dash fait dans ce saut)')
    start = [k for k, l in enumerate(t.lines) if l == "startSubroutine('OnFrameStep')"]
    assert len(start) == 1, start
    end = next(k for k in range(start[0], len(t.lines)) if t.lines[k] == 'endSubroutine()')
    t.insert(end, ['  if(2, 37)', f'    storeValue(2, {AIR_DASH_VAR}, 0, 0)', '  endIf()'],
             f'OnFrameStep : variable {AIR_DASH_VAR} = 0 au sol (variable 37)')
    for st in ('UltimateAirAssault', 'UltimateAirAssaultOD'):
        a, b = t.upon0(st)
        t.insert(b, AFTER_AIR_DASH, f'{st} : ground bounce {SUPER_BOUNCE} si un air dash a eu lieu dans ce saut (variable {AIR_DASH_VAR})')

    return texte.to_binary('\n'.join(t.lines), sizes, names, kinds), t.log
