---
tags: [roblox, world]
---
# World Building

## Start with a walk
Block out the route with grey parts and walk it. Time it. Boring minutes show up straight away and are free to fix now.

- Put something worth seeing every 20 to 30 seconds of walking.
- Use one huge landmark to steer by.
- Give each area its own colour, shape and sound.
- Squeeze, then open up: a narrow path before a wide view.
- Keep the main path clear. Decorate the edges.

## Finish one corner first
Make one small area look finished before building the rest. Compare it with your reference side by side. When it's right, write down why in the [[Style Sheet]] and copy that recipe.

## Build a kit
Make about 10 to 20 pieces that fit together: walls, corners, trims, rocks, roof parts. Reuse them, turned and scaled. Players notice repetition in **big** pieces, so vary those most.

## Rooms people can use
- Doors taller and wider than real life. The camera needs the space.
- Ceilings higher than you think.
- Bring the camera closer indoors.
- Roblox's camera is pushed around by solid parts. Beams that exist only as decoration can swallow the camera, and invisible blocks can bump it. Walk every room looking up and turning round.
- Check that chests and seats can't be used through walls.
- Give each room one job: sleep, cook, work, sit.
- Grass can poke through floors. Change the terrain under buildings.

## Light and air
- Blend lighting, fog and colour as the player moves between areas, using one script that owns them.
- Judge lights in the game, not alone. A torch that looks right in an empty room can be blinding beside two others.
- White effects vanish on snow, dark ones vanish at night.

## Generated worlds
- Use a random **seed** and save it, so you can rebuild the same world.
- If you remove a scattered object, keep drawing its random number, or everything after it moves.
- Test many seeds automatically: can you walk from the start to every goal?
- Check tunnels are tall enough for a character that's jumping.
- Make sure water, lava or other hazards sit below the floors that should be safe.
- A build script should refuse to run twice, and must never run over work you've changed by hand. If one clears terrain, delete it from the place after use.

## Boats, trains and lifts
- Test what happens when someone jumps off, dies or leaves while riding.
- Make the driver's camera follow and check that sails or roofs don't fill the screen.
- Give the driver network ownership, or steering feels delayed.

## Before calling it done
- [ ] Walk every path in both directions
- [ ] Try to escape the map
- [ ] Try to get stuck
- [ ] Look at it on a phone
- [ ] Look at it at the lowest graphics level

Next: [[17 Performance and Streaming]] · [[09 NPCs and Interactions]]
