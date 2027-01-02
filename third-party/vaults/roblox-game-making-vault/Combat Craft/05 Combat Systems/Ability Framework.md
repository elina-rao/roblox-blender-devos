---
tags: [combat, abilities, skills, mantras, framework, data-driven, luau]
source_confidence: medium
updated: 2026-11-05
---
# Ability Framework

> [!tldr]
> - An ability is **data plus a few hooks**. Data covers cost, cooldown, phases, hitbox, damage, posture, status and cancel rules. Hooks are `onStart`, `onHit`, `onEnd` and `onInterrupt`. One runner executes every ability, and it uses the same state machine, hitbox service and `applyHit` as M1s.
> - Phases mirror frame data: **startup → active (one or more hit events) → recovery**. Hit events are keyed to animation markers ([[Combat Animation Timing]]).
> - The client predicts the cast (animation, VFX, camera). The server validates (state, cooldown, resource, aim clamp) and resolves hits. Visuals go through the VFX replicator ([[Replicating VFX and Sounds]]).
> - Aim is an **intent**: a direction or point clamped by the server to max range and the caster's facing.
> - Compare every ability against the **M1 damage over the same time** to avoid dead skills (the reference project had a damage floor).

Revised 2026-11-05: armor rules rewritten from "super armor" / "hyper armor" to the five kinds (Reduction, Hits, Threshold, Hyper, TrueHyper) with the old terms mapped, as found by [[Armor Types and Hyperarmor]].

## Ability definition (data)

> [!note] Migrated on 2026-11-05 from the old `AbilityDef` shape to `MoveDef` (schema 1); see [[Move Data Schema]] for the types, `deepFreeze` and `MoveRuntime.compile`.

```lua
--!strict
-- ReplicatedStorage/Combat/MoveData/Moves.luau (excerpt; UNTESTED sketch)
-- Pure data: { x, y, z } records, no Vector3/CFrame. MoveRuntime compiles shapes once per data version.
local MoveTypes = require("./MoveTypes")

local flame_dash: MoveTypes.MoveDef = {
	id = "flame_dash",
	name = "Flame Dash",
	schema = 1,
	anim = { id = "rbxassetid://1000101", speed = 1 },  -- placeholder id
	startup = 0.3,                                     -- = hits[1].at (validator checks this)
	recovery = { hit = 0.45, block = 0.6, whiff = 0.7 },
	cooldown = 9,
	cost = { stamina = 0 },
	maxRange = 30,                                     -- aim clamp
	tags = { "Feintable", "Melee", "Parryable" },
	hits = {
		{
			marker = "Hit", at = 0.3,
			shape = { kind = "Box", size = { x = 6, y = 6, z = 10 }, offset = { x = 0, y = 0, z = -4 } },
			damage = 12, posture = 20, hitstun = 0.6, blockstun = 0.25,
			knockback = { strength = 35, up = 10 },
			hooks = { vfx = "flame_dash_burst", sfx = "flame_whoosh" },
		},
	},
	cancels = {},
	windows = { feint = { from = 0, to = 0.2 }, armor = nil, iframes = nil },
}

-- Old AbilityDef fields with no schema-1 slot (decide before bumping MoveTypes.SCHEMA):
--   cost.mana = 25, movement = { dash, speed 80, 0.25-0.45 }, interruptible = "Startup",
--   per-hit status = { id, duration }. Guard break maps to the "GuardBreak" tag. The old "super armor"
--   maps to windows.armor = { from, to, kind = "Hyper", dr = 1 } (schema 2, see Armor Types and Hyperarmor).
--   Per-outcome recovery replaces the single recovery = 0.45.
```

## Runner (server, untested)

```lua
--!strict
-- ServerScriptService/Combat/AbilityRunner.luau  (UNTESTED sketch; reads compiled MoveDef records)
local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MoveRuntime = require(ReplicatedStorage.Combat.MoveData.MoveRuntime)
local MoveRegistry = require(script.Parent.MoveRegistry)       -- .current: { [string]: RuntimeMove }
local CombatState = require(script.Parent.CombatState)
local Cooldowns = require(script.Parent.Cooldowns)
local Resources = require(script.Parent.Resources)
local HitQuery = require(ReplicatedStorage.Combat.HitQuery)
local Damage = require(script.Parent.DamagePipeline)           -- applyHit returns "Hit" | "Blocked" | "None"
local Fx = require(script.Parent.FxReplicator)

local Runner = {}

function Runner.cast(player: Player, id: unknown, aim: unknown)
	if typeof(id) ~= "string" then return end
	local move: MoveRuntime.RuntimeMove? = MoveRegistry.current[id] -- capture once for the whole cast
	if not move then return end
	local def = move.def
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not char or not root then return end
	local st = CombatState.get(char)
	if not st or not st:canDo("Skill") then return end
	if not Cooldowns.isReady(char, id) then return end
	if not Resources.trySpend(char, def.cost) then return end

	-- aim clamp: a unit direction, flattened, within 75 degrees of facing
	local dir = root.CFrame.LookVector
	if typeof(aim) == "Vector3" and aim.Magnitude > 0.1 and aim.X == aim.X then
		local flat = (aim * Vector3.new(1, 0, 1))
		if flat.Magnitude > 0.1 and flat.Unit:Dot(dir) > math.cos(math.rad(75)) then
			dir = flat.Unit
		end
	end

	Cooldowns.start(char, id, def.cooldown)
	st:set("Startup", def.startup)
	local token = st.actionToken
	local castAt = Workspace:GetServerTimeNow()
	local speed = def.anim.speed
	local outcome: "whiff" | "block" | "hit" = "whiff"
	Fx.broadcast(char, def.id, root.Position, dir) -- cast hint for other clients; the caster already played it

	for _, hit in move.hits do
		task.delay(hit.src.at / speed, function()
			if st.actionToken ~= token then return end -- interrupted or feinted
			local origin = CFrame.lookAt(root.Position, root.Position + dir)
			local targets = if hit.size
				then HitQuery.boxAt(char, origin * hit.offset, hit.size)
				else HitQuery.radiusAt(char, (origin * hit.offset).Position, hit.radius :: number)
			for _, victim in targets do
				local result = Damage.applyHit(char, victim, hit.src, castAt)
				if result == "Hit" then
					outcome = "hit"
				elseif result == "Blocked" and outcome == "whiff" then
					outcome = "block"
				end
			end
		end)
	end
	-- recovery is per outcome; read it after the last hit has resolved
	local lastAt = def.hits[#def.hits].at / speed
	task.delay(lastAt, function()
		if st.actionToken ~= token then return end
		st:set("Recovery", def.recovery[outcome])
		task.delay(def.recovery[outcome], function()
			if st.actionToken == token then st:set("Idle") end
		end)
	end)
end

return Runner
```

Notes:
- `HitQuery.radiusAt` would wrap `GetPartBoundsInRadius`, with the same dedupe as `boxAt` ([[Hitbox Design]]).
- For travelling abilities (dashes), the **client** moves the caster. The server can query along the server-seen path with a sweep, or accept a client claim validated with rewind ([[Server Validation and Lag Compensation]]).
- Projectiles: server-simulated per Heartbeat with `Spherecast` steps, and clients render their own copy from `(origin, dir, speed, t0)` ([[Replicating VFX and Sounds]]).

## Armor and interrupt rules
- `interruptible = "Startup"`: a hit during startup cancels the cast (token bump) and refunds 50% of the cooldown (optional).
- **Armor** uses the five kinds from [[Armor Types and Hyperarmor]], one per move window (`windows.armor = { from, to, kind, hits?, threshold?, dr? }`):
  - **Reduction**: less damage (`dr < 1`), still stunned.
  - **Hits**: absorbs N hits without stun, then breaks.
  - **Threshold**: absorbs until cumulative damage passes X.
  - **Hyper**: absorbs every hit except `ArmorBreak` moves. The old "super armor" (damage but no stun) is `Hyper` with `dr = 1`; the old "hyper armor with reduced damage" is `Hyper` with `dr < 1`.
  - **TrueHyper**: nothing breaks it; tier 4 (ultimates) only, short.
- At cast start the runner writes `ArmorKind` / `ArmorFrom` / `ArmorUntil` / `ArmorHits` / `ArmorLeft` from the move data; `applyHit` resolves armor after dodge, parry and block, and throws skip it. `onInterrupt` and any cancel clear it with the action token.
- Always telegraph armor (pulsing red rim from the wind-up; [[Armor Types and Hyperarmor]] section 6).

## Framework options
- Roll your own with the pattern above. It is small, testable, and keeps all moves in one place.
- **WCS** (roblox-ts, usable from Luau): skills, holdable skills, status effects, movesets, server lifecycle hooks, cooldown helpers (`ExtendCooldown`, `CancelCooldown`). It does **not** do hit detection. See [[Open-source Combat Kits Review]].

## Common mistakes
- Each ability is a separate script with its own cooldown, damage and checks. They drift apart.
- Aim point trusted as a world position anywhere on the map (teleport-hit exploit).
- Hit timings hard-coded and out of sync with the animation after a re-time.
- No interrupt rule, so a stunned caster's beam keeps firing.
- Abilities weaker than M1 DPS; nobody uses them.
- VFX spawned on the server (bandwidth, delay).

## Checklist
- [ ] `MoveDef` type shared ([[Move Data Schema]]); every skill is data plus optional hooks.
- [ ] One runner with state, cooldown, resource and aim-clamp checks.
- [ ] Hit events from marker times; token-cancelled.
- [ ] Armor and interrupt windows in data.
- [ ] Damage per second compared with M1s in a balance sheet ([[Combat Balancing Numbers]]).

## Sources
- LihFolk V2: Ability Kits Architecture; Combat Systems Architecture (ability damage floor)
- [DevForum: WCS - A combat system framework](https://devforum.roblox.com/t/25-wcs-a-combat-system-framework/2843521)
- [WCS docs](https://wad4444.github.io/WCS/)
- [Roblox docs: AnimationTrack:GetMarkerReachedSignal](https://create.roblox.com/docs/reference/engine/classes/AnimationTrack#GetMarkerReachedSignal)
- [YouTube: ArTheDev - The Combat System Tutorial Everyone's Been Waiting For](https://www.youtube.com/watch?v=Pi8rQ9gGTKE) (framework with combat and skill sets)

Related: [[Move Data Schema]] · [[Status Effects]] · [[Cooldowns Stamina and Resources]] · [[Combat Systems MOC]]
