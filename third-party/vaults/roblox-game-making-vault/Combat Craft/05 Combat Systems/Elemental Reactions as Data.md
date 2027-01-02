---
tags: [combat, elements, reactions, status-effects, data-driven, determinism, server-authority, luau, lune, testing, icd]
source_confidence: medium (aura, gauge, reaction coefficient, ICD and reaction priority mechanics from the Genshin Impact wiki's community-researched pages; Deepwoken steam cooldown and burn rules from the Deepwoken wiki; the pure resolver ran under Lune 0.10.5, 58 checks, not type-checked by luau-analyze; the server wiring is UNTESTED)
updated: 2026-11-05
---
# Elemental Reactions as Data

> [!tldr]
> - Split the system into **three layers**: element **tags** on hits (`element`, `gauge`), **auras** on targets (one per element, a gauge that decays), and a **reaction table** (aura + trigger → reaction) that is pure data. Status effects ([[Status Effects]]) stay the body-side truth; the reaction layer only emits events.
> - The resolver is a **pure function**: `resolve(config, targetState, hit) → (newState, events)`. No engine calls, no randomness, no dependence on table order. Same inputs, same outputs, on any server. It ran under Lune: **58 checks pass**, including 300 random hit sequences giving identical events with the reaction table shuffled, and a mutation test (sorting disabled) that the checks caught.
> - **Deterministic order per hit:** expire decayed auras (sorted) → application cooldown (ICD) → reactions sorted by `priority`, then `id` → opposites cancel → apply or refresh the trigger's aura → enforce the aura cap. Across hits, use the batched, sorted step from [[Clashes Trades and Attack Priority]].
> - **Spam guards are data:** ICD of 2.5 s or every 3rd hit per attacker and move group (Genshin's standard), one reaction per hit, 2 auras per target, per-target reaction cooldowns (5 s for steam, as in Deepwoken's Flashboil), and reaction-made applications can't spread again.
> - Resolve elements **after** the defence check (block, parry, dodge) and **before** damage is committed, because amplifying reactions scale the triggering hit.

Canonical name: `VfxHint` is a `ReactionFx` record in `CombatFx`, range-culled instead of `FireAllClients`; see [[Combat Network Protocol]].

Labels: **[Wiki]** game wikis · **[Ran]** run under Lune 0.10.5 · **[Untested]** written, not run · **[Rule of thumb]**.

## 1. The model

| Piece | Lives in | Shape | Notes |
|---|---|---|---|
| Element tag | Each hit in the move's data | `element: Element?`, `gauge: 1 \| 2` | 1 = light application, 2 = heavy. An addition to the per-hit `status` field in [[Move Data Schema v2 Proposal]] (still awaiting your decision) |
| Element definition | `ReactionConfig` | `canAura`, `auraDuration`, `maxGauge`, `opposes` | Wind can't linger (Genshin's Anemo and Geo can't either **[Wiki]**) |
| Aura | Server, per target | `{ element, gauge, decayPerSec, updatedAt }` | Gauge decays linearly; refreshing keeps the old decay rate (Genshin's decay-rate inheritance **[Wiki]**) |
| Reaction definition | `ReactionConfig` | aura, trigger, kind, priority, coefficient, cooldown, payload | Kinds: Amplify, Transform, Cancel, Spread, Detonate |
| Event | Resolver output | `Reaction`, `AuraApplied`, `AuraRemoved`, `IcdSkip`, `OnCooldown` | The server turns events into damage, posture, statuses and VFX hints |

### Borrowed from Genshin, simplified **[Wiki]**

| Genshin rule | Genshin value | Ours |
|---|---|---|
| Aura tax | Aura gets 80% of the applied gauge | Same (`auraTax = 0.8`) |
| Aura duration | `2.5 × gauge + 7` seconds | `auraDuration × gauge` per element (Fire 4 s, Ice 5 s, Lightning 3 s, Shadow 6 s, Metal 12 s, Blood 10 s): PvP fights are short |
| Reaction cost | `aura − coefficient × trigger`; coefficients 2, 1 or 0.5 by reaction | Same formula; coefficient per reaction in data |
| Amplifying reactions | 2× "forward" or 1.5× "reverse" multiplier on the triggering hit | Supported (`multiplier`), unused in our first table: a 2× hit is too swingy in duels |
| Transformative reactions | Separate damage instance, can't crit | Our Transform and Detonate kinds; their damage still goes through `applyHit` with `kind = "reaction"` |
| ICD | 2.5 s or 3 hits, per attacker and per target; the 3-hit reset doesn't restart the timer | Same |
| Simultaneous auras | A priority table per applied element; leftovers can trigger the next reaction | Priority per reaction; **one reaction per hit** (readability over depth) |

## 2. The resolver (ran in Lune)

`ReplicatedStorage/Combat/ElementReactions.luau`. Pure Luau; the only globals used are `math`, `table` and `string`, so the same file runs in Lune and in Roblox.

```lua
--!strict
-- ElementReactions.luau: pure, engine-free reaction resolver (no Roblox APIs, no randomness).
-- Same state + same hit + same time => same result. Ran under Lune (see test.luau).

export type Element = "Fire" | "Ice" | "Lightning" | "Wind" | "Shadow" | "Metal" | "Blood"
export type ReactionKind = "Amplify" | "Transform" | "Cancel" | "Spread" | "Detonate"

export type ElementDef = {
	canAura: boolean, -- Wind can't linger (like Genshin Anemo); it only triggers
	auraDuration: number, -- seconds a 1-unit application lasts
	maxGauge: number,
	opposes: { Element }?, -- opposite auras are removed even when the reaction is on cooldown
}

export type ReactionDef = {
	id: string,
	cooldownKey: string, -- shared by both directions of a symmetric reaction
	aura: Element,
	trigger: Element,
	kind: ReactionKind,
	priority: number, -- lower runs first (per trigger element)
	coefficient: number, -- aura gauge consumed per unit of trigger gauge
	consumeTrigger: boolean, -- if true the trigger leaves no aura of its own
	targetCooldown: number, -- seconds, per target and cooldownKey
	multiplier: number?, -- Amplify: scales the triggering hit
	burstPerGauge: number?, -- Detonate/Transform: flat damage per consumed aura unit
	posture: number?, -- flat posture damage
	spreadRadius: number?, -- Spread: studs
	applyStatus: { id: string, duration: number }?,
}

export type Aura = { element: Element, gauge: number, decayPerSec: number, updatedAt: number }

export type IcdState = { timerStart: number, count: number }

export type TargetState = {
	auras: { [Element]: Aura },
	reactionReadyAt: { [string]: number },
	icd: { [string]: IcdState },
}

export type Hit = {
	attackerId: string,
	icdGroup: string, -- moves that share an ICD use the same group id
	element: Element?,
	gauge: number, -- 1 = light, 2 = heavy application
	at: number, -- server time
	depth: number?, -- 0 = direct hit; 1 = applied by a reaction (cannot Spread again)
}

export type Event = {
	kind: "Reaction" | "AuraApplied" | "AuraRemoved" | "IcdSkip" | "OnCooldown",
	id: string?,
	element: Element?,
	consumed: number?,
	multiplier: number?,
	damage: number?,
	posture: number?,
	spreadRadius: number?,
	spreadElement: Element?,
	spreadGauge: number?,
	applyStatus: { id: string, duration: number }?,
}

export type Config = {
	elements: { [Element]: ElementDef },
	reactions: { ReactionDef },
	maxAuras: number,
	maxReactionsPerHit: number,
	auraTax: number, -- fraction of trigger gauge that becomes aura
	icdSeconds: number,
	icdHits: number,
}

local M = {}

local EPS = 1e-6

local function currentGauge(a: Aura, now: number): number
	return math.max(0, a.gauge - a.decayPerSec * (now - a.updatedAt))
end
M.currentGauge = currentGauge

local function copyState(s: TargetState): TargetState
	local auras = {}
	for k, a in s.auras do
		auras[k] = { element = a.element, gauge = a.gauge, decayPerSec = a.decayPerSec, updatedAt = a.updatedAt }
	end
	local ready = table.clone(s.reactionReadyAt)
	local icd = {}
	for k, v in s.icd do
		icd[k] = { timerStart = v.timerStart, count = v.count }
	end
	return { auras = auras, reactionReadyAt = ready, icd = icd }
end

function M.newTarget(): TargetState
	return { auras = {}, reactionReadyAt = {}, icd = {} }
end

-- Genshin-style ICD: element applies on the 1st hit, then every `icdHits`-th hit, or when the timer runs out.
local function passesIcd(cfg: Config, s: TargetState, hit: Hit): boolean
	local key = hit.attackerId .. "|" .. hit.icdGroup
	local st = s.icd[key]
	if not st or hit.at - st.timerStart >= cfg.icdSeconds - EPS then
		s.icd[key] = { timerStart = hit.at, count = 1 }
		return true
	end
	st.count += 1
	if st.count > cfg.icdHits then
		st.count = 1 -- the hit counter resets; the timer does not
		return true
	end
	return false
end

-- Sorted candidate list: priority, then id (stable, independent of table order).
local function candidates(cfg: Config, s: TargetState, trigger: Element): { ReactionDef }
	local list = {}
	for _, r in cfg.reactions do
		if r.trigger == trigger and s.auras[r.aura] then
			table.insert(list, r)
		end
	end
	table.sort(list, function(a, b)
		if a.priority ~= b.priority then
			return a.priority < b.priority
		end
		return a.id < b.id
	end)
	return list
end

local function sortedElements(t: { [Element]: Aura }): { Element }
	local keys = {}
	for k in t do
		table.insert(keys, k)
	end
	table.sort(keys)
	return keys
end

function M.resolve(cfg: Config, state: TargetState, hit: Hit): (TargetState, { Event })
	local s = copyState(state)
	local events: { Event } = {}
	local now = hit.at
	local element = hit.element
	if not element or hit.gauge <= 0 then
		return s, events
	end

	-- 1. Expire decayed auras (sorted, so event order is stable).
	for _, k in sortedElements(s.auras) do
		if currentGauge(s.auras[k], now) <= EPS then
			s.auras[k] = nil
			table.insert(events, { kind = "AuraRemoved", element = k })
		end
	end

	-- 2. ICD: the hit still deals its damage elsewhere; it just doesn't apply the element.
	if not passesIcd(cfg, s, hit) then
		table.insert(events, { kind = "IcdSkip", element = element })
		return s, events
	end

	local remaining = hit.gauge
	local reactionsDone = 0
	local depth = hit.depth or 0

	-- 3. Reactions in priority order.
	for _, r in candidates(cfg, s, element) do
		if reactionsDone >= cfg.maxReactionsPerHit or remaining <= EPS then
			break
		end
		local aura = s.auras[r.aura]
		if not aura then
			continue -- consumed by an earlier reaction this hit
		end
		if r.kind == "Spread" and depth >= 1 then
			continue -- reaction-made applications never spread again (no chain loops)
		end
		local readyAt = s.reactionReadyAt[r.cooldownKey] or -math.huge
		if now < readyAt - EPS then
			table.insert(events, { kind = "OnCooldown", id = r.id })
			continue
		end
		local before = currentGauge(aura, now)
		local consumed = math.min(before, r.coefficient * remaining)
		local after = before - consumed
		if after <= EPS then
			s.auras[r.aura] = nil
		else
			aura.gauge = after
			aura.updatedAt = now -- decay rate is inherited, like Genshin
		end
		s.reactionReadyAt[r.cooldownKey] = now + r.targetCooldown
		local ev: Event = {
			kind = "Reaction",
			id = r.id,
			element = r.aura,
			consumed = consumed,
			multiplier = r.multiplier,
			damage = if r.burstPerGauge then r.burstPerGauge * consumed else nil,
			posture = r.posture,
			applyStatus = r.applyStatus,
		}
		if r.kind == "Spread" then
			ev.spreadRadius = r.spreadRadius
			ev.spreadElement = r.aura
			ev.spreadGauge = consumed * 0.5 -- caller re-applies to nearby targets with depth = 1
		end
		table.insert(events, ev)
		if after <= EPS then
			table.insert(events, { kind = "AuraRemoved", element = r.aura })
		end
		reactionsDone += 1
		if r.consumeTrigger then
			remaining = 0
		end
	end

	-- 4. Opposites cancel even without a reaction (e.g. Steam on cooldown).
	local def = cfg.elements[element]
	if remaining > EPS and def.opposes then
		for _, o in def.opposes do
			if s.auras[o] then
				s.auras[o] = nil
				table.insert(events, { kind = "AuraRemoved", element = o })
				remaining = 0
			end
		end
	end

	-- 5. Apply or refresh the trigger's own aura.
	if remaining > EPS and def.canAura then
		local add = math.min(def.maxGauge, remaining * cfg.auraTax)
		local existing = s.auras[element]
		if existing then
			existing.gauge = math.min(def.maxGauge, math.max(currentGauge(existing, now), add))
			existing.updatedAt = now -- keeps its original decay rate
		else
			-- Respect the aura cap: drop the weakest (tie: alphabetical) to make room.
			local count = 0
			for _ in s.auras do
				count += 1
			end
			if count >= cfg.maxAuras then
				local weakest: Element? = nil
				local weakestGauge = math.huge
				for _, k in sortedElements(s.auras) do
					local g = currentGauge(s.auras[k], now)
					if g < weakestGauge - EPS then
						weakest, weakestGauge = k, g
					end
				end
				if weakest then
					s.auras[weakest] = nil
					table.insert(events, { kind = "AuraRemoved", element = weakest })
				end
			end
			s.auras[element] = {
				element = element,
				gauge = add,
				-- lasts auraDuration seconds per unit of trigger gauge (a heavy 2-unit hit lingers twice as long)
				decayPerSec = add / (def.auraDuration * remaining),
				updatedAt = now,
			}
		end
		table.insert(events, { kind = "AuraApplied", element = element })
	end

	return s, events
end

-- Load-time checks: run in CI and at server boot; refuse to start on errors.
function M.validate(cfg: Config): { string }
	local errors = {}
	local seen: { [string]: boolean } = {}
	local pairPrio: { [string]: string } = {}
	for i, r in cfg.reactions do
		local where = "reaction " .. i .. " (" .. tostring(r.id) .. ")"
		if seen[r.id] then
			table.insert(errors, where .. ": duplicate id")
		end
		seen[r.id] = true
		if not cfg.elements[r.aura] then
			table.insert(errors, where .. ": unknown aura element " .. tostring(r.aura))
		elseif not cfg.elements[r.aura].canAura then
			table.insert(errors, where .. ": aura element can never linger")
		end
		if not cfg.elements[r.trigger] then
			table.insert(errors, where .. ": unknown trigger element " .. tostring(r.trigger))
		end
		if r.aura == r.trigger then
			table.insert(errors, where .. ": aura and trigger are the same element")
		end
		if not (r.coefficient > 0) then
			table.insert(errors, where .. ": coefficient must be > 0")
		end
		if not (r.targetCooldown >= 1) then
			table.insert(errors, where .. ": targetCooldown under 1 s invites reaction spam")
		end
		local key = r.trigger .. ">" .. r.aura
		if pairPrio[key] then
			table.insert(errors, where .. ": second reaction for " .. key .. " (also " .. pairPrio[key] .. ")")
		end
		pairPrio[key] = r.id
	end
	return errors
end

-- Expected win rate per element from a matchup matrix (edge in percentage points) and pick rates.
-- matrix[a][b] = edge for a against b (positive = a favoured); mirrors count as 50.
function M.expectedWinRates(
	matrix: { [string]: { [string]: number } },
	pickRates: { [string]: number }
): { [string]: number }
	local out = {}
	for a in pickRates do
		local total, weight = 0, 0
		for b, p in pickRates do
			local edge = if a == b then 0 else (matrix[a] and matrix[a][b]) or -((matrix[b] and matrix[b][a]) or 0)
			total += (50 + edge) * p
			weight += p
		end
		out[a] = total / weight
	end
	return out
end

return M
```

### Design choices in the code

- **Copy in, copy out.** `resolve` copies the target state first, so callers can keep the old state for replays, rollback or debug overlays ([[Combat Debug Overlays]]). The test checks the input isn't mutated.
- **Stable ordering everywhere.** Candidates sort by `priority` then `id`; aura expiry and aura-cap eviction iterate sorted element names. Luau's `pairs` order on string keys isn't guaranteed, so never let it decide an outcome.
- **Cooldowns key on `cooldownKey`, not `id`.** Steam from either direction shares one 5 s cooldown.
- **Opposites cancel without a reaction.** If Steam is on cooldown, Fire on a chilled target still removes Chill and leaves no Fire aura. Burn and Chill never coexist, which matches the visual rule in [[Combining Status Effects Without Clutter]].
- **Spread hands work back to the caller.** The resolver reports radius, element and half the consumed gauge; the server applies it to nearby targets next step with `depth = 1`, and depth-1 hits can't spread again.
- **Aura cap eviction is deterministic:** drop the weakest current gauge; ties go to alphabetical order.

## 3. The reaction table (data)

`ReplicatedStorage/Combat/ReactionConfig.luau`. All numbers are **[Rule of thumb]** starting values; design reasons are in [[Elemental Mechanics Design]] section 4.

```lua
--!strict
-- ReactionConfig.luau: the reaction table as data. All numbers are rule-of-thumb starting values.
local R = require("./ElementReactions")

local elements: { [R.Element]: R.ElementDef } = {
	Fire = { canAura = true, auraDuration = 4, maxGauge = 2, opposes = { "Ice" } },
	Ice = { canAura = true, auraDuration = 5, maxGauge = 2, opposes = { "Fire" } },
	Lightning = { canAura = true, auraDuration = 3, maxGauge = 2 },
	Wind = { canAura = false, auraDuration = 0, maxGauge = 0 },
	Shadow = { canAura = true, auraDuration = 6, maxGauge = 2 },
	Metal = { canAura = true, auraDuration = 12, maxGauge = 4 }, -- rods: long, stack higher
	Blood = { canAura = true, auraDuration = 10, maxGauge = 4 }, -- blood poison: slow build, slow decay
}

local function swirl(aura: R.Element, priority: number): R.ReactionDef
	return {
		id = "Swirl" .. aura, cooldownKey = "Swirl", aura = aura, trigger = "Wind", kind = "Spread",
		priority = priority, coefficient = 0.5, consumeTrigger = true, targetCooldown = 3,
		spreadRadius = 8, burstPerGauge = 4,
	}
end

local reactions: { R.ReactionDef } = {
	-- Fire <-> Ice: cancel into a short steam cloud (Deepwoken Flashboil uses a 5 s per-target cooldown)
	{ id = "SteamFromIce", cooldownKey = "Steam", aura = "Ice", trigger = "Fire", kind = "Cancel",
	  priority = 1, coefficient = 2, consumeTrigger = true, targetCooldown = 5,
	  applyStatus = { id = "SteamCloud", duration = 3 } },
	{ id = "SteamFromFire", cooldownKey = "Steam", aura = "Fire", trigger = "Ice", kind = "Cancel",
	  priority = 1, coefficient = 2, consumeTrigger = true, targetCooldown = 5,
	  applyStatus = { id = "SteamCloud", duration = 3 } },
	-- Ice <-> Lightning: Shatter, a posture burst
	{ id = "ShatterFromIce", cooldownKey = "Shatter", aura = "Ice", trigger = "Lightning", kind = "Transform",
	  priority = 1, coefficient = 1, consumeTrigger = true, targetCooldown = 6, posture = 15, burstPerGauge = 5 },
	{ id = "ShatterFromLightning", cooldownKey = "Shatter", aura = "Lightning", trigger = "Ice", kind = "Transform",
	  priority = 2, coefficient = 1, consumeTrigger = true, targetCooldown = 6, posture = 15, burstPerGauge = 5 },
	-- Metal + Lightning: Conduct, rods detonate and chain
	{ id = "Conduct", cooldownKey = "Conduct", aura = "Metal", trigger = "Lightning", kind = "Detonate",
	  priority = 0, coefficient = 4, consumeTrigger = true, targetCooldown = 8, burstPerGauge = 4,
	  spreadRadius = 15 },
	-- Metal + Ice: Brittle Steel, armour down
	{ id = "BrittleSteel", cooldownKey = "BrittleSteel", aura = "Metal", trigger = "Ice", kind = "Transform",
	  priority = 0, coefficient = 1, consumeTrigger = false, targetCooldown = 8,
	  applyStatus = { id = "ArmourBreak", duration = 4 } },
	-- Blood + Fire: Boil, blood poison cashed out as damage
	{ id = "Boil", cooldownKey = "Boil", aura = "Blood", trigger = "Fire", kind = "Detonate",
	  priority = 0, coefficient = 2, consumeTrigger = false, targetCooldown = 10, burstPerGauge = 6 },
	-- Shadow + Fire: Shadowflame, the next burn also drains Ether
	{ id = "Shadowflame", cooldownKey = "Shadowflame", aura = "Shadow", trigger = "Fire", kind = "Transform",
	  priority = 2, coefficient = 1, consumeTrigger = false, targetCooldown = 6,
	  applyStatus = { id = "EtherDrain", duration = 4 } },
	-- Wind spreads whatever it touches
	swirl("Fire", 1), swirl("Ice", 2), swirl("Lightning", 3), swirl("Shadow", 4),
}

local config: R.Config = {
	elements = elements,
	reactions = reactions,
	maxAuras = 2,
	maxReactionsPerHit = 1,
	auraTax = 0.8,
	icdSeconds = 2.5,
	icdHits = 3,
}

return config
```

## 4. What the Lune run checked **[Ran]**

`lune run test.luau` with the two modules beside it: **58 passed, 0 failed** (Lune 0.10.5, 2026-11-05).

| Area | Checks |
|---|---|
| Validation | The shipped config has no errors; an injected bad row (Wind aura, zero coefficient, 0.2 s cooldown, duplicate id and duplicate aura-trigger pair) produces 5+ errors |
| Application | Fire on a clean target gives a 0.8 aura; the input state is unchanged |
| Steam | Ice on Fire fires `SteamFromFire`, removes Fire, leaves no Ice, emits the `SteamCloud` status; inside 5 s it reports `OnCooldown`, fires no reaction, and still removes the opposite aura; after 5 s it fires again |
| ICD | Same attacker and group at 0, 0.5, 1.0, 1.5, 2.0, 2.6 s apply on hits 1, 4 and 6 only; a second attacker has its own ICD |
| Decay | A 1-unit Fire is gone by 4.01 s; a 2-unit Fire has gauge 1.6, is alive at 7.9 s and gone at 8.0 s |
| Priority | Metal + Ice with a Lightning hit fires Conduct (priority 0) only, keeps Ice, consumes all rods, damage = 4 per rod unit |
| Spread | Wind on Fire swirls at depth 0, does nothing at depth 1, and never leaves a Wind aura |
| Aura cap | A third aura evicts the weakest (the oldest Fire) |
| Boil | Blood + Fire deals 6 per unit and still applies Fire (trigger not consumed) |
| Determinism | 300 random 12-hit sequences (3 attackers, all elements, both gauges) give identical event strings with the reaction table shuffled |
| Matchups | The soft-counter wheel from [[Elemental Mechanics Design]] has no contradictory pair, and expected win rates stay inside 45-55% for uniform and fire-heavy pick rates |

A mutation run with candidate sorting disabled failed 4 checks and crashed the next, so the priority checks do bite. The determinism check doesn't exercise the `id` tie-breaker, because no two reactions with the same trigger currently share a priority; the validator could enforce that instead.

Not covered: type checking (no `luau-analyze` on this machine), the server wiring below, and anything spatial.

## 5. Server wiring **[Untested]**

```lua
--!strict
-- ServerScriptService/Combat/ElementService.luau  (UNTESTED sketch)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Reactions = require(ReplicatedStorage.Combat.ElementReactions)
local Config = require(ReplicatedStorage.Combat.ReactionConfig)
local StatusService = require(script.Parent.StatusService)
local StatusDefs = require(script.Parent.StatusDefs) -- id -> EffectDef
local VfxHint = ReplicatedStorage.Remotes.VfxHint :: UnreliableRemoteEvent

type Pending = { attackerId: string, attacker: Model, victim: Model, element: Reactions.Element, gauge: number }

local AURA_STATUS: { [string]: string } = {
	Fire = "Burn", Ice = "Chill", Lightning = "Charged", Shadow = "Gloom", Metal = "Rods", Blood = "BloodPoison",
}

local ElementService = {}
local states: { [Model]: Reactions.TargetState } = {}
local pending: { Pending } = {}

local function publish(victim: Model, s: Reactions.TargetState, now: number)
	local parts = {}
	for element, aura in s.auras do
		table.insert(parts, string.format("%s:%.2f", element, Reactions.currentGauge(aura, now)))
	end
	table.sort(parts)
	victim:SetAttribute("Auras", table.concat(parts, ",")) -- clients draw overhead pips from this
end

local function nearbyCharacters(origin: Vector3, radius: number, exclude: Model): { Model }
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { exclude }
	local found, seen = {}, {}
	for _, part in Workspace:GetPartBoundsInRadius(origin, radius, params) do
		local model = part:FindFirstAncestorOfClass("Model")
		if model and not seen[model] and model:FindFirstChildOfClass("Humanoid") then
			seen[model] = true
			table.insert(found, model)
		end
	end
	table.sort(found, function(a, b) return a:GetFullName() < b:GetFullName() end) -- stable order
	return found
end

-- Called by applyHit AFTER block/parry/dodge resolved the hit as landed, BEFORE damage is committed.
-- Returns the damage multiplier for the triggering hit.
function ElementService.onHitLanded(attackerId: string, attacker: Model, victim: Model,
	element: Reactions.Element?, gauge: number, icdGroup: string, at: number, depth: number?): number
	if not element then
		return 1
	end
	local s = states[victim] or Reactions.newTarget()
	local newState, events = Reactions.resolve(Config, s, {
		attackerId = attackerId, icdGroup = icdGroup, element = element, gauge = gauge, at = at, depth = depth,
	})
	states[victim] = newState
	local mult = 1
	for _, e in events do
		if e.kind == "Reaction" then
			if e.multiplier then mult *= e.multiplier end
			-- e.damage and e.posture go back through applyHit with kind = "reaction" (kill credit, i-frames)
			if e.applyStatus then
				StatusService.apply(victim, StatusDefs[e.applyStatus.id], e.applyStatus.duration, attacker)
			end
			if e.spreadRadius and e.spreadElement and e.spreadGauge then
				local root = victim:FindFirstChild("HumanoidRootPart") :: BasePart?
				if root then
					for _, other in nearbyCharacters(root.Position, e.spreadRadius, victim) do
						table.insert(pending, { attackerId = attackerId, attacker = attacker, victim = other,
							element = e.spreadElement, gauge = e.spreadGauge })
					end
				end
			end
			VfxHint:FireAllClients("Reaction", e.id, victim) -- cosmetic only; loss is acceptable
		elseif e.kind == "AuraApplied" and e.element then
			local id = AURA_STATUS[e.element]
			if id then StatusService.apply(victim, StatusDefs[id], 0.1, attacker) end -- body VFX follows the aura
		elseif e.kind == "AuraRemoved" and e.element then
			-- needs a StatusService.remove(victim, id); the current sketch only has clear()
		end
	end
	publish(victim, newState, at)
	return mult
end

-- Run once per combat step, after the sorted hit batch: spread hits land one step later at depth 1.
function ElementService.flushPending(now: number)
	local batch = pending
	pending = {}
	for _, p in batch do
		if p.victim.Parent then
			ElementService.onHitLanded(p.attackerId, p.attacker, p.victim, p.element, p.gauge, "reaction", now, 1)
		end
	end
end

function ElementService.clear(victim: Model)
	states[victim] = nil
	victim:SetAttribute("Auras", "")
end

return ElementService
```

Real APIs used: `Instance:SetAttribute`, `WorldRoot:GetPartBoundsInRadius` with `OverlapParams`, `Instance:FindFirstAncestorOfClass`, `UnreliableRemoteEvent:FireAllClients` ([[Replicating VFX and Sounds]]). Pass `Workspace:GetServerTimeNow()` as `at`.

### Order inside one combat step

| # | Step | Owner |
|---|---|---|
| 1 | Collect hits, sort by scheduled time, tier, id | [[Clashes Trades and Attack Priority]] |
| 2 | Defence check: parried, blocked (no element unless a "through block" rule), dodged | [[Block Parry and Posture]] |
| 3 | `ElementService.onHitLanded` → multiplier, reaction events | This note |
| 4 | Damage × multiplier, posture, hitstun; reaction damage as its own `applyHit` | [[One Combat Path for Players and NPCs]] |
| 5 | Statuses from events; hard CC spends the victim's control budget | [[Status Effects]], [[Crowd Control Diminishing Returns]] |
| 6 | `flushPending` for last step's spreads | This note |
| 7 | Publish attributes; send VFX hints | [[Replicating VFX and Sounds]] |

Clear the state on death and respawn, and when a target leaves combat (`ElementService.clear`).

## 6. Validate and tune

- Run `validate` in CI and at server boot; refuse to start on errors ([[Validating Move Data at Startup]]). Add a cross-check that every `applyStatus.id` and every aura status exists in the status registry.
- Keep the config in the same live-tuning path as move data ([[Live Tuning and Balance Configs]]): cooldowns and coefficients are the first knobs.
- Log each reaction (`id`, element pair, damage) for the reaction-share metric in [[Elemental Mechanics Design]] section 6.

## Common mistakes

- Reaction logic written as `if burning and hitByIce then` branches scattered across move scripts. Nobody can see or tune the full table.
- Letting `pairs` order decide which reaction fires when two auras are present.
- Resolving elements after damage is committed, so amplifying reactions can't scale the hit.
- Applying elements on blocked or parried hits by accident.
- No ICD, so a 10-hit barrage applies 10 times and triggers a reaction on every cooldown.
- Spread that can trigger spread, so a team fight becomes an infinite chain.
- One cooldown per attacker instead of per target, so two attackers alternate and loop a reaction.
- Reaction damage that skips `applyHit`, losing kill credit and i-frames.
- Aura state left on corpses or carried across respawns.

## Checklist

- [ ] Every elemental hit has `element` and `gauge` in data.
- [ ] Pure resolver with copy-in/copy-out and sorted iteration; Lune tests in CI.
- [ ] ICD, one reaction per hit, 2-aura cap, per-target cooldowns and depth guard all in config.
- [ ] Opposites cancel even when the reaction is on cooldown.
- [ ] Elements resolved after the defence check and before damage.
- [ ] Reaction damage, posture and statuses go through the normal pipeline.
- [ ] Spread queued to the next step at depth 1.
- [ ] `Auras` attribute published for overhead pips; reaction VFX via unreliable hints.
- [ ] Validator wired at boot; reaction logs feed the reaction-share metric.

## Sources

- Genshin Impact Wiki, Elemental Gauge Theory (aura tax 0.8, duration formula, decay inheritance, reaction coefficients): https://genshin-impact.fandom.com/wiki/Elemental_Gauge_Theory
- Genshin Impact Wiki, Elemental Gauge Theory / Simultaneous Reaction Priority: https://genshin-impact.fandom.com/wiki/Elemental_Gauge_Theory/Simultaneous_Reaction_Priority
- Genshin Impact Wiki, Internal Cooldown (2.5 s / 3 hits, per attacker and target): https://genshin-impact.fandom.com/wiki/Internal_Cooldown
- Genshin Impact Wiki, Elemental Reaction (amplifying, transformative, aura model): https://genshin-impact.fandom.com/wiki/Elemental_Reaction
- Deepwoken Wiki, Flamecharm (Flashboil steam: 5 s cloud, 5 s per-target cooldown, unblockable) and Status Effects (burn rules): https://deepwoken.fandom.com/wiki/Flamecharm
- Roblox docs, WorldRoot:GetPartBoundsInRadius: https://create.roblox.com/docs/reference/engine/classes/WorldRoot#GetPartBoundsInRadius
- Roblox docs, UnreliableRemoteEvent: https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent
- LihFolk Vault V2: Status Effects Buffs and Stacking Rules (absolute expiry times, keep tick phase on refresh, tag damage kinds)

Related: [[Elemental Mechanics Design]] · [[Elemental Reaction VFX]] · [[Status Effects]] · [[Automated Combat Tests]] · [[Move Data Schema]] · [[Combat Systems MOC]]
