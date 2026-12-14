---
title: Collision Interaction and Performance Pass
date: 2026-12-13
tags: [environment, collision, performance, interaction]
status: untested
---

# Collision Interaction and Performance Pass

Checklist for stages 13 and 14 of [[Reference-to-Roblox Workflow]]. Untested guidance.

## Collision

- Decorative meshes: turn off `CanCollide`, `CanTouch` and `CanQuery` where players never need them. Use simple invisible collision parts or a low-detail `CollisionFidelity` for complex shapes ([[Collision and Physics Geometry]]).
- Walk every corridor, stair and doorway with a real avatar, then with a vehicle at entrances.
- Check that players cannot get stuck behind furniture or squeeze out of the map.

## Interaction

- Doors, seats, ProximityPrompts and triggers are set up and named; server scripts own the state, clients only display ([[Networking and Remotes]]).
- Check interaction range on mobile and gamepad ([[Mobile Console and Responsive UI]]).

## Performance

- Count triangles, parts and unique materials against [[Art Budgets - Triangles Draw Calls Memory]] and [[Performance Budgets and Optimization]].
- Enable streaming and test with it on ([[Instance Streaming]], [[StreamingEnabled QA - Forcing Stream-Out to Catch Nil Bugs]]).
- Use zone culling for interiors ([[Client Zone Culling for Interiors and Cities]]) and LODs for far detail ([[Level of Detail and Model Streaming]]).
- Test on a low-end phone: [[Mobile and Low-End Optimization]].

Record results in a *Test Report* note and set the asset's `asset_status` to `tested` only after this pass.

Links: [[Environment Building MOC]] · [[QA and Testing Practice]] · [[00 Home]]
