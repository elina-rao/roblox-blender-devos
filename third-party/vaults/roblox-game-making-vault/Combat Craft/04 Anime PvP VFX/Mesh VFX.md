---
tags: [vfx, mesh, blender, tween, neon, forcefield, roblox, anime]
source_confidence: medium (Blender workflow from tutorials; Roblox behaviour partly docs and partly community knowledge; some rendering claims unverified)
updated: 2026-11-05
---
# Mesh VFX

> [!tldr]
> - Mesh VFX are 3D shapes (rings, domes, spirals, swirls, spike bursts, crescents) on anchored, non-collidable parts, animated by **tweening Size or CFrame and Transparency**. They give anime effects their volume, which flat particles can't.
> - Set up: `Anchored = true`, `CanCollide`, `CanTouch` and `CanQuery = false`, `CastShadow = false`, `Material = Neon` (glow) or a textured mesh, and `DoubleSided = true` on MeshParts. Store them in a template folder and pool them.
> - Blender recipe: primitive → subdivide → vertex group → **Vertex Weight Edit** with a noise texture → **Mask** threshold → Smooth → **Simple Deform (Twist)**. Export FBX and bulk import.
> - Animation: **grow fast and ease out** (Quart/Exponential Out, 0.15-0.4 s) while transparency goes from about 0.2 to 1, plus a random yaw and a spin. Implode-then-explode reads as power.
> - There are no shaders, so dissolves come from **swapping pre-baked textures or meshes** (mesh flipbooks). Keep big transparent meshes off the camera line, because they are overdraw-heavy.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Core mesh kit for an anime PvP game

| Mesh | Use |
|---|---|
| Thin ring / torus (flat) | shockwaves, air rings around punches ([[Shockwaves and Rings]]) |
| Cone / funnel ring | directional blast, "sonic boom" along the punch axis |
| Crescent arc (thick middle, tapered tips) | slash bodies ([[Slash and Arc VFX]]) |
| Spiral / twisted cylinder | wind, tornado, charge vortex |
| Spiky sphere / star burst | heavy impacts, explosions |
| Half-dome / sphere shell | explosions, barriers, domain-style expansions |
| Swirl disc | ground vortex, aura base |
| Shard set | ice, glass, rock fragments |

## 2. Blender workflow (noise-carved meshes)

Following Paul1Rb's "Insane 3D VFX" and the EasyMesh plugin approach:
1. Start from a UV sphere, cylinder or ring, apply **Shade Smooth**, then in Edit Mode select all and **Subdivide** (if you skip this the mask is blocky).
2. **Object Data → Vertex Groups → +**, then Assign all vertices.
3. Add a **Vertex Weight Edit** modifier on that group, with falloff Linear and Inverted, and a mask texture (Wood, Clouds, Marble or Stucci noise). Tune Size and Turbulence.
4. Add a **Mask** modifier on the same group. Raising *Threshold* carves holes and leaves the spiky streaks.
5. Add **Smooth** (repeat 10-30) on the group, then **Simple Deform → Twist** on Z, so it looks right when spun in engine.
6. For a **mesh flipbook** (dissolve or growth sequence), step the mask threshold and export one mesh per step. The EasyMesh script does 20 iterations **[from frames]**.
7. Export **FBX → Selected Objects**. Paul1Rb used scale 0.05 for his scene (scale to your rig, not a fixed number). Import with **Asset Manager → Bulk Import** or the 3D Importer, and turn off "merge meshes" so layers stay separate (vault note).

Textured streak meshes (DazMuky): an open cone with a Twist and Subdivision Surface modifier (keep subdivision low or the import fails). Bake an animated Voronoi → Color Ramp emission into 10-25 image frames, then cycle the textures in engine.

## 3. Roblox setup

| Property | Value | Why |
|---|---|---|
| `Anchored` | true | no physics |
| `CanCollide`, `CanTouch`, `CanQuery` | false | must not block players, fire Touched, or catch hitbox raycasts |
| `CastShadow` | false | shadows on VFX are expensive and look wrong **[Docs: shadows are expensive]** |
| `Material` | `Neon` for glow; `SmoothPlastic` for dark contrast shells; `ForceField` for animated, sparkly shells | |
| `DoubleSided` (MeshPart) | true | so the inside of rings and domes renders. Or export a flipped-normal copy (DazMuky) |
| `Transparency` | start 0.1-0.4 | Neon at high transparency still glows; end at 1 (Twist's wind meshes ended at 0.97) |
| `Color` | element colour | Neon brightness comes from colour and transparency |

**Texture tinting:** a `SpecialMesh` has a writable `MeshId` and `TextureId`, and `VertexColor` tints the texture. The vault's slash module uses this **[Measured]**. A `MeshPart`'s `MeshId` is not writable at runtime (write security `NotAccessibleSecurity`; use `AssetService:CreateMeshPartAsync` or `ApplyMesh`), so mesh flipbooks with MeshParts swap pre-made parts and do not edit the MeshId **[Docs, 2026-11-05]**. `MeshPart.Color` does **not** tint a `TextureID` or show through its transparent pixels (docs silent; DevForum, staff call it a missing feature); to tint a textured MeshPart use a `SurfaceAppearance` (`Color` tints the ColorMap; `AlphaMode` Overlay or TintMask), a white texture with a SpecialMesh `VertexColor`, or a separately coloured under-layer.

**ForceField material** (docs rule, checked 2026-11-05: use it on a MeshPart whose UVs cover much of the 0-1 space, with a `TextureID` that has a wide dark-to-light value range, because the material displays that range; Roblox documents nothing about how `Transparency` interacts with it, and community reports describe transparency quirks, such as parts sharing the texture picking up ForceField looks and the negative-transparency shadow trick failing on some machines **[Unverified]**). In practice, on a MeshPart with a `TextureID`, the texture renders as an animated, scrolling, additive-looking pattern, which makes it a popular cheap "energy" shell. Paul1Rb notes that a ForceField shell must sit *outside* other transparent layers to render, and that Neon behind it can vanish.

## 4. Animating meshes (Luau)

```lua
--!strict
local TweenService = game:GetService("TweenService")

export type MeshBurstConfig = {
	startScale: number, -- multiplier on the template size
	endScale: number,
	duration: number,
	startTransparency: number,
	spinDegrees: number, -- yaw added over the duration
}

-- Plays one mesh burst on a pooled part, then calls release(part).
local function playMeshBurst(part: BasePart, cf: CFrame, cfg: MeshBurstConfig, release: (BasePart) -> ())
	local baseSize = part:GetAttribute("BaseSize")
	local size: Vector3 = if typeof(baseSize) == "Vector3" then baseSize else part.Size
	local yaw = math.rad(math.random(0, 359))
	part.CFrame = cf * CFrame.Angles(0, yaw, 0)
	part.Size = size * cfg.startScale
	part.Transparency = cfg.startTransparency

	local info = TweenInfo.new(cfg.duration, Enum.EasingStyle.Quart, Enum.EasingDirection.Out)
	local grow = TweenService:Create(part, info, {
		Size = size * cfg.endScale,
		CFrame = cf * CFrame.Angles(0, yaw + math.rad(cfg.spinDegrees), 0),
	})
	-- Transparency eases in, so the shape reads before it fades.
	local fade = TweenService:Create(part, TweenInfo.new(cfg.duration, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
		Transparency = 1,
	})
	grow:Play()
	fade:Play()
	fade.Completed:Once(function()
		grow:Cancel()
		release(part)
	end)
end
```

- MeshPart `Size` scales the mesh. For a SpecialMesh, tween `SpecialMesh.Scale` instead.
- **Implode:** start at a large scale and tween to 0.1 with Quad In over 0.2-0.4 s during anticipation, then fire the explosion on the Hit marker.
- **Many concurrent meshes?** One shared Heartbeat stepper that sets every property from `t` is cheaper and easier to pause for hit-stop than dozens of tweens **[Measured, vault "one clock" pattern]**.
- **Mesh flipbook:** keep N pre-imported frame parts (or SpecialMesh ids) and show frame `i = math.floor(t / duration * N)`, hiding the others. Run it on the client, because server-driven per-part loops flicker under load (DazMuky).

## Common mistakes

- Meshes left collidable or queryable, so they block players or eat hitbox raycasts.
- Merge Meshes on at import, so all layers arrive as one mesh and cannot animate separately (vault).
- Creating a new mesh part per hit instead of pooling, which causes GC hitches in long fights.
- A linear grow with no spin, which reads as a balloon.
- Big Neon domes at low transparency that fill the screen and blind the opponent.
- High subdivision meshes, which make big files and failed imports. VFX meshes should be a few hundred to a couple of thousand triangles **[Rule of thumb]**.
- Intersecting transparent meshes that flicker in sort order.

## Checklist

- [ ] Anchored; CanCollide, CanTouch and CanQuery off; CastShadow off; DoubleSided where needed.
- [ ] Low-poly, with layers imported separately.
- [ ] Ease-out growth, a random yaw and spin, and a hold-then-fade transparency curve.
- [ ] Pooled; returned to the pool on completion.
- [ ] Large meshes reach high transparency within about 0.15 s.
- [ ] Driven on the client.

## Sources

- Paul1Rb, Insane 3D VFX (Blender modifiers, Neon/Glass/ForceField layers): https://www.youtube.com/watch?v=N6cfIpfklD4
- DazMuky, Roblox 3D Mesh VFX Guide - Tornado: https://www.youtube.com/watch?v=Ro7cra2v6Yw
- Saint, Easy Mesh Flipbook VFX Tutorial: https://www.youtube.com/watch?v=CqHzLBgeXok
- DevForum, What are mesh flipbooks: https://devforum.roblox.com/t/what-are-mesh-flipbooks/2656999
- DevForum, Open-Source Mesh Flipbook Pack: https://devforum.roblox.com/t/open-source-mesh-flipbook-pack/3635032
- Roblox docs, Improve performance (shadows, mesh draw-call batching): https://create.roblox.com/docs/performance-optimization/improve
- LihFolk Vault V2: Mesh VFX Packs Built in Blender, Slash VFX Recipes - Crescent and Ring
- creator-docs MeshPart.yaml (MeshId write security NotAccessibleSecurity; "cannot be changed directly by scripts"), TriangleMeshPart.yaml (CollisionFidelity "cannot be read or manipulated by scripts during runtime"), checked 2026-11-05: https://github.com/Roblox/creator-docs/tree/main/content/en-us/reference/engine/classes
- creator-docs Material enum, ForceField: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/enums/Material.yaml
- DevForum, "MeshPart TextureID doesn't support transparent textures?" (alpha only respected above Transparency ~0.01; Color not shown under transparent pixels): https://devforum.roblox.com/t/meshpart-textureid-doesnt-support-transparent-textures/1331768
- DevForum, "A problem with transparency when using the new material Force Field": https://devforum.roblox.com/t/a-problem-with-transparency-when-using-the-new-material-force-field/280011
- Fact-check 2026-11-05: [[API Facts Checked]]

Deep dive: [[Blender Mesh VFX - Setup and Export to Roblox]] · [[Mesh Recipes - Crescent Slash Swirl Ring Dome Spike]] · [[UV Layout for Fading and Scrolling VFX]] · [[Animating Mesh VFX in Roblox]] · [[Mesh VFX Sorting and Transparency Issues]] · [[Mesh VFX Library Checklist]]

Related: [[Anime PvP VFX MOC]] · [[Shockwaves and Rings]] · [[Textures and Flipbooks]] · [[VFX Performance Budgets]] · [[VFX Forge MOC]]
