---
title: Code Performance and Optimization
date: 2026-12-28
tags: [coding]
status: untested
---

# Code Performance and Optimization

Measure, fix the biggest cost, measure again. Most lag is rendering, physics or replication, not Luau.

Code blocks marked `check: run` were run with the `luau` command-line tool. Nothing here was run in Studio.

## When to use
When the frame rate or server heartbeat is bad, or before a release on a low-end phone.

## Order of work
1. MicroProfiler (`Ctrl+F6` in play) and the Developer Console (`F9`): find the biggest bar or the growing memory.
2. Do the work less often: events instead of polling, a 10 Hz tick instead of every frame.
3. Do less work: spatial grid instead of checking everything against everything.
4. Only then tune Luau. Parallel Luau and `--!native` are for heavy maths that you measured.

## Code: fixed tick and object pool
```luau
--!strict
-- check: run
local function makeTicker(interval: number, run: () -> ()): (number) -> ()
	local elapsed = 0
	return function(dt: number)
		elapsed += dt
		if elapsed >= interval then
			elapsed %= interval -- one run after a lag spike, not a burst
			run()
		end
	end
end

local function makePool<T>(create: () -> T)
	local free: { T } = {}
	return {
		take = function(): T
			return table.remove(free) or create()
		end,
		give = function(item: T)
			table.insert(free, item)
		end,
	}
end

local runs, made = 0, 0
local tick = makeTicker(0.1, function()
	runs += 1
end)
tick(0.05)
tick(0.06)
tick(1.0)
assert(runs == 2)
local pool = makePool(function()
	made += 1
	return made
end)
local first = pool.take()
pool.give(first)
assert(pool.take() == first and made == 1)
```

Connect the ticker with `RunService.Heartbeat:Connect(tick)`. Connect once, and disconnect when the system ends.

## Common mistakes
- Guessing instead of measuring.
- Connections made on every respawn and never disconnected.
- Tables keyed by `Player` that are not cleared on `PlayerRemoving`.
- Creating and destroying many parts or sounds per second.

## How to test
Record the same scene before and after on the weakest device you support. Watch memory over ten minutes of play with players joining and leaving.

## See also

[[Luau Performance and Native Codegen]] · [[Luau Performance Patterns with Benchmarks]] · [[Performance Audit Checklist]]

## Mentioned in

- [[Animation Implementation in Luau]]
- [[Audio Implementation in Luau]]
- [[Performance Budgets and Optimization]]
- [[Social Features and Multiplayer Hooks]]
- [[VFX Fundamentals]]
- [[What Every Roblox Game Needs]]

Links: [[Coding MOC]] · [[00 Home]]
