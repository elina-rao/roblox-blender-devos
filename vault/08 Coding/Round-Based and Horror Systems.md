---
title: Round-Based and Horror Systems
date: 2026-12-28
tags: [coding]
status: untested
---

# Round-Based and Horror Systems

A server loop moves the match through intermission, round and results. Roles are picked on the server and told only to who should know.

Code blocks marked `check: run` were run with the `luau` command-line tool. Nothing here was run in Studio.

## When to use
Murder-mystery, survival, escape and chase games.

## Core rules
1. One state machine on the server. Clients read the state and the end time (`workspace:GetServerTimeNow()`), they do not count their own.
2. Send a secret role with `FireClient` to that player only. Never put it in an attribute on the character.
3. A player who leaves or dies must not freeze the round: check the end conditions after every change.
4. Clean up everything the round created (a single `Folder` or a janitor).
5. For chasers, recompute a path a few times a second, not every frame, and give a short grace time before a kill.

## Code: roles and end condition
```luau
--!strict
-- check: run
local function assignRoles(ids: { number }, random: (number) -> number): { [number]: string }
	local pool = table.clone(ids)
	for i = #pool, 2, -1 do
		local j = random(i)
		pool[i], pool[j] = pool[j], pool[i]
	end
	local roles = {}
	for i, id in pool do
		roles[id] = if i == 1 then "hunter" else "runner"
	end
	return roles
end

local function winner(roles: { [number]: string }, alive: { [number]: boolean }, timeLeft: number): string?
	local hunters, runners = 0, 0
	for id, role in roles do
		if alive[id] then
			if role == "hunter" then
				hunters += 1
			else
				runners += 1
			end
		end
	end
	if hunters == 0 then
		return "runners"
	end
	if runners == 0 then
		return "hunter"
	end
	return if timeLeft <= 0 then "runners" else nil
end

local roles = assignRoles({ 1, 2, 3 }, function(n)
	return n
end)
assert(roles[1] == "hunter" and roles[2] == "runner")
assert(winner(roles, { [1] = true, [2] = true }, 30) == nil)
assert(winner(roles, { [1] = true }, 30) == "hunter")
assert(winner(roles, { [2] = true }, 30) == "runners")
```

In the game pass `function(n) return Random.new():NextInteger(1, n) end` (keep one `Random` object).

## Common mistakes
- `while task.wait(1)` loops that keep running after the round ended.
- Late joiners spawned into the arena. Send them to the lobby.
- A chaser that is faster than a sprinting player with no way to break line of sight.

## How to test
Start with 2 and with maximum players. Leave as the hunter. Die on the last second. Join during a round.

## See also

[[Genre Playbook - Horror and Story]] · [[Pathfinding]] · [[NPC Crossings with Pathfinding Links]]

## Mentioned in

- [[Combat and Ability Animations]]
- [[Evade]]
- [[Murder Mystery 2]]
- [[VFX of Top Games]]
- [[Violence District]]

Links: [[Coding MOC]] · [[00 Home]]
