---
title: Steal and Base Systems
date: 2026-12-28
tags: [coding]
status: untested
---

# Steal and Base Systems

Plots, items that earn money, and carrying another player's item home. Ownership changes only on the server, in one place.

Code blocks marked `check: run` were run with the `luau` command-line tool. Nothing here was run in Studio.

## When to use
Steal-and-collect tycoons and any base that can be raided.

## Core rules
1. An item has one state: `on base`, `carried`, or `gone`. One function moves it between states.
2. Stealing starts with a server check: distance, lock is off, carrier has free hands.
3. The owner keeps the item until the thief reaches their own base. Death, reset or leave returns it.
4. Never save the carried item to the thief.
5. Offline earnings: `rate * min(now - leftAt, cap)`, computed once on join, with server time.

## Code: offline earnings and delivery
```luau
--!strict
-- check: run
local CAP = 8 * 60 * 60

local function offline(rate: number, leftAt: number, now: number): number
	return math.floor(rate * math.clamp(now - leftAt, 0, CAP))
end

type Item = { owner: number, carrier: number? }

local function take(item: Item, thief: number, locked: boolean): boolean
	if locked or item.carrier ~= nil or item.owner == thief then
		return false
	end
	item.carrier = thief
	return true
end

local function finish(item: Item, delivered: boolean)
	local carrier = item.carrier
	if carrier and delivered then
		item.owner = carrier
	end
	item.carrier = nil
end

assert(offline(2, 0, 10) == 20 and offline(2, 0, 10 ^ 9) == 2 * CAP and offline(2, 50, 10) == 0)
local item: Item = { owner = 1 }
assert(take(item, 2, false))
assert(not take(item, 3, false))
finish(item, false) -- thief died
assert(item.owner == 1)
assert(take(item, 2, false))
finish(item, true)
assert(item.owner == 2)
```

## Common mistakes
- Two thieves taking one item in the same frame because the check and the change are split by a yield.
- Saving the two profiles at different times, so a leave duplicates the item. See [[Trading Systems]].
- Trusting the client's position for delivery. Use `ProximityPrompt` or a server zone check, plus a speed check.

## How to test
Two clients: steal, then make the thief reset, the owner leave and the thief leave, one at a time. Count the items after each.

## See also

[[Steal and Collect Tycoon Formula]] · [[Steal An Egg]] · [[Data Saving and Player Profiles]]

## Mentioned in

- [[00 Home]]
- [[Game Design MOC]]
- [[Steal An Egg]]
- [[Steal and Collect Tycoon Formula]]
- [[Swim and Other Movement]]

Links: [[Coding MOC]] · [[00 Home]]
