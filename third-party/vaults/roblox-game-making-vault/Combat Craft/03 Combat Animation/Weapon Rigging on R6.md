---
tags: [combat-animation, weapons, rigging, motor6d, r6, tool, grip, luau, roblox-api]
source_confidence: medium-high (Motor6D, Tool and part properties are Roblox API; workflow from the DevForum tutorial, two tutorial videos and LihFolk field notes; the Luau below is untested)
updated: 2026-11-05
---
# Weapon Rigging on R6

> [!tldr]
> - To **animate a weapon**, connect it to the arm with a **Motor6D**, not a Weld. The stock Tool attaches with a Weld named `RightGrip`, and clips can't move a weld.
> - Standard layout: one root part in the weapon (`BodyAttach`), every other weapon part welded to it, and a Motor6D with `Part0 = Right Arm` and `Part1 = BodyAttach`. Animated sub-parts (a blade that unfolds, a chain) get their own Motor6Ds from `BodyAttach`.
> - **Names are the contract.** A KeyframeSequence names each Pose after the **part** the joint moves (`Part1`) and nests poses along the Part0 → Part1 tree (Roblox docs, Pose code samples), so the weapon's root name (`BodyAttach`) and the arm it hangs from must be identical in the animation rig and in the game, or the weapon keys silently do nothing. The vault's joint is the Motor6D **`WeaponGrip`** (Right Arm → `BodyAttach`); dual wield adds **`WeaponGripL`** (Left Arm → `BodyAttachL`).
> - **Sheathed state (default):** a client-made **cosmetic copy** of the weapon in the sheath on an unkeyed Torso Motor6D `SheathJoint`, swapped with the held weapon on the `Grab` / `Seat` markers. The `Part0` swap in `setDrawn` is the alternative, pending [[Studio Test Plan]] S2-16.
> - Make weapon parts `Massless`, unanchored, and `CanCollide`, `CanTouch` and `CanQuery` all false. Create the grip joint on the **server** so every client has it; play the clips on the owning client.
> - **One writer per joint.** If sway or clearance code writes the grip while a swing clip plays, the blade twists in the hand. Lock the grip during attacks.

Revised 2026-11-05: joint names fixed to `WeaponGrip` (Right Arm → `BodyAttach`) and, for the second blade of a dual pair, `WeaponGripL` (Left Arm → `BodyAttachL`); pose matching confirmed against the Roblox Pose docs (poses carry the part name, nested by hierarchy); one default sheathe method: the cosmetic sheath copy with `Grab` / `Seat` markers, with the `Part0` swap kept as the alternative until the Studio test ([[Styl Weapon Recipe Book]], inconsistencies 4, 5 and 14; [[Capes Hair and Sheaths - Setup Options]]).

Labels: **Docs** (Roblox API) · **Measured** · **Rule of thumb** · **Unverified**.

## 1. Why a Motor6D

| Joint | Clip can animate it? | Use |
|---|---|---|
| `Weld` / `RightGrip` (stock Tool) | No | Static hold only |
| `WeldConstraint` | No | Gluing weapon pieces to the root |
| `Motor6D` | Yes: the Animator writes its `Transform` | The hand-to-weapon joint and moving sub-parts |

A Motor6D places `Part1` so that `Part0.CFrame * C0 * Transform == Part1.CFrame * C1` **[Docs]**. `C0` and `C1` are the rest offsets (the grip). `Transform` is what animations write every frame. Code that sets `Transform` should do it in `RunService.PreSimulation`, after animations have been applied for the frame **[Docs, via LihFolk]**.

## 2. Authoring setup (Studio)

1. Build the weapon as a Model. Add a part named **`BodyAttach`** where the hand grips (the DevForum tutorial's convention). Make it the PrimaryPart.
2. Weld every static part to `BodyAttach` (WeldConstraints). Parts that must animate get a **Motor6D** from `BodyAttach` instead. A part with neither joint falls off at runtime.
3. Insert an R6 rig (Avatar tab, Rig Builder). Put the weapon model inside the rig.
4. Add a Motor6D named **`WeaponGrip`** under **Right Arm** with `Part0 = Right Arm`, `Part1 = BodyAttach`, and the same `C0` / `C1` the runtime uses (`RightGripAttachment.CFrame` and the weapon's `GripC1` attribute). Moon Animator's Easy Weld does the same with "parts animatable" and "join in place" (tutorial video).
5. Animate. The weapon shows up as its own track under Right Arm, so you can key the grip angle for wrist-like snaps. In the KeyframeSequence that track is a Pose named `BodyAttach` under the `Right Arm` pose. Key it on every key column: an unkeyed leaf joint is left out of the export.
6. Export with priority **Action** for swings (tutorial video). See [[Animation Priorities Blending and Layering in Roblox]].

**Hand-space convention (write it down once):** for example, blade along the grip attachment's −Z axis, edge toward its −X, grip point 20 to 28 % up from the pommel (LihFolk's reference used a 20 % grip for a 9.5-stud blade and 28 % as an auto rule). Every weapon in the class then shares clips.

**Where to attach:**
- **Right Arm**: the weapon follows the arm, which is right for swords, daggers and cestus-style fist weapons.
- **Torso**: the weapon moves freely and doesn't follow the arm (DevForum note). Good for two-handed polearms whose animation you key directly, but the hand appears to let go unless you pose the arms to match.
- **Left Arm**: off-hand dagger, shield, or the second blade of a dual pair. **Dual-wield exception:** the second weapon's root is **`BodyAttachL`** on a Motor6D **`WeaponGripL`** (Left Arm → `BodyAttachL`). Two roots both named `BodyAttach` would give two Poses with the same name, so the second root must differ ([[Daggers and Dual-wield]], [[Styl Weapon Recipe - Dagger]]).

## 3. Runtime: attaching the weapon (strict Luau, untested)

This version skips the Tool system entirely (custom equip through your combat framework), so there is no `RightGrip` weld and no default tool-hold arm pose to fight. If you do use Tools, set `Tool.RequiresHandle = false`, or destroy `RightGrip` when it appears (the stock Tool re-creates it on every equip).

```lua
--!strict
-- ServerScriptService/WeaponRig.server.luau   (UNTESTED sketch)
-- Clones a weapon model, joins it to the R6 Right Arm with a Motor6D named "WeaponGrip",
-- and can move it to a back "sheath" on the Torso. The server owns the joint so every client has it.
local ServerStorage = game:GetService("ServerStorage")

local WEAPONS = ServerStorage:WaitForChild("Weapons") :: Folder
local GRIP_NAME = "WeaponGrip"          -- must match nothing else in the rig
local ROOT_NAME = "BodyAttach"          -- must match the name used when animating
local DEFAULT_SHEATH = CFrame.new(0, 0, 0.6) * CFrame.Angles(0, 0, math.rad(45)) -- behind the Torso

local WeaponRig = {}

-- Make every part safe to carry, and weld any loose part to the root.
local function prepareModel(model: Model): BasePart
	local root = model:FindFirstChild(ROOT_NAME)
	assert(root and root:IsA("BasePart"), "weapon model needs a BasePart named " .. ROOT_NAME)

	-- Parts that are Part1 of a Motor6D animate on their own; don't weld them.
	local animated: { [BasePart]: boolean } = {}
	for _, d in model:GetDescendants() do
		if d:IsA("Motor6D") and d.Part1 then
			animated[d.Part1] = true
		end
	end

	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = false
			d.CanCollide = false
			d.CanTouch = false
			d.CanQuery = false -- hitbox queries must never hit your own weapon
			d.Massless = true
			if d ~= root and not animated[d] and not d:FindFirstChildWhichIsA("WeldConstraint") then
				local w = Instance.new("WeldConstraint")
				w.Part0 = root
				w.Part1 = d
				w.Parent = d
			end
		end
	end
	model.PrimaryPart = root
	return root
end

function WeaponRig.equip(character: Model, weaponName: string): Model?
	local arm = character:FindFirstChild("Right Arm")
	local template = WEAPONS:FindFirstChild(weaponName)
	if not (arm and arm:IsA("BasePart")) then return nil end
	if not (template and template:IsA("Model")) then return nil end

	WeaponRig.unequip(character)

	local model = template:Clone()
	local root = prepareModel(model)

	local gripAttachment = arm:FindFirstChild("RightGripAttachment")
	local c0 = if gripAttachment and gripAttachment:IsA("Attachment")
		then gripAttachment.CFrame
		else CFrame.new(0, -1, 0) -- bottom of the R6 arm
	local c1Attr = model:GetAttribute("GripC1") -- optional per-weapon grip offset (CFrame attribute)
	local c1 = if typeof(c1Attr) == "CFrame" then c1Attr else CFrame.identity

	-- Place it first so there is no one-frame pop from the template's stored position.
	model:PivotTo(arm.CFrame * c0 * c1:Inverse())
	model.Name = "EquippedWeapon"
	model.Parent = character -- inside the character, so attacker-exclusion filters cover it too

	local motor = Instance.new("Motor6D")
	motor.Name = GRIP_NAME
	motor.Part0 = arm
	motor.Part1 = root
	motor.C0 = c0
	motor.C1 = c1
	motor.Parent = arm

	character:SetAttribute("WeaponClass", model:GetAttribute("WeaponClass")) -- e.g. "Katana"
	return model
end

-- ALTERNATIVE sheathe route (unverified with clips, Studio Test Plan S2-16). The default is a client-made
-- cosmetic copy in the sheath, swapped on the Grab / Seat markers (see "Sheathed state" below the code).
-- Moves the weapon between hand and back. Don't play clips that key the weapon while sheathed.
function WeaponRig.setDrawn(character: Model, drawn: boolean)
	local motor = character:FindFirstChild(GRIP_NAME, true)
	local arm = character:FindFirstChild("Right Arm")
	local torso = character:FindFirstChild("Torso")
	local model = character:FindFirstChild("EquippedWeapon")
	if not (motor and motor:IsA("Motor6D")) then return end
	if not (arm and arm:IsA("BasePart") and torso and torso:IsA("BasePart")) then return end
	if not (model and model:IsA("Model")) then return end

	if drawn then
		local att = arm:FindFirstChild("RightGripAttachment")
		motor.Part0 = arm
		motor.C0 = if att and att:IsA("Attachment") then att.CFrame else CFrame.new(0, -1, 0)
		motor.Parent = arm
	else
		local sheathAttr = model:GetAttribute("SheathC0")
		motor.Part0 = torso
		motor.C0 = if typeof(sheathAttr) == "CFrame" then sheathAttr else DEFAULT_SHEATH
		motor.Parent = torso
	end
	motor.Transform = CFrame.identity -- clear any leftover pose from the last clip
end

function WeaponRig.unequip(character: Model)
	local old = character:FindFirstChild("EquippedWeapon")
	if old then old:Destroy() end
	local motor = character:FindFirstChild(GRIP_NAME, true)
	if motor then motor:Destroy() end
	character:SetAttribute("WeaponClass", nil)
end

return WeaponRig
```

Notes on the sketch:
- Call `equip` from your server-side combat service after validating that the player owns the weapon. Never take a weapon name from a remote without checking it against the player's inventory ([[Anti-Exploit for Combat]]).
- `setDrawn` swapping `Part0` to the Torso is **unverified** with clips that key the weapon ([[Studio Test Plan]] S2-16). It is the alternative, not the default; see "Sheathed state" below.
- Respawn cleans up automatically because everything lives inside the character.
- The DevForum tutorial also attaches on the client for zero-delay visuals. If you do that, don't let the server create a second motor; one joint per weapon.

**Sheathed state (default, rule of thumb).** The held weapon stays on `WeaponGrip` at all times. The carried look is a **cosmetic copy** of the weapon inside the sheath item from [[Capes Hair and Sheaths - Setup Options]] §4: each client builds it on an unkeyed Torso Motor6D `SheathJoint` (no clip keys it, so the Animator leaves it alone) from the outfit attribute. While sheathed, the held weapon is hidden and the copy shown. A draw clip shows the held weapon and hides the copy on its `Grab` marker; a sheathe clip does the reverse on `Seat`, and its `WeaponGrip` key on that frame lines the held blade up with the copy, so the swap doesn't pop. The server keeps the truth as a `WeaponDrawn` attribute set at the clip's data time; a client that misses the marker applies the attribute. Never key `SheathJoint`. The `Part0` swap above is the alternative if the Studio test shows clips behave with it ([[Styl Weapon Recipe Book]], weapon setup step 5).

## 4. Playing weapon clips

- Load swing animations on the character's `Animator` (in the Humanoid) from a LocalScript on the owning client. They replicate to others ([[Combat Animation Principles for R6]]).
- Weapon keys live in the same clip as the body: the `BodyAttach` pose under `Right Arm` (dual wield: `BodyAttachL` under `Left Arm`). No separate controller is needed for a rigid weapon.
- Weapons with their own moving parts (unfolding blades, rings) can play extra clips on an `AnimationController` + `Animator` inside the weapon model. LihFolk's reference used Action2 with a 0.06 s fade for those.
- **Never ship clips registered at runtime** with `KeyframeSequenceProvider:RegisterKeyframeSequence`. Those ids only load in Studio, so the weapon moves in testing and freezes live (LihFolk case study). Publish them as Animation assets.

## 5. The grip lock (LihFolk field note, measured)

A reference project ran a clearance spring on the sword grip to stop the blade clipping into the body. During swings the spring fought the clip and the blade **rotated inside the closed hand**. The fix:
1. From the moment an attack is accepted until its recovery ends, no procedural code writes the grip joint.
2. While locked, write `Transform = CFrame.identity` each frame, or leave it alone if the clip keys the weapon. Know which case each clip is.
3. Keep one constant hold tilt in `C0` for idle and attacks. Animate any angle change in the clip.
4. Fix clipping by moving the arm or torso, not the grip.

Test: play a swing at `AdjustSpeed(0.1)` and watch the hand. The blade should never rotate relative to the arm unless the clip says so.

## 6. Attachments every weapon should carry

| Attachment | On | Used by |
|---|---|---|
| `BladeBase`, `BladeTip` | Blade root and tip (or spearhead, scythe head) | Trail endpoints, per-frame raycast hitboxes, spark spawn points |
| `ImpactPoint` | Hammer face or blade sweet spot | Impact VFX origin |
| `SheathPoint` (optional) | Model root | Back or hip carry offset |

Name these consistently across every weapon of a class so one VFX template and one hitbox module serve them all ([[Weapon Trails and Impact VFX by Class]], [[Hitbox Design]]).

## Common mistakes
- Using the stock Tool weld and wondering why the blade won't animate.
- Different names in the animation rig and the game (`Handle` vs `BodyAttach`, or the motor under Torso in one and Right Arm in the other), so keys are silently ignored. Use `WeaponGrip` → `BodyAttach` everywhere (and `WeaponGripL` → `BodyAttachL` for a second blade).
- Anchored or collidable weapon parts that drag, fling or block the character.
- `CanQuery` left true, so your own hitbox hits your weapon.
- Weapon joint created only on the client, so other players see the weapon float or fall.
- Runtime-registered keyframe sequences in shipped code.
- Sway code writing the grip during attacks.

## Checklist
- [ ] Weapon has `BodyAttach`; all parts welded or motored to it.
- [ ] Motor6D `WeaponGrip` (`Right Arm → BodyAttach`; dual wield also `WeaponGripL`, `Left Arm → BodyAttachL`) in both the animation rig and the game, same names and `C0` / `C1`.
- [ ] Sheathed look is the client cosmetic copy on `SheathJoint`, swapped on `Grab` / `Seat`; no clip keys `SheathJoint`.
- [ ] Parts massless, unanchored, no collide, touch or query.
- [ ] Joint created on the server after inventory validation.
- [ ] Clips published, played on the owning client at Action.
- [ ] Grip locked during attacks; hold tilt constant in `C0`.
- [ ] `BladeBase` and `BladeTip` attachments on every blade.

## Related
[[Combat Animation MOC]] · [[Weapon Swing Arcs]] · [[Weapon Classes Overview]] · [[Swords and Katanas]] · [[Daggers and Dual-wield]] · [[Animation Priorities Blending and Layering in Roblox]] · [[Markers for Hitboxes and VFX]] · [[Hitbox Design]]

## Sources
- Roblox docs, Motor6D: https://create.roblox.com/docs/reference/engine/classes/Motor6D
- Roblox docs, Pose (code samples name each pose after the connected part and nest them with `AddSubPose`): https://create.roblox.com/docs/reference/engine/classes/Pose
- Roblox docs, Tool (RequiresHandle, Grip): https://create.roblox.com/docs/reference/engine/classes/Tool
- Roblox docs, BasePart (Massless, CanQuery, CanTouch): https://create.roblox.com/docs/reference/engine/classes/BasePart
- DevForum, "How to animate Tool Parts (Guns, Knifes etc.)" (BodyAttach, Motor6D vs Weld, Torso vs arm): https://devforum.roblox.com/t/how-to-animate-tool-parts-guns-knifes-etc/359484
- DevForum, "How to animate your tool using Motor6D": https://devforum.roblox.com/t/how-to-animate-your-tool-using-motor6d-fully-customizeable-idle-unsheathing-multiple-attacks-inspect-animations-and-sound-effects/3026706
- "How To EASILY Animate A Weapon | Roblox Studio" (welding to one root, Easy Weld to the Right Arm): https://www.youtube.com/watch?v=YyOAe0tRSWs
- "How to make WEAPON animations in ROBLOX STUDIO! [Moon Animator Tutorial]" (R6, Action priority, export): https://www.youtube.com/watch?v=UURYhAVph5g
- LihFolk Vault V2: "Custom Rigs - Weapons and Props", "Held Weapons on Motor6D - Locking the Grip During Attacks", "Weapon and Combat Animation"
