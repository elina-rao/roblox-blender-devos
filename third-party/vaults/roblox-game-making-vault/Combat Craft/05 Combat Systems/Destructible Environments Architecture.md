---
tags: [combat, destruction, wall-break, crater, geometryservice, terrain, voxel, replication, server-authority, roblox]
source_confidence: medium (GeometryService members checked against the current Roblox reference and the 2025-2026 DevForum release posts; voxel module behaviour from their DevForum threads; architecture and code are this vault's design, not run)
updated: 2026-11-05
---
# Destructible Environments Architecture

> [!tldr]
> - Sort every breakable into one of three classes. **Cosmetic** (craters, sparks, chips): client-only. **State** (a wall now has a hole, a tree is down): the server owns one small fact per object, and each client draws it. **Geometry** (runtime CSG or fracture whose exact shape matters for collision): server-only, rare, queued. Most of an anime PvP game is the first two classes.
> - The server sends a **seed plus an impact**, never debris: `(breakId, point, normal, tier, seed, serverTime)`. Each client rebuilds the same starting layout with `Random.new(seed)`, and its own physics takes it from there. Persistent state goes in **attributes**, so players who join late and parts that stream in later still see it.
> - The cheapest wall break that changes collision is a **swap**: hide the intact part on the server and show a pre-fractured "broken" variant that has a hole cut through it. Clones of existing assets replicate as ordinary instances. Runtime `GeometryService` results carry **new mesh data** that every client must download, so keep them for edit-time prefracturing or rare set pieces.
> - `GeometryService` today **[Docs, Nov 2026]**: `UnionAsync`, `SubtractAsync`, `IntersectAsync`, `SplitApartAsync`, `FragmentAsync`, `GenerateFragmentSites`, `SweepPartAsync`, `CalculateConstraintsToPreserve`. The calls yield, need the CSG capability, and results come back unparented. Fragment and Sweep became usable in live games in **July 2026** (DevForum). They also run from LocalScripts.
> - Breaks are triggered by the combat pipeline (a validated hit, a wall-splat prediction), **never** by a client remote that names a wall. Rate-limit them per player and keep a global queue depth, because destruction is a cheap way to lag a server.

Canonical name: the `MapBreak` remote is a `MapBreak` record in `CombatEvents` (range-culled; others read `BrokenUntil`); see [[Combat Network Protocol]].

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]** · **[Observed]** (in game footage).

## 1. Classify before you build

| Class | Examples in your game | Who decides | What replicates | Technique |
|---|---|---|---|---|
| Cosmetic | slam crater rocks, wall chips, glass shards, dust | server sends a hint | one event | client pool ([[Ground Debris and Craters]], [[Wall Breaks and Map Damage VFX]]) |
| State | wall hole after a knock-through, pillar snapped, tree down, window gone, terrain crater from an ultimate | server | an attribute and one event; swapped parts if collision changes | swap to a pre-fractured variant; `Terrain:FillBall` for terrain |
| Geometry | a beam carving a trench to an exact shape, a wall that can be holed anywhere many times | server | new MeshParts/PartOperations with geometry data | `GeometryService` (queued, capped), or voxel grid |

The design question is always the same: **does anyone's hitbox, movement or line of sight change?** If not, the server should not create a single part.

For a Deepwoken-style game the honest default is: craters and debris are cosmetic, a handful of hero walls and pillars per map have state, and runtime geometry is an ultimate-only luxury, or skipped entirely.

## 2. Techniques on Roblox

### A. Swap (pre-fractured or pre-holed variant)
- Model each breakable twice: the intact piece, and a **broken variant** (a shell with a hole, a stump plus a fallen trunk). Make variants in Blender or at edit time with `GeometryService:FragmentAsync` / `SubtractAsync` from the command bar, then save them as normal assets.
- Server: on break, hide the intact part (`Transparency = 1`, `CanCollide = false`, `CanQuery = false`, `CanTouch = false`) and parent a clone of the variant, or toggle an already-placed hidden variant. Keeping the original instance (just hidden) makes restoring a one-line operation.
- Clients: see the attribute flip, then spawn the flying chunks themselves from a client pool.
- Pros: designer-controlled openings, predictable collision, assets are cached (same MeshId), and restoring is trivial. Cons: authoring time, and one hole shape per variant (keep 2-3 variants and pick one by seed).

### B. Runtime CSG and fracture (`GeometryService`)
Members on the current reference page **[Docs, as of Nov 2026]**:

| Method | Returns | Notes |
|---|---|---|
| `UnionAsync(part, parts, options)` | array of parts | yields |
| `SubtractAsync(part, parts, options)` | array of parts | yields; pair with `CalculateConstraintsToPreserve` to move welds onto results |
| `IntersectAsync(part, parts, options)` | array of parts | yields |
| `SplitApartAsync(parts, options)` | `{ Instance, Index }` entries | yields; `Index` maps a result back to its input (from the docs sample) |
| `GenerateFragmentSites(part, options)` | array of sites | not marked as yielding; the docs sample passes `Origin` and `Radius` for a local fracture; the beta post also names a site-spacing option (check casing in your Studio) |
| `FragmentAsync(part, sites, options)` | entries with `Instance` (and `Index` per the beta thread) | yields; Voronoi split into MeshParts |
| `SweepPartAsync(part, cframes, options)` | one MeshPart | yields; sweeps a shape along CFrames ("smoother cutting") |
| `CalculateConstraintsToPreserve(source, destination, options)` | records with `Constraint`, `ConstraintParent` | re-attaches constraints after an operation |

Facts from the release posts:
- Improved CSG went to **full release in Nov 2025**. Staff said `Default` collision fidelity is much faster than the precise option, and that `GeometryService` already works in LocalScripts. Staff did not answer requests for a no-replication client-only mode **[DevForum]**.
- MeshPart support plus Fragment and Sweep: Studio beta in **Mar 2026**, usable in **live games from 7 Jul 2026**. Known limits: CSG-made MeshParts hold a copy of their mesh data in memory; inputs must be watertight; meshes over about 20k faces may lose solidity; textures are discarded (geometry and vertex colour only); outputs are not saved across publishes. Staff call Fragment a tool for "simple destruction scenarios" **[DevForum]**.
- An occlusion-culling bug that made fragments vanish was fixed in client version 720 (May 2026) **[DevForum]**.
- The official page documents no option table and no numeric limits. Options seen in samples and posts: `SplitApart`, `CollisionFidelity`, `RenderFidelity`, `Origin`, `Radius`. Do not rely on any other key until you test it.

Use B for: edit-time prefracturing (excellent, no Blender needed), and at most one queued runtime operation per big ultimate. Never use it for M1s or every wall splat.

### C. Voxel / grid splitting
Community modules subdivide box parts inside a hitbox into smaller boxes, then delete or unanchor the pieces inside:
- **VoxBreaker** (octree/quadtree split of parts tagged with a `Destroyable` attribute; `CreateHitbox(size, cframe, shape, minVoxelSize, timeToReset, overlapParams)`, a reset timer, mainly tested on the client). Its thread warns that big hitboxes with small voxels produce enormous part counts, and users cap voxels per explosion **[DevForum]**.
- **Shatterbox** (2025-2026): it computes the final pieces mathematically before creating any parts, then greedy-meshes the result. Clients copy the map and run destruction locally; server destruction parts are not sent to existing clients; late joiners get fresh parts; it has a `Reset` function and a default 60 s smooth cleanup. Static box maps only, no MeshPart targets **[DevForum]**.
- This is the JJS look (cube chunks). It fits only if your map is built from **box parts on a grid**. A Deepwoken-style map made of meshes cannot be voxelized by these modules.

### D. Terrain
- `Terrain:FillBall(center, radius, Enum.Material.Air)` carves a sphere; `FillCylinder` and `FillBlock` give flatter pits **[Docs]**. Terrain voxels are 4 studs (docs samples use resolution 4), so carves under about 4 studs of radius barely show. Use rocks for small hits and carve only for ultimates.
- Terrain edits replicate to everyone, which is fine for a few big carves and bad for one carve per M1. Snapshot and restore are covered in [[Map Restoration and Destruction Budgets]].

## 3. Replication: seed and impact

```
combat hit / wall prediction (server)
   └─ DestructionService.tryBreak(target, point, normal, force)
         ├─ validates: tagged breakable, not broken, budget/queue OK
         ├─ applies state: attribute BrokenUntil = serverTime + regen, swap collision
         └─ FireAllClients(breakId, point, normal, tier, seed)   -- ~1 small message
clients
   ├─ attribute listener: show broken variant locally if needed (late joiners, streaming)
   └─ event listener: spawn debris from pool with Random.new(seed); camera shake; sound
```

- **The event is cosmetic. The attribute is the truth.** A client that misses the event (it joined late, or the part streamed in later) still reads `BrokenUntil` and shows the broken state without the flying chunks.
- **Seed-determinism has limits.** The same seed gives the same chunk sizes, directions and spin on every client. Unanchored physics then diverges per machine, which is fine for cosmetic chunks. If chunks must rest in the same place everywhere (rubble as cover), tween them along seeded arcs to seeded resting points and anchor them, with no physics.
- **Use a reliable remote** for state breaks (losing one leaves a client without the debris burst, which is acceptable; the attribute covers the state anyway), and the [[Replicating VFX and Sounds]] hint path (unreliable) for pure cosmetic craters.
- **Never send debris CFrames per frame.** That is the "replicate hundreds of parts" failure that DevForum users report as heavy lag even with modules.

## 4. Knock-through: tying destruction to combat

The wall-splat prediction already exists ([[Throw Feel and Wall Impacts]], [[Ground Slams Bounces and OTG]]). Extend its result:

1. The server's `Blockcast` along the knockback path hits a part. Walk up to its breakable root (`CollectionService` tag `Breakable`).
2. If the move's **break power** is at least the wall's `BreakPower` attribute, the wall breaks: call `tryBreak`, then **continue the knockback** past the wall with speed scaled by 0.5-0.7 instead of splatting. It counts as a wall hit for the once-per-combo rule (the combo still gets its extender), but no wall stun follows **[Rule of thumb]**.
3. If not, it is a normal wall splat, and cosmetic cracks and chips appear at the impact.
4. Re-run the `Blockcast` from the break point for the remaining distance, so the victim does not fly through a second wall behind it.

Design guardrails:
- Hero walls only. If every wall breaks, wall splats (a positional reward) disappear from the game.
- A broken wall stays open until it regenerates. That opens escape lines (JJS players use this, per a Twinfinite guide). Decide per map whether that is wanted.
- Never break the floor under a downed body or the map's outer boundary.

## 5. Strict Luau sketch (UNTESTED)

```lua
--!strict
-- ServerScriptService/Destruction/DestructionService.luau  (UNTESTED sketch)
-- State-class breaks: swap a tagged wall/pillar to its broken variant, broadcast seed + impact,
-- regenerate on a timer. Called only from the combat pipeline, never from a client remote.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local BreakEvent = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("MapBreak") :: RemoteEvent

local TAG = "Breakable"
local MAX_BREAKS_PER_SECOND = 6      -- server-wide [Rule of thumb]
local MAX_PER_PLAYER_PER_SECOND = 2  -- [Rule of thumb]
local DEFAULT_REGEN = 30             -- seconds

export type BreakResult = "broke" | "tooStrong" | "alreadyBroken" | "throttled" | "notBreakable"

local DestructionService = {}

local windowStart = 0
local breaksThisWindow = 0
local perPlayer: { [Player]: { t: number, n: number } } = {}
local rng = Random.new()

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function findRoot(inst: Instance): Model?
	local node: Instance? = inst
	while node and node ~= Workspace do
		if node:IsA("Model") and CollectionService:HasTag(node, TAG) then
			return node
		end
		node = node.Parent
	end
	return nil
end

local function throttled(source: Player?): boolean
	local t = now()
	if t - windowStart >= 1 then
		windowStart = t
		breaksThisWindow = 0
	end
	if breaksThisWindow >= MAX_BREAKS_PER_SECOND then
		return true
	end
	if source then
		local rec = perPlayer[source]
		if not rec or t - rec.t >= 1 then
			rec = { t = t, n = 0 }
			perPlayer[source] = rec
		end
		if rec.n >= MAX_PER_PLAYER_PER_SECOND then
			return true
		end
		rec.n += 1
	end
	breaksThisWindow += 1
	return false
end

-- Each breakable Model holds two child Models: "Intact" and "Broken" (Broken starts hidden).
local function setVisible(model: Model, visible: boolean)
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Transparency = if visible then (d:GetAttribute("BaseTransparency") :: number? or 0) else 1
			d.CanCollide = visible and (d:GetAttribute("BaseCollide") ~= false)
			d.CanQuery = visible
			d.CanTouch = false
		end
	end
end

local function restore(root: Model)
	local intact = root:FindFirstChild("Intact") :: Model?
	local broken = root:FindFirstChild("Broken") :: Model?
	if intact then setVisible(intact, true) end
	if broken then setVisible(broken, false) end
	root:SetAttribute("BrokenUntil", nil)
end

function DestructionService.isBroken(root: Model): boolean
	local untilT = root:GetAttribute("BrokenUntil") :: number?
	return untilT ~= nil and untilT > now()
end

-- hitPart: what the server's cast hit. power: the move's BreakPower. source: attacker (for throttling).
function DestructionService.tryBreak(hitPart: BasePart, point: Vector3, normal: Vector3, power: number, tier: number, source: Player?): BreakResult
	local root = findRoot(hitPart)
	if not root then
		return "notBreakable"
	end
	if DestructionService.isBroken(root) then
		return "alreadyBroken"
	end
	local need = root:GetAttribute("BreakPower") :: number? or math.huge
	if power < need then
		return "tooStrong"
	end
	if throttled(source) then
		return "throttled"
	end

	local regen = root:GetAttribute("RegenTime") :: number? or DEFAULT_REGEN
	local breakId = root:GetAttribute("BreakId") :: string?
	if not breakId then
		return "notBreakable" -- authoring error: every breakable needs a stable id for clients
	end
	local untilT = now() + regen
	root:SetAttribute("BrokenUntil", untilT)

	local intact = root:FindFirstChild("Intact") :: Model?
	local broken = root:FindFirstChild("Broken") :: Model?
	if intact then setVisible(intact, false) end
	if broken then setVisible(broken, true) end

	local seed = rng:NextInteger(1, 2 ^ 30)
	BreakEvent:FireAllClients(breakId, point, normal, tier, seed)

	task.delay(regen, function()
		-- Only restore if no newer break extended it (round reset may also have restored it).
		if root.Parent and root:GetAttribute("BrokenUntil") == untilT then
			restore(root)
		end
	end)
	return "broke"
end

function DestructionService.restoreAll()
	for _, inst in CollectionService:GetTagged(TAG) do
		if inst:IsA("Model") then
			restore(inst)
		end
	end
end

game:GetService("Players").PlayerRemoving:Connect(function(p)
	perPlayer[p] = nil
end)

return DestructionService
```

Client side (sketch): connect `MapBreak.OnClientEvent`, find the root by `BreakId` (keep a lookup filled from `CollectionService:GetInstanceAddedSignal(TAG)` so streamed-in walls register), and call the chunk spawner from [[Wall Breaks and Map Damage VFX]] with `Random.new(seed)`. Gate it with the [[VFX Performance Budgets]] governor. Ignore events for roots that are not streamed in.

Notes on the sketch:
- Before a playtest, it hides the `Broken` variant on load (call `restore` on every tagged model at server start) and stores `BaseTransparency` and `BaseCollide` attributes at authoring time.
- If you use runtime `FragmentAsync` for one set piece, put it behind a single-worker queue: one operation at a time, `pcall`, destroy the original only on success, never fracture fragments (cap the generations).

## Common mistakes
- Server-spawned unanchored debris for cosmetic breaks: replication and physics cost on everyone, and players get flung.
- A client remote such as `BreakWall(wall)`: exploiters level the map or spam it to lag the server. Trigger breaks from validated combat outcomes only.
- Runtime `FragmentAsync` on every wall splat: yields, new mesh data per client, fragments of fragments.
- Broken state sent only as an event: late joiners and streamed-in clients see intact walls players walk through. Use attributes.
- Making every wall breakable, so wall splats and corners lose their meaning.
- Voxel modules on a mesh-built map (they split box parts only), or voxel sizes so small that one ultimate makes thousands of parts.
- Trusting option keys you saw in a forum post. The reference page has no option table, so test each key.
- Carving terrain for M1-sized hits (4-stud voxels: nothing visible, still replicated).

## Checklist
- [ ] Every breakable classified as cosmetic, state or geometry; state objects tagged `Breakable` with `BreakId`, `BreakPower`, `RegenTime`.
- [ ] Server message is seed + impact; persistent state in attributes.
- [ ] Breaks called only from the hit pipeline or wall prediction; per-player and global caps.
- [ ] Knock-through continues the knockback at reduced speed and re-casts; counts toward the wall-hit rule.
- [ ] Runtime `GeometryService` work (if any) queued, `pcall`ed, generation-capped, measured for bandwidth.
- [ ] Restore path exists ([[Map Restoration and Destruction Budgets]]).

## Sources
- [Roblox docs: GeometryService](https://create.roblox.com/docs/reference/engine/classes/GeometryService) (member list, yields, CSG capability, samples)
- [DevForum: Full Release, Improved CSG APIs (Nov 2025)](https://devforum.roblox.com/t/full-release-improved-constructive-solid-geometry-csg-apis/4065505)
- [DevForum: Studio Beta, Solid Modeling on Meshes and new Fragment and Sweep APIs (Mar 2026, live 7 Jul 2026)](https://devforum.roblox.com/t/studio-beta-solid-modeling-on-meshes-new-fragment-and-sweep-apis/4515374)
- [DevForum: Fragment API, weird mesh streaming](https://devforum.roblox.com/t/fragment-api-werid-mesh-streaming/4555812) (occlusion bug, fixed in v720)
- [Roblox docs: Terrain](https://create.roblox.com/docs/reference/engine/classes/Terrain)
- [DevForum: VoxBreaker](https://devforum.roblox.com/t/voxbreaker-an-oop-voxel-destruction-module/2935099) · [DevForum: Shatterbox](https://devforum.roblox.com/t/shatterbox-client-server-voxel-destruction-simple-and-optimized-release-6/3674163)
- LihFolk Vault V2: Destruction and Fracture (classification, connectivity flood-fill for pre-fractured structures, rate limits)

Related: [[Combat Systems MOC]] · [[Combat Architecture Overview]] · [[Anti-Exploit for Combat]] · [[Map Destruction in TSB and JJS]]
