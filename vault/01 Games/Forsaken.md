---
title: Forsaken
date: 2026-11-02
tags: [game, research]
status: researched
roblox_url: https://www.roblox.com/games/18687417158
universe_id: 6331902150
studio: Forsaken Dev Team
genre: Survival / 1 vs All
created: 2024-07-28
---

# Forsaken

One killer against a group of survivors, in rounds of a few minutes. The official page still calls it a beta and warns about flashing lights and loud audio.

Most gameplay facts below come from guides and fan sites. Developer interviews and Roblox's own data are named as such. Nobody played the game for this note. Prices are in Robux, seen on 2026-12-29 unless a date says otherwise.

| Stat | 2026-11-02 | 2026-12-29 |
|---|---|---|
| Playing | 28,221 | 63,462 |
| Visits | 5.9B | 6.11B |
| Favorites | 3.3M | 3.36M |
| Like ratio | 84.4% | 84.2% |
| Max server size | 9 | 9 |

Genre on Roblox: Survival / 1 vs All. Made by Forsaken Dev Team, created 2024-07-28. Numbers come from Roblox's own API.

## Core loop
1. The player with the most *Malice* becomes the killer. The rest survive ([GAMES.GG guide](https://games.gg/roblox/guides/forsaken-roblox-how-to-play-survivor-and-killer/)).
2. Survivors solve generator puzzles and stay alive until the clock runs out ([GAMES.GG guide](https://games.gg/roblox/guides/forsaken-roblox-how-to-play-survivor-and-killer/)).
3. A round starts at three to four minutes. Every finished puzzle takes time off ([GAMES.GG guide](https://games.gg/roblox/guides/forsaken-roblox-how-to-play-survivor-and-killer/)).
4. Leaving a puzzle, or being hit, loses its progress ([GAMES.GG guide](https://games.gg/roblox/guides/forsaken-roblox-how-to-play-survivor-and-killer/)).
5. The last survivor gets special music, and positions are shown now and then ([GAMES.GG guide](https://games.gg/roblox/guides/forsaken-roblox-how-to-play-survivor-and-killer/)).

## Why it works
- It won Best Survival Experience at the 2025 Roblox Innovation Awards ([2025 Innovation Awards winners](http://www.pocketgamer.biz/roblox-reveals-2025-innovation-awards-winners/)).
- *Our guess:* short rounds, a known one-against-many idea and very different characters.
- No developer's account of the growth was found.

## Progression
- Characters cost in-game money: killers 1,000 to 2,000, survivors 500 to 777 ([All Things How](https://allthings.how/?p=366161)).
- Each character has its own level ([All Things How](https://allthings.how/?p=366161)).
- Money comes from winning, repairing and eliminations ([GAMES.GG guide](https://games.gg/roblox/guides/forsaken-roblox-how-to-play-survivor-and-killer/)).

## What it sells
- Christmas skin pack 699 Robux, VIP 599, more emote slots 199, emote pack 189 ([Game passes](https://apis.roblox.com/game-passes/v1/universes/6331902150/game-passes?passView=Full&pageSize=50)).
- Many older packs are no longer sold ([Game passes](https://apis.roblox.com/game-passes/v1/universes/6331902150/game-passes?passView=Full&pageSize=50)).

## Look, screen and sound
- Abilities bottom right, health and stamina bottom left, objectives top right, menus on the left edge ([All Things How](https://allthings.how/?p=366161)).
- Each killer has a chase theme, and many skins have their own ([RobloxDen chase themes](https://robloxden.com/game-guides/forsaken/all-killer-chase-themes-in-forsaken)).
- The last survivor's music depends on the pair of characters ([RobloxDen chase themes](https://robloxden.com/game-guides/forsaken/all-killer-chase-themes-in-forsaken)).

## How you could build it
Our own suggestion, not knowledge of the game's code.

- **Round:** wait, choose killer, chase, last survivor, result. The server owns the state.
- **Fair turns:** save a score per player, pick the highest, then reset it.
- **Abilities:** one module per character; the server checks cooldowns and hits.
- **Music:** a list with priorities: last survivor beats chase, chase beats ambience.
- **Failed skill check:** tells the killer where you are ([BlueStacks beginners' guide](https://www.bluestacks.com/blog/game-guides/roblox/rl-forsaken-beginners-guide-en.html)).

## Lessons to steal
- Let objectives shorten the clock. The work pays off at once.
- Show players when it will be their turn in the rare role.
- Give the last survivor new music and new information.

## Not found
- Guides disagree on the goal: survive the clock, or open exit gates ([BlueStacks beginners' guide](https://www.bluestacks.com/blog/game-guides/roblox/rl-forsaken-beginners-guide-en.html)).
- Art, animation and VFX were not described by any source.

## Mentioned in

- [[Ambience and Music]]
- [[Art Styles of Top Games]]
- [[Characters Pets and Creatures]]
- [[Combat and Ability Animations]]
- [[Combat and Impact Sounds]]
- [[Core Gameplay Loops]]
- [[Crouch Crawl Slide and Climb]]
- [[Environment and Map Design]]
- [[Fidelity Tiers Low to High]]
- [[Genre Playbooks]]
- [[HUD and Currency Displays]]
- [[Idle and Breathing]]
- [[Lighting and Atmosphere]]
- [[Materials Textures and PBR]]
- [[SFX of Top Games]]
- [[Social Features and Multiplayer Hooks]]
- [[Top Games Chart 2026-11-02]]
- [[UI Breakdown of Top Games]]
- [[VFX of Top Games]]
- [[What Makes a Roblox Game Go Viral]]
- [[When to Use Which Fidelity]]

## References
- [Forsaken on Roblox](https://www.roblox.com/games/18687417158) — official game page
- [Roblox games API](https://games.roblox.com/v1/games?universeIds=6331902150) — official Roblox data · opened 2026-12-29
- [Game passes](https://apis.roblox.com/game-passes/v1/universes/6331902150/game-passes?passView=Full&pageSize=50) — official Roblox data · opened 2026-12-29
- [GAMES.GG guide](https://games.gg/roblox/guides/forsaken-roblox-how-to-play-survivor-and-killer/) — guide · opened 2026-12-29
- [All Things How](https://allthings.how/?p=366161) — guide · opened 2026-12-29
- [RobloxDen chase themes](https://robloxden.com/game-guides/forsaken/all-killer-chase-themes-in-forsaken) — fan guide · opened 2026-12-29
- [BlueStacks beginners' guide](https://www.bluestacks.com/blog/game-guides/roblox/rl-forsaken-beginners-guide-en.html) — guide · opened 2026-12-29
- [2025 Innovation Awards winners](http://www.pocketgamer.biz/roblox-reveals-2025-innovation-awards-winners/) — news · opened 2026-12-29

See also: [[Round-Based and Horror Systems]]

Links: [[Games MOC]] · [[Top Games Chart 2026-11-02]] · [[00 Home]]
