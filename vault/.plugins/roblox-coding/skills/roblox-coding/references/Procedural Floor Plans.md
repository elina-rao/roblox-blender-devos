---
title: Procedural Floor Plans
date: 2026-12-29
tags: [coding, building, procedural]
status: verified
---

# Procedural Floor Plans

Splits a floor into rooms with doors from a seed. The same seed always gives the same floor.

Tested 2026-12-29: 300 seeds in `luau` (sizes, no overlap, no gaps, every room connected). One floor of 12 rooms was built with walls in Studio, and the engine found a way to **11 of 11** other rooms.

## When to use it
- Many similar interiors: offices, flats, hotels, bunkers.
- Not for a building players will remember. Plan that by hand, see [[Studs Scale and Proportions]].

## The module
`roblox-template/src/shared/Kit/Rooms.luau`. It returns plain numbers, so it can be tested without Studio.

```luau
local Rooms = require(Shared.Kit.Rooms)
-- 80 × 60 studs, no side under 16 studs, seed 7, 4-stud grid
local rooms, doors = Rooms.split(80, 60, 16, 7, 4)
-- room: x, z, width, depth     door: x, z, along ("x" or "z"), a, b (the rooms it joins)
```

## How it works
1. Cut the floor in two across its longer side, at a random grid line that leaves both parts big enough.
2. Do the same with each part until nothing can be cut.
3. Put one door in every cut. Each cut joins its two halves, so no room is ever locked in.

## Build it
- Put walls on the room edges and leave the door spot open. The test does this: group `advanced` in `roblox-template/tests/studio/KitTest.server.luau`.
- Pick what each room is **after** the split: largest first (hall, kitchen), smallest last (bathroom, storage).
- Build on the server once, and only the floors someone is near.

## Limits
- Rooms only: no corridors, stairs, windows or L-shapes.
- Some rooms can only be reached through another room. Fine for a bunker, wrong for a hotel.
- One door per cut. Add more for loops, which play better in chases.

## References
- Own work. The method is known as binary space partitioning: [Binary space partitioning](https://en.wikipedia.org/wiki/Binary_space_partitioning) — Wikipedia

See also: [[Procedural Models]] · [[Environment Building MOC]] · [[NPC Crossings with Pathfinding Links]]

Links: [[Coding MOC]] · [[00 Home]]
