---
tags: [combat, replay, recording, buffer, datastore, memorystore, messagingservice, encodingservice, compression, ranked, spectating, luau, roblox]
source_confidence: medium (DataStore, MemoryStore and MessagingService limits from the LihFolk V2 limits cheat sheet verified against docs 2026-10-29; EncodingService CompressBuffer from the creator-docs YAML read 2026-11-05; buffer support in DataStores from a DevForum announcement thread, docs page not found; the format, sizes and storage policy are ours, computed, untested)
updated: 2026-11-05
---
# Replay Systems on Roblox

> [!tldr]
> - A replay is **recorded state, not recorded input.** Roblox physics and movement aren't deterministic, so input replays drift (DevForum). Record a **fixed-tick state stream** (20 Hz root CFrame + state bits per fighter) plus an **event stream** (move starts, hits, parries, deaths, destruction seeds, VFX cast IDs). Playback re-runs presentation from events on anchored dummy rigs.
> - **Size (computed):** a quantised sample is 13 B (i16 position at 1/32 stud around the arena origin, 3 × i16 rotation, 1 state byte; time comes from the tick index). A 3-minute 2v2 is 4 × 20 × 180 = 14,400 samples ≈ **187 KB raw** before compression. `EncodingService:CompressBuffer` with Zstd shrinks it further (measure it).
> - **Storage:** DataStores take `buffer` values (DevForum staff post). The limits are 4 MB per key, 4 MB/min writes per key, and **500 MB + 1 MB × lifetime users** of storage per game, with **no automatic expiry**. So keep ranked replays only, store each match **once** (not per player), cap each player's index, and delete old ones yourself.
> - **MemoryStore** (32 KB values, 45-day maximum expiry, quota 64 KB + 1.2 KB × users) suits a small "featured highlights" index or short clips, not full matches. **MessagingService** (1 KB messages, 40 + 80 × servers receives per topic per minute) can't stream a live match across servers. To spectate live, teleport the viewer into the match's server.
> - Version everything: a format version, a move-table hash and a map ID per replay. A replay recorded before a balance patch must still find its animations and VFX.

Labels: **[Docs]** · **[LihFolk]** (docs-verified Oct 2026) · **[Forum]** · **[Ours]** · **[Computed]**.

## 1. Kill cam vs replay vs live spectate

| | Kill cam ([[Spectating and Kill Cams]]) | Match replay | Live cross-server spectate |
|---|---|---|---|
| Length | Last 4 to 5 s | Whole match (1 to 10 min) | Live |
| Lives in | Server memory ring buffer | DataStore after the match | The match server |
| Who sees it | The victim | Players, moderators, tournament casters | Spectators teleported in |
| Hard part | Rigs and timing | Size, storage, versioning | Ghosting, capacity |

## 2. What to record

**State stream (fixed 20 Hz) [Ours]**

| Field | Encoding | Bytes |
|---|---|---|
| Position | 3 × i16, (pos − arenaOrigin) × 32 → ±1,024 studs at 1/32 stud | 6 |
| Rotation | 3 × i16 Euler XYZ (π → 32767) | 6 |
| State bits | Knocked, ragdolled, stunned, blocking, airborne, i-frames | 1 |
| **Per fighter per tick** | Fixed roster order; the tick index gives the time | **13** |

**Event stream (variable) [Ours]:** `(tick u32, kind u8, actor u8, target u8, arg u16)` = 9 B per event. Kinds: move start (arg = move ID), hit (arg = damage), parry, block, guard break, grip start/complete, death, destruction (arg = seed index), ult film start. A 3-minute 2v2 has perhaps 1,500 events ≈ 13.5 KB **[Computed, estimate]**.

**Header:** format version, game version, `MoveTable` hash ([[Move Data Schema]]), map ID and arena origin, roster (user IDs, kits, cosmetic loadout so skins replay as worn), tick rate, start time, result.

**Don't record:** cameras, UI, particles, or client-predicted feedback. Presentation is regenerated from events by the same effect player the game uses ([[Building an Effect Library]], [[Replicating VFX and Sounds]]).

## 3. Size and budget maths [Computed]

| Match | Fighters | Ticks (20 Hz) | State raw | Events | Raw total |
|---|---|---|---|---|---|
| Ranked 1v1, 2 min | 2 | 2,400 | 62 KB | ~8 KB | ~70 KB |
| Ranked 2v2, 3 min | 4 | 3,600 | 187 KB | ~14 KB | ~200 KB |
| Ranked 3v3, 5 min | 6 | 6,000 | 468 KB | ~30 KB | ~500 KB |
| Open-world 20 players, 5 min | 20 | 6,000 | 1.56 MB | ~100 KB | ~1.7 MB |

- Zstd on fixed-layout records usually compresses well (idle fighters repeat). Measure your ratio before designing chunk counts; delta coding is optional on top.
- **Per-key write limit 4 MB/min** **[LihFolk]**: one replay per match server is far below it.
- **Server write budget** 60 + players × 40 per minute **[LihFolk]**: a replay save is 2 to 3 requests.
- **Storage budget** 500 MB + 1 MB × lifetime users, measured as the compressed size of the latest versions **[LihFolk]**. Saving a 100 KB replay **per player per match** for regulars would eat the 1 MB-per-user growth quickly. Store each match once, give each player an index of their last 5 to 10 match IDs, and delete matches nobody references.
- A DevForum reply estimates stored buffers grow about 4/3 (base64-like) and suggests keeping one uncompressed buffer under about 3 MB **[Forum, unverified]**. The sketch chunks compressed data at 2 MB per key.

## 4. Storage choices

| Store | Fit | Limits that matter |
|---|---|---|
| **DataStore** (`Replays_v1`, key `<matchGUID>:h` / `:1..n`) | Full match replays | 50-char keys; 4 MB per value; versions kept 30 days after overwrite; no TTL, so you delete; pass `userIds` to `SetAsync` so right-to-be-forgotten tooling can find a player's data **[LihFolk]** |
| **MemoryStore** sorted map | "Top plays this week" index (match ID + score), short highlight clips ≤ 32 KB compressed | 32 KB value, 45-day maximum expiry, quota 64 KB + 1.2 KB × users, per-map 100 MB **[LihFolk]** |
| **MessagingService** | "Replay ready" notifications, never payloads | 1 KB message; per-topic receive 40 + 80 × servers per minute **[LihFolk]** |
| **Player profile** | The player's replay index (IDs only) | Keep it small; profile size counts against the 4 MB/min write limit on every autosave |
| **External (Open Cloud, your backend)** | Tournament archives, web viewer | Your infrastructure and costs |

**Live cross-server spectating:** 20 Hz × 4 fighters through MessagingService is about 1,200 messages per minute, before any fan-out; the per-topic receive limit kills it. Instead, teleport spectators into the match's reserved server with a "spectator" flag in server-validated teleport data, and handle them with the spectating rules (camera-only, excluded from hits, delayed view if ranked) ([[Cross-Server Matchmaking on Roblox]]).

## 5. Saving and loading (strict Luau, untested)

```lua
--!strict
-- ServerScriptService/Replay/ReplayStore.luau (ModuleScript). UNTESTED SKETCH.
local DataStoreService = game:GetService("DataStoreService")
local EncodingService = game:GetService("EncodingService")

local store = DataStoreService:GetDataStore("Replays_v1")
local CHUNK = 2_000_000 -- compressed bytes per key; margin under the 4 MB value limit
local FORMAT = 1

local ReplayStore = {}

local function retry(fn: () -> ()): boolean
	for attempt = 1, 4 do
		local ok, err = pcall(fn)
		if ok then
			return true
		end
		warn(`[Replay] attempt {attempt}: {err}`)
		task.wait(2 ^ attempt)
	end
	return false
end

-- raw: the full replay (header + state + events) the recorder produced.
-- Chunks first, header last: a replay "exists" only once its header is written.
function ReplayStore.save(matchId: string, raw: buffer, userIds: { number }): boolean
	local packed = EncodingService:CompressBuffer(raw, Enum.CompressionAlgorithm.Zstd, 9)
	local total = buffer.len(packed)
	local chunks = math.max(1, math.ceil(total / CHUNK))
	for i = 1, chunks do
		local from = (i - 1) * CHUNK
		local len = math.min(CHUNK, total - from)
		local part = buffer.create(len)
		buffer.copy(part, 0, packed, from, len)
		if not retry(function()
			store:SetAsync(`{matchId}:{i}`, part, userIds)
		end) then
			return false
		end
	end
	return retry(function()
		store:SetAsync(`{matchId}:h`, { v = FORMAT, chunks = chunks, bytes = total, at = os.time() }, userIds)
	end)
end

function ReplayStore.load(matchId: string): buffer?
	local ok, header = pcall(function()
		return store:GetAsync(`{matchId}:h`)
	end)
	if not ok or typeof(header) ~= "table" or header.v ~= FORMAT then
		return nil
	end
	local packed = buffer.create(header.bytes)
	local offset = 0
	for i = 1, header.chunks do
		local okPart, part = pcall(function()
			return store:GetAsync(`{matchId}:{i}`)
		end)
		if not okPart or typeof(part) ~= "buffer" then
			return nil
		end
		buffer.copy(packed, offset, part)
		offset += buffer.len(part)
	end
	return EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
end

function ReplayStore.delete(matchId: string, chunks: number)
	for i = 1, chunks do
		pcall(function()
			store:RemoveAsync(`{matchId}:{i}`)
		end)
	end
	pcall(function()
		store:RemoveAsync(`{matchId}:h`)
	end)
end

return ReplayStore
```

- Match IDs come from `HttpService:GenerateGUID(false)` (36 chars, so `:h` keys stay under 50).
- Save **after** the match result is written ([[Seasons Tiers and Leaderboards]]) and inside `BindToClose` with a time cap. A lost replay is acceptable; a lost rating update is not.
- Send the loaded buffer to the viewer's client in pieces if it is large (reliable `RemoteEvent`; the docs give no size figure for its queue, so test and chunk to about 200 KB) **[Ours]**.

## 6. Playback
- **Where:** a replay mode in the lobby place or a dedicated "theatre" place that loads the map by ID. Rigs are anchored R6 clones dressed from the roster loadout ([[Cosmetic Monetisation for Combat Games]]), driven by `PivotTo` with interpolation between ticks, as in the kill cam.
- **Controls:** play, pause, 0.25×/0.5×/1×/2×, scrub (seek = jump to tick, then re-fire only the "persistent" events, such as ragdoll states and destruction, up to that tick), free cam, follow-player, timeline markers from events (kills, parries, ults).
- **Rendering:** a workspace folder, not a ViewportFrame. ViewportFrames render no shadows or post-processing per the docs, and particles reportedly don't render (**Unverified**).
- **Versioning:** if the replay's move-table hash differs from the current one, load archived move data by game version, or show "recorded on an older version" and play without per-move VFX.
- Prior art: boatbomber's VPF Replay Module (10 fps record, interpolated playback, ViewportFrame-based, self-described as heavy), and a "Rec It"-style record module that saves every body part every frame (a commenter suggests recording only on velocity changes) **[Forum]**. Their authors note that saving replays was hard back when buffers couldn't be stored in DataStores.

## 7. What top games do
- Roblox combat references (TSB, JJS, Deepwoken) show **no full match replay system** in their wikis (**Gap**: absence not confirmed). Players clip with external recorders.
- The training-dummy Record/Replay mode ([[Training Dummies for Combat Testing]]) is the same technique at small scale and is the cheapest first step.
- Esports-style replays (ranked theatre, caster tools) are a differentiator on Roblox precisely because almost nobody ships them.

## Common mistakes
- Recording inputs and hoping physics replays them identically.
- Recording every part of every character every frame (the "Rec It" approach) instead of root + state + events.
- Saving one copy per participant, or never deleting, until the storage budget runs out.
- A single value over 4 MB, or uncompressed buffers near the limit.
- Writing the header before the chunks, leaving half-written replays that look valid.
- No format version or move-table hash, so old replays break after a patch.
- Streaming live matches through MessagingService.
- Forgetting right-to-be-forgotten: replays hold user IDs, so tag keys with `userIds` and support deletion.
- Saving replays in the same critical path as rating and rewards.

## Checklist
- [ ] Fixed 20 Hz quantised state stream + event stream + versioned header.
- [ ] Size measured on a real 3v3 (raw and Zstd); chunking chosen from data.
- [ ] One copy per match; per-player index capped; deletion job; storage dashboard.
- [ ] `SetAsync` with `userIds`; chunks before header; retries with backoff.
- [ ] Replay save is non-critical, after results; capped in `BindToClose`.
- [ ] Playback rigs anchored, dressed from the recorded loadout, VFX regenerated from events.
- [ ] Old-version replays handled (archived move data or a degraded mode).
- [ ] Live spectating by teleport, with spectator rules from [[Spectating and Kill Cams]].

## Sources
- Roblox creator docs, [EncodingService](https://create.roblox.com/docs/reference/engine/classes/EncodingService) (`CompressBuffer`, `DecompressBuffer`, Zstd levels −7 to 22), [ViewportFrame](https://create.roblox.com/docs/reference/engine/classes/ViewportFrame); read from the creator-docs YAML on 2026-11-05.
- LihFolk Vault V2: Engine Limits, Quotas and Defaults - Cheat Sheet (DataStore value, per-key write, budgets and storage; MemoryStore quota, value, expiry; MessagingService size and rates; verified 2026-10-29); Snapshot Interpolation for Custom Replication (buffer packing, quantisation); Kill Credit, Assists, Kill Feed and Death Recaps.
- DevForum: [Introducing Luau buffer type](https://devforum.roblox.com/t/introducing-luau-buffer-type-beta/2724894) (later post: buffer support enabled in DataStore, MemoryStore, MessagingService, TeleportData; size-overhead reply), [VPF Replay Module](https://devforum.roblox.com/t/vpf-replay-module/523112), [Record module (Rec It style)](https://devforum.roblox.com/t/record-module-v1-like-in-game-rec-it-new-v2-version-in-replies/3124567), [Input-to-movement thread](https://devforum.roblox.com/t/how-to-convert-player-input-into-movement/4468303), [Replay Kill Cams](https://devforum.roblox.com/t/replay-kill-cams/1828015).

Related: [[Spectating and Kill Cams]] · [[Training Dummies for Combat Testing]] · [[Ranked Integrity - Smurfs Leavers Boosting]] · [[Cross-Server Matchmaking on Roblox]] · [[Move Data Schema]] · [[Combat Systems MOC]]
