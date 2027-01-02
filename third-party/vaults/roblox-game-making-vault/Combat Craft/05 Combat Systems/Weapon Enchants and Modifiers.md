---
tags: [combat, enchants, modifiers, loot, rarity, items, pvp, fairness, balance, datastore, trading, luau, server-authority]
source_confidence: medium (Deepwoken, Blox Fruits and PoE facts from their wikis via the MediaWiki API, Elden Ring from Fextralife, Destiny from Destinypedia, all read 2026-11-05; persistence and anti-dupe rules from LihFolk V2; the budget, caps, mode policy and power-ratio arithmetic are ours and rule of thumb; EnchantRules ran in Lune, the hook and enchanting sketches are untested)
updated: 2026-11-05
---
# Weapon Enchants and Modifiers

> [!tldr]
> - Split item power into **five layers** and decide for each whether it counts in PvP: **base weapon class** (always), **quality or upgrade** (small, flat), **affinity** (a sidegrade that trades scaling, as in Elden Ring), **enchant** (one on-hit or conditional behaviour) and **cosmetic** (glow, trail, skin: never stats).
> - **Rarity should buy options, not size.** Higher rarity means more enchant choices or a unique behaviour, never a bigger number on the same stat. Legendary is a sidegrade with its own trade-off, like Deepwoken curses or Blox Fruits' Sharpshooter (+10% damage, +20% cooldowns).
> - Budget enchants against the **power ratio E** from [[Progression vs Skill in PvP]]. Blox Fruits shows the trap: Deadly V (+10% damage to players) and Vampiric III (10% lifesteal) together are **E ≈ 1.22** on their own, and Curse of the Reaper's 70% life drain on players is **E ≈ 3.3** (derived, equal-trade model). Our cap: gear and enchants add at most **E 1.15** in open-world PvP and **E = 1** in ranked.
> - **Stacking rules:** no two copies of one enchant (Deepwoken), one enchant per **group** (PoE mod groups), sum inside a stat bucket and then **cap per mode**, proc damage doesn't scale with damage modifiers (Deepwoken Chilling, Detonation, Nemesis), and procs never trigger procs.
> - **Server:** enchant definitions are shared data; rolled items are server records `{Uid, Base, Quality, Affinity, Enchants, DataVersion}` that store **values, not seeds**. Effects run inside the single `applyHit` path after the parry and block steps. Rerolls and trades follow LihFolk's anti-dupe rules: no yield between check and write, stable Uids, trade locks, a decision record. `EnchantRules.luau` ran in Lune (validation, budget, PvP scaling, caps).

## 1. Five layers of item power

| Layer | What it changes | Example | PvP policy (ours) |
|---|---|---|---|
| **Base class** | Speed, reach, posture, moveset | Deepwoken Light/Medium/Heavy ([[Weapon Classes Overview]]) | Always on: this is build identity |
| **Quality / upgrade** | A few percent of one stat | Deepwoken 0-3 stars (+2% damage, +5% PEN or +4% weight per star); Blox Fruits blacksmith upgrade (once per weapon) **[Wiki]** | Open world: on. Ranked: off |
| **Affinity** | Which stat the weapon scales with, plus a cost | Elden Ring Heavy/Keen/Quality and the elemental and occult affinities **[Wiki]** | On, if every affinity is a sidegrade |
| **Enchant** | One behaviour: on-hit status, bonus strike, conditional buff | Deepwoken Blazing, Grim, Storm; Blox Fruits Vampiric, Deadly **[Wiki]** | Open world: scaled and capped. Ranked: off, or a fixed whitelisted value inside the template |
| **Cosmetic** | Glow, trail colour, skin, kill effect | Blox Fruits blessing visuals, our L1/L2 layers | Always on, inside the VFX envelope ([[Enchant VFX Without Losing Readability]]) |

**Elden Ring's affinities are the model for a fair sidegrade.** Fextralife's table lists a cost for every non-standard affinity: lower base attack power, lower guard boost, all other scaling reduced, and the elemental and occult ones can't be buffed by spells or greases. The status affinities (Blood, Poison) even lower the base status buildup in exchange for Arcane scaling. Nothing is strictly better; it's better **for a build** **[Wiki]**.

## 2. Rarity tiers: stat-bearing or cosmetic

Pick one rule and write it on the item tooltip.

| Model | What rarity means | Games | PvP effect |
|---|---|---|---|
| **Rarity = magnitude** | Higher rarity has bigger numbers | Blox Fruits ("Mythical: the rarest... incredibly powerful") **[Wiki]** | Drives E up with play time; whales and veterans win by gear |
| **Rarity = number of rolls** | More affixes, same ranges per tier | PoE: magic up to 1 prefix + 1 suffix, rare up to 3 + 3 **[Wiki]** | Huge variance; needs normalised PvP |
| **Rarity = unique behaviour** | Legendary/exotic adds a rule, not a number | Destiny exotics (only **one exotic weapon and one exotic armour** at a time) **[Wiki]** | Fair if each unique has a cost |
| **Rarity = cosmetic only** | Rarer looks, same stats | Most cosmetic shops | Perfectly fair; weak chase |

**Our model [Rule of thumb]:**

| Tier | Enchant slots | Enchant pool | Budget | Visual |
|---|---|---|---|---|
| Common | 0 | — | 0 | None |
| Uncommon | 1 | Minor list (PvE utility, small sidegrades) | 6 | Faint idle tint (L2) |
| Rare | 1 | Full list | 10 | Idle glow (L2), trail tint (L1) |
| Legendary | 1 + 1 unique behaviour | Full list + one curse-style unique with a drawback | 10 | Unique trail texture (L1) |
| Mythic | Same as Legendary | Same | 10 | Extra flourish only (L2) |

The budget **stops rising at Rare**. Above that, rarity buys a choice and a look. "One unique at a time" (Destiny's exotic rule) stops two unique behaviours stacking on one character.

## 3. Stacking rules

| Rule | Why | Source |
|---|---|---|
| **No duplicate enchant** across the loadout; a second copy doesn't work | Doubling one effect is the fastest route to a broken build | Deepwoken: two Multiplicity items, only one works **[Wiki]** |
| **One enchant per group** (Sustain, Elemental, Posture, Mobility...) | Two lifesteal enchants are the same idea twice | PoE mod groups: one mod per group **[Wiki]** |
| **Additive inside a stat bucket, multiplicative between buckets, then cap** | Keeps any source below its cap | [[Stat Soft Caps and Diminishing Returns]] |
| **Per-mode caps** on every bucket | A 15% PvE lifesteal is fine; in PvP it's an EHP multiplier | Our CAPS table below |
| **Proc damage is flat** or scales from base weapon damage, not from the damage-modifier stack | Stops multiplicative explosions | Deepwoken Chilling, Detonation and Nemesis ignore damage modifiers; Grim *is* capped by the damage-modifier cap **[Wiki]** |
| **Procs don't trigger procs** | Loops and double-dips | [[On-hit Procs Deterministic vs Random]] |
| **Status from enchants uses the normal stacking rules** of that status | One burn system, not two | [[Status Effects]] |
| **Some sources stay outside caps on purpose**, and the tooltip says so | Honest design | Deepwoken Astral's +20% PvE damage bypasses the damage caps **[Wiki]** |
| **Stacking across two weapons is checked** | Blox Fruits' Curse of the Reaper stacks across two equipped weapons **[Wiki]** | Resolve over the *whole* loadout |

### Separate PvE and PvP numbers

Deepwoken already does this per enchant: Astral is +20% damage **in PvE only**, Heroism's damage bonus in PvE is a quarter of its PvP value, and Providence's Thorns uses a different formula in each (PvE: a share of the parried attack times Power level, capped at 500; PvP: 4% max HP after three parries in 7 s) **[Wiki]**. Write both numbers into every enchant definition (`magnitude` and `pvpScale` below) from day one.

## 4. Pricing enchants in power ratio [Derived]

Using the equal-trade model from [[Progression vs Skill in PvP]] (both players land damage at the same rate):

| Effect | E contribution | How |
|---|---|---|
| +X% damage to players | `1 + X` | Kills in fewer openings |
| Lifesteal L of damage dealt | `1 ÷ (1 − L)` | Net HP loss per exchange drops to (1 − L) |
| +X% damage taken on the victim for T s (Deepwoken Grim +25% for 6 s) | `1 + X` during the window | Spiky: it matters at OTK breakpoints |
| Blox Fruits Deadly V + Vampiric III | 1.10 × 1.11 ≈ **1.22** | Two weapons, two enchants |
| Blox Fruits Curse of the Reaper (70% life drain on players) | ≈ **3.3** before its halved regen | Larger than our whole open-world budget |

Our open-world target is E ≤ 1.5 between a mid and a max character in total. Enchants get at most **1.15** of that. One +10% damage enchant uses nearly all of it, so most enchants should be **behaviour** (pull, mark, counter, posture tempo) rather than raw numbers. Check breakpoints too: +8% that changes OTK from 4 to 3 costs far more than +12% that doesn't ([[Power Budget and Kit Balancing]]).

## 5. Mode policy

| Mode ([[Normalised PvP Modes]]) | Enchant numbers | Enchant behaviours | Cosmetics |
|---|---|---|---|
| PvE | Full | On | On |
| Open-world PvP | `magnitude × pvpScale`, then OpenPvP caps | On | On |
| Casual arena (compress) | 25% of the open-world value | On | On |
| Ranked (template) | Off | Off, or a whitelisted behaviour at a fixed value picked as part of the template | On (identity layer only) |

Resolve this **on the server at match start, in memory**. Never write mode values into the save.

## 6. EnchantRules module [Measured]

Ran in Lune with the [[On-hit Procs Deterministic vs Random]] test file: duplicate rejected, group clash rejected, over-budget rejected, a valid loadout accepted, PvE values unscaled, open-world values scaled and clamped (6% lifesteal × 0.5 → 3%; 30% burn chance clamped to 25%), ranked zeroed.

```lua
--!strict
-- EnchantRules: validate an equipped loadout's enchants and turn them into capped, mode-scaled effects.

local EnchantRules = {}

export type EnchantDef = {
	id: string,
	group: string, -- one enchant per group across the whole loadout (e.g. "Sustain", "Elemental")
	cost: number, -- perk budget points
	pvpScale: number, -- multiplier applied to magnitude in PvP (0 disables in PvP)
	magnitude: number, -- e.g. 0.06 = 6% lifesteal
	stat: string, -- which capped stat bucket it feeds
}

export type Mode = "PvE" | "OpenPvP" | "Ranked"

-- Caps per stat bucket after summing, per mode. Ranked = template: enchant numbers are off.
local CAPS: { [Mode]: { [string]: number } } = {
	PvE = { Lifesteal = 0.15, BurnChance = 0.5, PostureBonus = 0.3 },
	OpenPvP = { Lifesteal = 0.05, BurnChance = 0.25, PostureBonus = 0.1 },
	Ranked = { Lifesteal = 0, BurnChance = 0, PostureBonus = 0 },
}

EnchantRules.BUDGET = 10

-- Returns ok, reason. Rejects duplicates, group clashes and over-budget loadouts.
function EnchantRules.validate(list: { EnchantDef }): (boolean, string?)
	local seenId, seenGroup, total = {}, {}, 0
	for _, e in list do
		if seenId[e.id] then return false, "duplicate enchant " .. e.id end
		if seenGroup[e.group] then return false, "two enchants in group " .. e.group end
		seenId[e.id] = true
		seenGroup[e.group] = true
		total += e.cost
	end
	if total > EnchantRules.BUDGET then
		return false, string.format("budget %d > %d", total, EnchantRules.BUDGET)
	end
	return true, nil
end

-- Sum additively inside a stat bucket, scale for PvP, then clamp to the mode cap.
function EnchantRules.effective(list: { EnchantDef }, mode: Mode): { [string]: number }
	local out: { [string]: number } = {}
	for _, e in list do
		local m = e.magnitude
		if mode ~= "PvE" then m *= e.pvpScale end
		out[e.stat] = (out[e.stat] or 0) + m
	end
	local caps = CAPS[mode]
	for stat, v in out do
		out[stat] = math.min(v, caps[stat] or 0)
	end
	return out
end

return EnchantRules
```

A stat bucket with no cap entry clamps to 0, so a new enchant stat does nothing until someone writes its cap. That fails closed.

## 7. Hooking enchants into applyHit (untested sketch)

`applyHit` keeps its fixed order: i-frames → parry → block/posture → armour → damage → stun ([[Combat Architecture Overview]], [[One Combat Path for Players and NPCs]]). Enchants get exactly **two hook points** and nothing else:

1. **`modify`**, after the block/parry step decides the outcome and before damage is applied: numeric changes from the cached, mode-resolved loadout (posture bonus on block, flat bonus damage, PEN).
2. **`after`**, once damage and stun are applied: proc rolls ([[On-hit Procs Deterministic vs Random]]), statuses through `StatusService.apply`, and proc sub-hits queued with `task.defer` so they re-enter `applyHit` as new, flagged hits.

```lua
--!strict
-- ServerScriptService/Combat/EnchantHooks.luau  (UNTESTED sketch; ProcEngine and EnchantRules ran in Lune)
local Workspace = game:GetService("Workspace")
local ProcEngine = require(script.Parent.ProcEngine)
local StatusService = require(script.Parent.StatusService)

export type Outcome = "Landed" | "Blocked" | "Parried" | "IFramed"
type Loadout = {
	procs: { ProcEngine.ProcDef & { status: any?, duration: number?, subHit: any? } },
	effective: { [string]: number }, -- from EnchantRules.effective(list, mode) at equip / match start
	weightClass: string,
	pairs: { [Model]: { [string]: ProcEngine.PairState } },
}

local EnchantHooks = {}
local loadouts: { [Model]: Loadout } = {}
local MATCH_SEED = Random.new():NextInteger(0, 2 ^ 31 - 1) -- logged with the match id, never replicated

function EnchantHooks.setLoadout(character: Model, loadout: Loadout?)
	loadouts[character] = loadout -- server computes this from the saved item records; never from a remote
end

-- Hook 1: numbers only. `result` is the pipeline's mutable hit record.
function EnchantHooks.modify(attacker: Model, move: any, outcome: Outcome, result: { damage: number, posture: number })
	if move.isProc then return end
	local lo = loadouts[attacker]
	if not lo then return end
	if outcome == "Blocked" then
		result.posture *= 1 + (lo.effective.PostureBonus or 0)
	end
end

-- Hook 2: procs and statuses, only for landed hits.
function EnchantHooks.after(attacker: Model, victim: Model, move: any, outcome: Outcome, ids: { attacker: number, victim: number })
	if move.isProc or outcome ~= "Landed" then return end
	local lo = loadouts[attacker]
	if not lo then return end
	local byEnchant = lo.pairs[victim] or {}
	lo.pairs[victim] = byEnchant
	for _, def in lo.procs do
		local st = byEnchant[def.id] or ProcEngine.newPairState()
		byEnchant[def.id] = st
		local fired = ProcEngine.onHit(def, st, {
			seed = MATCH_SEED, attackerId = ids.attacker, victimId = ids.victim,
			weightClass = lo.weightClass, now = Workspace:GetServerTimeNow(),
		})
		if fired then
			if def.status then StatusService.apply(victim, def.status, def.duration or 3, attacker) end
			if def.subHit then
				-- A flagged hit through the same pipeline: i-frames and death checks still apply,
				-- block/parry per the sub-hit's data, and no enchant hooks.
				task.defer(function()
					local Damage = require(script.Parent.DamagePipeline)
					Damage.applyHit(attacker, victim, table.freeze({ isProc = true, base = def.subHit }))
				end)
			end
		end
	end
end

function EnchantHooks.forgetVictim(victim: Model) -- on death / leave
	for _, lo in loadouts do lo.pairs[victim] = nil end
end

return EnchantHooks
```

## 8. Persistence of rolled items

Follow LihFolk's DataStore and economy rules; the important ones for enchants:

- **Store rolled values, not seeds**: `{U = uid, B = "Katana", Q = 2, A = "Keen", E = {{"Blazing", 1}}, V = 3}`. A seed regenerates differently the moment the enchant table changes (LihFolk, Procedural Loot and Item Generation).
- **Stable, append-only ids** for enchants if you encode them as numbers. Never renumber or reuse one.
- **Uid per item** from `HttpService:GenerateGUID(false)`, kept forever, including across trades. Duplicate Uids on load are a dupe signal: quarantine, don't delete.
- **Session-locked profile.** Every write that changes an item goes through the one data module, inside the lock (LihFolk, Session Locking and Profile Libraries).
- **Unknown enchant id on load** (a rollback, a removed enchant): keep the record, disable the effect, show "legacy". Never wipe it.
- **Balance patches:** change future rolls only, or rescale stored values by percentile with a migration, or mark broken items legacy and keep them out of ranked (LihFolk's three options).
- **Applying an enchant stone or reroll is an economy action:** check both items are owned and not trade-locked, roll with a fresh server `Random`, remove the stone and write the enchant in **one block with no yield**, then append to the ledger.

```lua
--!strict
-- Enchanting.applyStone (UNTESTED sketch). PlayerData/Inventory are your session-locked data layer.
local Enchanting = {}
local rng = Random.new() -- fresh server entropy for item rolls (not the proc seed)

function Enchanting.applyStone(profile: any, itemUid: string, stoneUid: string): (boolean, string?)
	local item, stone = Inventory.find(profile, itemUid), Inventory.find(profile, stoneUid)
	if not item or not stone then return false, "NotOwned" end
	if item.TradeBusy or stone.TradeBusy then return false, "TradeLocked" end
	local pool = EnchantPools[stone.B]
	if not pool or not Items.canEnchant(item.B) then return false, "Invalid" end
	-- No yields from here to the end.
	local pick = WeightedPick(pool, rng) -- the same table the odds UI displays
	Inventory.remove(profile, stoneUid)
	item.E = { { pick.id, pick.rollValue(rng) } }
	item.V = ITEM_DATA_VERSION
	Ledger.push(profile, "Enchant", itemUid, pick.id)
	return true, nil
end
```

## 9. Trading and dupes: the basics

- **Simplest defence: soulbind.** Deepwoken soulbinds an enchanted item to you the first time you equip it; soulbound items can't be dropped, and enchanted items never drop on death. They can still be banked, sold to an NPC, or passed down for 40 Echoes **[Wiki]**. If your game has no trading, you avoid most dupe classes.
- **If you trade:** server-owned offers (the client sends intents only), a version counter on every edit, a countdown that any edit cancels, a trade lock checked by **every** consumer (enchanting, salvage, selling), re-validate and apply in one non-yielding block, then hint → decision record (`UpdateAsync` on one trade key) → apply → close, with recovery on every profile load (LihFolk, Trading Systems Without Duplication).
- **No cross-server trades** without an escrow mailbox. **Premium currency is never tradeable.**
- **Run a duplicate-Uid scan offline** and alert on supply curves per enchant.

### Selling enchants for Robux

If enchant stones or rerolls can be bought with Robux, directly or through a currency bought with Robux, they are **paid random items**: show numerical odds before purchase, gate them server-side with `PolicyService` and test the restricted path ([[Cosmetic Monetisation for Combat Games]], [[Purchases and Receipts for Combat Cosmetics]]). Selling PvP power also breaks the rule "sell how a fight looks, never how it plays". Our advice: **don't sell stat enchants or rerolls**; sell enchant **looks**.

## Common mistakes

- Rarity that only means bigger numbers. Play time and spending then become the main PvP stat.
- Lifesteal and +damage-vs-players as common enchants. Each 10% is about E 1.1, so two of them use the whole open-world budget.
- Resolving stacking per item instead of over the whole loadout (Blox Fruits' Curse of the Reaper stacks across two weapons).
- Proc damage that multiplies with every damage buff.
- One number per enchant for PvE and PvP. You then can't make PvE feel strong without breaking duels.
- Enchant logic inside move scripts, or a second damage path for procs. Everything goes through `applyHit` with two hook points.
- Trusting a client-sent "equipped enchants" list. The server builds the loadout from saved records.
- Storing a seed and regenerating stats on load.
- Wiping items with unknown enchants after a rollback.
- Yielding between "player owns stone" and "stone removed".

## Checklist

- [ ] Each of the five layers has a written PvP policy per mode.
- [ ] Rarity table says what rarity buys; the budget stops rising at Rare.
- [ ] Every enchant has `id`, `group`, `cost`, `magnitude`, `pvpScale`, stat bucket and trigger; a CI test runs `EnchantRules`.
- [ ] Every stat bucket has a cap per mode; missing caps fail closed.
- [ ] Enchant E contribution checked against the 1.15 open-world budget and OTK breakpoints.
- [ ] Ranked builds its loadout from the template, ignoring saved enchants.
- [ ] Two hooks in `applyHit` (`modify`, `after`); proc sub-hits flagged and hook-free.
- [ ] Items store values, Uid, data version; unknown enchants become legacy, not deleted.
- [ ] Enchanting and rerolls: no yield between check and write; ledger entry.
- [ ] Trading (if any) follows the LihFolk protocol, or enchanted items are soulbound.
- [ ] No stat enchants or rerolls sold for Robux; if any random item is paid, odds + `PolicyService` gate.

## Sources

- Deepwoken Wiki, *Enchantments* (MediaWiki API wikitext, read 2026-11-05): blessings and curses, stacking, soulbinding, PvE/PvP values, Laplace rerolls.
- Elden Ring Wiki (Fextralife), *Affinities* (read 2026-11-05).
- Path of Exile Wiki (Fandom mirror), *Rarity* and *Modifiers* (MediaWiki API, read 2026-11-05). The community poewiki.net was behind a bot check, so it was not used.
- Destinypedia, *Weapon*, *Exotic*, *Adept weapons*, *Crucible* (MediaWiki API, read 2026-11-05).
- Blox Fruits Wiki, *Enchantments*, *Upgrading*, *Rarities* (MediaWiki API, read 2026-11-05).
- LihFolk Vault V2: Trading Systems Without Duplication, Economy Exploits - Dupes Races and Purchase Abuse, Saved Inventory End to End, Session Locking and Profile Libraries, Procedural Loot and Item Generation, Paid Random Items and Odds Disclosure in Practice (full Common mistakes and Checklist sections read).

Related: [[On-hit Procs Deterministic vs Random]] · [[Enchant VFX Without Losing Readability]] · [[Enchants in Deepwoken Elden Ring and Destiny]] · [[Elemental Mechanics Design]] · [[Deepwoken Builds and Progression]] · [[Build Meta Management and Telemetry]] · [[Combat Systems MOC]]
