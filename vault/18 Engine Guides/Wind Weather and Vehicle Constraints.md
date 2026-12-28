---
title: Wind Weather and Vehicle Constraints
date: 2026-12-28
tags: [engine, weather, physics]
status: researched
---

# Wind Weather and Vehicle Constraints

One wind value should move everything: grass, clouds, smoke, flags, waves and boats. This note also says which constraint to pick for vehicle parts.

## One wind

```lua
-- Server: weather is three attributes. Clients draw from them, boats and waves read them.
local FORCE_TO_MS = { 0, 1, 2.5, 4.4, 6.7, 9.4, 12.3, 15.5, 19, 22.6, 26.4, 30.5, 34 } -- middle of each step
local function setWind(force: number, angle: number)
	force = math.clamp(math.round(force), 0, 12)
	local speed = FORCE_TO_MS[force + 1] / 0.28 -- metres to studs
	workspace:SetAttribute("WindForce", force)
	workspace:SetAttribute("WindAngle", angle)
	workspace.GlobalWind = Vector3.new(math.cos(angle), 0, math.sin(angle)) * speed
end
```

`GlobalWind` moves terrain grass and clouds by itself. Particles follow only with `WindAffectsDrag` on and `Drag` above 0. `Sea.state(force, angle)` from the kit takes the same two numbers. Grass moves less for players who chose *Reduce Motion*; leave that alone.

## Which constraint

| Part | Constraint |
|---|---|
| Wheel with suspension | `CylindricalConstraint` + `SpringConstraint` |
| Rudder, door, crane arm | `HingeConstraint` with a servo |
| Hatch, ladder, lift | `PrismaticConstraint` |
| Tow hook, stretcher rope | `RopeConstraint` (winch built in) |
| Antenna, fender | `BallSocketConstraint` |
| Hold a speed | `LinearVelocity` |

For a cylinder, the main and secondary axes of both attachments must point the same way. Check the yellow and orange arrows.

## Common mistakes
- Different wind for smoke and waves. Players notice at once.
- Changing weather in one step. Move the force over a minute.
- Real-time weather from outside the game with no fallback. See [[Weather System Architecture - State Machine, Transitions and Replication]].

## How to test
Set force 2, 6 and 10 and stand on the quay. Do smoke, flag, grass and waves agree? **Not tested as a whole**; the waves are tested in [[Boats Towing and Helicopters]].

## References
- [Global wind](https://create.roblox.com/docs/en-us/environment/global-wind.md) — official docs · opened 2026-12-28
- [Cylindrical constraint](https://create.roblox.com/docs/en-us/physics/constraints/cylindrical.md) — official docs · opened 2026-12-28

See also: [[Environmental and Weather VFX]]

Links: [[Engine Guides MOC]] · [[00 Home]]
