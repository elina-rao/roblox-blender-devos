# Roblox lighting kit

Notes, code and a Claude skill for lighting a Roblox place: what each setting does today, how to build a picture, what it costs, and
thirteen Luau modules to do it with.

Many Roblox lighting guides are out of date. Lamps reach 120 studs now, not 60. Fog can start away from the camera. `Lighting.Technology`
is deprecated. The facts here were checked on 28 December 2026 and carry their sources.

## Please read first

- The code passes 39 tests **outside** Roblox, against stand-ins built from Roblox's real API list. **It has not run in Roblox Studio
  yet.** Try it in a copy of your place, on one corner.
- The neon, blue hour, rain and lab looks are starting points nobody has seen on a screen. The other looks come from Roblox's
  documentation and from other makers, credited in [sources.md](references/sources.md).
- Reports of what works and what does not are welcome as issues.

## What is in it

| | |
|---|---|
| [facts.md](references/facts.md) | Settings, limits, what is live and what is not |
| [craft.md](references/craft.md) | Order of work, numbers to start from, set pieces, checks |
| [performance.md](references/performance.md) | Costs, and how to measure instead of guess |
| [troubleshooting.md](references/troubleshooting.md) | What you see, why, what to do |
| [kit.md](references/kit.md) | Installing and using the code |
| [scripts](scripts) | The modules |
| [tests](tests) | The tests, and how to run them |

**To look:** `Audit` counts lamps and finds faults, `Shots` compares from fixed cameras, `Measure` tells what a choice costs, `Probe` tells
what Roblox lets you write today.
**To build:** `Looks` and `LookIO` save and apply whole set-ups, `Rigs` adds street lamps, neon helpers, window light, shafts, `LightMath`
aims the sun and sizes pools of light.
**To run:** `Director` handles day, weather, rooms and lightning, `Lamps` keeps only the nearest lamps real and runs flicker, `WorldClock`
gives everyone the same hour. `Flicker` and `LampBudget` help them.

## Use the code

1. Make a Folder `LightKit` in ReplicatedStorage and add each file in `scripts` as a ModuleScript with the same name.
2. In the command bar, before changing anything:

```lua
local IO = require(game.ReplicatedStorage.LightKit.LookIO); IO.backup("before"); print(IO.source(IO.capture(), "before"))
```

3. Go on with [kit.md](references/kit.md).

## Use it as a Claude skill

The folder must be called `roblox-lighting`:

```
git clone https://github.com/cramjah-coder/Roblox-Lighting-CLAUDE-SKILL-Eureka- ~/.claude/skills/roblox-lighting
```

Claude Code then picks it up for Roblox lighting work.

## Licence

[MIT](LICENSE): use it in any game, paid ones too, and change it as you like. Keep the copyright notice with the files.

Not affiliated with Roblox Corporation. Made with Claude.
