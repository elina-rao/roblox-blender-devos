---
tags: [combat, guilds, clans, crews, open-world-pvp, datastore, memorystore, messagingservice, textservice, filtering, luau, roblox]
source_confidence: medium (Deepwoken, GPO and Blox Fruits guild/crew rules from their Fandom wikis via api.php on 2026-11-05; Roblox API facts and limits from the LihFolk V2 notes citing Roblox docs as of October 2026; our schema, ranks and numbers are design choices; the Luau sketch is UNTESTED, not run and not type-checked)
updated: 2026-11-05
---
# Guild System Architecture

> [!tldr]
> - A guild is **one shared record that several servers write at once**. It can't be session-locked like a player profile. Every change is a `UpdateAsync` on one key (`G_<guildId>`) whose transform checks the permission, changes the record, and cancels (`return nil`) when the action isn't allowed. **The guild record is the source of truth for membership**. A player's profile only caches `guildId` as a hint and fixes it on join.
> - **Names need two things:** a unique claim (a second store keyed by the normalised name, claimed with `UpdateAsync` that cancels if the name is taken) and **TextService filtering** while the author is in the server (`FilterStringAsync` with `PublicChat`, then `GetNonChatStringForBroadcastAsync`). Our rule: **reject any name the filter changes**, so a name is never shown as `####`. Deepwoken: 1-26 characters, no special characters, unique, and inappropriate names are a bannable offence.
> - **Live state is not durable state.** Use MemoryStore (a hash map with short expiry) for "who's online where", MessagingService for "guild X changed, re-read it" hints (best effort, **1 kB** per message), and the data store for everything that must survive. Guild **chat** stays inside one server through a `TextChatService` channel. Cross-server, send only **pre-written system notices** ("Kaito joined", "War declared"). Don't build a free-text cross-server chat on MessagingService.
> - **Edge cases decide whether the system holds up:** leader leaves, gets banned or goes inactive (Deepwoken: the next player to talk to the Guild Clerk claims it); kicking offline members (Deepwoken leaders can exile remotely from any server); guild-bank deposits that touch two keys (player profile + guild record, so idempotent transaction ids); disbanding (tombstone + name cooldown); right-to-be-forgotten (remove the user from member lists; user ids passed on every write).
> - **Budgets [Docs, checked 2026-11-05]:** every guild change is an `UpdateAsync`, which spends **one read and one write**. Experience-wide per minute, shared by every server and Open Cloud: Standard Write `300 + 20 x CCU`, Standard Read `300 + 40 x CCU`. Each server also has its own default limit of `60 + 40 x players` per minute for each of those. The monthly score uses Ordered Write: `30 + 5 x players` per server, `300 + 20 x CCU` experience-wide. Per key: 4 MB/minute written, 25 MB/minute read. Never write the guild key per kill or per coin. Batch guild score into an `OrderedDataStore` once a minute per server.

Revised 2026-11-05: the write budget `300 + 20 x CCU` was checked against the Roblox limits page and is correct. It is the experience-level Standard (and Ordered) Write limit, shared with Open Cloud. Added the read half that `UpdateAsync` also spends, the per-server limits and the Ordered Write per-server limit that the score batch uses (source: [Roblox docs, error codes and limits](https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)).

Labels: **[Wiki]** = Fandom wiki, read 2026-11-05 · **[Docs]** = Roblox docs via LihFolk (as of October 2026) · **[LihFolk]** = LihFolk V2 rule of thumb · **[Ours]** = our design · **[Unverified]**.

## 1. What the reference games do [Wiki]

| Feature | Deepwoken guilds | GPO crews | Blox Fruits crews |
|---|---|---|---|
| Create | Power 5, Guild Clerk NPC in 3 towns | 200k bounty, **or 1,500 Robux** | Level 300 (anyone can join below 300) |
| Size | Unlimited | 10, expandable with Conquest Points (1,000, then +100 per step) | 15, up to 30 bought with Fragments (2,000 per slot) |
| Name | 1-26 characters, unique, no special characters; bad names are bannable | Set at creation by the captain | Shown on the crew UI |
| Emblem | 89 preset icons + one colour picker | Any Roblox decal id | Any image id |
| Ranks | Leader, Lieutenant, Officer, Member (table below) | Ranks with permissions (e.g. shop spending) | Captain only (invite/kick by typed username, same server) |
| Rename | 100 Robux, 1-week cooldown; rooms and progress kept | Not described | Not described |
| Switch guild | 1-minute cooldown | Must leave crew to join the Marines | Must be a Pirate; Marines can't ally |
| Score | Monthly PvE (bosses 3-10) and PvP (15 overworld, 40 depths, -5 on death) score from Power 18; top 1,000 on boards | Infamy (crew leaderboard; lost on death to a rival crew), top 25 get a prestige item for a month | Total crew bounty; top 100 board; titles for top 100 / top 10 for 72 h |
| Ally effect | Guildmates don't trigger combat tag; some taunt/kick moves skip guildmates; in-server "shout" chat with `!` prefix | Like parties, but permanent | Crewmates are auto-allied (can't damage each other or their boats) |
| Leader gone | Banned, terminated or left: **first eligible member to speak to the Guild Clerk** takes it (Officer or higher first) | Not described | Not described |
| Transfer | Leader to a Lieutenant, from the player list | Not described | Not described |

**Deepwoken rank permissions [Wiki]:**

| Rank | Invite / kick | Promote | Modify guild base |
|---|---|---|---|
| Leader | Yes, plus remote kick from any server | Yes | Yes |
| Lieutenant | Invite; kick Members only | Up to Officer | No |
| Officer | Invite; kick Members only | No | No |
| Member | No | No | No |

**Known failure [Wiki]:** Blox Fruits' Pirate King title (top 10 crews for 72 h) is described as nearly unobtainable because a glitch let crews go **past the member cap**, pushing every top-10 crew above 1 billion bounty. A member cap that isn't enforced inside the atomic write isn't a cap.

## 2. Data layout [Ours, built on Docs]

| Store / structure | Key | Holds | Written by |
|---|---|---|---|
| Data store `Guilds` | `G_<guildId>` (GUID, 38 chars, under the 50-char key limit) | Name (raw), ranks, members, bank, recent transaction ids, base layout, war state, `rev` | `UpdateAsync` only, any server |
| Data store `GuildNames` | `N_<lowercase name without spaces>` | `{guildId, pendingAt?, releasedAt?}` | `UpdateAsync` claim, cancels if taken |
| Player profile (session-locked) | `P_<userId>` | `guildId` hint, pending bank transactions, leave cooldown | Only the server holding the session |
| Ordered data store `GuildScore_<YYYYMM>` | `<guildId>` | Monthly score (integer) | `IncrementAsync`, batched per server |
| MemoryStore hash map `GuildPresence` | `<guildId>` | `{[jobId] = {n, t}}` online counts, expiry about 2 min | Each server, once a minute |
| MessagingService topics `GuildEvt_0` ... `GuildEvt_7` | Shard = hash(guildId) % 8 | `{g, r, k, j}` change hints | Any server after a write |

**Record shape (JSON-safe; member map keys are strings):** `{v, id, name, nameKey, createdAt, leader, members = {["123"] = {rank, joined, seen}}, bank, txns = {...last 64 ids}, rev, deletedAt?, renameAt}`. At a 50-member cap this is a few KB, far under the 4 MB value limit and cheap against the 4 MB/minute per-key write throughput **[Docs]**.

**Why the guild record owns membership.** Membership touches two keys (guild + player profile) and data stores have no multi-key transactions. Pick one owner. The guild record wins because officers kick people who are offline or on another server (Deepwoken's remote exile). The player's profile `guildId` is a hint. On join, read the guild record. If the player isn't in `members`, clear the hint and show "You were removed from <guild>".

**Pass user ids on every write.** Return the member user ids as the second value of the transform and pass metadata through. Otherwise both are wiped **[Docs]**. This is what lets a right-to-be-forgotten tool find the guild keys that mention a user.

## 3. Names, tags and filtering [Docs + Ours]

| Step | Rule |
|---|---|
| Normalise | Trim; 3-20 characters by `utf8.len`; letters, digits and single spaces only (Deepwoken bans special characters too) |
| Filter | Server only, author in the server: `TextService:FilterStringAsync(name, author.UserId, Enum.TextFilterContext.PublicChat)` then `:GetNonChatStringForBroadcastAsync()`. Wrap both in `pcall`. Call once per submission; it already retries internally **[Docs]** |
| Decide | If the filtered string differs from the input in any way, **reject** ("That name isn't allowed"). Never store a name with `#` in it |
| Claim | `UpdateAsync` on `N_<key>`. Cancel if held, or released less than 30 days ago (stops instant impersonation of a disbanded famous guild) |
| Store | Raw name in the record (LihFolk "store raw, filter on show") |
| Show | Filter again **once per server session** and cache it. If the filter call fails, show a placeholder ("Guild") and never the raw text **[Docs]** |
| Rename | A new submission: filter + claim the new key, release the old one with `releasedAt`. Cooldown (Deepwoken: 1 week). Charging Robux for it goes through the receipt flow in [[Purchases and Receipts for Combat Cosmetics]] |
| Emblems | Use **preset icons + colour** (Deepwoken: 89 icons). GPO and Blox Fruits accept any decal or image id, which shows other players unmoderated-by-you images and breaks when assets are deleted. Skip it |
| Mottos, descriptions, notices | Same filter path. Cap length (e.g. 120) and add a per-player cooldown |

**The "author must be present" problem.** `FilterStringAsync` throws if `fromUserId` isn't in the server **[Docs, via LihFolk citing DevForum staff]**. A guild tag is shown above a member's head, so **a member is always present when their tag is visible**. Our approach is to filter the stored name using the leader if present, otherwise the member whose tag is being shown. Because names that the filter changed at creation are rejected, this re-check is a safety net. **[Unverified]:** Roblox doesn't document whether filtering text as a user other than its author is acceptable. Ask on the DevForum or have a moderator queue before launch. For board entries (guild leaderboards, no member present), show the cached filtered name from the last server that had a member online, or a placeholder.

## 4. Live state across servers [Docs + Ours]

| Need | Tool | Limits that matter |
|---|---|---|
| "Guild X changed, re-read it" | MessagingService, 8 sharded topics, payload `{g, r, k, j}` | 1 kB per message; received per topic `40 + 80 x servers` per minute; per server sends `600 + 240 x players` per minute; subscriptions per server `20 + 8 x players`; best effort, usually 1-2 s **[Docs]** |
| Re-read after a hint | `GetAsync` with `DataStoreGetOptions.UseCache = false` | Otherwise the 4-second server cache can return the old record **[Docs]** |
| Online members per server | MemoryStore hash map, expiry about 120 s, refreshed every 60 s | Memory `64 KB + 1.2 KB x users`; requests `1,000 + 120 x CCU` per minute; hash map `UpdateAsync` costs at least 2 units **[Docs]** |
| In-server guild chat | `TextChatService` channel per guild present on the server (`TextChannel:AddUserAsync`) | Filtering, muting, reporting and age rules come for free. Deepwoken's shout is server-local too |
| Cross-server notices | MessagingService with **template ids + user ids**, rendered locally | No free text: custom chat transports skip chat safety (LihFolk) |
| War and siege timers | Data store record (durable) + MessagingService "starting" broadcast | See [[Territory Wars and Sieges]] |

**Fallbacks.** Messages can be lost. Every server holding a guild record re-reads it on a slow timer (every 2-5 minutes) and whenever a member joins. If MemoryStore throttles, hide the online count rather than show a wrong one.

## 5. Edge cases [Ours, informed by Wiki]

| Case | Rule |
|---|---|
| Leader leaves | Refused while other members exist: transfer first. A sole member leaving = disband |
| Leader banned, deleted or inactive 14 days | Highest-ranked member (ties: most recently seen) can **claim** leadership (Deepwoken's clerk rule, made deterministic). The absent leader drops to Lieutenant |
| Transfer | Leader to a Lieutenant only, with a confirm and a 24 h cooldown before the new leader can disband or empty the bank |
| Kick while target is offline | Works: it's a write to the guild record. The target's profile hint is fixed on their next join |
| Two officers act at once | `UpdateAsync` retries the transform with the newer record; permission is re-checked on each attempt |
| Join cap race | Count members **inside** the transform (Blox Fruits' over-cap exploit is what happens otherwise) |
| Guild hopping | 1-minute cooldown in Deepwoken. Use longer during wars: you can't leave or join a guild involved in an active war or siege, and new members can't take part in a siege for 24 h (stops mercenary swaps) |
| Bank deposit | Profile first (deduct + `pending[txnId]`, save), then guild `UpdateAsync` that skips a known `txnId`, then clear pending. On rejoin, retry pending. Refused (kicked meanwhile) = refund |
| Bank withdrawal | Leader (or a delegated rank) only; guild first with `txnId`, then credit the profile; log both. A crash between them loses money instead of duplicating it. Restore from the log |
| Item bank | **Don't ship one at launch.** Two-key item moves are the classic duplication path ([[Anti-Exploit for Combat]]). Deepwoken's guild Banker gives a **personal** cross-slot safe box, not a shared item pool |
| Disband | Leader only, confirm by typing the name. Write a tombstone (`deletedAt`, members emptied) instead of `RemoveAsync` right away so support can restore; release the name with `releasedAt`; publish a notice. Remove after 30 days |
| Right to be forgotten | Remove the user from every guild in their user-id list; if they founded a guild, keep the guild but replace any authored text they wrote (motto) with a placeholder |
| Score | Count only kills that pass the anti-farm rules in [[Bounties Flags and Safe Zones]]; accumulate per server; `IncrementAsync` once a minute; monthly key like Deepwoken's monthly reset ([[Seasons Tiers and Leaderboards]]) |

## 6. Remote surface [Ours, LihFolk rules]

Every guild remote takes **ids and enums, never the actor id** (the actor is always `player.UserId`). Type-check (`typeof(x) == "string"`, length caps), rate-limit per player (e.g. 1 guild action per second, 1 name submission per 30 s), and confirm the target is in the same server for invites (Blox Fruits and Deepwoken both require this, and it keeps the filter's author-present rule simple). Invites are server memory: `{guildId, inviter, expires = now + 60}` and are consumed on accept.

## 7. Sketch (strict Luau, UNTESTED: not run, not type-checked)

```lua
--!strict
-- ServerScriptService/Guilds/GuildService.luau  (UNTESTED sketch)
local DataStoreService = game:GetService("DataStoreService")
local MessagingService = game:GetService("MessagingService")
local TextService = game:GetService("TextService")
local HttpService = game:GetService("HttpService")

export type Rank = "Leader" | "Lieutenant" | "Officer" | "Member"
type MemberRec = { rank: Rank, joined: number, seen: number }
export type Guild = {
	v: number, id: string, name: string, nameKey: string, createdAt: number,
	leader: number, members: { [string]: MemberRec }, bank: number,
	txns: { string }, rev: number, deletedAt: number?, renameAt: number,
}
type Op = (g: Guild, actor: number, now: number) -> (boolean, string?)

local LEVEL: { [Rank]: number } = { Leader = 4, Lieutenant = 3, Officer = 2, Member = 1 }
local MAX_MEMBERS = 50
local MAX_TXNS = 64
local NAME_COOLDOWN = 30 * 86400
local LEADER_ABSENT = 14 * 86400
local SHARDS = 8

local guildStore = DataStoreService:GetDataStore("Guilds")
local nameStore = DataStoreService:GetDataStore("GuildNames")

local GuildService = {}

-- Names ----------------------------------------------------------------
-- Returns display, key, error.
function GuildService.normalize(raw: string): (string?, string?, string?)
	local trimmed = (raw:gsub("^%s+", ""):gsub("%s+$", ""))
	local len = utf8.len(trimmed)
	if len == nil or len < 3 or len > 20 then
		return nil, nil, "Name must be 3-20 characters"
	end
	if not trimmed:match("^[%a%d ]+$") or trimmed:find("  ", 1, true) then
		return nil, nil, "Letters, numbers and single spaces only"
	end
	local key = "N_" .. (trimmed:lower():gsub(" ", ""))
	return trimmed, key, nil
end

-- Author must be in this server, or FilterStringAsync throws.
local function filterUnchanged(author: Player, text: string): boolean
	local ok, result = pcall(function(): string
		local r = TextService:FilterStringAsync(text, author.UserId, Enum.TextFilterContext.PublicChat)
		return r:GetNonChatStringForBroadcastAsync()
	end)
	return ok and result == text -- reject anything the filter touched
end

local function memberIds(g: Guild): { number }
	local ids = {}
	for k in g.members do
		local n = tonumber(k)
		if n then table.insert(ids, n) end
	end
	return ids
end

local function shardOf(id: string): number
	local h = 0
	for i = 1, #id do
		h = (h * 31 + string.byte(id, i)) % 1000003
	end
	return h % SHARDS
end

function GuildService.notify(guildId: string, rev: number, kind: string)
	task.spawn(function()
		pcall(function()
			MessagingService:PublishAsync(`GuildEvt_{shardOf(guildId)}`,
				{ g = guildId, r = rev, k = kind, j = game.JobId })
		end)
	end)
end

-- Create ----------------------------------------------------------------
-- Caller has checked requirements (level, cost) and that the founder has no guild.
function GuildService.create(founder: Player, raw: string): (string?, string?)
	local display, key, err = GuildService.normalize(raw)
	if not display or not key then return nil, err end
	if not filterUnchanged(founder, display) then return nil, "That name isn't allowed" end

	local id = HttpService:GenerateGUID(false)
	local now = os.time()
	local claimed = false
	local ok = pcall(function()
		nameStore:UpdateAsync(key, function(old: any)
			claimed = false -- the transform may run more than once
			if type(old) == "table" then
				local held = old.guildId ~= nil and old.releasedAt == nil
				local cooling = old.releasedAt ~= nil and now - old.releasedAt < NAME_COOLDOWN
				local stale = old.pendingAt ~= nil and now - old.pendingAt > 600
				-- NOTE: before trusting 'stale', check G_<old.guildId> doesn't exist (left out)
				if (held or cooling) and not stale then return nil end
			end
			claimed = true
			return { guildId = id, pendingAt = now }, { founder.UserId }
		end)
	end)
	if not ok or not claimed then return nil, "That name is taken" end

	local guild: Guild = {
		v = 1, id = id, name = display, nameKey = key, createdAt = now,
		leader = founder.UserId,
		members = { [tostring(founder.UserId)] = { rank = "Leader", joined = now, seen = now } },
		bank = 0, txns = {}, rev = 1, deletedAt = nil, renameAt = now + 7 * 86400,
	}
	local wrote = pcall(function()
		guildStore:UpdateAsync(`G_{id}`, function(old: any)
			if old ~= nil then return nil end -- never overwrite an existing guild
			return guild, { founder.UserId }
		end)
	end)
	if not wrote then return nil, "Couldn't create the guild, try again" end -- claim goes stale

	pcall(function()
		nameStore:UpdateAsync(key, function(old: any, info: DataStoreKeyInfo?)
			if type(old) ~= "table" or old.guildId ~= id then return nil end
			old.pendingAt = nil
			return old, if info then info:GetUserIds() else nil, if info then info:GetMetadata() else nil
		end)
	end)
	return id, nil -- caller now sets profile.guildId on the session-locked profile
end

-- Mutation core -----------------------------------------------------------
local function mutate(guildId: string, actor: number, op: Op): (boolean, string?, Guild?)
	local result: Guild? = nil
	local reason: string? = nil
	local ok = pcall(function()
		guildStore:UpdateAsync(`G_{guildId}`, function(old: any, info: DataStoreKeyInfo?)
			result, reason = nil, nil -- reset: may run more than once
			if type(old) ~= "table" or old.deletedAt ~= nil then
				reason = "No such guild"
				return nil
			end
			local g = old :: Guild
			local allowed, why = op(g, actor, os.time()) -- pure: no yields, no side effects
			if not allowed then
				reason = why
				return nil
			end
			g.rev += 1
			result = g
			return g, memberIds(g), if info then info:GetMetadata() else nil
		end)
	end)
	if not ok then return false, "Busy, try again", nil end
	local r = result
	if r then GuildService.notify(guildId, r.rev, "changed") end
	return r ~= nil, reason, r
end

local function rankOf(g: Guild, userId: number): Rank?
	local m = g.members[tostring(userId)]
	return if m then m.rank else nil
end

local function count(g: Guild): number
	local n = 0
	for _ in g.members do n += 1 end
	return n
end

-- Caller verified: newcomer accepted a live invite from inviter in this server.
function GuildService.addMember(guildId: string, inviter: number, newcomer: number)
	return mutate(guildId, inviter, function(g, actor, now)
		local r = rankOf(g, actor)
		if not r or LEVEL[r] < LEVEL.Officer then return false, "No permission" end
		if g.members[tostring(newcomer)] then return false, "Already a member" end
		if count(g) >= MAX_MEMBERS then return false, "Guild is full" end -- cap inside the write
		g.members[tostring(newcomer)] = { rank = "Member", joined = now, seen = now }
		return true, nil
	end)
end

function GuildService.kick(guildId: string, actor: number, target: number)
	return mutate(guildId, actor, function(g, a, _now)
		local ar, tr = rankOf(g, a), rankOf(g, target)
		if not ar or not tr or a == target then return false, "No permission" end
		if LEVEL[ar] < LEVEL.Officer or LEVEL[tr] >= LEVEL[ar] then return false, "No permission" end
		if LEVEL[ar] < LEVEL.Leader and tr ~= "Member" then return false, "No permission" end
		g.members[tostring(target)] = nil
		return true, nil
	end)
end

function GuildService.setRank(guildId: string, actor: number, target: number, newRank: Rank)
	if newRank == "Leader" then return false, "Use transferLeadership", nil end
	return mutate(guildId, actor, function(g, a, _now)
		local ar, tr = rankOf(g, a), rankOf(g, target)
		if not ar or not tr or a == target then return false, "No permission" end
		if LEVEL[ar] < LEVEL.Lieutenant then return false, "No permission" end
		if LEVEL[newRank] >= LEVEL[ar] or LEVEL[tr] >= LEVEL[ar] then return false, "No permission" end
		g.members[tostring(target)].rank = newRank
		return true, nil
	end)
end

function GuildService.transferLeadership(guildId: string, actor: number, target: number)
	return mutate(guildId, actor, function(g, a, _now)
		if g.leader ~= a or rankOf(g, target) ~= "Lieutenant" then return false, "No permission" end
		g.members[tostring(a)].rank = "Lieutenant"
		g.members[tostring(target)].rank = "Leader"
		g.leader = target
		return true, nil
	end)
end

-- Leader gone (left, banned, inactive): the highest-ranked member may claim.
function GuildService.claimLeadership(guildId: string, claimant: number)
	return mutate(guildId, claimant, function(g, c, now)
		local cur = g.members[tostring(g.leader)]
		if cur and now - cur.seen < LEADER_ABSENT then return false, "The leader is active" end
		local cr = rankOf(g, c)
		if not cr or c == g.leader then return false, "No permission" end
		for k, m in g.members do
			if tonumber(k) ~= g.leader and LEVEL[m.rank] > LEVEL[cr] then
				return false, "A higher rank can claim first"
			end
		end
		if cur then cur.rank = "Lieutenant" end
		g.members[tostring(c)].rank = "Leader"
		g.leader = c
		return true, nil
	end)
end

function GuildService.leave(guildId: string, userId: number)
	return mutate(guildId, userId, function(g, u, now)
		if not g.members[tostring(u)] then return false, "Not a member" end
		if g.leader == u and count(g) > 1 then return false, "Transfer leadership first" end
		g.members[tostring(u)] = nil
		if count(g) == 0 then g.deletedAt = now end -- last one out disbands (name release done by caller)
		return true, nil
	end)
end

-- Step 2 of a deposit. Step 1 (caller): deduct on the profile, store pending[txnId], save.
-- Reason "AlreadyApplied" means success on a retry; any other refusal means refund.
function GuildService.deposit(guildId: string, userId: number, amount: number, txnId: string)
	if amount ~= amount or amount <= 0 or amount > 1e9 or amount % 1 ~= 0 then
		return false, "Bad amount", nil
	end
	return mutate(guildId, userId, function(g, u, _now)
		if table.find(g.txns, txnId) then return false, "AlreadyApplied" end
		if not g.members[tostring(u)] then return false, "Not a member" end
		g.bank += amount
		table.insert(g.txns, txnId)
		if #g.txns > MAX_TXNS then table.remove(g.txns, 1) end
		return true, nil
	end)
end

-- Score: never write the guild key per kill.
local scoreStoreName = `GuildScore_{os.date("!%Y%m")}`
local pendingScore: { [string]: number } = {}

function GuildService.addScore(guildId: string, points: number)
	pendingScore[guildId] = (pendingScore[guildId] or 0) + math.floor(points)
end

task.spawn(function()
	while true do
		task.wait(60 + math.random() * 10) -- stagger servers
		local store = DataStoreService:GetOrderedDataStore(scoreStoreName)
		for id, pts in pendingScore do
			pendingScore[id] = nil
			local ok = pcall(function() store:IncrementAsync(id, pts) end)
			if not ok then pendingScore[id] = (pendingScore[id] or 0) + pts end -- retry next flush
		end
		scoreStoreName = `GuildScore_{os.date("!%Y%m")}` -- monthly reset by key
	end
end)

return GuildService
```

What's deliberately left out: the subscription side (subscribe to the 8 topics at startup with retry; ignore `j == game.JobId`; if a cached guild's `rev` is older than `r`, re-read with `UseCache = false`, debounced 2 s), presence in MemoryStore, the stale-claim existence check, the `seen` refresh (update a member's `seen` at most once per 24 h on join), disband/rename, and all remote handlers.

## Common mistakes
- `GetAsync` then `SetAsync` on the guild key. Two officers acting at once overwrite each other. Always `UpdateAsync` with the permission check inside the transform.
- Checking the member cap or permission **before** the write and not inside it. Races let guilds go over the cap (the Blox Fruits crew exploit).
- Side effects inside the transform (notify, grant, log). The transform can run several times; reset flags at its top and act after it returns.
- Returning only the value from the transform. User ids and metadata are wiped.
- Treating the player profile as the owner of membership. Offline kicks then never apply, or a player ends up "in" two guilds.
- Showing a raw guild name when the filter call fails, filtering on the client, or using `GetNonChatStringForUserAsync` for a name the whole server sees.
- Any-decal emblems. Unvetted images on every player's head.
- A free-text cross-server guild chat on MessagingService. It skips chat safety; use a `TextChatService` channel in-server and templates across servers.
- Writing the guild key per kill or per coin. Throttling (`30x` errors) at peak; batch.
- Shared item banks at launch. Duplication.
- Hard-deleting a guild on disband. No undo for a compromised or angry leader.

## Checklist
- [ ] Guild record is the only owner of membership; profile `guildId` fixed on join.
- [ ] Every guild change is one `UpdateAsync` with permission + cap checks inside, `nil` to cancel, user ids and metadata passed through.
- [ ] Names: normalised, 3-20 chars, filtered with `PublicChat` + broadcast form, rejected if changed, claimed in `GuildNames`, 30-day release cooldown.
- [ ] Display names filtered once per session with a member present; placeholder on failure.
- [ ] Preset emblems only.
- [ ] MessagingService hints sharded, under 1 kB, deduplicated by `rev` and `JobId`; slow re-read timer as fallback.
- [ ] Guild chat through `TextChatService`; cross-server notices are templates only.
- [ ] Leader leave, transfer, claim after 14 days, and disband all defined and tested.
- [ ] Bank deposits idempotent by `txnId`; withdrawals logged; no item bank at launch.
- [ ] Score batched into a monthly `OrderedDataStore` key.
- [ ] Guild hopping locked during wars; remote actions rate-limited and actor taken from `player.UserId`.

## Sources
- [Deepwoken Wiki: Guilds](https://deepwoken.fandom.com/wiki/Guilds) (creation at Power 5, naming, 89 emblem icons, ranks table, leadership claim, transfer, monthly guild score, shout chat; api.php, 2026-11-05)
- [Deepwoken Wiki: Chime of Dwelling](https://deepwoken.fandom.com/wiki/Chime_of_Dwelling) (leader-only remote exile from any server, base placement rules)
- [Deepwoken Wiki: Guild Bases](https://deepwoken.fandom.com/wiki/Guild_Bases) (Treasurer, rooms, Banker safe box)
- [Grand Piece Online Wiki: Crews](https://grand-piece-online.fandom.com/wiki/Crews) (200k bounty or 1,500 Robux, 10 members, expansion costs, decal logo, rank permission for the shop)
- [Blox Fruits Wiki: Crew](https://blox-fruits.fandom.com/wiki/Crew) (level 300, 15-30 members, Fragments per slot, same-server invites, top-100 board, over-cap glitch) and [Allying](https://blox-fruits.fandom.com/wiki/Allying)
- LihFolk Vault V2: DataStore Fundamentals (UpdateAsync contract, limits, 4 s cache, Common mistakes, Checklist); Text Filtering - TextService for Names, Signs and Messages (API, store raw/filter on show, author-present rule, Common mistakes, Checklist); MessagingService - Engine Reference Card (limits); MemoryStore Service (quotas, Common mistakes, Checklist)
- [Roblox docs: Data stores error codes and limits](https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits) (read 2026-11-05): server limits StandardRead/StandardWrite `60 + numPlayers × 40`, OrderedWrite `30 + numPlayers × 5`; experience limits Standard Write and Ordered Write `300 + concurrentUsers × 20`, Standard Read `300 + concurrentUsers × 40`, shared with Open Cloud; `UpdateAsync` uses both read and write budgets; per key 25 MB/min read, 4 MB/min write
- [Roblox docs: Data stores](https://create.roblox.com/docs/cloud-services/data-stores) · [Text filtering](https://create.roblox.com/docs/ui/text-filtering) · [Cross-server messaging](https://create.roblox.com/docs/cloud-services/cross-server-messaging) · [Memory stores](https://create.roblox.com/docs/cloud-services/memory-stores)

Related: [[Territory Wars and Sieges]] · [[Bounties Flags and Safe Zones]] · [[Guilds and Crews in Roblox Combat Games]] · [[Combat Tagging and Combat Logging]] · [[Friendly Fire and AoE Rules]] · [[Cross-Server Matchmaking on Roblox]] · [[Seasons Tiers and Leaderboards]] · [[Anti-Exploit for Combat]] · [[Combat Systems MOC]]
