---
tags: [combat-animation, weapons, two-handed, grip, r6, motor6d, posing, procedural, luau, roblox-api]
source_confidence: medium-low (R6 joint facts and CFrame members are Roblox API; posing advice is rule of thumb; IKControl on R6 is unverified; the Luau is untested)
updated: 2026-11-05
---
# Two-handed Grips on R6

> [!tldr]
> - R6 arms are **one rigid part each**, rotating only at the shoulder. There is no elbow or wrist, so the off hand can only **point at** the second grip. The hand (bottom of the arm) reaches about **1.6 studs** from the shoulder pivot (Derived from the default R6 joint offsets; print it on your rig).
> - Hide the gap in four layers: **design** the grip spacing so the off-hand grip sits on the off arm's reach sphere in key poses; **pose** contact frames exactly; **release** the off hand during fast swings (a natural regrip); and **dress** the haft (wraps, guards) so small offsets read as holding.
> - Optional procedural fix: in `PreSimulation`, rotate the Left Shoulder's `Transform` so the arm points at an `OffhandGrip` attachment on the weapon, computed entirely in Torso space from joint data. Blend it with a weight so clips can release the hand.
> - `IKControl` is built for multi-segment chains. Whether it does anything useful on an R6 one-part arm is **undocumented**; test before relying on it.
> - Tolerances (rule of thumb): gap ≤ 0.2 studs on contact frames and holds, ≤ 0.5 studs on in-betweens, judged from the **default gameplay camera distance**, not the animation editor close-up.

Labels: **Docs** · **Derived** · **Rule of thumb** · **Unverified**.

## 1. Why the gap happens
- R6 has six body parts. Each arm is 1×2×1 studs and joins the Torso with one Motor6D (`Left Shoulder`, `Right Shoulder`). The joint can rotate any way, but the arm can't bend, so the hand position is fixed relative to the arm.
- With the weapon on the **Right Arm** ([[Weapon Rigging on R6]]), every right-arm rotation swings the weapon's second grip through space. The left hand can only land on it when the second grip happens to be about 1.6 studs from the left shoulder pivot and in the direction the arm points.
- R15's elbows and IK solve this; R6 can't, so it's an art and data problem first.

## 2. Hiding it (rule of thumb)

### Design the weapon to fit
- **Grip spacing:** keep the two grip points 0.6 to 1.2 studs apart along the haft. Wider grips (spear, scythe) look right but are harder to reach; put the off-hand grip **where the reach sphere crosses the haft in the stance pose**, then keep that pose family.
- **Reach sphere check:** in the stance and every contact pose, the off-hand grip point should be about 1.4 to 1.8 studs from the Left Shoulder pivot. If it is much closer, the arm pierces the haft; much farther, the hand floats.
- **Dress the haft:** a cloth wrap, a leather band or a thick grip section at the off-hand spot. A 0.2-stud offset into a thick wrap reads as "holding"; the same offset on a thin pole reads as a gap.
- **Attach point choice:** Right Arm attach (the weapon follows the right arm, the left arm points) is simplest. Torso attach lets you key the weapon freely and pose both arms to it, but both hands then appear to float unless both are posed exactly ([[Weapon Rigging on R6]]).

### Pose for it
- Key the **contact frames first**: stance, wind-up hold, impact, end hold. Get the off hand within 0.2 studs on each, from the front and side views.
- **Line of action through the hands:** in two-handed swings the shoulders turn as a unit (RootJoint yaw); both arms stay roughly parallel to the haft. That keeps the second grip inside the left arm's reach for most of the arc ([[Posing and Silhouette on R6]]).
- **Release and regrip:** on fast horizontal sweeps and spins, let the off hand come off the haft for 4 to 10 frames and swing out for balance, then regrip on the recovery hold. Greatsword and scythe swings with a one-handed extension look natural and remove the hardest frames.
- **Fast frames are forgiving:** at 60 fps, a gap that lasts 2 to 3 frames during a smear or trail is invisible. Spend time on holds.
- Authoring-time IK in the animator (Moon or Styl) helps you place the arm, but the result is still a shoulder rotation; check it in game ([[Styl Posing, IK and Welds]]).

### Check it
- Play at `AdjustSpeed(0.25)` from the gameplay camera and screenshot holds. Check the mirrored stance if you allow left-handed variants.
- Check from the **back three-quarter** view too: Deepwoken-style cameras sit behind the shoulder, where a gap on the far side is hidden but a pierced haft is obvious.

## 3. Procedural arm-point correction (strict Luau, untested)

Rotates the Left Shoulder so the left hand points at an `OffhandGrip` attachment placed on the haft. It works on top of the playing clip, with a weight per character (0 = pure clip, 1 = full correction), so a clip can release the hand by tweening the weight down.

```lua
--!strict
-- StarterPlayer/StarterPlayerScripts/OffhandAim.client.luau   (UNTESTED sketch)
-- Runs on every client for every visible character with a two-handed weapon. Cosmetic only.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local GRIP_MOTOR = "WeaponGrip"            -- Right Arm -> BodyAttach, see Weapon Rigging on R6
local OFFHAND_ATT = "OffhandGrip"          -- Attachment inside BodyAttach at the off-hand spot
local HAND_LOCAL = Vector3.new(0, -1, 0)   -- bottom centre of the R6 Left Arm, in arm space
local WEIGHT_ATTR = "TwoHandWeight"        -- number 0..1 on the character; default 1

type Rig = { ls: Motor6D, rs: Motor6D, grip: Motor6D, att: Attachment }
local cache: { [Model]: Rig } = {}

local function collect(char: Model): Rig?
	local torso = char:FindFirstChild("Torso")
	local arm = char:FindFirstChild("Right Arm")
	if not (torso and arm) then return nil end
	local ls = torso:FindFirstChild("Left Shoulder")
	local rs = torso:FindFirstChild("Right Shoulder")
	local grip = arm:FindFirstChild(GRIP_MOTOR)
	if not (ls and ls:IsA("Motor6D") and rs and rs:IsA("Motor6D") and grip and grip:IsA("Motor6D")) then
		return nil
	end
	local body = grip.Part1
	local att = body and body:FindFirstChild(OFFHAND_ATT)
	if not (att and att:IsA("Attachment")) then return nil end
	return { ls = ls, rs = rs, grip = grip, att = att }
end

-- Motor6D rule (Docs): Part0.CFrame * C0 * Transform == Part1.CFrame * C1.
-- Everything below is in Torso space and built from joint data, so no part CFrame is read
-- (part CFrames read in PreSimulation can be a frame behind).
local function solve(r: Rig, weight: number)
	local rightArm = r.rs.C0 * r.rs.Transform * r.rs.C1:Inverse()
	local weapon = rightArm * r.grip.C0 * r.grip.Transform * r.grip.C1:Inverse()
	local gripPos = (weapon * r.att.CFrame).Position

	local want = r.ls.C0:PointToObjectSpace(gripPos)   -- the grip, seen from the shoulder joint
	local have = r.ls.C1:Inverse() * HAND_LOCAL        -- the hand, seen from the joint at rest
	if want.Magnitude < 1e-3 or have.Magnitude < 1e-3 then return end

	local aim = CFrame.fromRotationBetweenVectors(have.Unit, want.Unit)
	r.ls.Transform = r.ls.Transform:Lerp(aim, math.clamp(weight, 0, 1))
end

-- PreSimulation runs after animations write Transform for the frame (Docs, via LihFolk).
RunService.PreSimulation:Connect(function()
	for _, player in Players:GetPlayers() do
		local char = player.Character
		if char and char:GetAttribute("TwoHanded") == true then
			local r = cache[char]
			if not r or not r.grip.Parent or not r.att.Parent then
				r = collect(char)
				cache[char] = r
			end
			if r then
				local w = char:GetAttribute(WEIGHT_ATTR)
				solve(r, if typeof(w) == "number" then w else 1)
			end
		elseif char then
			cache[char] = nil
		end
	end
end)

Players.PlayerRemoving:Connect(function(p: Player)
	if p.Character then cache[p.Character] = nil end
end)
```

Notes:
- `CFrame.fromRotationBetweenVectors(from, to)` and `CFrame:PointToObjectSpace` are listed in the CFrame docs (checked 2026-11-05).
- The correction **points** the arm; it can't change its length. If the grip sits closer or farther than about 1.6 studs from the pivot, the hand pierces or floats along the arm's line. Fix that in the weapon design (section 2).
- It discards the clip's roll around the arm's own axis. On R6 that roll is barely visible.
- **One writer per joint:** this writes the Left Shoulder only. Don't run other procedural code (sway, look-at) on the same joint, and lower the weight to 0 for clips that release the off hand. Drive the weight from the client that plays the clip (a marker that tweens the attribute), never from the server per frame.
- Skip far or off-screen characters for cost (distance check on the root before `solve`).
- The server never needs this: it's presentation.
- `IKControl` alternative: set `ChainRoot` and `EndEffector` on the Left Arm and a target attachment. The docs describe chains between parts; whether a single R6 arm segment solves usefully is undocumented (Unverified). The LihFolk IKControl reference warns that `Weight = 0` doesn't disable a control and that toggling `Enabled` pops the limb.

## Common mistakes
- Judging grips in the animation editor close-up instead of from the gameplay camera.
- Grip spacing chosen for realism (spear hands 2 studs apart) that no R6 pose can reach.
- Keeping both hands locked through spins, which forces torso contortions; release and regrip instead.
- A procedural correction that also runs while a clip deliberately lets go, so the arm snaps back to the haft mid-flourish.
- Reading `Part.CFrame` for the weapon in `PreSimulation`, so the correction lags a frame behind fast swings.
- Two scripts writing the Left Shoulder (correction plus sway).

## Checklist
- [ ] Off-hand grip on the reach sphere (1.4 to 1.8 studs from the Left Shoulder pivot) in stance and contact poses.
- [ ] Grip spacing 0.6 to 1.2 studs; haft dressed at the off-hand spot.
- [ ] Contact frames and holds within 0.2 studs from front and side.
- [ ] Release-and-regrip planned for sweeps and spins.
- [ ] `OffhandGrip` attachment on every two-handed weapon (same name across the class).
- [ ] If using the correction: weight attribute driven by clip markers on the owning client; only one writer on the Left Shoulder.

## Related
[[Combat Animation MOC]] · [[Weapon Rigging on R6]] · [[Spears Polearms and Scythes]] · [[Greatswords and Heavy Weapons]] · [[Scythe Move Sets]] · [[Ranged Weapons in Melee Games]] · [[Posing and Silhouette on R6]] · [[Combat Animation Principles for R6]] · [[Styl Posing, IK and Welds]] · [[Styl Rigs and R6 Setup]]

## Sources
- Roblox docs: [Motor6D](https://create.roblox.com/docs/reference/engine/classes/Motor6D) (C0, C1, Transform relation), [CFrame](https://create.roblox.com/docs/reference/engine/datatypes/CFrame) (fromRotationBetweenVectors, PointToObjectSpace; checked 2026-11-05), [RunService.PreSimulation](https://create.roblox.com/docs/reference/engine/classes/RunService), [IKControl](https://create.roblox.com/docs/reference/engine/classes/IKControl)
- LihFolk Vault V2: "IKControl Reference" (Weight vs Enabled, chain rules), "Snippets - IK" (one-frame-behind warning for part reads in PreSimulation), "Held Weapons on Motor6D - Locking the Grip During Attacks", "Custom Rigs - Weapons and Props" (scythe grip QA case)
- Existing vault notes: [[Weapon Rigging on R6]], [[Spears Polearms and Scythes]]
