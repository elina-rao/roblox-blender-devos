---
tags: [combat, kit-design, grappler, grab, armor, move-data, frame-data, power-budget, combo-routes, matchups, vfx-hooks, sfx-hooks, styl-animator, qa, showcase]
source_confidence: rule-of-thumb (a designed kit built on the vault's 2026-11-05 values and Grab System Architecture; the schema-1 data rows, route maths and budget passed a Lune 0.10.5 spec against the framework's MoveRegistry.validate on 2026-11-05; grab session, ownership and paired clips are untested design; every matchup number is a design hypothesis)
updated: 2026-11-05
---
# Kit - Torva

> [!tldr]
> - **Torva, Clay Colossus** is the **grappler** kit: shared fist M1s, an armored lunge, an untechable command grab that slams into a ground bounce, a fast strike that turns into a paired slam on hit, and an armored shoulder tackle that walks through projectiles. Wet umber clay VFX, heavy earth SFX.
> - **Identity:** close range · wins by making opponents respect his armored strikes (so they block or parry), then grabbing them (grabs beat both) into a bounce combo, ideally next to a wall · special rule: **Earthbound** (his slams within 6 studs of a SplatWall splat for +4%, once per combo) · weakness: no projectile, no i-frames, the slowest approach, and a 0.95 s whiff on his grab.
> - **Numbers:** full route **26.6% (OTK 3.8)**, **29.5% (OTK 3.4)** at a wall; bread-and-butter 21.6%. Kit power **60.7** (Sable 58.5, +3.8%); every move inside ±15%. All rows pass `MoveRegistry.validate` with 0 errors. Grappler band: route damage +5% vs Sable at a wall (allowed up to +10%), mobility −1.
> - **Grabs follow [[Grab System Architecture]] and [[Grab Escapes Techs and Edge Cases]]:** server-side detection with about 1 stud of extra range, one session with a single `release()`, paired clips started by the server, throw-on-stun immunity (`StunUntil + 0.15`), post-grab immunity 1.5 s. Quarry Hold is a **command grab** (0.46 s, on sight at 150 ms, untechable, 0.95 s whiff). Fault Line is a **strike** whose hit-confirmed branch holds the victim, so throw immunity doesn't block it.
> - **Ultimate:** *Clay Coliseum*, the **domain** shape of [[Ultimate Design - Inkwell Sanctum]]: 0.80 s protected intro, 0-damage push, 25 s zone (radius 24) where Torva deals ×1.15 to targets inside.

Revised 2026-11-05: shared fists now 0.45 / 0.48 / 0.71 hitstun (decay counts every hit and every chain stays a true combo after one starter, [[Stun Hitstun and Knockback]]), and the framework's `fist_m1_*` rows carry the sheet damage 2.5 / 2.5 / 3 / 4, so the spec no longer subtracts 1.5 per hit. Lariat → M1 ×4 now links; routes, damage, budget and OTK unchanged; spec re-run 24/24. Fixes [[Kit Showcase]] inconsistencies 1, 2 and 9 for this kit.

Revised 2026-11-05: armor in startup now priced in [[Power Budget and Kit Balancing]] (Hits ×1 +2, Threshold up to 12 +3): Lariat unchanged; **Rampart** T 3.2 → 4.2, P 11.20 → **12.20** vs B 11.50 (**+6.1%**), kit total 59.7 → **60.7** (+3.8% vs Sable; spread across kits still 8.0%). Quarry Hold's v2 comments now use the proposal's `grab` record (whiff from the end of the attempt) and the widened `scripted` rule. Frame data, routes and damage unchanged ([[Kit Showcase]] #5, #11, #15).

Labels: **[Vault]** · **[Ours]** · **[Ran]** (`kits.spec.luau`, 27/27 passed on 2026-11-05) · **[Hypothesis]**. Part of [[Kit Showcase]]. Template: [[Move Sheet Template]].

## 1. Kit header

| Field | Value |
|---|---|
| Fantasy | A potter-wrestler whose forearms are wrapped in wet clay that hardens into plates when he braces; slams leave clay splashes and cracked floors |
| Archetype | **Grappler** (primary), armored brawler (secondary) |
| Range | Close. Fists 4.5–5.5 studs; grab box far edge 4.5 (+1 server extra); Lariat lunges 10, Rampart 8 |
| Win condition | Armored Lariat and Rampart win trades against pokes, so the opponent blocks or parries; Quarry Hold beats both, slams into a bounce, and the bounce feeds M1s into Fault Line. Near a wall, Earthbound adds a splat |
| Special rule (passive): **Earthbound** | When Quarry Hold's or Fault Line's slam ends within 6 studs of a `SplatWall` surface, the victim is wall-splatted: +4%, the wall-splat feel row, once per combo ([[Walls Ledges and Hazards in Combat]], [[Throw Feel and Wall Impacts]]) |
| Weakness | No projectile, no i-frames, no dash skill: the slowest kit to close distance. Quarry Hold whiffs for 0.95 s. Armor loses to throws, parry, dodge and big hits. Zoners and anyone who keeps 6+ studs away beat him |
| "Do everything" score | burst 2 / range 0 / mobility 0 / safety 1 / control 2 / utility 1 (armor) = **6/12** |
| Kit power total (P) | **60.7** (passive about 3 points) |
| Shared baseline | HP 100 · **shared fists** (Sable's M1 row: 2.5 / 2.5 / 3 / 4, hitstun 0.45 / 0.48 / 0.71) · dash 2 s · parry 0.20 s + grace, parried stun 0.40 s · scaling ×0.92 / 40%, decay ×0.93 |

## 2. Slot layout

| Slot | Move | Role | One line |
|---|---|---|---|
| M1 | Fists, 4 hits (shared) | Pressure | Trap links 0.10, gap 0.26 before the finisher: the gap is where the grab threat lives |
| Skill 1 | **Landslide Lariat** | Starter (armored gap closer) | 0.40 s feintable lunge with Hits armor ×1, −0.35 on block |
| Skill 2 | **Quarry Hold** | Grab (command) | 0.46 s untechable grab; slam at 1.30 into a ground bounce |
| Skill 3 | **Fault Line** | Extender / ender (hit-grab) | 0.20 s palm strike; on hit, a paired slam for 11% |
| Skill 4 | **Rampart** | Defensive (armored approach) | 0.50 s feintable shoulder tackle with Threshold armor 10 |
| Passive | **Earthbound** | — | Slams near walls splat |
| Ultimate | **Clay Coliseum** | The awakening itself | Domain shape ([[Ultimate Showcase]]) |

## 3. M1 string (shared fists)

Torva uses the shared fist row from [[Move Sheet Template]] unchanged: hits 0.18 / 0.18 / 0.18 / 0.30, damage 2.5 / 2.5 / 3 / 4, hitstun 0.45 / 0.48 / 0.71, minGap 0.30 / 0.30 / 0.34, blocked gaps **0.10 / 0.10 / 0.26** (trap, trap, gap). The validated rows are the framework's `fist_m1_1..4`, which since 2026-11-05 carry the same damage and hitstun as the sheet.

## 4. Moves

### Skill 1: Landslide Lariat

| Group | Field | Value |
|---|---|---|
| Identity | Role | **Starter** (armored gap closer) |
| Frame data | Startup | 0.40 (f24): arm swung back, clay plates rise on the forearm |
| | Active | 0.40–0.48 (lunge 10 studs, 0.20–0.40) |
| | Recovery hit / block / whiff | 0.25 / 0.55 / 0.65 |
| | Hitstun / blockstun | 0.75 / 0.20 |
| | Advantage hit / block | **+0.50** / **−0.35** |
| | Cancel windows | **Feint 0–0.15** (hit − 0.25). Cancel into Fault Line on hit 0.50–0.65 |
| | Armor | **Hits ×1**, 0.10–0.40 (absorbs one hit; the second interrupts) ([[Armor Types and Hyperarmor]]) |
| Payload | Damage | 7 |
| | Posture (blocked) | 15 |
| | Knockback | Small push (10) |
| | Cooldown | 11 s on cast |
| | Hitbox | Box 5 × 6 × 5, 3 ahead (far edge 5.5); max range 16 |
| | Tags | Blockable · Parryable · **Feintable** · Armor (Hits ×1, startup) · Melee |
| Counterplay | Tell | Arm cocked back; the reserved **pulsing red rim** from 0.10 (armor shows before the opponent commits); gravel drag under the lead foot |
| | Answer | Parry (armor does nothing against parry); hit him twice; dodge sideways; Fault Line or any grab from the opponent ignores armor |
| | Punish | −0.35 on block; whiff 0.65 |
| Hooks | Clip + markers | `Torva_Lariat`: `Armor` 0.10, `Commit` 0.15, `Lunge` 0.20, `Hit` 0.40, `Recover` 0.65 |
| | VFX | Clay plates forming (mesh pop-in); absorbed hit: rim flash + dull thud ([[Armor Types and Hyperarmor]] readability rules); hit: [[Forge Recipe - Punch Impact Light Variant]] in umber with clay splash |
| | SFX | [[SFX Recipe - Whoosh Light and Heavy]] (heavy) · [[SFX Recipe - Fist Hit Heavy]] · armor absorb: dull thud |
| | Camera / hit-stop | "Skill" row: 60 / 100 ms, trauma 0.25 |
| Balance | P / B / Δ | 12.70 / 12.65 / **+0.4%** (Hits armor +2, mobility 10 studs +1.5) |

### Skill 2: Quarry Hold

| Group | Field | Value |
|---|---|---|
| Identity | Role | **Grab** (command grab, the kit's "throw" that parry can't stop, Top 50 #27) |
| Frame data | Startup | **0.46** (f28): centre dropped, both arms wide. On sight at 150 ms |
| | Confirm | Server box query in front of the **server** root at 0.46: box 4 × 6 × 4, 2.5 ahead (far edge 4.5) **+1 stud server extra**; closest valid victim; refused on victims in hitstun or blockstun + 0.15 s, in grab immunity, seated, or in i-frames |
| | Hold | Attach at 0.46 (weld at the authored offset, victim massless, non-colliding group, `PlatformStand`), lift 0.46–1.10, slam at **1.30** (0.84 s hold: under 1.5 s, so no mash escape) |
| | Recovery | Hit: 0.30 after the slam · **Whiff: 0.95 from 0.46** (1.41 s total; command-grab band 0.8–1.2) |
| | After | Ground bounce (the combo's one bounce; 0.80 s airborne); post-grab immunity 1.5 s |
| | Tech | **None** (command grab). Shown to players by the grab glyph (open-hand shape) |
| Payload | Damage | 12 at the slam |
| | Posture | — (beats block and parry; ignores all armor) |
| | Cooldown | 16 s on cast |
| | Tags | **Grab** · Melee · Untechable · Not parryable · Interruptible (startup) |
| Counterplay | Tell | Wide-arm stance, clay swelling on both hands, the open-hand grab glyph from 0.05, a low gravel scrape |
| | Answer | Jump, roll (i-frames cover throws), backdash, stay outside 4.5 studs, or hit his startup (no armor on this move) |
| | Punish | 0.95 s whiff: a full combo, on reaction at any ping |
| | Condition | Can't grab stunned or blockstunned targets (+0.15 s): no tick throws after a blocked string |
| Hooks | Clip + markers | `Torva_QuarryHold` + `Torva_QuarryHold_Victim` (paired, both started by the server, priority `Action4`): `Grab` 0.46, `Lift` 0.60, `Slam` 1.30, `Recover` 1.60; whiff clip `Torva_QuarryHold_Whiff` |
| | VFX | Grab: clay hand-print splash · Slam: [[Forge Recipe - Ground Crater with Rocks]] (umber, wet clay chunks) + [[Forge Recipe - Shockwave Ring]] |
| | SFX | Grab: cloth grab + grunt · Slam: [[SFX Recipe - Ground Slam and Crater]] (duck before f0, crack + sub at f0) |
| | Camera / hit-stop | "Slam" row: 60 / 100 ms, ground stop 80 ms, trauma 0.4, onlookers 0.3× with falloff; Earthbound splat adds the "Wall splat" row |
| Balance | P / B / Δ | 18.00 / 18.40 / **−2.2%** (R 1.15 beats block, F 4.4, bounce +2) |

### Skill 3: Fault Line

| Group | Field | Value |
|---|---|---|
| Identity | Role | **Extender / ender** (hit-grab) |
| Frame data | Startup | 0.20 (f12): open palm drives down |
| | Active | 0.20–0.25 |
| | Recovery hit / block / whiff | → slam / 0.55 / 0.60 |
| | Hitstun / blockstun | 0.60 / 0.20 |
| | Advantage on block | −0.40 first / **−0.35** last active frame (tier 2) |
| | Branch | On a **server-confirmed hit**, Torva seizes the stunned target (paired clip) and slams at 0.50 into the slam record: ground bounce if the combo's bounce is unused, otherwise a hard knockdown |
| Payload | Damage | 3 (palm) + 11 (slam) = 14 |
| | Posture (blocked) | 12 |
| | Cooldown | 15 s on cast |
| | Hitbox | Box 5 × 6 × 5, 3 ahead |
| | Tags | Palm: Blockable · Parryable · Not feintable · Melee · Tier 2. Slam record: Unblockable (the victim is already held) · Hits airborne |
| Counterplay | Tell | Palm raised high, clay cracking on the palm, earth groan. At 0.20 s it is not reactable: raw use is a gamble |
| | Answer | Block (−0.35, punish); parry on rhythm; it never comes out of neutral safely |
| | Punish | −0.35 on block; 0.60 whiff |
| | Condition | The slam only on a confirmed palm hit. It is a strike-confirm, not a throw, so throw-on-stun immunity doesn't apply and techs don't either |
| Hooks | Clip + markers | `Torva_FaultLine`: `Hit` 0.20, `Recover` 0.80 · `Torva_FaultLine_Slam` (+ victim): `Seize` 0.00, `Slam` 0.50, `Recover` 0.80 |
| | VFX | Palm: crack decal under the target · Slam: crater (smaller than Quarry Hold's) + clay splash |
| | SFX | Palm: [[SFX Recipe - Fist Hit Light]] + earth crack · Slam: Ground Slam and Crater |
| | Camera / hit-stop | Palm: "Skill" row; slam: "Slam" row |
| Balance | P / B / Δ | 17.80 / 17.25 / **+3.2%** (bounce +2, knockdown +1) |

### Skill 4: Rampart

| Group | Field | Value |
|---|---|---|
| Identity | Role | **Defensive** (armored approach, anti-zoning) |
| Frame data | Startup | 0.50 (f30): shoulder lowered; reactable at 150 ms |
| | Active | 0.50–0.58 (tackle 8 studs, 0.20–0.50) |
| | Recovery hit / block / whiff | 0.35 / 0.60 / 0.70 |
| | Hitstun / blockstun | 0.60 / 0.25 |
| | Advantage on block | −0.43 first / **−0.35** last (tier 2) |
| | Cancel windows | **Feint 0–0.25**: Rampart feint → Quarry Hold is his strongest mix-up |
| | Armor | **Threshold 10**, 0.05–0.50, damage ×0.8 while absorbing (startup only; no whole-move armor) |
| Payload | Damage | 8 |
| | Posture (blocked) | 25 |
| | Knockback | Push 25 (spacing; no follow-up) |
| | Cooldown | 10 s on cast |
| | Tags | Blockable · Parryable · **Feintable** · Armor (Threshold 10) · Melee · Tier 2 |
| Counterplay | Tell | Red rim from 0.05; shoulder plates harden; a heavy stomp |
| | Answer | Throw him (grabs ignore armor), parry, dodge, or break 10 damage: Oriel's full Volley (12), Hive Burst (16), Downburst (12) all break it; dagger M1s need five hits |
| | Punish | −0.35 on block; 0.70 whiff |
| Hooks | Clip + markers | `Torva_Rampart`: `Armor` 0.05, `Commit` 0.25, `Hit` 0.50, `Recover` 1.10 |
| | VFX | Plates + rim; break: glass-shatter cue swapped for a clay-crack (the shape cue stays) |
| | SFX | Stomp, [[SFX Recipe - Block Thud and Chip]] (absorbed hits), Fist Hit Heavy on contact |
| | Camera / hit-stop | "Heavy" row |
| Balance | P / B / Δ | 12.20 / 11.50 / **+6.1%** (Threshold armor in startup +3, mobility 8 studs +1.2) |

### Ultimate: Clay Coliseum

| Field | Value |
|---|---|
| Shape | **Domain / buff zone** (the [[Ultimate Design - Inkwell Sanctum]] shape in [[Ultimate Showcase]]): the awakening itself |
| Activation | Full bar; refused in stun, grab, ragdoll or a cinematic |
| Intro | 0.80 s i-frames (invincible, not intangible); 0-damage push at `Seal` (0.80, sphere 8); action-locked to 1.45, **hittable from 0.80**; heal 10% at 0.80 |
| Zone | Radius **24**, anchored at the cast position, 25 s; Torva deals **×1.15** to targets inside while he stands inside (cap 1.5); posture regen −25% for him |
| Fairness | The clay arena (slab pillars, cracked floor) is **visual only**: collision and query geometry never change, so the zone edge is **not** a `SplatWall` and Earthbound doesn't trigger on it |
| Counterplay | Deny the cast, hit the reveal (0.80–1.45), walk out (24 studs at 16 studs/s = 1.5 s), drag the fight out (the zone doesn't follow), out-wait it, or clash with another domain (both collapse). Oriel zones him from outside |
| Tier and flashes | T3 Spotlight on activation, no camera taken; one large flash (dust blackout) through FlashGate with a fog fallback |

## 5. Data rows (schema 1)

> [!note] Validated rows (0 errors under the Lune spec). v2 fields are comments from [[Move Data Schema v2 Proposal]]. Ids are placeholders.

```lua
--!strict
-- Helpers as in _framework/MoveData.luau. Torva's M1s are the shared fist_m1_1..4 chain.
torva_landslide_lariat = {
	id = "torva_landslide_lariat", name = "Landslide Lariat", schema = 1,
	anim = { id = "rbxassetid://2000021", speed = 1 },
	startup = 0.40, recovery = { hit = 0.25, block = 0.55, whiff = 0.65 },
	cooldown = 11, cost = { stamina = 0 }, maxRange = 16,
	tags = { "Melee", "Parryable", "Feintable" },
	hits = { hit("Hit", 0.40, box(5, 6, 5, 3), 7, 15, 0.75, 0.20, 10, 0, "torva_landslide_lariat_hit") },
	cancels = { { into = { "torva_fault_line" }, window = { from = 0.50, to = 0.65 }, onlyOnHit = true } },
	windows = { feint = { from = 0, to = 0.15 }, armor = { from = 0.10, to = 0.40 } }, -- schema 1 armor is a bare window
	-- v2 [Breaking]: windows.armor = { from = 0.10, to = 0.40, kind = "Hits", hits = 1, dr = 1 }
	-- v2: movement = { kind = "Lunge", speed = 50, window = { from = 0.20, to = 0.40 } }
},
torva_quarry_hold = {
	id = "torva_quarry_hold", name = "Quarry Hold", schema = 1,
	anim = { id = "rbxassetid://2000022", speed = 1 },
	startup = 0.46, recovery = { hit = 0.30, block = 0.95, whiff = 0.95 }, -- whiff counts from 0.46 (sheet rule)
	cooldown = 16, cost = { stamina = 0 }, maxRange = 6,
	tags = { "Grab", "Melee" },
	hits = {
		hit("Grab", 0.46, box(4, 6, 4, 2.5), 0, 0, 0, 0, 0, 0, "torva_quarry_hold_grab"), -- confirm query; +1 stud server extra
		hit("Slam", 1.30, sphere(3, 3), 12, 0, 0.80, 0, 0, 25, "torva_quarry_hold_slam"),  -- held victim; bounce
	},
	cancels = {}, windows = {},
	-- v2: hits[1].kind = "Throw"; hits[2].scripted = true (allowed on grab moves by the widened rule, proposed)
	-- v2: paired = { victimAnim = "torva_quarry_hold_victim" }
	-- v2 (proposed): grab = { techable = false, holdMax = 0.84, immunityAfter = 1.5, whiffFrom = "AttemptEnd" } (whiff 0.95 from the grab check)
},
torva_fault_line = {
	id = "torva_fault_line", name = "Fault Line", schema = 1,
	anim = { id = "rbxassetid://2000023", speed = 1 },
	startup = 0.20, recovery = { hit = 0.0, block = 0.55, whiff = 0.60 },
	cooldown = 15, cost = { stamina = 0 }, maxRange = 6,
	tags = { "Melee", "Parryable" },
	hits = { hit("Hit", 0.20, box(5, 6, 5, 3), 3, 12, 0.60, 0.20, 0, 0, "torva_fault_line_hit") },
	cancels = { { into = { "torva_fault_line_slam" }, window = { from = 0.21, to = 0.30 }, onlyOnHit = true } }, -- stand-in for the auto branch
	windows = {}, tier = 2,
	-- v2: branch = { onConfirm = "torva_fault_line_slam" } (replaces the cancel + sheet-only autoCancel)
	-- v2: scalingGroup not used: palm and slam are two combo steps on purpose
},
torva_fault_line_slam = {
	id = "torva_fault_line_slam", name = "Fault Line (slam)", schema = 1,
	anim = { id = "rbxassetid://2000024", speed = 1 },
	startup = 0.50, recovery = { hit = 0.30, block = 0.30, whiff = 0.30 },
	cooldown = 0, cost = { stamina = 0 }, maxRange = 0,
	tags = { "Melee", "Unblockable", "HitsAirborne" },
	hits = { hit("Slam", 0.50, sphere(3, 3), 11, 0, 0.80, 0, 0, 20, "torva_fault_line_slam_hit") },
	cancels = {}, windows = {}, tier = 2,
	-- v2: paired = { victimAnim = "torva_fault_line_slam_victim" }; hits[1].scripted = true
},
torva_rampart = {
	id = "torva_rampart", name = "Rampart", schema = 1,
	anim = { id = "rbxassetid://2000025", speed = 1 },
	startup = 0.50, recovery = { hit = 0.35, block = 0.60, whiff = 0.70 },
	cooldown = 10, cost = { stamina = 0 }, maxRange = 14,
	tags = { "Melee", "Parryable", "Feintable" },
	hits = { hit("Hit", 0.50, box(5, 6, 5, 3), 8, 25, 0.60, 0.25, 25, 0, "torva_rampart_hit") },
	cancels = {},
	windows = { feint = { from = 0, to = 0.25 }, armor = { from = 0.05, to = 0.50 } },
	tier = 2,
	-- v2 [Breaking]: windows.armor = { from = 0.05, to = 0.50, kind = "Threshold", threshold = 10, dr = 0.8 }
	-- v2: movement = { kind = "Lunge", speed = 27, window = { from = 0.20, to = 0.50 } }
},
ult_torva_clay_coliseum = {
	id = "ult_torva_clay_coliseum", name = "Clay Coliseum", schema = 1,
	anim = { id = "rbxassetid://2000026", speed = 1 },
	startup = 0.80, recovery = { hit = 0.65, block = 0.65, whiff = 0.65 }, -- action-locked to 1.45
	cooldown = 0, cost = { stamina = 0 }, maxRange = 0,
	tags = { "Unblockable" },
	hits = { hit("Seal", 0.80, sphere(8, 0), 0, 0, 0, 0, 30, 0, "ult_torva_clay_coliseum_seal") }, -- 0-damage push
	cancels = {}, windows = { iframes = { from = 0, to = 0.80 } }, tier = 4,
	-- v2: windows.invuln = { { from = 0, to = 0.80, vs = { "Strike", "Throw", "Projectile" }, intangible = false } }
	-- v2: ult = { slot = "Awakening", requiresAwakened = false, usesPerAwakening = 1, endsAwakeningOnHit = false,
	--      replacesDefaultKit = false, heal = 0.10, postureRegenMult = 0.75 }
	-- v2: zone = { radius = 24, duration = 25, anchor = "CastPosition", casterDealtMult = 1.15,
	--      appliesWhen = "CasterAndTargetInside", clash = "CollapseBoth", maxPerArea = 1 }
},
```

## 6. Budget check

| Move | D | R | F | T | P | CD | S | B | Δ | Damage per CD second |
|---|---|---|---|---|---|---|---|---|---|---|
| Landslide Lariat | 7 | 1.0 | 4.4 (M1 ×2) | Hits armor +2, mobility +1.5 | 12.70 | 11 | 1.15 | 12.65 | +0.4% ✔ | 0.64 |
| Quarry Hold | 12 | 1.15 (beats block) | 4.4 (M1 ×2 on the bounce) | bounce +2 | 18.00 | 16 | 1.15 (whiff 0.95) | 18.40 | −2.2% ✔ | 0.75 |
| Fault Line | 14 | 1.0 | 1.6 | bounce +2, knockdown +1 | 17.80 | 15 | 1.15 | 17.25 | +3.2% ✔ | 0.93 |
| Rampart | 8 | 1.0 | 0 | Threshold 10 in startup +3, mobility +1.2 | 12.20 | 10 | 1.15 | 11.50 | +6.1% ✔ | 0.80 |
| **Kit total** | | | | | **60.7** | | | | **+3.8% vs Sable** | |

Armor pricing (decided 2026-11-05 in [[Power Budget and Kit Balancing]]): in startup, Hits ×1 +2 (Lariat) and Threshold up to 12 +3 (Rampart, Threshold 10 beats most M1 strings, so it costs more than one absorbed hit and less than Hyper's +4). The spec prices both from the same `armorPoints` rule. **[Ran]**

## 7. Routes and frame checks

| Route | Inputs | Hits | Raw | After scaling | Skills | End state |
|---|---|---|---|---|---|---|
| Bread-and-butter | Lariat → M1 ×2 → Fault Line (palm + slam) | 5 | 26 | **21.6** | 2 | Ground bounce or knockdown; Quarry Hold kept |
| Max damage (grab read) | Quarry Hold slam → M1 ×2 on the bounce → Fault Line | 5 | 31 | **26.6** | 2 | Hard knockdown (bounce used) |
| Max at a wall | Same, Fault Line slam within 6 studs of a SplatWall (+4) | 5 | 35 | **29.5** | 2 | Wall splat, knockdown |
| Short | Lariat → Fault Line | 3 | 21 | **19.1** | 2 | Bounce |

OTK: 100 ÷ 26.6 = **3.8** in the open, **3.4** at a wall; with the domain's ×1.15, a wall route is about 33.9 (still under the 35% per-opening ceiling). Grappler band: +5% over Sable's max at a wall.

| Link | Stun available | Needed | Result |
|---|---|---|---|
| Lariat → M1 1 | 0.75 (+0.50) | 0.25 + 0.18 + 0.10 = 0.53 | ✔ +0.22 |
| M1 1 → M1 2 (1 prior) | 0.45 × 0.93 = 0.419 | 0.30 + 0.10 = 0.40 | ✔ +0.019: tight |
| M1 2 → Fault Line, cancel 0.05 (2 prior) | 0.48 × 0.93² = 0.415 | 0.05 + 0.20 + 0.10 = 0.35 | ✔ +0.065 |
| M1 2 → M1 3 → finisher after a starter | 0.415, then 0.71 × 0.93³ = 0.571 | 0.40 / 0.56 | ✔ +0.015 / +0.011 (was ✘ 0.389 with the old 0.45; Lariat → M1 ×4 is a real but low-damage route, the Fault Line cancel stays the main one) |
| Quarry slam → M1 1 (bounce) | 0.80 air | 0.30 + 0.18 + 0.10 = 0.58 | ✔ +0.22 |
| Fault Line palm → slam | Paired branch on confirm | — | No stun check (victim held) |
| Lariat → Fault Line, cancel 0.10 | 0.75 | 0.40 | ✔ |
| Fists on block | 0.10 / 0.10 / 0.26 | trap / gap | ✔ out of the jitter band |
| Blocked M1 → Quarry Hold | blockstun 0.20 + 0.15 immunity = 0.35 < 0.46 startup | — | The grab is legal but **not guaranteed**: the defender has 0.11 s free plus the gap to jump, roll or M1. No tick throw ✔ |
| Lariat / Fault Line / Rampart on block | −0.35 / −0.35 / −0.35 | ≤ −0.23 | Punishable ✔ |

## 8. Matchups

| Vs | Torva's win % | Why |
|---|---|---|
| [[Move Sheet Template]] (Sable) | 52 | Quarry Hold beats Still Air (counters don't trigger on grabs) and Downburst's guard break is wasted on a grappler who doesn't block. Sable's out: Gale Step in and out, Tailwind dash refunds keep her outside 4.5 studs |
| [[Kit - Wren]] | **58** (soft counter) | Rampart and Lariat armor shrug off 2% dagger pokes; Wren's trap links make her opponents block, and blocking loses to the grab. Wren's outs: Mirage Step over the grab, Hive Burst (16) through Rampart |
| [[Kit - Oriel]] | **42** (soft-countered) | No projectile and the slowest approach; Volley breaks Rampart's armor on the third shard; Glass Rain pops him up on the way in. Torva's outs: Lariat's single-hit armor through one shard, walls that cut her Blink short |

**[Hypothesis]** until the round-robin runs.

## 9. Animation notes (Styl)

| Clip | Base recipe | Key frames | Notes |
|---|---|---|---|
| `Torva_Lariat` | [[Styl Recipe - Dash Strike]] | armor f6, `Commit` f9, contact f24 | Big shoulder rotation; the arm stays bent (R6 has no elbow: smear the clay plate) |
| `Torva_QuarryHold` + `_Victim` + `_Whiff` | [[Paired Grab Animations]] | grab f28, lift f36, slam f78 | Author a **pre-hold** clinch (no lift) for the first 0.15 s after attach so a third-party interrupt looks right; victim offset authored, root reconciled to the body at release ([[Grab System Architecture]]) |
| `Torva_FaultLine` + `_Slam` + victim | [[Styl Recipe - Heavy]] (palm), Paired Grab Animations (slam) | palm f12; slam f30 of the slam clip | Palm reads as a strike, not a grab, so players learn it can be blocked |
| `Torva_Rampart` | Dash Strike | armor f3, `Commit` f15, contact f30 | Head down, shoulder leading; the plates are a mesh swap, not a scale tween |
| `Torva_ClayColiseum` | Inkwell Sanctum clip plan ([[Ultimate Design - Inkwell Sanctum]]) | `Seal` f48 | Two-hand ground slam at `Seal` |
| M1s, reactions | [[Styl Recipe - Jab]], [[Styl Recipe - Cross]], [[Styl Recipe - Light Hit Reactions]], [[Styl Recipe - Block and Parry]] | f11 / f11 / f11 / f18 | Shared fist clips |

Paired clips start on the server in the same frame with priority `Action4` and `Animator:LoadAnimation` ([[Grab System Architecture]]).

## 10. QA card

```
Kit: Torva   Build: ___   Tester: ___   Date: ___
torva_landslide_lariat: 0.40, feint until 0.15, Hits armor x1 0.10-0.40, +0.50 hit / -0.35 block, cancel -> fault line 0.50-0.65
torva_quarry_hold:      0.46 command grab (untechable), box far edge 4.5 (+1 server), slam 1.30 (12), bounce, whiff 0.95 from 0.46
torva_fault_line:       0.20 palm (3), -0.35 block (tier 2), slam 0.50 on confirmed hit only (11), bounce or knockdown
torva_rampart:          0.50, feint until 0.25, Threshold 10 (x0.8) 0.05-0.50, -0.35 block (tier 2), push 25
| Row | Expected | 0 | 100 | 250 |
| S1 Hit (max route) | 26.6% after scaling; 29.5% within 6 studs of a SplatWall | | | |
| S2 Block | Lariat/Fault Line/Rampart -0.35, M1 punishes; Quarry Hold on a blocking target grabs | | | |
| S3 Parry | Lariat/Fault Line/Rampart parried: Torva stunned 0.40 s, armor irrelevant; Quarry Hold can't be parried | | | |
| S4 Dodge | Roll through the grab at 0.46: whiff; through Rampart: no hit | | | |
| S5 Whiff | Quarry Hold whiff 0.95 s; punished on reaction at 250 ms | | | |
| S6 Trade | Two hits on Lariat's armor: first absorbed (thud, rim flash), second interrupts | | | |
| S8 Interrupted | Third party hits Torva during the hold: release(reason=interrupted), victim 0.5 s grab immunity, both restored | | | |
| S10 Wall | Slam within 6 studs of a SplatWall: splat once (+4); domain edge does NOT splat | | | |
| S13 Death mid-move | Torva dies at 1.0 in the hold: release() once, victim un-welded, massless/collision/PlatformStand restored | | | |
| S14 Rejoin | Victim leaves mid-hold: session cleaned, Torva recovers; no weld left on Torva | | | |
Extras:
- Throw-on-stun: Quarry Hold refused on a target in hitstun/blockstun + 0.15 s; Fault Line slam still works (strike confirm).
- Grab clash: both grab within 0.1 s server time -> tech-style push apart.
- Ownership: 2-player server with owners shown; victim root reconciled to the body at release, pulled out of walls.
- Rampart: Volley's third shard breaks Threshold 10 (glass/clay-crack cue), dagger M1s need five.
- Domain: 0.8 s i-frames, hittable 0.80-1.45, x1.15 only while both are inside, heal 10%, 25 s.
```

## Common mistakes

- Making Fault Line a combo throw. Throw-on-stun immunity would refuse it, or you'd remove the immunity and open tick throws. A strike with a hit-confirmed branch avoids both.
- Quarry Hold under 0.46 s. Faster command grabs can't be seen at 150 ms and stop being a read.
- Treating the domain's clay ring as a wall. Collision never changes inside a domain ([[Ultimate Design - Inkwell Sanctum]] fairness rule), so Earthbound only reads real `SplatWall` tags.
- Whole-move armor on Rampart. Armor stays in startup; the hit and recovery are interruptible and punishable.
- Armor without the red rim before commitment. Opponents must see it before they press ([[Armor Types and Hyperarmor]]).
- Releasing the grab from more than one path. `release()` runs exactly once from finish, death, removal, interrupt and timeout.
- Umber drifting toward gold or amber (parry-colour candidates, stun gold). Keep the clay dark and desaturated, with chunk and splash shapes doing the reading.

## Checklist

- [x] Kit header, slot layout, every move with frame data, payload, tags, tell, answer, punish or condition, hooks, P/B.
- [x] Schema-1 rows pass `MoveRegistry.validate`; v2 fields and new v2 candidates marked.
- [x] Budget ±15% per move; kit total within ±10% of the other kits.
- [x] Routes with decay; blocked string out of the jitter band; no tick throw.
- [ ] Grab session tested in a 2-player server with owners shown ([[Grab System Architecture]] open question on character ownership).
- [ ] `grab` record (techable, hold, immunity, whiff from attempt end) approved for schema 2 (proposed 2026-11-05 in [[Move Data Schema v2 Proposal]], awaiting the decision).
- [ ] Armor-in-startup prices for Hits and Threshold added to [[Power Budget and Kit Balancing]].
- [ ] Clips authored (paired victim clips included); markers within one frame of the data.

## Sources

- Vault values: [[Top 50 Rules]] · [[Feel Preset Library]] · [[Grab System Architecture]] · [[Grab Escapes Techs and Edge Cases]] · [[Grabs in TSB JJS and Deepwoken]] · [[Armor Types and Hyperarmor]] · [[Ground Slams Bounces and OTG]] · [[Walls Ledges and Hazards in Combat]] · [[Throw Feel and Wall Impacts]] · [[Power Budget and Kit Balancing]] · [[Move Data Schema]] · [[Move Data Schema v2 Proposal]] · [[Element Themes]]
- Recipes: [[Forge Recipe Book]] · [[SFX Recipe Book]] · [[Styl Recipe Book]] · [[Paired Grab Animations]]
- Run: `kits/kits.spec.luau` (Lune 0.10.5, 19 passed, 0 failed; re-run 2026-11-05 after the decay fix: 24 passed, 0 failed)

Related: [[Kit Showcase]] · [[Kit - Wren]] · [[Kit - Oriel]] · [[Move Sheet Template]] · [[Ultimate Showcase]] · [[Combat Systems MOC]]
