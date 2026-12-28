---
title: NPC Crossings with Pathfinding Links
date: 2026-12-28
tags: [engine, npc, pathfinding]
status: verified
---

# NPC Crossings with Pathfinding Links

A `PathfindingLink` tells NPCs that two points are connected even though they cannot walk between them: a ferry, a ladder, a door that needs opening.

## How
1. Put an `Attachment` at each side, on ground the NPC can stand on.
2. Add a `PathfindingLink` with both attachments and a `Label`.
3. Give the label a cost. Low means "prefer this".
4. While walking the path, act when a waypoint has your label.

```lua
local path = PathfindingService:CreatePath({ Costs = { Ferry = 2, Water = 20 } })
path:ComputeAsync(npc.PrimaryPart.Position, goal)
local points = path:GetWaypoints()
for i, point in points do
	if point.Label == "Ferry" and points[i + 1] then
		rideFerry(npc, points[i + 1].Position) -- your own code: board, wait, step off
	else
		npc.Humanoid:MoveTo(point.Position)
		npc.Humanoid.MoveToFinished:Wait()
	end
end
```

## Common mistakes
- Computing the path in the same frame as the ground is created. The navigation mesh needs about a second.
- An attachment in the air or inside a wall: the link is ignored and the path fails.
- Forgetting `IsBidirectional` when the NPC must come back.

## How to test
Turn on *Pathfinding links* in the view options. **Tested 2026-12-28**: two platforms 50 studs apart, walking impossible, the path succeeded through the link.

## References
- [Pathfinding](https://create.roblox.com/docs/en-us/characters/pathfinding.md) — official docs · opened 2026-12-28

See also: [[Coding MOC]]

Links: [[Engine Guides MOC]] · [[00 Home]]
