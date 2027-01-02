---
tags: [vfx, mesh, tween, luau, specialmesh, meshpart, flipbook, texture-scroll, roblox, anime]
source_confidence: medium (API behaviour from Roblox docs and the LihFolk vault; code reviewed but untested; scrolling workarounds are community practice)
updated: 2026-11-05
---
# Animating Mesh VFX in Roblox

> [!tldr]
> - Mesh VFX move through four channels: **scale** (MeshPart `Size` or `SpecialMesh.Scale`), **CFrame** (spin, drift, travel), **Transparency** (hold then fade) and **texture** (swap `TextureID` frames). Colour is a fifth for Neon layers.
> - **There is no UV offset on a MeshPart.** `TextureID` cannot scroll. Fake scrolling by **spinning a mesh around its own axis** (cylinders, swirls, rings with wrapped UVs), by **swapping pre-baked texture frames**, or by using a **Beam** (`TextureSpeed`) for ribbons. `Texture.OffsetStudsU/V` scrolls, but it projects from the bounding box, so it only works on flat faces.
> - **SpecialMesh vs MeshPart:** a Part + SpecialMesh can swap `MeshId` and `TextureId` at runtime, tint with `VertexColor`, and scale with `Scale` without touching the part's physics size. A MeshPart cannot change `MeshId` from scripts, but can change `TextureID`. Use SpecialMesh for pooled per-hit effects and mesh flipbooks.
> - Drive many layers from **one Heartbeat clock** using `TweenService:GetValue` for easing, instead of three tweens per layer. That is cheaper and makes hit-stop easy.
> - All code below is **strict Luau, reviewed but untested**. Run it in a test place before relying on it.

Labels: **[Docs]** · **[Measured]** (LihFolk reference project) · **[Rule of thumb]** · **[Unverified]**.

## 1. SpecialMesh vs MeshPart for animated VFX

| | Part + `SpecialMesh` (FileMesh) | `MeshPart` |
|---|---|---|
| Swap mesh at runtime | Yes, `MeshId` is writable (vault slash module) | No. `MeshId` write security is `NotAccessibleSecurity` ("cannot be changed directly by scripts"); use `ApplyMesh` from a prepared part, `AssetService:CreateMeshPartAsync`, or clone **[Docs, checked 2026-11-05]** |
| Swap texture at runtime | `TextureId` | `TextureID` **[Docs, via vault]** |
| Scale channel | `SpecialMesh.Scale` (multiplies the mesh's native size; the Part's `Size` does not resize a FileMesh) **[Rule of thumb, long-standing behaviour]** | `Size` (the mesh is stretched to fill Size; native size is `MeshSize`) |
| Tint | `VertexColor` (Vector3 multiplier on the texture, vault measured) | `Color` mostly shows through transparent texture areas, not as a multiply **[Unverified]**; vertex colours multiply with `Color` **[Measured, vault]** |
| Offset without moving the part | `SpecialMesh.Offset` | No |
| `DoubleSided` | No property; export a doubled or inward copy | Yes |
| Collision cost | Uses the Part's box | Mesh collision built on creation; set fidelity `Box` for VFX |
| VFX Forge | Pooled (150-part pool) | Cloned per emit, costlier ([[VFX Forge Mesh VFX]]) |

**Rule of thumb:** every-hit effects (M1 slashes, small rings) use Part + SpecialMesh. Hero meshes that need `DoubleSided`, `SurfaceAppearance` emission or precise lighting use MeshParts, pooled by cloning a template once.

## 2. Channel recipes

| Channel | Typical curve | Numbers to start from |
|---|---|---|
| Scale burst (ring, dome) | Quart/Expo Out | 0.3 → 1.6× over 0.18-0.35 s ([[Shockwaves and Rings]]) |
| Crescent sweep | yaw from `-span` to 0 while it scales 0.8 → 1.1 | 3-5 frames sweep, 1-2 hold, 10-15 erode at 30 fps ([[Slash and Arc VFX]]) |
| Swirl / tornado | constant spin around the mesh axis, slow rise | 360-900°/s spin; height scale 0.6 → 1.2 over the life |
| Spike burst | Y-scale 0 → 1 in 2-3 frames (Back Out), then hold and fade | spikes should be non-uniform: scale Y only |
| Implode | large → 0.1 with Quad In | 0.2-0.4 s before the impact marker |
| Transparency | hold, then fade with Quad In | start 0.1-0.3, hold for the first 30-40%, end at 1 |
| Neon colour | white → element colour | over the first 20-30% (hot core cools) |
| Texture frames | 4-8 pre-baked stages (reveal, erode) | front-loaded: `stage = floor(N * sqrt(t))` (vault slash recipe) |

## 3. Faking texture scroll

| Technique | Works on | How |
|---|---|---|
| **Spin the mesh** | cylinders, cones, swirls, tornadoes, rings with U wrapped around | Rotate around the mesh's own axis each frame. Because U wraps the circumference, rotation *is* a U scroll. Add a slow V drift by moving the part along its axis while scaling |
| **Texture frame swap** | anything | Bake N frames in Blender with the pattern offset by 1/N of a tile each, swap `TextureID`/`TextureId` on a timer. Preload with `ContentProvider:PreloadAsync` |
| **Mesh frame swap** | anything | Several meshes with UVs pre-shifted (SpecialMesh `MeshId` swap), or pooled MeshParts shown one at a time ([[Mesh VFX]] mesh flipbooks) |
| **Beam** `TextureSpeed` | ribbons, beams, streaks | True scrolling along the Beam. Best choice for sword-trail ribbons and long streams ([[Beam Attacks and Explosions]]) |
| **`Texture.OffsetStudsU/V`** | flat faces only (ground discs on a flat Part) | Decals and Textures project from the part's bounding box, not along UVs, so they smear on curved meshes (vault, Textures Decals and Texture Memory) |
| **ParticleEmitter flipbook** | camera-facing or flat cards | Built-in flipbooks ([[Textures and Flipbooks]]) when the shape does not need volume |

## 4. One-clock mesh player (strict Luau, untested)

```lua
--!strict
-- MeshVfxPlayer (client). Drives pooled mesh layers from one Heartbeat clock.
-- Untested: verify in a test place before shipping.
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local ContentProvider = game:GetService("ContentProvider")

export type LayerSpec = {
	duration: number,
	startScale: number,
	endScale: number,
	scaleStyle: Enum.EasingStyle,
	startTransparency: number,
	holdFraction: number, -- 0..1 of the life before the fade starts
	spinDegPerSec: number, -- around the part's local Y axis
	travel: Vector3, -- local offset reached at the end of the life
	frames: { string }?, -- optional texture ids, played once over the life
}

type Active = {
	part: BasePart,
	mesh: SpecialMesh?,
	baseScale: Vector3, -- SpecialMesh.Scale or BasePart.Size at template time
	origin: CFrame,
	spec: LayerSpec,
	elapsed: number,
	lastFrame: number,
	release: (BasePart) -> (),
}

local MeshVfxPlayer = {}

local active: { Active } = {}
local timeScale = 1 -- set to 0 during hit-stop

local function applyScale(a: Active, s: number)
	local mesh = a.mesh
	if mesh then
		mesh.Scale = a.baseScale * s
	else
		a.part.Size = a.baseScale * s
	end
end

local function setTexture(a: Active, id: string)
	local mesh = a.mesh
	local part = a.part
	if mesh then
		mesh.TextureId = id
	elseif part:IsA("MeshPart") then
		part.TextureID = id
	end
end

local function step(dt: number)
	local i = 1
	while i <= #active do
		local a = active[i]
		a.elapsed += dt * timeScale
		local spec = a.spec
		local t = math.clamp(a.elapsed / spec.duration, 0, 1)

		local eased = TweenService:GetValue(t, spec.scaleStyle, Enum.EasingDirection.Out)
		applyScale(a, spec.startScale + (spec.endScale - spec.startScale) * eased)

		local spin = math.rad(spec.spinDegPerSec) * a.elapsed
		a.part.CFrame = a.origin * CFrame.new(spec.travel * eased) * CFrame.Angles(0, spin, 0)

		local fadeT = if t <= spec.holdFraction then 0 else (t - spec.holdFraction) / (1 - spec.holdFraction)
		local fade = TweenService:GetValue(fadeT, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		a.part.Transparency = spec.startTransparency + (1 - spec.startTransparency) * fade

		local frames = spec.frames
		if frames and #frames > 0 then
			local f = math.min(#frames, math.floor(t * #frames) + 1)
			if f ~= a.lastFrame then
				a.lastFrame = f
				setTexture(a, frames[f])
			end
		end

		if t >= 1 then
			a.part.Transparency = 1
			a.release(a.part)
			-- swap-remove keeps the loop O(n)
			active[i] = active[#active]
			active[#active] = nil
		else
			i += 1
		end
	end
end

RunService.Heartbeat:Connect(step)

-- Call once at load for every texture list you will play.
function MeshVfxPlayer.preload(ids: { string })
	local ok, err = pcall(function()
		ContentProvider:PreloadAsync(ids)
	end)
	if not ok then
		warn("MeshVfxPlayer preload failed:", err)
	end
end

-- Template contract: part has a "BaseScale" Vector3 attribute (SpecialMesh.Scale or Size).
function MeshVfxPlayer.play(part: BasePart, origin: CFrame, spec: LayerSpec, release: (BasePart) -> ())
	assert(spec.duration > 0, "duration must be positive")
	assert(spec.holdFraction >= 0 and spec.holdFraction < 1, "holdFraction must be in [0, 1)")
	local mesh = part:FindFirstChildOfClass("SpecialMesh")
	local attr = part:GetAttribute("BaseScale")
	local fallback: Vector3 = if mesh then mesh.Scale else part.Size
	local baseScale: Vector3 = if typeof(attr) == "Vector3" then attr else fallback
	local a: Active = {
		part = part,
		mesh = mesh,
		baseScale = baseScale,
		origin = origin,
		spec = spec,
		elapsed = 0,
		lastFrame = 0,
		release = release,
	}
	applyScale(a, spec.startScale)
	part.CFrame = origin
	part.Transparency = spec.startTransparency
	table.insert(active, a)
end

function MeshVfxPlayer.setTimeScale(s: number)
	timeScale = math.max(0, s)
end

return MeshVfxPlayer
```

Notes on the code:
- `TweenService:GetValue(alpha, style, direction)` returns the eased value without creating a tween **[Docs]**, so one loop can ease hundreds of layers.
- `setTimeScale(0)` freezes every mesh during hit-stop ([[Hit-Stop and Impact Frames]]); restore to 1 after.
- A swirl that should "scroll" just gets a high `spinDegPerSec`. A crescent that should sweep uses `travel = Vector3.zero` and an origin pre-rotated by `-span`, with the yaw driven by a spin tuned to reach 0 at the end of the sweep.
- Keep the release callback cheap: reset `Transparency = 1`, park the part far away or set `Parent` to a pool folder.

## 5. Tween-only version (few layers)

For two or three layers, `TweenService:Create` on `Size` (or `SpecialMesh.Scale`), `CFrame` and `Transparency` is fine; see the burst function in [[Mesh VFX]]. Use one tween for scale and CFrame with an Out style and a separate tween for Transparency with an In style, so the shape reads before it fades.

## 6. Texture scroll on a flat ground disc (strict Luau, untested)

```lua
--!strict
-- Scrolls a Texture on the top face of a flat ground part, then fades it.
-- Only valid on flat faces: Texture projects from the part's bounding box.
local RunService = game:GetService("RunService")

local function playGroundScroll(texture: Texture, speedStudsPerSec: number, life: number)
	local elapsed = 0
	local conn: RBXScriptConnection
	conn = RunService.Heartbeat:Connect(function(dt: number)
		elapsed += dt
		texture.OffsetStudsV = (texture.OffsetStudsV + speedStudsPerSec * dt) % texture.StudsPerTileV
		texture.Transparency = math.clamp(elapsed / life, 0, 1)
		if elapsed >= life then
			conn:Disconnect()
		end
	end)
end
```

## Common mistakes

- Trying to scroll a MeshPart's `TextureID` with a `Texture` child. It projects from the bounding box and smears.
- Tweening a SpecialMesh part's `Size` and wondering why the mesh does not change. Tween `SpecialMesh.Scale`.
- Expecting `MeshPart.MeshId` to be writable for a mesh flipbook. Use SpecialMesh or pre-made parts.
- Creating textures frames without preloading, so the first play shows blank frames.
- Three tweens per layer on ten layers per swing in a 20-player fight. Use one clock.
- Spinning a swirl whose UV seam faces the camera, so a seam line sweeps across it. Hide the seam with tiled textures ([[UV Layout for Fading and Scrolling VFX]]).
- Running mesh animation on the server. Client only ([[Client-side VFX Replication Pattern]]).

## Checklist

- [ ] Channel plan written per layer: scale, CFrame, transparency, texture, colour.
- [ ] SpecialMesh for per-hit pooled effects; MeshPart only where needed.
- [ ] Texture frames preloaded; scroll faked by spin, frames or Beams.
- [ ] One clock for busy effects; time scale hooked to hit-stop.
- [ ] Release resets Transparency and returns parts to the pool.
- [ ] Code tested in a test place (the snippets here are untested).

## Sources

- Roblox docs, TweenService (`GetValue`): https://create.roblox.com/docs/reference/engine/classes/TweenService
- Roblox docs, SpecialMesh (Scale, Offset, VertexColor sample): https://create.roblox.com/docs/reference/engine/classes/SpecialMesh
- Roblox docs, MeshPart: https://create.roblox.com/docs/reference/engine/classes/MeshPart
- Roblox docs, Texture (OffsetStudsU/V): https://create.roblox.com/docs/reference/engine/classes/Texture
- realtimevfx.com, spiralling stream thread (cylinder UVs, scroll the V offset): https://realtimevfx.com/t/is-there-a-better-technique-for-spiraling-stream-than-this/565
- DevForum, animating a slash mesh by swapping per-frame meshes: https://devforum.roblox.com/t/how-do-you-animate-a-sword-slash-effect-with-the-sword-animation-in-blender-then-use-it-in-roblox/1386030
- LihFolk Vault V2: Parts Unions and MeshParts, Textures Decals and Texture Memory, Slash VFX Recipes - Crescent and Ring, Mesh VFX Packs Built in Blender
- creator-docs MeshPart.yaml (MeshId write security NotAccessibleSecurity; "cannot be changed directly by scripts"), TriangleMeshPart.yaml (CollisionFidelity "cannot be read or manipulated by scripts during runtime"), checked 2026-11-05: https://github.com/Roblox/creator-docs/tree/main/content/en-us/reference/engine/classes
- Fact-check 2026-11-05: [[API Facts Checked]]

Related: [[Anime PvP VFX MOC]] · [[Mesh VFX]] · [[Mesh VFX Sorting and Transparency Issues]] · [[Mesh Recipes - Crescent Slash Swirl Ring Dome Spike]] · [[VFX Forge Mesh VFX]]
