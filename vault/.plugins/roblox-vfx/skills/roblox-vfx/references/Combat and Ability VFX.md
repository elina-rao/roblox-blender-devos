---
title: Combat and Ability VFX
date: 2026-12-28
tags: [vfx]
status: untested
---

# Combat and Ability VFX

Every attack effect has three parts: anticipation, impact, fade. The effect must show where the attack really hits.

Code blocks marked `check: compile` were only compiled. Nothing here was run in Studio.

## When to use
Melee, projectiles, area abilities and damage feedback.

## Core rules
1. Warn before large damage (ground ring or charge glow). The warning matches the server hit area.
2. Impact is the brightest and shortest moment; debris and smoke fade after it.
3. Play on every client from a server message. The attacker may play their own at once.
4. Cap effects per player, and skip those far from the camera.

## Code: telegraph ring that matches the hit radius (client)
```luau
--!strict
-- check: compile
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")

local function telegraph(at: Vector3, radius: number, seconds: number)
	local ring = Instance.new("Part")
	ring.Shape = Enum.PartType.Cylinder
	ring.Anchored, ring.CanCollide, ring.CanQuery, ring.CanTouch, ring.CastShadow = true, false, false, false, false
	ring.Material = Enum.Material.Neon
	ring.Color = Color3.fromRGB(230, 80, 60)
	ring.Transparency = 0.7
	ring.Size = Vector3.new(0.1, radius * 2, radius * 2) -- a cylinder's axis is X
	ring.CFrame = CFrame.new(at) * CFrame.Angles(0, 0, math.pi / 2)
	ring.Parent = workspace
	TweenService:Create(ring, TweenInfo.new(seconds, Enum.EasingStyle.Linear), { Transparency = 0.2 }):Play()
	Debris:AddItem(ring, seconds)
end

return telegraph
```

## Common mistakes
- Effect smaller than the hitbox, so hits feel unfair.
- Effects made on the server, which adds delay and cost for everyone.
- Hit-stop that freezes physics or other players. Pause only the local animation.

## How to test
Stand on the edge of the ring and check that damage matches it. Run a fight with eight players using abilities on a phone.

## See also

[[AoE Telegraphs - Readable Ground Warnings]] · [[Slash VFX Recipes - Crescent and Ring]] · [[Replicating VFX - Server Validates, Clients Render]] · [[VFX Performance Budgets and Culling]] · [[Combat Systems]]

## Visual study

- [[Particles and Beams Visual Study]] — embedded reference images and short clips, with study prompts and attribution.

## Mentioned in

- [[00 Home]]
- [[Animation MOC]]
- [[Animation Principles for Roblox]]
- [[Combat and Ability Animations]]
- [[Combat and Impact Sounds]]
- [[The Strongest Battlegrounds]]
- [[VFX Fundamentals]]
- [[VFX Implementation in Luau]]
- [[VFX Packs and Marketplaces]]
- [[VFX of Top Games]]

Links: [[VFX MOC]] · [[00 Home]]
