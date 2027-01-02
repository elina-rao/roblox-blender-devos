---
tags: [combat, ragdoll, r6, physics, ballsocketconstraint, nocollisionconstraint, collision-groups, humanoid, motor6d, network-ownership, recovery]
source_confidence: medium (constraint semantics from Roblox docs; per-joint numbers and attachment layout from Quenty's open-source Nevermore ragdoll package and the LihFolk vault; axis-sign behaviour and all tuning is unverified until tested; code untested)
updated: 2026-11-05
---
# R6 Ragdoll Joint Limits and Setup

> [!tldr]
> - This extends [[Ragdoll on R6]] (the flow and the who-runs-what table) with **numbers and geometry**: a table of per-joint values, dedicated attachments placed for R6 limbs, the collision layout, and recovery.
> - **Semantics [Docs]:** with `LimitsEnabled`, Attachment1 can't tilt more than `UpperAngle` away from Attachment0, so the allowed region is a cone around Attachment0. **Twist** is the angle between the two attachments' **Y axes**, bounded by `TwistLowerAngle`/`TwistUpperAngle`. `Restitution` (0 to 1) is the bounce at the cone edge. `MaxFrictionTorque` resists rotation (how floppy the joint is).
> - **Copying Motor6D `C0`/`C1` into the attachments works but aims the cones oddly.** R6 motor frames are rotated 90° and the default hip pivot sits at the leg's outer top edge. Build **dedicated attachments** instead. Starting values, from Quenty's open-source R6 data: **Neck cone 30, twist ±40. Shoulders cone 110, twist ±85, with the cone axis pointing out of the torso. Hips cone 40, twist −5 to 80, used like a hinge.**
> - **Collision:** limbs need `CanCollide = true` while ragdolled. Add `NoCollisionConstraint`s for **Leg–Leg, Head–each Arm, and HumanoidRootPart–every limb**, but **keep Torso–Arm and Torso–Leg collisions on**: they stop limbs clipping into the slab torso, on top of the angle limits. Turn the HumanoidRootPart's collision off while ragdolled.
> - **Humanoid:** `RequiresNeck = false` and `BreakJointsOnDeath = false` at spawn. `ChangeState(Physics)` on the **owner**, with `GettingUp` disabled during the ragdoll. **Keep `RootJoint` enabled.** Recover by snapping the root upright on the owner and playing a face-up or face-down get-up clip whose first frame is the lying pose.

Labels: **[Docs]** · **[Quenty]** (open-source Nevermore ragdoll package, numbers read from its source) · **[LihFolk]** · **[DevForum]** · **[Rule of thumb]** · **[Unverified]**.

## 1. What the constraint actually limits [Docs]

| Property | Meaning | Ragdoll use |
|---|---|---|
| `LimitsEnabled` + `UpperAngle` | Max tilt of Attachment1 away from Attachment0: a cone around Attachment0 | Swing range of the limb |
| `TwistLimitsEnabled` + `TwistLowerAngle`/`TwistUpperAngle` | Angle between the attachments' Y axes, within these bounds | Roll about the cone axis. **Asymmetric bounds turn it into a hinge** (see Hips) |
| `MaxFrictionTorque` | Max friction torque keeping the attachments aligned (stiffness) | Small: limbs settle instead of swinging forever |
| `Restitution` | Elasticity at the `UpperAngle` limit, clamped 0 to 1 | 0 for bodies. Above 0 looks rubbery |
| `Radius` | Visualisation size only | n/a |

The class page doesn't give defaults or ranges for the angles. Turn on Studio's constraint visualiser (Model tab, Constraint Details) and **look at the cones** on a test rig before tuning. The LihFolk notes follow the IK guide's convention that the cone is centred on Attachment0's primary (X) axis. The class page itself only says "away from Attachment0". **[Docs + LihFolk; verify visually]**

## 2. R6 geometry you're placing attachments on

| Part | Size (studs) | Joint that drives it (in Torso unless noted) |
|---|---|---|
| Torso | 2 × 2 × 1 | `RootJoint` in HumanoidRootPart (keep enabled) |
| Head | 2 × 1 × 1 | `Neck` |
| Left/Right Arm | 1 × 2 × 1 | `Left Shoulder` / `Right Shoulder` |
| Left/Right Leg | 1 × 2 × 1 | `Left Hip` / `Right Hip` |

**Default R6 motor frames (check yours; imported rigs vary):** the shoulders' `C0` is about `(±1, 0.5, 0)` and the hips' `C0` about `(±1, −1, 0)`, each rotated ±90° about Y. The hip `C1` is about `(±0.5, 1, 0)` on the leg, so **the motor pivots at the leg's outer top edge**. That's fine for keyed walk cycles (pure pitch). In a ragdoll, though, the leg splays about its outer corner, and the 90° rotation puts the cone axis forward. That's why the earlier sketch in [[Ragdoll on R6]] (attachments = `C0`/`C1`, cone 70, twist ±30; replaced on 2026-11-05 by a pointer to this builder) gave arms that swing 70° fore and aft but only ±30° sideways. [Derived; verify on your rig]

## 3. Recommended attachment layout and limits

Layout and numbers from Quenty's R6 data **[Quenty]**, with our reading of how each joint behaves **[Unverified until visualised]**.

| Joint | Attachment0 (on Torso), position, axes | Attachment1 (on limb), position, axes | `UpperAngle` | Twist low / high | How it behaves |
|---|---|---|---|---|---|
| **Neck** | `(0, 1, 0)`, identity | Head `(0, −0.5, 0)`, identity | **30** | **−40 / 40** | Identity frames put the cone axis sideways (X), so **nodding is twist** (±40) and turning or side-tilting the head uses the cone (30). Tighter reads as "out cold", looser as "broken neck" [LihFolk] |
| **Right Shoulder** | `(1, 0.5, 0)`, X = out (+X), Y = up | Right Arm `(−0.5, 0.5, 0)`, X = down the arm (−Y), Y = +X | **110** | **−85 / 85** | The cone axis points **out of the torso**. Hanging down is 90° from it, inside 110. The only forbidden region is the 70° cone **pointing into the torso**, so the angle limit itself excludes most torso clipping |
| **Left Shoulder** | `(−1, 0.5, 0)`, X = out (−X), Y = up | Left Arm `(0.5, 0.5, 0)`, X = down the arm, Y = −X | **110** | **−85 / 85** | Mirror of the right |
| **Right Hip** | `(0.5, −1, 0)`, identity | Right Leg `(0, 1, 0)`, identity | **40** | **−5 / 80** | The pivot is at the **leg's top centre**. The cone axis is sideways, so the **forward/back swing is twist**: asymmetric bounds act like a hip hinge (one way about 80°, the other about 5°). The cone (40) limits splay and leg yaw. **Check the twist sign:** if legs fold backwards, swap to −80 / 5 |
| **Left Hip** | `(−0.5, −1, 0)`, identity | Left Leg `(0, 1, 0)`, identity | **40** | **−5 / 80** | Same as the right; check the sign separately |
| `RootJoint` | Keep the Motor6D enabled | | | | The HumanoidRootPart rides with the Torso as one body; the camera keeps its subject [LihFolk] |

Other properties: `Restitution = 0`. For `MaxFrictionTorque`, Quenty stores a friction value of 0.5 with a reference mass of 1.4 and reference gravity 196.2, which suggests the friction is scaled to part mass and gravity. **[Quenty; our reading]** Start at about 0.5 to 2 for R6 limbs and raise it until limbs settle within about 0.5 s of landing. [Rule of thumb]

### Alternative values for a "tighter" combat look [Rule of thumb]

| Joint | Cone | Twist | When |
|---|---|---|---|
| Neck | 20 | ±25 | Knock-gate bodies that lie for a long time (Deepwoken knocked state): less floppy, fewer weird head angles in clips |
| Shoulders | 95 | ±60 | Arms that stay near the body: less arm-through-floor on slopes |
| Hips | 30 | −5 / 70 | Fewer splits poses on landing |

## 4. Collision setup

| Pair or setting | Setting | Why |
|---|---|---|
| Left Leg – Right Leg | `NoCollisionConstraint` | They touch at the crotch; colliding causes jitter **[Quenty]** |
| Head – Left Arm, Head – Right Arm | `NoCollisionConstraint` | Shoulders sit next to the head **[Quenty]** |
| HumanoidRootPart – Head, arms, legs | `NoCollisionConstraint` | The HRP overlaps the Torso volume and would shove limbs **[Quenty]** |
| Torso – Arms, Torso – Legs | **Keep colliding** | Pivots are on the shared faces, so contact is surface-to-surface. The collision is a second guard against clipping into the slab, on top of the shoulder cone **[Quenty layout; our reading]** |
| Limbs `CanCollide` | `true` during the ragdoll, restored after | R6 limbs don't collide by default and fall through floors **[DevForum, LihFolk]** |
| HumanoidRootPart `CanCollide` | `false` during the ragdoll | Otherwise it props the body up and slides [LihFolk] |
| Collision group `RagdollLimb` (limbs only) | Not collidable with itself; collidable with `Default` (the map) | Stops pile-ups between ragdolls and cuts contact cost in 10-ragdoll team fights [LihFolk] |
| Ragdoll vs live players | Decide on purpose | Usually off: a body shouldn't block a dash ([[Combat Movement Tech]]) |
| Accessories | Handles `Massless`, `CanCollide` off | Big handles swing the body [LihFolk] |

APIs: `PhysicsService:RegisterCollisionGroup`, `PhysicsService:CollisionGroupSetCollidable`, `BasePart.CollisionGroup` (string). Register groups once on the server at startup. Group membership replicates. **[Docs]**

## 5. Builder and toggle (server, strict Luau, UNTESTED)

> [!warning] Untested sketch
> Not run in Studio. It is the builder [[Ragdoll on R6]] now defers to (that note's old `C0`/`C1` socket sketch was removed) and uses the same `Ragdolled` attribute contract, plus a `RagdollSeq` counter so a fast on→off can't be missed by the owner. Check every twist sign in the visualiser.

```lua
--!strict
-- ServerScriptService/Combat/R6RagdollRig.luau  (UNTESTED sketch)
local Players = game:GetService("Players")
local PhysicsService = game:GetService("PhysicsService")

type JointSpec = {
	motor: string,
	limb: string,
	cf0: CFrame,       -- Attachment0 on Torso
	cf1: CFrame,       -- Attachment1 on limb
	cone: number,
	twistLo: number,
	twistHi: number,
}

local function axes(pos: Vector3, x: Vector3, y: Vector3): CFrame
	return CFrame.fromMatrix(pos, x, y) -- Z = X cross Y
end

-- Layout and numbers after Quenty's Nevermore R6 data; verify twist signs with the visualiser.
local SPECS: { JointSpec } = {
	{ motor = "Neck", limb = "Head",
		cf0 = CFrame.new(0, 1, 0), cf1 = CFrame.new(0, -0.5, 0),
		cone = 30, twistLo = -40, twistHi = 40 },
	{ motor = "Right Shoulder", limb = "Right Arm",
		cf0 = axes(Vector3.new(1, 0.5, 0), Vector3.xAxis, Vector3.yAxis),
		cf1 = axes(Vector3.new(-0.5, 0.5, 0), -Vector3.yAxis, Vector3.xAxis),
		cone = 110, twistLo = -85, twistHi = 85 },
	{ motor = "Left Shoulder", limb = "Left Arm",
		cf0 = axes(Vector3.new(-1, 0.5, 0), -Vector3.xAxis, Vector3.yAxis),
		cf1 = axes(Vector3.new(0.5, 0.5, 0), -Vector3.yAxis, -Vector3.xAxis),
		cone = 110, twistLo = -85, twistHi = 85 },
	{ motor = "Right Hip", limb = "Right Leg",
		cf0 = CFrame.new(0.5, -1, 0), cf1 = CFrame.new(0, 1, 0),
		cone = 40, twistLo = -5, twistHi = 80 },
	{ motor = "Left Hip", limb = "Left Leg",
		cf0 = CFrame.new(-0.5, -1, 0), cf1 = CFrame.new(0, 1, 0),
		cone = 40, twistLo = -5, twistHi = 80 },
}

local NO_COLLIDE: { { string } } = {
	{ "Left Leg", "Right Leg" },
	{ "Head", "Left Arm" }, { "Head", "Right Arm" },
	{ "HumanoidRootPart", "Head" },
	{ "HumanoidRootPart", "Left Arm" }, { "HumanoidRootPart", "Right Arm" },
	{ "HumanoidRootPart", "Left Leg" }, { "HumanoidRootPart", "Right Leg" },
}

local LIMBS = { "Left Arm", "Right Arm", "Left Leg", "Right Leg", "Head" }
local GROUP = "RagdollLimb"

PhysicsService:RegisterCollisionGroup(GROUP)
PhysicsService:CollisionGroupSetCollidable(GROUP, GROUP, false)
PhysicsService:CollisionGroupSetCollidable(GROUP, "Default", true)

type Rig = {
	motors: { Motor6D },
	sockets: { BallSocketConstraint },
	limbs: { BasePart },
	root: BasePart,
}

local rigs: { [Model]: Rig } = {}
local R6RagdollRig = {}

function R6RagdollRig.build(character: Model): boolean
	if rigs[character] then
		return true
	end
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local torso = character:FindFirstChild("Torso")
	local root = character:FindFirstChild("HumanoidRootPart")
	if not (humanoid and torso and torso:IsA("BasePart") and root and root:IsA("BasePart")) then
		return false
	end
	humanoid.BreakJointsOnDeath = false
	humanoid.RequiresNeck = false

	local rig: Rig = { motors = {}, sockets = {}, limbs = {}, root = root }
	for _, spec in SPECS do
		local motor = torso:FindFirstChild(spec.motor)
		local limb = character:FindFirstChild(spec.limb)
		if not (motor and motor:IsA("Motor6D") and limb and limb:IsA("BasePart")) then
			warn(`R6RagdollRig: {character.Name} is missing {spec.motor} or {spec.limb}`)
			continue
		end
		local a0 = Instance.new("Attachment")
		a0.Name = `Rag0_{spec.motor}`
		a0.CFrame = spec.cf0
		a0.Parent = torso
		local a1 = Instance.new("Attachment")
		a1.Name = `Rag1_{spec.motor}`
		a1.CFrame = spec.cf1
		a1.Parent = limb

		local socket = Instance.new("BallSocketConstraint")
		socket.Name = `Rag_{spec.motor}`
		socket.Attachment0 = a0
		socket.Attachment1 = a1
		socket.LimitsEnabled = true
		socket.UpperAngle = spec.cone
		socket.TwistLimitsEnabled = true
		socket.TwistLowerAngle = spec.twistLo
		socket.TwistUpperAngle = spec.twistHi
		socket.Restitution = 0
		socket.MaxFrictionTorque = 1 -- tune: limbs should settle in about 0.5 s
		socket.Enabled = false
		socket.Parent = torso

		table.insert(rig.motors, motor)
		table.insert(rig.sockets, socket)
	end

	for _, pair in NO_COLLIDE do
		local p0 = character:FindFirstChild(pair[1])
		local p1 = character:FindFirstChild(pair[2])
		if p0 and p0:IsA("BasePart") and p1 and p1:IsA("BasePart") then
			local ncc = Instance.new("NoCollisionConstraint")
			ncc.Name = "RagNoCollide"
			ncc.Part0 = p0
			ncc.Part1 = p1
			ncc.Parent = p1
		end
	end

	for _, name in LIMBS do
		local part = character:FindFirstChild(name)
		if part and part:IsA("BasePart") then
			table.insert(rig.limbs, part)
		end
	end

	rigs[character] = rig
	character.Destroying:Once(function()
		rigs[character] = nil
	end)
	return true
end

function R6RagdollRig.set(character: Model, on: boolean)
	if not R6RagdollRig.build(character) then
		return
	end
	local rig = rigs[character]
	if (character:GetAttribute("Ragdolled") == true) == on then
		return
	end
	for _, m in rig.motors do
		m.Enabled = not on
	end
	for _, s in rig.sockets do
		s.Enabled = on
	end
	for _, limb in rig.limbs do
		if limb.Name ~= "Head" then
			limb.CanCollide = on -- R6 limbs don't collide by default
		end
		limb.CollisionGroup = if on then GROUP else "Default"
	end
	rig.root.CanCollide = not on

	-- The sequence number lets the owner tell "on then off" apart from "nothing happened".
	character:SetAttribute("RagdollSeq", ((character:GetAttribute("RagdollSeq") :: number?) or 0) + 1)
	character:SetAttribute("Ragdolled", on)

	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if humanoid and not Players:GetPlayerFromCharacter(character) then
		-- NPC: the server owns it, so it changes the state itself (see NPC Knockback Juggles and Ragdoll).
		humanoid:SetStateEnabled(Enum.HumanoidStateType.GettingUp, not on)
		humanoid:ChangeState(if on then Enum.HumanoidStateType.Physics else Enum.HumanoidStateType.GettingUp)
	end
end

return R6RagdollRig
```

The Head keeps its default collision (the Humanoid usually leaves the Head and Torso colliding) and only joins the group. If heads sink into floors in testing, set `CanCollide` on it explicitly as well. [Unverified]

## 6. Owner client: enter and recover (strict Luau, UNTESTED)

```lua
--!strict
-- StarterCharacterScripts/R6RagdollClient.client.luau  (UNTESTED sketch)
local Workspace = game:GetService("Workspace")

local character = script.Parent :: Model
local humanoid = character:WaitForChild("Humanoid") :: Humanoid
local animator = humanoid:WaitForChild("Animator") :: Animator
local root = character:WaitForChild("HumanoidRootPart") :: BasePart
local torso = character:WaitForChild("Torso") :: BasePart

local getUpFaceUp = animator:LoadAnimation(script:WaitForChild("GetUpFaceUp") :: Animation)
local getUpFaceDown = animator:LoadAnimation(script:WaitForChild("GetUpFaceDown") :: Animation)
getUpFaceUp.Priority = Enum.AnimationPriority.Action4
getUpFaceDown.Priority = Enum.AnimationPriority.Action4

local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude
rayParams.FilterDescendantsInstances = { character }

local R6_ROOT_HEIGHT = 3 -- R6 root centre stands about 3 studs above the floor
local MAX_LIMB_SPEED = 50 -- clamp carried momentum (LihFolk: 40 to 60 studs/s)

local function enter()
	for _, track in animator:GetPlayingAnimationTracks() do
		track:Stop(0.1)
	end
	humanoid:SetStateEnabled(Enum.HumanoidStateType.GettingUp, false)
	humanoid:ChangeState(Enum.HumanoidStateType.Physics)
	-- Optional momentum carry. The server has already disabled the motors, which replicated before
	-- this attribute. Clamp afterwards: at low frame rates the sampled velocity overshoots.
	local motors: { Motor6D } = {}
	for _, d in torso:GetChildren() do
		if d:IsA("Motor6D") and not d.Enabled then
			table.insert(motors, d)
		end
	end
	if #motors > 0 then
		animator:ApplyJointVelocities(motors)
		for _, m in motors do
			local p = m.Part1
			if p and p.AssemblyLinearVelocity.Magnitude > MAX_LIMB_SPEED then
				p.AssemblyLinearVelocity = p.AssemblyLinearVelocity.Unit * MAX_LIMB_SPEED
			end
		end
	end
end

local function recover()
	-- Motors are already re-enabled by the server, so the body is rigid again in its tumbled
	-- orientation. Snap the root upright over where the torso lies, then hide the snap with a
	-- get-up clip whose first frame is the lying pose on the matching side.
	local faceUp = torso.CFrame.LookVector.Y > 0 -- chest toward the sky
	local flatLook = torso.CFrame.UpVector * Vector3.new(1, 0, 1) -- head direction on the ground
	if flatLook.Magnitude < 1e-3 then
		flatLook = root.CFrame.LookVector * Vector3.new(1, 0, 1)
	end
	local hit = Workspace:Raycast(torso.Position + Vector3.new(0, 2, 0), Vector3.new(0, -8, 0), rayParams)
	local floorY = if hit then hit.Position.Y else torso.Position.Y - 1
	local standPos = Vector3.new(torso.Position.X, floorY + R6_ROOT_HEIGHT, torso.Position.Z)
	root.AssemblyLinearVelocity = Vector3.zero
	root.AssemblyAngularVelocity = Vector3.zero
	character:PivotTo(CFrame.lookAt(standPos, standPos + flatLook.Unit))

	humanoid:SetStateEnabled(Enum.HumanoidStateType.GettingUp, true)
	humanoid:ChangeState(Enum.HumanoidStateType.GettingUp)
	local clip = if faceUp then getUpFaceUp else getUpFaceDown
	clip:Play(0) -- fade 0: the clip's first frame is the lying pose
end

local lastSeq = 0
local function onChanged()
	local seq = (character:GetAttribute("RagdollSeq") :: number?) or 0
	if seq == lastSeq then
		return
	end
	local skipped = seq - lastSeq > 1
	lastSeq = seq
	if character:GetAttribute("Ragdolled") == true then
		enter()
	else
		if skipped then
			enter() -- on and off were batched together: still run the exit path cleanly
		end
		recover()
	end
end

character:GetAttributeChangedSignal("RagdollSeq"):Connect(onChanged)
onChanged()
```

Notes:
- **Root yaw:** the get-up clips must be authored lying **head-forward along the root's look direction** (the sketch faces the root toward where the head lies). Otherwise the body spins 90° or 180° on the first frame ([[Ragdoll and Get-up]], [[Knockdown Get-up and Wake-up Options]]).
- **Latency:** the server toggles the motors, so the owner sees the body go rigid about half a round trip before it receives the attribute. If that pop is visible, use the LihFolk production pattern: the **server decides, the owner client starts** the effect as soon as it's told, and the server mirrors. That means the client toggles its own motors and sockets locally first.
- **A smoother pop-free alternative:** capture each joint's lying `Transform` before re-enabling, then blend it into the clip over 0.2 to 0.3 s in `PreSimulation` (the LihFolk `holdInPlace` method). More code; do it only if the clip trick isn't enough.
- **Exploit surface:** the owner simulates its own ragdoll, so it controls where the body lands. On get-up, the server checks the position against the start position plus the maximum launch distance ([[Anti-Exploit for Combat]], [[Detecting Clients That Ignore Knockback]]). [LihFolk]

## Common mistakes
- Copying R6 `C0`/`C1` into the socket attachments and then wondering why arms only swing fore and aft and legs splay from the outer corner.
- Symmetric twist on hips: legs bend backwards like a bird's. Use asymmetric bounds and check the sign.
- `NoCollisionConstraint` on Torso–Arm: arms fold into the torso. Keep that pair colliding.
- Leaving HumanoidRootPart collision on: the body props up, slides or flings.
- Limbs left at `CanCollide = false`: arms and legs sink into the floor.
- `RagdollLimb` set not to collide with `Default`: the whole body falls through the map.
- Not checking the cones in the visualiser before tuning numbers.
- Re-enabling motors and calling `GettingUp` without snapping the root upright first: a hop, a spin, or a root under the floor.
- Clamping nothing after `ApplyJointVelocities`: limbs launch at low frame rates.

## Checklist
- [ ] Dedicated attachments per the layout table; cones checked in the visualiser on a live R6 avatar.
- [ ] Neck 30 / ±40, shoulders 110 / ±85 (cone axis out of the torso), hips 40 / −5..80 (sign verified per side).
- [ ] `Restitution` 0; `MaxFrictionTorque` tuned so limbs settle in about 0.5 s.
- [ ] NoCollide pairs: Leg–Leg, Head–Arms, HRP–limbs. Torso–limb collisions kept.
- [ ] Limbs collide during the ragdoll; HRP doesn't; `RagdollLimb` group collides with the map and not with itself.
- [ ] `RequiresNeck` and `BreakJointsOnDeath` false; `RootJoint` kept.
- [ ] Owner: Physics with `GettingUp` disabled; recovery snaps the root upright and plays a matching-side clip at fade 0.
- [ ] `RagdollSeq` (or a timestamp) so a fast on→off is never missed.
- [ ] Get-up position validated on the server.

## Sources
- [Roblox docs: BallSocketConstraint](https://create.roblox.com/docs/reference/engine/classes/BallSocketConstraint) (cone around Attachment0; twist between Y axes; Restitution 0 to 1 at the UpperAngle limit; MaxFrictionTorque as stiffness; Radius is visual)
- [Roblox docs: NoCollisionConstraint](https://create.roblox.com/docs/reference/engine/classes/NoCollisionConstraint) · [Collision filtering](https://create.roblox.com/docs/workspace/collisions) · [PhysicsService](https://create.roblox.com/docs/reference/engine/classes/PhysicsService)
- [Roblox docs: Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid) (RequiresNeck, BreakJointsOnDeath, ChangeState on the owner, SetStateEnabled not replicated) · [HumanoidStateType](https://create.roblox.com/docs/reference/engine/enums/HumanoidStateType) · [Motor6D](https://create.roblox.com/docs/reference/engine/classes/Motor6D) · [Animator (ApplyJointVelocities)](https://create.roblox.com/docs/reference/engine/classes/Animator)
- Quenty, NevermoreEngine `ragdoll` package (open source, GitHub): `RagdollMotorLimitData` (R6 neck 30 / −40..40, shoulders 110 / −85..85, hips 40 / −5..80, friction 0.5, reference mass 1.4, gravity 196.2), `RagdollAdditionalAttachmentUtils` (R6 attachment positions and axes), `RagdollCollisionUtils` (R6 no-collide pairs)
- DevForum: [How would I make a knockback ragdoll for a combat system](https://devforum.roblox.com/t/how-would-i-make-a-knockback-ragdoll-for-a-combat-system/2049791) (recommends Quenty's module; set Physics on the client) · [Ragdoll instantly kills player](https://devforum.roblox.com/t/ragdoll-instantly-kills-player/2892239) (R6 limbs don't collide by default) · [RagdollService](https://devforum.roblox.com/t/ragdollservice-all-in-one-high-quality-ragdoll-solution/4255978) (an R6/R15 ball-socket module) · [R6 ragdoll with knees](https://devforum.roblox.com/t/how-do-i-make-r6-ragdoll-with-knees/4212771)
- LihFolk Vault V2: Ragdolls and Physics-Based Animation (limits table, collisions, getting up, holdInPlace); Snippets - Ragdoll (who runs what, momentum clamp, exploit surface, production mistakes)

Related: [[Ragdoll on R6]] · [[Ragdoll Bugs and Fixes]] · [[Ragdoll and Get-up]] · [[NPC Knockback Juggles and Ragdoll]] · [[Death and Execution Animations]] · [[Combat Systems MOC]]
