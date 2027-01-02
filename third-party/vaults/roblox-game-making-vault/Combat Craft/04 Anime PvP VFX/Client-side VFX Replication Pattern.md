---
tags: [vfx, networking, replication, remotes, unreliable, luau, security, roblox]
source_confidence: medium-high (pattern from the Roblox docs and the vault's production pattern; code written for this note, not run)
updated: 2026-11-05
---
# Client-side VFX Replication Pattern

> [!tldr]
> - **The server never builds VFX.** It validates the action (the combat system decides hits), then broadcasts a tiny event: `(presetId, casterUserId, cframe, seed, serverTime)`. Each client builds the effect from its own pooled templates.
> - **The caster plays immediately** on input or the animation marker (prediction). The server **skips the caster** when broadcasting cosmetic swing VFX, so they don't play twice.
> - **Hit-confirm VFX** come from the server's hit decision, go to everyone (including the attacker, unless the attacker already predicted the spark), and use a reliable `RemoteEvent` if missing one would confuse play. Pure cosmetics go over an `UnreliableRemoteEvent`.
> - **Clients cull on arrival:** too far away, off screen, too old (server time delta above about 0.3 s), or over budget means skip or reduce.
> - The client never tells the server "play this effect for everyone". It requests *actions*, and the server decides what VFX result follows. The VFX channel itself is server → client only.

Canonical name: `VfxCosmetic` is `CombatFx` and `VfxImportant` is `CombatEvents` (both batched per client per frame); see [[Combat Network Protocol]].

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Why

- The server does no rendering. Building parts or emitters on the server replicates whole instance trees to every client, which is "very network intensive", and the docs advise creating purely visual effects on the client **[Docs]**.
- Server-built VFX also arrive late for the caster, by one round trip, and that feels laggy (vault, DevForum beginner guide).
- Sending ids and numbers rather than option tables keeps payloads small during 12-player brawls **[Measured, vault]**.

## 2. Flow

```
Client A (caster)                 Server                         Clients B..N
input -> play anim  ----req--->  validate (cooldown, state,
marker "Hit" -> local swing VFX   range, stun) -> hitbox
                                  hit? -> damage, then
                                  VfxEvent(presetId, ...) -------> cull -> pool -> play
              <------ hit confirm VFX (if not predicted) ------
```

## 3. Shared registry

```lua
--!strict
-- ReplicatedStorage/Shared/VfxRegistry (append-only: never reorder or reuse ids)
local VfxRegistry = {}

VfxRegistry.names = {
	[1] = "Fist_M1_Hit",
	[2] = "Fist_Heavy_Hit",
	[3] = "Fist_Block",
	[4] = "Fist_Parry",
	[5] = "Wind_Slash",
	[6] = "Wind_Dash_Start",
} :: { [number]: string }

VfxRegistry.maxDistance = {
	[1] = 120, [2] = 200, [3] = 120, [4] = 160, [5] = 200, [6] = 150,
} :: { [number]: number }

return VfxRegistry
```

## 4. Server broadcast (called by your combat code, not by a remote)

```lua
--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local VfxRegistry = require(ReplicatedStorage.Shared.VfxRegistry)

local remotes = ReplicatedStorage:WaitForChild("Remotes")
local vfxUnreliable = remotes:WaitForChild("VfxCosmetic") :: UnreliableRemoteEvent
local vfxReliable = remotes:WaitForChild("VfxImportant") :: RemoteEvent

local VfxBroadcast = {}

-- presetId must exist in the registry; skipPlayer is the caster for predicted effects.
function VfxBroadcast.send(presetId: number, caster: Player?, cf: CFrame, important: boolean, skipPlayer: Player?)
	if VfxRegistry.names[presetId] == nil then
		warn(`VfxBroadcast: unknown preset {presetId}`)
		return
	end
	local origin = cf.Position
	local maxDist = VfxRegistry.maxDistance[presetId] or 150
	local casterId = if caster then caster.UserId else 0
	local seed = math.random(0, 65535)
	local t = Workspace:GetServerTimeNow()

	for _, player in Players:GetPlayers() do
		if player == skipPlayer then
			continue
		end
		-- Coarse server-side interest filter; clients still cull precisely.
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart")
		if root and root:IsA("BasePart") and (root.Position - origin).Magnitude > maxDist * 1.25 then
			continue
		end
		if important then
			vfxReliable:FireClient(player, presetId, casterId, cf, seed, t)
		else
			vfxUnreliable:FireClient(player, presetId, casterId, cf, seed, t)
		end
	end
end

return VfxBroadcast
```

- Unreliable events can drop or arrive out of order and drop any payload over **1,000 bytes** (after Roblox's encoding and compression, so the exact size is hard to predict), so keep them to a few numbers and a CFrame. Client-to-server throttle is about 500/s per client, shared by all unreliable remotes **[Docs, checked 2026-11-05]**.
- The server-side distance filter saves bandwidth for far players. A player whose character is missing (dead, loading) still receives the event.
- If the client *requests* an action through a remote, validate it there (types, finite numbers, cooldowns, state, range) before any of this runs (vault: Replicating VFX - Server Validates, Clients Render).

## 5. Client receiver

```lua
--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local VfxRegistry = require(ReplicatedStorage.Shared.VfxRegistry)
local EffectPlayer = require(script.Parent.EffectPlayer)

local remotes = ReplicatedStorage:WaitForChild("Remotes")
local vfxUnreliable = remotes:WaitForChild("VfxCosmetic") :: UnreliableRemoteEvent
local vfxReliable = remotes:WaitForChild("VfxImportant") :: RemoteEvent

local MAX_AGE = 0.35 -- seconds; older cosmetic events are pointless
local localPlayer = Players.LocalPlayer

local function onVfx(presetId: unknown, casterId: unknown, cf: unknown, seed: unknown, sentAt: unknown)
	-- Type-check even server data: it keeps bugs from becoming errors.
	if type(presetId) ~= "number" or typeof(cf) ~= "CFrame" or type(sentAt) ~= "number" then
		return
	end
	local name = VfxRegistry.names[presetId]
	if not name then
		return
	end
	if Workspace:GetServerTimeNow() - sentAt > MAX_AGE then
		return
	end
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end
	local pos = cf.Position
	local dist = (camera.CFrame.Position - pos).Magnitude
	local maxDist = VfxRegistry.maxDistance[presetId] or 150
	if dist > maxDist then
		return
	end
	local _, onScreen = camera:WorldToViewportPoint(pos)
	local isMine = casterId == localPlayer.UserId
	-- Off-screen effects from others are skipped; near-distance ones still play (they may enter view).
	if not onScreen and not isMine and dist > 30 then
		return
	end
	-- Onlookers get reduced detail with distance.
	local detail = if isMine then 1 else math.clamp(1 - dist / maxDist, 0.35, 0.8)
	if type(seed) == "number" then
		math.randomseed(seed) -- optional: identical random layouts on every client
	end
	EffectPlayer.play(name, cf, detail)
end

vfxUnreliable.OnClientEvent:Connect(onVfx)
vfxReliable.OnClientEvent:Connect(onVfx)
```

> [!note] Seeding
> `math.randomseed` reseeds the global generator for all client code. If that matters, pass a `Random.new(seed)` into the effect's spawner instead (crater rock layouts, debris directions).

## 6. Caster-side prediction

- On the `Hit` marker, the caster plays the **swing** effect locally. The server broadcasts it to others with `skipPlayer = caster`.
- **Hit sparks:** either wait for the server's confirmation (adds ping and is honest), or predict them on the client hit check and let the server skip the attacker. A wrong prediction then shows a spark on a miss. TSB-style games generally favour responsiveness for M1s **[Unverified]**.
- The victim always gets the server's version, because it is their damage feedback.

## Common mistakes

- `FireAllClients` with whole effect models or option tables.
- Server-side `Instance.new` of particles or parts for every hit.
- A client remote "PlayVFX(name, position)" that the server rebroadcasts unchecked, which exploiters use to spam effects on everyone.
- No age check, so effects from a lag spike all play at once.
- The caster sees their effect twice (local plus echo).
- Unreliable events used for things that must arrive (parry confirm, ultimate start).

## Checklist

- [ ] Server only validates and sends ids, CFrames, seeds and times.
- [ ] Append-only registry shared by server and client.
- [ ] Caster plays locally; server skips the caster for predicted presets.
- [ ] Cosmetic over unreliable, important over reliable.
- [ ] Client culls by age, distance and screen, and reduces detail for onlookers.
- [ ] No client → all VFX passthrough remote.

## Sources

- Roblox docs, Remote events and callbacks: https://create.roblox.com/docs/scripting/events/remote
- Roblox docs, UnreliableRemoteEvent: https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent
- Roblox docs, Improve performance (client-side visuals, instance replication cost): https://create.roblox.com/docs/performance-optimization/improve
- DevForum, Full beginner's guide on scripting anime/fighting VFX: https://devforum.roblox.com/t/full-beginners-guide-on-scripting-animefighting-vfxvisual-effects-part-1/1610853
- Develuper, How to ACTUALLY Use VFX in Roblox (local muzzle, server impact): https://www.youtube.com/watch?v=TkNZETIu0CM
- LihFolk Vault V2: Replicating VFX - Server Validates, Clients Render; ParticleEmitter - Engine Reference Card
- creator-docs UnreliableRemoteEvent.yaml (1000-byte payload limit, ~500 req/s per client shared per remote type), checked 2026-11-05: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/UnreliableRemoteEvent.yaml
- Fact-check 2026-11-05: [[API Facts Checked]]

Related: [[Anime PvP VFX MOC]] · [[Building an Effect Library]] · [[VFX Performance Budgets]] · [[Hit-Stop and Impact Frames]]
