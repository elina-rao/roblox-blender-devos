---
title: EMS and Fire Systems
date: 2026-12-13
tags: [roleplay, ems, fire, design]
status: untested
---

# EMS and Fire Systems

Original design guidance for medical and fire services. Untested; not built in Studio.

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

## Shared engineering

1. All state (downed, treated, fire health) lives on the server and is replicated for display only.
2. Spawn incidents with a director that scales with player count; see [[Spawn Director - Credit Budgets and Player-Count Scaling]].
3. Emergency vehicles use the vehicle ownership checks in [[Vehicle Ownership and Anti-Exploit - Server-Checked Driving]].
4. Log incidents for review and for the [[Development Dashboard]] metrics you choose to track.

Links: [[Roleplay Systems MOC]] · [[00 Home]]
