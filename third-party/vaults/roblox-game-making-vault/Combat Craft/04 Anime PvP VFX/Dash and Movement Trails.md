---
tags: [vfx, trail, dash, afterimage, speed-lines, movement, roblox, anime]
source_confidence: medium (Trail API from the docs; recipes rule of thumb and vault-measured patterns)
updated: 2026-11-05
---
# Dash and Movement Trails

> [!tldr]
> - A dash reads through **4 layers**: a takeoff burst (dust and wind ring at the start), a **body trail** (Trail on the torso, or wind streak cards), **afterimages** (fading clones of the pose), and an arrival puff. Add speed lines on the dasher's screen only.
> - Trail settings: two attachments 1.5-3 studs apart on the torso, `Lifetime` 0.12-0.25, `WidthScale` 1 → 0, `Transparency` 0.3 → 1, `FaceCamera = true` for a body streak, `LightEmission` 0.5-1, `LightInfluence` 0, `MinLength` about 0.1.
> - **Enable Trails only inside the dash window**, and call `Trail:Clear()` before enabling, or you get a streak across the map from the last position.
> - Afterimages are 3-5 copies of the character (or just a translucent Highlight-filled clone) spawned every 0.03-0.05 s and faded over about 0.2 s. Cap them and pool them.
> - Weapon trails: a Trail between the guard and tip attachments, enabled from the `TrailStart` to the `TrailEnd` marker only.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

Revised 2026-11-05: weapon-trail markers renamed `TrailOn` / `TrailOff` → **`TrailStart` / `TrailEnd`** (Value `Blade`, or `BladeL` for an off-hand blade), the one pair in [[Markers for Hitboxes and VFX]] (inconsistency 3 in [[Styl Weapon Recipe Book]]).

## 1. Trail properties that matter

| Property | Dash body | Weapon swing | Notes |
|---|---|---|---|
| `Attachment0/1` | upper and lower torso (1.5-3 studs apart) | guard and tip | the gap sets the width **[Docs]** |
| `Lifetime` | 0.12-0.25 | 0.1-0.2 | lower is snappier and shorter **[Docs]** |
| `WidthScale` | 1 → 0 | 1 → 0.2 | NumberSequence over the trail's length |
| `Transparency` | 0.3 → 1 | 0 → 1 | |
| `Color` | element ColorSequence, white at the head | white head, element tail | |
| `FaceCamera` | true | false (keeps the blade plane) | **[Docs]** |
| `LightEmission` / `LightInfluence` | 0.6-1 / 0 | 1 / 0 | |
| `MinLength` | 0.05-0.15 | 0.05 | segment spacing; smaller is smoother |
| `MaxLength` | 0 (unlimited) or 20-40 | 0 | caps the total length |
| `TextureMode` | Stretch | Stretch | Stretch repeats the texture TextureLength times over the whole trail **[Docs]** |

Deepwoken and Type Soul dashes keep the trail subtle (a thin wind streak), while TSB uses bigger wind and dust bursts at takeoff **[Unverified, observed]**. For a Deepwoken-style game, keep the body trail thin and let the takeoff burst carry the read.

## 2. Dash recipe

| Beat | Layer | Settings |
|---|---|---|
| Takeoff (0 s) | dust puff at the feet, raycast to the ground | stylised smoke, `Emit(4-6)`, `Speed` 6-12 backwards, `Drag` 5, life 0.4 |
| | wind ring card behind the player, facing the dash axis | flat card `VelocityPerpendicular`, size 3 → 8, life 0.2 |
| During (0-0.25 s) | body Trail enabled | table above |
| | wind streak emitter, `LockedToPart` false | `VelocityParallel`, `Rate` 30-60 (enabled for the window) or `Emit` every 0.05 s, life 0.15 |
| | afterimages | 3-5 clones |
| Arrival | small dust puff plus a slide mark | life 0.3 |
| Dasher only | speed lines (ScreenGui) + FOV kick of +5 to +8 | the onlooker never sees screen effects ([[Impact Frames and Screen Effects]]) |

## 3. Trail window (Luau)

```lua
--!strict
-- Enables a trail only for a window, clearing old points first.
local function trailWindow(trail: Trail, seconds: number)
	trail:Clear() -- removes stale segments from the last time it was on
	trail.Enabled = true
	task.delay(seconds, function()
		if trail.Parent then
			trail.Enabled = false -- existing segments fade out over Lifetime
		end
	end)
end
```

For weapon trails, call `trail:Clear()` and enable on the `TrailStart` marker, and disable on `TrailEnd` ([[VFX Timing and Layering]]). The vault documented the "sheet of trail under the blade" bug when the trail stays on through the wind-up **[Measured]**.

## 4. Afterimages (Luau, pooled)

Cloning full characters is costly (Humanoid, accessories, layered clothing). Prebuild **a ghost rig per player once** with plain parts or MeshParts copied from the character's limbs (R6 makes this easy: 6 parts, no Humanoid), all `Anchored`, non-collidable, `CastShadow` false, `Material = Neon` or a Highlight on the ghost model. Pose it by copying limb CFrames.

```lua
--!strict
local TweenService = game:GetService("TweenService")

-- Snapshots limb CFrames from `character` onto a ghost model whose parts share the limb names.
local function poseGhost(ghost: Model, character: Model)
	for _, part in ghost:GetChildren() do
		if part:IsA("BasePart") then
			local source = character:FindFirstChild(part.Name)
			if source and source:IsA("BasePart") then
				part.CFrame = source.CFrame
				part.Transparency = 0.35
			end
		end
	end
end

local function fadeGhost(ghost: Model, duration: number, release: (Model) -> ())
	local last: Tween? = nil
	for _, part in ghost:GetChildren() do
		if part:IsA("BasePart") then
			local t = TweenService:Create(part, TweenInfo.new(duration, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Transparency = 1 })
			t:Play()
			last = t
		end
	end
	if last then
		last.Completed:Once(function()
			release(ghost)
		end)
	else
		release(ghost)
	end
end
```

Spawn one ghost every 0.04 s during the dash (3-5 total), from a pool of about 5 ghosts per player. On low quality, use 2 ghosts or none.

## 5. Other movement VFX

- **Sprint:** a faint dust kick on footstep markers. No trail; trails on running read as noise.
- **Air dash / double jump:** a small ring under the feet (air ring, [[Shockwaves and Rings]]).
- **Knockback / ragdoll flight:** a trail on the victim plus dust when they hit a wall or the ground. This is a "weight" cue tied to knockback strength.
- **Wall slam:** a crater on the wall using the hit normal ([[Ground Debris and Craters]]).

## Common mistakes

- Trails enabled permanently, which costs a constant draw and creates streaks when teleporting or respawning.
- Not calling `Clear()`, so a streak runs from the previous position on enable.
- Full character `:Clone()` for afterimages every frame, causing memory and GC spikes and layered-clothing cost **[Docs: creating Humanoid models is expensive]**.
- Speed lines and FOV kicks played for onlookers.
- Wide, bright body trails that hide the dasher's direction. Thin is more readable.

## Checklist

- [ ] Takeoff burst, a thin body trail, optional afterimages, arrival puff.
- [ ] Trail windows bound to markers or dash duration; `Clear()` before enable.
- [ ] Ghost rigs pooled per player, at most about 5.
- [ ] Screen effects only for the local dasher.
- [ ] Low-quality tier drops afterimages and streak emitters.

## Sources

- Roblox docs, Trails: https://create.roblox.com/docs/effects/trails
- Roblox docs, Trail class: https://create.roblox.com/docs/reference/engine/classes/Trail
- Roblox docs, Improve performance (Humanoid model churn): https://create.roblox.com/docs/performance-optimization/improve
- Develuper, How to ACTUALLY Use VFX in Roblox: https://www.youtube.com/watch?v=TkNZETIu0CM
- LihFolk Vault V2: VFX Timing with Animation (trail window), Beams and Trails

Related: [[Anime PvP VFX MOC]] · [[Combat Animation Timing]] · [[Camera Shake]] · [[VFX Forge MOC]]
