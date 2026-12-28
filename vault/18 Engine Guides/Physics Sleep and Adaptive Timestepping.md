---
title: Physics Sleep and Adaptive Timestepping
date: 2026-12-28
tags: [engine, physics, performance]
status: researched
---

# Physics Sleep and Adaptive Timestepping

The engine skips assemblies that are not moving (sleep) and can simulate easy parts less often (adaptive timestepping). Both save time, and both explain odd physics.

## When to use it
- Something that should move very slowly freezes: it fell asleep.
- A server or phone spends too long in physics: try adaptive stepping.

## Sleep
- An assembly slower than about 0.33 studs/s (0.42 at the edge when turning) with almost no acceleration can sleep.
- It wakes on a hard enough hit, an impulse, a physics property change, a constraint change, or a seated player in a `VehicleSeat`.
- A slow motor or winch is an "actuated joint" and gets a stricter limit, so drive slow machines with a constraint motor, not by hoping momentum carries them.
- To wake a part from code: `part:ApplyImpulse(Vector3.new(0, part.AssemblyMass, 0))`.
- See it: **Visualization Options → Awake parts** (red awake, orange checking).

## Adaptive timestepping
Set `Workspace.PhysicsSteppingMethod` to **Adaptive**. Parts are solved at 240, 120 or 60 Hz by difficulty. Stay on **Fixed** for racing, destruction and complex mechanisms such as a winch or tow rig that becomes unstable.

## Common mistakes
- A loop that nudges every part to keep it awake. It removes the whole benefit.
- Tuning a vehicle in one stepping mode and shipping the other.
- Anchoring a part to "save physics" when a sleeping part already costs almost nothing, then unanchoring many at once.

## How to test
Play with **Awake parts** on: everything at rest should lose its outline within seconds. Compare physics time in the MicroProfiler before and after switching mode, then drive every vehicle and boat again. **Not tested here.**

## References
- [Sleep system](https://create.roblox.com/docs/en-us/physics/sleep-system.md) — official docs · opened 2026-12-28
- [Adaptive timestepping](https://create.roblox.com/docs/en-us/physics/adaptive-timestepping.md) — official docs · opened 2026-12-28

Written from the official Roblox Creator Docs (CC BY 4.0), reworded and shortened.

See also: [[Physics Performance]] · [[Boats Towing and Helicopters]] · [[Code Performance and Optimization]]

Links: [[Engine Guides MOC]] · [[00 Home]]
