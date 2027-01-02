---
tags: [combat, pvp, ranked, normalisation, arena, battle-royale, stats, luau, lune, design]
source_confidence: medium (GW2 from the official wiki; WoW Legion templates from Blizzard's Legion PvP preview and a Blizzard Watch Q&A, BfA removal from Wowhead's gearing history; GPO, TSB and Deepwoken from vault breakdowns and the Deepwoken wiki 2026-11-05; StatPolicy.luau ran in Lune 0.10.5; the mode recommendations are ours)
updated: 2026-11-05
---
# Normalised PvP Modes

> [!tldr]
> - A normalised mode **replaces saved progression with mode stats** for the match. There are six policies, from least to most fair: **full** (open world), **clamp** (level sync down to a ceiling), **band** (match only near your level), **compress** (keep a share of the gap), **template** (your build picks a preset, numbers are fixed) and **fixed** (everyone identical).
> - Real examples: **GW2 structured PvP** boosts everyone to level 80, ignores PvE gear and uses a separate PvP build (amulet, rune, sigil) with all skills and traits unlocked. **WoW Legion** applied per-spec **stat templates** in instanced PvP (tuned to about item level 850); **BfA removed them** and gear mattered again. **GPO Battle Royale** strips items, fruits, styles and haki and **resets stats to fixed values**, with loot from chests. **TSB** gives everyone equal base stats. **Deepwoken's Chime** only bands (±5 Power, resonances off in 1v1).
> - **Template** is our default for ranked. It keeps build identity (which moves, weapon class, talents that change *behaviour*) and removes stat gaps (power ratio E = 1, [[Progression vs Skill in PvP]]). Use **compress** (keep 25%) for casual arenas so progress still feels good, and **fixed** for party or event modes.
> - Normalise **on the server, at match start, in memory**. Never write mode stats into the save, never trust a client-sent loadout, and log which policy a match ran under.
> - The cost of normalising is motivation. Pay it back with **cosmetic and title rewards** in ranked ([[Seasons Tiers and Leaderboards]]) and keep open-world PvP as the place where progression shows.

Labels: **[Official]** · **[Wiki]** · **[Vault]** (existing breakdowns) · **[Measured]** (Lune) · **[Rule of thumb]**.

## 1. How games do it

| Game / mode | Policy | What's kept | What's removed | Source |
|---|---|---|---|---|
| Guild Wars 2, structured PvP | Fixed level + template build | Profession, chosen specialisations, PvP amulet, rune, sigil | Level (boosted to 80), PvE gear stats, PvE runes and sigils; all skills and traits unlocked | [Official] GW2 wiki |
| WoW Legion, instanced PvP | Template per spec | Item level matters only a little; talents and PvP talents | Gear stat distribution (overridden by a spec template, tuned near ilvl 850) | [Official] Legion PvP preview, Blizzard Watch Q&A |
| WoW Battle for Azeroth | Full (templates removed) | Gear stats and item level | — | Wowhead gearing history (secondary) |
| GPO Battle Royale | Fixed | Player skill, in-match loot | Items, fruits, styles, haki, race perks; stats reset to fixed values; no bounty buffs | [Vault] [[Grand Piece Online Combat Breakdown]] |
| GPO Arena | Band-free arena without bounty buffs | Build | Bounty stat buffs | [Vault] |
| TSB ranked | Fixed | Character kit | Nothing to remove: equal base stats | [Vault] [[Ranked in Roblox Combat Games]] |
| Deepwoken Chime of Conflict | Band (±5 Power) | Full build and gear; resonances in 2v2/3v3 | Resonances in 1v1 only | [Wiki] Chime of Conflict |
| Elden Ring invasions | Band (level × 0.9 to × 1.1 + 20, plus highest weapon upgrade ever held) | Everything | — | Fextralife calculator (community) |
| Type Soul ranked | Full, no band | Everything | — | [Vault] [[Type Soul Combat Breakdown]] |

Patterns:
1. **Studios that run serious competitive PvP normalise** (GW2, Legion WoW, battlegrounds). RPGs that band (Deepwoken, Elden Ring) accept a fairness tax.
2. **WoW went back and forth.** Templates were fairer but took away gear choice; removing them brought gear grinding back into PvP. The community is still split. Expect both reactions.
3. **GPO kept both**: open world for progression, BR for fairness. That's the cleanest model for a grind game ([[Grand Piece Online Combat Breakdown]] rates it the cleanest of the three).

## 2. The six policies

| Policy | E between opponents | Keeps progression feeling | Complexity | Use for |
|---|---|---|---|---|
| Full | Whatever the game allows | Fully | None | Open world |
| Clamp (level sync) | ≤ ceiling vs floor | Partly: low-level players stay low | Low | Co-op scaling, low-level arenas |
| Band | ≤ band width (Deepwoken ±5 Power ≈ E 1.3, [[Progression vs Skill in PvP]]) | Fully | Matchmaking only | Casual queues with big populations |
| Compress (keep k of the gap) | `E^k` roughly | Mostly | Low | Casual arenas: k = 0.25 |
| Template | 1.0 | Build choice yes, numbers no | Medium: one template per archetype | **Ranked** |
| Fixed | 1.0 | No | Lowest | BR, events, tournaments |

**What a template keeps**: weapon class, kit or mantras, talents that change behaviour (a new move, a cancel, a stance). **What it fixes**: HP, damage multipliers, armour, posture, cooldown reduction, movement speed. Talents that are pure numbers get converted to their template value or disabled. Deepwoken's 1v1 rule (resonances off) is a narrow version of this: remove the items whose power can't be compared.

**Content gating**: decide whether moves you haven't unlocked are available. GW2 unlocks everything in sPvP. For a Roblox grind game, a middle path works: ranked needs the kit unlocked once on any character (Deepwoken's account-wide oath skip is a similar idea), but its stats are templated.

## 3. Implementation on Roblox

Flow (server):
1. Match server receives players via teleport ([[Cross-Server Matchmaking on Roblox]]). The mode id comes from the reserved server's own setup (server-side teleport data or a MemoryStore record), never from the client.
2. Load the profile read-only for build identity (kit, archetype, unlocked moves).
3. `StatPolicy.apply(savedStats, archetype, policy)` builds the match stats table in memory.
4. The combat pipeline reads stats only from that table ([[Combat Architecture Overview]]).
5. On match end, write results (rating, rewards) to the profile. Never write the match stats.
6. Log the policy id with each match result so telemetry can split by mode ([[Build Meta Management and Telemetry]]).

### StatPolicy module [Measured]

```lua
--!strict
-- StatPolicy: turns saved progression into the stats a match actually uses. Pure; never writes back to the profile.
-- ServerScriptService/Combat/StatPolicy (ran in Lune 0.10.5, tests below)
export type Stats = { hp: number, damageMult: number, posture: number, [string]: number }
export type Policy =
	{ kind: "full" }                                          -- open world: everything counts
	| { kind: "fixed", stats: Stats }                         -- GPO BR / TSB: same numbers for all
	| { kind: "template", templates: { [string]: Stats } }    -- Legion style: archetype picks template
	| { kind: "compress", base: Stats, keep: number }         -- keep a share of the gap above a base
	| { kind: "clamp", ceiling: Stats }                       -- level sync: cap down to a ceiling

local StatPolicy = {}

local function copy(s: Stats): Stats
	local t = {} :: any
	for k, v in s do t[k] = v end
	return t
end

function StatPolicy.apply(saved: Stats, archetype: string, policy: Policy): Stats
	if policy.kind == "full" then
		return copy(saved)
	elseif policy.kind == "fixed" then
		return copy(policy.stats)
	elseif policy.kind == "template" then
		local t = policy.templates[archetype]
		assert(t, "no template for archetype " .. archetype)
		return copy(t)
	elseif policy.kind == "compress" then
		local out = copy(policy.base)
		for k, base in policy.base do
			local v = saved[k] or base
			out[k] = base + (v - base) * policy.keep
		end
		return out
	else -- clamp
		local out = copy(saved)
		for k, cap in policy.ceiling do
			if out[k] ~= nil then out[k] = math.min(out[k], cap) end
		end
		return out
	end
end

return table.freeze(StatPolicy)
```

Tests (Lune, all passed):

```lua
local P = require("./StatPolicy")
local saved = { hp = 300, damageMult = 1.3, posture = 26 }
local base = { hp = 224, damageMult = 1.0, posture = 20 }
assert(P.apply(saved, "heavy", { kind = "full" }).hp == 300)
assert(P.apply(saved, "heavy", { kind = "fixed", stats = base }).damageMult == 1)
local c = P.apply(saved, "heavy", { kind = "compress", base = base, keep = 0.25 })
assert(math.abs(c.hp - 243) < 1e-9 and math.abs(c.damageMult - 1.075) < 1e-9)
local k = P.apply(saved, "heavy", { kind = "clamp", ceiling = { hp = 280, damageMult = 1.2 } })
assert(k.hp == 280 and k.posture == 26)
assert(saved.hp == 300, "saved table untouched")
assert(not pcall(P.apply, saved, "mage", { kind = "template", templates = {} }), "missing template errors")
print("StatPolicy tests passed")
```

Compress maths: `keep = 0.25` turns a +30% damage gap into +7.5%. With HP compressed the same way, E 1.69 → about 1.16, which is inside the banded-ranked target.

### Gotchas

- **Talents with conditional numbers** (on-parry speed, low-HP buffs) must be templated too, or they become the new stat gap.
- **Cosmetics that change hitboxes** (big weapons, accessories) need normalised hitboxes in all modes ([[Hitbox Design]]).
- **Consumables**: ban or give everyone the same fixed set (GPO BR loot comes from in-match chests).
- **Smurfing gets easier** when stats are normalised: a new account is as strong as an old one. Gate ranked by account level and hours ([[Ranked Integrity - Smurfs Leavers Boosting]]).
- **Template tuning becomes kit balance**: per-archetype templates are a new balance surface. Run them through the per-move budget ([[Power Budget and Kit Balancing]]).

## Common mistakes

- Normalising on the client or accepting a client-sent loadout.
- Saving normalised stats over the real profile after a match crash.
- Templating numbers but leaving number-only talents active.
- Ranked rewards that add power, which undoes normalisation outside the mode ([[Ranked in Roblox Combat Games]]).
- Banding with too few players: a ±5 band in a small population means long queues or bad matches. Widen the band, or compress instead.
- Removing open-world progression's PvP value entirely, so grinding feels pointless.

## Checklist

- [ ] Each PvP mode has a named policy (full, clamp, band, compress, template, fixed).
- [ ] Ranked uses template or fixed; casual arena compresses (keep ≈ 0.25) or bands.
- [ ] Policy applied server-side at match start, in memory only.
- [ ] Number-only talents and consumables handled per mode.
- [ ] Policy id logged with match results.
- [ ] Ranked gated against smurfs.

## Sources

- [Guild Wars 2 Wiki: Structured PvP](https://wiki.guildwars2.com/wiki/Structured_PvP) (level 80 boost, PvP build panel, PvE gear ignored, all skills and traits available)
- [Blizzard: Legion PvP Preview](https://worldofwarcraft.blizzard.com/news/19994381) (spec stat templates in instanced PvP) · [Blizzard Watch: Legion PvP Q&A liveblog](https://blizzardwatch.com/2016/06/30/legion-pvp-qa-brian-holinka-liveblog/) (templates tuned near ilvl 850, instanced PvP only)
- [Wowhead: The history and future of PvP gearing](https://www.wowhead.com/news/the-history-and-future-of-pvp-gearing-which-systems-would-work-best-in-317982) (BfA removed templates; secondary source) · [Blizzard forums: Why was stat normalization removed?](https://us.forums.blizzard.com/en/wow/t/why-was-stat-normalization-removed/149926) (player opinions only)
- [Deepwoken Wiki: Chime of Conflict](https://deepwoken.fandom.com/wiki/Chime_of_Conflict) (±5 Power, resonances off in 1v1, death circle at about 4 minutes; via MediaWiki API 2026-11-05)
- [Fextralife: Elden Ring Summon Range Calculator](https://eldenring.wiki.fextralife.com/Summon+Range+Calculator)
- Vault: [[Grand Piece Online Combat Breakdown]] (GPO wiki: BR resets stats, strips items) · [[Ranked in Roblox Combat Games]] (TSB equal stats)
- Module and tests: ours, Lune 0.10.5

Related: [[Progression vs Skill in PvP]] · [[Stat Soft Caps and Diminishing Returns]] · [[Build Meta Management and Telemetry]] · [[Seasons Tiers and Leaderboards]] · [[Rating Systems for PvP]] · [[Combat Systems MOC]]
