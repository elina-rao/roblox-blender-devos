---
tags: [combat, debug, tooling, permissions, security, admin, remotes, qa, luau]
source_confidence: medium (GroupService:GetRolesInGroupAsync, RunService:IsStudio, game.CreatorId/CreatorType and UnreliableRemoteEvent facts from the Roblox docs read 2026-11-05; role design from the LihFolk tester-command and admin notes; the information-leak table is our analysis; code UNTESTED, not run or type-checked)
updated: 2026-11-05
---
# Developer-only Combat Tools and Permissions

> [!tldr]
> - **The server decides who sees debug data, on every send and every toggle.** Hiding a button on the client is cosmetic; an exploiter can fire any remote and read anything replicated. Debug streams are **push-only from the server**, filtered by role before `FireClient`.
> - **Identity:** `UserId` allowlist, the place owner (`game.CreatorType == Enum.CreatorType.User` and `UserId == game.CreatorId`), or group rank via `GroupService:GetRolesInGroupAsync(userId, groupId)` (a yielding web call: `pcall`, cache, **fail closed**). `RunService:IsStudio()` grants the developer role in Studio only. Never usernames, display names or anything the client sends.
> - **Roles per tool, not one admin flag:** Viewer (own hitboxes, own frame data), Tester (all overlays, dummy and bot settings, freeze), Developer (trace dumps, server stats, live tuning), Owner. Each tool names its minimum role and whether it may run in **live public servers** at all.
> - **Overlays are information.** Server query shapes of other players, rewound positions, bot/boss intent and hidden timers give a real edge in PvP. Default: in live public servers only Developers get them, with a visible "DEV TOOLS ON" watermark, and **any match where a participant has overlays on is unranked**.
> - Log every toggle and command (who, what, place, server, time), keep a kill switch in the experience config, and review the allowlist each release.

Labels: **[Docs]** Roblox creator docs (read 2026-11-05) · **[LihFolk]** · **[Ours]** · **[Unverified]**.

## 1. Roles and tools

| Tool | Min role | Studio / test place | Live public server | Leak risk if misused |
|---|---|---|---|---|
| Own hurtboxes, reach ring | Viewer | Yes | Yes (own character only) | None: local data |
| Own predicted and server hit shapes | Viewer | Yes | Developer only | Low: own attacks |
| Everyone's server shapes, rewound ghosts | Tester | Yes | Developer only | Medium: exact reach and timing of others |
| State inspector (replicated attributes) | Tester | Yes | Developer only | Low: exploiters can already read attributes, but a clean UI is a free "parry helper" for anyone with the role ([[Auto-Parry Detection and Cue Design]]) |
| Frame-data strip on dummies | Viewer | Yes | Yes, training area only | None |
| Dummy modes, lethal toggle | Viewer | Yes | Training area, rate limited ([[Training Dummies for Combat Testing]]) | Low |
| Practice bot tier / drill choice | Viewer | Yes | Yes, own bot only ([[PvP Practice Bots]]) | None |
| Bot/boss intent overlay | Tester | Yes | Developer only | High in PvE: shows the next move |
| Freeze / step brains, time scale | Tester | Yes | **No** | Griefing |
| Spawn bots/bosses, set HP | Tester | Yes | **No** | Griefing, farming |
| Network graph (own) | Viewer | Yes | Yes | None |
| Server stats, per-remote rates | Developer | Yes | Developer | Low |
| Trace dump of a fight | Developer | Yes | Developer, slots not UserIds ([[In-game Bug Reports with Combat Logs]]) | Privacy if names leak |
| Live tuning overrides | Developer | Yes | Via experience configs only ([[Live Tuning and Balance Configs]]) | Balance for everyone |
| Grant items, currency, rating | — | Test places only | **Never** in live (audited tools only) | Economy |

Role numbers: 0 none, 1 Viewer, 2 Tester, 3 Developer, 4 Owner [Ours]. Ranked integrity rule: when any participant in a ranked match has a role-gated overlay on, the match is unranked and flagged ([[Ranked Integrity - Smurfs Leavers Boosting]]).

## 2. Identity facts [Docs]

| API | Fact |
|---|---|
| `GroupService:GetRolesInGroupAsync(userId, groupId)` | Yields; the docs sample reads `IsMember` and a `Roles` list with `Name` and `Rank`. Older `Player:GetRankInGroup` is deprecated per LihFolk [LihFolk]. Take the **max** `Rank` over `Roles` rather than trusting order |
| `game.CreatorType`, `game.CreatorId` | The place owner: a user id for user-owned games, a group id for group-owned games |
| `RunService:IsStudio()` | True only in Studio sessions; a live server never satisfies it |
| `Player:SetAttribute` on the server | Replicates to clients; use it to tell the client which panels to build (cosmetic only) |
| `UnreliableRemoteEvent` | Good for debug streams: drops are harmless; payload cap 1000 bytes |

## 3. Permission module (strict Luau, UNTESTED)

```lua
--!strict
-- ServerScriptService/Debug/DevAccess.luau  (UNTESTED sketch)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local GroupService = game:GetService("GroupService")

local GROUP_ID = 0                                  -- your studio group, 0 = none
local RANK_TO_ROLE = { { rank = 254, role = 3 }, { rank = 200, role = 2 }, { rank = 100, role = 1 } }
local USER_ROLES: { [number]: number } = {}         -- [userId] = role, reviewed each release
local TEST_PLACES: { [number]: boolean } = {}       -- [placeId] = true for test places
local KILL_SWITCH = false                            -- set from the experience config at boot

export type ToolDef = { minRole: number, live: "no" | "dev" | "yes" }

local TOOLS: { [string]: ToolDef } = {
	ownHurtboxes = { minRole = 1, live = "yes" },
	ownHitShapes = { minRole = 1, live = "dev" },
	allHitShapes = { minRole = 2, live = "dev" },
	inspector = { minRole = 2, live = "dev" },
	aiIntent = { minRole = 2, live = "dev" },
	freeze = { minRole = 2, live = "no" },
	serverStats = { minRole = 3, live = "dev" },
	traceDump = { minRole = 3, live = "dev" },
}

local roleCache: { [Player]: number } = {}
local overlays: { [Player]: { [string]: boolean } } = {}
local lastToggle: { [Player]: number } = {}

local DevAccess = {}

local function isTestEnv(): boolean
	return RunService:IsStudio() or TEST_PLACES[game.PlaceId] == true
end

local function lookupRole(player: Player): number
	if RunService:IsStudio() then return 3 end
	local explicit = USER_ROLES[player.UserId]
	if explicit then return explicit end
	if game.CreatorType == Enum.CreatorType.User and player.UserId == game.CreatorId then return 4 end
	local groupId = if game.CreatorType == Enum.CreatorType.Group then game.CreatorId else GROUP_ID
	if groupId == 0 then return 0 end
	local ok, info = pcall(function()
		return GroupService:GetRolesInGroupAsync(player.UserId, groupId)
	end)
	if not ok or type(info) ~= "table" or info.IsMember ~= true or type(info.Roles) ~= "table" then
		return 0 -- fail closed
	end
	local best = 0
	for _, r in info.Roles do
		if type(r) == "table" and type(r.Rank) == "number" then best = math.max(best, r.Rank) end
	end
	if best >= 255 then return 4 end
	for _, row in RANK_TO_ROLE do
		if best >= row.rank then return row.role end
	end
	return 0
end

function DevAccess.role(player: Player): number
	local cached = roleCache[player]
	if cached then return cached end
	local r = lookupRole(player)
	roleCache[player] = r
	player:SetAttribute("DevRole", r) -- the client builds panels from this; cosmetic only
	return r
end

-- Can this player use this tool in this server right now?
function DevAccess.allowed(player: Player, tool: string): boolean
	if KILL_SWITCH and not RunService:IsStudio() then return false end
	local def = TOOLS[tool]
	if not def then return false end
	local r = DevAccess.role(player)
	if r < def.minRole then return false end
	if isTestEnv() then return true end
	if def.live == "no" then return false end
	if def.live == "dev" then return r >= 3 end
	return true
end

-- Toggle remote handler body: validated like any player remote.
function DevAccess.setOverlay(player: Player, tool: any, on: any): boolean
	if type(tool) ~= "string" or type(on) ~= "boolean" or #tool > 32 then return false end
	local t = os.clock()
	if (lastToggle[player] or 0) > t - 0.25 then return false end -- 4 toggles/s
	lastToggle[player] = t
	if on and not DevAccess.allowed(player, tool) then
		warn(string.format("[Dev] denied %d %s", player.UserId, tool))
		return false
	end
	local set = overlays[player] or {}
	overlays[player] = set
	set[tool] = on or nil
	player:SetAttribute("DevOverlay_" .. tool, on)
	player:SetAttribute("DevToolsOn", next(set) ~= nil) -- watermark + unranked flag read this
	print(string.format("[Dev] %d %s=%s place=%d job=%s", player.UserId, tool, tostring(on), game.PlaceId, game.JobId))
	return true
end

-- Who should receive a debug stream for a fight between a and b?
function DevAccess.viewersFor(tool: string, a: Model?, b: Model?): { Player }
	local out = {}
	for player, set in overlays do
		if set[tool] and DevAccess.allowed(player, tool) then -- re-check on every send
			local ch = player.Character
			local own = ch ~= nil and (ch == a or ch == b)
			if tool ~= "ownHitShapes" or own then table.insert(out, player) end
		end
	end
	return out
end

Players.PlayerRemoving:Connect(function(p)
	roleCache[p] = nil
	overlays[p] = nil
	lastToggle[p] = nil
end)

return DevAccess
```

Notes:
- `viewersFor` re-checks `allowed` on every send, so the kill switch and role changes take effect immediately.
- The same "denied" result for unknown tools and missing roles, so probing reveals nothing (LihFolk rule).
- Studio returns role 3 for every test client, which is what multi-client tests want. Never use a check that a live server could satisfy.
- Roles are cached for the session. If you demote someone mid-session, clear their cache entry from an admin command.
- The `print` is a minimum audit trail; send it to your logging pipeline in production ([[Anti-Cheat Response Ladder and Ban API]] has the logging shape).

## 4. Client side: cosmetic gates

- Build the dev panel only when `DevRole ≥ 1`; each button calls the toggle remote and waits for the attribute to flip.
- An exploiter who sets `DevRole` locally gets a panel whose toggles are denied and whose streams never arrive. Replicated attributes they could already read; nothing else leaks.
- Show a bright **DEV TOOLS ON** watermark whenever `DevToolsOn` is true, so screenshots and clips are never mistaken for normal play (LihFolk debug-panel rule).
- In ranked queues, the matchmaker reads `DevToolsOn` and either refuses to queue or marks the match unranked ([[Cross-Server Matchmaking on Roblox]]).

## 5. Keeping dangerous tools out of live builds

| Measure | How |
|---|---|
| Separate modules | Spawn, freeze, grant and time-scale commands live in a module inserted only into test places (per-environment Rojo project) |
| Place gating | `TEST_PLACES` ids checked server-side; live place id never listed |
| Kill switch | A boolean in the experience config read at boot and on refresh ([[Live Tuning and Balance Configs]]) |
| Release check | Grep for stale `USER_ROLES` entries, `live = "yes"` on anything that changes state, and debug remotes not routed through the router ([[Remote Hardening for Combat]]) |
| Studio-only harnesses | Network Simulator profiles and `StudioTestService` scenarios never ship ([[Reproducing Combat Desyncs]], [[Automated Combat Tests]]) |

## Common mistakes
- Hiding the panel on the client and calling it security.
- Allowlisting by username, or trusting a `isDev` flag the client sends.
- One admin boolean, so whoever can see hitboxes can also spawn bosses.
- Debug streams fired with `FireAllClients` "because only devs have the UI".
- Group lookups without `pcall`, or failing *open* when the web call errors.
- Devs with overlays in ranked matches, or overlay footage in trailers without a watermark.
- Trace dumps containing UserIds or names.
- Toggle remotes without type checks and rate limits.

## Checklist
- [ ] `DevAccess.role` from UserId allowlist, owner, group rank; Studio = developer; fail closed.
- [ ] Every tool has a min role and a live policy; dangerous tools absent from live builds.
- [ ] Streams filtered per send with `viewersFor`; unreliable, batched, under 1000 bytes.
- [ ] Toggle remote validated and rate limited; every toggle logged.
- [ ] `DevToolsOn` drives the watermark and the unranked flag.
- [ ] Kill switch in the experience config; allowlist reviewed each release.

## Sources
- Builds on [[Combat Debug Overlays]], [[Remote Hardening for Combat]], [[Anti-Exploit for Combat]], [[Live Tuning and Balance Configs]]
- [Roblox docs: GroupService](https://create.roblox.com/docs/reference/engine/classes/GroupService) (`GetRolesInGroupAsync`) · [RunService:IsStudio](https://create.roblox.com/docs/reference/engine/classes/RunService#IsStudio) · [DataModel.CreatorId](https://create.roblox.com/docs/reference/engine/classes/DataModel#CreatorId) · [UnreliableRemoteEvent](https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent) · [Remote events](https://create.roblox.com/docs/scripting/events/remote)
- LihFolk Vault V2: Gated Tester Commands and Debug Panels (server role check per call, per-command roles, test-only flag, logging, watermark); Admin Commands Done Safely - Permissions and Audit Logs (owner via CreatorId, fail closed, Studio convenience rule); Visual AI Debugging (debug streams to admins only)

Related: [[Combat QA Test Matrix]] · [[In-game Bug Reports with Combat Logs]] · [[Combat Systems MOC]]
