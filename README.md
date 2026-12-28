# BBCF Extend

A balance mod for BlazBlue Centralfiction (Steam, build 11073075), based on the Google Doc
"Blazblue Centralfiction 3.0 / Extend" (link and details in [docs/equilibrage.md](docs/equilibrage.md)).

- **Bang**: 5A, 5B, 2B, 6C, 3C, j.623B, backdash, throws, Fu-Rin-Ka-Zan dash, a lower Counter Assault, and a
  new aerial super, j.632146D.
- **Ragna**: health, 2A, 5B, 6D, 214B, j.214A, j.214C, 623D, Overdrive.
- **Azrael**: 6A, j.C, j.2C, 214B, j.214B, j.214C, j.236236D, Overdrive.
- **Hazama**: a new aerial super, j.236236B (his CPEX j.214B with a big ground bounce), and an invincible 236236B.
- **Terumi**: health, 2A, 2B, 214D, a Counter Assault on his 5B, and Hazama's CPEX j.214B as a new j.214B.
- **Jubei**: 6A, 2A, j.236D, j.214D, 236236D, and a new 236236B, a Super Parry like Hakumen's Yukikaze.
- **Naoto**: new j.4C and j.2C, a stronger j.632146B and air Inferno Divider after an air dash, invincible Inferno Divider C (ground and air), and j.2C bounces in Overdrive.
- **Tsubaki**: more untech on j.B, j.C and j.CC, faster 5D / 2D charge startup, a j.214A that bounces off on hit, a
  higher j.214C wallbounce, and her CPEX 22B back as 22C and 22CD
  (C+D), rekka included.
- **System**: Crush Trigger +2 on Barrier and cancellable, bigger burst. The following come from `extend.ini`:
  double jump and air dash given back after an air instant block and after an air tech, burst in blockstun
  (D with two of A, B, C, so Barrier then D bursts; A+B+C+D stays the Overdrive), shorter proximity guard, Active Flow still possible after a burst.

## It runs on the Improvement Mod fork

Extend is a **script version** for the fork
[GibaxLeGrand/BBCF-Improvement-Mod](https://github.com/GibaxLeGrand/BBCF-Improvement-Mod) (branch `script-versions`).
The fork loads Extend's scripts without touching the game's files and applies the rules in `extend.ini`. You pick
Extend per character in game, and you can edit it live in the overlay. Online, it is only active when both players
have the same version, and never in ranked. A version that does not need the Improvement Mod will come later.

## Nothing from the game in this repository

The tools build Extend from **your own** game files. Each change first checks the original value, and the tool stops
if it does not match. The built scripts stay on your machine.

## Building

You need:

- Python 3;
- the notes repository [BBCF3.0_GGX4_BBTAG_Notes](https://github.com/GibaxLeGrand/BBCF3.0_GGX4_BBTAG_Notes), cloned
  next to this one: it provides the generic tools (`scr_tool.py`, `texte.py`, `sprite_bis.py`). If it is somewhere
  else, put its path in the `BBCF_NOTES` environment variable;
- the fork (for `tests/scripts/opcode_sizes.txt`, and to play);
- [bbscript](https://github.com/super-continent/bbscript) 1.5.8;
- the Generations Mod zip (`generationsmodrelease_*.zip`), which Ragna's j.214A and Terumi's j.214B (Hazama's CPEX one) come from.
  It is only read.

```
python -I outils/extend.py <BBCF folder> <fork>/tests/scripts/opcode_sizes.txt <output> <generationsmodrelease_*.zip> <bbscript.exe>
```

The `<output>/Extend` folder holds the scripts, Bang's and Naoto's boxes, `extend.ini`, `version.ini` and
`changements.txt` (every change, value by value). Copy it into `<BBCF folder>/BBCF_IM/ScriptVersions/`, then pick
Extend in game for the characters you want and for the common script, which is the one that reads `extend.ini`.

## Contents

| File | Purpose |
|---|---|
| `outils/extend.py` | Builds the Extend version |
| `outils/extend_ragna.py`, `extend_azrael.py`, `extend_hazama.py`, `extend_terumi.py`, `extend_jubei.py`, `extend_naoto.py`, `extend_tsubaki.py` | Ragna's, Azrael's, Hazama's, Terumi's, Jubei's, Naoto's and Tsubaki's changes, called by `extend.py` |
| `outils/extend2_bang.py` | Bang's j.632146D in bbscript format, added by `extend.py` |
| `outils/command_list.py`, `command_list_<character>.json` | The pause menu command list: read it, and add Extend's new specials and supers to it (Bang, Ragna, Azrael, Jubei, Tsubaki, Hazama, Terumi; [docs/command-list.md](docs/command-list.md), in French) |
| `outils/notes.py` | Finds the notes repository |
| `docs/equilibrage.md` | Every point of the Google Doc, how it is done, and what is left to check in game |
