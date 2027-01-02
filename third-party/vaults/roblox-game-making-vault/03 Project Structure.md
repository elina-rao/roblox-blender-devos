---
tags: [roblox, code]
---
# Project Structure

## Where things go
| Place | What belongs there |
|---|---|
| `ServerScriptService` | Rules, rewards, saving, enemy brains |
| `ServerStorage` | Things players must not be able to copy or read |
| `ReplicatedStorage` | Shared data, shared maths, remotes, models that both sides need |
| `StarterPlayerScripts` | Input, camera, effects, UI logic |
| `StarterGui` | Screens |

Anything in `ReplicatedStorage` or a client script can be read by an exploiter. Never put secrets, webhook addresses or admin passwords there.

## Data rows beat copied scripts
Ten enemies should not mean ten scripts. Write one script that reads a table:

```luau
-- syntax-check
return {
	Grunt = { health = 60, speed = 12, moves = { "Swipe" } },
	Heavy = { health = 180, speed = 8, moves = { "Slam", "Charge" } },
}
```

A bug is then fixed once, and a new enemy is a new row. The same goes for weapons, items, quests and shop entries.

## One owner per thing
Most strange bugs come from two scripts controlling the same thing. Pick one owner for each:
- health and damage
- the joints of a character
- each part of the HUD
- camera
- lighting and fog
- spawning
- screen shake and other full-screen effects

Everyone else asks the owner.

## Keep files small
Luau allows **200 local variables in one function**, and the top level of a script counts as a function. A big client script really does hit this and then won't compile. Before that:
- move features into ModuleScripts
- keep related state in one table instead of many locals

## Settings in one place
Put tunable numbers in one Config module. Mark which ones are guesses. Never store the same number in two files, because one will be forgotten.

## Outside Studio
Working from files with [Rojo](https://rojo.space) lets you use an editor, version history and command-line checks. Decide early whether **the files** or **the place** is the real version of each thing. If a script exists in both and you edit both, the next sync will erase someone's work.

Next: [[04 Server Authority and Remotes]]
