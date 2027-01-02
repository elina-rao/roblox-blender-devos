---
title: Real Cars From Photos
date: 2027-01-02
tags: [3d, blender, vehicles, cars, reference, skills]
status: researched
---

# Real Cars From Photos

How to get from real photos of a car to a light Roblox model, and which skill does it. For a made-up or blocky car, skip this and use [[Modeling for Roblox]].

## The skill
[arkypoo1/claudecar](https://github.com/arkypoo1/claudecar) v1.0 (commit `71b1f41`) holds two Claude Code skills: `car-from-photos` and its add-on `car-to-roblox`. Its two skill files were read and its scripts scanned for network and shell calls on 2 January 2027. Nothing was run here.

- **Licence:** MIT with Commons Clause. Free to use, change and share, but the skill may not be sold. It is therefore linked here, not copied into this vault. If you plan to sell a model or earn from a game built on one, read the licence first or ask the author.
- **Network:** one script downloads photos from Wikimedia Commons, after you agree. No other network calls were found.
- **Needs:** Blender (the author tried 5.3 only), Python with numpy, scipy and opencv-python.

Install:

```
git clone --branch v1.0 https://github.com/arkypoo1/claudecar ~/.claude/skills/car-from-photos
```

Then ask: "Use the car-from-photos skill to build a 3D model of a [year, make, model]."

## When to use it

| You want | Use |
|---|---|
| One recognisable hero car | `car-from-photos`, then `car-to-roblox` |
| Traffic or many cars at once | The same with fewer triangles, or a simple car by hand |
| A car that drives | Either model plus a chassis: [[Choosing a Car Chassis - Raycast Suspension vs Constraint Builds vs Community Kits]] |

## Lessons that work for any reference model
These are DOCUMENTED CLAIMS from the skill's own notes, in our words.

1. **Start with known sizes.** Wheelbase, length, width and height set the scale. When photos and the maker's sheet disagree, trust the sheet.
2. **One photo never places a part.** Use at least two photos from clearly different sides, or call it a guess.
3. **Use 14 or more photos of the same version,** and keep two out of the tracing to judge the result.
4. **Compare side by side.** Same camera, same crop, photo next to model. This found faults that the numbers missed.
5. **Cut real openings.** A dark patch on the paint looks fake where a vent should be.
6. **Smooth paint beats exact paint.** A 1 cm error hides; a ripple in the reflection does not.
7. **Finish the detailed model first,** then make the light version from it.

## Roblox numbers from the skill

| Item | Value |
|---|---|
| Whole car | about 40,000 triangles; 20,000 for traffic, 60,000 for one show car |
| One mesh | under 20,000 triangles |
| Meshes | about 20, wheels separate with the pivot on the axle |
| Size | a real 4.6 m car is about 16.5 studs; many games use 20 to 24 |
| Import | Scale Unit: Stud, Merge Meshes: off |

## Limits
- The author has not tested importing a real finished car into Studio. Check size, direction and colours yourself.
- The result is anchored and does not drive. Doors and bonnet do not open.
- On the author's McLaren only about 41% of visible edges could be measured. Cabin and underside are estimates.
- Car names, badges and distinctive designs can be protected. For a public game, leave badges off and change the design enough to be your own.

## References
- [claudecar README, skills and results](https://github.com/arkypoo1/claudecar), read 2027-01-02

See also: [[Modeling in Blender for Roblox]] · [[Reference-to-Roblox Workflow]]

Links: [[3D Assets MOC]] · [[00 Home]]
