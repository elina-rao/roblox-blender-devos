---
tags: [vfx, mesh, blender, modifiers, slash, crescent, swirl, tornado, shockwave, dome, spike, crack, trail, roblox, anime]
source_confidence: medium (steps distilled from Blender VFX tutorials and the LihFolk mesh pack; numbers are starting points; Roblox-side notes cross-checked with docs)
updated: 2026-11-05
---
# Mesh Recipes - Crescent Slash Swirl Ring Dome Spike

> [!tldr]
> - **Golden rule: UV the simple shape first, then bend it with modifiers.** A subdivided plane already has U along X; a Simple Deform **Bend** turns it into a crescent with U running along the arc for free. A cylinder already has U around its circumference; a **Twist** turns it into a swirl that "scrolls" when spun.
> - Eight base meshes cover an anime PvP game: **crescent, swirl/tornado, flat ring, funnel ring, dome, spike burst, ground crack, ribbon (sword smear)**. Plus the noise-carved family in [[Mesh VFX]].
> - Each recipe ends at: transforms applied, origin on the pivot, triangles in budget, then export as in [[Blender Mesh VFX - Setup and Export to Roblox]].
> - Make **layer variants by duplication** (core, glow = 1.05-1.1× thicker, dark smear = 0.95× inside) and export them as **separate objects**, so they can animate and sort separately ([[Mesh VFX Sorting and Transparency Issues]]).

Labels: **[Docs]** · **[Measured]** (LihFolk reference project) · **[Rule of thumb]** · **[Unverified]**. Blender shortcuts assume 4.x defaults.

## 1. Crescent slash (strip-and-bend method)

1. **Add → Mesh → Plane.** In Edit Mode scale X to about 3× the arc length you want relative to width (for example X 12, Y 1). The default plane UVs already fill 0-1 with U along X.
2. **Loop Cut** (Ctrl+R) along X: 32-48 cuts. Across Y: 1-3 cuts if you want a raised spine.
3. **Taper both ends:** select the end edge loops, enable Proportional Editing (O), scale Y toward 0 (S Y 0). Aim for a thickness peaking just past the middle toward the head, roughly `sin(pi * u^1.36)^0.7` across U (LihFolk measured profile), so the head end is fatter than the tail.
4. **Optional dish:** raise the middle row on Z by 0.1-0.3 × width so the arc catches light and reads from a low angle (Gabriel Aguiar's slash uses a dished ring).
5. **Modifier: Simple Deform → Bend**, axis Z, angle **160-220°** (200° for a heavy crescent, 350° for a near-full spin ring, vault numbers). Origin stays on the bend centre, which becomes the arc centre.
6. Check the arc centre is the object origin (Set Origin → Origin to 3D Cursor with the cursor at the circle centre). Apply transforms, apply the modifier.
7. **Layers:** duplicate for glow (Solidify off, scale width 1.1-1.3×), dark smear (0.95×, rotated 15-20° behind the head), hot edge (a thin strip on the outer rim, 90-100° long). Rename each.
8. Budget: 200-800 triangles per layer.

**Alternative (Gabriel Aguiar, cylinder method):** Cylinder, 32 vertices, Cap Fill **Nothing**, Shade Smooth; add three horizontal loop cuts; select the middle loop, Proportional Editing on, scale it out; select all and flatten on Z until it is a dished ring; delete the part of the ring you don't need (keep 180-220°). The unwrap then needs a manual fix (Section 3 of [[UV Layout for Fading and Scrolling VFX]]); the strip method avoids that.

## 2. Swirl / tornado spiral

1. **Cylinder**, 24-32 vertices, Cap Fill **Nothing**, depth 2-3× radius. Base at the origin (move it up so its bottom sits on Z 0, apply).
2. **Shape:** add 6-10 horizontal loop cuts; scale loops to an hourglass or funnel (narrow bottom, wide top for a tornado; straight for a wind column).
3. **Subdivision Surface** level 1 (keep it at 1, higher triangulates past import limits; UmBCyFXHNvo tutorial).
4. **Strands:** either a **Displace** with a Voronoi texture (stylised tornado tutorial) for a lumpy surface, or the noise-carve stack (vertex group → **Vertex Weight Edit** with Clouds texture, custom falloff curve inverted → **Mask** threshold 0.45-0.52) to cut it into separate wind ribbons ([[Mesh VFX]]).
5. **Smooth** modifier, repeat 20-30, so the mask edges become clean streaks.
6. **Simple Deform → Twist**, axis Z, angle 180-720°. A second Simple Deform → **Stretch** on Z can stack (the 2026 tutorial confirms two Simple Deforms work).
7. **Half-spiral variant** (popular wind mesh): in Edit Mode delete half the strands, select the end rings and scale them toward the axis so the ribbons taper to points, then Smooth again (UmBCyFXHNvo).
8. Roblox: Neon white, Transparency about 0.9 for wind, DoubleSided on; spin it fast around its axis ([[Animating Mesh VFX in Roblox]]).
9. Budget: 800-3,000 triangles.

Dust orbit ring at the base (stylised tornado tutorial): a short open cylinder with a bulged middle loop, unwrapped to a strip (Section 4 below), spun slower than the tornado for contrast.

## 3. Flat shockwave ring

1. **Circle**, 48-64 vertices, Fill Type **Nothing**.
2. Edit Mode → select all → **Extrude** (E) and immediately scale (S) 0.8-0.9 inward, giving an annulus. For a thick lip, extrude once more.
3. **UV (stylised tornado tutorial method):** mark seams on the inner loop, outer loop and **one** radial edge; Unwrap → **Minimum Stretch**; select an edge along the length, right-click → Align Vertically, repeat for the other long edge; select the short edges → Align Horizontally; scale the result to fill the UV square. Now U runs around the ring and V runs inner → outer.
4. Origin at centre, flat in XY. 64-256 triangles.

## 4. Funnel / air ring (sonic boom)

1. Start from the flat ring (Section 3), keep its UVs.
2. Select the inner loop and move it along +Z by 0.3-0.6 × radius (cone ring), or move the outer loop for a flared trumpet.
3. Optionally add a loop in the middle and scale it out for a bulged band (also the tornado base dust ring).
4. Funnel opening toward +Z so `CFrame.lookAt` plus one stored correction aims it ([[Shockwaves and Rings]]).

## 5. Dome / sphere shell

1. **UV Sphere**, 24-32 segments, 12-16 rings.
2. Edit Mode: delete the bottom half for a dome (select below Z 0 and delete vertices), keep the full sphere for mid-air blasts.
3. Default sphere UVs wrap U around and V pole to pole: fine for a scrolling band; keep detail away from the pinched top pole.
4. **Noise-carved shell:** the Vertex Weight Edit + Mask + Smooth + Twist stack (MaskedFaces, Paul1Rb; full steps in [[Mesh VFX]]). Duplicate a smaller copy with no modifiers as a solid inner core (the Ryzen-style tutorial).
5. Budget: 500-2,000 for clean shells, 2,000-5,000 for noise-carved.

## 6. Spike burst

- **Ground spike ring:** Cone, 6-8 vertices, depth 3-5, base at origin. Add an **Array** modifier with Object Offset set to an Empty at the origin rotated 360°/N on Z (N = 8-12). Apply, then **separate by loose parts** (P → By Loose Parts) and set each spike's origin to its base, so Roblox can scale each spike's height with a stagger. 100-600 triangles total.
- **Star burst (air impact):** Ico Sphere subdivisions 1-2 → Select Random faces (30-40%) → **Extrude Faces Along Normals** (Alt+E) 1-3 units → scale the extruded tips to 0 (S 0). One mesh, scale uniformly.
- UV: V base → tip, so a texture gradient brightens the tips.

## 7. Ground crack as a mesh

Two routes **[Rule of thumb]**:
- **Textured card (cheapest):** a Plane, 4-8 subdivisions, crack texture with alpha, lifted 0.02-0.05 studs off the floor in Roblox. Works only on flat ground; on slopes, raycast and align to the normal ([[Ground Debris and Craters]]).
- **Geometry cracks:** Grid 32×32 → vertex group → Vertex Weight Edit with a legacy **Voronoi** texture (cell-edge style colouring) → Mask threshold so only the cell borders remain → Solidify 0.05-0.1. Delete the centre cells for a crater hole. Untested here; check the triangle count, it climbs fast.
- Fade it with Transparency after 1-3 s; reveal it with a scale-up from 0.6 to 1 in 3-4 frames.

## 8. Sword-trail ribbon (pre-shaped smear)

1. Same strip as the crescent (Section 1), but thin (width 0.3-0.6 of the crescent's) and long, 48+ cuts.
2. Simple Deform **Bend** to the swing angle (90-180°); taper only the tail end.
3. Optional: a second strip offset 5-10° behind as an afterimage, exported separately.
4. When to prefer a real `Trail` or `Beam`: anything that must follow the blade frame by frame, or longer than about 180°. Meshes are for fixed, readable smears ([[Weapon Trails and Impact VFX by Class]], [[Slash and Arc VFX]]). A Blender add-on (Mesh Trails) can generate trail meshes from an animated sword, useful for cinematic one-offs (not tested).

## 9. Studio authoring helpers

- **JV's Mesh Player** (Creator Store plugin, shown by MoldySugar): keyframe a mesh's size, offset, rotation and transparency in Studio with easing styles, preview with Emit, and export a track for scripted VFX. Starting values from the video: explosion grows to about 30 studs with Exponential easing and fades to 1; shockwave about 35 studs with spin; spiral with Elastic. Note its quirk: it records the mesh's size at the moment you press Edit as the start size.
- **VFX Forge** Mesh VFX (Start/End parts) does the same with curves and pooling ([[VFX Forge Mesh VFX]], [[Workflow - Slash Arc in VFX Forge]]).

## Common mistakes

- Unwrapping after the Bend or Twist, which gives curved, stretched UV islands. Unwrap the straight shape first.
- Applying the Mask modifier before choosing the threshold, then losing the ability to tweak strand density.
- Subdivision Surface level 2+ on a swirl, which fails import.
- Array spikes left as one mesh, so they can't stagger in Roblox.
- Crescent origin off the arc centre; sweep rotations wobble.
- Exporting all layers merged into one object.
- Full-circle rings used for frontal slashes ([[Slash and Arc VFX]]).

## Checklist

- [ ] UVs laid out on the straight or primitive shape before deforms.
- [ ] Origin on the pivot (arc centre, axis base, spike base, ring centre).
- [ ] Layer variants duplicated and named; exported as separate objects.
- [ ] Triangles within the targets in [[Blender Mesh VFX - Setup and Export to Roblox]].
- [ ] A gradient test texture shows the fade running the right way ([[UV Layout for Fading and Scrolling VFX]]).

## Sources

- Gabriel Aguiar, Unity VFX Graph - Sword Slash Tutorial (cylinder slash mesh, radial mask, dark slash rendered first, fast-then-slow rotation curve): https://www.youtube.com/watch?v=Er99e0OOBgc
- Stylized tornado in Blender - VFX Tutorial (hourglass cylinder, Voronoi displace, twist, ring UV straightening, dust ring): https://www.youtube.com/watch?v=QPHDfjiIJDE
- How To Make A Blender Mesh VFX For Roblox Studio [2026] (half-spiral, two Simple Deforms, subdivision level 1): https://www.youtube.com/watch?v=UmBCyFXHNvo
- MaskedFaces, How To Make A Blender VFX For Roblox Studio (noise sphere: Clouds mask, threshold about 0.48, Smooth 20, Twist on Z): https://www.youtube.com/watch?v=ivILbr1D5e8
- How to make a VFX in Blender (Ryzen-style sphere and air-dome stack, twist angle, emission strength 5): https://www.youtube.com/watch?v=WqKxD19gR0k
- MoldySugar, Easiest Way To Animate VFX In Roblox (JV's Mesh Player): https://www.youtube.com/watch?v=zRKn3Ry-npw
- Custom UV meshes for VFX in 1 minute (open cylinder, UV fills map, scale UVs on X for tiling): https://www.youtube.com/watch?v=k-UVnG7renI
- realtimevfx.com, Meshes for VFX: https://realtimevfx.com/t/meshes-for-vfx/4154
- LihFolk Vault V2: Slash VFX Recipes - Crescent and Ring (thickness profile, spans), Mesh VFX Packs Built in Blender

Related: [[Anime PvP VFX MOC]] · [[Mesh VFX]] · [[Animating Mesh VFX in Roblox]] · [[Shockwaves and Rings]] · [[Slash and Arc VFX]]
