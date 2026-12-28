---
title: Character Controller Library and Custom Movement
date: 2026-12-28
tags: [engine, characters, movement]
status: researched
---

# Character Controller Library and Custom Movement

The Character Controller Library (CCL) moves characters with Luau "abilities" on top of `ControllerManager`. Roblox recommends it for new games. It replaces `WalkSpeed` tweaks and `ChangeState` tricks.

## When to use it
New games that need sprint, crouch, dash, wading, carrying a patient, or ice. An old game that works on `Humanoid` can stay there. Custom abilities still need a Studio beta, so check that before you promise one in a published game.

## Turn it on
1. Save the place. Open **Avatar tab → Avatar Settings → Movement**.
2. Under *Motion System* choose **Classic Movement**. That is CCL with the old feel. *High-Fidelity* is a separate beta.
3. Leave *Running* on. Keep *Getting Up* on whenever *Falling Down* is on, or players stay on the floor.
4. For custom abilities: **File → Beta Features → AvatarAbilities Character Controller Library**.

## Change a built-in ability
Each ability is a `Configuration` with attributes under the character. Ask the library for it; the folder's place differs between setups.

```lua
-- Script in ServerScriptService. Print first: attribute names differ per ability.
local config = AvatarAbilities.getAbilityConfigurationForCharacter(character, "Running")
for name, value in config:GetAttributes() do print(name, value) end
```

Base speed and turning live on the `ControllerManager` (`BaseMoveSpeed`, `BaseTurnSpeed`). For "carrying a stretcher", lower `BaseMoveSpeed` on the server and restore it when the stretcher is put down.

## Common mistakes
- Writing to `Humanoid.WalkSpeed` *and* the ability. The library copies one way only, so the two can disagree.
- Yielding inside an ability callback.
- Expecting the custom ability beta to work in a published game.

## How to test
Play, print the attributes, change one, and walk a measured 100 studs with a stopwatch. **Not tested here**: the feature needs a menu choice by a person.

## References
- [CCL quick start](https://create.roblox.com/docs/en-us/characters/character-controller-library/quick-start.md) — official docs · opened 2026-12-28
- [Roblox best practices list](https://create.roblox.com/docs/best-practices.json) — official docs

See also: [[Locomotion Walk Run Sprint]] · [[Crouch Crawl Slide and Climb]]

Links: [[Engine Guides MOC]] · [[00 Home]]
