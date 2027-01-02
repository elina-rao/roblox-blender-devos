---
tags: [combat, downslam, ground-bounce, wall-bounce, otg, knockdown, tech, air-combo, battlegrounds]
source_confidence: medium-low (fighting-game conventions and TSB community techniques; Roblox numbers computed or rule of thumb; code untested)
updated: 2026-11-05
---
# Ground Slams Bounces and OTG

> [!tldr]
> - A **slam** (spike, downslam) ends a juggle by sending the victim into the floor fast (vy -90 to -120 studs/s). What happens on contact is a design choice: **hard knockdown** (no follow-up), **ground bounce** (one small pop-up, catchable), or **OTG window** (a short time where a downed body can take one more scaled hit).
> - **One bounce per combo.** Ground bounce and wall bounce are extenders; allow each **once per combo** and turn the second one into a plain knockdown. That is the standard fighting-game guard against loops (Tekken allows one tornado spin per combo and caps wall hits at about three). [Rule of thumb from FG conventions; Tekken from video]
> - **OTG hits get their own scaling.** Tekken gives a final grounded hit a fixed 50% scaling. For a battlegrounds game: OTG hit ×0.5 damage, small or no pop, max 1 per combo, then the body gets get-up i-frames.
> - **Wall bounce** is predicted on the server with a `Blockcast` along the knockback path ([[Throw Feel and Wall Impacts]]); the victim's client stops at the predicted point and pops back 5-10 studs. Count wall hits per combo, and keep the count across walls.
> - Give the victim a way out: a **landing tech** (press dodge within about 0.2 s of landing to quick-rise) on non-slam landings, and a long-cooldown **evasive / ragdoll cancel**. TSB's "true downslam" exists precisely because the ragdoll cancel would otherwise escape it.

## 1. Landing outcomes

| Outcome | Trigger | Victim state | Follow-up | Typical length |
|---|---|---|---|---|
| Soft landing (drop) | Juggle limit or time cap reached | `LandRecover`, can tech | None guaranteed | 0.2-0.35 s |
| Hard knockdown | Slam without bounce, finisher | `Knockdown`, no tech | Only OTG if allowed | 0.8-1.2 s + 0.5-1 s get-up i-frames |
| Ground bounce | Slam with `bounce`, first in combo | `AirStun` (bounce), gravity 1× | Air hit or OTG | 0.2-0.3 s airborne |
| Wall bounce | Knockback reaches a wall, first in combo | `WallStun` then pop-back | One hit (or a relaunch) | 0.3-0.5 s |
| Wall splat | Knockback into wall, later in combo | Slides down, knockdown | None or OTG | 0.6-1.0 s |
| OTG | Hit on a knocked-down body inside the OTG window | Stays down or tiny pop | Nothing else | — |

## 2. Slam physics on Roblox (computed, g = 196.2)

| Value | Result |
|---|---|
| Spike at -100 studs/s from 10 studs up, full gravity | Lands in about 0.09 s: effectively instant, so the impact must be sold by effects and hit-stop |
| Spike at -60 studs/s from 10 studs | About 0.15 s: readable fall, still snappy |
| Bounce at 20 studs/s, full gravity | Peaks at 1.0 stud, about 0.2 s airborne |
| Bounce at 28 studs/s | Peaks at 2.0 studs, about 0.29 s airborne |

A bounce of 1-3 studs matches the existing grab-slam guidance in [[Throw Feel and Wall Impacts]]. If the bounce is meant to be caught, it needs ≥0.25 s airborne at your expected ping, so 26-30 studs/s, or a gravity scale under 1 for the bounce.

**Landing detection:** the server raycasts down from the victim's replicated root while the predicted vertical velocity is negative ([[Launchers and Air Combo System]]). For a slam, also **predict the floor point at spike time** (raycast down from the victim) and send it to clients for effects ([[Slam and Launch VFX]]).

**Ledges:** if the predicted raycast misses (slam over a drop), the spike becomes a fall. No bounce, no crater; the knockdown starts when the body actually lands, with a max fall timeout.

## 3. OTG rules for your project

| Rule | Value | Why |
|---|---|---|
| OTG window | 0.4-0.6 s after landing from a slam (`OTGUntil` attribute) | Long enough for a reaction at ping, short enough that it's a decision |
| Hits allowed | 1 per combo | Prevents ground loops |
| Damage | ×0.5, not subject to further proration (or the lower of the two) | "Unscaled ender" feel, like Tekken's grounded hit |
| Pop | 0-8 studs/s (a twitch) | Doesn't restart a juggle |
| After OTG | Knockdown continues; get-up i-frames 0.5-1 s | Victim gets out |
| Outside the window | Downed bodies are hit-immune | Avoids "kicking someone while they're down" forever |

Deepwoken-like games mostly protect knocked bodies until a carry/grip interaction ([[Carry Grip and Execute]]); battlegrounds games allow a few OTG-style hits. TSB community techniques hit players as they **rise** from ragdoll instead (frame-perfect dash on wake-up, an M1 string timed to the get-up). If you want that skill expression, make wake-up i-frames short and visible; if you don't, make get-up i-frames cover the whole rise.

## 4. Techs and escapes

- **Landing tech:** on a soft landing (not a slam), pressing dodge within 0.15-0.25 s of the server's landing time skips `LandRecover` and gives a short roll with i-frames. Judge it on the server using receive time with a small grace, like parries ([[Block Parry and Posture]]).
- **No tech on slams:** slams are the payoff for a juggle; the escape is the evasive before the slam.
- **Evasive / ragdoll cancel:** usable during air stun or knockdown, long cooldown (TSB-style). It calls the juggle's escape path on the server.
- **"True" routes:** a slam that comes out inside existing hitstun can't be cancelled if the evasive is disabled during hitstun of certain moves. Decide per move whether evasive works during it; TSB's community "true downslam" (two M1s, jump, third M1 in the air, downslam) relies on exactly that kind of rule. [Community, Bloxodes]

## 5. Server handling (untested sketch)

```lua
--!strict
-- ServerScriptService/Combat/GroundRules.luau  (UNTESTED sketch)
local Workspace = game:GetService("Workspace")

local OTG_DAMAGE = 0.5
local MAX_OTG_PER_COMBO = 1
local MAX_BOUNCES = 1
local MAX_WALL_HITS = 1

type Counts = { otg: number, bounces: number, walls: number }
local perVictim: { [Model]: Counts } = {}

local GroundRules = {}

local function counts(victim: Model): Counts
	local c = perVictim[victim]
	if not c then
		c = { otg = 0, bounces = 0, walls = 0 }
		perVictim[victim] = c
	end
	return c
end

-- Call when the combo record for this victim ends (drop timeout, cap, death).
function GroundRules.reset(victim: Model)
	perVictim[victim] = nil
end

-- Is a hit on a downed victim allowed, and with what damage multiplier?
function GroundRules.otg(victim: Model): (boolean, number)
	local now = Workspace:GetServerTimeNow()
	local untilT = victim:GetAttribute("OTGUntil") :: number? or 0
	local c = counts(victim)
	if now > untilT or c.otg >= MAX_OTG_PER_COMBO then
		return false, 0
	end
	c.otg += 1
	victim:SetAttribute("OTGUntil", 0) -- one hit closes the window
	return true, OTG_DAMAGE
end

-- Should this slam bounce, or become a plain knockdown?
function GroundRules.allowBounce(victim: Model): boolean
	local c = counts(victim)
	if c.bounces >= MAX_BOUNCES then return false end
	c.bounces += 1
	return true
end

-- Wall bounce the first time per combo, splat afterwards. The count survives changing walls.
function GroundRules.wallOutcome(victim: Model): "bounce" | "splat"
	local c = counts(victim)
	c.walls += 1
	return if c.walls <= MAX_WALL_HITS then "bounce" else "splat"
end

return GroundRules
```

Wire `allowBounce` into the spike branch of `AirCombo.onHit` (set `j.bounce` from it) and `wallOutcome` into the knockback wall prediction.

## Common mistakes
- Unlimited ground bounces: slam, bounce, slam, bounce becomes a loop.
- OTG with no window and no cap: downed players get hit until they die.
- Bounce too low to catch at real ping (under about 0.25 s airborne).
- Slam landing decided by the victim's client: it can lie and it's late; the server predicts and decides.
- Ledge slams that bounce off thin air because the floor point was never checked.
- No landing tech and no evasive: the victim has no counterplay to any juggle.
- Wall-hit count reset when the victim hits a different wall.

## Checklist
- [ ] Each landing outcome has a state, a duration and a get-up rule.
- [ ] Ground bounce and wall bounce once per combo; the second becomes knockdown/splat.
- [ ] OTG window, cap and damage multiplier in data.
- [ ] Bounce velocity tested to give ≥0.25 s airborne if meant to be caught.
- [ ] Ledge case handled; fall timeout.
- [ ] Landing tech on soft landings; evasive rules per move.

## Sources
- [YouTube: Tekken 8 combo system explained](https://www.youtube.com/watch?v=fT49KdOjfbI) (one tornado per combo, wall carry soft limit of about three hits, wall count kept across walls, grounded hit at 50% scaling)
- [YouTube: The hidden math behind Smash knockback](https://www.youtube.com/watch?v=CxvdO_kkXmY) (wall collisions, teching, untechable hits at high knockback)
- [YouTube: MrWonderHow, Anime Fighter EP6](https://www.youtube.com/watch?v=LjfSuv1UVeA) (spike ends the juggle, knockdown flag on landing)
- [Bloxodes: TSB techniques](https://bloxodes.com/wiki/the-strongest-battlegrounds/techniques) (true downslam, double downslam, wake-up dash; community)
- [Roblox docs: WorldRoot Raycast / Blockcast](https://create.roblox.com/docs/reference/engine/classes/WorldRoot)
- Builds on [[Throw Feel and Wall Impacts]], [[Ragdoll on R6]], [[Stun Hitstun and Knockback]]

Related: [[Launchers and Air Combo System]] · [[Slam and Launch VFX]] · [[Uppercut Slam and Aerial Animations on R6]] · [[Combat Systems MOC]]
