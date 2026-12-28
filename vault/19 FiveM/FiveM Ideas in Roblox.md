---
title: FiveM Ideas in Roblox
date: 2026-12-28
tags: [fivem, roblox, roleplay, design]
status: researched
---

# FiveM Ideas in Roblox

What makes good FiveM roleplay servers good, and the Roblox way to do the same. Ideas only: no code from FiveM projects is used.

| FiveM idea | In Roblox | Note |
|---|---|---|
| Resource per feature | one module per feature, own remotes | [[Project Architecture and Frameworks]] |
| State bags | attributes set by the server | replicate by themselves |
| Net events | RemoteEvents with checks | [[Networking and Remotes]] |
| Target eye (ox_target) | `ProximityPrompt` with your own look | works on phones |
| Progress bar with cancel | server timer, client bar | the server decides when it is done |
| Dispatch with blips | `Dispatch` module and a map | [[MDT and Dispatch]] |
| MDT | in-world tablet with tabs | short lists, menus before free text |
| Downed state and treatment | `Casualty` module | [[EMS and Fire Systems]] |
| Spreading fire | `Fire` module on a grid | [[EMS and Fire Systems]] |
| Radio (pma-voice) | `VoiceRadio` and quick messages | [[Radio and Voice Channels]] |
| Garages, keys, impound | saved vehicle list, one out at a time | [[Vehicles and Garages for RP]] |
| Shared accounts for a service | one budget per service | [[Jobs Businesses and Housing]] |
| Logs to staff | audit log with an end date | [[Permissions and Administration for RP]] |
| Whitelist | in-game training and certificates | works for a young audience |

## What does not carry over
- Long typed `/me` texts. Phones and chat rules make them hard. Use poses, props and quick actions.
- 200 rules before you may play. Teach through a first shift with an NPC leader.
- Realistic crime against people. Roblox has younger players and its own rules; focus on accidents, weather and rescue.
- Player-run courts and long punishments. Keep consequences to minutes.

## What Roblox does better
Ten seconds from click to playing, phones, friends and parties, no installs. Design the first shift for one person on a phone who has never roleplayed.

## Build order for the rescue game
1. One harbour, one RIB, one tow mission. Fun alone?
2. Dispatch board and a second player.
3. Patient and hand-over to the ambulance.
4. Weather that changes the tow.
5. Fire, police, larger vessels, progress.

Stop after step 1 until the tow itself is fun.

## How to test
Give each row a yes or no: does it work with one thumb, and does a new player understand it in 30 seconds? **Design only; not built.**

## References
- [ps-dispatch](https://github.com/Project-Sloth/ps-dispatch) — GPL-3.0 repository · feature idea, code not used
- [ox_target](https://github.com/overextended/ox_target) — MIT repository · feature idea
- [firescript](https://github.com/gimicze/firescript) — GPL-3.0 repository · feature idea, code not used

Links: [[FiveM MOC]] · [[00 Home]]
