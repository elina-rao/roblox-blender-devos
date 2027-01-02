---
tags: [combat, qa, bug-reports, ring-buffer, logging, httpservice, webhook, privacy, rate-limit, logservice, luau]
source_confidence: medium (HttpService limits, Secrets, LogService, CaptureService and GetServerTimeNow from the Roblox docs, checked 2026-11-05; report design and privacy rules from LihFolk; Discord webhook limits from community reports, unverified; CombatRing and ReportSanitize RAN under Lune 0.10.5 with tests; the server service and client button are UNTESTED sketches)
updated: 2026-11-05
---
# In-game Bug Reports with Combat Logs

> [!tldr]
> - A report button that sends only "it bugged" is useless for combat. The server already knows what happened: keep a **ring buffer of the last ~64 combat events per player** (actions, hits, rejects, state changes, with server times). When the player presses **Report**, attach the last 20 s of it. The report code shown to the player goes on the test card or Discord post with their clip.
> - **The server builds the report; the client only picks a category and may add a short note.** Identity, time, build, ping, move ids and the combat log all come from the server. The client part (category, note, FPS, device, last 5 client errors) is validated, size-capped and redacted, since it can be forged ([[Anti-Exploit for Combat]]).
> - **No personal data leaves the game.** No usernames, display names, UserIds, chat or contact details. Fighters are slots (reporter = 0); the reporter is a salted pseudonym; free text and client error lines are redacted (emails, links, @handles, long digit runs) and scrubbed of every player name in the server. Never ask for Discord tags or emails in the form (Roblox Community Standards on soliciting personal information, via LihFolk).
> - **Rate limits at three levels:** 1 report per player per 60 s; a cap per server (6 per minute); one batched HTTP request per flush (every 20 s). HttpService allows **500 requests per minute per server** in total (Open Cloud calls have their own 2,500 pool) **[Docs]**, and the report system should use a tiny slice of that. A shared webhook's limit applies across **all** servers together.
> - **Send to your own HTTPS endpoint** (or a relay) with the URL in **Secrets**. Posting straight to a Discord webhook works for a small test, but it leaks the URL if it ever lands in code, its limits are per webhook across every server, and Discord's terms for webhooks aren't written for logging.

Labels: **[Docs]** · **[LihFolk]** · **[Ran]** Lune 0.10.5, 2026-11-05 · **[Ours]** · **[Community]** · **[Unverified]**.

## 1. What a report contains

| Field | Source | Notes |
|---|---|---|
| `code` | Server, 6 hex chars from `HttpService:GenerateGUID` | Shown to the player; matches clip, card and log |
| `build`, `placeVersion` | Server config, `game.PlaceVersion` | Match to the data snapshot |
| `server` | Short hash of `game.JobId` | Groups reports from one server; no need to send the raw id |
| `t` | `Workspace:GetServerTimeNow()` | One clock for all logs ([[Reproducing Combat Desyncs]]) |
| `seed` | Match seed | Replays the outcome randomness |
| `who` | Salted pseudonym of the UserId | Groups repeat reporters without sending the id |
| `ping` | `player:GetNetworkPing()` on the server, clamped 0–1 s | Client-influenced but fine for triage **[Docs]** |
| `cat`, `note` | Client, validated | Category enum; note ≤ 280 chars, redacted |
| `fps`, `device` | Client, validated | `PreferredInput` class; FPS clamped 0–240 |
| `errors` | Client, last 5 `MessageError` lines from `LogService.MessageOut` | Redacted, name-scrubbed, 200 chars each |
| `log` | Server ring, last 20 s, slots re-mapped | ≤ 64 compact lines |

Categories match the bug classes ([[Combat Bug Taxonomy and Triage]]): GhostHit, DoubleHit, Desync, StuckState, StuckAnim, StuckCamera, Infinite, Exploit, Other. If the player opens the report screen while stuck (no movement for 5 s while in a combat state), preselect StuckState.

A log line looks like `-2.314 hit gale_step 0 #17 v=12.00 Parried`: time relative to the report, kind, move, actor slot (0 = the reporter), action seq, value, code. Add a victim-slot field to the event if you want `0>1` pairs. That is about 40 bytes per line, so 64 lines is under 3 KB.

## 2. The ring buffer [Ours, Ran under Lune]

```lua
--!strict
-- ReplicatedStorage/Combat/Debug/CombatRing.luau: fixed-size ring buffer of compact combat events. Pure.
-- Stores no names, no UserIds, no chat: only codes, numbers and short move ids.
export type Event = {
	t: number,      -- server time (seconds)
	k: string,      -- kind code: "start", "hit", "block", "parry", "dodge", "whiff", "stun", "state", "reject"
	m: string?,     -- move id (short)
	who: number,    -- fighter slot (re-mapped so the reporter is 0 before anything leaves the server)
	q: number?,     -- action seq (joins input, receive, hit and effect rows)
	v: number?,     -- one number (damage, stun seconds, ...)
	s: string?,     -- short state or reason code
}
export type Ring = { cap: number, n: number, head: number, buf: { Event } }

local Ring = {}

function Ring.new(cap: number): Ring
	assert(cap >= 1 and cap % 1 == 0, "cap must be a positive integer")
	return { cap = cap, n = 0, head = 1, buf = table.create(cap) }
end

function Ring.push(r: Ring, e: Event)
	r.buf[r.head] = e
	r.head = r.head % r.cap + 1
	if r.n < r.cap then r.n += 1 end
end

-- Oldest to newest. Copies, so the caller can't mutate the ring.
function Ring.snapshot(r: Ring): { Event }
	local out = table.create(r.n)
	local start = if r.n < r.cap then 1 else r.head
	for i = 0, r.n - 1 do
		table.insert(out, table.clone(r.buf[(start - 1 + i) % r.cap + 1]))
	end
	return out
end

function Ring.since(r: Ring, since: number): { Event }
	local out = {}
	for _, e in Ring.snapshot(r) do
		if e.t >= since then table.insert(out, e) end
	end
	return out
end

function Ring.clear(r: Ring)
	table.clear(r.buf)
	r.n = 0
	r.head = 1
end

return Ring
```

Tested under Lune: keeps the newest N in order after wrapping, partial fill keeps order, the snapshot is a copy, `since` filters by time, `clear` empties it. **[Ran]** (One-line `if` compacted for the note.)

Cost: a push is one table write. 64 events × 24 players is about 1,500 small tables, which is negligible. Push from the same places that call `CombatTrace.log` ([[Reproducing Combat Desyncs]]): each event goes into the ring of **every player involved** (attacker and victim), so each player's ring holds their own fights.

## 3. Sanitizing what the client sends [Ours, Ran under Lune]

```lua
--!strict
-- ReplicatedStorage/Combat/Debug/ReportSanitize.luau: pure checks for an in-game bug report.
local S = {}

S.CATEGORIES = table.freeze({
	GhostHit = true, DoubleHit = true, Desync = true, StuckState = true, StuckAnim = true,
	StuckCamera = true, Infinite = true, Exploit = true, Other = true,
})
S.MAX_TEXT = 280
S.MAX_CLIENT_ERRORS = 5
S.MAX_ERROR_LEN = 200

local function finite(x: unknown): boolean
	return type(x) == "number" and x == x and x > -math.huge and x < math.huge
end

-- Best effort: strip things that can identify or contact a person. Not a guarantee.
function S.redact(text: string): string
	local t = string.sub(text, 1, S.MAX_TEXT * 2)
	t = string.gsub(t, "%c", " ")                                   -- control chars and newlines
	t = string.gsub(t, "[%w%._%%+-]+@[%w%.-]+%.%a+", "[email]")
	t = string.gsub(t, "https?://%S+", "[link]")
	t = string.gsub(t, "www%.%S+", "[link]")
	t = string.gsub(t, "discord%.gg/%S+", "[link]")
	t = string.gsub(t, "@[%w_]+", "@[user]")                         -- handles and @everyone pings
	t = string.gsub(t, "%d[%d%s%-]+%d", function(run: string): string
		local digits = string.gsub(run, "%D", "")
		return if #digits >= 5 then "[number]" else run              -- phone numbers, ids
	end)
	t = string.gsub(t, "`", "'")                                      -- no markdown code breakouts
	return string.sub(t, 1, S.MAX_TEXT)
end

-- Replace usernames and display names of everyone in the server (pass longest first).
-- Error messages contain paths like Players.SomeName.PlayerGui or Workspace.SomeName.Humanoid.
function S.scrubNames(text: string, names: { string }): string
	local t = text
	for _, name in names do
		if #name >= 3 then
			local escaped = string.gsub(name, "[%^%$%(%)%%%.%[%]%*%+%-%?]", "%%%0")
			t = string.gsub(t, escaped, "[player]")
		end
	end
	return t
end

export type ClientPart = { category: string, text: string, fps: number?, device: string?, errors: { string } }
local DEVICES = { Touch = true, Gamepad = true, KeyboardMouse = true }

-- Returns nil if the payload is unusable. Never forwards unknown keys.
function S.client(payload: unknown): ClientPart?
	if type(payload) ~= "table" then return nil end
	local p = payload :: { [any]: any }
	local category = p.category
	if type(category) ~= "string" or not S.CATEGORIES[category] then return nil end
	local text = if type(p.text) == "string" then S.redact(p.text) else ""
	local fps: number? = nil
	if finite(p.fps) then fps = math.clamp(math.floor(p.fps), 0, 240) end
	local device: string? = if type(p.device) == "string" and DEVICES[p.device] then p.device else nil
	local errors: { string } = {}
	if type(p.errors) == "table" then
		for i, e in p.errors do
			if type(i) ~= "number" or #errors >= S.MAX_CLIENT_ERRORS then break end
			if type(e) == "string" then
				table.insert(errors, S.redact(string.sub(e, 1, S.MAX_ERROR_LEN)))
			end
		end
	end
	return { category = category, text = text, fps = fps, device = device, errors = errors }
end

-- FNV-1a 32-bit. Groups reports from the same player without sending the UserId.
-- Not cryptographic: keep the salt server-only; anyone with the salt can test UserIds.
function S.pseudonym(userId: number, salt: string): string
	local s = salt .. ":" .. tostring(userId)
	local h = 2166136261
	for i = 1, #s do
		h = bit32.bxor(h, string.byte(s, i))
		h = (bit32.lshift(h, 24) + h * 403) % 4294967296 -- h * 16777619 mod 2^32, exact in doubles
	end
	return string.format("%08x", h)
end

return S
```

Tests that passed under Lune **[Ran]**: redaction removes a handle, an email, a Discord invite, a 9-digit id and a phone number, keeps "3 hits", and strips newlines. Junk payloads are rejected (nil, unknown category). A 100,000-character note and 50 huge error lines are capped. NaN FPS and an unknown device are dropped. An injected `userId` key is not forwarded. Name scrubbing removes `Players.Bob_99.PlayerGui` and names containing pattern characters (`xX.Dark-Lord.Xx`). The pseudonym is stable, salted, differs per user and doesn't contain the id.

Limits of redaction: it is best effort. The real protection is **sending as little free text as possible**: categories carry most of the signal. A no-text build (category only) is a valid choice for live servers.

## 4. Server service (strict Luau, UNTESTED)

```lua
--!strict
-- ServerScriptService/QA/CombatReports.luau  (UNTESTED sketch; not run in Studio)
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local Debug = ReplicatedStorage:WaitForChild("Combat"):WaitForChild("Debug")
local Ring = require(Debug.CombatRing)
local S = require(Debug.ReportSanitize)
-- Server-only config: { build: string, salt: string, matchSeed: number, sendEnabled: boolean }
local Config = require(ServerStorage:WaitForChild("QA"):WaitForChild("ReportConfig"))

local Remote = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("SubmitCombatReport") :: RemoteFunction

local RING_SIZE = 64
local WINDOW = 20            -- seconds of log per report
local PLAYER_COOLDOWN = 60   -- seconds
local SERVER_PER_MINUTE = 6
local QUEUE_CAP = 20
local FLUSH_EVERY = 20       -- seconds; one HTTP request per flush at most
local MAX_BODY = 60_000      -- bytes; keep requests small

local rings: { [Player]: Ring.Ring } = {}
local slotOf: { [Player]: number } = {}
local lastReport: { [Player]: number } = {}
local nextSlot = 0
local sentThisMinute, minuteStart = 0, os.clock()
local queue: { any } = {}
local pausedUntil = 0
local serverTag = S.pseudonym(0, game.JobId) -- short tag, not the raw JobId (empty JobId in Studio)

local Reports = {}

Players.PlayerAdded:Connect(function(p)
	nextSlot += 1
	slotOf[p] = nextSlot
	rings[p] = Ring.new(RING_SIZE)
end)
Players.PlayerRemoving:Connect(function(p)
	rings[p], slotOf[p], lastReport[p] = nil, nil, nil
end)

-- Called by the combat pipeline for every event; `players` are the players involved (attacker and/or victim).
function Reports.record(players: { Player }, kind: string, actorSlot: number, seq: number?, move: string?, value: number?, code: string?)
	local t = Workspace:GetServerTimeNow()
	for _, p in players do
		local r = rings[p]
		if r then
			Ring.push(r, { t = t, k = kind, m = move, who = actorSlot, q = seq, v = value, s = code })
		end
	end
end

function Reports.slot(p: Player): number?
	return slotOf[p]
end

local function playerNames(): { string }
	local names = {}
	for _, p in Players:GetPlayers() do
		table.insert(names, p.Name)
		table.insert(names, p.DisplayName)
	end
	table.sort(names, function(a, b) return #a > #b end) -- longest first
	return names
end

local function formatLog(p: Player, now: number): { string }
	local map: { [number]: number } = { [slotOf[p]] = 0 }
	local nextId = 1
	local out = {}
	for _, e in Ring.since(rings[p], now - WINDOW) do
		local w = map[e.who]
		if w == nil then
			w = nextId
			map[e.who] = w
			nextId += 1
		end
		table.insert(out, string.format("%.3f %s %s %d #%s v=%s %s",
			e.t - now, e.k, e.m or "-", w, if e.q then tostring(e.q) else "-",
			if e.v then string.format("%.2f", e.v) else "-", e.s or "-"))
	end
	return out
end
-- Note: events carry only the actor slot; add a victim slot field if you want "0>1" pairs in the line.

Remote.OnServerInvoke = function(player: Player, payload: unknown): string?
	local now = os.clock()
	if lastReport[player] and now - lastReport[player] < PLAYER_COOLDOWN then return nil end
	if now - minuteStart > 60 then sentThisMinute, minuteStart = 0, now end
	if sentThisMinute >= SERVER_PER_MINUTE or #queue >= QUEUE_CAP then return nil end
	local part = S.client(payload)
	if not part or not rings[player] then return nil end
	lastReport[player] = now
	sentThisMinute += 1

	local names = playerNames()
	local scrubbedErrors = {}
	for _, e in part.errors do table.insert(scrubbedErrors, S.scrubNames(e, names)) end

	local serverNow = Workspace:GetServerTimeNow()
	local code = string.upper(string.sub(string.gsub(HttpService:GenerateGUID(false), "-", ""), 1, 6))
	table.insert(queue, {
		code = code,
		build = Config.build,
		placeVersion = game.PlaceVersion,
		server = serverTag,
		t = math.floor(serverNow),
		seed = Config.matchSeed,
		who = S.pseudonym(player.UserId, Config.salt),
		ping = math.floor(math.clamp(player:GetNetworkPing(), 0, 1) * 1000),
		cat = part.category,
		note = S.scrubNames(part.text, names),
		fps = part.fps,
		device = part.device,
		errors = scrubbedErrors,
		log = formatLog(player, serverNow),
	})
	return code -- shown to the player: "Report BR-7F3A2C sent"
end

local function send(batch: { any }): boolean
	if not Config.sendEnabled then
		print("[CombatReports]", HttpService:JSONEncode(batch)) -- Studio and test places: Output only
		return true
	end
	local body = HttpService:JSONEncode({ reports = batch })
	if #body > MAX_BODY then return false end
	local ok, res = pcall(function()
		return HttpService:RequestAsync({
			Url = HttpService:GetSecret("combat_reports_url"), -- [Unverified] RequestAsync taking a Secret Url
			Method = "POST",
			Headers = { ["Content-Type"] = "application/json" },
			Body = body,
		})
	end)
	if not ok then return false end
	local r = res :: any
	if r.StatusCode == 429 then
		local retry = tonumber(r.Headers and r.Headers["retry-after"]) or 30
		pausedUntil = os.clock() + math.clamp(retry, 5, 120)
		return false
	end
	return r.Success == true
end

local function flush()
	if #queue == 0 or os.clock() < pausedUntil then return end
	local batch = table.move(queue, 1, math.min(#queue, 5), 1, {})
	if send(batch) then
		for _ = 1, #batch do table.remove(queue, 1) end
	end -- on failure the batch stays queued; QUEUE_CAP bounds memory and new reports are refused when full
end

task.spawn(function()
	while true do
		task.wait(FLUSH_EVERY)
		flush()
	end
end)

game:BindToClose(function()
	flush() -- one attempt; BindToClose time is limited
end)

return Reports
```

Notes:
- `serverTag` is a placeholder hash of the JobId; the point is not to need the raw id. If your logs pipeline already uses JobId, it isn't personal data, and you can send it as is.
- `GetSecret` reads a secret set in Creator Hub. The docs' sample builds a URL from a `Secret` with `AddPrefix`/`AddSuffix` and passes it to `GetAsync`. Whether `RequestAsync` accepts a `Secret` as `Url` is **[Unverified]**. If it doesn't, use `PostAsync(url, body)` the way the sample uses `GetAsync`. Secrets aren't available to plugins' local runs, and HTTP requests are off until *Allow HTTP Requests* is on (Experience Settings → Security). **[Docs]**
- Only HTTPS; no ports below 1024 except 80 and 443, and not 1194. **[Docs]**
- The `Retry-After` header name and casing depend on your endpoint. Lower-case it when reading.
- The OnServerInvoke handler doesn't yield, so a slow HTTP call never holds the client's invoke.

## 5. Client button (UNTESTED sketch)

```lua
--!strict
-- StarterPlayerScripts/CombatReportClient.client.luau  (UNTESTED sketch)
local LogService = game:GetService("LogService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Remote = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("SubmitCombatReport") :: RemoteFunction

-- Last 5 client error lines. MessageOut fires for output from this client.
local errors: { string } = {}
LogService.MessageOut:Connect(function(message: string, messageType: Enum.MessageType)
	if messageType == Enum.MessageType.MessageError then
		table.insert(errors, string.sub(message, 1, 200))
		if #errors > 5 then table.remove(errors, 1) end
	end
end)

-- Rolling FPS over the last second.
local frames, fps, acc = 0, 60, 0
RunService.Heartbeat:Connect(function(dt: number)
	frames += 1
	acc += dt
	if acc >= 1 then
		fps, frames, acc = math.floor(frames / acc), 0, 0
	end
end)

local function deviceName(): string
	local mode = UserInputService.PreferredInput
	if mode == Enum.PreferredInput.Touch then return "Touch" end
	if mode == Enum.PreferredInput.Gamepad then return "Gamepad" end
	return "KeyboardMouse"
end

-- Wire to the report UI. Returns the code to show, or nil ("Please wait a minute").
local function submit(category: string, note: string): string?
	local ok, code = pcall(function()
		return Remote:InvokeServer({ category = category, text = note, fps = fps, device = deviceName(), errors = errors })
	end)
	return if ok and type(code) == "string" then code else nil
end

return submit
```

- `LogService.MessageOut(message, messageType, context)` is the documented signal. `GetLogHistory()` returns an array whose entry fields the reference page doesn't document (LihFolk's sample reads `message` and `messageType`). Subscribing keeps only what you need. **[Docs, LihFolk]**
- Client error text can contain the player's own name in instance paths. That is why the server scrubs every name before anything is sent.
- UI: a small button in the pause or settings menu plus an optional key in test builds. Show "Report BR-7F3A2C sent. Add the code to your clip post." Testers on the QA matrix write the code into the failed cell ([[Combat QA Test Matrix]]).

## 6. Clips

- **Ask, don't capture.** Players and testers record with their own tools (OBS, phone recorder, Roblox's own capture). The report code ties the clip to the log. Clips are best frame-stepped on the victim's and attacker's views ([[Frame-Stepping Method for Combat Footage]]).
- `CaptureService` has `StartVideoCaptureAsync`, `StopVideoCapture`, `TakeScreenshotCaptureAsync`, `PromptShareCapture` and upload methods (`UploadCaptureAsync`, `StartUploadCaptureAsync`) **[Docs]**, but the reference pages describe almost nothing. Don't upload captures automatically: they show other players' avatars and names, and uploads are assets tied to the player. Treat any capture-based reporting as **[Unverified]** until tested, and always behind the player's own prompt.
- A server-side alternative that sends no images: attach the last 5 s of the two fighters' motion from the kill-cam recorder (28-byte samples, about 5–6 KB for 2 fighters at 20 Hz) to your own endpoint only. The team can replay it in Studio ([[Spectating and Kill Cams]], [[Replay Systems on Roblox]]).

## 7. Where reports go

| Sink | Fit | Watch |
|---|---|---|
| **Own HTTPS endpoint** (small server, serverless function, or a relay that forwards to your team chat) | Best: stores the full JSON, groups by build and category, can post a summary to Discord itself | You run it; URL as a Secret; the endpoint should check a shared token so random people can't post to it |
| **Discord webhook directly** | Quick for a closed test with one or two servers | Community reports put the limit at about 30 messages per minute **per webhook**, across all servers **[Community, unverified]**; message content has a size cap (2,000 characters in Discord's docs, not re-checked here), so send a summary, not the log; set `allowed_mentions` to an empty parse list so no report can ping anyone; Discord has signalled webhooks aren't meant as a logging service **[Community]** |
| **MemoryStore queue** drained by Open Cloud | No external server | Items expire; needs a job to drain it |
| **AnalyticsService custom events** | Counts by category and build | Not for text or logs |

LihFolk's advice matches: own endpoint, batch, fallback, and don't put chat-app webhooks in game servers. **[LihFolk]**

Scale check: 100 live servers × 6 reports per minute is 600 per minute at the cap, which breaks any single webhook. The per-server cap protects the server, not the sink. The endpoint needs its own global limit, or the game should send only a sample in live servers (for example 1 in 5 reports for categories with plenty of samples, all reports for Exploit and Infinite). **[Ours]**

## 8. Privacy and policy

- Send nothing that identifies a person: no names, display names, UserIds, chat, avatars or contact details. Slots, pseudonyms and move ids are enough to debug.
- Don't ask for an email, Discord handle or any off-platform contact in the form. Roblox's Community Standards restrict soliciting personal information. **[LihFolk]**
- If report text is ever shown to other players (a public known-issues board), filter it with `TextService` first, like any player text. **[LihFolk]**
- Keep the salt and the endpoint secret server-side (ServerStorage config and Secrets). Never ship them in ReplicatedStorage.
- Decide a retention period for stored reports (for example 90 days) and delete older ones. Pseudonyms let you honour a deletion request if you keep a server-side way to compute them.

## Common mistakes
- Trusting identity, time or the combat log from the client payload.
- Sending usernames or UserIds to a third-party webhook.
- Client error lines forwarded raw. They contain `Players.<Name>` paths.
- One HTTP request per click, no batching, no backoff on 429.
- Per-server rate limits only, so 100 servers together flood one webhook.
- The webhook URL in a ModuleScript (it ends up in every client if it sits in ReplicatedStorage).
- A report form that asks for Discord tags.
- Ring buffers keyed by `Player` that are never cleared on `PlayerRemoving`.
- Reports with no build label or report code, so the clip can't be matched to a log.

## Checklist
- [ ] Per-player `CombatRing` (64 events) fed from the same calls as `CombatTrace`.
- [ ] Report built on the server: code, build, place version, server tag, server time, seed, pseudonym, clamped ping, 20 s log with re-mapped slots.
- [ ] Client part validated by `ReportSanitize.client`; errors and note name-scrubbed on the server.
- [ ] Rate limits: per player 60 s, per server 6/min, queue cap 20, one request per 20 s, backoff on 429.
- [ ] Endpoint URL in Secrets; HTTP enabled only where reports are sent; Studio prints instead.
- [ ] Own endpoint (or relay) with a global limit; Discord only as a summary with mentions disabled.
- [ ] No personal data fields; no contact fields in the form; retention period set.
- [ ] Report code shown to the player and written on test cards and clip posts.

## Sources
- Roblox docs (checked 2026-11-05): [HttpService](https://create.roblox.com/docs/reference/engine/classes/HttpService) (RequestAsync, PostAsync, GetSecret, HttpEnabled) · [HTTP service guide](https://create.roblox.com/docs/cloud-services/http-service) (500 HTTP requests per minute per server, separate 2,500 Open Cloud pool, HTTPS and port rules, Allow HTTP Requests) · [Secret](https://create.roblox.com/docs/reference/engine/datatypes/Secret) (AddPrefix/AddSuffix URL sample) · [LogService](https://create.roblox.com/docs/reference/engine/classes/LogService) (MessageOut, GetLogHistory) · [CaptureService](https://create.roblox.com/docs/reference/engine/classes/CaptureService) · [Player:GetNetworkPing](https://create.roblox.com/docs/reference/engine/classes/Player#GetNetworkPing) · [Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow)
- DevForum (community, unverified): [Discord webhook limits?](https://devforum.roblox.com/t/discord-webhook-limits/1436356) (about 30 per minute per webhook, 429 handling, "not a logging service")
- LihFolk Vault V2: In-Game Bug Report Button with Automatic Context (fields, validation, cooldowns, sinks, policy: no contact fields, filtering for public display); HttpService and External APIs; Player Privacy and Data Deletion; Crash and Error Telemetry
- Run log: `combat.spec.luau` under Lune 0.10.5, 2026-11-05: 11/11 passed (ring, sanitizer, name scrub, pseudonym, plus the tests in [[Automated Combat Tests]])

Related: [[Combat Bug Taxonomy and Triage]] · [[Reproducing Combat Desyncs]] · [[Combat Tagging and Combat Logging]] · [[Combat Systems MOC]]
