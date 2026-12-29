---
title: Behavior Trees for NPCs
date: 2026-12-29
tags: [coding, npc]
status: untested
---

# Behavior Trees for NPCs

A behavior tree decides what an NPC does now. The most important thing is at the top, and it can interrupt whatever is running below it.

The module and the example below were run with `luau` on 2026-12-29. No NPC in a live place has used it yet.

## When to use it
- An NPC with four or more behaviors that interrupt each other: guards, civilians, patients, animals.
- For two or three states a plain `if` or a state machine is shorter. See [[Round-Based and Horror Systems]].

## Building blocks
| Block | Does |
|---|---|
| `choose` | Tries its children from the top on every tick. The first that does not fail wins |
| `sequence` | Runs its children in order. Stops when one fails. Goes on where it was |
| `condition` | Yes or no |
| `action` | Does something. Returns `"success"`, `"failure"` or `"running"`. Its second function cleans up when it is interrupted |
| `cooldown` | Blocks its child for some seconds after it finished |

`roblox-template/src/shared/Kit/Behavior.luau`

## Example: a harbour guard
```luau
local Behavior = require(Shared.Kit.Behavior)

local function newGuard()
	return Behavior.choose({
		Behavior.sequence({
			Behavior.condition(function(npc) return npc.intruder ~= nil end),
			Behavior.action(chase, stopMoving),
		}),
		Behavior.cooldown(20, Behavior.action(radioCheck)),
		Behavior.action(patrol, stopMoving),
	})
end

local tree = newGuard() -- one tree per NPC
-- on the server, about five times a second:
tree.tick(npc, dt)
```

## Rules
- **One tree per NPC.** The blocks remember where they were. Two NPCs on one tree mix each other up.
- **An action must not wait.** Start the walk, return `"running"`, and look at the result on the next tick.
- **Give every moving action a stop function**, or the NPC keeps walking after it was interrupted.
- Tick 3–10 times a second, and spread NPCs over different frames.
- The server decides. Clients only show it.

## How to test
Drive the tree with a fake NPC table, as in `roblox-template/tests/Kit.spec.luau`: patrol, then see someone, and check that the patrol was stopped exactly there. Then one NPC in Studio, and only then twenty.

## References
- Own work. The idea is common in game AI: [Behavior tree](https://en.wikipedia.org/wiki/Behavior_tree_(artificial_intelligence,_robotics_and_control)) — Wikipedia

See also: [[NPC Crossings with Pathfinding Links]] · [[Code Performance and Optimization]] · [[Combat Systems]]

Links: [[Coding MOC]] · [[00 Home]]
