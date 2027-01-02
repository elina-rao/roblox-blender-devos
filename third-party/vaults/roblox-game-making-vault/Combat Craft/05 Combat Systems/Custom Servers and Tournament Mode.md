---
tags: [combat, competitive, tournament, private-servers, reserved-servers, custom-servers, rules, spectating, replay, anti-exploit, teleportservice, textchatservice, luau, strict]
source_confidence: medium (private-server rules from the Roblox Private servers page read 2026-11-05; PrivateServerId/OwnerId, ReservedServerId and server-kind facts from LihFolk V2 citing the teleport docs as of Oct 2026; JJS and TSB panels from their Fandom wikis via api.php 2026-11-05; RuleSet, host commands, PauseClock and the tournament flow are ours, strict Luau, UNTESTED, not run or type-checked)
updated: 2026-11-05
---
# Custom Servers and Tournament Mode

> [!tldr]
> - Use **three server kinds** with one detection module: **Public** (`PrivateServerId == ""`), **Reserved** (`PrivateServerId ~= ""` and `PrivateServerOwnerId == 0`, created by your code through `TeleportOptions.ReservedServerId`) and **Private** (owner's UserId in `PrivateServerOwnerId`). Owner powers exist only in Private servers. Host and referee powers in Reserved servers come from a **server-side match record**, never from teleport data.
> - **Custom rules are data:** one `RuleSet` with a spec per key (type, min, max, step). Patches are **validated and all-or-nothing**, the result is frozen and its **hash** goes on every match result. Games that use non-standard rules **never count for ranked, leaderboards or progression**. TSB's PS+ goes up to 10× multipliers and a "No Stun" its own wiki calls game-breaking. Cap ours (damage 0.25–3×).
> - **Presets beat toggles.** JJS's owner panel can load its own event balance sets ("Roulette Changes", "Creator Clash Changes"). Ship **Practice**, **Casual** and **Tournament** presets, and lock the Tournament keys while a match is live.
> - **Tournament mode** is a reserved match server with a **roster by UserId** (players, referee, casters), **no characters for spectators** (`CharacterAutoLoads = false`), a **pause that stops match time** (a `PauseClock` that every combat timer reads), auto-pause on a roster disconnect, **fixed loadouts** (the `template`/`fixed` policy from [[Normalised PvP Modes]]), an **always-on replay**, and dev tools off.
> - **Brackets live outside the match server:** a tournament record (teams, matches, one reserved-server GUID per match) written with `UpdateAsync`. Match servers report results **idempotently**. In-server spectating is for referees and casters; the public watches a **delayed stream**, because ghosting can't be blocked ([[Spectating and Kill Cams]]).

Labels: **[Docs]** · **[LihFolk]** (citing docs as of Oct 2026) · **[Wiki]** · **[Ours]** · **[Unverified]**.

## 1. Server kinds and what each may do

| | Public | Private (player-owned) | Hosted custom (reserved, listed) | Tournament match (reserved) |
|---|---|---|---|---|
| Created by | Matchmaking | Player, from the game page | Our code, for a host | Our bracket service |
| Who has power | Nobody | `PrivateServerOwnerId` + co-owners | Host UserId in the server record | Referee(s) in the match record |
| Rules | Standard | Any preset or toggle within caps | Any preset or toggle within caps | Tournament preset, locked while a match is live |
| Ranked / leaderboard / drops | Yes | No (or capped cosmetic progress only) | No | Tournament result only |
| Listing | n/a | Invite link / friends | Server list (MemoryStore sorted map, names filtered by `TextService`) | Hidden; teleport by roster |

Facts **[Docs]** / **[LihFolk]**:
- Private servers need the game to be **public**. Turn them on under Audience > Access Settings. They are a **monthly Robux subscription or free**. **Changing the price cancels all active subscriptions.** They **can't be combined with paid access**. **Under-13 players may not be able to join** them, depending on parental settings. **Roblox Plus** subscribers get paid private servers free, and you earn **up to 100 Robux per subscriber per month** based on their time in your paid private servers.
- `PrivateServerId` is set in both private and reserved servers. `PrivateServerOwnerId` is the owner for private servers and `0` for reserved ones. Neither is replicated, so publish the kind as an attribute for the UI.
- Reserved servers: generate a GUID, set `TeleportOptions.ReservedServerId`, call `TeleportAsync`. The ID stays valid indefinitely (a new instance starts if none is running). `ReserveServerAsync` is deprecated. Teleports don't work in Studio playtests. Set match places to **Secure within universe only**.
- JJS's "Custom Servers" behave like **reserved servers made for a host** and shown in an in-game list with a name and icon. The wiki describes creating one as being teleported to "your own server with private server commands, where any player can join". How JJS builds it isn't documented, so this is our reading **[Wiki]** **[Unverified]**.

## 2. What the reference games expose (rule toggles)

| Category | TSB Private Server+ (499 R$) **[Wiki]** | JJS private servers (free) **[Wiki]** | Ours |
|---|---|---|---|
| Numbers | Attack speed, damage, health, regen, speed, gravity: **0–10×** in 0.5 steps | Damage and knockback multipliers, gravity (196.2), walk speed (16), jump power (40), debris size | Damage, knockback, cooldown multipliers within caps, gravity, lives, round time |
| Kit rules | No cooldown, no dash cooldown, no stun, no ragdoll, no block, no attack, random or dual moveset, finishers only | Overpowered characters on/off, per-player skills, melee, parkour, evasive and awakening toggles | Allowed kits list, awakenings on/off, stat policy |
| Meter | Infinite, instant, give, remove, force awakening | Infinite awakening | Awakenings on/off, start meter value |
| Arena | Storm (shrinking damage zone with damage and speed multipliers), build mode, hide map | Destruction on/off, destruction respawns, friendly fire, team icons | Destruction, ring-out, friendly fire ([[Friendly Fire and AoE Rules]]) |
| Moderation | Lock server, kick on death, refresh, shutdown, chat `/ban /kick /announce` | Lock, voice-chat whitelist, votekick, voteban, kill feed, **DPS cap** | Lock, kick, co-hosts, kill feed |
| Presets | n/a | **Roulette Changes**, **Creator Clash Changes** (event balance sets) | Practice, Casual, Tournament |
| Dummies | Attacking, blocking, normal | Normal, attacking, low HP, immortal, bullet, blocking, counter, evasive | Our training dummy modes ([[Training Dummies for Combat Testing]]) |

Lessons:
- **Toggles become content.** Both games' private servers are used for practice, content creation, builds and community tournaments (JJS's wiki lists hosting tournaments as a use of custom servers) **[Wiki]**.
- **Cap the dangerous toggles.** TSB's wiki warns that "No Stun" breaks the game and heats low-end devices. Every toggle in our spec has bounds, and "no stun" doesn't exist. Use the practice dummy instead.
- **A DPS cap** (JJS) is a blunt answer to one-shot custom builds. Our version is the damage multiplier cap plus the existing per-hit validation ([[Remote Hardening for Combat]]).

## 3. RuleSet (strict Luau, UNTESTED)

```lua
--!strict
-- ReplicatedStorage/Shared/RuleSet.luau  (UNTESTED sketch; not run or type-checked)
-- Pure: validation, presets and hashing. The server owns the live copy.
export type Rules = {
	damageMult: number,
	knockbackMult: number,
	cooldownMult: number,
	gravity: number,
	lives: number,
	roundTime: number,      -- seconds; 0 = no limit
	friendlyFire: boolean,
	destruction: boolean,
	awakenings: boolean,
	ringOut: boolean,
	statPolicy: string,     -- "full" | "template" | "fixed" (Normalised PvP Modes)
}

type Spec =
	{ kind: "number", min: number, max: number, step: number }
	| { kind: "boolean" }
	| { kind: "enum", values: { string } }

local SPEC: { [string]: Spec } = {
	damageMult = { kind = "number", min = 0.25, max = 3, step = 0.25 },
	knockbackMult = { kind = "number", min = 0.5, max = 2, step = 0.25 },
	cooldownMult = { kind = "number", min = 0, max = 2, step = 0.25 }, -- 0 only in Practice
	gravity = { kind = "number", min = 98.1, max = 392.4, step = 9.81 },
	lives = { kind = "number", min = 1, max = 9, step = 1 },
	roundTime = { kind = "number", min = 0, max = 900, step = 30 },
	friendlyFire = { kind = "boolean" },
	destruction = { kind = "boolean" },
	awakenings = { kind = "boolean" },
	ringOut = { kind = "boolean" },
	statPolicy = { kind = "enum", values = { "full", "template", "fixed" } },
}

local STANDARD: Rules = table.freeze({
	damageMult = 1, knockbackMult = 1, cooldownMult = 1, gravity = 196.2,
	lives = 2, roundTime = 240, friendlyFire = false, destruction = true,
	awakenings = true, ringOut = true, statPolicy = "template",
})

local RuleSet = {}
RuleSet.STANDARD = STANDARD

local function withPatch(patch: { [string]: any }): Rules
	local r = table.clone(STANDARD) :: any
	for k, v in patch do
		r[k] = v
	end
	return table.freeze(r) :: Rules
end

RuleSet.PRESETS = table.freeze({
	Casual = STANDARD,
	Practice = withPatch({ cooldownMult = 0, lives = 9, roundTime = 0, ringOut = false }),
	Tournament = withPatch({ lives = 2, roundTime = 180, destruction = false, statPolicy = "fixed" }),
})

-- Keys a Tournament match locks while live (referee can still pause).
RuleSet.TOURNAMENT_LOCK = table.freeze({
	damageMult = true, knockbackMult = true, cooldownMult = true, gravity = true,
	lives = true, roundTime = true, awakenings = true, statPolicy = true, destruction = true,
})

local function check(key: string, value: unknown): (any, string?)
	local spec = SPEC[key]
	if spec == nil then
		return nil, `unknown rule {key}`
	end
	if spec.kind == "number" then
		if type(value) ~= "number" or value ~= value then
			return nil, `{key}: number expected`
		end
		local snapped = spec.min + math.round((value - spec.min) / spec.step) * spec.step
		return math.clamp(snapped, spec.min, spec.max), nil
	elseif spec.kind == "boolean" then
		if type(value) ~= "boolean" then
			return nil, `{key}: boolean expected`
		end
		return value, nil
	else
		if type(value) ~= "string" or table.find(spec.values, value) == nil then
			return nil, `{key}: not an allowed value`
		end
		return value, nil
	end
end

-- All-or-nothing: returns new frozen rules, or nil and every error.
function RuleSet.apply(current: Rules, patch: { [string]: unknown }, locked: { [string]: boolean }?): (Rules?, { string })
	local errs: { string } = {}
	local out = table.clone(current) :: any
	for key, value in patch do
		if type(key) ~= "string" then
			table.insert(errs, "rule key must be a string")
			continue
		end
		if locked and locked[key] then
			table.insert(errs, `{key} is locked during a live match`)
			continue
		end
		local clean, err = check(key, value)
		if err then
			table.insert(errs, err)
		else
			out[key] = clean
		end
	end
	if #errs > 0 then
		return nil, errs
	end
	return table.freeze(out) :: Rules, errs
end

-- Deterministic text form for match logs and replay headers.
function RuleSet.hash(rules: Rules): string
	local keys = {}
	for k in SPEC do
		table.insert(keys, k)
	end
	table.sort(keys)
	local parts = table.create(#keys)
	for _, k in keys do
		table.insert(parts, `{k}={tostring((rules :: any)[k])}`)
	end
	return table.concat(parts, ";")
end

-- Only exact standard or tournament rules may report results anywhere persistent.
function RuleSet.isOfficial(rules: Rules): boolean
	local h = RuleSet.hash(rules)
	return h == RuleSet.hash(RuleSet.PRESETS.Casual) or h == RuleSet.hash(RuleSet.PRESETS.Tournament)
end

return RuleSet
```

Notes:
- The combat pipeline reads `Rules.damageMult` etc. inside the one `applyHit` ([[One Combat Path for Players and NPCs]]). Clients get the rules as a JSON attribute plus the hash for prediction and UI. The server never reads rules back from a client.
- `math.round` snapping keeps values on a step grid, so hashes are stable and "1.0000001×" can't sneak past `isOfficial`. Floating-point steps like 9.81 may still produce long decimals in the hash. Round to 2 places in `hash` if that shows up **[Unverified]**.
- Fixed loadouts aren't rule keys. The Tournament preset sets `statPolicy = "fixed"`, and the tournament record names each player's kit ([[Normalised PvP Modes]]).

## 4. Host commands, lock and pause (strict Luau, UNTESTED)

```lua
--!strict
-- ServerScriptService/Custom/HostService.luau  (UNTESTED sketch)
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RuleSet = require(ReplicatedStorage.Shared.RuleSet)
local remote = ReplicatedStorage.Remotes.HostCommand :: RemoteEvent

type Role = "Owner" | "Host" | "Referee" | "Player" | "Caster" | "None"

local HostService = {
	rules = RuleSet.PRESETS.Casual,
	matchLive = false,
	locked = false,
}

-- Filled by the match bootstrap from the server-side match record (never teleport data).
local roster: { [number]: Role } = {}
local lastCall: { [number]: number } = {}

local function kind(): "Public" | "Reserved" | "Private"
	if game.PrivateServerId == "" then return "Public" end
	if game.PrivateServerOwnerId == 0 then return "Reserved" end
	return "Private"
end

function HostService.roleOf(player: Player): Role
	local k = kind()
	if k == "Private" and player.UserId == game.PrivateServerOwnerId then
		return "Owner"
	end
	return roster[player.UserId] or "None"
end

function HostService.setRoster(map: { [number]: Role })
	roster = map
end

local function publish()
	workspace:SetAttribute("RulesJson", HttpService:JSONEncode(HostService.rules))
	workspace:SetAttribute("RulesHash", RuleSet.hash(HostService.rules))
	workspace:SetAttribute("Official", RuleSet.isOfficial(HostService.rules))
	workspace.Gravity = HostService.rules.gravity
end

local CAN_EDIT: { [Role]: boolean } = { Owner = true, Host = true, Referee = true }

local handlers: { [string]: (Player, Role, unknown) -> () } = {
	SetRules = function(_p, _role, arg)
		if type(arg) ~= "table" then return end
		local lock = if HostService.matchLive then RuleSet.TOURNAMENT_LOCK else nil
		local new, errs = RuleSet.apply(HostService.rules, arg :: any, lock)
		if new then
			HostService.rules = new
			publish()
		else
			warn("[Host] rejected:", table.concat(errs, "; "))
		end
	end,
	LoadPreset = function(_p, _role, arg)
		if HostService.matchLive or type(arg) ~= "string" then return end
		local preset = (RuleSet.PRESETS :: any)[arg]
		if preset then
			HostService.rules = preset
			publish()
		end
	end,
	Lock = function(_p, _role, arg)
		if type(arg) == "boolean" then
			HostService.locked = arg
			workspace:SetAttribute("ServerLocked", arg)
		end
	end,
}

remote.OnServerEvent:Connect(function(player: Player, command: unknown, arg: unknown)
	local now = os.clock()
	if now - (lastCall[player.UserId] or 0) < 0.25 then return end
	lastCall[player.UserId] = now
	if type(command) ~= "string" then return end
	local role = HostService.roleOf(player)
	if not CAN_EDIT[role] then return end
	local handler = handlers[command]
	if handler then
		handler(player, role, arg)
	end
end)

-- Lock: Roblox can't refuse a join on a private or reserved server, so kick on arrival.
Players.PlayerAdded:Connect(function(player)
	if HostService.locked and HostService.roleOf(player) == "None" then
		player:Kick("This server is locked by its host.")
	end
end)

Players.PlayerRemoving:Connect(function(p)
	lastCall[p.UserId] = nil
end)

publish()
return HostService
```

### Pause that actually stops time

A pause has to freeze **match time**, not just characters. Otherwise cooldowns, meters, burn ticks and the round timer keep running. Every match-scoped timer reads one clock that skips paused intervals:

```lua
--!strict
-- ReplicatedStorage/Shared/PauseClock.luau  (UNTESTED sketch)
-- Server sets attributes; clients compute the same value for UI and prediction.
local PauseClock = {}

-- Match time = server time minus all paused time so far.
function PauseClock.now(): number
	local t = workspace:GetServerTimeNow()
	local pausedTotal = workspace:GetAttribute("PausedTotal") :: number? or 0
	local pausedAt = workspace:GetAttribute("PausedAt") :: number?
	if pausedAt then
		return pausedAt - pausedTotal -- frozen at the moment of the pause
	end
	return t - pausedTotal
end

function PauseClock.isPaused(): boolean
	return workspace:GetAttribute("PausedAt") ~= nil
end

-- Server only.
function PauseClock.pause()
	if PauseClock.isPaused() then return end
	workspace:SetAttribute("PausedAt", workspace:GetServerTimeNow())
end

function PauseClock.resume()
	local pausedAt = workspace:GetAttribute("PausedAt") :: number?
	if not pausedAt then return end
	local total = (workspace:GetAttribute("PausedTotal") :: number? or 0)
		+ (workspace:GetServerTimeNow() - pausedAt)
	workspace:SetAttribute("PausedTotal", total)
	workspace:SetAttribute("PausedAt", nil)
end

return PauseClock
```

Pause rules **[Ours]**:
- While paused, the combat router rejects every intent ([[Remote Hardening for Combat]]). The server anchors each fighter's `HumanoidRootPart`, and casts in flight are cancelled with no hit. Resuming restores free movement after a 3-second countdown.
- Cooldowns, buffs, combat tags and round time all store **match-time deadlines** (`PauseClock.now() + duration`). Code that uses `os.clock()` for these breaks under pause. Replays store match time too ([[Replay Systems on Roblox]]).
- Only the referee can pause manually. **Auto-pause** when a rostered player leaves during a live round, with a **3-minute reconnect window**. Rejoining means teleporting to the same `ReservedServerId` from the hub. After the window, the referee rules a forfeit or a regame.
- A **regame rule** for very early disconnects (within 10 s and before any damage) avoids arguments.

## 5. Tournament flow

```
Host creates tournament (hub UI, Host role)  -> Tournaments_v1[tid] = { rules = "Tournament", teams = {}, state = "Registration" }
Teams register by UserId (roster locked at check-in; subs must be pre-registered)
Bracket generated (single or double elimination; seeds by rating or random)
   each match: { id, round, a, b, serverId = HttpService:GenerateGUID(false), state = "Pending", bestOf = 3 }
Hub teleports both teams + referee + casters: TeleportOptions.ReservedServerId = match.serverId
Match server: reads the record by PrivateServerId -> roster roles, kits, best-of
   CharacterAutoLoads = false; LoadCharacterAsync only for Player roles
   games loop inside one server; replay recorded per game
   result: UpdateAsync(tid): only if match.state ~= "Done"; set winner, scores, rules hash, replay ids
Hub watches the record and advances the bracket; late teleports into a Done match bounce back to the hub
```

- **One reserved GUID per match**, created with the bracket, so retries and reconnects land in the same server. A match server that starts and finds `state == "Done"` sends arrivals back (LihFolk's run-guard pattern) **[LihFolk]**.
- **Spectator slots:** a reserved server has its place's max players **[LihFolk]**, so size the tournament place for players + referee + casters (a 2v2 plus 1 referee and 3 casters needs 8). Spectators are roster role `Caster` with no character. They use the client spectate camera and are excluded from hit queries automatically, because they have no body ([[Spectating and Kill Cams]]).
- **Chat separation:** put casters and the referee in their own `TextChannel` and block delivery to players with `TextChannel.ShouldDeliverCallback`, so in-server spectators can't call out positions in game chat. This doesn't stop Discord. **[Docs]** via vault notes
- **Tell players their match is ready** with an experience notification ("Your quarter-final starts in 10 minutes"). It's personal and actionable, but only reaches opted-in 13+ players and **delivery isn't guaranteed**. Always mirror it in the hub UI **[LihFolk]**.
- **Region and ping:** where a reserved server starts isn't documented **[Unverified]**. Log `Player:GetNetworkPing()` for every rostered player at match start. Offer region-split brackets or a ping-cap rule for large events ([[Ping and Parry Fairness]]).

## 6. Replays and review

- Every tournament game records the state + event stream ([[Replay Systems on Roblox]]) with its header: rules hash, move-table hash, `PlaceVersion`, tournament and match ids.
- Store **one copy per match**, keep it for the tournament's dispute window plus 30 days, then delete it (DataStores don't expire).
- The referee panel can replay the last 30 s from the server ring buffer during a pause ([[Spectating and Kill Cams]]). That settles "did that hit?" disputes without trusting either player's client.
- Deepwoken posts a **public log of Chime matches** involving ranked players in its community server **[Wiki]**. A results feed (bracket + scores + replay code) is the cheap version of that.

## 7. Anti-cheat in tournaments

| Risk | Control |
|---|---|
| Wrong person plays (account sharing, ringers) | Roster by UserId at check-in; minimum account age; subs pre-registered; referee can see the roster |
| Banned or flagged accounts | Check your own enforcement record and the ban history (Ban API) at registration ([[Anti-Cheat Response Ladder and Ban API]]) |
| Dev overlays or tools | `DevAccess` refuses every overlay and tool in tournament servers, Developers included ([[Developer-only Combat Tools and Permissions]]) |
| Exploits mid-match | Same server checks as ranked. **Log and flag for the referee; don't auto-kick on soft signals** during a final. Hard violations (impossible movement, remote abuse) still mitigate instantly ([[Exploit Case Studies in Roblox Combat]]) |
| Ghosting by spectators | Only referee and casters in server; the public watches a **delayed stream**; casters' channel isolated |
| Lag switching / disconnect abuse | Auto-pause has a limited number of uses per team; repeated drops forfeit; ping logged ([[Ranked Integrity - Smurfs Leavers Boosting]]) |
| Macros and auto-parry | The design answers in [[Auto-Parry Detection and Cue Design]] apply; publish a tournament rulebook that bans external macros, with replay review as evidence |
| Avatar advantages | Tournament characters use the same filtered R6 appearance ([[Avatar Filtering for Fair Combat]]) |

## 8. Monetisation and policy notes
- A price change cancels every private-server subscription, so choose free or a low price once. JJS made private servers free. TSB dropped its private-server price from 75 to 25 R$ in Feb 2023 and later made them free, selling the admin panel as a separate pass (PS+) **[Wiki]** ([[Monetisation in Roblox Combat Games]]).
- Never sell anything usable in tournament or ranked. A PS+-only character (TSB's Sorcerer is playable only in PS+ private servers **[Wiki]**) is fine because it never enters ranked.
- Hosted custom server names and icons are user content: filter names with `TextService` and moderate icons (or offer a fixed icon set).

## Common mistakes
- Owner checks on the client, or reading host rights from teleport data.
- Treating `PrivateServerId ~= ""` as "player-owned"; reserved servers then hand owner powers to owner `0`.
- Unbounded multipliers and a "no stun" toggle.
- Custom-rule games feeding ranked, leaderboards or drops.
- A pause that freezes characters while cooldowns and round time keep counting.
- Spectators spawned as characters (they get hit, body-block and move cameras around).
- Changing tournament rules mid-match because the host's panel still works.
- No replay or rules hash on results, so disputes come down to who shouts loudest.
- Auto-banning on a soft signal during a final.
- Changing the private-server price for a "sale".

## Checklist
- [ ] One server-kind module; owner, host and referee roles decided on the server.
- [ ] `RuleSet` spec with caps; presets Practice, Casual, Tournament; lock while live.
- [ ] Rules hash on every result; non-official rules never persist anywhere competitive.
- [ ] `PauseClock` used by every match timer; auto-pause and reconnect window.
- [ ] Tournament record with per-match GUIDs; idempotent result writes; run guard.
- [ ] Place size covers spectator slots; spectators have no characters; caster chat isolated.
- [ ] Replays recorded and kept for the dispute window.
- [ ] Dev tools off in tournament servers; roster by UserId; rulebook published.

## Sources
- Roblox docs: [Private servers](https://create.roblox.com/docs/production/monetization/private-servers) (enable, monthly or free, price change cancels subscriptions, no paid access at the same time, under-13 note, Plus payout up to 100 R$) · [DataModel](https://create.roblox.com/docs/reference/engine/classes/DataModel) (`PrivateServerId`, `PrivateServerOwnerId`, `PlaceVersion`)
- Fandom wikis via `api.php?action=parse` on 2026-11-05: [TSB Private Server+ Gamepass](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Private_Server%2B_Gamepass) · [TSB Updates](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Updates) · [JJS Private Servers](https://jujutsu-shenanigans.fandom.com/wiki/Private_Servers) · [JJS Gamemodes](https://jujutsu-shenanigans.fandom.com/wiki/Gamemodes) · [Deepwoken Version History 2025](https://deepwoken.fandom.com/wiki/Version_History/2025)
- LihFolk Vault V2: Reserved and Private Servers in Practice (server kinds, ReservedServerId, run guard, capacity, Secure within universe only); Experience Notifications and Return Prompts; TeleportService - Engine Reference Card

Related: [[Cross-Server Matchmaking on Roblox]] · [[Normalised PvP Modes]] · [[Spectating and Kill Cams]] · [[Replay Systems on Roblox]] · [[Developer-only Combat Tools and Permissions]] · [[Competitive Support in Roblox Combat Games]] · [[Public Test Servers and Balance Rollouts]] · [[Combat Systems MOC]]
