---
tags: [combat, destruction, regeneration, round-reset, terrain, debris, pooling, collision-groups, physics-sleep, network, performance, roblox]
source_confidence: medium (sleep thresholds, Debris, collision group and terrain APIs from the Roblox docs; the PhysicsService deprecation was read on the reference page; budgets rule of thumb unless marked; code not run)
updated: 2026-11-05
---
# Map Restoration and Destruction Budgets

> [!tldr]
> - **Two clocks restore the map.** A per-object **regen timer** (walls 20-40 s, trees and pillars 30-60 s, terrain craters 20-45 s) keeps a long-lived battlegrounds server looking fresh. A **round reset** restores everything at once from snapshots taken at server start **[Rule of thumb]**.
> - Restore by **un-hiding the original** (swap breaks) or **pasting a snapshot** (terrain: `CopyRegion` at start, `PasteRegion` on reset; small craters: `ReadVoxels` before the carve, `WriteVoxels` on regen). Never try to re-weld or re-union fragments.
> - Before restoring, **check that nobody is standing inside the volume**. If someone is, delay the restore by a few seconds or push them out, or players get stuck in regenerated walls.
> - Debris budget per client: about **150-300 live pooled chunks**, rocks capped per crater (≤ 20 in the vault table), grit as particles. Server-owned falling parts: **zero** for cosmetics. A few tens at most for a structural set piece, anchored once settled **[Rule of thumb; LihFolk ranges]**.
> - **Collision groups:** the `PhysicsService` collision-group methods are now all marked **deprecated** on the reference page, and the collisions guide shows `Workspace:RegisterCollisionGroup` and `Workspace:CollisionGroupSetCollidable`. Use the Workspace calls (or Studio's Collision Groups editor) for a `Debris` group that ignores characters and itself.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Restoration strategy by technique

| Broken by | Snapshot | Restore | Cost |
|---|---|---|---|
| Swap (hide intact, show variant) | none: the original instance stays | toggle visibility and collision back; clear `BrokenUntil` | one property change per part |
| Runtime `GeometryService` | clone the original into `ServerStorage` before the operation | destroy all results, clone the original back | full re-replication of that object |
| Voxel module | the module's own reset (VoxBreaker `TimeToReset`, Shatterbox `Reset`) | module | module-dependent; Shatterbox defaults to a 60 s smooth cleanup |
| Terrain carve (small) | `ReadVoxels(region, 4)` just before the carve | `WriteVoxels(region, 4, materials, occupancy)` | one terrain edit, replicated |
| Terrain (whole arena) | `CopyRegion(region)` → `TerrainRegion` at server start | `PasteRegion(snapshot, corner, true)` | big edit, so do it during intermission |

Terrain notes **[Docs]**: `ReadVoxels` returns material and occupancy arrays indexed `[x][y][z]`. Regions should be grid-aligned (`Region3:ExpandToGrid(4)`, as the docs samples do). The reference page states no size limit. Keep crater snapshots to the crater's bounding box plus one voxel, and test the largest region you plan to use.

## 2. Regen timer rules

- **Timer starts at the last hit.** A second break on a broken object extends `BrokenUntil` (the sketch in [[Destructible Environments Architecture]] only restores if `BrokenUntil` is unchanged).
- **Occupancy check before restore:** `Workspace:GetPartBoundsInBox(cf, size, params)` with characters included. If a character overlaps, retry in 2 s, and after 3 retries restore anyway and nudge the character out along the wall normal.
- **Visual restore:** fade or rise-in, never a pop. Rise the intact piece from 1 stud below (or fade transparency from 1 to 0 over 0.4 s on the client) while dust puffs. For terrain, the snap is unavoidable, so cover it with a dust puff.
- **Don't restore mid-combo near fighters:** if any player within 25 studs is in combat ([[Combat State Machine]]), delay up to 10 s. Holes vanishing during a knock-through look like bugs **[Rule of thumb]**.
- **Round reset:** call `restoreAll()` and the terrain paste during intermission when no one is on the map, then let clients rebuild their pools.

## 3. Debris lifecycle

| Stage | Cosmetic chunk (client) | Structural chunk (server, rare) |
|---|---|---|
| Spawn | `pool:take()`; seeded layout | variant swap or fracture result |
| Fly | tween arc, or physics with one `ApplyImpulse` | physics, `Debris` collision group, network owner left automatic or set to the server for fairness |
| Settle | arc ends at a raycast landing point | asleep or after 1.5-3 s: `Anchored = true` |
| Clear | shrink 0.3 s → `pool:give()` | sink or fade, then destroy or hide until regen |

- **Sleep [Docs]:** an assembly sleeps when its linear speed is under about 0.33 studs/s and its angular speed under 0.42, with acceleration under 0.24. Collisions faster than 1 stud/s, property changes (anchoring, velocity, collision), impulses and explosions wake it. So a settled pile of unanchored rubble costs little simulation until someone walks through it, then it all wakes. **Anchor settled debris** rather than trusting sleep. Studio's Visualization Options can outline awake parts (red) and sleep-checking parts (orange) to verify.
- **Debris service [Docs]:** `Debris:AddItem(item, lifetime)` schedules removal. `MaxItems` is deprecated. It is fine for a few one-off items; for hit-rate debris use pools, because Destroy plus `Instance.new` per hit causes GC hitches ([[Ground Debris and Craters]]).
- **Collision flags:** cosmetic debris `CanCollide = false`, `CanTouch = false` (the docs recommend `CanTouch = false` for performance), `CanQuery = false` so hitbox casts and wall predictions never hit rubble.
- **Network ownership [Docs]:** anchored parts are always server-owned. Unanchored server parts can be handed to a nearby client automatically, and the server cannot verify client-simulated physics. Structural debris that can hit players should be server-owned (`SetNetworkOwner(nil)`) or non-colliding with characters.

## 4. Budgets

| Budget | Phone-safe start | Label |
|---|---|---|
| Destruction events, server-wide | ≤ 6 per second; ≤ 2 per player per second | Rule of thumb |
| Live cosmetic chunks per client | 150-300 pooled | LihFolk range / rule of thumb |
| Crater rocks | ≤ 20 per crater, ≤ 2-3 live craters per player | [[VFX Performance Budgets]] |
| Concurrently broken state objects | ≤ 15-25 per map | Rule of thumb |
| Server falling parts at once | 0 for cosmetics; ≤ 30-50 for one structural set piece | Rule of thumb (LihFolk gives 50-150 as a ceiling) |
| Runtime `GeometryService` ops | ≤ 1 in flight, a few per minute | Rule of thumb |
| Terrain carves | ultimates only; ≤ 1 per second server-wide | Rule of thumb |

**Bandwidth arithmetic (rule of thumb):** a seed-and-impact event is a string id, two `Vector3`s and two numbers, a few dozen bytes. Replicating 12 server-side physics chunks means 12 instance creations with all their properties, then position updates while they move, then 12 destroys. That is easily two to three orders of magnitude more, and it happens per break, per client. Measure your own numbers in the Developer Console's network stats ([[Network Feel and Latency Budgets]]).

**Memory:** CSG and fragment MeshParts keep their own mesh data in memory (DevForum, 2026), so a map full of runtime fragments costs memory even when everything is anchored. Restore regularly.

## 5. Restore helper (UNTESTED)

```lua
--!strict
-- ServerScriptService/Destruction/TerrainCraters.luau  (UNTESTED sketch)
-- Carve a terrain crater and restore exactly what was there after `regen` seconds.
local Workspace = game:GetService("Workspace")
local terrain = Workspace.Terrain

local RES = 4
local active = 0
local MAX_ACTIVE = 8

local function regionAround(center: Vector3, radius: number): Region3
	local r = radius + RES
	local half = Vector3.new(r, r, r)
	return Region3.new(center - half, center + half):ExpandToGrid(RES)
end

local function anyoneInside(region: Region3): boolean
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	local chars = {}
	for _, p in game:GetService("Players"):GetPlayers() do
		if p.Character then
			table.insert(chars, p.Character)
		end
	end
	params.FilterDescendantsInstances = chars
	return #Workspace:GetPartBoundsInBox(region.CFrame, region.Size, params) > 0
end

local TerrainCraters = {}

function TerrainCraters.carve(center: Vector3, radius: number, regen: number): boolean
	if active >= MAX_ACTIVE then
		return false
	end
	active += 1
	local region = regionAround(center, radius)
	local materials, occupancy = terrain:ReadVoxels(region, RES)
	terrain:FillBall(center, radius, Enum.Material.Air)

	local function tryRestore(attempt: number)
		if attempt < 3 and anyoneInside(region) then
			task.delay(2, tryRestore, attempt + 1)
			return
		end
		terrain:WriteVoxels(region, RES, materials, occupancy)
		active -= 1
	end
	task.delay(regen, tryRestore, 0)
	return true
end

return TerrainCraters
```

Caveats: overlapping craters restore in completion order, so an older snapshot can overwrite a newer crater's rim. Either reject carves that overlap an active region, or merge them into one region with the earliest snapshot. A round reset should paste the full-arena snapshot and clear this module's state.

## Common mistakes
- No restore path, so a 4-hour battlegrounds server ends up as rubble and swiss-cheese walls.
- Restoring walls into players.
- Relying on sleep instead of anchoring; one dash through the pile wakes 200 parts.
- `Debris:AddItem` plus `Instance.new` per hit instead of a pool.
- Debris that is queryable, so the wall-splat `Blockcast` hits rubble and victims splat on air.
- Unbounded terrain carving (every carve replicates; pits trap players).
- New code using the deprecated `PhysicsService` collision-group methods.
- Overlapping terrain snapshots restoring out of order.

## Checklist
- [ ] Every technique has a restore path; full-arena terrain snapshot taken at server start.
- [ ] Regen timers extend on re-hit; occupancy check and combat-proximity delay before restore; fade-in on clients.
- [ ] Cosmetic debris pooled, non-collidable, non-queryable, no touch; structural debris anchored once settled.
- [ ] `Debris` collision group set up through Workspace APIs or the editor.
- [ ] Budget table enforced in code (server caps, client governor).
- [ ] Worst case profiled: 4 ultimates and 6 knock-throughs within 5 s, on a low-end phone.

## Sources
- [Roblox docs: Physics sleep system](https://create.roblox.com/docs/physics/sleep-system) (thresholds, wake rules, visualization)
- [Roblox docs: Debris](https://create.roblox.com/docs/reference/engine/classes/Debris)
- [Roblox docs: Collisions guide](https://create.roblox.com/docs/workspace/collisions) · [PhysicsService reference (methods marked deprecated)](https://create.roblox.com/docs/reference/engine/classes/PhysicsService)
- [Roblox docs: Network ownership](https://create.roblox.com/docs/physics/network-ownership)
- [Roblox docs: Terrain (ReadVoxels, WriteVoxels, CopyRegion, PasteRegion)](https://create.roblox.com/docs/reference/engine/classes/Terrain)
- [DevForum: Fragment and Sweep APIs beta thread](https://devforum.roblox.com/t/studio-beta-solid-modeling-on-meshes-new-fragment-and-sweep-apis/4515374) (CSG mesh memory, Debris cleanup advice)
- [DevForum: Shatterbox](https://devforum.roblox.com/t/shatterbox-client-server-voxel-destruction-simple-and-optimized-release-6/3674163) (Reset, 60 s cleanup)
- LihFolk Vault V2: Destruction and Fracture (budgets table, settle-and-anchor)

Related: [[Combat Systems MOC]] · [[Destructible Environments Architecture]] · [[Wall Breaks and Map Damage VFX]] · [[VFX Performance Budgets]]
