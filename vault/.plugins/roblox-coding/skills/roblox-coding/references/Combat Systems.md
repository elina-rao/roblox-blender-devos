---
title: Combat Systems
date: 2026-12-28
tags: [coding]
status: untested
---

# Combat Systems

The client shows the attack at once; the server decides if it hit. Timing, range and state are server facts.

Code blocks marked `check: run` were run with the `luau` command-line tool. Nothing here was run in Studio.

## When to use
Melee combos, abilities and ranged weapons.

## Core rules
1. The client sends intent (`swing`, `cast`), never damage or a list of victims you accept as true.
2. The server checks cooldown, stun, alive, range and facing. Give range a small margin for delay.
3. States (idle, attacking, stunned, blocking) are one value, changed in one place.
4. One swing hits each target once.
5. Effects and sound play on the client; health changes on the server.

## Code: validate a swing
```luau
--!strict
-- check: run
type Fighter = { x: number, z: number, lookX: number, lookZ: number, readyAt: number, stunnedUntil: number }

local REACH, MARGIN, COOLDOWN = 7, 2, 0.4

local function canSwing(f: Fighter, now: number): boolean
	return now >= f.readyAt and now >= f.stunnedUntil
end

local function inReach(f: Fighter, x: number, z: number): boolean
	local dx, dz = x - f.x, z - f.z
	local distance = math.sqrt(dx * dx + dz * dz)
	if distance > REACH + MARGIN then
		return false
	end
	return distance < 2 or (dx * f.lookX + dz * f.lookZ) / distance > 0.3
end

local function swing(f: Fighter, targets: { { id: number, x: number, z: number } }, now: number): { number }
	local hits = {}
	if canSwing(f, now) then
		f.readyAt = now + COOLDOWN
		for _, target in targets do
			if inReach(f, target.x, target.z) then
				table.insert(hits, target.id)
			end
		end
	end
	return hits
end

local f: Fighter = { x = 0, z = 0, lookX = 0, lookZ = 1, readyAt = 0, stunnedUntil = 0 }
local targets = { { id = 1, x = 0, z = 5 }, { id = 2, x = 0, z = -5 }, { id = 3, x = 0, z = 30 } }
local hits = swing(f, targets, 1)
assert(#hits == 1 and hits[1] == 1)
assert(#swing(f, targets, 1.1) == 0) -- cooldown
```

In the game build `targets` from the server's own character positions and add a raycast so walls block hits.

## Common mistakes
- `Touched` as the only hit test.
- Client hit reports accepted without range and rate checks.
- Stun that never ends because the timer lived in a script that was destroyed.

## How to test
Two clients with added network delay (Studio network settings). Spam the remote. Hit through a wall. Die in the middle of a combo.

## See also

[[Hitboxes and Hit Detection]] · [[Server Authority and Validation]] · [[Combat and Ability VFX]] · [[Server Authority and Prediction]]

## Mentioned in

- [[00 Home]]
- [[Animation Implementation in Luau]]
- [[Animation MOC]]
- [[Blox Fruits]]
- [[Combat and Ability Animations]]
- [[Combat and Impact Sounds]]
- [[Murder Mystery 2]]
- [[Rivals]]
- [[The Strongest Battlegrounds]]

Links: [[Coding MOC]] · [[00 Home]]
