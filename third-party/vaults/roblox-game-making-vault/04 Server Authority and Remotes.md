---
tags: [roblox, code, security]
---
# Server Authority and Remotes

**The rule:** the client asks, the server decides, everyone else is told.

An exploiter controls their own client completely. They can fire any remote, with any values, as fast as they like.

## What may a request contain?
| Fine to send | Never trust from a client |
|---|---|
| "I pressed attack" | Damage dealt |
| "I want to buy item X" | The price, or "I already paid" |
| "I aimed this way" | Which enemies I hit, without a check |
| "I picked option 2" | How much XP or loot I get |

## Check every request
1. **Type:** is it the kind of value you expected?
2. **Sense:** a real number (not NaN or infinity), in range, a known name?
3. **Rate:** is this player asking too often?
4. **State:** alive, not stunned, not already busy, cooldown finished?
5. **Place:** close enough, in the right room?
6. **Ownership:** do they have this item?

Then act, and tell the client the result, **including a refusal**. If the server silently refuses, the client keeps playing a swing that can never hit, and it feels like a bug.

## A small gate for remotes
Tested outside Studio.

```luau
-- logic-test: gate
local Gate = {}
Gate.__index = Gate

-- rate: requests given back per second. burst: how many can be saved up.
function Gate.new(rate: number, burst: number)
	return setmetatable({ rate = rate, burst = burst, seen = {} }, Gate)
end

function Gate:allow(key, now: number): boolean
	local s = self.seen[key]
	if not s then
		s = { left = self.burst, at = now }
		self.seen[key] = s
	end
	s.left = math.min(self.burst, s.left + (now - s.at) * self.rate)
	s.at = now
	if s.left < 1 then
		return false
	end
	s.left -= 1
	return true
end

function Gate:forget(key)
	self.seen[key] = nil
end

-- A real number inside a range. NaN is the only value not equal to itself.
function Gate.number(v, low: number, high: number): boolean
	return type(v) == "number" and v == v and v >= low and v <= high
end

return Gate
```

Using it on the server:

```luau
-- syntax-check
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Gate = require(script.Parent.Gate)
local request = ReplicatedStorage.Request :: RemoteEvent
local gate = Gate.new(12, 20)
local handlers = {}

function handlers.UseItem(player: Player, slot)
	if not Gate.number(slot, 1, 6) or slot % 1 ~= 0 then
		return
	end
	-- look the item up on the server, check state, then act
end

request.OnServerEvent:Connect(function(player, action, ...)
	if not gate:allow(player, os.clock()) then
		return
	end
	local handler = type(action) == "string" and handlers[action]
	if handler then
		handler(player, ...)
	end
end)

Players.PlayerRemoving:Connect(function(player)
	gate:forget(player)
end)
```

## Traps
- **Double spending.** If a function checks your coins, then waits, then takes them, two requests can both pass the check. Take first, or don't wait in between.
- **Teleport by position.** Never accept "I am here now". Ask for an action and work out the position yourself.
- **Prompts are not a guard.** Roblox warns that exploiters can fire ProximityPrompt events from a distance and ignore its settings. Check distance again on the server. See [[09 NPCs and Interactions]].
- **Rerolls.** Roll random rewards on the server and store the result before showing it, so leaving and rejoining can't get a new roll.
- **Names clash.** A ModuleScript and a RemoteEvent with the same name in one folder will confuse `WaitForChild`. Name them differently.
- **BindableFunctions strip metatables.** Return plain values through them.

## Roblox's built-in Server Authority
In 2026 Roblox released a mode where the server runs the game and the client predicts ahead, then corrects itself if it was wrong. It is worth looking at for a **new** competitive game. It switches several engine settings on together, so changing an existing game to it is a project of its own. You still have to check what a request means.

- [Server authority model](https://create.roblox.com/docs/projects/server-authority)
- [Full release announcement](https://devforum.roblox.com/t/full-release-ship-fair-and-competitive-games-with-server-authority/4727993)
- [Securing the client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary)

Next: [[05 Saving Player Data]] · [[07 Combat on the Server]]
