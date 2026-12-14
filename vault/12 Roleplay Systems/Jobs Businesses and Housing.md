---
title: Jobs Businesses and Housing
date: 2026-12-13
tags: [roleplay, jobs, economy, housing]
status: untested
---

# Jobs Businesses and Housing

The civilian layer of an RP city. Original design guidance; untested.

## Jobs

- **Public jobs** (police, EMS, fire) need applications, ranks and training; see [[Permissions and Administration for RP]].
- **Civilian jobs** (shop clerk, delivery, taxi, mechanic) work best as short loops with a clear payout: take task → do it → get paid.
- Pay must be balanced against sinks (rent, fuel, fines). See [[Economy Design Start Here]], [[Pricing Curves and Upgrade Costs]] and [[Retention and Progression Systems]].

## Businesses

- Player-owned businesses need: ownership record, employees and roles, stock or services, a till and a payout rule.
- Keep money changes in one server module with an audit log, as for any currency system ([[Trading Systems Without Duplication]] covers the duplication pitfalls).

## Housing

- **Instanced houses** (pooled copies of an interior, entered through a door) scale better than one physical house per player: [[Instanced Interiors - Pooled House and Room Copies for Many Players]].
- **Built houses** from a modular kit: [[House Construction Method - Modular Kit Workflow]].
- Persist ownership, rent state and furniture with [[Saved Inventory End to End]]; limit furniture count for performance.
- Doors, locks and keys are permission checks on the server ([[Police Systems]] covers warrant-based entry as a design choice).

## Checklist

- [ ] Every payout and purchase is server-side and logged
- [ ] Ownership survives rejoin and server shutdown ([[DataStore Fundamentals]])
- [ ] Interiors are streamed or culled ([[Client Zone Culling for Interiors and Cities]])

Links: [[Roleplay Systems MOC]] · [[00 Home]]
