---
tags: [combat, balancing, meta, builds, telemetry, analytics, analyticsservice, respec, luau, lune, design]
source_confidence: medium (AnalyticsService limits from the LihFolk vault's Oct 2026 docs summary; Riot's win-rate and ban-rate thresholds from Riot dev blogs 2020-2021, historical; Deepwoken respec costs from the wiki 2026-11-05; BuildStats.luau ran in Lune 0.10.5; flag thresholds and the respec design are ours)
updated: 2026-11-05
---
# Build Meta Management and Telemetry

> [!tldr]
> - Manage the meta with **three data views**: **win rate with a confidence interval** per build, **pick rate**, and a **build-vs-build matchup matrix**. Act on a build only when its **whole 95% interval** is outside the 45–55% band. Popular and strong goes first.
> - Sample sizes are bigger than people think: **±5% needs 385 games, ±3% needs 1,068, ±2% needs 2,401** per build (or per matchup cell). A small Roblox game won't fill a full matrix for weeks, so bucket builds into **archetypes** (weapon class / main stat / element) rather than raw stat spreads.
> - Riot's framework (2020–21, historical) is a good template: in average play a champion was flagged overpowered at about **54.5% win rate at normal ban rate, falling to 52.5% at 5× the average ban rate**. For pro play, where samples are tiny, it used **presence** (pick + ban) instead, with a diversity target of **45% of champions at 5%+ presence**.
> - **AnalyticsService** is enough for pick rates and coarse win rates: `LogCustomEvent(player, name, value, customFields)`, server only and published games only, **up to 3 custom fields**, values are strings, **≤ 8,000 unique field combinations**, **≤ 100 event names**, daily aggregation. Matchup matrices need your own aggregation (batched DataStore counters or an external backend).
> - Design for **counters, not one best build**: give every archetype one strong and one weak matchup (rock-paper-scissors on tags: armour beats chip, posture damage beats block, mobility beats slow heavies). Then **nerf the outlier move, not the archetype** ([[Power Budget and Kit Balancing]]).
> - Respec should be **cheap enough to follow balance changes**. Deepwoken charges **1 Knowledge per attribute point** removed (Shrine of Ego) and allows **one averaging respec per character** (Shrine of Order, at most 25 points lost per stat). After a nerf, refund that build's respec for free.

Revised 2026-11-05: retired "super armor" wording replaced with the five armor kinds, as found by [[Armor Types and Hyperarmor]].

Labels: **[Docs]** (via LihFolk Oct 2026) · **[Riot]** · **[Wiki]** · **[Measured]** (Lune) · **[Rule of thumb]**.

## 1. What to log

Decide the questions first (LihFolk telemetry rule). Ours:
1. Which builds are over- or under-performing, and at which skill tier?
2. Which builds are rising or falling in popularity after a patch?
3. Which matchups are lopsided (one archetype hard-countering another)?
4. Is power creeping between patches?

| Event (server-side) | When | Fields (3 max, small fixed sets) | Answers |
|---|---|---|---|
| `PvPResult` (value 1) | Each finished duel or ranked match | Build label, Result (`Win`/`Loss`), Tier band (`Bronze`…`Master`) | Q1, Q2 |
| `PvPMatchup` (value 1) | Same | Own archetype, Opponent archetype, Result | Q3 (coarse) |
| `BuildRespec` (value 1) | Respec | From label, To label, Reason (`Free`/`Paid`) | Q2, reaction to patches |
| `KillTTK` (value = seconds, rounded) | Kills in ranked | Mode, Tier band, Patch | Q4 |

Rules [Docs]:
- AnalyticsService events are **server only** and don't show up from Studio. Up to **3 custom fields** per event, keys `Enum.AnalyticsCustomFieldKeys.CustomField01.Name` to `CustomField03.Name`. Values must be strings, at most **8,000 unique combinations** across the three fields. At most **100 custom event names**.
- **Cardinality is the trap.** 20 builds × 2 results × 7 tiers = 280 combinations: fine. A raw stat spread or a user id in a field breaks it. Use labels from a fixed list.
- Charts aggregate daily. For same-day patch checks, keep your own counters too.
- Rate limits aren't published: batch per match, never per hit.

### Logging sketch (untested; Roblox APIs, signatures per the docs summary in LihFolk)

```lua
--!strict
-- ServerScriptService/Telemetry/PvPTelemetry (UNTESTED sketch)
local AnalyticsService = game:GetService("AnalyticsService")

local F1 = Enum.AnalyticsCustomFieldKeys.CustomField01.Name
local F2 = Enum.AnalyticsCustomFieldKeys.CustomField02.Name
local F3 = Enum.AnalyticsCustomFieldKeys.CustomField03.Name

local PvPTelemetry = {}

-- label/opponentLabel come from BuildStats.label (fixed vocabulary), tier from the rating service.
function PvPTelemetry.result(player: Player, label: string, opponentLabel: string, won: boolean, tier: string)
	local result = if won then "Win" else "Loss"
	local ok, err = pcall(function()
		AnalyticsService:LogCustomEvent(player, "PvPResult", 1, { [F1] = label, [F2] = result, [F3] = tier })
		AnalyticsService:LogCustomEvent(player, "PvPMatchup", 1, { [F1] = label, [F2] = opponentLabel, [F3] = result })
	end)
	if not ok then warn("[PvPTelemetry]", err) end -- analytics must never break gameplay
end

return PvPTelemetry
```

For the full matchup matrix with patch and tier splits, aggregate counts in the match server and flush once per match to your own store (an `UpdateAsync` counter per patch × cell, batched; see the vault's data store notes) or to an external backend over `HttpService`. Keep personal data out of both.

## 2. Reading the numbers [Measured]

### Confidence first

Wilson 95% interval, games needed for a ± margin at 50%: `n = 1.96² × 0.25 ÷ margin²`.

| Margin | Games per build or cell |
|---|---|
| ±5% | 385 |
| ±3% | 1,068 |
| ±2% | 2,401 |
| ±1% | 9,604 |

A matrix with 12 archetypes has 66 distinct pairings; at ±5% that's about 25,000 duels per patch. Most Roblox PvP games should start with **6–8 archetypes** and a per-archetype win rate, and only read matrix cells that pass the sample gate.

### Flag rule (ours, after Riot)

```lua
--!strict
-- BuildStats: pure helpers for build balance telemetry. Feed it aggregated counts, not raw events.
-- (ran in Lune 0.10.5; tests below)
local BuildStats = {}

export type Row = { build: string, games: number, wins: number, picks: number }
export type Flag = { build: string, winRate: number, low: number, high: number, pickRate: number, flag: string }

-- Wilson score interval for a win rate (z = 1.96 for 95%).
function BuildStats.wilson(wins: number, games: number, z: number?): (number, number)
	if games <= 0 then return 0, 1 end
	local zz = z or 1.96
	local p = wins / games
	local denom = 1 + zz * zz / games
	local centre = (p + zz * zz / (2 * games)) / denom
	local half = zz * math.sqrt(p * (1 - p) / games + zz * zz / (4 * games * games)) / denom
	return centre - half, centre + half
end

-- Games needed for a +-margin interval at 50% (worst case).
function BuildStats.gamesFor(margin: number, z: number?): number
	local zz = z or 1.96
	return math.ceil(zz * zz * 0.25 / (margin * margin))
end

-- Act only when the whole interval is outside the 45-55% band.
function BuildStats.flag(rows: { Row }, totalPicks: number, minGames: number): { Flag }
	local out = {}
	for _, r in rows do
		local low, high = BuildStats.wilson(r.wins, r.games)
		local pickRate = if totalPicks > 0 then r.picks / totalPicks else 0
		local f = "ok"
		if r.games < minGames then
			f = "insufficient"
		elseif low > 0.55 then
			f = if pickRate >= 0.10 then "nerf-priority" else "nerf-watch"
		elseif high < 0.45 then
			f = "buff"
		elseif low > 0.52 and pickRate >= 0.20 then
			f = "dominant-meta"
		end
		table.insert(out, { build = r.build, winRate = r.wins / math.max(r.games, 1), low = low, high = high, pickRate = pickRate, flag = f })
	end
	return out
end

-- Low-cardinality build label for analytics fields: archetype tags only, never raw stat arrays.
function BuildStats.label(weaponClass: string, primaryStat: string, attunement: string): string
	return weaponClass .. "/" .. primaryStat .. "/" .. attunement
end

return table.freeze(BuildStats)
```

Lune test output (synthetic data, all assertions passed):

| Build | Games | Win rate [95% CI] | Pick rate | Flag |
|---|---|---|---|---|
| Greatsword/STR/Flame | 1,200 | 0.600 [0.572, 0.627] | 0.161 | nerf-priority |
| Dagger/AGL/Shadow | 1,000 | 0.590 [0.559, 0.620] | 0.040 | nerf-watch |
| Spear/AGL/Wind | 900 | 0.400 [0.368, 0.432] | 0.121 | buff |
| Fist/STR/None | 60 | 0.750 [0.628, 0.842] | 0.008 | insufficient |
| Sword/FTD/Ice | 3,000 | 0.550 [0.532, 0.568] | 0.402 | dominant-meta |
| Rapier/AGL/Gale | 2,000 | 0.505 [0.483, 0.527] | 0.268 | ok |

The first test run caught a bad expectation of ours: a 59% build on 400 games had an interval starting at 54.1%, so it was correctly *not* flagged. Small samples look scarier than they are.

### Pick rate × win rate quadrants [Rule of thumb]

| | Low pick | High pick |
|---|---|---|
| **High win** | Niche or hidden strong: watch; often a skill-intensive build played by experts | Oppressive: nerf the outlier move first |
| **Low win** | Weak or new: buff its strength, not its weakness | Popular but weak: beginner trap or fun build; buff carefully, check tier split |

Split every view by **tier band**. A build that's 56% in Bronze and 48% in Master is a low-skill-floor build, not an overpowered one (Riot's average vs elite split exists for this reason).

## 3. Designing the meta, not just patching it

1. **Rock-paper-scissors on tags.** Give archetypes explicit strengths and weaknesses from the move-role list ([[Move Roles and Counterplay]]): Hyper or Hits armor beats fast pokes ([[Armor Types and Hyperarmor]]), grabs beat block, fast pokes beat grabs' startup, ranged pressure beats slow heavies, mobility beats ranged. Write each archetype's good and bad matchups in the sheet.
2. **Keep counters soft.** Target 40/60 at worst in the matrix ([[Power Budget and Kit Balancing]]). Hard counters (30/70) make picks decide matches, which is miserable when you can't change build mid-fight.
3. **Counters must be reachable.** If the counter-build costs 40 hours to make, it isn't a counter. Cheap respecs or normalised template modes fix this ([[Normalised PvP Modes]]).
4. **Nerf by data, buff by feel.** Nerfs need the interval to clear the band; buffs to unpopular builds are low-risk and can be done earlier.
5. **One number per move per patch**, in 10–20% steps, and announce the reason. Preview risky changes with live configs ([[Live Tuning and Balance Configs]]).
6. **Perception counts.** Something with no tell or no punish gets fixed even at 50% (Blizzard's point in [[Power Budget and Kit Balancing]]).

## 4. Respec costs

| Game | Respec | Cost | Source |
|---|---|---|---|
| Deepwoken | Shrine of Ego: remove 1 attribute point (refunded, +1 free training point); also re-allocate trait points | **1 Knowledge per point** | [Wiki] |
| Deepwoken | Shrine of Order: average all invested stats once per character; no stat loses more than 25 points (attunements excepted); Power 8+, no oath | **10 Knowledge**, once | [Wiki] |
| Deepwoken | Oath removal at Yun'Shul; some oaths can never be re-obtained | Story cost | [Wiki] |
| GW2 sPvP | Change build freely in the PvP panel | Free | [Official] |

Design rules [Rule of thumb]:
- **Respec price ≈ one session of play**, not a re-grind. Expensive respecs freeze the meta (players won't follow balance changes) and turn nerfs into feel-bad events.
- **Free respec for the build you nerfed**, for a week after the patch.
- **Respec stats, keep unlocks.** Kits and talents unlocked once stay unlocked; only point allocation moves.
- **Watch for exploits** of respecs: Deepwoken's Shrine of Order is used to qualify for expensive talents and then move points away ("effectively more points than intended", per the wiki). Either enforce talent requirements continuously, as Shrine of Ego does (it won't let you drop below a talent's requirement), or accept it as a skill expression.
- Log respecs (`BuildRespec`) to see whether players flee a nerfed build.

## 5. Power creep tracking

Per patch, record: median route damage, median EHP at max level, median ranked TTK, and the top-5 builds' share of picks. Falling TTK plus a growing top-5 pick share (less diversity) means creep. Compare with the power-ratio targets in [[Progression vs Skill in PvP]].

## Common mistakes

- Logging raw stat arrays or user ids in custom fields (cardinality limit, unusable charts).
- Logging per hit instead of per match.
- Acting on win rates from 200 games.
- Reading all tiers together; a beginner-friendly build looks broken in the pooled data.
- Nerfing a whole archetype for one outlier move.
- Hard counters plus expensive respecs: players locked out of the counter.
- Trusting client-reported results; results are decided and logged on the server ([[Anti-Exploit for Combat]]).

## Checklist

- [ ] Fixed archetype label vocabulary (≤ ~30 labels).
- [ ] `PvPResult`, `PvPMatchup`, `BuildRespec`, `KillTTK` logged server-side, batched.
- [ ] Own aggregation for the matchup matrix by patch and tier.
- [ ] Flag rule with Wilson intervals and a minimum sample.
- [ ] Each archetype has written good and bad matchups.
- [ ] Respec price set to about one session; free respec after nerfs.
- [ ] Creep metrics per patch.

## Sources

- AnalyticsService: LihFolk Vault V2 "Analytics and Funnels" and "Telemetry Events" (Creator Hub analytics pages and the `AnalyticsService` reference, as of October 2026): server-only, 3 custom fields, 8,000 combinations, 100 event names, daily aggregation
- Riot Games: [/dev: Balance Framework Update](https://www.leagueoflegends.com/en-us/news/dev/dev-balance-framework-update/) (win rate vs ban rate thresholds, Elite widened to top 0.5%, pro presence targets); [/dev: Champion Balance Framework](https://www.leagueoflegends.com/en-ph/news/dev/dev-champion-balance-framework/). Thresholds are from 2020–21 and may have changed.
- Deepwoken Wiki via MediaWiki API (2026-11-05): [Shrine of Ego](https://deepwoken.fandom.com/wiki/Deep_Shrines/Shrine_of_Ego) · [Shrine of Order](https://deepwoken.fandom.com/wiki/Deep_Shrines/Shrine_of_Order) · [Oaths](https://deepwoken.fandom.com/wiki/Oaths)
- [Guild Wars 2 Wiki: Structured PvP](https://wiki.guildwars2.com/wiki/Structured_PvP)
- Module and tests: ours, Lune 0.10.5

Related: [[Progression vs Skill in PvP]] · [[Normalised PvP Modes]] · [[Power Budget and Kit Balancing]] · [[Live Tuning and Balance Configs]] · [[Deepwoken Builds and Progression]] · [[Combat Systems MOC]]
