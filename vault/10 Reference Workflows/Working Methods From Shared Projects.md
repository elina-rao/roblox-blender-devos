---
title: Working Methods From Shared Projects
date: 2027-01-02
tags: [reference-workflow, animation, vfx, audio, 3d]
status: untested
---

# Working Methods From Shared Projects

Methods that Roblox creators use with AI tools, written in our own words. They come from shared project files that were read but not run, and from creators' own descriptions. Treat them as starting points to test, not as rules.

| Label | Meaning |
|---|---|
| **Seen in files** | read in a finished project file |
| **Creator claim** | someone said it works; not checked here |

## Rebuild, compare, repeat
**Creator claim.** Use this to learn a style before making original work.

1. Pick one clear reference and split it into parts: shapes, colours, motion, timing.
2. Rebuild it. Record the result from the same angle and at the same moments.
3. Put both side by side and list the three biggest differences.
4. Fix those, then compare again.
5. Write down what worked and what failed, and what could not be tested.
6. Use the lesson on an original design. Do not ship the copy.

## Animation
**Creator claim.**

- An open-source animation file close to the goal teaches more than a video, because the key poses and timing can be read.
- Name three things in the request: the easing curve, the part that moves and how long it takes.
- Ask for eased timing. Most stiff results are evenly spaced, linear keys.

See [[Animation and Cutscene Brief]].

## Weapon models that are ready to animate
**Seen in files.** The total size is from three weapons (a rifle, a sniper and a sword). The other rows are from the rifle only.

| Choice | What the files did |
|---|---|
| Size of the whole | about 15,500 to 35,400 triangles for a showpiece weapon |
| Size of one part | every mesh under 20,000 triangles |
| Moving parts | magazine, bolt and similar parts are separate, each with its own pivot |
| Origin | at the grip |
| Direction | the muzzle points to -Z |
| Textures | 1024 px in the game, 2048 px kept as the source |

These are showpiece numbers. A game with many players on phones needs less.

## Effects as one attachable module
**Seen in files.** One function attaches the effects to a model and returns a small object with `equip`, `swing`, `fire`, `reload` and `destroy`. The effects are visual only. The server decides damage. `destroy` removes everything the module made, so nothing is left behind when a player leaves or drops the weapon.

Check effects against both a bright and a dark background, and keep empty space around each texture so the edges do not bleed. See [[VFX and Audio Brief]].

## Projectiles from a formula
**Seen in a public module's description.** With constant acceleration, the position at any time is:

`P(t) = origin + velocity * t + 0.5 * acceleration * t^2`

The server and every client can work out the same path from the same start values, so the position does not have to be sent every frame. Hits are found by casting short rays between the points. A change of speed or direction starts a new segment.

## Where a sound sits
**Creator claim.** A rough guide for finding problems when mixing. Ears come first.

| Range | Gives | Too much sounds |
|---|---|---|
| 20-60 Hz | weight | muddy, clips |
| 60-200 Hz | body | boomy |
| 200-600 Hz | warmth | muddy |
| 600 Hz-2 kHz | character | nasal |
| 2-8 kHz | attack and detail | piercing |
| 8-20 kHz | air | hissy |

Many phone speakers play very little of the lowest range, so an important cue needs sound higher up too. See [[Making SFX]] and [[What Makes a Sound Satisfying]].

## Not tested
Nothing on this page has been run in Studio for this vault.

## References
- [Vel136/Vetra](https://github.com/Vel136/Vetra) — public code, MIT · the projectile formula and ray segments

Links: [[Reference Workflows MOC]] · [[00 Home]]
