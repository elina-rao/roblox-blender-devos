---
tags: [roblox, animation, code]
---
# Animation in Code

You can play uploaded animations, move joints from code, or mix them.

| Use | When |
|---|---|
| Uploaded animation | Dances, emotes, detailed acting |
| Joints from code | Aiming, leaning, breathing, footwork that matches speed |
| Both | Most action games |

## Joints today
- R6 characters use `Motor6D` joints.
- R15 avatars are moving to `AnimationConstraint` joints. Roblox says this will be on for **all R15 games on 18 February 2027** ([announcement](https://devforum.roblox.com/t/action-required-avatar-joint-upgrade-on-february-18/5011479)). Code that searches for `Motor6D` or edits `C0` and `C1` on R15 characters will break.
- Changing `Transform` works on both and is what Roblox recommends.

## Write joints at the right moment
Write `Transform` in `RunService.PreSimulation`. Earlier than that, a playing Animator overwrites you ([scheduler docs](https://create.roblox.com/docs/performance-optimization/microprofiler/task-scheduler)).

```luau
-- syntax-check
local RunService = game:GetService("RunService")

-- Works for R6 (Motor6D) and upgraded R15 (AnimationConstraint)
local function findJoint(character: Model, name: string): any
	for _, d in character:GetDescendants() do
		if d.Name == name and (d:IsA("Motor6D") or d:IsA("AnimationConstraint")) then
			return d
		end
	end
	return nil
end

local function leanInto(character: Model, getLean: () -> number): RBXScriptConnection?
	local waist = findJoint(character, "Waist") or findJoint(character, "RootJoint")
	if not waist then
		return nil
	end
	return RunService.PreSimulation:Connect(function()
		-- multiply, so the playing animation is kept underneath
		waist.Transform *= CFrame.Angles(0, 0, getLean())
	end)
end
```

Multiplying only works if something resets the joint each frame, such as a playing animation. With no Animator running, **set** `Transform` instead, or the lean adds up forever.

## One owner for the joints
Two scripts writing the same joint means the last one wins, and which one is last can change. Have one script that builds the pose in layers:
1. Base: idle, walk or run
2. Action: attack, block, hurt
3. Small extras: breathing, look direction, lean

## Smooth at any frame rate
`value += (goal - value) * 0.2` runs faster at 120 fps than at 30. Use time instead:

```luau
-- logic-test: ease
local Ease = {}

-- speed: bigger is snappier. Same result at any frame rate.
function Ease.toward(value: number, goal: number, speed: number, dt: number): number
	return goal + (value - goal) * math.exp(-speed * dt)
end

return Ease
```

Test at 30, 60 and 120 fps.

## Footwork
- Drive the step cycle by **distance travelled**, not by time. Then planted feet stay planted.
- Point the legs where the body is actually moving, and turn the chest where the player aims.
- Walking backwards should run the cycle backwards.
- Keep the step position when changing from walk to run, or the feet pop.
- While attacking on the move, let the legs keep walking and use the attack for the upper body only.

## Seeing other players
Send **what** is happening and **when** it started, not every joint. Each client plays the move itself. Use `workspace:GetServerTimeNow()` so late arrivals can start partway through.

## Notes on rigs
- **R6** has no elbows or knees. Move the torso to make an arm swing look good. An R6 hand is a block, so put a weapon's guard outside the fist or it disappears.
- **R15** bends properly, and most free tools make R15 clips only.
- For meshes with bones, setting `Bone.Transform` from code was cleared each frame in our test, and setting `Bone.CFrame` held. Try both on your rig.
- Turn off the default `Animate` script if you replace movement completely.
- An R6 raise that looks right on paper can go the wrong way in the game, because left and right joints are mirrored. Test each sign once and write it down.

Next: [[11 Attack Animation]]
