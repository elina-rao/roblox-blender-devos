---
title: Drag Detectors Levers and Valves
date: 2026-12-28
tags: [engine, input, interaction]
status: verified
---

# Drag Detectors Levers and Valves

`DragDetector` lets a player grab and move a 3D object with mouse, touch, gamepad or VR, without input code.

## When to use it
Throttle levers, hydrant valves, hatches, sliding doors, a stretcher rail. For press-once actions use a `ProximityPrompt`.

## How
Put the detector in the part. Pick how it moves:

| Style | Use |
|---|---|
| `TranslateLine` | drawer, sliding door |
| `TranslatePlane` | crate on a floor |
| `RotateAxis` | lever, valve, wheel |
| `TranslateViewPlane` | free inspection |

```lua
local Lever = require(ReplicatedStorage.Shared.Kit.Lever)
Lever.new(hydrant.Valve, 90, function(player, open) -- open is 0 to 1, on the server
	if canUseHydrant(player) then hydrant:SetAttribute("Flow", open) end
end)
```

With `RunLocally = false` the server moves the part and everyone sees it. For a private puzzle set it to true and send only the result, which the server checks.

## Common mistakes
- No `MinDragAngle` and `MaxDragAngle`: the lever spins round and round.
- `ResponseStyle.Physical` on an anchored part. Use `Geometric` for anchored parts.
- Trusting the lever for permission. Check job and distance in the callback.

## How to test
Drag it with a mouse, then in the Device Emulator with touch, then with a gamepad. **Tested 2026-12-28**: the module builds without errors. A person has not dragged it yet.

## References
- [3D drag detectors](https://create.roblox.com/docs/en-us/ui/3D-drag-detectors.md) — official docs · opened 2026-12-28

See also: [[EMS and Fire Systems]]

Links: [[Engine Guides MOC]] · [[00 Home]]
