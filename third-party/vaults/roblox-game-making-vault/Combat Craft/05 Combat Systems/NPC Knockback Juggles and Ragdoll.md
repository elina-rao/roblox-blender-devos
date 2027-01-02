---
tags: [combat, npc, mobs, bosses, training-dummy, knockback, juggle, ragdoll, network-ownership, humanoid, linearvelocity, animationcontroller, performance]
source_confidence: medium (Roblox API rules from the docs and the LihFolk notes; NPC behaviour from DevForum threads that often disagree; numbers rule of thumb unless labelled; code untested)
updated: 2026-11-05
---
# NPC Knockback Juggles and Ragdoll

> [!tldr]
> - **On NPCs the server owns the physics, so the server moves the body.** Lock every combat NPC to the server once it spawns: `root:SetNetworkOwner(nil)`, checking `CanSetNetworkOwnership()` first. Do it again after anything that rebuilds the assembly (ragdoll on, ragdoll off, a weld to a carrier). Then server-side `LinearVelocity`, `ApplyImpulse` and `AssemblyLinearVelocity` all stick. On a part the server owns, `ApplyImpulse` must be called from a server Script, and a client call does nothing. [Docs]
> - **If you skip the lock, the NPC goes to whichever player is nearby** (automatic ownership). Your server knockback then twitches, comes late or does nothing, and it can look different for each player. Most "knockback works on players but not NPCs" threads (or the reverse) come down to this. [Docs + DevForum]
> - **The Humanoid fights you.** In `Running` it holds the body to the floor and swallows upward velocity. After `FallingDown` or `Ragdoll` it stands up again by itself, sometimes in mid-air. Fix it on the server, because the server owns the NPC: disable `FallingDown` and `Ragdoll` when the NPC spawns, use `PlatformStand = true` (plus an upright `AlignOrientation`) while it is airborne or being knocked back, and for knockdowns use `ChangeState(Physics)` with `GettingUp` disabled. Every exit path has to undo these. [Docs + LihFolk + DevForum]
> - **Stop the brain first, then move the body.** A stun has to halt the path follower (`MoveTo`, `Move`, waypoint loop) and disable any AI movers (`AlignPosition`). Otherwise they drag the NPC back while the knockback runs. After the stun, compute a new path, because the old one starts somewhere the NPC no longer is.
> - **Use the same curves as players.** Run the juggle curve from [[Launchers and Air Combo System]] (`vy0`, `gScale`, `t0`) through a server-side Line-mode `LinearVelocity`, and the horizontal push through a Plane-mode one. One shared update loop serves every NPC.
> - **Smoothness is the catch.** Clients see a server-simulated NPC through replication and interpolation, so the attacker sees their own knockback land about one round trip late. You can accept that and sell the hit locally (hit-stop, VFX), or, for large crowds or a boss that has to feel crisp, build **client-simulated NPC visuals**: the server keeps an authoritative proxy and each client renders the rig and plays the same curves. See section 6.

Revised 2026-11-05: retired "super armor" wording replaced with the five armor kinds, as found by [[Armor Types and Hyperarmor]].
Revised 2026-11-05: the server sketch now uses `R6RagdollRig` (dedicated attachments, per-joint limits) instead of the old `R6Ragdoll` socket sketch that copied Motor6D `C0`/`C1`, found by [[R6 Ragdoll Joint Limits and Setup]].

Labels: **[Docs]** · **[LihFolk]** (LihFolk vault, often measured in one production game) · **[DevForum]** (anecdotal) · **[Rule of thumb]** · **[Unverified]**.

## 1. Players vs NPCs: what changes

| Concern | Player character | Server-owned NPC |
|---|---|---|
| Who simulates the body | The owning client | The server, after `SetNetworkOwner(nil)` [Docs] |
| Who applies knockback | The victim's client, from a server message ([[Stun Hitstun and Knockback]]) | The server, directly |
| `Humanoid:ChangeState` | Only on the owner, from a LocalScript [Docs] | Server Script |
| `SetStateEnabled` | Owning client (it doesn't replicate) [Docs] | Server |
| Who stops movement | The client's input lock reads `StunUntil` | The server brain (path follower, movers) |
| Animation that replicates | Played on the owning client through the Animator | Played on the server, **or** every client plays it locally from state attributes [LihFolk] |
| Can it lie about knockback? | Yes ([[Detecting Clients That Ignore Knockback]]) | No |
| What the attacker sees | The victim reacts after victim latency + attacker latency | The NPC reacts after the attacker's round trip + interpolation |
| Ragdoll state switch | Owning client | Server |

The [[One Combat Path for Players and NPCs]] note turns this table into one `Body` interface so that `applyHit` never branches on it.

## 2. Ownership: lock, verify, re-assert

- Lock after the model is parented to `Workspace` and assembled; ownership is per assembly. [Docs/LihFolk]
- If the call fails, `CanSetNetworkOwnership()` tells you why. An anchored part is the usual cause, and anchored assemblies are always owned by the server anyway. [Docs]
- **Re-assert** after ragdoll toggles, welds to a grabber, or accessories being re-parented. Joining mechanisms can merge assemblies, and a merged assembly can pick up the other side's owner. Grabbing an NPC with a player welds it into the **player's** assembly, so the grabbing client then simulates it ([[Grab System Architecture]]). Use a server-side `AlignPosition` hold for NPC grabs instead of a weld. [LihFolk]
- The docs warn that server ownership can make physics interactions look choppy to clients. For an NPC that's acceptable. Section 6 covers the cost. [Docs]
- Bosses and mobs: always server-owned. Training dummies: server-owned by default. For the "lend the dummy to the tester" option see [[Training Dummies for Combat Testing]].

## 3. Humanoid state fights and how to stop them

| Symptom | Cause | Fix (server, because the server owns the NPC) |
|---|---|---|
| Launch does nothing or is tiny | Humanoid in `Running` holds the body to the floor | Go airborne first: `PlatformStand = true` (or `ChangeState(Freefall)`) **before** the velocity starts [LihFolk] |
| NPC stands up mid-air during a juggle | Repeated knockbacks trip it into `FallingDown`/`Ragdoll`, then automatic `GettingUp` | `SetStateEnabled(FallingDown, false)` and `(Ragdoll, false)` at spawn. A DevForum report says tripping can still happen after many `LinearVelocity` knockbacks with those disabled, which is one more reason to use `PlatformStand` while airborne [DevForum] |
| Ragdolled NPC stands up or slides around | Humanoid still in a normal state | `ChangeState(Physics)` plus `SetStateEnabled(GettingUp, false)`; on the way out re-enable it and call `ChangeState(GettingUp)` [LihFolk] |
| Ragdoll floats or flings | Leftover mover, collider overlap, or an ownership hop mid-fall | Disable every mover on ragdoll; give limb colliders their own collision group; re-assert server ownership [DevForum] |
| NPC tips over while knocked back | `PlatformStand` drops the Humanoid's upright behaviour | Add a OneAttachment `AlignOrientation` (upright, facing the attacker) while airborne; turn it off for tumbling ragdolls |
| NPC walks back to where it was mid-knockback | AI `AlignPosition` or `MoveTo` still running | Brain interrupt: disable movers and halt the path before the push (section 4) |
| NPC "Animate" script plays fall or idle over the reaction | The default Animate script reacts to state changes | Play reactions at `Action` priority and stop the locomotion tracks ([[Animation Priorities Blending and Layering in Roblox]]) |
| Stuck in `PlatformStand`/`Physics` forever | An exit path was missed (death mid-juggle, error) | A deadline-driven exit in one update loop plus a watchdog: if no curve or ragdoll is active, force the normal state back [LihFolk: stuck-on-respawn watchdog] |

Choosing the airborne state:
- **`PlatformStand` + upright `AlignOrientation`** (recommended for NPCs): the Humanoid stops applying forces and cannot stand up, and jumping does not end it. [Docs: free-falls and cannot move] You control the orientation.
- **`Freefall`**: closer to what players do, and the Animate script shows a fall pose. But the Humanoid keeps sensing the floor and can go `Landed`/`Running` near the ground on low launches. Fine for big launches; risky for low pops. [Rule of thumb]
- **`EvaluateStateMachine = false`**: turns the Humanoid's physics and states off entirely. That is right for NPCs a custom controller moves all the time, and heavy-handed if you only want it for one stun. [Docs/LihFolk]

## 4. Brain, pathfinding and stun

The rule from [[Combat State Machine]] holds for NPCs as well. One `StunUntil` deadline is the truth, and the brain treats it as a **global interrupt**, checked above every behaviour state. [LihFolk: HFSM, global stagger interrupt]

On a hit reaction:
1. `CombatState:interrupt(...)` bumps the action token, so any pending NPC attack is cancelled (the same token logic as for players).
2. The brain's `onInterrupt` stops the path follower: it cancels the waypoint loop, calls `humanoid:Move(Vector3.zero)`, and calls `humanoid:MoveTo(root.Position)` so the last `MoveTo` target is cleared. It also disables AI movers (`AlignPosition`, `AlignOrientation` used for chasing).
3. Return attack tokens and telegraph tokens in this path too. A leaked token makes a pack go passive. [LihFolk]
4. The body applies the knockback (section 5).
5. After `StunUntil` (and after landing, if airborne), the brain **computes a new path**. Never resume the old waypoint index.

Don't `task.wait` inside brain states. A yielded brain cannot be interrupted, and a thread that is still waiting outlives the NPC. Store `enteredAt` timestamps and check them each tick. [LihFolk]

## 5. Server sketch (UNTESTED)

Assumptions: R6 or R6-shaped NPC with a `Humanoid` and `HumanoidRootPart`. `R6RagdollRig` from [[R6 Ragdoll Joint Limits and Setup]] (dedicated attachments and per-joint limits; [[Ragdoll on R6]] defers to it). The brain provides an `onInterrupt` callback. `AirCombo.send()` for NPCs calls `NpcBody.setCurve`.

```lua
--!strict
-- ServerScriptService/Combat/NpcBody.luau  (UNTESTED sketch)
-- Server-side body control for server-owned NPCs: ownership, knockback, juggle curves, ragdoll.
local Workspace = game:GetService("Workspace")
local RunService = game:GetService("RunService")

local R6RagdollRig = require(script.Parent.R6RagdollRig) -- dedicated attachments, not copied C0/C1

export type Curve = { vy0: number, gScale: number, t0: number, hover: number }
type Source = "knockback" | "juggle"

type Npc = {
	model: Model,
	humanoid: Humanoid,
	root: BasePart,
	push: LinearVelocity,       -- Plane mode: horizontal knockback
	float: LinearVelocity,      -- Line mode (Y): vertical curve
	upright: AlignOrientation,  -- keeps the body upright while PlatformStanding
	pushVel: Vector3,           -- horizontal start velocity
	pushT0: number,
	pushDur: number,
	curve: Curve?,
	curveSource: Source?,
	ragdolled: boolean,
	onInterrupt: (reason: string) -> (),
}

local GRAVITY = Workspace.Gravity
local MAX_SPEED = 160
local FEET_RAY = 3.6 -- R6 root centre is about 3 studs above the floor

local npcs: { [Model]: Npc } = {}
local active: { [Npc]: true } = {} -- only NPCs with a push or curve running
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude

local NpcBody = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function lockToServer(root: BasePart)
	local ok, reason = root:CanSetNetworkOwnership()
	if ok then
		root:SetNetworkOwner(nil)
	else
		warn(`NpcBody: cannot set ownership on {root:GetFullName()}: {reason}`)
	end
end

local function makeMovers(root: BasePart): (LinearVelocity, LinearVelocity, AlignOrientation)
	local att = Instance.new("Attachment")
	att.Name = "NpcBodyAttachment"
	att.Parent = root

	local push = Instance.new("LinearVelocity")
	push.Name = "NpcPush"
	push.Attachment0 = att
	push.RelativeTo = Enum.ActuatorRelativeTo.World
	push.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane
	push.PrimaryTangentAxis = Vector3.xAxis
	push.SecondaryTangentAxis = Vector3.zAxis
	push.ForceLimitMode = Enum.ForceLimitMode.Magnitude
	push.MaxForce = 1e5 -- tune per NPC mass; bosses may want less (they "resist")
	push.Enabled = false
	push.Parent = root

	local float = Instance.new("LinearVelocity")
	float.Name = "NpcFloat"
	float.Attachment0 = att
	float.RelativeTo = Enum.ActuatorRelativeTo.World
	float.VelocityConstraintMode = Enum.VelocityConstraintMode.Line
	float.LineDirection = Vector3.yAxis
	float.ForceLimitMode = Enum.ForceLimitMode.Magnitude
	float.MaxForce = 1e6
	float.Enabled = false
	float.Parent = root

	local upright = Instance.new("AlignOrientation")
	upright.Name = "NpcUpright"
	upright.Mode = Enum.OrientationAlignmentMode.OneAttachment
	upright.Attachment0 = att
	upright.RigidityEnabled = false
	upright.MaxTorque = 1e5
	upright.Responsiveness = 40
	upright.Enabled = false
	upright.Parent = root

	return push, float, upright
end

function NpcBody.register(model: Model, onInterrupt: (reason: string) -> ())
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not humanoid or not root then
		warn(`NpcBody: {model:GetFullName()} needs a Humanoid and HumanoidRootPart`)
		return
	end
	lockToServer(root)
	-- Never trip from repeated knockbacks; ragdoll is entered on purpose through Physics.
	humanoid:SetStateEnabled(Enum.HumanoidStateType.FallingDown, false)
	humanoid:SetStateEnabled(Enum.HumanoidStateType.Ragdoll, false)
	humanoid:SetStateEnabled(Enum.HumanoidStateType.Climbing, false) -- unless your NPCs climb
	R6RagdollRig.build(model)

	local push, float, upright = makeMovers(root)
	local npc: Npc = {
		model = model, humanoid = humanoid, root = root,
		push = push, float = float, upright = upright,
		pushVel = Vector3.zero, pushT0 = 0, pushDur = 0,
		curve = nil, curveSource = nil, ragdolled = false,
		onInterrupt = onInterrupt,
	}
	npcs[model] = npc
	model.Destroying:Connect(function()
		active[npc] = nil
		npcs[model] = nil
	end)
end

local function faceFlat(npc: Npc, toward: Vector3)
	local flat = (toward - npc.root.Position) * Vector3.new(1, 0, 1)
	if flat.Magnitude > 1e-3 then
		npc.upright.CFrame = CFrame.lookAt(Vector3.zero, flat.Unit)
	end
end

local function enterAirborne(npc: Npc)
	if npc.ragdolled then return end
	npc.humanoid.AutoRotate = false
	npc.humanoid.PlatformStand = true -- Humanoid stops holding the floor or standing up
	npc.upright.Enabled = true
end

local function exitAirborne(npc: Npc)
	npc.push.Enabled = false
	npc.float.Enabled = false
	npc.upright.Enabled = false
	npc.curve, npc.curveSource = nil, nil
	active[npc] = nil
	if not npc.ragdolled then
		npc.humanoid.PlatformStand = false
		npc.humanoid.AutoRotate = true
	end
end

-- Horizontal push that decays to zero over `duration`, plus an optional vertical pop.
function NpcBody.knockback(model: Model, from: Vector3, vel: Vector3, duration: number)
	local npc = npcs[model]
	if not npc or npc.humanoid.Health <= 0 then return end
	npc.onInterrupt("knockback") -- the brain halts paths and movers first
	enterAirborne(npc)
	faceFlat(npc, from)
	npc.pushVel = Vector3.new(vel.X, 0, vel.Z)
	npc.pushT0, npc.pushDur = now(), math.max(duration, 0.05)
	npc.push.Enabled = true
	if vel.Y > 0 and npc.curveSource ~= "juggle" then
		npc.curve = { vy0 = vel.Y, gScale = 1, t0 = now(), hover = 0 }
		npc.curveSource = "knockback"
		npc.float.Enabled = true
	end
	active[npc] = true
end

-- Juggle curve from AirCombo (nil ends it). AirCombo owns juggle landing; NpcBody owns knockback landing.
function NpcBody.setCurve(model: Model, curve: Curve?, faceToward: Vector3?)
	local npc = npcs[model]
	if not npc then return end
	if not curve then
		if npc.curveSource == "juggle" then exitAirborne(npc) end
		return
	end
	npc.onInterrupt("juggle")
	enterAirborne(npc)
	if faceToward then faceFlat(npc, faceToward) end
	npc.curve, npc.curveSource = curve, "juggle"
	npc.float.Enabled = true
	active[npc] = true
end

function NpcBody.setRagdoll(model: Model, on: boolean)
	local npc = npcs[model]
	if not npc or npc.ragdolled == on then return end
	npc.ragdolled = on
	local h = npc.humanoid
	if on then
		npc.onInterrupt("ragdoll")
		npc.upright.Enabled = false -- let it tumble
		npc.float.Enabled = false
		npc.curve, npc.curveSource = nil, nil
		-- For NPCs, R6RagdollRig.set also disables GettingUp and calls ChangeState(Physics) on the server.
		R6RagdollRig.set(model, true)
	else
		h.PlatformStand = false
		R6RagdollRig.set(model, false) -- re-enables GettingUp and calls ChangeState(GettingUp)
		h.AutoRotate = true
	end
	lockToServer(npc.root) -- joints changed: re-assert ownership
end

RunService.PreSimulation:Connect(function()
	local t = now()
	for npc in active do
		if not npc.model.Parent or npc.humanoid.Health <= 0 then
			exitAirborne(npc)
			continue
		end
		-- Horizontal push: linear decay to zero.
		local pk = math.clamp((t - npc.pushT0) / npc.pushDur, 0, 1)
		local hv = npc.pushVel * (1 - pk)
		npc.push.PlaneVelocity = Vector2.new(hv.X, hv.Z)
		if pk >= 1 then npc.push.Enabled = false end

		local c = npc.curve
		if c then
			local dt = t - c.t0
			local vy = if dt < c.hover then 0 else c.vy0 - GRAVITY * c.gScale * (dt - c.hover)
			npc.float.LineVelocity = math.clamp(vy, -MAX_SPEED, MAX_SPEED)
			-- Knockback curves end on landing here; juggle curves are ended by AirCombo.
			if npc.curveSource == "knockback" and vy < 0 then
				rayParams.FilterDescendantsInstances = { npc.model }
				if Workspace:Raycast(npc.root.Position, Vector3.new(0, -FEET_RAY, 0), rayParams) then
					exitAirborne(npc)
				end
			end
		elseif not npc.push.Enabled then
			exitAirborne(npc) -- grounded push finished
		end
	end
end)

return NpcBody
```

Notes on the sketch:
- One loop for every NPC that has a push or curve running. Idle NPCs cost nothing here.
- `ApplyImpulse` works too for a one-shot pop on a server-owned root: impulse = `root.AssemblyMass * deltaV`, called on the server. [Docs] Prefer the `LinearVelocity` curve when the result has to match the player curve (juggles). Use `ApplyImpulse` for loose ragdoll throws, where a natural tumble is the point.
- A DevForum user found that a `VectorForce` made ragdoll knockback look smoother on clients than `ApplyImpulse`, at the cost of a slightly delayed start. [DevForum, one report] Try it if impulses look like a snap.
- Bosses: use a lower `MaxForce` or scale velocity by a `KnockbackResist` attribute, and run the armor check (`ArmorKind`/`ArmorUntil`, [[Armor Types and Hyperarmor]]) before calling the body at all ([[Combat State Machine]] flags).

## 6. Smoothness on clients: why server-moved NPCs look worse, and what to do

The chain is: attacker client → server (half the round trip) → the server applies the push → replication → the client's interpolation buffer → the attacker finally sees the NPC fly. That is a full round trip plus the buffer, longer than for a player victim whose own client applies the push. Roblox does not document its interpolation internals; measure them ([[Network Feel and Latency Budgets]]).

| Option | How | Good for | Cost |
|---|---|---|---|
| **A. Server physics, sell it locally** (default) | Server applies the push; the attacker's client shows hit-stop, the impact flash and sound at contact right away ([[Hit-Stop and Impact Frames]], [[Client Prediction of Combat Feedback]]) | Mobs, dummies, most bosses | The flight still starts late, but hit-stop covers 60-100 ms of it [Rule of thumb] |
| **B. Client-simulated NPC visuals** | The server keeps an authoritative **proxy** (an invisible root, or pure data) and moves it with the same deterministic curves. Each client renders the visual rig, plays clips locally from state attributes, and runs the knockback curve itself from `(vel, t0)` in server time. The attacker's client can start it predicted at contact | Crowds (dozens+), bosses that have to feel crisp, PvE-heavy zones | You build ground/wall handling for the proxy, ragdolls become client-only visuals, and server hit detection has to work against proxy positions and data (not animated limbs) [LihFolk: Architecture 3; DevForum: root-only / Lightweight NPCs] |
| **C. Lend ownership to the fighter** | `SetNetworkOwner(player)` while one player fights the NPC | Training dummies only ([[Training Dummies for Combat Testing]]) | That client can move the NPC wherever it likes, and the knockback path becomes the client path. Never for mobs that drop loot or for bosses [DevForum suggestion, with an exploit caveat] |
| **D. Local NPCs** | NPCs exist only on clients | Ambient creatures, not combat | No shared truth at all |

The case for B, put plainly: once you have more than a handful of combat NPCs, server-side animation and joint replication are the main costs, and they look worse than local playback anyway [LihFolk]. DevForum projects report hundreds of NPCs with only a root or data on the server: one shows 300 NPCs at about 13 kB/s at 2 Hz updates, self-reported and low fidelity. Their main problem is drift between the server and client positions, which shows as teleporting. [DevForum] The fix for drift is the same as for juggles: send **curves with server timestamps**, not positions, so every client evaluates the same function of `GetServerTimeNow()`. Decision for your project: start with A. Move bosses and dense PvE zones to B only after profiling shows a need.

## 7. Animation for NPCs

- **Rig:** use `Humanoid` + `Animator` if the NPC uses `MoveTo`, `HipHeight` or Humanoid states. Use `AnimationController` + `Animator` if your own code moves the root (movers, CFrame). It is lighter and has no states to fight. [LihFolk] The docs' sample replaces a model's Humanoid with an AnimationController to animate non-player objects. [Docs] Load tracks through the `Animator`, not the deprecated `AnimationController:LoadAnimation`.
- **Replication rules** (Animator docs as summarised in LihFolk): an NPC is not a player character, so tracks replicate only if the server loads and plays them. The Animator must be created on the server. A track a client plays on an NPC is seen only by that client, which is exactly what option B uses.
- **Server-played (few NPCs):** simple and authoritative. It costs server CPU and track replication per NPC, and clients see it late by their own latency.
- **State attributes (many NPCs):** the server writes `Anim`, `AnimT` and `Hurt`, and each client plays and joins late with `TimePosition = (serverNow - AnimT) * speed`. Damage timing comes from data, never from markers on the server ([[Server-side Animation Markers and Clip Timing]]). [LihFolk]
- Reaction clips per NPC: HitFront/Left/Right, Heavy, Knockup (loop while airborne), Stun loop, Knockdown, GetUp, Death. Skip the flinch while Knockup, Stun or Caught is the current state. [LihFolk]
- During a ragdoll: stop every track (or set `Anim = "None"`). Animated limbs fight the ball sockets.

## 8. Performance with many NPCs

| Lever | Value | Source |
|---|---|---|
| Rig choice by count | A few dozen: Humanoid, server-owned. Dozens to hundreds: AnimationController plus movers. Hundreds or more: anchored roots or proxies, client visuals | LihFolk |
| Brain rate | 5-10 Hz, staggered, only within about 200 studs of a player | LihFolk (measured) |
| Attackers per target | 2, with telegraph tokens | LihFolk (measured) |
| Unused Humanoid states | Disable (Climbing, Swimming, FallingDown, Ragdoll...) on the server | LihFolk/Docs |
| Movers | Create once at spawn and toggle `Enabled`. Never `Instance.new` per hit | Rule of thumb |
| Body updates | One `PreSimulation` loop over `active` NPCs only | Rule of thumb |
| Concurrent ragdolls | Cap (about 6 NPC ragdolls). Past the cap, play a knockdown clip instead | Rule of thumb |
| Ragdoll length | 1-2 s; dead NPCs: fade out or hand off to a client-only corpse | [[Ragdoll on R6]] |
| Animation | On clients for crowds; distance LOD | LihFolk |
| Pooling | Pool NPC models instead of destroy/clone on respawn waves | LihFolk/Docs |

Profile with the MicroProfiler before you rewrite anything. In the LihFolk reference project the bottleneck was replicating unanchored parts and running animations on the server, not the NPC logic itself. [LihFolk, DevForum agrees]

## Common mistakes
- No `SetNetworkOwner(nil)`: knockback looks different for each player, and an exploiter near the NPC can fling it or pin it.
- Locking ownership once, then ragdolling or welding the NPC and never re-asserting it.
- Calling `ApplyImpulse` from a client on a server-owned NPC: no effect. [Docs]
- Copying the player path (fire a remote at the victim) for NPCs: there is no client to receive it.
- Launching from `Running`: the Humanoid eats the pop.
- Leaving `FallingDown`/`Ragdoll` enabled: the NPC trips and gets up mid-juggle.
- `ChangeState(Physics)` with `GettingUp` still enabled: the ragdoll stands back up.
- AI `AlignPosition`, `MoveTo` or the waypoint loop still running during the stun.
- Resuming the old path after a knockback.
- Attack or telegraph tokens not returned when a stagger interrupts.
- Server-playing animations for dozens of mobs.
- Per-hit `Instance.new` of movers and `Debris` cleanup: garbage and leftover forces (the "NPC floats after knockback" threads).
- Timing gameplay from what a remote viewer sees of the NPC.

## Checklist
- [ ] Every combat NPC is locked to the server after spawn; re-asserted after ragdoll, grab and weld changes.
- [ ] `FallingDown`, `Ragdoll` and unused states disabled on the server at spawn.
- [ ] Airborne = `PlatformStand` + upright `AlignOrientation`; ragdoll = `Physics` + `GettingUp` disabled; every exit path restores both.
- [ ] Brain treats `StunUntil` as a global interrupt; halts paths and movers; computes a new path after.
- [ ] Juggle curves shared with players (same `vy0`, `gScale`, `t0`), applied through server `LinearVelocity`.
- [ ] Movers created once; one update loop; watchdog for stuck states.
- [ ] Animation plan chosen (server-played vs state attributes) per NPC tier.
- [ ] Ragdoll cap and duration set; profiled with 20+ NPCs in combat.
- [ ] Attacker-side feedback (hit-stop, VFX) covers the server round trip.

## Sources
- [Roblox docs: Network ownership](https://create.roblox.com/docs/physics/network-ownership) (server default, automatic assignment, anchored parts, `SetNetworkOwner(nil)` for gameplay-critical objects, choppiness warning)
- [Roblox docs: BasePart](https://create.roblox.com/docs/reference/engine/classes/BasePart) (`ApplyImpulse` must be called from a server Script on server-owned parts and does nothing from a client; `AssemblyLinearVelocity` same rule; `SetNetworkOwner`, `CanSetNetworkOwnership`)
- [Roblox docs: Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid) (`PlatformStand`, `EvaluateStateMachine`, `ChangeState` ownership, `SetStateEnabled` not replicated, `MoveTo` 8 s timeout, `AutoRotate`)
- [Roblox docs: LinearVelocity](https://create.roblox.com/docs/reference/engine/classes/LinearVelocity) (Line and Plane modes) · [AlignOrientation](https://create.roblox.com/docs/reference/engine/classes/AlignOrientation) · [AnimationController](https://create.roblox.com/docs/reference/engine/classes/AnimationController) · [Animator](https://create.roblox.com/docs/reference/engine/classes/Animator)
- DevForum: [LinearVelocity jitter on server-moved rigs](https://devforum.roblox.com/t/how-to-avoid-using-server-scripts-for-rigs-as-doing-this-makes-linear-velocity-jitter/2583215) · [Knockback difference between characters and NPCs](https://devforum.roblox.com/t/knockback-difference-between-characters-and-npcs/3168040) · [NPCs take knockback but players don't](https://devforum.roblox.com/t/npcs-take-knockback-but-player-characters-dont/3166677) · [NPC ragdoll floating in air](https://devforum.roblox.com/t/npc-ragdoll-floating-in-air/2883905) · [Humanoid tripping after ragdoll / repeated knockback](https://devforum.roblox.com/t/humanoid-tripping-upon-getting-up-from-ragdoll-even-with-tripfix-code-solution/3891736) · [Ragdoll knockback not smooth on clients (VectorForce vs ApplyImpulse)](https://devforum.roblox.com/t/ragdoll-knockback-doesnt-look-smooth-on-the-clients-view/1687494) · [Ragdolling enemy NPCs (downed system, ragdoll as a visual copy)](https://devforum.roblox.com/t/ragdolling-enemy-npcs-downed-system/2018436) · [How are NPCs in combat games handled](https://devforum.roblox.com/t/how-are-npcs-in-games-with-combat-normally-handled/3059277) · [Lightweight NPCs](https://devforum.roblox.com/t/lightweight-npcs/4224897) · [Reducing lag with many humanoids](https://devforum.roblox.com/t/methods-of-reducing-network-and-physics-lag-with-large-numbers-of-humanoids/371319)
- LihFolk Vault V2: Network Ownership; Replication and Ownership; Enemy and NPC Animation; Humanoid States and Animation; Ragdolls and Physics-Based Animation; Characters and Humanoids (section 7, NPC Humanoids); Mover Constraints and Physics Controllers; Behaviour Trees Utility AI and State Machines for NPCs; NPC AI and Behaviour; Physics Performance

Related: [[One Combat Path for Players and NPCs]] · [[Training Dummies for Combat Testing]] · [[Launchers and Air Combo System]] · [[Ground Slams Bounces and OTG]] · [[Stun Hitstun and Knockback]] · [[Ragdoll on R6]] · [[Combat Systems MOC]]
