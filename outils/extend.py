"""Fabrique la version « Extend » (Google Docs de l'utilisateur) à partir des fichiers du jeu : Bang, Ragna, Azrael,
Jubei, Naoto et le système.

    python -I outils/extend.py <dossier BBCF> <opcode_sizes.txt du fork> <dossier de sortie> <zip de Generations Mod>
        <bbscript.exe>

Le zip de Generations Mod (generationsmodrelease_*.zip) donne le j.214A de Ragna, le 623B CF1 d'Azrael et le j.214B
d'Hazama de CPEX pour Terumi (voir extend_ragna.py, extend_azrael.py et extend_terumi.py) ; il est lu, rien n'y est exécuté. bbscript (super-continent, 1.5.8 testé) sert
au j.632146D de Bang, écrit au format de bbscript dans extend2_bang.py : le scr_bn.bin construit ici est décompilé, le
super ajouté, puis recompilé. Ce super et le Counter Assault plus bas (char_bn_col.pac) faisaient la version Extend2
jusqu'au 26/12/2026 ; une seule version Extend depuis, à la demande de l'utilisateur.

Le dossier de sortie reçoit Extend\\, à copier dans <BBCF>\\BBCF_IM\\ScriptVersions\\. Il contient des scripts du jeu
modifiés : il reste sur le poste, il ne va pas dans ce dépôt.

Chaque changement vérifie d'abord la valeur d'origine : si le jeu change, l'outil s'arrête au lieu d'écrire au hasard.
Une insertion décale les offsets d'index qui suivent ; le jeu ne lit pas d'autre offset absolu (voir le skill).
"""
import hashlib, os, re, struct, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notes  # noqa: E402,F401
from scr_tool import load_pac, read_pac  # noqa: E402
from extend_ragna import ragna  # noqa: E402
from extend_azrael import azrael  # noqa: E402
from extend_jubei import jubei  # noqa: E402
from extend2_bang import LOG as SUPER_LOG, add_super  # noqa: E402
from sprite_bis import copy_sprite, copy_sprites  # noqa: E402
from extend_naoto import BOXES as NAOTO_BOXES, naoto  # noqa: E402
from extend_tsubaki import tsubaki  # noqa: E402
from extend_hazama import hazama  # noqa: E402
from extend_terumi import terumi  # noqa: E402

# Persos jouables (les boss_* ne sont pas touchés).
TAGS = 'am ar az bl bn ca ce es ha hb hz iz jb jn kg kk lc ma mi mk mu no nt ny ph pt rc rg rl rm su tb tg tk tm vh'.split()
BARRIER_BLOCKSTUN = 27   # le Crush Trigger est 1 / 25 de recovery chez tous : 24 de blockstun = -1, 27 = +2
BURST_SCALE = 1.2        # hitbox de vrdmy_burst (BurstObj)
# Counter Assault de Bang : hitbox de bn201_04 descendue à 90 px du sol (228x119 -> 228x194), sous le nom bn201_04ex01.
COUNTER_ASSAULT_HITBOX = (0, -283, -284, 228, 194)


def sizes_of(path):
    sizes = {}
    for line in open(path, encoding='utf-8'):
        n = re.findall(r'\d+', line)
        if not line.startswith('#') and len(n) >= 2:
            sizes[int(n[0])] = int(n[1])
    return sizes


class Scr:
    def __init__(self, data, sizes, name):
        self.b, self.sizes, self.name, self.log = bytearray(data), sizes, name, []

    def ins(self, op, *args):
        out = struct.pack('<I', op)
        for a in args:
            out += a.encode('latin1').ljust(32, b'\0') if isinstance(a, str) else struct.pack('<i', a)
        assert len(out) == self.sizes[op], (op, len(out))
        return out

    def index(self):
        count = struct.unpack_from('<I', self.b)[0]
        base = 4 + count * 36
        return {self.b[4 + i * 36:36 + i * 36].split(b'\0')[0].decode('latin1'): base + struct.unpack_from('<I', self.b, 36 + i * 36)[0]
                for i in range(count)}

    def has(self, state):
        return state in self.index()

    def code(self, state):
        """[(offset, opcode)] du state, startState compris, jusqu'au prochain startState / startSubroutine."""
        at = self.index()[state]
        out = []
        while at < len(self.b):
            op = struct.unpack_from('<I', self.b, at)[0]
            if out and op in (0, 8):
                break
            out.append((at, op))
            at += self.sizes[op]
            if op == 1:
                break
        return out

    def arg(self, at, i):
        return struct.unpack_from('<i', self.b, at + 4 + 4 * i)[0]

    def text(self, at):
        return self.b[at + 4:at + 36].split(b'\0')[0].decode('latin1')

    def find(self, state, op, first=None, nth=0, after=0):
        hits = [at for at, o in self.code(state) if o == op and at > after and
                (first is None or (self.text(at) if isinstance(first, str) else self.arg(at, 0)) == first)]
        if len(hits) <= nth:
            raise SystemExit(f'{self.name} {state} : opcode {op} {first!r} n°{nth} introuvable')
        return hits[nth]

    def sprite(self, state, name, nth, old, new, what):
        at = self.find(state, 2, name, nth)
        assert struct.unpack_from('<i', self.b, at + 36)[0] == old, (state, name, nth)
        struct.pack_into('<i', self.b, at + 36, new)
        self.log.append(f'{state} : {what}, sprite {name} {old} -> {new}')
        return at

    def set(self, at, i, old, new, what):
        assert self.arg(at, i) == old, (what, self.arg(at, i))
        struct.pack_into('<i', self.b, at + 4 + 4 * i, new)
        self.log.append(what)

    def upon_end(self, state, event):
        """Le endUpon de l'upon[event] du state, en suivant les upon imbriqués."""
        at = self.find(state, 15, event)
        depth = 0
        for pos, op in self.code(state):
            if pos < at:
                continue
            depth += op == 15
            depth -= op == 16
            if op == 16 and depth == 0:
                return pos
        raise SystemExit(f'{self.name} {state} : upon[{event}] sans fin')

    def insert(self, at, data, what):
        count = struct.unpack_from('<I', self.b)[0]
        base = 4 + count * 36
        for i in range(count):
            pos = 36 + i * 36
            target = base + struct.unpack_from('<I', self.b, pos)[0]
            assert target != at, 'insertion au début d\'un state'
            if target > at:
                struct.pack_into('<I', self.b, pos, target - base + len(data))
        self.b[at:at] = data
        self.log.append(what)

    def after(self, at):
        return at + self.sizes[struct.unpack_from('<I', self.b, at)[0]]


def bang(s):
    # 5A : gatling vers 2A, au hit comme en garde (addChainCancelOption, comme les autres gatlings du 5A).
    s.insert(s.upon_end('NmlAtk5A', 0), s.ins(14069, 'NmlAtk2A'), "NmlAtk5A : addChainCancelOption('NmlAtk2A') dans upon[0]")
    # 2A : pas de 2A > 2A juste après un 5A (5A2A2A impossible, 2A2A et 5A2A possibles). Même test que le 6B d'Arakune.
    at = s.find('NmlAtk2A', 14069, 'NmlAtk2A')
    s.insert(s.after(at), s.ins(55), '')
    s.insert(at, s.ins(23145, 'NmlAtk5A') + s.ins(54, 2, 0),
             "NmlAtk2A : addChainCancelOption('NmlAtk2A') seulement si le state d'avant n'est pas NmlAtk5A")
    # 5B : 3 frames actives et -4 en garde (9 / 3 / 18).
    s.sprite('NmlAtk5B', 'bn201_04', 0, 2, 3, 'actif 2 -> 3')
    s.sprite('NmlAtk5B', 'bn201_04', 1, 2, 1, 'recovery -1')
    s.sprite('NmlAtk5B', 'bn201_05', 0, 4, 3, 'recovery -1')
    s.sprite('NmlAtk5B', 'bn201_06', 0, 4, 3, 'recovery -1')
    # 2B : en combo, le hitstun et l'untech du niveau d'au-dessus (+2 chacun), la garde ne change pas.
    s.insert(s.after(s.find('NmlAtk2B', 9002, 3)), s.ins(9154, 19), 'NmlAtk2B : hitstunDuration 19 (niveau 4, 17 avant)')
    s.set(s.find('NmlAtk2B', 9166, 20), 0, 20, 22, 'NmlAtk2B : untechDuration 20 -> 22')
    # 6C : 20 frames d'atterrissage au lieu de 27, dans tous les cas (en garde : -26 -> -19).
    for name, old, new in (('bn212_15', 3, 2), ('bn212_16', 3, 2), ('bn212_17', 4, 3), ('bn212_18', 3, 2),
                           ('bn212_19', 3, 2), ('bn212_20', 3, 2), ('bn212_21', 3, 2)):
        s.sprite('NmlAtk6C', name, 0, old, new, 'atterrissage -1')
    # 3C : P2 94 (défaut du niveau 5) -> 90.
    s.insert(s.after(s.find('NmlAtk3C', 9002, 5)), s.ins(9286, 90), 'NmlAtk3C : proration2 90 (94 par défaut avant)')
    # 5D : laissé comme dans le jeu (l'invincibilité tête 14 à 22 a été retirée à la demande, le 25/12/2026).
    # Overdrive (Fu-Rin-Ka-Zan) : comme dans CP/CPEX, le dash au sol s'annule en 5A 5B 5C 2A 2B 2C. Dash du FRKZ =
    # SpecialDash_6 sans clou (variable 9 à 0, sinon c'est le dash sur clou). Ajouté avec les cancels de la 2e moitié
    # du dash (après SPDASHCancel2 : normaux aériens et Shot), là où Generations Mod les met.
    at = s.after(s.find('SpecialDash_6', 10, 'SPDASHCancel2'))
    moves = ('NmlAtk5A', 'NmlAtk5B', 'NmlAtk5C', 'NmlAtk2A', 'NmlAtk2B', 'NmlAtk2C')
    s.insert(at, s.ins(54, 2, 9) + b''.join(s.ins(14068, m) for m in moves) + s.ins(55),
             'SpecialDash_6 : sans clou (FRKZ), addWhiffCancelOption 5A 5B 5C 2A 2B 2C après SPDASHCancel2')
    # En échange, bonus de dégâts du FRKZ réduit : variable 78 (multiplicateur de dégâts) 120 -> 110 pendant l'Overdrive
    # quand le 3e sceau (variable 61) est allumé. 110 : mon choix, le doc dit seulement « réduit ».
    # Les subroutines ne sont pas dans l'index : on cherche son startSubroutine (8) et on lit jusqu'à endSubroutine (9).
    at = s.b.find(s.ins(8, 'OnFrameStep'))
    assert at > 0 and s.b.find(s.ins(8, 'OnFrameStep'), at + 1) < 0
    hits = []
    while True:
        op = struct.unpack_from('<I', s.b, at)[0]
        if op == 41 and s.arg(at, 1) == 78 and s.arg(at, 3) == 120:
            hits.append(at)
        if op == 9:
            break
        at += s.sizes[op]
    assert len(hits) == 1, hits
    s.set(hits[0], 3, 120, 110, 'OnFrameStep : bonus de dégâts du FRKZ, variable 78 120 -> 110')
    # j.D : startup 22 -> 20, après le guard point (4 à 12).
    s.sprite('NmlAtkAIR5D', 'bn253_05', 0, 3, 2, 'startup -1')
    s.sprite('NmlAtkAIR5D', 'bn253_06', 0, 2, 1, 'startup -1')
    # j.623B : au counter hit, les réglages de la version OD (9346 0, 9362 0) dans leurs versions counter hit.
    # 9363 CHWallstick est déjà à 0 dans le jeu ; reste 9348 NonCornerCHWallbounce.
    s.insert(s.after(s.find('Strike_Air', 9363, 0)), s.ins(9348, 0), 'Strike_Air : NonCornerCHWallbounce 0 (comme 9346 en OD)')
    # Backdash : invincible 1 à 14, 27 frames en tout. Sol 12 -> 9 frames, saut plus court (gravité 1650 -> 2200,
    # environ 11 frames en l'air au lieu de 14), atterrissage 9 -> 7.
    s.sprite('CmnActBDash', 'bn033_00', 0, 2, 1, 'sol -1')
    s.sprite('CmnActBDash', 'bn033_02', 0, 2, 1, 'sol -1')
    s.sprite('CmnActBDash', 'bn033_05', 0, 2, 1, 'sol -1')
    s.set(s.find('CmnActBDash', 22007, 0), 0, 0, 1, 'CmnActBDash : enableInvuln reste à 1 après bn033_04')
    at = s.sprite('CmnActBDash', 'bn033_07', 0, 3, 2, 'coupé en 2 + 1')
    s.insert(s.after(at), s.ins(2, 'bn033_07', 1) + s.ins(22007, 0), 'CmnActBDash : sprite bn033_07 1 puis enableInvuln 0 (frame 15)')
    s.set(s.find('CmnActBDash', 1035, 1650), 0, 1650, 2200, 'CmnActBDash : setGravity 1650 -> 2200')
    s.sprite('CmnActBDash', 'bn033_11', 0, 3, 2, 'atterrissage -1')
    s.sprite('CmnActBDash', 'bn033_12', 0, 3, 2, 'atterrissage -1')
    # Chope au sol (avant et arrière, même coup de pied final) : envoie plus haut et plus loin (le doc : corrige le cas
    # où Bang, dans le coin, chope l'adversaire vers l'extérieur). Coup de pied (bn311_03) : hitAirPushbackX 56000 ->
    # 58000, hitAirPushbackY 12000 -> 13000 : chiffres de l'utilisateur le 26/12/2026 (64000 et 20000 avant, les miens).
    for st in ('ThrowExe', 'BackThrowExe'):
        s.set(s.find(st, 9070, 56000), 0, 56000, 58000, f'{st} : coup de pied, hitAirPushbackX 56000 -> 58000')
        s.set(s.find(st, 9082, 12000), 0, 12000, 13000, f'{st} : coup de pied, hitAirPushbackY 12000 -> 13000')
    # Chope en l'air : knockdown plus long, pour suivre plus facilement depuis haut. Coup final : untechDuration 49 -> 65
    # (l'adversaire ne peut plus tech avant de toucher le sol quand c'est fait haut), groundSlideUntech 30 -> 40
    # (glissade au sol plus longue). Mes chiffres, validés par l'utilisateur le 26/12/2026 (« la air throw est nice »).
    s.set(s.find('AirThrowExe', 9166, 49), 0, 49, 65, 'AirThrowExe : coup final, untechDuration 49 -> 65')
    s.set(s.find('AirThrowExe', 9202, 30), 0, 30, 40, 'AirThrowExe : coup final, groundSlideUntech 30 -> 40')


def system(s, tag):
    # Crush Trigger annulable en spéciaux, et +2 sur une garde Barrier (SLOT 127 : l'adversaire fait une Barrier).
    st = 'NmlAtkGuardCrush'
    if s.has(st):
        at = s.find(st, 17020)
        s.insert(s.after(at), s.ins(14079, 1), f'{st} : enableSpecialCancel 1')
        barrier = s.ins(4, 2, 127) + s.ins(11028, BARRIER_BLOCKSTUN) + s.ins(5)
        try:
            s.insert(s.after(s.find(st, 15, 61)), barrier, f'{st} : upon[61] si Barrier, blockstun {BARRIER_BLOCKSTUN}')
        except SystemExit:
            s.insert(s.after(s.find(st, 14079, 1)), s.ins(15, 61) + barrier + s.ins(16),
                     f'{st} : upon[61] ajouté, si Barrier, blockstun {BARRIER_BLOCKSTUN}')
    # Air tech : rend le double saut et l'air dash. Plus dans les scripts depuis le 25/12/2026 (demandé) : règle
    # air_tech_options du fork dans extend.ini, comme l'instant block aérien (voir main()).


def bigger_burst(jonbin):
    b = bytearray(jonbin)
    assert b[:4] == b'JONB'
    head = 6 + 32 * (b[4] | b[5] << 8)
    counts = [struct.unpack_from('<H', b, head + 7 + 2 * k)[0] for k in range(43)]
    first = head + 7 + 2 * 43 + struct.unpack_from('<I', b, head + 3)[0] * 0x50
    assert first + sum(counts) * 0x14 == len(b), 'boîtes illisibles'
    log = []
    for i in range(sum(counts)):
        pos = first + i * 0x14
        kind, x, y, w, h = struct.unpack_from('<iffff', b, pos)
        if kind == 1:
            nw, nh = round(w * BURST_SCALE), round(h * BURST_SCALE)
            nx, ny = round(x - (nw - w) / 2), round(y - (nh - h) / 2)
            struct.pack_into('<iffff', b, pos, kind, nx, ny, nw, nh)
            log.append(f'hitbox {x:g},{y:g} {w:g}x{h:g} -> {nx},{ny} {nw}x{nh}')
    return bytes(b), log


def entries(path):
    data, _ = load_pac(path)
    return {n: c for n, _, c in read_pac(data)[2]}


def write(folder, name, data):
    os.makedirs(os.path.dirname(os.path.join(folder, name)), exist_ok=True)
    with open(os.path.join(folder, name), 'xb') as f:
        f.write(data)
    return hashlib.sha256(data).hexdigest()[:12]


def with_super(data, bbscript):
    """Le scr_bn.bin d'Extend avec le j.632146D et le sprite du Counter Assault (extend2_bang.py), par bbscript."""
    with tempfile.TemporaryDirectory() as tmp:
        src, bbs, rebuilt = (os.path.join(tmp, n) for n in ('bn.bin', 'bn.bbs', 'out.bin'))
        with open(src, 'wb') as f:
            f.write(data)
        subprocess.run([bbscript, 'parse', '-g', 'bbcf', src, bbs], check=True, capture_output=True)
        with open(bbs, encoding='utf-8', newline='') as f:
            text = add_super(f.read())
        with open(bbs, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
        subprocess.run([bbscript, 'rebuild', '-g', 'bbcf', bbs, rebuilt], check=True, capture_output=True)
        with open(rebuilt, 'rb') as f:
            return f.read()


def main():
    if len(sys.argv) != 6:
        raise SystemExit(__doc__)
    bbscript = sys.argv[5]
    game, sizes, out, generations = sys.argv[1], sizes_of(sys.argv[2]), os.path.join(sys.argv[3], 'Extend'), sys.argv[4]
    if os.path.exists(out):
        raise SystemExit(f'{out} existe déjà')
    char = os.path.join(game, 'data', 'Char')
    report = []
    for tag in TAGS:
        name = f'scr_{tag}.bin'
        data, log = entries(os.path.join(char, f'char_{tag}_scr.pac'))[name], []
        if tag == 'rg':
            data, log = ragna(data, sys.argv[2], generations)
        if tag == 'az':
            data, log = azrael(data, sys.argv[2], generations)
        if tag == 'jb':
            data, log = jubei(data, sys.argv[2])
        if tag == 'nt':
            data, log = naoto(data, sys.argv[2])
        if tag == 'tb':
            data, log = tsubaki(data, sys.argv[2])
        if tag == 'tm':  # Terumi aussi (effet du j.214B, pris dans le script d'objets d'Hazama)
            data, tm_ea, log = terumi(data, entries(os.path.join(char, 'char_tm_scr.pac'))['scr_tmea.bin'],
                                      entries(os.path.join(char, 'char_hz_scr.pac'))['scr_hzea.bin'], sys.argv[2], generations)
        if tag == 'hz':  # Hazama change aussi son script d'objets (clones du j.236236B)
            data, hz_ea, log = hazama(data, entries(os.path.join(char, 'char_hz_scr.pac'))['scr_hzea.bin'], sys.argv[2])
        s = Scr(data, sizes, name)
        if tag == 'bn':
            bang(s)
        system(s, tag)
        log += s.log
        result = bytes(s.b)
        if tag == 'bn':
            result = with_super(result, bbscript)
            log += SUPER_LOG
        if log:
            report.append(f'{name} {write(out, name, result)} : {len(log)} changements')
            report += ['    ' + x for x in log if x]
        if tag == 'hz':
            report.append(f'scr_hzea.bin {write(out, "scr_hzea.bin", hz_ea)} : clones du j.236236B (voir scr_hz.bin)')
        if tag == 'tm':
            report.append(f'scr_tmea.bin {write(out, "scr_tmea.bin", tm_ea)} : effet du j.214B (voir scr_tm.bin)')
    col, log = copy_sprite(os.path.join(char, 'char_bn_col.pac'), 'bn201_04', 'bn201_04ex01', [COUNTER_ASSAULT_HITBOX])
    report.append(f'char_bn_col.pac {write(out, "char_bn_col.pac", col)} : celui du jeu plus bn201_04ex01.jonbin (copie de bn201_04, '
                  'hitbox -283,-284 228x194\n    au lieu de 228x119 : descend à 90 px du sol au lieu de 165), sprite actif du Counter Assault')
    col, log = copy_sprites(os.path.join(char, 'char_nt_col.pac'), NAOTO_BOXES)
    report.append(f'char_nt_col.pac {write(out, "char_nt_col.pac", col)} : celui du jeu plus nt212_07ex01 et nt212_08ex01 '
                  '(j.4C de Naoto, hitbox devant en plus)')
    report += ['    ' + x for x in log]
    burst, log = bigger_burst(entries(os.path.join(char, 'char_e0_col.pac'))['vrdmy_burst.jonbin'])
    report.append(f'col_e0\\vrdmy_burst.jonbin {write(out, "col_e0/vrdmy_burst.jonbin", burst)} : x{BURST_SCALE}')
    report += ['    ' + x for x in log]
    # Règles du fork (docs/ScriptVersions.md), fichier extend.ini (system.ini jusqu'au 25/12/2026, renommé à la demande
    # de l'utilisateur : confusion avec le mod IM), lues avec le réglage « commun » (e0) ; une DLL qui ne les connaît pas
    # refuse le fichier et charge quand même les scripts. Instant block et tech en l'air : rendent double saut et air
    # dash (l'exe décide l'IB en 0x578C02, branche aérienne du tech en 0x5B961C). Burst en blockstun (A+B+D, B+C+D ou
    # A+C+D), proximity guard plus courte (valeur « extend » de la DLL, à valider par l'utilisateur), burst qui ne
    # bloque plus Active Flow : noms fixés avec l'utilisateur le 25/12/2026, règles en cours dans le fork.
    with open(os.path.join(out, 'extend.ini'), 'x', encoding='utf-8') as f:
        f.write('air_ib_options = 1\nair_tech_options = 1\nblockstun_burst = 1\nproximity_guard = extend\n'
                'burst_active_flow = 1\n')
    report.append('extend.ini : air_ib_options = 1, air_tech_options = 1 (instant block et tech en l\'air rendent double '
                  'saut et air dash), blockstun_burst = 1, proximity_guard = extend, burst_active_flow = 1 (DLL du fork)')
    with open(os.path.join(out, 'version.ini'), 'x', encoding='utf-8') as f:
        f.write('name=Extend (Bang, Ragna, Azrael, Hazama, Terumi, Jubei, Naoto, Tsubaki + systeme)\nauthor=Extend\n'
                'notes=Google Docs Extend : Bang (5A 5B 2B 6C 3C j.D j.623B j.632146D backdash chopes, dash du FRKZ, Counter '
                'Assault plus bas), Ragna (sante, 2A 5B 6D '
                '214B j.214A j.214C 623D, Overdrive), Azrael (6A j.C j.2C 214B 623B j.214B j.214C j.236236D, Overdrive), Hazama (j.236236B, 236236B invincible), Terumi (sante, 2A 2B 214D Counter Assault, j.214B de CPEX avec son effet), Jubei (6A 2A j.236D j.214D 236236D, 236236B Super Parry), Naoto (j.4C j.2C j.632146B et j.623C/D apres air dash, 623C et j.623C invincibles, Overdrive), Tsubaki (j.B j.C j.CC 5D 2D, 22C et 22CD de CPEX), Crush Trigger +2 sur Barrier '
                'et annulable, air tech et instant block aerien rendent les options, burst plus gros, burst en garde, proximity guard '
                'plus courte, Active Flow apres burst\n')
    with open(os.path.join(out, 'changements.txt'), 'x', encoding='utf-8') as f:
        f.write('\n'.join(report) + '\n')
    sys.stdout.reconfigure(errors='replace')  # console Windows : pas de « → »
    print('\n'.join(report))


main()
