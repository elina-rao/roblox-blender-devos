---
title: Fishing Systems
date: 2026-12-28
tags: [coding]
status: untested
---

# Fishing Systems

Cast, wait, bite, reel. The server rolls the fish and the timings; the client only shows them and sends input.

Code blocks marked `check: run` were run with the `luau` command-line tool. Nothing here was run in Studio.

## When to use
Fishing minigames, and any wait-then-react loop (digging, mining, fire hose pressure).

## Core rules
1. States: `idle` → `waiting` → `biting` → `reeling` → `idle`. The server holds the state per player.
2. The server picks the fish and the bite time. Never accept a fish name from the client.
3. Check the cast point: near the player and over water (raycast on the server).
4. Reel input is rate limited. The server decides success from its own progress value.

## Code: the state step
```luau
--!strict
-- check: run
type State = "idle" | "waiting" | "biting" | "reeling"
type Line = { state: State, since: number, progress: number }

local BITE_WINDOW = 1.2 -- seconds to react
local PULLS_NEEDED = 5

local function step(line: Line, action: string, now: number, biteAt: number): (Line, string?)
	if action == "cast" and line.state == "idle" then
		return { state = "waiting", since = now, progress = 0 }, nil
	end
	if action == "tick" and line.state == "waiting" and now >= biteAt then
		return { state = "biting", since = now, progress = 0 }, "bite"
	end
	if action == "tick" and line.state == "biting" and now - line.since > BITE_WINDOW then
		return { state = "idle", since = now, progress = 0 }, "lost"
	end
	if action == "pull" and (line.state == "biting" or line.state == "reeling") then
		local progress = line.progress + 1
		if progress >= PULLS_NEEDED then
			return { state = "idle", since = now, progress = 0 }, "caught"
		end
		return { state = "reeling", since = now, progress = progress }, nil
	end
	return line, nil -- anything else is ignored
end

local line: Line = { state = "idle", since = 0, progress = 0 }
local event: string? = nil
line = step(line, "cast", 0, 3)
line, event = step(line, "pull", 1, 3) -- too early: ignored
assert(line.state == "waiting" and event == nil)
line, event = step(line, "tick", 3, 3)
assert(event == "bite")
for i = 1, 5 do
	line, event = step(line, "pull", 3 + i * 0.1, 3)
end
assert(event == "caught" and line.state == "idle")
```

## Common mistakes
- Bite timing on the client, so a script catches every fish instantly.
- No end for `reeling`: add a time limit or line tension in your game.
- Selling fish with a price sent by the client.

## How to test
Play with two clients. Fire the pull remote in a loop: it must not beat the rate limit. Leave while a fish is biting and join again.

Catch odds sold for Robux are a paid random item: see [[Pet Egg and Gacha Systems]].

## See also

[[Fisch]] · [[Fish It]] · [[Networking and Remotes]] · [[Data Saving and Player Profiles]]

## Mentioned in

- [[Fisch]]
- [[Fish It]]
- [[Swim and Other Movement]]
- [[VFX of Top Games]]

Links: [[Coding MOC]] · [[00 Home]]
