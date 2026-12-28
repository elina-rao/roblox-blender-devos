---
title: Tower Defense Systems
date: 2026-12-28
tags: [coding]
status: untested
---

# Tower Defense Systems

Server owns enemies, waves and money. Enemies are numbers on the server (distance along a path); clients only draw them.

Code blocks marked `check: run` were run with the `luau` command-line tool. Nothing here was run in Studio.

## When to use
Any game where units are placed to stop waves that walk a path.

## Core rules
1. Keep an enemy as `{ distance, speed, hp }`. Do not move server parts for hundreds of enemies.
2. Waves are data (a table), not code.
3. The client asks to place a unit. The server checks: owns the unit, enough money, spot is in the build area, not on the path, not overlapping, under the unit limit.
4. Target on a fixed tick (about 10 times a second), not every frame.

## Code: path position and targeting
```luau
--!strict
-- check: run
local function pointAt(points: { { x: number, z: number } }, distance: number): (number, number)
	for i = 1, #points - 1 do
		local a, b = points[i], points[i + 1]
		local length = math.sqrt((b.x - a.x) ^ 2 + (b.z - a.z) ^ 2)
		if distance <= length and length > 0 then
			local t = distance / length
			return a.x + (b.x - a.x) * t, a.z + (b.z - a.z) * t
		end
		distance -= length
	end
	return points[#points].x, points[#points].z
end

type Enemy = { distance: number, hp: number }

-- "First" targeting: the living enemy in range that is furthest along the path.
local function pickFirst(enemies: { Enemy }, points: { { x: number, z: number } }, x: number, z: number, range: number): Enemy?
	local best: Enemy? = nil
	for _, enemy in enemies do
		local ex, ez = pointAt(points, enemy.distance)
		if enemy.hp > 0 and (ex - x) ^ 2 + (ez - z) ^ 2 <= range * range then
			if best == nil or enemy.distance > best.distance then
				best = enemy
			end
		end
	end
	return best
end

local path = { { x = 0, z = 0 }, { x = 10, z = 0 }, { x = 10, z = 10 } }
local x, z = pointAt(path, 15)
assert(x == 10 and z == 5)
local far = pickFirst({ { distance = 2, hp = 5 }, { distance = 8, hp = 5 }, { distance = 19, hp = 0 } }, path, 5, 0, 6)
assert(far ~= nil and far.distance == 8)
```

## Common mistakes
- A Humanoid per enemy. It is far too expensive for waves.
- The client says which enemy was hit or how much money it earned.
- Upgrade costs and damage written inside scripts instead of one data module.

## How to test
Run one wave with 200 enemies and read server time in the MicroProfiler. Send a place request with a spot on the path, with no money and with a unit you do not own: all three must be refused.

## See also

[[Tower Defense Waves and Placement End to End]] · [[Case Study - Tower Defense Simulator]] · [[Tower Defense Simulator]]

## Mentioned in

- [[Anime Adventures]]

Links: [[Coding MOC]] · [[00 Home]]
