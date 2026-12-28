---
title: Character Joints After the Avatar Joint Upgrade
date: 2026-12-28
tags: [engine, characters, animation, r15]
status: verified
---

# Character Joints After the Avatar Joint Upgrade

R15 characters now use `AnimationConstraint` and `BallSocketConstraint` joints instead of `Motor6D`. From **18 February 2027** every R15 game gets them, with no way to opt out. R6 and saved Motor6D rigs do not change.

## When it matters
Any script that aims the waist or head, makes ragdolls, attaches armour to joints, or searches for `Motor6D`. Notes and downloads from before December 2026 usually assume `Motor6D`.

## What to change

| Old | New |
|---|---|
| `d:IsA("Motor6D")` | also accept `AnimationConstraint` |
| `waist.C0 = ...` (now errors) | set `Transform` every `PreSimulation` on the client |
| swap joints for a ragdoll | `StarterPlayer.CharacterBreakJointsOnDeath = false`, then let the ball sockets hold |
| turn the head by hand | `IKControl` look-at |
| move a `RigAttachment` | never do this |

```lua
-- LocalScript: lean the upper body. Works on top of whatever animation plays.
local waist: AnimationConstraint? = nil
for _, d in character:GetDescendants() do
	if d.Name == "Waist" and d:IsA("AnimationConstraint") then waist = d end
end
RunService.PreSimulation:Connect(function()
	if waist and not animator.EvaluationThrottled then
		waist.Transform = CFrame.Angles(-pitch, 0, 0) * waist.Transform
	end
end)
```

Send the aim angle to other players as an attribute a few times per second. Do not send the CFrame.

## Common mistakes
- Setting `Transform` once. The animator overwrites it on the next frame.
- Replacing instead of multiplying, which cancels the running animation.
- Finding attachments by a fixed path. Use `FindFirstChild(name, true)`.

## How to test
Count the joints in play mode, then run the pose script and check that the head moves. **Tested 2026-12-28**: a fresh R15 character had 15 `AnimationConstraint` and 0 `Motor6D`; a 0.7 radian waist pose moved the head 1.45 studs. Ragdoll and `IKControl` were not tested here.

## References
- [Roblox best practices list](https://create.roblox.com/docs/best-practices.json) — official docs · joint upgrade entry dated 2026-12-01

See also: [[Animation Implementation in Luau]] · [[Characters Pets and Creatures]]

Links: [[Engine Guides MOC]] · [[00 Home]]
