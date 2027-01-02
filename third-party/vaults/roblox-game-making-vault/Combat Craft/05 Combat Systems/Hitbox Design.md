---
tags: [combat, hitbox, spatial-query, raycast, shapecast, roblox-api]
source_confidence: high
updated: 2026-11-05
---
# Hitbox Design

> [!tldr]
> - For M1s and heavies, use a **box queried at the hit moment**: `workspace:GetPartBoundsInBox(cframe, size, overlapParams)`. It is cheap and predictable, and designers can read it.
> - Use `GetPartsInPart(part, params)` when you need exact geometry (a mesh-shaped hitbox). Use `GetPartBoundsInRadius(pos, r, params)` for spheres and AoE.
> - Use sweeps (`Blockcast`, `Spherecast`, `Shapecast`, `Raycast`) for **fast motion**: lunges, thrown weapons, blade arcs. A cast **does not hit parts it already overlaps at its start**, so pair it with an overlap query at the origin.
> - **Dedupe by character model** per swing. A box returns every limb.
> - Hitbox shape and timing come from `MoveData`. The same data drives the server query, the client's prediction and debug drawing.
> - Never use `Touched` for damage.

Revised 2026-11-05: the single 5×5×6 box (far edge 6–6.5 studs, between the close and mid tiers) replaced by per-tier boxes from [[Hitboxes vs Hurtboxes and Reach]].

## The real APIs (Roblox docs, checked 2026-11-04)

| Method (on `WorldRoot`, e.g. `workspace`) | Signature | Returns |
|---|---|---|
| `GetPartBoundsInBox` | `(cframe: CFrame, size: Vector3, overlapParams: OverlapParams)` | `{BasePart}` |
| `GetPartBoundsInRadius` | `(position: Vector3, radius: number, overlapParams: OverlapParams)` | `{BasePart}` |
| `GetPartsInPart` | `(part: BasePart, overlapParams: OverlapParams)` | `{BasePart}` |
| `Raycast` | `(origin: Vector3, direction: Vector3, raycastParams: RaycastParams)` | `RaycastResult?` |
| `Blockcast` | `(cframe: CFrame, size: Vector3, direction: Vector3, params: RaycastParams)` | `RaycastResult?` |
| `Spherecast` | `(position: Vector3, radius: number, direction: Vector3, params: RaycastParams)` | `RaycastResult?` |
| `Shapecast` | `(part: BasePart, direction: Vector3, params: RaycastParams, cframeOverride: CFrame?, sizeOverride: Vector3?)` | `RaycastResult?` |

Notes from the docs:
- "Bounds" queries test **axis-aligned bounding boxes** of parts against your shape. They are fast but generous for rotated or odd-shaped parts. `GetPartsInPart` tests real geometry and is slower.
- Casts return the **first** hit only. To pierce, re-cast from just past the hit with that model excluded, or use an overlap query instead.
- `Raycast`, `Blockcast`, `Spherecast` and the overlap queries are marked safe to call in parallel (Write Parallel). `Shapecast` is not.
- `OverlapParams` has `ExcludeInstances`, `IncludeInstances`, `MaxParts`, `CollisionGroup`, `RespectCanCollide`, `Tolerance`, `BruteForceAllSlow`, plus the older `FilterDescendantsInstances` / `FilterType` / `AddToFilter`. The vault notes that new code should use `ExcludeInstances`/`IncludeInstances`. The older pair still works.
- Parts are queryable when `CanQuery` is true (it only matters when `CanCollide` is false). Hitbox debug parts must have `CanQuery = false` or they will hit themselves.
- There is no `GetPartsInBox`. That name appears in community guides, but the method is `GetPartBoundsInBox`.

## Technique table

| Technique | Use for | Pros | Cons |
|---|---|---|---|
| Box at hit time (`GetPartBoundsInBox`) | M1, heavy, uppercut | One query, data-driven, matches the telegraph | One instant: long active frames need 2–3 samples |
| Sphere (`GetPartBoundsInRadius`) | AoE, stomps | Cheapest | Shape is crude |
| Exact part (`GetPartsInPart`) | Odd shapes (crescent slash mesh) | Accurate | Needs a part instance; slower |
| Attachment raycasts per frame (RaycastHitbox / ShapecastHitbox style) | Weapons with visible blades | Matches the animation arc | Needs the animated rig where the query runs (usually the client); misses targets the blade starts inside |
| Sweep (`Blockcast` / `Spherecast`) | Lunges, dashes, projectiles | Catches fast motion between frames | First hit only; misses initial overlaps |
| Math (distance + dot product) | Validation, cones | No physics cost | Only simple shapes |

**Recommendation for an R6 anime PvP game.** M1s and heavies use a data box in front of the HumanoidRootPart, sized per reach tier ([[Hitboxes vs Hurtboxes and Reach]]): fists about 4.5×5×5 studs centred 3 ahead (far edge 5.5), swords about 6×5×7 centred 4–5 ahead (far edge 7.5–8.5), queried at the hit marker time. Moves that travel use a sweep from last frame's root to this frame's root, plus an overlap at the start. Projectiles use per-frame `Spherecast` steps.

## Box hitbox query (untested)

```lua
--!strict
-- ReplicatedStorage/Combat/HitQuery.luau  (UNTESTED sketch, usable on server and client)
local Workspace = game:GetService("Workspace")
local Players = game:GetService("Players")

export type BoxShape = { size: Vector3, offset: CFrame } -- offset relative to the root, -Z is forward

local HitQuery = {}

local params = OverlapParams.new()
params.MaxParts = 64

-- Returns unique Humanoid-bearing character models in the box, excluding the attacker.
function HitQuery.box(attacker: Model, root: BasePart, shape: BoxShape): { Model }
	params.ExcludeInstances = { attacker } -- reassign the array; mutating it in place does nothing
	local cf = root.CFrame * shape.offset
	local parts = Workspace:GetPartBoundsInBox(cf, shape.size, params)
	local seen: { [Model]: boolean } = {}
	local out: { Model } = {}
	for _, part in parts do
		local model = part:FindFirstAncestorOfClass("Model")
		-- climb until a Humanoid-bearing model is found (handles nested models, e.g. armour)
		while model and not model:FindFirstChildOfClass("Humanoid") do
			model = model:FindFirstAncestorOfClass("Model")
		end
		if model and not seen[model] then
			local hum = model:FindFirstChildOfClass("Humanoid")
			if hum and hum.Health > 0 then
				seen[model] = true
				table.insert(out, model)
			end
		end
	end
	return out
end

-- Sweep for travelling moves: overlap at the start, then a blockcast along the path.
local castParams = RaycastParams.new()
function HitQuery.sweep(attacker: Model, fromCf: CFrame, toPos: Vector3, size: Vector3): Model?
	castParams.ExcludeInstances = { attacker }
	local startHits = HitQuery.boxAt(attacker, fromCf, size)
	if #startHits > 0 then return startHits[1] end
	local dir = toPos - fromCf.Position
	if dir.Magnitude < 1e-3 then return nil end
	local result = Workspace:Blockcast(fromCf, size, dir, castParams)
	if not result then return nil end
	local model = result.Instance:FindFirstAncestorOfClass("Model")
	return if model and model:FindFirstChildOfClass("Humanoid") then model else nil
end

function HitQuery.boxAt(attacker: Model, cf: CFrame, size: Vector3): { Model }
	params.ExcludeInstances = { attacker }
	local seen: { [Model]: boolean } = {}
	local out: { Model } = {}
	for _, part in Workspace:GetPartBoundsInBox(cf, size, params) do
		local model = part:FindFirstAncestorOfClass("Model")
		if model and model:FindFirstChildOfClass("Humanoid") and not seen[model] then
			seen[model] = true
			table.insert(out, model)
		end
	end
	return out
end

return HitQuery
```

Players are characters in `workspace`, so `Players:GetPlayerFromCharacter(model)` tells you whether the target is PvP or PvE.

## Multi-sample for long active windows

A heavy with 0.15 s of active frames should sample the box 2–3 times (start, middle, end of the active window). Keep a `hitThisSwing: {[Model]: true}` set so each target is hit once per swing unless the move is explicitly multi-hit. Multi-hit moves carry their own `hits = 3, interval = 0.08`.

## Hitbox size and placement (rules of thumb)

| Move | Size (W×H×D studs) | Center ahead of root | Notes |
|---|---|---|---|
| Fist M1 | 4.5 × 5 × 5 | 3 | R6 torso is 2×2×1. Generous depth hides latency |
| Sword M1 | 6 × 5 × 7 | 3.5–4 | |
| Heavy / critical | 7 × 6 × 8 | 4 | Longer startup earns more reach |
| Uppercut | 5 × 8 × 5 | 2.5, raised 1.5 | Taller to catch jumpers |
| AoE slam | radius 10–14 | 0 | Telegraph it |

Keep hitboxes **slightly larger than the visual** for the attacker and keep validation tolerance separate ([[Server Validation and Lag Compensation]]). Measure coverage the way the LihFolk reference project did: log "visually inside the VFX" against "took damage". It raised ability coverage from 93.7% to 97.5% by adding body radius and leading moving casters.

## Debug drawing
On the client, draw the queried box with a transparent, anchored, `CanQuery = false`, `CanCollide = false`, `CanTouch = false` part for 0.1 s, behind a dev toggle. Server-side debug parts replicate to everyone, so keep them Studio-only.

## Common mistakes
- `Touched` on the sword. It fires on the network owner, misses fast swings and double-fires. It is also how MuchachoHitbox's older versions worked, per one DevForum reviewer.
- Mutating `params.ExcludeInstances` / `FilterDescendantsInstances` in place. Reassign the table instead.
- Not deduping models, so 6 limbs take 6 hits.
- A cast starting inside the target misses it. Overlap at the start first.
- `direction.Unit` passed as the direction gives a 1-stud ray. Use `dir.Unit * distance`.
- The hitbox follows the **server's** view of a player-owned root, which lags behind the attacker's screen. Use the client view with validation, or a rewind.
- Debug parts left with `CanQuery = true`.

## Checklist
- [ ] Shape per move in `MoveData` (kind, size, offset, samples).
- [ ] Overlap params built once and lists reassigned per query.
- [ ] Dedupe by character model; skip dead humanoids and the attacker.
- [ ] Sweeps paired with a start overlap.
- [ ] Debug draw toggle; coverage logging in playtests.

## Sources
- [Roblox docs: WorldRoot (spatial queries)](https://create.roblox.com/docs/reference/engine/classes/WorldRoot)
- [Roblox docs: OverlapParams](https://create.roblox.com/docs/reference/engine/datatypes/OverlapParams)
- [Roblox docs: RaycastParams](https://create.roblox.com/docs/reference/engine/datatypes/RaycastParams)
- [Roblox docs: Raycasting](https://create.roblox.com/docs/workspace/raycasting)
- LihFolk V2: Hitboxes and Hit Detection, Raycasts Shapecasts and Spatial Queries
- [DevForum: The Basics of Combat Games: Hitboxes](https://devforum.roblox.com/t/the-basics-of-combat-games-hitboxes/3002930)
- [DevForum: ShapecastHitbox](https://devforum.roblox.com/t/shapecasthitbox-for-all-your-melee-needs/3624241)
- [DevForum: MuchachoHitbox](https://devforum.roblox.com/t/muchachohitbox-an-easy-to-use-spatialquery-based-hitbox-system/3682320)
- [YouTube: Ludius - How To Script Hitboxes Properly](https://www.youtube.com/watch?v=gmz904QpfxU)

Related: [[Server Validation and Lag Compensation]] · [[Combat Animation Timing]] · [[Open-source Combat Kits Review]] · [[Hitboxes vs Hurtboxes and Reach]] · [[Projectiles in Melee PvP]] · [[Combat Systems MOC]]
