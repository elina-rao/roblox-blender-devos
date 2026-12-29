---
title: Open Source Libraries
date: 2026-12-28
tags: [coding]
status: untested
---

# Open Source Libraries

Libraries worth knowing, with their licences. Licences were read from the GitHub API on 28 October 2026 (from the imported licence note); check the repository again before you ship.

## When to use a library
When it solves a hard problem you would get wrong (data sessions, promises, networking code). Not for ten lines you can write.

## Common choices

| Need | Project | Repository | Licence |
|---|---|---|---|
| Player data sessions | ProfileStore | `MadStudioRoblox/ProfileStore` | Apache-2.0 |
| Promises | roblox-lua-promise | `evaera/roblox-lua-promise` | MIT |
| Cleanup | Janitor, or Trove in RbxUtil | `howmanysmall/Janitor`, `Sleitnick/RbxUtil` | MIT |
| Signals | GoodSignal | `stravant/goodsignal` | MIT |
| Networking generator | Zap | `red-blox/zap` | MIT |
| UI | React Lua, Fusion | `jsdotlua/react-lua`, `dphfox/Fusion` | MIT |
| ECS | jecs | `Ukendio/jecs` | MIT |
| Zones | ZonePlus | `1ForeverHD/ZonePlus` | MIT |
| Tools on your machine | Rojo, Wally, Selene, StyLua, Lune | | MPL-2.0 (Rokit and luau-lsp: MIT) |

Knit, Roact and TestEZ are archived: do not start new work on them.

## Core rules
1. No licence means you may not use it. This includes most Creator Store and chat snippets.
2. Keep the copyright notice and licence text with the copied code.
3. Pin a version and write down where it came from.
4. Read the code before you add it. Refuse hidden `require(assetId)`, `getfenv`, `loadstring` and unexplained web requests.

## Common mistakes
- Updating a library without reading what changed.
- Keeping a library after the engine got the same feature (Server Authority, Input Action System).

## How to test
Search the place for `require(` followed by a number and for `loadstring`. Every third-party folder should have a licence file beside it.

## See also

[[Open-Source Licenses for Roblox Libraries - Quick Reference]] · [[Legal Basics - IP Licenses and Assets]] · [[ProfileStore]]

Links: [[Coding MOC]] · [[00 Home]]
