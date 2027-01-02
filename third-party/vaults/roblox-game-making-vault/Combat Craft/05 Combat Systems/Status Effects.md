---
tags: [combat, status-effects, buffs, debuffs, dot, luau]
source_confidence: medium
updated: 2026-11-04
---
# Status Effects

> [!tldr]
> - A status effect is `{id, source, stacks, expiresAt, tickInterval, data}` stored on the **server** per character. Expose it to clients as a compact attribute or replicated list for icons and VFX.
> - Define **stacking rules** per effect: refresh, extend, stack intensity (capped), or ignore.
> - Tick damage-over-time from **one central Heartbeat loop** with accumulated time, never one `while true do wait()` thread per effect.
> - Effects modify the pipeline through **hooks**: damage taken/dealt multipliers, speed multipliers, "can act" flags. Don't let an effect write Humanoid properties directly. The central system recomputes WalkSpeed from all active modifiers.
> - Hard CC (stun, freeze, sleep) goes through the stun system's `max` deadlines plus immunity ([[Stun Hitstun and Knockback]]).

## Common combat statuses

| Status | Effect | Stacking | Typical |
|---|---|---|---|
| Burn | DoT | Refresh duration, stack intensity ×3 max | 2 dmg / 0.5 s for 3 s |
| Bleed | DoT that grows when the victim moves or sprints | Stack ×5 | |
| Poison | DoT, reduces healing | Refresh | |
| Slow | WalkSpeed ×0.6–0.8 | Strongest wins | 1–3 s |
| Root | Can't move, can act | Refresh | 0.5–1.5 s |
| Silence | Skills disabled, M1 OK | Refresh | 2–4 s |
| Freeze | Hard stun + immunity after | Max deadline | 1.2 s then 2 s immunity (vault reference) |
| Armor break | +posture damage taken | Refresh | |
| Damage buff | Dealt ×1.2–1.5 | Strongest wins, cap | Reference capped at 1.5× for 12 s |
| Combat tag | In combat (blocks leaving, regen, menus) | Refresh | 15–30 s after damage |

The **combat tag** matters in a Deepwoken-style game. Deepwoken punishes combat logging, so tag both players when damage happens, and handle `PlayerRemoving` while tagged as a death or penalty ([[Deepwoken Mechanics Reference]]).

## Status service (untested)

```lua
--!strict
-- ServerScriptService/Combat/StatusService.luau  (UNTESTED sketch)
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

export type StackRule = "Refresh" | "Extend" | "Intensity" | "Ignore"
export type EffectDef = {
	id: string, rule: StackRule, maxStacks: number,
	tick: number?, onTick: ((victim: Model, stacks: number, source: Model?) -> ())?,
	speedMult: number?, dealtMult: number?, takenMult: number?, silence: boolean?,
}
type Active = { def: EffectDef, stacks: number, expiresAt: number, nextTick: number, source: Model? }

local StatusService = {}
local active: { [Model]: { [string]: Active } } = {}

local function now(): number return Workspace:GetServerTimeNow() end

local function publish(victim: Model)
	local list = active[victim]
	local ids = {}
	if list then
		for id, a in list do table.insert(ids, id .. ":" .. a.stacks) end
	end
	victim:SetAttribute("Statuses", table.concat(ids, ",")) -- clients parse for icons/VFX
end

function StatusService.apply(victim: Model, def: EffectDef, duration: number, source: Model?)
	local list = active[victim] or {}
	active[victim] = list
	local t = now()
	local a = list[def.id]
	if not a then
		list[def.id] = { def = def, stacks = 1, expiresAt = t + duration, nextTick = t + (def.tick or math.huge), source = source }
	elseif def.rule == "Refresh" then
		a.expiresAt = math.max(a.expiresAt, t + duration)
	elseif def.rule == "Extend" then
		a.expiresAt += duration
	elseif def.rule == "Intensity" then
		a.stacks = math.min(def.maxStacks, a.stacks + 1)
		a.expiresAt = math.max(a.expiresAt, t + duration)
	end
	publish(victim)
end

function StatusService.multiplier(victim: Model, field: "speedMult" | "dealtMult" | "takenMult"): number
	local m = 1
	local list = active[victim]
	if list then
		for _, a in list do
			local v = a.def[field]
			if v then m *= v end
		end
	end
	return m
end

RunService.Heartbeat:Connect(function()
	local t = now()
	for victim, list in active do
		if not victim.Parent then active[victim] = nil; continue end
		local changed = false
		for id, a in list do
			if t >= a.expiresAt then
				list[id] = nil
				changed = true
			elseif a.def.onTick and t >= a.nextTick then
				a.nextTick += a.def.tick :: number
				a.def.onTick(victim, a.stacks, a.source)
			end
		end
		if changed then publish(victim) end
	end
end)

function StatusService.clear(victim: Model)
	active[victim] = nil
	victim:SetAttribute("Statuses", "")
end

return StatusService
```

DoT damage should still go through `applyHit` (or a `applyDot` branch of it) with `kind = "dot"`, so i-frames, damage reduction and kill credit stay consistent. Usually DoT ignores block and parry.

## Speed composition
Base WalkSpeed × status `speedMult` × state modifiers (blocking 0.55, attacking 0.3–0.6, stunned → `StunSpeed`) → one value. The server computes it and writes `Humanoid.WalkSpeed`, and the client mirrors it. Never have two scripts set WalkSpeed.

## Common mistakes
- A thread per effect with `wait()` loops (leaks, drift, errors that never stop).
- Effects that set `WalkSpeed = 8` directly; another sets 16 and they fight.
- No stacking rules, so 10 burns tick 10× per frame.
- Statuses not cleared on death or respawn.
- DoT bypassing kill credit and i-frames.

## Checklist
- [ ] Effects are data with a stack rule and max stacks.
- [ ] One Heartbeat loop; time-based ticks.
- [ ] Multipliers composed centrally (speed, dealt, taken).
- [ ] Attribute or list replicated for UI and VFX.
- [ ] Cleared on death/respawn; combat tag handled on leave.

## Sources
- LihFolk V2: Combat Systems Architecture (freeze 1.2 s + 2 s immunity, damage buff cap); Server-Authoritative Freeze and Stun Timestamps; Teardown - Deepwoken (combat tag)
- [DevForum: WCS - A combat system framework (status effects)](https://devforum.roblox.com/t/25-wcs-a-combat-system-framework/2843521)
- [Roblox docs: RunService.Heartbeat](https://create.roblox.com/docs/reference/engine/classes/RunService#Heartbeat)

Related: [[Ability Framework]] · [[Combat State Machine]] · [[Combat Systems MOC]]
