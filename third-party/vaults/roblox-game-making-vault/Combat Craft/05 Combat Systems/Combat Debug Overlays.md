---
tags: [combat, debug, tooling, hitbox, hurtbox, adornments, frame-data, network, replay, luau]
source_confidence: medium (HandleAdornment, WireframeHandleAdornment, UnreliableRemoteEvent and Stats members read from the Roblox docs on 2026-11-05; "no first-party debug-draw API" is from searching docs and DevForum, so absence is not proof; community gizmo libraries from DevForum posts; all code UNTESTED, not run or type-checked)
updated: 2026-11-05
---
# Combat Debug Overlays

> [!tldr]
> - **Draw on the client, from server data, for authorised viewers only.** The server sends what it actually used (query shape, rewound victim position, outcome) over an `UnreliableRemoteEvent` to developers who switched the overlay on ([[Developer-only Combat Tools and Permissions]]). Server-created debug parts replicate to everyone and can end up in queries.
> - **No first-party "debug draw" or Gizmo API turned up** in the Roblox docs or announcements we could find (2026-11-05). The building blocks are **HandleAdornments**: `BoxHandleAdornment`, `SphereHandleAdornment`, `CylinderHandleAdornment`, `LineHandleAdornment`, and **`WireframeHandleAdornment`** (`AddLine`, `AddLines`, `AddPath`, `AddText`, `Clear`; `Thickness` in screen pixels; colour taken at the moment each line is added). Community gizmo libraries (e.g. the 2024 "Roblox Gizmos" plugin) wrap one `WireframeHandleAdornment`.
> - **Hurtboxes: adorn the real limbs** (`Adornee = limb`, `Size = limb.Size`), so they follow for free. **Hitboxes: one world-space adornment on `Terrain` per query, shown for ~0.15 s**, pooled. `AlwaysOnTop = true` draws through walls; `ZIndex` (−1 to 10) orders overlays.
> - **Colour language:** yellow = client predicted shape, red = server query shape, blue = where the server put the victim (after rewind), green flash = confirmed hit, grey = whiff. A red box that misses the blue ghost while the yellow one touches the victim on screen *is* the desync, in one picture ([[Reproducing Combat Desyncs]]).
> - Four more overlays: **frame-data strip** on the dummy (startup/active/recovery bars plus advantage), **state inspector** (attributes and live deadline countdowns), **network graph** (ping, KB/s from `Stats`, per-remote rates from the router), and **trace replay** (ghost shapes from a recorded `CombatTrace`).

Labels: **[Docs]** Roblox creator docs (read 2026-11-05) · **[DevForum]** · **[LihFolk]** · **[Ours]** · **[Unverified]**.

## 1. What to draw and where it comes from

| Overlay | Source of truth | Drawn with | Who receives it |
|---|---|---|---|
| Own client-predicted hit shape | Local prediction ([[Client Prediction of Combat Feedback]]) | Box/Sphere adornment on `Terrain`, yellow | Local only, no network |
| Server query shape | Server hit query at hit time | Same, red | Authorised viewers (attacker, victim or spectating dev) |
| Victim position the server used | Rewind buffer ([[Server Validation and Lag Compensation]]) | Blue box at the rewound root CFrame | Same |
| Hurtboxes | Real limbs or extended hurtbox parts ([[Hitboxes vs Hurtboxes and Reach]]) | `BoxHandleAdornment` per limb, adornee = limb | Local only |
| Reach ring | Move data reach | `CylinderHandleAdornment` flat ring at the feet | Local only |
| Frame-data strip | Server hit row ([[Training Dummies for Combat Testing]]) | `BillboardGui` above the dummy | Tester who hit the dummy |
| State inspector | Replicated attributes (`CombatState`, `StunUntil`, …) | `BillboardGui` per fighter | Local, gated by role |
| Bot/boss intent | Brain debug record | Label + lines (LihFolk visual AI debugging pattern) | Authorised viewers |
| Network graph | `Stats`, `Player:GetNetworkPing`, router counters | `ScreenGui` bars | Local + 1 Hz server summary |

Rule: if the data is **already replicated** (attributes, own prediction), drawing it costs no network and reveals nothing new. If it is **server-only** (query shapes of other players, rewound positions, AI intent), it is information and must be gated.

## 2. Adornment facts [Docs]

| Class / member | Fact |
|---|---|
| `HandleAdornment.AlwaysOnTop` | Renders on top of all 3D objects |
| `HandleAdornment.ZIndex` | −1 to 10, only applies with `AlwaysOnTop`; −1 makes it sort by 3D position again |
| `HandleAdornment.CFrame` | Relative to the adornee (applied after `SizeRelativeOffset`) |
| `HandleAdornment.AdornCullingMode` | Controls distance-based culling (enum values not listed on the page) |
| `PVAdornment.Adornee` | The part/PVInstance it is attached to; `Terrain` sits at the origin, so CFrame acts as world space (LihFolk pattern) |
| `GuiBase3d.Color3 / Transparency / Visible` | Inherited by all handle adornments |
| `BoxHandleAdornment.Size`, `SphereHandleAdornment.Radius`, `LineHandleAdornment.Length/Thickness` | Shape sizes |
| `WireframeHandleAdornment` | Starts empty; `AddLine(from, to)`, `AddLines(points)` (pairs), `AddPath(points, loop)`, `AddText(point, text, size = 12)`, `Clear()`. Points are relative to the adornee. `Thickness` is in pixels and does not scale with distance. `Color3`, `Thickness` and `Transparency` apply only to lines added afterwards |
| Mouse events on handle adornments | Only fire when parented under a `PlayerGui` or `CoreGui` |
| `UnreliableRemoteEvent` | Payloads over **1000 bytes are dropped**; no ordering or delivery guarantee |

Known issues [DevForum]: one bug report says an enormous line count in one `WireframeHandleAdornment` (about 261,000 lines in the test) stops CoreGui rendering; an old report says box adornments can clip at odd camera angles. Keep line counts small and `Clear()` every redraw.

**Wireframe vs solid boxes:** solid transparent boxes read better for "did the box cover the body"; one `WireframeHandleAdornment` redrawn each frame is the cheapest way to draw many outlines (all hurtboxes in a 10-player fight is about 120 lines). Use both: wireframe for hurtboxes when many fighters are near, solid for the few transient hitboxes.

## 3. Hitbox drawer (strict Luau, UNTESTED)

Client module. Pools adornments, expires them, and listens to a server debug stream. The stream only reaches players the server has authorised; the client-side `enabled` flag is cosmetic.

```lua
--!strict
-- StarterPlayerScripts/Debug/HitboxDraw.luau  (UNTESTED sketch)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local DebugDraw = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("DebugDraw") :: UnreliableRemoteEvent

export type Kind = "Predicted" | "Server" | "Rewound" | "Hit" | "Whiff"

local COLORS: { [Kind]: Color3 } = {
	Predicted = Color3.fromRGB(255, 210, 60),
	Server = Color3.fromRGB(235, 60, 60),
	Rewound = Color3.fromRGB(70, 140, 255),
	Hit = Color3.fromRGB(60, 220, 110),
	Whiff = Color3.fromRGB(150, 150, 150),
}
local KIND_BY_CODE: { [number]: Kind } = { "Predicted", "Server", "Rewound", "Hit", "Whiff" }

local DEFAULT_LIFE = 0.15
local MAX_LIVE = 64 -- hard cap so a spammed stream can't flood the client

type Live = { adorn: HandleAdornment, expires: number }

local folder = Instance.new("Folder")
folder.Name = "CombatDebugDraw"
folder.Parent = Workspace -- created on the client, so it exists only here

local boxPool: { BoxHandleAdornment } = {}
local spherePool: { SphereHandleAdornment } = {}
local live: { Live } = {}
local enabled = false

local HitboxDraw = {}

local function style(a: HandleAdornment, kind: Kind)
	a.Adornee = Workspace.Terrain
	a.AlwaysOnTop = true
	a.ZIndex = if kind == "Server" then 6 elseif kind == "Rewound" then 5 else 4
	a.Color3 = COLORS[kind]
	a.Transparency = if kind == "Hit" then 0.3 else 0.65
	a.Visible = true
	a.Parent = folder
end

local function takeBox(): BoxHandleAdornment
	return table.remove(boxPool) or Instance.new("BoxHandleAdornment")
end

local function takeSphere(): SphereHandleAdornment
	return table.remove(spherePool) or Instance.new("SphereHandleAdornment")
end

local function release(a: HandleAdornment)
	a.Visible = false
	if a:IsA("BoxHandleAdornment") then
		table.insert(boxPool, a :: any)
	elseif a:IsA("SphereHandleAdornment") then
		table.insert(spherePool, a :: any)
	end
end

local function track(a: HandleAdornment, life: number)
	if #live >= MAX_LIVE then
		release(live[1].adorn)
		table.remove(live, 1)
	end
	table.insert(live, { adorn = a, expires = os.clock() + life })
end

function HitboxDraw.setEnabled(on: boolean)
	enabled = on
	if not on then
		for _, l in live do release(l.adorn) end
		table.clear(live)
	end
end

function HitboxDraw.box(cf: CFrame, size: Vector3, kind: Kind, life: number?)
	if not enabled then return end
	local a = takeBox()
	a.CFrame = cf
	a.Size = size
	style(a, kind)
	track(a, life or DEFAULT_LIFE)
end

function HitboxDraw.sphere(pos: Vector3, radius: number, kind: Kind, life: number?)
	if not enabled then return end
	local a = takeSphere()
	a.CFrame = CFrame.new(pos)
	a.Radius = radius
	style(a, kind)
	track(a, life or DEFAULT_LIFE)
end

-- Expire on the render clock; os.clock is local-only and fine for a cosmetic timer.
RunService.RenderStepped:Connect(function()
	if #live == 0 then return end
	local t = os.clock()
	for i = #live, 1, -1 do
		if live[i].expires <= t then
			release(live[i].adorn)
			table.remove(live, i)
		end
	end
end)

-- Server stream: { {code, cf, size|radius, isSphere}, ... } batched per frame, ≤ 8 shapes per message.
DebugDraw.OnClientEvent:Connect(function(batch: any)
	if not enabled or type(batch) ~= "table" then return end
	for i, item in batch do
		if i > 8 then break end
		if type(item) ~= "table" then continue end
		local kind = KIND_BY_CODE[item[1]]
		local cf, s, isSphere = item[2], item[3], item[4]
		if not kind or typeof(cf) ~= "CFrame" then continue end
		if isSphere == true and type(s) == "number" then
			HitboxDraw.sphere(cf.Position, math.clamp(s, 0.1, 50), kind)
		elseif typeof(s) == "Vector3" then
			HitboxDraw.box(cf, s, kind)
		end
	end
end)

-- Enabled only when the server has granted a role; the server still filters what it sends.
local function syncFromRole()
	local role = Players.LocalPlayer:GetAttribute("DevRole") :: number? or 0
	local wants = Players.LocalPlayer:GetAttribute("DevOverlayHitboxes") == true
	HitboxDraw.setEnabled(role >= 1 and wants)
end
Players.LocalPlayer:GetAttributeChangedSignal("DevRole"):Connect(syncFromRole)
Players.LocalPlayer:GetAttributeChangedSignal("DevOverlayHitboxes"):Connect(syncFromRole)
syncFromRole()

return HitboxDraw
```

Server side, after each hit query, push one batch item per shape to the viewers the permission module returns (`DevAccess.viewersFor("hitboxes", attacker, victim)` in [[Developer-only Combat Tools and Permissions]]): `{2, queryCFrame, querySize}` for the server shape and `{3, rewoundRootCFrame, Vector3.new(2, 5, 1)}` for the victim. A CFrame plus a Vector3 is a few dozen bytes, so eight shapes stay far below the 1000-byte cap. Batch per `Heartbeat`, not per shape.

**Hurtboxes** need no stream: a local toggle creates one `BoxHandleAdornment` per limb with `Adornee = limb`, `Size = limb.Size`, `AlwaysOnTop = true`, and leaves it there. It follows the limb with no per-frame code. Destroy them on `CharacterRemoving`.

## 4. Frame-data strip on the dummy

The dummy already sends one server row per hit ([[Training Dummies for Combat Testing]]). Add a timeline:

```
 M1_3  ▐████████▌▐██▌▐████████████████▌   startup 0.32  active 0.06  recovery 0.40
        startup   act   recovery          on hit +0.08 (≈ +5f)   on block −0.04 (≈ −2f)   TRUE
```

- Bars are `Frame` objects sized by seconds (1 px per 5 ms reads well). Colours follow fighting-game convention: startup green, active red, recovery blue ([[Combat Balancing Numbers]]).
- Show **measured** startup (server receive → hit) next to the data value; a mismatch is a timing bug ([[Hit Timing - Markers vs Timers]]).
- Advantage in seconds and in 60 fps frames, with the TRUE / GAP label from the gap checker.
- The tester sees only their own rows; the server sends rows to the attacker only.

## 5. Combat state inspector

A `BillboardGui` (`AlwaysOnTop = true`) above each fighter, built only for players with a role, reading **attributes that already replicate**:

| Line | Attributes | Shown as |
|---|---|---|
| State | `CombatState`, `CombatStateUntil` | `Recovery 0.21s` (countdown from `GetServerTimeNow()`) |
| Stun | `StunUntil`, `StunSpeed` | `Stun 0.34s @4` in red while active |
| Defence | `ParryUntil`, `IFrameUntil`, `ArmorKind`, `ArmorUntil` | Icons with countdowns ([[Invincibility Types]], [[Armor Types and Hyperarmor]]) |
| Resources | `Posture`, stamina, cooldown deadlines | Bars plus the nearest cooldown |
| Combo | Hit count, scaling, `JugglePoints`, `GravityScale` | One line ([[Combo Scaling Resets and Air Combos]]) |
| Token | Action token / seq | Number; a stuck token is a stuck-state bug ([[Combat Bug Taxonomy and Triage]]) |

Countdowns are computed every `RenderStepped` from deadlines; no remote traffic. A deadline that sits at 0 while the state hasn't changed is the most common stuck-state signature.

## 6. Network graph

| Series | API | Side |
|---|---|---|
| Ping | `Player:GetNetworkPing()` (round trip, seconds) | Client for self; server for every player |
| KB/s in and out | `Stats.DataReceiveKbps`, `Stats.DataSendKbps` (and the `Physics*` pair) | Both; server values are totals for all clients **[Docs]** |
| Frame time | `Stats.FrameTime` (1 / FrameTime = FPS) | Client |
| Server step | `Stats.HeartbeatTime` (seconds; `HeartbeatTimeMs` is deprecated) | Server |
| Remote rates | Counters in our router: calls per remote per second, rejects per reason ([[Remote Hardening for Combat]]) | Server, summarised at 1 Hz |
| Combat events/s | Hits, parries, VFX hints sent | Server counters |

Draw 60 bars per series (one per second) in a corner `ScreenGui`, reusing the same `Frame`s. The server summary is one small table per second sent only to developers. The built-in Developer Console (F9) already shows network and memory; this graph exists to put **our** counters (per-remote rates, hits per second) on the same time axis as ping, which is what you need when "it lagged when four people ulted" ([[Combat Performance Budget at 20+ Players]], [[Profiling Combat with the MicroProfiler]]).

## 7. Recording and replaying combat traces

- **Record:** the `CombatTrace` ring already logs `in / rx / hit / rej / st / fx / kb` rows with server time ([[Reproducing Combat Desyncs]]). Add the query shape and the rewound victim CFrame to `hit` and `rej` rows when the overlay is on.
- **Dump:** a developer command saves the last 10 s of both fighters' rows (slots, not UserIds) to the bug-report pipeline ([[In-game Bug Reports with Combat Logs]]).
- **Replay in Studio:** a plugin or Studio-only script reads the dump and, on a scrub slider, redraws the shapes with the same `HitboxDraw` calls at their recorded times, next to two anchored ghost rigs posed from the replay stream ([[Replay Systems on Roblox]]). Stepping frame by frame through a desync is then a Studio activity, not a guess.
- **Re-run:** feed the dump's input rows into a dummy in `Record / Replay` mode to see whether the current build still produces the same outcome.

## Common mistakes
- Debug parts created on the server: everyone sees them, they replicate, and with `CanQuery` left on they change hit results.
- Drawing the client's guess and calling it the hitbox. Show the server shape too, or the overlay hides the very bug you're chasing.
- Creating and destroying adornments every hit (GC churn, flicker); pool and hide instead.
- Overlay toggles that are checked only on the client, while the server streams query shapes of every fight to everyone.
- Debug payloads that grow past 1000 bytes on an `UnreliableRemoteEvent` and silently vanish.
- One `WireframeHandleAdornment` that is never cleared, so lines pile up frame after frame.
- Inspector countdowns computed from `os.clock()` instead of `GetServerTimeNow()`, so they disagree with the server by the clock offset.
- Forgetting a visible "DEV OVERLAY ON" marker, so overlay footage ends up in a trailer or a ranked match.

## Checklist
- [ ] Client-side pooled drawer; red server / yellow predicted / blue rewound / green hit legend in the panel.
- [ ] Server pushes shapes only to authorised viewers, batched, ≤ 1000 bytes.
- [ ] Hurtboxes adorned to the real limbs, local toggle.
- [ ] Frame-data strip on dummies with measured startup and advantage.
- [ ] State inspector from replicated attributes with server-time countdowns.
- [ ] Network graph with our per-remote counters next to ping and KB/s.
- [ ] Trace dump and Studio scrub replay of shapes.
- [ ] "DEV OVERLAY ON" watermark whenever any overlay is active.

## Sources
- Builds on [[Hitbox Design]] (debug drawing section), [[Training Dummies for Combat Testing]], [[Reproducing Combat Desyncs]], [[Profiling Combat with the MicroProfiler]], [[Replay Systems on Roblox]]
- [Roblox docs: HandleAdornment](https://create.roblox.com/docs/reference/engine/classes/HandleAdornment) · [BoxHandleAdornment](https://create.roblox.com/docs/reference/engine/classes/BoxHandleAdornment) · [SphereHandleAdornment](https://create.roblox.com/docs/reference/engine/classes/SphereHandleAdornment) · [WireframeHandleAdornment](https://create.roblox.com/docs/reference/engine/classes/WireframeHandleAdornment) · [UnreliableRemoteEvent](https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent) · [Stats](https://create.roblox.com/docs/reference/engine/classes/Stats) · [Player:GetNetworkPing](https://create.roblox.com/docs/reference/engine/classes/Player#GetNetworkPing)
- [DevForum: Roblox Gizmos for Debug Drawing now available (community plugin, Dec 2024)](https://devforum.roblox.com/t/roblox-gizmos-for-debug-drawing-now-available/3294608) (one `WireframeHandleAdornment` behind the scenes; no line thickness at the time; a report that server-created gizmos didn't show on clients)
- [DevForum: Too many WireframeHandleAdornment lines will cause CoreGui to stop rendering](https://devforum.roblox.com/t/too-many-wireframehandleadornment-lines-will-cause-coregui-to-stop-rendering/3310927)
- [DevForum: Gizmo - Visual Debug Library](https://devforum.roblox.com/t/gizmo-visual-debug-library/1067999) · [Ceive ImGizmo](https://devforum.roblox.com/t/ceive-imgizmo-a-debug-gizmo-library/2470790) (community libraries)
- [DevForum: How do I make hitbox visualizers?](https://devforum.roblox.com/t/how-do-i-make-hitbox-visualizers/3603151) · [BoxHandleAdornments clip at odd camera angles](https://devforum.roblox.com/t/boxhandleadornments-possibly-other-handleadornments-clip-while-still-on-screen-at-odd-camera-angles/17787)
- LihFolk Vault V2: Visual AI Debugging - State Labels, Path Lines and Perception Gizmos (Terrain adornee, pooling, unreliable 4-5 Hz debug stream, colour legend); Gated Tester Commands and Debug Panels

Related: [[PvP Practice Bots]] · [[Combat HUD Design]] · [[Combat QA Test Matrix]] · [[Combat Systems MOC]]
