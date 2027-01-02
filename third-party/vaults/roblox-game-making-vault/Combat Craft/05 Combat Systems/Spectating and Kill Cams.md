---
tags: [combat, spectating, kill-cam, camera, ring-buffer, buffer, replay, ghosting, anti-exploit, death, luau, roblox]
source_confidence: medium (Camera, Players and buffer facts from the creator-docs source read 2026-11-05 and the LihFolk V2 engine cards; kill-cam approaches from DevForum threads 2020 to 2023, community-level; the ring-buffer design, sizes and rules are ours, strict Luau, untested)
updated: 2026-11-05
---
# Spectating and Kill Cams

> [!tldr]
> - **Spectating is a client camera job.** Set `Camera.CameraSubject` to the target's `Humanoid` (or a `BasePart`). It can't be set to nil: that reverts to the previous value. Restore it with the local Humanoid. Pick targets from **server-owned** role attributes, team first ([[Team Fights and Outnumbered Combat]]).
> - **Ghosting can't be fully blocked on Roblox.** A dead player's client still receives everything that replicates, and Discord exists. So **limit what the spectator UI shows** (ranked: teammates only, no free cam, no enemy cooldowns), **delay** ranked spectating if it matters, and remember that streaming and `ReplicationFocus` are a performance tool, not a security boundary.
> - **Kill cams come in three levels of cost:** (1) **frame the killer** for 2 to 3 s (cheap; LihFolk says this often satisfies the need); (2) **replay what the victim saw** from a client-side ring buffer (no bandwidth, and tampering only fools the cheater's own screen); (3) **replay the server's truth** from a server-side ring buffer, sent to the victim on death (about 3 KB per character for 4 s at 20 Hz).
> - **Never show one client's recording to another player.** DevForum replies point out that exploiters can edit client-held movement data. Anything other players see comes from the server.
> - Record **root CFrame + state bits at a fixed 20 Hz** plus an **action log** (which move started when). On playback, interpolate anchored dummy rigs and replay each move's animation from its start time. Roblox movement isn't deterministic, so record states, not inputs.

Labels: **[Docs]** · **[LihFolk]** · **[Forum]** DevForum, community · **[Ours]** untested design.

## 1. Spectating teammates and duels

| Need | Build | Notes |
|---|---|---|
| Follow a player | `camera.CameraType = Enum.CameraType.Custom`; `camera.CameraSubject = targetHumanoid` | **[Docs]** Subject is a Humanoid or BasePart; nil reverts. Default scripts follow it with the player's orbit and zoom |
| Restore | `camera.CameraSubject = localHumanoid` | **[Docs]** |
| Target list | Server sets `ArenaRole` / team attributes; the client filters `Alive` teammates first | Client-set attributes don't replicate, so a cheater can't add themselves to others' lists **[LihFolk]** |
| Cycle | Q/E, gamepad shoulders, on-screen buttons | Touch needs buttons **[LihFolk]** |
| Target dies or respawns | On `CharacterRemoving` or `Died`, move to the next target. In a knock-gate game, keep following the knocked body until grip or rescue ([[Carry Grip and Execute]]) | Otherwise the subject stays on a destroyed Humanoid |
| Smooth switch | `Scriptable` tween from the current CFrame to behind the new target over 0.3 s, then back to `Custom` with the new subject | Hard cuts disorient in 2v2 |
| Streaming | Server sets `player.ReplicationFocus` to the target's root while spectating and back to nil after | **[LihFolk]** The property exists; test with your streaming radius |
| Ultimates | Cinematics play for spectators too, or are skipped consistently | [[Multiplayer Cinematics and Fairness]] |

**Duel spectating (open world, arenas) [Ours]:** spectators stand outside the ring, or become camera-only. Spectator characters go into a collision group that ignores fighters and are filtered out of every hitbox query (an `OverlapParams` exclude list or a `Spectating` attribute check in `applyHit`), so a crowd can't body-block or eat AoE. A ring-out boundary stops third parties from wandering in ([[Combat Tagging and Combat Logging]] for third-party rules).

**Free cam limits [Ours]:** casual and private servers only. Scriptable camera, max speed about 40 studs/s, clamped inside the arena bounds and within about 80 studs of the nearest living fighter, with `workspace:Raycast` from the last valid position to stop clipping into walls. `Players.CameraMaxZoomDistance` caps the orbit distance of the normal follow camera. In ranked, no free cam: follow teammates only.

### Ghosting: what you can and can't stop

| Leak | Stoppable? | Defence |
|---|---|---|
| Spectator UI shows enemy cooldowns, HP or nameplates through walls | Yes | Ranked spectators get the teammate's own HUD only ([[Combat HUD Design]]) |
| Spectator free-cams to scout enemies | Yes | No free cam in ranked; follow teammates only |
| Dead player reads replicated enemy positions with an exploit | No | Everything in Workspace replicates; streaming isn't a security boundary. Accept it, or delay |
| Voice and Discord callouts | No | Optional **delayed spectating**: render the match from the server's ring buffer 5 to 10 s behind (section 4 data, played like a kill cam), so callouts arrive late |
| Kill cam reveals bystanders' positions | Yes | Ranked: include only the killer, the victim and players who damaged the victim (from the damage ledger), never everyone in a radius |

Mordhau's order (party → team → enemies in casual only) is a good default ([[Team Fights and Outnumbered Combat]]).

## 2. Kill cam options

| Option | What it shows | Cost | Trust | Use for |
|---|---|---|---|---|
| **A. Killer framing** | Camera turns to the killer for 2 to 3 s with name, HP and move used | Nothing | Server knows the killer | Default in battleground FFA **[LihFolk]** |
| **B. Victim-view replay** (client ring) | The last 4 s exactly as the victim's client rendered them, interpolation delay included | Client memory only (~3 KB per character); no network | Tampering fools only the cheater | "What happened?" on casual death screens |
| **C. Server-truth replay** (server ring) | The last 4 s as the server saw them | ~3 KB per character on the server, ~10 to 20 KB sent to the victim once per death | Server-owned | Ranked deaths, disputes, delayed spectating, highlight clips |
| D. Killer-POV replay | What the killer saw | Must come from the killer's client | **Untrusted** | Don't. Per the DevForum, client data can be edited |

DevForum threads (2020 to 2023) settle on this: record everyone continuously in a rolling buffer and freeze it at a kill. Client-side recording saves server work but can be tampered with; server-side recording is safer but costs more. boatbomber's VPF Replay Module (records at 10 fps, plays back interpolated at frame rate, in a ViewportFrame) is the most cited, and its author calls it memory- and CPU-heavy **[Forum]**. The thread's asker named Frontlines, Recoil and Turbo Fusion as Roblox games with kill cams **[Forum]**.

**Victim view vs server view:** the victim's client renders other characters slightly in the past (interpolation), so B shows what they could react to, and C shows where things really were. In a parry game, B answers "did I see it coming?" and C answers "was the hit valid?" ([[Server Validation and Lag Compensation]], [[Network Feel and Latency Budgets]]).

## 3. What to record per sample

| Field | Encoding | Bytes |
|---|---|---|
| Time | f64, seconds since recorder start (an f32 loses precision after hours of uptime) | 8 |
| Root position | 3 × f32 | 12 |
| Root rotation | `CFrame:ToEulerAnglesXYZ()` as 3 × i16 (π → 32767); rebuilt with `CFrame.fromEulerAnglesXYZ` | 6 |
| State bits | Knocked, ragdolled, stunned, blocking (from server attributes) | 1 |
| Pad | | 1 |
| **Total** | | **28 B** |

20 Hz × 5 s = 100 samples = **2.8 KB per character**. 25 players use about 70 KB of server memory **[Ours, computed]**.

**Animations:** the server already knows every move start (`tryStartMove`), so log `(t, moveId)` actions and replay each move's clip from its start. That is more reliable than reading tracks on the server; LihFolk and [[Server-side Animation Markers and Clip Timing]] flag server-side track data as unreliable for timing. One DevForum answer instead samples `Animator:GetPlayingAnimationTracks()` with `TimePosition` and `WeightCurrent` per frame; use that client-side for option B if you want locomotion too **[Forum]**. Without locomotion data, derive walk/run on playback from the speed between samples.

## 4. Server ring buffer (strict Luau, untested)

```lua
--!strict
-- ServerScriptService/Replay/MotionRecorder.luau (ModuleScript). UNTESTED SKETCH.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local MotionRecorder = {}

local TICK = 1 / 20
local SECONDS = 5
local SLOTS = SECONDS * 20 -- 100 samples
local REC = 28 -- f64 t | 3x f32 pos | 3x i16 rot | u8 state | u8 pad
local ROT_SCALE = 32767 / math.pi
local T0 = os.clock()

export type Action = { t: number, moveId: number }
type Ring = { buf: buffer, head: number, count: number, actions: { Action } }

local rings: { [Player]: Ring } = {}

function MotionRecorder.now(): number
	return os.clock() - T0
end

local function stateBits(character: Model): number
	local s = 0
	if character:GetAttribute("Knocked") then s += 1 end
	if character:GetAttribute("Ragdolled") then s += 2 end
	if character:GetAttribute("Stunned") then s += 4 end
	if character:GetAttribute("Blocking") then s += 8 end
	return s
end

local function q(angle: number): number
	return math.clamp(math.round(angle * ROT_SCALE), -32767, 32767)
end

local function writeSample(r: Ring, t: number, cf: CFrame, state: number)
	local o = r.head * REC
	local p = cf.Position
	local rx, ry, rz = cf:ToEulerAnglesXYZ()
	buffer.writef64(r.buf, o, t)
	buffer.writef32(r.buf, o + 8, p.X)
	buffer.writef32(r.buf, o + 12, p.Y)
	buffer.writef32(r.buf, o + 16, p.Z)
	buffer.writei16(r.buf, o + 20, q(rx))
	buffer.writei16(r.buf, o + 22, q(ry))
	buffer.writei16(r.buf, o + 24, q(rz))
	buffer.writeu8(r.buf, o + 26, state)
	r.head = (r.head + 1) % SLOTS
	r.count = math.min(r.count + 1, SLOTS)
end

-- Called by the combat pipeline when a move really starts (server-confirmed).
function MotionRecorder.logAction(player: Player, moveId: number)
	local r = rings[player]
	if r == nil then
		return
	end
	local now = MotionRecorder.now()
	table.insert(r.actions, { t = now, moveId = moveId })
	while #r.actions > 0 and r.actions[1].t < now - SECONDS do
		table.remove(r.actions, 1)
	end
end

-- Copy one ring into a new buffer, oldest sample first.
local function ordered(r: Ring): buffer
	local out = buffer.create(r.count * REC)
	local start = (r.head - r.count) % SLOTS
	local first = math.min(r.count, SLOTS - start)
	buffer.copy(out, 0, r.buf, start * REC, first * REC)
	if first < r.count then
		buffer.copy(out, first * REC, r.buf, 0, (r.count - first) * REC)
	end
	return out
end

export type ActionList = { userId: number, actions: { Action } }

-- Pack: u8 n, then per player: f64 userId | u16 count | count * REC bytes.
-- Actions travel as an ARRAY (remotes turn non-string dictionary keys into strings).
function MotionRecorder.snapshot(players: { Player }): (buffer, { ActionList })
	local parts: { { id: number, data: buffer, n: number } } = {}
	local actions: { ActionList } = {}
	local size = 1
	for _, p in players do
		local r = rings[p]
		if r and r.count > 0 and #parts < 255 then
			local data = ordered(r)
			table.insert(parts, { id = p.UserId, data = data, n = r.count })
			table.insert(actions, { userId = p.UserId, actions = table.clone(r.actions) })
			size += 10 + buffer.len(data)
		end
	end
	local out = buffer.create(size)
	buffer.writeu8(out, 0, #parts)
	local o = 1
	for _, part in parts do
		buffer.writef64(out, o, part.id)
		buffer.writeu16(out, o + 8, part.n)
		buffer.copy(out, o + 10, part.data)
		o += 10 + buffer.len(part.data)
	end
	return out, actions
end

Players.PlayerAdded:Connect(function(player)
	local r: Ring = { buf = buffer.create(SLOTS * REC), head = 0, count = 0, actions = {} }
	rings[player] = r
	player.CharacterAdded:Connect(function()
		r.count = 0 -- never interpolate across a respawn
		table.clear(r.actions)
	end)
end)
Players.PlayerRemoving:Connect(function(player)
	rings[player] = nil
end)

local acc = 0
RunService.Heartbeat:Connect(function(dt)
	acc += dt
	if acc < TICK then
		return
	end
	acc = math.min(acc - TICK, TICK) -- drop backlog after a hitch instead of bursting
	local t = MotionRecorder.now()
	for player, r in rings do
		local character = player.Character
		if character then
			local root = character:FindFirstChild("HumanoidRootPart")
			if root and root:IsA("BasePart") then
				writeSample(r, t, root.CFrame, stateBits(character))
			end
		end
	end
end)

return MotionRecorder
```

**On death** (in the one place that decides kills, before the respawn resets the ring):

```lua
-- ServerScriptService/Replay/KillCam.luau (excerpt). UNTESTED SKETCH.
local function sendKillCam(victim: Player, killer: Player?, damagers: { Player })
	local list = { victim }
	if killer and killer ~= victim then
		table.insert(list, killer)
	end
	for _, p in damagers do -- ranked: only people who hit the victim, never a radius sweep
		if #list >= 5 then break end
		if not table.find(list, p) then
			table.insert(list, p)
		end
	end
	local packed, actions = MotionRecorder.snapshot(list)
	KillCamData:FireClient(victim, packed, actions, MotionRecorder.now(), if killer then killer.UserId else 0)
end
```

Five characters × 2.8 KB is about 14 KB on a reliable `RemoteEvent`, once per death. Don't use `UnreliableRemoteEvent`: payloads over 1,000 bytes are dropped **[Docs]**.

## 5. Client playback (sketch, untested)

```lua
--!strict
-- StarterPlayerScripts/KillCamPlayer.client.luau (core only). UNTESTED SKETCH.
local REC, ROT = 28, math.pi / 32767
type Sample = { t: number, cf: CFrame, state: number }

local function unpackTracks(b: buffer): { [number]: { Sample } }
	local tracks: { [number]: { Sample } } = {}
	local o = 1
	for _ = 1, buffer.readu8(b, 0) do
		local userId = buffer.readf64(b, o)
		local count = buffer.readu16(b, o + 8)
		o += 10
		local samples: { Sample } = table.create(count)
		for i = 1, count do
			local pos = Vector3.new(buffer.readf32(b, o + 8), buffer.readf32(b, o + 12), buffer.readf32(b, o + 16))
			local rot = CFrame.fromEulerAnglesXYZ(buffer.readi16(b, o + 20) * ROT, buffer.readi16(b, o + 22) * ROT, buffer.readi16(b, o + 24) * ROT)
			samples[i] = { t = buffer.readf64(b, o), cf = CFrame.new(pos) * rot, state = buffer.readu8(b, o + 26) }
			o += REC
		end
		tracks[userId] = samples
	end
	return tracks
end

local function sampleAt(samples: { Sample }, t: number): CFrame?
	local n = #samples
	if n == 0 or t < samples[1].t then
		return if n > 0 then samples[1].cf else nil
	end
	for i = 2, n do
		local b = samples[i]
		if b.t >= t then
			local a = samples[i - 1]
			local alpha = (t - a.t) / math.max(b.t - a.t, 1e-3)
			return a.cf:Lerp(b.cf, alpha)
		end
	end
	return samples[n].cf
end
```

Then: clone an anchored R6 rig per user from `ReplicatedStorage.KillCam.Rig` (all parts `CanCollide/CanQuery/CanTouch = false`) into a local `workspace.KillCam` folder, and dress it from the live character if it still exists (`Archivable` must be true to clone a character; it is off by default on player characters). On each `RenderStepped`, advance the replay clock (1× for most of the clip, 0.35× for the last 0.6 s), `rig:PivotTo(sampleAt(...))`, and when the clock passes an action's `t`, play that move's animation on the rig's `Animator` and fire its VFX through the normal effect player ([[Building an Effect Library]]). The camera is `Scriptable`, behind the victim and aimed at the killer. Always restore `Custom` + local Humanoid, including when the player presses Skip or respawns early.

A **ViewportFrame + WorldModel** keeps the replay off the live map, but per the docs it renders no shadows or post-processing. Community reports say particles don't render there either (**Unverified**), so play combat replays in a workspace folder.

## Common mistakes
- Setting `CameraSubject = nil` to "clear" the camera (it reverts), or forgetting to restore the local Humanoid.
- Leaving the subject on a destroyed character after a respawn.
- Showing ranked spectators enemy HUD data, or allowing free cam in ranked.
- Treating streaming or `ReplicationFocus` as anti-ghosting.
- Building kill cams from another player's client data.
- Sampling on every `Heartbeat` with no fixed tick (a variable rate makes memory and playback uneven).
- Using f32 timestamps on long-lived servers.
- Interpolating across a respawn (the rig flies across the map).
- Sending kill-cam data unreliably (over 1,000 bytes is dropped).
- Sweeping every bystander into the kill cam in ranked (position leak).
- Spectators who can block or absorb fighters' hits.

## Checklist
- [ ] Spectate targets come from server attributes; team first; ranked = teammates only, no free cam.
- [ ] Subject switching handles death, knock, respawn and leaving; smooth transition.
- [ ] Free cam clamped (speed, bounds, distance, wall raycast); casual/private only.
- [ ] Duel spectators excluded from collisions and hit queries.
- [ ] Kill cam level chosen per mode (framing / victim view / server truth).
- [ ] Server recorder at a fixed 20 Hz, f64 time, ring reset on respawn, action log from `tryStartMove`.
- [ ] Kill-cam payload reliable, about 15 KB or less, ranked participant list from the damage ledger.
- [ ] Playback rigs anchored and non-colliding; camera always restored; Skip works.
- [ ] Tested: death during an ult film, killer leaves before playback, 2 clients at 200 ms.

## Sources
- Roblox creator docs, [Camera](https://create.roblox.com/docs/reference/engine/classes/Camera) (CameraSubject types, nil reverts, restore with the local Humanoid; FieldOfView 1 to 120), [ViewportFrame](https://create.roblox.com/docs/reference/engine/classes/ViewportFrame) (no shadows or post-processing), [buffer library](https://create.roblox.com/docs/reference/engine/libraries/buffer), [UnreliableRemoteEvent](https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent); read from the creator-docs repository on 2026-11-05.
- DevForum: [Replay Kill Cams](https://devforum.roblox.com/t/replay-kill-cams/1828015) (rolling buffer, client vs server trust, killer framing), [How could I make a "replay" killcam system?](https://devforum.roblox.com/t/how-could-i-make-a-replay-killcam-system/1321131), [VPF Replay Module](https://devforum.roblox.com/t/vpf-replay-module/523112) (10 fps record, interpolated playback, heavy), [Parkour replay approach](https://devforum.roblox.com/t/how-to-approach-making-a-parkour-replay-system/2096108) (root CFrame + track TimePosition/WeightCurrent), [Input-to-movement thread](https://devforum.roblox.com/t/how-to-convert-player-input-into-movement/4468303) (movement not deterministic).
- LihFolk Vault V2: Arena Rounds with Teams and Spectating End to End (CameraSubject spectating, ReplicationFocus, info leaks, attribute spoofing); Kill Credit, Assists, Kill Feed and Death Recaps (killcam cost, killer-framing substitute); Camera - Engine Reference Card; Snapshot Interpolation for Custom Replication (ring buffers, render delay); Engine Limits, Quotas and Defaults - Cheat Sheet.

Related: [[Replay Systems on Roblox]] · [[Team Fights and Outnumbered Combat]] · [[Death and Execution Animations]] · [[Combat Camera]] · [[Cinematic Camera for Ultimates]] · [[Anti-Exploit for Combat]] · [[Ranked Integrity - Smurfs Leavers Boosting]] · [[Combat Systems MOC]]
