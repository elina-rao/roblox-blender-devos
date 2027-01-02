---
tags: [combat, kit-design, rushdown, dagger, move-data, frame-data, power-budget, combo-routes, matchups, vfx-hooks, sfx-hooks, styl-animator, qa, showcase]
source_confidence: rule-of-thumb (a designed kit built on the vault's 2026-11-05 values; the schema-1 data rows, route maths and budget passed a Lune 0.10.5 spec against the framework's MoveRegistry.validate on 2026-11-05; nothing was built in Studio, animated or playtested, and every matchup number is a design hypothesis)
updated: 2026-11-05
---
# Kit - Wren

> [!tldr]
> - **Wren, Hornet Step** is the **rushdown** kit: dagger M1s (close reach, three trap links), a 12-stud lunge starter, a cross-up extender, a stack-cashing ender and an i-frame hop with a feintable landing stab. Fuchsia thorn VFX, dry buzzing SFX.
> - **Identity:** close range · wins by landing Hornet Dart or Mirage Step, stacking **Sting** and cashing out with Hive Burst · special rule: skills stack Sting (max 3), Hive Burst spends it for +1.5% each · weakness: shortest reach, no armor, no projectile, no counter, every skill −0.30 s or worse on block.
> - **Numbers:** full route **33.0–33.3% (OTK 3.0)**, bread-and-butter **20.4%**, raw dagger string **9.2%**. Kit power **56.6** (Sable 58.5, −3%); every move inside ±15% of its budget. All rows pass `MoveRegistry.validate` with 0 errors.
> - **Ultimate:** *Thousand Stings*, the **melee-rush cinematic** shape of [[Ultimate Design - Bedrock Hundred]]: 0.50 s blockable, parryable dash-in, a 2.60 s shared film on a confirmed hit, 3% + 22% = 25% (27.5% at low HP).
> - **Finding while building (resolved 2026-11-05):** with the old flat 0.41 s dagger hitstun the chain only survived a starter for two M1s: decay counts the starter (×0.93 per prior hit, as `ComboTracker` does), so link 3→4 dropped after Hornet Dart (0.330 s against 0.35 s). The vault now requires every M1 chain to stay a true combo after one starter ([[Stun Hitstun and Knockback]]), and the dagger hitstun is **0.41 / 0.42 / 0.45 / 0.69**: Dart → M1 ×5 links (tightest +0.012 s). Routes still cancel into Thorn Weave after M1 2, because that is where the damage is.

Revised 2026-11-05: dagger M1 hitstun 0.41 / 0.41 / 0.41 / 0.63 → **0.41 / 0.42 / 0.45 / 0.69** (decay after one starter, see [[Kit Showcase]] inconsistencies 1–2); frame checks, data-row comment, QA card and the spec re-run (24/24). Damage, gaps and blockstun unchanged, so routes, budget and OTK are unchanged.

Labels: **[Vault]** value from a linked note · **[Ours]** designed here · **[Ran]** checked by the Lune spec (`kits.spec.luau`, 24/24 passed on 2026-11-05 after the decay re-tune) · **[Hypothesis]** needs playtests. Part of [[Kit Showcase]]. Template: [[Move Sheet Template]].

## 1. Kit header

| Field | Value |
|---|---|
| Fantasy | Hornet duelist with two reversed daggers: fuchsia thorn arcs, afterimages, a dry insect buzz under every windup |
| Archetype | **Rushdown** (primary), mix-up (secondary) ([[Ability Kit Design Principles]]) |
| Range | Close. Dagger reach 4.5–5.5 studs (close tier, [[Hitboxes vs Hurtboxes and Reach]]); lunges in from 12 studs, hops 10 |
| Win condition | Land Hornet Dart (or the Mirage Step stab), extend with Thorn Weave, end with Hive Burst for about a third of a health bar. In neutral, the dagger string's 0.10 s trap links keep her turn |
| Special rule (passive): **Sting** | Each skill hit applies one Sting to the victim (Dart, Weave once per cast, Mirage stab). Max 3; lasts 4 s from the first stack, no refresh. Hive Burst spends every stack for +1.5% each |
| Weakness | Shortest reach in the roster, no armor, no projectile, no counter. Every skill is −0.30 s or worse on block. Lowest posture damage (8 per dagger M1), so she can't break guards; armor (Torva) and distance (Oriel) stop her |
| "Do everything" score | burst 2 / range 0 / mobility 2 / safety 1 / control 1 / utility 0 = **6/12** |
| Kit power total (P) | **56.6** (passive about 3 points, taken from the skills) |
| Shared baseline | HP 100 · dagger M1 class from [[M1 Combo System]] · dash 2 s · parry 0.20 s + 0.05–0.10 s grace, parried attacker stun 0.40 s ([[Choosing Parry and Feint Values for Roblox]]) · scaling ×0.92, floor 40%, hitstun decay ×0.93 ([[Combo Scaling Resets and Air Combos]]) |

## 2. Slot layout

| Slot | Move | Role | One line |
|---|---|---|---|
| M1 | Dagger chain, 5 hits | Pressure | 0.18 s hits, three trap links (0.10 s gap on block), a clear 0.25 s gap before the finisher |
| Skill 1 | **Hornet Dart** | Starter (gap closer) | 0.28 s lunge, 12 studs, +0.45 on hit, −0.35 on block |
| Skill 2 | **Thorn Weave** | Extender (cross-up) | Two slashes; the second lands from behind after a 4-stud slip. Full only on a stunned target |
| Skill 3 | **Hive Burst** | Ender | 0.38 s double stab, 16% + Sting, knockdown or wall splat, −0.40 on block |
| Skill 4 | **Mirage Step** | Mobility (mix-up) | 10-stud hop with 0.25 s of i-frames, then a feintable 0.46 s landing stab |
| Passive | **Sting** | — | Skill hits stack; Hive Burst spends |
| Ultimate | **Thousand Stings** | Finisher inside the awakening | Melee-rush cinematic shape ([[Ultimate Showcase]]) |

## 3. M1 string (dagger class)

| Hit | Hit time | Damage | Posture | Hitstun | minGap / blocked gap | Notes |
|---|---|---|---|---|---|---|
| 1 / 2 / 3 | 0.18 (f11) | 2 | 8 | 0.41 / 0.42 / 0.45 | 0.25 → gap 0.10: **trap** | Skill cancel 0.05–0.15 s after the hit, on hit only |
| 4 | 0.18 | 2 | 8 | 0.69 | 0.38 → gap 0.25: **gap** | The defender gets a real turn before the finisher |
| 5 (finisher) | 0.20 (f12) | 3 | 12 | 0.60 + push | — | Ends the string; pushback keeps it out of M1 range (class M1, exempt from the punish check) |

Values are the dagger row of [[Combat Balancing Numbers]] (minGap 0.25 / 0.38, blockstun 0.15, hitstun 0.41 / 0.42 / 0.45 / 0.69, sized to stay a true combo after one starter hit). Raw string: 11% raw, **9.24% scaled** (inside the 8–12% M1 band). **[Vault, Ran]**

## 4. Moves

### Skill 1: Hornet Dart

| Group | Field | Value |
|---|---|---|
| Identity | Slot / input | Skill 1 (key 1, gamepad Y, touch button 1) |
| | Role | **Starter** (secondary: gap closer) |
| Frame data | Startup | 0.28 (f17): low crouch, daggers reversed |
| | Active | 0.28–0.42 (travels 12 studs at about 85 studs/s; stops on contact) |
| | Recovery hit / block / whiff | 0.25 / 0.55 / 0.60 (overshoot skid) |
| | Hitstun / blockstun | 0.70 / 0.20 |
| | Advantage hit / block | **+0.45** / **−0.35** |
| | Cancel windows | **No feint**: 0.28 s is under the 0.35 s feint-able floor (the hit − 0.25 s lockout would leave 0–0.03 s). Cancel into Thorn Weave on hit, 0.38–0.55 |
| Payload | Damage | 8, +1 Sting |
| | Posture (blocked) | 15 |
| | Knockback | small push (strength 18) |
| | Cooldown | 12 s on cast; 50% refund if interrupted in startup |
| | Hitbox | Box 5 × 6 × 5, 3 ahead (far edge 5.5), swept along the travel path; max range 18 (12 + 5.5, rounded up) |
| | Tags | Blockable · Parryable · Not feintable · Interruptible (startup) · Melee |
| Counterplay | Tell | Crouch with both daggers reversed, fuchsia thorn spiral at the feet and a rising buzz from t = 0 |
| | Answer | Parry on arrival; side dash (it travels straight); block and punish |
| | Punish | −0.35 on block: any 0.18 s M1 lands first. Whiff leaves her skidding for 0.60 s |
| Hooks | Clip + markers | `Wren_HornetDart`: `Windup` 0.00, `Launch` 0.28, `Hit` 0.28 (first sample; swept to 0.42), `Recover` 0.42 |
| | VFX | Windup: thorn spiral decal · Launch: [[Forge Recipe - Dash Afterimage Burst]] in fuchsia · Hit: [[Forge Recipe - Punch Impact Light Variant]] re-tinted, with a thorn spark |
| | SFX | Windup: buzz riser · Launch: [[SFX Recipe - Dash]] · Hit: [[SFX Recipe - Blade Hit]] (light) |
| | Camera / hit-stop | "Skill" row of [[Feel Preset Library]]: 60 / 100 ms, trauma 0.25; FOV −3° on launch for Wren |
| Balance | P / B / Δ | 12.35 / 13.80 / **−10.5%** |

### Skill 2: Thorn Weave

| Group | Field | Value |
|---|---|---|
| Identity | Role | **Extender** (cross-up) |
| Frame data | Startup | 0.18 (f11): daggers crossed at the chest |
| | Active | Hit1 0.18, slip behind (4 studs) 0.24–0.30, Hit2 0.33 (f20), 0.05 each |
| | Recovery hit / block / whiff | 0.30 / 0.50 / 0.50 |
| | Hitstun | Hit1 0.45 · Hit2 **0.85 crumple** (long, so Hive Burst links after four decay steps) |
| | Advantage on block | **−0.35** (raw use stops after Hit1: 0.15 − 0.50) |
| | Cancel windows | Into Hive Burst or dagger M1 1 on hit, 0.43–0.60 |
| Payload | Damage | 5 + 7 = 12, +1 Sting per cast |
| | Posture (blocked) | 8 (only Hit1 can be blocked; see condition) |
| | Cooldown | 14 s on cast |
| | Hitbox | Box 4.5 × 5 × 5, 3 ahead (far edge 5.5) |
| | Tags | Blockable · Parryable · Not feintable · Interruptible (startup) · Melee · **Side switch** on Hit2 |
| Counterplay | Tell | Crossed daggers, short fuchsia ring at knee height, scissor *shhk* |
| | Answer | Don't get hit by the starter; raw use is blocked after Hit1 |
| | Punish | Raw Hit1 on block: −0.35 |
| | **Condition** | Continues past Hit1 only if Hit1 lands on a target already in hitstun or airborne (as Sable's Cyclone Chain). Otherwise it stops after Hit1 with 0.50 s recovery |
| Hooks | Clip + markers | `Wren_ThornWeave`: `Hit1` 0.18, `Slip` 0.24, `Hit2` 0.33, `Recover` 0.63 |
| | VFX | [[Forge Recipe - Light Slash Arc]] ×2 in fuchsia (crescent mesh from [[Mesh Recipes - Crescent Slash Swirl Ring Dome Spike]]); Slip: afterimage |
| | SFX | [[SFX Recipe - Whoosh Light and Heavy]] (light) + Blade Hit per slash, second slash pitched up |
| | Camera / hit-stop | One stop per cast (flurry budget): Skill row, 60 / 100 ms on Hit2 only |
| Balance | P / B / Δ | 13.0 / 14.0 / **−7.1%** (combo-only, S 1.0) |

### Skill 3: Hive Burst

| Group | Field | Value |
|---|---|---|
| Identity | Role | **Ender** |
| Frame data | Startup | 0.38 (f23): daggers driven together overhead |
| | Active | 0.38–0.46 |
| | Recovery hit / block / whiff | 0.45 / 0.65 / 0.70 |
| | Hitstun / blockstun | 0.80 knockdown / 0.25 |
| | Advantage on block | **−0.48** first active frame / **−0.40** last (tier 2, under the −0.23 line) |
| | Cancel windows | None. **Not feintable**: the window would be 0–0.13 s, which buys nothing on an ender |
| Payload | Damage | 16 + 1.5 per Sting spent (max 20.5) |
| | Posture (blocked) | 20 |
| | Knockback | Strength 30, up 10; knockdown (victim gets up with 0.6 s i-frames, [[Ground Slams Bounces and OTG]]). Wall within 8 studs behind: wall splat instead (once per combo, [[Walls Ledges and Hazards in Combat]]) |
| | Cooldown | 14 s on cast |
| | Hitbox | Box 5 × 6 × 5, 3 ahead (far edge 5.5) |
| | Tags | Blockable · Parryable · Not feintable · Interruptible (startup) · Melee · Tier 2 |
| Counterplay | Tell | Overhead dagger raise; the victim's Sting marks flare (stack count visible on the body, [[Status Effect VFX Language]]); hive drone rising |
| | Answer | Parry (on rhythm or read: 0.38 s is under the 0.46 s reaction floor at 150 ms), block and punish, roll |
| | Punish | Parry: Wren stunned 0.40 s and the ender is spent. Block: −0.40. Whiff: 0.70 s |
| Hooks | Clip + markers | `Wren_HiveBurst`: `Windup` 0.00, `Hit` 0.38, `Recover` 0.83 |
| | VFX | Thorn bloom: [[Forge Recipe - Shockwave Ring]] (fuchsia, small) + one thorn per Sting spent flying off the victim |
| | SFX | [[Hit Sound Layering Recipes]]: blade transient + low body + a chord stab whose layers grow with the stacks spent |
| | Camera / hit-stop | "Heavy" row: 60 / 110 ms, trauma 0.2, kick 1°; wall splat adds the "Wall splat" row's second stop (90 ms) |
| Balance | P / B / Δ | 17.0 / 16.1 / **+5.6%** (Sting bonus priced at base; the conditional is under the +50% cap) |

### Skill 4: Mirage Step

| Group | Field | Value |
|---|---|---|
| Identity | Role | **Mobility** (secondary: mix-up) |
| Frame data | Startup | Hop 0.05–0.30 (10 studs, aimed); landing stab hit at **0.46** (f28): reactable at 150 ms |
| | Active | 0.46–0.51 |
| | Recovery hit / block / whiff | 0.30 / 0.50 / 0.55 |
| | Hitstun / blockstun | 0.60 / 0.20 |
| | Advantage hit / block | +0.30 / **−0.30** |
| | Cancel windows | **Feint 0–0.21** (hit − 0.25 s; startup 0.46 ≥ 0.35 floor). A feint lands her with the 0.15 s feint endlag and the 1.5 s feint cooldown |
| | I-frames | 0.05–0.30 (0.25 s, roll band) vs strikes and projectiles |
| Payload | Damage | 7, +1 Sting |
| | Posture (blocked) | 12 |
| | Cooldown | 15 s on cast |
| | Hitbox | Box 4.5 × 5 × 5, 3 ahead; max range 16 (hop + far edge) |
| | Tags | Blockable · Parryable · **Feintable** · I-frames (0.05–0.30) · Melee |
| Counterplay | Tell | She springs up leaving a fuchsia afterimage; the dagger glints at the `Commit` marker (0.21), after which the stab can't be feinted |
| | Answer | Parry the stab after the glint; block and punish; if she feints, don't panic-parry (parry whiff costs 1.0 s) |
| | Punish | −0.30 on block; 0.55 s whiff |
| Hooks | Clip + markers | `Wren_MirageStep`: `Hop` 0.05, `Commit` 0.21, `Hit` 0.46, `Recover` 0.76; feint branch `Wren_MirageStep_Feint` |
| | VFX | [[Forge Recipe - Dash Afterimage Burst]] at the take-off; stab: Punch Impact Light Variant re-tinted |
| | SFX | Take-off: Dash recipe (short) · Commit: glint tick · Hit: Blade Hit |
| | Camera / hit-stop | Skill row |
| Balance | P / B / Δ | 14.25 / 15.0 / **−5.0%** |

### Ultimate: Thousand Stings

| Field | Value |
|---|---|
| Shape | **Melee-rush cinematic** (the [[Ultimate Design - Bedrock Hundred]] shape in [[Ultimate Showcase]]): finisher inside the awakening ([[Ultimate and Awakening Meters]]) |
| Startup | 0.50 (f30) dash-in stab, 12 studs; interruptible in startup (no armor) |
| On block | blockstun 0.25, recovery 0.75 → −0.60 first / **−0.50** last active frame; finisher spent |
| On parry | Wren stunned 0.40 s; no film; finisher spent |
| On confirm | Shared film **2.60 s**: cut-in → stab flurry (afterimages) → coil → climax at **1.40** → release |
| Damage | 3 (opener) + 22 (climax) = **25%**; 27.5% with the low-HP +10% (cap 30% after bonuses) |
| Whiff | 0.80 s recovery; finisher spent |
| Protection | `CinematicUntil` = film + 0.25 = 2.85 s on both ([[Multiplayer Cinematics and Fairness]]) |
| Tier and flashes | T4 Climax ([[Special Moment Feedback Tiers]]); one large flash (impact frame) through FlashGate |
| Colour | Fuchsia card at the dagger on release (no white on the attacker); white hit confirm only on the victim at the climax |

## 5. Data rows (schema 1)

> [!note] These are the rows the Lune spec validated (0 errors). v2 fields are written as comments and come from [[Move Data Schema v2 Proposal]] (still a proposal). Animation ids are placeholders.

```lua
--!strict
-- ReplicatedStorage/Shared/Combat/MoveData (excerpt). Schema 1, plus `tier` (the one early v2 field the framework reads).
-- Helpers as in _framework/MoveData.luau: box(w, h, d, ahead) and hit(marker, at, shape, dmg, posture, hitstun, blockstun, kb, up, hook).
local WREN_SKILLS = { "wren_thorn_weave", "wren_hive_burst" }

-- Dagger chain: wren_m1_1..4 (hit 0.18) and wren_m1_5 (finisher, hit 0.20). Shown: link 1 and the finisher.
wren_m1_1 = {
	id = "wren_m1_1", name = "Wren Dagger M1 1", schema = 1,
	anim = { id = "rbxassetid://2000001", speed = 1 },
	startup = 0.18, recovery = { hit = 0.15, block = 0.15, whiff = 0.25 },
	cooldown = 0, cost = { stamina = 0 }, maxRange = 6,
	tags = { "Melee", "Parryable" },
	hits = { hit("Hit", 0.18, box(4.5, 5, 5, 3), 2, 8, 0.41, 0.15, 2, 0, "wren_m1_1_hit") }, -- m1_2 / m1_3 / m1_4: hitstun 0.42 / 0.45 / 0.69
	cancels = { { into = WREN_SKILLS, window = { from = 0.23, to = 0.33 }, onlyOnHit = true } },
	windows = {},
},
wren_m1_5 = { -- finisher
	id = "wren_m1_5", name = "Wren Dagger M1 5", schema = 1,
	anim = { id = "rbxassetid://2000005", speed = 1 },
	startup = 0.20, recovery = { hit = 0.35, block = 0.45, whiff = 0.55 },
	cooldown = 0, cost = { stamina = 0 }, maxRange = 6,
	tags = { "Melee", "Parryable" },
	hits = { hit("Hit", 0.20, box(4.5, 5, 5, 3), 3, 12, 0.60, 0.25, 22, 0, "wren_m1_5_hit") },
	cancels = {}, windows = {},
},
-- chain
wren_dagger = { id = "wren_dagger", steps = { "wren_m1_1", "wren_m1_2", "wren_m1_3", "wren_m1_4", "wren_m1_5" },
	minGap = { 0.25, 0.25, 0.25, 0.38 }, resetAfter = 1.2, finisherCooldown = 1.0 },

wren_hornet_dart = {
	id = "wren_hornet_dart", name = "Hornet Dart", schema = 1,
	anim = { id = "rbxassetid://2000006", speed = 1 },
	startup = 0.28, recovery = { hit = 0.25, block = 0.55, whiff = 0.60 },
	cooldown = 12, cost = { stamina = 0 }, maxRange = 18,
	tags = { "Melee", "Parryable" },                       -- not feintable (startup < 0.35 s)
	hits = { hit("Hit", 0.28, box(5, 6, 5, 3), 8, 15, 0.70, 0.20, 18, 0, "wren_hornet_dart_hit") },
	cancels = { { into = { "wren_thorn_weave" }, window = { from = 0.38, to = 0.55 }, onlyOnHit = true } },
	windows = {},
	-- v2: movement = { kind = "Lunge", speed = 85, window = { from = 0.28, to = 0.42 }, sweep = true }
	-- v2: interruptible = "Startup", interruptRefund = 0.5
	-- v2: hits[1].status = { id = "sting", duration = 4, stacks = 1 }
},
wren_thorn_weave = {
	id = "wren_thorn_weave", name = "Thorn Weave", schema = 1,
	anim = { id = "rbxassetid://2000007", speed = 1 },
	startup = 0.18, recovery = { hit = 0.30, block = 0.50, whiff = 0.50 },
	cooldown = 14, cost = { stamina = 0 }, maxRange = 6,
	tags = { "Melee", "Parryable" },
	hits = {
		hit("Hit1", 0.18, box(4.5, 5, 5, 3), 5, 8, 0.45, 0.15, 2, 0, "wren_thorn_weave_hit1"),
		hit("Hit2", 0.33, box(4.5, 5, 5, 3), 7, 8, 0.85, 0.15, 4, 0, "wren_thorn_weave_hit2"),
	},
	cancels = { { into = { "wren_hive_burst", "wren_m1_1" }, window = { from = 0.43, to = 0.60 }, onlyOnHit = true } },
	windows = {},
	-- sheet-only: "continue past Hit1 only on a stunned or airborne target" (no schema slot; v2 has none either)
	-- v2: movement = { kind = "Dash", speed = 67, window = { from = 0.24, to = 0.30 } } (the 4-stud slip behind)
	-- v2: hits[1].status = sting; scalingGroup not used (two real hits)
},
wren_hive_burst = {
	id = "wren_hive_burst", name = "Hive Burst", schema = 1,
	anim = { id = "rbxassetid://2000008", speed = 1 },
	startup = 0.38, recovery = { hit = 0.45, block = 0.65, whiff = 0.70 },
	cooldown = 14, cost = { stamina = 0 }, maxRange = 6,
	tags = { "Melee", "Parryable" },
	hits = { hit("Hit", 0.38, box(5, 6, 5, 3), 16, 20, 0.80, 0.25, 30, 10, "wren_hive_burst_hit") },
	cancels = {}, windows = {},
	tier = 2,                                              -- v2 field, read by the framework: punish check -0.40 <= -0.23
	-- sheet-only: +1.5 damage per Sting spent (the status table owns consumption, not the move)
},
wren_mirage_step = {
	id = "wren_mirage_step", name = "Mirage Step", schema = 1,
	anim = { id = "rbxassetid://2000009", speed = 1 },
	startup = 0.46, recovery = { hit = 0.30, block = 0.50, whiff = 0.55 },
	cooldown = 15, cost = { stamina = 0 }, maxRange = 16,
	tags = { "Melee", "Parryable", "Feintable" },
	hits = { hit("Hit", 0.46, box(4.5, 5, 5, 3), 7, 12, 0.60, 0.20, 6, 0, "wren_mirage_step_hit") },
	cancels = {},
	windows = { feint = { from = 0, to = 0.21 }, iframes = { from = 0.05, to = 0.30 } },
	-- v2: windows.invuln = { { from = 0.05, to = 0.30, vs = { "Strike", "Projectile" }, intangible = false } } (replaces iframes)
	-- v2: movement = { kind = "Dash", speed = 40, window = { from = 0.05, to = 0.30 } }
},
ult_wren_thousand_stings = {
	id = "ult_wren_thousand_stings", name = "Thousand Stings", schema = 1,
	anim = { id = "rbxassetid://2000010", speed = 1 },
	startup = 0.50, recovery = { hit = 0.0, block = 0.75, whiff = 0.80 }, -- hit: the film takes over
	cooldown = 0, cost = { stamina = 0 }, maxRange = 18,
	tags = { "Melee", "Parryable" },
	hits = { hit("Hit", 0.50, box(5, 6, 5, 3), 3, 30, 0.60, 0.25, 0, 0, "ult_wren_thousand_stings_hit") },
	cancels = {}, windows = {}, tier = 4,
	-- v2: branch = { onConfirm = "ult_wren_thousand_stings_film" }, scalingGroup = "ult_wren_thousand_stings"
	-- v2: ult = { slot = "Finisher", requiresAwakened = true, usesPerAwakening = 1, endsAwakeningOnHit = true, lowHpBonus = 0.10 }
	-- v2: movement = { kind = "Lunge", speed = 60, window = { from = 0.30, to = 0.50 }, sweep = true }
},
ult_wren_thousand_stings_film = {
	id = "ult_wren_thousand_stings_film", name = "Thousand Stings (film)", schema = 1,
	anim = { id = "rbxassetid://2000011", speed = 1 },
	startup = 1.40, recovery = { hit = 1.20, block = 1.20, whiff = 1.20 }, -- 1.40 + 1.20 = 2.60 film
	cooldown = 0, cost = { stamina = 0 }, maxRange = 0,
	tags = { "Melee", "Unblockable" },                     -- victim locked in the Cinematic state
	hits = { hit("Climax", 1.40, { kind = "Sphere", radius = 3, offset = { x = 0, y = 0, z = -4 } }, 22, 0, 0.75, 0, 40, 10, "ult_wren_thousand_stings_film_climax") },
	cancels = {}, windows = {}, tier = 4,
	-- v2: hits[1].scripted = true; paired = { victimAnim = "ult_wren_thousand_stings_film_victim" }
	-- v2: cinematic = { length = 2.60, climax = 1.40, protectMargin = 0.25, victimSlot = { x = 0, y = 0, z = -4 },
	--      landing = { x = 0, y = 0, z = -18 }, knockbackAt = 1.90, slowmo = { from = 1.45, to = 1.90, rate = 0.3 } }
	-- v2: windows.armor = { from = 0, to = 2.60, kind = "TrueHyper" }
},
```

## 6. Budget check

`P = D × R + 0.5 × F + T`, `B = CD × S`, pass at ±15% ([[Power Budget and Kit Balancing]]). S bands from the table there: 0.85 above −0.23, 1.0 from −0.23 to −0.35 or combo-only, 1.15 at −0.35 or worse or whiff ≥ 0.6 s. **[Ran]**

| Move | D | R | F | T | P | CD | S | B | Δ | Damage per CD second |
|---|---|---|---|---|---|---|---|---|---|---|
| Hornet Dart | 8 | 1.0 | 5.1 (M1 ×3) | mobility 12 studs +1.8 | 12.35 | 12 | 1.15 | 13.80 | −10.5% ✔ | 0.67 |
| Thorn Weave | 12 | 1.0 | 2.0 | — | 13.00 | 14 | 1.0 (combo-only) | 14.00 | −7.1% ✔ | 0.86 |
| Hive Burst | 16 | 1.0 | 0 | knockdown +1 | 17.00 | 14 | 1.15 | 16.10 | +5.6% ✔ | 1.14 |
| Mirage Step | 7 | 1.0 | 3.5 (M1 ×2) | i-frames +4, mobility +1.5 | 14.25 | 15 | 1.0 (−0.30) | 15.00 | −5.0% ✔ | 0.47 |
| **Kit total** | | | | | **56.6** | | | | **−3.2% vs Sable** | Sable: 0.53–0.75 |

Damage per cooldown second is 0.47–1.14, above Sable's 0.53–0.75 on the ender and in line elsewhere; all well under TSB's 1.0–1.5 once the slower pace is counted. Hive Burst is the move to watch in telemetry.

## 7. Routes and frame checks

Scaling ×0.92 per hit (floor 40%); hitstun decay ×0.93 per **prior hit in the combo, starter included** (as `ComboTracker.onHit` computes it); true-combo margin 0.10 s. **[Ran]**

| Route | Inputs | Hits | Raw | After scaling | Skills | End state |
|---|---|---|---|---|---|---|
| Bread-and-butter | Dart → M1 ×2 → Weave | 5 | 24 | **20.4** | 2 | Crumple; Hive Burst kept for the next opening |
| Max damage | Dart → Weave → Hive Burst (2 Stings) | 4 | 39 | **33.3** | 3 | Knockdown or wall splat; kit dry |
| Max with M1s | Dart → M1 ×2 → Weave → Hive Burst (2 Stings) | 6 | 43 | **33.0** | 3 | Same; more hits, same damage (scaling eats the M1s) |
| Mix-up opener | Mirage stab → M1 ×2 → Weave | 5 | 23 | **19.4** | 2 | Crumple |
| Resource-saving | Dagger string ×5 (raw) | 5 | 11 | **9.2** | 0 | Pushback, neutral |
| Long string | Dart → M1 ×5 | 6 | 19 | **16.5** | 1 | Pushback; less than the BnB, so the Weave cancel stays the main route |

OTK: 100 ÷ 33.3 = **3.0** without the ultimate; with it, (100 − 25) ÷ 33.3 = 2.3. Inside the 3–4 and 2–3 targets, at the aggressive end, which suits a rushdown.

| Link | Stun available | Needed (gap + next hit + 0.10) | Result |
|---|---|---|---|
| Dart → M1 1 | 0.70 (+0.45) | 0.25 + 0.18 + 0.10 = 0.53 | ✔ +0.17 |
| M1 1 → M1 2 (1 prior hit) | 0.41 × 0.93 = 0.381 | 0.25 + 0.10 = 0.35 | ✔ +0.03 |
| M1 2 → Weave, cancel 0.05 s after the hit (2 prior) | 0.42 × 0.93² = 0.363 | 0.05 + 0.18 + 0.10 = 0.33 | ✔ +0.033 |
| M1 2 → M1 3 → M1 4 → finisher after Dart | 0.42 × 0.93² = 0.363, 0.45 × 0.93³ = 0.362, 0.69 × 0.93⁴ = 0.516 | 0.35 / 0.35 / 0.50 | ✔ +0.013 / +0.012 / +0.016 (was ✘ 0.330 at 3→4 with the old 0.41) |
| Weave Hit1 → Hit2 | 0.45 × 0.93³ = 0.362 | 0.15 + 0.10 = 0.25 | ✔ |
| Weave Hit2 → Hive Burst, cancel 0.10 (4 prior) | 0.85 × 0.93⁴ = 0.636 | 0.10 + 0.38 + 0.10 = 0.58 | ✔ +0.056 |
| Dart → Weave, cancel 0.10 | 0.70 | 0.38 | ✔ |
| Mirage stab → M1 1 | 0.60 | 0.30 + 0.18 + 0.10 = 0.58 | ✔ +0.02: tight |
| Raw dagger string (no starter) | 0.41 / 0.42 / 0.45 / 0.69, decayed from M1 1 | 0.35 / 0.35 / 0.35 / 0.50 | ✔ +0.060 / +0.041 / +0.039 / +0.055 (the validator checks the harder one-starter case) |
| Dagger string on block | gaps 0.10 / 0.10 / 0.10 / 0.25 | trap ≤ 0.12, gap ≥ 0.24 | ✔ none in the jitter band |
| Dart / Weave / Hive / Mirage on block | −0.35 / −0.35 / −0.40 / −0.30 | ≤ −0.23 | Punishable ✔ |

## 8. Matchups

Design hypotheses for the round-robin in [[Power Budget and Kit Balancing]] §4; replace with measured duel win rates. **[Hypothesis]**

| Vs | Wren's win % | Why |
|---|---|---|
| [[Move Sheet Template]] (Sable) | 48 | Even mirror of rushdowns. Sable's Still Air counters Wren's committal Dart and Hive Burst; Mirage Step's i-frames beat Downburst and the stab can bait Still Air (0.45 s window, then the feint) |
| [[Kit - Oriel]] | **58** (soft counter) | Dart (12 studs) and Mirage Step (i-frames through shards) close the gap; inside 8 studs Prism Lance can't hit her. Oriel's outs: Refraction Blink (17 s), Glass Rain pop-ups on approach paths |
| [[Kit - Torva]] | **42** (soft-countered) | Rampart's Threshold armor (10) needs five dagger M1s to break; Quarry Hold beats her blocking after the trap links. Her outs: Mirage Step over the grab, parry the armored strikes, Hive Burst (16) breaks Rampart's armor outright |

## 9. Animation notes (Styl)

Rig R6, 60 fps, torso-led poses ([[Posing and Silhouette on R6]]); root motion moved in code ([[Root Motion vs Velocity in Roblox]]); fades 0.03–0.05 s into attacks ([[Animation Priorities Blending and Layering in Roblox]]).

| Clip | Base recipe | Key frames | Notes |
|---|---|---|---|
| `Wren_M1_1..5` | [[Styl Recipe - Jab]] (links), [[Styl Recipe - Cross]] (finisher) | contact f11 ×4, f12 finisher | Reverse-grip stabs: elbow tucked, torso twist carries the reach; smear card on the dagger instead of an elbow bend |
| `Wren_HornetDart` | [[Styl Recipe - Dash Strike]] | crouch f1–16, launch f17, contact on travel, recover f25 | Something moves on frame 1 (Top 50 #36); the body stays low and flat during travel |
| `Wren_ThornWeave` | [[Styl Recipe - Cross]] ×2 | Hit1 f11, slip f14–18, Hit2 f20 | The slip is a code dash; the clip turns the torso 180° so Hit2 reads from behind |
| `Wren_HiveBurst` | [[Styl Recipe - Heavy]] | raise f1–20, contact f23, hold f24–27 | Heavy anticipation in the shoulders; 4-frame hold on contact for the hit-stop |
| `Wren_MirageStep` (+ `_Feint`) | [[Styl Recipe - Dodge Roll]] (hop), Dash Strike (landing) | hop f3–18, `Commit` f13, contact f28 | The feint branch lands in a guard pose; the glint must sit on `Commit` so players learn the lockout |
| `Wren_ThousandStings` (+ film, victim) | Bedrock Hundred clip plan ([[Ultimate Design - Bedrock Hundred]] §8) | contact f30; film climax f84 | Shared film; victim clip authored against the same anchor |
| Reactions | [[Styl Recipe - Light Hit Reactions]], [[Styl Recipe - Block and Parry]] | — | Crumple pose for Weave Hit2 (0.85 s) |

Export Baked, step 1, published to the group ([[Styl Exporting and Publishing]]).

## 10. QA card

```
Kit: Wren   Build: ___   Tester: ___   Date: ___   (rows S1-S14 from Combat QA Test Matrix; expected values first)
wren_hornet_dart: startup 0.28, +0.45 hit / -0.35 block, hitstun 0.70, not feintable, cancel -> weave 0.38-0.55
wren_thorn_weave: 0.18 / Hit2 0.33, raw stops after Hit1 (-0.35), crumple 0.85, side switch
wren_hive_burst:  0.38, -0.40 block (tier 2), 16 + 1.5/Sting, knockdown or wall splat (once per combo)
wren_mirage_step: i-frames 0.05-0.30, stab 0.46, feint until 0.21 (Commit glint), -0.30 block
| Row | Expected | 0 | 100 | 250 |
| S1 Hit (max route) | 33.3% after scaling, Sting pips 2 -> 0 on Hive Burst | | | |
| S2 Block (each skill) | -0.35 / -0.35 / -0.40 / -0.30; buffered 0.18 s M1 punishes every one | | | |
| S3 Parry | Wren stunned 0.40 s; Hive Burst spent | | | |
| S4 Dodge | Mirage hop takes no strike or shard 0.05-0.30; hit at 0.31 lands | | | |
| S5 Whiff | Dart skid 0.60; Hive 0.70; no hit VFX/SFX | | | |
| S8 Interrupted | Dart hit at 0.20: no lunge hit, 50% cooldown refund | | | |
| S9 Hit-stop | M1 2 -> Weave cancel survives the 60 ms predicted stop at 150 ms (margin 0.033 s) | | | |
| S10 Wall | Hive within 8 studs of a SplatWall: splat once; second Hive in the same combo knocks down | | | |
| S11 Airborne | Weave continues on an airborne target; Hit2 crosses up mid-air without clipping | | | |
Extras:
- Dart -> M1 x5: every link holds at 150 ms (tightest 3->4 at +0.012 s); Dart -> M1 x2 -> Weave holds at 150 ms.
- Sting: 3 stacks max; expire 4 s after the first; shown on body and as UI pips; consumed only by Hive Burst.
- Mirage feint: lands with 0.15 s endlag, 1.5 s feint cooldown; no stab hitbox after a feint.
- Ult: block -0.50, parry 0.40 s stun, film 2.60 s, protection 2.85 s, 25% (27.5% at <=25% HP).
```

## Common mistakes

- Sizing dagger hitstun for a raw string. Decay counts the starter; with the old flat 0.41 s the fourth link dropped after Dart. The 2026-11-05 values survive one starter hit, not two: after Weave's two hits, cancel or end, don't run the full string.
- Giving Hornet Dart a feint window. At 0.28 s startup the lockout leaves 0.03 s; its mix-up is the arrival read.
- Letting raw Thorn Weave finish on a blocking target. Then it's a safe, side-switching starter and the kit has two.
- Refreshing Sting on every hit. Stacks would never expire in a long fight and Hive Burst would always be at max.
- Flashing Wren's own body white on the ult release. White on a body is the hit confirm (Top 50 #45); the release card is fuchsia, at the dagger.
- Re-tinting thorns toward red, gold, amber or blue. Red rim is hyperarmor, pale gold is stun, and gold, amber and blue are all parry-colour candidates still undecided.
- Testing routes on a dummy only. The 0.012–0.033 s link margins need two clients at 150 ms ([[Combat QA Test Matrix]]).

## Checklist

- [x] Kit header with weakness and "do everything" score; slot layout; every move with frame data per outcome, payload, tags, tell, answer, punish or condition, hooks, P/B.
- [x] Schema-1 rows pass `MoveRegistry.validate` (Lune, 2026-11-05); v2 fields marked as comments.
- [x] Budget ±15% per move, kit total within ±10% of Sable and the other kits.
- [x] Routes with decay counted from the starter; blocked string out of the jitter band.
- [ ] Sting status added to the [[Status Effects]] registry (icon, body marks, pips).
- [ ] Routes measured on two clients at 0/100/250 ms; tight links (0.02–0.03 s) checked first.
- [ ] Matchup cells measured (10+ duels per pair) and this table replaced.
- [ ] Clips authored; markers match data within one frame ([[Validating Move Data at Startup]]).

## Sources

- Vault values: [[Top 50 Rules]] · [[Feel Preset Library]] · [[Combat Balancing Numbers]] (dagger row) · [[M1 Combo System]] · [[Choosing Parry and Feint Values for Roblox]] · [[Ping and Parry Fairness]] · [[Combo Scaling Resets and Air Combos]] · [[Move Roles and Counterplay]] · [[Power Budget and Kit Balancing]] · [[Move Data Schema]] · [[Move Data Schema v2 Proposal]] · [[Status Effect VFX Language]] · [[Element Themes]]
- Recipes: [[Forge Recipe Book]] · [[SFX Recipe Book]] · [[Styl Recipe Book]]
- Run: `kits/kits.luau` + `kits/kits.spec.luau` against `05 Combat Systems/_framework/MoveRegistry.luau` (Lune 0.10.5, 19 passed, 0 failed); the framework's own spec still passes (28/28). Re-run 2026-11-05 after the decay fix: 24 passed, 0 failed; framework spec 34/34

Related: [[Kit Showcase]] · [[Kit - Oriel]] · [[Kit - Torva]] · [[Move Sheet Template]] · [[Ultimate Showcase]] · [[Combat Systems MOC]]
