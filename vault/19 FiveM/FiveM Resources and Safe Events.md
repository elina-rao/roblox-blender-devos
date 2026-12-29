---
title: FiveM Resources and Safe Events
date: 2026-12-28
tags: [fivem, lua, security]
status: researched
---

# FiveM Resources and Safe Events

A FiveM server is a set of *resources*: folders with a manifest and Lua, JavaScript or C# scripts. The client can be cheated, so every server event must check everything itself.

## A small resource

```lua
-- fxmanifest.lua   (Lua 5.4 is always used now; lua54 'yes' is no longer needed)
fx_version 'cerulean'
game 'gta5'
shared_script 'config.lua'
client_script 'client.lua'
server_script 'server.lua'
```

```lua
-- server.lua: treat a patient. The client only says who.
local last = {}
RegisterNetEvent('rescue:treat', function(target)
	local src = source
	if type(target) ~= 'number' or target % 1 ~= 0 or target < 1 or target == src then return end
	if last[src] and GetGameTimer() - last[src] < 3000 then return end
	last[src] = GetGameTimer()
	if not IsOnDuty(src, 'ambulance') then return end -- your framework's server-side check
	local me, them = GetPlayerPed(src), GetPlayerPed(target)
	if me == 0 or them == 0 or #(GetEntityCoords(me) - GetEntityCoords(them)) > 3.0 then return end
	Heal(target)
end)
AddEventHandler('playerDropped', function() last[source] = nil end)
```

## Rules
- `RegisterNetEvent` opens an event to clients. `AddEventHandler` alone does not. Use the second for events inside the server.
- Never accept an item, an amount or a price from the client. Accept *what they want to do*.
- Copy `source` to a local before any `Wait`.
- State bags: `Entity(veh).state.siren = true` on the server reaches clients. Set `sv_stateBagStrictMode true` so that only the server can write. Set whole keys; `state.x.y = 1` does not replicate.
- NUI: a callback must always answer with `cb(...)`, or the page hangs. Use `https://` addresses. Check the data again on the server.
- Look at `resmon` with the resource idle. Loops with `Wait(0)` belong only near something the player can use.

## Common mistakes
- Client-side job checks only.
- SQL built with `..`. Use parameters.
- Installing leaked or "free premium" resources. They often hold a back door.

## How to test
From a second client, trigger the event with a wrong target, from far away, off duty and ten times a second. Nothing may happen.

The rules above were run with stand-ins for the FiveM functions: wrong values, too far away, off duty, ten quick calls, and leaving the server. The full resource and its test are in the repository, in `docs/examples/fivem-treat/`. **Not run on a FiveM server.** For an audit there is an installed skill, `fivem-security-audit`.

## References
- [Secure your events](https://docs.fivem.net/docs/developers/server-security/) — official docs · opened 2026-12-28
- [State bags](https://docs.fivem.net/docs/scripting-manual/networking/state-bags/) — official docs · opened 2026-12-28
- [NUI callbacks](https://docs.fivem.net/docs/scripting-manual/nui-development/nui-callbacks/) — official docs · opened 2026-12-28
- [Resource manifest](https://docs.fivem.net/docs/scripting-reference/resource-manifest/) — official docs

Links: [[FiveM MOC]] · [[00 Home]]
