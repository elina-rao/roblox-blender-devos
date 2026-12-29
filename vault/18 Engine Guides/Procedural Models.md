---
title: Procedural Models
date: 2026-12-28
tags: [engine, building, tools]
status: verified
---

# Procedural Models

A `ProceduralModel` builds itself from a `ModuleScript`. Change its size or an attribute and it rebuilds, in Studio and in the running game.

## When to use it
Docks, fences, stairs, bridges, shelves, railings, power lines: anything where the *rule* stays the same and the *length* changes. Not for hero props; model those in Blender.

## How
1. Insert a `ProceduralModel`. Point `Generator` at a ModuleScript.
2. The module returns `Attributes` (defaults) and `OnGenerate(params, container)`.
3. Build around the origin, inside `container` only. Never touch the rest of the place.
4. Call `params:Pause()` now and then in long loops.

```lua
local Fence = { Attributes = { Gap = 6 } }
function Fence.OnGenerate(params, container)
	local length = params.Size.X
	for x = -length / 2, length / 2, math.max(params.Attributes.Gap, 1) do
		local post = Instance.new("Part")
		post.Anchored, post.Size = true, Vector3.new(0.5, params.Size.Y, 0.5)
		post.Position = Vector3.new(x, 0, 0)
		post.Parent = container
	end
end
return Fence
```

A full example, a floating dock with planks, pontoons and fenders, is in `roblox-template/src/shared/Kit/DockGenerator.luau`.

## Generate now
`model:ForceGeneration()` runs a pending rebuild immediately and returns a boolean. Use it in tools and tests; in a game let the engine schedule it. **Not run here.**

## Common mistakes
- No lower limit on a gap or count. A gap of 0 freezes Studio.
- Random numbers without a fixed seed, so the model changes on every edit.
- Trusting a Creator Store generator. Store models arrive with `Sandboxed = true`; leave it on.
- Expecting SLIM to cover models that are generated at runtime. It does not.

## How to test
Resize the model and read `GenerationError`. In a script, `model:WaitForGenerationAsync()` waits for the result. **Tested 2026-12-28**: the dock gave 28 planks at 40 studs and 57 at 80, with no error.

## References
- [Procedural models](https://create.roblox.com/docs/en-us/parts/procedural-models.md) — official docs · opened 2026-12-28

See also: [[Environment and Map Design]] · [[Studs Scale and Proportions]]

Links: [[Engine Guides MOC]] · [[00 Home]]
