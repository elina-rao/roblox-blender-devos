---
tags: [game-feel, architecture, event-bus, feedback, presets, remotes, reduced-motion, luau, roblox, pvp]
source_confidence: medium (Roblox APIs from the docs and the read-only LihFolk vault; architecture is our design; code is an untested strict Luau sketch; numbers are rule of thumb)
updated: 2026-11-05
---
# Combat Moment Event Bus

> [!tldr]
> - One pipe for every special moment: the **server** detects a moment (counter-hit, perfect parry, guard break, knock, KO, clutch) and sends a small `{kind, role, position, attacker, victim}` event **only to the players who should see it**, each with their **role** (Attacker, Victim, Onlooker, Spectator). The **client bus** looks up a **preset** for that kind and role and hands each cue to a channel handler: Camera, HitStop, Slowmo, VFX, SFX, UI, Music.
> - The bus, not the handlers, enforces the rules from [[Special Moment Feedback Tiers]]: **per-kind cooldowns**, a **0.3 s merge window** where only a higher tier gets through, a **budget** of one Camera/Slowmo cue per 3.5 s, **group-fight scaling** (three or more fighters: no slow-mo, no extra hit-stop), and the **comfort gate** (reduced motion drops camera and slow-mo; hit-stop stays, since it is timing).
> - The server decides **who** gets an event and **in which role**; the client decides **how loud**. The server never sends far-away fights to a client (bandwidth, and it would leak fight locations).
> - Presets are **data** (a table per kind), so designers tune tiers without touching handlers. Handlers stay the existing modules: [[Hit-Stop and Impact Frames]], [[Camera Shake]], [[Screen Effects]], [[Combat Audio in Roblox - Sound vs Audio API]], [[Damage Numbers and Hit Indicators]].
> - Client-only moments about your own state (entering low HP) go through the same bus with `emitLocal`, so they obey the same budget and comfort rules.

Revised 2026-11-05: the comfort gate no longer halves hit-stop under reduced motion (TL;DR and code), per [[Feel Preset Library]] conflict 8.

Canonical name: the `CombatMoment` remote is a `Moment` record in `CombatEvents` (under `ReplicatedStorage.Remotes`); see [[Combat Network Protocol]].

Revised 2026-11-05: parry colour is an open decision (yellow/gold vs amber (255,170,40) vs blue); the colour named in this note is provisional until the single decision row in the open questions is settled.

## 1. Data flow

```
Server combat resolver (hit result, parry result, damage ledger)
   │  detects moment kind + attacker + victim + position
   ▼
MomentServer.emit(kind, ...)  ── picks recipients and roles ──►  RemoteEvent "CombatMoment"
                                                                     │ (reliable; one per recipient)
                                                                     ▼
Client MomentBus: parse + validate → preset[kind].cues[role] → cooldown / merge / budget / group / comfort
                                                                     │
          ┌──────────┬──────────┬─────────┬────────┬───────┬───────┬────────┐
          ▼          ▼          ▼         ▼        ▼       ▼       ▼
        Camera    HitStop    Slowmo     VFX      SFX      UI     Music
```

Why a reliable `RemoteEvent` and not an `UnreliableRemoteEvent`: moments are rare and losing a KO or a guard-break callout is worse than a few bytes. Normal per-hit feedback stays on the hit-confirm path you already have ([[Replicating VFX and Sounds]], [[Client-side VFX Replication Pattern]]); this bus is only for the extra layer.

## 2. Moment kinds and roles

| Kind | Detected where | Roles sent | Default tier |
|---|---|---|---|
| `CounterHit`, `WhiffPunish` | Hit resolver: victim was in startup/active (counter) or recovery (punish) | Attacker, Victim, Onlooker | T1 |
| `ComboMilestone` | Hit resolver: true-combo index hits 5, 10, 15 ([[Combo Scaling Resets and Air Combos]]) | Attacker | T1 |
| `Parry`, `PerfectParry` | Parry resolver ([[Block Parry and Posture]]) | Attacker (the parrier), Victim (the parried), Onlooker | T1 / T2 |
| `GuardBreak` | Posture resolver | Attacker, Victim, Onlooker | T2 |
| `FirstBlood` | Match state (arena only) | Attacker, Victim; others get a feed line instead | T2 |
| `Knock`, `Kill`, `RoundKO` | Damage ledger | Attacker, Victim, Onlooker, Spectator | T3 |
| `MatchKO`, `ClutchKO` | Match state + ledger | Attacker, Victim, Spectator | T4 |
| `ClutchSave`, `Comeback` | Ledger at end of exchange ([[Low HP and Clutch Feedback]]) | Attacker (the clutch player), Spectator | T3 |
| `LowHpEnter`, `LowHpExit` | Client, own health (`emitLocal`) | Self as Victim | level, not a pulse |

## 3. Server sketch (untested)

> [!warning] Untested sketch
> Strict Luau against documented APIs (`RemoteEvent:FireClient`, `Players:GetPlayers`). Not run in Studio. Call it from your server combat resolver after the result is final.

```lua
--!strict
-- ServerScriptService/Combat/MomentServer.luau  (UNTESTED sketch)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ONLOOKER_RADIUS = 60 -- studs; rule of thumb

local remote = Instance.new("RemoteEvent")
remote.Name = "CombatMoment"
remote.Parent = ReplicatedStorage

export type Options = {
	onlookers: boolean, -- send to nearby non-participants
	spectatorsOf: ((Player) -> { Player })?, -- your spectate system: who is following this player
}

local MomentServer = {}

function MomentServer.emit(kind: string, position: Vector3, attacker: Player?, victim: Player?, options: Options)
	local sent: { [Player]: boolean } = {}
	local payloadBase = {
		kind = kind,
		position = position,
		attacker = if attacker then attacker.Character else nil,
		victim = if victim then victim.Character else nil,
	}

	local function send(player: Player, role: string)
		if sent[player] then
			return
		end
		sent[player] = true
		remote:FireClient(player, {
			kind = payloadBase.kind,
			role = role,
			position = payloadBase.position,
			attacker = payloadBase.attacker,
			victim = payloadBase.victim,
		})
	end

	if attacker then
		send(attacker, "Attacker")
	end
	if victim then
		send(victim, "Victim")
	end
	local spectatorsOf = options.spectatorsOf
	if spectatorsOf then
		local function sendSpectators(who: Player?)
			if who then
				for _, spectator in spectatorsOf(who) do
					send(spectator, "Spectator")
				end
			end
		end
		sendSpectators(attacker)
		sendSpectators(victim)
	end
	if options.onlookers then
		for _, player in Players:GetPlayers() do
			if not sent[player] then
				local character = player.Character
				local root = if character then character:FindFirstChild("HumanoidRootPart") else nil
				if root and root:IsA("BasePart") and (root.Position - position).Magnitude <= ONLOOKER_RADIUS then
					send(player, "Onlooker")
				end
			end
		end
	end
end

return MomentServer
```

Notes:
- Character references can arrive as `nil` on a client that has not streamed that model in ([[Combat Architecture Overview]]). The client treats `attacker`/`victim` as optional and falls back to `position`.
- Spectator tables are your own system; a spectator never receives a moment their followed player would not see.
- The server does not send presets or volumes. If a client is modified to ignore the bus, nothing about the fight changes.

## 4. Client bus (untested)

> [!warning] Untested sketch
> Strict Luau against documented APIs (`RemoteEvent.OnClientEvent`, `GuiService.ReducedMotionEnabled`, `task.spawn`, `os.clock`). Not run in Studio. Handlers are injected, so the bus can be unit-tested with fakes ([[Training Dummies for Combat Testing]]).

```lua
--!strict
-- StarterPlayerScripts/Combat/MomentBus.luau  (UNTESTED sketch)
local GuiService = game:GetService("GuiService")

export type Role = "Attacker" | "Victim" | "Onlooker" | "Spectator"
export type Channel = "Camera" | "HitStop" | "Slowmo" | "VFX" | "SFX" | "UI" | "Music"
export type Cue = { channel: Channel, name: string, scale: number }
export type Preset = { tier: number, cooldown: number, cues: { [Role]: { Cue } } }
export type Moment = { kind: string, role: Role, position: Vector3, attacker: Model?, victim: Model? }
export type Comfort = { reducedMotion: boolean, flashes: boolean }
export type Handler = (cue: Cue, moment: Moment, comfort: Comfort) -> ()
export type MotionSetting = "follow" | "on" | "off"

local MERGE_WINDOW = 0.3 -- s: a second moment this close plays only if its tier is higher
local BIG_BUDGET = 3.5 -- s between Camera/Slowmo cues for this player
local GROUP_SIZE = 3 -- fighters nearby at which slow-mo and extra hit-stop switch off

local ROLES: { [string]: Role } = {
	Attacker = "Attacker",
	Victim = "Victim",
	Onlooker = "Onlooker",
	Spectator = "Spectator",
}
local MOTION: { [Channel]: boolean } = { Camera = true, Slowmo = true }
local WORLD: { [Channel]: boolean } = { VFX = true, SFX = true }

local presets: { [string]: Preset } = {}
local handlers: { [Channel]: Handler } = {}
local lastByKind: { [string]: number } = {}
local lastPlayedAt = -math.huge
local lastTier = -1
local lastBigAt = -math.huge
local motionSetting: MotionSetting = "follow"
local flashesSetting = true
local fightersNearby: () -> number = function()
	return 2
end

local MomentBus = {}

function MomentBus.definePresets(list: { [string]: Preset })
	for kind, preset in list do
		presets[kind] = preset
	end
end

function MomentBus.setHandler(channel: Channel, handler: Handler)
	handlers[channel] = handler
end

function MomentBus.setComfort(motion: MotionSetting, flashes: boolean)
	motionSetting = motion
	flashesSetting = flashes
end

function MomentBus.setFightersNearby(fn: () -> number)
	fightersNearby = fn
end

local function comfort(): Comfort
	-- Read every dispatch: ReducedMotionEnabled can change at runtime (docs).
	local reduced = if motionSetting == "follow" then GuiService.ReducedMotionEnabled else motionSetting == "on"
	return { reducedMotion = reduced, flashes = flashesSetting and not reduced }
end

local function dispatch(m: Moment)
	local preset = presets[m.kind]
	if not preset then
		return
	end
	local cues = preset.cues[m.role]
	if not cues then
		return
	end

	local now = os.clock()
	local last = lastByKind[m.kind]
	if last and now - last < preset.cooldown then
		return
	end

	local merged = now - lastPlayedAt < MERGE_WINDOW and preset.tier <= lastTier
	local c = comfort()
	local group = fightersNearby() >= GROUP_SIZE
	local usedBig = false

	for _, cue in cues do
		local channel = cue.channel
		local scale = cue.scale
		if merged and not WORLD[channel] then
			scale = 0 -- a weaker moment inside the window keeps only its spark and sound
		elseif MOTION[channel] then
			if c.reducedMotion or group or now - lastBigAt < BIG_BUDGET then
				scale = 0
			else
				usedBig = true
			end
		elseif channel == "HitStop" then
			if group then
				scale = 0
			end -- reduced motion keeps hit-stop: it is timing, not camera motion
		end

		local handler = handlers[channel]
		if handler and scale > 0 then
			task.spawn(handler, { channel = channel, name = cue.name, scale = scale }, m, c)
		end
	end

	lastByKind[m.kind] = now
	if not merged then
		lastPlayedAt = now
		lastTier = preset.tier
	end
	if usedBig then
		lastBigAt = now
	end
end

local function parse(payload: unknown): Moment?
	if typeof(payload) ~= "table" then
		return nil
	end
	local t = payload :: { [string]: unknown }
	local kind = t.kind
	local role = t.role
	local position = t.position
	if typeof(kind) ~= "string" or presets[kind] == nil then
		return nil
	end
	if typeof(role) ~= "string" then
		return nil
	end
	local r = ROLES[role]
	if r == nil or typeof(position) ~= "Vector3" then
		return nil
	end
	local attacker: Model? = nil
	local a = t.attacker
	if typeof(a) == "Instance" and a:IsA("Model") then
		attacker = a
	end
	local victim: Model? = nil
	local v = t.victim
	if typeof(v) == "Instance" and v:IsA("Model") then
		victim = v
	end
	return { kind = kind, role = r, position = position, attacker = attacker, victim = victim }
end

function MomentBus.start(remote: RemoteEvent): RBXScriptConnection
	return remote.OnClientEvent:Connect(function(payload: unknown)
		local m = parse(payload)
		if m then
			dispatch(m)
		end
	end)
end

-- Client-only moments about the local player's own state (low HP).
function MomentBus.emitLocal(m: Moment)
	dispatch(m)
end

return MomentBus
```

If the type checker complains about refining `unknown` fields, cast through `any` at the `typeof` checks; the runtime checks are what matter.

## 5. Presets as data

```lua
--!strict
-- ReplicatedStorage/Shared/MomentPresets.luau  (UNTESTED sketch; values are rule of thumb)
local presets = {
	CounterHit = {
		tier = 1,
		cooldown = 0,
		cues = {
			Attacker = {
				{ channel = "HitStop", name = "extra", scale = 0.025 }, -- seconds added
				{ channel = "VFX", name = "CounterSpark", scale = 1 },
				{ channel = "SFX", name = "CounterSweetener", scale = 1 },
				{ channel = "UI", name = "COUNTER", scale = 1 },
			},
			Victim = {
				{ channel = "HitStop", name = "extra", scale = 0.025 },
				{ channel = "VFX", name = "CounterSpark", scale = 1 },
				{ channel = "SFX", name = "CounterSweetener", scale = 0.8 },
			},
			Onlooker = {
				{ channel = "VFX", name = "CounterSpark", scale = 0.7 },
				{ channel = "SFX", name = "CounterSweetener", scale = 0.7 },
			},
		},
	},
	PerfectParry = {
		tier = 2,
		cooldown = 0.5,
		cues = {
			Attacker = { -- the parrier
				{ channel = "HitStop", name = "extra", scale = 0.08 },
				{ channel = "Camera", name = "FovPinch", scale = 1 },
				{ channel = "Slowmo", name = "OpponentTracks", scale = 0.2 }, -- seconds on the parried attacker
				{ channel = "VFX", name = "GoldParryBurst", scale = 1 },
				{ channel = "SFX", name = "PerfectParryRing", scale = 1 },
				{ channel = "Music", name = "Duck", scale = 0.3 },
				{ channel = "UI", name = "PERFECT", scale = 1 },
			},
			Victim = {
				{ channel = "HitStop", name = "extra", scale = 0.08 },
				{ channel = "VFX", name = "GoldParryBurst", scale = 1 },
				{ channel = "SFX", name = "PerfectParryRing", scale = 1 },
				{ channel = "UI", name = "PARRIED", scale = 1 },
			},
			Onlooker = {
				{ channel = "VFX", name = "GoldParryBurst", scale = 0.7 },
				{ channel = "SFX", name = "PerfectParryRing", scale = 0.7 },
			},
		},
	},
	-- GuardBreak, Knock, Kill, MatchKO, ClutchKO ... follow the table in Special Moment Feedback Tiers
}
return presets
```

Wiring: `MomentBus.definePresets(require(path.MomentPresets) :: any)`, then `setHandler("HitStop", function(cue, m) ... HitStop.apply(character, baseDuration + cue.scale, shake, grounded) end)` and so on for each channel. The UI handler owns the single callout lane (new replaces old). The Music handler talks to [[Adaptive Combat Music]].

## 6. Design rules the bus enforces

| Rule | Where | Why |
|---|---|---|
| Server picks recipients and roles | `MomentServer.emit` | Far fights never reach you; victims never get the attacker's reward UI |
| Unknown kinds and malformed payloads dropped | `parse` | Defensive even for server data; mismatched builds during updates |
| Per-kind cooldown | `preset.cooldown` | Combo milestones and parries can't strobe |
| Merge window, higher tier wins | `dispatch` | Counter-hit + guard break in one frame plays once |
| Camera/Slowmo budget | `BIG_BUDGET` | No chained slow-mo in brawls |
| Group-fight scaling | `fightersNearby` | Smash shrinks Special Zoom with more than two players |
| Comfort gate | `comfort()` | Reduced motion and flash settings apply to every moment without each handler checking |
| Handlers do not decide loudness | design | One place to tune; handlers stay reusable |

## Common mistakes

- Broadcasting every moment with `FireAllClients` and letting clients filter: costs bandwidth and tells every client where every fight is and who is at low HP.
- Each handler checking reduced motion on its own; one forgets, and the setting "doesn't work".
- Presets hard-coded inside handlers, so retiering a moment means editing five files.
- Firing moments from the client's prediction; a rejected hit still plays its counter-hit callout.
- Sending the attacker's reward cues to the victim.
- No cooldown on cheap moments (combo milestones every hit in a long string).
- Relying on `attacker`/`victim` models being present on the client under streaming.

## Checklist

- [ ] Every moment kind listed with detector, roles and tier.
- [ ] Server sends only to participants, spectators and onlookers in range.
- [ ] Client validates payloads and drops unknown kinds.
- [ ] Presets live in one data module; handlers are channel-only.
- [ ] Cooldown, merge window, budget, group scaling and comfort gate all in the bus.
- [ ] `emitLocal` used for own-state moments (low HP).
- [ ] Tested with fake handlers: merge, budget and reduced-motion paths.
- [ ] Code above run and checked in Studio before use (it is untested).

## Related

[[Special Moment Feedback Tiers]] · [[Low HP and Clutch Feedback]] · [[KO and Finishing Blow Presentation]] · [[Adaptive Combat Music]] · [[Combat Architecture Overview]] · [[Replicating VFX and Sounds]] · [[Client Prediction of Combat Feedback]] · [[Hit-Stop and Impact Frames]] · [[Camera Shake]] · [[Screen Effects]] · [[Combat Controls Accessibility and Device Fairness]] · [[Game Feel MOC]]

## Sources

- Roblox docs: RemoteEvent https://create.roblox.com/docs/reference/engine/classes/RemoteEvent, GuiService (`ReducedMotionEnabled`, changes at runtime) https://create.roblox.com/docs/reference/engine/classes/GuiService, remote events and callbacks https://create.roblox.com/docs/scripting/events/remote
- SmashWiki, Special Zoom (reduced in matches with more than two players): https://www.ssbwiki.com/Finish_Zoom
- LihFolk Vault V2: "Comfort Toggles - Flashes Damage Numbers and Hit-Stop" (one comfort gate, follow/on/off), "Replicating VFX - Server Validates, Clients Render", "Screen Damage Effects - Hit Flash, Low-Health Vignette and Blur" (one owner per effect)
