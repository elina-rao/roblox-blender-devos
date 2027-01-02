---
tags: [combat, abilities, kit-design, template, frame-data, documentation, vfx-hooks, sfx-hooks]
source_confidence: medium-low (template structure is ours, using the vault's MoveDef fields from Move Data Schema (migrated from AbilityDef on 2026-11-05) and JJS-style property tags; every Sable number is an invented starting value built on the vault's rule-of-thumb frame data, not measured in a build)
updated: 2026-11-05
---
# Move Sheet Template

> [!tldr]
> - One sheet per kit, one block per move. The sheet is the **design contract**: designers, animators, VFX and the server data module all read the same numbers.
> - Each move block has five groups: **identity** (slot, role, input), **frame data** (startup, active, recovery on hit/block/whiff, stun, advantage), **payload** (damage, posture, cooldown, cost, hitbox, tags), **counterplay** (tell, answer, punish), and **hooks** (animation markers, VFX, SFX, camera, hit-stop).
> - Times are in **seconds from cast start**, matching `MoveDef` in [[Move Data Schema]] (run by [[Ability Framework]]). Write advantage as `stun − (remaining active + recovery)` ([[Combat Balancing Numbers]]).
> - Below the template is a fully worked kit, **Sable, Gale Fist** (rushdown-leaning all-rounder): four skills, passive, ultimate, routes with scaled damage, budget check, and one Luau data row.
> - Sheet first, then data module, then animation. Re-timing an animation means updating the sheet and the markers together ([[Hit Timing - Markers vs Timers]]).

Revised 2026-11-05: baseline chip clarified as the fists' 0 % inside the vault-wide 0–15 % per-class chip range ([[Combat Balancing Numbers]]).
Revised 2026-11-05: Sable's M1 string now lists link gaps and blocked gaps (trap 0.10 s on links 1–3, clear gap 0.26 s before the finisher) and hit 3 hitstun 0.65 s, with matching frame checks, following the jitter-band finding in [[Frame Advantage and Pressure in Roblox Combat]] and the new values in [[M1 Combo System]].
Revised 2026-11-05: baseline parry window changed from 0.22 s to 0.20 s + 0.05–0.10 s grace, and Gale Step's feint window from 0–0.20 to 0–0.05 (the hit − 0.25 s lockout in [[Choosing Parry and Feint Values for Roblox]]); whether Gale Step stays feint-able is left open in an earlier check.
Revised 2026-11-05: **Gale Step is now not feintable.** Its 0.30 s startup is under the 0.35 s feint-able floor, and the hit − 0.25 s lockout leaves 0–0.05 s ([[Choosing Parry and Feint Values for Roblox]] §4). Slowing it to 0.35 s would buy only a 0–0.10 s window and weaken the starter. Its mix-up stays the arrival read: parry vs side dash ([[Feint and Mix-up Design Across Games]]). Tag, cancel row and data row updated.
Revised 2026-11-05: **frame checks now count the starter in hitstun decay** (decay ×0.93 per landed hit already in the combo, as `ComboTracker` does; rule in [[Stun Hitstun and Knockback]]). With the old fists (0.45 / 0.45 / 0.65) the bread-and-butter dropped at M1 2→3 (0.389 s vs 0.40) and M1 3→finisher (0.523 vs 0.56). Fix: shared fist hitstun **0.45 / 0.48 / 0.71** (routes and damage unchanged); all four routes' ground links re-checked under Lune. Fist damage 2.5 / 2.5 / 3 / 4 confirmed as the shared set (framework sample and [[Combat Balancing Numbers]] now match). Fixes inconsistencies 1 and 9 in [[Kit Showcase]].
Revised 2026-11-05: **air links re-verified** under hitstun decay and the airtime model of [[Launchers and Air Combo System]] ([[Kit Showcase]] row "Sable air links"). In the air the binding number is the time left before the victim lands (AirStun lasts until landing or the juggle ends); with the Cyclone launch (0.9 s) and the juggle defaults every air link passes, the old borderline Air M1 2 → air Downburst by **+0.257 s**. The decayed hitstun timer alone (0.271 / 0.269 s) would drop both air M1 links, so it is shown for reference only. No frame data changed; checked under Lune (kit spec 27/27).

Revised 2026-11-05: Downburst's parry stagger changed from 0.8 s to the game-wide **0.40 s** attacker parry stun (Top 50 #24). 0.8 s was outside the 0.30–0.60 tuning range and had no data slot in schema 1. A per-move value is now proposed as `parriedStun` in [[Move Data Schema v2 Proposal]], clamped to 0.30–0.60.

## 1. Fill-in template

Copy this block per kit.

```markdown
## Kit: <Name>, <Title>
| Field | Value |
|---|---|
| Fantasy | |
| Archetype | rushdown / zoner / mid-range / grappler / setplay / all-rounder (+ secondary) |
| Range | |
| Win condition | |
| Special rule / passive | |
| Weakness | |
| "Do everything" score | burst _ / range _ / mobility _ / safety _ / control _ / utility _ = _ /12 |
| Kit power total (P) | |
| Shared baseline | HP 100 · M1 band · dash · parry (link to the baseline sheet) |
```

Per move:

```markdown
### <Slot>: <Move name>
| Group | Field | Value |
|---|---|---|
| Identity | Slot / input | Skill 1 / key 1, Y, touch button 1 |
| | Role (primary / secondary) | starter / extender / ender / mobility / defensive / zoning / setup |
| | Variants | air, held, timing, interrupt, finisher |
| Frame data | Startup (s) | |
| | Active (s, from–to) | |
| | Recovery on hit / block / whiff (s) | |
| | Hitstun / blockstun (s) | |
| | Advantage on hit / block (s) | |
| | Cancel windows | feint until _ s; cancel into _ on hit after _ s |
| Payload | Damage per hit (% HP) | |
| | Posture (blocked) | |
| | Knockback / launch / knockdown | |
| | Cooldown (s) + rule | on cast / on end; refund on _ |
| | Cost | ether, stamina, meter |
| | Hitbox | shape, size (studs), offset, sweep/travel, max range for aim clamp |
| | Tags | Blockable / 360-blockable / Unblockable / Guard break · Parryable · Feintable · Interruptible · Armor (from–to) · I-frames (from–to) · Bypasses ragdoll · Melee / Projectile · Hits airborne |
| Counterplay | Tell (what, when) | pose, VFX colour/glyph, SFX, from t = _ |
| | Answer | parry / block / dodge / jump / don't press / interrupt |
| | Punish | what the defender gets if right |
| | Condition | when it can't be used |
| Hooks | Animation clip + markers | Clip id; markers: Windup, Hit1..n, Recover |
| | VFX per marker | |
| | SFX per marker | |
| | Camera / hit-stop / shake | |
| Balance | P / B / Δ | from [[Power Budget and Kit Balancing]] |
| | Tuning history | date: change (reason) |
```

Routes table:

```markdown
| Route | Inputs | Hits | Damage raw | Damage after scaling | Skills spent | End state | Ping-tested |
|---|---|---|---|---|---|---|---|
```

## 2. Worked example: Sable, Gale Fist

Shared baseline (from [[Combat Balancing Numbers]]): HP 100, fists M1 startup 0.18, hitstun 0.45 / 0.48 / 0.71, damage 2.5 / 2.5 / 3 / 4, block chip 0% (fists; weapon classes 0–15 %, [[Combat Balancing Numbers]]), max posture 100, parry window 0.20 s + 0.05–0.10 s ping grace ([[Choosing Parry and Feint Values for Roblox]]), dash 2 s cooldown, combo scaling ×0.92 per hit with a 40% floor and hitstun decay ×0.93 per landed hit already in the combo, **starter included** ([[Combo Scaling Resets and Air Combos]], [[Stun Hitstun and Knockback]]), latency margin 0.1 s.

### Kit header

| Field | Value |
|---|---|
| Fantasy | Storm-step martial artist: green-white wind spirals, sharp thunder cracks on heavy hits |
| Archetype | Rushdown (primary), all-rounder (secondary) |
| Range | Close; lunges in from about 14 studs |
| Win condition | Land Gale Step, extend with Cyclone Chain into an air string, end with Downburst |
| Passive: **Tailwind** | Landing any skill refunds 0.75 s of dash cooldown |
| Weakness | No projectile, no armor; every neutral skill is punishable on block or whiff |
| "Do everything" score | burst 2 / range 0 / mobility 1 / safety 1 / control 2 / utility 0 = 6/12 |
| Kit power total | 58.5 (passive costs about 4 points) |

### M1 string (shared fists)

| Hit | Startup | Damage | Posture | Hitstun | Link gap / on block | Notes |
|---|---|---|---|---|---|---|
| 1 | 0.18 | 2.5 | 10 | 0.45 | minGap 0.30, blockstun 0.20 → gap 0.10: **trap** | |
| 2 | 0.18 | 2.5 | 10 | 0.48 | minGap 0.30, blockstun 0.20 → gap 0.10: **trap** | Hitstun rises down the string to cover decay after a starter |
| 3 | 0.18 | 3 | 10 | 0.71 | minGap 0.34, blockstun 0.20 → gap 0.26 before the finisher: **gap** | Skill cancel allowed 0.10 s after hit |
| 4 (finisher) | 0.30 | 4 | 15 | knockback | — | Ends string; spacing |

### Skill 1: Gale Step

| Group | Field | Value |
|---|---|---|
| Identity | Slot / input | Skill 1 |
| | Role | **Starter** (secondary: gap closer) |
| | Variants | none |
| Frame data | Startup | 0.30 (crouch and gather) |
| | Active | 0.30–0.48 (travels 14 studs at about 78 studs/s; stops on contact) |
| | Recovery hit / block / whiff | 0.25 / 0.55 / 0.60 (overshoot slide) |
| | Hitstun / blockstun | 0.75 / 0.20 |
| | Advantage hit / block | **+0.50** / **−0.35** |
| | Cancel windows | **No feint.** At 0.30 s startup the hit − 0.25 s lockout would leave 0–0.05 s, under the 0.35 s feint-able floor ([[Choosing Parry and Feint Values for Roblox]]). The guessing game is the arrival read (parry vs side dash), not a cancel |
| Payload | Damage | 6 |
| | Posture (blocked) | 15 |
| | Knockback | small push (4 studs) |
| | Cooldown | 11 s on cast; 50% refund if interrupted in startup |
| | Cost | none |
| | Hitbox | Box 5 × 6 × 5 studs swept along the travel path (Blockcast per step; see [[Hitbox Design]]); max range 14 studs |
| | Tags | Blockable · Parryable · Not feintable · Interruptible (startup) · Melee |
| Counterplay | Tell | Crouch with arms back, wind spiral at the feet and a rising whistle from t = 0 |
| | Answer | Parry on arrival; side dash (it travels in a straight line); block and punish |
| | Punish | −0.35 on block: the defender's 0.18 M1 lands first; whiff leaves Sable sliding for 0.6 s |
| | Condition | none |
| Hooks | Clip + markers | `Sable_GaleStep`: `Windup` 0.00, `Launch` 0.30, `Hit` (on contact), `Recover` 0.48 |
| | VFX | Windup: ground wind spiral (green-white) · Launch: dash trail + speed lines · Hit: palm burst with ring |
| | SFX | Windup: rising whistle · Launch: whoosh · Hit: palm crack layered with a low thump ([[Hit Sound Layering Recipes]]) |
| | Camera / hit-stop | FOV punch −3° on launch for the caster; hit-stop 0.05 s |
| Balance | P / B / Δ | 11.6 / 12.7 / −8% |

### Skill 2: Cyclone Chain

| Group | Field | Value |
|---|---|---|
| Identity | Role | **Extender** |
| | Variants | none |
| Frame data | Startup | 0.15 |
| | Active | Kicks at 0.15, 0.30, 0.45 (0.05 each) |
| | Recovery hit / block / whiff | 0.40 / 0.50 / 0.50 |
| | Hitstun | 0.40 per kick; kick 3 launches (0.9 s airborne, juggle rules from [[Launchers and Air Combo System]]) |
| | Advantage on block | −0.45 (and see condition) |
| Payload | Damage | 3.5 × 3 = 10.5 |
| | Posture (blocked) | 8 per kick (only kick 1 can be blocked; see condition) |
| | Cooldown | 15 s on cast |
| | Hitbox | Box 5 × 5 × 5 studs, 3 studs ahead (short reach on purpose) |
| | Tags | Blockable · Parryable · Not feintable · Interruptible (startup) · Melee · Hits airborne · Uses the combo's one launch |
| Counterplay | Tell | Spin-up on one leg, ring of wind at knee height |
| | Answer | Don't get hit by the starter; raw use is blocked after kick 1 |
| | Punish | Raw kick 1 on block: −0.45 |
| | **Condition** | Continues past kick 1 only if kick 1 hits a target already in hitstun or airborne. Otherwise it stops after kick 1 with 0.5 s recovery. This keeps it from being a starter |
| Hooks | Clip + markers | `Sable_Cyclone`: `Hit1` 0.15, `Hit2` 0.30, `Hit3` 0.45, `Recover` 0.50 |
| | VFX | Spiral ring per kick; kick 3: updraft column |
| | SFX | Kick snap × 3 (pitch rising), updraft whoosh |
| | Camera / hit-stop | Hit-stop 0.03 per kick, 0.06 on launch; air-combo camera from [[Air Combo Camera and Feel]] |
| Balance | P / B / Δ | 13.9 / 15.0 / −8% (combo-only risk 1.0) |

### Skill 3: Downburst

| Group | Field | Value |
|---|---|---|
| Identity | Role | **Ender** |
| | Variants | **Air variant** when Sable is airborne (after Cyclone): startup 0.25, dives onto the target |
| Frame data | Startup | Ground 0.50 (hop and raised heel) · Air 0.25 |
| | Active | 0.50–0.58 (ground) |
| | Recovery hit / whiff | 0.45 / 0.70 (landing lag) |
| | On block | **Guard break**: defender stunned 1.0 s (guard-break stun from [[Block Parry and Posture]]) |
| | On parry | Sable staggered **0.40 s** (the game-wide attacker parry stun; no per-move override in schema 1, see `parriedStun` in [[Move Data Schema v2 Proposal]]) |
| Payload | Damage | 12 |
| | Posture | Breaks guard outright |
| | Knockdown | Yes; victim gets up with 0.6 s i-frames ([[Ground Slams Bounces and OTG]]) |
| | Cooldown | 16 s on cast |
| | Hitbox | Radius 7 studs, centre 4 studs ahead, height 6 (slam area) |
| | Tags | Guard break · Parryable · Not feintable · Interruptible (startup) · Melee · Bypasses ragdoll: no |
| Counterplay | Tell | **Guard-break glyph** (red-white flash at the heel) at t = 0.05, thunder rumble, heel visibly raised |
| | Answer | Parry, or roll sideways after the hop; jumping doesn't clear the 6-stud slam |
| | Punish | Parry: 0.40 s stagger, so the parrier's 0.18 M1 lands first, and the 16 s ender is spent; whiff: 0.7 s landing lag |
| | Condition | Air variant only while airborne |
| Hooks | Clip + markers | `Sable_Downburst` / `Sable_DownburstAir`: `Glyph` 0.05, `Hit` 0.50 (0.25 air), `Recover` |
| | VFX | Glyph flash (game-wide guard-break colour), ground crack ring, dust, small crater ([[Ground Debris and Craters]]) |
| | SFX | Heel whistle, thunder crack, rock debris |
| | Camera / hit-stop | Hit-stop 0.08 s, shake for players within 30 studs ([[Camera Shake]]) |
| Balance | P / B / Δ | 17.0 / 18.4 / −8% |

### Skill 4: Still Air

| Group | Field | Value |
|---|---|---|
| Identity | Role | **Defensive / counter** |
| Frame data | Startup | 0.08 |
| | Counter window | 0.08–0.53 (0.45 s) |
| | Whiff recovery | 0.60 (total 1.13 s committed) |
| Payload | On trigger | Sable takes no damage, steps 6 studs behind the attacker and strikes: 8 damage, knockdown |
| | Triggers on | Melee strikes, including guard breaks |
| | Doesn't trigger on | Grabs, projectiles (they hit normally), ultimates |
| | Cooldown | 15 s on cast (no refund on whiff) |
| | Tags | Counter · Visible stance · Interruptible: no (it *is* the answer to hits) |
| Counterplay | Tell | Open-palm stance inside a pale, still sphere of air; low hum. Visible to everyone (no hidden counters in duels) |
| | Answer | Don't attack for 0.45 s, then punish the 0.6 s recovery; grab it; throw a projectile |
| | Punish | 0.6 s whiff recovery and a 15 s window without a counter |
| Hooks | Clip + markers | `Sable_StillAir`: `Stance` 0.08, `End` 0.53; `Sable_StillAirHit`: `Step`, `Hit` |
| | VFX | Pale sphere, dust motes frozen mid-air; on trigger: afterimage at the old spot |
| | SFX | Low hum; trigger: wind snap and bell-like ping |
| | Camera | None for onlookers; small FOV kick for Sable on trigger |
| Balance | P / B / Δ | 16.0 / 17.3 / −7% |

### Ultimate: Eye of the Storm

| Field | Value |
|---|---|
| Type | Cinematic ultimate (hit-confirmed grab), standard tier ([[Ultimate Move Staging]]) |
| Meter | 100%, from dealing and taking damage; about one use per fight |
| Startup | 0.35 lunge-grab, 6 studs; interruptible in startup |
| Beats | Block (it's a grab). Loses to dodge, jump and interrupts |
| On confirm | 3.0 s cinematic: cut-in → wind-up hold → release → climax at 1.4 s |
| Damage | 25 at the climax (server time); if used inside a combo, scaling floor 60% for this hit |
| Whiff | 0.9 s recovery, 50% meter refund |
| Protection | Caster and victim protected for the film length plus a margin ([[Multiplayer Cinematics and Fairness]]) |
| Hooks | `CutIn`, `Release`, `Climax`, `Return` markers; impact frames on `Climax` ([[Hit-Stop and Impact Frames]]) |

### Routes (scaling ×0.92 per hit, floor 40%)

| Route | Inputs | Hits | Raw | After scaling | Skills spent | End state |
|---|---|---|---|---|---|---|
| Bread-and-butter | Gale Step → M1 ×4 | 5 | 18 | **15.6** | 1 | Knockback, neutral reset |
| Max damage | Gale Step → M1 ×3 → Cyclone → air M1 ×2 → air Downburst | 10 | 41.5 | **28.0** | 3 | Knockdown, Sable's kit dry |
| Positional | Gale Step → M1 ×2 → Cyclone → air Downburst | 7 | 33.5 | **25.2** | 3 | Knockdown, M1 cooldown free for wake-up |
| Resource-saving | (M1 opening) M1 ×3 → Cyclone → air M1 ×2 | 8 | 23.5 | **17.8** | 1 | Airborne drop, Gale Step kept for neutral |

Ground links of all four routes, starter counted in decay, pass under Lune in the kit spec (`kits/kits.spec.luau`, 2026-11-05; BnB damage 15.62 reproduced). The air links are checked against airtime (time left before the victim lands under the juggle curve), not decayed hitstun, and also pass under Lune (see the frame checks). **[Ran]**

OTK: 100 ÷ 28 ≈ 3.6 openings without the ultimate; with it, (100 − 25) ÷ 28 ≈ 2.7 openings plus the ult. Inside the targets in [[Power Budget and Kit Balancing]].

### Frame checks

Stun available = base hitstun × 0.93^(landed hits already in the combo); **Gale Step is hit 1**, so M1 1 already decays once (2026-11-05 rule, [[Stun Hitstun and Knockback]]). **In the air**, stun available = time left before the victim lands, from the juggle curve in [[Launchers and Air Combo System]] (base gravity 0.35×, +0.10 per air hit, pop 16 × 0.8ⁿ⁻¹, 0.10 s hover); the juggle limit, pop decay and 2.5 s cap are the air anti-infinite, so decay doesn't shorten AirStun. Air M1s are 0.30 s apart (gap 0.12 + startup 0.18).

| Link | Stun available | Needed (gap + next startup + 0.1 margin) | Result |
|---|---|---|---|
| Gale Step → M1 | 0.75 (first hit): +0.50 advantage | 0.18 + 0.10 = 0.28 | ✔ |
| M1 1 → 2 (1 prior hit) | 0.45 × 0.93 = 0.419 | 0.12 + 0.18 + 0.10 = 0.40 | ✔ +0.019 |
| M1 2 → 3 (2 prior) | 0.48 × 0.93² = 0.415 | 0.40 | ✔ +0.015 |
| M1 3 → M1 4 finisher (3 prior) | 0.71 × 0.93³ = 0.571 | 0.16 + 0.30 + 0.10 = 0.56 | ✔ +0.011: test at 150 ms |
| M1 3 → Cyclone (cancel 0.10 s after hit) | 0.571 | 0.10 + 0.15 + 0.10 = 0.35 | ✔ |
| M1 2 → Cyclone (positional route) | 0.415 | 0.35 | ✔ +0.065 |
| Cyclone kick 1 → 2 → 3 (after Gale Step + M1 ×3) | 0.40 × 0.93⁴ = 0.299, then 0.40 × 0.93⁵ = 0.278 | 0.15 + 0.10 = 0.25 | ✔ +0.028 at the tightest |
| M1 string on block | gaps 0.10 / 0.10 / 0.26 | trap ≤ 0.12, gap ≥ 0.24 vs the 0.18 M1 | ✔ no step in the jitter band ([[Frame Advantage and Pressure in Roblox Combat]]) |
| Cyclone kick 3 → air M1 1 | 0.900 s airtime left (launch, 0.9 s round trip at 0.35× gravity) | 0.10 + 0.18 + 0.10 = 0.38 | ✔ +0.520 |
| Air M1 1 → air M1 2 (hit 8 of the max route) | 0.691 s airtime left (pop 16 studs/s, gravity 0.45×, 0.10 s hover) | 0.12 + 0.18 + 0.10 = 0.40 | ✔ +0.291 |
| Air M1 2 → air Downburst (hit 9) | 0.607 s airtime left (pop 12.8, gravity 0.55×) | 0.25 + 0.10 = 0.35 | ✔ +0.257 (was "borderline" against a 0.35 s air hitstun) |
| Cyclone kick 3 → air Downburst (positional) | 0.900 s | 0.10 + 0.25 + 0.10 = 0.45 | ✔ +0.450 |
| Decayed timer only (reference) | air M1 1 0.45 × 0.93⁷ = 0.271, air M1 2 0.48 × 0.93⁸ = 0.269 | 0.40 / 0.35 | Would drop: air links must be judged on airtime, and the server must hold AirStun until landing or juggle end ([[Launchers and Air Combo System]] §3), not end it on the decayed timer |
| Gale Step on block | −0.35 | fastest M1 0.18 | Punishable ✔ |
| Cyclone raw on block | −0.45 | 0.18 | Punishable ✔ |

### Data row (one move, untested sketch)

> [!note] Migrated on 2026-11-05 from the old `AbilityDef` shape to `MoveDef` (schema 1); see [[Move Data Schema]].

```lua
--!strict
-- ReplicatedStorage/Combat/MoveData/Moves.luau (excerpt; UNTESTED sketch; MoveDef from Move Data Schema)
-- In the real pipeline this row is GENERATED from the sheet (Spreadsheet to Luau Move Data Pipeline).
local MoveTypes = require("./MoveTypes")

local sable_gale_step: MoveTypes.MoveDef = {
	id = "sable_gale_step",
	name = "Gale Step",
	schema = 1,
	anim = { id = "rbxassetid://1000001", speed = 1 },   -- placeholder id; clip Sable_GaleStep
	startup = 0.3,                                      -- must equal hits[1].at
	recovery = { hit = 0.25, block = 0.55, whiff = 0.6 },
	cooldown = 11,
	cost = { stamina = 0 },
	maxRange = 14,
	tags = { "Melee", "Parryable" },                     -- blockable is the default; not feintable (startup < 0.35 s)
	hits = {
		{
			marker = "Hit", at = 0.3,
			shape = { kind = "Box", size = { x = 5, y = 6, z = 5 }, offset = { x = 0, y = 0, z = -2.5 } },
			damage = 6, posture = 15, hitstun = 0.75, blockstun = 0.2,
			knockback = { strength = 20, up = 0 },
			hooks = { vfx = "sable_palm_burst", sfx = "palm_crack" },
		},
	},
	cancels = {
		{ into = { "sable_cyclone" }, window = { from = 0.4, to = 0.7 }, onlyOnHit = true },
	},
	windows = {},                                        -- no feint window: 0.30 s startup is under the 0.35 s floor
}

-- Sheet-only fields with no MoveDef slot in schema 1. They stay in the sheet / budget test,
-- not in the live record: role "Starter", dash movement (78 studs/s, 0.30-0.48, swept Blockcast),
-- interruptible-in-startup with 50% cooldown refund, Windup/Launch/Recover marker times
-- (checked against the clip by the validator), and budget inputs
-- (reliability 1.0, followUp 7, mobilityStuds 14, onBlock -0.35, whiffRecovery 0.60).
```

## Common mistakes

- Sheet and data module edited separately, so they drift. Generate one from the other.
- Frame data in frames at 60 fps copied from a fighting game; write seconds.
- Recovery written once instead of per outcome (hit, block, whiff).
- No tell or answer row ("it's obvious"). Write it; someone will disagree.
- VFX hooks named by effect instead of by marker, so re-timing the clip breaks them.
- Ultimate rows missing the whiff and protection rules.
- Routes listed without scaled damage, so nobody notices a route that kills.

## Checklist

- [ ] Kit header complete, including weakness and "do everything" score.
- [ ] Every move: frame data per outcome, payload, tags, tell, answer, punish or condition, hooks, P/B.
- [ ] Routes with scaled damage and end states; OTK within target.
- [ ] Frame checks pass with the 0.1 s margin; borderline links tested at 150 ms.
- [ ] Data module generated from the sheet; markers match the clip ([[Markers for Hitboxes and VFX]]).
- [ ] Tuning history row updated on every change.

## Sources

- Vault: [[Move Data Schema]] (MoveDef fields) · [[Ability Framework]] (runner) · [[Combat Balancing Numbers]] (baseline values) · [[Combo Scaling Resets and Air Combos]] (scaling)
- JJS move-property vocabulary: [JJS Vessel](https://jujutsu-shenanigans.fandom.com/wiki/Vessel) (read via MediaWiki API, 2026-11-05)
- [Dustloop: Using Frame Data](https://dustloop.com/w/Using_Frame_Data)
- LihFolk Vault V2: Ability Kits Architecture (registry per kit, markers per move, one controller for all kits)

Related: [[Ability Kit Design Principles]] · [[Move Roles and Counterplay]] · [[Power Budget and Kit Balancing]] · [[Kit Structures in TSB JJS and Deepwoken]] · [[Combat Systems MOC]]
