---
title: Matchmaking Parties and Match Servers
date: 2026-12-28
tags: [engine, matchmaking, social]
status: researched
---

# Matchmaking Parties and Match Servers

Three separate things: *matchmaking* picks which public server a player lands in, *parties* keep friends together, and *reserved servers* hold a private match.

## When to use which

| Goal | Use |
|---|---|
| Friends land on the same team | `Player.PartyId` |
| New players meet new players | a custom matchmaking signal |
| A 10-minute mission for one crew | reserved server and teleport |
| One city, everybody together | nothing: the default is right |

## Keep a party together

```lua
local function teamFor(player: Player): Team
	if player.PartyId ~= "" then
		for _, other in SocialService:GetPlayersByPartyId(player.PartyId) do
			if other ~= player and other.Team then return other.Team end
		end
	end
	return smallestTeam()
end
```

Read `PartyId` on the server. It is `""` outside a party. Teleport a party in **one** `TeleportAsync` call with all members, or they can be split.

## Tune matchmaking
**Creator Dashboard → your game → Configurations → Custom matchmaking**. Change weights of Roblox's signals, or add your own from a player attribute. Preview with mock servers before you save. Change one weight at a time and compare a week of data.

## Common mistakes
- Strict skill matching in a small game: players land in empty servers.
- `TeleportPartyAsync`, which is deprecated.
- No plan for a failed teleport. Listen to `TeleportInitFailed` and tell the player.

## How to test
Studio's *Party Simulator* with a Server & Clients test. Teleports only work in a published place. **Not tested here.**

## References
- [Customize matchmaking](https://create.roblox.com/docs/en-us/matchmaking/customize-matchmaking.md) — official docs · opened 2026-12-28
- [Roblox best practices list](https://create.roblox.com/docs/best-practices.json) — official docs · party entry

See also: [[Social Features and Multiplayer Hooks]]

Links: [[Engine Guides MOC]] · [[00 Home]]
