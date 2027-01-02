---
tags: [combat, ultimate, domain, awakening, buff-zone, environment-swap, move-design, move-data, styl-animator, vfx-forge, sfx, qa, showcase]
source_confidence: rule-of-thumb (design synthesis from vault notes as revised 2026-11-05; JJS domain structure from the vault's frame-stepped breakdown; every number is ours and a starting value; nothing built, run or playtested)
updated: 2026-11-05
---
# Ultimate Design - Inkwell Sanctum

> [!tldr]
> - **What it is:** the ink sage kit's **awakening, shaped as a JJS-style domain**. A 0.8 s protected hand-sign intro, a 0-damage push at `Seal`, then a short ink wipe that swaps the surroundings (sky, fog, floor overlay) to a monochrome ink-and-paper world inside a **28-stud radius**. For 25 s the caster deals **×1.20 damage to targets inside the zone while standing in it**. It is a buff zone, never a kill: no sure-hit, no lock, nobody's camera is taken.
> - **Numbers [Ours]:** activation = full bar (100). Intro i-frames 0–0.80 s, caster action-locked to 1.45 s and **hittable from 0.80 s**. Heal 10% at 0.80 s. Posture regen −25% for the duration. The per-opening ceiling (35%) still applies on top of the buff.
> - **Counterplay:** pressure denies the cast (no activation in stun), hit the caster during the 0.65 s reveal, **walk out** (the edge is a visible ink ring, about 1.75 s to cross at walk speed), out-wait it, or cast your own domain (both collapse). Block, parry and dodge work as normal inside.
> - **Fairness rule:** the swap is **visual only**. Collision and query geometry never change, and reserved status colours stay saturated (the monochrome comes from the environment assets, not a ColorCorrection grade).
> - **Tier:** T3 Spotlight on activation (no camera). One large flash (the 0.15 s blackout) goes through FlashGate, with a fog-dissolve fallback.

Revised 2026-11-05: the schema-2 candidates (`zone`, `ult`) are now in the Ultimate fields section of [[Move Data Schema v2 Proposal]]; `env` stays out of that table as a cosmetic hook id.

Labels: **[Ours]** · **[Vault]** · **[Observed]** frame-stepped footage in the vault · **[Unverified]**. Part of [[Ultimate Showcase]].

## 1. Role and identity
| Field | Value |
|---|---|
| Kit | Ink sage (calligraphy-brush fighter). Palette: ink black (10,10,14), warm paper (240,228,205), ink grey (90,88,85). **No hue at all.** The kit's identity is value contrast, so it avoids every reserved signal and every parry-colour candidate by construction |
| Role | **Area control / pressure amplifier** (primary). Secondary: a comeback tool, because the meter fills faster for the trailing player ([[Designing a Combat Meter]]) |
| Ultimate kind | Domain / field ([[Ultimate Move Staging]]): a 1–1.5 s cut-in plus a transition, then a gameplay state on the player's own camera |
| Identity rule | "The ground is mine." The domain changes **where** the fight is good for the caster, not **whether** the opponent can play. The 2D motif is **brush ink**: a brush-stroke banner, then an ink-splash wipe |
| Fantasy | The sage signs a seal, slams a palm on the floor, and the world bleeds into a hanging ink scroll |

## 2. Meter cost and gating
Climax meter per [[Designing a Combat Meter]] **[Vault]**: 100 points, 0.8 / 1.2 per 1% HP, catch-up ×(1 + 1.0 × deficit), parry +8 / block +2 / perfect dodge +4, kill fills it, caps 25 per event and 40 per 2 s, decay 5/s after 8 s quiet, becomes the timer, no gain while active.

| Rule | Value |
|---|---|
| Shape | **This is the awakening.** It replaces the default "two skill swaps + one finisher" package in [[Ultimate and Awakening Meters]]: the zone is the kit change, and there is no separate finisher |
| Activation | Full bar; a **no-argument, rate-limited** request ([[Designing a Combat Meter]] §8); grounded; not stunned, grabbed, ragdolled or in `CinematicUntil`. `Meter.activate` turns the bar into the 25 s timer (`cfg.activeDuration` = zone duration, so the HUD bar and the zone end together) |
| Intro | 0.80 s with full i-frames (invincible, not intangible: hits "ting", [[Invincibility Types]]), camera kept, heal **10% max HP at 0.80 s** (the default) |
| What it buys (two purchases) | (1) Damage ×1.20 against targets inside the zone while the caster is inside ([[Status Effects]] "Damage buff", strongest wins, cap 1.5). (2) The 10% heal. Nothing else: no armor, no stun immunity, no cooldown haste. [[Designing a Combat Meter]] allows two purchases per awakening |
| What it gives up | Posture regen −25% (the default); the zone is **anchored** at the cast point, so the buff stays behind if the fight moves; the caster is hittable during the reveal |
| Ends | Timer (25 s), caster death, caster leaving the server, or a domain clash. Leaving the radius doesn't end it, it just switches the buff off |
| Power check | A full route of 25–35% becomes 30–42% before the per-opening ceiling; with the 35% ceiling kept, OTK goes from 3–4 to about 2.5–3.5 inside the zone, inside the "OTK with ultimate 2–3" band in [[Power Budget and Kit Balancing]]. The buff mainly upgrades short routes and pokes |

## 3. Counterplay
| Field | Value |
|---|---|
| Tell | The awakened meter is visible on the nameplate at ≥ 75% ([[Cooldown and Status Display]]); the hand-sign pose from f2 and the ink converging at the palms; the banner announces it to everyone inside the radius |
| What beats it | **Deny the cast** with pressure (activation is refused in stun, grab and ragdoll; it can't be used as a combo escape). **Hit the caster from 0.80 s to 1.45 s**: the i-frames are over and the caster is still action-locked (a free hit on a reveal you can see coming). **Leave**: the edge is a bold ink ring on the floor and a dome rim in the air; walking out takes about 1.75 s from the centre (28 studs at 16 studs/s), less with a dash. **Drag the fight**: the zone doesn't follow the caster. **Out-wait** 25 s. **Domain clash**: another domain cast inside the radius collapses both zones (both casters keep the heal, both lose the buff) |
| What still works inside | Everything: block, parry, dodge, throws, bursts. Defence windows are untouched; only the caster's outgoing damage changes |
| Confirmed before presentation | The banner, wipe and environment swap start from the server's activation broadcast, never from the client's key press |
| Damage cap | The activation push deals **0** (it can't KO, [[Ultimate and Awakening Meters]]); the zone deals nothing by itself. The ≤ 30% ult cap is met trivially; the per-opening 25–35% ceiling caps the buff's effect |
| Answer-matrix row | Deny ✓ · Punish reveal ✓ · Leave ✓ · Clash ✓ · Out-wait ✓ · Normal defence ✓ |

## 4. MoveDef record
The activation is one record. Its only hit is the 0-damage push at `Seal`, which also satisfies the validator's `startup == hits[1].at` rule.

```lua
--!strict
-- ReplicatedStorage/Combat/MoveData/Moves.luau (excerpt). Schema 1 per Move Data Schema. UNTESTED design record.
ult_inkwell_sanctum = {
	id = "ult_inkwell_sanctum",
	name = "Inkwell Sanctum",
	schema = 1,
	anim = { id = "rbxassetid://0", speed = 1 },             -- placeholder; registry key in v2
	startup = 0.80,                                          -- Seal, == hits[1].at (f48)
	recovery = { hit = 0.65, block = 0.65, whiff = 0.65 },   -- caster action-locked to 1.45 (end of the blackout)
	cooldown = 0,                                            -- gated by the meter (activation = full bar)
	cost = { stamina = 0 },
	maxRange = 0,                                            -- centred on the caster; no aim
	tags = { "Unblockable" },                                -- the push goes through guard; not Parryable
	hits = {
		{
			marker = "Seal", at = 0.80,
			shape = { kind = "Sphere", radius = 8, offset = { x = 0, y = 0, z = 0 } },
			damage = 0, posture = 0, hitstun = 0.20, blockstun = 0,
			knockback = { strength = 22, up = 4 },            -- clears space; no wall splat (sheet-only flag)
			hooks = { vfx = "ult_inkwell_sanctum_seal", sfx = "ult_inkwell_sanctum_seal" },
		},
	},
	cancels = {},
	windows = { iframes = { from = 0, to = 0.80 } },         -- intro protection (≤ 1 s rule)
},
```

**Fields from [[Move Data Schema v2 Proposal]] this needs:**
- `tier = 4`.
- `windows.invuln = { { from = 0, to = 0.80, vs = { "Strike", "Throw", "Projectile" }, intangible = false } }`, replacing `windows.iframes` (breaking change in the proposal).
- `interruptible = "Never"` for 0–0.80 is covered by the invuln window; after `Seal` the zone is committed, so a hit stuns the caster but doesn't cancel the zone. Whether that is `"Startup"` (default) plus a "committed after hit 1" rule or a new value needs a decision.
- `HitEvent.status = { id = "domain_mark", duration = 0 }` is **not** used: the buff is on the caster and depends on positions, so a status on hit is the wrong tool.

**Schema-2 fields (now in [[Move Data Schema v2 Proposal#Ultimate fields (proposed 2026-11-05)|the proposal's Ultimate fields section]]):**
- `zone = { radius = 28, duration = 25, anchor = "CastPosition", casterDealtMult = 1.20, appliesWhen = "CasterAndTargetInside", clash = "CollapseBoth", maxPerArea = 1 }`. The validator checks `casterDealtMult ≤ 1.5` (the status cap) and `duration == meter.activeDuration`.
- `ult = { slot = "Awakening", replacesDefaultKit = true, heal = 0.10, postureRegenMult = 0.75 }`. Today these live as constants in the awakening server sketch.
- `env = { preset = "inkwell", swap = "BlackoutAt", swapAt = 1.30, restore = 0.6 }`: cosmetic, so arguably a hook id rather than balance data (the proposal's "terrain destruction" decision has the same shape: prefer a hook). **Not in the proposal:** its Ultimate fields section leaves `env` out as a cosmetic hook id.

**Sheet-only for now:** zone radius, duration, multiplier, clash rule, the no-wall-splat flag on the push, the timeline below.

## 5. Beat sheet
Times from the server's activation (t = 0). JJS model ([[TSB Awakenings and JJS Domains Shot Breakdown]] **[Observed]**: startup 0.5–0.75 s, banner about 1.0–1.25 s, transition 2–4 s), compressed to fit our 0.8 s protected intro and a duel pace.

| Beat | t (s) | Frame | Animation | Camera | VFX / screen | SFX | Server |
|---|---|---|---|---|---|---|---|
| 0. Activation | 0.00 | f0 | Snap into the first hand sign | Player camera, unchanged | Ink tendrils converge at the palms | Brush-stroke swish, music cuts out | Meter → timer; `IFrameUntil = 0.80`, `ActionLockUntil = 1.45`; broadcast `(preset, caster, anchor, seed, serverTime)` |
| 1. Banner | 0.05–0.85 | f3–f51 | Second sign (f24), held with small breathing motion | Unchanged | Brush-stroke banner (move name split at both ends, 25% screen height, upper third), slide in 0.10 s, out 0.10 s; for the caster and players inside the radius | Low gong swell | — |
| 2. Seal | 0.80 | f48 | Palm slams the floor (snap), knees bent | Caster only: FOV −3° punch | Ink shockwave ring (black, paper inner edge), dome rim rises | Slam crack + sub | **Push** (0 dmg, sphere 8 studs); heal 10%; zone created (`DomainUntil = 25.0`, anchor fixed); buff live from now |
| 3. Wipe | 0.85–1.30 | f51–f78 | Hold the slam pose | Unchanged | Ink splashes scale in from the screen edges (players inside only) | Rising "ink rush" | Caster i-frames over: **hittable** |
| 4. Blackout | 1.30–1.45 | f78–f87 | — | Unchanged | Full ink cover (9 frames); **the environment swaps here** | 150 ms near-silence | — |
| 5. Reveal | 1.45–1.75 | f87–f105 | Settle into the domain stance | Unchanged | Ink drains off-screen; a short desaturation (Saturation −0.6 → 0 over 0.3 s) | T3 sting + domain ambience starts | Caster free to act at 1.45 |
| 6. State | 1.75–25.0 | — | Normal kit | Player camera | Monochrome sky, fog and floor overlay inside; boundary ring loop; falling paper flakes | Domain ambience loop; music swap | Damage ×1.20 when both inside; posture regen −25% |
| 7. Fade | 25.0–25.6 | — | — | Unchanged | Ink dissolves outward from the centre over 0.6 s (no blackout) | Reverse swell | Zone gone; `LightingLocked` released, environment restored |

Rhythm: sign, sign, **slam** (the peak), short cover, reveal sting, then calm. One peak, at `Seal`.

**Interrupt and failure versions:** a hit during 0–0.80 → "ting", no effect (invincible). Caster dies or leaves during 0–1.45 → the zone is created only if `Seal` has passed; restore every client at once either way. Activation request while stunned → refused, meter kept, no VFX (nothing was shown).

## 6. Camera shots
**No camera is ever taken**, for anyone ([[Multiplayer Cinematics and Fairness]]: never take an onlooker's camera; a domain keeps the player camera, [[Ultimate Move Staging]]).

| Viewer | Camera | Screen |
|---|---|---|
| Caster | Own camera; FOV −3° punch at `Seal` | Banner, wipe, blackout, reveal; then the domain environment |
| Players inside the radius (opponents included) | Own camera; small shake at `Seal` within 12 studs (trauma 0.2) | Banner, wipe, blackout, reveal; then the domain environment |
| Players outside | Own camera; shake 0.3× with distance falloff | No banner, no wipe. They see the dome rim rise and the ink-world interior through it (the floor overlay and ring are world-space; the sky swap is local to players inside) |
| Players crossing the edge later | Own camera | Sky and fog fade over 0.3 s as they cross (no blackout); the ring is the visual edge |

Reduced motion: banner fades instead of sliding; the wipe becomes a 0.4 s fog dissolve; no FOV punch, no shake.

## 7. Multiplayer fairness and protection windows
| Item | Value |
|---|---|
| Protection | Caster only: full i-frames 0–0.80 s (inside the ≤ 1 s intro rule in [[Ultimate and Awakening Meters]]). Nobody else is protected or locked |
| Control | Everyone keeps control except the caster (action-locked to 1.45). The 0.15 s blackout covers the screens of everyone inside equally, and the caster can't act during it |
| Geometry | **Visual only.** The floor overlay is `CanCollide`, `CanQuery` and `CanTouch` false; no props, walls or height changes. Hitboxes, raycasts and movement see the same world as before |
| Buff check | At hit time, on the server: `dist(casterRoot, anchor) ≤ 28` and `dist(targetRoot, anchor) ≤ 28` (target position after the usual rewind). The edge has no hysteresis on the server; the client shows the ring 0.5 studs inside the true edge so that "I was outside" never looks wrong |
| One per area | A second domain cast within 28 studs of an active anchor → **clash**: both zones collapse at once (0.6 s dissolve), both casters keep their awakened timers and heals, neither gets a buff. Prevents stacked buffs and gives domain kits a mirror answer |
| Group fights | The buff applies against every hostile inside; a three-way fight inside one domain is fine (it's a state, not a moment). Team-mates of the caster get **no** buff |
| Late join / streaming | A client receiving the state late (or streaming the anchor in) skips the banner and wipe and fades the environment in over 0.3 s if it's inside |
| Restore | Every client restores exactly what it changed (sky, fog, ambient, floor overlay, music) on end, clash, caster death or leaving, its own death, or leaving the radius; then releases `LightingLocked` and the region switcher re-applies over 0.6 s ([[Arena Lighting Presets]]) |
| Exploits | Activation has no arguments; the anchor is the server's root position; the multiplier lives in server data; the environment is cosmetic, so an exploiter deleting it gains only a normal-looking world |

## 8. Styl clip plan (60 fps)
One clip, `ult_inkwell_sanctum`, 90 frames, Action priority, all six joints (the caster is locked). Conventions from [[Styl Recipe Book]]: Constant blocking, then Auto + Apply + M, presets per key, Baked step 1. Hand signs are held poses on stepped keys ([[Anime Holds and Limited Animation on R6]]). On R6 the fingers don't exist, so the sign reads from the **forearm angles and the torso** ([[Posing and Silhouette on R6]]).

| Frame | Pose | Preset |
|---|---|---|
| 0 | Stance | none |
| 2 | First motion: hands come together in front of the chest | none |
| 10 | Sign 1: forearms crossed at the chest, elbows out, torso upright, chin down | Snappy |
| 22 | Sign 1 moving hold (2° drift) | Hold |
| 24 | Sign 2: one hand raised to the face, the other flat at the navel, torso yaw 15° | Snappy |
| 40 | Sign 2 moving hold with breathing (RootJoint drop ±0.03 studs) | Hold |
| 46 | Anticipation: drop 0.25 studs, the slam hand lifted overhead | Wind-up |
| **48** | **Seal**: palm flat on the floor in front, front knee deep, torso pitched 30° forward (legs-IK so the feet don't sink) | Hit |
| 60 | Seal hold (copy of 48, nudged 2°) | Hold |
| 75 | Rising: torso up, palm lifting | Settle |
| 87 | Domain stance: brush hand forward, weight back (`Recovered`) | Smooth |
| 90 | Same (tail) | none |

Markers: `Charge` f2 (ink converge), `Banner` f3, `Sign` f10, `Sign` f24 (Value 2), `Seal` f48 (= `hits[1].marker`, 48/60 = 0.80), `Wipe` f51, `Swap` f78, `Reveal` f87, `Recovered` f87. Only the caster's client uses the markers for its own cosmetics; every other client schedules banner, wipe, swap and reveal from the server start time, so the screens inside the zone cover and uncover together ([[Client-side VFX Replication Pattern]]). No camera track.

## 9. VFX layers (Forge recipes and environment)
Escalation per [[Ultimate VFX Escalation]] (darken → focus → cut-in → charge → release → blast → aftermath → dissipation), with the environment swap hidden behind full cover. All Forge pieces are clones of [[Forge Recipe Book]] recipes, recoloured to ink tokens (non-additive black, LightEmission 0; paper-white inner edges only).

| Step | Hook id | Built from | Notes | Who sees it |
|---|---|---|---|---|
| Charge | `ult_inkwell_sanctum_charge` | [[Forge Recipe - Charge-up Aura]] `Charge_Loop`, recoloured: black non-additive puffs + paper rim | `startLoop` at f2, stopped at f48 | Everyone in range |
| Cut-in | (screen) | Banner | Brush-stroke strip, 12° tilt, move name split at both ends, 0.80 s; pooled | Caster + players inside |
| Seal blast | `ult_inkwell_sanctum_seal` | [[Forge Recipe - Shockwave Ring]] `Shockwave_Ground` ×2 (0.08 s apart; black ring, paper inner edge) + ink splash cards | At the anchor | Everyone in range |
| Dome rim | `ult_inkwell_sanctum_dome` | Mesh VFX hemisphere (Part + SpecialMesh, scale 0 → 28 studs in 0.5 s, Out Expo; transparency to 0.85, [[Mesh VFX]]) | Ends as a faint ink film at the edge | Everyone |
| Wipe | (screen) | Ink-splash ImageLabels scaling in from the edges ([[Ultimate VFX Escalation]] "black ink wipe") | 0.85–1.30, then full cover to 1.45 | Players inside |
| Swap (during cover) | (client) | Sky to a paper-white gradient with ink-wash clouds; fog to ink grey; `Ambient`/`OutdoorAmbient` lowered; floor overlay of ink-wash decals on non-colliding parts within 28 studs | Set `LightingLocked`, record every value changed | Players inside |
| Reveal | (screen) | ColorCorrection Saturation −0.6 → 0 over 0.3 s | The only grade in the move, and short | Players inside |
| Boundary | `ult_inkwell_sanctum_ring` | Looped ConstantVFX: a brush-ring Decal Mesh on the floor at r = 27.5 and slow ink wisps rising (`ForgeFx.startLoop`, Rate ≤ 100/s for mobile) | Must read from outside and inside | Everyone in range |
| Ambient | `ult_inkwell_sanctum_ambient` | Looped paper-flake emitter (non-additive, about 20 alive) | Signals "rules changed" without strobing | Players inside |
| Dissipation | `ult_inkwell_sanctum_fade` | Ink dissolve outward (decal transparency tweens) | 0.6 s; then restore | Everyone in range |

**Why no monochrome grade in the state:** a ColorCorrection grade colours the whole 3D view, so a desaturated domain would also mute the reserved red armor rim, the pale-gold stun stars and the parry spark **[Unverified for Highlight outlines: check in Studio]**. Make the *environment* monochrome (sky, fog, floor overlay) and keep the grade neutral, so every status colour keeps its saturation ([[Status Effect VFX Language]], [[Colour-blind Safe Combat]]). The same reason keeps the reveal's desaturation to 0.3 s.

Budget **[Ours]**: activation peak about 60 particles (charge 20, rings 2, splash cards, dust); state about 40–60 alive (ring wisps + flakes), inside the aura row (≤ 80 alive) rather than the ultimate burst row ([[VFX Performance Budgets]]). Low tier drops the flakes and the floor overlay detail; the ring never scales (it's the zone's telegraph).

## 10. SFX layers
From [[SFX Recipe Book]] recipes; file names `mv_inkwell_sanctum_<role>_<nn>`; captions for the callout ([[Audio and Visual Cue Redundancy]]).

| Event (marker) | Recipe base | Layers | Length | Notes |
|---|---|---|---|---|
| Activation (`Charge`) | [[SFX Recipe - Charge-up Loop and Release]] bed | Brush swish + low drone; the music ducks to silence | loop to f48 | 2D for the caster, `@3d` for others |
| Banner (`Banner`) | Gong swell (designed in-house) | Low gong + paper rustle | 0.8 s | Players inside only |
| Seal (`Seal`) | [[SFX Recipe - Ground Slam and Crater]] | Palm-slap transient + slam crack + sub | 1.2 s | Roll-off 20–40 / 300–600 (ultimate) |
| Wipe (`Wipe`) | Heavy whoosh ([[SFX Recipe - Whoosh Light and Heavy]]) layered with an ink "rush" | Rising rush into a cut | 0.45 s | Players inside |
| Blackout (`Swap`) | — | 150 ms near-silence | 0.15 s | The silence beat before the sting |
| Reveal (`Reveal`) | T3 sting (designed in-house) | Bright brush "shing" + bell tail | 1.0 s | Caption "Inkwell Sanctum" |
| State | Domain ambience loop (new) | Distant wind, brush scratches, paper flutter; −20 LUFS, true peak under −3 dBFS; 2D for players inside, `@far` 3D at the anchor for players outside | loop | Music swaps to the kit's domain stem ([[Adaptive Combat Music]]) |
| Crossing the edge | — | 0.3 s crossfade between the ambience and the world mix | 0.3 s | Tells blind and low-vision players where the edge is |
| End | Reverse gong swell | 0.6 s | 0.6 s | Music returns |

Defensive cues (block, parry, guard break) stay on the never-ducked Defensive bus above the ambience ([[Combat Mix and Priority]]).

## 11. Special-moment tier
| Event | Tier | Preset |
|---|---|---|
| Domain opens (`Reveal`) | **T3 Spotlight** (custom kind `domain_open`) | No camera cue (domains never take the camera); banner + sting + reveal grade for the caster and players inside; onlookers outside: 3D sound and the dome only. Once per fight at most, which matches T3's frequency target ([[Special Moment Feedback Tiers]]) |
| Domain clash | T2 Callout | "CLASH" text for both casters, dissolve, shared sting |
| Hits inside the zone | Normal tiers | The buff adds no extra feedback beyond a subtle ink splash on buffed hits (T0 flavour), so the 20% doesn't become a strobe |
| Domain ends | T0 | Fade sound and dissolve |

Through [[Combat Moment Event Bus]]: the server sends `domain_open` with roles Caster / Inside / Outside; the bus's merge window and group-fight scaling apply as normal.

## 12. Accessibility
| Item | Treatment |
|---|---|
| Large flashes | One luminance pair: the ink cover (screen to black) and the uncover. The banner enters without a flash; the reveal is an eased 0.3 s desaturation, not a flash. **1 per activation**, under FlashGate's 2 per rolling second ([[Photosensitivity and Motion Settings]]) |
| Flashes off (or gate refused) | No blackout: the swap hides behind a 0.4 s fog dissolve (fog density up, swap, fog down), no full-screen black |
| Two domains or ults at once | The second cover asks FlashGate too; a refused request gets the fog dissolve |
| Spatial pattern | The paper flakes and the ink-wash floor stay low-contrast and irregular (no high-contrast stripes over 20% of the screen, the XAG 118 pattern rule) |
| Reduced motion | Banner fades; fog dissolve instead of the wipe; no FOV punch or shake; flakes fall slower |
| Low vision / colour-blind | The zone edge is a bold ring, an ambience crossfade, and a HUD chip ("IN DOMAIN" on the caster's buff icon, an ink-drop icon on players inside) ([[Cooldown and Status Display]]); nothing relies on colour |
| Captions | "Inkwell Sanctum" on the reveal sting; edge crossing gets a short caption the first time per domain |

## 13. QA card
```
Move: ult_inkwell_sanctum   Build: ___   Tester: ___   Date: ___
Sheet: activation = full meter, 25 s timer; i-frames 0–0.80; Seal 0.80 (f48): push 0 dmg, sphere 8, knockback 22/4,
hitstun 0.20; heal 10% at 0.80; caster locked to 1.45; zone r = 28 at the cast point; ×1.20 dealt when caster and
target inside; posture regen −25%; clash collapses both; visual-only swap at 1.30–1.45
| Row | Expected | 0 | 100 | 250 |
| S1 Hit | Enemy within 8 studs at Seal: pushed 22/4, 0 damage, 0.20 hitstun, 0 meter; caster healed 10% | | | |
| S2 Block | Blocking enemy is pushed the same (unblockable), no posture added | | | |
| S3 Parry | Parry attempt on the push does nothing; inside the zone, parrying the caster works as normal (window unchanged) | | | |
| S4 Dodge | Enemy rolling through Seal with i-frames isn't pushed | | | |
| S5 Whiff | No enemy near: the zone still forms; meter is the timer | | | |
| S6 Trade | Enemy hit on the caster at 0.79: "ting", no damage; at 0.81: lands, caster stunned, zone persists | | | |
| S7 Clash | Second domain cast within 28 studs: both collapse (0.6 s), both casters keep timers and heals, no buff for anyone | | | |
| S8 Interrupted | Activation request while stunned or grabbed: refused, meter kept, no VFX on any client | | | |
| S9 Hit-stop | Buffed hits use normal hit-stop; ×1.20 shows in the server damage log | | | |
| S10 Wall | Zone against a wall: dome clips visually only; push into a wall: no splat, no bounce | | | |
| S11 Airborne | Activation in the air: refused. Airborne target inside the zone: buff applies (position check is 3D distance to the anchor) | | | |
| S12 NPC | NPC inside: buff applies against it; an NPC caster uses the same path | | | |
| S13 Death mid-move | Caster dies at 0.5: no zone, everyone restored. Caster dies at 10 s: zone ends, environment restored on every client within 0.6 s | | | |
| S14 Respawn/rejoin | Player joining at 12 s inside the radius: no banner or wipe, environment fades in over 0.3 s; respawning outside: normal world | | | |
Extras:
- Edge: target at 27.9 studs gets the buff, at 28.1 doesn't (server log); ring drawn at 27.5.
- Caster outside, target inside: no buff. Caster inside, target outside: no buff.
- Collision unchanged: a raycast and a hitbox at the same spot hit the same parts before and after the swap.
- Reserved colours inside: armor rim, stun stars and the parry spark keep full saturation (grade neutral during the state).
- Lighting restored exactly after end, clash, death and leaving the radius (compare a property snapshot).
- Meter: no gain for the caster for 25 s; the bar drains as the timer; per-opening damage ceiling still 35%.
- FlashGate log: 1 large flash per activation; flashes off → fog dissolve, no black frame.
```
Expected values come from this sheet before testing ([[Combat QA Test Matrix]]).

## Common mistakes
- Making the domain a kill zone (sure-hit, big damage tick, lock). Then the meter is a countdown to a death, the trap [[Ultimate and Awakening Meters]] warns about.
- A ColorCorrection grade for the monochrome look. It mutes the reserved status colours for 25 s.
- Swapping in new walls or props. The swap must be visual; collision changes are a hidden gameplay change.
- Letting the zone follow the caster. That removes the "leave the zone" answer.
- Swapping the sky while any of it is visible (the swap pops), or leaving the domain lighting on a client after death or a disconnect.
- Long intro protection "because domains are long". The intro stays ≤ 1 s; the transition happens while everyone can fight.
- Sending the banner and wipe to players outside the zone who are mid-fight elsewhere.
- Stacking the buff with a second awakening purchase (armor, stun immunity). Two purchases, no more.

## Checklist
- [ ] Record passes the validator (`startup == hits[1].at` at 48/60; the push deals 0).
- [ ] Activation refused in stun, grab, ragdoll, cinematic and in the air.
- [ ] i-frames end at 0.80; the caster is hittable 0.80–1.45.
- [ ] Buff checked on the server by both positions at hit time; per-opening ceiling kept.
- [ ] Swap visual only; restore snapshot verified on every exit path.
- [ ] No grade during the state; reserved colours verified inside.
- [ ] Clash rule implemented and tested with two domain casters.
- [ ] One flash per activation through FlashGate; fog-dissolve fallback.
- [ ] QA card at 0/100/250 ms on two clients, plus a three-player fight inside one zone.

## Sources
- Vault notes (2026-11-05 values): [[Ultimate and Awakening Meters]], [[Designing a Combat Meter]], [[Move Data Schema]], [[Move Data Schema v2 Proposal]], [[Ultimate Move Staging]], [[Cinematic Camera for Ultimates]], [[Multiplayer Cinematics and Fairness]], [[TSB Awakenings and JJS Domains Shot Breakdown]], [[Styl Recipe Book]], [[Forge Recipe Book]], [[Ultimate VFX Escalation]], [[SFX Recipe Book]], [[Special Moment Feedback Tiers]], [[Photosensitivity and Motion Settings]], [[Arena Lighting Presets]], [[Combat QA Test Matrix]], [[Top 50 Rules]]

Related: [[Ultimate Showcase]] · [[Ultimate Design - Bedrock Hundred]] · [[Ultimate Design - Umbral Meridian]] · [[Combat Systems MOC]]
