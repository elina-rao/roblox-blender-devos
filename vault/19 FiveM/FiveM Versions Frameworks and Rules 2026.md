---
title: FiveM Versions Frameworks and Rules 2026
date: 2026-12-28
tags: [fivem, frameworks, updates]
status: researched
---

# FiveM Versions Frameworks and Rules 2026

What is current on 28 December 2026. Check again before you build: this changes monthly.

## Server
- Recommended server build 38435, latest 38790. Build 35245 went out of support on 18 December 2026.
- **FiveM for GTAV Enhanced** is in early access. Big differences from Legacy:
  - Sync goes through the server; OneSync big mode is the only mode.
  - Player IDs are **reused** after someone leaves. Never store an ID as an identity; use the licence identifier.
  - New assets go in `stream_enhanced`. Key-value files need the migrator tool.
  - Mumble is deprecated, so check your voice resource. NUI callbacks are strict by default. Mono became .NET.
  - The docs page still says asset escrow is not there yet.

## Frameworks and libraries

| Project | State | Licence | Latest |
|---|---|---|---|
| ESX (`esx_core`) | active | GPL-3.0 | 1.16.4, Oct 2026 |
| QBCore (`qb-core`) | slow; last change Aug 2026 | GPL-3.0 | no releases |
| Qbox (`qbx_core`) | active | GPL-3.0 | 1.25.0, Dec 2026 |
| ox_lib (`overextended/ox`) | active | LGPL-3.0 | 3.43.2, Dec 2026 |
| ox_inventory | active | GPL-3.0 | 2.48.3, Dec 2026 |
| oxmysql | active | LGPL-3.0 | 2.15.0, Dec 2026 |
| ox_target | active | MIT | 1.18.1, Apr 2026 |
| txAdmin | active | MIT | 8.1.3, Dec 2026 |

The `CommunityOx` copies are archived. **New server:** Qbox with the ox libraries. **Existing ESX server:** stay, and use ox_lib.

GPL code cannot be copied into this vault or a Roblox game. Learn from it and write your own.

## Rules for money (Creator licence, 10 September 2026)
Not allowed: paid loot boxes, gambling with real value, selling in-game currency for real money, selling items made by Rockstar, crypto, sponsor ads in the game, and brand servers that look official. Read the licence before you sell anything; this is not legal advice.

## Common mistakes
- Following a guide that says `lua54 'yes'` is required.
- Moving to Enhanced because it is new, before your voice and paid resources support it.

## References
- [What's changed for GTAV Enhanced](https://docs.fivem.net/docs/developers/legacy-vs-enhanced/) — official docs · opened 2026-12-28
- [Creator platform licence, 10 Sept 2026](https://static.cfx.re/platform-license-agreement-10-sept-2026.pdf) — official licence
- [Server builds](https://changelogs-live.fivem.net/api/changelog/versions/win32/server) — official data
- [esx_core](https://github.com/esx-framework/esx_core) · [qbx_core](https://github.com/Qbox-project/qbx_core) · [ox](https://github.com/overextended/ox) — repositories

See also: [[FiveM Resources and Safe Events]]

Links: [[FiveM MOC]] · [[00 Home]]
