---
tags: [vfx, mesh, uv, blender, texture, fade, scroll, flipbook, roblox]
source_confidence: medium (UV principles from realtime VFX tutorials; Roblox limits from docs and the LihFolk vault; tiling outside 0-1 unverified)
updated: 2026-11-05
---
# UV Layout for Fading and Scrolling VFX

> [!tldr]
> - Roblox has no shaders, so **the fade lives in the texture and the UVs decide where it lands**. Pick one axis per mesh: **U = the direction of travel or fade** (along a crescent arc, around a ring or cylinder), **V = across** (width of the slash, inner→outer of a ring, base→tip of a spike).
> - **Crescent:** U from tail (0) to head (1), alpha ramping up toward the head with a short falloff at the very tip; hot edge along the outer V. **Ring:** U around (texture must tile horizontally), V radial with a feathered inner and outer edge. **Cylinder / swirl:** U wraps the circumference once, so spinning the mesh scrolls the texture.
> - Lay out UVs on the **straight or primitive shape before bending or twisting**. Straighten curved islands into rectangles (seams + Minimum Stretch unwrap + Align Vertically/Horizontally) so a gradient texture maps cleanly.
> - Roblox reads **one UV set**, inside 0-1 **[Docs, via vault]**. To tile a pattern N times, bake N repeats into the texture rather than relying on UVs outside 0-1 **[Rule of thumb]**.
> - Always import once with a **gradient + arrow test texture** before painting the real one. A reversed U (fade toward the head) is the most common mesh VFX bug (vault).

Labels: **[Docs]** · **[Measured]** (LihFolk reference project) · **[Rule of thumb]** · **[Unverified]**.

## 1. Why UVs matter more in Roblox

In Unity or Unreal, a slash shader can draw a radial mask, scroll noise and dissolve with a parameter (Gabriel Aguiar's slash: polar-coordinate mask × animated Voronoi, dissolved with a power curve). In Roblox a MeshPart gets **one static `TextureID`**, a part `Transparency`, a `Color` and nothing else. So:
- Masks become **alpha painted into the texture**, positioned by UVs.
- Scrolling becomes **mesh rotation** (only if U wraps around the rotation axis) or **texture frame swaps** ([[Animating Mesh VFX in Roblox]]).
- Dissolves become **pre-baked erosion stages** swapped over the life ([[Slash and Arc VFX]]).

## 2. Layout per mesh family

| Mesh | U (0 → 1) | V (0 → 1) | Texture design | Seam |
|---|---|---|---|---|
| Crescent slash | tail → head along the arc | inner edge → outer edge | alpha low at tail, peak near u 0.75-0.9, quick falloff at the tip; white hot line near v 0.85-1; streaks along U; noisy dissolve at the tail (vault) | none (open strip) |
| Sword-smear ribbon | tail → blade | across | same as crescent, thinner, more streaks | none |
| Flat ring | around the circle | inner → outer | bright lip at the outer (leading) edge, noisy smear inward, both edges feathered; must **tile horizontally** (vault) | one radial seam, keep it where the camera rarely looks |
| Funnel ring | around | narrow end → wide end | as the ring, brightest at the leading rim | one seam |
| Cylinder / tornado / swirl | around the circumference (wrapping once) | bottom → top | vertical or diagonal streaks that tile in U; fade to transparent at both V ends so the top and bottom have no hard cut | one vertical seam |
| Dome / sphere | around | bottom (equator) → top (pole) | bands and noise; keep detail off the pole, which pinches | one seam plus the pole |
| Spike | around (or a single planar island) | base → tip | bright tip, darker base, fade at the base where it meets the ground | per spike |
| Ground crack card | planar projection (top view) | planar | cracks with glowing cores, alpha outside | none |

## 3. Straightening a curved island (Blender)

From the stylised tornado tutorial's shockwave ring, works for any annulus, funnel or crescent made the "wrong" way:
1. Mark seams on the inner loop, outer loop and one crossing edge (Ctrl+E → Mark Seam).
2. UV → Unwrap → method **Minimum Stretch** (not Angle Based). The result is already roughly rectangular.
3. In the UV editor, select one long edge → right-click → **Align Vertically** (or Horizontally, depending on how you want U to run); repeat for the other long edge.
4. Select the short crossing edges → **Align Horizontally**.
5. Scale and move the island to fill the 0-1 square. It does not need to be pixel perfect.

Faster in most cases: **unwrap the primitive first** (plane strip, open cylinder, circle annulus), then apply Bend, Twist, Taper or Displace. Modifiers move vertices, not UVs, so the clean layout survives. An open cylinder's default UVs already fill the map (the "custom UV meshes in 1 minute" tutorial).

## 4. Tricks with UV spacing

- **Acceleration without code:** squeeze UV spacing toward one end (for example the centre of a swirl). When the mesh spins or a texture frame sequence plays, the pattern appears to speed up as it moves inward, the "absorption" look in the special-UV tutorial. Same result as moving the vertices, but the shape stays.
- **Tiling factor:** scaling a cylinder's UVs ×2 on U in Blender repeats the pattern twice (tutorial method). In Roblox stay inside 0-1 and bake the repeats into the image instead; behaviour of UVs outside 0-1 on MeshParts is **[Unverified]**.
- **Project from View** gives every face a flat, camera-aligned UV, handy for painting a flow direction directly in a 2D editor (special-UV tutorial). Good for one-off hero meshes seen from one angle.
- **Stretch along U for speed lines:** keep V narrow and U long so streak textures elongate along the motion.

## 5. Texture sizes and painting

| Texture | Size | Note |
|---|---|---|
| Crescent / ribbon strip | 1024×256 or 512×128 | strips can be non-square; U gets the pixels |
| Ring strip | 1024×128 | tiles horizontally |
| Swirl / cylinder | 512×512 | tiles in U |
| Ground crack card | 512×512 | alpha outside the cracks |
| Erosion or reveal stages | 4-6 images at the same size | one per stage; memory adds up |

Keep VFX textures at 512 or below unless the mesh fills the screen; share strips across effects and recolour with Neon layers or `VertexColor` (vault, Textures Decals and Texture Memory). Bake procedural textures in Blender with an Emission shader whose texture nodes use **UV coordinates**, so the pattern follows the modifier stack (stylised tornado tutorial), then bake or render to PNG with alpha. Roblox texture formats: PNG, JPG, TGA, BMP **[Docs, via vault]**; use PNG for alpha.

## 6. Test texture routine

1. Make a 512×512 PNG: a black → white gradient left to right (U), a red bar along the top (V = 1), an arrow pointing toward U = 1, and the letters "TAIL" and "HEAD".
2. Apply it as `TextureID` on the first import of every new mesh family.
3. Confirm: the white end is the head (or the leading edge), the red bar is the outer edge, the seam sits where you expect, and nothing is mirrored.
4. Only then paint the final texture.

## Common mistakes

- U running head → tail, so the slash fades at the blade end (vault).
- A ring texture that doesn't tile horizontally, leaving a visible seam line (vault).
- Unwrapping after the twist, giving diagonal stretched islands.
- Detail painted at a sphere's pole, where it pinches into a star.
- Relying on UVs outside 0-1 to tile.
- One unique 1024 texture per effect; memory grows on every client.
- Using a `Decal` or `Texture` child to "add" a fade on a curved mesh: it projects from the bounding box and smears (vault).

## Checklist

- [ ] One axis chosen per mesh: U = travel/fade, V = across.
- [ ] UVs laid out before deform modifiers; islands straightened to rectangles.
- [ ] Ring and cylinder textures tile in U; V ends feathered.
- [ ] Inside 0-1, one UV map.
- [ ] Gradient test texture checked in Studio before painting.
- [ ] Texture sizes 512 or below unless justified; strips shared.

## Sources

- Gabriel Aguiar, Unity VFX Graph - Sword Slash Tutorial (radial mask, animated Voronoi dissolve that Roblox must bake): https://www.youtube.com/watch?v=Er99e0OOBgc
- Stylized tornado in Blender (ring UV straightening, UV-coordinate textures, feathered edges): https://www.youtube.com/watch?v=QPHDfjiIJDE
- Custom UV meshes for VFX in 1 minute (open cylinder UVs, scaling UVs for tiling): https://www.youtube.com/watch?v=k-UVnG7renI
- Modeling for VFX beginner 8 - Special UV usage (UV spacing for absorption, project from view): https://www.youtube.com/watch?v=pgq7XhYnEnM
- realtimevfx.com, spiralling stream thread (cylinder UVs, animate the offset): https://realtimevfx.com/t/is-there-a-better-technique-for-spiraling-stream-than-this/565
- Roblox docs, Modeling specifications: https://create.roblox.com/docs/art/modeling/specifications
- LihFolk Vault V2: Mesh VFX Packs Built in Blender (strip texture, U along the arc, tiling noise on rings), Textures Decals and Texture Memory, Parts Unions and MeshParts

Related: [[Anime PvP VFX MOC]] · [[Textures and Flipbooks]] · [[Mesh Recipes - Crescent Slash Swirl Ring Dome Spike]] · [[Animating Mesh VFX in Roblox]]
