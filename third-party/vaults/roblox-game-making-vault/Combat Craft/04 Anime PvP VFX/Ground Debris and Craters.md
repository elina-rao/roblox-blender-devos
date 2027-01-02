---
tags: [vfx, crater, debris, rocks, raycast, pooling, roblox, battlegrounds]
source_confidence: medium (community modules read; numbers from the TSB-style crater module; code written for this note and not run)
updated: 2026-11-04
---
# Ground Debris and Craters

> [!tldr]
> - Battlegrounds craters are **a ring of tilted rocks** placed by raycasts, **coloured and textured from the ground they hit**, that pop up in about 0.1 s, stay a few seconds, then sink away. Add a few **flying rocks** with arcs, a dust ring and a crack decal for heavies.
> - Everything is **client-side visuals** from a pooled part cache. The server only sends `(position, normal, radius, tier)`.
> - TSB-style module numbers: ring radius 10 with 9 rocks; rocks about 2.3-4.5 studs; sink 8 studs below to hide; out in 0.1 s; back at 5 s over 2 s; flying rocks 6 with outward speed about 23-35 and up 35-55 studs/s **[Measured from the module's code, a DevForum community resource]**.
> - Rocks: `Anchored` for crater rocks, `CanCollide`, `CanQuery` and `CanTouch` false, `CastShadow` false. Flying debris uses a no-collide-with-players collision group or pure tweened arcs.
> - Copy `Material` and `Color` from the raycast hit (Terrain: `RaycastResult.Material` and `Terrain:GetMaterialColor`).

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Anatomy

| Layer | Build | Tier |
|---|---|---|
| Crater rocks | ring of N rocks, tilted outward, half sunk | heavy, slam, ultimate |
| Inner rocks / rows | a second, smaller ring at 0.5 r (CraterRows) | ultimate |
| Flying debris | 4-12 small rocks thrown in arcs, shrinking out | heavy+ |
| Dust ring | Disc smoke emitter ([[Shockwaves and Rings]]) | heavy+ |
| Crack decal | flat part with a crack texture decal, fading after 3-5 s | slam |
| Debris particles | rock-shard flipbook (8x8 Random), `Acceleration` (0, -30, 0), `Speed` 30-100, `Drag` 7, life 0.5-1 (Twist VFX) | any ground hit; the cheap substitute for flying rocks on low quality |

Battlegrounds polish also relies on maps with tileable ground materials that match the rocks (a DevForum help thread).

## 2. Placement rules

- **Raycast down** from slightly above the impact (origin + normal × 3) toward the ground, only against the map (`RaycastParams` include list of the map folder). If it misses, spawn nothing.
- For each rock, raycast again from above its ring position so rocks follow uneven ground.
- **Tilt outward** (rocks lean away from the centre) with small random roll and yaw. Sink the base 30-45% of its height.
- **Wall impacts:** use the hit normal as "up" so craters appear on walls (the Rocks Module added surface-normal support).
- **Cap per client:** at most 2-3 live craters per player and a global limit. The oldest sink early when the cap is exceeded **[Rule of thumb]**.

## 3. Crater code (client, pooled)

```lua
--!strict
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

export type Pool = {
	take: (self: Pool) -> BasePart?,
	give: (self: Pool, part: BasePart) -> (),
}

local mapFolder = Workspace:WaitForChild("Map")
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = { mapFolder }

local function surfaceLook(result: RaycastResult): (Enum.Material, Color3)
	local hit = result.Instance
	if hit:IsA("BasePart") then
		return hit.Material, hit.Color
	end
	if hit:IsA("Terrain") then
		local ok, color = pcall(function()
			return hit:GetMaterialColor(result.Material)
		end)
		return result.Material, if ok then color else Color3.fromRGB(110, 100, 90)
	end
	return Enum.Material.Slate, Color3.fromRGB(110, 100, 90)
end

-- Spawns a ring of rocks around `center`. Returns how many rocks were placed.
local function spawnCrater(pool: Pool, center: Vector3, radius: number, count: number, rockSize: number): number
	local placed = 0
	local ring = radius * 0.55
	local startAngle = math.random() * math.pi * 2
	for i = 1, count do
		local angle = startAngle + (i - 1) * (math.pi * 2 / count)
		local offset = Vector3.new(math.cos(angle), 0, math.sin(angle)) * ring
		local result = Workspace:Raycast(center + offset + Vector3.new(0, 6, 0), Vector3.new(0, -14, 0), params)
		if not result then
			continue
		end
		local rock = pool:take()
		if not rock then
			break -- pool exhausted: budget reached
		end
		local material, color = surfaceLook(result)
		pcall(function()
			rock.Material = material -- some terrain-only materials are not valid on parts
		end)
		rock.Color = color
		local s = rockSize * (1 + math.random() * 0.5)
		rock.Size = Vector3.new(s, s * 0.85, s)

		-- Lean outward: build a frame whose up is the surface normal, then tilt away from the centre.
		local up = result.Normal
		local outward = (result.Position - center)
		outward = if outward.Magnitude > 1e-3 then outward.Unit else Vector3.xAxis
		local base = CFrame.lookAt(result.Position, result.Position + outward, up)
		local final = base
			* CFrame.new(0, -s * 0.35, 0)
			* CFrame.Angles(math.rad(-25 - math.random() * 20), math.rad(math.random(-10, 10)), math.rad(math.random(-8, 8)))
		local hidden = final * CFrame.new(0, -s * 2, 0)

		rock.CFrame = hidden
		TweenService:Create(rock, TweenInfo.new(0.1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { CFrame = final }):Play()
		task.delay(4 + math.random(), function()
			local sink = TweenService:Create(rock, TweenInfo.new(1.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { CFrame = hidden })
			sink.Completed:Once(function()
				pool:give(rock)
			end)
			sink:Play()
		end)
		placed += 1
	end
	return placed
end
```

Pool parts are anchored, `CanCollide`, `CanQuery` and `CanTouch` false, `CastShadow` false, and parented once to a client-only folder. Hide returned parts by moving them far away (for example `CFrame.new(0, -10000, 0)`), which avoids reparenting churn.

**Flying rocks:** for pure visuals, tween each rock along a Bézier or parabola over 0.6-0.9 s (Bezier Debris uses a duration range of 0.6-0.9), raycast the landing point, then shrink to 0. That is cheaper and more deterministic than unanchored physics. If you do use physics, use `AssemblyLinearVelocity` (the TSB-style module still uses deprecated `Velocity`) and a collision group that ignores characters.

## 4. Scaling

| Hit | Crater |
|---|---|
| M1 finisher / slam | radius 5-6, 6-8 rocks, no flyers |
| Skill slam | radius 8-10, 9-12 rocks, 4-6 flyers, dust ring |
| Ultimate | radius 14-20, two rows, 8-12 flyers, crack decal, lingering dust |

On low quality, drop flyers and the second row and swap rocks for a debris-particle burst.

## Common mistakes

- Server-spawned rocks, which replicate hundreds of parts per slam and lag everyone.
- No pool, so frequent Instance.new and Destroy causes GC hitches (the vault's measured cause of "hitch every few seconds").
- Rocks that collide or are queryable, so players trip and hitbox raycasts hit rocks.
- Rocks in a fixed colour on every map. Copy them from the hit.
- Unlimited craters in a 12-player server. Cap them.
- Raycasting against everything, so rocks land on characters' heads. Use an include list of map geometry.

## Checklist

- [ ] Client-only, pooled, capped per player and globally.
- [ ] Raycast to the map only; follows slopes and walls via the normal.
- [ ] Material and colour from the hit; terrain handled.
- [ ] Pop in about 0.1 s, hold 3-5 s, sink 1.5-2 s.
- [ ] Rocks non-collidable, non-queryable, no shadows.
- [ ] Low-quality fallback (particle debris).

## Sources

- DevForum, Battlegrounds crater module: https://devforum.roblox.com/t/battlegrounds-crater-module/3370194
- DevForum, Bezier Debris 1.0: https://devforum.roblox.com/t/bezier-debris-10/4755754
- DevForum, Rocks Module - useful for anime game skill effects: https://devforum.roblox.com/t/rocks-module-useful-for-anime-games-skill-effects/1687374
- DevForum, How do I create this crater/rock effect: https://devforum.roblox.com/t/how-do-i-create-this-craterrock-effect/2796810
- MoldySugar, 2025 Roblox VFX Scripting Tutorial (rock module usage): https://www.youtube.com/watch?v=XXCGWREKpo0
- Roblox docs, WorldRoot:Raycast: https://create.roblox.com/docs/reference/engine/classes/WorldRoot#Raycast
- LihFolk Vault V2: VFX Performance Budgets and Culling (pools)

Related: [[Anime PvP VFX MOC]] · [[Shockwaves and Rings]] · [[VFX Performance Budgets]] · [[Camera Shake]]
