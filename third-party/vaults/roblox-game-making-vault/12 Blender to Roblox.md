---
tags: [roblox, blender, models]
---
# Blender to Roblox

## Before modelling
1. Gather references and fill in the [[Style Sheet]].
2. Decide the size in studs. A normal character is about 5 studs tall.
3. Decide how close the camera gets. Don't model what nobody sees.

## Shape first
- Shrink a picture of it to thumbnail size and fill it black. Can you still tell what it is?
- Make one part clearly too big: the hammer head, the shoulders, the roof.
- Work big shapes, then medium, then small. Most ugly models have only big and small.
- Avoid perfect boxes. Taper, tilt or chip them.
- Break the symmetry somewhere.
- Thin strips of cloth and tiny trim vanish at game distance.

## Colour
- Five colours or fewer per model: main, second, dark, light, accent.
- Glow only on what really glows.
- A tiny texture of flat colour squares, with each face's UVs parked on one square, is a cheap and clean way to colour low-poly work.
- Blender's lighting flatters. Check the colours in your real game lighting.

## Budgets
Roblox's hard limit is **20,000 triangles per mesh** ([specifications](https://create.roblox.com/docs/art/modeling/specifications)). Good budgets are far lower. Starting points for games that run on phones:

| Thing | Triangles |
|---|---|
| Small prop | under 500 |
| Weapon | 500 to 1,500 |
| Large prop | 1,500 |
| Common enemy | 5,000 |
| Hero character or boss | 10,000 |

Count what's on screen together, not one model. Round posts and lamps repeated along a road add up quickly.

## Setup in Blender
- Work so that 1 Blender unit is 1 stud, and be consistent.
- Apply rotation and scale before exporting.
- Put the origin where you'll want to hold or place it: bottom centre for props, the grip for weapons, the joint for limbs.
- Check face directions. Inside-out faces are invisible in Roblox.
- Keep one material per mesh piece where you can.
- Keep moving parts separate: wheels, jaws, doors, lids.
- Merge everything that never moves on its own.

## Characters in pieces
- Cut at the joints and add a ball or plug inside, so no gap shows when it bends.
- Move every joint to its limits and look for holes.
- Clothing must clear the body. On R6 the body is boxes, so the **corners** poke through first.
- Split skirts and coats per leg, or use bones.
- Hide body parts that armour fully covers.
- Never check a pose only at rest. Horns and hooks like to float off the head mid-attack.

## In Studio
- Set `CollisionFidelity` to Box or Hull for most things, and turn collisions off for decoration.
- Turn `CastShadow` off for small bits.
- Blender metal and roughness don't carry over by themselves. Use a `SurfaceAppearance`.
- Set the pivot. Setting `PrimaryPart` can move a model's pivot, and then everything you place sinks.
- Check which way it faces. Imported meshes are often backwards, and Roblox's front is negative Z.
- Uploaded meshes need to be usable by whoever **owns the game**, person or group.

## Making meshes at runtime
`EditableMesh` can build a mesh from data while the game runs. It's useful for prototypes. In a published game it's off until you enable it, and players' devices have a strict memory budget for it ([docs](https://create.roblox.com/docs/reference/engine/classes/EditableMesh)). For a finished game, upload normal meshes.

If you store mesh data in ModuleScripts, split it into chunks. One script can't hold a very long text.

## Ready-made models
- Roblox Studio's own generation tools and the Creator Store are quick for blockouts.
- [Kenney](https://kenney.nl) and [Quaternius](https://quaternius.com) offer free game models, and [Poly Haven](https://polyhaven.com) offers free textures. Read each licence yourself.
- Mixed packs look mixed. Recolour everything to your palette.
- Delete every script in a downloaded model. See [[21 Safety and Rights]].

## Render check
Render front, side, back and three-quarter on a plain dark background, next to a character for scale. Then look at it **in the game**, because that's the only view that counts.

Next: [[13 World Building]] · [[17 Performance and Streaming]]
