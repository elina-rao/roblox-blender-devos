---
tags: [combat, move-data, frame-data, weapons, moveset, m1, heavy, critical, weapon-arts, reach, hurtbox, vfx, sfx, styl, luau, lune]
source_confidence: medium (every number starts from Combat Balancing Numbers, M1 Combo System, Weapon Classes Overview, the class notes and Weapon Arts and Criticals as revised 2026-11-05; gap fills are rule of thumb and marked; all six Luau blocks were extracted from this note and passed the framework validator (with hitstun decay after one starter hit since the 2026-11-05 decay fix) plus the extra checks, including the per-class M1 string damage budget, under Lune 0.10.5 on 2026-11-05; nothing has been played in Studio)
updated: 2026-11-05
---
# Weapon Movesets - Full Data

> [!tldr]
> - One full moveset per weapon class (fists, dagger, sword, greatsword, spear, scythe): the **M1 chain**, a **heavy**, the **critical / weapon art**, a **running attack** and an **aerial**, plus the class's **block and parry properties** (chip, posture). 49 moves, 6 chains.
> - Every move is a schema-1 **`MoveDef` row** ([[Move Data Schema]]) in a self-contained Luau block per class. Reach tier, the **extended hurtbox**, lunge movement, height, pulls and the art's job sit in an `extras` sidecar that uses the field shapes from [[Move Data Schema v2 Proposal]] (`hurtExtend`, `movement`, `height`), so nothing is added to schema 1.
> - Rules every row meets: hit frame **≥ 11 f** (first 60 fps frame at or after `startup`); M1 links are a true combo **after ×0.93 hitstun decay counted from one starter hit** (every landed hit counts, as in [[Combo Scaling Resets and Air Combos]]) with the 0.10 s margin; blocked links are a clear **trap (≤ 0.12 s) or gap (≥ 0.24 s)**, never in the jitter band; every non-M1 move is **≤ −0.23 s on block on its last active frame**; heavies 0.45–0.60 s and feintable until hit − 0.25 s; arts never feintable, cooldown ≥ 5 s, startup in the [[Weapon Arts and Criticals]] band for the class.
> - Reach tiers: fists and daggers **4.5–5.5**, swords, greatswords and scythes **7.5–8.5** (greatswords and scythes win on width, posture and armor), spears **10.5–11.5**. Extended hurtboxes stop **1.5 studs short** of the move's hitbox.
> - **Validation:** `lune run weapons.spec.luau` on this note: 698 checks passed, 0 failed (framework `MoveRegistry.validate` with decay after one starter and strict `build`, `Timeline.plan`, `M1Chain` walk, plus decay with and without a starter, 0.183 s jitter, punish, reach, hurtbox, art, hook-id and **M1 string damage** checks). All **17 conflicts with source notes are resolved** (2026-11-05); the list below says how.
> - **M1 string damage after ×0.92 scaling:** fists 10.45 %, dagger 9.24 %, sword 10.84 %, spear 11.41 %, scythe 9.88 % (target 8–12 %), greatsword 13.58 % (its own 11–14 % target, slowest string), from [[Combat Balancing Numbers]].

Revised 2026-11-05: every M1 chain re-tuned for the decay rule decided in [[Stun Hitstun and Knockback]] (decay counts every landed hit, and M1 chains stay true combos after one starter hit). Only hitstun changed: fists 0.45 / 0.48 / 0.71, dagger 0.41 / 0.42 / 0.45 / 0.69, sword 0.50 / 0.50 / 0.74, greatsword 0.82 / 0.88 / 1.07, spear 0.61 / 0.65 / 0.86, scythe 0.66 / 0.71 / 0.95; startup, gaps and blockstun are unchanged, so every blocked-gap verdict holds. Fist M1 damage 4 / 4 / 4 / 6 → **2.5 / 2.5 / 3 / 4** (10.4 % scaled, inside the 8–12 % target). The framework now applies the decay and its sample matches the fist rows (conflicts 2, 3, 5). Regenerated from the generator; the spec was re-run.

Revised 2026-11-05: **M1 string damage budget decided for every class** ([[Combat Balancing Numbers]]): dagger 3 / 3 / 3 / 3 / 5 → 2 / 2 / 2 / 2 / 3 (9.24 %), sword 5 / 5 / 5 / 7 → 2.5 / 2.5 / 3 / 4.5 (10.84 %), spear 5 / 5 / 5 / 7 → 3 / 3 / 3 / 4 (11.41 %), scythe 5 / 5 / 6 / 4 + 5 → 2.5 / 2.5 / 2.5 / 1.5 + 2.5 (9.88 %), greatsword 7 / 7 / 7 / 10 → 3.5 / 3.5 / 3.5 / 5 (13.58 %, own 11–14 % band); dagger and spear now equal the Wren and Oriel kit chains. Spear thrust hurtbox extensions start on startup frame 4 (`delay = 0.067`, new optional v2 field). The remaining conflicts (4, 6–12, 14–17) were fixed in their source notes; the spec gained the damage-budget and `delay` checks (698 / 0).

Revised 2026-11-05: the framework sample `MoveData.luau` now uses this note's fist finisher posture (15) and box (5 × 5 × 6, 2.5 ahead), so the last fist difference is gone (framework spec 34/34). Pierce recipes written for conflict 17 ([[Forge Recipe - Pierce Thrust]], [[SFX Recipe - Pierce Thrust]]); the spear rows don't use them yet. No row in this note changed.

Revised 2026-11-05: spear thrust rows now use the pierce recipes (conflict 17 closed). `spear_m1_1`, `spear_m1_2`, `spear_run` and `spear_air` name `Pierce_Thrust` with [[SFX Recipe - Pierce Thrust]]; `spear_heavy` and the `spear_crit` thrust (`Hit1`) name `Pierce_Heavy` with the heavy pierce takes. The sweep (`spear_m1_3`), the overhead-slam finisher (`spear_m1_4`) and the crit's rising sweep (`Hit2`) are not thrusts and keep the blade hit. No rapier class exists in this note; a rapier would use the same rows with `Pierce_Thrust` at scale 0.8. No number changed; all six blocks re-validated in Lune (see the source line).

Revised 2026-11-05 (animation consistency pass, [[Styl Weapon Recipe Book]] inconsistencies 1, 6, 7, 10 and 13): no number in any row changed. Frame columns now always round **up** to the first 60 fps frame at or after the data time, so the sword's 0.32 s link gap reads **20 f** (was 19) and the fists' 0.34 s finisher gap **21 f** (was 20). The Styl column points the sword, greatsword, spear and dagger links, finishers, heavies and crits at the [[Styl Weapon Recipe Book]] class notes (clip key, hit, `CanChain`, `FeintEnd`, `Recovered`) and the fist clips use clip keys (`fist_m1_1`, not `M1_1`). "How to read the rows" now spells out that recovery runs from the last hit, how the on-block columns relate to the framework, and the marker rule: `at` stays in raw seconds, markers sit on the first frame at or after it and are matched within ±1 frame ([[Markers for Hitboxes and VFX]]). Regenerated from the generator; the spec was re-run.

Labels: **Source** (number copied from a vault note) · **Gap fill** (rule of thumb added here) · **Conflict** (listed at the end; all 17 were resolved in their source notes on 2026-11-05). Frames at 60 fps. Damage is % of max HP before combo scaling.

## How to read the rows

- **Times** are seconds from cast start at `anim.speed = 1`. `startup == hits[1].at`. Values are authored seconds, **not** snapped to the 1/60 s grid.
- **Recovery** is **per outcome (hit / block / whiff) and runs from the last hit's `at`**, with no active time added ([[Starter Combat Framework]] `Timeline.plan`: `recoveryEnd = last hit + recovery`). The attacker is free at last hit + recovery for the outcome; whiff is the longest, so a clip's `Recovered` marker = last hit + whiff recovery.
- **On block** = `blockstun − recovery.block`. The server resolves the hit at `at` and starts both blockstun and recovery there, so this is the framework's value; the tables list it as the **last active frame** (the classic sheet's name for the same number) and use it for the ≤ −0.23 s punish rule. The **first active frame** column subtracts the active time as well: the classic frame-sheet figure from [[Combat Balancing Numbers]], kept as a conservative margin, not a framework value.
- **Markers vs data:** each clip marker sits on the first 60 fps frame at or after its `at` (frame = ceil(at × 60)), so it is 0 to 1 frame after the data time; validators and the marker audit accept **±1 frame** ([[Markers for Hitboxes and VFX]], [[Validating Move Data at Startup]]). Marker names are the rows' `hits[i].marker` (`Hit`, `Hit1`, `Hit2`) with the hit index as Value.
- **Active** is documentation for the animator and the hitbox sampler (2–3 samples on long windows); schema 1 has no active field, the hit events are the truth.
- **M1 link recovery** is the whiff / end-of-chain value: the next link cancels it at `minGap` ([[M1 Combo System]]). Finishers are exempt from the punish check (pushback keeps them out of M1 range), exactly as the source row says.
- **Hitstun column** shows the base value and, in brackets, the value after ×0.93 per hit already in the combo **with one starter hit counted** (so M1 1 already shows ×0.93; [[Combo Scaling Resets and Air Combos]]). The chain table shows what each link needs. A raw string (no starter) has one decay step less, so it always passes if the starter case does.
- **Hook ids** are `<move id>_hit` (`_hit1`, `_hit2` on two-hit moves) for both VFX and SFX, and the animation clip key is the move id ([[Combat Asset Naming and Folder Structure]]). The VFX and SFX columns name the [[Forge Recipe Book]] template and the [[SFX Recipe Book]] recipe each hook should resolve to. Trails come from [[Weapon Trails and Impact VFX by Class]].
- **Styl clips:** fist clips are in the [[Styl Recipe Book]]; sword, greatsword, spear and dagger links, finishers, heavies and crits are in the [[Styl Weapon Recipe Book]] class notes ([[Styl Weapon Recipe - Sword]], [[Styl Weapon Recipe - Greatsword]], [[Styl Weapon Recipe - Spear]], [[Styl Weapon Recipe - Dagger]]). Running attacks, aerials, the scythe and the remaining fist moves still point at the recipe whose structure to copy. Frame numbers come from the data: hit frame = first frame at or after the hit's `at`, `CanChain` = `minGap` × 60 rounded up, `Recovered` = last hit + whiff recovery, rounded up. The doc name is the clip key (= move id) and the asset title `CC_anim_<clip key>_v<n>`.
- **Animation ids** are placeholders (`rbxassetid://2001001` and up) so the validator's id pattern passes.
- Ids reuse the framework sample's `fist_*` names on purpose: this set replaces the sample `MoveData.luau` once you copy it in. Since 2026-11-05 the fist M1 and heavy timings, stuns, damage and hook ids match the sample (conflict 14). The finisher's posture (15) and box (5 × 5 × 6, 2.5 ahead) were copied into the sample on 2026-11-05, so the fist rows and the sample now agree.

## Overview

| Class | Tier (far edge) | Chain | Link gaps on block | M1 string (scaled) | Heavy (hit / on block) | Art (job, hit, CD) | Running | Aerial | Chip |
|---|---|---|---|---|---|---|---|---|---|
| Fists | 1 (5.5) | 4 hits, 18 / 18 / 21 f | trap 0.10, trap 0.10, gap 0.26 | 10.45 % | 0.55 s / −0.30 | Axe Kick: guard break, 0.45 s, 5 s | 0.30 s / −0.25 | 0.25 s / −0.25 | 0 % |
| Dagger | 1 (5.0; finisher 5.5) | 5 hits, 15 / 15 / 15 / 23 f | trap 0.10 ×3, gap 0.25 | 9.24 % | 0.47 s / −0.30 | Shadow Lunge: gap close, 0.42 s, 6 s | 0.30 s / −0.25 | 0.23 s / −0.25 | 10 % |
| Sword | 2 (8.0) | 4 hits, 20 / 20 / 24 f | trap 0.10, trap 0.10, gap 0.26 | 10.84 % | 0.55 s / −0.30 | Iaido Draw: posture, 0.58 s, 7 s | 0.30 s / −0.25 | 0.25 s / −0.26 | 5 % |
| Greatsword | 2 (8.0) | 4 hits, 39 f | gap 0.30, gap 0.30, gap 0.40 | 13.58 % (band 11–14) | 0.60 s / −0.35 | Juggernaut Cleave: guard break + hyperarmor, 0.72 s, 10 s | 0.35 s / −0.30 | 0.30 s / −0.30 | 10 % |
| Spear | 3 (11.0) | 4 hits, 27 / 27 / 30 f | gap 0.25, gap 0.25, gap 0.38 | 11.41 % | 0.52 s / −0.30 | Twin Fang: launcher, 0.55 + 0.75 s, 8 s | 0.32 s / −0.25 | 0.27 s / −0.25 | 5 % |
| Scythe | 2 (8.0; spin r 8) | 4 hits, 30 / 30 / 33 f | gap 0.26, gap 0.26, gap 0.41 | 9.88 % | 0.55 s / −0.30 | Harvest Hook: hook and drag, 0.47 s, 7 s | 0.23 s / −0.25 (low) | 0.20 s / −0.25 | 15 % |

Shared defence values (all classes, [[Choosing Parry and Feint Values for Roblox]] and framework `Tuning`): parry window 0.20 s + 0.05–0.10 s grace, whiff cooldown 1.0 s refunded on success, parried attacker stun 0.40 s, defender posture −10 on parry, max posture 100, regen after 1.2 s at 15/s, guard-break stun 1.0 s, block half-angle 105°. The class rows below only add what differs: chip (0–15 % per class, the range decided in [[Combat Balancing Numbers]]) and posture per hit.

## Fists

Source: [[Fists and Martial Arts]], fist rows of [[Combat Balancing Numbers]] and [[M1 Combo System]], the framework sample `MoveData.luau`, the fist recipes in the [[Styl Recipe Book]]. Gap fills: the axe-kick art (Way of Navae pattern), the aerial, cooldowns on running and aerial attacks.

**Frame data** (seconds; hit frame = first 60 fps frame at or after `startup`; recovery runs from the last hit; on block = blockstun − block recovery (the framework value, listed as the last active frame) / the same minus the active time (classic first-active-frame figure)):

| Move | id | Hit (s / f) | Active | Recovery hit / block / whiff | Hitstun (after ×0.93 decay, 1 starter) | Blockstun | On block last / first | Dmg | Posture | KB (up) | CD | Tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jab | `fist_m1_1` | 0.18 / 11 | 0.05 | 0.2 / 0.2 / 0.3 | 0.45 (0.419) | 0.2 | link (see chain) | 2.5 | 10 | 3 (0) | — | Melee, Parryable |
| Cross | `fist_m1_2` | 0.18 / 11 | 0.05 | 0.2 / 0.2 / 0.3 | 0.48 (0.415) | 0.2 | link (see chain) | 2.5 | 10 | 3 (0) | — | Melee, Parryable |
| Hook / body shot | `fist_m1_3` | 0.18 / 11 | 0.05 | 0.2 / 0.2 / 0.3 | 0.71 (0.571) | 0.2 | link (see chain) | 3 | 10 | 3 (0) | — | Melee, Parryable |
| Spin kick (finisher) | `fist_m1_4` | 0.3 / 18 | 0.08 | 0.35 / 0.45 / 0.55 | 0.6 (0.449) | 0.3 | −0.15 / −0.23 (exempt: pushback) | 4 | 15 | 22 (0) | — | Melee, Parryable |
| Overhand (heavy) | `fist_heavy` | 0.55 / 33 | 0.1 | 0.45 / 0.55 / 0.65 | 0.8 | 0.25 | **−0.3** / −0.4 | 12 | 30 | 12 (0) | 2.5 | Melee, Parryable, Feintable |
| Axe Kick (critical) | `fist_crit` | 0.45 / 27 | 0.08 | 0.45 / 0.55 / 0.6 | 0.9 | 0.25 | **−0.3** / −0.38 | 10 | 40 | 4 (0) | 5 | Melee, Parryable, GuardBreak |
| Dash Strike (running) | `fist_run` | 0.3 / 18 | 0.1 | 0.4 / 0.5 / 0.6 | 0.6 | 0.25 | **−0.25** / −0.35 | 7 | 20 | 6 (0) | 1 | Melee, Parryable |
| Hammer Spike (aerial) | `fist_air` | 0.25 / 15 | 0.06 | 0.35 / 0.45 / 0.55 | 0.55 | 0.2 | **−0.25** / −0.31 | 5 | 12 | 6 (−10) | 0.8 | Melee, Parryable, HitsAirborne |

**M1 chain `fist_m1`** (minGap 0.3 / 0.3 / 0.34 s = 18 / 18 / 21 f; reset 1.2 s; finisher cooldown 1 s). Gap on block = minGap + next hit − (hit + blockstun); true combo needs hitstun × 0.93^(hits already in the combo, one starter counted) ≥ minGap − hit + next hit + 0.10:

| Link | Gap on block | Verdict vs 0.18 s (0.183 s) M1 | Hitstun needed | Hitstun after decay (1 starter) | Margin |
|---|---|---|---|---|---|
| 1→2 | 0.1 | Trap by 0.08 | 0.4 | 0.419 | +0.019 |
| 2→3 | 0.1 | Trap by 0.08 | 0.4 | 0.415 | +0.015 |
| 3→4 | 0.26 | Gap by 0.08 | 0.56 | 0.571 | +0.011 |

**String damage** (revised 2026-11-05): 2.5 / 2.5 / 3 / 4 = 12 raw, **10.45 % HP after ×0.92 scaling** (4 hits), target 8–12 % ([[Combat Balancing Numbers]]); first press to last hit 1.24 s, so 8.4 % HP per second of string.

**Reach, hurtbox and presentation** (tier 1, far edge 4.5–5.5 studs; extension = query-only box from 1.5 studs ahead, far edge 1.5 studs short of the hitbox; hook ids are `<move id>_hit`, or `_hit1` / `_hit2`, and the clip key is the move id ([[Combat Asset Naming and Folder Structure]])):

| id | Hitbox W×H×D, centre → far edge | Extended hurtbox | Extra | VFX (Forge template) | SFX | Styl clip |
|---|---|---|---|---|---|---|
| `fist_m1_1` | 4.5×5×5, 3 ahead → **5.5** | none | — | `Punch_Impact_Light` | [[SFX Recipe - Fist Hit Light]] + light whoosh | [[Styl Recipe - Jab]] `fist_m1_1` (hit f11, `CanChain` 18, `Recovered` 29) |
| `fist_m1_2` | 4.5×5×5, 3 ahead → **5.5** | none | — | `Punch_Impact_Light` | [[SFX Recipe - Fist Hit Light]] + light whoosh | [[Styl Recipe - Cross]] `fist_m1_2` (hit f11, `CanChain` 18, `Recovered` 29) |
| `fist_m1_3` | 4.5×5×5, 3 ahead → **5.5** | none | — | `Punch_Impact_Light` | [[SFX Recipe - Fist Hit Light]] + light whoosh | No recipe: re-pose the Cross recipe at body height, hit f11, `CanChain` 21 (0.34 s = 20.4 f, rounded up; [[Fists and Martial Arts]]) |
| `fist_m1_4` | 5×5×6, 2.5 ahead → **5.5** | none | — | `Punch_Impact` + 0.05 s fist streak | [[SFX Recipe - Fist Hit Heavy]] | No recipe: finisher f18 as in [[Styl Worked Example - 3-Hit R6 M1 Chain]]; kick posing in [[Fists and Martial Arts]] |
| `fist_heavy` | 5×6×5, 3 ahead → **5.5** | 2×4×2.5, 2.75 ahead → 4 (Startup → end of recovery) | Feint 0–0.3 s | `Punch_Impact` | [[SFX Recipe - Fist Hit Heavy]] + heavy whoosh | [[Styl Recipe - Heavy]] `fist_heavy` (hit f33, `Recovered` 72) |
| `fist_crit` | 4.5×6×5, 3 ahead → **5.5** | 2×4×2.5, 2.75 ahead → 4 (Startup → end of recovery) | Job: Guard break (Way of Navae overhead kick) | `Guard_Break` on block, `Punch_Impact` on hit | [[SFX Recipe - Guard Break]] / [[SFX Recipe - Fist Hit Heavy]] | No recipe: start from [[Styl Recipe - Heavy]] (leg raised above the head line by f6–8, hit f27) |
| `fist_run` | 4.5×5×5, 3 ahead → **5.5** | 2×4×2.5, 2.75 ahead → 4 (Startup → end of recovery) | Lunge 24 studs/s, 0.05–0.3 s | `Dash_Burst` + `Punch_Impact_Light` | [[SFX Recipe - Dash]] + [[SFX Recipe - Fist Hit Light]] | [[Styl Recipe - Dash Strike]] `fist_run` (hit f18, `Recovered` 54) |
| `fist_air` | 4.5×6×5, 2.5 ahead, 1.5 low → **5** | none | — | `Punch_Impact` + `Shockwave_Ground` on landing | [[SFX Recipe - Fist Hit Heavy]] | No recipe: slam rows in [[Uppercut Slam and Aerial Animations on R6]] (hit f15) |

**Block and parry properties:** chip **0 %** of damage on block · posture on block: M1 10, finisher 15, heavy 30, crit 40 (guard break) · Standard window; no weapon, so the read is the torso: no parry modifier · Lowest readability, almost no endlag; chip 0 % (blunt, cestus lists none). Block spark `Block_Spark` / `Block_Spark_Chip` with [[SFX Recipe - Block Thud and Chip]]; parry `Parry_Spark` / `Parry_Perfect` with [[SFX Recipe - Parry Ring]] / [[SFX Recipe - Perfect Parry]]; guard break `Guard_Break` with [[SFX Recipe - Guard Break]]; block and parry clips from [[Styl Recipe - Block and Parry]]. Trail: No trail on links; 0.05–0.08 s fist streak on the finisher only. Hit-stop 0–2 f on links, 4–6 f on the finisher.

```lua
-- ReplicatedStorage/Combat/MoveData/Weapons/Fists.luau  (pure data; validated under Lune, see Validation)
-- weapon-data: fist
-- moves are schema-1 MoveDef rows; extras is a sidecar using Move Data Schema v2 Proposal field shapes.
local function box(w: number, h: number, d: number, ahead: number, y: number?)
	return { kind = "Box", size = { x = w, y = h, z = d }, offset = { x = 0, y = y or 0, z = -ahead } }
end
local function sphere(r: number)
	return { kind = "Sphere", radius = r, offset = { x = 0, y = 0, z = 0 } }
end

local moves = {
	fist_m1_1 = { -- Jab
		id = "fist_m1_1", name = "Jab", schema = 1, anim = { id = "rbxassetid://2001001", speed = 1 },
		startup = 0.18, recovery = { hit = 0.2, block = 0.2, whiff = 0.3 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 8,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.18, shape = box(4.5, 5, 5, 3), damage = 2.5, posture = 10, hitstun = 0.45, blockstun = 0.2,
				knockback = { strength = 3, up = 0 }, hooks = { vfx = "fist_m1_1_hit", sfx = "fist_m1_1_hit" } },
		},
		cancels = {},
		windows = {},
	},
	fist_m1_2 = { -- Cross
		id = "fist_m1_2", name = "Cross", schema = 1, anim = { id = "rbxassetid://2001002", speed = 1 },
		startup = 0.18, recovery = { hit = 0.2, block = 0.2, whiff = 0.3 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 8,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.18, shape = box(4.5, 5, 5, 3), damage = 2.5, posture = 10, hitstun = 0.48, blockstun = 0.2,
				knockback = { strength = 3, up = 0 }, hooks = { vfx = "fist_m1_2_hit", sfx = "fist_m1_2_hit" } },
		},
		cancels = {},
		windows = {},
	},
	fist_m1_3 = { -- Hook / body shot
		id = "fist_m1_3", name = "Hook / body shot", schema = 1, anim = { id = "rbxassetid://2001003", speed = 1 },
		startup = 0.18, recovery = { hit = 0.2, block = 0.2, whiff = 0.3 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 8,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.18, shape = box(4.5, 5, 5, 3), damage = 3, posture = 10, hitstun = 0.71, blockstun = 0.2,
				knockback = { strength = 3, up = 0 }, hooks = { vfx = "fist_m1_3_hit", sfx = "fist_m1_3_hit" } },
		},
		cancels = {},
		windows = {},
	},
	fist_m1_4 = { -- Spin kick (finisher)
		id = "fist_m1_4", name = "Spin kick", schema = 1, anim = { id = "rbxassetid://2001004", speed = 1 },
		startup = 0.3, recovery = { hit = 0.35, block = 0.45, whiff = 0.55 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 8,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.3, shape = box(5, 5, 6, 2.5), damage = 4, posture = 15, hitstun = 0.6, blockstun = 0.3,
				knockback = { strength = 22, up = 0 }, hooks = { vfx = "fist_m1_4_hit", sfx = "fist_m1_4_hit" } },
		},
		cancels = {},
		windows = {},
	},
	fist_heavy = { -- Overhand (heavy)
		id = "fist_heavy", name = "Overhand", schema = 1, anim = { id = "rbxassetid://2001005", speed = 1 },
		startup = 0.55, recovery = { hit = 0.45, block = 0.55, whiff = 0.65 }, cooldown = 2.5, cost = { stamina = 0 }, maxRange = 8,
		tags = { "Melee", "Parryable", "Feintable" },
		hits = {
			{ marker = "Hit", at = 0.55, shape = box(5, 6, 5, 3), damage = 12, posture = 30, hitstun = 0.8, blockstun = 0.25,
				knockback = { strength = 12, up = 0 }, hooks = { vfx = "fist_heavy_hit", sfx = "fist_heavy_hit" } },
		},
		cancels = {},
		windows = { feint = { from = 0, to = 0.3 } },
		tier = 2,
	},
	fist_crit = { -- Axe Kick (critical)
		id = "fist_crit", name = "Axe Kick", schema = 1, anim = { id = "rbxassetid://2001006", speed = 1 },
		startup = 0.45, recovery = { hit = 0.45, block = 0.55, whiff = 0.6 }, cooldown = 5, cost = { stamina = 0 }, maxRange = 8,
		tags = { "Melee", "Parryable", "GuardBreak" },
		hits = {
			{ marker = "Hit", at = 0.45, shape = box(4.5, 6, 5, 3), damage = 10, posture = 40, hitstun = 0.9, blockstun = 0.25,
				knockback = { strength = 4, up = 0 }, hooks = { vfx = "fist_crit_hit", sfx = "fist_crit_hit" } },
		},
		cancels = {},
		windows = {},
		tier = 3,
	},
	fist_run = { -- Dash Strike (running)
		id = "fist_run", name = "Dash Strike", schema = 1, anim = { id = "rbxassetid://2001007", speed = 1 },
		startup = 0.3, recovery = { hit = 0.4, block = 0.5, whiff = 0.6 }, cooldown = 1, cost = { stamina = 0 }, maxRange = 14,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.3, shape = box(4.5, 5, 5, 3), damage = 7, posture = 20, hitstun = 0.6, blockstun = 0.25,
				knockback = { strength = 6, up = 0 }, hooks = { vfx = "fist_run_hit", sfx = "fist_run_hit" } },
		},
		cancels = {},
		windows = {},
	},
	fist_air = { -- Hammer Spike (aerial)
		id = "fist_air", name = "Hammer Spike", schema = 1, anim = { id = "rbxassetid://2001008", speed = 1 },
		startup = 0.25, recovery = { hit = 0.35, block = 0.45, whiff = 0.55 }, cooldown = 0.8, cost = { stamina = 0 }, maxRange = 7.5,
		tags = { "Melee", "Parryable", "HitsAirborne" },
		hits = {
			{ marker = "Hit", at = 0.25, shape = box(4.5, 6, 5, 2.5, -1.5), damage = 5, posture = 12, hitstun = 0.55, blockstun = 0.2,
				knockback = { strength = 6, up = -10 }, hooks = { vfx = "fist_air_hit", sfx = "fist_air_hit" } },
		},
		cancels = {},
		windows = {},
	},
}

local chains = {
	fist_m1 = { id = "fist_m1", steps = { "fist_m1_1", "fist_m1_2", "fist_m1_3", "fist_m1_4" },
		minGap = { 0.3, 0.3, 0.34 }, resetAfter = 1.2, finisherCooldown = 1 },
}

-- sidecar: reach tier, extended hurtbox (v2 `hurtExtend`), movement (v2 `movement`), height (v2 `height`),
-- pull, art job, and presentation pointers (Forge template names / SFX recipe names / Styl clip key = move id)
local extras = {
	fist_m1_1 = { role = "m1" },
	fist_m1_2 = { role = "m1" },
	fist_m1_3 = { role = "m1" },
	fist_m1_4 = { role = "fin" },
	fist_heavy = { role = "heavy", hurtExtend = { size = { x = 2, y = 4, z = 2.5 }, offset = { x = 0, y = 0, z = -2.75 }, from = "Startup" } },
	fist_crit = { role = "crit", hurtExtend = { size = { x = 2, y = 4, z = 2.5 }, offset = { x = 0, y = 0, z = -2.75 }, from = "Startup" }, job = "Guard break" },
	fist_run = { role = "run", hurtExtend = { size = { x = 2, y = 4, z = 2.5 }, offset = { x = 0, y = 0, z = -2.75 }, from = "Startup" }, movement = { kind = "Lunge", speed = 24, window = { from = 0.05, to = 0.3 }, sweep = true } },
	fist_air = { role = "air" },
}

local guard = { reachTier = 1, farEdge = { 4.5, 5.5 }, chipOnBlock = 0 } -- chip: share of damage that goes through block

return { class = "fist", moves = moves, chains = chains, extras = extras, guard = guard }
```

## Daggers and dual-wield

Source: [[Daggers and Dual-wield]] (5-hit chain, 0.15 s blockstun; hitstun re-tuned 2026-11-05 to 0.41 / 0.42 / 0.45 / 0.69 s for decay after a starter), dagger rows of [[Combat Balancing Numbers]]. Gap fills: finisher blockstun and recovery, heavy, the dash art (Type Soul dagger crit job), running and aerial, 10 % chip.

**Frame data** (seconds; hit frame = first 60 fps frame at or after `startup`; recovery runs from the last hit; on block = blockstun − block recovery (the framework value, listed as the last active frame) / the same minus the active time (classic first-active-frame figure)):

| Move | id | Hit (s / f) | Active | Recovery hit / block / whiff | Hitstun (after ×0.93 decay, 1 starter) | Blockstun | On block last / first | Dmg | Posture | KB (up) | CD | Tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Forward slash | `dagger_m1_1` | 0.18 / 11 | 0.033 | 0.15 / 0.15 / 0.25 | 0.41 (0.381) | 0.15 | link (see chain) | 2 | 8 | 2 (0) | — | Melee, Parryable |
| Backhand / off-hand slash | `dagger_m1_2` | 0.18 / 11 | 0.033 | 0.15 / 0.15 / 0.25 | 0.42 (0.363) | 0.15 | link (see chain) | 2 | 8 | 2 (0) | — | Melee, Parryable |
| Stab | `dagger_m1_3` | 0.18 / 11 | 0.033 | 0.15 / 0.15 / 0.25 | 0.45 (0.362) | 0.15 | link (see chain) | 2 | 8 | 2 (0) | — | Melee, Parryable |
| Cross slash (both blades) | `dagger_m1_4` | 0.18 / 11 | 0.033 | 0.15 / 0.15 / 0.25 | 0.69 (0.516) | 0.15 | link (see chain) | 2 | 8 | 2 (0) | — | Melee, Parryable |
| Spinning cut (finisher) | `dagger_m1_5` | 0.2 / 12 | 0.05 | 0.3 / 0.4 / 0.5 | 0.6 (0.417) | 0.2 | −0.2 / −0.25 (exempt: pushback) | 3 | 12 | 18 (0) | — | Melee, Parryable |
| Reverse-grip drive (heavy) | `dagger_heavy` | 0.47 / 29 | 0.08 | 0.4 / 0.5 / 0.6 | 0.75 | 0.2 | **−0.3** / −0.38 | 9 | 20 | 10 (0) | 2.5 | Melee, Parryable, Feintable |
| Shadow Lunge (critical) | `dagger_crit` | 0.42 / 26 | 0.1 | 0.45 / 0.6 / 0.6 | 0.7 | 0.25 | **−0.35** / −0.45 | 8 | 15 | 6 (0) | 6 | Melee, Parryable |
| Sliding stab (running) | `dagger_run` | 0.3 / 18 | 0.08 | 0.4 / 0.5 / 0.6 | 0.6 | 0.25 | **−0.25** / −0.33 | 6 | 15 | 5 (0) | 1 | Melee, Parryable |
| Diving stab (aerial) | `dagger_air` | 0.23 / 14 | 0.05 | 0.35 / 0.45 / 0.55 | 0.5 | 0.2 | **−0.25** / −0.3 | 4 | 10 | 4 (−10) | 0.8 | Melee, Parryable, HitsAirborne |

**M1 chain `dagger_m1`** (minGap 0.25 / 0.25 / 0.25 / 0.38 s = 15 / 15 / 15 / 23 f; reset 1.2 s; finisher cooldown 1 s). Gap on block = minGap + next hit − (hit + blockstun); true combo needs hitstun × 0.93^(hits already in the combo, one starter counted) ≥ minGap − hit + next hit + 0.10:

| Link | Gap on block | Verdict vs 0.18 s (0.183 s) M1 | Hitstun needed | Hitstun after decay (1 starter) | Margin |
|---|---|---|---|---|---|
| 1→2 | 0.1 | Trap by 0.08 | 0.35 | 0.381 | +0.031 |
| 2→3 | 0.1 | Trap by 0.08 | 0.35 | 0.363 | +0.013 |
| 3→4 | 0.1 | Trap by 0.08 | 0.35 | 0.362 | +0.012 |
| 4→5 | 0.25 | Gap by 0.07 | 0.5 | 0.516 | +0.016 |

**String damage** (revised 2026-11-05): 2 / 2 / 2 / 2 / 3 = 11 raw, **9.24 % HP after ×0.92 scaling** (5 hits), target 8–12 % ([[Combat Balancing Numbers]]); first press to last hit 1.33 s, so 6.9 % HP per second of string.

**Reach, hurtbox and presentation** (tier 1, far edge 4.5–5.5 studs; extension = query-only box from 1.5 studs ahead, far edge 1.5 studs short of the hitbox; hook ids are `<move id>_hit`, or `_hit1` / `_hit2`, and the clip key is the move id ([[Combat Asset Naming and Folder Structure]])):

| id | Hitbox W×H×D, centre → far edge | Extended hurtbox | Extra | VFX (Forge template) | SFX | Styl clip |
|---|---|---|---|---|---|---|
| `dagger_m1_1` | 4×5×4.5, 2.75 ahead → **5** | none | — | `Slash_Light_A` (thin) | [[SFX Recipe - Blade Hit]] (light) + light whoosh | [[Styl Weapon Recipe - Dagger]] `dagger_m1_1` (hit f11, `CanChain` 15, `Recovered` 26) |
| `dagger_m1_2` | 4×5×4.5, 2.75 ahead → **5** | none | — | `Slash_Light_B` (thin) | [[SFX Recipe - Blade Hit]] + light whoosh | [[Styl Weapon Recipe - Dagger]] `dagger_m1_2` (hit f11, `CanChain` 15, `Recovered` 26) |
| `dagger_m1_3` | 4×5×4.5, 2.75 ahead → **5** | none | — | `Slash_Light_A` (short streak) | [[SFX Recipe - Blade Hit]] + light whoosh | [[Styl Weapon Recipe - Dagger]] `dagger_m1_3` (hit f11, `CanChain` 15, `Recovered` 26) |
| `dagger_m1_4` | 4×5×4.5, 2.75 ahead → **5** | none | — | `Slash_Light_A` + `Slash_Light_B` | [[SFX Recipe - Blade Hit]] + light whoosh | [[Styl Weapon Recipe - Dagger]] `dagger_m1_4` (hit f11, `CanChain` 23, `Recovered` 26) |
| `dagger_m1_5` | 4.5×5×5, 3 ahead → **5.5** | none | — | 3–6 small slash cards ([[Slash and Arc VFX]]) | [[SFX Recipe - Blade Hit]] | [[Styl Weapon Recipe - Dagger]] `dagger_m1_5` (hit f12, `Recovered` 42) |
| `dagger_heavy` | 4×5×5, 3 ahead → **5.5** | 2×4×2.5, 2.75 ahead → 4 (Startup → end of recovery) | Feint 0–0.22 s | `Slash_Light_B` | [[SFX Recipe - Blade Hit]] + heavy whoosh | [[Styl Weapon Recipe - Dagger]] `dagger_heavy` (hit f29, `FeintEnd` 13, `Recovered` 65) |
| `dagger_crit` | 4×5×4.5, 2.75 ahead → **5** | 2×4×2, 2.5 ahead → 3.5 (Startup → end of recovery) | Job: Mobility / gap close (Type Soul dagger dash crit); Lunge 60 studs/s, 0.3–0.52 s | `Dash_Burst` + `Dash_Ghost`, `Slash_Light_A` on hit | [[SFX Recipe - Dash]] + [[SFX Recipe - Blade Hit]] | [[Styl Weapon Recipe - Dagger]] `dagger_crit` (hit f26, `Recovered` 62) |
| `dagger_run` | 3×4×5, 2.5 ahead → **5** | 2×4×2, 2.5 ahead → 3.5 (Startup → end of recovery) | Lunge 24 studs/s, 0.05–0.3 s | `Dash_Burst` + `Slash_Light_A` | [[SFX Recipe - Dash]] + [[SFX Recipe - Blade Hit]] | Adapt [[Styl Recipe - Dash Strike]] (hit f18) |
| `dagger_air` | 4×6×4.5, 2.5 ahead, 1.5 low → **4.75** | none | — | `Slash_Light_A` | [[SFX Recipe - Blade Hit]] | No recipe: air spike rows in [[Uppercut Slam and Aerial Animations on R6]] (hit f14) |

**Block and parry properties:** chip **10 %** of damage on block · posture on block: M1 8, finisher 12, heavy 20, crit 15 · Lowest posture per hit: cheap to block, so chip (10 %) is what makes blocking costly · Fastest string (15 f links), shortest reach; 5-hit chain. Block spark `Block_Spark` / `Block_Spark_Chip` with [[SFX Recipe - Block Thud and Chip]]; parry `Parry_Spark` / `Parry_Perfect` with [[SFX Recipe - Parry Ring]] / [[SFX Recipe - Perfect Parry]]; guard break `Guard_Break` with [[SFX Recipe - Guard Break]]; block and parry clips from [[Styl Recipe - Block and Parry]]. Trail: Trail 1–1.5 studs along the blade, Lifetime 0.06–0.10 s (shorter for dual). Hit-stop 0–1 f per link.

```lua
-- ReplicatedStorage/Combat/MoveData/Weapons/Daggers.luau  (pure data; validated under Lune, see Validation)
-- weapon-data: dagger
-- moves are schema-1 MoveDef rows; extras is a sidecar using Move Data Schema v2 Proposal field shapes.
local function box(w: number, h: number, d: number, ahead: number, y: number?)
	return { kind = "Box", size = { x = w, y = h, z = d }, offset = { x = 0, y = y or 0, z = -ahead } }
end
local function sphere(r: number)
	return { kind = "Sphere", radius = r, offset = { x = 0, y = 0, z = 0 } }
end

local moves = {
	dagger_m1_1 = { -- Forward slash
		id = "dagger_m1_1", name = "Forward slash", schema = 1, anim = { id = "rbxassetid://2002001", speed = 1 },
		startup = 0.18, recovery = { hit = 0.15, block = 0.15, whiff = 0.25 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 7.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.18, shape = box(4, 5, 4.5, 2.75), damage = 2, posture = 8, hitstun = 0.41, blockstun = 0.15,
				knockback = { strength = 2, up = 0 }, hooks = { vfx = "dagger_m1_1_hit", sfx = "dagger_m1_1_hit" } },
		},
		cancels = {},
		windows = {},
	},
	dagger_m1_2 = { -- Backhand / off-hand slash
		id = "dagger_m1_2", name = "Backhand / off-hand slash", schema = 1, anim = { id = "rbxassetid://2002002", speed = 1 },
		startup = 0.18, recovery = { hit = 0.15, block = 0.15, whiff = 0.25 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 7.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.18, shape = box(4, 5, 4.5, 2.75), damage = 2, posture = 8, hitstun = 0.42, blockstun = 0.15,
				knockback = { strength = 2, up = 0 }, hooks = { vfx = "dagger_m1_2_hit", sfx = "dagger_m1_2_hit" } },
		},
		cancels = {},
		windows = {},
	},
	dagger_m1_3 = { -- Stab
		id = "dagger_m1_3", name = "Stab", schema = 1, anim = { id = "rbxassetid://2002003", speed = 1 },
		startup = 0.18, recovery = { hit = 0.15, block = 0.15, whiff = 0.25 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 7.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.18, shape = box(4, 5, 4.5, 2.75), damage = 2, posture = 8, hitstun = 0.45, blockstun = 0.15,
				knockback = { strength = 2, up = 0 }, hooks = { vfx = "dagger_m1_3_hit", sfx = "dagger_m1_3_hit" } },
		},
		cancels = {},
		windows = {},
	},
	dagger_m1_4 = { -- Cross slash (both blades)
		id = "dagger_m1_4", name = "Cross slash", schema = 1, anim = { id = "rbxassetid://2002004", speed = 1 },
		startup = 0.18, recovery = { hit = 0.15, block = 0.15, whiff = 0.25 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 7.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.18, shape = box(4, 5, 4.5, 2.75), damage = 2, posture = 8, hitstun = 0.69, blockstun = 0.15,
				knockback = { strength = 2, up = 0 }, hooks = { vfx = "dagger_m1_4_hit", sfx = "dagger_m1_4_hit" } },
		},
		cancels = {},
		windows = {},
	},
	dagger_m1_5 = { -- Spinning cut (finisher)
		id = "dagger_m1_5", name = "Spinning cut", schema = 1, anim = { id = "rbxassetid://2002005", speed = 1 },
		startup = 0.2, recovery = { hit = 0.3, block = 0.4, whiff = 0.5 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 8,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.2, shape = box(4.5, 5, 5, 3), damage = 3, posture = 12, hitstun = 0.6, blockstun = 0.2,
				knockback = { strength = 18, up = 0 }, hooks = { vfx = "dagger_m1_5_hit", sfx = "dagger_m1_5_hit" } },
		},
		cancels = {},
		windows = {},
	},
	dagger_heavy = { -- Reverse-grip drive (heavy)
		id = "dagger_heavy", name = "Reverse-grip drive", schema = 1, anim = { id = "rbxassetid://2002006", speed = 1 },
		startup = 0.47, recovery = { hit = 0.4, block = 0.5, whiff = 0.6 }, cooldown = 2.5, cost = { stamina = 0 }, maxRange = 8,
		tags = { "Melee", "Parryable", "Feintable" },
		hits = {
			{ marker = "Hit", at = 0.47, shape = box(4, 5, 5, 3), damage = 9, posture = 20, hitstun = 0.75, blockstun = 0.2,
				knockback = { strength = 10, up = 0 }, hooks = { vfx = "dagger_heavy_hit", sfx = "dagger_heavy_hit" } },
		},
		cancels = {},
		windows = { feint = { from = 0, to = 0.22 } },
		tier = 2,
	},
	dagger_crit = { -- Shadow Lunge (critical)
		id = "dagger_crit", name = "Shadow Lunge", schema = 1, anim = { id = "rbxassetid://2002007", speed = 1 },
		startup = 0.42, recovery = { hit = 0.45, block = 0.6, whiff = 0.6 }, cooldown = 6, cost = { stamina = 0 }, maxRange = 20,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.42, shape = box(4, 5, 4.5, 2.75), damage = 8, posture = 15, hitstun = 0.7, blockstun = 0.25,
				knockback = { strength = 6, up = 0 }, hooks = { vfx = "dagger_crit_hit", sfx = "dagger_crit_hit" } },
		},
		cancels = {},
		windows = {},
		tier = 3,
	},
	dagger_run = { -- Sliding stab (running)
		id = "dagger_run", name = "Sliding stab", schema = 1, anim = { id = "rbxassetid://2002008", speed = 1 },
		startup = 0.3, recovery = { hit = 0.4, block = 0.5, whiff = 0.6 }, cooldown = 1, cost = { stamina = 0 }, maxRange = 13,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.3, shape = box(3, 4, 5, 2.5), damage = 6, posture = 15, hitstun = 0.6, blockstun = 0.25,
				knockback = { strength = 5, up = 0 }, hooks = { vfx = "dagger_run_hit", sfx = "dagger_run_hit" } },
		},
		cancels = {},
		windows = {},
	},
	dagger_air = { -- Diving stab (aerial)
		id = "dagger_air", name = "Diving stab", schema = 1, anim = { id = "rbxassetid://2002009", speed = 1 },
		startup = 0.23, recovery = { hit = 0.35, block = 0.45, whiff = 0.55 }, cooldown = 0.8, cost = { stamina = 0 }, maxRange = 7.5,
		tags = { "Melee", "Parryable", "HitsAirborne" },
		hits = {
			{ marker = "Hit", at = 0.23, shape = box(4, 6, 4.5, 2.5, -1.5), damage = 4, posture = 10, hitstun = 0.5, blockstun = 0.2,
				knockback = { strength = 4, up = -10 }, hooks = { vfx = "dagger_air_hit", sfx = "dagger_air_hit" } },
		},
		cancels = {},
		windows = {},
	},
}

local chains = {
	dagger_m1 = { id = "dagger_m1", steps = { "dagger_m1_1", "dagger_m1_2", "dagger_m1_3", "dagger_m1_4", "dagger_m1_5" },
		minGap = { 0.25, 0.25, 0.25, 0.38 }, resetAfter = 1.2, finisherCooldown = 1 },
}

-- sidecar: reach tier, extended hurtbox (v2 `hurtExtend`), movement (v2 `movement`), height (v2 `height`),
-- pull, art job, and presentation pointers (Forge template names / SFX recipe names / Styl clip key = move id)
local extras = {
	dagger_m1_1 = { role = "m1" },
	dagger_m1_2 = { role = "m1" },
	dagger_m1_3 = { role = "m1" },
	dagger_m1_4 = { role = "m1" },
	dagger_m1_5 = { role = "fin" },
	dagger_heavy = { role = "heavy", hurtExtend = { size = { x = 2, y = 4, z = 2.5 }, offset = { x = 0, y = 0, z = -2.75 }, from = "Startup" } },
	dagger_crit = { role = "crit", hurtExtend = { size = { x = 2, y = 4, z = 2 }, offset = { x = 0, y = 0, z = -2.5 }, from = "Startup" }, movement = { kind = "Lunge", speed = 60, window = { from = 0.3, to = 0.52 }, sweep = true }, job = "Mobility / gap close" },
	dagger_run = { role = "run", hurtExtend = { size = { x = 2, y = 4, z = 2 }, offset = { x = 0, y = 0, z = -2.5 }, from = "Startup" }, movement = { kind = "Lunge", speed = 24, window = { from = 0.05, to = 0.3 }, sweep = true } },
	dagger_air = { role = "air" },
}

local guard = { reachTier = 1, farEdge = { 4.5, 5.5 }, chipOnBlock = 0.1 } -- chip: share of damage that goes through block

return { class = "dagger", moves = moves, chains = chains, extras = extras, guard = guard }
```

## Swords and katanas

Source: [[Swords and Katanas]], sword rows of [[Combat Balancing Numbers]] and [[M1 Combo System]] (links at 0.22 s, minGap 0.32 / 0.40). Gap fills: heavy (generic heavy row), the iaido art, running and aerial, 5 % chip.

**Frame data** (seconds; hit frame = first 60 fps frame at or after `startup`; recovery runs from the last hit; on block = blockstun − block recovery (the framework value, listed as the last active frame) / the same minus the active time (classic first-active-frame figure)):

| Move | id | Hit (s / f) | Active | Recovery hit / block / whiff | Hitstun (after ×0.93 decay, 1 starter) | Blockstun | On block last / first | Dmg | Posture | KB (up) | CD | Tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Diagonal down-cut | `sword_m1_1` | 0.22 / 14 | 0.05 | 0.22 / 0.22 / 0.32 | 0.5 (0.465) | 0.22 | link (see chain) | 2.5 | 12 | 3 (0) | — | Melee, Parryable |
| Rising backhand | `sword_m1_2` | 0.22 / 14 | 0.05 | 0.22 / 0.22 / 0.32 | 0.5 (0.432) | 0.22 | link (see chain) | 2.5 | 12 | 3 (0) | — | Melee, Parryable |
| Horizontal cut | `sword_m1_3` | 0.22 / 14 | 0.05 | 0.22 / 0.22 / 0.32 | 0.74 (0.595) | 0.22 | link (see chain) | 3 | 12 | 3 (0) | — | Melee, Parryable |
| Overhead cut (finisher) | `sword_m1_4` | 0.3 / 18 | 0.07 | 0.35 / 0.45 / 0.55 | 0.65 (0.486) | 0.3 | −0.15 / −0.22 (exempt: pushback) | 4.5 | 15 | 22 (0) | — | Melee, Parryable |
| Two-hand overhead (heavy) | `sword_heavy` | 0.55 / 33 | 0.1 | 0.45 / 0.55 / 0.65 | 0.8 | 0.25 | **−0.3** / −0.4 | 12 | 35 | 12 (0) | 2.5 | Melee, Parryable, Feintable |
| Iaido Draw (critical) | `sword_crit` | 0.58 / 35 | 0.05 | 0.5 / 0.7 / 0.7 | 0.85 | 0.3 | **−0.4** / −0.45 | 11 | 40 | 10 (0) | 7 | Melee, Parryable |
| Lunge cut (running) | `sword_run` | 0.3 / 18 | 0.08 | 0.4 / 0.5 / 0.6 | 0.6 | 0.25 | **−0.25** / −0.33 | 7 | 20 | 6 (0) | 1 | Melee, Parryable |
| Falling cut (aerial) | `sword_air` | 0.25 / 15 | 0.07 | 0.35 / 0.48 / 0.58 | 0.55 | 0.22 | **−0.26** / −0.33 | 5 | 12 | 6 (−10) | 0.8 | Melee, Parryable, HitsAirborne |

**M1 chain `sword_m1`** (minGap 0.32 / 0.32 / 0.4 s = 20 / 20 / 24 f; reset 1.2 s; finisher cooldown 1 s). Gap on block = minGap + next hit − (hit + blockstun); true combo needs hitstun × 0.93^(hits already in the combo, one starter counted) ≥ minGap − hit + next hit + 0.10:

| Link | Gap on block | Verdict vs 0.18 s (0.183 s) M1 | Hitstun needed | Hitstun after decay (1 starter) | Margin |
|---|---|---|---|---|---|
| 1→2 | 0.1 | Trap by 0.08 | 0.42 | 0.465 | +0.045 |
| 2→3 | 0.1 | Trap by 0.08 | 0.42 | 0.432 | +0.012 |
| 3→4 | 0.26 | Gap by 0.08 | 0.58 | 0.595 | +0.015 |

**String damage** (revised 2026-11-05): 2.5 / 2.5 / 3 / 4.5 = 12.5 raw, **10.84 % HP after ×0.92 scaling** (4 hits), target 8–12 % ([[Combat Balancing Numbers]]); first press to last hit 1.34 s, so 8.1 % HP per second of string.

**Reach, hurtbox and presentation** (tier 2, far edge 7.5–8.5 studs; extension = query-only box from 1.5 studs ahead, far edge 1.5 studs short of the hitbox; hook ids are `<move id>_hit`, or `_hit1` / `_hit2`, and the clip key is the move id ([[Combat Asset Naming and Folder Structure]])):

| id | Hitbox W×H×D, centre → far edge | Extended hurtbox | Extra | VFX (Forge template) | SFX | Styl clip |
|---|---|---|---|---|---|---|
| `sword_m1_1` | 6×5×7, 4.5 ahead → **8** | none | — | `Slash_Light_A` | [[SFX Recipe - Blade Hit]] + light whoosh | [[Styl Weapon Recipe - Sword]] `sword_m1_1` (hit f14, `CanChain` 20, `Recovered` 33) |
| `sword_m1_2` | 6×5×7, 4.5 ahead → **8** | none | — | `Slash_Light_B` | [[SFX Recipe - Blade Hit]] + light whoosh | [[Styl Weapon Recipe - Sword]] `sword_m1_2` (hit f14, `CanChain` 20, `Recovered` 33) |
| `sword_m1_3` | 6×5×7, 4.5 ahead → **8** | none | — | `Slash_Light_A` | [[SFX Recipe - Blade Hit]] + light whoosh | [[Styl Weapon Recipe - Sword]] `sword_m1_3` (hit f14, `CanChain` 24, `Recovered` 33) |
| `sword_m1_4` | 5×6×8, 4 ahead → **8** | none | — | slash card ([[Slash and Arc VFX]]) | [[SFX Recipe - Blade Hit]] | [[Styl Weapon Recipe - Sword]] `sword_m1_4` (hit f18, `Recovered` 51) |
| `sword_heavy` | 6×6×7, 4.5 ahead → **8** | 3×4×5, 4 ahead → 6.5 (Startup → end of recovery) | Feint 0–0.3 s | `Slash_Light_B` + slash card | [[SFX Recipe - Blade Hit]] + heavy whoosh | [[Styl Weapon Recipe - Sword]] `sword_heavy` (hit f33, `FeintEnd` 18, `Recovered` 72) |
| `sword_crit` | 7×4×8, 4 ahead → **8** | 3×4×5, 4 ahead → 6.5 (Startup → end of recovery) | Job: Posture pressure (hand-on-hilt telegraph, cut in 2–3 f) | `Slash_Light_A` + thin straight crescent | [[SFX Recipe - Blade Hit]] | [[Styl Weapon Recipe - Sword]] `sword_crit` (hit f35, `Recovered` 77) |
| `sword_run` | 6×5×7, 4.5 ahead → **8** | 3×4×5, 4 ahead → 6.5 (Startup → end of recovery) | Lunge 24 studs/s, 0.05–0.3 s | `Dash_Burst` + `Slash_Light_A` | [[SFX Recipe - Dash]] + [[SFX Recipe - Blade Hit]] | Adapt [[Styl Recipe - Dash Strike]] (hit f18) |
| `sword_air` | 6×6×6, 4.5 ahead, 1.5 low → **7.5** | none | — | `Slash_Light_B` | [[SFX Recipe - Blade Hit]] | No recipe: air M1 rows in [[Uppercut Slam and Aerial Animations on R6]] (hit f15) |

**Block and parry properties:** chip **5 %** of damage on block · posture on block: M1 12, finisher 15, heavy 35, crit 40 · Reference class (1x); clang tail on block, signature ping on parry · All-rounder, strong crit, clean arcs; 1H/2H stance (+10 % posture in 2H, Deepwoken). Block spark `Block_Spark` / `Block_Spark_Chip` with [[SFX Recipe - Block Thud and Chip]]; parry `Parry_Spark` / `Parry_Perfect` with [[SFX Recipe - Parry Ring]] / [[SFX Recipe - Perfect Parry]]; guard break `Guard_Break` with [[SFX Recipe - Guard Break]]; block and parry clips from [[Styl Recipe - Block and Parry]]. Trail: Trail on the full blade, Lifetime 0.10–0.13 (katana) / 0.12–0.15 s (sword). Hit-stop 2–4 f.

```lua
-- ReplicatedStorage/Combat/MoveData/Weapons/Swords.luau  (pure data; validated under Lune, see Validation)
-- weapon-data: sword
-- moves are schema-1 MoveDef rows; extras is a sidecar using Move Data Schema v2 Proposal field shapes.
local function box(w: number, h: number, d: number, ahead: number, y: number?)
	return { kind = "Box", size = { x = w, y = h, z = d }, offset = { x = 0, y = y or 0, z = -ahead } }
end
local function sphere(r: number)
	return { kind = "Sphere", radius = r, offset = { x = 0, y = 0, z = 0 } }
end

local moves = {
	sword_m1_1 = { -- Diagonal down-cut
		id = "sword_m1_1", name = "Diagonal down-cut", schema = 1, anim = { id = "rbxassetid://2003001", speed = 1 },
		startup = 0.22, recovery = { hit = 0.22, block = 0.22, whiff = 0.32 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.22, shape = box(6, 5, 7, 4.5), damage = 2.5, posture = 12, hitstun = 0.5, blockstun = 0.22,
				knockback = { strength = 3, up = 0 }, hooks = { vfx = "sword_m1_1_hit", sfx = "sword_m1_1_hit" } },
		},
		cancels = {},
		windows = {},
	},
	sword_m1_2 = { -- Rising backhand
		id = "sword_m1_2", name = "Rising backhand", schema = 1, anim = { id = "rbxassetid://2003002", speed = 1 },
		startup = 0.22, recovery = { hit = 0.22, block = 0.22, whiff = 0.32 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.22, shape = box(6, 5, 7, 4.5), damage = 2.5, posture = 12, hitstun = 0.5, blockstun = 0.22,
				knockback = { strength = 3, up = 0 }, hooks = { vfx = "sword_m1_2_hit", sfx = "sword_m1_2_hit" } },
		},
		cancels = {},
		windows = {},
	},
	sword_m1_3 = { -- Horizontal cut
		id = "sword_m1_3", name = "Horizontal cut", schema = 1, anim = { id = "rbxassetid://2003003", speed = 1 },
		startup = 0.22, recovery = { hit = 0.22, block = 0.22, whiff = 0.32 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.22, shape = box(6, 5, 7, 4.5), damage = 3, posture = 12, hitstun = 0.74, blockstun = 0.22,
				knockback = { strength = 3, up = 0 }, hooks = { vfx = "sword_m1_3_hit", sfx = "sword_m1_3_hit" } },
		},
		cancels = {},
		windows = {},
	},
	sword_m1_4 = { -- Overhead cut (finisher)
		id = "sword_m1_4", name = "Overhead cut", schema = 1, anim = { id = "rbxassetid://2003004", speed = 1 },
		startup = 0.3, recovery = { hit = 0.35, block = 0.45, whiff = 0.55 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.3, shape = box(5, 6, 8, 4), damage = 4.5, posture = 15, hitstun = 0.65, blockstun = 0.3,
				knockback = { strength = 22, up = 0 }, hooks = { vfx = "sword_m1_4_hit", sfx = "sword_m1_4_hit" } },
		},
		cancels = {},
		windows = {},
	},
	sword_heavy = { -- Two-hand overhead (heavy)
		id = "sword_heavy", name = "Two-hand overhead", schema = 1, anim = { id = "rbxassetid://2003005", speed = 1 },
		startup = 0.55, recovery = { hit = 0.45, block = 0.55, whiff = 0.65 }, cooldown = 2.5, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable", "Feintable" },
		hits = {
			{ marker = "Hit", at = 0.55, shape = box(6, 6, 7, 4.5), damage = 12, posture = 35, hitstun = 0.8, blockstun = 0.25,
				knockback = { strength = 12, up = 0 }, hooks = { vfx = "sword_heavy_hit", sfx = "sword_heavy_hit" } },
		},
		cancels = {},
		windows = { feint = { from = 0, to = 0.3 } },
		tier = 2,
	},
	sword_crit = { -- Iaido Draw (critical)
		id = "sword_crit", name = "Iaido Draw", schema = 1, anim = { id = "rbxassetid://2003006", speed = 1 },
		startup = 0.58, recovery = { hit = 0.5, block = 0.7, whiff = 0.7 }, cooldown = 7, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.58, shape = box(7, 4, 8, 4), damage = 11, posture = 40, hitstun = 0.85, blockstun = 0.3,
				knockback = { strength = 10, up = 0 }, hooks = { vfx = "sword_crit_hit", sfx = "sword_crit_hit" } },
		},
		cancels = {},
		windows = {},
		tier = 3,
	},
	sword_run = { -- Lunge cut (running)
		id = "sword_run", name = "Lunge cut", schema = 1, anim = { id = "rbxassetid://2003007", speed = 1 },
		startup = 0.3, recovery = { hit = 0.4, block = 0.5, whiff = 0.6 }, cooldown = 1, cost = { stamina = 0 }, maxRange = 16,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.3, shape = box(6, 5, 7, 4.5), damage = 7, posture = 20, hitstun = 0.6, blockstun = 0.25,
				knockback = { strength = 6, up = 0 }, hooks = { vfx = "sword_run_hit", sfx = "sword_run_hit" } },
		},
		cancels = {},
		windows = {},
	},
	sword_air = { -- Falling cut (aerial)
		id = "sword_air", name = "Falling cut", schema = 1, anim = { id = "rbxassetid://2003008", speed = 1 },
		startup = 0.25, recovery = { hit = 0.35, block = 0.48, whiff = 0.58 }, cooldown = 0.8, cost = { stamina = 0 }, maxRange = 10,
		tags = { "Melee", "Parryable", "HitsAirborne" },
		hits = {
			{ marker = "Hit", at = 0.25, shape = box(6, 6, 6, 4.5, -1.5), damage = 5, posture = 12, hitstun = 0.55, blockstun = 0.22,
				knockback = { strength = 6, up = -10 }, hooks = { vfx = "sword_air_hit", sfx = "sword_air_hit" } },
		},
		cancels = {},
		windows = {},
	},
}

local chains = {
	sword_m1 = { id = "sword_m1", steps = { "sword_m1_1", "sword_m1_2", "sword_m1_3", "sword_m1_4" },
		minGap = { 0.32, 0.32, 0.4 }, resetAfter = 1.2, finisherCooldown = 1 },
}

-- sidecar: reach tier, extended hurtbox (v2 `hurtExtend`), movement (v2 `movement`), height (v2 `height`),
-- pull, art job, and presentation pointers (Forge template names / SFX recipe names / Styl clip key = move id)
local extras = {
	sword_m1_1 = { role = "m1" },
	sword_m1_2 = { role = "m1" },
	sword_m1_3 = { role = "m1" },
	sword_m1_4 = { role = "fin" },
	sword_heavy = { role = "heavy", hurtExtend = { size = { x = 3, y = 4, z = 5 }, offset = { x = 0, y = 0, z = -4 }, from = "Startup" } },
	sword_crit = { role = "crit", hurtExtend = { size = { x = 3, y = 4, z = 5 }, offset = { x = 0, y = 0, z = -4 }, from = "Startup" }, job = "Posture pressure" },
	sword_run = { role = "run", hurtExtend = { size = { x = 3, y = 4, z = 5 }, offset = { x = 0, y = 0, z = -4 }, from = "Startup" }, movement = { kind = "Lunge", speed = 24, window = { from = 0.05, to = 0.3 }, sweep = true } },
	sword_air = { role = "air" },
}

local guard = { reachTier = 2, farEdge = { 7.5, 8.5 }, chipOnBlock = 0.05 } -- chip: share of damage that goes through block

return { class = "sword", moves = moves, chains = chains, extras = extras, guard = guard }
```

## Greatswords

Source: [[Greatswords and Heavy Weapons]] (39 f links, 0.35 s blockstun, 7 × 6 × 8 box 4 ahead), greatsword rows of [[Combat Balancing Numbers]]. Link hitstun **0.82 / 0.88 / 1.07 s** (re-tuned 2026-11-05 for decay after a starter; was 0.82 / 0.82 / 0.98, see conflict 1). Gap fills: finisher recovery, heavy, the hyperarmor art (Deepwoken heavy crit pattern, [[Armor Types and Hyperarmor]]), running and aerial (aerial damage already includes the −15 % heavy aerial penalty), 10 % chip (Great Maul).

**Frame data** (seconds; hit frame = first 60 fps frame at or after `startup`; recovery runs from the last hit; on block = blockstun − block recovery (the framework value, listed as the last active frame) / the same minus the active time (classic first-active-frame figure)):

| Move | id | Hit (s / f) | Active | Recovery hit / block / whiff | Hitstun (after ×0.93 decay, 1 starter) | Blockstun | On block last / first | Dmg | Posture | KB (up) | CD | Tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Shoulder cleave | `greatsword_m1_1` | 0.3 / 18 | 0.083 | 0.4 / 0.45 / 0.55 | 0.82 (0.763) | 0.35 | link (see chain) | 3.5 | 18 | 4 (0) | — | Melee, Parryable |
| Return sweep | `greatsword_m1_2` | 0.3 / 18 | 0.083 | 0.4 / 0.45 / 0.55 | 0.88 (0.761) | 0.35 | link (see chain) | 3.5 | 18 | 4 (0) | — | Melee, Parryable |
| Rising cut | `greatsword_m1_3` | 0.3 / 18 | 0.083 | 0.4 / 0.45 / 0.55 | 1.07 (0.861) | 0.35 | link (see chain) | 3.5 | 18 | 4 (0) | — | Melee, Parryable |
| Overhead slam (finisher) | `greatsword_m1_4` | 0.4 / 24 | 0.1 | 0.5 / 0.6 / 0.75 | 0.8 (0.598) | 0.35 | −0.25 / −0.35 (exempt: pushback) | 5 | 25 | 25 (0) | — | Melee, Parryable |
| Overhead slam (heavy) | `greatsword_heavy` | 0.6 / 36 | 0.1 | 0.55 / 0.65 / 0.8 | 0.85 | 0.3 | **−0.35** / −0.45 | 15 | 40 | 15 (0) | 3 | Melee, Parryable, Feintable |
| Juggernaut Cleave (critical) | `greatsword_crit` | 0.72 / 44 | 0.1 | 0.7 / 0.9 / 0.9 | 1 | 0.4 | **−0.5** / −0.6 | 16 | 50 | 20 (0) | 10 | Melee, Parryable, GuardBreak, HyperArmor |
| Charging swing (running) | `greatsword_run` | 0.35 / 21 | 0.1 | 0.5 / 0.6 / 0.75 | 0.7 | 0.3 | **−0.3** / −0.4 | 10 | 28 | 12 (0) | 1.2 | Melee, Parryable |
| Plunge (aerial) | `greatsword_air` | 0.3 / 18 | 0.1 | 0.5 / 0.6 / 0.7 | 0.65 | 0.3 | **−0.3** / −0.4 | 8 | 22 | 8 (−15) | 1 | Melee, Parryable, HitsAirborne |

**M1 chain `greatsword_m1`** (minGap 0.65 / 0.65 / 0.65 s = 39 / 39 / 39 f; reset 1.4 s; finisher cooldown 1.2 s). Gap on block = minGap + next hit − (hit + blockstun); true combo needs hitstun × 0.93^(hits already in the combo, one starter counted) ≥ minGap − hit + next hit + 0.10:

| Link | Gap on block | Verdict vs 0.18 s (0.183 s) M1 | Hitstun needed | Hitstun after decay (1 starter) | Margin |
|---|---|---|---|---|---|
| 1→2 | 0.3 | Gap by 0.12 | 0.75 | 0.763 | +0.013 |
| 2→3 | 0.3 | Gap by 0.12 | 0.75 | 0.761 | +0.011 |
| 3→4 | 0.4 | Gap by 0.22 | 0.85 | 0.861 | +0.011 |

**String damage** (revised 2026-11-05): 3.5 / 3.5 / 3.5 / 5 = 15.5 raw, **13.58 % HP after ×0.92 scaling** (4 hits), target 11–14 % ([[Combat Balancing Numbers]]); first press to last hit 2.35 s, so 5.8 % HP per second of string.

**Reach, hurtbox and presentation** (tier 2, far edge 7.5–8.5 studs; extension = query-only box from 1.5 studs ahead, far edge 1.5 studs short of the hitbox; hook ids are `<move id>_hit`, or `_hit1` / `_hit2`, and the clip key is the move id ([[Combat Asset Naming and Folder Structure]])):

| id | Hitbox W×H×D, centre → far edge | Extended hurtbox | Extra | VFX (Forge template) | SFX | Styl clip |
|---|---|---|---|---|---|---|
| `greatsword_m1_1` | 7×6×8, 4 ahead → **8** | none | — | `Slash_Light_B` (wide, dark body) | [[SFX Recipe - Blade Hit]] + heavy whoosh | [[Styl Weapon Recipe - Greatsword]] `greatsword_m1_1` (hit f18, `CanChain` 39, `Recovered` 51) |
| `greatsword_m1_2` | 7×6×8, 4 ahead → **8** | none | — | `Slash_Light_A` (wide) | [[SFX Recipe - Blade Hit]] + heavy whoosh | [[Styl Weapon Recipe - Greatsword]] `greatsword_m1_2` (hit f18, `CanChain` 39, `Recovered` 51) |
| `greatsword_m1_3` | 7×6×8, 4 ahead → **8** | none | — | `Slash_Light_B` (wide) | [[SFX Recipe - Blade Hit]] + heavy whoosh | [[Styl Weapon Recipe - Greatsword]] `greatsword_m1_3` (hit f18, `CanChain` 39, `Recovered` 51) |
| `greatsword_m1_4` | 8×6×8, 4 ahead → **8** | 3×4×5, 4 ahead → 6.5 (Startup → end of recovery) | — | `Shockwave_Ground` + thick crescent | [[SFX Recipe - Ground Slam and Crater]] (light) | [[Styl Weapon Recipe - Greatsword]] `greatsword_m1_4` (hit f24, `Recovered` 69) |
| `greatsword_heavy` | 7×6×8, 4 ahead → **8** | 3×4×5, 4 ahead → 6.5 (Startup → end of recovery) | Feint 0–0.35 s | `Shockwave_Ground` | [[SFX Recipe - Ground Slam and Crater]] + heavy whoosh | [[Styl Weapon Recipe - Greatsword]] `greatsword_heavy` (hit f36, `FeintEnd` 21, `Recovered` 84) |
| `greatsword_crit` | 8×6×8, 4 ahead → **8** | 3×4×5, 4 ahead → 6.5 (Startup → end of recovery) | Job: Guard break with hyperarmor and knockdown (Deepwoken heavy crit); Hyperarmor 0.15–0.82 s | `Guard_Break` on block, `Shockwave_Ground` on hit (hyperarmor shown by the system rim pulse) | [[SFX Recipe - Guard Break]] / [[SFX Recipe - Ground Slam and Crater]] | [[Styl Weapon Recipe - Greatsword]] `greatsword_crit` (hit f44, `Recovered` 98) |
| `greatsword_run` | 7×6×7, 4.5 ahead → **8** | 3×4×5, 4 ahead → 6.5 (Startup → end of recovery) | Lunge 20 studs/s, 0.05–0.35 s | `Dash_Burst` + `Slash_Light_B` | [[SFX Recipe - Dash]] + [[SFX Recipe - Blade Hit]] | Adapt [[Styl Recipe - Dash Strike]] (hit f21) |
| `greatsword_air` | 7×7×7, 4 ahead, 2 low → **7.5** | none | — | `Shockwave_Ground` | [[SFX Recipe - Ground Slam and Crater]] (light) | No recipe: ground slam from air in [[Uppercut Slam and Aerial Animations on R6]] (hit f18) |

**Block and parry properties:** chip **10 %** of damage on block · posture on block: M1 18, finisher 25, heavy 40, crit 50 (guard break) · Highest posture per hit; when parried, the attacker takes the most posture back (Deepwoken rule, see conflicts) · Breaks guards, hyperarmor on the crit, slow and punishable; −15 % aerial damage. Block spark `Block_Spark` / `Block_Spark_Chip` with [[SFX Recipe - Block Thud and Chip]]; parry `Parry_Spark` / `Parry_Perfect` with [[SFX Recipe - Parry Ring]] / [[SFX Recipe - Perfect Parry]]; guard break `Guard_Break` with [[SFX Recipe - Guard Break]]; block and parry clips from [[Styl Recipe - Block and Parry]]. Trail: Trail on the full blade (5–7 studs), Lifetime 0.18–0.30 s, darker body. Hit-stop 5–9 f; 8–12 f on guard break.

```lua
-- ReplicatedStorage/Combat/MoveData/Weapons/Greatswords.luau  (pure data; validated under Lune, see Validation)
-- weapon-data: greatsword
-- moves are schema-1 MoveDef rows; extras is a sidecar using Move Data Schema v2 Proposal field shapes.
local function box(w: number, h: number, d: number, ahead: number, y: number?)
	return { kind = "Box", size = { x = w, y = h, z = d }, offset = { x = 0, y = y or 0, z = -ahead } }
end
local function sphere(r: number)
	return { kind = "Sphere", radius = r, offset = { x = 0, y = 0, z = 0 } }
end

local moves = {
	greatsword_m1_1 = { -- Shoulder cleave
		id = "greatsword_m1_1", name = "Shoulder cleave", schema = 1, anim = { id = "rbxassetid://2004001", speed = 1 },
		startup = 0.3, recovery = { hit = 0.4, block = 0.45, whiff = 0.55 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.3, shape = box(7, 6, 8, 4), damage = 3.5, posture = 18, hitstun = 0.82, blockstun = 0.35,
				knockback = { strength = 4, up = 0 }, hooks = { vfx = "greatsword_m1_1_hit", sfx = "greatsword_m1_1_hit" } },
		},
		cancels = {},
		windows = {},
	},
	greatsword_m1_2 = { -- Return sweep
		id = "greatsword_m1_2", name = "Return sweep", schema = 1, anim = { id = "rbxassetid://2004002", speed = 1 },
		startup = 0.3, recovery = { hit = 0.4, block = 0.45, whiff = 0.55 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.3, shape = box(7, 6, 8, 4), damage = 3.5, posture = 18, hitstun = 0.88, blockstun = 0.35,
				knockback = { strength = 4, up = 0 }, hooks = { vfx = "greatsword_m1_2_hit", sfx = "greatsword_m1_2_hit" } },
		},
		cancels = {},
		windows = {},
	},
	greatsword_m1_3 = { -- Rising cut
		id = "greatsword_m1_3", name = "Rising cut", schema = 1, anim = { id = "rbxassetid://2004003", speed = 1 },
		startup = 0.3, recovery = { hit = 0.4, block = 0.45, whiff = 0.55 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.3, shape = box(7, 6, 8, 4), damage = 3.5, posture = 18, hitstun = 1.07, blockstun = 0.35,
				knockback = { strength = 4, up = 0 }, hooks = { vfx = "greatsword_m1_3_hit", sfx = "greatsword_m1_3_hit" } },
		},
		cancels = {},
		windows = {},
	},
	greatsword_m1_4 = { -- Overhead slam (finisher)
		id = "greatsword_m1_4", name = "Overhead slam", schema = 1, anim = { id = "rbxassetid://2004004", speed = 1 },
		startup = 0.4, recovery = { hit = 0.5, block = 0.6, whiff = 0.75 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.4, shape = box(8, 6, 8, 4), damage = 5, posture = 25, hitstun = 0.8, blockstun = 0.35,
				knockback = { strength = 25, up = 0 }, hooks = { vfx = "greatsword_m1_4_hit", sfx = "greatsword_m1_4_hit" } },
		},
		cancels = {},
		windows = {},
	},
	greatsword_heavy = { -- Overhead slam (heavy)
		id = "greatsword_heavy", name = "Overhead slam", schema = 1, anim = { id = "rbxassetid://2004005", speed = 1 },
		startup = 0.6, recovery = { hit = 0.55, block = 0.65, whiff = 0.8 }, cooldown = 3, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable", "Feintable" },
		hits = {
			{ marker = "Hit", at = 0.6, shape = box(7, 6, 8, 4), damage = 15, posture = 40, hitstun = 0.85, blockstun = 0.3,
				knockback = { strength = 15, up = 0 }, hooks = { vfx = "greatsword_heavy_hit", sfx = "greatsword_heavy_hit" } },
		},
		cancels = {},
		windows = { feint = { from = 0, to = 0.35 } },
		tier = 2,
	},
	greatsword_crit = { -- Juggernaut Cleave (critical)
		id = "greatsword_crit", name = "Juggernaut Cleave", schema = 1, anim = { id = "rbxassetid://2004006", speed = 1 },
		startup = 0.72, recovery = { hit = 0.7, block = 0.9, whiff = 0.9 }, cooldown = 10, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable", "GuardBreak", "HyperArmor" },
		hits = {
			{ marker = "Hit", at = 0.72, shape = box(8, 6, 8, 4), damage = 16, posture = 50, hitstun = 1, blockstun = 0.4,
				knockback = { strength = 20, up = 0 }, hooks = { vfx = "greatsword_crit_hit", sfx = "greatsword_crit_hit" } },
		},
		cancels = {},
		windows = { armor = { from = 0.15, to = 0.82 } },
		tier = 3,
	},
	greatsword_run = { -- Charging swing (running)
		id = "greatsword_run", name = "Charging swing", schema = 1, anim = { id = "rbxassetid://2004007", speed = 1 },
		startup = 0.35, recovery = { hit = 0.5, block = 0.6, whiff = 0.75 }, cooldown = 1.2, cost = { stamina = 0 }, maxRange = 16,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.35, shape = box(7, 6, 7, 4.5), damage = 10, posture = 28, hitstun = 0.7, blockstun = 0.3,
				knockback = { strength = 12, up = 0 }, hooks = { vfx = "greatsword_run_hit", sfx = "greatsword_run_hit" } },
		},
		cancels = {},
		windows = {},
	},
	greatsword_air = { -- Plunge (aerial)
		id = "greatsword_air", name = "Plunge", schema = 1, anim = { id = "rbxassetid://2004008", speed = 1 },
		startup = 0.3, recovery = { hit = 0.5, block = 0.6, whiff = 0.7 }, cooldown = 1, cost = { stamina = 0 }, maxRange = 10,
		tags = { "Melee", "Parryable", "HitsAirborne" },
		hits = {
			{ marker = "Hit", at = 0.3, shape = box(7, 7, 7, 4, -2), damage = 8, posture = 22, hitstun = 0.65, blockstun = 0.3,
				knockback = { strength = 8, up = -15 }, hooks = { vfx = "greatsword_air_hit", sfx = "greatsword_air_hit" } },
		},
		cancels = {},
		windows = {},
	},
}

local chains = {
	greatsword_m1 = { id = "greatsword_m1", steps = { "greatsword_m1_1", "greatsword_m1_2", "greatsword_m1_3", "greatsword_m1_4" },
		minGap = { 0.65, 0.65, 0.65 }, resetAfter = 1.4, finisherCooldown = 1.2 },
}

-- sidecar: reach tier, extended hurtbox (v2 `hurtExtend`), movement (v2 `movement`), height (v2 `height`),
-- pull, art job, and presentation pointers (Forge template names / SFX recipe names / Styl clip key = move id)
local extras = {
	greatsword_m1_1 = { role = "m1" },
	greatsword_m1_2 = { role = "m1" },
	greatsword_m1_3 = { role = "m1" },
	greatsword_m1_4 = { role = "fin", hurtExtend = { size = { x = 3, y = 4, z = 5 }, offset = { x = 0, y = 0, z = -4 }, from = "Startup" } },
	greatsword_heavy = { role = "heavy", hurtExtend = { size = { x = 3, y = 4, z = 5 }, offset = { x = 0, y = 0, z = -4 }, from = "Startup" } },
	greatsword_crit = { role = "crit", hurtExtend = { size = { x = 3, y = 4, z = 5 }, offset = { x = 0, y = 0, z = -4 }, from = "Startup" }, job = "Guard break with hyperarmor and knockdown" },
	greatsword_run = { role = "run", hurtExtend = { size = { x = 3, y = 4, z = 5 }, offset = { x = 0, y = 0, z = -4 }, from = "Startup" }, movement = { kind = "Lunge", speed = 20, window = { from = 0.05, to = 0.35 }, sweep = true } },
	greatsword_air = { role = "air" },
}

local guard = { reachTier = 2, farEdge = { 7.5, 8.5 }, chipOnBlock = 0.1 } -- chip: share of damage that goes through block

return { class = "greatsword", moves = moves, chains = chains, extras = extras, guard = guard }
```

## Spears and polearms

Source: [[Spears Polearms and Scythes]] (links at 0.20 s, minGap 0.45 / 0.50, 3 × 4 × 9 thrust box 6–7 ahead, sweep 8 × 5 × 7), spear rows of [[Combat Balancing Numbers]], the spear extension row in [[Hitboxes vs Hurtboxes and Reach]] (thrust extensions start on startup frame 4: `from = "Startup", delay = 0.067`). Gap fills: finisher blockstun, heavy, the two-part launcher art (SpidersDW's spear crit description; launch velocity from [[Launchers and Air Combo System]]), running and aerial, 5 % chip.

**Frame data** (seconds; hit frame = first 60 fps frame at or after `startup`; recovery runs from the last hit; on block = blockstun − block recovery (the framework value, listed as the last active frame) / the same minus the active time (classic first-active-frame figure)):

| Move | id | Hit (s / f) | Active | Recovery hit / block / whiff | Hitstun (after ×0.93 decay, 1 starter) | Blockstun | On block last / first | Dmg | Posture | KB (up) | CD | Tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Quick thrust | `spear_m1_1` | 0.2 / 12 | 0.067 | 0.3 / 0.3 / 0.4 | 0.61 (0.567) | 0.2 | link (see chain) | 3 | 12 | 3 (0) | — | Melee, Parryable |
| Off-side thrust | `spear_m1_2` | 0.2 / 12 | 0.067 | 0.3 / 0.3 / 0.4 | 0.65 (0.562) | 0.2 | link (see chain) | 3 | 12 | 3 (0) | — | Melee, Parryable |
| Wide sweep | `spear_m1_3` | 0.2 / 12 | 0.083 | 0.3 / 0.3 / 0.4 | 0.86 (0.692) | 0.2 | link (see chain) | 3 | 12 | 3 (0) | — | Melee, Parryable |
| Overhead slam (finisher) | `spear_m1_4` | 0.28 / 17 | 0.08 | 0.4 / 0.5 / 0.6 | 0.7 (0.524) | 0.3 | −0.2 / −0.28 (exempt: pushback) | 4 | 15 | 20 (0) | — | Melee, Parryable |
| Piercing thrust (heavy) | `spear_heavy` | 0.52 / 32 | 0.1 | 0.45 / 0.55 / 0.65 | 0.8 | 0.25 | **−0.3** / −0.4 | 12 | 30 | 12 (0) | 2.5 | Melee, Parryable, Feintable |
| Twin Fang (critical) | `spear_crit` | 0.55 / 33 + 0.75 / 45 | 0.23 | 0.55 / 0.7 / 0.75 | 0.45 + 0.9 | 0.25 + 0.3 | **−0.4** / −0.63 | 6 + 8 | 15 + 20 | 0 (0) + 8 (40) | 8 | Melee, Parryable, HitsAirborne |
| Charging lunge (running) | `spear_run` | 0.32 / 20 | 0.1 | 0.45 / 0.55 / 0.65 | 0.65 | 0.3 | **−0.25** / −0.35 | 7 | 20 | 8 (0) | 1 | Melee, Parryable |
| Skewer drop (aerial) | `spear_air` | 0.27 / 17 | 0.08 | 0.4 / 0.5 / 0.6 | 0.55 | 0.25 | **−0.25** / −0.33 | 5 | 12 | 6 (−12) | 0.8 | Melee, Parryable, HitsAirborne |

**M1 chain `spear_m1`** (minGap 0.45 / 0.45 / 0.5 s = 27 / 27 / 30 f; reset 1.3 s; finisher cooldown 1 s). Gap on block = minGap + next hit − (hit + blockstun); true combo needs hitstun × 0.93^(hits already in the combo, one starter counted) ≥ minGap − hit + next hit + 0.10:

| Link | Gap on block | Verdict vs 0.18 s (0.183 s) M1 | Hitstun needed | Hitstun after decay (1 starter) | Margin |
|---|---|---|---|---|---|
| 1→2 | 0.25 | Gap by 0.07 | 0.55 | 0.567 | +0.017 |
| 2→3 | 0.25 | Gap by 0.07 | 0.55 | 0.562 | +0.012 |
| 3→4 | 0.38 | Gap by 0.2 | 0.68 | 0.692 | +0.012 |

**String damage** (revised 2026-11-05): 3 / 3 / 3 / 4 = 13 raw, **11.41 % HP after ×0.92 scaling** (4 hits), target 8–12 % ([[Combat Balancing Numbers]]); first press to last hit 1.68 s, so 6.8 % HP per second of string.

**Reach, hurtbox and presentation** (tier 3, far edge 10.5–11.5 studs; extension = query-only box from 1.5 studs ahead, far edge 1.5 studs short of the hitbox; hook ids are `<move id>_hit`, or `_hit1` / `_hit2`, and the clip key is the move id ([[Combat Asset Naming and Folder Structure]])):

| id | Hitbox W×H×D, centre → far edge | Extended hurtbox | Extra | VFX (Forge template) | SFX | Styl clip |
|---|---|---|---|---|---|---|
| `spear_m1_1` | 3×4×9, 6.5 ahead → **11** | 1.5×2×8, 5.5 ahead → 9.5 (Startup + 0.067 s (frame 4) → end of recovery) | — | `Pierce_Thrust` | [[SFX Recipe - Pierce Thrust]] + thrust whoosh | [[Styl Weapon Recipe - Spear]] `spear_m1_1` (hit f12, `CanChain` 27, `Recovered` 36) |
| `spear_m1_2` | 3×4×9, 6.5 ahead → **11** | 1.5×2×8, 5.5 ahead → 9.5 (Startup + 0.067 s (frame 4) → end of recovery) | — | `Pierce_Thrust` | [[SFX Recipe - Pierce Thrust]] (+1 st) + thrust whoosh | [[Styl Weapon Recipe - Spear]] `spear_m1_2` (hit f12, `CanChain` 27, `Recovered` 36) |
| `spear_m1_3` | 8×5×7, 7.5 ahead → **11** | 1.5×2×8, 5.5 ahead → 9.5 (Startup → end of recovery) | — | `Slash_Light_B` (head only) | [[SFX Recipe - Blade Hit]] + long whoosh | [[Styl Weapon Recipe - Spear]] `spear_m1_3` (hit f12, `CanChain` 30, `Recovered` 36) |
| `spear_m1_4` | 4×6×9, 6.5 ahead → **11** | 1.5×2×8, 5.5 ahead → 9.5 (Startup → end of recovery) | — | `Shockwave_Ground` (small) | [[SFX Recipe - Blade Hit]] + shaft creak | [[Styl Weapon Recipe - Spear]] `spear_m1_4` (hit f17, `Recovered` 53) |
| `spear_heavy` | 3×4×10, 6 ahead → **11** | 1.5×2×8, 5.5 ahead → 9.5 (Startup + 0.067 s (frame 4) → end of recovery) | Feint 0–0.27 s | `Pierce_Heavy` | [[SFX Recipe - Pierce Thrust]] (heavy takes + sub) + thrust whoosh | [[Styl Weapon Recipe - Spear]] `spear_heavy` (hit f32, `FeintEnd` 16, `Recovered` 71) |
| `spear_crit` | 3×4×9, 6.5 ahead → **11** ; 6×6×7, 7.5 ahead → **11** | 1.5×2×8, 5.5 ahead → 9.5 (Startup + 0.067 s (frame 4) → end of recovery) | Job: Launcher (two-part: thrust, then rising sweep) | `Pierce_Heavy` on `Hit1`, then `Shockwave_Air` on launch | [[SFX Recipe - Pierce Thrust]] (heavy thock, no jitter) on `Hit1`, then [[SFX Recipe - Blade Hit]] + rising whip on `Hit2` | [[Styl Weapon Recipe - Spear]] `spear_crit` (hits f33 + f45, `Recovered` 90) |
| `spear_run` | 3×4×9, 6.5 ahead → **11** | 1.5×2×8, 5.5 ahead → 9.5 (Startup + 0.067 s (frame 4) → end of recovery) | Lunge 24 studs/s, 0.05–0.32 s | `Dash_Burst` + `Pierce_Thrust` | [[SFX Recipe - Dash]] + [[SFX Recipe - Pierce Thrust]] | Adapt [[Styl Recipe - Dash Strike]] (hit f20) |
| `spear_air` | 3×5×9, 6 ahead, 1.5 low → **10.5** | none | — | `Pierce_Thrust` (aimed down the skewer) | [[SFX Recipe - Pierce Thrust]] | No recipe: air finisher rows in [[Uppercut Slam and Aerial Animations on R6]] (hit f17) |

**Block and parry properties:** chip **5 %** of damage on block · posture on block: M1 12, finisher 15, heavy 30, crit 15 + 20 · Every blocked link is a gap: a defender inside the tip gets a turn; dead zone inside 2 studs (the thrust box starts there) · Reach (long tier), lunges, weak up close; 10 % penetration on thrusts (Deepwoken Iron Spear). Block spark `Block_Spark` / `Block_Spark_Chip` with [[SFX Recipe - Block Thud and Chip]]; parry `Parry_Spark` / `Parry_Perfect` with [[SFX Recipe - Parry Ring]] / [[SFX Recipe - Perfect Parry]]; guard break `Guard_Break` with [[SFX Recipe - Guard Break]]; block and parry clips from [[Styl Recipe - Block and Parry]]. Trail: Trail on the spearhead only (1–1.5 studs), Lifetime 0.08–0.12 thrust / 0.15 s sweep; thrust hits play `Pierce_Thrust` / `Pierce_Heavy` ([[Forge Recipe - Pierce Thrust]]), whose tip ring replaces the old `Shockwave_Air` ring. Hit-stop 2–4 f (heavy 4–6).

```lua
-- ReplicatedStorage/Combat/MoveData/Weapons/Spears.luau  (pure data; validated under Lune, see Validation)
-- weapon-data: spear
-- moves are schema-1 MoveDef rows; extras is a sidecar using Move Data Schema v2 Proposal field shapes.
local function box(w: number, h: number, d: number, ahead: number, y: number?)
	return { kind = "Box", size = { x = w, y = h, z = d }, offset = { x = 0, y = y or 0, z = -ahead } }
end
local function sphere(r: number)
	return { kind = "Sphere", radius = r, offset = { x = 0, y = 0, z = 0 } }
end

local moves = {
	spear_m1_1 = { -- Quick thrust
		id = "spear_m1_1", name = "Quick thrust", schema = 1, anim = { id = "rbxassetid://2005001", speed = 1 },
		startup = 0.2, recovery = { hit = 0.3, block = 0.3, whiff = 0.4 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 13.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.2, shape = box(3, 4, 9, 6.5), damage = 3, posture = 12, hitstun = 0.61, blockstun = 0.2,
				knockback = { strength = 3, up = 0 }, hooks = { vfx = "spear_m1_1_hit", sfx = "spear_m1_1_hit" } },
		},
		cancels = {},
		windows = {},
	},
	spear_m1_2 = { -- Off-side thrust
		id = "spear_m1_2", name = "Off-side thrust", schema = 1, anim = { id = "rbxassetid://2005002", speed = 1 },
		startup = 0.2, recovery = { hit = 0.3, block = 0.3, whiff = 0.4 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 13.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.2, shape = box(3, 4, 9, 6.5), damage = 3, posture = 12, hitstun = 0.65, blockstun = 0.2,
				knockback = { strength = 3, up = 0 }, hooks = { vfx = "spear_m1_2_hit", sfx = "spear_m1_2_hit" } },
		},
		cancels = {},
		windows = {},
	},
	spear_m1_3 = { -- Wide sweep
		id = "spear_m1_3", name = "Wide sweep", schema = 1, anim = { id = "rbxassetid://2005003", speed = 1 },
		startup = 0.2, recovery = { hit = 0.3, block = 0.3, whiff = 0.4 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 13.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.2, shape = box(8, 5, 7, 7.5), damage = 3, posture = 12, hitstun = 0.86, blockstun = 0.2,
				knockback = { strength = 3, up = 0 }, hooks = { vfx = "spear_m1_3_hit", sfx = "spear_m1_3_hit" } },
		},
		cancels = {},
		windows = {},
	},
	spear_m1_4 = { -- Overhead slam (finisher)
		id = "spear_m1_4", name = "Overhead slam", schema = 1, anim = { id = "rbxassetid://2005004", speed = 1 },
		startup = 0.28, recovery = { hit = 0.4, block = 0.5, whiff = 0.6 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 13.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.28, shape = box(4, 6, 9, 6.5), damage = 4, posture = 15, hitstun = 0.7, blockstun = 0.3,
				knockback = { strength = 20, up = 0 }, hooks = { vfx = "spear_m1_4_hit", sfx = "spear_m1_4_hit" } },
		},
		cancels = {},
		windows = {},
	},
	spear_heavy = { -- Piercing thrust (heavy)
		id = "spear_heavy", name = "Piercing thrust", schema = 1, anim = { id = "rbxassetid://2005005", speed = 1 },
		startup = 0.52, recovery = { hit = 0.45, block = 0.55, whiff = 0.65 }, cooldown = 2.5, cost = { stamina = 0 }, maxRange = 13.5,
		tags = { "Melee", "Parryable", "Feintable" },
		hits = {
			{ marker = "Hit", at = 0.52, shape = box(3, 4, 10, 6), damage = 12, posture = 30, hitstun = 0.8, blockstun = 0.25,
				knockback = { strength = 12, up = 0 }, hooks = { vfx = "spear_heavy_hit", sfx = "spear_heavy_hit" } },
		},
		cancels = {},
		windows = { feint = { from = 0, to = 0.27 } },
		tier = 2,
	},
	spear_crit = { -- Twin Fang (critical)
		id = "spear_crit", name = "Twin Fang", schema = 1, anim = { id = "rbxassetid://2005006", speed = 1 },
		startup = 0.55, recovery = { hit = 0.55, block = 0.7, whiff = 0.75 }, cooldown = 8, cost = { stamina = 0 }, maxRange = 13.5,
		tags = { "Melee", "Parryable", "HitsAirborne" },
		hits = {
			{ marker = "Hit1", at = 0.55, shape = box(3, 4, 9, 6.5), damage = 6, posture = 15, hitstun = 0.45, blockstun = 0.25,
				knockback = { strength = 0, up = 0 }, hooks = { vfx = "spear_crit_hit1", sfx = "spear_crit_hit1" } },
			{ marker = "Hit2", at = 0.75, shape = box(6, 6, 7, 7.5), damage = 8, posture = 20, hitstun = 0.9, blockstun = 0.3,
				knockback = { strength = 8, up = 40 }, hooks = { vfx = "spear_crit_hit2", sfx = "spear_crit_hit2" } },
		},
		cancels = {},
		windows = {},
		tier = 3,
	},
	spear_run = { -- Charging lunge (running)
		id = "spear_run", name = "Charging lunge", schema = 1, anim = { id = "rbxassetid://2005007", speed = 1 },
		startup = 0.32, recovery = { hit = 0.45, block = 0.55, whiff = 0.65 }, cooldown = 1, cost = { stamina = 0 }, maxRange = 19,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.32, shape = box(3, 4, 9, 6.5), damage = 7, posture = 20, hitstun = 0.65, blockstun = 0.3,
				knockback = { strength = 8, up = 0 }, hooks = { vfx = "spear_run_hit", sfx = "spear_run_hit" } },
		},
		cancels = {},
		windows = {},
	},
	spear_air = { -- Skewer drop (aerial)
		id = "spear_air", name = "Skewer drop", schema = 1, anim = { id = "rbxassetid://2005008", speed = 1 },
		startup = 0.27, recovery = { hit = 0.4, block = 0.5, whiff = 0.6 }, cooldown = 0.8, cost = { stamina = 0 }, maxRange = 13,
		tags = { "Melee", "Parryable", "HitsAirborne" },
		hits = {
			{ marker = "Hit", at = 0.27, shape = box(3, 5, 9, 6, -1.5), damage = 5, posture = 12, hitstun = 0.55, blockstun = 0.25,
				knockback = { strength = 6, up = -12 }, hooks = { vfx = "spear_air_hit", sfx = "spear_air_hit" } },
		},
		cancels = {},
		windows = {},
	},
}

local chains = {
	spear_m1 = { id = "spear_m1", steps = { "spear_m1_1", "spear_m1_2", "spear_m1_3", "spear_m1_4" },
		minGap = { 0.45, 0.45, 0.5 }, resetAfter = 1.3, finisherCooldown = 1 },
}

-- sidecar: reach tier, extended hurtbox (v2 `hurtExtend`), movement (v2 `movement`), height (v2 `height`),
-- pull, art job, and presentation pointers (Forge template names / SFX recipe names / Styl clip key = move id)
local extras = {
	spear_m1_1 = { role = "m1", hurtExtend = { size = { x = 1.5, y = 2, z = 8 }, offset = { x = 0, y = 0, z = -5.5 }, from = "Startup", delay = 0.067 } },
	spear_m1_2 = { role = "m1", hurtExtend = { size = { x = 1.5, y = 2, z = 8 }, offset = { x = 0, y = 0, z = -5.5 }, from = "Startup", delay = 0.067 } },
	spear_m1_3 = { role = "m1", hurtExtend = { size = { x = 1.5, y = 2, z = 8 }, offset = { x = 0, y = 0, z = -5.5 }, from = "Startup" } },
	spear_m1_4 = { role = "fin", hurtExtend = { size = { x = 1.5, y = 2, z = 8 }, offset = { x = 0, y = 0, z = -5.5 }, from = "Startup" } },
	spear_heavy = { role = "heavy", hurtExtend = { size = { x = 1.5, y = 2, z = 8 }, offset = { x = 0, y = 0, z = -5.5 }, from = "Startup", delay = 0.067 } },
	spear_crit = { role = "crit", hurtExtend = { size = { x = 1.5, y = 2, z = 8 }, offset = { x = 0, y = 0, z = -5.5 }, from = "Startup", delay = 0.067 }, job = "Launcher" },
	spear_run = { role = "run", hurtExtend = { size = { x = 1.5, y = 2, z = 8 }, offset = { x = 0, y = 0, z = -5.5 }, from = "Startup", delay = 0.067 }, movement = { kind = "Lunge", speed = 24, window = { from = 0.05, to = 0.32 }, sweep = true } },
	spear_air = { role = "air" },
}

local guard = { reachTier = 3, farEdge = { 10.5, 11.5 }, chipOnBlock = 0.05 } -- chip: share of damage that goes through block

return { class = "spear", moves = moves, chains = chains, extras = extras, guard = guard }
```

## Scythes

Source: [[Scythe Move Sets]] (sweep → pull-cut → chop → spin with radius 8, hook-and-drag art 28–30 f, running 14 f / 24 f recovery with 0.15 s blockstun, aerial 12 f / 20 f; revised 2026-11-05), scythe rows of [[Combat Balancing Numbers]], [[Spears Polearms and Scythes]]. Gap fills: second spin hit timing, heavy, 15 % chip as the Elden Ring anti-block idea.

**Frame data** (seconds; hit frame = first 60 fps frame at or after `startup`; recovery runs from the last hit; on block = blockstun − block recovery (the framework value, listed as the last active frame) / the same minus the active time (classic first-active-frame figure)):

| Move | id | Hit (s / f) | Active | Recovery hit / block / whiff | Hitstun (after ×0.93 decay, 1 starter) | Blockstun | On block last / first | Dmg | Posture | KB (up) | CD | Tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Outward sweep | `scythe_m1_1` | 0.23 / 14 | 0.067 | 0.3 / 0.3 / 0.4 | 0.66 (0.614) | 0.24 | link (see chain) | 2.5 | 12 | 3 (0) | — | Melee, Parryable |
| Return pull-cut | `scythe_m1_2` | 0.23 / 14 | 0.067 | 0.3 / 0.3 / 0.4 | 0.71 (0.614) | 0.24 | link (see chain) | 2.5 | 12 | 0 (0) | — | Melee, Parryable |
| Overhead chop | `scythe_m1_3` | 0.23 / 14 | 0.067 | 0.3 / 0.3 / 0.4 | 0.95 (0.764) | 0.24 | link (see chain) | 2.5 | 12 | 3 (0) | — | Melee, Parryable |
| Spin (finisher) | `scythe_m1_4` | 0.33 / 20 + 0.43 / 26 | 0.117 | 0.45 / 0.55 / 0.65 | 0.4 (0.299) + 0.7 (0.487) | 0.24 + 0.3 | −0.25 / −0.367 (exempt: pushback) | 1.5 + 2.5 | 8 + 10 | 0 (0) + 22 (0) | — | Melee, Parryable |
| Reaping arc (heavy) | `scythe_heavy` | 0.55 / 33 | 0.1 | 0.5 / 0.6 / 0.7 | 0.8 | 0.3 | **−0.3** / −0.4 | 12 | 32 | 12 (0) | 2.5 | Melee, Parryable, Feintable |
| Harvest Hook (critical) | `scythe_crit` | 0.47 / 29 | 0.083 | 0.55 / 0.7 / 0.7 | 0.8 | 0.3 | **−0.4** / −0.483 | 9 | 18 | 0 (0) | 7 | Melee, Parryable |
| Low reap (running) | `scythe_run` | 0.23 / 14 | 0.067 | 0.35 / 0.4 / 0.5 | 0.6 | 0.15 | **−0.25** / −0.317 | 6 | 15 | 4 (0) | 1 | Melee, Parryable |
| Crescent drop (aerial) | `scythe_air` | 0.2 / 12 | 0.067 | 0.3 / 0.35 / 0.45 | 0.5 | 0.1 | **−0.25** / −0.317 | 5 | 12 | 6 (−10) | 0.8 | Melee, Parryable, HitsAirborne |

**M1 chain `scythe_m1`** (minGap 0.5 / 0.5 / 0.55 s = 30 / 30 / 33 f; reset 1.3 s; finisher cooldown 1.2 s). Gap on block = minGap + next hit − (hit + blockstun); true combo needs hitstun × 0.93^(hits already in the combo, one starter counted) ≥ minGap − hit + next hit + 0.10:

| Link | Gap on block | Verdict vs 0.18 s (0.183 s) M1 | Hitstun needed | Hitstun after decay (1 starter) | Margin |
|---|---|---|---|---|---|
| 1→2 | 0.26 | Gap by 0.08 | 0.6 | 0.614 | +0.014 |
| 2→3 | 0.26 | Gap by 0.08 | 0.6 | 0.614 | +0.014 |
| 3→4 | 0.41 | Gap by 0.23 | 0.75 | 0.764 | +0.014 |

**String damage** (revised 2026-11-05): 2.5 / 2.5 / 2.5 / 1.5 + 2.5 = 11.5 raw, **9.88 % HP after ×0.92 scaling** (5 hits), target 8–12 % ([[Combat Balancing Numbers]]); first press to last hit 1.98 s, so 5.0 % HP per second of string.

**Reach, hurtbox and presentation** (tier 2, far edge 7.5–8.5 studs; extension = query-only box from 1.5 studs ahead, far edge 1.5 studs short of the hitbox; hook ids are `<move id>_hit`, or `_hit1` / `_hit2`, and the clip key is the move id ([[Combat Asset Naming and Folder Structure]])):

| id | Hitbox W×H×D, centre → far edge | Extended hurtbox | Extra | VFX (Forge template) | SFX | Styl clip |
|---|---|---|---|---|---|---|
| `scythe_m1_1` | 8×4×7, 4.5 ahead → **8** | 4×3×5, 4 ahead → 6.5 (Active → end of recovery) | — | `Slash_Light_B` (long hooked crescent) | [[SFX Recipe - Blade Hit]] + long whoosh | Flat arc at torso height, hit f14, `CanChain` 30 ([[Scythe Move Sets]]) |
| `scythe_m1_2` | 7×4×6, 5 ahead → **8** | 4×3×5, 4 ahead → 6.5 (Active → end of recovery) | Pull 1 studs | `Slash_Light_A` (crescent) | [[SFX Recipe - Blade Hit]] + long whoosh | Blade points back before the pull; hit f14, `CanChain` 30 |
| `scythe_m1_3` | 3×6×8, 4 ahead → **8** | none | — | `Slash_Light_B` | [[SFX Recipe - Blade Hit]] | Narrow, beats side-steppers; hit f14, `CanChain` 33 |
| `scythe_m1_4` | sphere r 8 (360°) → **8** ; sphere r 8 (360°) → **8** | 4×3×5, 4 ahead → 6.5 (Active → end of recovery) | — | `Slash_Light_A` ×2 (ring) | [[SFX Recipe - Blade Hit]] ×2 + heavy whoosh | Two passes, hits f20 / f26; hold the trailing end pose 4–6 f ([[Scythe Move Sets]]) |
| `scythe_heavy` | 8×5×7, 4.5 ahead → **8** | 4×3×5, 4 ahead → 6.5 (Startup → end of recovery) | Feint 0–0.3 s | `Slash_Light_B` + long crescent card | [[SFX Recipe - Blade Hit]] + heavy whoosh | Adapt [[Styl Recipe - Heavy]] (wide load behind, hit f33) |
| `scythe_crit` | 2×4×9, 4 ahead → **8.5** | 4×3×5.5, 4.25 ahead → 7 (Startup → end of recovery) | Job: Hook and drag 2.5 studs + 180° turn (our reverse ring-out); Pull 2.5 studs | long hooked crescent ([[Slash and Arc VFX]]) | [[SFX Recipe - Blade Hit]] + heavy whoosh | No recipe: hooked pose held 3–4 f at full reach as the tell, hit f29 ([[Scythe Move Sets]]) |
| `scythe_run` | 8×2.5×7, 4.5 ahead, 1.5 low → **8** | 4×3×5, 4 ahead → 6.5 (Active → end of recovery) | Lunge 20 studs/s, 0–0.23 s; Height Low (jump beats it) | `Slash_Light_B` (low) | [[SFX Recipe - Blade Hit]] + long whoosh | Adapt [[Styl Recipe - Sweep]] (low read, hit f14) |
| `scythe_air` | 7×6×6, 5 ahead, 2 low → **8** | none | — | `Slash_Light_A` (downward crescent) | [[SFX Recipe - Blade Hit]] | No recipe: downward crescent, hit f12 ([[Scythe Move Sets]]) |

**Block and parry properties:** chip **15 %** of damage on block · posture on block: M1 12, spin 8 + 10, heavy 32, crit 18 · Anti-block: 15 % chip (Elden Ring Reaper anti-block, as chip); dead zone inside 2 studs deals ×0.5 · Control, not damage: flat sweeps vs side-steps, pulls, spin; mid tier, wide. Block spark `Block_Spark` / `Block_Spark_Chip` with [[SFX Recipe - Block Thud and Chip]]; parry `Parry_Spark` / `Parry_Perfect` with [[SFX Recipe - Parry Ring]] / [[SFX Recipe - Perfect Parry]]; guard break `Guard_Break` with [[SFX Recipe - Guard Break]]; block and parry clips from [[Styl Recipe - Block and Parry]]. Trail: Trail on the blade head only, Lifetime 0.15–0.25 s, element colour with a darker body. Hit-stop 2–4 f (spin 4–6 f).

```lua
-- ReplicatedStorage/Combat/MoveData/Weapons/Scythes.luau  (pure data; validated under Lune, see Validation)
-- weapon-data: scythe
-- moves are schema-1 MoveDef rows; extras is a sidecar using Move Data Schema v2 Proposal field shapes.
local function box(w: number, h: number, d: number, ahead: number, y: number?)
	return { kind = "Box", size = { x = w, y = h, z = d }, offset = { x = 0, y = y or 0, z = -ahead } }
end
local function sphere(r: number)
	return { kind = "Sphere", radius = r, offset = { x = 0, y = 0, z = 0 } }
end

local moves = {
	scythe_m1_1 = { -- Outward sweep
		id = "scythe_m1_1", name = "Outward sweep", schema = 1, anim = { id = "rbxassetid://2006001", speed = 1 },
		startup = 0.23, recovery = { hit = 0.3, block = 0.3, whiff = 0.4 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.23, shape = box(8, 4, 7, 4.5), damage = 2.5, posture = 12, hitstun = 0.66, blockstun = 0.24,
				knockback = { strength = 3, up = 0 }, hooks = { vfx = "scythe_m1_1_hit", sfx = "scythe_m1_1_hit" } },
		},
		cancels = {},
		windows = {},
	},
	scythe_m1_2 = { -- Return pull-cut
		id = "scythe_m1_2", name = "Return pull-cut", schema = 1, anim = { id = "rbxassetid://2006002", speed = 1 },
		startup = 0.23, recovery = { hit = 0.3, block = 0.3, whiff = 0.4 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.23, shape = box(7, 4, 6, 5), damage = 2.5, posture = 12, hitstun = 0.71, blockstun = 0.24,
				knockback = { strength = 0, up = 0 }, hooks = { vfx = "scythe_m1_2_hit", sfx = "scythe_m1_2_hit" } },
		},
		cancels = {},
		windows = {},
	},
	scythe_m1_3 = { -- Overhead chop
		id = "scythe_m1_3", name = "Overhead chop", schema = 1, anim = { id = "rbxassetid://2006003", speed = 1 },
		startup = 0.23, recovery = { hit = 0.3, block = 0.3, whiff = 0.4 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.23, shape = box(3, 6, 8, 4), damage = 2.5, posture = 12, hitstun = 0.95, blockstun = 0.24,
				knockback = { strength = 3, up = 0 }, hooks = { vfx = "scythe_m1_3_hit", sfx = "scythe_m1_3_hit" } },
		},
		cancels = {},
		windows = {},
	},
	scythe_m1_4 = { -- Spin (finisher)
		id = "scythe_m1_4", name = "Spin", schema = 1, anim = { id = "rbxassetid://2006004", speed = 1 },
		startup = 0.33, recovery = { hit = 0.45, block = 0.55, whiff = 0.65 }, cooldown = 0, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit1", at = 0.33, shape = sphere(8), damage = 1.5, posture = 8, hitstun = 0.4, blockstun = 0.24,
				knockback = { strength = 0, up = 0 }, hooks = { vfx = "scythe_m1_4_hit1", sfx = "scythe_m1_4_hit1" } },
			{ marker = "Hit2", at = 0.43, shape = sphere(8), damage = 2.5, posture = 10, hitstun = 0.7, blockstun = 0.3,
				knockback = { strength = 22, up = 0 }, hooks = { vfx = "scythe_m1_4_hit2", sfx = "scythe_m1_4_hit2" } },
		},
		cancels = {},
		windows = {},
	},
	scythe_heavy = { -- Reaping arc (heavy)
		id = "scythe_heavy", name = "Reaping arc", schema = 1, anim = { id = "rbxassetid://2006005", speed = 1 },
		startup = 0.55, recovery = { hit = 0.5, block = 0.6, whiff = 0.7 }, cooldown = 2.5, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable", "Feintable" },
		hits = {
			{ marker = "Hit", at = 0.55, shape = box(8, 5, 7, 4.5), damage = 12, posture = 32, hitstun = 0.8, blockstun = 0.3,
				knockback = { strength = 12, up = 0 }, hooks = { vfx = "scythe_heavy_hit", sfx = "scythe_heavy_hit" } },
		},
		cancels = {},
		windows = { feint = { from = 0, to = 0.3 } },
		tier = 2,
	},
	scythe_crit = { -- Harvest Hook (critical)
		id = "scythe_crit", name = "Harvest Hook", schema = 1, anim = { id = "rbxassetid://2006006", speed = 1 },
		startup = 0.47, recovery = { hit = 0.55, block = 0.7, whiff = 0.7 }, cooldown = 7, cost = { stamina = 0 }, maxRange = 11,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.47, shape = box(2, 4, 9, 4), damage = 9, posture = 18, hitstun = 0.8, blockstun = 0.3,
				knockback = { strength = 0, up = 0 }, hooks = { vfx = "scythe_crit_hit", sfx = "scythe_crit_hit" } },
		},
		cancels = {},
		windows = {},
		tier = 3,
	},
	scythe_run = { -- Low reap (running)
		id = "scythe_run", name = "Low reap", schema = 1, anim = { id = "rbxassetid://2006007", speed = 1 },
		startup = 0.23, recovery = { hit = 0.35, block = 0.4, whiff = 0.5 }, cooldown = 1, cost = { stamina = 0 }, maxRange = 15,
		tags = { "Melee", "Parryable" },
		hits = {
			{ marker = "Hit", at = 0.23, shape = box(8, 2.5, 7, 4.5, -1.5), damage = 6, posture = 15, hitstun = 0.6, blockstun = 0.15,
				knockback = { strength = 4, up = 0 }, hooks = { vfx = "scythe_run_hit", sfx = "scythe_run_hit" } },
		},
		cancels = {},
		windows = {},
	},
	scythe_air = { -- Crescent drop (aerial)
		id = "scythe_air", name = "Crescent drop", schema = 1, anim = { id = "rbxassetid://2006008", speed = 1 },
		startup = 0.2, recovery = { hit = 0.3, block = 0.35, whiff = 0.45 }, cooldown = 0.8, cost = { stamina = 0 }, maxRange = 10.5,
		tags = { "Melee", "Parryable", "HitsAirborne" },
		hits = {
			{ marker = "Hit", at = 0.2, shape = box(7, 6, 6, 5, -2), damage = 5, posture = 12, hitstun = 0.5, blockstun = 0.1,
				knockback = { strength = 6, up = -10 }, hooks = { vfx = "scythe_air_hit", sfx = "scythe_air_hit" } },
		},
		cancels = {},
		windows = {},
	},
}

local chains = {
	scythe_m1 = { id = "scythe_m1", steps = { "scythe_m1_1", "scythe_m1_2", "scythe_m1_3", "scythe_m1_4" },
		minGap = { 0.5, 0.5, 0.55 }, resetAfter = 1.3, finisherCooldown = 1.2 },
}

-- sidecar: reach tier, extended hurtbox (v2 `hurtExtend`), movement (v2 `movement`), height (v2 `height`),
-- pull, art job, and presentation pointers (Forge template names / SFX recipe names / Styl clip key = move id)
local extras = {
	scythe_m1_1 = { role = "m1", hurtExtend = { size = { x = 4, y = 3, z = 5 }, offset = { x = 0, y = 0, z = -4 }, from = "Active" } },
	scythe_m1_2 = { role = "m1", hurtExtend = { size = { x = 4, y = 3, z = 5 }, offset = { x = 0, y = 0, z = -4 }, from = "Active" }, pullStuds = 1 },
	scythe_m1_3 = { role = "m1" },
	scythe_m1_4 = { role = "fin", hurtExtend = { size = { x = 4, y = 3, z = 5 }, offset = { x = 0, y = 0, z = -4 }, from = "Active" } },
	scythe_heavy = { role = "heavy", hurtExtend = { size = { x = 4, y = 3, z = 5 }, offset = { x = 0, y = 0, z = -4 }, from = "Startup" } },
	scythe_crit = { role = "crit", hurtExtend = { size = { x = 4, y = 3, z = 5.5 }, offset = { x = 0, y = 0, z = -4.25 }, from = "Startup" }, pullStuds = 2.5, job = "Hook and drag 2.5 studs + 180° turn" },
	scythe_run = { role = "run", hurtExtend = { size = { x = 4, y = 3, z = 5 }, offset = { x = 0, y = 0, z = -4 }, from = "Active" }, movement = { kind = "Lunge", speed = 20, window = { from = 0, to = 0.23 }, sweep = true }, height = "Low" },
	scythe_air = { role = "air" },
}

local guard = { reachTier = 2, farEdge = { 7.5, 8.5 }, chipOnBlock = 0.15 } -- chip: share of damage that goes through block

return { class = "scythe", moves = moves, chains = chains, extras = extras, guard = guard }
```


## Validation

**Run:** 2026-11-05, Lune 0.10.5, Windows. Spec: `weapons.spec.luau` (not included). It reads **this note**, extracts every block tagged `-- weapon-data: <class>`, loads it, and requires the framework modules from `05 Combat Systems/_framework/` by relative path (the 2026-11-05 version, which applies hitstun decay and checks chains after one starter hit).

| Check | Source of the rule | Result |
|---|---|---|
| `MoveRegistry.validate` (schema, tags, ranges, startup = first hit, 0.18 s floor, tier ≥ 2 punish on the last hit, feint lockout, armor window, chain true-combo with hitstun decayed after **one starter hit**, jitter band) and strict `MoveRegistry.build` | framework, [[Validating Move Data at Startup]] | 0 errors |
| Hit frame ≥ 11 f for every hit (ceil(at × 60)) | [[Weapon Classes Overview]] | pass (lowest: 11 f on fist and dagger links) |
| Link true combo **after ×0.93 decay** + 0.10 s, with one starter hit and as a raw string | [[M1 Combo System]], [[Combo Scaling Resets and Air Combos]], [[Stun Hitstun and Knockback]] | pass; tightest margins after a starter: greatsword 3→4 +0.011, fist 3→4 +0.011, greatsword 2→3 +0.011, spear 3→4 +0.012, dagger 3→4 +0.012 (every link has ≥ +0.01 s headroom) |
| Blocked gap outside ±0.06 s of **0.18 and 0.183 s** | [[Frame Advantage and Pressure in Roblox Combat]] | pass; nearest: dagger 4→5 (0.25 s, 0.067 from 0.183) |
| Every non-M1 move ≤ −0.23 (and ≤ −0.233) on the last active frame | [[Combat Balancing Numbers]] | pass (running, aerial and finisher-exempt rules included) |
| Hitbox far edge inside the class tier; hurtbox extension 1–2 studs short | [[Hitboxes vs Hurtboxes and Reach]] | pass |
| Heavies 0.45–0.60 s, feint window closes 0.25 s before the hit (`Timeline.canFeint` close time) | [[Choosing Parry and Feint Values for Roblox]] | pass |
| Arts: startup band, telegraph ≥ 24 f, cooldown ≥ 5 s, not feintable, a named job, tier 3 | [[Weapon Arts and Criticals]] | pass |
| Hook ids `<move id>_<beat>`, whiff recovery ≥ hit recovery | [[Combat Asset Naming and Folder Structure]], [[M1 Combo System]] | pass |
| M1 string damage after ×0.92 scaling (floor 0.40) inside the class target: 8–12 %, greatsword 11–14 % | [[Combat Balancing Numbers]] | pass (9.24–11.41 %; greatsword 13.58 %) |
| Optional `hurtExtend.delay` (v2) is ≥ 0 and inside startup | [[Move Data Schema v2 Proposal]], [[Hitboxes vs Hurtboxes and Reach]] | pass (spear thrusts 0.067 s) |
| `Timeline.plan` for all 49 moves; `M1Chain.tryStep` walk at exact `minGap` through every chain | framework | pass |

Total **698 checks passed, 0 failed** (re-run 2026-11-05 after the damage budget; before it, 666 / 0 after the decay fix and 647 / 0 without the starter checks). Sensitivity checks: the same spec on the previous version of this note fails 5 checks (the dagger, sword, greatsword, spear and scythe strings at 14.2–27.2 %); on the version before the decay fix it failed 13 (11 links that drop after a starter, plus strict `build`). The framework's own `tests/framework.spec.luau` passes 34 / 34 and the kits spec 27 / 27 after the sample's hook rename. Not checked: anything in Studio (markers, clip lengths, hitbox queries, VFX/SFX assets).

## Conflicts found (status 2026-11-05)

All resolved on 2026-11-05 (17 is logged as a gap rather than fixed); each item names the source note that changed.

1. **Resolved 2026-11-05.** Greatsword link 3 hitstun failed the decay rule: the sources gave 0.98 s, but 0.98 × 0.93² = 0.848 < 0.85 needed (0.65 − 0.30 + 0.40 + 0.10). With one starter counted every class needed more, so all chains were re-tuned (greatsword 0.82 / 0.88 / **1.07**, 1.07 × 0.93³ = 0.861) and [[Combat Balancing Numbers]], [[M1 Combo System]] and [[Greatswords and Heavy Weapons]] now carry the same values.
2. **Resolved 2026-11-05.** Framework sample `fist_m1_4` had blockstun 0.20 (on block −0.25); [[Combat Balancing Numbers]] gives the finisher 0.30 (−0.15 last / −0.23 first). The sample now uses 0.30.
3. **Resolved 2026-11-05.** Framework sample `fist_heavy` had startup 0.50, hitstun 0.70 and a 7 × 6 × 8 box 4 ahead (far edge 8.0, the mid tier) vs [[Styl Recipe - Heavy]] (hit f33 = 0.55 s), the heavy row's 0.8 s hitstun and the fists' close tier. The sample now uses 0.55 / 0.80 / a 5 × 6 × 5 box 3 ahead (far edge 5.5), feint window 0–0.30.
4. **Resolved 2026-11-05.** The [[Styl Recipe Book]] "Move data used" table had uppercut blockstun 0.25 and dash strike 0.30 (−0.30 / −0.20). It now carries the revised rows from [[Combat Balancing Numbers]]: uppercut 0.10 (−0.33 / −0.25), dash strike 0.25 (−0.35 / −0.25), and fist link hitstun 0.45 / 0.48 / 0.71.
5. **Resolved 2026-11-05.** The framework applied no hitstun decay. Now `Tuning.HITSTUN_DECAY = 0.93` (floor 0.50), `Resolve` multiplies hitstun by `0.93^(hits already in the combo)`, and `MoveRegistry.validate` checks chains with decayed hitstun after `starterHits` (default 1). `COMBO_RESET` is 1.2 s and `MIN_HIT_FRAME` is 11 f (0.1833 s, checked on the hit frame, so 0.18 s still lands on f11). See [[Starter Combat Framework]].
6. **Resolved 2026-11-05.** Chip had three ranges ([[Block Parry and Posture]] 0–10 %, [[Combat Balancing Numbers]] 0–25 %, [[Move Sheet Template]] 0 %). One range now: **0–15 % of the hit's damage, per class** (fists 0, sword and spear 5, dagger and greatsword 10, scythe 15), never on parries or guard breaks, stored in the class-level `guard.chipOnBlock` used here (schema 1 and v2 have no per-move chip field). The Move Sheet's 0 % is the fists' value.
7. **Resolved 2026-11-05.** [[Scythe Move Sets]] spin radius 7 → **8** (7 put the far edge below the mid tier).
8. **Resolved 2026-11-05.** [[Scythe Move Sets]] art startup 22–28 → **28–30 f** (the ≥ 24 f telegraph floor; data 0.47 s = f29). [[Weapon Arts and Criticals]] now lists the scythe in the fast-crit column (0.40–0.50 s) and has a **pull / reposition** job.
9. **Resolved 2026-11-05.** The scythe running attack keeps 14 f with 24 f (0.40 s) block recovery and 0.15 s blockstun (−0.25 on block); [[Scythe Move Sets]] says so and the running row in [[Combat Balancing Numbers]] allows class timings that keep the ≤ −0.23 rule.
10. **Resolved 2026-11-05.** [[Uppercut Slam and Aerial Animations on R6]] air M1, air finisher and air slam startups now start at **11 f** (were 10, 8 and 10 f). Aerials here hit at 12–18 f.
11. **Resolved 2026-11-05.** The startup column in [[Weapon Classes Overview]] now lists links and the finisher hit frame (fists 18, daggers 12, swords 18, spears 17, scythe spin 20 / 26, greatswords 24).
12. **Resolved 2026-11-05.** Dagger reach is the close tier, **4.5–5.5** (links 5.0, finisher 5.5), in [[Weapon Classes Overview]] and the [[Daggers and Dual-wield]] TL;DR and hitbox section.
13. **Resolved 2026-11-05.** M1 string damage budget for every class ([[Combat Balancing Numbers]], per-class table): after ×0.92 scaling fists 10.45 %, dagger 9.24 %, sword 10.84 %, spear 11.41 %, scythe 9.88 %, all inside 8–12 %; greatsword 13.58 % inside its own **11–14 %** band (string 2.35 s vs 1.24 s for fists, every blocked link a gap, −15 % aerials; still the second-lowest HP per second of string). OTK and TTK targets in [[Power Budget and Kit Balancing]] are unchanged (the 25–35 % route cap covers the string). Class notes updated: [[M1 Combo System]], [[Weapon Classes Overview]], [[Daggers and Dual-wield]], [[Greatswords and Heavy Weapons]], [[Spears Polearms and Scythes]].
14. **Resolved 2026-11-05.** The framework sample's SFX hooks were a bank name (`sfx = "fist_light_hit"`). The sample now uses `fist_m1_<n>_hit` and [[Combat Asset Naming and Folder Structure]] spells out the SFX hook id row and the hook → bank map (`fist_m1_1_hit` … `fist_m1_3_hit` → `fist_hit_light`).
15. **Resolved 2026-11-05.** Greatsword M1 posture 18 is kept: [[Block Parry and Posture]] now gives blocked M1s +8–15 for light and medium classes and up to +18 for heavy classes (a blocked greatsword string, 79, still needs a heavy or crit to break a full bar), as [[Greatswords and Heavy Weapons]] asks ("highest posture").
16. **Resolved 2026-11-05.** [[Move Data Schema v2 Proposal]] gives `hurtExtend` an optional `delay` (s after `from`); the spear's "startup frame 4" in [[Hitboxes vs Hurtboxes and Reach]] is `from = "Startup", delay = 0.067`, used on the spear thrust rows here.
17. **Logged as a gap 2026-11-05; resolved 2026-11-05.** No pierce effect recipe: [[Weapon Trails and Impact VFX by Class]] defines a pierce impact family (spear, rapier). [[Forge Recipe - Pierce Thrust]] (`Pierce_Thrust`, heavy delta `Pierce_Heavy`) and [[SFX Recipe - Pierce Thrust]] now exist, and the spear thrust rows (`spear_m1_1`, `spear_m1_2`, `spear_heavy`, the `spear_crit` thrust, `spear_run`, `spear_air`) name them instead of the borrowed `Slash_Light_A` and blade hit.

## Common mistakes
- Checking links with the base hitstun, or decaying from M1 1 and forgetting the starter. Decay counts every landed hit: after one starter the hit before the finisher keeps only 80.4 % (×0.93³), which is where chains break (conflict 1).
- Letting a finisher's knockback hide a link that sits in the jitter band. Check every link at 0.18 **and** 0.183 s.
- Copying the "on block" value from the first active frame. A meaty hit gains the whole active time; the punish rule uses the last one.
- Making the extended hurtbox as long as the hitbox. Then a well-spaced spear thrust trades instead of winning.
- Feintable arts, or arts that start like M1s. Arts are the readable big move.
- Giving the fast class the long box: daggers stay at 5.0, fists at 5.5.
- Hand-editing the Luau and the tables separately. Regenerate both from one source, as here, or the tables drift.
- Spinning hitboxes that hit behind without a telegraph. Only the scythe spin uses a sphere, and only as a finisher.
- Tuning per-hit damage without summing the string after scaling. A slower class needs more per hit, but check the scaled total against its band (8–12 %, greatsword 11–14 %) and its HP per second of string.

## Checklist
- [x] Fist damage budget decided: 2.5 / 2.5 / 3 / 4 (conflict 13, 2026-11-05).
- [x] Damage budget for every class (conflict 13) and one chip range, 0–15 % per class (conflict 6), decided 2026-11-05.
- [x] Greatsword link 3 hitstun fixed in the source notes (1.07, with every chain re-tuned for decay after a starter, 2026-11-05).
- [x] The framework applies hitstun decay in `Resolve` and in `MoveRegistry`'s chain check (2026-11-05).
- [ ] Replace placeholder animation ids; markers on ceil(`at` × 60), within ±1 frame of `at` ([[Server-side Animation Markers and Clip Timing]], [[Markers for Hitboxes and VFX]]).
- [x] Recipes written for the sword, greatsword, spear and dagger links, finishers, heavies and crits ([[Styl Weapon Recipe Book]], 2026-11-05).
- [ ] Animate the clips, then write recipes for the rows whose Styl column still says "No recipe" or "Adapt …" (running attacks, aerials, scythe, fist finisher, crit and air).
- [ ] Build `Pierce_Thrust` / `Pierce_Heavy` and the pierce SFX in Studio ([[Forge Recipe - Pierce Thrust]], [[SFX Recipe - Pierce Thrust]]); the spear thrust rows already point at them (conflict 17).
- [ ] Re-run `weapons.spec.luau` after any change; run the class chains in the 50 / 150 / 250 ms latency matrix.
- [ ] Wire `extras.hurtExtend`, `movement` and `height` when schema 2 is decided.

## Sources
- Vault: [[Combat Balancing Numbers]], [[M1 Combo System]], [[Move Data Schema]], [[Move Data Schema v2 Proposal]], [[Weapon Arts and Criticals]], [[Weapon Classes Overview]], [[Fists and Martial Arts]], [[Daggers and Dual-wield]], [[Swords and Katanas]], [[Greatswords and Heavy Weapons]], [[Spears Polearms and Scythes]], [[Scythe Move Sets]], [[Hitboxes vs Hurtboxes and Reach]], [[Block Parry and Posture]], [[Combo Scaling Resets and Air Combos]], [[Heavy and Critical Attacks]], [[Uppercut Slam and Aerial Animations on R6]], [[Weapon Trails and Impact VFX by Class]], [[Styl Recipe Book]], [[Forge Recipe Book]], [[SFX Recipe Book]], [[Starter Combat Framework]].
- External references come through those notes (Deepwoken, Type Soul, Elden Ring, Soulcalibur VI wikis; SpidersDW). Nothing new was fetched for this note.
- Framework: `05 Combat Systems/_framework/` (`MoveRegistry`, `Timeline`, `M1Chain`, `Tuning`), the 2026-11-05 version with hitstun decay.

Related: [[Combat Systems MOC]] · [[Weapon Classes Overview]] · [[Move Sheet Template]] · [[Spreadsheet to Luau Move Data Pipeline]] · [[Spacing Footsies and Whiff Punishing]] · [[Frame Advantage and Pressure in Roblox Combat]]
