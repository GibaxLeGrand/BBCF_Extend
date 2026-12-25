# BBCF Extend

Mod d'équilibrage pour BlazBlue Centralfiction (Steam, build 11073075), tiré du Google Docs
« Blazblue Centralfiction 3.0 / Extend » (lien et détail dans [docs/equilibrage.md](docs/equilibrage.md)).

- **Bang** : 5A, 5B, 2B, 6C, 3C, j.D, j.623B, backdash, chopes, dash du Fu-Rin-Ka-Zan, Counter Assault plus bas, et un
  nouveau super aérien, le j.632146D.
- **Ragna** : santé, 2A, 5B, 6D, 214B, j.214A, j.214C, j.D, 623D, Overdrive.
- **Azrael** : 6A, j.2C, 214B, 623B, j.214B, j.214C, j.236236D, Overdrive.
- **Jubei** : santé, 6A, 2A, j.236D, j.214D, 236236D.
- **Naoto** : nouveaux j.4C et j.2C, j.632146B renforcé après un air dash, j.2C qui rebondit en Overdrive.
- **Système** : Crush Trigger +2 sur la Barrier et annulable, burst plus gros. Ce qui suit passe par `extend.ini` :
  double saut et air dash rendus après un instant block en l'air et après un tech aérien, burst en blockstun
  (A+B+D, B+C+D ou A+C+D), proximity guard plus courte, Active Flow encore possible après un burst.

## Il tourne avec le fork d'Improvement Mod

Extend est une **version de scripts** du fork
[GibaxLeGrand/BBCF-Improvement-Mod](https://github.com/GibaxLeGrand/BBCF-Improvement-Mod) (branche `script-versions`).
Le fork charge les scripts d'Extend sans toucher aux fichiers du jeu et applique les règles de `extend.ini`. On choisit
Extend perso par perso en jeu, et on peut l'éditer en direct dans l'overlay. En ligne, il n'est actif que si les deux
joueurs ont la même version, et jamais en ranked. Une version qui n'a pas besoin de l'IM viendra plus tard.

## Rien du jeu dans ce dépôt

Les outils fabriquent Extend à partir des fichiers de **votre** jeu. Chaque changement vérifie d'abord la valeur
d'origine, et l'outil s'arrête si elle ne correspond pas. Les scripts construits restent sur votre poste.

## Construire

Il faut :

- Python 3 ;
- le dépôt de notes [BBCF3.0_GGX4_BBTAG_Notes](https://github.com/GibaxLeGrand/BBCF3.0_GGX4_BBTAG_Notes) cloné à côté de
  celui-ci : il fournit les outils génériques (`scr_tool.py`, `texte.py`, `sprite_bis.py`). Ailleurs, donner son
  chemin dans la variable `BBCF_NOTES` ;
- le fork (pour `tests/scripts/opcode_sizes.txt`, et pour jouer) ;
- [bbscript](https://github.com/super-continent/bbscript) 1.5.8 ;
- le zip de Generations Mod (`generationsmodrelease_*.zip`), d'où viennent le j.214A de Ragna et le 623B CF1 d'Azrael.
  Il est seulement lu.

```
python -I outils/extend.py <dossier BBCF> <fork>/tests/scripts/opcode_sizes.txt <sortie> <generationsmodrelease_*.zip> <bbscript.exe>
```

Le dossier `<sortie>/Extend` contient les scripts, les boîtes de Bang et de Naoto, `extend.ini`, `version.ini` et `changements.txt`
(ce qui a été changé, valeur par valeur). Copiez-le dans `<dossier BBCF>/BBCF_IM/ScriptVersions/`, puis choisissez
Extend en jeu pour les persos voulus et pour « commun » : c'est ce dernier qui lit `extend.ini`.

## Contenu

| Fichier | Rôle |
|---|---|
| `outils/extend.py` | Construit la version Extend |
| `outils/extend_ragna.py`, `extend_azrael.py`, `extend_jubei.py`, `extend_naoto.py` | Les changements de Ragna, Azrael, Jubei et Naoto, appelés par `extend.py` |
| `outils/extend2_bang.py` | Le j.632146D de Bang au format de bbscript, ajouté par `extend.py` |
| `outils/command_list.py`, `command_list_bn.json` | La command list du menu de pause : la lire, y ajouter le j.632146D de Bang ([docs/command-list.md](docs/command-list.md)) |
| `outils/notes.py` | Trouve le dépôt de notes |
| `docs/equilibrage.md` | Chaque point du Google Docs, comment il est fait et ce qui reste à vérifier en jeu |
