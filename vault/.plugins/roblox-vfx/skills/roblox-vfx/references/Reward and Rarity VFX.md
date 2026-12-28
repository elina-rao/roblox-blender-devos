---
title: Reward and Rarity VFX
date: 2026-12-28
tags: [vfx]
status: untested
---

# Reward and Rarity VFX

A reward effect tells the player how good the result was before they read it. One ladder of strength, used everywhere.

Code blocks marked `check: compile` were only compiled. Nothing here was run in Studio.

## When to use
Coins, level-ups, hatches, chest openings and finished missions.

## Rarity ladder

| Tier | Add |
|---|---|
| Common | small sparkle, short sound |
| Rare | colour ring, more particles |
| Epic | light beam or aura, camera nudge |
| Legendary and above | pause before the reveal, beam, screen flash, its own sound |

Do not give colour alone the meaning: add shape, text and sound for colour-blind players.

## Code: one burst, cleaned up (client)
```luau
--!strict
-- check: compile
local Debris = game:GetService("Debris")

local COUNT = { common = 8, rare = 20, epic = 40, legendary = 80 }

local function burst(template: ParticleEmitter, at: BasePart, tier: string)
	local attachment = Instance.new("Attachment")
	attachment.Parent = at
	local emitter = template:Clone()
	emitter.Enabled = false
	emitter.Parent = attachment
	emitter:Emit((COUNT :: any)[tier] or COUNT.common)
	Debris:AddItem(attachment, emitter.Lifetime.Max + 0.5)
end

return burst
```

## Common mistakes
- Every reward is loud, so the rare one feels the same.
- Effects that hide the item being revealed.
- Flashing the screen several times a second. Respect `GuiService.ReducedMotionEnabled`.
- Leaving enabled emitters behind after the reveal.

## How to test
Play every tier side by side without reading the text: can you rank them? Test ten rewards at once on a phone.

## See also

[[VFX Design Playbook]] · [[Particle Emitters In Depth]] · [[Collectible Pickup FX - Idle Glint, Magnet Pull and Collect Pop]] · [[UI Animation and Juice]] · [[Pet Egg and Gacha Systems]]

## Mentioned in

- [[Characters Pets and Creatures]]
- [[Notifications Popups and Rewards]]
- [[Pet Simulator 99]]
- [[SFX of Top Games]]
- [[Sols RNG]]
- [[UI Animation and Juice]]
- [[UI MOC]]
- [[UI Sounds]]
- [[VFX Fundamentals]]
- [[VFX Implementation in Luau]]
- [[VFX Packs and Marketplaces]]
- [[VFX of Top Games]]

Links: [[VFX MOC]] · [[00 Home]]
