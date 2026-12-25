"""Jubei pour la version « Extend » (Google Docs de l'utilisateur), appelé par extend.py.

Même méthode que extend_ragna.py : texte de texte.py, chaque changement vérifie d'abord le texte d'origine.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import notes  # noqa: E402,F401
import texte  # noqa: E402
from extend_ragna import Text  # noqa: E402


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

    # Santé 11000 -> 11500 (pour compenser un peu son passif, dit le doc).
    i = [n for n, l in enumerate(t.lines) if l == '  health(11000)']
    assert len(i) == 1, i
    t.lines[i[0]] = '  health(11500)'
    t.log.append('MatchInit : health 11000 -> 11500')

    # 6A : le guard point pare aussi les coups hauts. Dans le jeu, `suporArmorOverhead(0)` et `superArmorLow(0)` lui
    # font laisser passer les overheads et les lows : il ne pare que les mids (comme le 5D de Hakumen, qui met
    # `superArmorLow(0)` et ne pare pas les lows, et son 2D `suporArmorOverhead(0)`). Les deux lignes sont retirées :
    # il pare overheads, mids et lows, comme le doc le décrit (« aussi les hauts » en plus des bas). Les coups
    # imparables restent exclus (`superArmorUnblockable(0)`).
    for line in ('  suporArmorOverhead(0)', '  superArmorLow(0)'):
        del t.lines[t.find('NmlAtk6A', line)]
    t.log.append('NmlAtk6A : suporArmorOverhead(0) et superArmorLow(0) retirés (le guard point pare overheads et lows en plus des mids)')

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

    return texte.to_binary('\n'.join(t.lines), sizes, names, kinds), t.log
