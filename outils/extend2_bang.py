"""Texte bbscript de Bang pour Extend2, à partir de celui d'Extend.

    python -I extend2_bang.py <scr_bn.bbs d'Extend> <sortie.bbs>

Ajoute le j.632146D (UltimateMeteor et UltimateMeteor_OD, avec leurs registerMove juste avant celui de l'Astral)
et le sprite à part du Counter Assault (bn201_04ex01, fait par sprite_bis.py dans char_bn_col.pac).

Le super reprend le j.632146B de Naoto (UltimateAirAssault et sa version OD) : mêmes vitesses, même invincibilité,
même frame data, 5+(40)+7, et le même coup unique qui plaque l'adversaire au sol en glissade. Bang fait son saut
arrière et son salto pendant le flash (sprites du saut arrière, bn022, aux durées des clones de l'Ashura), puis prend
l'élan de l'Ashura (bn433_11 à 14) et plonge (bn433_15 et 16, qui ont la hitbox). À l'atterrissage, touché ou non,
explosion au premier plan (partout si le plongeon a touché), rebond puis knockdown, puis recovery en l'air : le
salto à poil du D→D. Avec les 4 sceaux (variable 66, lue au départ dans la 52), Bang redevient libre pendant la
chute ; sans, il atterrit comme après un saut. OD, si l'explosion touche : 2e explosion qui lance haut, sans tech
jusqu'au sol. Les chiffres marqués « à régler » sont à moi.
"""
import sys
from pathlib import Path

OD = {  # normal, OD
    "flash_voice": ("bn256", "bn256"),
    "dive_speed": (5000, 6000),          # Naoto : 5000, OD 6000
    "first_damage": (900, 900),          # à régler ; le plongeon (Naoto : 1800 en un coup). 900 : raw ~1845, comme Naoto
    "boom_damage": (1800, 2000),         # à régler ; explosion après le plongeon touché. OD : +11 %, comme l'Ashura
    "boom_damage_whiff": (1000, 1000),   # à régler ; explosion seule (plongeon raté), 1000 comme celle du D→D
    "boom2_damage": (0, 800),            # à régler ; OD : 2e explosion, qui lance haut
    "min_damage": (35, 30),              # minimum de dégâts de tout le super, en % (demandé ; Naoto : 40 et 30 en OD)
}


def registration(name, od):
    lines = [
        f"  registerMove: s32'{name}', 1542",
        "    addMoveCondition: 8193",
        "    addMoveCondition: 8194",
        "    moveInput: (INPUT_5_TAP_4_TAP_6)",
        "    moveInput: (INPUT_PRESS_D)",
    ]
    if od:
        lines.append("    addMoveCondition: 12417")
    lines += [
        "    Unknown15014: 4000",
        "    Unknown15013: 1",
        "    Unknown15012: 1",
        "    Unknown14015: 350000, 800000, -600000, -300000, 250, 0",
        "  endRegisterMove: ",
    ]
    return lines


# Commun aux deux versions : départ, flash, salto, plongeon, entraînement ; la fin (TAIL) vient à {tail}.
# Frames : 1-4 saut arrière, flash à la 5 ; salto 5-45 (durées des clones de l'Ashura) ; élan 46-51 (Naoto : vitesse
# 5000 puis x3) ; plongeon actif à la 52, comme Naoto : 5+(40)+7. Dash sur clou (SpecialDashOnlyKugi, comme le
# D→D et les normaux) possible dès le début du plongeon et jusqu'à la fin du state, chute de la recovery comprise.
HEAD = """startState: s32'{name}'
  upon: (IMMEDIATE)
  airDistortion: 
  attackLevel: 5
{attack_type}  damage: {first_damage}
  if: Mem(137)
    damageMultiplier: 80
  endIf: 
  setMinimumDamagePercent: {min_damage}
  proration1: 100
  proration2: 100
  starterRating: 2
  hitstop: 20
  untechDuration: 80
  groundHitAction: 1
  hitAirPushbackX: 80000
  hitAirPushbackY: -160000
  groundSlideUntech: 20
  Unknown11056: 0
  storeValue: Mem(52), Mem(66)
  enableInvuln: 1
  haltMomentum: 1
  clearUpon: (LANDING)
  gotoLabelUpon: 2, 9
  upon: (HIT)
  Unknown22019: 1, 1, 1, 1, 1
  enableCollision: 0
  storeValue: Mem(51), Val(1)
  endUpon: 
  upon: (BEFORE_EXIT)
  Unknown3029: 0
  Unknown23015: 0
  setVisibility: 0
  Unknown2019: 0
  Unknown3031: 
  setAlpha: 255
  setAlphaPercent: 0
  enableCollision: 1
  addSpeedXPercent: 0
  endUpon: 
  endUpon: 
  sprite: s32'bn022_00', 2
  sprite: s32'bn022_01', 2
  sprite: s32'bn022_02', 5
  voiceLine: s16'{flash_voice}'
  distortionSuperFlashSettings: 40, -1, 0
  addHeat: -5000
  createCommonObject: s32'aura', 65535
  createObject: s32'EMB_BN', -1
  Unknown3029: 1
  afterimageColorMode: 1
  afterimageSpawnInterval: 2
  afterimageCount: 6
  afterimagePrimaryColor: 200, 255, 255, 255
  afterimageSecondaryColor: 0, 255, 255, 255
  afterimagePrimarySize: 1000
  afterimageSecondarySize: 1000
  setSpeedX: -18000
  setSpeedY: 30000
  commonSfx: s32'019_cloth_a'
  sprite: s32'bn022_03', 5
  setSpeedXPercent: 50
  setSpeedYPercent: 50
  sprite: s32'bn022_04', 5
  setSpeedXPercent: 50
  setSpeedYPercent: 50
  sprite: s32'bn022_05', 5
  sprite: s32'bn022_06', 5
  setSpeedXPercent: 50
  setSpeedYPercent: 50
  sprite: s32'bn433_11', 5
  setSpeedXPercent: 0
  setSpeedYPercent: 0
  sprite: s32'bn433_12', 5
  commonSfx: s32'019_cloth_b'
  sprite: s32'bn433_13', 6
  sprite: s32'bn433_14', 3
  setSpeedX: {dive_speed}
  setSpeedY: -{dive_speed}
  callSubroutine: s32'SpecialDashOnlyKugi'
  sprite: s32'bn433_14', 3
  setSpeedXPercent: 300
  setSpeedYPercent: 300
  sprite: s32'bn433_15', 2
  Unknown22019: 0, 0, 0, 1, 0
  setSpeedXPercent: 300
  setSpeedYPercent: 300
  addSpeedXPercent: 2000
  setGravity: 2000
  sprite: s32'bn433_16', 2
  label: 0
  sprite: s32'bn433_15', 2
  sprite: s32'bn433_16', 2
  endSprite: 
  gotoLabel: 0
{tail}"""

# À l'atterrissage, touché ou non : explosion tout de suite, au premier plan (particule de l'explosion du DD au
# calque 6, plus celle du D→D, bnef_411_bomber). Bang disparaît dedans (setVisibility). Plongeon touché : l'explosion
# touche partout. Plongeon raté : elle ne touche que dans la hitbox de bn402_09 (le lanceur de SPThrow2, invisible
# ici), et fait moins mal. Petit rebond puis knockdown ; avec les 4 sceaux, rebond haut (45000, 60).
# Prorations sur l'explosion seulement (P1 70 %, P2 75 %) : le plongeon (P1 et P2 à 100 %) ne réduit pas l'explosion.
TAIL = """  label: 9
  sprite: s32'bn402_09', 2
  clearUpon: (LANDING)
  haltMomentum: 1
  enableCollision: 1
  addSpeedXPercent: 0
  setVisibility: 1
  Unknown3029: 0
  clearUpon: (HIT)
  upon: (HIT)
  storeValue: Mem(54), Val(1)
  endUpon: 
  enableHit: 
  hitAnywhereOnScreen: 0
  damage: {boom_damage_whiff}
  if: Mem(51)
    hitAnywhereOnScreen: 1
    damage: {boom_damage}
  endIf: 
  moveOpponentToPositionOnHit: 0, 0, 0
  proration1: 70
  proration2: 75
  hitstop: 12
  airHitAction: 9
  groundHitAction: 9
  hitAirPushbackX: 10000
  hitAirPushbackY: 20000
  groundBounceCount: 1
  groundBounceHeight: 30
  untechDuration: 120
  hardKnockdownDuration: 0
  if: Mem(52)
    hitAirPushbackY: 45000
    groundBounceHeight: 60
    untechDuration: 80
  endIf: 
{kill}  setParticleZIndex: 6
  createParticle2: s32'bnef_DD_1_bomber', -1
  createObject: s32'bnef_411_bomber', -1
  commonSfx: s32'016_explode_2'
  commonSfx: s32'015_blaze_2'
  screenShake: 0, 64000
  endSprite: 
  disableHitForState: 
{od_branch}  label: 31
  gotoLabelUpon: 2, 22
  sprite: s32'bn411_00', 3
  Unknown22000: 
  Unknown22002: 
  setVisibility: 0
  createObject: s32'bnef_411_cloth', 103
  Unknown23015: 10
  setSpeedX: -3000
  setSpeedY: 25000
  setGravity: 1000
  addPosY: 150000
  sprite: s32'bn411_01', 3
  sprite: s32'bn411_02', 3
  voiceLine: s16'bn304'
  sprite: s32'bn411_03', 3
  sprite: s32'bn411_04', 3
  sprite: s32'bn411_05', 3
  sprite: s32'bn411_06', 3
  sprite: s32'bn411_07', 3
  sprite: s32'bn411_08', 3
  Unknown23015: 0
  enableInvuln: 0
  Unknown22019: 0, 0, 0, 0, 0
  sprite: s32'bn411_09', 3
  sprite: s32'bn112_11', 2
  endSprite: 
  if: Mem(52)
    jumpToState: s32'CmnActJumpDown'
  endIf: 
  label: 23
  sprite: s32'bn020_06', 4
  sprite: s32'bn020_07', 4
  endSprite: 
  gotoLabel: 23
  label: 22
  haltMomentum: 1
  Unknown23015: 0
  setVisibility: 0
  enableInvuln: 0
  Unknown22019: 0, 0, 0, 0, 0
  jumpToState: s32'CmnActJumpLanding'
"""
# Voix (demandé le 26/12/2026) : plus de voix au plongeon (bn257, après le flash) ; celle du D→D à poil (bn304) part
# 6 frames après le début du salto (bn411_02) au lieu de sa première image, juste après l'explosion : entendue en jeu
# (26/12/2026). Le jeu ignore une voix de priorité plus basse tant qu'une plus haute joue (code de `voiceLine`,
# priorités dans `vbtldb_bn_0.pac`) : bn256, au flash, est à 500 et dure 111 frames ; bn304 n'est qu'à 400.
# Recovery (ci-dessus, après l'explosion, dans tous les cas) : le salto à poil du D→D (WarpD, bn411), au premier plan
# (calque 10), invincible jusqu'à bn411_08 comme le D→D ; Bang laisse ses habits (bnef_411_cloth, sans l'objet du D→D
# qui frappe). Plus haut et plus lent que l'original (25000 au lieu de 20000, gravité 1000). Au début du salto, le saut
# en l'air et l'air dash sont rendus (`Unknown22000` / `Unknown22002`, ResetAirJumpCount / ResetAirDashCount,
# demandé le 26/12/2026 ; comme l'AirAssault2 d'Hakumen). Avec les 4 sceaux, Bang
# redevient libre dès qu'il est rhabillé (CmnActJumpDown, la chute normale) ; sans, il retombe et atterrit comme
# après un saut (CmnActJumpLanding). L'explosion fait rebondir l'adversaire au sol, puis knockdown (pas hard).

# OD, si l'explosion touche : 8 frames plus tard, 2e explosion qui lance haut, sans tech pendant 200 frames (jusqu'au
# sol), puis la même recovery. Si elle ne touche pas, la recovery tout de suite.
OD_BRANCH = """  gotoLabelIf: 30, Mem(54)
"""
OD_KICK = """  label: 30
  sprite: s32'keep', 8
  sprite: s32'bn402_09', 2
  enableHit: 
  hitAnywhereOnScreen: 1
  damage: {boom2_damage}
  hitstop: 12
  airHitAction: 9
  groundHitAction: 9
  hitAirPushbackX: 5000
  hitAirPushbackY: 85000
  untechDuration: 200
  hardKnockdownDuration: 3
  killType: (NORMAL)
  setParticleZIndex: 6
  createParticle2: s32'bnef_DD_1_bomber', -1
  createObject: s32'bnef_411_bomber', -1
  commonSfx: s32'016_explode_2'
  commonSfx: s32'015_blaze_2'
  screenShake: 0, 64000
  endSprite: 
  disableHitForState: 
  gotoLabel: 31
"""


def state(name, od):
    v = {k: pair[1 if od else 0] for k, pair in OD.items()}
    tail = TAIL.replace("{od_branch}", OD_BRANCH if od else "").replace(
        "{kill}", "  killType: (NOT_KILL)\n" if od else "  killType: (NORMAL)\n")
    if od:
        tail += OD_KICK
    tail += "endState: \n"
    v.update(name=name, attack_type="  attackType: 4\n" if od else "")
    v["tail"] = tail.format(**v)
    text = HEAD.format(**v)
    return text.rstrip("\n").split("\n") + [""]


# Lignes du changements.txt d'Extend pour ces ajouts (extend.py les reprend).
LOG = [
    "UltimateMeteor (nouveau, j.632146D, 50 Heat) : déroulé et frame data du j.632146B de Naoto (5+(40)+7,\n"
    "      invincible puis projectiles jusqu'au sol). Saut arrière et salto pendant le flash (bn022), élan court\n"
    "      (bn433_11 à 14), plongeon (bn433_15/16), after shadow blanche, voix bn256 au flash (celle de l'Ashura).\n"
    "      Un seul coup, comme Naoto : 900, sans proration, plaqué au sol en glissade. Prorations (P1 70 %, P2 75 %)\n"
    "      sur l'explosion. Minimum de dégâts 35 % (30 % en OD). À l'atterrissage, touché ou\n"
    "      non : explosion au premier plan (1800 partout si le plongeon a touché, sinon 1000 dans la hitbox de bn402_09),\n"
    "      petit rebond au sol puis knockdown (rebond haut avec les 4 sceaux, variable 66). Puis recovery en l'air : salto\n"
    "      à poil du D→D (bn411) au premier plan, plus haut, saut en l'air et air dash rendus ; avec les 4 sceaux,\n"
    "      libre dès qu'il est rhabillé ; sinon\n"
    "      atterrissage normal d'un saut. Dash sur clou (SpecialDashOnlyKugi) du début du plongeon à la fin",
    "UltimateMeteor_OD (nouveau, en Overdrive) : pareil, plongeon plus rapide (6000), explosion 2000. Si elle touche,\n"
    "      2e explosion 8 frames plus tard (800) qui lance haut, sans tech pendant 200 frames, puis la même recovery",
    "MatchInit : registerMove UltimateMeteor et UltimateMeteor_OD juste avant celui de l'Astral",
    "NmlAtkDeadAngle : sprite actif bn201_04ex01 (boîtes à part, même image que bn201_04)",
]


def add_super(text):
    """Le texte bbscript de Bang d'Extend (sans le super) avec le super et le sprite du Counter Assault."""
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    if any("s32'UltimateMeteor" in line for line in lines):
        raise SystemExit("le super est déjà dans ce texte : partir du texte d'Extend")

    def find(line, start=0):
        hits = [k for k in range(start, len(lines)) if lines[k] == line]
        if not hits:
            raise SystemExit(f"introuvable : {line!r}")
        return hits[0]

    # Counter Assault : seul le sprite actif change, et seulement dans ce state.
    begin = find("startState: s32'NmlAtkDeadAngle'")
    end = find("endState: ", begin)
    active = [k for k in range(begin, end) if lines[k] == "  sprite: s32'bn201_04', 3"]
    if len(active) != 1:
        raise SystemExit("Counter Assault : sprite actif introuvable")
    lines[active[0]] = "  sprite: s32'bn201_04ex01', 3"

    # États, avant UltimateSPThrow.
    at = find("startState: s32'UltimateSPThrow'")
    lines[at:at] = state("UltimateMeteor", False) + state("UltimateMeteor_OD", True)

    # Enregistrements, juste avant celui de l'Astral, comme les autres supers.
    at = find("  registerMove: s32'AstralHeat', 1543")
    lines[at:at] = registration("UltimateMeteor", False) + registration("UltimateMeteor_OD", True)
    return nl.join(lines)


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    if out.exists():
        raise SystemExit(f"{out} existe déjà")
    out.write_text(add_super(src.read_text(encoding="utf-8")), encoding="utf-8", newline="")
    print(f"{out} : UltimateMeteor, UltimateMeteor_OD, Counter Assault")


if __name__ == "__main__":
    main()
