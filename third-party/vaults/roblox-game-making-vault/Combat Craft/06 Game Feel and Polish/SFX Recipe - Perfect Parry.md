---
tags: [audio, sfx, recipe, parry, perfect-parry, special-moment, t2, defence, combat, roblox]
source_confidence: medium-low (T2 preset from the vault's Special Moment Feedback Tiers; layer choices, processing values and bank numbers are rule of thumb, not auditioned)
updated: 2026-11-05
---
# SFX Recipe - Perfect Parry

> [!tldr]
> - The T2 **Callout** version of the parry: the **same ring core** as [[SFX Recipe - Parry Ring]] (so it is still recognisably "parry") plus a **sub thump**, a **second, higher ring partial** and a longer tail. 0.8 to 1.2 s.
> - **Promote, don't stack:** a perfect parry plays this file **instead of** the normal ring, never both.
> - The extra layers fill the longer 120 to 180 ms hit-stop and the slow-down on the parried attacker. Music ducks 4 dB for 300 ms.
> - No jitter, one take, Defensive bus, priority 5, both duelists. Onlookers hear only the 3D ring without the sub.
> - Pairs with `Parry_Perfect` in [[Forge Recipe - Block Spark and Perfect-Parry Flash]]: transient and sub at f0 with the frozen star, second partial at f2 with ring 2, the rise resolving when the streaks resume at f9.

Labels and shared defaults: [[SFX Recipe Book]].

## Spec card
| | |
|---|---|
| Role | "That changed the fight": a frame-tight parry |
| Priority tier | 1, bank priority 5 · onlookers 2 |
| Moment tier | **T2 Callout**: a few per fight |
| Final length | 0.8 to 1.2 s |
| Files | `sh_parry_perfect_01` |
| Hit-stop | 120 to 180 ms total, then 0.15 to 0.25 s slow on the parried attacker's tracks |

## Layers
| Layer | What it is | Band | Length | Level |
|---|---|---|---|---|
| Transient | The parry ring's transient, same file | 2 to 8 kHz | 5 to 15 ms | 0 dB |
| Body | The parry ring's clash, same | 500 Hz to 5 kHz | 60 to 120 ms | −3 dB |
| Tail 1 (ring core) | The parry ring's tonal ring, **same pitch** | 1 to 4 kHz | 400 to 700 ms | −4 dB |
| Tail 2 (second partial) | A second bell or fork a fifth or an octave above the core, entering 30 ms later | 2 to 6 kHz | 500 to 900 ms | −8 dB |
| Sweetener | Longer rise: a shimmer swell rising +5 to +7 st over the hit-stop, resolving into the ring | 3 to 10 kHz | 150 to 250 ms | −10 dB |
| Sub | Sine 60 → 40 Hz thump, high-passed at 30 Hz | 30 to 80 Hz | 150 to 250 ms | −6 dB in the stack |

**Free source search terms** (the core layers come from the parry ring session; new layers only)
| Layer | Freesound (CC0 filter) | Sonniss GDC bundles | Kenney (CC0) |
|---|---|---|---|
| Second partial | `bell high`, `tuning fork high`, `glass harmonica`, `crystal ring`, `chime single` | `BELL`, `CHIME`, `CRYSTAL` **[Unverified naming]** | none |
| Sweetener | `shimmer rise`, `magic swell`, `reverse chime`, `sparkle riser` | `RISER`, `SHIMMER`, `MAGIC SPELL` | none |
| Sub | Generate a sine chirp; or `sub drop`, `808 kick` | `SUB DROP`, `LOW END BOOM` | none |

## Processing chain
| Step | Value | Audacity **[Unverified]** | Reaper **[Unverified]** |
|---|---|---|---|
| Start | Open the parry ring session; keep transient, body and ring untouched | Duplicate project | Save As from the parry `.rpp` |
| Second partial | Tune a fifth (+7 st) or octave (+12 st) above the core; high-pass 1.5 kHz; start 30 ms after the transient | Change Pitch, High-Pass, Time Shift | Item pitch, ReaEQ, nudge |
| Sweetener | Reverse or pitch-envelope +5 to +7 st over 150 ms; low-pass 10 kHz to avoid fizz | Reverse, Change Pitch | Pitch envelope |
| Sub | Sine 60 → 40 Hz, 200 ms, 1 ms fade in, 80 ms fade out, aligned to the transient sample | Generate → Chirp | ReaSynth or kick sample |
| Glue | 2:1, attack 10 ms, release 200 ms | Compressor | ReaComp |
| Reverb | Same small plate as the parry ring, 12 to 15 % wet, decay under 0.9 s | Reverb | ReaVerbate |
| Fade out | 250 to 400 ms | Fade Out | Item fade |
| Normalise | Peak −1 dBFS (same peak as the normal parry; bigger by layers only) | Normalize | Normalize, peak |
| Export | Mono 48 kHz; onlooker copy rendered without the sub | Export twice | Two regions |

## Variations
- 1 take, no jitter. A perfect parry that changes stops teaching.
- Onlooker render: same file minus the sub and sweetener (`sh_parry_perfect_far_01`).

## Sync (60 fps, f0 = server outcome)
| Frame | VFX (`Parry_Perfect`) | Sound |
|---|---|---|
| f0 | star + streaks **frozen** (TimeScale 0.05) | transient, body and sub on one sample |
| f1 | ring 1, light pop, speed lines (duelists) | ring core blooms; sweetener starts rising |
| f2 | ring 2, larger (to f16) | second partial enters (≈ 30 ms) |
| f0 to ≈ f9 | 120 to 180 ms hit-stop | sub and rise fill it; nothing paused |
| f9 | streaks resume | the rise resolves into the rings |
| ≈ f48 to f72 | — | rings fade out |
Music duck 4 dB for 300 ms ([[Special Moment Feedback Tiers]]); one owner of the music duck at a time ([[Combat Moment Event Bus]]).

## Roblox playback
- Server-confirmed perfect-parry event (reliable). The client plays this **instead of** `sh_parry_ring`.
- **Duelists:** 2D, Defensive bus, priority 5, fixed volume. **Onlookers:** `@far` 3D without sub, Combat bus, priority 2, 10 / 150 studs, 0.7×.
- Group fights (3+ tagged fighters): keep the sound, drop the music duck, per the group-fight rule.

```lua
-- UNTESTED; placeholder ids
sh_parry_perfect = { ids = { "rbxassetid://REPLACE_ME" }, volume = 1.0, volumeJitterDb = 0,
	pitchMin = 1, pitchMax = 1, priority = 5, minGap = 0.2, bus = "Defensive", spatial = false },
["sh_parry_perfect@far"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.7, volumeJitterDb = 0,
	pitchMin = 1, pitchMax = 1, priority = 2, minGap = 0.2, bus = "Combat", spatial = true, near = 10, far = 150 },
```

## Common mistakes
- A completely different sound for the perfect parry, so players don't connect it with "parry".
- Playing the normal ring and the perfect version together (flam, double loudness).
- Louder peak instead of more layers.
- Sub sent to onlookers.
- Perfect-parry feedback so rewarding it becomes the only thing players chase (SF6 scaled the reward, kept the freeze).

## Checklist
- [ ] Built on the parry ring's exact core layers and pitch.
- [ ] Replaces the normal ring; never stacked.
- [ ] Sub and rise fill the 120 to 180 ms hit-stop.
- [ ] No jitter, one take, Defensive bus, priority 5.
- [ ] Onlooker render without the sub.

## Sources
- Vault: [[Special Moment Feedback Tiers]] (perfect parry T2 preset: bright ring + sub thump, 4 dB duck), [[Hit Sound Layering Recipes]], [[Combat Mix and Priority]], [[Forge Recipe - Block Spark and Perfect-Parry Flash]].
- Infil, SF6 review, battle system (Perfect Parry screen freeze): https://words.infil.net/w04-sf6review-p2.html
- EventHubs, SF6 Season 3 Perfect Parry change: https://www.eventhubs.com/news/2025/may/11/perfect-parries-joystick-input-sf6
- LihFolk Vault V2: "Combat Sound Design and Feedback" (escalate with layers, not volume).

Related: [[SFX Recipe Book]] · [[SFX Recipe - Parry Ring]] · [[SFX Recipe - Guard Break]] · [[Game Feel MOC]]
