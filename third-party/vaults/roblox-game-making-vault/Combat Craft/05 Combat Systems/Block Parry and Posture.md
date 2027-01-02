---
tags: [combat, block, parry, posture, guard-break, deepwoken, server-authority]
source_confidence: medium
updated: 2026-11-05
---
# Block Parry and Posture

> [!tldr]
> - **Block** (hold): reduces or negates HP damage, converts the hit into **posture damage** and blockstun, and only works **from the front** (about a 90–120° half-angle check on the server).
> - **Parry** (tap): a short window, typically 0.15–0.30 s from the press. A successful parry negates damage, stuns or staggers the attacker, and often reduces the defender's posture. A **whiffed parry** has a cooldown or vulnerable endlag, which is what makes feints work.
> - **Posture** is a second health bar for guarding. When it fills from blocked hits, the defender is **guard broken**: about 1 s stun plus bonus damage. It regenerates when you aren't blocking or sprinting.
> - Some moves are **unblockable or guard-breaking**: they break guard instantly if blocked and need a parry or dodge. Telegraph them clearly.
> - **Projectiles:** a parry negates the shot; the shooter takes the parried-attacker stun only within 10 studs; a parry never reflects ([[Projectiles in Melee PvP]] §7).
> - The server resolves all of it in `applyHit`, in a fixed order: i-frames, parry window, block (with facing), raw hit.

Revised 2026-11-05: projectile parry rule added (section "Parrying projectiles"): negate, shooter stun 0.40 s only within 10 studs, no reflect from a parry ([[Kit Showcase]] #14).

Revised 2026-11-05: chip range set to **0–15 % per class** (was 0–10 % here and 0–25 % in [[Combat Balancing Numbers]]) and the blocked-M1 posture band extended to +18 for heavy classes, matching the greatsword rows (conflicts 6 and 15 in [[Weapon Movesets - Full Data]]).

Revised 2026-11-05: Deepwoken auto-parry updated from 0.3 s to 0.45 s (21 Mar 2026 patch), as in [[Deepwoken Parry Feint and Posture Numbers]].

## Resolution order (inside applyHit)

```
if victim has IFrameUntil > now           -> "dodged" (no effect)
elif victim.ParryUntil > now and front     -> PARRY: attacker stunned/posture, victim refunded
elif victim is Blocking and front:
     if move.guardBreak                    -> GUARD BREAK
     else posture += move.postureDmg * blockMult
          if posture >= max                -> GUARD BREAK
          else                             -> blockstun, chip damage (0-15%, per class)
else                                       -> HIT: damage, hitstun, knockback
```

Parry checks run **before** block, so a parry press while holding block still parries. Deepwoken lets you parry out of a held block.

## Parry design knobs

| Knob | Typical range | Effect |
|---|---|---|
| Window | 0.15–0.30 s | Bigger is easier. The LihFolk reference used 0.26 s |
| Grace for latency | +0.05–0.08 s | Server-side, from receive time ([[Server Validation and Lag Compensation]]) |
| Whiff penalty | 0.4–1.2 s cooldown, or forced block/endlag | Makes spamming bad and feints strong |
| Success reset | Success resets the parry cooldown | Rewards reading strings (Deepwoken: a successful parry lets you parry again immediately; community wiki) |
| Attacker punishment | Stagger 0.5–1.0 s, or +posture | PvE bosses often take a long stagger (reference: 2.2 s) |
| Defender reward | −posture, small heal, or meter | Deepwoken: parrying restores posture (wiki) |
| Parry vs multi-hit | Per hit, or the whole move | Deciding per hit lets multi-hits beat early parries |

**Deepwoken numbers (wiki, rev. Oct-Nov 2026; pass 2):** parry cooldown 1.2 s, reset on success; **0.45 s auto-parry after a successful parry** (0.3 s before the 21 Mar 2026 patch; the wiki page is stale; this is not the parry window); guard-break stun 1.05 s (two wiki pages agree); base hitstun about 0.9 s; parry works from any direction, block is front-only. The **base parry window is unpublished**: the 0.5 s figure is an old fan Q&A. Full table and disagreements: [[Deepwoken Parry Feint and Posture Numbers]].

## Parrying projectiles (decided 2026-11-05)

The parry window, grace and defender reward are the same as for melee. Only the attacker side changes:

| | Melee hit | Projectile hit (`Projectile` tag) |
|---|---|---|
| Damage, posture, hitstun to the defender | None | None (the shot is negated and removed) |
| Attacker stun | 0.40 s ([[Choosing Parry and Feint Values for Roblox]]) | 0.40 s only if the shooter is **within 10 studs** at server resolve; otherwise none |
| Attacker posture | As the posture table below | Only inside 10 studs |
| Reflect | — | Never from a parry; only from a reflect counter ([[Counter Stances and Reversals]]) |
| Volley | — | Each shard parried separately; success refunds the whiff cooldown |

The stun is there so the parrier's fastest swing lands first; beyond reach it buys nothing and only punishes a shooter who may not see the parry. Full rule and server check: [[Projectiles in Melee PvP]] §7.

## Posture design

| Rule | Typical |
|---|---|
| Max posture | 100 (Deepwoken builds scale it; a community guide wants about 40 extra "posture" stat for PvP) |
| Blocked M1 | +8–15 for light and medium classes; heavy classes up to +18 (greatsword 18, finisher 25), so a blocked greatsword string (79) still needs a heavy or crit to break a full bar ([[Greatswords and Heavy Weapons]]) |
| Chip (HP through block) | 0–15 % of the hit's damage, per class: fists 0, sword and spear 5, dagger and greatsword 10, scythe 15 ([[Combat Balancing Numbers]]); none on parries or guard breaks |
| Blocked heavy / critical | +25–40 |
| Parried attack (attacker side) | +posture to the **attacker**. Deepwoken: the more posture damage your attack deals, the more you take back when it's parried (community guide) |
| Regen | Starts 1.0–1.5 s after the last posture damage, at 10–20/s; paused while blocking or sprinting |
| Guard break | Stun 1.0–1.2 s, the next hit deals bonus damage or a critical, posture resets to 0 or 50% |

**Posture stacking** is pressure play in Deepwoken: feint M1s to bait parries, hit the block, and mix in mantras until the bar fills. The counter is to **roll, then parry**, so a feint never lands on your block. Your design should give the defender this kind of answer.

## Facing check (untested)

```lua
--!strict
local function isFrontal(victimRoot: BasePart, attackerPos: Vector3, halfAngleDeg: number): boolean
	local toAttacker = (attackerPos - victimRoot.Position) * Vector3.new(1, 0, 1)
	if toAttacker.Magnitude < 0.5 then return true end
	local look = victimRoot.CFrame.LookVector * Vector3.new(1, 0, 1)
	return look.Unit:Dot(toAttacker.Unit) >= math.cos(math.rad(halfAngleDeg))
end
```

Use the **victim's server CFrame**. The victim's client owns its rotation and replicates it, so this is the victim's own recent facing, which favours the defender. That is the right bias for blocks.

## Server guard state (untested)

```lua
--!strict
-- ServerScriptService/Combat/Guard.luau  (UNTESTED sketch)
local Workspace = game:GetService("Workspace")

export type GuardCfg = {
	parryWindow: number, parryGrace: number, parryCooldown: number,
	postureMax: number, regenDelay: number, regenRate: number, breakStun: number,
}

local CFG: GuardCfg = {
	parryWindow = 0.22, parryGrace = 0.06, parryCooldown = 1.0,
	postureMax = 100, regenDelay = 1.2, regenRate = 15, breakStun = 1.05,
}

type G = { blocking: boolean, parryUntil: number, parryReadyAt: number, posture: number, lastPostureHit: number }
local guards: { [Model]: G } = {}

local Guard = {}

local function g(char: Model): G
	local x = guards[char]
	if not x then
		x = { blocking = false, parryUntil = 0, parryReadyAt = 0, posture = 0, lastPostureHit = 0 }
		guards[char] = x
	end
	return x
end

function Guard.pressParry(char: Model): boolean
	local x, now = g(char), Workspace:GetServerTimeNow()
	if now < x.parryReadyAt then return false end
	x.parryUntil = now + CFG.parryWindow + CFG.parryGrace
	x.parryReadyAt = now + CFG.parryCooldown -- refunded on success
	char:SetAttribute("ParryUntil", x.parryUntil)
	return true
end

function Guard.setBlocking(char: Model, on: boolean)
	g(char).blocking = on
	char:SetAttribute("Blocking", on)
end

export type GuardResult = "Parried" | "Blocked" | "GuardBroken" | "Hit"

function Guard.resolve(char: Model, frontal: boolean, postureDmg: number, guardBreak: boolean): GuardResult
	local x, now = g(char), Workspace:GetServerTimeNow()
	if frontal and now <= x.parryUntil then
		x.parryUntil = 0
		x.parryReadyAt = now -- success resets the cooldown
		x.posture = math.max(0, x.posture - 10)
		return "Parried"
	end
	if frontal and x.blocking then
		if guardBreak then
			x.posture = 0
			return "GuardBroken"
		end
		x.posture += postureDmg
		x.lastPostureHit = now
		if x.posture >= CFG.postureMax then
			x.posture = 0
			return "GuardBroken"
		end
		char:SetAttribute("Posture", x.posture)
		return "Blocked"
	end
	return "Hit"
end

function Guard.regen(dt: number)
	local now = Workspace:GetServerTimeNow()
	for char, x in guards do
		if not x.blocking and x.posture > 0 and now - x.lastPostureHit >= CFG.regenDelay then
			x.posture = math.max(0, x.posture - CFG.regenRate * dt)
			char:SetAttribute("Posture", x.posture)
		end
	end
end

return Guard
```

The caller turns the result into consequences. On `Parried`: interrupt the attacker for the parry stagger and add posture to them. On `GuardBroken`: interrupt the victim for `breakStun`. On `Blocked`: interrupt the victim with blockstun, and chip damage is optional.

## Block movement and stamina
- Blocking slows walk speed (Deepwoken-like: about 50–60%) and prevents sprinting.
- Optional: blocking drains stamina or mana. Don't stack both posture and stamina drain unless you mean to.
- Holding block is a separate intent (`Guard(true/false)`). Rate-limit the toggles (about 10/s).

## Common mistakes
- 360° blocks. The open-source "Simple Combat System" had this and later fixed it.
- A parry boolean set to true on the client. The server must open the window from its own receive time.
- A parry implemented as `wait(0.5)` and then false, with the debounce on the server script shared by all players. Seen in a beginner tutorial: one global debounce.
- No whiff penalty, so mashing parry beats everything.
- A parry window opened from the client timestamp. A cheater sends "I pressed 300 ms ago."
- Guard-break attacks with no distinct telegraph (a glow, sound or flash).
- Posture that never regenerates, or regenerates while blocking.

## Checklist
- [ ] Projectile parry: negate, shooter stun only within 10 studs, no reflect from a parry.
- [ ] Resolve order: i-frames, parry, block, hit; frontal check for parry and block.
- [ ] Parry window from server receive time plus grace; whiff cooldown; success refunds it.
- [ ] Posture with regen delay, regen rate and guard-break stun; UI bar from an attribute.
- [ ] Guard-break and unblockable moves flagged in data and telegraphed.
- [ ] Feints interact with parry cooldown ([[Input Buffering Cancels and Feints]]).
- [ ] Two-client latency test: parry at 50, 150 and 250 ms.

## Sources
- LihFolk V2: Combat Systems Architecture (parry 0.26 s, block 25%, re-arm 0.55 s); Teardown - Deepwoken
- [Deepwoken Wiki: Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (community; posture regen, 1.2 s parry cooldown)
- [Deepwoken Wiki: Talents](https://deepwoken.fandom.com/wiki/Talents) (1.05 s guard-break stun)
- [Deepwoken Wiki discussion: Parry frames](https://deepwoken.fandom.com/f/p/4400000000000533285)
- [Deepwoken Wiki: Terminology](https://deepwoken.fandom.com/wiki/Terminology_(game))
- [YouTube: Frznmt - Feinting Masterclass (Deepwoken)](https://www.youtube.com/watch?v=vsyeUJs7nTU)
- [YouTube: Verity - How to Make a Parry System in Under 10 Minutes](https://www.youtube.com/watch?v=H3YLqg_s5dU) (anti-pattern: Touched plus a global debounce)
- [DevForum: Someone knows how to do a good combat and parry system?](https://devforum.roblox.com/t/someone-knows-how-to-do-a-good-combat-and-parry-system/1700810)
- [DevForum: Open Source Simple Combat System](https://devforum.roblox.com/t/open-source-simple-combat-system-with-blocking-and-stun/2484521)

Related: [[Stun Hitstun and Knockback]] · [[Hit-Stop and Impact Frames]] · [[Combat Systems MOC]]
