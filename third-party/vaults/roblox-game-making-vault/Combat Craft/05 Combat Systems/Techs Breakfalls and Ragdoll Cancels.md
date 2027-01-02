---
tags: [combat, tech, breakfall, ukemi, quick-rise, tech-roll, air-tech, wall-tech, ragdoll-cancel, mash, timing, escape, latency, luau, lune]
source_confidence: medium (Smash tech windows from SmashWiki; DBFZ ground and air recovery and GGST knockdown and wall recovery from Dustloop; Tekken ukemi from the Tekken Fandom wiki; JJS ragdoll rules from its MechanicsTabs template; hard and soft knockdown terms from Infil's glossary; all read via APIs on 2026-11-05; frame-to-second conversions computed at 60 fps; our windows are rule of thumb; TechWindow.luau ran in Lune 0.10.5, Roblox wiring untested)
updated: 2026-11-05
---
# Techs Breakfalls and Ragdoll Cancels

> [!tldr]
> - A **tech** (breakfall, ukemi) is a **free, timed** escape at a contact moment: landing (quick rise or tech roll), the end of a juggle (**air tech**) or a wall (**wall recovery**). A **ragdoll cancel** is a **paid** escape usable at any time while ragdolled. Keep them separate. Techs are small, frequent and end **vulnerable**, which is what makes "tech chasing" possible. Ragdoll cancels are big, rare and baitable ([[Combo Breakers and Bursts]]).
> - **Smash's timing model is the one to copy:** press shortly **before** the contact (20 frames in Melee, 8 in Smash 4, 11 in Ultimate), and after any press, further presses are dead for 40 frames (30 in Smash 4), so **mashing never techs**. The tech gives intangibility but ends with a few vulnerable frames (6 in Melee) [SmashWiki].
> - **What the others add:** DBFZ's ground recovery gives forward, back, up (into the air) or lie-down-and-delay. Its air recovery comes only **after untechable time ends**, lasts 20 frames fully invulnerable and can be **delayed** to dodge a reset. Strive's wall stick auto-recovers after 59 frames, and the victim **picks the direction**. Tekken's ukemi is an invulnerable side roll, unavailable after downward spikes. Hard knockdowns remove the options in every game [Dustloop, Wiki, Glossary].
> - **Our set:** ground tech on **soft** landings only, with a window from **−0.25 s to +0.10 s** around the server's landing time, a **0.6 s lockout** and latency grace ≤ 0.10 s. The tech is in place or a 5-stud roll back, left or right, and its last **0.1 s is vulnerable**. **Air tech** is allowed once untechable time runs out (it shrinks per air hit, so it opens around the 5th air hit), any time until landing. **Wall recovery**: the held direction at the end of the splat's stun picks drop, slide or hop. **No tech** on slams, spikes, hard knockdowns, ragdolls or `noTech` moves.
> - **Timing, not mashing**, for anything shorter than about 1 s. Mash meters only for long holds (grabs), capped on the server ([[Grab Escapes Techs and Edge Cases]]). A **held direction** for DI and wall recovery, because a held input survives ping ([[Directional Influence and Knockback Escapes]]).

Labels: **[SmashWiki]** · **[Dustloop]** · **[Wiki]** (Fandom via MediaWiki API) · **[Glossary]** Infil · **[Computed]** · **[Lune]** · **[Ours]** · **[Unverified]**.

## 1. What the reference games do

| Game | Escape | Rule | Numbers | Lesson |
|---|---|---|---|---|
| **Smash** (all) | Ground tech: stand in place, or roll left or right | Press shield **before** hitting the floor while tumbling | Window 20 f (0.33 s) in most games, 8 f (0.13 s) in Smash 4, 11 f (0.18 s) in Ultimate. **Lockout** 40 f (0.67 s), 30 f in Smash 4. Melee techs end with 6 vulnerable frames | Pre-press window + lockout = timing skill that mashing can't fake [SmashWiki, Computed] |
| Smash | Wall tech, wall tech jump, ceiling tech | Press before hitting a surface while in hitstun | Same window. In Ultimate, hitting a surface fast enough makes it untechable | Surfaces can be escape points. Speed can remove the escape |
| Smash 64 | Ground tech only, no lockout | Mash freely | — | No lockout = trivial techs. The lockout was added later for a reason |
| Smash (64 to Brawl) | Meteor smash on a grounded target | Untechable | — | Downward finishers deny techs, the same as our slams |
| **Tekken** | **Ukemi** (tech roll) | A side roll when hit onto the ground, invulnerable until standing. From Tekken 4, possible after almost anything except downward spikes | — | Sideways in 3D, invulnerable, denied by spikes [Wiki] |
| **DBFZ** | Ground recovery | Forward (in place) or back: 21 f, fully invincible. Up: flip into the air, 21 f, invincible. Down: lie for 34 f, then extend by 4–31 f or get up with a 15 f rise. Hard and sliding knockdowns disable all of this | 21 f ≈ 0.35 s | A **menu**, including delay, on every soft knockdown [Dustloop] |
| DBFZ | **Air recovery** | Direction + button after **leaving the untechable state** | 20 f fully invulnerable, throw-invulnerable for 8 f after. Recovering early can be met with a mixup; delaying risks being hit again (a reset, an invalid combo) | Air techs exist only after untechable time; delay is a real option [Dustloop] |
| **GGST** | Knockdown recovery | Most knockdowns are **soft**: an automatic backward roll, 30 f, fully invincible. **Hard** knockdowns: lie still (OTG-hittable), 55 f total. Air hits that land roll back automatically | 30 f = 0.5 s, 55 f ≈ 0.92 s | Automatic techs remove execution; hard knockdowns are the special case [Dustloop] |
| GGST | **Wall recovery** (after wall stick) | Automatic after 59 f if not hit. Up, back or forward chooses up, in place or forward | Invincible frames 1–24, no collision frames 1–9, may attack from frame 10 | Wall exits give **directional** agency, not timing [Dustloop] |
| **SF6** | Back rise | Hard knockdowns forbid it; the rise time stays the same | — | Hard knockdown = fewer options, same timing [Glossary] |
| **JJS** | Ragdoll cancel (evasive) | Side dash while ragdolled: quickstep up with about 1 s of i-frames, meter-gated. **Regular** ragdoll counts down from landing; **true** ragdoll is unevadable and counts down from the hit. About 0.5 s of melee-stun immunity after standing | Meter: about 77 damage taken | Ragdoll escape is **paid**; "true" variants deny it [Wiki] |
| **TSB** | Evasive / ragdoll cancel | Q while ragdolled; some moves forbid it | Details in [[Combo Breakers and Bursts]] | — |

Vocabulary [Glossary]: a **soft knockdown** lets the victim quick-rise (and in some games roll) when their back hits the floor. A **hard knockdown** fixes the time on the ground and removes those options, which makes the attacker's okizeme strongest. **Tech chase**: knocking someone down, reacting to or reading their tech, and hitting the vulnerable end. It is very strong in Melee because rolls are long and end vulnerable, and weaker in later Smash games because rolls are shorter.

## 2. Tech versus ragdoll cancel versus wake-up

| | Tech | Ragdoll cancel / burst | Wake-up option |
|---|---|---|---|
| When | A contact moment: landing, end of untechable time, wall exit | Any time in ragdoll (ours: hitstun or ragdoll) | After a knockdown, at the rise |
| Cost | Free, timing | Meter or cooldown | Free |
| Saves | 0.2–0.5 s of lying or falling | A whole combo | Nothing; it changes the rise |
| Ends | Vulnerable (tech chase) | Recovery (baitable) | Get-up i-frames, then normal ([[Knockdown Get-up and Wake-up Options]]) |
| Denied by | `noTech`, hard knockdown, slam, ragdoll | `noBurst`, grabs, cinematics | Nothing (the timings are fixed) |

**Rule [Ours]:** a ragdoll knockdown is **hard by default**. The only way out of a ragdoll is the paid cancel. That keeps TSB-style "true" routes meaningful: a route is true when it denies **both** tech (slam) and burst (`noBurst` window) ([[Ground Slams Bounces and OTG]]).

## 3. Our tech set

| Tech | Trigger | Input | Window | Result | I-frames | Ends |
|---|---|---|---|---|---|---|
| **Quick rise (ground tech)** | Soft landing: juggle drop, soft knockdown | Dodge, no direction | Press from 0.25 s before to 0.10 s after the server's landing time; 0.6 s lockout | Stand in place in 0.25 s, skipping `LandRecover` and the lying time | 0–0.2 s | **0.05 s vulnerable**, then actionable |
| **Tech roll** | Same | Dodge + back, left or right (relative to the victim's facing) | Same | 5-stud roll in 0.4 s | 0–0.3 s | **0.1 s vulnerable** (tech-chase window) |
| **Air tech** | Airborne in a juggle **after** `UntechUntil` | Dodge (pre-press allowed 0.25 s before untech ends) | Until landing (delayable) | 0.3 s upright flip, then normal air control; optional 4-stud drift back or sideways | 0–0.25 s | Can't attack until landing; lands without `LandRecover` |
| **Wall recovery** | End of a wall splat's stun (0.3–0.5 s, [[Ground Slams Bounces and OTG]]) | Held direction (from the DI intent stream) | No timing; read at the stun's end | Neutral: drop in place. Left or right: slide 4 studs along the wall. Away: hop 3 studs off | 0–0.2 s, no collision with the attacker for 0.1 s | Climb and wall-jump still locked until 0.2 s after (wall rule 2 in [[Walls Ledges and Hazards in Combat]]) |
| Ceiling tech, Smash-style wall tech | — | — | — | **Not shipped.** Splats are the one wall reward, and other wall contacts already have no stun | — | — |

**Untechable (no ground or air tech):** slams and spikes, hard knockdowns, ragdolls (escape = paid cancel), the wall splat itself, moves tagged `noTech`, and launches until their untechable time runs out.

**Untechable time per air hit [Ours, Computed]:** `untech = max(0.55 × 0.9^n, 0.30)` s for the n-th air hit (n = 0 for the launcher). The values are 0.55, 0.50, 0.45, 0.40, 0.36, 0.33 s. With the 0.3 s air-hit interval and the 0.1 s latency margin ([[Launchers and Air Combo System]]), the string stays true through the 4th air hit (0.40 ≥ 0.40). From the 5th, a slow or late hit lets the victim tech. That lines up with the juggle's natural end after 5–6 air hits, and over-limit hits give no new untech time at all.

**Consistency with existing notes.** [[Ground Slams Bounces and OTG]] and [[Knockdown Get-up and Wake-up Options]] describe the landing tech as dodge "within 0.15–0.25 s of landing". This note makes that exact: −0.25 s to +0.10 s around the landing, plus a lockout and capped grace. Tech roll distance (5 studs) and the "fixed directions" rule match the 4–6 studs and the 3–4 directions in [[Wake-up Pressure and Okizeme]]. A tech counts as a knockdown for the repeat-knockdown relief rule there.

## 4. Timing on Roblox

**Who knows when the contact happens.** The server does. Landing comes from the server's predicted curve, raycast down only while the predicted vertical speed is negative ([[Launchers and Air Combo System]]). Wall contact comes from the server's wall cast ([[Walls Ledges and Hazards in Combat]]). The victim's own client drives its body along the same curve using server time, so it sees its landing at about the same server time.

**Where the press is.** The dodge press reaches the server one-way latency later. Estimate the press time as `receive − grace`, where `grace = clamp(0.05 + 0.5 × smoothedRTT, 0.05, 0.10)`, the same formula as parries in [[Ping and Parry Fairness]].

**Why a pre-press window.** Presses that arrive early are stored and checked when the event happens. This removes the "my press arrived 60 ms late" problem for players who press on time, and players naturally press slightly before an impact they can see coming.

**Why a lockout.** Without one, mashing dodge through the whole fall always techs, as in Smash 64. With a 0.6 s lockout, any press within 0.6 s of the previous one is dead **and** cancels the earlier valid press. At 10 presses per second, the tests show it never techs.

| Model | Window | Lockout | At 60 fps |
|---|---|---|---|
| Melee | 0.33 s before contact | 0.67 s | 20 f / 40 f |
| Smash 4 | 0.13 s | 0.50 s | 8 f / 30 f |
| Ultimate | 0.18 s before contact | 0.67 s | 11 f / 40 f |
| **Ours** | 0.25 s before to 0.10 s after (0.35 s total), + grace ≤ 0.10 s | **0.6 s** | ≈ 21 f / 36 f |

Ours is wider than Ultimate's to absorb jitter, and close to Melee's total.

## 5. Tech chasing in 3D

- The attacker sees the tech late (victim RTT plus interpolation, about 0.1–0.2 s). A 0.4 s roll with a 0.1 s vulnerable end is **reactable only at low ping**. At normal ping it's a read, which is fine: three fixed roll directions plus in-place make four options, and a wide-arc move covers two of them.
- **Don't make rolls longer to make chasing easier.** Melee's long rolls made tech chasing dominant at every damage level, and later games shortened them [Glossary].
- **Grab immunity during the tech** plus 0.1 s, as on wake-up ([[Invincibility Types]]). Otherwise a grab beats every tech.
- Air tech's "no attacks until landing" stops it from turning into an invincible air reversal. The victim can still block or dodge on landing.

## 6. Mash, timing or hold

| | Mash (press count) | Timing (one press in a window) | Hold (direction) |
|---|---|---|---|
| Skill | Low; rewards input rate | High; reading the moment | Medium; reading the follow-up |
| Latency | Insensitive | Sensitive (needs grace and a pre-press window) | Insensitive when held before the event |
| Macros and autoclickers | Reach the server cap trivially; [[Grab Escapes Techs and Edge Cases]] caps it at about 12–15 presses per second | One press, nothing to automate except perfect timing (scripted, but bounded by the window) | A script can hold the best direction; the cap bounds the gain |
| Touch | Tiring, but fine for short bursts | Fine | Free (the thumbstick is already held) |
| Use for | Long holds ≥ 1 s (grabs, binds) | Techs, throw techs, parries | DI, wall recovery, tech roll direction |

**Rule [Ours]:** anything shorter than about 1 s uses timing or hold, never mash. Mash meters are reserved for long holds, with server-capped presses, decay while idle and thresholds scaled per move.

## 7. TechWindow.luau (pure, ran in Lune)

Ran under Lune 0.10.5 in the same 40-check run as `KnockbackDI.luau` ([[Directional Influence and Knockback Escapes]]). The tech checks: a pre-press arms and techs on the event, a press 0.30 s early misses, a press 0.35 s after a missed press is locked out, a press 0.08 s late techs, 0.12 s late fails, expiry marks the result missed, mashing at 10 per second never techs, a press 1.9 s after the previous one techs, and a NaN press is ignored. Type-checking was not run.

```lua
--!strict
-- ReplicatedStorage/Combat/TechWindow.luau  (pure; ran in Lune 0.10.5)
-- Times are server-clock seconds. The caller passes an estimated press time:
-- t = receiveTime - clamp(oneWayGrace, 0, cfg.graceMax).
export type TechConfig = {
	before: number,   -- a press up to this long BEFORE the event still techs (pre-press)
	after: number,    -- a press up to this long AFTER the event still techs
	lockout: number,  -- a press within this long of the previous press is dead (anti-mash)
	graceMax: number, -- most latency grace the caller may subtract
}

export type TechState = {
	cfg: TechConfig,
	lastPress: number,
	armed: number?,  -- latest valid (unlocked) press
	event: number?,  -- when the techable event happened
	result: ("pending" | "teched" | "missed"),
}

local Tech = {}

function Tech.new(cfg: TechConfig): TechState
	return { cfg = cfg, lastPress = -math.huge, armed = nil, event = nil, result = "pending" }
end

local function validTime(t: number): boolean
	return t == t and math.abs(t) < math.huge
end

-- Every press. Returns true if this press techs now (event already happened).
function Tech.press(s: TechState, t: number): boolean
	if s.result ~= "pending" or not validTime(t) then
		return false
	end
	local locked = t - s.lastPress < s.cfg.lockout
	s.lastPress = t
	if locked then
		s.armed = nil -- mashing kills the earlier press too
		return false
	end
	s.armed = t
	local e = s.event
	if e ~= nil and t >= e - s.cfg.before and t <= e + s.cfg.after then
		s.result = "teched"
		return true
	end
	return false
end

-- Once, when the techable event happens. Returns true if an earlier press techs it.
function Tech.event(s: TechState, e: number): boolean
	if s.result ~= "pending" or not validTime(e) then
		return false
	end
	s.event = e
	local a = s.armed
	if a ~= nil and a >= e - s.cfg.before and a <= e + s.cfg.after then
		s.result = "teched"
		return true
	end
	return false
end

-- On a timer. After event + after with no tech, the result becomes "missed".
function Tech.expire(s: TechState, now: number): boolean
	local e = s.event
	if s.result == "pending" and e ~= nil and now > e + s.cfg.after then
		s.result = "missed"
		return true
	end
	return false
end

return Tech
```

Configs: ground `{ before = 0.25, after = 0.10, lockout = 0.6, graceMax = 0.10 }`. For air, the event is "untech ended" with `after` set to the time left until landing (or simply 5 s, closed by the landing): `{ before = 0.25, after = 5, lockout = 0.6, graceMax = 0.10 }`.

### Server wiring (UNTESTED sketch)

```lua
--!strict
-- ServerScriptService/Combat/TechService.luau  (UNTESTED sketch)
-- The combat router forwards dodge intents here while the victim is AirStun / LandRecover / SoftKnockdown.
local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Tech = require(ReplicatedStorage.Combat.TechWindow)

local GROUND: Tech.TechConfig = { before = 0.25, after = 0.10, lockout = 0.6, graceMax = 0.10 }
local AIR: Tech.TechConfig = { before = 0.25, after = 5, lockout = 0.6, graceMax = 0.10 }

type Deps = {
	graceFor: (Player) -> number, -- clamp(0.05 + 0.5 * smoothedRTT, 0.05, 0.10), from Ping and Parry Fairness
	onGroundTech: (victim: Model, dir: Vector3?) -> (), -- quick rise or roll: i-frames, clear LandRecover
	onAirTech: (victim: Model, dir: Vector3?) -> (),    -- AirCombo escape without LandRecover; NoAttackUntilLanded
}

local states: { [Model]: { kind: "ground" | "air", s: Tech.TechState } } = {}
local TechService = {}
local deps: Deps

function TechService.init(d: Deps)
	deps = d
end

-- Open a techable situation as soon as it is known (before the event), so pre-presses are kept.
-- Callers must check noTech / hard knockdown / slam / ragdoll first.
function TechService.open(victim: Model, kind: "ground" | "air")
	states[victim] = { kind = kind, s = Tech.new(if kind == "air" then AIR else GROUND) }
end

function TechService.close(victim: Model) -- landing for air, death, grab, ragdoll
	states[victim] = nil
end

local function fire(victim: Model, kind: "ground" | "air", dir: Vector3?)
	states[victim] = nil
	if kind == "air" then deps.onAirTech(victim, dir) else deps.onGroundTech(victim, dir) end
end

-- Event: ground = server landing time; air = the moment UntechUntil passed while still airborne.
function TechService.event(victim: Model, at: number, dir: Vector3?)
	local rec = states[victim]
	if rec and Tech.event(rec.s, at) then
		fire(victim, rec.kind, dir)
	end
end

-- Dodge press forwarded by the router. dir = the latest DI intent (roll / drift direction).
function TechService.press(player: Player, victim: Model, dir: Vector3?)
	local rec = states[victim]
	if not rec then return end
	local t = Workspace:GetServerTimeNow() - math.clamp(deps.graceFor(player), 0, rec.s.cfg.graceMax)
	if Tech.press(rec.s, t) then
		fire(victim, rec.kind, dir)
	end
end

function TechService.step(now: number) -- from the combat Heartbeat
	for victim, rec in states do
		if Tech.expire(rec.s, now) then
			states[victim] = nil -- missed: normal LandRecover / knockdown continues
		end
	end
end

return TechService
```

Wiring notes:
- Open the **ground** state when a juggle is dropped (over the limit or past the air-time cap), so a press during the fall counts as a pre-press. Call `event` from the landing branch of `AirCombo`'s Heartbeat. Don't open it on the spiked path.
- Open the **air** state at the launcher. Call `event` when `now ≥ UntechUntil` while the juggle is still running. Close it on landing, spike, grab or death.
- `onAirTech` ends the juggle like `AirCombo.escape`, but sets `IFrameUntil = now + 0.25`, skips `LandRecover`, and sets `NoAttackUntilLanded`. Send `ended` to both clients.
- A tech is a dodge-family action, so it shares the dodge's input buffer but **not its cooldown**. Charging the dodge cooldown for a tech removes the defender's next dodge exactly when they need it.

## Common mistakes
- **No lockout.** Mashing dodge through every fall always techs, and the window means nothing.
- **Judging only presses that arrive after the landing.** At 150 ms ping, on-time presses arrive late and fail. Keep pre-presses and subtract capped grace.
- **Techs that end invulnerable.** No tech chase, and the riser can act safely every time. End with 0.05–0.1 s of vulnerability.
- **Air tech with attacks allowed.** It becomes an invincible air reversal.
- **Air tech right after the launcher.** Juggles disappear. Untechable time must cover true air strings with a latency margin.
- **Allowing tech on slams, spikes or ragdolls.** The juggle payoff vanishes. Slams deny techs; ragdolls need the paid cancel.
- **A tech that costs the dodge cooldown.** The defender loses their next escape for using this one.
- **Long, far tech rolls.** They either beat all pressure or (if they end vulnerable) make tech chasing dominant. Keep 5 studs, 0.4 s, three directions plus in place.
- **Mash meters for short escapes.** They reward autoclickers.
- **Wall recovery read from a timed press.** Ping turns it into luck. Read the held direction.

## Checklist
- [ ] Soft and hard landings separated. Techs only on soft landings and after untechable time.
- [ ] `TechWindow` with a −0.25/+0.10 s window, 0.6 s lockout and grace ≤ 0.10 s from smoothed ping.
- [ ] Pre-presses kept: the techable state opens as soon as the drop is known.
- [ ] Quick rise and three tech-roll directions; vulnerable last 0.05–0.1 s; grab immunity during the tech.
- [ ] Per-air-hit untech time, true through the 4th air hit; air tech can't attack until landing.
- [ ] Wall recovery from the held direction; climb still locked briefly.
- [ ] `noTech` and `noBurst` are separate move tags; ragdoll = hard knockdown.
- [ ] Tech counts toward repeat-knockdown relief; the tech doesn't spend the dodge cooldown.
- [ ] Two-client test at 100 and 250 ms: an on-time press techs, mashing never does, and the roll direction matches the held input.

## Sources
- [SmashWiki: Tech](https://www.ssbwiki.com/Tech) (names across games, 20/8/11-frame windows, 40-frame and 30-frame lockouts, standing, rolling, wall, wall-jump and ceiling techs, Melee's 6 vulnerable end frames, Smash 64 with no lockout, untechable grounded meteors; via MediaWiki API, 2026-11-05)
- [SmashWiki: Smash directional influence](https://www.ssbwiki.com/Smash_directional_influence) (Ultimate ceiling SDI and untechable high-speed surface hits)
- [Dustloop: DBFZ Mechanics](https://www.dustloop.com/w/DBFZ/Mechanics) (Ground Recovery options and frames, disabling by hard and sliding knockdown, Air Recovery after untechable state, 20 f invulnerable, 8 f throw invulnerability, delay and resets; via wiki API)
- [Dustloop: GGST Mechanics](https://www.dustloop.com/w/GGST/Mechanics) (soft knockdown 30 f invincible back roll, hard knockdown 55 f, wall recovery after 59 f with direction choice, invincible frames 1–24, no collision 1–9) · [GGST Damage](https://www.dustloop.com/w/GGST/Damage) (air hits that land roll back; OTG percentages)
- [Tekken Wiki: Ukemi](https://tekken.fandom.com/wiki/Ukemi) (invulnerable side roll, unavailable after downward spikes from Tekken 4)
- [JJS wiki: Template:MechanicsTabs](https://jujutsu-shenanigans.fandom.com/wiki/Template:MechanicsTabs) (regular vs true ragdoll, ragdoll cancel i-frames and meter, 0.5 s melee-stun immunity)
- [Infil's Fighting Game Glossary](https://glossary.infil.net/) (Hard Knockdown, incl. SF6 back-rise rule; Soft Knockdown; Quick Rise; Tech Chase; Air Tech; Mash)
- [Roblox docs: Player:GetNetworkPing](https://create.roblox.com/docs/reference/engine/classes/Player#GetNetworkPing) · [Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow)
- LihFolk Vault V2: Combat Systems Architecture (server decides, owner applies physics); Genre Playbook - Battlegrounds and Arena Fighters (ragdoll ends the combo, 0.5–1 s get-up invulnerability)

Related: [[Directional Influence and Knockback Escapes]] · [[Combo Breakers and Bursts]] · [[Knockdown Get-up and Wake-up Options]] · [[Wake-up Pressure and Okizeme]] · [[Ground Slams Bounces and OTG]] · [[Combat Systems MOC]]
