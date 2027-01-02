---
tags: [breakdown, move-study, tsb, garou, starter, lunge, multi-hit, armor, frame-data, styl-animator, vfx-forge, sfx, qa]
source_confidence: low-medium (role, damage, cooldown, lock-on flurry, block rule, armor and finisher threshold from the TSB Fandom wiki read through the MediaWiki API on 2026-11-05, but that page was last edited in April 2024; one community combo guide; no frame data is published anywhere, so every timing, frame number, hitbox size, VFX and SFX detail here is our reconstruction, to be frame-stepped later)
updated: 2026-11-05
---
# Move Study - Flowing Water

> [!tldr]
> - **What it is:** Hero Hunter's (Garou's) skill-1 **starter** in The Strongest Battlegrounds. A brace, a forward lunge, and on contact a **locked 10-strike chest flurry** that carries both fighters forward, then a launch. 24% HP, 17 s cooldown, basic armor once it lands, a kill animation below 23% HP **[Wiki]**.
> - **Its key rule is the blocked case.** A blocking target isn't locked. They take extra knockback on the final hit, so the attacker gets no combo **[Wiki]**. In our terms, a **hit-confirmed branch**: lunge → (hit) paired flurry, (block) pushback.
> - **What's missing:** startup, lunge distance, flurry spacing, hitbox size and every visual or audio detail. None of it is written down. All timings below are ours (**[Ours]**), and every row marked ⏯ waits on frame-stepping ([[Frame-Stepping Method for Combat Footage]]).
> - **How we'd build it:** two `MoveDef` records (lunge plus confirmed flurry), because schema 1 can't hold a branch. Two attacker clips plus one victim clip in Styl. Five VFX Forge templates. A rapid blunt SFX bank. We scale it to **10.3% raw** to fit our 25–35%-per-opening target.
> - **Top lessons:** (1) count a flurry as **one combo-scaling step**, or the 11 hits use up the whole route; (2) **pushback on block turns a minus move into a safe one**, so a starter needs small pushback; (3) cap total hit-stop across the flurry.

Revised 2026-11-05: feint window changed from 0–0.25 to 0–0.15 (closes 0.25 s before the 0.40 hit, the lockout in [[Choosing Parry and Feint Values for Roblox]]); `Feint` marker moved from frame 15 to 9.
Revised 2026-11-05: markers moved to the vault vocabulary ([[Markers for Hitboxes and VFX]]): hit markers are the data's `hits[i].marker` with Value = hit index, and `Launch` is retired. Lunge record: `Catch` → `Hit` (Value `1`). Flurry record: the launch strike is `Hit10` (Value `10`) after `Hit1`…`Hit9`. Clip A's lunge-start cue `Launch` → `Travel` (Value `"12"`, studs). MoveDef, Styl markers, VFX trail toggle and SFX table updated to match.

Labels: **[Wiki]** TSB Fandom via MediaWiki API, 2026-11-05 · **[Guide]** community guide · **[Ours]** our reconstruction or design · **⏯** needs frame-stepping · **[Conflict]** sources disagree.

## 1. Source sweep (what exists)

| Source | What it gives | Reliability |
|---|---|---|
| TSB wiki, Hero Hunter page (parsed 2026-11-05; last revision 2024-04-27) | Description, 24%, 17 s, block rule, armor, finisher at 23%, "can hit ragdolled players if timed", "useless if blocked" con, Siphon heal 33% on a Flowing Water kill | Medium for rules, **stale** for numbers (two years of patches since) |
| TSB wiki, Brutal Demon page | Says Flowing Water (and Hunter's Grasp) **don't start a combo** on a blocking or standing opponent, unlike Brutal Demon's unblockables | Medium |
| TSB wiki, no `Flowing Water` page; `Tech` page is empty; the wiki has about 18 content pages | Nothing more | n/a |
| ItemLevel, full Garou combo guide | Calls it a **guardbreak** starter used when Garou attacks first; jump-cancel juggles after it and after Lethal Whirlwind Stream | Low-medium |
| Patch notes | None found that name Flowing Water (web search 2026-11-05; the in-game update log and Discord weren't reachable) | Gap |
| Wiki GIFs (`Flowing Water.gif`, `Streamingballs.gif`, `Waterflow.gif`, finisher GIFs) | The only visual record found. **Not downloaded or watched** | ⏯ later |
| YouTube / Gemini | Unavailable today | ⏯ later |

[Conflict] The guide's "guardbreak" against the wiki's "block → extra knockback, no combo". Our reading: it **bypasses the block for damage purposes** (the wiki's Pros list says the kit has seven block-bypassing skills) but **doesn't lock a blocker**. Check when frame-stepping.

## 2. Reconstruction

### Purpose and role
- **Primary role: starter** ([[Move Roles and Counterplay]]). Secondary: short gap-closer (the lunge). It sits in a kit where every skill grants armor on landing, which is the identity rule in [[Kit Structures in TSB JJS and Deepwoken]].
- **Kit job:** the "I attack first" opener. Most Garou routes need him to commit first **[Guide]**, and Flowing Water is the main tool for that. It also works mid-combo on ragdolled or airborne targets **[Wiki]**, so it doubles as a juggle extender (jump → Flowing Water).

### Inputs
| Input | Value | Source |
|---|---|---|
| Key | Skill 1 (TSB uses number keys / touch buttons) | [[The Strongest Battlegrounds Combat Breakdown]] |
| Direction | Lunges along facing; the lock carries both in the facing direction | [Wiki] |
| Variants | None documented. Air use against ragdolled targets is timing, not a variant | [Wiki] |
| Hold / charge | None documented | [Wiki] |

### Frame data (seconds; our numbers for our build)

| Phase | TSB evidence | Our value | Confidence |
|---|---|---|---|
| Startup (brace) | "braces before lunging" | **0.40** (frame 24 at 60 fps) | ⏯ Ours |
| Active (lunge travel) | "lunging forward" | **0.40–0.60**, about 12 studs at 60 studs/s, stops on contact | ⏯ Ours (wiki: "limited range") |
| On confirm: flurry | 10 chest strikes, pushed along, then launch | 9 strikes at 0.10 s spacing, then the launch (10th) at 1.10 s into the flurry clip | ⏯ Ours |
| Recovery on whiff | Not written | **0.55** after the lunge ends | ⏯ Ours |
| Recovery on block | "more knockback on the final hit" | **0.45**; defender pushed 8 studs | ⏯ Ours |
| Recovery after launch | Not written | **0.35** | ⏯ Ours |
| Advantage after launch | Guide routes jump straight after it | launch hitstun 0.9 − 0.35 = **+0.55** (dash or jump follow-up) | Ours |
| Armor | "Grants basic armor" when landed | Hyper armor across the whole flurry (0.00–1.10 of the flurry record) | [Wiki] for the rule; window is ours |

### Damage, posture, stun
| Item | TSB | Ours |
|---|---|---|
| Damage | 24% total | Catch 1.0 + 9 × 0.7 + launch 3.0 = **10.3% raw**, counted as **one scaling step** |
| Posture (blocked) | n/a (TSB has no posture bar) | 12 on the catch; the flurry never starts on a blocker |
| Stun | Locked for the flurry | Catch hitstun 0.6, flurry 0.35 per strike (each refreshes), launch 0.9 airborne |
| Kill bonus | Siphon heals 33%; finisher below 23% | Leave the heal (snowballs in duels). Keep a cosmetic finisher ([[KO and Finishing Blow Presentation]]) |

### Hitbox shape and reach
- Lunge: a **Box 5 × 6 × 5 studs swept along the travel path** (Blockcast per step), as Sable's Gale Step does ([[Hitbox Design]], [[Hitboxes vs Hurtboxes and Reach]]). maxRange 12. ⏯ Reach unverified.
- Flurry: no new hitbox on the locked target. Damage goes straight to the locked victim. The wiki notes the kit's base moves **hit bystanders during their animations** **[Wiki, Pros]**, so give each strike a small **Sphere radius 3** in front to catch a third player. Follow our team rules ([[Friendly Fire and AoE Rules]], [[Team Fights and Outnumbered Combat]]).
- Hits ragdolled or airborne targets: tag `HitsAirborne`.

### Cancels
- TSB: none documented (no feint system).
- Ours: feint until 0.15 s (hit − 0.25 s, the vault feint lockout) at the shared feint cooldown ([[Feint and Mix-up Design Across Games]]). Automatic transfer into the flurry on confirm. The flurry itself can't be cancelled. After the launch, dash or jump cancel from +0.35 s ([[Input Buffering Cancels and Feints]]).

### Counterplay (the contract)
| Field | Value |
|---|---|
| Tell | Brace pose (sink, fists chambered) from t = 0; a wind swirl at the feet; an inhale or cloth-snap SFX |
| Answer | **Block** (no lock, pushed away); side-dash (it lunges straight); parry on arrival in your game; interrupt during the 0.40 s brace |
| Punish | Whiff: 0.55 s stuck after the slide. Block: −0.20 net after pushback in our numbers |
| Escape | TSB evasive (ragdoll cancel) is the general combo escape ([[The Strongest Battlegrounds Combat Breakdown]]). Whether it works **during** the lock isn't written ⏯. Ours: no escape during the flurry; the launch is escapable |
| Weakness | Short range; no use against a blocker; armor only after it lands |

### Animation beats ([[Anticipation Contact Follow-through]], [[Anime Holds and Limited Animation on R6]])
| Beat | What (ours; ⏯ verify against footage) |
|---|---|
| Anticipation | Hips drop, torso coils, both fists pulled to the hip: a "spring" silhouette. Moving hold for 8 frames |
| Contact 1 (catch) | Full extension, lead palm or fist in the chest; victim snaps into the lock pose |
| Flurry | Alternating straight punches at chest height; torso twists ±15° per strike; both characters slide forward together. On R6 the torso sells it; the arms smear ([[Posing and Silhouette on R6]]) |
| Launch anticipation | One-beat pull-back (8 frames), the clearest pose in the move |
| Contact 2 (launch) | Rising strike; 6-frame hold on contact |
| Follow-through | Arm stays extended, weight forward, then settle into stance; a cancel is allowed from the hold's end |

### VFX layers, in order (all ⏯, our design)
1. **Brace:** ground dust swirl and a faint ring at the feet; 2–3 rising streaks. The kit's wiki styling is blue (#0097f5), and the M1 is described as "water jabs" **[Wiki]**. So a water or flow palette is a fair reading, but nothing written describes this move's effects.
2. **Lunge:** speed lines plus arm trails ([[Dash and Movement Trails]]).
3. **Catch:** small flash at the chest.
4. **Flurry:** per strike a tiny flash and 2 sparks, plus a looping **multi-fist afterimage** mesh or flipbook in front of the attacker (the anime "many fists" convention; [[Sakuga Techniques Glossary for Game Animators]]).
5. **Launch:** heavy punch impact (flash, burst, sparks, light, ring, impact frame, ground dust) at 1.3× the [[Forge Worked Example - Full Punch Impact]] template.
6. **Finisher (≤ threshold):** separate cinematic, out of scope.

### SFX layers (ours, per [[Hit Sound Layering Recipes]])
Brace cloth-snap and breath → lunge whoosh → catch blunt thud → 9 rapid short thuds (round-robin, short tails) → launch heavy blunt hit with a small sub → body fall when the victim lands.

### Camera
- Attacker: FOV punch −3° on the lunge; **one** low continuous rumble during the flurry instead of nine separate kicks; shake and hit-stop on the launch ([[Camera Shake]], [[Combat Camera]]).
- Victim: the same rumble at half amplitude. No cinematic cut; it isn't an ultimate.
- TSB camera behaviour for this move isn't documented ⏯.

### UI feedback
- Combo counter and one aggregated damage number for the flurry, not 11 popups ([[Damage Numbers and Hit Indicators]]).
- Attacker **armor indicator** (a short outline pulse while armored) so the victim's teammates know their M1s won't interrupt ([[Combat HUD Design]]).
- Skill-1 cooldown on the HUD, 15 s ([[Cooldown and Status Display]]).

## 3. Build it in our stack

### MoveDef records (schema 1, untested sketch)

Schema 1 has no "on confirm" branch, so the move is split into two records. The lunge cancels into the flurry only on hit, and the runner fires that cancel automatically (a sheet-only rule). This is the same pattern as Sable's Still Air, which uses two clips ([[Move Sheet Template]]).

```lua
--!strict
-- ServerStorage.Combat.TestKits (study record; UNTESTED; MoveDef from Move Data Schema, schema 1)
local MoveTypes = require("./MoveTypes")

local study_tsb_flowing_water: MoveTypes.MoveDef = {
	id = "study_tsb_flowing_water",
	name = "Flowing Water (study)",
	schema = 1,
	anim = { id = "rbxassetid://0", speed = 1 },         -- placeholder; clip study_tsb_flowing_water
	startup = 0.4,                                       -- == hits[1].at
	recovery = { hit = 0.1, block = 0.45, whiff = 0.55 },-- hit value unused: auto-cancel into the flurry
	cooldown = 15,
	cost = { stamina = 0 },
	maxRange = 12,
	tags = { "Feintable", "HitsAirborne", "Melee", "Parryable" },
	hits = {
		{
			marker = "Hit", at = 0.4,                         -- single-hit record: `Hit`, Value "1"
			shape = { kind = "Box", size = { x = 5, y = 6, z = 5 }, offset = { x = 0, y = 0, z = -2.5 } },
			damage = 1, posture = 12, hitstun = 0.6, blockstun = 0.25,
			knockback = { strength = 0, up = 0 },             -- on hit the lock takes over; block pushback is sheet-only
			hooks = { vfx = "study_tsb_flowing_water_catch", sfx = "blunt_light" },
		},
	},
	cancels = {
		{ into = { "study_tsb_flowing_water_flurry" }, window = { from = 0.4, to = 0.62 }, onlyOnHit = true },
	},
	windows = { feint = { from = 0, to = 0.15 } },
}

local function strike(i: number): MoveTypes.HitEvent
	return {
		marker = `Hit{i}`, at = i / 10,                      -- clip marker Value = `{i}`
		shape = { kind = "Sphere", radius = 3, offset = { x = 0, y = 0, z = -2.5 } },
		damage = 0.7, posture = 0, hitstun = 0.35, blockstun = 0,
		knockback = { strength = 0, up = 0 },
		hooks = { vfx = "study_tsb_flowing_water_flurry", sfx = "blunt_rapid" },
	}
end
-- The exporter writes the nine strikes out literally; the helper is for reading only.

local study_tsb_flowing_water_flurry: MoveTypes.MoveDef = {
	id = "study_tsb_flowing_water_flurry",
	name = "Flowing Water - flurry (study)",
	schema = 1,
	anim = { id = "rbxassetid://0", speed = 1 },         -- attacker clip; victim clip is sheet-only
	startup = 0.1,
	recovery = { hit = 0.35, block = 0.35, whiff = 0.35 },
	cooldown = 0,                                        -- shares the parent's cooldown
	cost = { stamina = 0 },
	maxRange = 4,
	tags = { "HitsAirborne", "HyperArmor", "Melee" },
	hits = {
		strike(1), strike(2), strike(3), strike(4), strike(5), strike(6), strike(7), strike(8), strike(9),
		{
			marker = "Hit10", at = 1.1,                      -- the launcher is hit 10 (Value "10"); no `Launch` marker
			shape = { kind = "Sphere", radius = 3.5, offset = { x = 0, y = 0, z = -2.5 } },
			damage = 3, posture = 0, hitstun = 0.9, blockstun = 0,
			knockback = { strength = 45, up = 25 },
			hooks = { vfx = "study_tsb_flowing_water_launch", sfx = "blunt_heavy" },
		},
	},
	cancels = {},
	windows = { armor = { from = 0, to = 1.1 } },
}
```

**Sheet-only fields (no schema 1 slot):** `autoCancel = true` on the confirm cancel; `pairedVictimClip = study_tsb_flowing_water_flurry_victim`; drag both roots forward at 8 studs/s during the flurry (server `LinearVelocity`, [[Root Motion vs Velocity in Roblox]]); block pushback 8 studs; `scalingGroup = "flowing_water"` so all 11 hits count as one step ([[Combo Scaling Resets and Air Combos]]); hit-stop budget; the brace `Windup`, lunge `Travel` and `Recover` marker times; budget inputs (reliability 0.8, followUp yes, onBlock −0.20, whiff 0.55). **Candidates for schema 2:** `branch.onConfirm`, `scalingGroup`, `pushbackOnBlock`, `paired`.

### Styl Animator plan (60 fps; [[Styl Worked Example - 3-Hit R6 M1 Chain]], [[Styl Workflow - Ability with VFX]])

**Clip A `study_tsb_flowing_water`** (70 frames, Action priority; key RootJoint, Neck, both shoulders, plus both hips for the lunge).
| Frame | Pose | Preset |
|---|---|---|
| 0 | Stance | none |
| 3 | First motion: hips start to sink (something moves on frame 1–3) | none |
| 14 | Brace: deep crouch, fists at the hip, torso coiled away | Wind-up |
| 22 | Moving hold (copy of 14, 2° more coil) | Hold |
| **24** | Lunge start: explosive extension, lead arm out | Hit |
| 30 | Mid-lunge: body flat, arm extended | Snappy |
| 36 | Lunge end (active ends, 0.60) | Hold |
| 50 | Whiff overshoot: stumble forward | Settle |
| 70 | Stance | none |

Markers: `Windup` 0, `Feint` 9 (0.15, window end), `Hit` **24** (Value `1`; = `hits[1].marker`, ceil(0.40 × 60)), `Travel` 24 (Value `"12"`), `ActiveEnd` 36, `Recover` 69. On confirm the server stops clip A and starts clip B. Fade 0.03 s.

**Clip B `study_tsb_flowing_water_flurry`** (96 frames, Action2 so walking and M1 tracks can't override it).
| Frame | Pose | Preset |
|---|---|---|
| 0 | Catch pose (copy of A 24) | none |
| 3, 9, 15 … 51 | Strike wind-ups, alternating arms, torso ±15° | Snappy |
| **6, 12, 18, 24, 30, 36, 42, 48, 54** | Strike contacts | Hit |
| 62 | Launch anticipation: pull back, sink | Wind-up |
| **66** | Launch contact: rising strike | Hit |
| 72 | Hold | Hold |
| 87 | Recovery (can act, 1.45 s) | Settle |
| 96 | Stance | none |

Markers: `Hit1`…`Hit9` on 6…54 (Values `1`…`9`), `Hit10` 66 (Value `10`, the launch), `CanAct` 87. Each matches its `hits[i].marker` and `at` within ±1 frame. **Clip C `study_tsb_flowing_water_flurry_victim`**: same 96 frames; a flinch on each strike frame plus 2 (alternate left and right; [[Directional Hit Reactions on R6]]); launch pose at 66. Align the victim by a server weld or CFrame offset ([[Paired Grab Animations]], [[Grab System Architecture]]).

Gotchas: retiming moves keys, not markers ([[Styl Keyframing and Timeline]]); export Baked step 1; publish titles exactly as the ids, group as creator ([[Styl Exporting and Publishing]]).

### VFX Forge template plan ([[Forge Worked Example - Full Punch Impact]], v1.4.5 rules)
| Template (hook id) | Layers | Notes |
|---|---|---|
| `study_tsb_flowing_water_brace` | Dust swirl ParticleEmitter (`EmitCount 8`), foot ring Part Mesh (Out Expo scale, 0.3 s), 3 rising streaks | Emitted on `Windup`; must not hide the brace pose ([[VFX Timing and Layering]]) |
| `study_tsb_flowing_water_lunge` | Speed-line particles locked to Root, arm Trails enabled by game code from `Travel` to `ActiveEnd` | Forge 1.4.5 never disables Trails; toggle them in code ([[VFX Forge Gotchas and Version Differences]]) |
| `study_tsb_flowing_water_catch` | Flash (`EmitCount 1`, 0.06 s), Burst (`EmitCount 2`) | 0.7× resize of `Punch_Impact` without ring, rocks or screen flash |
| `study_tsb_flowing_water_flurry` | Flash (`EmitCount 1`), Sparks (`EmitCount 2`); separate looping afterimage Decal Mesh flipbook (6 frames) from 0 to 54 | Per-strike cost ≤ 4 particles ([[VFX Performance Budgets]]) |
| `study_tsb_flowing_water_launch` | Full `Punch_Impact` at 1.3× (Resize) and 0.9× (Retime): flash, burst, sparks with TimeScale freeze, light (`ResetOnFinish false`), ring, impact frame, rocks, shake; ScreenFlash for attacker and victim only | Keep the three Spin attributes on the root, or the screen flash is skipped in 1.4.5 |

### SFX layer list ([[Hit Sound Layering Recipes]], [[Weapon Class Sound Sets]])
| Event (marker) | Layers | Length |
|---|---|---|
| Brace (`Windup`) | Cloth snap + short inhale (no voice line) | 200 ms |
| Lunge (`Travel`) | Light whoosh, sharp start | 150 ms |
| Catch (`Hit`, clip A) | Blunt: knuckle click + leather body | 120 ms |
| Flurry (`Hit1..9`) | Blunt light: click + short leather; 5 variants round-robin, tails under 80 ms, pitch rising about 1 semitone across the string | 80 ms each |
| Launch (`Hit10`) | Blunt heavy: crack + low punch + **small sub (60 Hz, 150 ms)** + cloth tail | 450 ms |
| Victim lands | Body fall, two hits | 300 ms |
Voice cap: flurry sounds share one voice slot with steal-oldest ([[Combat Mix and Priority]]).

### QA card ([[Combat QA Test Matrix]])
```
Move: study_tsb_flowing_water (+ _flurry)   Build: ___   Tester: ___   Date: ___
Sheet: startup 0.40, lunge 0.40–0.60, recovery hit→flurry / block 0.45 / whiff 0.55, flurry 9 × 0.7 + launch 3.0, armor during flurry, cooldown 15
| Row | Expected | 0 | 100 | 250 |
| S1 Hit | Catch locks; 11 hits; 10.3% raw as ONE scaling step; victim launched +0.55 | | | |
| S2 Block | No lock; 12 posture; defender pushed 8 studs; attacker −0.20 net | | | |
| S3 Parry | Lunge stopped at catch; attacker staggered; no flurry | | | |
| S4 Dodge | Lunge passes through i-frames; no lock after i-frames end mid-travel? (decide) | | | |
| S5 Whiff | 0.55 s slide; no catch VFX/SFX | | | |
| S6 Trade | Catch vs M1 on the same tick follows the trade rule | | | |
| S7 Clash | n/a (not clash-tagged) | | | |
| S8 Interrupted | Hit during brace: no lunge, cooldown refund rule applied; hit during flurry: armor holds, no interrupt | | | |
| S9 Hit-stop | Total flurry stop ≤ 0.14 s per 0.6 s; server timers not extended | | | |
| S10 Wall | Drag into a wall stops the slide; no clip-through; launch becomes a wall bounce once | | | |
| S11 Airborne | Catch connects on a ragdolled/airborne target; flurry plays in air without falling through the floor | | | |
| S12 NPC | Same lock and drag on a dummy and a mob | | | |
| S13 Death mid-move | Victim dies on strike 5: flurry ends, finisher rule applies; attacker dies: victim released | | | |
| S14 Respawn/rejoin | Second use after respawn identical; victim leaving mid-lock releases attacker | | | |
Extra: third player in the flurry sphere takes strike damage per team rules; victim escape attempt during the lock is rejected.
```

## Common mistakes
- Scaling every flurry strike separately. Eleven hits at ×0.92 reach the 40% floor and leave the rest of the route worthless.
- Big pushback on block on a "punishable" starter. The defender can't reach the attacker, so the move is safe in practice.
- Ten camera shakes and ten hit-stops in the flurry. It feels laggy, and the total hit-stop goes over budget ([[Hit-Stop and Impact Frames]]).
- Running the flurry's victim motion on the victim's client. Drag and lock belong on the server, with network ownership handled as a grab ([[Grab System Architecture]]).
- Treating the 2024 wiki numbers as current. TSB patches often; the page is two years old.
- Copying 24% damage into a parry-centric game ([[Power Budget and Kit Balancing]]).
- Animating the flurry before checking that the paired victim clip lines up at R6 scale.

## Checklist
- [ ] Wiki GIFs and current footage frame-stepped: brace length, lunge distance, strike count and spacing, launch angle, block knockback ⏯
- [ ] Both records pass the validator; `startup == hits[1].at`; markers match clips A, B and C
- [ ] Flurry counted as one scaling step; route damage inside 25–35%
- [ ] On-block result punishable after pushback (measured on the dummy)
- [ ] Armor window shown to all players
- [ ] Flurry hit-stop and camera under budget; one aggregated damage number
- [ ] QA card run at 0/100/250 ms, including wall, airborne and death-mid-lock rows

## Sources
- TSB Wiki (Fandom, MediaWiki API, 2026-11-05): [Hero Hunter](https://the-strongest-battlegrounds.fandom.com/wiki/Hero_Hunter) (revision of 2024-04-27) · [Brutal Demon](https://the-strongest-battlegrounds.fandom.com/wiki/Brutal_Demon) (blocking note) · search for "Flowing Water" (two hits) · no `Flowing_Water` page
- ItemLevel: [The Strongest Battlegrounds: Full Garou Combo Guide](https://itemlevel.net/the-strongest-battlegrounds-full-garou-combo-guide/) (starter role, jump juggles)
- Patch notes: none found naming the move (web search 2026-11-05)
- Vault: [[Kit Structures in TSB JJS and Deepwoken]] · [[Move Roles and Counterplay]] · [[Power Budget and Kit Balancing]] · [[The Strongest Battlegrounds Combat Breakdown]]

Related: [[Move Study Template]] · [[Move Study - Fire Blade]] · [[New Move Production Workflow]] · [[Move Data Schema]] · [[Move Sheet Template]] · [[Game Breakdowns MOC]]
