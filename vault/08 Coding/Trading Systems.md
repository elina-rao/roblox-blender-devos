---
title: Trading Systems
date: 2026-12-28
tags: [coding]
status: untested
---

# Trading Systems

A trade changes two players' data. Lock both offers, confirm twice, swap in one step that cannot half happen.

Code blocks marked `check: run` were run with the `luau` command-line tool. Nothing here was run in Studio.

## When to use
Player-to-player item trades. Not needed if gifting or a server shop solves the need.

## Core rules
1. The server holds both offers. Items are named by unique id, not by name.
2. Any change to an offer clears both confirmations and restarts a short countdown.
3. Check ownership again at the moment of the swap.
4. No yield between the check and the swap. Save both players and record a trade id so a crash can be repaired.
5. Check `PolicyService:GetPolicyInfoForPlayerAsync(player).IsPaidItemTradingAllowed` before paid items can be traded.

## Code: offers and confirmation
```luau
--!strict
-- check: run
type Side = { offer: { string }, confirmed: boolean }

local function setOffer(a: Side, b: Side, offer: { string })
	a.offer = offer
	a.confirmed, b.confirmed = false, false
end

local function swap(bagA: { [string]: boolean }, bagB: { [string]: boolean }, a: Side, b: Side): boolean
	if not (a.confirmed and b.confirmed) then
		return false
	end
	for _, side in { { bagA, a.offer }, { bagB, b.offer } } do
		local bag = side[1] :: { [string]: boolean }
		local seen = {}
		for _, id in side[2] :: { string } do
			if not bag[id] or seen[id] then
				return false
			end
			seen[id] = true
		end
	end
	for _, id in a.offer do
		bagA[id], bagB[id] = nil, true
	end
	for _, id in b.offer do
		bagB[id], bagA[id] = nil, true
	end
	a.confirmed, b.confirmed = false, false
	return true
end

local bagA, bagB = { sword = true }, { pet = true }
local a: Side, b: Side = { offer = {}, confirmed = false }, { offer = {}, confirmed = false }
setOffer(a, b, { "sword", "sword" })
setOffer(b, a, { "pet" })
a.confirmed, b.confirmed = true, true
assert(not swap(bagA, bagB, a, b)) -- same item twice
setOffer(a, b, { "sword" })
assert(not b.confirmed)
a.confirmed, b.confirmed = true, true
assert(swap(bagA, bagB, a, b) and bagA.pet and bagB.sword and not bagA.sword)
assert(not swap(bagA, bagB, a, b)) -- cannot run twice
```

## Common mistakes
- One confirm button that stays on after the other side swaps in a cheaper item.
- Saving only one of the two players.
- Allowing a trade while either profile is still loading or saving on leave.

## How to test
Change the offer during the countdown. Leave at the moment of the swap. Fire the confirm remote many times. Count every item id across both players afterwards.

## See also

[[Trading Systems Without Duplication]] · [[Player-Driven Trading Economies]] · [[Inventory Trading and Collection UI]]

## Mentioned in

- [[Adopt Me]]
- [[Blox Fruits]]
- [[Game Design MOC]]
- [[Inventory Trading and Collection UI]]
- [[Murder Mystery 2]]
- [[Pet Simulator 99]]
- [[Social Features and Multiplayer Hooks]]

Links: [[Coding MOC]] · [[00 Home]]
