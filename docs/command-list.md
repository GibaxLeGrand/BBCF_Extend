# Command list en jeu : où elle est, comment y ajouter une entrée

Recherche du 25/12/2026, poste des parents, BBCF build 11073075. Lu dans les fichiers du jeu (copies) et dans le
désassemblage du fork (`tools/bbcf_disasm_ascii.txt`). **Rien n'a encore été essayé en jeu.**
Niveaux de preuve comme dans le skill : **[code]** lu dans l'exe, **[fichiers]** vu dans les données,
**[déduit]** à confirmer en jeu.

## En bref

- La command list du menu de pause (nom, commande, coût en Heat, étiquette DD, description) n'est **ni dans les
  scripts ni dans `CommandViewer.pac`**. Elle est dans le fichier de textes du jeu,
  `data\localize\<langue>_idlist.txt` (`eng`, `jpn`, `kor`, `chi`, `sim`). **[fichiers] [code]**
- Ajouter une entrée = insérer 5 paires de lignes de texte. Pas d'image : flèches, boutons et étiquette DD sont
  des codes `^m...;` qui renvoient à des images déjà dans le jeu. Pas de changement de l'exe. **[code]**
- Les versions de scripts de l'IM ne peuvent pas l'apporter telles quelles : le fichier de textes est lu au
  démarrage, pas avec les scripts d'un combat. Il faut soit remplacer `eng_idlist.txt` (simple, réversible), soit
  ajouter une redirection au fork (plus tard). **[code]**
- Outil : `outils/command_list.py` ; les entrées d'Extend sont décrites dans `outils/command_list_<perso>.json`
  (Bang depuis le 25/12, Ragna, Azrael, Jubei, Tsubaki, Hazama et Terumi depuis le 27/12, section 2 bis).
- 27/12/2026 : le fichier avec les 9 entrées est **posé sur le poste `alexr`** (sauvegarde de l'original dans
  `D:\_bbcf_30\sauvegarde_localize`). Pas encore regardé en jeu.

## 1. Où est la liste, et son format

### Le fichier de textes **[fichiers]**

`data\localize\eng_idlist.txt` : 728 334 octets, UTF-16 LE avec BOM, fins de ligne CRLF, sha256
`bf45b358478c0f73cfa659fbc6220fd709a1783a8e4244b051913c3d18c9c043` (build 11073075). Tous les textes du jeu y
sont (menus, noms de persos, command lists), 6 144 identifiants. Une ligne d'identifiant, puis une ligne de
texte ; une ligne qui ne commence pas par une lettre est un commentaire (`/// Command List BN`).

Les 5 langues ont exactement les mêmes clés pour Bang (17 entrées, même ordre). `<langue>_glyph.hip` et
`<langue>_glyph.abc` sont la police (images des caractères) ; le format de `.abc` n'est pas décodé (une table
caractère → glyphe à 0x14 semblait évidente, mais elle déclarerait absents des kanji courants en japonais : fausse
piste).

### Les clés d'une entrée **[fichiers]**

Le Steel Rain (632146B) et le dernier DD de Bang, tels qu'écrits par le jeu :

```
CMDLIST_BN_NAME_B_Add
Bang's Steel Rain
CMDLIST_BN_CMD_Add
^mCMD63214;^mCMD6; ＋ ^mCMDB;
...
CMDLIST_BN_NAME_C_Add3
Ultra Technique: "Hyper Shadowstep Strike"
CMDLIST_BN_CMD_Add3
^mCMD236;^mCMD236; ＋ ^mCMDD; with all icons lit and active
CMDLIST_BN_GAUGE_Add3
Uses 50% Heat
CMDLIST_BN_ICON_Add3
^mCMDDD;
CMDLIST_BN_TEXT_Add3
Slips behind the opponent to perform a powerful throwing attack.
```

| Clé | Rôle |
|---|---|
| `CMDLIST_XX_NAME_<cat>_<suffixe>` | nom ; **ouvre une entrée**. `<cat>` : A Drive et Overdrive, B spéciaux, C Distortion Drives, D Astral Heat, E Exceed Accel |
| `CMDLIST_XX_CMD_<suffixe>` | commande |
| `CMDLIST_XX_GAUGE_<suffixe>` | coût : `Uses 50% Heat` |
| `CMDLIST_XX_ICON_<suffixe>` | étiquette : `^mCMDDD;` DD, `^mCMDAH;` Astral Heat, `^mCMDEA;` Exceed Accel |
| `CMDLIST_XX_TEXT_<suffixe>` | description |

Codes dans les textes : `^mNOM;` une image (`CMD236`, `CMD63214`, `CMD623`, `CMD214`, `CMD41236`, `CMD421`,
`CMD1` à `CMD9`, `CMDA` à `CMDD`, `CMDDD`, `CMDAH`, `CMDEA`, `CMDSpace` pour un saut de ligne dans les textes de
Bang, ...), `^n;` nouvelle ligne. Il n'y a **pas d'image `CMD632146`** (table des noms à 0x0097310C de l'exe) : le
jeu écrit 632146 `^mCMD63214;^mCMD6;`, comme pour le Steel Rain. « in midair » est du texte simple ; `＋` est le
plus pleine chasse U+FF0B.

### Comment le jeu construit la liste **[code]**

`0x006A4860` (appelée par `0x006A3497`, chaînes voisines `Command List`, `CTRL_CMDLIST`) :
1. préfixe `sprintf("%s_%s_", "CMDLIST", code du perso)` → `CMDLIST_BN_` ;
2. parcourt **tous** les identifiants du fichier de textes, dans l'ordre du fichier ;
3. pour chacun qui commence par le préfixe, regarde la suite (table `0x00A0500C`) : `NAME` ouvre une entrée
   (catégorie = la lettre après `NAME_`, cherchée dans A à E) ; `CMD`, `ICON`, `GAUGE` vont dans l'entrée ouverte ;
   **tout le reste compte comme TEXT** (5e case de la table vide, longueur 0) ;
4. les champs vont à la **dernière entrée ouverte**, quel que soit leur suffixe : c'est l'ordre des lignes qui
   compte, pas les noms. Une entrée fait 0x164 octets : 5 identifiants de 0x40 octets, puis la catégorie à +0x140.

Pas de contrôle du nombre d'entrées dans cette fonction, mais Makoto et Nine en ont 25 dans le jeu : 18 pour Bang
ne pose pas de question.

L'affichage reprend les identifiants et les cherche dans la table des textes (recherche dichotomique après tri,
`0x006B2070`) : **un identifiant doit être unique** dans le fichier.

### Limites du chargeur **[code]** (`cons_LocalizeText.cpp`)

| Limite | Valeur | Où |
|---|---|---|
| Taille du fichier | < 0x1823B0 = 1 582 000 octets (eng : 728 334) | `0x006B258D`, assert sinon |
| Nombre d'identifiants | < 0x2134 = 8 500 (6 144) | `0x006B312B` |
| Longueur d'un identifiant | < 64 caractères, ASCII (seul l'octet bas est gardé) | `0x006B3184` |
| Code `^` | lettre, puis `;` dans les 32 caractères, sinon BB_Assert ligne 995 (fatal) | `0x006B1CE0`, voir `docs/Decompilation/LocalizeText.md` du fork |

Le jeu lui-même a trois textes avec un `^` non fermé (noms de stages, « AM 10^30 ») : sans doute affichés codes
désactivés. Un texte de command list ne doit pas en avoir.

### `_appendidlist.txt` : pas une piste **[code]**

L'exe connaît aussi `<langue>_appendidlist.txt` (`0x006AF6F0`) : des textes qui remplacent ou ajoutent des
identifiants (mode 1 de `0x006B2FE0`), 30 000 octets au plus. Mais il est cherché dans `tmsenv.info`, l'archive
que le jeu reçoit du serveur d'Arc System Works (`0x0047C0A0`), **pas sur le disque**. Et les identifiants ajoutés
iraient à la fin de la table : l'entrée viendrait après l'Astral Heat.

### `CommandViewer.pac` : autre chose **[fichiers] [code]**

`data\CommandViewer\CommandViewer.pac` (4 870 octets, DFASFPAC) contient 36 CSV, `Cviewer_008_BN.csv` pour Bang :

```
<ligne>,<condition 0 ou TAG1..TAG8>,<OTHER | NORMAL | DD>,<jusqu'à 8 noms de states>
10,0,DD,UltimateAntiAir,UltimateAntiAir_OD,0,0,0,0,0,0
12,TAG2,DD,UltimateSPThrow,UltimateSPThrow_OD,0,0,0,0,0,0
```

Les lignes suivent les entrées de la command list, sans l'Overdrive, l'Exceed Accel, l'Astral Heat ni certains
suivis (Susano'o a TAG1 à TAG8 : ses sceaux). Le jeu les lit (`0x004E4040`, chargé à `0x00557165` seulement dans un
mode testé par `0x0047F7E0`, non identifié) dans un objet unique (`0x00EDECC0`) auquel le combat envoie le nom du
state en cours (`0x005913F0` → `0x004E46A0`) : un afficheur qui reconnaît le move joué. Chaque ligne y reçoit un
identifiant `VIEW_BN_000`... qui **n'existe dans aucun fichier du jeu** (cherché dans tout `data\`, archives
décompressées) : fonction coupée, ou textes venus du serveur. **[déduit]** Rien à faire là pour la command list ;
si un jour il le faut, la ligne serait `13,0,DD,UltimateMeteor,UltimateMeteor_OD,0,0,0,0,0,0` (non essayé).

## 2. L'entrée de Bang

`outils/command_list_bn.json`, à insérer après `Add3` (« Hyper Shadowstep Strike »), avant l'Astral Heat :

```
CMDLIST_BN_NAME_C_Ext1
Shishigami-style Technique: "Diving Sparking Shooting Star"
CMDLIST_BN_CMD_Ext1
^mCMD63214;^mCMD6; ＋ ^mCMDD; in midair
CMDLIST_BN_GAUGE_Ext1
Uses 50% Heat
CMDLIST_BN_ICON_Ext1
^mCMDDD;
CMDLIST_BN_TEXT_Ext1
Dives at the opponent from midair and slams them into the ground. An explosion follows on landing, even if the dive misses.
```

Nom retenu par l'utilisateur le 25/12/2026 : celui de son Google Docs pour le j.632146D. Guillemets droits, comme
les autres noms de Bang (`Secret Technique: "Fatal Eruption"`, `Shishigami-style Forbidden Art: "Fu-Rin-Ka-Zan" EX`) ;
aucune command list n'emploie les typographiques. Tous ses caractères sont déjà dans des command lists du jeu.

**Longueur, à regarder en jeu.** 59 caractères : le 3e nom le plus long du jeu sur 612, après deux de Nine (71 et
60, catégorie A, faits de trois noms séparés par ` / `) ; le plus long nom de DD du jeu fait 53 caractères (Hakumen,
`Kokuujin: Yukikaze (Empty Sky Form: Winter's Riposte)`) ; le plus long de Bang 50. Ceux de Nine prouvent qu'un nom
de cette longueur s'affiche, mais pas comment : sur une ou deux lignes, ou coupé. La police est proportionnelle,
et le compte de caractères ne donne qu'une idée de la largeur. `LocalizeText_Draw` sait couper un texte avec des
points de suspension **[déduit]**. Si le nom est coupé, version courte possible :
`Shishigami-style: "Diving Sparking Shooting Star"` (49 caractères, à faire valider). La description fait
123 caractères (la plus longue de Bang : 190).

L'outil (`outils/command_list.py`) :

```
python -I outils\command_list.py lister   <eng_idlist.txt> BN       # la liste telle que le jeu la construit
python -I outils\command_list.py verifier <eng_idlist.txt>          # limites, codes ^, doublons
python -I outils\command_list.py ajouter  <eng_idlist.txt> outils\command_list_bn.json -o <sortie.txt>
```

`ajouter` refuse : identifiant déjà présent, code `^` non fermé, image `^m` jamais employée dans le fichier,
caractère qu'aucune command list du fichier n'emploie (le jeu les affiche déjà, donc la police les a), plus de 25
entrées, limites du chargeur dépassées, fichier de sortie existant. Il vérifie que le fichier se redécoupe à l'octet
près avant d'écrire.

Essai sur une copie (25/12) avec le nom retenu : `eng_idlist.txt` 728 334 → 729 060 octets, 6 149 identifiants,
18 entrées pour Bang, la nouvelle en n° 16 entre `Add3` et `BN11` ; le diff ne montre que les 10 lignes ajoutées.
sha256 du résultat :
`7c9ade118674b0a3e90ae6fd352dff4e4e3f00e81c92e2f9de5f9c2070655f59`.

Autres langues : même clés ; ajouter `"jpn": {...}` etc. au JSON avec le texte traduit, puis un fichier par langue.
Seul le fichier de la langue du jeu sert (anglais a priori).

## 2 bis. Les autres persos d'Extend (27/12/2026)

Un fichier JSON par perso, à côté de celui de Bang ; un fichier peut tenir une liste d'entrées. Les noms sont ceux du
Google Docs ; les textes sont les nôtres, à relire. Seuls les coups qui ouvrent une ligne dans la liste du jeu
(spéciaux, DD) ont une entrée : les nouveaux normaux de Naoto (j.4C, j.2C) n'en ont pas, la command list du jeu
ne liste aucun normal. Les coups modifiés gardent leur texte d'origine.

| Perso | Fichier | Entrée | Commande | Rangée après |
|---|---|---|---|---|
| Bang | `command_list_bn.json` | Shishigami-style Technique: "Diving Sparking Shooting Star" | j.632146D | Hyper Shadowstep Strike (`C_Add3`) |
| Ragna | `command_list_rg.json` | Belial Edge | j.214A | Nightmare Edge et son suivi (`B_NE2`) |
| Azrael | `command_list_az.json` | Napalm Death | j.214B | Panzer Strike (`B_15`) |
| Azrael | idem | Sentinel Dump (midair) | j.214C | Sentinel Dump (`B_7`) |
| Azrael | idem | Sidewinder (DD, 50 %) | j.236236D | Scud Punishment (`C_13`) |
| Jubei | `command_list_jb.json` | Super Parry (DD, 50 %) | 236236B | Immovable Object: Lotus (`C_14`) |
| Tsubaki | `command_list_tb.json` | Sanctus Decus (version D : 1 charge) | 22C, 22C+D | Agnus Dei (`B_SP03`) |
| Hazama | `command_list_hz.json` | Wind Serpent Fang (DD, 50 %) | j.236236B | The Serpent's Unholy Wrath (`C_Add2`) |
| Terumi | `command_list_tm.json` | Wind Serpent Fang | j.214B | Cleaving Fang (`B_3`) |

```powershell
python -I D:\_bbcf_30\BBCF_Extend\outils\command_list.py ajouter D:\_bbcf_30\sauvegarde_localize\eng_idlist.txt D:\_bbcf_30\BBCF_Extend\outils\command_list_bn.json D:\_bbcf_30\BBCF_Extend\outils\command_list_rg.json D:\_bbcf_30\BBCF_Extend\outils\command_list_az.json D:\_bbcf_30\BBCF_Extend\outils\command_list_jb.json D:\_bbcf_30\BBCF_Extend\outils\command_list_tb.json D:\_bbcf_30\BBCF_Extend\outils\command_list_hz.json D:\_bbcf_30\BBCF_Extend\outils\command_list_tm.json -o D:\_bbcf_30\sauvegarde_localize\eng_idlist_extend.txt
```

Résultat (27/12, depuis `eng_idlist.txt` `bf45b358…`) : 728 334 → 733 406 octets, 6 180 identifiants, 72 lignes
ajoutées et aucune retirée, sha256 `cc9b52d28afabf510be80888d55e6fd87663c265957ba24e859c851ba1d593b5`. Les fichiers
du jeu et le résultat restent hors du dépôt. Pose et retour en arrière : comme en section 3, avec
`eng_idlist_extend.txt` à la place de `eng_idlist_bang.txt`.

À regarder en jeu, en plus de la table de la section 3 : chaque nouvelle entrée à sa place, les commandes de
Tsubaki (la plus longue ligne de commande ajoutée) et la description de Jubei (156 caractères), sur une ou deux
lignes.

## 3. Versions de scripts ou fichier remplacé

### Ce que l'IM sait faire aujourd'hui **[code]**

Le fork intercepte `CreateFileA` (`InstallSharedFileReadHook`, `src/Hooks/hooks_detours.cpp`) et y branche
`ScriptPreload::Open`, qui sert le fichier d'une version à la place de celui du jeu. Mais il ne prend que
`char_xx_scr.pac` et `char_xx_col.pac` (`KeyOf`), au chargement d'un combat. Le fichier de textes est lu au
démarrage du jeu (et au changement de langue) : une version de scripts ne peut pas l'apporter. Poser un
`eng_idlist.txt` dans `BBCF_IM\ScriptVersions\Extend2\` ne fait rien.

### Solution simple : remplacer `eng_idlist.txt` (proposée, pas faite)

C'est du texte d'affichage : la simulation du combat ne le lit pas, rien de ce qui a été vu ne l'envoie ni ne le
compare en ligne, et l'accord de version du fork (`ScriptAgreement`) ne couvre que les scripts et les règles.
**[déduit]** Pas de désynchronisation possible, y compris en ranked. Seul effet visible : la ligne du nouveau super
s'affiche aussi en match normal, où il n'existe pas. Une mise à jour du jeu ou une vérification des fichiers par
Steam remet le fichier d'origine (sans dégât : on le remet ensuite).

Marche à suivre, **jeu fermé** (le fichier n'est lu qu'au démarrage) :

```powershell
New-Item -ItemType Directory -Force D:\_bbcf_30\sauvegarde_localize
```
```powershell
Copy-Item "D:\Steam\steamapps\common\BlazBlue Centralfiction\data\localize\eng_idlist.txt" D:\_bbcf_30\sauvegarde_localize\
```
```powershell
(Get-FileHash D:\_bbcf_30\sauvegarde_localize\eng_idlist.txt).Hash   # doit valoir BF45B358...C043
```
```powershell
python -I D:\_bbcf_30\BBCF_Extend\outils\command_list.py ajouter D:\_bbcf_30\sauvegarde_localize\eng_idlist.txt D:\_bbcf_30\BBCF_Extend\outils\command_list_bn.json -o D:\_bbcf_30\sauvegarde_localize\eng_idlist_bang.txt
```
```powershell
Copy-Item D:\_bbcf_30\sauvegarde_localize\eng_idlist_bang.txt "D:\Steam\steamapps\common\BlazBlue Centralfiction\data\localize\eng_idlist.txt"
```

Revenir en arrière (jeu fermé) :

```powershell
Copy-Item D:\_bbcf_30\sauvegarde_localize\eng_idlist.txt "D:\Steam\steamapps\common\BlazBlue Centralfiction\data\localize\eng_idlist.txt"
```

À regarder en jeu (training, Bang, pause → Command List) :

| À voir | Attendu |
|---|---|
| le jeu démarre | pas de « BB_Assert » (sinon : remettre la sauvegarde, et noter le message) |
| place de l'entrée | 17e sur 18, entre « Hyper Shadowstep Strike » et « The Ultimate Bang », rangée avec les DD |
| commande | flèches 63214 puis 6, ＋, bouton D, « in midair » |
| coût et étiquette | « Uses 50% Heat », icône DD |
| nom | « Shishigami-style Technique: "Diving Sparking Shooting Star" » entier ; s'il est coupé ou déborde, noter comment (version courte ci-dessus) |
| description | entière, retour à la ligne comme les autres descriptions |
| un autre perso, un autre menu | rien de changé |

### Plus tard, sans toucher au dossier du jeu : une redirection dans le fork **[déduit]**

Dans `CreateFileA_SharedRead`, servir `BBCF_IM\Localize\<langue>_idlist.txt` quand le jeu ouvre
`data\localize\<langue>_idlist.txt` et que ce fichier existe. À vérifier avant : que le hook est posé avant la
lecture du fichier de textes au démarrage, et que cette lecture passe par le même lecteur de fichiers que les
scripts (le fork reconnaît celui-ci à ses adresses de retour `0x5045E` et `0x4FC96`). Le texte serait celui de
toutes les parties, pas lié à la version choisie. Le lier à Extend2 demanderait de relire les textes à chaque
changement de version (le jeu sait le faire au changement de langue, `0x006B2900` environ) : plus lourd, et la
command list se reconstruit bien à chaque ouverture (`0x006A4860`), mais rien n'est vérifié.

## Adresses (build 11073075)

| Adresse | Quoi |
|---|---|
| `0x006A4860` | construit la command list d'un perso à partir des identifiants `CMDLIST_XX_` |
| `0x006A4620` | NAME / CMD / ICON / GAUGE / autre (tables `0x00A0500C`, `0x009741FC`) |
| `0x006B24xx`-`0x006B2615` | chargement de `_glyph.hip`, `_glyph.abc`, `_idlist.txt` |
| `0x006B2F40` / `0x006B2FE0` | découpage du fichier de textes en identifiants (mode 0) ou ajout (mode 1) |
| `0x006AF6F0` / `0x006AF620` | `_appendidlist.txt` depuis `tmsenv.info` |
| `0x0097310C` | noms des images `^m` (CMD1, CMD236, CMD63214, CMDDD, ...) |
| `0x004E4040` | lecture des CSV de `CommandViewer.pac` |
