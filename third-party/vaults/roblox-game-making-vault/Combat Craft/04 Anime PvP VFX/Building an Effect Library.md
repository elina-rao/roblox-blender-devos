---
tags: [vfx, library, pooling, attributes, emitcount, emitdelay, luau, roblox, architecture]
source_confidence: medium (attribute conventions as used by VFX Forge-style tools and the vault; code written for this note, type-checked by reading, not run in Studio)
updated: 2026-11-04
---
# Building an Effect Library

> [!tldr]
> - Author every effect as a **template Model** in `ReplicatedStorage.VFX`, with all emitters `Enabled = false`, and drive playback from **attributes**: `EmitCount`, `EmitDelay`, `EmitDuration` and `MinDetail` (plus optional `Role` for theming). Designers then tune effects without touching code.
> - One client **EffectPlayer** module clones templates once, **pools** them (capped), positions with `PivotTo`, fires everything from the attributes, and releases after the computed lifetime.
> - Name effects by **move and beat** (`Fist_M1_Hit`, `Fist_Heavy_Hit`, `Wind_Dash_Start`) and keep a registry table that maps numeric ids to names for the network ([[Client-side VFX Replication Pattern]]).
> - Build a **shared base set** (flashes, sparks, rings, dust, craters) and compose move effects from it. Most moves are 70% shared parts plus one signature layer.
> - Preview tools: VFX Forge (R emits once, Shift+R loops), VFX Studio, or Sine VFX. Make sure your runtime reads the same attributes your preview plugin writes.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Folder layout

```
ReplicatedStorage
  VFX
    Base            -- shared building blocks
      Flash_Hard, Spark_Burst, Ring_Ground, Ring_Air, Dust_Puff, Crater_Small ...
    Moves
      Fist_M1_Hit, Fist_Heavy_Hit, Fist_Block, Fist_Parry
      Wind_Slash, Wind_Dash_Start, Wind_Ult_Burst ...
    Elements        -- themed copies baked at load (see Element Themes)
  Shared
    VfxRegistry     -- id <-> name table, shared by server and client
StarterPlayerScripts
  EffectPlayer (ModuleScript under a client bootstrap)
```

## 2. Attribute conventions

| Attribute | On | Type | Meaning |
|---|---|---|---|
| `EmitCount` | ParticleEmitter | number | particles per burst (default 1) |
| `EmitDelay` | emitter, Beam, Trail, Light | number (s) | delay after play |
| `EmitDuration` | emitter, Beam, Trail, Light | number (s) | if > 0, enable for this long instead of a burst |
| `MinDetail` | any effect piece | number 0-1 | skip this piece when the detail level is below it |
| `Role` | emitter | string | `Core`, `Body`, `Dark` or `Secondary`, for theming ([[Element Themes]]) |
| `BaseSize` | mesh part | Vector3 | size at scale 1 for tweened meshes ([[Mesh VFX]]) |

`EmitCount` and `EmitDelay` match what the vault's runtime and the VFX Forge/VFX Studio workflow use (Twist VFX reads `EmitCount`; Levi_CG previews with count and delay). `EmitDuration` and `MinDetail` are this vault's conventions. Document them in the template's description.

## 3. EffectPlayer module (client)

```lua
--!strict
-- EffectPlayer: pooled, attribute-driven effect playback. Client only.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local TEMPLATES = ReplicatedStorage:WaitForChild("VFX"):WaitForChild("Moves")
local HIDDEN = CFrame.new(0, -10000, 0)
local MAX_INSTANCES_PER_EFFECT = 6

local fxFolder = Instance.new("Folder")
fxFolder.Name = "ClientFX"
fxFolder.Parent = Workspace

local EffectPlayer = {}
EffectPlayer.detail = 1 -- 0..1, set from settings or the governor

local pools: { [string]: { Model } } = {}
local counts: { [string]: number } = {}
local lifetimes: { [string]: number } = {}

local function numAttr(inst: Instance, name: string, default: number): number
	local v = inst:GetAttribute(name)
	return if type(v) == "number" then v else default
end

local function computeLifetime(root: Instance): number
	local longest = 0
	for _, d in root:GetDescendants() do
		local tail = numAttr(d, "EmitDelay", 0) + numAttr(d, "EmitDuration", 0)
		if d:IsA("ParticleEmitter") then
			longest = math.max(longest, tail + d.Lifetime.Max)
		elseif d:IsA("Trail") then
			longest = math.max(longest, tail + d.Lifetime)
		elseif d:IsA("Beam") or d:IsA("Light") then
			longest = math.max(longest, tail)
		end
	end
	return longest
end

local function acquire(name: string): Model?
	local pool = pools[name]
	if pool and #pool > 0 then
		return table.remove(pool)
	end
	local count = counts[name] or 0
	if count >= MAX_INSTANCES_PER_EFFECT then
		return nil -- budget reached: skip rather than grow forever
	end
	local template = TEMPLATES:FindFirstChild(name)
	if not (template and template:IsA("Model")) then
		warn(`EffectPlayer: missing template "{name}"`)
		return nil
	end
	local clone = template:Clone()
	clone:PivotTo(HIDDEN)
	clone.Parent = fxFolder
	counts[name] = count + 1
	if lifetimes[name] == nil then
		lifetimes[name] = computeLifetime(clone)
	end
	return clone
end

-- Separate branches so the type checker narrows each class (a union via `or` may not expose Enabled).
local function setEnabled(d: Instance, on: boolean)
	if d:IsA("ParticleEmitter") then
		d.Enabled = on
	elseif d:IsA("Beam") then
		d.Enabled = on
	elseif d:IsA("Trail") then
		d.Enabled = on
	elseif d:IsA("Light") then
		d.Enabled = on
	end
end

local function release(name: string, model: Model)
	for _, d in model:GetDescendants() do
		setEnabled(d, false)
	end
	model:PivotTo(HIDDEN)
	local pool = pools[name]
	if not pool then
		pool = {}
		pools[name] = pool
	end
	table.insert(pool, model)
end

local function startPiece(d: Instance, detail: number)
	if numAttr(d, "MinDetail", 0) > detail then
		return
	end
	local delay = numAttr(d, "EmitDelay", 0)
	local duration = numAttr(d, "EmitDuration", 0)

	local function fire()
		if d:IsA("ParticleEmitter") then
			if duration > 0 then
				d.Enabled = true
			else
				local n = math.max(1, math.round(numAttr(d, "EmitCount", 1) * detail))
				d:Emit(n)
			end
		elseif d:IsA("Trail") then
			d:Clear() -- no streak from the hidden pool position
			d.Enabled = true
		else
			setEnabled(d, true) -- Beam or Light; no-op for other classes
		end
		if duration > 0 then
			task.delay(duration, function()
				setEnabled(d, false)
			end)
		end
	end

	if delay > 0 then
		task.delay(delay, fire)
	else
		fire()
	end
end

-- Plays effect `name` at `cf`. Returns the model (for attaching or moving it), or nil if skipped.
function EffectPlayer.play(name: string, cf: CFrame, detailOverride: number?): Model?
	local model = acquire(name)
	if not model then
		return nil
	end
	local detail = math.clamp(detailOverride or EffectPlayer.detail, 0, 1)
	model:PivotTo(cf)
	for _, d in model:GetDescendants() do
		startPiece(d, detail)
	end
	task.delay((lifetimes[name] or 2) + 0.1, function()
		release(name, model)
	end)
	return model
end

return EffectPlayer
```

Notes:
- Particles that are not `LockedToPart` stay in world space after `PivotTo(HIDDEN)`, but release happens only after the longest lifetime, so nothing is cut off.
- Mesh and tween layers that the attributes can't express get a small per-effect `Animate` module next to the template, called by name from `play`. Keep that rare.
- Templates must have `Anchored` roots and non-collidable, non-queryable parts. Audit them with a command-bar script.
- Bigger hits sometimes need a **scaled** version. Prefer authoring `_Small`, `_Medium` and `_Large` variants over runtime scaling, because emitter sizes do not follow part scaling unless you write them **[Rule of thumb]**.

## 4. Library hygiene

- **A preview place** with a dummy R6 rig, a button per effect and a phone-size viewport.
- **Cost audit script** on every template: peak particles, pieces, lights and lifetime ([[VFX Performance Budgets]]).
- **Naming and versioning:** never rename a template that the id registry references. The registry is append-only, so old servers and new clients agree.
- **Texture reuse:** keep a list of every texture id in the library and target a small set of shared sheets ([[Textures and Flipbooks]]).
- **Preload** the move set's textures when a character is selected (`ContentProvider:PreloadAsync`), not when the first hit lands.

## Common mistakes

- Emitters left `Enabled = true` in templates, so pooled models trickle particles at the hidden position (wasted simulation).
- Cloning per hit and destroying with `Debris`, causing churn and GC hitches.
- Effect-specific code everywhere instead of data and attributes.
- Pool caps missing, so memory climbs in long fights.
- Per-hit theming, scaling or colour writes (costly property churn **[Docs]**).
- Preview plugin and runtime disagreeing on attribute names.

## Checklist

- [ ] Templates are Models with disabled emitters and attribute-driven timing.
- [ ] One EffectPlayer with capped pools; release after the computed lifetime.
- [ ] Shared base set and per-move compositions; append-only id registry.
- [ ] Preview place and cost audit run before shipping a move.
- [ ] Textures preloaded per move set.

## Sources

- Twist VFX, How to Make Slash VFX (EmitCount attribute, width attributes): https://www.youtube.com/watch?v=zlKdwujvP2A
- MoldySugar, 2025 Roblox VFX Scripting Tutorial (emit-all and enable-all loops): https://www.youtube.com/watch?v=XXCGWREKpo0
- Levi_CG, How To Make An Anime Ability (emitter hierarchy, count and delay preview): https://www.youtube.com/watch?v=yX7y8zxBpVQ
- VFX Forge (itch.io): https://zilibobi.itch.io/vfx-forge
- DevForum, Sine VFX plugin: https://devforum.roblox.com/t/plugin-sine-vfx-a-vfx-plugin-for-roblox-studio-and-library-with-14k-assets/4803771
- Roblox docs, Improve performance: https://create.roblox.com/docs/performance-optimization/improve
- LihFolk Vault V2: Particle Emitters In Depth (burst helper with EmitCount/EmitDelay/MinDetail), VFX Performance Budgets and Culling (pools)

Related: [[Anime PvP VFX MOC]] · [[VFX Forge MOC]] · [[Client-side VFX Replication Pattern]] · [[VFX Performance Budgets]]
