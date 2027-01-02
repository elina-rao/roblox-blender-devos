---
tags: [combat, kit-design, zoner, spear, projectile, move-data, frame-data, power-budget, combo-routes, matchups, vfx-hooks, sfx-hooks, styl-animator, qa, showcase]
source_confidence: rule-of-thumb (a designed kit built on the vault's 2026-11-05 values; the schema-1 data rows, route maths and budget passed a Lune 0.10.5 spec against the framework's MoveRegistry.validate on 2026-11-05; projectile travel and falloff are sheet-only; nothing was built in Studio, animated or playtested, and every matchup number is a design hypothesis)
updated: 2026-11-05
---
# Kit - Oriel

> [!tldr]
> - **Oriel, Glass Choir** is the **zoner** kit: spear M1s at the long reach tier (10.5–11.5 studs), a three-shard projectile, a 16-stud launching lance with a dead zone inside 8 studs, a delayed ground eruption and a backward blink that leaves a reflecting decoy. Lilac glass VFX, chime and harmonic SFX.
> - **Identity:** long range · wins by holding opponents at 12–30 studs, chipping with spear pokes and Shard Volley, and punishing approaches with Prism Lance into a Volley juggle · special rule: **Refraction** (shards that hit from 20+ studs slow 10% for 2 s) · weakness: weak up close (Lance can't hit inside 8 studs, every blocked spear link gives a turn), one escape on a 17 s cooldown, and most skills root or commit her.
> - **Numbers:** full route **25.3% (OTK 4.0)**, tip route 24.2%, raw spear string 11.4%. Kit power **61.2** (Sable 58.5, +4.5%); every move inside ±15%. All rows pass `MoveRegistry.validate` with 0 errors. Zoner band: route damage −10% vs Sable (documented delta), range up.
> - **Ultimate:** *Choir of Glass*, the **dodgeable beam** shape of [[Ultimate Design - Umbral Meridian]]: aim line from 0.10 s, fires at 0.95 s, 10 ticks × 2.5% = 25%, unblockable, not parryable, fully dodgeable, caster rooted 2.70 s.
> - **Schema gaps it exposed:** projectile speed, range and falloff have no MoveDef slot (`hits[].at` is the release time); remote-origin hits (Glass Rain at the aim point, the decoy at the old position) can't be expressed by a caster-relative `offset`. Both are now proposed in [[Move Data Schema v2 Proposal]] (`projectile`, `HitShape.origin` + `spawn`). Parrying a shard negates it and stuns Oriel only within 10 studs ([[Projectiles in Melee PvP]] §7, decided 2026-11-05).

Revised 2026-11-05: spear M1 hitstun 0.60 / 0.60 / 0.80 → **0.61 / 0.65 / 0.86** so the chain stays a true combo after one starter hit with decay counting every hit ([[Stun Hitstun and Knockback]]; [[Kit Showcase]] inconsistencies 1–2). Damage, gaps and blockstun unchanged, so routes, budget and OTK are unchanged; spec re-run 24/24.

Revised 2026-11-05: projectile parry rule decided (negate; 0.40 s stun to Oriel only within 10 studs; a parry never reflects), so the shard tags, QA card S3, common mistake and checklist no longer say "open question". The v2 comments in the data rows now match the proposal's `projectile` and `HitShape.origin` / `spawn` fields. No frame data, damage or budget changed ([[Kit Showcase]] #12–14).

Labels: **[Vault]** · **[Ours]** · **[Ran]** (`kits.spec.luau`, 27/27 passed on 2026-11-05) · **[Hypothesis]**. Part of [[Kit Showcase]]. Template: [[Move Sheet Template]].

## 1. Kit header

| Field | Value |
|---|---|
| Fantasy | Glass-singer with a crystal spear: lilac facets grow along the shaft, shards hum before they fly, and everything she makes shatters |
| Archetype | **Zoner** (primary), setup (secondary) |
| Range | Long. Spear 10.5–11.5 studs (long tier); Prism Lance 8–16; Glass Rain placed up to 30; Shard Volley 40 (full damage to 30, ×0.7 past it, as Deepwoken-style falloff in [[Projectiles in Melee PvP]]) |
| Win condition | Keep the fight at 12–30 studs. Chip with spear pokes and Volley; when the opponent commits to an approach, Prism Lance launches them into a three-shard juggle. Glass Rain denies a lane and pops up anyone who runs through it |
| Special rule (passive): **Refraction** | A shard that hits a target 20+ studs away applies *Glassed*: −10% walk speed for 2 s (refreshes, never stacks) |
| Weakness | Up close: Lance has a dead zone inside 8 studs, every blocked spear link is a clear gap (0.25 / 0.38 s), and her only escape (Refraction Blink) is on a 17 s cooldown. Glass Rain roots her 1.10 s; Volley commits 0.86 s. Lowest route damage of the four kits |
| "Do everything" score | burst 1 / range 2 / mobility 1 / safety 1 / control 2 / utility 0 = **7/12** (one above Sable; range and control are the identity, burst is the price) |
| Kit power total (P) | **61.2** (passive about 3 points) |
| Shared baseline | HP 100 · spear M1 class from [[Combat Balancing Numbers]] · dash 2 s · parry 0.20 s + grace, parried stun 0.40 s · scaling ×0.92 / 40%, decay ×0.93 |

## 2. Slot layout

| Slot | Move | Role | One line |
|---|---|---|---|
| M1 | Spear chain, 4 hits | Poke | Long tier; every blocked link a clear gap; hitstun 0.61 / 0.65 / 0.86 |
| Skill 1 | **Shard Volley** | Zoning | Three shards down a locked line, 0.08 s apart, 90 studs/s, 40-stud range |
| Skill 2 | **Prism Lance** | Starter (anti-approach) | 0.40 s feintable thrust, 8–16 studs, launches; dead zone inside 8 |
| Skill 3 | **Glass Rain** | Setup / area denial | Sigil at the aim point, erupts at 0.80 s; pop-up; Oriel rooted until it erupts |
| Skill 4 | **Refraction Blink** | Defensive / escape | 14-stud blink backward with i-frames; decoy reflects shots, then shatters |
| Passive | **Refraction** | — | Long-range shard hits slow |
| Ultimate | **Choir of Glass** | Finisher inside the awakening | Dodgeable beam shape ([[Ultimate Showcase]]) |

## 3. M1 string (spear class)

| Hit | Hit time | Damage | Posture | Hitstun | minGap / blocked gap | Notes |
|---|---|---|---|---|---|---|
| 1 / 2 | 0.20 (f12) | 3 | 10 | 0.61 / 0.65 | 0.45 → gap 0.25: **gap** | Skill cancel 0.05–0.15 s after the hit, on hit only |
| 3 | 0.20 | 3 | 10 | 0.86 | 0.50 → gap 0.38: **gap** | |
| 4 (finisher) | 0.28 (f17) | 4 | 15 | 0.60 + push 24 | — | Pushes back to tip range |

Spear row of [[Combat Balancing Numbers]]. Box 3 × 5 × 10 centred 6.5 ahead: far edge **11.5**, near edge 1.5. Raw string 13% raw, **11.4% scaled**. With decay counted from one starter hit the links pass by +0.017 / +0.012 / +0.012 s (raw string: +0.060 / +0.054 / +0.064); before the 2026-11-05 re-tune the raw links passed by only +0.008 / +0.012 and dropped after any starter. **[Vault, Ran]**

## 4. Moves

### Skill 1: Shard Volley

| Group | Field | Value |
|---|---|---|
| Identity | Role | **Zoning** |
| Frame data | Startup | 0.35 (f21) to shard 1; shards 2 and 3 at 0.43 and 0.51, down the aim line locked at 0.10 |
| | Travel | 90 studs/s, 40 studs, full damage to 30, ×0.7 past it (**sheet-only**: no MoveDef slot) |
| | Recovery hit / block / whiff | 0.35 after shard 3 (0.86 s committed) |
| | Hitstun / blockstun | 0.45 / 0.15 per shard |
| | Advantage on block | −0.20 point blank (shard 3), better with distance (travel time): **not frame-punishable**; the contract uses travel time and the cooldown instead |
| Payload | Damage | 4 × 3 = 12 |
| | Posture (blocked) | 6 per shard |
| | Cooldown | 15 s on cast (gated, as [[Projectiles in Melee PvP]] asks) |
| | Hitbox | Sphere radius 1 per shard (Spherecast per server step from the server copy) |
| | Tags | Blockable · Parryable (negates the shard; Oriel stunned 0.40 s only within 10 studs, [[Projectiles in Melee PvP]] §7) · Projectile · Hits airborne · Not feintable |
| Counterplay | Tell | Three lilac shards fan out behind her hand from t = 0, a rising three-note chime; the thin aim line shows from 0.10 |
| | Answer | Side dash off the line; block (no chip, 18 posture total); parry each shard |
| | Punish | 0.86 s committed: inside 12 studs a lunge (Gale Step, Hornet Dart) reaches her before she recovers; then 15 s with no projectile |
| | Condition | Falloff past 30 studs; one cast per 15 s |
| Hooks | Clip + markers | `Oriel_ShardVolley`: `Aim` 0.10, `Shard1` 0.35, `Shard2` 0.43, `Shard3` 0.51, `Recover` 0.86 |
| | VFX | Shards: crystal spike mesh from [[Mesh Recipes - Crescent Slash Swirl Ring Dome Spike]] with a short trail; impact: [[Forge Recipe - Punch Impact Light Variant]] re-tinted lilac with glass splinters ([[Texture Recipes - Slashes Stars Sparks Smoke]]) |
| | SFX | Release: [[SFX Recipe - Whoosh Light and Heavy]] (light) with a glass chime layer · impact: glass tick + small body ([[Hit Sound Layering Recipes]]) |
| | Camera / hit-stop | One stop per cast (flurry budget): "Skill" row of [[Feel Preset Library]] on the first confirmed shard only |
| Balance | P / B / Δ | 12.70 / 12.75 / **−0.4%** (R 0.85, reach +2.5, S 0.85) |

### Skill 2: Prism Lance

| Group | Field | Value |
|---|---|---|
| Identity | Role | **Starter** at range (secondary: anti-approach) |
| Frame data | Startup | 0.40 (f24): spear butt planted, crystal grows along the shaft |
| | Active | 0.40–0.48 |
| | Recovery hit / block / whiff | 0.35 / 0.60 / **0.65** (whiff-punishable on reaction at 100 ms, Top 50 #32) |
| | Hitstun / blockstun | 0.90 launch (the combo's one launch) / 0.25 |
| | Advantage on block | −0.43 first / **−0.35** last active frame (tier 2) |
| | Cancel windows | **Feint 0–0.15** (hit − 0.25 s). Cancel into Shard Volley on hit 0.50–0.65 |
| Payload | Damage | 14 |
| | Posture (blocked) | 20 |
| | Knockback | Launch, up 22 |
| | Cooldown | 17 s on cast |
| | Hitbox | Box 3 × 4 × 8 centred 12 ahead: **8 to 16 studs**. Nothing inside 8 studs is hit (the dead zone is the weakness, on purpose) |
| | Tags | Blockable · Parryable · **Feintable** · Interruptible (startup) · Melee · Tier 2 |
| Counterplay | Tell | Butt-plant, facets growing up the shaft, rising harmonic; a hard glint at `Commit` (0.15) |
| | Answer | Step inside 8 studs; side dash; parry after the glint (0.40 s is under the 0.46 s reaction floor, so it is a read, and the feint threatens it) |
| | Punish | On block at the tip, only lunges reach her (−0.35); whiff 0.65 s can be punished on reaction |
| Hooks | Clip + markers | `Oriel_PrismLance`: `Plant` 0.00, `Commit` 0.15, `Hit` 0.40, `Recover` 0.75 |
| | VFX | Shaft growth: [[Forge Recipe - Charge-up Aura]] (short, lilac, no ring); hit: crystal burst + [[Forge Recipe - Shockwave Ring]] (small) |
| | SFX | [[SFX Recipe - Charge-up Loop and Release]] (0.4 s version) · hit: glass crack + [[SFX Recipe - Fist Hit Heavy]] body layer |
| | Camera / hit-stop | "Launcher" row: 60 / 90 ms, up-kick 3° for Oriel, FOV +4° while the target is airborne |
| Balance | P / B / Δ | 21.10 / 19.55 / **+7.9%** (F 10.2 from the Volley juggle, launch +2) |

### Skill 3: Glass Rain

| Group | Field | Value |
|---|---|---|
| Identity | Role | **Setup** (area denial) |
| Frame data | Startup | Sigil appears at the aim point (≤ 30 studs) at 0.05; erupts at **0.80** (f48): 0.75 s of visible warning, above the 0.56 s floor at 250 ms |
| | Oriel | Rooted 0–0.80, recovery 0.30 (1.10 s committed) |
| | Hitstun / blockstun | 0.90 pop-up (counts as the launch; if the launch is spent, it staggers 0.60 instead, sheet-only) / 0.25 |
| | Advantage on block | −0.05 at the sigil; she is up to 30 studs away, so the real cost is the 1.10 s root |
| | Cancel windows | Into Shard Volley on hit 0.85–1.00 |
| Payload | Damage | 11 |
| | Posture (blocked) | 15 |
| | Cooldown | 18 s on cast |
| | Hitbox | Sphere radius 6 **at the aim point** (sheet-only origin: schema 1 offsets are caster-relative) |
| | Tags | Blockable · Parryable (negates; no stun to Oriel at range) · Projectile (not Melee, so Still Air doesn't trigger) |
| Counterplay | Tell | Lilac glyph ring on the ground from 0.05, cracks spreading inward; a hum rising in pitch to the eruption |
| | Answer | Walk out of the 6-stud ring; roll; block |
| | Punish | Close the distance during the 1.10 s root (Gale Step crosses 14 studs in under 0.5 s) |
| | Condition | Aim clamp 30 studs; line of sight to the point |
| Hooks | Clip + markers | `Oriel_GlassRain`: `Sigil` 0.05, `Erupt` 0.80, `Recover` 1.10 |
| | VFX | Sigil: decal ring + crack texture; eruption: three crystal spikes (spike mesh) + [[Forge Recipe - Ground Crater with Rocks]] re-skinned as glass shards (half the rocks) |
| | SFX | [[SFX Recipe - Charge-up Loop and Release]] (hum to release) + glass shatter; ground layer from [[SFX Recipe - Ground Slam and Crater]] at low gain |
| | Camera / hit-stop | "Launcher" row on a confirmed hit; nothing for Oriel at range (no FOV change: she isn't near it) |
| Balance | P / B / Δ | 14.25 / 15.30 / **−6.9%** (R 0.85 easy to leave, launch +2, reach +1.5, S 0.85) |

### Skill 4: Refraction Blink

| Group | Field | Value |
|---|---|---|
| Identity | Role | **Defensive** (escape) |
| Frame data | Blink | 14 studs straight back (away from her facing) 0.05–0.25; i-frames **0.05–0.30** vs strikes and projectiles |
| | Decoy | Left at the start point; reflects enemy projectiles that touch it 0.05–0.40; shatters at **0.40** (f24) |
| | Recovery | 0.25 (all outcomes; she is 14 studs away) |
| | Hitstun / blockstun | 0.50 / 0.20 |
| | Advantage on block | −0.05 at the decoy; not frame-punishable, by design (escape tool) |
| Payload | Damage | 5 (shatter, radius 5) |
| | Posture (blocked) | 10 |
| | Knockback | Push 20 away from the decoy |
| | Cooldown | 17 s on cast |
| | Tags | Blockable · **Not parryable** · Projectile · I-frames (0.05–0.30) · Reflects projectiles |
| Counterplay | Tell | Her silhouette breaks into facets; the decoy's cracks glow from 0.10; a glass-tension creak |
| | Answer | Don't chase through the decoy: wait 0.4 s, then follow her straight line; block the shatter; walls shorten the blink |
| | Punish | 17 s without an escape: press her then. A lunge after the shatter catches her 0.25 s recovery |
| Hooks | Clip + markers | `Oriel_RefractionBlink`: `Blink` 0.05, `Shatter` 0.40, `Recover` 0.65 |
| | VFX | Blink: [[Forge Recipe - Dash Afterimage Burst]] (lilac facets); decoy: glass statue of her pose; shatter: splinter burst + small [[Forge Recipe - Shockwave Ring]] |
| | SFX | [[SFX Recipe - Dash]] (short) · creak loop · shatter (glass) with a low thump |
| Balance | P / B / Δ | 13.10 / 14.45 / **−9.3%** (i-frames +4, mobility 14 studs +2.1, reflect +2) |

### Ultimate: Choir of Glass

| Field | Value |
|---|---|
| Shape | **Dodgeable beam** (the [[Ultimate Design - Umbral Meridian]] shape in [[Ultimate Showcase]]): finisher inside the awakening |
| Telegraph | Aim line locked at cast, visible from 0.10; fires at **0.95** (0.85 s of warning, above 0.56 s at 250 ms) |
| Beam | 1.0 s, 10 ticks every 0.10 s × 2.5% = **25%** (27.5% at low HP); width 4, range 60, stops at walls; one combo-scaling step |
| Block / parry | Unblockable, not parryable; **fully dodgeable** (leave the line); nobody's camera is taken |
| Caster | Rooted 2.70 s, hittable throughout; refunded if interrupted before 0.95 (6 s relock), spent at fire |
| Tier and flashes | T2 Callout on the first confirmed tick, T4 on a KO; **zero** full-screen flashes |
| Audio | [[SFX Recipe - Beam Attack]] (start, hold, impact loop, end) with a choir pad; [[Forge Recipe - Beam Attack]] re-tinted lilac with prism dispersion |

## 5. Data rows (schema 1)

> [!note] Validated rows (0 errors under the Lune spec). v2 fields are comments from [[Move Data Schema v2 Proposal]]. Ids are placeholders.

```lua
--!strict
-- Helpers as in _framework/MoveData.luau: box(w, h, d, ahead), sphere(r, ahead), hit(...).
-- Spear chain: oriel_m1_1..3 (hit 0.20; hitstun 0.61 / 0.65 / 0.86) and oriel_m1_4 (finisher, 0.28). Shown: link 1.
oriel_m1_1 = {
	id = "oriel_m1_1", name = "Oriel Spear M1 1", schema = 1,
	anim = { id = "rbxassetid://2000012", speed = 1 },
	startup = 0.20, recovery = { hit = 0.25, block = 0.25, whiff = 0.35 },
	cooldown = 0, cost = { stamina = 0 }, maxRange = 12,
	tags = { "Melee", "Parryable" },
	hits = { hit("Hit", 0.20, box(3, 5, 10, 6.5), 3, 10, 0.61, 0.20, 3, 0, "oriel_m1_1_hit") }, -- far edge 11.5
	cancels = { { into = { "oriel_prism_lance", "oriel_shard_volley" }, window = { from = 0.25, to = 0.35 }, onlyOnHit = true } },
	windows = {},
},
oriel_spear = { id = "oriel_spear", steps = { "oriel_m1_1", "oriel_m1_2", "oriel_m1_3", "oriel_m1_4" },
	minGap = { 0.45, 0.45, 0.50 }, resetAfter = 1.2, finisherCooldown = 1.0 },

oriel_shard_volley = {
	id = "oriel_shard_volley", name = "Shard Volley", schema = 1,
	anim = { id = "rbxassetid://2000016", speed = 1 },
	startup = 0.35, recovery = { hit = 0.35, block = 0.35, whiff = 0.35 },
	cooldown = 15, cost = { stamina = 0 }, maxRange = 40,
	tags = { "Projectile", "Parryable", "HitsAirborne" },
	hits = { -- `at` = release time; travel is sheet-only in schema 1
		hit("Shard1", 0.35, sphere(1, 0), 4, 6, 0.45, 0.15, 2, 0, "oriel_shard_volley_shard"),
		hit("Shard2", 0.43, sphere(1, 0), 4, 6, 0.45, 0.15, 2, 0, "oriel_shard_volley_shard"),
		hit("Shard3", 0.51, sphere(1, 0), 4, 6, 0.45, 0.15, 2, 0, "oriel_shard_volley_shard"),
	},
	cancels = {}, windows = {},
	-- v2: hits[k].kind = "Projectile"; hits[k].status = { id = "glassed", duration = 2 } (applied only at 20+ studs: sheet rule)
	-- v2 (proposed): projectile = { speed = 90, range = 40, radius = 1, falloffFrom = 30, falloffMult = 0.7, gravity = 0 }
},
oriel_prism_lance = {
	id = "oriel_prism_lance", name = "Prism Lance", schema = 1,
	anim = { id = "rbxassetid://2000017", speed = 1 },
	startup = 0.40, recovery = { hit = 0.35, block = 0.60, whiff = 0.65 },
	cooldown = 17, cost = { stamina = 0 }, maxRange = 16,
	tags = { "Melee", "Parryable", "Feintable" },
	hits = { hit("Hit", 0.40, box(3, 4, 8, 12), 14, 20, 0.90, 0.25, 6, 22, "oriel_prism_lance_hit") }, -- 8..16 studs
	cancels = { { into = { "oriel_shard_volley" }, window = { from = 0.50, to = 0.65 }, onlyOnHit = true } },
	windows = { feint = { from = 0, to = 0.15 } },
	tier = 2,
	-- v2: hurtExtend = { size = { x = 2, y = 4, z = 6 }, offset = { x = 0, y = 0, z = -9 }, from = "Active" } (far edge 12, 4 short of the tip)
},
oriel_glass_rain = {
	id = "oriel_glass_rain", name = "Glass Rain", schema = 1,
	anim = { id = "rbxassetid://2000018", speed = 1 },
	startup = 0.80, recovery = { hit = 0.30, block = 0.30, whiff = 0.30 },
	cooldown = 18, cost = { stamina = 0 }, maxRange = 30,
	tags = { "Projectile", "Parryable" },
	hits = { hit("Erupt", 0.80, sphere(6, 0), 11, 15, 0.90, 0.25, 0, 20, "oriel_glass_rain_erupt") }, -- origin: aim point (sheet-only)
	cancels = { { into = { "oriel_shard_volley" }, window = { from = 0.85, to = 1.00 }, onlyOnHit = true } },
	windows = {},
	-- v2: movement = { kind = "Root", speed = 0, window = { from = 0, to = 0.80 } }
	-- v2 (proposed): hits[1].shape.origin = "AimPoint" (server aim clamped to maxRange 30), offset 0
},
oriel_refraction_blink = {
	id = "oriel_refraction_blink", name = "Refraction Blink", schema = 1,
	anim = { id = "rbxassetid://2000019", speed = 1 },
	startup = 0.40, recovery = { hit = 0.25, block = 0.25, whiff = 0.25 },
	cooldown = 17, cost = { stamina = 0 }, maxRange = 14,
	tags = { "Projectile" },                                   -- blockable, not parryable
	hits = { hit("Shatter", 0.40, sphere(5, -14), 5, 10, 0.50, 0.20, 20, 0, "oriel_refraction_blink_shatter") }, -- decoy 14 studs in front after the blink
	cancels = {},
	windows = { iframes = { from = 0.05, to = 0.30 } },
	-- v2: movement = { kind = "Dash", speed = -70, window = { from = 0.05, to = 0.25 } } (backward; sign convention needs a decision)
	-- v2: windows.invuln = { { from = 0.05, to = 0.30, vs = { "Strike", "Projectile" }, intangible = false } }
	-- v2 (proposed): spawn = { key = "oriel_decoy", at = 0.05, lifetime = 0.35, place = "CastStart" }; hits[1].shape.origin = "Spawned", offset 0
	-- new v2 candidate (not in the proposal): windows.reflect = { from = 0.05, to = 0.40, at = "Decoy" }
},
ult_oriel_choir_of_glass = {
	id = "ult_oriel_choir_of_glass", name = "Choir of Glass", schema = 1,
	anim = { id = "rbxassetid://2000020", speed = 1 },
	startup = 0.95, recovery = { hit = 0.85, block = 0.85, whiff = 0.85 }, -- 1.85 + 0.85 = 2.70 rooted
	cooldown = 0, cost = { stamina = 0 }, maxRange = 60,
	tags = { "Projectile", "Unblockable" },
	hits = { -- Tick1..Tick10 at 0.95 + 0.10 * (k - 1), 2.5 each
		hit("Tick1", 0.95, box(4, 4, 60, 30), 2.5, 0, 0.30, 0, 2, 0, "ult_oriel_choir_tick"),
		-- ... Tick2..Tick10 generated
	},
	cancels = {}, windows = {}, tier = 4,
	-- v2: hits = { { marker = "Tick", at = 0.95, ticks = { every = 0.10, count = 10 }, shape = { kind = "Line", width = 4, height = 4, range = 60, stopAtWalls = true }, ... } }
	-- v2: movement = { kind = "Root", ... }, interruptible = "Always", scalingGroup = "ult_oriel_choir_of_glass"
	-- v2: ult = { slot = "Finisher", requiresAwakened = true, usesPerAwakening = 1, endsAwakeningOnHit = false,
	--      lowHpBonus = 0.10, spendAt = 0.95, refundBeforeSpend = true, relockAfterRefund = 6 }
},
```

## 6. Budget check

| Move | D | R | F | T | P | CD | S | B | Δ | Damage per CD second |
|---|---|---|---|---|---|---|---|---|---|---|
| Shard Volley | 12 | 0.85 | 0 | reach 40 studs +2.5 | 12.70 | 15 | 0.85 | 12.75 | −0.4% ✔ | 0.80 |
| Prism Lance | 14 | 1.0 | 10.2 (Volley juggle) | launch +2 | 21.10 | 17 | 1.15 | 19.55 | +7.9% ✔ | 0.82 |
| Glass Rain | 11 | 0.85 | 2.8 | launch +2, reach +1.5 | 14.25 | 18 | 0.85 | 15.30 | −6.9% ✔ | 0.61 |
| Refraction Blink | 5 | 1.0 | 0 | i-frames +4, mobility +2.1, reflect +2 | 13.10 | 17 | 0.85 | 14.45 | −9.3% ✔ | 0.29 |
| **Kit total** | | | | | **61.2** | | | | **+4.5% vs Sable** | |

The zoner pays for range with long cooldowns (15–18 s), as [[Projectiles in Melee PvP]] wants a projectile to be a gated tool, not a second weapon. Her moment-to-moment neutral is the spear. **[Ran]**

## 7. Routes and frame checks

| Route | Inputs | Hits | Raw | After scaling | Skills | End state |
|---|---|---|---|---|---|---|
| Max damage | Spear M1 1 → Lance → Volley ×3 (juggle) | 5 | 29 | **25.3** | 2 | Target lands at about 12 studs: her range |
| Tip punish | Lance at 16 studs → Volley ×3 | 4 | 26 | **24.2** | 2 | Same |
| Lane trap | Glass Rain at 20 studs → Volley ×3 | 4 | 23 | **21.2** | 2 | Same; Lance kept |
| Resource-saving | Spear string ×4 | 4 | 13 | **11.4** | 0 | Pushback to tip range |

OTK: 100 ÷ 25.3 = **4.0** (top of the 3–4 target); with the ult, (100 − 25) ÷ 25.3 = 3.0. Neutral chip (Volley, pokes) is what brings real fights under 4 openings; check the TTK in telemetry before buffing routes.

| Link | Stun available | Needed | Result |
|---|---|---|---|
| Spear M1 1 → Lance, cancel 0.05 | 0.61 | 0.05 + 0.40 + 0.10 = 0.55 | ✔ +0.06 |
| Lance → Volley shard 1 / 2 / 3 at 11 studs (cancel 0.10, travel 0.12) | 0.90 air | 0.67 / 0.75 / 0.83 | ✔ +0.07 on shard 3 |
| Same at the 16-stud tip (travel 0.18) | 0.90 air | 0.73 / 0.81 / **0.89** | ✔ **+0.01: borderline**, test at 150 ms; if it drops, the third shard misses and the route is 22.0 |
| Glass Rain → Volley at 20 studs (cancel 0.05, travel 0.22) | 0.90 air | 0.72 / 0.80 / 0.88 | ✔ +0.02: tight |
| Spear links after one starter (decay counted from it) | 0.567 / 0.562 / 0.692 | 0.55 / 0.55 / 0.68 | ✔ +0.017 / +0.012 / +0.012 (raw string +0.060 / +0.054 / +0.064) |
| Spear string on block | gaps 0.25 / 0.25 / 0.38 | ≥ 0.24 | ✔ clear gaps, out of the jitter band |
| Lance on block | −0.35 | ≤ −0.23 | Punishable ✔ (only by lunges at the tip) |
| Volley / Rain / Blink on block | −0.20 / −0.05 / −0.05 | — | Not frame-punishable: the contract is travel time, the root, the distance and the cooldown ([[Move Roles and Counterplay]], "condition") |

## 8. Matchups

| Vs | Oriel's win % | Why |
|---|---|---|
| [[Move Sheet Template]] (Sable) | 55 | Sable has no projectile; Still Air doesn't trigger on projectiles, so shards and Glass Rain ignore her counter. Sable's out: Gale Step (14 studs) plus Tailwind dash refunds close fast; Lance's dead zone loses to her once inside |
| [[Kit - Wren]] | **42** (soft-countered) | Hornet Dart and Mirage Step's i-frames get inside 8 studs, where Lance can't hit and the spear chain gives turns on block. Oriel's outs: Blink + decoy, Glass Rain on Wren's approach line |
| [[Kit - Torva]] | **58** (soft counter) | Torva has no projectile and the slowest approach; Quarry Hold needs 4.5 studs. Volley's 12 damage breaks Rampart's 10-point Threshold armor on the third shard. Torva's outs: Lariat's armor through a single shard, walls that shorten her Blink |

**[Hypothesis]** until the round-robin runs.

## 9. Animation notes (Styl)

There is **no spear recipe** in [[Styl Recipe Book]]; the spear links reuse [[Styl Recipe - Jab]] timing (contact f12) with a two-handed thrust pose, and the finisher reuses [[Styl Recipe - Cross]] at f17. Add a spear recipe before production.

| Clip | Base recipe | Key frames | Notes |
|---|---|---|---|
| `Oriel_M1_1..4` | Jab / Cross (adapted) | contact f12 ×3, f17 | Torso drives the thrust; arms stay straight; the long tier must read from silhouette ([[Posing and Silhouette on R6]]) |
| `Oriel_ShardVolley` | [[Styl Recipe - Heavy]] (wind-up only) | `Aim` f6, releases f21 / f26 / f31 | Three small hand flicks; the body stays still so the aim line is the read |
| `Oriel_PrismLance` | [[Styl Recipe - Uppercut Launcher]] (victim reaction), Heavy (caster) | plant f1–8, `Commit` f9, contact f24 | The glint frame sits on `Commit` |
| `Oriel_GlassRain` | Heavy (cast) | `Sigil` f3, `Erupt` f48 | Rooted cast loop between f6 and f48; hands raised (reads as "busy") |
| `Oriel_RefractionBlink` | [[Styl Recipe - Dodge Roll]] (no roll: a lean and a snap) | `Blink` f3, `Shatter` f24 | The decoy is a frozen copy of the pose at f3 |
| `Oriel_ChoirOfGlass` | Umbral Meridian clip plan ([[Ultimate Design - Umbral Meridian]]) | fire f57 | Two-handed hold; no root motion |

## 10. QA card

```
Kit: Oriel   Build: ___   Tester: ___   Date: ___
oriel_shard_volley:     shards 0.35 / 0.43 / 0.51, 90 studs/s, 40 range, x0.7 past 30, 4 each, -0.20 point blank, 15 s
oriel_prism_lance:      0.40, feint until 0.15, hits 8-16 studs only, launch 0.90, -0.35 block (tier 2), whiff 0.65
oriel_glass_rain:       sigil 0.05, erupt 0.80 r6 at aim point (<=30), rooted 0-0.80, -0.05 block, 18 s
oriel_refraction_blink: 14 studs back 0.05-0.25, i-frames 0.05-0.30, decoy reflects 0.05-0.40, shatter 0.40 r5
| Row | Expected | 0 | 100 | 250 |
| S1 Hit (max route) | 25.3% after scaling; shard 3 lands at 11 and at 16 studs | | | |
| S2 Block | Lance -0.35 (Gale Step punishes at the tip, M1 does not); Volley/Rain/Blink not frame-punishable | | | |
| S3 Parry | Lance parried: Oriel stunned 0.40 s. Shard parried at 30 studs: shard negated, NO stun; shard parried within 10 studs: Oriel stunned 0.40 s (projectile parry rule) | | | |
| S4 Dodge | Roll through a shard and through the Rain eruption; Blink takes no hit 0.05-0.30 | | | |
| S5 Whiff | Lance whiff 0.65 punishable on reaction at 100 ms; Lance inside 8 studs whiffs | | | |
| S10 Wall | Blink into a wall: stops short, no clip; decoy still placed at the start point | | | |
| S11 Airborne | Volley hits a launched target; Rain on an airborne target stagger only if the launch is spent | | | |
Extras:
- Server copy of each shard fast-forwarded by the shooter's one-way latency, capped 0.15 s; clients draw their own copy.
- Reflected shot belongs to Oriel's opponent; hits Oriel; can't be reflected back.
- Glassed slow applies only from 20+ studs, never stacks; icon + body cue, not colour alone.
- Ult: aim line visible 0.85 s before fire; unblockable, unparryable; refund before 0.95 (6 s relock).
```

## Common mistakes

- Letting Shard Volley track. A homing projectile at 40 studs is "hitscan at full damage", the zoning anti-pattern in [[Move Roles and Counterplay]].
- Removing Prism Lance's dead zone because it "feels bad". It is the zoner's weakness and the rushdown's answer.
- Placing Glass Rain's hit query on the caster (schema-1 offsets are caster-relative). It must be at the aim point; until v2 has an origin field, the runner reads it from the sheet.
- Parried projectiles stunning a shooter 40 studs away, or reflecting. A parry negates the shard; the 0.40 s stun applies only within 10 studs, and only reflect counters send shots back ([[Projectiles in Melee PvP]] §7).
- Lilac drifting toward blue (a parry-colour candidate) or toward the deep void violet of [[Ultimate Design - Umbral Meridian]]. Keep it light, faceted and non-additive.
- Shortening cooldowns to raise pick rate. The kit's power total is already +4.5% over Sable; buff the weakness (close range) only after telemetry.

## Checklist

- [x] Kit header, slot layout, every move with frame data, payload, tags, tell, answer, punish or condition, hooks, P/B.
- [x] Schema-1 rows pass `MoveRegistry.validate`; v2 fields and new v2 candidates marked.
- [x] Budget ±15% per move; kit total within ±10% of the other kits.
- [x] Routes with decay; blocked string out of the jitter band.
- [ ] Projectile record (speed, range, falloff) and Glass Rain / decoy origin fields approved for schema 2 (proposed 2026-11-05 in [[Move Data Schema v2 Proposal]], awaiting the decision).
- [x] Projectile parry rule decided: negate, stun only within 10 studs, no reflect from a parry (2026-11-05).
- [ ] Spear Styl recipe written; clips authored; markers within one frame of the data.
- [ ] Borderline tip route (+0.01 s) tested on two clients at 150 ms.

## Sources

- Vault values: [[Top 50 Rules]] · [[Feel Preset Library]] · [[Combat Balancing Numbers]] (spear row) · [[Projectiles in Melee PvP]] · [[Ranged Weapons in Melee Games]] · [[Hitboxes vs Hurtboxes and Reach]] · [[Move Roles and Counterplay]] · [[Power Budget and Kit Balancing]] · [[Move Data Schema]] · [[Move Data Schema v2 Proposal]] · [[Element Themes]] · [[Status Effect VFX Language]]
- Recipes: [[Forge Recipe Book]] · [[SFX Recipe Book]] · [[Styl Recipe Book]]
- Run: `kits/kits.spec.luau` (Lune 0.10.5, 19 passed, 0 failed; re-run 2026-11-05 after the decay fix: 24 passed, 0 failed)

Related: [[Kit Showcase]] · [[Kit - Wren]] · [[Kit - Torva]] · [[Move Sheet Template]] · [[Ultimate Showcase]] · [[Combat Systems MOC]]
