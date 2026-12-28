---
title: Player Arrival and Presence
date: 2026-12-28
tags: [engine, players, onboarding]
status: verified
---

# Player Arrival and Presence

Start a player's game when their device is really ready, not when `PlayerAdded` fires. `Player.Presence` tells the server when loading and any pre-roll ad are over.

## When to use it
Round joins, spawn protection, timers, intro cutscenes, first-session analytics. Everything that would be unfair or invisible behind a loading screen.

## How
1. On the server, check `player.Presence` in `PlayerAdded`. It may already be `Connected`.
2. If not, wait for `GetPropertyChangedSignal("Presence")`.
3. Load data in `PlayerAdded` as before. Only *gameplay* waits.

```lua
local Arrival = require(ReplicatedStorage.Shared.Kit.Arrival)
Players.PlayerAdded:Connect(function(player)
	loadProfile(player) -- starts at once
	Arrival.whenReady(player, function()
		startFirstCall(player) -- the timer starts when they can see it
	end)
end)
```

Module: `roblox-template/src/shared/Kit/Arrival.luau`.

## Common mistakes
- Only listening for the change. If the player is already connected, nothing ever fires.
- Giving spawn invincibility to cover loading time. Hold the spawn instead.
- Waiting for ever. A player who leaves while loading must drop the connection; the module does that.

## How to test
Play in Studio: the callback runs once. Then add `task.wait(5)` before `whenReady`; it must still run. **Tested 2026-12-28** in Studio 0.751 (one client). Not tested with a real pre-roll ad.

## References
- [Roblox best practices list](https://create.roblox.com/docs/best-practices.json) — official docs · Presence entry dated 2026-12-14

See also: [[Onboarding and First Session]]

Links: [[Engine Guides MOC]] · [[00 Home]]
