"""Ragna pour la version « Extend » (Google Docs de l'utilisateur), appelé par extend.py.

Travaille sur le texte de texte.py (aller-retour exact sur le script de Ragna, que bbscript ne fait pas) : chaque
changement vérifie d'abord le texte d'origine et s'arrête s'il ne le trouve pas.

Le j.214A Belial Edge est le state `AirAssaultCPEX` du script de Ragna de Generations Mod (sa version CPEX du move),
lu dans l'archive de Generations à chaque construction : il n'est pas recopié dans ce dépôt.
"""
import os, re, struct, sys, zipfile, zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notes  # noqa: E402,F401
import texte  # noqa: E402
from scr_tool import read_pac  # noqa: E402

GENERATIONS_PAC = 'GenerationsModRelease/Char/char_{}_scr.pac'
BELIAL_BOUNCE = 40  # Belial Edge en Overdrive, hauteur du ground bounce (mon chiffre)

# Overdrive façon Strive : au contact (hit ou garde), spéciaux annulables en spécial, en dash et en air dash. Le doc dit
# « la suite, ou le move s'il n'en a pas » : les moves qui ont une suite n'y sont pas. AntiAir2nd non plus : ses suites
# (214D, 236C) ont les entrées d'autres spéciaux. Oiuchi touche par OiuchiExe, déjà annulable en spécial et en dash.
# Même mécanisme que le jeu : en Overdrive, le 5D de Ragna fait upon(10) -> addChainCancelOption('ShortDash') (son petit
# dash d'Overdrive, move de suite sur 66) et enableSpecialCancel(1). En l'air, ShortAirDash : un state neuf fait de la
# même façon (rg035, l'air dash de Ragna), parce que CmnActAirFDash n'est pas un move du script. Moves au sol : dash ;
# moves en l'air (ou qui y montent) : air dash.
OD_GROUND = ('Shot', 'Assault2nd', 'AirAssault2nd')
OD_AIR = ('AntiAir3rdTate', 'AntiAir3rdYoko', 'MidAssault2nd', 'JumpAssault', 'AirJumpAssault', 'BelialEdge')

# Air dash d'Overdrive : 3 frames de démarrage, 15 frames à 27000 sans gravité (Azrael 28000 x 14, Bang 30000 x 20 ;
# Ragna garde les valeurs par défaut du jeu, inconnues), 4 frames de recovery en l'air, puis chute libre
# (CmnActJumpDown). Consomme l'air dash. Atterrissage pendant le dash : l'atterrissage du saut.
SHORT_AIR_DASH = """startState('ShortAirDash')
  upon(0)
    airNormal()
    preventPreGuard(1)
    AddAirDashCount(-1)
    haltMomentum(1)
    clearUpon(2)
    gotoLabelUpon(2, 1)
  endUpon()
  sprite('rg035_00', 3)
  setGravity(0)
  sprite('rg035_01', 3)
  airDashEffect(1)
  setSpeedX(27000)
  setSpeedY(0)
  sprite('rg035_02', 3)
  sprite('rg035_01', 3)
  sprite('rg035_02', 3)
  sprite('rg035_01', 3)
  sprite('rg035_02', 4)
  setSpeedXPercent(60)
  setGravity(1700)
  sprite('rg020_05', 1)
  jumpToState('CmnActJumpDown')
  label(1)
  haltMomentum(1)
  sprite('rg024_00', 3)
  sprite('rg024_01', 3)
  sprite('rg024_02', 3)
endState()""".split('\n')


class Text:
    def __init__(self, text):
        self.lines, self.log = text.split('\n'), []

    def span(self, state):
        start = [i for i, l in enumerate(self.lines) if l == f"startState('{state}')"]
        assert len(start) == 1, (state, len(start))
        end = next(i for i in range(start[0], len(self.lines)) if self.lines[i] == 'endState()')
        return start[0], end

    def upon0(self, state):
        """(début, fin) de l'upon(0) du state : la ligne upon(0) et son endUpon()."""
        start, end = self.span(state)
        assert self.lines[start + 1] == '  upon(0)', (state, self.lines[start + 1])
        depth = 0
        for i in range(start + 1, end):
            t = self.lines[i].strip()
            depth += t.startswith('upon(')
            depth -= t == 'endUpon()'
            if depth == 0:
                return start + 1, i
        raise SystemExit(f'{state} : upon(0) sans fin')

    def find(self, state, line, first=None, last=None):
        start, end = self.span(state)
        first = start if first is None else first
        last = end if last is None else last
        hits = [i for i in range(first, last) if self.lines[i] == line]
        assert len(hits) == 1, (state, line, len(hits))
        return hits[0]

    def replace(self, state, old, new, what, inside_upon0=True):
        a, b = self.upon0(state) if inside_upon0 else self.span(state)
        i = self.find(state, old, a, b)
        self.lines[i:i + 1] = new if isinstance(new, list) else [new]
        self.log.append(what)

    def insert(self, at, new, what):
        self.lines[at:at] = new
        self.log.append(what)


def generations_state(path, state, name, sizes, names, kinds, tag='rg'):
    """Le state `state` du script du perso `tag` de Generations Mod, renommé `name`."""
    with zipfile.ZipFile(path) as z:
        pac = z.read(GENERATIONS_PAC.format(tag))
    if pac[:8] == b'DFASFPAC':  # compressé, comme load_pac de scr_tool
        plain, packed = struct.unpack_from('<2I', pac, 8)
        pac = zlib.decompress(pac[16:16 + packed])
        assert len(pac) == plain
    scr = next(c for n, _, c in read_pac(pac)[2] if n == f'scr_{tag}.bin')
    t = Text(texte.to_text(scr, sizes, names, kinds))
    start, end = t.span(state)
    body = t.lines[start:end + 1]
    assert not any(re.search(r'\(2, 11\b|, 2, 11, ', l) for l in body), f'{state} lit la version de Generations (variable 11)'
    body[0] = f"startState('{name}')"
    return body


def ragna(data, sizes_path, generations):
    sizes = texte.sizes_of(sizes_path)
    names, kinds = texte.table(sizes)
    t = Text(texte.to_text(data, sizes, names, kinds))

    # Santé de base 10000 -> 10500 (la ligne de MatchInit ; 13000 plus bas est un autre mode).
    i = [n for n, l in enumerate(t.lines) if l == '  health(10000)']
    assert len(i) == 1, i
    t.lines[i[0]] = '  health(10500)'
    t.log.append('MatchInit : health 10000 -> 10500')

    # 2A : 7 frames de startup -> 6 (la première image dure 3 au lieu de 4 ; le coup sort à rg230_02).
    i = t.find('NmlAtk2A', "  sprite('rg230_00', 4)")
    assert t.lines[i + 2] == "  sprite('rg230_01', 2)" and t.lines[i + 5] == "  sprite('rg230_02', 2)", t.lines[i:i + 6]
    t.lines[i] = "  sprite('rg230_00', 3)"
    t.log.append('NmlAtk2A : rg230_00 4 -> 3 images (startup 7 -> 6)')

    # 5B : jump cancel au hit et en garde.
    a, b = t.upon0('NmlAtk5B')
    t.insert(b, ['    enableJumpCancel(1)'], 'NmlAtk5B : enableJumpCancel 1 (hit et garde)')

    # 6D : lance au sol comme dans CPEX (groundHitAction 10 et untech 30 de son NmlAtk6DCPEX ; le reste ne change pas).
    t.replace('NmlAtk6D', '    groundHitAction(2)', '    groundHitAction(10)', 'NmlAtk6D : groundHitAction 2 -> 10 (lance)')
    t.replace('NmlAtk6D', '    untechDuration(25)', '    untechDuration(30)', 'NmlAtk6D : untechDuration 25 -> 30')

    # j.D (ajouté au doc le 26/12/2026) : startup 12 hors Overdrive, plus de hitstun, recovery 20 -> 16 (15 ensuite) dans un saut,
    # pour des boucles de j.D ; pas de baisse de dégâts quand il revient dans un combo.
    # Startup : rg253_00 à _03 (3 frames chacun), le coup sort frame 13. rg253_00 3 -> 2 : frame 12. En Overdrive,
    # `SpriteCall('', 2, 2, 58)` (variable 58 = 1 en OD, posée dans l'upon(0)) donne déjà 2 frames à rg253_00 et _01 :
    # l'OD ne change pas (**[déduit]** du sens de SpriteCall). Puis startup 11 à la demande de l'utilisateur le 26/12/2026 :
    # rg253_03 3 -> 2 (pas _00 : en OD, SpriteCall le remettrait à 2 et l'OD perdrait sa frame d'avance) ; l'OD passe à 10.
    t.replace('NmlAtkAIR5D', "  sprite('rg253_00', 3)", "  sprite('rg253_00', 2)", 'NmlAtkAIR5D : startup 13 -> 12 hors OD, rg253_00 3 -> 2',
              inside_upon0=False)
    t.replace('NmlAtkAIR5D', "  sprite('rg253_03', 3)", "  sprite('rg253_03', 2)", 'NmlAtkAIR5D : startup 12 -> 11 (OD 11 -> 10), rg253_03 3 -> 2',
              inside_upon0=False)
    # Recovery après le coup : rg253_05 à _12 = 2+2+2+3+3+3+3+2 = 20 ; _08 à _11 3 -> 2 : 16 ; puis 15 (_12 2 -> 1) et 14
    # (_11 3 -> 1 au lieu de 2) à la demande de l'utilisateur le 26/12/2026.
    for n in ('08', '09', '10'):
        t.replace('NmlAtkAIR5D', f"  sprite('rg253_{n}', 3)", f"  sprite('rg253_{n}', 2)", f'NmlAtkAIR5D : recovery -1, rg253_{n} 3 -> 2',
                  inside_upon0=False)
    t.replace('NmlAtkAIR5D', "  sprite('rg253_11', 3)", "  sprite('rg253_11', 1)", 'NmlAtkAIR5D : recovery -2, rg253_11 3 -> 1 (recovery 14)',
              inside_upon0=False)
    t.replace('NmlAtkAIR5D', "  sprite('rg253_12', 2)", "  sprite('rg253_12', 1)", 'NmlAtkAIR5D : recovery -1, rg253_12 2 -> 1 (recovery 15)',
              inside_upon0=False)
    # Hitstun : pas de chiffre dans le doc. Au sol, niveau 3 = 17 -> 20 (mon chiffre) ; en l'air, untech 22 -> 38
    # (chiffre de l'utilisateur le 26/12/2026, après 28 puis 33 ; 36 en OD, inchangé).
    t.replace('NmlAtkAIR5D', '    untechDuration(22)', ['    untechDuration(38)', '    hitstunDuration(20)'],
              'NmlAtkAIR5D : untechDuration 22 -> 38, hitstunDuration 20 (17 par défaut au niveau 3)')
    # Hauteur au hit en l'air un peu plus basse, pour lier j.D > j.D dans un saut normal (demandé le 26/12/2026) :
    # hitAirPushbackY 28000 -> 25000 (mon chiffre ; le counter hit garde 36000).
    t.replace('NmlAtkAIR5D', '    hitAirPushbackY(28000)', '    hitAirPushbackY(25000)', 'NmlAtkAIR5D : hitAirPushbackY 28000 -> 25000')
    # Baisse de dégâts du même coup répété : le j.D ne règle rien (valeur par défaut du jeu pour les normaux) ;
    # `SameMoveProration(-1)` la coupe, comme le jeu le fait pour les spéciaux (sous-routine Skill_kyoutuu de Hakumen).
    a, b = t.upon0('NmlAtkAIR5D')
    t.insert(b, ['    SameMoveProration(-1)'], 'NmlAtkAIR5D : SameMoveProration(-1) (pas de baisse de dégâts quand il revient dans un combo)')

    # 214B au sol : ground bounce comme dans CPEX (valeurs de la branche CPEX de MidAssault dans Generations).
    t.replace('MidAssault', '    hitAirPushbackX(10000)', ['    hitAirPushbackX(8000)', '    hitGravity(0)', '    groundBounceCount(1)'],
              'MidAssault : hitAirPushbackX 10000 -> 8000, hitGravity 0, groundBounceCount 1')
    t.replace('MidAssault', '    hitAirPushbackY(15000)', ['    hitAirPushbackY(-46000)', '    groundBounceHeight(50)'],
              'MidAssault : hitAirPushbackY 15000 -> -46000, groundBounceHeight 50')

    # j.214C : overhead.
    a, b = t.upon0('AirAssault')
    t.insert(b, ['    hitOverhead(2)'], 'AirAssault : hitOverhead 2')

    # (j.)623D : invincible comme (j.)623C (du début à rg402_10), et son P1 (60).
    for st in ('AntiAirD', 'Air_AntiAirD'):
        t.replace(st, '    proration2(82)', ['    proration1(60)', '    proration2(82)', '    enableInvuln(1)'],
                  f'{st} : proration1 60, enableInvuln 1 au début')
        i = t.find(st, "  HitCancel('AntiAir2nd')")
        assert t.lines[i + 1] == "  sprite('rg402_11', 2)"
        t.insert(i + 1, ['  enableInvuln(0)'], f'{st} : enableInvuln 0 à rg402_10, comme le 623C')

    # j.214A : Belial Edge de CPEX, nouveau state après AirAssault2nd, enregistré comme le j.214C avec A.
    body = generations_state(generations, 'AirAssaultCPEX', 'BelialEdge', sizes, names, kinds)
    t.insert(t.span('AirAssault2nd')[1] + 1, [''] + body, f'BelialEdge : AirAssaultCPEX de Generations Mod ({len(body)} lignes)')
    i = t.lines.index("  registerMove('AirAssault', 2)")
    j = next(k for k in range(i, len(t.lines)) if t.lines[k] == '  endRegisterMove()')
    reg = t.lines[i:j + 1]
    assert reg.count('    moveInput(22)') == 1
    reg = [l.replace("'AirAssault'", "'BelialEdge'").replace('moveInput(22)', 'moveInput(4)') for l in reg]
    t.insert(j + 1, reg, 'registerMove BelialEdge : comme AirAssault, 214 + A en l\'air')

    # Belial Edge en Overdrive : ground bounce où qu'il touche (demandé le 26/12/2026, « comme sur CPEX/Unlimited » ; le
    # Belial Edge de CPEX dans Generations, AirAssaultCPEX, n'en écrit pas : il est comme celui de CF). Même bloc que
    # l'Overdrive du 214D de Ragna (JumpAssault) : sous if(2, 110), groundHitAction(17) (au sol aussi, comme son
    # airHitAction) et groundBounceCount(1). Hauteur 40 : mon chiffre (JumpAssault 50, AirAssault 30). Dans la piqué
    # (l'adversaire est déjà poussé vers le bas, hitAirPushbackY -60000) et dans l'onde à l'atterrissage (rg411_08).
    od = ['    if(2, 110)', '      groundHitAction(17)', '      groundBounceCount(1)', f'      groundBounceHeight({BELIAL_BOUNCE})', '    endIf()']
    i = t.find('BelialEdge', '    hitGravity(0)')
    t.insert(i + 1, od, f'BelialEdge : en Overdrive, ground bounce {BELIAL_BOUNCE} (groundHitAction 17), piqué')
    i = t.find('BelialEdge', '  enemyHitstopAddition(0, 0, 5)')
    t.insert(i + 1, [line[2:] for line in od], f'BelialEdge : en Overdrive, ground bounce {BELIAL_BOUNCE} (groundHitAction 17), onde à l\'atterrissage')

    # Air dash d'Overdrive : nouveau state après ShortDash, enregistré comme lui (66, move de suite) mais en l'air.
    t.insert(t.span('ShortDash')[1] + 1, [''] + SHORT_AIR_DASH, 'ShortAirDash : nouveau state (air dash d\'Overdrive)')
    i = t.lines.index("  registerMove('ShortDash', 1)")
    assert t.lines[i:i + 5] == ["  registerMove('ShortDash', 1)", '    moveInput(218)', '    isFollowupMove(1)', '    op14029(1)', '  endRegisterMove()']
    t.insert(i + 5, ["  registerMove('ShortAirDash', 1)", '    addMoveCondition(8193)', '    moveInput(218)', '    isFollowupMove(1)',
                     '    op14029(1)', '  endRegisterMove()'], 'registerMove ShortAirDash : comme ShortDash, en l\'air')

    # Overdrive : au contact, si l'Overdrive est actif (variable 110), spécial, et dash au sol ou air dash en l'air. Un
    # upon(10) déjà là reçoit les lignes (un second le remplacerait).
    for st in OD_GROUND + OD_AIR:
        start, end = t.span(st)
        dash = 'ShortDash' if st in OD_GROUND else 'ShortAirDash'
        lines = ['if(2, 110)', '  enableSpecialCancel(1)']
        if f"      addChainCancelOption('{dash}')" not in t.lines[start:end]:
            lines.append(f"  addChainCancelOption('{dash}')")
        lines.append('endIf()')
        own = [i for i in range(start, end) if t.lines[i].strip() == 'upon(10)']
        for i in reversed(own):
            pad = t.lines[i][:len(t.lines[i]) - len(t.lines[i].lstrip())] + '  '
            t.insert(i + 1, [pad + l for l in lines], f'{st} : upon(10) existant, en Overdrive spécial et {dash}')
        if not own:
            a, b = t.upon0(st)
            t.insert(b, ['    upon(10)'] + ['      ' + l for l in lines] + ['    endUpon()'],
                     f'{st} : upon(10), en Overdrive spécial et {dash} au contact')

    out = texte.to_binary('\n'.join(t.lines), sizes, names, kinds)
    return out, t.log
