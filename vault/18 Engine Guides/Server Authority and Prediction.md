---
title: Server Authority and Prediction
date: 2026-12-28
tags: [engine, networking, security]
status: researched
---

# Server Authority and Prediction

With server authority the server runs the real game, and each client predicts its own input so it still feels instant. If the guess was wrong, the client rolls back. It stops speed and fly hacks for default characters without your own checks.

## When to use it
Competitive movement, vehicles that crash into each other, sports. For a slow roleplay game with menus and jobs it adds work and little gain: normal remotes with server checks are enough. Decide early, because it changes how all movement code is written.

## How
1. A person sets `Workspace.AuthorityMode` to **Server** in Properties. Studio then offers to turn on what it needs.
2. Put the simulation in one ModuleScript in `ReplicatedStorage`. Require it from a server Script *and* a LocalScript.
3. Bind it with `RunService:BindToSimulation`. Keep all state in attributes.
4. Read input with `InputAction:GetState()`, not `UserInputService` events.
5. Play sound and effects in `RenderStepped`, never inside the simulation.

```lua
local Boost = {}
function Boost.start(player: Player, action: InputAction, root: BasePart)
	return RunService:BindToSimulation(function(dt)
		local fuel = player:GetAttribute("Fuel") or 0
		if action:GetState() and fuel > 0 then
			player:SetAttribute("Fuel", math.max(0, fuel - dt))
			root:ApplyImpulse(root.CFrame.LookVector * root.AssemblyMass * 40 * dt)
		end
	end)
end
return Boost
```

## Common mistakes
- State in a local variable. It is not rolled back, so client and server drift apart. Use attributes.
- `os.clock()` or `math.random()` inside the simulation. Use `time()` and a seed kept in an attribute.
- Sounds that play twice: the step ran again during a rollback. `RunService:IsResimulating()` tells you, but moving effects out is cleaner.
- `SetNetworkOwner` as anti-cheat at the same time.

## How to test
Two clients with the network simulator at 150 ms. Block a player on the server while they walk and watch the correction. **Not tested here**: the property can only be set by a person.

## References
- [Server authority](https://create.roblox.com/docs/en-us/projects/server-authority.md) — official docs · opened 2026-12-28
- [Roblox best practices list](https://create.roblox.com/docs/best-practices.json) — official docs · entry dated 2026-07-09

See also: [[Networking and Remotes]] · [[Security and Anti-Exploit]]

Links: [[Engine Guides MOC]] · [[00 Home]]
