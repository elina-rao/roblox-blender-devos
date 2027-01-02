---
tags: [combat, dash, dodge, iframes, movement, network-ownership]
source_confidence: medium
updated: 2026-11-04
---
# Dodge Dash and I-frames

> [!tldr]
> - The **owning client moves the character** (it has network ownership of its own character). It applies the dash velocity at once. The server **grants i-frames and the cooldown** and sanity-checks the distance.
> - I-frames are a **server-time deadline** (`IFrameUntil`) that `applyHit` checks first. A typical roll gives 0.25–0.35 s (Deepwoken base dodge 0.3 s, per the community wiki), starting 0–0.05 s after the press.
> - The dash costs stamina or a charge and has a cooldown (1.5–3 s, or 2 charges). The **dash cancel** (Deepwoken roll cancel, M2 during a roll) trades the i-frames for mobility.
> - Against server-owned attacks (NPCs, bosses), widen the i-frames on the server (the reference project used 0.40 s), because the server sees the player's dash late.
> - Side dashes and back dashes can differ. A front dash usually has **no** i-frames in battleground games; it is a gap closer.

Canonical name: the `Dash` remote is `Intent` verb Defend, kind Dodge; see [[Combat Network Protocol]].

## Who does what

| Step | Client (owner) | Server |
|---|---|---|
| Press | Check the local cooldown and state, play the dash anim, apply velocity | — |
| Remote `Dash(dirEnum)` | — | Rate limit, state check, stamina/charges, set `IFrameUntil`, set state `Dashing` |
| During | `LinearVelocity` (or a one-shot `AssemblyLinearVelocity`) for 0.2–0.3 s | Movement sanity: displacement ≤ dashDistance × 1.3 |
| End | Remove the mover, restore autorotate | State returns to Idle (lazy expiry) |

Send a **direction enum** (Forward/Back/Left/Right, relative to the camera or root), not a raw vector. That is easier to validate.

## Client dash (untested)

```lua
--!strict
-- StarterPlayerScripts/Combat/Dash.client.luau  (UNTESTED sketch)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Debris = game:GetService("Debris")

local DashRemote = ReplicatedStorage.Remotes.Dash :: RemoteEvent
local DASH_SPEED = 70
local DASH_TIME = 0.22

local function dash(dir: "F" | "B" | "L" | "R")
	local char = Players.LocalPlayer.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then return end
	local cf = root.CFrame
	local v = if dir == "F" then cf.LookVector elseif dir == "B" then -cf.LookVector
		elseif dir == "L" then -cf.RightVector else cf.RightVector
	v = (v * Vector3.new(1, 0, 1)).Unit

	DashRemote:FireServer(dir) -- the server grants i-frames and the cooldown
	local att = root:FindFirstChild("RootAttachment") :: Attachment
	local lv = Instance.new("LinearVelocity")
	lv.Attachment0 = att
	lv.RelativeTo = Enum.ActuatorRelativeTo.World
	lv.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane -- leaves Y to gravity
	lv.PrimaryTangentAxis = Vector3.xAxis
	lv.SecondaryTangentAxis = Vector3.zAxis
	lv.PlaneVelocity = Vector2.new(v.X, v.Z) * DASH_SPEED
	lv.MaxForce = 1e5
	lv.Parent = root
	Debris:AddItem(lv, DASH_TIME)
end

return dash
```

R6 rigs have a `RootAttachment` in the HumanoidRootPart. Create your own attachment if a custom rig lacks one. `VelocityConstraintMode.Plane` keeps gravity working, so dashes off ledges fall naturally.

## Server side (untested)

```lua
--!strict
local Workspace = game:GetService("Workspace")

local DASH_CD = 1.8
local IFRAME_START = 0.0
local IFRAME_LEN = 0.30
local VALID_DIRS = { F = true, B = true, L = true, R = true }

local lastDash: { [Player]: number } = {}

local function onDash(player: Player, dir: unknown)
	if typeof(dir) ~= "string" or not VALID_DIRS[dir] then return end
	local char = player.Character
	if not char then return end
	local now = Workspace:GetServerTimeNow()
	if now - (lastDash[player] or -math.huge) < DASH_CD then return end
	-- also: CombatState:canDo("Dash"), stamina check
	lastDash[player] = now
	local iframes = if dir == "F" then 0 else IFRAME_LEN -- forward dash = no i-frames (design choice)
	char:SetAttribute("IFrameUntil", now + IFRAME_START + iframes)
	char:SetAttribute("DashUntil", now + 0.25)
end
```

## Dash cancel / roll cancel
- Deepwoken: M2 during a roll cancels it and grants a follow-up roll (community wiki). Pros use it to reposition behind the target.
- Implementation: during `Dashing`, a `Cancel` intent ends the i-frames at once (`IFrameUntil = now`), stops the mover, and opens a short window to dash again or attack. It costs stamina.
- Make the cancel **remove** i-frames, or dash-cancel spam becomes permanent invulnerability.

## Evasives / burst (battlegrounds)
Many battlegrounds games give a stunned player an "evasive" or "burst" escape: i-frames plus a pushback, on a long cooldown (20–30 s) or gated by a meter. ArTheDev's tutorial includes one as a state with i-frames. It is the cleanest answer to infinite-combo complaints ([[Combo Scaling Resets and Air Combos]]).

## Movement validation
- Track root displacement per 0.25 s on the server. Flag anything beyond `max(walk, sprint, dash) × 1.3`, and exclude knockback the server itself issued.
- Don't rubber-band on the first violation. Log, score, then act ([[Anti-Exploit for Combat]]).

## Common mistakes
- Setting dash velocity from the **server** on a player character. The client owns it, so the result is jitter or nothing.
- Client-set `IFrameUntil`. The server must set its own copy.
- I-frames starting on press with no startup, so a reactionary dash beats everything. A 0.03–0.05 s delay or a small stamina tax keeps reads honest.
- Deprecated `BodyVelocity` in new code. Use `LinearVelocity` or `ApplyImpulse`.
- Dash direction sent as an unvalidated Vector3 (NaN, huge magnitude).
- I-frames that also block self-damage or environmental kill planes.

## Checklist
- [ ] The client applies movement; the server owns i-frames, cooldown and stamina.
- [ ] Direction sent as an enum.
- [ ] `IFrameUntil` checked first in `applyHit`.
- [ ] Wider i-frames versus server-owned attacks.
- [ ] Dash cancel removes i-frames and costs stamina.
- [ ] Displacement monitor excludes server-issued knockback.

## Sources
- [Roblox docs: LinearVelocity](https://create.roblox.com/docs/reference/engine/classes/LinearVelocity)
- [Roblox docs: Network ownership](https://create.roblox.com/docs/physics/network-ownership)
- [Deepwoken Wiki: Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (0.3 s base dodge i-frames, roll cancel; community)
- [Deepwoken Wiki: Talents](https://deepwoken.fandom.com/wiki/Talents) (Safety Dance 0.35 s)
- LihFolk V2: Hitboxes and Hit Detection (0.40 s versus boss attacks), Combat Systems Architecture
- [YouTube: ArTheDev - The Combat System Tutorial Everyone's Been Waiting For](https://www.youtube.com/watch?v=Pi8rQ9gGTKE) (evasive state with i-frames)

Related: [[Combat State Machine]] · [[Cooldowns Stamina and Resources]] · [[Combat Systems MOC]]
