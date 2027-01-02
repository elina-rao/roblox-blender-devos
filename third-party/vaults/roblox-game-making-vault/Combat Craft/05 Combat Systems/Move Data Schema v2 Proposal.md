---
tags: [combat, move-data, schema, proposal, luau, data-pipeline, decision]
source_confidence: medium (collects field requests already written in vault notes on 2026-11-05; types and defaults are our proposal; nothing here has been run)
status: proposal, awaiting your decision
updated: 2026-11-05
---
# Move Data Schema v2 Proposal

> [!tldr]
> - **Status: proposal, awaiting your decision.** The live shape is still schema 1 in [[Move Data Schema]]. Nothing in `MoveTypes.luau` changes until you approve this, field by field.
> - The vault has been parking data with "no schema 1 slot" in sheet-only lists and "candidates for schema 2" across move studies, the ability runner, the armor and invincibility notes, the asset registry and the balancing CI. This note gathers all of them in one table: **type, default, who asked, migration impact**.
> - **Most fields are additive** (optional, with a default that reproduces today's behaviour), so schema 1 rows migrate by filling defaults. **Four changes break rows:** `windows.armor` becomes a record, `windows.iframes` becomes `windows.invuln`, `anim.id` becomes a registry key, and the `HyperArmor` tag retires.
> - Open decisions are listed at the end (resource name, height field vs `HitsHigh` tag, which Sable sheet-only fields become data, `ult` record vs flat fields, `env` field vs hook).
> - **Ultimate fields (added 2026-11-05, all additive):** `ult` gating, `cinematic` film record, `HitEvent.ticks` for multi-tick hits, a `"Line"` hit shape, a `zone` record and `HitEvent.scripted`, so ult damage and timing live in one MoveDef (Top 50 #7).
> - **Kit fields (added 2026-11-05, from [[Kit Showcase]] #10–13 and #15):** `hitless` (stances, hops, trap placements with no hit and no `Grab` tag), a `grab` record (techable flag, whiff recovery from the end of the attempt), a `projectile` record (speed, range, falloff), `HitShape.origin` plus `spawn` (hits at the aim point or on a decoy), and `HitEvent.scripted` widened to grab slams and paired moves. One small breaking edge: schema 1's empty-hits exemption for `Grab` rows retires.

Revised 2026-11-05: added `parriedStun`, a per-move attacker parry stun as an explicit exception field (default: the game-wide 0.40 s; validator range 0.30–0.60). Raised by Sable's Downburst in [[Move Sheet Template]], which now uses the default.

Revised 2026-11-05: added the ultimate fields as proposals (section 2, "Ultimate fields"): `ult` gating (requires awakened, uses per awakening, ends awakening, refund), `cinematic` (replaces the separate `UltDef` table that [[Multiplayer Cinematics and Fairness]] used to keep), `HitEvent.ticks` (multi-tick hits), `HitShape` kind `"Line"` (beam line shape), `zone` (domain/buff zone) and `HitEvent.scripted`. Raised by [[Ultimate Showcase]] (inconsistency 9) from [[Ultimate and Awakening Meters]], [[Forge Recipe - Beam Attack]] and the three ult designs.

Revised 2026-11-05: added the kit fields (section 2, "Kit fields"): `hitless`, `grab`, `projectile`, `HitShape.origin` with `spawn`, and `HitEvent.scripted` allowed on `paired` and `grab` moves as well as cinematics (the rule in the ultimate table is widened). Raised by [[Kit Showcase]] inconsistencies 10–13 and 15 from [[Kit - Torva]], [[Kit - Oriel]] and Sable's Still Air in [[Move Sheet Template]]. Decision rows added to section 4.

Labels: **[Asked by]** the note that reported the missing field · **[Ours]** proposed type or default · **[Breaking]** existing rows must change.

## 1. Where the requests came from

| Note | What it reported |
|---|---|
| [[Move Study - Fire Blade]] | Ether cost and Burn on hit are sheet-only; also `rootsCaster`, active-sample count, per-tier rows, feint cost rule |
| [[Move Study - Flowing Water]] | Hit-confirmed branch needs two records plus a sheet-only auto-cancel; `scalingGroup`, `pushbackOnBlock`, paired victim clip |
| [[Move Study Template]] | Asks every study to list "sheet-only fields" and "candidates for schema 2" (Fire Blade, Flowing Water rows) |
| [[Ability Framework]] | Old `AbilityDef` fields with no schema-1 slot: `cost.mana`, dash `movement`, `interruptible = "Startup"`, per-hit `status`; armor as a record |
| [[Move Sheet Template]] | Sable's sheet-only fields: role, dash movement (78 studs/s, 0.30–0.48, swept Blockcast), interruptible in startup with 50% cooldown refund, marker times, budget inputs |
| [[Armor Types and Hyperarmor]] | `ArmorWindow` record (`kind`, `hits`, `threshold`, `dr`), `ArmorBreak` tag, `tier` 1–4 |
| [[Invincibility Types]] | `InvulnWindow`, `CounterWindow`, `HitEvent.kind`, tags `HitsRagdolled`, `HitsHigh`, `Transcendent` |
| [[Asset Registry and Preloading]] | Store a registry key in the `anim` field instead of a raw `rbxassetid://` |
| [[Combat Movement Tech]] | Attack height tag (`High` / `Mid` / `Low`) so slides, ducks and jumps are real answers |
| [[Combat Balancing Numbers]] | The CI check reads `move.class`, `move.guardBreak` and a per-step `allowJitter`, none of which exist in schema 1 |
| [[Hitboxes vs Hurtboxes and Reach]] | Server code reads `move.hurtExtend` for the extended hurtbox |
| [[Build Roadmap - From Zero to First Playable Combat]] | Lists "Move Data Schema v2" as an open decision (M4 armor, M6 kits) |
| [[Ultimate and Awakening Meters]] | Finisher gating (awakened only, one use, may end the awakening, refund rules) and the ≤ 30% cap after the low-HP bonus have no slot; they live as constants in the server sketch |
| [[Ultimate Design - Bedrock Hundred]] | `cinematic` record, `ult` gating, `HitEvent.scripted` (the film's partner hit has no hitbox query) |
| [[Ultimate Design - Umbral Meridian]], [[Forge Recipe - Beam Attack]] | A beam needs a line shape that stops at walls and one tick row instead of ten copied hits; finisher refund rules |
| [[Ultimate Design - Inkwell Sanctum]] | `zone` record for a domain/buff zone, `ult` awakening package, environment swap (`env` or a hook) |
| [[Kit Showcase]] (#10–13, #15), [[Kit - Torva]], [[Kit - Oriel]] | Moves with no hit fail schema 1 unless tagged `Grab`; grab whiff recovery has no start point and no techable flag; no projectile speed, range or falloff; offsets are caster-relative only; `scripted` limited to cinematics although grab slams are scripted partner hits |

## 2. Proposed fields

### MoveDef (top level)

| Field | Type [Ours] | Default | Asked by | Migration impact |
|---|---|---|---|---|
| `cost.mana` (shown to players as **Ether**) | `number?` inside `cost: { stamina: number, mana: number? }` | `0` | [[Move Study - Fire Blade]] (60, 80 at level 5), [[Ability Framework]] (`cost.mana = 25`) | Additive. Runner checks and spends it at cast start; a feint spends it with no refund (Fire Blade rule). Needs a mana resource on the character ([[Cooldowns Stamina and Resources]]). Name is a decision (section 4) |
| `movement` | `{ kind: "Dash" \| "Lunge" \| "Root", speed: number, window: Window, sweep: boolean? }?` | `nil` (no move-granted movement) | [[Ability Framework]] (dash 80, 0.25–0.45), [[Move Sheet Template]] (Sable 78 studs/s, 0.30–0.48, swept), [[Move Study - Fire Blade]] (`rootsCaster`, speed 0 from 0.0 to 0.9 → `kind = "Root"`) | Additive. The client moves the caster during `window`; server movement validation must add the granted displacement to its allowance ([[Dodge Dash and I-frames]]), and `sweep = true` makes the hit query a swept Blockcast ([[Hitbox Design]]) |
| `interruptible` | `"Never" \| "Startup" \| "Always"` | `"Startup"` (today's runner rule) | [[Ability Framework]], [[Move Sheet Template]] | Additive if the default matches the runner's current behaviour; check [[Combat State Machine]] before migrating. Armor windows override it while active |
| `parriedStun` | `number?` (seconds the attacker is stunned when this move is parried) | `nil` = `ParryTuning.attackerParryStun` (**0.40 s**) | [[Move Sheet Template]] (Downburst had "staggered 0.8 s" with no slot; now 0.40 s) | Additive; `nil` reproduces today's behaviour. Validator: **0.30 ≤ value ≤ 0.60**, the tuning range in [[Choosing Parry and Feint Values for Roblox]], so the parrier's fastest M1 still lands first and no move becomes a free full-combo punish. Use it only for a stated reason written in the sheet (for example a guard-break move that proves too safe in playtests); the default stays the rule |
| `interruptRefund` | `number?` (fraction of cooldown refunded on a startup interrupt, 0–1) | `0` | [[Ability Framework]] (50% optional), [[Move Sheet Template]] (Sable 50%) | Additive |
| `tier` | `1 \| 2 \| 3 \| 4` (Light, Heavy, Critical, Ultimate) | `1` | [[Armor Types and Hyperarmor]] (TrueHyper is tier 4 only); also replaces `move.class == "Heavy"` in [[Combat Balancing Numbers]] | Additive with default, but every heavy, crit and ult row must be set by hand or the CI heavy check and armor validation skip them. Fix the CI snippet to read `tier >= 2` and the `GuardBreak` tag instead of `class` / `guardBreak` |
| `scalingGroup` | `string?` | `nil` (each hit is its own combo step, as today) | [[Move Study - Flowing Water]] (all 11 hits count as one step) | Additive. Combo scaling ([[Combo Scaling Resets and Air Combos]]) counts one step per group per cast |
| `branch` | `{ onConfirm: string? }?` (move id fired automatically when any hit of this cast confirms) | `nil` | [[Move Study - Flowing Water]], [[Move Study Template]] | Additive. Replaces the two-record plus sheet-only `autoCancel` pattern; validator checks the id exists and that the branch target is not the move itself |
| `paired` | `{ victimAnim: string, drag: number? }?` | `nil` | [[Move Study - Flowing Water]] (`pairedVictimClip`, drag 8 studs/s) | Additive. `victimAnim` is a registry key like `anim.key`; see [[Paired Grab Animations]] |
| `hurtExtend` | `{ size: Vec3, offset: Vec3, from: "Startup" \| "Active", delay: number? }?` | `nil` (no extension); `delay` 0 | [[Hitboxes vs Hurtboxes and Reach]] (already read by its server sketch) | Additive. Validator checks the far edge (`offset.z` magnitude + `size.z / 2`) is 1 to 2 studs short of the move's hitbox far edge. `delay` (added 2026-11-05) is seconds after `from` before the box goes live, so the spear's "startup frame 4" start is `from = "Startup", delay = 0.067` (4 / 60); validator checks `0 ≤ delay < startup` when `from = "Startup"` |
| `anim.key` | `string` (asset registry key, by convention the move id) replacing `anim.id` | none (required) | [[Asset Registry and Preloading]] | **[Breaking]** Every row. Transition: the exporter accepts `anim.id` with a raw `rbxassetid://` for one release and warns, as the registry audit already does; then the validator rejects it |
| `tags` | adds `"ArmorBreak"`, `"HitsRagdolled"`, `"Transcendent"`; retires `"HyperArmor"` | — | [[Armor Types and Hyperarmor]], [[Invincibility Types]] | **[Breaking]** for rows tagged `HyperArmor`: convert to `windows.armor.kind = "Hyper"` and drop the tag. The validator's `HyperArmor without an armor window` rule ([[Validating Move Data at Startup]]) becomes "unknown tag" |

### windows

| Field | Type [Ours] | Default | Asked by | Migration impact |
|---|---|---|---|---|
| `windows.armor` | `ArmorWindow?` = `{ from, to, kind: "Reduction" \| "Hits" \| "Threshold" \| "Hyper" \| "TrueHyper", hits: number?, threshold: number?, dr: number? }` | `nil`; `dr` defaults to 1 | [[Armor Types and Hyperarmor]], [[Ability Framework]] | **[Breaking]** type change from `Window?`. Convert existing windows to `kind = "Hyper", dr = 1` (the old "super armor"). Validator rules from the armor note: `Hits` needs `hits >= 1`, `Threshold` needs `threshold > 0`, `TrueHyper` only on tier 4, no whole-move `Hyper`, no window past recovery |
| `windows.invuln` | `{ InvulnWindow }?`, each `{ from, to, vs: { "Strike" \| "Throw" \| "Projectile" }, intangible: boolean }` | `nil` | [[Invincibility Types]] | **[Breaking]** replaces `windows.iframes: Window?`. Convert each old window to `vs = { "Strike", "Throw", "Projectile" }, intangible = false`, then review dodges by hand |
| `windows.counter` | `CounterWindow?` = `{ from, to, vs: { HitKind }, frontOnly: boolean, onTrigger: string }` | `nil` | [[Invincibility Types]] ([[Counter Stances and Reversals]]) | Additive. Validator: `vs` never contains `"Throw"`; `onTrigger` is an existing move id |

### HitEvent (per hit)

| Field | Type [Ours] | Default | Asked by | Migration impact |
|---|---|---|---|---|
| `status` | `{ id: string, duration: number, stacks: number? }?` | `nil` | [[Move Study - Fire Blade]] (`burn`, 4 s), [[Ability Framework]] (per-hit status) | Additive. Validator checks `id` against the [[Status Effects]] registry; re-application rules (Burn doesn't refresh) stay in the status table, not in the move |
| `kind` | `"Strike" \| "Throw" \| "Projectile"` | `"Strike"` | [[Invincibility Types]] | Additive. Grab moves (`Grab` tag) should set `"Throw"` during migration so throw invulnerability works |
| `height` | `"High" \| "Mid" \| "Low"` | `"Mid"` | [[Combat Movement Tech]] (duck and jump answers), [[Deepwoken Mantra VFX Language]] (duck / jump glyphs), [[Boss Telegraphs and Fairness]] | Additive. `applyHit` checks it against the defender's server posture (`Low` in slide or duck, `Air` when airborne). Overlaps the `HitsHigh` tag proposed in [[Invincibility Types]]: pick one (section 4) |
| `samples` | `number?` (hit queries spread across the active window) | `1` | [[Move Study - Fire Blade]] (3), [[Greatswords and Heavy Weapons]] (2 to 3) | Additive. Today the count lives in hitbox code; moving it to data lets the validator compare it with active length |
| `pushbackOnBlock` | `number?` (studs) | `nil` (use `knockback.strength`) | [[Move Study - Flowing Water]] (8 studs) | Additive |

### Ultimate fields (proposed 2026-11-05)

All additive: a move without them behaves as today. They come from [[Ultimate Showcase]] and the three designs it indexes.

| Field | Type [Ours] | Default | Asked by | Migration impact |
|---|---|---|---|---|
| `ult` | `{ slot: "Finisher" \| "Awakening", requiresAwakened: boolean, usesPerAwakening: number, endsAwakeningOnHit: boolean, lowHpBonus: number?, spendAt: number?, refundBeforeSpend: boolean?, relockAfterRefund: number?, replacesDefaultKit: boolean?, heal: number?, postureRegenMult: number? }?` | `nil` (not an ult) | [[Ultimate and Awakening Meters]], [[Ultimate Design - Bedrock Hundred]] (`endsAwakeningOnHit = true`), [[Ultimate Design - Umbral Meridian]] (`spendAt = 0.95`, refund before it, 6 s relock), [[Ultimate Design - Inkwell Sanctum]] (`slot = "Awakening"`, heal 0.10, posture regen 0.75) | Additive. The kit service reads it instead of the constants in the awakening sketch. Validator: `slot = "Finisher"` needs `requiresAwakened = true` and `usesPerAwakening >= 1`; `tier == 4`; **sum of hit damage × (1 + `lowHpBonus`) ≤ 30** (so base ≤ 27.3 with the 0.10 bonus); `lowHpBonus ≤ 0.10`; `spendAt` inside the move; `heal ≤ 0.10` |
| `cinematic` | `{ length: number, climax: number, protectMargin: number, victimSlot: Vec3, landing: Vec3, knockbackAt: number?, slowmo: { from: number, to: number, rate: number }? }?` | `nil` (no film) | [[Ultimate Design - Bedrock Hundred]]; replaces the `UltDef` table in [[Multiplayer Cinematics and Fairness]] | Additive. The cinematic server reads timing here and damage from the film's hit, so no second data shape exists (Top 50 #7). Validator: `length ≤ 3.0`, `protectMargin == 0.25` (protection ≤ 3.25 s), `0 < climax < length`, `slowmo` inside `[climax, length]`, `ult ~= nil`, opening hit server-confirmed via `branch.onConfirm` |
| `HitEvent.scripted` | `boolean?` | `false` | [[Ultimate Design - Bedrock Hundred]]; widened 2026-11-05 by [[Kit Showcase]] #15 ([[Kit - Torva]] Quarry Hold and Fault Line slams) | Additive. `true` = no hitbox query; applies only to the held or paired partner at `at`. Validator (widened, see "Kit fields"): only on a move with `cinematic`, `paired` or `grab` |
| `HitEvent.ticks` | `{ every: number, count: number }?` | `nil` (one hit) | [[Ultimate Design - Umbral Meridian]] (10 ticks every 0.10 s), [[Forge Recipe - Beam Attack]] (hold loop) | Additive. One row expands to `count` hits named `marker .. k` at `at + every × (k − 1)`. Validator: `count ≥ 2`, `every ≥ 1/30` (server step), last tick inside the active window; the move needs a `scalingGroup` so all ticks are one combo step; one hit-stop per cast, not per tick ([[Feel Preset Library]]) |
| `HitShape` kind `"Line"` | `{ kind: "Line", width: number, height: number, range: number, stopAtWalls: boolean }` added to the shape union | — | [[Ultimate Design - Umbral Meridian]], [[Forge Recipe - Beam Attack]] | Additive to the union. Server: a Blockcast along the locked aim; with `stopAtWalls` the range ends at the first wall hit. The aim is locked at cast and shown as the telegraph line |
| `zone` | `{ radius: number, duration: number, anchor: "CastPosition" \| "Caster", casterDealtMult: number, appliesWhen: "CasterAndTargetInside" \| "TargetInside", clash: "CollapseBoth" \| "Newest", maxPerArea: number }?` | `nil` | [[Ultimate Design - Inkwell Sanctum]] | Additive. Validator: `casterDealtMult ≤ 1.5` (status cap), `duration == meter.activeDuration`, `radius ≤ 40` [Ours]; zone multipliers still respect the per-opening damage ceiling |

### Kit fields (proposed 2026-11-05)

From [[Kit Showcase]] (inconsistencies 10–13 and 15). Proposal only: nothing changes in `MoveTypes.luau` or the kit rows until approved; the kit rows carry these as `-- v2:` comments.

| Field | Type [Ours] | Default | Asked by | Migration impact |
|---|---|---|---|---|
| `hitless` | `"Stance" \| "Movement" \| "Placement"?` (why the move has no `hits`) | `nil` (the move must have at least one hit) | [[Kit Showcase]] #10; [[Move Sheet Template]] (Sable's Still Air stance), [[Counter Stances and Reversals]] (stance shapes), trap and sigil placements | Additive for new rows. Validator: `#hits == 0` is legal **only** with `hitless`; `Stance` needs `windows.counter` (or another stance window) and a whiff recovery; `Movement` needs `movement`; `Placement` needs `spawn`, and the trap's damage lives in a separate MoveDef whose shapes use `origin = "Spawned"`. Total time of a hitless move = `startup + recovery.whiff`. **[Breaking, small]** schema 1's "no hits allowed if tagged `Grab`" exemption retires: a grab row now carries its throw and slam hits plus a `grab` record. No kit row in the vault uses the exemption (Quarry Hold has hits) |
| `grab` | `{ techable: boolean, techWindow: number?, holdMax: number, immunityAfter: number?, whiffFrom: ("AttemptEnd" \| "LastHit")? }?` | `nil`; inside the record `techable = true`, `techWindow = 0.35`, `immunityAfter = 1.5`, `whiffFrom = "AttemptEnd"` | [[Kit Showcase]] #11, [[Kit - Torva]] (Quarry Hold whiff 0.95 s counted from the grab check), [[Grab Escapes Techs and Edge Cases]] (checklist: Normal vs Command marked "in data"; tech 0.3–0.45 s from server attach; post-grab immunity 1–3 s) | Additive (every `Grab` row should gain one during migration). **Whiff recovery is measured from the end of the grab attempt** (the last active frame of the grab check), not from the last hit, because a whiffed grab never reaches its slam; on a connect, `recovery.hit` still counts from the last hit. `techable = false` marks a command grab: clients show the command-grab glyph, and the validator requires startup ≥ 0.46 s when the grab is meant to be read on sight (the row 8 rule in [[Kit Showcase]]) and `recovery.whiff` 0.8–1.2 s; `techable = true` needs `techWindow` 0.30–0.45 and `recovery.whiff` 0.5–0.8. `holdMax` ≤ the paired clip length; `immunityAfter` 1–3 s. Grab hit rows set `kind = "Throw"` |
| `projectile` | `{ speed: number, range: number, radius: number, gravity: number?, falloffFrom: number?, falloffMult: number?, pierce: boolean? }?` (studs/s, studs, studs, studs/s², studs, 0–1) | `nil` (not a projectile); inside: `gravity = 0`, `falloffFrom = range` (no falloff), `falloffMult = 1`, `pierce = false` | [[Kit Showcase]] #12, [[Kit - Oriel]] (Shard Volley: speed 90, range 40, falloff from 30 down to ×0.7), [[Projectiles in Melee PvP]] (checklist: speed, gravity, falloff, radius in move data; Deepwoken ranged crits all fall off) | Additive. `hits[].at` stays the **release** time; the projectile service flies the shot from `(origin, velocity, gravity, t0)` and applies the hit's damage × falloff (linear from `falloffFrom` to `range`, down to `falloffMult`) on contact. Validator: `speed > 0`, `range > 0`, `radius > 0`, `0.5 ≤ falloffMult ≤ 1`, the `Projectile` tag present and every hit `kind = "Projectile"`; a projectile hit's `shape` is only the muzzle check. Parry follows the projectile parry rule in [[Projectiles in Melee PvP]] (negate; the 0.40 s shooter stun only within 10 studs), so no per-move parry field is needed |
| `HitShape.origin` + `spawn` | `origin: ("Caster" \| "AimPoint" \| "Spawned")?` on each shape; top-level `spawn: { key: string, at: number, lifetime: number, place: "CastStart" \| "AimPoint" }?` | `origin = "Caster"` (today's behaviour); `spawn = nil` | [[Kit Showcase]] #13, [[Kit - Oriel]] (Glass Rain erupts at the aim point; Refraction Blink's decoy stays at the start point) | Additive. `offset` becomes relative to the origin: the caster's CFrame, the **aim point** (server-derived from the aim ray, clamped to `maxRange`, facing away from the caster) or the **spawned object** (the decoy or trap placed by `spawn`). Validator: `AimPoint` needs `maxRange > 0`; `Spawned` needs a `spawn` record on this move (or, for a trap's damage move, a parent move whose `spawn.key` matches); `spawn.at` inside the move; `lifetime > 0`. Oriel's decoy reflect window (`windows.reflect`) is a separate candidate, not covered here |
| `HitEvent.scripted` (widened) | `boolean?` | `false` | [[Kit Showcase]] #15, [[Kit - Torva]] (Quarry Hold slam, Fault Line slam) | Additive; replaces the "only on a move with `cinematic`" rule in the ultimate table. Allowed on a move with `cinematic`, `paired` or `grab`. Validator: a scripted hit must follow a confirming event in the same move (a non-scripted hit, the grab check, or the `branch.onConfirm` source); it applies only to the held or paired partner, skips block and parry (the partner is held), and still counts for combo scaling and hitstun decay ([[Stun Hitstun and Knockback]]) |

`env` (sky, fog and floor swap for a domain) stays out of the table: it is cosmetic, so it belongs to a hook id, like the terrain-destruction decision in section 4.

### Chain steps (M1 chains, not MoveDef)

| Field | Type [Ours] | Default | Asked by | Migration impact |
|---|---|---|---|---|
| `allowJitter` | `boolean?` on a chain step | `false` | [[Combat Balancing Numbers]] (CI reads `a.allowJitter`) | Additive. Lets a designer opt one blocked link into the jitter band on purpose; should stay rare |

## 3. Migration plan (if approved)

1. Add the types to `MoveTypes.luau` behind `SCHEMA = 2`; keep schema 1 types in the file for the exporter only.
2. Write a pure `migrate1to2(row)` in the exporter ([[Spreadsheet to Luau Move Data Pipeline]]): fill defaults, convert `windows.armor` and `windows.iframes`, move `anim.id` to `anim.key`, drop `HyperArmor` into an armor window, set `HitEvent.kind = "Throw"` on `Grab` rows. Run it under Lune against the sample CSVs and diff the JSON snapshot.
3. Set `tier` by hand for every heavy, crit and ultimate (no safe automatic default), then switch the CI heavy check in [[Combat Balancing Numbers]] to `tier`.
4. Extend [[Validating Move Data at Startup]] with the rules in the tables above; the validator rejects schema 1 rows after the migration release.
5. Move the sheet-only lists in [[Move Study - Fire Blade]], [[Move Study - Flowing Water]], [[Move Sheet Template]] and [[Ability Framework]] into data, and delete the "candidates for schema 2" lines.
6. Update the runner ([[Ability Framework]]), `applyHit` (armor, invuln, height, status) and combo scaling (`scalingGroup`) in the same release, with the QA matrix rows for armor, invuln and height ([[Combat QA Test Matrix]]).

Cost estimate [Ours]: the additive fields are cheap; the four breaking changes touch every move row and three server modules, so do them in one release, not piecemeal.

## 4. Decisions for you

| Decision | Options | Note |
|---|---|---|
| Approve which fields | All, additive only, or per row of section 2 | Additive fields can ship first; breaking ones together |
| Resource name | `cost.mana` (code) shown as Ether, or `cost.ether` | Fire Blade wrote `cost.ether`, the Ability Framework wrote `cost.mana`. One key only |
| Height | `HitEvent.height` field, or the `HitsHigh` tag from [[Invincibility Types]] | A field covers Low/Mid/High in one place; the tag covers only one height |
| Per-tier rows (Fire Blade level 5) | Generated separate rows (as today), or a `tiers` array inside one MoveDef | Separate rows keep the schema flat; recommended |
| Sable sheet-only fields | Role, budget inputs (reliability, followUp, mobilityStuds, onBlock, whiffRecovery), marker times | Recommend they stay in the sheet: they feed design tests, not the runtime. Marker times are already checked against the clip by the validator |
| Feint cost rule | Per move (`feintCost`) or one global rule (resource spent, cooldown kept) | Fire Blade wanted it per move; one global rule is simpler |
| Per-move parry stun | Approve `parriedStun` (exception field, 0.30–0.60), or keep one game-wide 0.40 s with no field | Recommended: approve the field but ship every move on the default. Downburst would be the first candidate (0.50–0.55 s) only if playtests show guard-break moves are thrown out with no fear of the parry |
| Terrain destruction | `destroysTerrain` flag or a hook id | A hook (`hooks.onHit`) keeps balance data clean |
| Ult gating shape | One `ult` record, or flat top-level fields (`requiresAwakened`, `usesPerAwakening`…) | A record keeps non-ult rows clean and lets the validator check the whole package at once; recommended |
| Domain environment swap | `env` field or a hook id | A hook, for the same reason as terrain destruction |
| Hitless moves | Approve `hitless` (and retire the `Grab` empty-hits exemption), or keep "every move has a hit" and model stances as a zero-damage hit | Recommended: approve. A zero-damage fake hit confuses scaling, decay and logs |
| Grab record | Approve `grab` with `whiffFrom = "AttemptEnd"` as the default, or keep whiff timing and the techable flag in the sheet | Recommended: approve; the techable flag is one the grab checklist already demands in data |
| Projectile record | Approve `projectile` (speed, range, radius, gravity, falloff, pierce), or keep projectile specs in the projectile service's own table | Recommended: approve, so the budget check and QA read one row (Top 50 #7) |
| Shape origin | Approve `HitShape.origin` (`Caster` / `AimPoint` / `Spawned`) with a `spawn` record, or keep remote-origin hits sheet-only | Recommended: approve; Glass Rain and the decoy are already designed around it |
| Scripted hits on grabs | Widen `HitEvent.scripted` to `paired` and `grab` moves, or keep it for cinematics and give grab slams a hitbox | Recommended: widen. A slam hitbox on a held partner can miss after a desync and drop the grab |

## Common mistakes
- Bumping `SCHEMA` before the exporter can migrate old rows: every move fails validation at boot.
- Defaults that change behaviour (for example `interruptible = "Never"`): a migration should be a no-op in play until rows are edited on purpose.
- Two names for the same thing (`mana` and `ether`, `height` and `HitsHigh`). Pick one before writing data.
- Moving design-only numbers (budget inputs, role) into runtime data. They bloat the frozen tables and replicate to every client.

## Checklist
- [ ] You approved the field list (or a subset) and the open decisions in section 4, including the five kit-field rows added 2026-11-05.
- [ ] `migrate1to2` written and run under Lune on the sample sheet; snapshot diff reviewed.
- [ ] `tier` set by hand on every heavy, crit and ultimate; CI heavy check reads `tier`.
- [ ] Validator rules added; schema 1 rows rejected after the migration release.
- [ ] Sheet-only lists removed from the studies and templates.

## Sources and links
Related: [[Move Data Schema]] · [[Validating Move Data at Startup]] · [[Spreadsheet to Luau Move Data Pipeline]] · [[Ability Framework]] · [[Move Sheet Template]] · [[Armor Types and Hyperarmor]] · [[Invincibility Types]] · [[Combat Systems MOC]]
