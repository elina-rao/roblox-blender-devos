---
title: Level of Detail for Vehicles Boats and Buildings
date: 2026-12-28
tags: [engine, lod, performance, vehicles, buildings]
status: researched
---

# Level of Detail for Vehicles Boats and Buildings

Decide how each object looks near, far and very far, before you model it. Roblox has three tools: mesh `RenderFidelity`, streaming, and SLIM (cloud-made stand-ins for models that have streamed out).

## Pick a tool per object

| Object | Near | Far | Setting |
|---|---|---|---|
| House, quay, lighthouse | full model | SLIM stand-in | `LevelOfDetail = SLIM`, all parts anchored |
| Parked car or boat as scenery | one model | SLIM stand-in | anchored copy, no scripts |
| Car you drive | body, 4 wheels, interior | body and wheels | `RenderFidelity = Automatic`; hide the interior |
| Rescue boat, ferry | hull, wheelhouse, deck gear | hull and wheelhouse | same; deck gear in its own model |
| Helicopter | body, rotor blades | body, one rotor disc | swap blades for a disc when the rotor is fast |
| Crowd of players | full avatar | SLIM avatar | `Workspace.EnableSLIMAvatars` |

SLIM does **not** cover models that move with physics, are animated, have a Humanoid, change at runtime or are made at runtime. It needs streaming on, a place saved to Roblox and Team Create.

## Triangle targets (starting points, not Roblox limits)

| Object | Near | Far |
|---|---|---|
| Car | 8,000–15,000 | 1,500 |
| Small rescue boat (10–15 m) | 10,000–20,000 | 2,000 |
| Large rescue vessel (25–35 m) | 25,000–40,000 | 4,000 |
| Helicopter | 15,000–25,000 | 2,500 |
| House with no interior | 3,000–8,000 | SLIM |

Keep each MeshPart under 20,000 triangles; `blender/devos_asset.py` warns above that.

## Hide details on moving vehicles

```lua
-- LocalScript. Tag the interior/deck Model "NearDetail". One loop for all vehicles.
local CollectionService = game:GetService("CollectionService")
local parked: { [Instance]: Instance } = {} -- detail -> its home
while true do
	local eye = workspace.CurrentCamera.CFrame.Position
	for _, detail in CollectionService:GetTagged("NearDetail") do
		local hull = detail.Parent and detail.Parent:FindFirstChild("Hull") :: BasePart?
		if hull then
			local far = (hull.Position - eye).Magnitude > 250
			for _, d in detail:GetDescendants() do
				if d:IsA("BasePart") then d.LocalTransparencyModifier = if far then 1 else 0 end
			end
		end
	end
	task.wait(0.5)
end
```

Changing transparency keeps welds and seats alive. Do not reparent parts of a vehicle that is moving.

## In Blender
Model the far version first: if the silhouette is wrong at 1,500 triangles, detail will not save it. Keep hull, wheelhouse, glass and deck gear as separate objects with clean names. Share one material sheet per fleet.

## Common mistakes
- Turning SLIM on for a car with constraints.
- Deleting distant vehicles on the client while a script still uses them. See [[Vehicles and StreamingEnabled - Atomic Models and Streaming Ahead of the Driver]].
- Judging detail in Studio at 5 studs. Judge from the distance and phone screen the player has.

## How to test
Fly the camera to 100, 300 and 800 studs and take a screenshot of each. Compare draw calls and triangles with **Shift+F2** before and after. **Not tested here**: SLIM needs a published place, and the detail loop has only been read through.

## References
- [SLIM](https://create.roblox.com/docs/en-us/workspace/streaming/slim.md) — official docs · opened 2026-12-28

See also: [[Level of Detail and Model Streaming]] · [[Performance Budgets and Optimization]] · [[Boats Towing and Helicopters]]

Links: [[Engine Guides MOC]] · [[00 Home]]
