# Équilibrage : du Google Docs au script

Source de vérité : [Blazblue Centralfiction 3.0/Extend - Mod Docs](https://docs.google.com/document/d/1I3phkCE-CxIcf97rBvCSqke_vjtNMyZ7kQusJxgMrpQ/edit).
Lu le 24/12/2026, relu le 25/12/2026 : lignes de Bang, sections Ragna et Azrael ajoutées. Relire le doc avant de coder, il change. Ici, seulement comment
faire chaque point.

**Partir des scripts du jeu** (`data\Char\char_bn_scr.pac` du poste de mesure), pas de ceux du mod Generations. Les valeurs
« actuelles » ci-dessous viennent de Generations avec `var 11` = 9. Vérifiées le 25/12/2026 dans le script du jeu (poste
de mesure chez les parents, build 11073075, `scr_bn.bin` sha256 `448fff39…`) : 5B, 3C et j.D sont identiques. Puis tous
les states touchés par Extend ont été relus dans le script du jeu (tableau ci-dessous, colonne « Jeu »).

Démo : Bang, Ragna, Azrael, Hazama, Jubei, Naoto, Tsubaki, Mai (`bn rg az hz jb nt tb ma`). Bang, Ragna, Azrael, Jubei et
Naoto sont écrits pour l'instant. Rêve de l'utilisateur : Sol Badguy en nouveau perso, un projet à part.

Niveaux : **A** se fait dans l'overlay (« Moves », « Edit boxes »), **B** demande de modifier le script en texte et de le
recompiler (commandes à ajouter), **C** demande du code dans le mod (BBCF.exe).

## Bang (`scr_bn.bin`)

**Version Extend** (25/12/2026) : `outils/extend.py` la fabrique depuis le jeu, dans `D:\_bbcf_30\versions\Extend` ;
installée dans `BBCF_IM\ScriptVersions\Extend`. Une seule version depuis le 26/12/2026 : Extend2 (le super et le
Counter Assault en plus) y est versé, à la demande de l'utilisateur. Vérifiée hors jeu : `scr-check`, `scr-diff` (14 states de Bang
changés, rien d'autre), tests du fork sur les archives refaites (0 échec), fiche des moves. **Rien n'est vérifié en jeu.**
Ce que la fiche donne après : colonne « Extend ».

| Point du doc | State | Jeu | Extend | Comment c'est fait |
|---|---|---|---|---|
| 5A : gatling vers 2A, compte comme un 2A | `NmlAtk5A`, `NmlAtk2A` | pas de 2A | fait, au hit et en garde | `addChainCancelOption('NmlAtk2A')` (14069) dans l'upon[0] du 5A, comme ses autres gatlings (au hit seulement avec `HitCancel` 14080 jusqu'au 25/12/2026 ; en garde aussi, demandé). Dans le 2A, `addChainCancelOption('NmlAtk2A')` entouré de `checkPreviousStateName('NmlAtk5A')` / `ifNot(SLOT_0)` : pas de 2A > 2A après un 5A. **[déduit]** que le test du state d'avant marche dans l'upon[0] (le 6B d'Arakune le fait après un sprite) : en jeu, 5A > 2A > 2A doit être refusé, 2A > 2A et 5A > 2A acceptés |
| 5B : 3 frames actives, -4 | `NmlAtk5B` | 9 / 2 / 21, -6 | 9 / 3 / 18, -4 | sprites : `bn201_04` 2 -> 3, le 2e `bn201_04` 2 -> 1, `bn201_05` et `bn201_06` 4 -> 3 |
| 2B : niveau plus haut en combo | `NmlAtk2B` | hitstun 17, untech 20 | hitstun 19, untech 22 | le hitstun et l'untech du niveau d'au-dessus (+2 chacun), blockstun 16 inchangé. `hitstunDuration` (9154) ajouté, `untechDuration` 20 -> 22 |
| 6C : 20 frames d'atterrissage au lieu de 27 | `NmlAtk6C` | 14 / 3 / 42, -26 | 14 / 3 / 35, -19 | **dans tous les cas** (réponse de l'utilisateur le 25/12) : `bn212_15` à `bn212_21` raccourcis de 7 frames |
| 3C : P2 94 -> 90 | `NmlAtk3C` | 94 (défaut du niveau 5) | 90 | `proration2` (9286) ajouté |
| 5D : invincible tête 12 à 22 | `NmlAtk5D` | guard point 4~13 | **retiré le 25/12/2026 (demandé)** : 5D du jeu | était : à `bn203_05` (frame 14) : `enableInvuln` reste à 1, `invulnType(0)`, `SpecificInvincibility(1,0,0,0,0)` ; `enableInvuln(0)` à `bn203_10` (frame 23). Les frames 12 et 13 gardent le guard point |
| j.D : startup 20 | `NmlAtkAIR5D` | 22 | 20 | `bn253_05` 3 -> 2, `bn253_06` 2 -> 1, après le guard point (4~12, inchangé) |
| j.623B : wall bounce au CH | `Strike_Air` | | 9348 = 0 | la version OD écrit `9346 = 0` et `9362 = 0` ; leurs versions counter hit sont 9348 et 9363, et 9363 est déjà à 0 dans le jeu. **[déduit]** : à vérifier en jeu (CH près d'un mur et en plein écran) |
| Backdash : invincible 1 à 14, dure 27 | `CmnActBDash` | invincible 1~9, environ 36 frames | invincible 1~14, environ 27 | au sol 12 -> 9 frames (`bn033_00`, `_02`, `_05` -1), `bn033_07` coupé en 2 + 1 pour finir l'invincibilité frame 14, gravité 1650 -> 2200 (environ 11 frames en l'air au lieu de 14), atterrissage 9 -> 7. Le total vient d'un calcul : **à mesurer en jeu** (frame meter), et le backdash va moins loin |
| Nouveau j.632146D | `UltimateMeteor`, `UltimateMeteor_OD` (nouveaux) | | **Extend** (Extend2 jusqu'au 26/12), **validé en jeu** : 5+(40)+7, actif jusqu'au sol, 25 de recovery, invincible 1~51 puis projectiles, 50 Heat | demandé le 25/12 : « quasi tout pareil » que le j.632146B de Naoto (`UltimateAirAssault` et sa version OD), dont il reprend le déroulé, les vitesses et l'invincibilité (même fiche). Saut arrière et salto **pendant le flash** (`bn022_00` à `_06`, durées des clones de l'Ashura), élan court (`bn433_11` à `_14`), plongeon (`bn433_15` / `_16` en boucle, qui ont la hitbox). After shadow blanche ; voix `bn256` au flash et `bn257` au plongeon (celles de l'Ashura). **Un seul coup, comme Naoto** (demandé : l'entraînement façon Jubei faisait réapparaître Bang derrière l'adversaire) : 900 (600 jugé faiblard, demandé), sans proration (P1 et P2 à 100 %) : les prorations (P1 70 %, P2 75 %) sont sur l'explosion, pour que le plongeon ne la réduise pas (demandé), plaqué au sol en glissade (poussées de Naoto). **À l'atterrissage, touché ou non** : explosion tout de suite, au premier plan (particule du DD au calque 6, plus celle du D→D), 1800 partout si le plongeon a touché, sinon 1000 dans la hitbox de `bn402_09` ; **rebond au sol puis knockdown** (demandé, pas de hard knockdown) ; avec les 4 sceaux, rebond haut (45000, hauteur 60, demandé). Puis recovery **en l'air** : le salto à poil du D→D (`WarpD`, `bn411`, ses habits restent au sol sans exploser), au premier plan et invincible comme le D→D, plus haut et plus lent (25000 au lieu de 20000, gravité 1000). **Avec les 4 sceaux**, Bang redevient libre dès qu'il est rhabillé (`CmnActJumpDown`) ; **sans**, il retombe et atterrit comme après un saut (`CmnActJumpLanding`, demandé). **Dash sur clou** (les bumpers posés par le (j.)214A/B/C/D, `SpecialDashOnlyKugi`) possible dès le début du plongeon et jusqu'à la fin, chute de la recovery comprise, comme au D→D (demandé). **En OD**, si l'explosion touche : 2e explosion 8 frames plus tard (800) qui lance haut, sans tech pendant 200 frames (jusqu'au sol), puis la même recovery ; le finisher du 236236D OD est laissé de côté pour l'instant (demandé). Sceaux non consommés. Chiffres et position de la téléportation choisis par moi : à régler en jeu. Fabriqué par `outils/extend2_bang.py` |
| Overdrive (Fu-Rin-Ka-Zan) : dash au sol annulable en 5A 5B 5C 2A 2B 2C, comme dans CP/CPEX ; bonus de dégâts réduit | `SpecialDash_6`, `OnFrameStep` | dash du FRKZ annulable en 6A 6B 6C 3C 5D 2D 6D, prises, spéciaux, DD (dès le début, `SPDASHCancel`), puis normaux aériens et Shot (`SPDASHCancel2`) ; dégâts x1,2 en OD avec le 3e sceau | fait (ajouté au doc le 25/12) | dash du FRKZ = `SpecialDash_6` quand la variable 9 est à 0 (à 1, c'est le dash sur clou). `ifNot(Mem(9))` + `addWhiffCancelOption` des six normaux juste après `callSubroutine('SPDASHCancel2')`, à la 2e `bn350_01` (frame 9), là où Generations Mod les met (son `SPDASHCancel2`, versions CP/CPEX). Dégâts : `storeValue(Mem(78), 120)` -> 110 dans la subroutine `OnFrameStep` (variable 78 = multiplicateur de dégâts, mis pendant l'OD si le 3e sceau, variable 61, est allumé). 110 et le moment du cancel : mes choix, à régler. Seulement le dash avant au sol (pas `SpecialDash_4`, ni les dashs aériens) |
| Counter Assault : touche plus bas | `NmlAtkDeadAngle` | hitbox 165 à 284 px du sol, rate les persos bas (2A/2B de Taokaka, 2B de Litchi, Kokonoe, Izanami, 3C d'Azrael...) | **Extend** (Extend2 jusqu'au 26/12), **validé en jeu** : hitbox de 90 à 284 px, 5B inchangé | sprite actif `bn201_04ex01` : copie des boîtes de `bn201_04` sous un autre nom, même image (comme les `exNN` du jeu), hitbox 228x119 -> 228x194. Calcul sur les 1574 sprites des 2A/2B/2C/3C des 36 persos, à 100-250 px : touché 92,6 % -> 98,9 % |
| Chope au sol : envoie plus haut et plus loin (corrige la chope vers l'extérieur quand Bang est dans le coin) ; chope en l'air : knockdown plus long | `ThrowExe`, `BackThrowExe`, `AirThrowExe` | sol : coup de pied `hitAirPushbackX` 56000, `hitAirPushbackY` 12000 ; air : `untechDuration` 49, `groundSlideUntech` 30 | sol : 64000 et 20000 (avant et arrière) ; air : 65 et 40 | mes chiffres (Generations n'a pas de version qui fasse ça : CS1 et CSEX ont d'autres réglages, pas plus hauts). Le bug du coin n'est pas reproduit : à vérifier en jeu que la chope avant dans le coin envoie bien vers l'extérieur |
| FRKZ : dégâts trop hauts (synopsis) | `callSubroutine('SpecialDashOnlyKugi')`, variable 137 | | pas fait | pas de chiffre dans le doc |

## Ragna (`scr_rg.bin`)

Fait le 25/12/2026 par `outils/extend_ragna.py` (appelé par `extend.py`), en texte avec `texte.py` : bbscript ne redonne
pas le script de Ragna à l'identique. Dans Extend (sha256 `55f60139…`, j.D ajouté le 26/12). Vérifié hors jeu :
aller-retour texte, `scr-check` (312 states, deux de plus), tests du fork sur les archives refaites (0 échec). **Rien n'est
vérifié en jeu.** Texte à modifier à la main : `D:\_bbcf_30\scripts_texte\rg\scr_rg.txt` (`recompiler.ps1` le prend).

| Point du doc | State | Jeu | Extend | Comment c'est fait |
|---|---|---|---|---|
| Santé 10000 -> 10500 | `MatchInit` | 10000 | 10500 | `health` ; le `health(13000)` plus bas (autre mode) n'est pas touché |
| 2A : startup 6 au lieu de 7 | `NmlAtk2A` | 7 | 6 | `rg230_00` 4 -> 3 frames |
| 5B : jump cancel au hit et en garde | `NmlAtk5B` | non | oui | `enableJumpCancel(1)` (14078) dans `upon(0)` |
| 6D : lance au sol comme dans CPEX | `NmlAtk6D` | crumple (`groundHitAction` 2), untech 25 | lance (10), untech 30 | valeurs de `NmlAtk6DCPEX` (Generations) ; le reste du 6D de CF est gardé, dont `hitAirPushbackX` 12000 que CPEX n'a pas |
| 214B : le 1er coup au sol fait un ground bounce, comme dans CPEX | `MidAssault` | pousse (X 10000, Y 15000) | ground bounce | branche CPEX de Generations (`var 11` = 7) : `hitAirPushbackX` 8000, `hitGravity` 0, `groundBounceCount` 1, `hitAirPushbackY` -46000, `groundBounceHeight` 50. Crumple sur un adversaire au sol, comme avant (et comme CPEX) |
| Nouveau j.214A : Belial Edge de CPEX | `BelialEdge` (nouveau) | | | `AirAssaultCPEX` de Generations renommé, lu dans le zip de Generations à chaque construction (rien de Generations dans ce dépôt) ; `registerMove` copié du j.214C, avec A. Sprites `rg411_*` déjà dans `char_rg_col.pac` du jeu |
| (j.)623D : invincible, P1 comme le (j.)623C | `AntiAirD`, `Air_AntiAirD` | pas d'invincibilité, pas de `proration1` | invincible jusqu'au 1er actif (`rg402_10`), P1 60 | comme le 623C : `enableInvuln(1)` dans `upon(0)`, `enableInvuln(0)` après `HitCancel('AntiAir2nd')` ; `proration1(60)` |
| j.214C : overhead | `AirAssault` | pas de `hitOverhead` | overhead | `hitOverhead(2)` (11036) |
| j.D (ajouté au doc le 26/12) : startup 12 hors OD, plus de hitstun, recovery 20 -> 16 dans un saut, pour des boucles de j.D ; pas de baisse de dégâts quand il revient dans un combo | `NmlAtkAIR5D` | startup 13 (11 en OD), recovery 20, hitstun 17 (niveau 3), untech 22 (36 en OD), aucun `SameMoveProration` | startup 12 (OD inchangé), recovery 16, hitstun 20, untech 28 (36 en OD), `SameMoveProration(-1)` | `rg253_00` 3 -> 2 (en OD, `SpriteCall('', 2, 2, 58)` lui donne déjà 2 frames : **[déduit]**) ; `rg253_08` à `_11` 3 -> 2. Hitstun et untech : **mes chiffres**, pas dans le doc. `SameMoveProration(-1)` (11089) coupe la baisse de dégâts du même coup répété, comme le jeu pour les spéciaux (sous-routine `Skill_kyoutuu` de Hakumen) ; le j.D n'en réglait aucune, donc valeur par défaut du jeu : **à vérifier en jeu** qu'il y en avait une (dégâts du 2e j.D d'un combo) |
| Overdrive façon Strive : un spécial s'annule en spécial, en dash ou en air dash | au sol : `Shot`, `Assault2nd`, `AirAssault2nd` ; en l'air : `AntiAir3rdTate`, `AntiAir3rdYoko`, `MidAssault2nd`, `JumpAssault`, `AirJumpAssault`, `BelialEdge` ; `ShortAirDash` (nouveau) | en Overdrive, `Assault2nd` et `AirAssault2nd` s'annulent déjà en `ShortDash` | au contact (hit ou garde), en Overdrive : spécial, et dash au sol ou air dash en l'air | `upon(10)` puis `if(2, 110)` : `enableSpecialCancel(1)` et `addChainCancelOption('ShortDash')` ou `('ShortAirDash')`, comme le 5D de Ragna en Overdrive. `ShortDash` = petit dash d'Overdrive de Ragna, move de suite sur 66 (`moveInput(218)` : la table de bbscript est décalée d'un cran, 218 = 66). `ShortAirDash` : state neuf enregistré pareil, en l'air (idée de l'utilisateur ; `CmnActAirFDash` n'est pas un move du script) : sprites `rg035` de l'air dash, 3 frames, 15 frames à 27000 sans gravité, 4 de recovery, puis chute libre ; consomme l'air dash. Mes chiffres. « La suite, ou le move s'il n'en a pas » : les moves qui ont une suite (623C/D, `AntiAir2nd`, 214A, 214B, j.214C) n'ont rien ; `Oiuchi` touche par `OiuchiExe`, déjà annulable. Si l'air dash ne marche pas en jeu : le retirer (demandé) |

## Azrael (`scr_az.bin`)

Fait le 25/12/2026 par `outils/extend_azrael.py` (appelé par `extend.py`), comme Ragna. Même `scr_az.bin` dans Extend et
Extend (sha256 `fb3a1e0d…`). Vérifié hors jeu : aller-retour texte, `scr-check` (261 states, quatre de plus), tests du fork
(0 échec). **Rien n'est vérifié en jeu.** Texte : `D:\_bbcf_30\scripts_texte\az\scr_az.txt`.

| Point du doc | State | Jeu | Extend | Comment c'est fait |
|---|---|---|---|---|
| 6A : invincible tête et corps (comme Slayer) | `NmlAtk6A` | invincible corps, de `az210_02` (frame 7) au 3e `az210_05` (frame 25) | tête et corps, même fenêtre | `SpecificInvincibility(1, 1, 0, 0, 0)` au lieu de `(0, 1, 0, 0, 0)`. Fenêtre gardée : à avancer à la frame 1 si « comme Slayer » le demande |
| j.2C : hard knockdown au hit en l'air | `NmlAtkAIR2C` | non | 24 frames | `hardKnockdownDuration(1)`, avant les subroutines `HomingCancel` et `BoostCancel` (elles gardent la main) |
| 214B : retour à CF1 | `ShotAtemi` | P1 70, `haltMomentum` au guard point | P1 80, pas de `haltMomentum` | branche `var 11` = 8 (CF1) de Generations : le reste est pareil en CF1 et CF2 |
| 623B : retour à CF1 | `Dunk` | | | remplacé par `DunkCF1` de Generations (lu dans le zip à chaque construction) : 3 frames de startup en moins (`az409_00`, `_01`, `_04` 3 -> 2), hard knockdown au lieu du ground bounce sur le dernier coup, pas de `hitAirPushbackX` 10000 |
| Nouveau j.214B : Napalm Death (commande choisie par l'utilisateur, d'abord j.214C), la plongée du Panzer Strike (623B) avec le rebond de CF2 | `NapalmDeath` (nouveau) | | ground bounce 35 (CF2), 50 en Overdrive | la plongée du `Dunk` du jeu (CF2) depuis l'air : démarrage = la partie en l'air du `Dunk`, `az409_07` à `_13` (18 frames : `_08` et `_09` à 3 frames au lieu de 2, demandé ; élan vers le haut 30000 avec une gravité de 2000 (demandé), à la place de celui de l'uppercut ; avant vers l'avant possible), puis `az409_14` / `_15` en boucle (hitbox) à X 10000, Y -38000 jusqu'au sol ; à l'atterrissage `az409_16` (hitbox, 1000, lance : ne touche que si la plongée a raté, comme le `Dunk`) et 30 frames de recovery. Réglages du coup de la plongée du `Dunk` de CF2 : 1000, P1 80, untech 60, spike (`hitAirPushbackY` -80000), `groundBounceCount` 1, `groundBounceHeight` 35 ; en Overdrive (`if(2, 110)`) 50, mon chiffre. Le rebond selon la hauteur a été retiré (demandé). `registerMove` du 214C (`Shinkyaku`) en l'air avec B (`moveInput(13)`) au lieu de C. Le 623B au sol reste celui de CF1 |
| Nouveau j.214C : Sentinel Dump en l'air, la 1re version de Napalm Death (demandé ; d'abord en j.22C) | `Air_Shinkyaku` (nouveau) | | rebond selon la hauteur, 22 frames de recovery | la chute du 214C (`Shinkyaku`, `az406_05` à `_09`) depuis l'air puis son atterrissage : c'est l'objet `az406_dummy` posé à l'atterrissage qui touche (600, comme le 214C ; les sprites de la chute n'ont pas de hitbox). `hitAirPushbackY` de l'objet selon la hauteur de départ (variable 23 dans la variable 67) : sous 100000, 16000 ; au-dessus de 200000, 30000 ; entre les deux, celui du jeu ; pas sous boost (variable 4). Recovery à l'atterrissage 22 frames au lieu de 10 (`az406_12` 4, `_13` 6, `_14` 8 ; demandé). Mes chiffres pour les rebonds. `registerMove` du 214C en l'air |
| Nouveau j.236236D : Sidewinder, le coup de poing aérien de l'Exceed Accel, avec wallbounce | `Sidewinder`, `Sidewinder_OD` (nouveaux) | | Distortion Drive aérien, 50 Heat : 2400, P1 70, minimum 35 %, wallbounce (`airHitAction` / `groundHitAction` 12, `wallBounceSpeed` 30, untech 60) ; startup 19 environ (flash frame 4), invincible jusqu'à la frame 18 | les sprites du coup de poing de l'Exceed Accel (`BurstDDAdd`, `az440_11` à `_21`) et son effet `BrustDD_SlashEff3`. Dans l'Exceed Accel, Azrael apparaît de l'autre côté de l'adversaire et frappe derrière lui (hitbox d'`az440_17` derrière, l'effet se retourne lui-même) : `flipSprite()` au début pour que le coup parte vers l'adversaire, `faceOpponent()` en retombant. Élan 40000 vers l'adversaire pendant 6 frames (l'Exceed Accel : 30000, il commence collé). Flash, Heat et objet `EMB` du 236236D au sol (`SuperPunch`), atterrissage de l'Exceed Accel (16 frames). Version Overdrive (demandée) : seulement plus de dégâts, 2950 et minimum 40 %, dans le même rapport que le 236236D au sol (3000 et 35 %, OD 3700 et 40 %) ; `registerMove` avec 12417. `registerMove` du 236236D au sol avec 8193 (en l'air). Mes chiffres : dégâts, élan, wallbounce |
| Overdrive : backdash annulable en saut | `CmnActBDash` | non | oui | `if(2, 110)` -> `enableJump(1)` dans `upon(0)` : saut possible dès la 1re frame du backdash |
| Overdrive : normaux annulables en dash avant ou arrière | 15 normaux au sol (5A à 3D, `Atk5B_2nd`) | non | au contact (hit ou garde) | `upon(10)` puis `if(2, 110)` : `enableFDash(1)`, `enableBDash(1)` (13003, 13006 : les mêmes que les states neutres de Bang). Les 6 `upon(10)` déjà là reçoivent les lignes |

## Jubei (`scr_jb.bin`)

Fait le 26/12/2026 par `outils/extend_jubei.py` (appelé par `extend.py`), comme Ragna et Azrael. Dans Extend (sha256
`c514692a…`). Vérifié hors jeu : aller-retour texte, `scr-check` (225 states), tests du fork
(0 échec). **Rien n'est vérifié en jeu.** Texte : `D:\_bbcf_30\scripts_texte\jb\scr_jb.txt`.

| Point du doc | State | Jeu | Extend | Comment c'est fait |
|---|---|---|---|---|
| Santé 11000 -> 11500 (compense un peu son passif) | `MatchInit` | 11000 | 11500 | `health` |
| 6A : pare aussi les coups hauts | `NmlAtk6A` | guard point (frames 3 à 14) qui laisse passer overheads et lows (`suporArmorOverhead(0)`, `superArmorLow(0)`) : il ne pare que les mids, pas seulement les lows comme le dit le doc | pare overheads, mids et lows ; pas les imparables | les deux lignes retirées. Sens de ces réglages vérifié sur Hakumen : son 5D (pare hauts et mids) met `superArmorLow(0)`, son 2D (pare bas et mids) `suporArmorOverhead(0)`. **À confirmer en jeu** : que le 6A pare maintenant un saut (overhead) et un 2B (low) |
| 2A : startup 6 | `NmlAtk2A` | 7 | 6 | premier `jb230_00` 2 -> 1 frame |
| j.236D / j.214D : invincible aux projectiles frames 4 à 18 | `AirMoveFront`, `AirMoveBack` | pas d'invincibilité | projectiles, frames 4 à 18 | `enableInvuln(1)` et `SpecificInvincibility(0, 0, 0, 1, 0)` à `jb408_01` (frame 4), `jb408_04` (17 à 20) coupé en 2 + 2 avec `enableInvuln(0)` au milieu |
| 236236D : invincible à tout frames 1 à 24, vrai reversal | `UltimateAssault`, `UltimateAssault_OD` | rien avant le flash (frame 12) ; invincible au flash, puis projectiles seulement à `jb431_07`, juste avant la ruée (`jb431_09`, 12 frames, la hitbox), jusqu'à `jb431_23` | invincible à tout de la frame 1 à la fin de la ruée | `enableInvuln(1)` et `SpecificInvincibility(1, 1, 1, 1, 1)` à `jb431_00`, la ligne « projectiles seulement » retirée. 11 frames avant le flash, le flash, puis les 12 de la ruée = 24, si la pose pendant le flash (`jb431_04` à `_08`) ne compte pas, comme dans les frame data : **[déduit], à mesurer en jeu** |

## Naoto (`scr_nt.bin`)

Section ajoutée au doc le 26/12/2026 (« il est déjà bien équilibré, on lui donne juste plus d'outils, inspirés de
BBTAG »). Fait le 26/12 par `outils/extend_naoto.py`, comme Ragna. Dans Extend (sha256 `1cab1e87…`, 263 states) avec
`char_nt_col.pac` (deux sprites copiés). Vérifié hors jeu : aller-retour texte, `scr-check`, tests du fork (0 échec).
**Rien n'est vérifié en jeu.** Texte : `D:\_bbcf_30\scripts_texte\nt\scr_nt.txt`.

| Point du doc | State | Jeu | Extend | Comment c'est fait |
|---|---|---|---|---|
| Nouveau j.4C : le coup de pied du 6C en l'air, avec comme dans BBTAG une petite hitbox devant pour combo | `NmlAtkAIR4C` (nouveau, 780) | | 800, niveau 4, untech 30, hitstun 25 (ceux du 6C), startup 9 | sprites du 6C à partir de `nt212_04`, sans son saut ; le 6C touche au-dessus et derrière Naoto, donc `nt212_07ex01` et `_08ex01` (boîtes copiées) remplacent leur hitbox la plus reculée par une boîte de 100 x 160 devant lui (-100,-280). Startup, durées et boîte : **mes chiffres**, à comparer à BBTAG (« Edit boxes » pour la boîte) |
| Nouveau j.2C : le coup de pied qui met au sol d'Inferno Divider, en normal ; pas de knockdown au hit au sol | `NmlAtkAIR2C` (nouveau, 778) | | 900 (comme le j.C ; 1000 dans `AntiAir2nd`), niveau 4, poussé vers le bas, untech 40, startup 10 | sprites `nt406` de `AntiAir2nd` sans ses vitesses (il suit le saut) ni son `groundHitAction(17)` (réaction normale au sol). j.A et j.B s'y annulent, comme en j.C |
| Overdrive : le j.2C fait un ground bounce | `NmlAtkAIR2C` | | ground bounce 30 en OD | `groundBounceCount(1)`, `groundBounceHeight(30)` sous `if(2, 110)` ; hauteur : **mon chiffre** |
| j.632146B renforcé s'il est fait après un air dash : ground bounce pour continuer, façon Bandit Bringer | `UltimateAirAssault`, `UltimateAirAssaultOD` | plaque au sol et fait glisser | ground bounce 40 si le state d'avant est l'air dash (avant ou arrière) | `checkPreviousStateName('CmnActAirFDash')` puis `CmnActAirBDash`, `if(2, 0)` (comme `AntiAir2nd` lit l'état d'avant). « Après un air dash » compris comme « en annulant l'air dash » : **à confirmer** ; hauteur 40 : **mon chiffre** ; que le rebond l'emporte sur la glissade (`groundSlideUntech(20)`) : **[déduit], à vérifier en jeu** |

## Système

| Point du doc | Extend | Comment, ou piste |
|---|---|---|
| Burst en blockstun | règle `blockstun_burst = 1` dans le `extend.ini` d'Extend ; codée dans le fork (non commitée, pas compilée, tests du fork passés) | **Les scripts du jeu n'ont rien de tel** (vérifié le 25/12/2026 : le texte `BarrierBurst` n'apparaît dans aucun `char_*_scr.pac` du jeu, persos, boss et `e0` compris). Les states `BarrierBurst` / `BarrierBurstAir` et les objets `BarrierBurstLvl1/2/3` (seuils sur la variable 136 : 5000, 10000) viennent de Generations, chez 12 persos (ar bn ca ha jn lc no ny rc rg tg tk). Routine du burst : `0x5B9CA0`. 1 = burst en tenant A+B+D, B+C+D ou A+C+D en garde ; 0 = jeu de base. Le burst se décide en 0x5B6E20 (0x5B9CA0 gère le state une fois lancé) : le jeu demande A+B+C+D puis exige le hitstun. En blockstun A+B+C+D lance déjà l'Overdrive, vérifié avant le burst. La règle : en blockstun, D plus exactement deux de A, B, C (pressés dans les 5 dernières images) lancent le burst, au sol et en l'air ; A+B+C+D reste l'Overdrive. Risque : A+B+D une image avant C donne le burst au lieu de l'Overdrive |
| Burst plus gros | fait | hitbox de `vrdmy_burst` (le sprite de `BurstObj`) x1,2 autour de son centre : `col_e0\vrdmy_burst.jonbin` dans la version. Ce sprite sert peut-être à d'autres bursts |
| Burst ne bloque plus Active Flow, remet juste sa progression à zéro | règle `burst_active_flow = 1` dans le `extend.ini` ; codée dans le fork (non commitée, pas compilée) | 1 (ou yes) = Extend, 0 (ou no) = CF2.0. Partir de `0x5B9CA0` et des paramètres Active Flow (0x1CC à 0x1CE). À chaque burst le jeu remet Active Flow à zéro puis l'interdit pour le round ; la règle retire seulement l'interdiction. Un burst pendant un Active Flow en cours y met toujours fin (la remise à zéro coupe sa durée) |
| Instant block en l'air rend une action | fait dans Extend (`extend.ini` : `air_ib_options = 1`), actif une fois la DLL du fork compilée avec le patch (non commité) | **Trouvé dans l'exe le 25/12/2026** : la résolution des coups (`Hit_Process`, 0x578900) décide l'IB sur une garde : frames depuis l'entrée de garde (`+0x5AC4`) ≤ 7, ou l'option « Instant Block » du mannequin de training. Elle marque le perso qui garde (bit 0x8000000 de `+0x25C`, en 0x578C02), puis remet `+0x5AC4` à 9999. Aucune variable de script ne lit ce bit (il sert au compteur de trophées « GIRIGIRI GUARD » et à la voix d'IB), donc pas de solution par script seul. Patch mis dans le fork (`SystemRules.cpp`, tests du fork passés) : règle `air_ib_options = 1` de `extend.ini` (`SystemRules`), qui saute vers 10 lignes du mod en 0x578C02 tant qu'elle est à 1 : en l'air (`+0x26C` > 0), elle rend ce que rendent `ResetAirJumpCount` et `ResetAirDashCount` (`+0x227C` = `+0x51E8`, `+0x2280` = `+0x51EC`), comme le tech. Tourne dans la logique du jeu, donc compatible rollback. **À vérifier en jeu** : IB en l'air puis double saut et air dash, rien au sol, rien sur une garde normale |
| Air tech rend les options aériennes | fait dans Extend (`extend.ini` : `air_tech_options = 1`), actif une fois la DLL du fork compilée | Jusqu'au 25/12/2026 dans les scripts des 36 persos (`ResetAirJumpCount` 22000 et `ResetAirDashCount` 22002 au début de `CmnActUkemiAirF/B/N`), retiré à la demande au profit de la règle. **À vérifier en jeu** : double saut et air dash après un tech, et que ça ne donne pas plus que d'habitude. Règle du fork `air_tech_options = 1` (`extend.ini`), même effet pris dans l'exe : la fonction de tech (0x5B8EC0) choisit le tech aérien en 0x5B961C, le mod y rend double saut et air dash avant l'aiguillage vers `CmnActUkemiAirF/B/N`. Dans le fork, non commitée, à compiler ; tests du fork passés. |
| Proximity guard plus courte | règle `proximity_guard = extend` dans le `extend.ini` ; codée dans le fork (non commitée, pas compilée) | jeu : 400000 (400 pixels ; 1000 = 1 pixel, murs à ±1865 pixels), comparé en largeur et en hauteur ; la règle met le même nombre dans les deux. `extend` = 300000 (300 pixels), proposé par la session du fork, validé par l'utilisateur le 25/12/2026 (un nombre dans `SystemRules.cpp`). Valeurs : `default`, `extend`, un nombre, 0 / négatif / vide = désactivée |
| Crush Trigger +2 sur Barrier, annulable en spéciaux | fait, 36 persos | `enableSpecialCancel(1)` (14079) après `crushTrigger`. Le Crush Trigger est le même chez tous (1 frame active, 25 de recovery, blockstun 24 : -1). Dans son `upon[61]` (garde adverse) : si `SLOT_127` (« l'adversaire fait une Barrier », **[déduit]**), blockstun 27 = +2 si la Barrier ne change pas le blockstun. **À mesurer en jeu** : CT en garde Barrier (+2 voulu) et en garde normale (-1, inchangé) |

« De chaque perso » : `extend.py` fait le même changement dans les 36 scripts (les `boss_*` ne sont pas touchés).

## Modifier à la main

- En jeu, overlay du fork, « Moves » : frames des sprites, dégâts, niveau, proration, hitstun... (« + » pour une valeur
  non écrite), et depuis le 25/12 **« Edit invincibility »** : frames de début et de fin, rien / invincible / guard point,
  tête, corps, pieds, projectile, choper. « Save as a version » écrit le tout dans une nouvelle version.
- En texte : `D:\_bbcf_30\scripts_texte` (Bang version Extend et `e0` en `.bbs`, `recompiler.ps1`, voir son `LISEZMOI.md`).
  Hors de ce dépôt : ce sont les scripts du jeu.

## Questions pour l'utilisateur

1. ~~6C : au whiff seulement ?~~ Réglé le 25/12 : toujours.
2. 2B : hitstun et untech +2 (fait), ou vraiment le niveau 4 (la garde change aussi) ?
3. ~~5A au hit seulement ?~~ Réglé le 25/12 : 5A > 2A au hit et en garde.
4. ~~Counter Assault et 5B partagent leurs sprites~~ Réglé : le Counter Assault a son propre sprite de boîtes, 5B ne change pas.
5. Nouveau super : déroulé de Naoto, salto pendant le flash, un coup comme Naoto, explosion toujours puis rebond et knockdown, recovery en l'air en salto du D→D, 2e explosion en OD, libre en chute avec les sceaux (demandés). Restent mes chiffres : dégâts (plongeon 900, prorations sur l'explosion, explosion 1800 ou 1000, 2e explosion OD 800), hauteur du rebond (30), hauteur du salto, sceaux gardés ou consommés. Minimum de dégâts de tout le super : 35 % en normal, 30 % en OD (40 au départ, demandé ; Naoto : 40, et 30 en OD). Dégâts calculés (scaling BBCF tel que je le comprends, sans guts ni défense, à vérifier en training) : raw 2700 (Naoto 1800), 1620 à 60 % de scaling (Naoto 1080), 1080 à 40 % (Naoto 720), 945 en fin de combo (Naoto 720) ; OD raw 3500 (Naoto OD 3050), 1110 en fin de combo (Naoto OD 1050).
6. Backdash : 27 frames en tout, distance plus courte : à régler après mesure ?
7. Ragna, Overdrive : annulable seulement au contact (hit ou garde) et seulement la dernière partie de chaque spécial ;
   dash au sol `ShortDash`, air dash `ShortAirDash` (mes chiffres). Un spécial peut s'annuler en lui-même (Dead Spike en
   Dead Spike...) : à surveiller en jeu.
8. Ragna, 6D : garder le `hitAirPushbackX` 12000 de CF (fait) ou prendre celui de CPEX (aucun) pour la trajectoire du lancer ?
9. Azrael, 6A : invincibilité tête et corps dès la frame 1 (comme le 6P de Slayer), ou garder la fenêtre du jeu (7 à 25, fait) ?
10. Azrael, Napalm Death : élan et rebond en Overdrive (50) à régler en jeu ; Sentinel Dump en l'air (j.214C) : recovery de 22 frames à confirmer ; chopes de Bang : chiffres à régler la recovery d'atterrissage du `Dunk` (30 frames) convient-elle ? le dash de l'Overdrive part-il au whiff aussi (fait : au contact seulement) ?

11. Jubei, 6A : le jeu ne parait que les mids (pas les lows comme le dit le doc). Extend lui fait parer overheads, mids et lows : est-ce bien ce qui est voulu ?

12. Naoto, j.632146B renforcé « après un air dash » : seulement en annulant l'air dash (fait), ou à tout moment après un air dash dans le même saut (air dash, j.B, super) ?

## Ordre conseillé

1. Les tests en jeu du mod (voir REPRENDRE.md), et la version Extend (liste dans REPRENDRE.md).
2. Régler en jeu ce qui ne va pas (overlay ou `scripts_texte`), puis reporter les valeurs dans `extend.py`.
3. Tester le FRKZ (le super j.632146D et le Counter Assault sont validés).
4. Tester Ragna et Azrael (listes dans REPRENDRE.md).
5. Compiler le fork et essayer les règles système en jeu (proximity guard `extend` : 300 pixels, validé), puis les autres persos quand le doc les décrit.
