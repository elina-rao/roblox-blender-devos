---
tags: [vfx, destruction, wall-break, crater, glass, pillar, tree, debris, pooling, roblox, battlegrounds]
source_confidence: medium-low (recipes are this vault's design built on its crater and slam notes; API facts from the Roblox docs; timings rule of thumb; code not run)
updated: 2026-11-05
---
# Wall Breaks and Map Damage VFX

> [!tldr]
> - A knock-through reads in **five beats**: contact flash and the biggest hit-stop of the move → the hole appears (state swap) → chunks burst **along the knockback direction** → a dust plume rolls out of both sides of the hole → small debris rains down for about 1 s. The victim must be visible through the dust within 0.2 s.
> - Chunks come from a **client pool** of a few rock and plank shapes, tinted from the wall's `Color` and `Material`, laid out from `Random.new(seed)` so every client gets the same burst ([[Destructible Environments Architecture]]).
> - **Cones, not spheres:** 70-80% of chunks go out within about 35 degrees of the knockback direction, the rest spray back toward the attacker. Speed 30-60 studs/s, life 1.5-3 s, then shrink and return to the pool **[Rule of thumb]**.
> - Pillars and trees **topple** (pivot about the break line, tween or one short physics fall, then anchor). Glass **shatters** into thin, fast, bright shards with a high crack sound. Each material gets its own debris shape, sound and dust colour.
> - Leave a mark that outlives the debris: a crack decal ring on walls that did not break, scorched or cracked ground, the hole itself until regeneration.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]** · **[Observed]**.

## 1. Event ladder

| Event | Visual | Debris | Lingers | Sound |
|---|---|---|---|---|
| Wall splat, wall holds | Crack decal on `hit.Normal`, small chip burst, dust puff | 4-6 chips | crack 4-6 s | thud + crunch |
| Knock-through (wall breaks) | Hole swap, chunk cone, two-sided dust plume, rain of grit | 10-16 chunks + 30 grit particles | hole until regen | big crunch + rubble tail |
| Pillar snap | Top section topples away from the hit, dust ring at the base when it lands | 6-10 chunks at the break | fallen top 8-15 s, then sinks | crack, then a delayed heavy land |
| Tree break | Trunk splinters, canopy falls, leaf burst | 6 splinters + 20 leaf particles | 8-15 s | wood snap + leaf rustle |
| Glass | Pane vanishes, shards spray, glint particles | 12-20 thin shards | 1-1.5 s | high shatter |
| Ground crater (part floor) | rock ring ([[Ground Debris and Craters]]) | per tier | 4-6 s | thud |
| Ground crater (terrain, ultimate) | `FillBall` carve + rock ring on the rim + dust dome | rim rocks + flyers | until regen | sub-bass boom |

All sizes follow [[Slam and Launch VFX]]: the slam or knock-through is the climax, and bounces and holds are echoes.

## 2. Knock-through timeline

| t (ms) | What happens | Where |
|---|---|---|
| 0 | Impact flash at the contact point; hit-stop 80-120 ms on both bodies ([[Hit-Stop and Impact Frames]]) | client |
| 0 | Server state swap is already in flight; locally, hide the intact wall pieces if the event arrives first | client |
| 0-30 | Chunk burst spawns from the hole outline, first frame at full size | client pool |
| 30-200 | Dust plume: two disc emitters, one per face of the wall, `Speed` 8-15, life 0.6-1.0, colour from the wall | client |
| 80-120 | Hit-stop ends; victim resumes travel through the hole; trail on the victim | victim client |
| 0-400 | Camera shake: large within 30 studs, falloff by distance ([[Camera Shake]]) | each client |
| 200-1200 | Grit rain (falling particle emitter on the top edge of the hole) | client |
| 1500-3000 | Chunks shrink to 0 over 0.3 s and return to the pool | client |

Keep the dust thin enough (transparency at least 0.4 by 0.15 s) that the victim's silhouette is readable. Combat state outranks spectacle ([[VFX Principles for Combat]]).

## 3. Chunk burst (client, pooled, seeded; UNTESTED)

```lua
--!strict
-- StarterPlayerScripts/Vfx/ChunkBurst.luau  (UNTESTED sketch)
-- Seeded cone of tweened chunks. Pure visuals: no physics, so every client shows the same arcs.
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

export type Pool = {
	take: (self: Pool) -> BasePart?,
	give: (self: Pool, part: BasePart) -> (),
}

export type BurstSpec = {
	origin: Vector3,
	direction: Vector3,  -- knockback direction (unit)
	color: Color3,
	material: Enum.Material,
	count: number,
	coneDeg: number,     -- e.g. 35
	backFraction: number, -- e.g. 0.25 spray toward the attacker
	sizeMin: number,
	sizeMax: number,
}

local GRAVITY = Workspace.Gravity

local function randomInCone(rng: Random, axis: Vector3, coneDeg: number): Vector3
	local cosMax = math.cos(math.rad(coneDeg))
	local z = rng:NextNumber(cosMax, 1)
	local phi = rng:NextNumber(0, math.pi * 2)
	local r = math.sqrt(1 - z * z)
	local localDir = Vector3.new(r * math.cos(phi), r * math.sin(phi), -z)
	return CFrame.lookAt(Vector3.zero, axis):VectorToWorldSpace(localDir)
end

local function spawnBurst(pool: Pool, spec: BurstSpec, seed: number)
	local rng = Random.new(seed)
	for _ = 1, spec.count do
		local chunk = pool:take()
		if not chunk then
			break -- budget reached
		end
		local axis = if rng:NextNumber() < spec.backFraction then -spec.direction else spec.direction
		local dir = randomInCone(rng, axis, spec.coneDeg)
		local speed = rng:NextNumber(30, 60)
		local life = rng:NextNumber(0.9, 1.4) -- flight time before landing/shrink
		local s = rng:NextNumber(spec.sizeMin, spec.sizeMax)

		chunk.Size = Vector3.new(s, s * rng:NextNumber(0.5, 0.9), s * rng:NextNumber(0.6, 1))
		chunk.Color = spec.color
		pcall(function()
			chunk.Material = spec.material
		end)
		local start = CFrame.new(spec.origin) * CFrame.Angles(rng:NextNumber(0, 6.28), rng:NextNumber(0, 6.28), 0)
		chunk.CFrame = start

		-- Ballistic arc driven by one tweened NumberValue per chunk (simple; see the note below for a shared stepper).
		local v0 = dir * speed
		local spin = CFrame.Angles(rng:NextNumber(-8, 8), rng:NextNumber(-8, 8), 0)
		local alpha = Instance.new("NumberValue")
		alpha.Changed:Connect(function(t: number)
			local tt = t * life
			local pos = spec.origin + v0 * tt + Vector3.new(0, -0.5 * GRAVITY * 0.35 * tt * tt, 0)
			chunk.CFrame = CFrame.new(pos) * start.Rotation * spin:Lerp(CFrame.identity, 1 - t)
		end)
		local fly = TweenService:Create(alpha, TweenInfo.new(life, Enum.EasingStyle.Linear), { Value = 1 })
		fly.Completed:Once(function()
			alpha:Destroy()
			local shrink = TweenService:Create(chunk, TweenInfo.new(0.3), { Size = Vector3.zero })
			shrink.Completed:Once(function()
				pool:give(chunk)
			end)
			task.delay(rng:NextNumber(0.4, 1.2), function()
				shrink:Play()
			end)
		end)
		fly:Play()
	end
end

return spawnBurst
```

- Pool parts are anchored, `CanCollide`/`CanQuery`/`CanTouch` false, `CastShadow` false, parented once to a client folder ([[Ground Debris and Craters]] uses the same pool contract).
- Gravity is scaled down (0.35) so chunks hang in the air in an anime way. This sketch does not raycast the landing; for chunks that should rest on the floor, raycast the end point and stop there.
- Creating a `NumberValue` per chunk is simple, not cheap. For heavy use, replace it with one shared Heartbeat stepper that updates every live chunk ([[VFX Performance Budgets]] "one shared stepper").
- Real physics is an option for the **low-count, close-up** case only: unanchored chunks in a `Debris` collision group that ignores characters, `ApplyImpulse` once, then anchor after 1.5 s or when asleep ([[Map Restoration and Destruction Budgets]]).

## 4. Per-material recipes

| Material | Chunk shape | Dust | Extra |
|---|---|---|---|
| Concrete / stone | blocky wedges, 1-3 studs | grey, dense | rebar sticks (thin dark cylinders) on big breaks |
| Brick | flat bricks 1×0.5×0.5 scaled | orange-grey | 2-3 large wall slabs that tip over |
| Wood | long thin planks and splinters | light brown, thin | snap sound; splinters spin fast |
| Glass | thin triangles (wedge parts, `Glass` material, `Transparency` 0.3-0.5) | none | 6-10 glint particles (`LightEmission` 1), shards fall fast with no float |
| Terrain ground | rock ring + dirt clods coloured with `Terrain:GetMaterialColor` | from the terrain colour | crack decal on the rim |
| Tree | splinters at the break, leaf particles from the canopy | none | canopy falls as one part, then sinks |

Copy `Color` and `Material` from the hit part (or `RaycastResult.Material` for terrain) the same way the crater module does. A chunk in the wrong colour reads as a VFX asset and breaks the illusion.

## 5. Topple (pillars, trees, lamp posts)

- The broken variant contains a **stump** (stays, anchored) and a **top** (the moving piece). Pivot the top about the break line, on the side away from the hit.
- Tween the pivot angle 0 → 85-90 degrees over 0.6-0.9 s with `Quad In` (it accelerates as it falls), then a small 3-5 degree bounce back. Add a dust ring and shake on landing. Use `PivotTo` on the top model each step, or tween a `CFrameValue`.
- **Collision:** if the fallen top should block paths, the server owns the swap and the final resting CFrame (from the seed: the direction is the hit direction, so it is deterministic). Clients only animate the fall. If it should not block, keep it client-only and non-collidable.
- After 8-15 s, sink the top 6-10 studs over 2 s (the crater "sink away" trick) before regeneration restores the intact piece.

## 6. Terrain crater on ultimates

1. The server carves: `Terrain:FillBall(point, radius, Enum.Material.Air)` with radius 8-14 for an ultimate. Optionally carve a flatter bowl with `FillCylinder` (Air) plus a thin `FillBall` of the floor material underneath so the pit has a floor **[Docs API; sizes rule of thumb]**.
2. Clients: rim rock ring at `radius` + 1, dust dome, flyers, all from the hint.
3. Never carve deeper than about 6 studs in arenas. Players stuck in a pit lose fights to the camera, not to skill.
4. Regeneration restores the voxels ([[Map Restoration and Destruction Budgets]]).

## Common mistakes
- Chunks exploding in a sphere. The knockback direction is the story, so use a cone.
- Dust so thick the victim disappears for half a second during a combo.
- One generic grey rock for every material.
- Physics chunks that collide with characters (trips, flings) or stay unanchored forever.
- A hole that appears late, after the victim has already flown through a still-visible wall. Hide the intact wall locally when the event arrives, even if the replicated swap is a few frames behind.
- Topples that fall toward the attacker. Fall direction = hit direction.
- Glass with slow, floating shards; glass reads as fast and bright.

## Checklist
- [ ] Five-beat knock-through with the biggest hit-stop at contact.
- [ ] Seeded, pooled, cone-shaped chunk burst tinted from the hit surface.
- [ ] Per-material chunk, dust and sound sets.
- [ ] Pillars and trees topple about the break line, then sink before regeneration.
- [ ] Terrain carves only on ultimates, at most about 6 studs deep, with rim rocks.
- [ ] Counts inside [[VFX Performance Budgets]]; low-quality mode uses particles instead of chunks.

## Sources
- Builds on [[Ground Debris and Craters]] (pool contract, surface colour copy), [[Slam and Launch VFX]] (escalation), [[Throw Feel and Wall Impacts]] (wall prediction, hit-stop sizes), [[VFX Forge Shockwaves Shake and Screen Effects]] (Forge debris rocks in a self-ignoring collision group)
- [Roblox docs: Terrain (FillBall, FillCylinder, GetMaterialColor)](https://create.roblox.com/docs/reference/engine/classes/Terrain)
- [Roblox docs: TweenService](https://create.roblox.com/docs/reference/engine/classes/TweenService)
- [DevForum: Battlegrounds crater module](https://devforum.roblox.com/t/battlegrounds-crater-module/3370194)
- LihFolk Vault V2: Destruction and Fracture (swap-and-fake technique, client-only debris)

Related: [[Anime PvP VFX MOC]] · [[Destructible Environments Architecture]] · [[Map Destruction in TSB and JJS]] · [[Combat Sound Design]]
