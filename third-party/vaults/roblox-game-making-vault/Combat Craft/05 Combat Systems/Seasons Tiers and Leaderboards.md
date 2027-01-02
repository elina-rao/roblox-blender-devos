---
tags: [combat, ranked, seasons, tiers, rank-decay, leaderboards, ordereddatastore, memorystore, datastore, luau, roblox]
source_confidence: high for data store and MemoryStore limits (Roblox docs fetched 2026-11-05 plus LihFolk cards), medium for tier/season design (League/Valorant official pages, reference games), season maths measured in Lune
updated: 2026-11-05
---
# Seasons Tiers and Leaderboards

> [!tldr]
> - **Tiers are a UI over points, points are a UI over MMR.** Use named tiers (Bronze → Master) for the visible ladder, plus **position-based apex titles** for the very top (Deepwoken's Chime of Conflict gives tiers by leaderboard position, e.g. Godseeker for ranks 2–10 and "Sovereign" for #1, per its wiki).
> - **Points per game converge towards hidden MMR** (+20 ± up to 8). A **3-loss demotion shield** after each promotion stops yo-yoing. Both are tested in Lune below.
> - **Decay**: let Glicko-2 RD grow while idle (matchmaking stays honest). Decay *visible* points only at the apex, with a **banked-days** model (League: Diamond banks 7 days per game up to 28, then loses 50 LP a day; apex tiers bank 1 day per game up to 14, then lose 75 LP a day, per Riot support).
> - **Seasons**: 8–12 weeks. **Soft reset** the MMR (`mean + (r − mean) × 0.5`, RD reopened to ≥ 150), hard reset the visible points. Rewards are **cosmetic and earned by games at a tier**, never stats (the Type Soul lesson).
> - **Leaderboards**: an `OrderedDataStore` per season (`Ranked1v1_S{n}`) for the durable board, written **from the profile on an interval**, never per match. The ordered **write** budget is `30 + 5 × players` per server per minute, and **list** is `5 + 2 × players`. A MemoryStore sorted map only for live "top this hour" boards. There's no rank-lookup API: read the top 100 and show "100+" outside it.

Labels: **Docs** · **Game** · **Measured** (Lune) · **Rule of thumb** · **Unverified**.

## Tier design

### Absolute vs relative tiers

| Model | How | Pros | Cons | Who |
|---|---|---|---|---|
| **Absolute thresholds** on points | Gold = 800–1199 points | Predictable, everyone can reach Gold | Distribution drifts each season | League, Valorant (below apex) |
| **Position-based** (leaderboard rank) | #1, top 10, top 50, top 250, top 1000 | Always scarce; no inflation | Can drop without playing; needs a reliable board | Deepwoken Chime of Conflict (Game, wiki) |
| **Percentile** | Top 1%, 5%, 20% | Scales with population | Needs a periodic job to compute cut-offs | Many esports titles |
| **Elo-number titles** | "Gold at 50K Elo" | Simple | Encourages grinding a non-converging number | Type Soul (a 50K Elo "Gold Rank" threshold, per a guide; that implies a cumulative, non-zero-sum score) |

**Recommendation for us (Rule of thumb):** absolute tiers on visible points up to Master, and **position titles above it** (top 50 / top 10 / #1 per season and per region). Position titles need the leaderboard read anyway, so they cost nothing extra.

### Visible ladder and maths (pure Luau, measured)

```lua
--!strict
-- Season.luau: pure tier, points and reset maths (no Roblox APIs).
-- MEASURED: 16 checks pass in Lune 0.10.5 (2026-11-05).

export type Tier = { name: string, minPoints: number }
export type RankState = { points: number, tierIndex: number, shield: number }

local Season = {}

-- Visible ladder (points, not MMR). Apex titles above Master are position-based.
Season.TIERS = table.freeze({
	{ name = "Bronze", minPoints = 0 },
	{ name = "Silver", minPoints = 400 },
	{ name = "Gold", minPoints = 800 },
	{ name = "Platinum", minPoints = 1200 },
	{ name = "Diamond", minPoints = 1600 },
	{ name = "Master", minPoints = 2000 },
}) :: { Tier }

function Season.tierFor(points: number): number
	local idx = 1
	for i, t in Season.TIERS do
		if points >= t.minPoints then
			idx = i
		end
	end
	return idx
end

-- Points per game: base +/- convergence towards hidden MMR.
-- mmrAsPoints maps MMR onto the points scale (e.g. displayRating - 1000).
function Season.pointsDelta(won: boolean, points: number, mmrAsPoints: number): number
	local base = 20
	local pull = math.clamp((mmrAsPoints - points) / 25, -8, 8)
	if won then
		return math.floor(base + pull + 0.5)
	end
	return -math.floor(base - pull + 0.5)
end

-- Demotion shield: after a promotion, 3 losses cannot drop you below the tier floor.
function Season.applyGame(s: RankState, won: boolean, mmrAsPoints: number): RankState
	local delta = Season.pointsDelta(won, s.points, mmrAsPoints)
	local points = math.max(0, s.points + delta)
	local floor = Season.TIERS[s.tierIndex].minPoints
	local shield = s.shield
	if points < floor and shield > 0 then
		points = floor
		shield -= 1
	end
	local newTier = Season.tierFor(points)
	if newTier > s.tierIndex then
		shield = 3
	end
	return { points = points, tierIndex = newTier, shield = shield }
end

-- Soft reset of hidden MMR: pull towards the mean and re-open uncertainty.
function Season.softReset(rating: number, rd: number, mean: number, keep: number, minRd: number): (number, number)
	return mean + (rating - mean) * keep, math.max(rd, minRd)
end

-- Season index by UTC time: used as the store/key suffix.
function Season.indexAt(t: number, epoch: number, lengthDays: number): number
	return (t - epoch) // (lengthDays * 86400)
end

return Season
```

Tested: tier boundaries (399 Bronze, 400 Silver); even MMR → ±20; underrated by 400 → +28/−12; overrated → +12/−28; promotion Silver → Gold grants shield 3; three shielded losses stay at the Gold floor, the fourth demotes; points never go below 0; soft reset 2100/RD 60 → 1800/RD 150, and a larger RD is kept; season index flips exactly at the 70-day boundary.

### Placement in the visible ladder

Don't run separate "placement matches" with their own rules. Glicko-2 RD already makes the first ~10 games move MMR fast ([[Rating Systems for PvP]]). For the **visible** rank:
- Hide the tier for the first **5 games** of a season ("Placing 3/5"). Then reveal it at `tierFor(mmrAsPoints × 0.8)`: slightly **below** MMR, so the first visible move is usually a promotion (Rule of thumb; Valorant also places players from their MMR, per Riot).
- Returning players start the season from their soft-reset MMR, so placements take 5 games, not 20.

## Decay

| What decays | How | When to use |
|---|---|---|
| **Hidden MMR uncertainty** | Glicko-2 `φ' = sqrt(φ² + σ²)` per idle period, capped at RD 350 | Always. It's honest: the system really knows less about an idle player |
| **Visible points, apex only** | Banked days: each game banks N days up to a cap; when the bank is empty, lose X points a day, floored at the tier below | Diamond/Master and position titles, so the top of the board shows active players |
| **Visible points, everyone** | — | Don't. It punishes casual players for having a life |

League's numbers (Riot support, current page): Diamond banks **7 days per game, max 28**, then **−50 LP a day**. Master and above bank **1 day per game, max 14**, then **−75 LP a day**, and decaying apex players drop to Diamond II. For a smaller Roblox game, start gentler (Rule of thumb): Master banks 5 days per game up to 21, then −25 points a day, floored at 2000.

Position titles (top 50 and up) also need **activity**: count only players with ≥ N games in the last 14 days, or the board fills with retired accounts.

## Seasons and resets

| Decision | Recommendation | Why |
|---|---|---|
| Length | 8–12 weeks (Rule of thumb) | Long enough to climb, short enough to restart hope |
| Hidden MMR | **Soft reset**: `mean + (r − mean) × 0.5`, RD = max(RD, 150) | Keeps matchmaking roughly right in week 1, reopens movement |
| Visible points | **Hard reset** to placement | A fresh ladder is the point of a season |
| Rewards | Cosmetic, by **wins at a tier** (e.g. 20 wins at Gold or higher), plus a title for the peak position | Rewards activity at a level, not one lucky peak; nothing to boost for power |
| Leaderboard | New store per season, old one kept read-only for the Hall of Fame | No mass deletes; history preserved |
| Balance patches | Ship big balance changes **at** season start, not mid-season | Players accept rating noise when everything resets |
| Timing | Season boundaries in **UTC**, computed at write time | Servers that live across the boundary switch over correctly |

Type Soul and TSB both reference "seasons" (TSB's games.gg coverage mentions a gamepass character usable in 3v3 ranked "until the current season ends"), but neither publishes a reset formula ([[Ranked in Roblox Combat Games]]).

### Storing season state in the profile (follow the LihFolk safe DataStore rules)

```lua
-- Profile schema fragment (session-locked profile, e.g. ProfileStore)
Ranked1v1 = {
	mmr = { rating = 1500, rd = 350, vol = 0.06 }, -- hidden, persists across seasons
	season = 0, -- index this block belongs to
	points = 0, tierIndex = 1, shield = 0, placed = 0, -- visible, reset each season
	wins = 0, games = 0, peakPoints = 0,
	bankDays = 0, lastGameAt = 0, -- apex decay
	strikes = 0, lockedUntil = 0, -- leaver penalties
	appliedMatches = {}, -- ring buffer of last 20 matchIds (idempotency)
	rewardsClaimed = {}, -- [seasonIndex] = true
}
```

- **Lazy rollover**: when a profile loads (or a match is applied) and `season ~= currentIndex`, archive the old block's summary (`history[season] = { peakPoints, wins, tier }`), soft-reset `mmr`, and zero the visible fields. No mass job is needed.
- Season-end rewards are granted at that rollover, **idempotently** (`rewardsClaimed[season]`).
- All writes happen inside the session that owns the profile. Never `UpdateAsync` another server's live profile. Penalties found later go through ProfileStore `MessageAsync` ([[Cross-Server Matchmaking on Roblox]]).

## Leaderboards

### OrderedDataStore vs MemoryStore sorted map

| | OrderedDataStore | MemoryStore sorted map |
|---|---|---|
| Durable | Yes, until you delete it | No: TTL max 45 days |
| Values | **Integers only**, no versioning, no metadata | Any value up to 32 KB, plus a sort key |
| Read top N | `GetSortedAsync(ascending, pageSize 1–100)` → pages | `GetRangeAsync(direction, 1–200)` |
| Server budgets (Docs) | Read `60 + 40n`, **write `30 + 5n`**, **list `5 + 2n`** per server per minute | `1,000 + 120 × CCU` units/min for the whole experience; one unit per returned item |
| Best for | Season and all-time boards | Live boards (current hour, event), queues |

Facts (Docs, 2026-11-05): standard store keys up to **50 characters**, values up to **4,194,304 characters**. Per-key throughput across servers is 25 MB/min read and 4 MB/min write. Experience-level ordered limits: read `300 + 40 × CCU`, write `300 + 20 × CCU`, list `300 + 2 × CCU` per minute. `BatchGetAsync` works on ordered stores only, and each key counts as one read (LihFolk).

### Our board recipe

1. Store: `Ranked1v1_S{seasonIndex}` (plus `_EU`, `_NA`... if you show regional boards). Key `u_{UserId}` (a static pattern for right-to-be-forgotten templates).
2. Value: an **integer** of the visible points (or `math.floor(displayRating)` for an MMR board; never the raw rating, see [[Rating Systems for PvP]]). Tie-break: `points × 1000 + (999 − min(999, daysSinceLastWin))` if you need deterministic ordering.
3. Write **from the profile** every 2–3 minutes and on leave, only if changed, only for loaded profiles, never from Studio test sessions. Match servers write at match end only if their budget allows. The lobby rewrites anyway.
4. Read top 100 once per server per 60–120 s with a random offset, cache it, and publish each player's rank as an attribute (`-1` = 100+). Fall back to a server-local ranking when the store is unavailable (LihFolk).
5. Position titles (top 50 / top 10 / #1) come from that cached top-100 read. Re-check activity before awarding.
6. Admin removal: remove the board key **and** set a profile flag so the next write is skipped (cheaters, win-traders; [[Ranked Integrity - Smurfs Leavers Boosting]]).
7. Old season stores: keep read-only for the Hall of Fame. Schedule deletion requests to include them.

The budget check: a 30-player lobby server may write ordered entries `30 + 150 = 180` times a minute across **all** boards. One season board at a 120 s interval costs ~15 writes a minute. Fine. Five regional boards plus an all-time one per player per match end is not fine.

## Common mistakes

- Tiers computed from raw MMR, so the visible rank wobbles every game. Use points that converge.
- No demotion shield: players bounce between tiers and quit at the boundary.
- Decaying everyone's visible rank.
- Hard-resetting MMR each season. Week 1 becomes stomp week.
- Writing the leaderboard per match, or from both the match server and the lobby without a "changed" check.
- Board as the source of truth, so a cheater's score can't be fixed. The profile is the truth; the board is an index.
- Deleting thousands of entries to reset a season instead of switching to a new store name.
- Local time for season boundaries.
- Stat or power rewards for rank (Type Soul's legendary rerolls and SP elixirs; [[Type Soul Combat Breakdown]]).
- Showing exact ranks for everyone. There's no API for rank #20,000; show the top 100 and tiers.

## Checklist

- [ ] Ladder: Bronze → Master by points, position titles above.
- [ ] Points converge towards MMR; 3-loss shield after promotion.
- [ ] 5-game visible placement, revealed slightly below MMR.
- [ ] RD grows while idle; apex-only visible decay with banked days.
- [ ] Season length, soft-reset constants and UTC epoch in one config module ([[Live Tuning and Balance Configs]]).
- [ ] Lazy season rollover in the profile, rewards idempotent per season.
- [ ] One ordered store per season and region, `u_{UserId}` keys, interval writes from the profile.
- [ ] Top-100 cached read with fallback; rank attribute published.
- [ ] Admin removal tool plus profile flag.
- [ ] `Season.luau` tests run in Lune in CI.

## Related

[[Rating Systems for PvP]] · [[Cross-Server Matchmaking on Roblox]] · [[Ranked Integrity - Smurfs Leavers Boosting]] · [[Ranked in Roblox Combat Games]] · [[Live Tuning and Balance Configs]] · [[Combat HUD Design]] · [[Combat Systems MOC]]

## Sources

- Roblox docs, Data store error codes and limits (budgets, key/value sizes, per-key throughput; fetched 2026-11-05): https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits
- Roblox docs, OrderedDataStore / MemoryStoreSortedMap references (via LihFolk cards verified 2026-10-29): https://create.roblox.com/docs/reference/engine/classes/OrderedDataStore · https://create.roblox.com/docs/reference/engine/classes/MemoryStoreSortedMap
- Riot support, Placements, promotions, demotions and decay (banked days): https://support.riotgames.com/en-us/league-of-legends/gameplay/placements-promotions-series-demotions-and-decay/
- Riot, Ask VALORANT – Rank Rating Edition (placement from MMR, convergence): https://playvalorant.com/en-us/news/dev/ask-valorant-rank-rating-edition/
- Deepwoken wiki, Chime of Conflict (position tiers, minimum Elo 500), via search excerpt 2026-11-05: https://deepwoken.fandom.com/wiki/Chime_of_Conflict
- Type Soul ranked guides (Elo leaderboard, 50K Elo "Gold Rank" claim): https://typesoul.pages.dev/ranked · https://www.droidgamers.com/guides/type-soul-ranked-rewards/
- games.gg, TSB Cosmic Update rundown (2026-05-21; 3v3 Elo, season wording): https://games.gg/roblox/guides/the-strongest-battlegrounds-cosmic-update-rundown/
- LihFolk Vault V2: OrderedDataStores and Leaderboards; Global Leaderboards End to End; Session Locking and Profile Libraries
