---
title: Player-Written Text on Signs and Names
date: 2026-12-28
tags: [engine, moderation, text, safety]
status: verified
---

# Player-Written Text on Signs and Names

Boat names, shop signs, MDT notes and character names are player text outside chat. Each must go through Roblox's text filter on the server before anyone else sees it.

## How
1. The client sends the raw text once, when the player presses *Save*.
2. The server checks type and length, then filters.
3. Show the filtered result. On failure show nothing, never the raw text.
4. Store the raw text privately and filter it again when the owner joins, because filter rules change.

```lua
local SignText = require(ReplicatedStorage.Shared.Kit.SignText) -- call it from the server only
renameBoat.OnServerEvent:Connect(function(player, wanted)
	local text, why = SignText.submit(player, wanted, 24)
	if text then boatOf(player):SetAttribute("BoatName", text) else tell(player, why) end
end)
Players.PlayerRemoving:Connect(SignText.forget)
```

Module: `roblox-template/src/shared/Kit/SignText.luau`. It uses `GetNonChatStringForBroadcastAsync` and allows one submission per player per 60 seconds, as Roblox asks.

## Common mistakes
- Filtering while the player types. That spends the limit and shows half words.
- Counting bytes: `Å` is two bytes. Use `utf8.len`.
- Using filtered text as a key. `####` then matches everybody.
- Free text where a list would do. "Reason: speeding" as a menu needs no filter.

## How to test
Studio does not filter like the live game, so test the paths: valid text, a number, too long, twice in a minute. **Tested 2026-12-28**: all four behave. Real filtering needs a published place.

## References
- [Roblox best practices list](https://create.roblox.com/docs/best-practices.json) — official docs · non-chat text entry dated 2026-11-19

See also: [[MDT and Dispatch]] · [[Character and Identity Systems]]

Links: [[Engine Guides MOC]] · [[00 Home]]
