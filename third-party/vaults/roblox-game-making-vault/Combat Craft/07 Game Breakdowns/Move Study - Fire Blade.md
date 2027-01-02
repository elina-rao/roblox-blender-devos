---
tags: [breakdown, move-study, deepwoken, flamecharm, mantra, guard-break, burn, weapon-slam, frame-data, styl-animator, vfx-forge, sfx, qa]
source_confidence: medium (damage, scaling, posture, windup, cooldown, Ether, level-5 guard break, burn rules, feint rules and telegraph colour from the Deepwoken Fandom wiki and its Version History pages, read through the MediaWiki API on 2026-11-05; dated patch lines from 2023 to 2026; windup conflict 0.7 s vs 0.65 s unresolved; hitbox size, active frames and every visual and audio detail are not written anywhere and are our reconstruction, to be frame-stepped later)
updated: 2026-11-05
---
# Move Study - Fire Blade

> [!tldr]
> - **What it is:** a 3-star **Flamecharm combat mantra** in Deepwoken. The caster coats their weapon in flame and slams it down in front of them. Base damage 18/21/24/27/30 by level (2.75 Flamecharm scaling), 18 posture, **0.7 s windup**, 0.1 s endlag, 10 s cooldown, 60 Ether, applies **Burn**. At **level 5 it becomes an instant guard break** with an **orange** guard-break glyph, for +20 Ether **[Wiki, Patch]**.
> - **Role:** a slow, loud, reactable **heavy punish / guard-break threat**. It is also the game's textbook **feint bait**: the wiki names it as a mantra whose obvious startup makes cancels work **[Wiki]**.
> - **Patch history is unusually rich:** windup 0.77 → 0.65 s (Nov 2023), guard break at level 5 (Aug 2023), 0.1 s endlag added (Jan 2024), animation cleans up on feint (Aug 2024), extra Ether for the guard-break tier (Feb 2025), **VFX reworked (Jun 2025)**. Footage from before June 2025 shows the old look.
> - **How we'd build it:** one `MoveDef` (`study_dw_fire_blade`) plus a guard-break tier variant, a 72-frame sword clip with a moving hold and a `Commit` marker, six VFX templates (glyph, ignite, hold, swing, hit, plus the shared burn status), a fire-sweetened heavy slam SFX stack, and a QA card.
> - **On block:** levels 1–4 are punishable (blockstun 0.25, block recovery 0.55: −0.30 s even meaty); the level-5 guard-break tier is not blockable at all.
> - **Top lessons:** (1) **one move, two answers**: the glyph changes the correct defence from block to parry or dodge, so the tell must change with it; (2) a long windup **must be cancellable and look identical when cancelled**, or the bluff is dead; (3) status-on-hit (Burn) and a mana cost have **no slot in schema 1**.

Revised 2026-11-05: blockstun 0.35 → 0.25 and recovery block/whiff 0.35/0.45 → 0.55/0.60, so the base tier is punishable on block even when meaty (it was 0.00 s); the guard-break tier stays exempt. Issue found by [[Frame Advantage and Pressure in Roblox Combat]].
Revised 2026-11-05: feint window changed from 0–0.55 to 0–0.45 (closes 0.25 s before the 0.70 hit, the lockout in [[Choosing Parry and Feint Values for Roblox]] and [[Top 50 Rules]]); `Commit` marker moved from frame 33 to 27 and the QA feint cases to 0.40 / 0.50.

Labels: **[Wiki]** Deepwoken Fandom (Flamecharm, Status Effects, Combat Mechanics, Mantras), MediaWiki API, 2026-11-05 · **[Patch]** official notes mirrored on the wiki's Version History pages (date given) · **[Guide]** community sites · **[Ours]** · **⏯** needs frame-stepping · **[Conflict]**.

## 1. Source sweep

| Source | What it gives | Reliability |
|---|---|---|
| Wiki, Flamecharm (the `Fire Blade` page redirects here) | Description, damage per level, scaling 2.75, posture 18 / guard break at level 5, +20 Ether at level 5 that can't be reduced, windup 0.7 s, cooldown 10 s, PvE multiplier 9.18×, breaks destructible terrain, Vibrant Gem (more destruction), Starkindred variant (launch up, plume of flame), Reversal Spark restores the normal version | Medium-high |
| Wiki, Combat Mechanics | Guard-break telegraph list: Fire Blade at level 5, **orange**. Tags: parry yes, block no, dodge yes. Mantra feint = M2 during windup, no Ether refund. Hitting a caster nullifies the mantra's hitbox though the animation continues. Parrying physical mantras interrupts them | Medium-high |
| Wiki, Mantras | Cancelling keeps the mantra off cooldown but spends the Ether; Fire Blade is a named example of a startup that baits well. Level 5 makes it an instant guard break. Level costs | Medium-high |
| Wiki, Status Effects (Burn) | 3.33 per tick with 5 Flamecharm scaling, 2.4 ticks/s, disables base passive regen, put out by rolling, sliding, water or rain, 2 s burn immunity after, no re-application while burning, flammable objects | Medium-high |
| Version History 2023–2026 | Dated changes (table below) | High for "it changed"; values as written then |
| ItemLevel Flamecharm tier list | S tier: flashy, combos well, applies burn, easy to get | Low |
| Pocket Tactics mantra list | B tier (search snippet only) | Low; [Conflict] with ItemLevel |
| Wiki GIF `Fire Blade.gif`, YouTube showcases | Not watched today | ⏯ |

### Patch timeline [Patch]
| Date | Change |
|---|---|
| 2 Jan 2023 | Starkindred variant damage lowered |
| 3 Jan 2023 | Starkindred variant no longer executes |
| 27 Mar 2023 | Fixed size modifiers only growing the visuals |
| 19 Jun 2023 | Reversal Spark forces the default version on Starkindred |
| 25 Aug 2023 | **Blockbreaks at level 5** |
| 6 Oct 2023 | Base damage and scaling increased |
| 3 Nov 2023 | **Windup 0.77 → 0.65 s** |
| 24 Nov 2023 | Hitbox size scaling reduced |
| 5 Jan 2024 | Base AoE increased; AoE scaling from modifiers removed |
| 26 Jan 2024 | **0.1 s endlag added** |
| 16 Aug 2024 | Animation cleans up on feint or cancel |
| 23 Nov 2024 | All mantra windups and cancels made more responsive (global) |
| 22 Feb 2025 | Guard-breaking mantras cost more Ether at max level (Fire Blade included) |
| 17 May 2025 | Logstones no longer extend the VFX duration |
| 9 Jun 2025 | **VFX reworked** (with Flame Leap, Relentless Flames, Ash Slam) |
| 14 Jul 2025 | Fixed VFX lingering after a feint |
| Jul–Oct 2025, Jun 2026 | Starkindred-variant fixes (no air use, higher launch, leeway after a jump, counts as a mantra) |

[Conflict] Windup: the wiki says **0.7 s**, the last dated patch line says **0.65 s** (Nov 2023). No later line found. Possibly an unlisted change or rounding. We use 0.70 for our build (safer to react to) and flag it.

## 2. Reconstruction

### Purpose and role
- **Primary role: ender / heavy punish** at levels 1–4: 18 posture is a big bite. Close to a full bar, if the vault's "base posture 20" is the same unit, which isn't certain ([[Deepwoken Parry Feint and Posture Numbers]]).
- **At level 5: guard-break threat.** It is the Flamecharm player's answer to a turtle, and the vault's mix-up rule needs one move that beats block ([[Move Roles and Counterplay]]).
- **Secondary: feint bait.** Loud startup, cancel with M2, keep the cooldown ([[Deepwoken Mantra Casting Animation]]).
- Fits Flamecharm's identity: hits in front of the caster, roots the caster, burns ([[Deepwoken Mantra VFX Language]], [[Element Themes]]).

### Inputs
| Input | Value | Source |
|---|---|---|
| Cast | Mantra hotbar key | [Wiki] |
| Cancel | M2 during windup (Ether spent, no cooldown) | [Wiki] |
| From an M1 | Cast during the weapon pull-back to feint the swing into the mantra | [Wiki] |
| Variant | Starkindred wings: upward launch, then a plume of flame after a long windup; Reversal Spark turns it off | [Wiki, Patch] |
| Modifiers | Vibrant Gem (more terrain destruction); size modifiers no longer scale the AoE (Jan 2024) | [Wiki, Patch] |

### Frame data
| Phase | Deepwoken | Our build | Confidence |
|---|---|---|---|
| Windup (startup) | 0.7 s [Wiki] / 0.65 s [Patch Nov 2023] | **0.70** (frame 42) | [Conflict] |
| Active | Not written | **0.70–0.78** | ⏯ Ours |
| Endlag | 0.1 s [Patch Jan 2024] | hit **0.20** / block **0.55** / whiff **0.60** | Ours: we want whiff ≥ 0.4 s ([[Move Roles and Counterplay]]); the 0.1 s value only works with Deepwoken's parry economy. Block recovery matches the default heavy row ([[Combat Balancing Numbers]]) so a blocked L1–4 cast is punishable (see On block below) |
| Blockstun (L1–4) | Not written | **0.25** | Ours: default heavy blockstun |
| Cooldown | 10 s, starts on cast; not on cancel | **10 s**; feint keeps it ready | [Wiki] |
| Feint window | Whole windup | **0.00–0.45** (closes 0.25 s before contact, the vault feint lockout) | Ours ([[Choosing Parry and Feint Values for Roblox]]) |
| Guard-break stun (level 5, blocked) | 1.05 s game-wide | 1.0 s (your game-wide value) | [Wiki] via [[Deepwoken Parry Feint and Posture Numbers]] |

**On block (decision 2026-11-05): levels 1–4 are punishable, level 5 is not.** The base tier is a slow heavy punish whose listed answers include block, so it follows the heavy rule in [[Combat Balancing Numbers]] and [[Frame Advantage and Pressure in Roblox Combat]]: `blockstun − recovery ≤ −(fastest M1 0.18 + 0.05)` in the meaty case. The old 0.35 blockstun against 0.35 block recovery gave **0.00 s** when it connected on its last active frame (−0.08 s on the first), so a blocked Fire Blade was safe. With blockstun 0.25 and block recovery 0.55 it is **−0.38 s** (first active frame) and **−0.30 s** (meaty): a buffered 0.18 s M1 punishes it either way. It is still not reaction-punishable at 100 ms (that needs about 0.63 s), which is fine for a move whose bait value comes from the feint. The **guard-break tier** is exempt (the CI check skips `guardBreak` moves): blocking it is the wrong answer, and the defender eats the 1.0 s guard-break stun instead. Schema 1 has no `class` field and stores recovery per outcome, so the heavy check in [[Combat Balancing Numbers]] must be applied to this row by hand (or keyed on a `Heavy` tag) using `recovery.block`.

### Damage, posture, stun, status
| Item | Deepwoken | Ours |
|---|---|---|
| Damage | `base × (1 + 2.75/1000 × Flamecharm investment)`; base 18 → 30 by level | **13% HP** flat (ranked uses equalised stats; [[Kit Structures in TSB JJS and Deepwoken]]) |
| Posture (blocked) | 18 (L1–4); guard break (L5) | **40** of 100 base tier; **GuardBreak** tag on the upgraded tier |
| Hitstun | Not written | 0.6 s; small push (12 strength, 4 up) |
| Burn | 3.33/tick × 2.4/s, scales 5 per Flamecharm point; regen off; roll/slide/water puts it out; 2 s immunity after; no refresh while burning | Our status table: `burn` 1 dmg / 0.4 s for 4 s, no stacking, extinguished by dodge roll ([[Status Effects]]) |
| Cost | 60 Ether, +20 at level 5 | Schema 1 has only stamina: **gap** |
| Terrain | Breaks destructible terrain on hit | Optional destruction hook ([[Destructible Environments Architecture]]) |

### Hitbox shape and reach
- Deepwoken: an AoE in front of the caster. Base AoE increased in Jan 2024 and no longer scales with modifiers **[Patch]**. Size not published ⏯.
- Ours: a **Box 7 × 6 × 9 studs, centre 4.5 studs ahead**, sampled 3 times across 0.70–0.78 ([[Hitbox Design]]). maxRange 9. Generous on purpose: it's slow and reactable.

### Cancels
- Into: none after release (it's a cash-out).
- Out of: M1 pull-back → Fire Blade (a feint the defender must read) **[Wiki]**. In your game, an M1 into Fire Blade inside the M1's feint window ([[Input Buffering Cancels and Feints]]). Deepwoken's March 2026 change lowers mantra posture damage when cast during weapon endlag instead of blocking the cast **[Patch]**. That's a neat anti-movestack rule to copy.

### Counterplay
| Field | Value |
|---|---|
| Tell | Weapon rises and ignites from about t = 0.2; roar or crackle SFX; level 5 adds the **orange glyph and outline** at t = 0 [Wiki] |
| Answer (L1–4) | **Block** (heavy posture), **parry**, roll or side-step out of the frontal AoE, **hit the caster during the windup** (stun nullifies the hitbox) [Wiki] |
| Answer (L5) | **Parry or dodge; don't block** (glyph tags: parry yes, block no, dodge yes) [Wiki] |
| Punish | Whiff: 0.60 s in ours. Block (L1–4): −0.30 s even meaty, so a buffered M1 punishes it. In Deepwoken the 0.1 s endlag makes the punish mostly the parry reward itself |
| After a hit | Roll or slide to put out the burn (costs your roll; 2 s burn immunity) [Wiki] |
| Bluff layer | Respect the startup, and they cancel and hit you during your answer. The defender's counter-read is to wait and punish the Ether spent |

### Animation beats ([[Heavy and Critical Attacks]], [[Deepwoken Mantra Casting Animation]])
Archetype: **weapon-coat slam** (raise, ignite, overhead slam).
| Beat | What (⏯ verify; the VFX changed in June 2025) |
|---|---|
| Anticipation | Weight back, weapon lifts overhead; the flames build along the blade |
| Hold | Moving hold at the top (the coil): 0.2 s, identical whether or not it will be cancelled |
| Contact | Overhead slam to the ground in front; blade bites the floor |
| Follow-through | Short impact hold, blade pulled up, back to stance; legs planted the whole time (Flamecharm roots the caster) |

### VFX layers, in order (our design; ⏯ footage after June 2025)
1. **Glyph (L5 only):** orange guard-break glyph plus a matching character outline; game-wide shape, element colour ([[Deepwoken Mantra VFX Language]], [[Color and Value for Readable VFX]]).
2. **Ignite:** flame wraps the blade from guard to tip; ember sparks; warm light ramps up.
3. **Hold:** flame intensity grows; heat shimmer is optional and off on low settings.
4. **Swing:** fire slash arc following the blade path ([[Slash and Arc VFX]]).
5. **Hit:** orange-white flash, flame plume or burst, ground crack ring, ember sparks, rock debris, scorch decal, light pop, camera shake.
6. **Burn (victim):** persistent body fire for the status duration ([[Persistent Body VFX on R6]], [[Status Effect VFX Language]]).

### SFX layers
Ignite roar or crackle (loud on purpose: it's the bait) → heavy blade whoosh → slam: blade crack + fire "whump" + sub + crackle and debris tail → level-5 guard-break stinger on a blocked hit → quiet burn crackle loop on the victim ([[Hit Sound Layering Recipes]], [[Deepwoken Combat Audio and UI Cues]]).

### Camera
Shake on impact with distance falloff for everyone nearby; no cinematic, no FOV change for the caster (it's a stationary slam). Deepwoken's own camera on this move isn't documented ⏯.

### UI feedback
- Ether drain on the caster's bar (60 or 80); the mantra slot goes on a 10 s cooldown only if it released.
- Victim: posture bar jump on block (big), or a guard-break flash and stun on level 5; Burn status icon with a timer ([[Health and Posture Bars - Implementation]], [[Cooldown and Status Display]]).
- Feint: the caster's feint cooldown indicator ticks; nothing for the defender. The cancel should look like a dud, not a hit ([[Combat HUDs Compared]]).

## 3. Build it in our stack

### MoveDef record (schema 1, untested sketch)
```lua
--!strict
-- ServerStorage.Combat.TestKits (study record; UNTESTED; MoveDef from Move Data Schema, schema 1)
local MoveTypes = require("./MoveTypes")

local study_dw_fire_blade: MoveTypes.MoveDef = {
	id = "study_dw_fire_blade",
	name = "Fire Blade (study)",
	schema = 1,
	anim = { id = "rbxassetid://0", speed = 1 },          -- placeholder; clip study_dw_fire_blade
	startup = 0.7,                                        -- == hits[1].at; wiki 0.7, patch 0.65 (conflict)
	recovery = { hit = 0.2, block = 0.55, whiff = 0.6 }, -- block: −0.30 s meaty, punishable (heavy rule)
	cooldown = 10,
	cost = { stamina = 0 },                               -- Ether 60 is sheet-only (no schema slot)
	maxRange = 9,
	tags = { "Feintable", "Melee", "Parryable" },         -- upgraded tier adds "GuardBreak"
	hits = {
		{
			marker = "Hit", at = 0.7,
			shape = { kind = "Box", size = { x = 7, y = 6, z = 9 }, offset = { x = 0, y = 0, z = -4.5 } },
			damage = 13, posture = 40, hitstun = 0.6, blockstun = 0.25,
			knockback = { strength = 12, up = 4 },
			hooks = { vfx = "study_dw_fire_blade_hit", sfx = "fire_blade_slam" },
		},
	},
	cancels = {},
	windows = { feint = { from = 0, to = 0.45 } },
}
```

**Upgraded tier** (`study_dw_fire_blade_gb`, a separate generated row): `tags` adds `GuardBreak`; posture unused; hooks add `study_dw_fire_blade_glyph` on a `Glyph` marker at 0.0; sheet cost +20 Ether.
**Sheet-only fields:** `cost.ether = 60` (80 upgraded); `onHit.status = { id = "burn", duration = 4 }`; `feintCost = "resource, not cooldown"`; `rootsCaster = true` (walk speed 0 from 0.0 to 0.9); `destroysTerrain = true`; active-sample count 3; the `Ignite`, `Commit` and `CanAct` marker times. **Candidates for schema 2:** `cost.ether`, `HitEvent.status`, `casterMovement`, per-tier rows.

### Styl Animator plan (60 fps, 72 frames, Action priority; [[Styl Workflow - Ability with VFX]], [[Swords and Katanas]], [[Weapon Rigging on R6]])
| Frame | Pose | Preset |
|---|---|---|
| 0 | Sword stance | none |
| 3 | First motion: weight shifts back, sword tip dips | none |
| 12 | Sword rising past the shoulder; torso opening | Wind-up |
| 24 | Overhead peak: sword above the head, torso arched back, front foot planted | Wind-up |
| 34 | Moving hold (copy of 24, 3° further back): the coil | Hold |
| 38 | Strike in-between: sword at 45° coming down, torso folding | Snappy |
| **42** | Contact: blade on the ground ahead, torso folded, knees bent | Hit |
| 47 | Impact hold (copy of 42) | Hold |
| 54 | Recovery start: blade lifts (can act, 0.90 s) | Settle |
| 72 | Stance | none |

Key the sword handle weld track, RootJoint, Neck, both shoulders and **both hips** (the planted, rooted stance is part of the read). Markers: `Glyph` 0 (upgraded tier only), `Ignite` 12 (Value `blade`), `Commit` 27 (feint window closes, 0.45), `Swoosh` 37, `Hit` **42**, `CanAct` 54. A cancel stops the track with a 0.1 s fade and destroys the ignite VFX at once: Deepwoken had to patch lingering feint VFX twice **[Patch]**. Export Baked step 1 ([[Styl Exporting and Publishing]]); check `Hit` after any retime ([[Styl Limitations and Gotchas]]).

### VFX Forge template plan (v1.4.5; [[Forge Worked Example - Full Punch Impact]], [[Workflow - Slash Arc in VFX Forge]])
| Template (hook id) | Layers | Notes |
|---|---|---|
| `study_dw_fire_blade_glyph` | Billboard glyph (Decal Mesh flipbook, orange, 0.5 s) | Outline is a `Highlight` set by game code, not Forge ([[API Facts Checked]]) |
| `study_dw_fire_blade_ignite` | Blade fire ParticleEmitters on 3 attachments along the blade (flame flipbook, `EmitCount 6` each, staggered `EmitDelay 0 / 0.04 / 0.08`), embers, PointLight with a Tween Property (`_START_VALUE 0`, `_END_VALUE 4`, `ResetOnFinish false`) | Emitted on `Ignite`; parented to the weapon, so particles follow it |
| `study_dw_fire_blade_hold` | A continuous blade-flame emitter **enabled by game code** from `Ignite` to `Hit` | 1.4.5 has no enable/disable API (v2 does): toggle `Enabled` yourself, and clear it on cancel ([[VFX Forge v2 Upgrade Guide]]) |
| `study_dw_fire_blade_swing` | Fire slash arc Part Mesh (crescent, Out Expo scale, In Quad fade, 0.15 s) | From `Swoosh`; mesh from [[Mesh Recipes - Crescent Slash Swirl Ring Dome Spike]] |
| `study_dw_fire_blade_hit` | Flash (`EmitCount 1`), flame burst flipbook (`EmitCount 3`), ember Sparks (`EmitCount 14`, Front), light pop, ground crack ring Part Mesh, rocks (Shockwave, folder `Debris`, `FilterTag VfxIgnore`), scorch Decal Mesh fading over 3 s, camera shake (`Falloff 50`) | Spin attributes on the root; no ScreenFlash (no full-screen flash for a non-ultimate) |
| `burn_status` (shared) | Body fire on Torso and arms, looped by the status system | Owned by [[Status Effects]], not by this move; one burn visual per victim ([[Combining Status Effects Without Clutter]]) |
Budget: hit template ≤ 40 particles at peak; low-detail tier drops embers and scorch ([[Graphics Quality and VFX Scaling]]).

### SFX layer list ([[Hit Sound Layering Recipes]])
| Event (marker) | Layers | Length |
|---|---|---|
| Ignite (`Ignite`) | Torch whoosh + rising roar + crackle bed (the fire sweetener shared by all our fire moves) | 600 ms |
| Swing (`Swoosh`) | Heavy medium-sword whoosh pitched down 3 semitones + fire "fwoom" | 300 ms |
| Hit on body (`Hit`) | Blade bite transient + **fire whump** + **sub 50 Hz, 250 ms** + crackle/debris tail | 900 ms |
| Hit on block (L1–4) | Clang + fire whump, **no flesh** | 600 ms |
| Guard break (upgraded tier) | Game-wide guard-break stinger (clang + crack + boom); never pitch-randomised | 800 ms |
| Burn loop (victim) | Quiet crackle, 2D for the victim, 3D for others | loop |
| Cancel | Ignite sound cut with a 50 ms fade; no "fizzle" sting (it would tell the defender it was a feint) | — |

### QA card ([[Combat QA Test Matrix]])
```
Move: study_dw_fire_blade (+ _gb)   Build: ___   Tester: ___   Date: ___
Sheet: startup 0.70, active 0.70–0.78, recovery 0.20 / 0.55 / 0.60, blockstun 0.25, 13% + burn, posture 40, feint 0–0.45, cooldown 10, GB tier
| Row | Expected | 0 | 100 | 250 |
| S1 Hit | 13% after scaling; burn applied once; 0.6 hitstun; small push | | | |
| S2 Block | 40 posture, 0.25 blockstun; buffered 0.18 s M1 punishes (first and last active frame); GB tier: guard broken, 1.0 s stun, posture reset | | | |
| S3 Parry | Caster interrupted; no burn; ignite VFX cleared | | | |
| S4 Dodge | Roll through the active window takes nothing; late roll gets hit | | | |
| S5 Whiff | 0.60 s recovery; hit VFX/SFX not played; cooldown spent | | | |
| S6 Trade | M1 landing on the caster at 0.68 cancels the hitbox (stun nullifies the mantra) | | | |
| S7 Clash | Decide: two Fire Blades on the same tick clash or both hit | | | |
| S8 Interrupted | Hit in windup: no damage, cooldown kept, cost spent, VFX gone at once | | | |
| S9 Hit-stop | 0.07 s stop on hit; no server timer drift | | | |
| S10 Wall | Victim against a wall: no extra bounce; terrain hook breaks only tagged parts | | | |
| S11 Airborne | Airborne victim in the box takes the hit; caster can't cast in the air | | | |
| S12 NPC | Burn ticks on NPCs; destruction on NPC-only maps | | | |
| S13 Death mid-move | Caster dies at 0.5: no hit, VFX cleared; victim dies burning: burn stops | | | |
| S14 Respawn/rejoin | Burn cleared on respawn; cooldown state correct | | | |
Extra: feint at 0.40 (allowed), at 0.50 (rejected); feint VFX gone on all clients; burn put out by roll, then 2 s immunity.
```

## Common mistakes
- Glyph on the upgraded tier but the same windup sound and pose on both tiers. The **answer** changes (block → don't block), so at least one tell has to change too.
- VFX that linger after a feint. Deepwoken patched this twice; it gives the bluff away.
- Copying 0.1 s endlag into a game where parry doesn't reset the turn. Whiffs become free.
- Blockstun equal to block recovery on a heavy: safe on block when it connects meaty, so blocking has no reward.
- Letting size modifiers grow the visuals but not the hitbox (or the other way round). Deepwoken fixed exactly this in Mar 2023, then removed AoE scaling.
- Burn that refreshes on every hit, or stacks. Deepwoken refuses re-application while burning.
- Assuming the wiki windup is current. It disagrees with the last dated patch line.
- Studying pre-June-2025 footage for the VFX.

## Checklist
- [ ] Windup measured in-game after the latest patch; conflict resolved ⏯
- [ ] Hitbox size and active window frame-stepped ⏯
- [ ] Current VFX layers (post Jun 2025) and SFX layers frame-stepped and listened to ⏯
- [ ] Base and guard-break tiers have distinct tells
- [ ] Base tier punishable on block in the meaty case (`blockstun − recovery.block ≤ −0.23`)
- [ ] Feint clears VFX and SFX on all clients; cooldown kept, resource spent
- [ ] Burn: one source, no refresh, cleared by dodge, immunity window
- [x] Schema 2 proposal for `cost.ether` and `HitEvent.status` filed ([[Move Data Schema v2 Proposal]], awaiting decision)
- [ ] QA card run at 0/100/250 ms

## Sources
- Deepwoken Wiki (Fandom, MediaWiki API, 2026-11-05): [Flamecharm](https://deepwoken.fandom.com/wiki/Flamecharm) (Fire Blade infobox) · [Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (telegraphs, stun nulls mantra hitboxes, mantra feinting) · [Mantras](https://deepwoken.fandom.com/wiki/Mantras) (cancelling, levels, level-5 guard breaks) · [Status Effects](https://deepwoken.fandom.com/wiki/Status_Effects) (Burn)
- Version History (official notes mirrored on the wiki): [2023](https://deepwoken.fandom.com/wiki/Version_History/2023) · [2024](https://deepwoken.fandom.com/wiki/Version_History/2024) · [2025](https://deepwoken.fandom.com/wiki/Version_History/2025) · [2026](https://deepwoken.fandom.com/wiki/Version_History/2026)
- Guides: [ItemLevel Flamecharm tier list](https://itemlevel.net/deepwoken-best-flamecharm-tier-list/) (S tier) · [Pocket Tactics mantras](https://www.pockettactics.com/deepwoken/mantra) (B tier, search snippet only)
- Vault: [[Deepwoken Mantra Casting Animation]] · [[Deepwoken Mantra VFX Language]] · [[Deepwoken Parry Feint and Posture Numbers]] · [[Deepwoken Combat Audio and UI Cues]] · [[Kit Structures in TSB JJS and Deepwoken]]

Related: [[Move Study Template]] · [[Move Study - Flowing Water]] · [[New Move Production Workflow]] · [[Move Data Schema]] · [[Deepwoken Combat Breakdown]] · [[Game Breakdowns MOC]]
