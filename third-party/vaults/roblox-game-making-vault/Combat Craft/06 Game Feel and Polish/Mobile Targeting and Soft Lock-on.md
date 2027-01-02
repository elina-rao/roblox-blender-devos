---
tags: [game-feel, targeting, lock-on, aim-assist, mobile, gamepad, roblox, pvp]
source_confidence: medium-low
updated: 2026-11-05
---
# Mobile Targeting and Soft Lock-on

> [!tldr]
> - Touch and pad players can't flick a camera like a mouse. Give them **soft facing**: when an attack, skill or dash starts, turn the character toward the best nearby target, capped in angle. Leave the camera alone.
> - Pick the target by **angle first, distance second**, with line of sight and a **sticky bonus** for the current target so it doesn't flicker between two players.
> - Scale assist by **active input** (`PreferredInput`): off for mouse, medium for pad, strongest for touch. The settings offer Off / Low / Standard. An optional hard lock-on lives on R3 or a touch toggle.
> - Brawl Stars' split is the cleanest model: **tap = auto-aim** at the nearest target, **drag = manual aim**. Use it for aimed skills on touch.
> - Assist is presentation and facing only. The server validates hits with the **same reach and angle rules for every device** and never reads a client "target".

## Assist forms, weakest to strongest

| Form | What it does | Use here |
|---|---|---|
| Generous hit volume | Server hitbox slightly bigger than the visual, same for all | Yes, everyone ([[Hitbox Design]]) |
| Soft facing on action | Character yaw snaps or turns toward the target at attack start, capped | **Core for touch and pad** |
| Dash relative to target | Sideways stick + Dash circles the target; back = away from it | Pad and touch; optional on PC |
| Camera friction or magnetism | Camera slows or drifts near a target | Light, pad only; it can feel like the game plays itself |
| Hard lock-on | Camera frames you and the target (see [[Combat Camera]]) | Opt-in toggle, breaks on range, LOS or death |
| Tap-to-auto-aim skills | Tap fires at the picked target; drag aims by hand | Touch, aimed skills |

Source for the ladder: LihFolk "Aim Assist and Generous Hitboxes" (friction and magnetism for controller and touch, scale by active input). Hard lock-on rules are in [[Combat Camera]].

## Reference patterns from mobile games

- **Brawl Stars** (wiki and guides): the attack joystick on the right fires an auto-aimed attack at the nearest damageable target when tapped, or aims by drag and fires on release. Dragging back to centre cancels an aimed super. Guides say auto-aim suits close range and manual aim suits long range and prediction.
- **Wild Rift** (settings guides, 2020–2025): target priority options include **closest** and **low health** (by percent or by absolute HP). "Target Lock Filtering" is off by default; a Riot developer explained that players sometimes want a specific minion. There is also "Force Attack Follow", which keeps chasing a locked target even when the player tries to retreat. Guides recommend turning it off, a reminder that assist must never override a retreat.
- **Lesson**: priority rules must be readable and switchable, assist must yield to explicit movement, and close-range melee is where auto-aim is most accepted.

## Target picker rules (rule of thumb)

| Parameter | Pad | Touch | Notes |
|---|---|---|---|
| Max range | 14 studs | 14 studs | A little past the longest melee reach |
| Cone (from camera look, flattened) | 50° | 70° | Touch players aim less precisely |
| Max facing snap per action | 60° | 90° | Beyond this, the swing goes where you face |
| Sticky bonus for current target | 25% score | 25% score | Hysteresis prevents flicker |
| Re-pick rate | 10–20 Hz | 10–20 Hz | Not every frame for every model |

- Score = angle / cone × 0.6 + distance / range × 0.4; lower wins. If the player is moving, also consider `Humanoid.MoveDirection` as the reference direction on touch, because the camera may point elsewhere.
- Exclude yourself, dead Humanoids, teammates and anything without line of sight (raycast from the root to the target's root).
- **Retreat wins**: if the stick points away from the target (dot product < -0.3) when the action starts, don't face the target.

## Sketch (strict Luau, UNTESTED)

> [!warning] Untested sketch
> Client-only presentation. Uses documented members: `Humanoid.MoveDirection`, `Humanoid.Health`, `Workspace:Raycast`, `RaycastParams`, `UserInputService.PreferredInput`, `CollectionService:GetTagged`. Not run in Studio.

```lua
--!strict
-- StarterPlayerScripts/Combat/SoftTarget.luau  (UNTESTED)
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

type Profile = { range: number, cone: number, maxSnap: number }

local PROFILES: { [Enum.PreferredInput]: Profile } = {
	[Enum.PreferredInput.Gamepad] = { range = 14, cone = 50, maxSnap = 60 },
	[Enum.PreferredInput.Touch] = { range = 14, cone = 70, maxSnap = 90 },
}
local STICKY = 0.75 -- current target's score is multiplied by this
local assistScale = 1 -- settings: 0 Off, 0.6 Low, 1 Standard

local player = Players.LocalPlayer
local current: Model? = nil

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude

local function rootOf(model: Model): BasePart?
	local r = model:FindFirstChild("HumanoidRootPart")
	return if r and r:IsA("BasePart") then r else nil
end

local function alive(model: Model): boolean
	local hum = model:FindFirstChildOfClass("Humanoid")
	return hum ~= nil and hum.Health > 0
end

local function candidates(): { Model }
	local list: { Model } = {}
	for _, p in Players:GetPlayers() do
		if p ~= player and p.Character then
			table.insert(list, p.Character)
		end
	end
	for _, inst in CollectionService:GetTagged("Targetable") do -- training dummies, NPCs
		if inst:IsA("Model") then
			table.insert(list, inst)
		end
	end
	return list
end

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

-- Returns the best target or nil. Call at ~15 Hz and at the moment an action starts.
local function pick(): Model?
	local profile = PROFILES[UserInputService.PreferredInput]
	local char = player.Character
	local myRoot = char and rootOf(char)
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if profile == nil or assistScale <= 0 or not (char and myRoot and hum) then
		current = nil
		return nil
	end
	local camera = Workspace.CurrentCamera
	local ref = flat(camera.CFrame.LookVector)
	if UserInputService.PreferredInput == Enum.PreferredInput.Touch and hum.MoveDirection.Magnitude > 0.5 then
		ref = flat(hum.MoveDirection) -- touch: where the thumb pushes beats where the camera looks
	end
	if ref.Magnitude < 1e-3 then
		return nil
	end
	ref = ref.Unit
	local cone = profile.cone * assistScale
	params.FilterDescendantsInstances = { char }

	local best: Model? = nil
	local bestScore = math.huge
	for _, model in candidates() do
		local root = rootOf(model)
		if root == nil or not alive(model) then
			continue
		end
		local offset = flat(root.Position - myRoot.Position)
		local dist = offset.Magnitude
		if dist < 0.5 or dist > profile.range then
			continue
		end
		local angle = math.deg(math.acos(math.clamp(ref:Dot(offset.Unit), -1, 1)))
		if angle > cone then
			continue
		end
		local hit = Workspace:Raycast(myRoot.Position, root.Position - myRoot.Position, params)
		if hit and not hit.Instance:IsDescendantOf(model) then
			continue -- no assist through walls
		end
		local score = (angle / cone) * 0.6 + (dist / profile.range) * 0.4
		if model == current then
			score *= STICKY
		end
		if score < bestScore then
			best, bestScore = model, score
		end
	end
	current = best
	return best
end

-- Call when M1, a skill or a dash starts. Turns the root's yaw toward the target, capped.
local function faceOnAction()
	local profile = PROFILES[UserInputService.PreferredInput]
	local char = player.Character
	local myRoot = char and rootOf(char)
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local target = pick()
	local targetRoot = target and rootOf(target)
	if not (profile and myRoot and hum and targetRoot) then
		return
	end
	local toTarget = flat(targetRoot.Position - myRoot.Position)
	if toTarget.Magnitude < 0.1 then
		return
	end
	local move = flat(hum.MoveDirection)
	if move.Magnitude > 0.5 and move.Unit:Dot(toTarget.Unit) < -0.3 then
		return -- retreat wins over assist
	end
	local look = myRoot.CFrame.LookVector
	local currentYaw = math.atan2(-look.X, -look.Z)
	local desiredYaw = math.atan2(-toTarget.X, -toTarget.Z)
	local delta = (desiredYaw - currentYaw + math.pi) % (2 * math.pi) - math.pi
	local cap = math.rad(profile.maxSnap * assistScale)
	local yaw = currentYaw + math.clamp(delta, -cap, cap)
	myRoot.CFrame = CFrame.new(myRoot.Position) * CFrame.Angles(0, yaw, 0)
end

return {
	pick = pick,
	faceOnAction = faceOnAction,
	current = function(): Model?
		return current
	end,
	setAssistScale = function(s: number)
		assistScale = math.clamp(s, 0, 1)
	end,
}
```

Notes:
- `CFrame.Angles(0, yaw, 0)` has look vector (-sin yaw, 0, -cos yaw), so `atan2(-x, -z)` recovers the yaw. Root CFrame writes replicate because the client owns its character. Under Server Authority this write belongs inside the predicted simulation instead; re-check against that guide ([[Cross-Device Combat Input Architecture]] flags).
- Show the picked target with a small ground ring or `Highlight` only while assist is active, so players can see why their swing turned ([[Screen Effects]]).
- Dash relative to target: build a basis from `toTarget` and map the stick so sideways means tangential. Keep the dash distance identical to the unassisted dash.

## Server rules (fairness)

- The server's hit check (reach, angle cone, LOS, rewind) is identical for all devices ([[Server Validation and Lag Compensation]]). Soft facing only changes where the character points, and an exploiter could do that anyway, so it adds no new attack surface.
- Never accept a client-sent target for damage, and never let assist extend reach.
- Log hit rate per input type in analytics. If touch hits more often than mouse at equal skill, the assist is too strong.

## Common mistakes

- Picking by distance only. The player swings at someone behind them instead of the person in front.
- No hysteresis: the target flips between two close enemies every frame and the character jitters.
- Assisting through walls or onto ragdolled or dead bodies.
- Assist that overrides a retreat (Wild Rift's "Force Attack Follow" problem).
- Snapping 180° instantly. It looks like an aimbot, and opponents read it as cheating.
- Turning on hard lock-on by default for pad and touch. It removes the camera skill and confuses group fights.
- Letting the server trust the assist target.

## Checklist

- [ ] Soft facing on action for pad and touch; off for mouse unless opted in.
- [ ] Angle-first scoring, LOS, alive check, sticky bonus, 10–20 Hz re-pick.
- [ ] Facing snap capped per input; retreat wins.
- [ ] Tap-to-auto-aim and drag-to-aim on touch for aimed skills.
- [ ] Off / Low / Standard setting; optional hard lock-on toggle.
- [ ] Server hit rules identical for all devices; hit rate per input logged.

## Sources

- LihFolk Vault V2: "Aim Assist and Generous Hitboxes" (assist ladder, scale by active input, LOS mandatory), "Camera Settings - FOV Shake Sensitivity and Shift-Lock"
- [Brawl Stars Wiki](https://brawlstars.fandom.com/wiki/Mega_Box) and Pocket Tactics guide via search summary (tap = auto-aim at nearest, drag = manual, drag to centre cancels)
- [ONE Esports: Target Lock Filtering in Wild Rift patch](https://www.oneesports.gg/wild-rift/target-lock-filtering-wild-rift-patch), [PlayerAssist: Wild Rift targeting priority](https://playerassist.com/league-legends-wild-rift-change-targeting-priority-target-lock-filtering/), [Upcomer: Wild Rift settings](https://upcomer.com/what-are-the-best-settings-in-league-of-legends-wild-rift) (priority modes, Riot dev quote on the default, Force Attack Follow)
- [Roblox docs: UserInputService](https://create.roblox.com/docs/reference/engine/classes/UserInputService) (`PreferredInput`)

Related: [[Combat Camera]] · [[Cross-Device Combat Input Architecture]] · [[Mobile Combat Button Layout]] · [[Combat Controls Accessibility and Device Fairness]] · [[Hitbox Design]] · [[Game Feel MOC]]
