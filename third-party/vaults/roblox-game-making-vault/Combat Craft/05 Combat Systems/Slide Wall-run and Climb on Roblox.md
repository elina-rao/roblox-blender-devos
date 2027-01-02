---
tags: [combat, movement, slide, wall-run, wall-jump, climb, roblox, luau, linearvelocity, raycast, shapecast, humanoid, anti-exploit]
source_confidence: medium (API from the Roblox creator-docs reference YAML, checked 5 Nov 2026; patterns from the LihFolk parkour and movement-exploit notes and DevForum threads; all code is an UNTESTED sketch)
updated: 2026-11-05
---
# Slide Wall-run and Climb on Roblox

> [!tldr]
> - **The owning client runs every movement verb** (slide, slide-jump, wall-jump, climb, wall-run, air dash). It has network ownership of its character, so the move feels instant. The **server gates** (rate limit, state, chain caps), **re-probes** the geometry from its own view, and gives the movement monitor a **displacement budget** for that move. Moves without a granted budget get flagged.
> - Use **one `LinearVelocity`** per character, switched between modes: `Plane` for slides and air momentum (gravity keeps working), `Vector` for wall-run and climb (you own Y). Use a one-shot `AssemblyLinearVelocity` write for jumps and wall-kicks. Disable the constraint before switching mode.
> - **Ground check:** a `Spherecast` down from the HumanoidRootPart, not `Humanoid.FloorMaterial` alone (FloorMaterial comes from the client's simulation and can read a floor against walls). The hit normal gives the slope angle: `acos(normal.Y)`.
> - **Wall check:** short raycasts at torso height to the sides and front. A runnable wall has `|normal.Y| < 0.2`. Respect a `NoParkour` attribute on map edges.
> - Other players see your character through physics snapshots, so fast moves can look like teleports to them. Replicate the **intent** (kind, direction, start time) to observers for animation and VFX. Don't try to fix the raw replicated position.

Canonical name: `Move` is `Intent` verb Move; `MoveFx` is a record in `CombatFx`; see [[Combat Network Protocol]].

Revised 2026-11-05: Server Authority status made consistent with the vault (fully released 9 Jul 2026 per the DevForum announcement; the movement-validation docs page's "beta" line is stale), checked against Roblox sources as flagged by [[Build Roadmap - From Zero to First Playable Combat]].

## 1. Who does what

| Layer | Runs on | Does |
|---|---|---|
| Movement controller | Owning client | Input, probes, state machine, `LinearVelocity`, animation, local VFX |
| `Move` remote | Client → server | Kind enum only (`"Slide"`, `"WallJump"`...). No positions, no speeds |
| Move audit | Server | Rate limit, alive and not stunned, cooldowns, chain caps, server re-probe, grant budget |
| Movement monitor | Server | Samples root positions every 0.25 s and compares them with allowed speed plus active budgets |
| Intent broadcast | Server → other clients | `UnreliableRemoteEvent` with player and kind, for animation, trails and sound on observers |

The server never moves the player's character for these verbs. Writing velocity from the server to a client-owned character causes jitter and rubber-banding ([[Root Motion vs Velocity in Roblox]]). A DevForum slide thread (June 2026) traced its teleport-back bug to the server writing slide speed attributes every frame that the client then applied over its own physics. The fix was to let the client own the physics and have the server touch only the start and end flag.

## 2. Humanoid states: what to use

| Need | Use | API facts (docs) |
|---|---|---|
| Normal run, slide on the ground | Leave the state as `Running`; drive the HRP with a `Plane` LinearVelocity | `Running` covers standing on the ground, including stationary |
| In the air after a slide-jump or wall-kick | `Freefall`, set from the owner client with `Humanoid:ChangeState` | `ChangeState` must run where the character is owned (the client for player characters) |
| Wall-run, climb, ledge hang | Keep `Freefall` and let a high-force `Vector` LinearVelocity win, or `Physics` state for authored curves (vault, mantle) | `Physics`: the Humanoid applies no force and never leaves this state on its own; you must change it back |
| Stop default truss and ladder climbing interfering | `Humanoid:SetStateEnabled(Enum.HumanoidStateType.Climbing, false)` on the client | `SetStateEnabled` doesn't replicate either way |
| Slopes | `Humanoid.MaxSlopeAngle` (0–89, default 89) | Above it the humanoid slides down |

`PlatformStand` also works for knockback and wall states, but on R6 it occasionally trips or flings the character when it ends (DevForum, July 2026). Prefer keeping the Humanoid in `Freefall` with a strong constraint. Use `Physics` only for short scripted curves, and always restore the state on every exit path (done, stunned, died, character removed).

**Future option:** Roblox's Luau Character Controller Library (AvatarAbilities on `ControllerManager`, `GroundController`, `AirController`, `ClimbController`) gained Sprint, Crouch and a Custom Abilities API in a Studio beta in September 2026, with breaking changes in October. It may suit slides and wall-runs later. Don't ship a combat game on it while it is a beta.

## 3. Detection

| Probe | From | Cast | Use |
|---|---|---|---|
| Ground | HRP centre | `Spherecast` radius 0.9, down about 2.4 studs | Grounded, slope normal, floor part (for moving platforms) |
| Side L / R | HRP centre | `Raycast` ±RightVector × 2.2 | Wall-jump and wall-run wall |
| Front | HRP centre + 0.5 Y | `Raycast` LookVector × 2.2 | Climb wall |
| Ledge | Front hit + LookVector × 0.6 + 4 up | `Raycast` down 5 | Ledge top for hang or mantle |

R6 numbers: the HumanoidRootPart is 2×2×1 and sits about 3 studs above the feet (2-stud legs plus half the torso), so a ground probe needs about 3.2–3.5 studs of reach from the HRP centre. Casts don't detect parts they start inside (docs), so start the sphere inside the character, which the filter excludes, never inside the floor.

Slope angle in degrees: `math.deg(math.acos(math.clamp(n.Y, -1, 1)))`. The downhill direction on the surface is `(-Vector3.yAxis + n * n.Y)`, the down vector with its normal component removed.

## 4. Client controller (UNTESTED sketch)

```lua
--!strict
-- StarterPlayerScripts/Movement/MovementController.client.luau  (UNTESTED sketch)
-- Slide, slide-jump, wall-jump, climb, optional wall-run. Client-owned; the server audits.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Tuning = require(ReplicatedStorage.Combat.MovementTuning)
local MoveRemote = ReplicatedStorage.Remotes.Move :: RemoteEvent

type Mode = "Ground" | "Slide" | "Air" | "WallRun" | "Climb"
type Rig = { char: Model, hum: Humanoid, root: BasePart, lv: LinearVelocity }

local player = Players.LocalPlayer
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.RespectCanCollide = true

local SLIDE_KEY = Enum.KeyCode.C
local WALL_REACH = 2.2
local FLAT = Vector3.new(1, 0, 1)

local rig: Rig? = nil
local mode: Mode = "Ground"
local speed = 0                 -- current planar speed for Slide / Air carry
local dir = Vector3.zero        -- planar direction for Slide / Air carry
local timer = 0
local wallNormal = Vector3.zero
local wallJumpsLeft = Tuning.wallJump.maxChain
local climbsLeft = Tuning.climb.perContact

local function setPlane(r: Rig, v: Vector3)
	if r.lv.VelocityConstraintMode ~= Enum.VelocityConstraintMode.Plane then
		r.lv.Enabled = false -- switch modes while disabled (avoids a stale frame)
		r.lv.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane
	end
	r.lv.PlaneVelocity = Vector2.new(v.X, v.Z)
	r.lv.Enabled = true
end

local function setVector(r: Rig, v: Vector3)
	if r.lv.VelocityConstraintMode ~= Enum.VelocityConstraintMode.Vector then
		r.lv.Enabled = false
		r.lv.VelocityConstraintMode = Enum.VelocityConstraintMode.Vector
	end
	r.lv.VectorVelocity = v
	r.lv.Enabled = true
end

local function enter(r: Rig, m: Mode)
	mode = m
	timer = 0
	if m == "Ground" then
		r.lv.Enabled = false
		wallJumpsLeft = Tuning.wallJump.maxChain -- the server resets its own copy from its own ground check
		climbsLeft = Tuning.climb.perContact
	end
end

local function ground(r: Rig): RaycastResult?
	local res = Workspace:Spherecast(r.root.Position, 0.9, Vector3.new(0, -2.4, 0), params)
	if res and res.Normal.Y > 0.5 then return res end -- steeper than 60 deg is a wall, not a floor
	return nil
end

local function wall(r: Rig, direction: Vector3): RaycastResult?
	local res = Workspace:Raycast(r.root.Position, direction * WALL_REACH, params)
	if not res or math.abs(res.Normal.Y) > 0.2 then return nil end
	if res.Instance:GetAttribute("NoParkour") then return nil end
	return res
end

local function planarVelocity(r: Rig): Vector3
	return r.root.AssemblyLinearVelocity * FLAT
end

-- Slide ----------------------------------------------------------------
local function tryStartSlide(r: Rig)
	if mode ~= "Ground" or not ground(r) then return end
	local v = planarVelocity(r)
	if v.Magnitude < Tuning.slide.minEntrySpeed then return end -- slides start from a sprint only
	dir = v.Unit
	speed = v.Magnitude * Tuning.slide.boost
	enter(r, "Slide")
	MoveRemote:FireServer("Slide")
end

local function updateSlide(r: Rig, dt: number)
	timer += dt
	local g = ground(r)
	if not g then enter(r, "Air"); return end
	-- Slope: gain speed going downhill, lose it going uphill.
	local n = g.Normal
	local downhill = (-Vector3.yAxis + n * n.Y) * FLAT
	local slope = if downhill.Magnitude > 1e-3 then downhill.Unit:Dot(dir) * (1 - n.Y) else 0
	speed += (slope * Workspace.Gravity * 0.5 - 18) * dt -- 18 studs/s^2 friction (design value)
	if wall(r, dir) or speed <= Tuning.slide.endSpeed or timer > Tuning.slide.time * 2 then
		enter(r, "Ground")
		return
	end
	setPlane(r, dir * speed)
end

local function slideJump(r: Rig)
	local vy = math.min(speed * math.tan(math.rad(Tuning.slideJump.angleDeg)), Tuning.slideJump.maxVertical)
	r.hum:ChangeState(Enum.HumanoidStateType.Freefall) -- skip the Humanoid's own jump
	r.root.AssemblyLinearVelocity = dir * speed + Vector3.yAxis * vy
	enter(r, "Air") -- Air keeps carrying dir * speed in the plane
	MoveRemote:FireServer("SlideJump")
end

-- Air, walls, climb ------------------------------------------------------
local function wallJump(r: Rig, n: Vector3)
	wallJumpsLeft -= 1
	local forward = r.hum.MoveDirection * 10
	r.lv.Enabled = false
	r.root.AssemblyLinearVelocity = n * Tuning.wallJump.kickOut + Vector3.yAxis * Tuning.wallJump.kickUp + forward
	dir, speed = Vector3.zero, 0
	enter(r, "Air")
	MoveRemote:FireServer("WallJump")
end

local function startClimb(r: Rig)
	climbsLeft -= 1
	enter(r, "Climb")
	MoveRemote:FireServer("Climb")
end

local function onJump()
	local r = rig
	if not r then return end
	if mode == "Slide" then
		slideJump(r)
	elseif mode == "WallRun" then
		wallJump(r, wallNormal)
	elseif mode == "Air" then
		local look = r.root.CFrame.LookVector * FLAT
		local front = wall(r, look.Unit)
		if front and climbsLeft > 0 then startClimb(r); return end
		if wallJumpsLeft <= 0 then return end
		local side = wall(r, -r.root.CFrame.RightVector) or wall(r, r.root.CFrame.RightVector)
		if side then wallJump(r, side.Normal) end
	end
end

local function updateAir(r: Rig, dt: number)
	timer += dt
	local falling = r.root.AssemblyLinearVelocity.Y <= 0
	if falling and ground(r) then enter(r, "Ground"); return end
	-- Carry slide momentum, decaying to zero over 0.6 s, plus a little steering.
	if speed > 0 then
		speed = math.max(0, speed - speed * dt / 0.6)
		setPlane(r, dir * speed + r.hum.MoveDirection * 6)
	else
		r.lv.Enabled = false
	end
	-- Optional wall-run entry: fast, moving along a side wall.
	if Tuning.wallRun.enabled and planarVelocity(r).Magnitude > Tuning.sprintSpeed then
		local side = wall(r, -r.root.CFrame.RightVector) or wall(r, r.root.CFrame.RightVector)
		if side then
			wallNormal = side.Normal
			enter(r, "WallRun")
		end
	end
end

local function updateWallRun(r: Rig, dt: number)
	timer += dt
	local still = wall(r, -wallNormal)
	if not still or timer > Tuning.wallRun.maxTime or ground(r) then enter(r, "Air"); return end
	wallNormal = still.Normal
	local tangent = wallNormal:Cross(Vector3.yAxis)
	if tangent:Dot(planarVelocity(r)) < 0 then tangent = -tangent end
	local sink = -4 - 20 * (timer / Tuning.wallRun.maxTime) -- gravity creeps back in over the run
	setVector(r, tangent * Tuning.sprintSpeed + Vector3.new(0, sink, 0) - wallNormal * 2)
end

local function updateClimb(r: Rig, dt: number)
	timer += dt
	local climbTime = Tuning.climb.height / 18 -- 18 studs/s up (design value)
	if timer >= climbTime then
		local back = -(r.root.CFrame.LookVector * FLAT).Unit
		r.lv.Enabled = false
		r.root.AssemblyLinearVelocity = back * 8 + Vector3.yAxis * 10 -- small push off the wall
		enter(r, "Air")
		return
	end
	setVector(r, Vector3.new(0, 18, 0))
end

-- Wiring -----------------------------------------------------------------
local function cancelAll()
	local r = rig
	if r then enter(r, "Ground") end
end

local function onCharacter(char: Model)
	local hum = char:WaitForChild("Humanoid") :: Humanoid
	local root = char:WaitForChild("HumanoidRootPart") :: BasePart
	local att = root:WaitForChild("RootAttachment") :: Attachment
	params.FilterDescendantsInstances = { char }
	hum:SetStateEnabled(Enum.HumanoidStateType.Climbing, false)

	local lv = Instance.new("LinearVelocity")
	lv.Attachment0 = att
	lv.RelativeTo = Enum.ActuatorRelativeTo.World
	lv.PrimaryTangentAxis = Vector3.xAxis
	lv.SecondaryTangentAxis = Vector3.zAxis
	lv.MaxForce = root.AssemblyMass * 4000 -- scales with the rig, so mass gives no advantage
	lv.Enabled = false
	lv.Parent = root

	rig = { char = char, hum = hum, root = root, lv = lv }
	enter(rig :: Rig, "Ground")
	hum.Died:Once(function() cancelAll(); rig = nil end)
	-- Combat stun from the server (server-set attributes replicate to the client).
	char:GetAttributeChangedSignal("StunUntil"):Connect(cancelAll)
end

player.CharacterAdded:Connect(onCharacter)
if player.Character then onCharacter(player.Character) end

UserInputService.InputBegan:Connect(function(input, processed)
	if processed then return end
	local r = rig
	if r and input.KeyCode == SLIDE_KEY then tryStartSlide(r) end
end)

local lastJump = 0
UserInputService.JumpRequest:Connect(function()
	-- JumpRequest repeats while jump is held; debounce so one press = one verb.
	if os.clock() - lastJump < 0.2 then return end
	lastJump = os.clock()
	onJump()
end)

RunService.PreSimulation:Connect(function(dt)
	local r = rig
	if not r then return end
	if mode == "Ground" and r.hum:GetState() == Enum.HumanoidStateType.Freefall then enter(r, "Air") end
	if mode == "Slide" then updateSlide(r, dt)
	elseif mode == "Air" then updateAir(r, dt)
	elseif mode == "WallRun" then updateWallRun(r, dt)
	elseif mode == "Climb" then updateClimb(r, dt) end
end)
```

Notes on the sketch:
- `RunService.PreSimulation` runs before physics each frame, so constraint changes apply the same frame.
- The slide drives only the plane, so the Humanoid keeps the feet on slopes and gravity still works. The `1 - n.Y` term is 0 on flat ground and grows with steepness.
- `Tuning` is the table in [[Combat Movement Tech]]. Wire combat cancels (an attack started from a slide, a stun) to `cancelAll`, and decide per move whether the attack keeps the slide's speed.
- The animation and VFX hooks are left out. Play the clips on mode changes ([[Animating Movement Tech on R6]]) and trails inside each window ([[Dash and Movement Trails]]).
- A crouch or slide that should dodge high attacks needs a **server** posture flag (see the audit), not just this client state.

## 5. Server audit (UNTESTED sketch)

```lua
--!strict
-- ServerScriptService/Movement/MoveAudit.server.luau  (UNTESTED sketch)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Tuning = require(ReplicatedStorage.Combat.MovementTuning)
local RateLimiter = require(script.Parent.Parent.Combat.RateLimiter)   -- token bucket from the Anti-Exploit note
local Monitor = require(script.Parent.MovementMonitor)                 -- below

local MoveRemote = ReplicatedStorage.Remotes.Move :: RemoteEvent
local MoveFx = ReplicatedStorage.Remotes.MoveFx :: UnreliableRemoteEvent

type Budget = { dist: number, rise: number, time: number, gap: number }
local BUDGETS: { [string]: Budget } = {
	Slide     = { dist = 22, rise = 0,  time = 1.2, gap = 0.6 },
	SlideJump = { dist = 26, rise = 9,  time = 1.2, gap = 0.3 },
	WallJump  = { dist = 14, rise = 10, time = 0.8, gap = 0.2 },
	Climb     = { dist = 4,  rise = 12, time = 0.9, gap = 0.4 },
}

type PState = { wallJumps: number, climbs: number, last: { [string]: number } }
local states: { [Player]: PState } = {}
local limiter = RateLimiter.new(6, 4) -- 6 burst, 4 per second: about 2x the fastest legit chain

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.RespectCanCollide = true

local function grounded(root: BasePart): boolean
	return Workspace:Raycast(root.Position, Vector3.new(0, -3.8, 0), params) ~= nil
end

local function wallNear(root: BasePart): boolean
	-- Looser than the client's probe: the server sees the character up to ~100-200 ms late.
	local cf = root.CFrame
	for _, d in { cf.RightVector, -cf.RightVector, cf.LookVector, -cf.LookVector } do
		local res = Workspace:Raycast(root.Position, d * 4.5, params)
		if res and math.abs(res.Normal.Y) < 0.3 and not res.Instance:GetAttribute("NoParkour") then
			return true
		end
	end
	return false
end

MoveRemote.OnServerEvent:Connect(function(player: Player, kind: unknown)
	if not limiter:take(player) then return end
	if typeof(kind) ~= "string" then return end
	local budget = BUDGETS[kind]
	if not budget then return end
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not char or not hum or not root or hum.Health <= 0 then return end

	local now = Workspace:GetServerTimeNow()
	if (char:GetAttribute("StunUntil") :: number? or 0) > now then return end -- no budget: the monitor flags any move

	local s = states[player]
	if not s then s = { wallJumps = 0, climbs = 0, last = {} }; states[player] = s end
	if now - (s.last[kind] or -math.huge) < budget.gap then return end

	params.FilterDescendantsInstances = { char }
	if grounded(root) then s.wallJumps, s.climbs = 0, 0 end -- resets only from the server's own view

	if kind == "WallJump" then
		if s.wallJumps >= Tuning.wallJump.maxChain or not wallNear(root) then return end
		s.wallJumps += 1
	elseif kind == "Climb" then
		if s.climbs >= Tuning.climb.perContact or not wallNear(root) then return end
		s.climbs += 1
	elseif kind == "Slide" then
		char:SetAttribute("LowUntil", now + Tuning.slide.time) -- server posture: high attacks miss
	end

	s.last[kind] = now
	Monitor.allow(player, budget.dist * Tuning.budgetMargin, budget.rise * Tuning.budgetMargin, budget.time)

	for _, other in Players:GetPlayers() do
		if other ~= player then MoveFx:FireClient(other, player, kind) end
	end
end)

Players.PlayerRemoving:Connect(function(p)
	states[p] = nil
	limiter:forget(p)
end)
```

### Minimal movement monitor (UNTESTED)

```lua
--!strict
-- ServerScriptService/Movement/MovementMonitor.luau  (UNTESTED sketch)
-- Horizontal speed and vertical gain per 0.25 s sample, plus budgets granted by MoveAudit.
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

local SAMPLE = 0.25
local SLACK = 6     -- studs; covers latency bunching (rule of thumb)
local MARGIN = 1.3

type Grant = { dist: number, rise: number, untilT: number }
type Track = { pos: Vector3, t: number, grants: { Grant }, score: number }
local tracks: { [Player]: Track } = {}

local Monitor = {}
Monitor.onViolation = nil :: ((Player, string, number) -> ())?

function Monitor.allow(player: Player, dist: number, rise: number, duration: number)
	local tr = tracks[player]
	if tr then
		table.insert(tr.grants, { dist = dist, rise = rise, untilT = os.clock() + duration })
	end
end

local function budgetFor(tr: Track, now: number): (number, number)
	local d, r = 0, 0
	for i = #tr.grants, 1, -1 do
		local g = tr.grants[i]
		if g.untilT < now then
			table.remove(tr.grants, i)
		else
			d += g.dist
			r += g.rise
		end
	end
	return d, r
end

task.spawn(function()
	while true do
		task.wait(SAMPLE)
		local now = os.clock()
		for _, player in Players:GetPlayers() do
			local char = player.Character
			local hum = char and char:FindFirstChildOfClass("Humanoid")
			local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
			if not hum or not root then tracks[player] = nil; continue end
			local tr = tracks[player]
			if not tr then tracks[player] = { pos = root.Position, t = now, grants = {}, score = 0 }; continue end
			local dt = now - tr.t
			if dt > SAMPLE * 3 then tr.pos, tr.t = root.Position, now; continue end -- server hitch: skip
			local delta = root.Position - tr.pos
			local flat = Vector3.new(delta.X, 0, delta.Z).Magnitude
			local extraD, extraR = budgetFor(tr, now)
			local maxFlat = hum.WalkSpeed * dt * MARGIN + SLACK + extraD -- WalkSpeed read on the SERVER
			local jumpRise = 8 -- about JumpHeight 7.2 plus margin; read your own value
			if flat > maxFlat then
				tr.score += 2
				if Monitor.onViolation then Monitor.onViolation(player, "speed", flat - maxFlat) end
			elseif delta.Y > jumpRise + extraR then
				tr.score += 2
				if Monitor.onViolation then Monitor.onViolation(player, "rise", delta.Y) end
			else
				tr.score = math.max(0, tr.score - 0.25) -- decays when clean
			end
			tr.pos, tr.t = root.Position, now
		end
	end
end)

return Monitor
```

Plug this into the same scoring and exemption system as knockback and dashes ([[Anti-Exploit for Combat]], [[Detecting Clients That Ignore Knockback]]). Server-issued knockback and teleports must also call `Monitor.allow` (or an exemption) or they read as speed hacks. Set the server's own `WalkSpeed` to the sprint speed while the server thinks the player is sprinting; never read a speed the client reports.

Server-side checks this sketch leaves out (add them before shipping):
- Moving platforms: subtract the floor's velocity (`BasePart:GetVelocityAtPosition`).
- Noclip: a ray from the previous sample to the current one against static geometry.
- Hover: airborne and not descending for longer than a jump allows, outside a climb or wall-run budget.
- Enforcement: rubber-band only on accumulated score, then log and review. Lag creates false positives.

## 6. What observers see

At dash and slide speeds, other clients receive the character's position as discrete physics snapshots. In a September 2026 DevForum thread, a battlegrounds team logged the owner moving at most about 2.9 studs per frame while observers saw jumps of about 26 studs during chained dashes. The community answer: keep ownership on the dasher, broadcast the intent (kind, direction, start time) and let observers play the animation and VFX from that intent. Some teams also smooth the visual model for the move's duration and snap back to the replicated root afterwards. That smoothing is community advice I haven't tested.

Hit validation still uses the server's view of the root, so keep the reach rewind from [[Server Validation and Lag Compensation]]. Don't extend reach for a fast-moving target.

**Server authority mode.** With `Workspace` set to server authority (opt-in; **fully released on 9 Jul 2026** per [DevForum, 9 Jul 2026: "[Full Release] Ship Fair And Competitive Games with Server Authority"](https://devforum.roblox.com/t/full-release-ship-fair-and-competitive-games-with-server-authority/4727993), checked 5 Nov 2026. The [movement-validation docs page](https://create.roblox.com/docs/scripting/security/network-ownership) still says beta, which is out of date), the server simulates characters and the client predicts. In the June 2026 slide thread, posters said predicted state must be written the same way on both sides, and to use `time()` (synchronised under server authority) instead of `os.clock()`. That is community advice, not checked against the docs. It removes most of the movement-exploit work but changes how every verb above is written.

## Common mistakes
- The server writing velocity or speed attributes every frame to a client-owned character (rubber-band).
- `Humanoid.FloorMaterial` as the only ground check, so wall contacts count as floors and wall-jump counts reset forever.
- Resetting chain counts from the client's claim of landing.
- One new `LinearVelocity` per move without removing the old one, so movers stack and players slide forever.
- Changing `VelocityConstraintMode` on an enabled constraint, which can leave one frame with the old mode.
- Forgetting `ChangeState` back from `Physics`, so the character never walks again.
- `JumpRequest` without a debounce: holding jump fires several wall-jumps.
- A slide that "dodges" on the client only. The server's hit check never knew.
- Map edges without `NoParkour`, so players climb out of the arena.

## Checklist
- [ ] One `LinearVelocity` per character, disabled between moves, removed on death.
- [ ] Spherecast ground check with slope from the normal; wall probes with `|normal.Y| < 0.2`.
- [ ] Every verb sends a kind enum; the server gates, re-probes and grants a budget.
- [ ] Chain counts reset only from the server's ground raycast.
- [ ] Movement monitor honours budgets, server knockback and teleports.
- [ ] Observers animate from the intent broadcast.
- [ ] Stun, death and character removal cancel every movement state.
- [ ] Two-client test at 150 ms with chained slide-jump, wall-jump and dash.

## Sources
- Roblox creator-docs reference (YAML on GitHub, read 5 Nov 2026): [LinearVelocity](https://create.roblox.com/docs/reference/engine/classes/LinearVelocity) (modes, PlaneVelocity, tangent axes, MaxForce; "use AssemblyLinearVelocity for initial velocity only") · [HumanoidStateType](https://create.roblox.com/docs/reference/engine/enums/HumanoidStateType) (Running, Freefall, Physics, Climbing) · [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid) (MaxSlopeAngle, FloorMaterial, ChangeState) · [WorldRoot](https://create.roblox.com/docs/reference/engine/classes/WorldRoot) (Raycast, Spherecast, Blockcast, Shapecast) · [ControllerManager](https://create.roblox.com/docs/reference/engine/classes/ControllerManager)
- [DevForum, 9 Jul 2026: "[Full Release] Ship Fair And Competitive Games with Server Authority"](https://devforum.roblox.com/t/full-release-ship-fair-and-competitive-games-with-server-authority/4727993) (full release, opt-in, known limits)
- DevForum: ["Slide" system with server authority causing teleport back](https://devforum.roblox.com/t/slide-system-with-server-authority-causing-teleport-back/4684265) (Jun 2026) · [Remote Players Teleport During Fast Dashes](https://devforum.roblox.com/t/remote-players-teleport-during-fast-dashes/4839939) (Aug–Sep 2026) · [Is PlatformStand still reliable today?](https://devforum.roblox.com/t/is-platformstand-still-reliable-today/4724192) (Jul 2026) · [Making the character have momentum when slide canceling](https://devforum.roblox.com/t/making-the-character-have-momentum-when-slide-canceling/1766970) (CFrame slides lose momentum; use velocity) · [How to tilt the player movement system](https://devforum.roblox.com/t/how-to-tilt-the-player-movment-system/4725227) (AlignPosition wall climbing with raycast checks) · [Serversided Movement Validator](https://devforum.roblox.com/t/serversided-movement-validator/4651762) · [Studio Beta: Expanding the Character Controller Library](https://devforum.roblox.com/t/studio-beta-expanding-the-character-controller-library-new-default-abilities-custom-abilities-api/4863739) (Sep–Oct 2026)
- LihFolk Vault V2: Parkour Moves - Vault, Ledge Grab, Mantle and Wall-Run · Detecting Movement Exploits - Speed Fly Noclip Teleport · Raycasts Shapecasts and Spatial Queries · Humanoid - Engine Reference Card

Related: [[Combat Movement Tech]] · [[Dodge Dash and I-frames]] · [[Network Feel and Latency Budgets]] · [[Combat Systems MOC]]
