---
title: Pet Egg and Gacha Systems
date: 2026-12-28
tags: [coding]
status: untested
---

# Pet Egg and Gacha Systems

The server rolls from a weighted table, takes the price and gives the item in one step. Paid random items have policy rules.

Code blocks marked `check: run` were run with the `luau` command-line tool. Nothing here was run in Studio.

## When to use
Eggs, crates, packs, spins and any random reward.

## Core rules
1. Roll on the server with `Random.new()`. The client only gets the result and plays the hatch.
2. Charge and grant without a yield between them.
3. If it can be bought with Robux, or with currency bought with Robux: show the real odds before purchase and check `PolicyService` `ArePaidRandomItemsRestricted`. Check the current Roblox rules before release.
4. Pity: count pulls without the rare tier and force it at the limit. The shown odds must match what really happens.

## Code: weighted roll with pity
```luau
--!strict
-- check: run
type Entry = { name: string, weight: number, rare: boolean? }

local function roll(entries: { Entry }, r: number): Entry -- r in [0, 1)
	local total = 0
	for _, e in entries do
		total += e.weight
	end
	local at = r * total
	for _, e in entries do
		at -= e.weight
		if at < 0 then
			return e
		end
	end
	return entries[#entries]
end

local function pull(entries: { Entry }, pity: number, limit: number, r: number): (Entry, number)
	local pool = entries
	if pity + 1 >= limit then
		pool = {}
		for _, e in entries do
			if e.rare then
				table.insert(pool, e)
			end
		end
	end
	local result = roll(pool, r)
	return result, if result.rare then 0 else pity + 1
end

local egg: { Entry } = { { name = "cat", weight = 90 }, { name = "owl", weight = 9 }, { name = "drake", weight = 1, rare = true } }
assert(roll(egg, 0).name == "cat" and roll(egg, 0.95).name == "owl" and roll(egg, 0.999).name == "drake")
local result, pity = pull(egg, 9, 10, 0)
assert(result.name == "drake" and pity == 0)
result, pity = pull(egg, 0, 10, 0)
assert(result.name == "cat" and pity == 1)
```

In the game pass `random:NextNumber()` as `r`.

## Common mistakes
- Luck multipliers that change the odds but not the numbers on screen.
- Rolling before the payment is confirmed. Grant from `ProcessReceipt`.
- Inventory that stores display names, so two copies cannot be told apart.

## How to test
Roll 100,000 times in a test and compare each share with the shown odds. Test a restricted account path by forcing the policy flag in your own code.

## See also

[[Paid Random Items]] · [[Paid Random Items and Odds Disclosure in Practice]] · [[Developer Products and ProcessReceipt]] · [[Reward and Rarity VFX]]

## Mentioned in

- [[Adopt Me]]
- [[Anime Adventures]]
- [[Characters Pets and Creatures]]
- [[Cutscenes and Camera Work]]
- [[Game Design MOC]]
- [[Grow a Garden]]
- [[Pet Simulator 99]]
- [[Sols RNG]]
- [[Steal An Egg]]
- [[Steal and Collect Tycoon Formula]]
- [[VFX of Top Games]]

Links: [[Coding MOC]] · [[00 Home]]
