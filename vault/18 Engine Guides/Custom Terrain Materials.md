---
title: Custom Terrain Materials
date: 2026-12-28
tags: [engine, terrain, materials]
status: verified
---

# Custom Terrain Materials

Terrain now has 62 editable material slots, so one place can have wet harbour rock, mountain rock and lichen rock at the same time.

## When to use it
A coast, a biome change, a burnt field. If one look for all rock is enough, just recolour the default material.

## By hand
1. Select `Workspace` and set **Expanded Terrain** to *Enabled*. The place restarts. Save first: a place that was never saved closes.
2. In the Terrain Editor's material picker press **+**. Pick a name, a base material and a colour or `MaterialVariant`.
3. Paint. Edit later in **Window → 3D → Terrain Material Manager**.

## By script
Slots 0 and 1 are air and water. 2 to 22 are the defaults. 23 to 63 are yours. `FillBlock` and `ReplaceMaterial` only know the defaults, so painting a custom slot goes through voxel channels:

```lua
local Paint = require(ReplicatedStorage.Shared.Kit.TerrainPaint)
local wetRock = Paint.newSlot(Enum.Material.Rock, Color3.fromRGB(70, 80, 85))
Paint.repaint(Vector3.new(-200, 0, -200), Vector3.new(0, 24, 0), Enum.Material.Rock, wetRock)
```

## The API
`Terrain:SetMaterialSlot(slot, baseMaterial, variantName, tint)` sets a slot, `GetMaterialSlot(slot)` reads it and `ResetMaterialSlot(slot)` clears it. `newSlot` above wraps the first two.

## Common mistakes
- Deleting a slot that is in use. That terrain turns bright purple until you repaint it.
- Writing a slot that was never set. It errors.
- Terrain thinner than 16 voxels with a small streaming radius: it can vanish on clients.
- Expecting friction from a `MaterialVariant`. Custom slots ignore its physical properties for now.

## How to test
Read the channel back with `ReadVoxelChannels`. **Tested 2026-12-28**: slot 23, 128 voxels repainted and read back. Slots work even when Expanded Terrain is off, but the editor then hides them.

## References
- [Custom terrain materials](https://create.roblox.com/docs/en-us/parts/custom-terrain-materials.md) — official docs · opened 2026-12-28

See also: [[Materials Textures and PBR]] · [[Environment and Map Design]]

Links: [[Engine Guides MOC]] · [[00 Home]]
