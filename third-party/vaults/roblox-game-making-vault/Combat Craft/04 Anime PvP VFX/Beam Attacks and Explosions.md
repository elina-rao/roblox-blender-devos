---
tags: [vfx, beam, laser, explosion, projectile, anime, roblox]
source_confidence: medium (Beam API from the docs; recipes rule of thumb and the vault's projectile notes; code written for this note, not run)
updated: 2026-11-04
---
# Beam Attacks and Explosions

> [!tldr]
> - An anime beam attack ("Kamehameha", Hollow Purple, a Type Soul cero) has four parts: **charge at the source → muzzle flare → beam body → impact explosion at the end point**, plus ground scarring along the path for big ones.
> - Beam body: **2-4 stacked `Beam`s** between a source attachment and an end attachment: a white thin core, an element body, a wide soft glow, and an optional scrolling energy texture (`TextureSpeed`). Use `FaceCamera = true` and `LightEmission` 1 on all of them except a dark outer layer.
> - The end point comes from a **server raycast** for gameplay. Clients raycast the same line for visuals and move the end attachment each frame, so the beam stops at walls.
> - Width animation: open fast (0 → full in 0.1 s), pulse ±10% while held, collapse to 0 over 0.15 s. Dissipate with sparks and smoke along the line.
> - Explosion: flash → core sphere → spiky shell → shockwave ring → smoke column → falling debris → crater. Keep the dome mostly transparent after 0.1 s ([[Shockwaves and Rings]]).

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Beam body stack

| Layer | Width | Texture | Settings |
|---|---|---|---|
| Core | 0.6-1.2 | soft band (white) | `Color` white, `Brightness` 2-4, `LightEmission` 1, `ZOffset` 0.1 |
| Body | 3-5 | energy band with streaks | element colour, `TextureMode = Wrap`, `TextureLength` 4-8, `TextureSpeed` 2-4 (scrolls), `LightEmission` 1 |
| Glow | 7-10 | soft gradient | element colour, `Transparency` 0.7-0.85, `Brightness` 0.5 |
| Dark rim (optional) | 5-6 | soft band | dark saturated element colour, `LightEmission` 0, `Transparency` 0.4, `ZOffset` -0.1 |

- All layers: `FaceCamera = true`, `Segments` 10 (a straight beam doesn't need more), `LightInfluence` 0.
- `Width0` is slightly smaller at the source for a perspective taper, and `Width1` slightly larger at the end.
- **Spiral wrap (optional):** a spiral mesh or a Trail on an attachment orbiting the axis.
- **Particles along the beam:** a Box-shaped emitter on an invisible part stretched along the beam (sized each frame or set at fire), `Rate` ≤ 60, emitting specks outward. Attachments can't hold box volumes correctly for all shapes **[Docs: Sphere and Cylinder misrender on attachments]**.

## 2. Client beam controller

```lua
--!strict
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

export type BeamRig = {
	source: Attachment,
	finish: Attachment,
	beams: { Beam },
	impact: Attachment, -- holds the end-point emitters, moved with finish
}

-- Keeps the beam's end on the first obstacle along `direction`, for `duration` seconds.
local function runBeam(rig: BeamRig, direction: Vector3, maxLength: number, duration: number, params: RaycastParams)
	local baseWidths: { { w0: number, w1: number } } = {}
	for i, b in rig.beams do
		baseWidths[i] = { w0 = b.Width0, w1 = b.Width1 }
		b.Width0 = 0
		b.Width1 = 0
		b.Enabled = true
		-- Open fast.
		TweenService:Create(b, TweenInfo.new(0.1, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), {
			Width0 = baseWidths[i].w0,
			Width1 = baseWidths[i].w1,
		}):Play()
	end

	local dir = if direction.Magnitude > 1e-3 then direction.Unit else Vector3.zAxis
	local started = os.clock()
	local conn: RBXScriptConnection
	conn = RunService.Heartbeat:Connect(function()
		local origin = rig.source.WorldPosition
		local result = Workspace:Raycast(origin, dir * maxLength, params)
		local endPos = if result then result.Position else origin + dir * maxLength
		rig.finish.WorldPosition = endPos
		rig.impact.WorldPosition = endPos

		if os.clock() - started >= duration then
			conn:Disconnect()
			for _, b in rig.beams do
				local close = TweenService:Create(b, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
					Width0 = 0,
					Width1 = 0,
				})
				close.Completed:Once(function()
					b.Enabled = false
				end)
				close:Play()
			end
		end
	end)
end
```

- Run a raycast per frame only for the few active beams. That is cheap, but don't do it for dozens of projectiles; use the projectile system's own positions.
- Pulsing: write widths at a low frequency (every 2-3 frames), or use a scrolling texture for the "alive" feel instead of property churn.
- At the end point, use a looping small impact (sparks `Rate` 40, smoke `Rate` 10) while the beam is held, then a full explosion on release or kill.

## 3. Explosion stack

| Δ frames (60 fps) | Layer | Notes |
|---|---|---|
| 0 | flash (screen-filling only for ultimates) + PointLight 0 → 3 → 0 | `Shadows = false` |
| 0-2 | core Neon sphere 0 → 1 scale, held 2 frames, fades by 0.2 s | white or pale |
| 1 | spiky shell mesh 0.5 → 2 scale, spin, fades 0.3 s | element colour ([[Mesh VFX]]) |
| 2 | ground shockwave + air ring | ([[Shockwaves and Rings]]) |
| 3-6 | fire or energy flipbook burst (4x4 OneShot, 6-10 particles) | additive |
| 4-10 | smoke column: stylised smoke, non-additive, rising `Acceleration` +Y, life 0.8-1.5 | dark saturated |
| 3-30 | debris arcs + crater | ([[Ground Debris and Craters]]) |
| ultimate | impact frame + strong shake | ([[Impact Frames and Screen Effects]], [[Camera Shake]]) |

## Common mistakes

- Beam end passing through walls because only the server raycasted. Clients need the visual raycast too.
- Beam layers all the same width and colour, so there is no hot core and it looks like a pipe.
- Beam left enabled in the pool, causing a flash at the hidden position on the next use. Enable only after positioning.
- Opaque explosion domes covering the arena for 0.5 s or more.
- Explosion smoke additive and grey (a white-grey blob).
- Per-frame `Width` tweens on many beams (property churn).

## Checklist

- [ ] Charge, flare, body and impact all present; the body has a core, body and glow.
- [ ] End point raycast on the client for visuals; the server owns damage.
- [ ] Open in about 0.1 s, close in about 0.15 s.
- [ ] Explosion layers staggered; the dome transparent quickly.
- [ ] Pooled rigs; beams enabled only after positioning.

## Sources

- Roblox docs, Beams: https://create.roblox.com/docs/effects/beams
- Roblox docs, Beam class: https://create.roblox.com/docs/reference/engine/classes/Beam
- Levi_CG, How To Make An Anime Ability (Reversal Red: charge, swirl, explosion layers): https://www.youtube.com/watch?v=yX7y8zxBpVQ
- Paul1Rb, Insane 3D VFX (sphere shells): https://www.youtube.com/watch?v=N6cfIpfklD4
- LihFolk Vault V2: Projectile VFX - Muzzle, Travel and Impact; Beams and Trails

Related: [[Anime PvP VFX MOC]] · [[Shockwaves and Rings]] · [[Element Themes]] · [[VFX Forge MOC]]
