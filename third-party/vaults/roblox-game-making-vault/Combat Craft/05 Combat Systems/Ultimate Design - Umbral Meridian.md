---
tags: [combat, ultimate, beam, projectile, dodgeable, awakening-finisher, move-design, move-data, styl-animator, vfx-forge, sfx, qa, showcase]
source_confidence: rule-of-thumb (design synthesis from vault notes as revised 2026-11-05; every number is ours and a starting value; nothing built, run or playtested)
updated: 2026-11-05
---
# Ultimate Design - Umbral Meridian

> [!tldr]
> - **What it is:** the void caster kit's one-use awakening finisher. A rooted, two-handed **void beam**: 0.95 s of charge with a visible **aim line from 0.10 s**, then a 1.0 s beam that ticks every 0.1 s. **No camera is taken from anyone.** The target keeps full control and is meant to **dodge by leaving the line**.
> - **Numbers [Ours]:** 10 ticks × 2.6% = **26% HP** before scaling (28.6% with the low-HP +10%), one combo-scaling step. **Unblockable, not parryable, fully dodgeable**: the line is locked at cast and shown for 0.85 s before it fires, more than the 0.56 s reaction floor at 250 ms. The caster is rooted for 2.70 s and can be hit out of it at any point.
> - **Records:** one schema-1 MoveDef with ten `Tick` hits. It needs `movement` (Root), `interruptible = "Always"`, `scalingGroup` and `tier` from [[Move Data Schema v2 Proposal]], plus three fields now in the proposal's Ultimate fields section: a line hit shape, a tick hit and finisher refund rules.
> - **Tier:** T2 Callout when it connects, promoted to T4 on a KO. Whiff is T0. **Zero full-screen flashes.**
> - **Top lessons:** a dodgeable ult is a telegraph-design problem (the aim line is the move); never put a banner or grade on the target's screen; root the caster so the payoff has a price.

Revised 2026-11-05: the schema-2 candidates (`HitShape` Line, `HitEvent.ticks`, `ult`) are now in the Ultimate fields section of [[Move Data Schema v2 Proposal]]; the release FOV kick is +6° (was +8°), inside the ±6° clamp ([[Feel Preset Library]] conflict 7).

Labels: **[Ours]** · **[Vault]** · **[Unverified]**. Part of [[Ultimate Showcase]].

## 1. Role and identity
| Field | Value |
|---|---|
| Kit | Void caster, Dark/void element ([[Element Themes]]: rim (255,240,255), body (120,30,200) violet, dark (15,0,25)). These are the [[Forge Recipe - Beam Attack]] example colours. Violet, not crimson (crimson collides with Bleed and Earth) |
| Role | **Zoner / space control** (primary). Secondary: a punish on a committed opponent at range (a whiffed heavy, a long recovery, a knocked-down target) ([[Move Roles and Counterplay]]) |
| Ultimate kind | Big move, light staging: no taken camera, no film ([[Ultimate Move Staging]] tier "light", and the "victim keeps own camera" option in [[Multiplayer Cinematics and Fairness]]) |
| Identity rule | "Draw the line, then make them step off it." Everyone reads the threat from one shape: a thin dashed violet line on the floor and in the air. The 2D motif is a **meridian line**: the banner is a single horizontal stroke that splits the screen |
| Fantasy | The caster plants, cups void between the palms and fires a beam that cuts the arena in two |

## 2. Meter cost and gating
Same climax meter as every kit ([[Designing a Combat Meter]], [[Ultimate and Awakening Meters]]) **[Vault]**: 100 points, 0.8 / 1.2 per 1% HP, catch-up 1.0, flat parry +8 / block +2 / perfect dodge +4, caps 25 per event and 40 per 2 s, decay 5/s after 8 s, the bar becomes the timer, no gain while active.

| Rule | Value |
|---|---|
| Shape | Awakening + one-use finisher (the vault default): 25 s awakening, 0.8 s protected intro, heal 10%, posture regen −25%; this beam may be fired **once** per awakening |
| Gate at cast | `AwakenedUntil > now`, `FinisherUsed == false`, grounded, not stunned, grabbed, ragdolled or in `CinematicUntil`. Intent carries the move id, sequence number and a unit aim; the server clamps pitch to ±15° and flattens yaw to the caster's facing ±60° ([[Remote Hardening for Combat]]) |
| Spent when | At `Fire` (0.95 s). Interrupted before `Fire` → the finisher is **refunded** with a 6 s re-use lockout (the awakening timer keeps draining, so the interrupt still costs time). Interrupted after `Fire` → spent, beam cut |
| The awakening | Keeps running after the beam (unlike [[Ultimate Design - Bedrock Hundred]]): the beam is dodgeable, so a whiff should not also end the state |
| Meter from the beam | The caster gains nothing (active). Each tick gives the victim 2.6 × 1.2 = 3.1 "taken" points, about 31 in total, trimmed by the 40-per-2 s window [Ours, computed] |
| Low-HP bonus | Optional +10%: 26 × 1.1 = 28.6%, under the 30% cap |

## 3. Counterplay
| Field | Value |
|---|---|
| Tell | f2: plant and hands drawn to the hip; **f6 (0.10 s): the aim line appears** for every player in range (locked VFX layer, same at every quality tier, [[Graphics Quality and VFX Scaling]]); players within 6 studs of the line also get a 2D **warning tone on the Defensive bus** ([[Combat Mix and Priority]]). The aim is locked at cast and never tracks |
| Reaction budget | The line is visible 0.85 s before the first tick. At 250 ms the defender sees it about 0.25 s late (one-way twice plus buffer) and keeps about 0.6 s, above the 0.56 s floor in [[Ping and Parry Fairness]]. Stepping 3 studs out of the 3-stud box at walk speed (16 studs/s) takes about 0.19 s [Ours, computed] |
| What beats it | **Leave the line**: walk, side dash (15 studs), roll (i-frames alone don't outlast a 1.0 s beam; the displacement does). **Hit the caster**: rooted for 2.70 s with no armor, `interruptible = "Always"`, so any hit stops the beam and cuts the ticks with the action token. **Flank**: the caster can't turn. **Projectile-invulnerable gap-closers** pass through it ([[Invincibility Types]]). **Cover**: full-height walls stop it (server raycast) ([[PvP Arena Design for Melee]]). **Punish**: 0.75 s of recovery after the beam ends, punishable on reaction at 100 ms ([[Spacing Footsies and Whiff Punishing]]) |
| What doesn't | Block (`Unblockable`), parry (not `Parryable`), jumping (the box isn't designed to be cleared by a jump; check in QA) |
| Confirmed hit before cinematic | No cinematic exists. Every tick, the hit VFX and the T2 callout come only from server-confirmed ticks; the client's own beam is cosmetic ([[Client Prediction of Combat Feedback]]) |
| Damage cap | 26% base (≤ 30%), one scaling step for all ten ticks. Caught on the first tick, the victim is carried down the line (hitstun refreshes 0.25 s per tick, 6 studs/s push), so the full 26% is the real payoff, and it's earned by the telegraph losing |
| Never-buy check | Unblockable *and* unparryable, but dodgeable with a long tell: passes the [[Designing a Combat Meter]] rule. No kill from neutral without the target standing still in a visible line for 0.85 s |
| Answer-matrix row | Dodge/move ✓ · Interrupt ✓ (whole move) · Flank ✓ · Cover ✓ · Punish ✓ (0.75 s) · Block ✗ · Parry ✗ |

## 4. MoveDef record
```lua
--!strict
-- ReplicatedStorage/Combat/MoveData/Moves.luau (excerpt). Schema 1 per Move Data Schema. UNTESTED design record.
-- Ten ticks at 0.95 + 0.10 k (k = 0..9); beam visual 0.95-1.95; recovery counted from the last tick (1.85).
local BEAM = { kind = "Box", size = { x = 3, y = 3, z = 80 }, offset = { x = 0, y = 0, z = -41 } } -- written out per hit by the exporter
local TICK_HOOKS = { vfx = "ult_umbral_meridian_tick", sfx = "ult_umbral_meridian_tick" }

ult_umbral_meridian = {
	id = "ult_umbral_meridian",
	name = "Umbral Meridian",
	schema = 1,
	anim = { id = "rbxassetid://0", speed = 1 },             -- placeholder; registry key in v2
	startup = 0.95,                                          -- == hits[1].at (f57, Fire)
	recovery = { hit = 0.85, block = 0.85, whiff = 0.85 },   -- from 1.85: 0.10 beam fade + 0.75 recovery = 2.70 total
	cooldown = 0,                                            -- one use per awakening (sheet-only rule)
	cost = { stamina = 0 },
	maxRange = 80,                                           -- beam range; walls shorten it at runtime (server raycast)
	tags = { "Projectile", "Unblockable" },                  -- not Parryable, not Melee
	hits = {
		{ marker = "Tick1",  at = 0.95, shape = BEAM, damage = 2.6, posture = 0, hitstun = 0.25, blockstun = 0, knockback = { strength = 6, up = 0 }, hooks = TICK_HOOKS },
		{ marker = "Tick2",  at = 1.05, shape = BEAM, damage = 2.6, posture = 0, hitstun = 0.25, blockstun = 0, knockback = { strength = 6, up = 0 }, hooks = TICK_HOOKS },
		{ marker = "Tick3",  at = 1.15, shape = BEAM, damage = 2.6, posture = 0, hitstun = 0.25, blockstun = 0, knockback = { strength = 6, up = 0 }, hooks = TICK_HOOKS },
		{ marker = "Tick4",  at = 1.25, shape = BEAM, damage = 2.6, posture = 0, hitstun = 0.25, blockstun = 0, knockback = { strength = 6, up = 0 }, hooks = TICK_HOOKS },
		{ marker = "Tick5",  at = 1.35, shape = BEAM, damage = 2.6, posture = 0, hitstun = 0.25, blockstun = 0, knockback = { strength = 6, up = 0 }, hooks = TICK_HOOKS },
		{ marker = "Tick6",  at = 1.45, shape = BEAM, damage = 2.6, posture = 0, hitstun = 0.25, blockstun = 0, knockback = { strength = 6, up = 0 }, hooks = TICK_HOOKS },
		{ marker = "Tick7",  at = 1.55, shape = BEAM, damage = 2.6, posture = 0, hitstun = 0.25, blockstun = 0, knockback = { strength = 6, up = 0 }, hooks = TICK_HOOKS },
		{ marker = "Tick8",  at = 1.65, shape = BEAM, damage = 2.6, posture = 0, hitstun = 0.25, blockstun = 0, knockback = { strength = 6, up = 0 }, hooks = TICK_HOOKS },
		{ marker = "Tick9",  at = 1.75, shape = BEAM, damage = 2.6, posture = 0, hitstun = 0.25, blockstun = 0, knockback = { strength = 6, up = 0 }, hooks = TICK_HOOKS },
		{ marker = "Tick10", at = 1.85, shape = BEAM, damage = 2.6, posture = 0, hitstun = 0.60, blockstun = 0, knockback = { strength = 40, up = 10 },
		  hooks = { vfx = "ult_umbral_meridian_last", sfx = "ult_umbral_meridian_last" } },
	},
	cancels = {},
	windows = {},
},
```
The local `BEAM` and `TICK_HOOKS` tables are for reading only. The generated file writes every field out, because deep-freezing a shared nested table once is fine, but the exporter emits flat rows ([[Spreadsheet to Luau Move Data Pipeline]]).

Server notes: each tick is one Blockcast from the muzzle along the locked aim, 3 × 3 cross-section, stopped by the first wall hit. Targets are hostile only ([[Friendly Fire and AoE Rules]]), one hit per target per tick, with the standard target rewind (capped at 0.25 s; the reaction budget above already includes it, [[Server Validation and Lag Compensation]]). The hitbox (3 studs) sits between the bright Body beam (2.5 studs) and the soft Dark outer layer (3.4 studs), so anything outside the visible beam is safe.

**Fields from [[Move Data Schema v2 Proposal]] this needs:**
- `tier = 4`.
- `movement = { kind = "Root", speed = 0, window = { from = 0, to = 2.70 } }`.
- `interruptible = "Always"` (no armor at any point).
- `scalingGroup = "ult_umbral_meridian"`: without it, ten ticks would be ten scaling steps and run into the 40% floor.
- `HitEvent.kind = "Projectile"` on every tick, so projectile invulnerability works.
- `HitEvent.height = "Mid"` (or the `HitsHigh` tag, whichever the proposal's open decision picks).

**Schema-2 fields (now in [[Move Data Schema v2 Proposal#Ultimate fields (proposed 2026-11-05)|the proposal's Ultimate fields section]]):**
- `HitShape` kind `"Line"` = `{ kind = "Line", width, height, range, stopAtWalls = true }`. A Box can't express "stops at the first wall".
- `HitEvent.ticks = { every = 0.10, count = 10 }`, so a beam is one hit row, not ten. The validator then checks `markerPrefix .. k` at `at + every × (k − 1)`.
- `ult = { slot = "Finisher", requiresAwakened = true, usesPerAwakening = 1, endsAwakeningOnHit = false, spendAt = 0.95, refundBeforeSpend = true, relockAfterRefund = 6 }`.

**Sheet-only for now:** aim lock at cast; pitch clamp ±15°; telegraph start 0.10 s; warning radius 6 studs; post-beam stun immunity 1.0 s on a victim who took Tick10.

## 5. Beat sheet
Times from cast (t = 0). Light tier: no taken camera; the staging lives in the caster's 2D layers and the world-space VFX.

| Beat | t (s) | Frame | Animation | Camera (caster / target / onlookers) | VFX / screen | SFX | Server |
|---|---|---|---|---|---|---|---|
| 0. Trigger | 0.00–0.10 | f0–f6 | Plant, hands to the hip | Caster: FOV −5° over 0.2 s / others: unchanged | Charge specks converge at the palms | Charge bed starts | Validate the cast; lock the aim; root the caster |
| 1. Line | 0.10 | f6 | Torso coils 35° away | Unchanged | **Aim line** (thin dashed violet Beam, muzzle → wall or 80 studs), visible to all in range | **Warning tone** for players within 6 studs of the line (Defensive bus, no jitter) | Broadcast `(presetId, caster, aimCFrame, seed, serverTime)` |
| 2. Cut-in | 0.10–0.70 | f6–f42 | Charge hold, trembling (moving hold) | Caster only: banner (one horizontal stroke across the upper third, 0.60 s), world darkens 20% | Charge loop around the hands | Charge whine rises | — |
| 3. Anticipation | 0.85–0.95 | f51–f57 | Lean back further, palms open | Caster: speed lines toward the muzzle | Aim line brightens and narrows (the "about to fire" cue) | Silence 80 ms before the fire | — |
| 4. Release | 0.95 | f57 | Palms thrust forward (snap in 2 frames) | Caster: FOV +6° kick (the ±6° clamp); shake sustain starts / others: shake by distance (0.3×) | Muzzle flash (small), `Beam_Attack` opens (Out Expo) | Fire crack + low boom | **Tick1**; the finisher is spent |
| 5. Hold | 0.95–1.95 | f57–f117 | Recoil tremble every 6 frames | Caster: steady shake (Forge `Amplitude` 0.6) | Beam body scrolls; hit sparks and smoke at the end point; ground scar along the path | Beam hold loop; per-tick sizzle on a body | Ticks 2–10 every 0.10 s; a caught victim is carried |
| 6. Climax (only if caught) | 1.85 | f111 | — | Victim: camera kick away from the beam | End blast at the victim: shockwave ring + void burst | Heavy boom on Tick10 | Tick10: 0.60 hitstun, knockback 40 / up 10 |
| 7. Aftermath | 1.95–2.25 | f117–f135 | Arms drop, half-step stagger back | Caster: FOV back over 0.3 s | Beam fades (In Expo), smoke tail clears, scorch line on the floor fades over 2 s | Beam tail, smoke hiss | Beam over; recovery runs to 2.70 |
| 8. Return | 2.70 | f162 | Stance | — | Grade back to 0 (caster) | — | Root released |

Rhythm: rising charge, a short silence, the release, then a steady hold. The peak is the release, or Tick10's end blast when someone was caught.

**Interrupted and whiff versions:** interrupted before f57 → the line and charge VFX are destroyed at once on every client (reliable `VfxState` "stop"), finisher refunded. Interrupted during the hold → `BeamFx` stop destroys the clone and the Terrain beam clones draw nothing ([[Forge Recipe - Beam Attack]]). Whiff = the full move with no end blast.

## 6. Camera shots
No `Scriptable` camera for anyone; every change is additive and goes through the one FOV owner ([[Combat Camera]], [[Cinematic Camera for Ultimates]] §3).

| Viewer | Camera | Screen | Why |
|---|---|---|---|
| Caster | Own camera; FOV −5° at charge, +6° at release (all gameplay kicks sum to ±6° or less; reduced motion halves them), sustained shake during the hold | Banner (0.60 s), 20% darken, speed lines, letterbox 6% (thin, under the HUD) | The caster is rooted and can't aim any more, but they must still see a flanker coming |
| Target (anyone in or near the line) | Own camera, untouched until hit; on hit, a kick away from the beam and shake by trauma | **No banner, no darken, no letterbox**: the aim line and the warning tone are the whole message | They need a clear view to dodge. A banner over the target's screen would turn a dodgeable ult into an undodgeable one |
| Onlookers within 60 studs | Own camera; shake 0.3× with distance falloff | Nothing | [[Multiplayer Cinematics and Fairness]] |
| Far | Nothing | Nothing | |

Reduced motion: no FOV kicks, no shake, no speed lines; the banner fades. First person: the caster's banner and darken are skipped.

## 7. Multiplayer fairness and protection windows
| Item | Value |
|---|---|
| Protection | **None.** No i-frames, no armor, no `CinematicUntil`. The caster is the most exposed player on the map for 2.70 s, and that is the price of the beam |
| Control | Nobody loses control except a victim inside the beam (normal hitstun per tick) |
| Telegraph sync | The line is drawn from the server broadcast's aim CFrame, not from the caster's replicated arm pose; late clients draw it immediately with the elapsed time applied, so everyone sees the same line |
| Hit timing | Server ticks at data time; each tick's hit on the victim's client is confirmed, never predicted on the victim's side |
| Group fights | Several targets can be hit by one beam; each target's control budget is its own ([[Crowd Control Diminishing Returns]]). Allies are never hit. In a 3+ fighter fight, the warning tone still plays (it's information, not feedback) |
| Interrupt rules | Any hit on the caster stops everything with the action token; a victim stuck mid-carry is released at once with no Tick10 knockback |
| Exploits | The client can't steer the beam (the aim is locked at cast); the server re-clamps the aim; `VfxState` start/stop is reliable, so a lost packet can't leave a beam drawn; the beam's end point on the client is visual only |

## 8. Styl clip plan (60 fps)
One clip, `ult_umbral_meridian`, 162 frames, Action priority, all six joints (committed, rooted move). Conventions from [[Styl Recipe Book]]; export Baked step 1.

| Frame | Pose | Preset |
|---|---|---|
| 0 | Stance | none |
| 2 | First motion: back foot slides out, hands drawn to the right hip, drop 0.2 studs | none |
| 12 | Charge pose: palms cupped at the hip, torso yaw 35° away, head turned to the target | Wind-up |
| 12–50 | Moving hold: tremble of 1–2° every 4 frames on the shoulders, cloth lag | Hold |
| 54 | Anticipation: torso leans back 8° more, palms open | Wind-up |
| **57** | **Fire**: both palms thrust forward, torso yaw 15° through, front knee braced (snap from f55) | Hit |
| 57–117 | Recoil hold: palms forward, a 2° kick every 6 frames | Hold |
| 117 | Beam end: arms begin to drop | Settle |
| 135 | Half-step stagger back, shoulders slumped | Settle |
| 162 | Stance (`Recovered`) | Smooth |

Markers: `Charge` f2, `Lock` f6 (aim line, warning), `Banner` f6 (caster only), `Anticipate` f51, `Fire` f57, `Tick1`–`Tick10` at f57, 63, 69, 75, 81, 87, 93, 99, 105, 111 (`Tick1` = `Fire`; `hits[k].at × 60`), `BeamEnd` f117, `Recovered` f162. The server never reads these markers; it runs the ticks from data ([[Hit Timing - Markers vs Timers]]). The client uses `Fire` and `BeamEnd` for its own beam on the caster's screen; others use server time. No camera track.

## 9. VFX layers (Forge recipes)
Built on [[Forge Recipe - Beam Attack]] (`Beam_Attack`, already in the void palette) and the other [[Forge Recipe Book]] recipes. Escalation per [[Ultimate VFX Escalation]], kept a full tier above the kit's normal beam skill by **contrast and the telegraph**, not by particle count.

| Step | Hook id | Built from | Notes | Who sees it |
|---|---|---|---|---|
| Charge | `ult_umbral_meridian_charge` | [[Forge Recipe - Charge-up Aura]] `Charge_Loop` (void colours, non-additive dark puffs, additive rim) | `ForgeFx.startLoop` from f2, stopped at f57 or on interrupt | Everyone in range |
| Telegraph | `ult_umbral_meridian_aim` | New: one thin `Beam` (0.25 studs, dashed texture scrolling toward the target, violet body, LightEmission 1) from `Source` to `End` | **Locked layer**: identical at every quality tier and for every cosmetic skin ([[Cosmetic Monetisation for Combat Games]]); brightens and narrows at f51 | Everyone in range, including the target |
| Darken / focus | (screen) | ColorCorrection −20% brightness; speed lines; 6% letterbox | Caster only | Caster |
| Cut-in | (screen) | Banner | One horizontal stroke with the move name, 0.60 s | Caster |
| Release | `ult_umbral_meridian_fire` | [[Forge Recipe - Charge-up Aura]] `Charge_Release` + `Beam_Attack` muzzle flash | Muzzle flash stays small (a character-sized area) | Everyone |
| Beam | `ult_umbral_meridian_beam` | `Beam_Attack` with hold H = 1.0 s written into `EffectDuration`, the streams' `EmitDuration` and the shake's `SustainTime` on the clone | Client raycast moves `End` each frame; the server owns damage | Everyone in range |
| Tick on body | `ult_umbral_meridian_tick` | [[Forge Recipe - Punch Impact Light Variant]] re-coloured (rim → violet) | Only on confirmed ticks, at the victim | Everyone in range |
| End blast | `ult_umbral_meridian_last` | [[Forge Recipe - Shockwave Ring]] `Shockwave_Air` + a void burst (dark puffs, magenta-white rim) | On Tick10 at the victim | Everyone in range |
| Scar | `ult_umbral_meridian_scar` | Decal Mesh strip along the beam path, fades over 2 s | Shows where the beam went (the aftermath read) | Everyone in range |

Budget **[Ours, from the recipe budgets]**: charge about 20 alive + release 17; beam about 35; ticks about 4–5 alive × 9 ≈ 40; end blast ≈ 20; under 150 at the peak. That is inside the skill row (150–250) and well under the ultimate row (≤ 600) ([[VFX Performance Budgets]]). Overdraw is the real cost: keep the Dark beam at ≥ 0.45 base transparency and no wider than 3.4 studs (the Forge note's warning). Low tier drops the scar and the smoke; the aim line and tick sparks never scale.

## 10. SFX layers
The vault has **no beam SFX recipe yet** ([[SFX Recipe Book]] "gaps"). This plan follows that note's suggestion: a hold loop plus a start and an end, built like the charge recipe. File names `mv_umbral_meridian_<role>_<nn>`.

| Event (marker) | Recipe base | Layers | Length | Bus / jitter |
|---|---|---|---|---|
| Charge (`Charge`) | [[SFX Recipe - Charge-up Loop and Release]] bed | Low void drone + inward "suck" | loop to f57 | Combat; loop, no jitter |
| Warning (`Lock`) | Pattern of the warning buzz in [[SFX Recipe - Lightning Crack]] | Dry rising tone, 2D, only for players within 6 studs of the line | 0.4 s | **Defensive**, priority 5, no jitter, never ducked |
| Pre-fire (`Anticipate`) | — | 80 ms of near-silence (the caster's charge bed cuts) | 80 ms | — |
| Fire (`Fire`) | [[SFX Recipe - Charge-up Loop and Release]] release + a crack transient | Transient + boom + sub (caster 2D) | 0.8 s | Combat; release ±3% |
| Hold (`Fire` → `BeamEnd`) | New loop, built like the charge loop | Roaring hiss + low rumble, loudness-normalised about −20 LUFS, true peak under −3 dBFS | 1.0 s loop | Combat; no jitter |
| Tick on body (`Tick1`–`Tick9`) | Short sizzle sweetener | Hiss transient, no sub (ten in a row would mush) | 90 ms | Combat; ±4% |
| End blast (`Tick10`) | [[SFX Recipe - Ground Slam and Crater]] (air variant) | Boom + sub + void "tear" sweetener | 1.2 s | Combat |
| Beam end (`BeamEnd`) | Tail of the hold loop | 0.3 s fade, smoke hiss | 0.4 s | Combat |

Banks: caster 2D (`name`), victim `@3d`, onlookers `@far` (no sub). Roll-off for ultimates 20–40 / 300–600 studs, so the beam is heard across the arena. The warning tone is information and stays even with music and SFX turned down ([[Audio and Visual Cue Redundancy]]).

## 11. Special-moment tier
| Event | Tier | Preset |
|---|---|---|
| Beam catches a target (first confirmed tick) | **T2 Callout** | Caster: a small "CAUGHT"-style callout for under 0.6 s (attacker only); victim: the state reads from the beam on their body, no reward text; onlookers: spark and 3D sound |
| Tick10 end blast | Same T2 moment (one moment per cast, not per tick) | Camera kick on the victim only |
| Beam kills | **T4** (promoted: ultimate finish) | KO presentation per [[KO and Finishing Blow Presentation]]; no taken camera mid-fight for the caster beyond the short T4 killer view |
| Whiff | T0 | — |

Why not T3/T4 on every hit: the beam doesn't end an exchange the way a film does, and the target kept full control. The moment is "that changed the fight" (T2), sent once per cast through [[Combat Moment Event Bus]] (kind `ult_beam_catch`), so ten ticks never fire ten callouts.

## 12. Accessibility
| Item | Treatment |
|---|---|
| Large flashes | **None.** The muzzle flash and end blast are character-sized; the beam is a sustained bright shape, not a flash. Width doesn't pulse (Forge 1.4.5 can't anyway); if a pulse is added later, keep it ≤ 3 Hz ([[Photosensitivity and Motion Settings]]) |
| Beam brightness | Violet body with a thin white-pink core, dark non-additive outer: stays readable against bright skies without blowing out |
| Colour-blind | The aim line is a **dashed, scrolling** shape plus the tone; colour only confirms it ([[Colour-blind Safe Combat]]) |
| Reduced motion | Caster: no FOV kicks, no shake, no speed lines, banner fades. Target: nothing changes (their screen was clean anyway) |
| Audio | The warning has a visual twin (the line) and a caption "Beam incoming" in the caption lane for players within 6 studs |
| Fairness | Effects-off can't hide the telegraph: the aim line is a locked layer |

## 13. QA card
```
Move: ult_umbral_meridian   Build: ___   Tester: ___   Date: ___
Sheet: startup 0.95 (f57), aim line 0.10, ticks 0.95–1.85 every 0.10, beam visual to 1.95, recovery 0.85 from the
last tick (2.70 total), 10 × 2.6% = 26% (28.6% under 25% HP), one scaling step, Unblockable, not Parryable,
Projectile, rooted, interruptible Always, refund before Fire with 6 s relock, one use per awakening
| Row | Expected | 0 | 100 | 250 |
| S1 Hit | Standing target in the line takes 10 ticks = 26% after scaling, carried 6 studs/s, Tick10 knockback 40/10, stun immunity 1.0 s after | | | |
| S2 Block | Blocking target takes the full beam (unblockable); no posture; block VFX not shown | | | |
| S3 Parry | Parry attempt does nothing; parry cooldown spent as a whiff | | | |
| S4 Dodge | Target who starts moving when the line appears is clear before Tick1 at 0/100/250 ms; roll i-frames alone inside the line: hit after they end | | | |
| S5 Whiff | No target: beam plays, no tick VFX, finisher spent, awakening continues, 0.75 s punishable recovery | | | |
| S6 Trade | Caster hit at 0.94: no beam, finisher refunded, 6 s relock; caster hit at 1.30: beam cut, no further ticks, finisher spent | | | |
| S7 Clash | Two beams crossing: no clash (both resolve); two beams on one target: one scaling step each | | | |
| S8 Interrupted | Stun during the charge clears line + charge VFX on all clients at once | | | |
| S9 Hit-stop | Tick hit-stop ≤ 40 ms (light) and doesn't delay later server ticks | | | |
| S10 Wall | Wall at 30 studs: server and client beams both stop at it; a target behind the wall takes nothing | | | |
| S11 Airborne | Airborne target inside the box is hit; jumping over the line: record the result (not a designed answer) | | | |
| S12 NPC | NPC in the line is hit the same way; ally NPC and ally players never hit | | | |
| S13 Death mid-move | Caster dies mid-beam: beam cut on all clients; victim released without Tick10 knockback | | | |
| S14 Respawn/rejoin | Late joiner sees the line or beam drawn from server time; `FinisherUsed` resets on the next awakening | | | |
Extras:
- Aim lock: caster turning the camera after cast doesn't move the line (client and server).
- Pitch clamp ±15°: a crafted aim with pitch 60° is clamped by the server.
- Warning tone only for players within 6 studs of the line; plays on the Defensive bus with music at 0.
- Target's screen: no banner, no darken, no letterbox at any point.
- Victim meter gain ≤ 40 per 2 s; caster gains 0.
- Beam on three targets in a line: each takes its own ticks, each counts one scaling step.
- FlashGate log: 0 large flashes from this move.
```
Expected values come from this sheet before testing ([[Combat QA Test Matrix]]).

## Common mistakes
- Letting the beam track the caster's camera after cast. Then it's a sweeping kill line, not a dodgeable shot.
- A full-screen banner, darken or letterbox on the target's screen. They lose the information they need to dodge.
- Ten ticks with no `scalingGroup`. They scale each other into the 40% floor and spam ten callouts.
- A beam hitbox wider than the visible body. Players who dodged the colour get hit by air.
- Giving the caster armor "because it's an ultimate". A rooted, unarmored caster is the beam's counterplay.
- Using a pale-gold or holy-gold beam. It collides with the stun stars ([[Status Effect VFX Language]]).
- Predicting tick hits on the caster's screen. A dodged beam would still show sparks on the target.

## Checklist
- [ ] Record passes the validator (`startup == hits[1].at`, ten markers at `at × 60`).
- [ ] Aim locked at cast, clamped on the server, never steered.
- [ ] Aim line visible from 0.10 s to every player in range, at every quality tier.
- [ ] Reaction test at 250 ms: a target starting on the line's appearance escapes.
- [ ] Caster rooted, unarmored, interruptible; refund only before `Fire`.
- [ ] Forge beam hold time written on the clone; client raycast stops at walls; `VfxState` reliable.
- [ ] Beam SFX built (hold loop, fire, end) and logged as the SFX Recipe Book gap it fills.
- [ ] Zero large flashes; the target's screen stays clean in every mode.
- [ ] QA card at 0/100/250 ms on two clients.

## Sources
- Vault notes (2026-11-05 values): [[Ultimate and Awakening Meters]], [[Designing a Combat Meter]], [[Move Data Schema]], [[Move Data Schema v2 Proposal]], [[Ultimate Move Staging]], [[Cinematic Camera for Ultimates]], [[Multiplayer Cinematics and Fairness]], [[Styl Recipe Book]], [[Forge Recipe Book]], [[Forge Recipe - Beam Attack]], [[Beam Attacks and Explosions]], [[Ultimate VFX Escalation]], [[SFX Recipe Book]], [[Special Moment Feedback Tiers]], [[Photosensitivity and Motion Settings]], [[Combat QA Test Matrix]], [[Projectiles in Melee PvP]], [[Top 50 Rules]]

Related: [[Ultimate Showcase]] · [[Ultimate Design - Bedrock Hundred]] · [[Ultimate Design - Inkwell Sanctum]] · [[Combat Systems MOC]]
