---
title: Tower Defense Simulator
date: 2026-11-02
tags: [game, research]
status: researched
roblox_url: https://www.roblox.com/games/3260590327
universe_id: 1176784616
studio: Paradoxum Games
genre: Strategy / Tower Defense
created: 2019-06-05
---

# Tower Defense Simulator

Co-op tower defense by Paradoxum Games: pick towers, hold the path, unlock more towers.

Most gameplay facts below come from guides and fan sites. Developer interviews and Roblox's own data are named as such. Nobody played the game for this note. Prices are in Robux, seen on 2026-12-29 unless a date says otherwise.

| Stat | 2026-11-02 | 2026-12-29 |
|---|---|---|
| Playing | 22,204 | 25,968 |
| Visits | 5.1B | 5.16B |
| Favorites | 3.5M | 3.57M |
| Like ratio | 94.1% | 94.1% |
| Max server size | 50 | 50 |

Genre on Roblox: Strategy / Tower Defense. Made by Paradoxum Games, created 2019-06-05. Numbers come from Roblox's own API.

## Core loop
1. Pick a map, a mode and a set of towers ([Bloxodes](https://bloxodes.com/wiki/tower-defense-simulator)).
2. Place towers along the enemy path. They shoot by themselves ([Bloxodes](https://bloxodes.com/wiki/tower-defense-simulator)).
3. Spend match cash on towers and upgrades. Choose targets, use abilities, sell ([Bloxodes](https://bloxodes.com/wiki/tower-defense-simulator)).
4. Cover special enemies: hidden, flying, armoured ([Bloxodes](https://bloxodes.com/wiki/tower-defense-simulator)).
5. Survive the waves. Coins and EXP unlock more ([The Nerd Stash guide](https://thenerdstash.com/roblox-tds-beginners-guide-how-to-play-get-coins-gems-exp)).

## Why it works
- It started in spring 2019 as a school project ([Creator Spotlight: BelowNatural](https://devforum.roblox.com/t/creator-spotlight-belownatural%E2%80%99s-journey-building-paradoxum-games/3027035)).
- Developer's account: video creators picked it up, and it grew from about 3,000 to as many as 30,000 players at once ([Creator Spotlight: BelowNatural](https://devforum.roblox.com/t/creator-spotlight-belownatural%E2%80%99s-journey-building-paradoxum-games/3027035)).
- Developer's advice: trailers of 30 seconds or less, shown shortly before the update ([Creator Spotlight: BelowNatural](https://devforum.roblox.com/t/creator-spotlight-belownatural%E2%80%99s-journey-building-paradoxum-games/3027035)).
- *Our guess:* playing together plus a long list of towers gives both a social and a collecting reason to return.

## Progression
- Levels give base health, modes, maps, a fifth tower slot and towers ([The Nerd Stash guide](https://thenerdstash.com/roblox-tds-beginners-guide-how-to-play-get-coins-gems-exp)).
- Hardcore mode opens at level 50 ([ItemLevel guide](https://itemlevel.net/tower-defense-simulator-complete-beginners-guide/)).
- Some towers have a level gate. A pass skips it ([Game passes](https://apis.roblox.com/game-passes/v1/universes/1176784616/game-passes?passView=Full&pageSize=50)).

## What it sells
- Towers or early access: 225 to 2,249 Robux ([Game passes](https://apis.roblox.com/game-passes/v1/universes/1176784616/game-passes?passView=Full&pageSize=50)).
- VIP 375, Sandbox Plus 7,999, emote bundle 55 ([Game passes](https://apis.roblox.com/game-passes/v1/universes/1176784616/game-passes?passView=Full&pageSize=50)).
- Many event towers are no longer sold ([Game passes](https://apis.roblox.com/game-passes/v1/universes/1176784616/game-passes?passView=Full&pageSize=50)).

## Look, screen and sound
- About 30 people, 19 of them in art, at the time of the interview ([Creator Spotlight: BelowNatural](https://devforum.roblox.com/t/creator-spotlight-belownatural%E2%80%99s-journey-building-paradoxum-games/3027035)).
- Keys 1 to 6 choose a tower on a computer ([Bloxodes](https://bloxodes.com/wiki/tower-defense-simulator)).

## How you could build it
Our own suggestion, not knowledge of the game's code.

- **Waves:** one table per mode. The server spawns and moves enemies along points; clients draw the models.
- **Towers:** one table per tower: range, rate, cost, what it can see. The server picks targets.
- **Money:** the server checks every place, upgrade and sell request.

## Lessons to steal
- Give each enemy trait a counter, so the choice of towers matters.
- Keep match money apart from saved money.
- A purchase may skip a level gate if a free road stays open.

## Not found
- Guides disagree on how gems are earned.
- Sound, VFX and the match screen were not described by any source.

## Mentioned in

- [[Anime Adventures]]
- [[Art Styles of Top Games]]
- [[Combat and Impact Sounds]]
- [[Core Gameplay Loops]]
- [[Cutscenes and Camera Work]]
- [[Environment and Map Design]]
- [[Genre Playbooks]]
- [[SFX of Top Games]]
- [[Top Games Chart 2026-11-02]]
- [[UI Breakdown of Top Games]]
- [[VFX of Top Games]]

## References
- [Tower Defense Simulator on Roblox](https://www.roblox.com/games/3260590327) — official game page
- [Roblox games API](https://games.roblox.com/v1/games?universeIds=1176784616) — official Roblox data · opened 2026-12-29
- [Creator Spotlight: BelowNatural](https://devforum.roblox.com/t/creator-spotlight-belownatural%E2%80%99s-journey-building-paradoxum-games/3027035) — developer interview · opened 2026-12-29
- [Game passes](https://apis.roblox.com/game-passes/v1/universes/1176784616/game-passes?passView=Full&pageSize=50) — official Roblox data · opened 2026-12-29
- [Bloxodes](https://bloxodes.com/wiki/tower-defense-simulator) — fan wiki · opened 2026-12-29
- [The Nerd Stash guide](https://thenerdstash.com/roblox-tds-beginners-guide-how-to-play-get-coins-gems-exp) — guide, over two years old · opened 2026-12-29
- [ItemLevel guide](https://itemlevel.net/tower-defense-simulator-complete-beginners-guide/) — guide · opened 2026-12-29

See also: [[Behavior Trees for NPCs]]

Links: [[Games MOC]] · [[Top Games Chart 2026-11-02]] · [[00 Home]]
