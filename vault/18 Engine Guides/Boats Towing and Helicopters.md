---
title: Boats Towing and Helicopters
date: 2026-12-28
tags: [engine, physics, vehicles, boats, helicopters, rescue]
status: verified
---

# Boats Towing and Helicopters

Four small modules give a rescue game its hardest physics: a shared sea, a boat that floats and steers on it, a tow line that can break, and a helicopter with a winch.

## When to use it
Rescue boats, ferries, fishing boats, towing jobs, helicopter hoists. For a prop raft in calm water, engine buoyancy in terrain water is enough ([[Boats Buoyancy and Water]]).

## The parts (`roblox-template/src/shared/Kit/`)

| Module | Job |
|---|---|
| `Sea` | wave height from place and time; the same on every machine, no network traffic |
| `BoatRig` | five float points, drag, engine and steering for one hull |
| `TowLine` | stretchy line with a load and a breaking point |
| `Helicopter` | holds the wanted speed, leans into it, winch on a real rope |

```lua
local sea = Sea.state(5, math.rad(40), 0.6) -- wind force 5, half-sheltered fjord
local rig = BoatRig.new(boat.Hull, { draft = 2, topSpeed = 60, acceleration = 20, turnRate = 0.6, calmY = 0 })
RunService.PreSimulation:Connect(function(dt)
	rig:step(sea, workspace:GetServerTimeNow(), dt, throttle, steer) -- both -1 to 1
end)
```

Step a vehicle on the machine that owns its physics: the driver's client in a normal game, the server under server authority. The server still checks speed and distance.

To change the weather, move the force slowly (0.2 per second) and send only force and wind angle as attributes.

## Draw the water
The physics sea is invisible. Render it with a skinned or editable mesh that calls the same `Sea.heightAt` around the camera. Terrain water under the boat makes it float twice.

## Tuning

| Feels wrong | Change |
|---|---|
| Bobs like a cork | more `draft` |
| Slides sideways in turns | raise `SIDE_DRAG` |
| Tow line snaps at the start | start slower; longer line; `strength` 1.5 |
| Helicopter feels weightless | lower the `1.5` in the `Lerp` |

## Common mistakes
- Using `os.clock()` for waves. Each machine then has its own sea. Use `GetServerTimeNow()`.
- A tow with only a `RopeConstraint`. You cannot read its load, so it can never strain or break.
- Parenting the casualty boat to the rescue boat. It then ignores waves and collisions.

## How to test
Open `kit-test.project.json` with Rojo and press Play; results print as `KIT PASS`. **Tested 2026-12-28**, Studio 0.751, server physics:

| Check | Result |
|---|---|
| draft at rest | 2.00 of 2 studs |
| top speed | 58.9 of 60 studs/s |
| worst lean in force 8 | 11 to 14 degrees |
| tow at 40 % throttle | 17 studs/s, 14 % of breaking load |
| line in a hard jerk | breaks |
| hover drift in 3 s | 0.00 studs |
| winch 4 → 40 → 6 studs | lowers and lifts |

Not tested: a driver on a slow connection, players standing on deck, many boats at once.

## References
- [Mechanical constraints: cylindrical](https://create.roblox.com/docs/en-us/physics/constraints/cylindrical.md) — official docs · opened 2026-12-28

See also: [[Boats Buoyancy and Water]] · [[Aircraft and Flight Models]] · [[Standing on Moving Vehicles and Platforms - Keeping Players Glued]] · [[Sea Rescue Service]]

Links: [[Engine Guides MOC]] · [[00 Home]]
