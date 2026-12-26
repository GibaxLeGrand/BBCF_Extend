"""Tsubaki pour la version « Extend » (Google Docs de l'utilisateur), appelé par extend.py.

Même méthode que extend_ragna.py : texte de texte.py, chaque changement vérifie d'abord le texte d'origine.

Le script du jeu a un enregistrement sans fin : `registerMove('UltimateShot')` n'a pas de `endRegisterMove`, donc
texte.py décale de deux espaces tout ce qui suit. L'indentation ne compte pas pour texte.py (le binaire refait est le
même) : on la remet droite pour que Text retrouve les states.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notes  # noqa: E402,F401
import texte  # noqa: E402
from extend_ragna import Text  # noqa: E402

# Untech en l'air (le doc : « more untech time », sans chiffre) : +4, mes chiffres.
UNTECH = (('NmlAtkAIR5B', 'j.B', 17, 21), ('NmlAtkAIR5C', 'j.C', 22, 26), ('NmlAtkAir5C_2', 'j.CC', 22, 26))

# 5D / 2D : la charge commence 2 frames plus tôt (6 -> 4, 4 -> 2 en Overdrive) et la recovery prend 2 frames de plus
# (8 -> 10) : même durée minimale, comme le doc le demande. Mes chiffres.
CHARGE = (('NmlAtk5D', 'tb203'), ('NmlAtk2D', 'tb233'))

# 22C et 22CD (C+D ensemble) : le 22B et le 22D de CPEX. Le jeu a encore leurs states (Furimawashi, ses rekkas et ses
# versions D), dans leur version CPEX déjà adaptée à CF (`CurrentStateCheck('UltimateMode')`), mais ne les enregistre
# plus. Enregistrés après les 22B / 22D de CF (MidAssault) : le jeu enregistre son 623C après son 236C, et son
# Exceed Accel (A+B+C+D) en dernier, donc le dernier enregistré doit passer devant à entrée égale (**[déduit]**) ;
# 22C+D passe alors devant 22C et 22D.
REGISTER = """  registerMove('Furimawashi', 2)
    addMoveCondition(8192)
    moveInput(186)
    moveInput(22)
    OpponentAttackPriority(1)
    DamageStunPriority(1)
    SkillEstimateRange(0, 450000, -200000, 200000, 1000, 1)
  endRegisterMove()
  registerMove('Furimawashi_Hasei', 2)
    addMoveCondition(8192)
    moveInput(186)
    moveInput(22)
    isFollowupMove(1)
    SkillEstimateRange(-150000, 350000, -200000, 450000, 1000, 1)
  endRegisterMove()
  registerMove('FurimawashiEx', 2)
    moveConditionCheckSubroutine('IsStockReady')
    addMoveCondition(8192)
    moveInput(186)
    moveInput(22)
    moveInput(31)
    OpponentAttackPriority(1)
    DamageStunPriority(1)
    SkillEstimateRange(0, 450000, -200000, 300000, 1000, 1)
  endRegisterMove()
  registerMove('FurimawashiEx_Hasei', 2)
    moveConditionCheckSubroutine('IsStockReady')
    addMoveCondition(8192)
    moveInput(186)
    moveInput(22)
    moveInput(31)
    isFollowupMove(1)
    SkillEstimateRange(0, 350000, -200000, 450000, 1000, 1)
  endRegisterMove()""".split('\n')

# Rekkas : partout où CF ouvre le rekka du 22B (MidAssault_Hasei) ou du 22D (MidAssaultEx_Hasei), c'est-à-dire après
# 236X et après 214B (seul ou en rekka), le 22C et le 22CD en rekka sont ouverts de la même façon (même instruction :
# au hit, au contact, à vide, tampon). La ligne neuve passe avant celle de CF : dans les suites de
# BufferedOrPressedGoto, 22C+D est essayé avant 22D (**[déduit]** : le premier qui réussit part).
REKKA = {'MidAssault_Hasei': 'Furimawashi_Hasei', 'MidAssaultEx_Hasei': 'FurimawashiEx_Hasei'}
REKKA_FROM = ('LandTackleA', 'LandTackleB', 'LandTackleC', 'LandTackleEx', 'SwordFuriage', 'SwordFuriage_Hasei',
              'SwordFuriageEx', 'SwordFuriageEx_Hasei')


def straighten(text):
    lines = text.split('\n')
    k = lines.index("    registerMove('UltimateShot_OD', 1542)")
    return lines[:k] + [line[2:] if line.startswith('  ') else line for line in lines[k:]]


def tsubaki(data, sizes_path):
    sizes = texte.sizes_of(sizes_path)
    names, kinds = texte.table(sizes)
    t = Text('')
    t.lines = straighten(texte.to_text(data, sizes, names, kinds))

    for st, move, old, new in UNTECH:
        t.replace(st, f'    untechDuration({old})', f'    untechDuration({new})', f'{st} ({move}) : untechDuration {old} -> {new}')

    for st, p in CHARGE:
        for n in ('00', '01'):
            t.replace(st, f"  sprite('{p}_{n}', 3)", f"  sprite('{p}_{n}', 2)", f'{st} : {p}_{n} 3 -> 2 (charge plus tôt)',
                      inside_upon0=False)
        # setSpriteTimeIf(durée, 2, 57) : durée du sprite en Overdrive (variable 57 = 110). 2 -> 1 sur les deux.
        a, b = t.span(st)
        hits = [i for i in range(a, b) if t.lines[i] == '  setSpriteTimeIf(2, 2, 57)']
        assert len(hits) == 2, (st, hits)
        for i in hits:
            t.lines[i] = '  setSpriteTimeIf(1, 2, 57)'
        t.log.append(f'{st} : en Overdrive, {p}_00 et {p}_01 2 -> 1 (setSpriteTimeIf)')
        for n in ('07', '08'):
            t.replace(st, f"  sprite('{p}_{n}', 4)", f"  sprite('{p}_{n}', 5)", f'{st} : recovery +1, {p}_{n} 4 -> 5',
                      inside_upon0=False)

    # 22C tenu : le 22B de CPEX attaque quand on relâche B (upon 24) ; le 22C attaque quand on relâche C (upon 25 : 23 à
    # 26 = relâcher A à D, vu sur les coups tenus de tous les persos). Les versions D restent sur D (upon 26).
    for st in ('Furimawashi', 'Furimawashi_Hasei'):
        t.replace(st, '    upon(24)', '    upon(25)', f'{st} : charge tenue sur C (upon 24 -> 25)', inside_upon0=False)
        t.replace(st, '  clearUpon(24)', '  clearUpon(25)', f'{st} : clearUpon 24 -> 25', inside_upon0=False)

    i = [n for n, line in enumerate(t.lines) if line == "  registerMove('UltimateLock_C', 1542)"]
    assert len(i) == 1, i
    t.insert(i[0], REGISTER, 'MatchInit : 22C Furimawashi (+ rekka) et 22CD FurimawashiEx (+ rekka), le 22B / 22D de CPEX')

    for st in REKKA_FROM:
        a, b = t.span(st)
        hits = [i for i in range(a, b) for old in REKKA if f"('{old}')" in t.lines[i]]
        for i in reversed(hits):
            old = next(o for o in REKKA if f"('{o}')" in t.lines[i])
            t.lines.insert(i, t.lines[i].replace(f"('{old}')", f"('{REKKA[old]}')"))
        assert hits, st
        t.log.append(f'{st} : rekka en 22C / 22CD là où il y a celui du 22B / 22D ({len(hits)} lignes)')

    # 5D / 2D après un spécial : charge plus rapide (variable 53, Func_CheckPreAction), comme après le 22B de CF.
    a = t.lines.index("startSubroutine('Func_CheckPreAction')")
    b = next(i for i in range(a, len(t.lines)) if t.lines[i] == 'endSubroutine()')
    new = []
    for st in ('Furimawashi', 'Furimawashi_Hasei'):
        new += [f"  checkPreviousStateName('{st}')", '  if(2, 0)', '    storeValue(2, 53, 0, 1)', '  endIf()']
    t.insert(b, new, 'Func_CheckPreAction : 5D / 2D après le 22C chargent plus vite, comme après le 22B')

    return texte.to_binary('\n'.join(t.lines), sizes, names, kinds), t.log
