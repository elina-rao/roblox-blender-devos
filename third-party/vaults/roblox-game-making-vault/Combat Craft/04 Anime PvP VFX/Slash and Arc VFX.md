---
tags: [vfx, slash, arc, beam, crescent, sword, flipbook, roblox, anime]
source_confidence: medium-high (beam geometry from the Roblox docs; layer recipe measured in the vault; tutorial values cross-checked)
updated: 2026-11-05
---
# Slash and Arc VFX

> [!tldr]
> - A slash is a stack: **hot leading edge (white) + element body + dark smear + glow + directional sparks + faint ground mark**. Remove layers from the bottom for M1s and phones.
> - There are three ways to build the body: **flat flipbook cards** (cheapest and most common), a **Beam crescent** (exact arc, easy to taper and sweep), or a **mesh crescent** (volume, used for heavies).
> - Beam semicircle: two attachments at ±r on the arc's diameter, rotated so their X axes point along the arc, with `CurveSize0 = CurveSize1 = 4/3 · r` (for a 9.5-stud radius that is about 12.67). Use `Width0` = 0 at the tail and wide at the head, `FaceCamera = false` for a planar slash, and about 20-50 `Segments`.
> - Timing at 30 fps: sweep in 3-5 frames, hold 1-2, erode 10-15 **[Measured, vault]**. Sweep through about 175°, not 180°, so the tween doesn't flip direction.
> - Arcs stay **in front**, within about ±100° of the LookVector. Use full rings only for real spin moves.

Labels: **[Docs]** · **[Measured]** (LihFolk reference project) · **[Rule of thumb]** · **[Unverified]**.

Revised 2026-11-05: weapon-trail markers renamed `TrailOn` / `TrailOff` → **`TrailStart` / `TrailEnd`** (Value `Blade`, or `BladeL` for an off-hand blade), the one pair in [[Markers for Hitboxes and VFX]] (inconsistency 3 in [[Styl Weapon Recipe Book]]).

## 1. Layer recipe

| # | Layer | Build | Starting numbers |
|---|---|---|---|
| 1 | Body | 2-6 flat flipbook cards on one attachment (`VelocityPerpendicular`, Speed 0.001, 4x4 OneShot) | `Lifetime` 0.2-0.3, `Size` 5-12, `RotSpeed` -180 to -360 if the texture doesn't sweep itself, `EmitCount` 1 each (Twist VFX) |
| 2 | Hot edge | thin Beam or bright thin card | white → element along its length, `LightEmission` 1, `Brightness` 2-3, width shrinking to 0 over 0.35-0.45 s **[Measured]** |
| 3 | Dark smear | non-additive card or mesh copy over the inner half of the body, lagging 15-20° | colour about 10% of the element value, transparency about 0.12 **[Measured]** |
| 4 | Glow | additive soft card, larger | `Brightness` 1-1.2, transparency 0.45-0.7 **[Measured]** |
| 5 | Sparks and specks | `Emit` along the arc, aimed tangent plus 35-55% outward | 16 sparks, speed 34-58, drag 6, life 0.2-0.38 **[Measured]** |
| 6 | Ground | faint wind ring or disc under the swing | transparency 0.65-0.8, life about 0.45 s **[Measured]** |

Card variety matters (Twist VFX): a wide soft underlay, a bright thin core, a sharp edge and a few wisps, each with a different texture and rotation. Separate their `ZOffset` by 0.001 steps. "Spamming" several slash cards is cheap because each is a single emitted particle.

## 2. Beam crescent (geometry)

A Beam is a cubic Bézier: P1 sits `CurveSize0` studs along Attachment0's **+X**, and P2 sits `CurveSize1` studs along Attachment1's **−X** **[Docs]**. A circular arc of angle θ and radius r needs handles of length `k = 4/3 · tan(θ/4) · r`. For a semicircle that is `4/3 · r`.

```lua
--!strict
-- Builds a semicircular beam slash in the XZ plane of `pivot` (an Attachment).
-- The arc's diameter runs along pivot's local Z, and the arc bulges toward the local -X side.
local function buildCrescent(pivot: Attachment, radius: number, template: Beam): Beam
	local a0 = Instance.new("Attachment")
	local a1 = Instance.new("Attachment")
	-- The tangent at the start points toward -X (into the bulge) and at the end comes back toward +X.
	-- Beam handles go along a0's +X and a1's -X, so a0's +X must face the bulge (-X world in pivot space).
	a0.CFrame = CFrame.new(0, 0, -radius) * CFrame.Angles(0, math.pi, 0)
	a1.CFrame = CFrame.new(0, 0, radius)
	a0.Parent = pivot
	a1.Parent = pivot

	local beam = template:Clone()
	beam.Attachment0 = a0
	beam.Attachment1 = a1
	local handle = 4 / 3 * radius
	beam.CurveSize0 = handle
	beam.CurveSize1 = handle
	beam.FaceCamera = false
	beam.Segments = 40
	beam.Parent = pivot
	return beam
end
```

> [!warning] Verify the orientation in Studio
> Handle directions depend on the attachments' X axes. If the arc bulges the wrong way, flip both CurveSize signs or rotate the attachments 180° about Y. Turn on **View → Show Constraint Details** to see the attachment axes **[Docs]**.

### Sweep and fade
- Set the template's Width0 and Width1 as attributes. On fire, set the widths to attribute × 1.2, then tween both to 0 over the slash duration (linear or Quad In) (Twist VFX).
- Rotate the **one parent attachment** (all beams under a single pivot named `BeamSlash`) from about -90° to +85° yaw over 3-5 frames with Quart Out. Use 175° rather than 180° to avoid the shortest-path flip, then chain a short ¼ drift that ends before the width tween does (Twist VFX).
- Shape the ends with `Transparency` NumberSequence keypoints (1 → 0 → 0 → 1) instead of hard cuts.
- Thin extra beams branching off the main arc give the Demon-Slayer brush style.
- Known artifact: a non-FaceCamera beam can render through itself on one side, which is acceptable for fast slashes (Twist VFX).

## 3. Mesh crescent (heavy slashes)

- Use a crescent mesh with a thick middle and tapered tips, plus a strip texture (u along the arc, v across).
- The vault approach reveals the arc by yawing the mesh while swapping reveal and erode textures (5 baked erosion stages), because Roblox has no alpha-threshold shader **[Measured]**.
- The cheaper approach: tween a Neon crescent's size from 0.8 to 1.1 and its transparency from 0.2 to 1 over 0.25 s, with a spin of 20-30°.

## 4. Variations

| Variation | Change |
|---|---|
| **Thrust or stab** | a narrow cone streak card or mesh along LookVector, plus a ring at the tip ([[Shockwaves and Rings]]) |
| **Cleave (vertical)** | the arc plane is vertical, plus a ground crack line where it ends ([[Ground Debris and Craters]]) |
| **Multi-slash flurry** | 3-6 slash cards at random roll angles (±35°) over 0.2 s, each smaller than a single heavy; the finisher one is bigger and brighter |
| **Flying slash projectile** | the card or mesh on a moving part, plus a Trail; impact on hit |
| **Weapon trail** | a Trail on the blade between attachments at the guard and tip, enabled only between the `TrailStart` and `TrailEnd` markers ([[Dash and Movement Trails]]) |

## 5. Sword-swing smears (anime reference)

Anime smear frames last 1-2 drawings and keep part of the original silhouette, using elongation, afterimages, or zigzag "seismograph" lines (Dong Chang). On Roblox:
- **Elongation** is the slash card itself.
- **Afterimages:** 2-3 fainter copies lagging behind the arc.
- **Zigzag:** an erode texture with jagged edges on the outer rim.

## Common mistakes

- Full 360° rings on frontal slashes.
- A Trail left on through the wind-up, leaving a sheet under the blade (the vault fix is a marker window, or crescents instead).
- Speed 0 on `VelocityPerpendicular` cards, which makes them vanish. Use 0.001.
- Rotating beams by moving each attachment separately instead of one pivot.
- Sweeping exactly 180° with a tween, so it rotates the wrong way.
- Same-colour edge and body, so there is no white edge and the shape flattens.

## Checklist

- [ ] Edge, body and dark smear present; glow and sparks optional per tier.
- [ ] Arc frontal, sparks along the swing.
- [ ] Sweep 3-5 frames, hold 1-2, erode 10-15 (30 fps).
- [ ] All beams under one pivot attachment; widths from attributes.
- [ ] Trail window bound to markers; `Trail:Clear()` before enabling.
- [ ] Checked at gameplay camera distance on a phone.

## Sources

- Twist VFX, How to Make Slash VFX (cards, beams, RotSpeed, ZOffset steps, width attributes): https://www.youtube.com/watch?v=zlKdwujvP2A
- Roblox docs, Beams (cubic Bézier and CurveSize): https://create.roblox.com/docs/effects/beams
- DevForum, How to make animated slashes: https://devforum.roblox.com/t/how-to-make-animated-slashes-20/1880010
- Dong Chang, smears in Japanese animation: https://www.youtube.com/watch?v=5VgnF3QxTqM
- LihFolk Vault V2: Slash VFX Recipes - Crescent and Ring, Beams and Trails, VFX Timing with Animation

Related: [[Anime PvP VFX MOC]] · [[Anime Impact VFX Anatomy]] · [[Combat Animation Timing]] · [[VFX Forge MOC]]
