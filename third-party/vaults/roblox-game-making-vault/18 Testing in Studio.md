---
tags: [roblox, testing]
---
# Testing in Studio

## One change, one look, one console check
Change one thing. Play it. Read the Output window. Then change the next. Five changes at once means five suspects.

## The ways to test
| Mode | Good for |
|---|---|
| Play | Your own controls and feel |
| Run | The world without a player |
| Server & Clients | Two or more players on one computer |
| Device Simulator | Phone and tablet screens |
| Network Simulator | Delay, jitter and lost packets |
| Team Test | Friends in the unpublished game |
| Private published place | Saving, purchases, teleports, real phones |

[Studio testing modes](https://create.roblox.com/docs/studio/testing-modes)

Two players is the test most people skip and the one that finds the most. Do it before you build on top of a system.

## Reaching rare moments
You can't wait an hour for the third boss stage. Add test switches that only work in Studio:

```luau
-- syntax-check
local RunService = game:GetService("RunService")

if RunService:IsStudio() then
	workspace:GetAttributeChangedSignal("TestStage"):Connect(function()
		local stage = workspace:GetAttribute("TestStage")
		-- jump the boss to this stage
	end)
end
```

Keep them in one script, and make removing it a line on the [[22 Release Checklist]]. The same goes for "infinite health" and free currency.

## Test without Studio
Rules that are only maths don't need Roblox: damage, drops, prices, save upgrades. Put them in modules that take plain values, and run them with a tool such as [Lune](https://lune-org.github.io/docs). You can check hundreds of cases in a second.

Then **break the code on purpose**. If your tests still pass, they weren't testing it.

## Be careful with what a test proves
- A script pressing buttons proves the code runs, not that it's fun.
- Playing with infinite health proves nothing about difficulty.
- Teleporting a character by script can leave it in odd poses a real player never sees.
- `require` from the command bar can give you a **separate copy** of a module, so you may be looking at different data from the running game.
- Old pictures get cached. Make sure you're looking at the new one.

## Write down what you didn't test
Keep a short list: "not tested: phones, two players, saving". It's more useful than "should work", and it tells you what to do next. Use the [[Playtest Log]].

## Watching someone else play
1. Say nothing.
2. Note where they stop, look around or press the wrong thing.
3. Afterwards ask what they thought the goal was.

Fix what they **did**, before what they suggested.

Next: [[19 Pitfalls and Fixes]]
