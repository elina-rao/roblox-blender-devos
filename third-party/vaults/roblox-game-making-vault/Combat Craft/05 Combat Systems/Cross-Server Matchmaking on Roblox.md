---
tags: [combat, ranked, matchmaking, memorystore, messagingservice, teleportservice, reserved-servers, datastore, luau, roblox]
source_confidence: high for API facts (Roblox docs Oct-Nov 2026 via LihFolk reference cards, re-checked pages 2026-11-05), medium for architecture (LihFolk worked design, DevForum module), pairing logic measured in Lune, service code untested
updated: 2026-11-05
---
# Cross-Server Matchmaking on Roblox

> [!tldr]
> - **Two tools, often both.** Roblox's built-in **custom matchmaking** (Creator Dashboard → Configure → Custom Matchmaking) scores *existing servers* for a joining player: latency, occupancy, friends and up to **2 custom signals** built on **5 player attributes** (read from a data store) and **5 server attributes** (`MatchmakingService:SetServerAttribute`). It can't hold players until a 1v1 exists. For ranked you build a **queue**: MemoryStore + one elected matcher + `TeleportAsync` into a **reserved server** made from a GUID.
> - **Shape:** lobby servers write tickets → one leader (lease in a hash map) pairs them every ~2 s → claims tickets with compare-and-set `UpdateAsync` → writes a match record → tells lobbies (MessagingService fast path + a poll of searching players as the reliable path) → lobbies teleport with `TeleportOptions.ReservedServerId = HttpService:GenerateGUID(false)`. `ReserveServerAsync` is marked **deprecated** on the TeleportService reference page.
> - **Window widens with wait**, but both players' windows must accept the gap (mutual window). Region opens up after ~30 s. Past ~120 s, offer a fallback (unranked match, bot sparring) and say so honestly.
> - **Results are applied on the match server** to session-locked profiles, idempotently (matchId stored in the profile). Never `UpdateAsync` a player's profile key from a server that doesn't hold the session; use ProfileStore's `MessageAsync` for anything delivered later.
> - **Measured:** the pure `Pairing` module (window, region relax, recent-opponent block, no self-pair, fallback) passes 13 checks in Lune 0.10.5. **The MemoryStore/Teleport service code is untested.**

Revised 2026-11-05: the match record TTL is 1,800 s (was 600 s) so it outlives a worst-case 12.3 min match and late spectator checks, and the record now carries `mode`, `policy`, `arena` and `buildId` (teleport data adds `buildId` as a diagnostic only), per [[1v1 Arena Mode Spec]].

Labels: **Docs** = Roblox Creator docs (as of Oct–Nov 2026) · **LihFolk** = LihFolk vault design note · **Measured** = ran in Lune · **Rule of thumb** · **Unverified**.

## Built-in matchmaking vs your own queue

| Need | Built-in custom matchmaking | Own queue |
|---|---|---|
| Put players in a **lobby** near them, with similar rating | Yes: latency signal plus a numerical custom signal on an `Elo` player attribute | Overkill |
| **1v1 / 2v2 / 3v3 that start at once** with similar rating | No: it scores servers for one joiner, never waits for a roster | **Yes** |
| Keep a party together vs a party | Friends signal only | Yes (party = one ticket) |
| Cost | Free, no MemoryStore budget | MemoryStore units, code, failure handling |

Built-in signal formulas worth knowing (Docs, "Attributes and signals"):

| Signal | Score |
|---|---|
| Latency | `1 − min(100, deltaPingMs)/100`, delta above the player's best reachable ping |
| Occupancy | `playersInServer / capacity` |
| Numerical player signal (your attribute) | `1 − min(|serverAggregate − joinerValue| / maxRelevantDifference, 1)`, aggregate = average or sum |
| Categorical | cluster `sameAttr / occupancy` or diversify `1 − sameAttr / occupancy` |

Limits per game: **2 custom signals, 5 player attributes, 5 server attributes** (Docs, "Customize matchmaking"). `SetServerAttribute(name, value)` caps name and value at 50 characters and returns success plus an error message. `InitializeServerAttributesForStudio` exists for Studio tests (Docs, MatchmakingService). Player attributes read a data store key template containing `{UserId}` and a JSON value path.

**Recommended hybrid for us:** built-in matchmaking places players into a low-latency lobby (default signals), optionally with a custom `Ranked1v1Display` signal so lobbies cluster by skill. The lobby runs the ranked queue below. Whether the built-in signals affect reserved servers or `TeleportAsync` destinations isn't stated in the docs (Unverified). Assume they only drive public server choice.

## Architecture

```
Lobby A ┐  ticket (sorted map "RQ_1v1", key = userId, TTL 60 s, refreshed)
Lobby B ┼────────────────────────────────▶  Leader (lease "lease_RQ_1v1" in hash map)
Lobby C ┘                                    │ Pairing.run every 2 s
   ▲                                         │ claim both tickets (UpdateAsync CAS)
   │ MessagingService "RankedAssign" ◀───────┤ write match record (hash map, TTL 30 min)
   │ + poll "assign_<userId>" for searchers  │ remove tickets
   ▼                                         ▼
TeleportAsync(matchPlace, {players}, options.ReservedServerId = record.serverId)
   ▼
Match server: validate arrivals against the record → fight → apply results to profiles → teleport home
```

Why a **sorted map** for tickets here rather than a `MemoryStoreQueue` (the LihFolk design uses a queue + hash map): a 1v1 queue is small, the leader wants to see *everyone* each cycle, and **cancelling is just `RemoveAsync(key)`**. A queue can't remove one arbitrary item; its `RemoveAsync` takes a read id and removes the whole batch (Docs). The DevForum MatchmakingService module also uses sorted maps (GitHub). For a battle-royale-sized queue with thousands searching, prefer the LihFolk queue design.

## API facts this relies on (Docs, via LihFolk reference cards verified 2026-10-29)

| Fact | Value |
|---|---|
| MemoryStore request units | `1,000 + 120 × CCU` per minute, whole experience. Hash map `UpdateAsync` costs at least 2 |
| One sorted map or queue | 1,000,000 items, 100 MB, ~100,000 units/min (the memory-stores guide cites ~30,000 per partition as an estimate) |
| Memory quota | `64 KB + 1.2 KB × users` |
| `GetRangeAsync` | 1–200 items per call, one unit per item returned |
| Expiration | max 3,888,000 s (45 days) |
| `UpdateAsync` transform | May re-run under contention; return `nil` to cancel. So it must be pure |
| MessagingService | Best effort, typically 1–2 s; 1 kB message; receive per topic `40 + 80 × servers` per min |
| TeleportAsync | Server only, max 50 players per call; only one routing field per `TeleportOptions` |
| Reserved server | `TeleportOptions.ReservedServerId` = any GUID; the first use creates the server, reuse rejoins it |
| Detect reserved server | `game.PrivateServerId ~= ""` and `game.PrivateServerOwnerId == 0` |
| Teleport data | Travels through the client, so it's spoofable. Treat it as a hint only |

## Pairing logic (pure Luau, ran in Lune)

```lua
--!strict
-- ServerScriptService/Ranked/Pairing.luau: pure 1v1 pairing for one cycle.
-- MEASURED: 13 checks pass in Lune 0.10.5 (2026-11-05).

export type Ticket = {
	id: string,
	userId: number,
	rating: number, -- server-side matchmaking rating (never from the client)
	at: number, -- os.time() when queued
	region: string, -- coarse bucket, e.g. "eu", "na-east"
	recent: { number }?, -- userIds faced recently (anti win-trading)
}

export type Config = {
	baseWindow: number, -- rating gap accepted at once
	growPerSec: number, -- window growth per second waited
	maxWindow: number,
	regionRelaxAfter: number, -- seconds before any region is accepted
	maxWait: number, -- after this, fallback (bot, casual, smaller mode)
}

local Pairing = {}

Pairing.DEFAULT_CONFIG = table.freeze({
	baseWindow = 75,
	growPerSec = 5,
	maxWindow = 400,
	regionRelaxAfter = 30,
	maxWait = 120,
}) :: Config

function Pairing.window(t: Ticket, now: number, cfg: Config): number
	return math.min(cfg.maxWindow, cfg.baseWindow + cfg.growPerSec * math.max(0, now - t.at))
end

local function facedRecently(a: Ticket, b: Ticket): boolean
	for _, id in a.recent or {} do
		if id == b.userId then
			return true
		end
	end
	for _, id in b.recent or {} do
		if id == a.userId then
			return true
		end
	end
	return false
end

-- Both players' windows must accept the gap (mutual), so a long-waiting
-- player cannot drag a fresh player into a lopsided match.
function Pairing.compatible(a: Ticket, b: Ticket, now: number, cfg: Config): boolean
	if a.userId == b.userId or facedRecently(a, b) then
		return false
	end
	local gap = math.abs(a.rating - b.rating)
	if gap > math.min(Pairing.window(a, now, cfg), Pairing.window(b, now, cfg)) then
		return false
	end
	if a.region ~= b.region then
		if now - a.at < cfg.regionRelaxAfter or now - b.at < cfg.regionRelaxAfter then
			return false
		end
	end
	return true
end

-- Oldest ticket picks first; it takes the closest compatible rating.
-- Returns pairs, tickets still waiting, and tickets past maxWait (fallback).
function Pairing.run(tickets: { Ticket }, now: number, cfg: Config): ({ { Ticket } }, { Ticket }, { Ticket })
	local order = table.clone(tickets)
	table.sort(order, function(x, y)
		if x.at ~= y.at then
			return x.at < y.at
		end
		return x.id < y.id -- deterministic tie-break
	end)
	local used: { [string]: boolean } = {}
	local result: { { Ticket } } = {}
	for i, a in order do
		if used[a.id] then
			continue
		end
		local best: Ticket? = nil
		local bestGap = math.huge
		for j = i + 1, #order do
			local b = order[j]
			if not used[b.id] and Pairing.compatible(a, b, now, cfg) then
				local gap = math.abs(a.rating - b.rating)
				if gap < bestGap then
					best, bestGap = b, gap
				end
			end
		end
		if best then
			used[a.id], used[best.id] = true, true
			table.insert(result, { a, best })
		end
	end
	local waiting: { Ticket } = {}
	local expired: { Ticket } = {}
	for _, t in order do
		if not used[t.id] then
			table.insert(if now - t.at >= cfg.maxWait then expired else waiting, t)
		end
	end
	return result, waiting, expired
end

return Pairing
```

Tested (Lune): window 75 → 175 after 20 s → capped at 400; close pair formed, far player waits; **mutual window** blocks a 60 s-old ticket from grabbing a 0 s ticket 200 apart, but allows it once both waited; oldest takes the closest rating; cross-region blocked at 10 s, allowed at 31 s; recent opponent blocked from either side; duplicate tickets of one user never self-pair; 130 s ticket goes to fallback; 200 random tickets → 100 pairs, nobody twice. O(n²) per cycle is fine up to a few hundred searchers.

Default numbers are **rules of thumb**. Tune them from logs: p50/p90 queue time against the rating gap of formed matches.

## Service sketch (strict Luau, UNTESTED)

```lua
--!strict
-- ServerScriptService/Ranked/RankedQueue.luau (UNTESTED sketch: run two-server tests before use)
local HttpService = game:GetService("HttpService")
local MemoryStoreService = game:GetService("MemoryStoreService")
local MessagingService = game:GetService("MessagingService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TeleportService = game:GetService("TeleportService")
local Pairing = require(script.Parent.Pairing)

local MATCH_PLACE_ID = 0 -- your ranked arena place
local TICKET_TTL = 60 -- refreshed every 20 s while searching
local LEASE_TTL, LEASE_RENEW, CYCLE = 15, 5, 2
local TOPIC = "RankedAssign"
local MATCH_TTL = 1800 -- outlives the longest match (~12.3 min) plus late spectator checks (1v1 Arena Mode Spec)
local MODE, POLICY = "Ranked1v1", "template" -- POLICY = StatPolicy id
local ARENAS = { "Ring_Temple" } -- arenas with identical metrics; the leader picks, never a player

local tickets = MemoryStoreService:GetSortedMap("RQ_1v1")
local state = MemoryStoreService:GetHashMap("RQ_State") -- lease, matches, assignments

type Ticket = Pairing.Ticket
type MatchRecord = {
	serverId: string,
	members: { number },
	createdAt: number,
	mode: string, -- "Ranked1v1" | "Casual1v1"
	policy: string, -- StatPolicy id: "template" (ranked) | "compress" (casual)
	arena: string, -- picked by the leader
	buildId: string, -- the leader's ReplicatedStorage BuildId (trusted diagnostic)
}

local RankedQueue = {}
local searching: { [Player]: Ticket } = {}
local teleporting: { [number]: boolean } = {}

-- Callers inject server-side facts (rating from the session-locked profile, region bucket, recent opponents).
export type Deps = {
	ratingOf: (Player) -> number?,
	regionOf: (Player) -> string,
	recentOf: (Player) -> { number },
	canQueue: (Player) -> (boolean, string?), -- eligibility, queue bans, not in combat
}
local deps: Deps

local function try<T>(label: string, fn: () -> T): (boolean, T?)
	for attempt = 1, 3 do
		local ok, result = pcall(fn)
		if ok then
			return true, result
		end
		warn(`[Ranked] {label} failed ({attempt}): {result}`)
		task.wait(attempt * 0.5 + math.random())
	end
	return false, nil
end

------------------------------------------------------------------ lobby side

function RankedQueue.join(player: Player): (boolean, string?)
	if searching[player] then
		return false, "already searching"
	end
	local allowed, why = deps.canQueue(player)
	if not allowed then
		return false, why
	end
	local rating = deps.ratingOf(player)
	if rating == nil then
		return false, "profile not loaded"
	end
	local t: Ticket = {
		id = HttpService:GenerateGUID(false),
		userId = player.UserId,
		rating = rating,
		at = os.time(),
		region = deps.regionOf(player),
		recent = deps.recentOf(player),
	}
	local ok = try("ticket write", function()
		return tickets:SetAsync(tostring(player.UserId), t, TICKET_TTL)
	end)
	if not ok then
		return false, "matchmaking busy"
	end
	searching[player] = t
	player:SetAttribute("RankedSearching", true) -- UI only; server never reads it back as truth
	return true, nil
end

function RankedQueue.leave(player: Player)
	if not searching[player] then
		return
	end
	searching[player] = nil
	player:SetAttribute("RankedSearching", nil)
	-- Removing the key is the cancel. If the leader already claimed it, the assign is ignored below.
	pcall(function()
		tickets:RemoveAsync(tostring(player.UserId))
	end)
end

-- Refresh TTL only while our ticket is still "searching" (never overwrite a claim).
local function refreshTickets()
	for player, t in searching do
		pcall(function()
			tickets:UpdateAsync(tostring(player.UserId), function(old: any)
				if type(old) == "table" and old.id == t.id and old.claimedBy == nil then
					return old
				end
				return nil
			end, TICKET_TTL)
		end)
	end
end

local function deliver(matchId: string)
	local ok, rec = pcall(function()
		return state:GetAsync("match_" .. matchId)
	end)
	if not ok or type(rec) ~= "table" then
		return
	end
	local record = rec :: MatchRecord
	local here: { Player } = {}
	for _, userId in record.members do
		local p = Players:GetPlayerByUserId(userId)
		if p and searching[p] and not teleporting[userId] then
			teleporting[userId] = true
			searching[p] = nil
			table.insert(here, p)
		end
	end
	if #here == 0 then
		return
	end
	local options = Instance.new("TeleportOptions")
	options.ReservedServerId = record.serverId
	options:SetTeleportData({ matchId = matchId, buildId = record.buildId }) -- lookup + diagnostic only; the match server re-reads the record
	local sent = try("TeleportAsync", function()
		return TeleportService:TeleportAsync(MATCH_PLACE_ID, here, options)
	end)
	if not sent then
		for _, p in here do
			teleporting[p.UserId] = nil
			p:SetAttribute("RankedSearching", nil) -- tell the UI: failed, queue again
		end
	end
end

------------------------------------------------------------------ leader side

local function holdLease(): boolean
	local me, now = game.JobId, os.time()
	local ok, result = pcall(function()
		return state:UpdateAsync("lease_RQ_1v1", function(old: any)
			if old == nil or (type(old) == "table" and (old.owner == me or now - (old.at or 0) > LEASE_TTL)) then
				return { owner = me, at = now }
			end
			return nil
		end, LEASE_TTL)
	end)
	return ok and type(result) == "table" and result.owner == me
end

local function claim(t: Ticket, matchId: string): boolean
	local ok, result = pcall(function()
		return tickets:UpdateAsync(tostring(t.userId), function(old: any)
			if type(old) == "table" and old.id == t.id and old.claimedBy == nil then
				old.claimedBy = matchId
				return old
			end
			return nil
		end, TICKET_TTL)
	end)
	return ok and result ~= nil
end

local function unclaim(t: Ticket, matchId: string)
	pcall(function()
		tickets:UpdateAsync(tostring(t.userId), function(old: any)
			if type(old) == "table" and old.claimedBy == matchId then
				old.claimedBy = nil
				return old
			end
			return nil
		end, TICKET_TTL)
	end)
end

local function runCycle()
	local ok, page = pcall(function()
		return tickets:GetRangeAsync(Enum.SortDirection.Ascending, 200) -- one page; page further if >200 searchers
	end)
	if not ok or type(page) ~= "table" then
		task.wait(2 + math.random() * 2)
		return
	end
	local list: { Ticket } = {}
	for _, item in page do
		local v = item.value
		if type(v) == "table" and type(v.id) == "string" and v.claimedBy == nil then
			table.insert(list, v :: Ticket)
		end
	end
	local now = os.time()
	local pairsFound, _, expired = Pairing.run(list, now, Pairing.DEFAULT_CONFIG)

	for _, pair in pairsFound do
		if not holdLease() then
			return -- lost leadership: stop; tickets stay for the next leader
		end
		local matchId = HttpService:GenerateGUID(false)
		local a, b = pair[1], pair[2]
		if not claim(a, matchId) then
			continue
		end
		if not claim(b, matchId) then
			unclaim(a, matchId)
			continue
		end
		local record: MatchRecord = {
			serverId = HttpService:GenerateGUID(false), -- becomes the reserved server on first teleport
			members = { a.userId, b.userId },
			createdAt = now,
			mode = MODE,
			policy = POLICY,
			arena = ARENAS[math.random(#ARENAS)],
			buildId = tostring(ReplicatedStorage:GetAttribute("BuildId") or "unknown"),
		}
		local wrote = try("match write", function()
			return state:SetAsync("match_" .. matchId, record, MATCH_TTL)
		end)
		if not wrote then
			unclaim(a, matchId)
			unclaim(b, matchId)
			continue
		end
		for _, t in pair do
			pcall(function()
				state:SetAsync("assign_" .. t.userId, matchId, 120)
				tickets:RemoveAsync(tostring(t.userId))
			end)
		end
		pcall(function()
			MessagingService:PublishAsync(TOPIC, matchId) -- fast path only
		end)
	end

	-- Fallback: mark expired tickets so their lobby offers unranked/bot play.
	for _, t in expired do
		pcall(function()
			state:SetAsync("assign_" .. t.userId, "timeout", 60)
			tickets:RemoveAsync(tostring(t.userId))
		end)
	end
end

------------------------------------------------------------------ start

function RankedQueue.start(injected: Deps)
	deps = injected
	pcall(function()
		MessagingService:SubscribeAsync(TOPIC, function(message)
			if type(message.Data) == "string" then
				task.spawn(deliver, message.Data)
			end
		end)
	end)
	-- Reliable path: poll only players who are searching.
	task.spawn(function()
		local tick = 0
		while true do
			task.wait(3)
			tick += 1
			if tick % 7 == 0 then
				refreshTickets() -- about every 21 s
			end
			for player in searching do
				local ok, value = pcall(function()
					return state:GetAsync("assign_" .. player.UserId)
				end)
				if ok and value == "timeout" then
					RankedQueue.leave(player)
					player:SetAttribute("RankedTimeout", true) -- UI offers the fallback
				elseif ok and type(value) == "string" then
					task.spawn(deliver, value)
				end
			end
		end
	end)
	-- Leader loop, staggered so servers that boot together don't all contend.
	task.spawn(function()
		task.wait(math.random() * LEASE_RENEW)
		while true do
			if holdLease() then
				local deadline = os.clock() + LEASE_RENEW
				while os.clock() < deadline do
					runCycle()
					task.wait(CYCLE)
				end
			else
				task.wait(LEASE_RENEW)
			end
		end
	end)
	Players.PlayerRemoving:Connect(function(p)
		RankedQueue.leave(p)
		teleporting[p.UserId] = nil
	end)
end

return RankedQueue
```

Known gaps in the sketch: no paging past 200 searchers; no party tickets (see LihFolk's party-as-one-ticket rule); the `GetRangeAsync` result fields (`key`, `value`, `sortKey`) should be re-checked against the current reference; a sweeper for `assign_` keys whose match record expired is missing. The remote that calls `join` must be rate limited and must not accept any rating or region argument ([[Anti-Exploit for Combat]]).

## The match server

1. On `PlayerAdded`, read `matchId` from `player:GetJoinData().TeleportData` (a hint), then `GetAsync("match_" .. matchId)` from MemoryStore. **Default deny**: kick anyone not in `members`, and anyone arriving on a server that isn't reserved.
2. Load the profile (session lock). Freeze the fight until **both** have arrived, or until a 30–45 s timeout (Rule of thumb, LihFolk).
3. No-show: **void the match** (no rating change for anyone). Record a no-show strike only if your logs show the player was in the lobby when the teleport fired. Teleport failures happen ([[Ranked Integrity - Smurfs Leavers Boosting]]).
4. **Leaving mid-match = loss.** Resolve the result inside `PlayerRemoving` *before* the profile's session ends.
5. Equalise builds if your game has stat progression (see [[Ranked in Roblox Combat Games]] for why).
6. After the result is applied, teleport both home. The lobby place is a plain `TeleportAsync` with no options.

### Applying the result safely (follow the LihFolk safe DataStore rules)

| Rule | Why |
|---|---|
| Rating lives in the **session-locked profile** (ProfileStore or your own lease-fenced `UpdateAsync` profile) | One owner at a time; no duplicated or lost games after teleports |
| Write `matchId` into a short ring buffer in the profile (`AppliedMatches`, last 20) **in the same change** as the rating | A retried or replayed result can't apply twice |
| Compute both players' updates from **pre-match** values, then write both | [[Rating Systems for PvP]] |
| Log the match once to a `RankedMatches` data store keyed by `matchId` (players, ratings before/after, duration, end reason, server JobId) | Appeals, win-trade detection, season audits |
| Penalties issued later (a review finds win-trading) go through ProfileStore `MessageAsync`, or a pending-actions store the player's own session applies on load | Never `UpdateAsync` a player's profile key from a server that doesn't hold its session: it bypasses the lock |
| Match server crashes before the result → match void | Better than a guessed result. Both players see "match voided" on return |
| Leaderboard writes come **from the profile**, on an interval, never per match | Ordered stores have small write budgets ([[Seasons Tiers and Leaderboards]]) |

## Region and ping

- Roblox gives you the **player's country** (`LocalizationService:GetCountryRegionForPlayerAsync(player)`) and **the player's ping to the current server** (`Player:GetNetworkPing()`). It doesn't document where a **reserved** server will be hosted when you teleport a group (Unverified; community belief is that it follows the teleporting players). So the practical lever is **don't pair players from far-apart regions early**.
- Bucket countries into 4–6 coarse regions (NA-East, NA-West, SA, EU, Asia, Oceania). Same-region only for the first ~30 s, then neighbouring regions, then anyone (the `regionRelaxAfter` rule). Rule of thumb.
- Log `GetNetworkPing()` for both players during each match. If p90 ranked ping is over ~150 ms, tighten the region rule and accept longer queues. A Deepwoken-style parry game is decided by latency ([[Ping and Parry Fairness]], [[Network Feel and Latency Budgets]]).
- Show both players' ping bars in the match HUD. It cuts down "lag" accusations.

## Low-population fallbacks

At launch, at night, or in small regions a 1v1 queue may never pop. In order of preference (Rule of thumb):

1. **Show live numbers honestly**: "12 searching, est. 40 s". The leader publishes the count once per cycle (MessagingService). Lobbies never poll the size themselves.
2. **Widen faster when the pool is small** (scale `growPerSec` by `1 / searchingCount`).
3. **Open regions earlier** when the pool is small.
4. **Scheduled ranked hours** (for example evenings in each region) concentrate players. Many small competitive games do this.
5. After `maxWait`: offer **unranked** with the same opponent pool, or **bot sparring** that rewards nothing ranked.
6. Never make up a result to clear the queue, and never pair across a 600+ gap silently. If you must, **cut the rating stakes** (lower the K, or update only the underdog's rating upwards).

Type Soul's May 2026 log says its queues pop in 0–1 s whenever anyone is queued. That's an "always pair" policy, which trades match quality for zero wait at low population ([[Type Soul Combat Breakdown]]).

## Budget (2,000 CCU, 200 searching, rough)

| Op | Units/min |
|---|---|
| Leader `GetRangeAsync` (30 cycles × ~200 items) | ~6,000 |
| Claims + match writes + assigns + removes (~40 matches/min) | ~500 |
| Ticket refresh (200 × 3) | ~1,200 |
| Lobby polls of searchers (200 × 20) | ~4,000 |
| Lease attempts (60 servers × 12 × 2) | ~1,440 |
| **Total** | **~13,000 of 241,000** |

The read cost per cycle grows with searchers (one unit per item returned). Past ~1,000 searchers, switch to rating-banded maps or the queue design.

## Common mistakes

- Using built-in matchmaking alone for ranked and wondering why players land in random 1v1s. It picks servers, not opponents.
- `ReserveServerAsync` + access codes in new code. Generate a GUID for `ReservedServerId`.
- Every lobby runs the matcher → double matches. One leader with a lease, plus CAS claims as the final guard.
- A non-pure `UpdateAsync` transform (reads `os.time()` or yields inside). It can re-run, so compute outside.
- Client sends its rating or region with the join remote. Read both on the server.
- Trusting teleport data on the match server instead of the MemoryStore record.
- Updating ratings from a lobby or from a server that doesn't hold the profile session.
- Leaver handling after `EndSession`: the loss never saves. Resolve the match first.
- Queue size polled by every lobby (`GetSizeAsync` / `GetRangeAsync`) for the UI. Broadcast it from the leader.
- No fallback: a queue that silently never pops loses players faster than a bad match.

## Checklist

- [ ] Decision written down: built-in matchmaking for lobbies, queue for ranked.
- [ ] Tickets carry server-side rating, region and recent opponents only.
- [ ] One leader per queue (lease), CAS claims, unclaim on partial failure.
- [ ] Match record carries mode, policy, arena and buildId; its TTL (1,800 s) outlives the longest match.
- [ ] Assignments via MessagingService and a scoped poll.
- [ ] `TeleportAsync` with a GUID `ReservedServerId`, `pcall` plus a `TeleportInitFailed` retry.
- [ ] Match server: default-deny arrivals, both-arrived-or-void, leave = loss resolved before session end.
- [ ] Result applied idempotently (matchId in profile) and logged by matchId.
- [ ] Pairing module tests run in Lune in CI.
- [ ] Queue time p50/p90, match rating gap and ranked ping p90 logged per region.
- [ ] Two-server live test (Team Test does not reproduce cross-server matchmaking).

## Related

[[Rating Systems for PvP]] · [[Ranked Integrity - Smurfs Leavers Boosting]] · [[Seasons Tiers and Leaderboards]] · [[Ranked in Roblox Combat Games]] · [[Anti-Exploit for Combat]] · [[Ping and Parry Fairness]] · [[Combat Controls Accessibility and Device Fairness]] · [[Combat Systems MOC]]

## Sources

- Roblox docs: Attributes and signals (built-in signal formulas): https://create.roblox.com/docs/matchmaking/attributes-and-signals · Customize matchmaking (limits, key template): https://create.roblox.com/docs/matchmaking/customize-matchmaking · MatchmakingService reference: https://create.roblox.com/docs/reference/engine/classes/MatchmakingService (all fetched 2026-11-05)
- Roblox docs: TeleportService (ReserveServer/ReserveServerAsync marked deprecated, checked 2026-11-05): https://create.roblox.com/docs/reference/engine/classes/TeleportService · TeleportOptions, MemoryStoreService/SortedMap/HashMap/Queue, memory-stores guide, MessagingService (via LihFolk reference cards verified 2026-10-29)
- Roblox docs: Data store error codes and limits (fetched 2026-11-05): https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits
- steven4547466, MatchmakingService (sorted-map based queue, OpenSkill): https://github.com/steven4547466/MatchmakingService · DevForum thread: https://devforum.roblox.com/t/v203-matchmakingservice/1483736
- LihFolk Vault V2: Matchmaking Queues with MemoryStore; MemoryStoreService - Engine Reference Card; TeleportService - Engine Reference Card; Cross-Server Messaging; Session Locking and Profile Libraries
