# Balance: from the Google Doc to the scripts

Source of truth: [Blazblue Centralfiction 3.0/Extend - Mod Docs](https://docs.google.com/document/d/1I3phkCE-CxIcf97rBvCSqke_vjtNMyZ7kQusJxgMrpQ/edit).
Read on 2026-12-24, reread on 2026-12-25 (Bang lines, Ragna and Azrael sections added) and 2026-12-26 (Ragna j.D,
Naoto). Reread the doc before coding: it changes. This file only says how each item is done.

**Start from the game's scripts** (`data\Char\char_bn_scr.pac`), not from the Generations mod's. The "current" values
below come from Generations with `var 11` = 9. Checked on 2026-12-25 against the game's script (build 11073075,
`scr_bn.bin` sha256 `448fff39…`): 5B, 3C and j.D are identical. Then every state Extend touches was reread in the
game's script (tables below, "Game" column).

Demo: Bang, Ragna, Azrael, Hazama, Jubei, Naoto, Tsubaki, Mai (`bn rg az hz jb nt tb ma`). Bang, Ragna, Azrael, Jubei
and Naoto are written so far. The author's dream: Sol Badguy as a new character, a separate project.

Levels: **A** is done in the overlay ("Moves", "Edit boxes"), **B** needs the script edited as text and recompiled
(new commands), **C** needs code in the mod (BBCF.exe).

Marks: **[inferred]** = deduced from the scripts or the exe, not seen in game. "Requested" = asked for by the author.
"Our numbers" = values the doc does not give, picked while writing, to tune in game.

## Bang (`scr_bn.bin`)

**Extend version** (2026-12-25): `outils/extend.py` builds it from the game, installed in
`BBCF_IM\ScriptVersions\Extend`. A single version since 2026-12-26: Extend2 (the new super and the Counter Assault)
was merged into it, as requested. Checked outside the game: `scr-check`, `scr-diff` (14 Bang states changed, nothing
else), the fork's tests on the rebuilt archives (0 failures), the move card. **Only the two items marked "validated"
are checked in game.** What the move card gives afterwards: "Extend" column.

| Doc item | State | Game | Extend | How it is done |
|---|---|---|---|---|
| 5A: gatling into 2A, counts as a 2A | `NmlAtk5A`, `NmlAtk2A` | no 2A | done, on hit and on block | `addChainCancelOption('NmlAtk2A')` (14069) in the 5A's upon[0], like its other gatlings (on hit only with `HitCancel` 14080 until 2026-12-25; on block too, requested). In the 2A, `addChainCancelOption('NmlAtk2A')` wrapped in `checkPreviousStateName('NmlAtk5A')` / `ifNot(SLOT_0)`: no 2A > 2A after a 5A. **[inferred]** that the previous-state test works in upon[0] (Arakune's 6B does it after a sprite): in game, 5A > 2A > 2A must be refused, 2A > 2A and 5A > 2A accepted |
| 5B: 3 active frames, -4 | `NmlAtk5B` | 9 / 2 / 21, -6 | 9 / 3 / 18, -4 | sprites: `bn201_04` 2 -> 3, the second `bn201_04` 2 -> 1, `bn201_05` and `bn201_06` 4 -> 3 |
| 2B: higher level in combos | `NmlAtk2B` | hitstun 17, untech 20 | hitstun 19, untech 22 | the next level's hitstun and untech (+2 each), blockstun 16 unchanged. `hitstunDuration` (9154) added, `untechDuration` 20 -> 22 |
| 6C: 20 landing frames instead of 27 | `NmlAtk6C` | 14 / 3 / 42, -26 | 14 / 3 / 35, -19 | **in every case** (author's answer, 2026-12-25): `bn212_15` to `bn212_21` shortened by 7 frames |
| 3C: P2 94 -> 90 | `NmlAtk3C` | 94 (level 5 default) | 90 | `proration2` (9286) added |
| 5D: head invincible 12 to 22 | `NmlAtk5D` | guard point 4~13 | **removed on 2026-12-25 (requested)**: the game's 5D | was: at `bn203_05` (frame 14), `enableInvuln` stays at 1, `invulnType(0)`, `SpecificInvincibility(1,0,0,0,0)`; `enableInvuln(0)` at `bn203_10` (frame 23). Frames 12 and 13 keep the guard point |
| j.D: startup 20 | `NmlAtkAIR5D` | 22 | 20 | `bn253_05` 3 -> 2, `bn253_06` 2 -> 1, after the guard point (4~12, unchanged) |
| j.623B: wall bounce on CH | `Strike_Air` | | 9348 = 0 | the OD version writes `9346 = 0` and `9362 = 0`; their counter hit versions are 9348 and 9363, and 9363 is already 0 in the game. **[inferred]**: to check in game (CH near a wall and midscreen) |
| Backdash: invincible 1 to 14, lasts 27 | `CmnActBDash` | invincible 1~9, about 36 frames | invincible 1~14, about 27 | on the ground 12 -> 9 frames (`bn033_00`, `_02`, `_05` -1), `bn033_07` split into 2 + 1 so invincibility ends on frame 14, gravity 1650 -> 2200 (about 11 airborne frames instead of 14), landing 9 -> 7. The total is computed: **to measure in game** (frame meter), and the backdash travels less |
| New j.632146D | `UltimateMeteor`, `UltimateMeteor_OD` (new) | | **Extend** (Extend2 until 2026-12-26), **validated in game**: 5+(40)+7, active until landing, 25 recovery, invincible 1~51 then projectile invincible, 50 Heat | requested on 2026-12-25: "almost exactly like" Naoto's j.632146B (`UltimateAirAssault` and its OD version), whose sequence, speeds and invincibility it reuses (same move card). Back jump and flip **during the flash** (`bn022_00` to `_06`, durations of the Ashura clones), short wind-up (`bn433_11` to `_14`), dive (`bn433_15` / `_16` looping, they carry the hitbox). White after-shadow; voice `bn256` on the flash and `bn257` on the dive (the Ashura's). **A single hit, like Naoto** (requested: the Jubei-style carry made Bang reappear behind the opponent): 900 (600 felt weak, requested), no proration (P1 and P2 at 100%): the prorations (P1 70%, P2 75%) are on the explosion, so the dive does not scale it (requested), slammed to the ground with a slide (Naoto's pushbacks). **On landing, hit or not**: explosion right away, in the foreground (the DD particle on layer 6, plus the D→D one), 1800 everywhere if the dive hit, otherwise 1000 in `bn402_09`'s hitbox; **ground bounce then knockdown** (requested, not a hard knockdown); with the 4 seals, high bounce (45000, height 60, requested). Then an **airborne** recovery: the D→D's naked flip (`WarpD`, `bn411`, his clothes stay on the ground without exploding), in the foreground and invincible like the D→D, higher and slower (25000 instead of 20000, gravity 1000). **With the 4 seals**, Bang is free again as soon as he is dressed (`CmnActJumpDown`); **without**, he falls and lands like after a jump (`CmnActJumpLanding`, requested). **Dash off a nail** (the bumpers placed by (j.)214A/B/C/D, `SpecialDashOnlyKugi`) possible from the start of the dive to the end, recovery fall included, like the D→D (requested). **In OD**, if the explosion hits: a second explosion 8 frames later (800) that launches high, no tech for 200 frames (until the ground), then the same recovery; the OD 236236D finisher is left aside for now (requested). Seals are not consumed. Numbers and teleport position are our numbers: to tune in game. Built by `outils/extend2_bang.py` |
| Overdrive (Fu-Rin-Ka-Zan): ground dash cancellable into 5A 5B 5C 2A 2B 2C, as in CP/CPEX; damage bonus lowered | `SpecialDash_6`, `OnFrameStep` | FRKZ dash cancellable into 6A 6B 6C 3C 5D 2D 6D, throws, specials, DDs (from the start, `SPDASHCancel`), then air normals and Shot (`SPDASHCancel2`); damage x1.2 in OD with the 3rd seal | done (added to the doc on 2026-12-25) | FRKZ dash = `SpecialDash_6` when variable 9 is 0 (at 1, it is the nail dash). `ifNot(Mem(9))` + `addWhiffCancelOption` for the six normals right after `callSubroutine('SPDASHCancel2')`, at the second `bn350_01` (frame 9), where Generations Mod puts them (its `SPDASHCancel2`, CP/CPEX versions). Damage: `storeValue(Mem(78), 120)` -> 110 in the `OnFrameStep` subroutine (variable 78 = damage multiplier, set during OD when the 3rd seal, variable 61, is lit). 110 and the cancel timing: our numbers. Only the forward ground dash (not `SpecialDash_4`, nor the air dashes) |
| Counter Assault: hits lower | `NmlAtkDeadAngle` | hitbox 165 to 284 px above the ground, misses low characters (Taokaka 2A/2B, Litchi 2B, Kokonoe, Izanami, Azrael 3C...) | **Extend** (Extend2 until 2026-12-26), **validated in game**: hitbox from 90 to 284 px, 5B unchanged | active sprite `bn201_04ex01`: a copy of `bn201_04`'s boxes under another name, same image (like the game's `exNN`), hitbox 228x119 -> 228x194. Computed on the 1574 sprites of the 36 characters' 2A/2B/2C/3C, at 100-250 px: hit rate 92.6% -> 98.9% |
| Ground throw: sends higher and farther (fixes the throw sending outwards when Bang is cornered); air throw: longer knockdown | `ThrowExe`, `BackThrowExe`, `AirThrowExe` | ground: kick `hitAirPushbackX` 56000, `hitAirPushbackY` 12000; air: `untechDuration` 49, `groundSlideUntech` 30 | ground: 58000 and 13000 (forward and back); air: 65 and 40 | ground: the author's numbers on 2026-12-26, a slight correction of ours (64000 and 20000); air: our numbers, approved by the author ("the air throw is nice"). Generations has no version that does this: CS1 and CSEX have other settings, not higher. The corner bug is not reproduced: check in game that the forward throw in the corner sends outwards |
| FRKZ: damage too high (synopsis) | `callSubroutine('SpecialDashOnlyKugi')`, variable 137 | | not done | no number in the doc |

## Ragna (`scr_rg.bin`)

Done on 2026-12-25 by `outils/extend_ragna.py` (called by `extend.py`), as text with `texte.py` (notes repository):
bbscript does not give Ragna's script back byte for byte. In Extend (sha256 `05ccd089…`, j.D added and tuned on 2026-12-26).
Checked outside the game: text round trip, `scr-check` (312 states, two more), the fork's tests on the rebuilt
archives (0 failures). **Nothing is checked in game.** Text to edit by hand: local `scripts_texte\rg\scr_rg.txt`
(game script, not in this repository; `recompiler.ps1` takes it).

| Doc item | State | Game | Extend | How it is done |
|---|---|---|---|---|
| Health 10000 -> 10500 | `MatchInit` | 10000 | 10500 | `health`; the `health(13000)` further down (another mode) is untouched |
| 2A: startup 6 instead of 7 | `NmlAtk2A` | 7 | 6 | `rg230_00` 4 -> 3 frames |
| 5B: jump cancel on hit and on block | `NmlAtk5B` | no | yes | `enableJumpCancel(1)` (14078) in `upon(0)` |
| 6D: launches on the ground as in CPEX | `NmlAtk6D` | crumple (`groundHitAction` 2), untech 25 | launch (10), untech 30 | values from `NmlAtk6DCPEX` (Generations); the rest of CF's 6D is kept, including `hitAirPushbackX` 12000, which CPEX does not have |
| 214B: the first hit on the ground ground-bounces, as in CPEX | `MidAssault` | pushes (X 10000, Y 15000) | ground bounce | Generations' CPEX branch (`var 11` = 7): `hitAirPushbackX` 8000, `hitGravity` 0, `groundBounceCount` 1, `hitAirPushbackY` -46000, `groundBounceHeight` 50. Crumple on a grounded opponent, as before (and as CPEX) |
| New j.214A: CPEX's Belial Edge | `BelialEdge` (new) | | | Generations' `AirAssaultCPEX`, renamed, read from the Generations zip at each build (nothing from Generations in this repository); `registerMove` copied from j.214C, with A. The `rg411_*` sprites are already in the game's `char_rg_col.pac` |
| (j.)623D: invincible, P1 like (j.)623C | `AntiAirD`, `Air_AntiAirD` | no invincibility, no `proration1` | invincible until the first active frame (`rg402_10`), P1 60 | like the 623C: `enableInvuln(1)` in `upon(0)`, `enableInvuln(0)` after `HitCancel('AntiAir2nd')`; `proration1(60)` |
| j.214C: overhead | `AirAssault` | no `hitOverhead` | overhead | `hitOverhead(2)` (11036) |
| j.D (added to the doc on 2026-12-26): startup 12 outside OD, more hitstun, recovery 20 -> 16 within a jump, for j.D loops; no damage drop when it repeats in a combo | `NmlAtkAIR5D` | startup 13 (11 in OD), recovery 20, hitstun 17 (level 3), untech 22 (36 in OD), no `SameMoveProration` | startup 12 (OD unchanged), recovery 15, hitstun 20, untech 38 (36 in OD, unchanged), air-hit height `hitAirPushbackY` 25000 (28000; counter hit keeps 36000), `SameMoveProration(-1)` | `rg253_00` 3 -> 2 (in OD, `SpriteCall('', 2, 2, 58)` already gives it 2 frames: **[inferred]**); `rg253_08` to `_11` 3 -> 2 (16), then `rg253_12` 2 -> 1: recovery 15 at the author's request on 2026-12-26. Ground hitstun 20: **our number**; untech 38: the author's (after our 28, then 33); air-hit height 28000 -> 25000, "slightly lower" so j.D links into j.D in a normal jump (the author's request; 25000 is **our number**). In OD the untech stays 36, now below the normal 38: **to settle**. `SameMoveProration(-1)` (11089) turns off the damage drop of a repeated move, as the game does for specials (Hakumen's `Skill_kyoutuu` subroutine); the j.D set none, so it had the game's default: **to check in game** that there was one (damage of the second j.D in a combo) |
| Strive-style Overdrive: a special cancels into a special, a dash or an air dash | ground: `Shot`, `Assault2nd`, `AirAssault2nd`; air: `AntiAir3rdTate`, `AntiAir3rdYoko`, `MidAssault2nd`, `JumpAssault`, `AirJumpAssault`, `BelialEdge`; `ShortAirDash` (new) | in Overdrive, `Assault2nd` and `AirAssault2nd` already cancel into `ShortDash` | on contact (hit or block), in Overdrive: special, plus a ground dash or an air dash in the air | `upon(10)` then `if(2, 110)`: `enableSpecialCancel(1)` and `addChainCancelOption('ShortDash')` or `('ShortAirDash')`, like Ragna's 5D in Overdrive. `ShortDash` = Ragna's short Overdrive dash, a follow-up move on 66 (`moveInput(218)`: bbscript's table is off by one, 218 = 66). `ShortAirDash`: a new state registered the same way, in the air (the author's idea; `CmnActAirFDash` is not a script move): the air dash's `rg035` sprites, 3 frames, 15 frames at 27000 without gravity, 4 recovery, then free fall; uses up the air dash. Our numbers. "The follow-up, or the move itself if it has none": moves with a follow-up (623C/D, `AntiAir2nd`, 214A, 214B, j.214C) get nothing; `Oiuchi` hits through `OiuchiExe`, already cancellable. If the air dash does not work in game: remove it (requested) |

## Azrael (`scr_az.bin`)

Done on 2026-12-25 by `outils/extend_azrael.py` (called by `extend.py`), like Ragna. In Extend (sha256 `fb3a1e0d…`).
Checked outside the game: text round trip, `scr-check` (261 states, four more), the fork's tests (0 failures).
**Nothing is checked in game.** Text: local `scripts_texte\az\scr_az.txt`.

| Doc item | State | Game | Extend | How it is done |
|---|---|---|---|---|
| 6A: head and body invincible (like Slayer) | `NmlAtk6A` | body invincible, from `az210_02` (frame 7) to the third `az210_05` (frame 25) | head and body, same window | `SpecificInvincibility(1, 1, 0, 0, 0)` instead of `(0, 1, 0, 0, 0)`. Window kept: move it to frame 1 if "like Slayer" asks for it |
| j.2C: hard knockdown on air hit | `NmlAtkAIR2C` | no | 24 frames | `hardKnockdownDuration(1)`, before the `HomingCancel` and `BoostCancel` subroutines (they keep control) |
| 214B: back to CF1 | `ShotAtemi` | P1 70, `haltMomentum` on the guard point | P1 80, no `haltMomentum` | Generations' `var 11` = 8 (CF1) branch: the rest is the same in CF1 and CF2 |
| 623B: back to CF1 | `Dunk` | | | replaced by Generations' `DunkCF1` (read from the zip at each build): 3 fewer startup frames (`az409_00`, `_01`, `_04` 3 -> 2), hard knockdown instead of a ground bounce on the last hit, no `hitAirPushbackX` 10000 |
| New j.214B: Napalm Death (input chosen by the author, j.214C at first), the Panzer Strike (623B) dive with CF2's bounce | `NapalmDeath` (new) | | ground bounce 35 (CF2), 50 in Overdrive | the game's (CF2) `Dunk` dive from the air: start-up = the airborne part of the `Dunk`, `az409_07` to `_13` (18 frames: `_08` and `_09` at 3 frames instead of 2, requested; upward momentum 30000 with gravity 2000 (requested), instead of the uppercut's; can drift forward), then `az409_14` / `_15` looping (hitbox) at X 10000, Y -38000 until the ground; on landing `az409_16` (hitbox, 1000, launches: only hits if the dive missed, like the `Dunk`) and 30 recovery frames. Settings of CF2's `Dunk` dive hit: 1000, P1 80, untech 60, spike (`hitAirPushbackY` -80000), `groundBounceCount` 1, `groundBounceHeight` 35; in Overdrive (`if(2, 110)`) 50, our number. The height-based bounce was removed (requested). The 214C's (`Shinkyaku`) `registerMove` in the air with B (`moveInput(13)`) instead of C. The ground 623B stays CF1's |
| New j.214C: an air Sentinel Dump, the first version of Napalm Death (requested; j.22C at first) | `Air_Shinkyaku` (new) | | bounce based on height, 22 recovery frames | the 214C's fall (`Shinkyaku`, `az406_05` to `_09`) from the air, then its landing: the `az406_dummy` object placed on landing is what hits (600, like the 214C; the fall sprites have no hitbox). The object's `hitAirPushbackY` depends on the starting height (variable 23 into variable 67): below 100000, 16000; above 200000, 30000; in between, the game's; not under boost (variable 4). Landing recovery 22 frames instead of 10 (`az406_12` 4, `_13` 6, `_14` 8; requested). Bounces: our numbers. The 214C's `registerMove` in the air |
| New j.236236D: Sidewinder, the Exceed Accel's aerial punch, with a wall bounce | `Sidewinder`, `Sidewinder_OD` (new) | | aerial Distortion Drive, 50 Heat: 2400, P1 70, minimum 35%, wall bounce (`airHitAction` / `groundHitAction` 12, `wallBounceSpeed` 30, untech 60); startup about 19 (flash on frame 4), invincible until frame 18 | the Exceed Accel's punch sprites (`BurstDDAdd`, `az440_11` to `_21`) and its `BrustDD_SlashEff3` effect. In the Exceed Accel, Azrael appears on the other side of the opponent and hits behind him (`az440_17`'s hitbox is behind, the effect flips itself): `flipSprite()` at the start so the punch goes towards the opponent, `faceOpponent()` while falling. Momentum 40000 towards the opponent for 6 frames (the Exceed Accel: 30000, it starts point blank). Flash, Heat and `EMB` object from the ground 236236D (`SuperPunch`), the Exceed Accel's landing (16 frames). Overdrive version (requested): only more damage, 2950 and minimum 40%, in the same ratio as the ground 236236D (3000 and 35%, OD 3700 and 40%); `registerMove` with 12417. The ground 236236D's `registerMove` with 8193 (airborne). Our numbers: damage, momentum, wall bounce |
| Overdrive: backdash cancellable into a jump | `CmnActBDash` | no | yes | `if(2, 110)` -> `enableJump(1)` in `upon(0)`: jump possible from the backdash's first frame |
| Overdrive: normals cancellable into a forward or back dash | 15 ground normals (5A to 3D, `Atk5B_2nd`) | no | on contact (hit or block) | `upon(10)` then `if(2, 110)`: `enableFDash(1)`, `enableBDash(1)` (13003, 13006: the same as Bang's neutral states). The 6 `upon(10)` already there get the lines |

## Jubei (`scr_jb.bin`)

Done on 2026-12-26 by `outils/extend_jubei.py` (called by `extend.py`), like Ragna and Azrael. In Extend (sha256
`c514692a…`). Checked outside the game: text round trip, `scr-check` (225 states), the fork's tests (0 failures).
**Nothing is checked in game.** Text: local `scripts_texte\jb\scr_jb.txt`.

| Doc item | State | Game | Extend | How it is done |
|---|---|---|---|---|
| Health 11000 -> 11500 (makes up a little for his passive) | `MatchInit` | 11000 | 11500 | `health` |
| 6A: also parries high hits | `NmlAtk6A` | guard point (frames 3 to 14) that lets overheads and lows through (`suporArmorOverhead(0)`, `superArmorLow(0)`): it only parries mids, not only lows as the doc says | parries overheads, mids and lows; not unblockables | both lines removed. Meaning of these settings checked on Hakumen: his 5D (parries highs and mids) sets `superArmorLow(0)`, his 2D (parries lows and mids) `suporArmorOverhead(0)`. **To confirm in game**: that the 6A now parries a jump-in (overhead) and a 2B (low) |
| 2A: startup 6 | `NmlAtk2A` | 7 | 6 | first `jb230_00` 2 -> 1 frame |
| j.236D / j.214D: projectile invincible on frames 4 to 18 | `AirMoveFront`, `AirMoveBack` | no invincibility | projectiles, frames 4 to 18 | `enableInvuln(1)` and `SpecificInvincibility(0, 0, 0, 1, 0)` at `jb408_01` (frame 4), `jb408_04` (17 to 20) split into 2 + 2 with `enableInvuln(0)` in the middle |
| 236236D: fully invincible on frames 1 to 24, a real reversal | `UltimateAssault`, `UltimateAssault_OD` | nothing before the flash (frame 12); invincible during the flash, then projectiles only from `jb431_07`, just before the rush (`jb431_09`, 12 frames, the hitbox), until `jb431_23` | fully invincible from frame 1 to the end of the rush | `enableInvuln(1)` and `SpecificInvincibility(1, 1, 1, 1, 1)` at `jb431_00`, the "projectiles only" line removed. 11 frames before the flash, the flash, then the rush's 12 = 24, if the pose during the flash (`jb431_04` to `_08`) does not count, as in frame data: **[inferred], to measure in game** |

## Naoto (`scr_nt.bin`)

Section added to the doc on 2026-12-26 ("he is already well balanced, we just give him more tools, inspired by
BBTAG"). Done on 2026-12-26 by `outils/extend_naoto.py`, like Ragna. In Extend (sha256 `81bf1948…`, 263 states) with
`char_nt_col.pac` (two copied sprites). Checked outside the game: text round trip, `scr-check`, the fork's tests
(0 failures). **Nothing is checked in game.** Text: local `scripts_texte\nt\scr_nt.txt`.

| Doc item | State | Game | Extend | How it is done |
|---|---|---|---|---|
| New j.4C: the 6C's kick in the air, with a small hitbox in front for combos as in BBTAG | `NmlAtkAIR4C` (new, 780) | | 800, level 4, untech 30, hitstun 25 (the 6C's), startup 9 | the 6C's sprites from `nt212_04`, without its jump; the 6C hits above and behind Naoto, so `nt212_07ex01` and `_08ex01` (copied boxes) replace their rearmost hitbox with a 100 x 160 box in front of him (-100,-280). Startup, durations and box: **our numbers**, to compare with BBTAG ("Edit boxes" for the box). The author likes the j.4C loops this allows (Dustloop style): keep them (2026-12-26) |
| New j.2C: Inferno Divider's spiking kick, as a normal; no knockdown on a ground hit | `NmlAtkAIR2C` (new, 778) | | 900 (like j.C; 1000 in `AntiAir2nd`), level 4, pushed down, untech 40, startup 10 | `AntiAir2nd`'s `nt406` sprites without its speeds (it follows the jump) nor its `groundHitAction(17)` (normal reaction on the ground). j.A and j.B cancel into it, as into j.C; j.C gatlings into j.2C and j.4C (the author's request on 2026-12-26, next to its j.C > j.D) |
| Overdrive: j.2C ground-bounces | `NmlAtkAIR2C` | | ground bounce 30 in OD | `groundBounceCount(1)`, `groundBounceHeight(30)` under `if(2, 110)`; height: **our number** |
| j.632146B stronger after an air dash: ground bounce to keep going, Bandit Bringer style | `UltimateAirAssault`, `UltimateAirAssaultOD` | slams to the ground and slides | ground bounce 40 if there was an air dash (forward or back) in this jump, even with hits in between | the author's choice on 2026-12-26: "the whole jump". `CmnActAirFDash` and `CmnActAirBDash` set variable 60 to 1 (a free per-object slot, 59 to 63, used by neither `scr_nt` nor `scr_ntea`); `OnFrameStep` sets it back to 0 on the ground with `if(2, 37)` (37 = grounded, the same pattern as Hakumen's `OnFrameStep`, which clears his variables 65 and 66). In `UltimateAirAssault` and `UltimateAirAssaultOD`, `if(2, 60)` gives `groundBounceCount(1)` and `groundBounceHeight(40)` (until 2026-12-26: `checkPreviousStateName`, the air dash had to be cancelled). Height 40: **our number**. **[inferred], to check in game**: that variable 37 does mean grounded for Naoto, and that the bounce wins over the slide (`groundSlideUntech(20)`) |

## System

The rules in `extend.ini` are read by the fork (`SystemRules`, see its `docs/ScriptVersions.md`). They are in the
fork's DLL built and installed on 2026-12-26, not committed to the fork yet; the fork's tests pass.

| Doc item | Extend | How, or lead |
|---|---|---|
| Burst in blockstun | rule `blockstun_burst = 1` in Extend's `extend.ini` | **The game's scripts have nothing like it** (checked on 2026-12-25: the text `BarrierBurst` appears in none of the game's `char_*_scr.pac`, characters, bosses and `e0` included). The `BarrierBurst` / `BarrierBurstAir` states and the `BarrierBurstLvl1/2/3` objects (thresholds on variable 136: 5000, 10000) come from Generations, in 12 characters (ar bn ca ha jn lc no ny rc rg tg tk). 1 = burst by holding A+B+D, B+C+D or A+C+D while blocking; 0 = base game. The burst is decided at 0x5B6E20: the game asks for A+B+C+D, then requires hitstun. In blockstun, A+B+C+D already starts the Overdrive, which is checked before the burst. The rule: in blockstun, D plus exactly two of A, B, C (pressed within the last 5 frames) start the burst, on the ground and in the air; A+B+C+D stays the Overdrive. Risk: A+B+D one frame before C gives the burst instead of the Overdrive |
| Bigger burst | done | `vrdmy_burst`'s hitbox (the `BurstObj` sprite) x1.2 around its centre: `col_e0\vrdmy_burst.jonbin` in the version. This sprite may be used by other bursts |
| Burst no longer blocks Active Flow, it only resets its progress | rule `burst_active_flow = 1` in `extend.ini` | 1 (or yes) = Extend, 0 (or no) = CF 2.0. On every burst, the burst states (`CmnActBurstBegin` 0x5BABC0, `CmnActAirBurstBegin` 0x5B9AF0) reset Active Flow (0x5C3870) and then forbid it for the round (`+0x200EC` = 1, at 0x5BAC5F and 0x5B9B8F); the rule only removes the ban. A burst during an Active Flow still ends it (the reset clears its timer) |
| Air instant block gives an action back | done in Extend (`extend.ini`: `air_ib_options = 1`) | **Found in the exe on 2026-12-25**: hit resolution (`Hit_Process`, 0x578900) decides the IB on a block: frames since guard start (`+0x5AC4`) ≤ 7, or the training dummy's "Instant Block" option. It marks the blocking character (bit 0x8000000 of `+0x25C`, at 0x578C02), then resets `+0x5AC4` to 9999. No script variable reads that bit (it feeds the "GIRIGIRI GUARD" trophy counter and the IB voice), so there is no script-only solution. The rule jumps to 10 lines of the mod at 0x578C02 while it is 1: in the air (`+0x26C` > 0), it gives back what `ResetAirJumpCount` and `ResetAirDashCount` give (`+0x227C` = `+0x51E8`, `+0x2280` = `+0x51EC`), like the tech. It runs inside the game's logic, so it is rollback-safe. **To check in game**: air IB then double jump and air dash, nothing on the ground, nothing on a normal block |
| Air tech gives the air options back | done in Extend (`extend.ini`: `air_tech_options = 1`) | Until 2026-12-25 in the 36 characters' scripts (`ResetAirJumpCount` 22000 and `ResetAirDashCount` 22002 at the start of `CmnActUkemiAirF/B/N`), removed on request in favour of the rule. Same effect taken from the exe: the tech function (0x5B8EC0) picks the air tech at 0x5B961C, and the mod gives back double jump and air dash there before the switch to `CmnActUkemiAirF/B/N`. **To check in game**: double jump and air dash after a tech, and that it does not give more than usual |
| Shorter proximity guard | rule `proximity_guard = extend` in `extend.ini` | game: 400000 (400 pixels; 1000 = 1 pixel, walls at ±1865 pixels), compared across and up (0x5CD9C3 and 0x5CD9E3); the rule puts the same number in both. `extend` = 300000 (300 pixels), approved by the author on 2026-12-25. Values: `default`, `extend`, a number, 0 / negative / empty = off |
| Crush Trigger +2 on Barrier, cancellable into specials | done, 36 characters | `enableSpecialCancel(1)` (14079) after `crushTrigger`. The Crush Trigger is the same for everyone (1 active frame, 25 recovery, blockstun 24: -1). In its `upon[61]` (opponent blocks): if `SLOT_127` ("the opponent is using Barrier", **[inferred]**), blockstun 27 = +2 if Barrier does not change blockstun. **To measure in game**: CT against Barrier block (+2 wanted) and normal block (-1, unchanged) |

"For every character": `extend.py` makes the same change in the 36 scripts (the `boss_*` ones are untouched).

## Editing by hand

- In game, the fork's overlay, "Moves": sprite frames, damage, level, proration, hitstun... ("+" for a value that is
  not written), and since 2026-12-25 **"Edit invincibility"**: start and end frames, nothing / invincible / guard
  point, head, body, feet, projectile, throw. "Save as a version" writes everything into a new version.
- As text: the local `scripts_texte` folder (Extend's Bang and `e0` as `.bbs`, `recompiler.ps1`, see its
  `LISEZMOI.md`). Not in this repository: they are game scripts.

## Questions for the author

1. ~~6C: on whiff only?~~ Settled on 2026-12-25: always.
2. 2B: hitstun and untech +2 (done), or really level 4 (block changes too)?
3. ~~5A on hit only?~~ Settled on 2026-12-25: 5A > 2A on hit and on block.
4. ~~Counter Assault and 5B share their sprites~~ Settled: the Counter Assault has its own box sprite, 5B does not change.
5. New super: Naoto's sequence, flip during the flash, a single hit like Naoto, always an explosion then a bounce and a
   knockdown, airborne recovery with the D→D flip, second explosion in OD, free during the fall with the seals (all
   requested). Our numbers remain: damage (dive 900, prorations on the explosion, explosion 1800 or 1000, OD second
   explosion 800), bounce height (30), flip height, seals kept or consumed. Minimum damage of the whole super: 35% in
   normal, 30% in OD (40 at first, requested; Naoto: 40, and 30 in OD). Computed damage (BBCF scaling as we understand
   it, without guts or defense, to check in training): raw 2700 (Naoto 1800), 1620 at 60% scaling (Naoto 1080), 1080
   at 40% (Naoto 720), 945 at the end of a combo (Naoto 720); OD raw 3500 (Naoto OD 3050), 1110 at the end of a combo
   (Naoto OD 1050).
6. Backdash: 27 frames in total, shorter distance: tune after measuring?
7. Ragna, Overdrive: cancellable only on contact (hit or block) and only the last part of each special; ground dash
   `ShortDash`, air dash `ShortAirDash` (our numbers). A special can cancel into itself (Dead Spike into Dead
   Spike...): to watch in game.
8. Ragna, 6D: keep CF's `hitAirPushbackX` 12000 (done) or take CPEX's (none) for the launch trajectory?
9. Azrael, 6A: head and body invincible from frame 1 (like Slayer's 6P), or keep the game's window (7 to 25, done)?
10. Azrael, Napalm Death: momentum and Overdrive bounce (50) to tune in game; air Sentinel Dump (j.214C): 22-frame
    recovery to confirm; is the `Dunk`'s landing recovery (30 frames) right? Bang's throws: numbers to tune. Does the
    Overdrive dash also work on whiff (done: on contact only)?
11. Jubei, 6A: the game only parried mids (not lows as the doc says). Extend makes it parry overheads, mids and lows:
    is that what is wanted?
12. ~~Naoto, stronger j.632146B "after an air dash": only when cancelling the air dash, or any time in the jump?~~
    Settled on 2026-12-26: any time after an air dash in the same jump, even with hits in between.

## Suggested order

1. The mod's in-game tests (see `REPRENDRE.md` in the notes repository), and the Extend version (list in the same file).
2. Fix in game what is wrong (overlay or `scripts_texte`), then carry the values over to `extend.py`.
3. Test the FRKZ (the j.632146D super and the Counter Assault are validated).
4. Test Ragna, Azrael, Jubei and Naoto (lists in `REPRENDRE.md` in the notes repository).
5. Try the system rules in game (proximity guard `extend`: 300 pixels, approved), then the other characters once the
   doc describes them.
