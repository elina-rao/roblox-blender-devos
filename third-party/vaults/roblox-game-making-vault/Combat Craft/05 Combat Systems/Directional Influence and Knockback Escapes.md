---
tags: [combat, knockback, directional-influence, di, sdi, lsi, escape, victim-agency, combo, latency, unreliable-remote, luau, lune]
source_confidence: medium (Smash DI, SDI and LSI numbers from SmashWiki via its MediaWiki API on 2026-11-05; JJS directional influence from the JJS wiki's MechanicsTabs template; DI definition cross-checked in Infil's glossary; Humanoid.MoveDirection replication tag from the Roblox creator-docs API YAML; 3D maths, numbers and defaults are ours; KnockbackDI.luau ran in Lune 0.10.5 with 40 checks, Roblox wiring untested)
updated: 2026-11-05
---
# Directional Influence and Knockback Escapes

> [!tldr]
> - **Directional influence (DI)** lets the person being hit bend the launch a little by holding a direction. Smash reads the stick on the last frame of hit-stop. Holding **perpendicular** to the launch gives the full bend, and holding **parallel** gives none. The cap was about **18°** in Melee and was cut to **9.74°** in Smash 4 and Ultimate. **SDI** is a separate thing: small position nudges *during* hit-stop, worth the most against multi-hit moves. **LSI** scales launch speed by ×0.92 to ×1.095. JJS has a Roblox version: holding toward or away moves you about **5 studs** on an uppercut M1 [SmashWiki, Wiki].
> - **What victim agency is for:** it should **break long routes, not short true combos**. Smash 64 had no DI and was full of zero-to-deaths. Brawl turned DI off for weak knockback and got inescapable chain grabs. Melee's strong DI made combos into guessing games. Smash 4 halved DI and true combos came back. Our rule: the sideways change DI can cause stays **smaller than the hitbox slack** on M1 strings and **bigger** on ender-and-chase follow-ups.
> - **Our defaults:** a **12° cap** (×1.5 on long combos, hard cap 18°) and speed **×0.90 to ×1.10**. DI applies only to knockback ≥ **25 studs/s**, never to launchers into a juggle, spikes or tagged true moves. A 24-stud ender moves about **5.0 studs sideways**, while a 6-stud M1 push moves only 1.25 studs, under the 2.5-stud half-width of the M1 hitbox [Computed, ran in Lune].
> - **Roblox pipeline:** the **server** resolves DI. The victim's client streams a flat move direction over an `UnreliableRemoteEvent` while stunned (when it changes, plus a resend every 0.25 s, capped at 15 per second). The server uses the latest sample if it is ≤ 0.5 s old, then sends the final vector to the victim's client as usual ([[Stun Hitstun and Knockback]]). Don't read `Humanoid.MoveDirection` on the server: the API marks it **NotReplicated** [Docs].
> - **Latency and cheats:** DI is held **before** the hit, so it tolerates ping. A late change is missed by about one-way latency, as in Smash. A cheat can always send perfect DI, so the **cap is the security bound**: perfect DI from a script equals good DI from a human. The compliance monitor checks against the **post-DI** vector ([[Detecting Clients That Ignore Knockback]]).

Canonical name: `DIIntent` is `DIStream` (unreliable); see [[Combat Network Protocol]].

Labels: **[SmashWiki]** · **[Wiki]** (Fandom via MediaWiki API, 2026-11-05) · **[Glossary]** Infil · **[Docs]** Roblox creator docs · **[Computed]** · **[Lune]** ran under Lune 0.10.5 · **[Ours]** · **[Unverified]**.

Companion note for landing, air, wall and ragdoll escapes: [[Techs Breakfalls and Ragdoll Cancels]]. Paid escapes (bursts, evasives) are in [[Combo Breakers and Bursts]].

## 1. The escape ladder (where victim agency lives)

| Phase | Escape | Cost | Note |
|---|---|---|---|
| Before the hit | Block, parry, dodge | Read and timing | [[Block Parry and Posture]], [[Dodge Dash and I-frames]] |
| During hit-stop / knockback | **DI** (bend the launch), **SDI-lite** (nudges in multi-hits) | Free, held direction | This note |
| In hitstun or ragdoll | Burst / evasive / ragdoll cancel | Meter or cooldown | [[Combo Breakers and Bursts]] |
| End of a juggle | **Air tech** | Free, timing | [[Techs Breakfalls and Ragdoll Cancels]] |
| Landing | **Ground tech** (quick rise, tech roll) | Free, timing | Same note; soft knockdowns only |
| Wall | **Wall recovery** direction | Free, held direction | Same note; splat itself is not techable |
| On the floor | Wake-up options | Free | [[Knockdown Get-up and Wake-up Options]], [[Wake-up Pressure and Okizeme]] |
| Being held | Grab tech / mash | Timing / presses | [[Grab Escapes Techs and Edge Cases]] |

Free escapes are small and frequent. Paid escapes are big and rare. Combo limits ([[Combo Scaling Resets and Air Combos]]) and the shared control budget ([[Crowd Control Diminishing Returns]]) sit under all of them.

## 2. What the reference games do

### Smash DI, SDI and LSI [SmashWiki]

| Mechanic | What it changes | When it is read | Size | Lesson for us |
|---|---|---|---|---|
| **DI** (trajectory) | Launch **angle** | Stick position on the last frame of hit-stop | Melee and Brawl about 18° at full perpendicular tilt. Smash 4 and Ultimate 0.17 rad (about 9.74°). Partial tilt gives partial bend. Parallel input does nothing | Bend by the **perpendicular** part of the input, scaled by tilt, with a hard cap |
| **No DI on weak knockback** | Brawl onward: knockback that doesn't make the victim tumble can't be DI'd | — | — | Light pushes stay true combos. But Brawl also shows the cost: some chain grabs became inescapable |
| **LSI** (Smash 4 and Ultimate) | Launch **speed** from the vertical stick | Same frame as DI | ×1.095 holding up, ×0.92 holding down. Switched off for near-vertical launches (65–115°) after a patch | A small speed band, weaker on steep launches. Our version gets this for free (section 3) |
| **SDI** | Victim's **position** during hit-stop | Each new stick input from the 2nd hit-stop frame on | 6 units per pulse in 64 and Melee, 2 units from Smash 4. Ultimate takes at most one input every 4 frames and multiplies SDI ×1.15 per 5 consecutive hits | Strongest against multi-hit moves. Long multi-hits should get **easier** to escape |
| **SDI multiplier per move** (Brawl) | Per-move scale | — | 0 (sweet spots), 0.1–0.5 (linking hits), up to 2.5× (Bayonetta's kicks in Smash 4) | Put an `sdiMult` in move data. Zero on finishers |
| **ASDI** | Weaker automatic nudge after hit-stop | End of hit-stop | Half of SDI or less; Ultimate limits it to a few hit types | Skip it |
| **DI indicator** (Ultimate) | Shows a blue streak along the final launch angle | — | — | Show DI. It teaches players and sells the mechanic |
| **Finish Zoom window** (Ultimate) | The DI window ignores the slowdown | — | — | Slow-motion presentation must not stretch the input window |

Names to know: **combo DI** (hold away to make follow-ups harder) and **survival DI** (bend away from the nearest blast line). **DI mixups** are moves an attacker picks *because* the victim is pre-holding one DI. Pressing other inputs during a hit (dash-dancing, fast-falling) counts as DI, often bad DI [SmashWiki].

Mash-style SDI is a hardware contest: Smash players developed special grips for shaking the stick ("wank DI") [SmashWiki]. On Roblox that becomes macro and autoclicker territory, so **don't reward input rate** ([[Techs Breakfalls and Ragdoll Cancels]], section 6).

### Roblox battlegrounds

- **JJS directional influence:** while moving from a hit, a held direction (relative to the camera) speeds the player up that way and slows them the opposite way. On an uppercut M1 knockback, holding nothing gives no extra motion, forward about 5 studs toward the attacker, and back about 5 studs away. The wiki describes it as small, but useful for escaping combos when ragdoll cancel isn't ready [Wiki]. This matches the existing rows in [[Wake-up Pressure and Okizeme]] and [[Movement in Deepwoken TSB and JJS]].
- **TSB:** no documented DI. The TSB wiki's Shove Slam page claims a route that escapes even an evasive, so in TSB, agency inside a combo comes from the evasive, not DI [Wiki, thin].
- **Deepwoken:** no DI found. Its in-combo escape is Vent ([[Combo Breakers and Bursts]]).

### How much agency helps versus breaks combos

| Game | Victim agency inside combos | Outcome [SmashWiki] |
|---|---|---|
| Smash 64 | No DI, SDI only, very long hitstun | Often no escape once a combo starts: zero-to-deaths |
| Melee | 18° DI, strong SDI, no hitstun cancel | Rich combos decided by DI mixups (combo DI vs survival DI) |
| Brawl | DI off for weak knockback, plus hitstun canceling | Combos almost gone at mid percents, yet inescapable chain grabs at low percents |
| Smash 4 | DI halved, SDI cut to a third, LSI added | True combos common again, with DI deciding a few kill setups |
| Ultimate | Smash 4 values, SDI rate limit, SDI grows on long multi-hits | DI matters for survival and some combos; long multi-hits leak |

**Takeaways [Ours]:**
1. **Zero agency** makes the first touch decide the fight. **Too much** removes combos entirely, which is Brawl's middle range.
2. Agency should **grow with combo length**: Ultimate's SDI growth, Guilty Gear's untechable-time decay (in [[Launchers and Air Combo System]]) and JJS's meter that fills from damage taken.
3. Keep agency **small per hit but readable**. A visible DI streak turns it into a skill both players can learn, not hidden noise.
4. **True short combos are the attacker's guaranteed reward.** DI should only change long knockbacks, where the follow-up is a chase and a read.

## 3. DI maths in 3D

Smash bends a 2D launch. In 3D, the space perpendicular to the launch is a plane, so the clean general version is:

```
d     = knockback direction (unit), s = speed
u     = victim input, flat (Y = 0), length clamped to <= 1, deadzone 0.2
along = u · d                         -- -1 toward ... +1 away (shrinks on steep launches)
p     = u − d·along                   -- the part of the input perpendicular to d
θ     = min(θmax · scale · |p|, θhard)  -- full bend only for full perpendicular input
d'    = d·cos θ + (p/|p|)·sin θ        -- rotate d toward p
m     = 1 + (up − 1)·along   if along ≥ 0
        1 + (1 − down)·along if along < 0   -- speed influence, scale capped at 1
v'    = d' · s · m
```

What falls out of it [Computed, checked in Lune]:
- **Horizontal knockback:** sideways input bends the yaw, away gives ×1.10, toward gives ×0.90. Away-diagonal gives about 8.5° of bend and ×1.07.
- **Vertical launch:** every flat input is perpendicular, so it bends sideways by the full cap with **no** speed change. That is Smash's survival DI, and LSI being off on vertical angles comes free.
- **Diagonal launch (45°):** holding away **flattens** it (more distance, less height) and holding toward makes it steeper. Speed influence shrinks to cos 45°, about 71%.
- **Bounds:** 5,000 random launches and inputs (including oversize inputs and scales up to 2) never left the 18° cone or the ×0.90–×1.10 speed band.

### Worked numbers (θmax = 12°, ×0.90–×1.10) [Computed, Lune]

| Push | Example | Sideways at 12° | Sideways at 18° (long combo) | Along-axis change |
|---|---|---|---|---|
| 6 studs | M1 knockback 2–4 studs per [[M1 Combo System]], rounded up | **1.25 studs** | n/a (below the 25 studs/s DI floor in practice) | ±0.6 studs |
| 24 studs | Ender: 60 studs/s for 0.4 s | **4.99 studs** | 7.42 studs | ±2.40 studs |
| 24 studs at Smash 4's 9.74° | Comparison | 4.06 studs | — | — |

The M1 hitbox is about 5 studs wide ([[Combat Balancing Numbers]]), so 2.5 studs of half-width slack. A 1.25-stud bend stays inside it, so **M1 strings stay true even if the floor is lowered**. A 5-stud bend on a 24-stud ender is enough that a straight dash chase misses. The attacker has to steer the dash or choose a wider follow-up, which is the read we want. The 25 studs/s floor makes the M1 case moot anyway.

## 4. Roblox pipeline

### 4.1 Where the input comes from
- **Client:** use the same move vector your dash uses ([[Cross-Device Combat Input Architecture]]), converted to world space with the camera's flat look and right vectors. That covers keyboard, gamepad stick and the touch thumbstick, and an analog stick gives partial tilt.
- **Not on the server:** the creator-docs API data tags `Humanoid.MoveDirection` as `ReadOnly` and `NotReplicated` [Docs]. Some community code reads it on the server anyway; whether it holds a value there for player characters is **[Unverified]**, and the LihFolk platform note lists reports of `MoveDirection` not replicating under the 2026 server-authority work. Send it explicitly.
- **During ragdoll or `Physics` state**, the Humanoid may not process movement input at all, so read the raw move vector, not the Humanoid's.

### 4.2 Intent stream (victim client → server)
- `UnreliableRemoteEvent` `DIIntent(dir: Vector3)`: losing a packet doesn't matter because the next one replaces it [Docs: UnreliableRemoteEvent].
- Send **only while stunned, air-stunned or ragdolled**: when the direction changes (quantised to 8–16 directions plus tilt), on entering stun, and every 0.25 s while non-zero. At most 15 per second. That keeps traffic near zero outside combos.
- Server handler: drop if not a `Vector3`, not finite, or longer than about 1.01. Flatten Y. Rate-limit per player ([[Remote Hardening for Combat]]). Store `{dir, t = GetServerTimeNow()}`.

### 4.3 Resolve (server, at knockback time)
1. Look up the move's `di` scale (data, section 6). If it's 0, or the push is under 25 studs/s, skip.
2. Take the latest intent if `now − t ≤ 0.5`, else no input.
3. `scale = di × comboGrowth`. `comboGrowth` is 1.0 for the first 2 s of the victim's combo, rising 0.25 per extra second to 1.5 ([[Combo Scaling Resets and Air Combos]]).
4. `KnockbackDI.resolve` → final vector. Run the **wall and ring-out casts on the final vector** ([[Walls Ledges and Hazards in Combat]]), so DI can steer away from a wall, which is survival DI in an arena.
5. Send the final vector to the victim's client (existing knockback remote) and record it for the compliance monitor.
6. Hint a short DI streak along the final direction to nearby clients ([[Replicating VFX and Sounds]]).

**Optional, the Smash timing:** for enders with hit-stop, resolve at `hitTime + hitStop` (0.06–0.10 s) instead of at once. The victim is frozen in hit-stop on every screen anyway, and the extra time lets slightly later input count. This delays only the knockback message, never the server's hit timeline ([[Hit-Stop and Impact Frames]]). **[Ours, untested]**

### 4.4 Latency

| Effect | Size | Handling |
|---|---|---|
| Intent age at resolve | One-way latency + up to the 0.25 s resend interval | Fine: DI is a direction held before the hit |
| Change missed | A direction change less than one-way latency before the resolve (about 50–125 ms at 100–250 ms RTT) | Accept it, as Smash does (input read at a fixed instant). Optional hit-stop delay recovers 60–100 ms |
| Victim sees the bend | Applied locally when the knockback arrives | No extra delay over normal knockback |
| Attacker sees the bend | Victim RTT plus interpolation | Chase follow-ups need hitboxes validated against the server's expected path ([[Server Validation and Lag Compensation]]) |

Why not let the victim's client bend its own knockback live (JJS-style steering)? It has no latency at all, but the server no longer knows the final path. Wall splats, ring-outs, follow-up validation and the compliance check would all need a cone instead of a line. Keep it as a fallback for casual modes only.

### 4.5 Cheats
- A script can hold **perfect DI** on every hit, for example always perpendicular to the attacker's facing. With a 12° cap, that equals a good human's DI. **The cap, not detection, is the defence.**
- A spoofed oversize vector is clamped (test: input length 50 gives exactly 12°). NaN and infinity are rejected. The note's tests include both.
- The knockback compliance check keeps working unchanged if it projects onto the **post-DI** vector the server stored ([[Detecting Clients That Ignore Knockback]]). Projecting onto the pre-DI vector would flag every honest DI'er.

## 5. KnockbackDI.luau (pure, ran in Lune)

Ran under Lune 0.10.5 with `@lune/roblox` `Vector3`: **40 checks passed**, including 5,000 fuzzed cases. The tests also caught a real bug: the first draft "zeroed" bad input with `input * 0`, which stays NaN when the input is NaN, so the module now returns `nil` instead. Luau type-checking (`luau-lsp` or `--!strict` analysis) was **not** run. The module uses no globals, only `Vector3` arithmetic, `Dot` and `Magnitude`.

```lua
--!strict
-- ReplicatedStorage/Combat/KnockbackDI.luau  (pure; ran in Lune 0.10.5, 40 checks)
export type DIConfig = {
	maxAngleDeg: number, -- trajectory bend at full perpendicular input (scale 1)
	hardCapDeg: number,  -- absolute cap after combo-length scaling
	speedUp: number,     -- speed multiplier at full "away" input (e.g. 1.10)
	speedDown: number,   -- speed multiplier at full "toward" input (e.g. 0.90)
	minSpeed: number,    -- knockback slower than this ignores DI (light pushes stay true)
	deadzone: number,    -- input magnitude below this counts as no input
}

export type DIResult = { velocity: Vector3, angleDeg: number, speedMult: number, used: boolean }
export type SDIConfig = { perHit: number, capPerMove: number }

local DI = {}

local function finite(v: Vector3): boolean
	local x, y, z = v.X, v.Y, v.Z
	return x == x and y == y and z == z and math.abs(x) < math.huge and math.abs(y) < math.huge and math.abs(z) < math.huge
end

-- nil for unusable input (NaN * 0 is still NaN, so never "zero out" a bad vector)
local function cleanInput(input: Vector3, deadzone: number): (Vector3?, number)
	if not finite(input) then
		return nil, 0
	end
	local mag = input.Magnitude
	if mag < deadzone then
		return nil, 0
	end
	if mag > 1 then
		return input / mag, 1
	end
	return input, mag
end

-- velocity: server-chosen knockback (world). input: victim's flat move direction, length 0..1.
-- scale: 0 disables DI for this hit; 1 normal; >1 widens the angle on long combos.
function DI.resolve(velocity: Vector3, input: Vector3, cfg: DIConfig, scale: number): DIResult
	local none: DIResult = { velocity = velocity, angleDeg = 0, speedMult = 1, used = false }
	if not finite(velocity) or scale <= 0 or scale ~= scale then
		return none
	end
	local speed = velocity.Magnitude
	if speed < cfg.minSpeed or speed < 1e-6 then
		return none
	end
	local u, mag = cleanInput(input, cfg.deadzone)
	if u == nil or mag == 0 then
		return none
	end

	local d = velocity / speed
	local along = u:Dot(d) -- -1..1; smaller on steep launches because u is flat

	local perp = u - d * along
	local pm = perp.Magnitude
	local angleDeg = 0
	local newDir = d
	if pm > 1e-6 then
		angleDeg = math.min(cfg.maxAngleDeg * scale * math.min(pm, 1), cfg.hardCapDeg)
		local a = math.rad(angleDeg)
		newDir = d * math.cos(a) + (perp / pm) * math.sin(a)
	end

	-- Combo-length scaling widens the angle, never the distance.
	local s = math.min(scale, 1)
	local speedMult
	if along >= 0 then
		speedMult = 1 + (cfg.speedUp - 1) * along * s
	else
		speedMult = 1 + (1 - cfg.speedDown) * along * s
	end

	return { velocity = newDir * (speed * speedMult), angleDeg = angleDeg, speedMult = speedMult, used = true }
end

-- SDI-lite: one nudge per hit of a multi-hit move from the held direction.
-- moveMult from move data (0 = none). used = studs already shifted this move. Returns (offset?, used).
function DI.sdi(input: Vector3, cfg: SDIConfig, moveMult: number, used: number): (Vector3?, number)
	local u, mag = cleanInput(input, 0.2)
	if u == nil or mag == 0 or moveMult <= 0 or moveMult ~= moveMult then
		return nil, used
	end
	local remaining = math.max(cfg.capPerMove - used, 0)
	local len = math.min(cfg.perHit * moveMult * mag, remaining)
	if len <= 0 then
		return nil, used
	end
	return (u / mag) * len, used + len
end

-- Worked numbers: sideways and along-axis change for a push of `distance` studs.
function DI.offsets(distance: number, angleDeg: number, speedMult: number): (number, number)
	local a = math.rad(angleDeg)
	return distance * speedMult * math.sin(a), distance * speedMult * math.cos(a) - distance
end

return DI
```

Checks covered: no input, full perpendicular (12°, speed kept, stays flat), away ×1.10, toward ×0.90, diagonal, half tilt (6°), deadzone, oversize clamp, NaN and infinity input, push under `minSpeed`, scale 0, scale 1.5 and the 18° hard cap, vertical launch (full bend, no speed change), 45° launch (away flattens it), the 5,000-case cone fuzz, and SDI (cap 2 studs per move, multiplier 0, NaN, half tilt).

### Server intent store and wiring (UNTESTED sketch)

```lua
--!strict
-- ServerScriptService/Combat/DIService.luau  (UNTESTED sketch)
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local DI = require(ReplicatedStorage.Combat.KnockbackDI)
local IntentRemote = ReplicatedStorage.Remotes.DIIntent :: UnreliableRemoteEvent

local CFG: DI.DIConfig = { maxAngleDeg = 12, hardCapDeg = 18, speedUp = 1.10, speedDown = 0.90, minSpeed = 25, deadzone = 0.2 }
local MAX_AGE = 0.5
local MAX_RATE = 15 -- per second

type Intent = { dir: Vector3, t: number, windowStart: number, count: number }
local intents: { [Player]: Intent } = {}

IntentRemote.OnServerEvent:Connect(function(player: Player, dir: unknown)
	if typeof(dir) ~= "Vector3" then return end
	local v = dir :: Vector3
	if v.X ~= v.X or v.Z ~= v.Z or v.Magnitude > 1.01 then return end
	local now = Workspace:GetServerTimeNow()
	local rec = intents[player]
	if not rec then
		rec = { dir = Vector3.zero, t = 0, windowStart = now, count = 0 }
		intents[player] = rec
	end
	if now - rec.windowStart >= 1 then
		rec.windowStart, rec.count = now, 0
	end
	rec.count += 1
	if rec.count > MAX_RATE then return end
	rec.dir = Vector3.new(v.X, 0, v.Z)
	rec.t = now
end)

Players.PlayerRemoving:Connect(function(player)
	intents[player] = nil
end)

local DIService = {}

-- moveDi: the move's `di` field (0 = no DI). comboSeconds: from the victim's combo record.
function DIService.apply(victim: Model, velocity: Vector3, moveDi: number, comboSeconds: number): Vector3
	local player = Players:GetPlayerFromCharacter(victim)
	if not player or moveDi <= 0 then
		return velocity -- NPCs: give bots a DI policy here if wanted
	end
	local rec = intents[player]
	local now = Workspace:GetServerTimeNow()
	local input = if rec and now - rec.t <= MAX_AGE then rec.dir else Vector3.zero
	local growth = 1 + math.clamp((comboSeconds - 2) * 0.25, 0, 0.5)
	local result = DI.resolve(velocity, input, CFG, moveDi * growth)
	if result.used then
		victim:SetAttribute("LastDI", result.angleDeg) -- debug overlay / telemetry
	end
	return result.velocity
end

return DIService
```

Call `DIService.apply` inside `Reactions.knockback` ([[Stun Hitstun and Knockback]]) **before** the wall cast and before `FireClient`. Give the compliance monitor the returned vector.

## 6. Defaults for your game

| Knob | Value | Why |
|---|---|---|
| `maxAngleDeg` | 12° | Between Smash 4's 9.74° and Melee's 18°. 5 studs of bend on a 24-stud ender |
| Combo growth | ×1.0 for the first 2 s, +0.25 per extra second, max ×1.5 (hard cap 18°) | Escape grows with combo length (Ultimate SDI growth, GG untech decay) |
| Speed band | ×0.90 to ×1.10 | LSI-sized. JJS's ±5 studs on a long push is the same order |
| `minSpeed` | 25 studs/s | M1 pushes (2–4 studs) stay true combos, as in Brawl's no-DI-on-weak-knockback rule |
| Move `di` field | 1 for enders and heavies; 0.5 for throws; 0 for launchers into a juggle, spikes, wall splat follow-ups, grabs' held phase, ults, `true`-tagged moves | Launch DI would break the same-curve float ([[Launchers and Air Combo System]]). Throws keep a little survival DI near walls and hazards |
| SDI-lite | Off by default. On for multi-hit barrages (4+ hits) with `sdiMult` 0.5–1: 0.6 studs per hit, 2 studs per move | Barrages leak a bit. Hold-based, never mash |
| Intent | Stream while stunned, ≤ 15 per second, use if ≤ 0.5 s old | Section 4 |
| Feedback | DI streak VFX for both players, plus a training-dummy DI readout | Ultimate's indicator. [[Training Dummies for Combat Testing]] |
| DI budget | Doesn't spend the control budget | DI shortens nothing, it only changes the path ([[Crowd Control Diminishing Returns]]) |

## Common mistakes
- **Reading `Humanoid.MoveDirection` on the server.** The API marks it NotReplicated. Send an intent.
- **Letting DI bend launchers into juggles.** The victim drifts off the shared vertical curve and air combos whiff at random.
- **DI on M1 pushes.** M1 strings stop being true and the game feels like Brawl's mid-percent range.
- **Uncapped, or capped only on the client.** A script sends a 50-length vector. Clamp and cap on the server.
- **Zeroing bad input with `v * 0`.** NaN times zero is NaN. Reject the vector instead.
- **Running wall and ring-out casts on the pre-DI vector.** The body flies one way and the splat happens another.
- **Compliance monitor projecting onto the pre-DI direction.** Every honest DI'er gets flagged.
- **Mash-rate SDI.** It rewards autoclickers and hardware abuse.
- **Invisible DI.** Players think knockback is random. Show a streak.
- **Speed influence that grows with combo scaling.** Long combos would end with victims thrown out of the arena. Only the angle scales.

## Checklist
- [ ] `di` (and `sdiMult` for multi-hits) fields in move data, validated at startup ([[Validating Move Data at Startup]]).
- [ ] Client streams the flat move vector over `UnreliableRemoteEvent` only while stunned. Server validates, flattens and rate-limits it.
- [ ] `KnockbackDI.resolve` runs on the server before wall and ring-out casts and before the knockback remote.
- [ ] 12° cap, combo growth to 18°, speed ×0.90–×1.10, 25 studs/s floor.
- [ ] Launchers, spikes, true moves and ults have `di = 0`.
- [ ] Compliance monitor uses the post-DI vector.
- [ ] DI streak VFX and a dummy readout.
- [ ] Two-client test at 100 and 250 ms: hold DI before an ender and confirm the bend. Change DI late and confirm it is missed consistently.

## Sources
- [SmashWiki: Directional influence](https://www.ssbwiki.com/Directional_influence) (read on the last hit-stop frame, about 18° in Melee, 0.17 rad in Smash 4 and Ultimate, no DI on non-tumble knockback from Brawl, LSI ×1.095 and ×0.92 with the 65–115° exclusion, Ultimate indicator and Finish Zoom rule; via MediaWiki API, 2026-11-05)
- [SmashWiki: Smash directional influence](https://www.ssbwiki.com/Smash_directional_influence) (pulses per input, 6 → 2 units, Brawl per-move multipliers, Ultimate 4-frame limit and ×1.15 per five hits, ASDI, mash techniques)
- [SmashWiki: Launch speed influence](https://www.ssbwiki.com/Launch_speed_influence) (redirects into the DI page)
- [Infil's Fighting Game Glossary](https://glossary.infil.net/) (Directional Influence, Tech, Mash entries; JSON export)
- [JJS wiki: Template:MechanicsTabs](https://jujutsu-shenanigans.fandom.com/wiki/Template:MechanicsTabs) (Ragdoll tab: directional influence, about 5 studs on an uppercut M1; ragdoll cancel; via MediaWiki API)
- [TSB wiki: Shove Slam](https://strongest-battlegrounds-roblox.fandom.com/wiki/Shove_Slam) (claims a route that escapes even an evasive; thin)
- [Roblox creator docs: Humanoid.MoveDirection](https://create.roblox.com/docs/reference/engine/classes/Humanoid#MoveDirection) (world-space unit vector; tags ReadOnly and NotReplicated in the docs' API YAML) · [UnreliableRemoteEvent](https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent) · [Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow)
- LihFolk Vault V2: Humanoid - Engine Reference Card (MoveDirection not replicated); Server Authority and Input Migration 2026 (reported MoveDirection replication bugs); Combat Systems Architecture (server decides, owner applies)

Related: [[Techs Breakfalls and Ragdoll Cancels]] · [[Stun Hitstun and Knockback]] · [[Combo Breakers and Bursts]] · [[Ground Slams Bounces and OTG]] · [[Combat Systems MOC]]
