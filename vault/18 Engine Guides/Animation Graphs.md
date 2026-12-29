---
title: Animation Graphs
date: 2026-12-28
tags: [engine, animation]
status: researched
---

# Animation Graphs

An animation graph is one asset that blends, layers and switches clips. Scripts load it like a clip and only set parameters; the engine does the blending and replication.

## When to use it
Locomotion that depends on speed and direction, injured walk, wading, aiming while moving. For one-off actions (wave, open a door) a plain clip is less work.

## How
1. Decide the parameters first. Use numbers and booleans, 16 at most: `Speed`, `Wading`, `Injured`.
2. Build the graph in **Avatar tab → Graph Editor**. Put switching in a *State Machine* node, mixing in a *Blend* node and small maths in an *Expression* node.
3. Load it once and feed it.

```lua
local track = animator:LoadAnimation(graphAnimation) -- an Animation whose id is the graph
track:Play()
RunService.PreAnimation:Connect(function()
	local v = root.AssemblyLinearVelocity
	track:SetParameter("Speed", Vector3.new(v.X, 0, v.Z).Magnitude)
	track:SetParameter("Wading", root.Position.Y < waterLevel)
end)
```

NPCs: set parameters on the server. Players: on their own client.

## Common mistakes
- Mixing a graph with `AdjustWeight` scripts. Two systems then fight over the same joints.
- A parameter name that does not match the graph. `track:GetParameterDefaults()` lists the real names.
- Making a graph for every small emote.

## How to test
Drag each parameter in the editor preview, then in play mode print the defaults and set the extremes. **Not tested here**: a graph asset has to be made in the editor and uploaded.

## References
- [Roblox best practices list](https://create.roblox.com/docs/best-practices.json) — official docs · entry dated 2026-07-15

See also: [[Locomotion Walk Run Sprint]] · [[Animation Principles for Roblox]]

Links: [[Engine Guides MOC]] · [[00 Home]]
