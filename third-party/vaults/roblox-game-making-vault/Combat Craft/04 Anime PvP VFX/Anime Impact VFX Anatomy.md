---
tags: [vfx, impact, hit-effect, anime, particles, roblox, pvp]
source_confidence: medium (layer structure cross-checked across the vault, tutorials and teardowns; numbers are starting points)
updated: 2026-11-04
---
# Anime Impact VFX Anatomy

> [!tldr]
> - An anime punch impact is **5 to 7 short layers, staggered by frames**: a hot flash, a star or spike burst, a shockwave ring, directional streaks and sparks, a dust or smoke puff, an optional dark contrast layer, and an optional ground mark.
> - The flash lasts **1 to 3 frames** (Lifetime about 0.05 s), the body 0.15 to 0.35 s and the secondaries up to about 0.8 s. "If you can make out the shape of the flash, it lasts too long" (Twist VFX).
> - It needs three values in every frame: a **white-hot core, the element body and a dark contrast**.
> - Fire everything from the animation's Hit marker with `:Emit(n)` on pre-built emitters. Never toggle `Enabled` for a burst.
> - Scale the layer count by hit tier: an M1 gets the flash, sparks and a pinch of dust, and a heavy adds the ring, streaks, smoke, a ground mark and hit-stop.

Labels: **[Docs]** · **[Measured]** (LihFolk reference project) · **[Rule of thumb]** · **[Unverified]**.

## 1. The layer stack (heavy punch)

The order is by time. Δt is the delay after the Hit marker, at 60 fps.

| # | Layer | Instance | Key settings (starting point, **[Rule of thumb]** unless noted) | Δt |
|---|---|---|---|---|
| 1 | **Hot flash** | ParticleEmitter on the contact attachment | flash or star texture, `Lifetime` 0.05-0.08, `Size` 0 → 6 → 8 (pops), `Transparency` 0 → 1 at the end, `LightEmission` 1, `Brightness` 5-20, `ZOffset` +2 to +4, `Emit(1)` | 0 |
| 2 | **Spike or star burst** | ParticleEmitter | spiky radial texture, random `Rotation` 0-360, `Lifetime` 0.12-0.2, size 4 → 9 with ease-out, `Squash` 0 → 0.3 for an anamorphic stretch, `LightEmission` 1, `Emit(1-2)` | 0-1 frame |
| 3 | **Shockwave ring** | flat card (`VelocityPerpendicular`, Speed 0.001) *or* a Neon ring mesh | size 2 → 14 with ease-out over 0.2-0.3 s, transparency 0.2 → 1, aligned to the hit normal or the punch axis ([[Shockwaves and Rings]]) | 1-2 frames |
| 4 | **Streaks** | ParticleEmitter, `Orientation = VelocityParallel` | thin streak texture, `Speed` 40-80, `Drag` 6-10, `SpreadAngle` 15-35 along the punch direction, `Lifetime` 0.15-0.3, size 1.5 → 0, `Emit(6-12)` | 1 frame |
| 5 | **Sparks or specks** | ParticleEmitter | `Speed` 30-60, `Drag` 5, `Acceleration` (0, -30, 0), `Lifetime` 0.25-0.5, `Emit(8-16)`. The vault's sparks used speed 34-58, drag 6, life 0.2-0.38 **[Measured]** | 1-2 frames |
| 6 | **Dust or smoke puff** | ParticleEmitter, `LightEmission` 0-0.2, `LightInfluence` 0.3-1 | soft or stylised smoke flipbook, `Lifetime` 0.4-0.8, size 3 → 7, transparency 0.4 → 1, slow `RotSpeed`, `Emit(3-5)` | 2-3 frames |
| 7 | **Dark contrast** | non-additive ring or puff (`LightEmission` 0) | deep saturated element-dark (not grey), transparency 0.3 → 1, slightly larger than the bright ring, `ZOffset` -0.5 | 1-2 frames |
| 8 | **Ground mark** (heavy only) | ground ring card, decal or crater ([[Ground Debris and Craters]]) | raycast down from the victim, transparency 0.6 → 1 over 0.5 s | 2 frames |
| + | **Victim flash** | persistent Highlight, FillColor white, `FillTransparency` 0 → 1 over 0.1-0.15 s | ([[Impact Frames and Screen Effects]]) | 0 |
| + | **Light spill** | PointLight, `Shadows = false`, `Range` 8-14, `Brightness` 2 → 0 over 0.15 s | optional; at most 2 per kit **[Measured]** | 0 |

### M1 versions

- **M1 1-3:** layers 1, 5 and a small 6. Total `Emit` under about 30 particles.
- **M1 finisher (knockback):** add 3 and 4 and a 1-frame victim flash, with hit-stop of a few frames ([[Hit-Stop and Impact Frames]]).
- **Block:** a smaller, harder, desaturated spark (white or grey-blue) with no ring. **Parry:** a sharp bright glint, a short ring and a distinct sound. Never reuse the hit effect for blocks, because players must read the difference instantly.

## 2. Timing curve

```
frame:  0   1   2   3   4   6   10   20   40
flash   ███ ▓
star    ░██ ▓▓  ░
ring        ░▓▓ ▓▓▓ ▓▓  ░░
streaks     ███ ▓▓  ░
sparks      ░██ ▓▓▓ ▓▓  ▓   ░
smoke           ░░▓ ▓▓▓ ▓▓▓  ▓▓   ░
```

- **Pop in, ease out.** Sizes jump to near full on frame 0 or 1, then decelerate. A linear grow reads as "inflating".
- **Hold the peak briefly, then break.** The transparency curve holds near 0 for the first 30 to 50% of life, then fades. Dragging only the end point starts the fade immediately and the layer never reads (Twist VFX).
- **Later layers are shorter and fainter**, so the screen is clear before the next hit in a combo. TSB and JJS M1 chains run about 0.25 to 0.4 s per hit **[Unverified, observed from gameplay footage]**.

## 3. Building it in Studio

1. Make a template Model `Impact_Heavy` with an anchored, non-collidable, invisible root Part and attachments `Core` and `Ground`.
2. Put the emitters under `Core`. Set `Enabled = false` and `Rate = 0`, and give each one the attributes `EmitCount` (number) and `EmitDelay` (seconds) ([[Building an Effect Library]]).
3. Orient `Core` so its look vector is the punch direction. Streaks use `EmissionDirection = Front` or Back to match.
4. Preview with a VFX plugin (VFX Forge, VFX Studio, or Sine VFX), or with your own emit command-bar snippet.
5. Check it at gameplay distance, in greyscale, against both a bright map and a dark map.

## 4. Minimal emit helper

```lua
--!strict
-- Fires every emitter under root using its EmitCount and EmitDelay attributes.
local function emitAll(root: Instance)
	for _, d in root:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			local count = d:GetAttribute("EmitCount")
			local delay = d:GetAttribute("EmitDelay")
			local n = if type(count) == "number" then count else 1
			if type(delay) == "number" and delay > 0 then
				task.delay(delay, function()
					if d.Parent then
						d:Emit(n)
					end
				end)
			else
				d:Emit(n)
			end
		end
	end
end
```

The full pooled version, with cleanup, distance and quality scaling, is in [[Building an Effect Library]].

## Common mistakes

- The flash lingers (life 0.2 s or more) and turns into a glowing blob over the victim.
- Every layer peaks on frame 0, so nothing reads. Stagger them by 1 to 3 frames.
- All layers additive, with no dark or non-additive layer, so the effect washes to white on bright maps.
- Hit, block and parry share one effect.
- Emitters built with `Instance.new` but `LightInfluence` never set, so they look different from the Studio-tuned original (the default is 0 from `Instance.new` and 1 from Studio) **[Docs]**.
- Destroying the template right after `Emit`. Live particles vanish with the emitter, so wait out the longest lifetime first.

## Checklist

- [ ] Flash 1-3 frames, body under 0.35 s, everything gone by about 0.8 s (heavy) or 0.5 s (M1).
- [ ] White core, element body and dark contrast are all present.
- [ ] Layers staggered by frames, with sizes popping in and easing out.
- [ ] Separate hit, block and parry variants.
- [ ] `EmitCount` and `EmitDelay` attributes on every emitter; `LightInfluence` set explicitly.
- [ ] Synced to the Hit marker together with hit-stop, shake and sound.

## Sources

- Twist VFX, How to Make Slash VFX (impact star, transparency holds): https://www.youtube.com/watch?v=zlKdwujvP2A
- TrendyV2, ROBLOX VFX Guide #1 - Particles: https://www.youtube.com/watch?v=xzZeP65SSlA
- Levi_CG, How To Make An Anime Ability (emitter hierarchy, EmitCount/EmitDelay preview): https://www.youtube.com/watch?v=yX7y8zxBpVQ
- DevForum, Hit Effect Handler (mesh plus particles): https://devforum.roblox.com/t/hit-effect-handler-how-to-make-a-good-hit-effect-in-5-minutes-mesh-particles/1511337
- Roblox docs, ParticleEmitter: https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter
- LihFolk Vault V2: VFX Design Playbook (six phases), Slash VFX Recipes - Crescent and Ring (spark numbers)

Related: [[Anime PvP VFX MOC]] · [[VFX Timing and Layering]] · [[Hit-Stop and Impact Frames]] · [[Camera Shake]] · [[Combat Animation Timing]] · [[VFX Forge MOC]]
