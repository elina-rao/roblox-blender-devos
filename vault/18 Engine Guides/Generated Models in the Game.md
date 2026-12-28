---
title: Generated Models in the Game
date: 2026-12-28
tags: [engine, ai, building]
status: researched
---

# Generated Models in the Game

`GenerationService:GenerateModelAsync` makes a textured model from a text prompt, in Studio or while players play. A *schema* splits the result into parts, such as a car body and four wheels, so it can work and not only be looked at.

## When to use it
A player-made boat ornament, quick blockout props, a "design your own" event. Not for the hero boat or anything seen up close every session: the shape is not yours to control, and generated models tend to look alike. Build those in Blender.

## How

```lua
local ok, model = pcall(function()
	return GenerationService:GenerateModelAsync(
		{ TextPrompt = "small red harbour car with 4 wheels" },
		{ PredefinedSchema = "Car5" } -- body and four wheels as separate meshes
	)
end)
if ok then
	model:ScaleTo(16 / math.max(model:GetExtentsSize().X, model:GetExtentsSize().Z))
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then d.Anchored = true end -- or the pieces fall apart
	end
	model.Parent = workspace
end
```

The guide also describes a bounding box and a triangle limit; read it for the option names.

## Common mistakes
- Passing raw player text with no filter and no limit per player.
- No triangle limit.
- Waiting for the answer inside a remote. Tell the player it is being made and go on.

## How to test
Generate three, look at the silhouette from 50 studs, count triangles. **Not tested here.**

## References
- [Model generation](https://create.roblox.com/docs/en-us/parts/model-generation.md) — official docs · opened 2026-12-28

See also: [[Free and Paid Asset Sources]] · [[Fidelity Tiers Low to High]]

Links: [[Engine Guides MOC]] · [[00 Home]]
