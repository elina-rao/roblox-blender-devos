---
tags: [combat, races, rerolls, gacha, paid-random-items, policyservice, monetisation, odds, compliance, luau, lune, roblox]
source_confidence: medium (policy rules from the Roblox creator-docs repository, Paid random items page and PolicyService reference, read 2026-11-05; May 2026 clarification via LihFolk V2 "Policy and Age Rules 2026"; reroll prices and rates from the Deepwoken, Blox Fruits, GPO and Type Soul Fandom wikis on 2026-11-05; Shindo Life from a 2026 guide; RerollOdds.luau ran in Lune 0.10.5; PolicyGate and RerollService are strict Luau, untested; not legal advice)
updated: 2026-11-05
---
# Rerolls, Gacha and Policy for Race Systems

> [!tldr]
> - **Any random race, clan or bloodline roll that Robux can reach is a paid random item.** That includes rolls paid with re-roll tokens, spins or currency bought with Robux, and pity counters and luck boosts (probability modifiers). It needs **every outcome with numeric odds before purchase, summing to exactly 100%**, and a server-side path for players whose `ArePaidRandomItemsRestricted` is true **[Docs]**.
> - **No-repeat rerolls change the odds every roll.** Deepwoken can't roll your current aspect, so the odds you should see depend on what you hold. Holding Adret, Capra is **2.13%**, not the listed 1.82%. The docs require odds to be updated when an outcome can't be obtained **[Docs, Measured]**.
> - **The wiki tables don't sum to 100%.** Deepwoken's Pathfinder rates add to **99.83%** and the Vow of Iron rates to **104.11%** **[Derived from Wiki]**. Whatever a game shows must come from the same table the server rolls.
> - **Paid rerolls are expensive in practice.** At 150 Robux a roll, getting a 1.82% aspect while holding a common one takes **about 47 rolls, about 7,000 Robux** on average, which is also exactly the docs' expected-value direct price for restricted players **[Measured]**.
> - **Our model:** races are power-neutral sidegrades ([[Races and Passive Traits in PvP]]). Players **pick** at creation, or roll first and reroll with **earned tokens that Robux can't buy**. If you ever sell anything race-related, sell **a direct, non-random choice or cosmetic variants**, never a paid roll of a stat-bearing race.
> - Implementation: one fail-closed `PolicyGate`, odds shown from the server's own table, rolls decided on the server, and a restricted player's receipt grants the **fixed equivalent, never the roll** ([[Purchases and Receipts for Combat Cosmetics]]).

Labels: **[Docs]** Roblox creator docs · **[LihFolk]** LihFolk Vault V2 · **[Wiki]** · **[Guide]** · **[Measured]** Lune · **[Derived]** our arithmetic · **[Ours]**.

## 1. Five ways to hand out races

| Model | Example | Paid random item? | Fairness | Retention | Our verdict |
|---|---|---|---|---|---|
| **Pick at creation** | Most RPGs; Deepwoken's appearance editor for looks | No | Best | Low (no chase) | Good default if races are sidegrades |
| **Random, earned rerolls only** | GPO race rerolls from Battle Royale and events **[Wiki]**; Type Soul clan rerolls as drops **[Wiki]** | No, if no Robux path reaches the roll | Fine if races are small | Medium | **Our pick** for a lineage flavour |
| **Random, paid rerolls** | Deepwoken 150 R$ (no repeat, keep or revert) **[Wiki]**; Blox Fruits 90 R$ or 3,000 Fragments **[Wiki]** | **Yes** | Poor if races carry power | High | Avoid |
| **Spins with no pity** | Shindo Life: 1-in-X per spin, Robux spins, two bloodline slots **[Guide]** | **Yes** | Worst: the roll is most of the kit | High, resented | Never |
| **Direct purchase of a choice** | (Docs' alternative for restricted players) | No | Paid power if races differ | Low | Only for cosmetic variants |

**Earned-only stays exempt only while it really is earned.** The docs exempt random rewards earned without Robux or paid currency **[Docs]**. The moment the reroll token can be bought, gifted from a paid bundle, or bought with a currency that Robux buys, every roll becomes a paid random item. Keep reroll tokens in their own currency with **no Robux path at all**, and audit the money paths ([[Monetisation in Roblox Combat Games]]).

## 2. The rules, as they apply to race rolls [Docs]

From the Paid random items page and the `PolicyService` reference (creator-docs repository, read 2026-11-05):

| Rule | What it means for a race roll |
|---|---|
| Covered types include capsules, enhancements, combinations and probability modifiers (luck boosts, **pity systems**, rate-up scrolls) | A race reroll is a capsule. A "pity" guarantee or a "lineage luck" boost is a modifier and must be explained numerically, with the shown odds updated while it's active |
| Indirect purchases count: keys, **re-roll tokens**, spin tickets | Robux → token → roll is covered; show odds before the token is spent |
| Show every possible outcome and its numeric odds before purchase, as percentages summing to exactly 100% | One row per race (or per variant if variants are rolled), from the server table |
| Long decimals may be rounded to four or more places below the first non-zero digit, with a disclaimer | "Probabilities are rounded; the total may not equal 100%." |
| A long list may sit behind a labelled "Info" or "Details" control; a bare (i) icon isn't enough | Put a "Details" button on every reroll surface |
| If an outcome can be obtained only once, update the remaining odds for that user | No-repeat rerolls: show the conditional odds for **this** roll |
| `ArePaidRandomItemsRestricted` true: the player can't use paid random generators | Offer an earned path, a fixed disclosed order, a direct purchase priced at expected value, hide or block it, or keep them out of that area |
| `IsPaidItemTradingAllowed` false: no trading paid items or their outcomes | Make races and race-locked items untradeable (Type Soul already blocks trading race accessories across races **[Wiki]**) |
| `GetPolicyInfoForPlayerAsync` can error; wrap it in `pcall` | Treat any error or missing key as restricted (fail closed) **[LihFolk]** |
| May 26, 2026 clarification **[LihFolk, citing the DevForum post]** | Applies worldwide; a bundle containing a random item is a paid random item |

## 3. What the reference games would have to show [Measured, Derived]

`RerollOdds.luau` below turns weights into final odds for the current holder and rolls from the same table (39 checks, chi-square 17.6 on 11 degrees of freedom over 200k rolls, so the rolls match the display).

| Case | Listed | What this roll actually is | Expected cost |
|---|---|---|---|
| Deepwoken Pathfinder, holding Adret, target Capra | 1.82% | **2.13%** (Adret removed from the pool) | 46.9 rolls ≈ **7,033 R$** at 150 R$ |
| Deepwoken Pathfinder, holding Tiran, target Capra | 1.82% | 1.86% | ≈ 8,080 R$ |
| Deepwoken Pathfinder table total | 100% | **99.83%** as listed on the wiki | — |
| Deepwoken Vow of Iron table total | 100% | **104.11%** as listed on the wiki | — |
| Blox Fruits reroll to Rabbit (12.5%) | 12.5% | 12.5% (the wiki doesn't say rerolls exclude the current race) | EV direct price **720 R$** at 90 R$ |
| A 1% mythical clan through a hypothetical 100 R$ roll | 1% | 1% | EV direct price **10,000 R$** |

Lessons:
1. **The wiki numbers are first-roll odds**, as Deepwoken's wiki itself says. A compliant display recalculates for each player and each roll.
2. **Community tables drift.** 104% means at least one row is stale. Never copy a wiki table into a game; derive the display from the roll table.
3. **The expected-value direct price is often absurd** for rare outcomes, which is the LihFolk note's point: for rare results the realistic alternative for restricted players is an earned path, not a 7,000 R$ direct sale **[LihFolk]**.
4. Deepwoken's "keep the new one or revert" choice doesn't remove the randomness: the roll still decides what you're offered.

## 4. Why paid race rolls are a double problem

- **Policy:** they're paid random items, with the disclosure, conditional-odds and restricted-player work above.
- **Power:** if races carry numbers, money buys more tries at power. Players read this as pay-to-win even when the numbers are small; Deepwoken's own wiki has to argue that rarity doesn't make an aspect better **[Wiki]**. The [[Monetisation in Roblox Combat Games]] take/leave list already says: leave rerolls that roll stats.
- **Identity:** a bad roll on a permanent character feels like a bad start. Rerolls sold as the fix teach players that the game's first impression is something to pay away.

**If a team still insists on paid rerolls**, the minimum bar is:
1. Races are sidegrades inside the 5-point budget, and **race numbers and hooks are off in ranked** ([[Normalised PvP Modes]]).
2. Odds UI on every reroll surface, from the server table, conditional for this player, with a labelled "Details" control.
3. One `PolicyGate`, fail closed, checked in the **prompt remote** and again when the charge is spent.
4. Restricted players get the earned token path, and a restricted receipt grants a **Race Choice** (pick any race), never a roll.
5. No pity, luck boosts or bundles around rerolls; each adds disclosure work.
6. Races, rerolls and race items are untradeable.

## 5. Our design [Ours]

- **Creation:** players **pick** from the six races ([[Races and Passive Traits in PvP]]), or press "Surprise me" for a free random pick. Variants (colours) are chosen freely inside each race's range.
- **Lineage tokens:** earned from milestones (first wipe, Power 10, season tiers), never sold, never from a Robux-bought currency. One token = change race at a Shrine, chosen, not rolled. Optional flavour: a token can also be spent on a free random roll with displayed odds (still exempt, since no Robux reaches it).
- **What we sell:** cosmetic race variants (horn shapes, ear fluff, mask patterns) as direct purchases through the existing receipt flow, inside the head envelope and value clamp ([[Cosmetic Monetisation for Combat Games]]).
- **Respec cost** in the open world: a race change starts a short cooldown (no change while combat-tagged, one change per day) so players can't swap race per fight.

## 6. Code

### RerollOdds (pure; ran in Lune 0.10.5)

```lua
--!strict
-- ReplicatedStorage/Races/RerollOdds.luau: one table drives the displayed odds and the server roll.
export type Entry = { id: string, weight: number }
export type Odd = { id: string, p: number }

local RerollOdds = {}

-- Final-outcome odds for THIS roll. noRepeat removes the current outcome (Deepwoken-style reroll).
function RerollOdds.odds(pool: { Entry }, current: string?, noRepeat: boolean): { Odd }
	local total = 0
	for _, e in pool do
		if e.weight > 0 and not (noRepeat and e.id == current) then
			total += e.weight
		end
	end
	assert(total > 0, "empty pool")
	local out = {}
	for _, e in pool do
		local w = if noRepeat and e.id == current then 0 else math.max(e.weight, 0)
		table.insert(out, { id = e.id, p = w / total })
	end
	return out
end

function RerollOdds.roll(pool: { Entry }, current: string?, noRepeat: boolean, rng: Random): string
	local odds = RerollOdds.odds(pool, current, noRepeat)
	local r, acc = rng:NextNumber(), 0
	for _, o in odds do
		acc += o.p
		if r < acc then
			return o.id
		end
	end
	for i = #odds, 1, -1 do -- float tail: last non-zero outcome
		if odds[i].p > 0 then
			return odds[i].id
		end
	end
	error("unreachable")
end

-- UI percent: 2 decimals, more for tiny values; never shows a non-zero outcome as 0%.
function RerollOdds.format(p: number): string
	if p <= 0 then
		return "0%"
	end
	local pct, places = p * 100, 2
	while places < 8 and tonumber(string.format("%." .. places .. "f", pct)) == 0 do
		places += 1
	end
	return string.format("%." .. places .. "f%%", pct)
end

function RerollOdds.expectedRolls(pool: { Entry }, current: string?, noRepeat: boolean, target: string): number
	for _, o in RerollOdds.odds(pool, current, noRepeat) do
		if o.id == target then
			return if o.p > 0 then 1 / o.p else math.huge
		end
	end
	return math.huge
end

-- Docs' direct-sale rule for restricted players: price per roll / p.
function RerollOdds.directPrice(pricePerRoll: number, p: number): number
	return math.ceil(pricePerRoll / p)
end

return table.freeze(RerollOdds)
```

Tests that passed (excerpt; Lune has no `Random`, so the test passes an object with the same `NextNumber` method):

```lua
local o = RerollOdds.odds(DW, "Adret", true)           -- DW = Deepwoken Pathfinder wiki weights
assert(o[1].p == 0)                                     -- current aspect can't come up
assert(math.abs(sum(o) - 1) < 1e-12)                    -- normalised to exactly 100%
assert(RerollOdds.format(0.0000004) ~= "0.00%")         -- prints "0.00004%"
-- 200k rolls never return Adret; chi-square 17.56 < 31.3 (11 df, p = 0.001)
```

### PolicyGate (server, strict Luau, untested)

```lua
--!strict
-- ServerScriptService/Shop/PolicyGate.luau: the ONLY caller of GetPolicyInfoForPlayerAsync. Fails closed.
local Players = game:GetService("Players")
local PolicyService = game:GetService("PolicyService")

local PolicyGate = {}
local cache: { [Player]: { [string]: any } } = {}

local function fetch(player: Player): { [string]: any }?
	for attempt = 1, 3 do
		local ok, info = pcall(PolicyService.GetPolicyInfoForPlayerAsync, PolicyService, player)
		if ok and typeof(info) == "table" then
			return info
		end
		task.wait(attempt)
	end
	return nil
end

-- true only when the policy says random paid items are allowed; errors and missing keys = restricted
function PolicyGate.paidRandomAllowed(player: Player): boolean
	local info = cache[player]
	if info == nil then
		info = fetch(player)
		if info == nil or player.Parent == nil then
			return false
		end
		cache[player] = info
	end
	return info.ArePaidRandomItemsRestricted == false
end

function PolicyGate.paidTradingAllowed(player: Player): boolean
	local info = cache[player]
	return info ~= nil and info.IsPaidItemTradingAllowed == true
end

Players.PlayerRemoving:Connect(function(player)
	cache[player] = nil
end)

return PolicyGate
```

### RerollService: earned tokens (server, strict Luau, untested)

```lua
--!strict
-- ServerScriptService/Races/RerollService.server.luau. UNTESTED SKETCH.
-- Earned Lineage tokens only: no Robux path reaches the roll, so no paid-random-item duties,
-- but the odds are still shown, because players deserve them and the paid path (if ever added) reuses them.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local PlayerData = require(ServerScriptService.Data.PlayerData)
local RerollOdds = require(ReplicatedStorage.Races.RerollOdds)
local RaceData = require(ReplicatedStorage.Races.RaceData)
local CombatTag = require(ServerScriptService.Combat.CombatTag) -- CombatTag.isTagged(player): boolean

local Remotes = ReplicatedStorage.Remotes
local GetRaceOdds = Remotes.GetRaceOdds :: RemoteFunction
local SpendLineageToken = Remotes.SpendLineageToken :: RemoteEvent
local RaceChanged = Remotes.RaceChanged :: RemoteEvent

local POOL: { RerollOdds.Entry } = {}
for id, race in RaceData do
	table.insert(POOL, { id = id, weight = race.weight })
end
table.sort(POOL, function(a, b) return a.id < b.id end) -- stable order for display and roll

local rng = Random.new()
local last: { [Player]: number } = {}
local DAY = 24 * 3600

local function throttled(player: Player, gap: number): boolean
	local now = os.clock()
	if (last[player] or 0) > now - gap then
		return true
	end
	last[player] = now
	return false
end

-- Odds for THIS player's next roll, straight from the roll table.
GetRaceOdds.OnServerInvoke = function(player: Player)
	if throttled(player, 0.5) then
		return nil
	end
	local profile = PlayerData.GetLoaded(player)
	if profile == nil then
		return nil
	end
	local rows = {}
	for _, o in RerollOdds.odds(POOL, profile.Data.Race, true) do
		table.insert(rows, { id = o.id, text = RerollOdds.format(o.p) })
	end
	return rows
end

-- mode "choose": pick a race directly. mode "roll": free random roll (no repeat).
SpendLineageToken.OnServerEvent:Connect(function(player: Player, mode: unknown, choice: unknown)
	if typeof(mode) ~= "string" or throttled(player, 1) then
		return
	end
	local profile = PlayerData.GetLoaded(player)
	if profile == nil or CombatTag.isTagged(player) then
		return
	end
	local data = profile.Data
	if (data.LineageTokens or 0) < 1 or os.time() - (data.LastRaceChange or 0) < DAY then
		return
	end
	local newRace: string
	if mode == "choose" then
		if typeof(choice) ~= "string" or RaceData[choice] == nil or choice == data.Race then
			return
		end
		newRace = choice
	elseif mode == "roll" then
		newRace = RerollOdds.roll(POOL, data.Race, true, rng)
	else
		return
	end
	-- Spend and change with no yield in between.
	data.LineageTokens -= 1
	data.Race = newRace
	data.LastRaceChange = os.time()
	player:SetAttribute("Race", newRace) -- read by stat building and RaceHooks on next spawn
	RaceChanged:FireClient(player, newRace)
end)

Players.PlayerRemoving:Connect(function(p)
	last[p] = nil
end)
```

### If a paid path is ever added

- The product grants a **charge** in the profile, not a race. `ProcessReceipt` stays deterministic and idempotent ([[Purchases and Receipts for Combat Cosmetics]]).
- The prompt remote calls `PolicyGate.paidRandomAllowed(player)` and refuses restricted players. The spend remote checks it **again**.
- In the receipt grant: if the player is restricted (or the gate fails), convert the charge into a **Race Choice** token, never a roll **[LihFolk]**.
- The shop shows the conditional odds from `GetRaceOdds` before the purchase, behind a labelled "Details" control, and again before spending.

## Common mistakes

- Reroll tokens that are "earned" but also come in a Robux bundle or from a Robux-bought currency, which makes every roll a paid random item.
- Showing first-roll odds for a no-repeat reroll.
- Copying a wiki odds table into the UI while the server rolls from a different table.
- Checking the policy only in the UI, or failing open when `GetPolicyInfoForPlayerAsync` errors.
- Granting a roll on a restricted player's receipt instead of the fixed equivalent.
- Pity counters or "lineage luck" boosts added later without numeric disclosure.
- Paid rerolls of races that carry PvP numbers, in a game that also has ranked.
- Letting players change race while combat-tagged, or with no cooldown, so race becomes a per-fight swap.
- Tradeable races or race items without the `IsPaidItemTradingAllowed` check.

## Checklist

- [ ] Hand-out model chosen (pick, or random with earned tokens); no Robux path reaches a roll, or the full paid-random-item work is done.
- [ ] Money paths audited: tokens can't be bought, gifted from paid bundles, or bought with paid currency.
- [ ] Odds UI built from the server's roll table, conditional for this player, labelled "Details", summing to 100%.
- [ ] `RerollOdds` chi-square test in CI for every pool.
- [ ] One `PolicyGate`, fail closed, used by every prompt and spend path.
- [ ] Restricted receipts grant a Race Choice, never a roll.
- [ ] Race change blocked while combat-tagged, with a cooldown.
- [ ] Races and race items untradeable.

## Gaps

- Whether Deepwoken, Blox Fruits and Shindo Life now show conditional, in-game odds after the May 2026 clarification wasn't checked (no footage this pass).
- Type Soul: whether clan rerolls can be bought with Robux, directly or through a currency, isn't on the wiki.
- What happens to a Deepwoken pending reroll if you leave creation isn't stated beyond "the option lasts until you finish or log off".

## Sources

- Roblox creator docs, Paid random items policy guidelines (creator-docs repository, read 2026-11-05): https://create.roblox.com/docs/production/monetization/paid-random-items
- Roblox engine reference, `PolicyService:GetPolicyInfoForPlayerAsync` (creator-docs repository, read 2026-11-05): https://create.roblox.com/docs/reference/engine/classes/PolicyService
- Deepwoken Wiki via MediaWiki API (2026-11-05): [Aspects](https://deepwoken.fandom.com/wiki/Aspects) (150 R$, no repeat, keep or revert, first-roll odds), [Template: Race Roll Rates](https://deepwoken.fandom.com/wiki/Template:Race_Roll_Rates), [Template: Iron Roll Rates](https://deepwoken.fandom.com/wiki/Template:Iron_Roll_Rates)
- Blox Fruits Wiki, [Races](https://blox-fruits.fandom.com/wiki/Races) (first-join odds 62.5/12.5/12.5/12.5, 90 R$ reroll, 3,000 Fragments) · GPO Wiki, [Races](https://grand-piece-online.fandom.com/wiki/Races) (rerolls from Battle Royale and events) · Type Soul Wiki, [Items](https://type.fandom.com/wiki/Items) (clan rerolls as drops), [Races](https://type.fandom.com/wiki/Races) (race accessories untradeable across races)
- bloxmeta.gg, Shindo Life bloodline guide (2026-04-14; Robux spins, 1-in-X, no pity, two slots): https://bloxmeta.gg/games/shindo-life/guides/bloodline-guide
- LihFolk Vault V2: Paid Random Items and Odds Disclosure in Practice (Common mistakes and Checklist read in full; restricted-player alternatives in numbers), Regional Compliance - Paid Random Items and Country Rules (fail-closed gate), Policy and Age Rules 2026 (May 26, 2026 clarification)
- Code: `RerollOdds.luau` and tests ran in Lune 0.10.5; `PolicyGate` and `RerollService` are untested sketches

Related: [[Races and Passive Traits in PvP]] · [[Race Data and Passives - Server Implementation]] · [[Races in Deepwoken Type Soul Blox Fruits and GPO]] · [[Monetisation in Roblox Combat Games]] · [[Cosmetic Monetisation for Combat Games]] · [[Purchases and Receipts for Combat Cosmetics]] · [[Remote Hardening for Combat]] · [[Combat Systems MOC]]
