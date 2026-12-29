---
title: Norwegian RP Considerations
date: 2026-12-13
tags: [roleplay, norway, localization]
status: untested
---

# Norwegian RP Considerations

Points to get right when building an RP game set in Norway. This note is written from general knowledge, **not from sourced research**; items marked *(verify)* must be checked against current official sources before you rely on them.

## Language

- Offer Norwegian (bokmal) as the default UI and chat language; keep an English option. Put all strings in one localisation table, not in scripts.
- Use Roblox's localisation tools for UI text. See [[UI Implementation in Luau]] for structure, [[Readable Text and UI Scale]] for text sizing and [[UI Design Principles for Roblox]].
- Date format is day.month.year; the clock is 24-hour; decimal comma in prices; currency is NOK (kroner).

## Emergency services

- Emergency numbers in Norway: 110 fire, 112 police, 113 medical, 120 coastal radio (checked 2026-12-28, see [[Emergency Calls and Radio in Norway]]). Mirroring these in the [[MDT and Dispatch]] "call" UI helps immersion.
- Dispatch is split by service in reality (fire, police and medical each have their own coordination centre) *(verify)*; for gameplay you can merge them into one dispatcher role.
- Norwegian police duty and equipment rules differ from US-style RP. **Changed:** Norwegian police have been generally armed since 1 July 2025, and parliament wrote it into law in June 2026 ([government page](https://www.regjeringen.no/no/aktuelt/regjeringen-vil-lovfeste-generell-bevapning-av-politiet/id3155024/), checked 2026-12-28). Older guides that say "weapons locked in the car" are out of date. Look at the rules again before you design weapons and arrests, and decide deliberately whether you follow realism or common RP expectations.

## Vehicles and environment

- Driving is on the right. Licence plates are two letters followed by five digits *(verify)*; keep plate generation unique per vehicle ([[Vehicles and Garages for RP]]).
- Emergency vehicle liveries differ per service; collect your own reference photos in the Reference Library workflow ([[Reference-to-Roblox Workflow]]) and respect image rights.
- Typical environments (fjord towns, Nordic wooden houses, winter roads) are covered by the modular and terrain notes: [[House Construction Method - Modular Kit Workflow]], [[Terrain Tools and Terrain API]].

## Community

- Set clear RP rules in Norwegian and English, and moderate in both ([[Community and Moderation Start Here]]).
- Roblox's own rules and local law apply regardless of what is realistic; do not reproduce real sensitive events.

Links: [[Roleplay Systems MOC]] · [[00 Home]]
