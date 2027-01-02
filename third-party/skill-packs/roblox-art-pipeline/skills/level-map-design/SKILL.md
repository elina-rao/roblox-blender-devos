---
name: level-map-design
description: Use when laying out a Roblox hub, districts or optional rooms. Plan sightlines and routes, then test a simple greybox in Studio before adding finished art.
license: MIT
---
# Level and map design

## Inputs

- Zone list in unlock order, spawn point, required stops and traversal goals.
- Landmarks, optional discoveries and any entrances that must stay closed.

## Steps

1. Sketch the main route and return path. Mark the next visible landmark at each decision point. Group related stops into districts so players can find them again.
2. Borrow a museum layout trick. Let players see a landmark across an open space, then place smaller discoveries in side rooms along the way. Keep the direct route clear.
3. Build a greybox with simple shapes in an isolated copy. Use the player camera to walk from spawn to each required stop and back. Check that a closed door never looks like the only route forward.
4. Mark blind turns, empty stretches and crowded junctions on the map. Move landmarks or shorten paths before adding props.
5. Show the route and sightlines for layout approval. Dress the approved layout, then repeat the walk to catch new obstructions.

## Example

Use a circular plaza with four storefronts. A stage across the plaza draws players forward. A side gallery offers a closer look at collectibles and exits back onto the loop.

## Output and check

Return an annotated map, a Studio placement plan and a walkthrough. Ask a fresh player to find the main stop without directions and note the first place they hesitate.
