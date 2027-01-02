---
tags: [combat, cooldowns, stamina, mana, ether, resources, rate-limit]
source_confidence: medium
updated: 2026-11-04
---
# Cooldowns Stamina and Resources

> [!tldr]
> - Cooldowns are **server-time timestamps** (`readyAt[moveId]`). The client keeps a copy only for UI and early rejection. Replicate `readyAt` as attributes or a single cooldown message so both sides read the same clock (`workspace:GetServerTimeNow()`).
> - Stamina gates **movement and defence** (sprint, dash, block upkeep). Mana or ether gates **abilities** (Deepwoken mantras use ether). Posture is a separate guard meter ([[Block Parry and Posture]]).
> - Regen has a **delay** after spending (about 0.8–1.5 s), then a rate. **Exhaustion lockout** at 0 (about 1.5–2 s) stops edge-spamming.
> - Combine cooldowns and rate limits: the cooldown is the design rule, and the rate limiter is the abuse guard on the remote, set 1.5–2× above the fastest legitimate use.
> - Show every resource clearly. A hidden cooldown feels like a dropped input.

## Resource roles

| Resource | Spent by | Regen | Lockout | Design purpose |
|---|---|---|---|---|
| Stamina | Sprint (per s), dash, roll cancel, climb, block (optional) | 1 s delay, 20–30/s | 1.5 s at 0 | Limits mobility and escape spam |
| Mana / ether | Skills, mantras, mantra feints | Slow passive, or charge (hold a key) | — | Paces abilities |
| Posture | Taking blocked hits | 1.2 s delay, 10–20/s | Guard break | Rewards pressure |
| Ultimate / awakening meter | Gained by dealing and taking damage | — | — | Comeback / climax |
| Charges | Dash, evasives | One per N s | — | Lets players chain 2 dashes, then wait |

Deepwoken: mantra feints cost ether but reset the mantra cooldown (Controls wiki, community). This is a useful pattern because spending a resource buys flexibility.

## Server cooldown store (untested)

```lua
--!strict
-- ServerScriptService/Combat/Cooldowns.luau  (UNTESTED sketch)
local Workspace = game:GetService("Workspace")

local Cooldowns = {}
local ready: { [Model]: { [string]: number } } = {}

local function now(): number return Workspace:GetServerTimeNow() end

function Cooldowns.isReady(char: Model, id: string): boolean
	local t = ready[char]
	return t == nil or (t[id] or 0) <= now()
end

function Cooldowns.start(char: Model, id: string, duration: number)
	local t = ready[char] or {}
	ready[char] = t
	t[id] = now() + duration
	char:SetAttribute("CD_" .. id, t[id]) -- the client UI draws (readyAt - GetServerTimeNow())
end

function Cooldowns.refund(char: Model, id: string, fraction: number)
	local t = ready[char]
	if not t or not t[id] then return end
	local remaining = math.max(0, t[id] - now())
	t[id] = now() + remaining * (1 - fraction)
	char:SetAttribute("CD_" .. id, t[id])
end

function Cooldowns.clear(char: Model)
	ready[char] = nil
end

return Cooldowns
```

Attribute names must be valid: letters, digits and underscores, up to 100 characters. Keep move ids simple (`CD_Heavy`, `CD_Skill1`).

## Stamina (untested)

```lua
--!strict
local Workspace = game:GetService("Workspace")

type Stamina = { value: number, max: number, lastSpend: number, lockUntil: number }

local REGEN_DELAY, REGEN_RATE, LOCKOUT = 1.0, 25, 1.5

local function trySpend(s: Stamina, cost: number): boolean
	local t = Workspace:GetServerTimeNow()
	if t < s.lockUntil or s.value < cost then return false end
	s.value -= cost
	s.lastSpend = t
	if s.value <= 0 then
		s.value = 0
		s.lockUntil = t + LOCKOUT
	end
	return true
end

local function regen(s: Stamina, dt: number)
	local t = Workspace:GetServerTimeNow()
	if t - s.lastSpend >= REGEN_DELAY and t >= s.lockUntil then
		s.value = math.min(s.max, s.value + REGEN_RATE * dt)
	end
end
```

Replicate `value` as an attribute at most about 10 times a second, and only when it changes by ≥1. The client can interpolate the bar.

### Sprint drain
Sprinting is a client movement state. The client requests `Sprint(true)` and the server drains stamina per Heartbeat while it is true. When stamina runs out, the server sets `Sprinting=false` and the client obeys. The server compares observed root speed with the allowed speed to catch clients that keep sprinting ([[Anti-Exploit for Combat]]).

## Cooldown design notes
- **Global cooldown (GCD)** of about 0.2–0.4 s between skills prevents frame-perfect skill stacking and burst one-shots.
- **Cooldown starts at cast or at end?** Starting at cast is simpler. Starting at end prevents long channels from effectively shortening the cooldown.
- **Whiff vs hit:** some games refund part of a cooldown on hit (aggression) or on whiff (anti-frustration). Pick one and document it.
- Stun **does not pause** cooldowns, but cancelled skills (interrupted in startup) may refund 50%.

## Common mistakes
- Cooldown tables keyed by player **name** and never cleared on leave. Key by `Player` or `Model` and clean up.
- `tick()` on the client compared against the server's `os.clock()`. Different clocks. Use `GetServerTimeNow` on both.
- Cooldowns only on the client.
- Stamina regen with no delay, so players hover at 1 stamina and never commit.
- One shared debounce for every action.
- Replicating stamina every frame (bandwidth).

## Checklist
- [ ] Server timestamps for every cooldown; client mirrors via attributes.
- [ ] Stamina: delay, rate, lockout; sprint drained on the server.
- [ ] Mana/ether for skills; feints may cost resources.
- [ ] Global cooldown between skills.
- [ ] Remote rate limits at 1.5–2× legitimate maximum.
- [ ] HUD shows stamina, posture, mana and skill cooldowns.

## Sources
- LihFolk V2: Stamina (atlas), Rate Limiting and Abuse Prevention, Combat Systems Architecture
- [Roblox docs: Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow)
- [Roblox docs: Attributes](https://create.roblox.com/docs/scripting/attributes)
- [Deepwoken Wiki: Controls](https://deepwoken.fandom.com/wiki/Controls) (mantra feint costs ether, resets cooldown)
- [DevForum: What system do big battlegrounds games use for hitboxes](https://devforum.roblox.com/t/what-system-do-big-battlegrounds-games-use-for-hitboxes/3972418) ("never set cooldown on the client")

Related: [[Ability Framework]] · [[Combat Balancing Numbers]] · [[Combat Systems MOC]]
