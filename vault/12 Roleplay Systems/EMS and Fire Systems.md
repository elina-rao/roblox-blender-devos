---
title: EMS and Fire Systems
date: 2026-12-28
tags: [roleplay, ems, fire, design]
status: verified
---

# EMS and Fire Systems

Original design guidance for medical and fire services. The patient and fire logic is tested code; the rest is not built.

## EMS (ambulance and paramedics)

- **Injury model:** keep it simple and readable: healthy → injured → downed (bleeding out timer) → stabilised → treated. A downed player has a visible timer and cannot act.
- **Treatment actions:** assess, bandage, stabilise, load into ambulance, transport, hand over at hospital. Each is a server-validated action with range and state checks.
- **Respawn rules:** decide what happens if no medic is online: auto-revive timer, hospital respawn, or a "call EMS" prompt that notifies [[MDT and Dispatch]].
- **Hospital:** a bed system (assign a bed, timer, discharge) is a good fit for [[Instanced Interiors - Pooled House and Room Copies for Many Players]].

## Fire service

- **Incident types:** structure fire, vehicle fire, rescue, false alarm. Each has a lifecycle: reported → units dispatched → on scene → contained → cleared.
- **Fire simulation:** use a small number of fire zones with a health value that hoses reduce, not per-part physics. Effects cost performance; budget them with [[VFX Performance Budgets and Culling]].
- **Rescue:** trapped-NPC or trapped-player states with a carry/escort action, same state-machine pattern as police cuffing ([[Police Systems]]).
- **Equipment:** truck, hose, extinguisher, ladder as tools through [[Tools and Inventory Systems]].

## Working code

`Casualty.luau` and `Fire.luau` in `roblox-template/src/shared/Kit/`. Both run on the server.

```lua
local patient = Casualty.new(2) -- bleeding 0 to 3
Casualty.tick(patient, dt, { inWater = false, waterTemperature = 8, suit = false })
sendToMedic(Casualty.symptoms(patient)) -- "heavy bleeding", never the numbers
Casualty.treat(patient, "bandage", secondsHeldOnServer)
```

A medic must find the right order: open the airway, stop the bleeding, 20 seconds of CPR, then the shock. This is game balance, not medical advice.

```lua
local grid = Fire.new(12, 8, 60) -- one cell is about one room corner
Fire.ignite(grid, 3, 4)
Fire.tick(grid, 0.25, { x = 0.5, y = 0 }) -- four times a second, with wind
Fire.water(grid, 3, 4, litres)
```

Draw a flame only where a cell burns, and size it by `heat`. Rooms need water for a while: one splash cools but does not put it out.

**Tested 2026-12-28** (`luau tests/Kit.spec.luau`): bleeding, cooling, wrong and right treatment order, spread with wind, water, a fire that burns out. Balance needs play tests.

## Common mistakes

- Trusting the client for how long a treatment was held.
- Fire that spreads faster than the first engine can arrive.
- A red cross on white. It is protected by law; use your own symbol.

## Shared engineering

1. All state (downed, treated, fire health) lives on the server and is replicated for display only.
2. Spawn incidents with a director that scales with player count; see [[Spawn Director - Credit Budgets and Player-Count Scaling]].
3. Emergency vehicles use the vehicle ownership checks in [[Vehicle Ownership and Anti-Exploit - Server-Checked Driving]].
4. Log incidents for review and for the [[Development Dashboard]] metrics you choose to track.

Links: [[Roleplay Systems MOC]] · [[00 Home]]
