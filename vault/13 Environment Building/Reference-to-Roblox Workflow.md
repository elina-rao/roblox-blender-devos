---
title: Reference-to-Roblox Workflow
date: 2026-12-13
tags: [workflow, environment, reference, blender, studio]
status: untested
---

# Reference-to-Roblox Workflow

A 14-stage method for turning reference photos into an original Roblox environment. Reusable for police stations, hospitals, houses, shops, interiors and complete RP districts. The method is untested end to end; record real results in a *Building Reference* note and mark each stage in the **status ledger** at the bottom.

> [!planned] Copy, do not copy-paste
> References inform proportions and mood. Build **original** geometry and textures; do not trace copyrighted designs or reuse other people's models. See [[Media Attribution and Reuse]].

## The 14 stages

### 1. Collect and label references
Gather 5-15 images per building: exterior front/side, entrance, each key room, signage, floors, ceilings. Save them in `_Media/` or the project folder and record the source and rights in the *Building Reference* template. Use the [[Reference Selection Sheet]] if you need a structured pick.

### 2. Analyse the reference
Write down: building type, number of floors, footprint shape, roof type, entrance location, window rhythm, dominant materials, colour palette, mood. Photos distort perspective; prefer shots taken straight on.

### 3. Architectural interpretation
Decide what is essential (silhouette, entrance, window pattern, materials) and what to simplify. List the rooms you will actually build, and which are decor only. Compare with the archetype in [[Environment Archetypes]].

### 4. Measure in studs
Pick one known object in the image (a door) and derive everything from it. Conversion and standard sizes are in [[Studs Scale and Proportions]]. Write real estimates and the resulting stud size side by side in the spec.

### 5. Floor plans and layouts
Sketch a top-down plan on a stud grid (use a 4-stud grid for rooms, 2 or 1 for details). Mark doors, windows, stairs, circulation. Keep corridors wide enough for several players and vehicles at entrances.

### 6. Walls and proportions
Choose wall thickness (commonly 1 stud for interiors, 1-2 for exteriors) and floor-to-ceiling height. Keep these constant across the building so modular parts fit; see [[House Construction Method - Modular Kit Workflow]].

### 7. Materials
Map each real material (brick, plaster, wood, concrete, glass) to a Roblox material or custom texture; see [[Materials Textures and PBR]] and [[Material and Lighting Pass]]. Fewer, well-chosen materials read better than many.

### 8. Modular asset breakdown
Split the building into repeating parts: wall segments, corner, door frame, window, floor tile, trim, stair, roof piece. A unique prop list goes in a separate *3D Asset* note per item. See [[Modular Environment Kits]].

### 9. Blender and modelling
Model only what Roblox parts cannot do cheaply: custom trim, props, roofs. Follow [[Modeling for Roblox]], check budgets in [[Art Budgets - Triangles Draw Calls Memory]], and import via [[Skill - Roblox Asset Import]]. The LihFolk plugin skill `roblox-blender-modeling` adds a quality gate.

### 10. Construct in Studio
Block out with plain Parts first (blockout), play-test scale with an avatar, then replace blockout with the kit. Name and group parts logically (Folder per floor, Model per room).

### 11. Luau automation where useful
Repetitive work (placing rows of windows, generating colliders, tagging doors) can be scripted in a Studio command-bar or plugin script. Keep scripts in the project notes and mark them `status: untested` until run. See [[Studio Tooling Architecture]].

### 12. Lighting and polish
Set lighting technology, time of day, interior lights and atmosphere: [[Lighting and Atmosphere]] · [[Lighting Technologies and Settings]] · [[Material and Lighting Pass]].

### 13. Collision and interaction
Simplify collision, add doors, triggers, seats, spawn points; verify with a real avatar and phone controls: [[Collision Interaction and Performance Pass]] · [[Collision and Physics Geometry]].

### 14. Compare with the reference
Put reference and in-game screenshots side by side; score silhouette, proportions, materials, mood, readability. See [[Final Reference Comparison]]. Then run the performance and device checks in [[QA and Testing Practice]].

## Status ledger

Keep honest status per asset in its own note (`asset_status` property):

| Value | Meaning |
|---|---|
| `planned` | listed in the breakdown, nothing made |
| `generated` | produced (modelled, scripted or AI-generated) but not yet checked in Studio |
| `tested` | placed in Studio, scale, collision and performance checked on at least one real device |

The [[Asset Library]] dashboard lists assets by this status.

Links: [[Environment Building MOC]] · [[00 Home]]
