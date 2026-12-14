---
title: Vehicles and Garages for RP
date: 2026-12-13
tags: [roleplay, vehicles, garage]
status: untested
---

# Vehicles and Garages for RP

RP-specific layer on top of the vault's vehicle engineering notes. The engineering (chassis, ownership, streaming) already exists; this note lists what RP adds. Untested design guidance.

## Start with the engineering notes

- Chassis choice: [[Choosing a Car Chassis - Raycast Suspension vs Constraint Builds vs Community Kits]]
- Spawn, ownership, despawn, limits: [[Vehicle Spawner and Garage - Spawn, Ownership, Despawn and Limits]]
- Server-checked driving: [[Vehicle Ownership and Anti-Exploit - Server-Checked Driving]]
- Multiple seats: [[Multi-Seat Vehicles - Driver, Passenger and Gunner Roles]]
- Streaming: [[Vehicles and StreamingEnabled - Atomic Models and Streaming Ahead of the Driver]]
- Damage: [[Vehicle Damage, Repair and Wreck States]]
- Phone and gamepad: [[Vehicle Controls on Phone and Gamepad - Input Actions for Throttle and Steer]]

## What RP adds

| Feature | Notes |
|---|---|
| Vehicle classes | civilian, police, EMS, fire, tow, taxi; each with seats, lights and permissions |
| Licence plates | one unique plate per owned vehicle, stored with ownership; see [[Norwegian RP Considerations]] |
| Fuel and repair | optional; it is a money sink and a reason to visit businesses ([[Jobs Businesses and Housing]]) |
| Impound | towing and fines tie into [[Police Systems]] |
| Emergency equipment | lights, siren, radio; only usable by on-duty roles |
| Garages | per-player slots, spawn point, one active vehicle at a time |

## Rules

1. Ownership and driver seat are decided by the server; the client only requests.
2. Cap the active vehicles per player and per server, and clean up abandoned ones.
3. Persist owned vehicles with the profile pattern in [[Session Locking and Profile Libraries]].
4. Test with two clients and with streaming on ([[StreamingEnabled QA - Forcing Stream-Out to Catch Nil Bugs]]).

Links: [[Roleplay Systems MOC]] · [[00 Home]]
