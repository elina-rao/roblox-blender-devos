---
tags: [vfx, shockwave, ring, mesh, particles, impact, roblox, anime]
source_confidence: medium (structure cross-checked; numbers rule of thumb unless marked)
updated: 2026-11-04
---
# Shockwaves and Rings

> [!tldr]
> - There are three shockwave types: **ground ring** (flat on the floor, aligned to the surface normal), **air ring** (perpendicular to the punch or slash axis, the "sonic boom"), and **sphere or dome** (radial explosion).
> - Build each with a **flat particle card** (`VelocityPerpendicular` + Speed 0.001) for cheap ones, or a **Neon ring mesh** tweened in size and transparency for volume.
> - Motion: **pop to about 30% size on frame 1, then expand with ease-out** over 0.2-0.4 s while transparency goes from about 0.2 to 1. Thin hard rings can be brighter, wide soft rings must be dim.
> - Layer 2-3 rings with different widths, speeds and delays (1-2 frames apart) plus one dark or dust ring. Identical concentric copies look stamped.
> - An air ring should be **cone-shaped** (a funnel mesh) or tilted, and travel slightly forward along the attack axis. That reads as "force going forward", not just "a circle appeared".

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Ground ring (particle card)

| Property | Value |
|---|---|
| Parent | Attachment on a flat invisible part, raycast onto the floor and aligned so the attachment's **up (Top) is the surface normal** |
| `EmissionDirection` | Top |
| `Orientation` | `VelocityPerpendicular`, so the card lies flat because the velocity points up |
| `Speed` | 0.001 |
| `Size` | NumberSequence 0 → 0.3 (t=0.05) → 1 (t=1), scaled to 12-30 studs; ease-out shape via many keypoints |
| `Transparency` | 0.2 → 0.3 (t=0.3) → 1 |
| `Lifetime` | 0.3-0.5 |
| `LightEmission` | 1 for energy rings; 0-0.3 for dust rings |
| `Rotation` / `RotSpeed` | random 0-360 / ±30 |
| `ZOffset` | +0.5 to +3 if the floor clips it (Twist VFX used about 7 for ground wind) |
| `EmitCount` | 1 per ring layer |

**Disc-shaped smoke ring:** `Shape = Disc`, `ShapeStyle = Surface`, `ShapeInOut = Outward`, `Speed` 15-30, `Drag` 4-6, stylised smoke texture, `Emit(12-20)`. That gives a dust ring rolling outward. Note that Sphere and Cylinder shapes misrender when the emitter is parented to an Attachment, so put shaped emitters on a **BasePart** **[Docs]**.

NumberSequence keypoints can't take easing directly, so approximate an ease-out with 4-5 keypoints:

```lua
--!strict
-- Ease-out (quartic) size curve from 0 to `maxSize`, as a NumberSequence.
local function easeOutSizeSequence(maxSize: number): NumberSequence
	local keys = {}
	for i = 0, 5 do
		local t = i / 5
		local eased = 1 - (1 - t) ^ 4
		table.insert(keys, NumberSequenceKeypoint.new(t, maxSize * eased))
	end
	return NumberSequence.new(keys)
end
```

NumberSequences allow at most 20 keypoints **[Docs]**, so 6 is fine.

## 2. Air ring / sonic boom (mesh)

- Use a **funnel or cone ring mesh** whose axis is the punch direction, so `CFrame.lookAt(contact, contact + direction)`.
- Tween: scale 0.3 → 1.6, transparency 0.1 → 1, over 0.18-0.25 s (Quart Out), moving 1-3 studs forward along the axis.
- Fire 2-3 rings at 0, 2 and 4 frames along the axis, each slightly larger and fainter. This is the TSB and JJS "punch through air" look **[Unverified, observed]**.
- Add streaks (`VelocityParallel`, `SpreadAngle` 10-20 around the axis) to sell the direction.

## 3. Sphere / dome blast

- Use a Neon sphere shell (a noise-carved spiky mesh looks anime, see [[Mesh VFX]]) plus a smooth inner core sphere.
- Core: scale 0 → 1 in 2 frames, held 1-2 frames, transparency 0 → 1 over 0.2 s.
- Shell: scale 0.5 → 2 over 0.3 s, transparency 0.3 → 1, with spin.
- Dark contrast: a non-Neon (SmoothPlastic) shell slightly larger at 0.5 → 1 transparency, or a dark smoke burst.
- Domes larger than the character must be mostly transparent within about 0.1 s, or they hide everyone in the blast.

## 4. Layering a heavy-hit shockwave

| Δ frames (60 fps) | Layer |
|---|---|
| 0 | flash ([[Anime Impact VFX Anatomy]]) |
| 1 | thin bright ring, fast (0.2 s), `LightEmission` 1 |
| 2 | wide soft ring, slower (0.35 s), dim |
| 3 | dust or dark ring (Disc smoke), 0.5 s |
| 2-4 | ground ring under the victim + crater on heavies ([[Ground Debris and Craters]]) |

## 5. Pooled ring spawner

```lua
--!strict
local TweenService = game:GetService("TweenService")

-- Plays an air ring along `direction` from `origin` using a pooled mesh part.
local function playAirRing(ring: BasePart, origin: Vector3, direction: Vector3, delaySeconds: number, release: (BasePart) -> ())
	local base = ring:GetAttribute("BaseSize")
	local baseSize: Vector3 = if typeof(base) == "Vector3" then base else ring.Size
	local dir = if direction.Magnitude > 1e-3 then direction.Unit else Vector3.zAxis
	task.delay(delaySeconds, function()
		ring.CFrame = CFrame.lookAt(origin, origin + dir)
		ring.Size = baseSize * 0.3
		ring.Transparency = 0.1
		local info = TweenInfo.new(0.22, Enum.EasingStyle.Quart, Enum.EasingDirection.Out)
		local tween = TweenService:Create(ring, info, {
			Size = baseSize * 1.6,
			CFrame = CFrame.lookAt(origin + dir * 2, origin + dir * 3),
			Transparency = 1,
		})
		tween.Completed:Once(function()
			release(ring)
		end)
		tween:Play()
	end)
end
```

Mesh orientation depends on the mesh's authored axis. If the funnel faces sideways, multiply the CFrame by a fixed correction rotation stored as an attribute on the template.

## Common mistakes

- A ring that grows linearly reads as inflating. Use ease-out.
- A bright, opaque wide ring, which is an overdraw spike and blinds the opponent.
- Ground rings not aligned to slopes, so they float or clip. Raycast and use the normal.
- 4+ identical concentric rings. Vary width, speed and texture.
- Shaped emitters (Sphere, Cylinder) parented to Attachments, which misrender **[Docs]**.

## Checklist

- [ ] Ring type chosen (ground, air or dome) to match the attack.
- [ ] Ease-out growth, hold-then-fade transparency.
- [ ] 2-3 distinct layers staggered by frames, plus one dark or dust layer.
- [ ] Ground rings raycast and aligned to the normal.
- [ ] Large rings dim and transparent; pooled meshes.

## Sources

- Roblox docs, Particle emitters (shapes, orientation, ZOffset): https://create.roblox.com/docs/effects/particle-emitters
- Roblox docs, NumberSequence: https://create.roblox.com/docs/reference/engine/datatypes/NumberSequence
- Twist VFX, How to Make Slash VFX (ground layers): https://www.youtube.com/watch?v=zlKdwujvP2A
- Paul1Rb, Insane 3D VFX (sphere shells): https://www.youtube.com/watch?v=N6cfIpfklD4
- LihFolk Vault V2: VFX Design Playbook (ground burst), Particle Emitters In Depth

Related: [[Anime PvP VFX MOC]] · [[Mesh VFX]] · [[Anime Impact VFX Anatomy]] · [[Camera Shake]]
