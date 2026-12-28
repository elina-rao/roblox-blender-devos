---
title: Roleplay Systems MOC
date: 2026-12-13
tags: [moc, roleplay, rp]
status: untested
cssclasses: [filhao-moc]
---

# Roleplay Systems MOC

Design and engineering guidance for serious Roblox roleplay (RP) games: emergency services, city life and administration. These notes are **original design guidance** that connects the vault's existing engineering notes to RP use. The dispatch, patient, fire, search and boat modules are tested (see each note); the rest is a starting brief, not a proven result.

> [!planned] How to use this map
> Pick the system, read its note, follow the linked engineering notes for the safe implementation, then record the build in a project note from the *RP System* template.

## Emergency services

| System | Note |
|---|---|
| Police: duty, arrests, evidence, wanted levels | [[Police Systems]] |
| EMS and fire: triage, revive, incidents | [[EMS and Fire Systems]] |
| MDT and dispatch: calls, units, records | [[MDT and Dispatch]] |
| Sea rescue: service, fleet, missions | [[Sea Rescue Service]] |
| Searching for people at sea | [[Search and Rescue at Sea]] |
| Emergency numbers, who leads, radio words | [[Emergency Calls and Radio in Norway]] |

## City life

| System | Note |
|---|---|
| Vehicles, garages, fuel, ownership | [[Vehicles and Garages for RP]] |
| Jobs, businesses, housing | [[Jobs Businesses and Housing]] |
| Criminal activity and its consequences | [[Criminal Systems]] |
| Characters, identity, licences | [[Character and Identity Systems]] |

## Governance and locale

| Topic | Note |
|---|---|
| Ranks, permissions, admin tools, audit logs | [[Permissions and Administration for RP]] |
| Norwegian RP: language, services, vehicles, law | [[Norwegian RP Considerations]] |
| Wind names, sea, light, weather plan | [[Norwegian Weather Sea and Seasons]] |

## Engineering notes RP depends on

- Vehicles: [[Physics and Vehicles Start Here]] · [[Vehicle Spawner and Garage - Spawn, Ownership, Despawn and Limits]] · [[Vehicle Ownership and Anti-Exploit - Server-Checked Driving]]
- Gameplay: [[Police Chases and Wanted Levels]] · [[Tools and Inventory Systems]] · [[Zone Detection - Area Enter and Exit for Music, Lighting and Ambience]]
- Data: [[Session Locking and Profile Libraries]] · [[Saved Inventory End to End]] · [[Trading Systems Without Duplication]]
- Security: [[Anti-Exploit Start Here]] · [[Admin Commands Done Safely - Permissions and Audit Logs]] · [[Rate Limiting and Abuse Prevention]]
- Interiors and cities: [[Instanced Interiors - Pooled House and Room Copies for Many Players]] · [[Client Zone Culling for Interiors and Cities]] · [[Instance Streaming]]
- Reference game: [[Brookhaven RP]]

Links: [[00 Home]] · [[Development Dashboard]]
