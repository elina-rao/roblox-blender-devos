---
tags: [roblox, performance]
---
# Performance and Streaming

## Measure fairly
- Bring Studio to the front. In the background it slows itself down, and the numbers mean nothing.
- Close other Studio windows.
- Don't record while measuring.
- Test on a real cheap phone if you can. A fast computer hides everything.
- Use the **MicroProfiler** (Ctrl+F6, or Cmd+F6) to see what fills the frame, and the Developer Console (F9) for memory.

## The usual causes
| Cause | Try |
|---|---|
| Thousands of unique parts | Reuse the same meshes, merge what never moves |
| Heavy meshes repeated everywhere | Lower triangle budgets ([[12 Blender to Roblox]]) |
| Shadows from tiny things | `CastShadow` off |
| Unanchored scenery | Anchor it |
| Too much see-through | Fewer layered glass, leaves and smoke |
| Every enemy thinking every frame | A few times a second, spread out |
| Big textures on small things | Smaller textures |
| Memory growing all session | Disconnect events, destroy effects |

## Leaks
Memory that climbs forever usually means one of:
- a connection made each time something spawns and never disconnected
- a table keyed by player that isn't cleared when they leave
- effects or rigs that are hidden instead of destroyed
- code that relied on weak tables to forget Instances. Don't. Clean up by hand.

## Building lots of things
Creating thousands of parts in one go freezes the game. Work to a time budget:

```luau
-- syntax-check
local function buildAll(items: { any }, buildOne: (any) -> ())
	local started = os.clock()
	for _, item in items do
		buildOne(item)
		if os.clock() - started > 0.005 then
			task.wait()
			started = os.clock()
		end
	end
end
```

## Streaming
With `Workspace.StreamingEnabled`, a client only has the parts near it. That saves memory, and it breaks scripts that assume things exist. New places have it on.

- Use `WaitForChild` with a time limit, and be ready for nothing.
- Use CollectionService tags and react when parts **arrive** and **leave**.
- Set `ModelStreamingMode` to `Atomic` for models that only work whole, such as an animated creature.
- Use `Persistent` for the few things that must always be there, because they never leave memory.
- Camera points and cutscene marks far from the player may not be loaded. Store their positions as data instead.
- Ask for an area before you teleport someone there, with `Player:RequestStreamAroundAsync`.
- Test by walking far away and coming back.

[Instance streaming](https://create.roblox.com/docs/workspace/streaming) · [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)

## File size
A place file grows quietly. Unused old models, high-detail unions and backups left in storage are the usual reasons. Keep backups as separate files.

Next: [[18 Testing in Studio]]
