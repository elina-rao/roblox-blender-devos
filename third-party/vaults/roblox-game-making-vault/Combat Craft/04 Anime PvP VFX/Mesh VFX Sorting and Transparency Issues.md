---
tags: [vfx, mesh, transparency, sorting, rendering, meshpart, surfaceappearance, roblox]
source_confidence: medium (sorting model from Roblox staff and DevForum explanations; fixes are community practice; a few behaviours marked unverified)
updated: 2026-11-05
---
# Mesh VFX Sorting and Transparency Issues

> [!tldr]
> - Roblox sorts transparent things **per object, by distance from the camera**, not per pixel. Two transparent meshes that overlap or nest (a ring inside a dome, a slash layer inside its glow) swap order as the camera moves, which shows up as flicker or a layer that "pops" in front.
> - The fix is mostly layout: **fewer overlapping transparent layers, layers offset in depth, separate objects instead of one mesh with self-overlapping parts**, and the outermost shell kept largest and farthest out.
> - A MeshPart texture's alpha behaves differently depending on setup. For `SurfaceAppearance` with `AlphaMode = Transparency` the docs confirm it: at part `Transparency` 0 opaque pixels render fully opaque with better depth and occlusion; at **0.02 or higher** it switches to a blending method for soft gradients, with imperfect occlusion **[Docs, 2026-11-05]**. For a plain `TextureID` community reports say the same nudge (about 0.01-0.02) is needed and `Color` does not show under transparent pixels **[DevForum]**. Test on your own mesh.
> - Neon, ForceField and textured layers interact: a ForceField shell must sit outside other transparent layers, and Neon behind it can vanish (Paul1Rb, see [[Mesh VFX]]).
> - Self-overlap inside one mesh (a swirl whose ribbons cross, a crescent with afterimages baked in) cannot be sorted at all. Split crossing parts into separate MeshParts.

Labels: **[Docs]** · **[Measured]** (LihFolk reference project) · **[Rule of thumb]** · **[Unverified]**.

## 1. How the sort works (and why it breaks)

| Fact | Consequence for VFX |
|---|---|
| Transparent objects are sorted by view-space depth of the **whole object**, then drawn back to front (Roblox staff reply quoted on the DevForum) | A big dome whose centre is closer to the camera than a small ring's centre draws *over* the ring, even where the ring is in front |
| Within one mesh, triangles are not re-sorted per frame **[Rule of thumb]** | A swirl whose ribbons cross, or a sphere with `DoubleSided` on, shows its back faces over its front faces from some angles |
| Decals on a transparent MeshPart sort against the part (DevForum) | Decal-based fades on curved meshes flicker; bake the image into the texture instead |
| Overlapping transparent pixels are all drawn (overdraw) **[Docs: Improve performance]** | Sorting fixes that add more layers also add cost; see [[VFX Performance Budgets]] |

Because sort keys are object centres, the classic broken cases are **nested shells** (dome around a ring around a core), **coplanar stacks** (three slash layers at the same position) and **long ribbons** (a sword-trail mesh whose centre sits far from the part of it you are looking at).

## 2. Fix table

| Symptom | Likely cause | Fix |
|---|---|---|
| Slash glow pops in front of the core as the camera orbits | Core and glow share a centre | Offset the glow 0.05-0.2 studs behind the core along the slash normal, or scale it so its centre sits behind; or merge glow into the core texture |
| Inner ring vanishes inside an explosion dome | Dome centre closer to the camera | Fade the dome to high transparency within about 0.1 s ([[Shockwaves and Rings]]); make the ring brighter so it reads through; or skip the ring when the dome is up |
| Swirl / tornado shows its back ribbons over the front | One mesh with crossing ribbons, `DoubleSided` on | Split front and back halves (or each ribbon) into separate MeshParts; or turn `DoubleSided` off and export a second inward-facing shell as its own part |
| Soft texture edges render as hard cut-outs | Alpha handled as opaque/cut-out at Transparency 0 (documented for SurfaceAppearance; reported for TextureID) | Try part `Transparency` 0.01-0.02, or `SurfaceAppearance` with `AlphaMode = Transparency` |
| Textured layer flickers against a Decal on the same part | Decal and mesh sorting separately | Remove the decal; bake into `TextureID` |
| Neon layer disappears behind a ForceField shell | Material interaction (community) **[Unverified]** | Put the ForceField outermost, or replace it with a textured shell |
| Ground crack mesh z-fights the floor | Coplanar with the floor | Lift 0.02-0.05 studs along the surface normal (vault fix for coplanar faces) |
| Whole effect flickers only on phones | Mobile sorting optimisations (DevForum reply) | Reduce overlapping layers on the low tier; test on a phone, not only in Studio |

## 3. Layout rules that avoid most problems

1. **One transparent layer per depth slot.** Give each layer of a stack its own small depth offset (0.05-0.2 studs) rather than stacking at one position. Particles have `ZOffset`; meshes need real offsets.
2. **Outer = bigger = fades first.** Shells that wrap other layers should be the biggest and reach high transparency first, so a wrong sort lasts a frame or two.
3. **Split self-overlapping geometry in Blender**, not in Studio. Swirl ribbons, X-cross slashes and afterimage copies should be separate objects at export (see [[Blender Mesh VFX - Setup and Export to Roblox]]), with Merge Meshes off at import.
4. **Prefer additive-looking materials for overlaps.** Neon layers that overlap look acceptable in either order; a dark smear over a bright core does not. Keep dark contrast layers separated from bright ones in depth.
5. **Keep ribbons short.** A sword-trail mesh that covers 270° sorts by a centre that is nowhere near the blade. Use a `Trail` or `Beam` for long ribbons ([[Weapon Trails and Impact VFX by Class]]) and meshes for short arcs.
6. **Test from the camera players use**: over-the-shoulder, first person if your game allows it, and zoomed out. Orbit slowly in Play mode.

## 4. Texture alpha options compared

| Setup | Alpha behaviour | Runtime texture change | Notes |
|---|---|---|---|
| `MeshPart.TextureID` | Blends when part Transparency > 0; reports say it clips at 0 **[Unverified]** | Yes (`TextureID` is writable at runtime, vault note on MeshParts) | Simplest; works for flipbook swaps |
| `SurfaceAppearance` (`AlphaMode = Transparency`) | Opaque pixels solid at part Transparency 0; soft blend at ≥ 0.02 **[Docs]**. Other modes: `Overlay` (default, map over part Color by alpha), `TintMask` (alpha sets how much `Color` tints) | No: map properties are Plugin security **[Docs]** | Has `EmissiveStrength` / `EmissiveTint` for glow **[Docs, property list]**; one look per part, no flipbook |
| `SpecialMesh.TextureId` on a Part | Blended with part Transparency | Yes | `VertexColor` tints it (vault slash module) |
| `Decal` / `Texture` on a MeshPart | Projected from the bounding box, sorts separately | Yes | Only good on flat faces; see [[UV Layout for Fading and Scrolling VFX]] |

## Common mistakes

- Stacking three transparent slash layers at exactly the same CFrame and expecting a fixed order.
- One big swirl mesh with crossing ribbons and `DoubleSided` on, which flickers from half the camera angles.
- Fixing a sort bug in Studio's edit camera and never orbiting in Play mode on a phone.
- Adding a decal to fade a curved mesh, which both projects wrongly and sorts separately.
- Huge domes that stay mostly opaque, which hide every layer inside them regardless of sort.

## Checklist

- [ ] Each transparent layer has its own depth offset; no exact coplanar stacks.
- [ ] Self-overlapping geometry split into separate parts in Blender.
- [ ] Wrapping shells are the largest and fade first.
- [ ] Soft-alpha textures tested at Transparency 0 and 0.02, and with SurfaceAppearance if needed.
- [ ] Ground meshes lifted 0.02-0.05 studs off the floor.
- [ ] Orbit-tested in Play mode, including on a phone.

## Sources

- DevForum, MeshPart transparent textures (0.01 blend vs sort trade-off, no alpha cut-out): https://devforum.roblox.com/t/meshpart-transparent-textures-shouldnt-render-anything/29804
- DevForum, Transparency modes for textures to fix depth problems (per-object sort explanation): https://devforum.roblox.com/t/transparency-modes-for-textures-to-fix-depth-problems/103069
- DevForum, Texture clipping through itself (SurfaceAppearance AlphaMode fix, mobile sorting note): https://devforum.roblox.com/t/texture-clipping-through-itself-help/1136795
- DevForum, How would you use transparent mesh textures: https://devforum.roblox.com/t/how-would-you-use-transparent-mesh-textures/1135522
- Roblox docs, SurfaceAppearance (property list, Plugin-security maps): https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance
- Roblox docs, Improve performance (overdraw): https://create.roblox.com/docs/performance-optimization/improve
- LihFolk Vault V2: Mesh VFX Packs Built in Blender (transparency sorting nuance), Parts Unions and MeshParts, Tiling Trim Sheets and Decal Tricks (coplanar offset)
- creator-docs SurfaceAppearance.yaml and AlphaMode enum (Overlay default, Transparency, TintMask, Opaque hidden; Transparency mode switches to soft blending at MeshPart.Transparency ≥ 0.02): https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/SurfaceAppearance.yaml
- DevForum, "MeshPart TextureID doesn't support transparent textures?" (alpha only respected above Transparency ~0.01; Color not shown under transparent pixels): https://devforum.roblox.com/t/meshpart-textureid-doesnt-support-transparent-textures/1331768
- Fact-check 2026-11-05: [[API Facts Checked]]

Related: [[Anime PvP VFX MOC]] · [[Mesh VFX]] · [[Animating Mesh VFX in Roblox]] · [[Mesh VFX Library Checklist]]
