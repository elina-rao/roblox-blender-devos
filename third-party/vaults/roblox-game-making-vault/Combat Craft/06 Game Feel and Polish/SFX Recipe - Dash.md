---
tags: [audio, sfx, recipe, dash, dodge, movement, whoosh, combat, roblox]
source_confidence: medium-low (dash = whoosh + scuff from the vault's layering note; timing from the Forge dash recipe; search terms, processing values and bank numbers are rule of thumb, not auditioned)
updated: 2026-11-05
---
# SFX Recipe - Dash

> [!tldr]
> - A dash is **one whoosh plus a scuff**, not footsteps: a takeoff **scuff** and air **burst** at f0, a short **whoosh** that peaks early and trails, and a softer **arrival scuff** at the dash's last frame. 250 to 400 ms for the main file.
> - Two files: `mv_dash_01…04` (takeoff + whoosh) and `mv_dash_arrive_01…03` (landing scuff). They are separate so the arrival lands on whatever frame the dash really ends.
> - Played **locally** on the dash input (it is movement, predicted), others hear it from the replicated state event in 3D. It is evasion info for the opponent (tier 3), so it stays audible across a duel.
> - Pitch 0.96 to 1.04, ±1.5 dB, 3 to 4 takes. Element users may add their element sweetener ([[Element Themes]]).
> - Pairs with [[Forge Recipe - Dash Afterimage Burst]]: takeoff on `Dash_Burst` (f0), whoosh under the ghosts (f0 to f12), arrival on `Dash_Arrive` (f15 for a 0.25 s dash).

Labels and shared defaults: [[SFX Recipe Book]].

## Spec card
| | |
|---|---|
| Role | "I moved", and for the opponent "they dodged / closed in" |
| Priority tier | 2 own (4) · 3 opponent (3) · 4 others (2) |
| Moment tier | T0 |
| Final length | takeoff + whoosh 250 to 400 ms; arrival 100 to 200 ms |
| Files | `mv_dash_01…04`, `mv_dash_arrive_01…03` |

## Layers
| Layer | What it is | Band | Length | Level |
|---|---|---|---|---|
| Transient | Shoe scuff or a sharp sole push on stone | 1 to 6 kHz | 15 to 40 ms | 0 dB |
| Body | Air burst: short, punchy whoosh with a fast attack (a cloth snap, a jacket whipped) | 200 Hz to 5 kHz | 80 to 150 ms | −2 dB |
| Tail | Trailing air: a lighter, longer whoosh that fades away | 400 Hz to 8 kHz | 150 to 250 ms | −6 dB |
| Sweetener (optional) | Element flavour: wind gust, electric tick, fire puff ([[Element Themes]]) | per element | 100 to 200 ms | −8 dB, runtime |
| Arrival (separate file) | Softer scuff + a puff of dust or sand | 500 Hz to 5 kHz | 100 to 200 ms | own file |
| Sub | none | | | |

**Free source search terms**
| Layer | Freesound (CC0 filter) | Sonniss GDC bundles | Kenney (CC0) |
|---|---|---|---|
| Transient | `shoe scuff`, `sneaker skid short`, `foot slide stone`, `step push` | `FOOTSTEP SCUFF`, `SHOE SKID` **[Unverified naming]** | footstep or impact packs: short scuffs **[Unverified]** |
| Body | `cloth snap`, `jacket whip`, `air burst short`, `whoosh fast` | `WHOOSH FAST`, `CLOTH WHIP` | none |
| Tail | `whoosh soft`, `air pass`, `wind swish` | `WHOOSH SOFT`, `AIR PASS BY` | none |
| Arrival | `foot land sand`, `dust puff`, `skid stop` | `LANDING`, `DUST`, `FOOT SLIDE` | Impact Sounds (soft landings) |

## Processing chain
| Step | Value | Audacity **[Unverified]** | Reaper **[Unverified]** |
|---|---|---|---|
| Clean | High-pass 80 Hz | High-Pass Filter | ReaEQ |
| Trim and fade in | Scuff on the first sample, 1 ms fade (unlike a whoosh, the dash starts on the push) | Fade In | Item fade |
| Body | High-pass 200 Hz; starts 5 to 10 ms after the scuff | High-Pass, Time Shift | ReaEQ, nudge |
| Tail | High-pass 400 Hz; low-pass 9 kHz; fade out 80 to 150 ms | Filters, Fade Out | ReaEQ, item fade |
| Pitch | Lighter characters +1 st; heavies −1 to −2 st | Change Pitch | Item pitch |
| Saturation | none | — | — |
| Glue | 2:1, attack 10 ms | Compressor | ReaComp |
| Reverb | none | — | — |
| Normalise | Peak −1 dBFS (both files) | Normalize | Normalize, peak |
| Export | Mono 48 kHz | Export Multiple | Render regions |

## Variations
- 3 to 4 takeoff takes, 3 arrival takes. `PlaybackSpeed` 0.96 to 1.04, ±1.5 dB, no repeats in a row.
- Dash cancels (dash out of a string) use the same file; a **back-dash** can be the same file at ×0.97.
- Surface swap for the arrival only if you already track floor material for footsteps ([[Hit Sound Layering Recipes]]).

## Sync (60 fps, f0 = dash start, 0.25 s dash)
| Frame | VFX ([[Forge Recipe - Dash Afterimage Burst]]) | Sound |
|---|---|---|
| f0 | wind ring on the floor, dust kicked back | scuff transient on the first sample |
| f0 to f3 | | air burst peaks |
| f0, f3, f6, f9 | ghosts spawn | whoosh tail trails off |
| f15 | `Dash_Arrive` puff | arrival file plays |
| f27 | all clear | silent |
For longer dashes, play the arrival on the actual end event, not a fixed delay.

## Roblox playback
- **Dasher:** 2D on the Combat bus at input (predicted, like the VFX).
- **Others:** spatial bank from the reliable `VfxState` dash event ([[Forge Recipe Book]] networking), emitted at the dasher's HumanoidRootPart at f0 and at the arrival point at the end.
- Roll-off: M1 category 6 to 10 / 80 to 120 for onlookers; the opponent copy 8 / 120 so a dash out of sight is still heard in a duel ring.

```lua
-- UNTESTED; placeholder ids
mv_dash = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.9, volumeJitterDb = 1.5,
	pitchMin = 0.96, pitchMax = 1.04, priority = 4, minGap = 0.1, bus = "Combat", spatial = false },
["mv_dash@3d"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.85, volumeJitterDb = 1.5,
	pitchMin = 0.96, pitchMax = 1.04, priority = 3, minGap = 0.1, bus = "Combat", spatial = true, near = 8, far = 120 },
mv_dash_arrive = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.6, volumeJitterDb = 1.5,
	pitchMin = 0.96, pitchMax = 1.04, priority = 3, minGap = 0.1, bus = "Combat", spatial = false },
```

## Common mistakes
- Footstep sounds during a dash; it is one movement, one sound.
- A swell before the push (whoosh-style fade-in): the dash feels delayed.
- Arrival baked into the main file, landing on the wrong frame when dash length changes.
- Dash louder than hits; it is frequent and should sit under them.
- I-frame or dodge-success sounds that tell the attacker more than the screen does ([[Dodge Dash and I-frames]]).

## Checklist
- [ ] Takeoff file (scuff + burst + tail) and separate arrival file.
- [ ] Transient on the push frame; arrival on the real end.
- [ ] Local for the dasher, replicated state event for others.
- [ ] 3 to 4 takes with jitter.
- [ ] Optional element sweetener shared across that element's moves.

## Sources
- Vault: [[Hit Sound Layering Recipes]] (dash = one whoosh plus a scuff), [[Dodge Dash and I-frames]], [[Forge Recipe - Dash Afterimage Burst]], [[Forge Recipe Book]] (VfxState networking), [[Combat Mix and Priority]].
- Violet Recording, "How to Design Sound Effects for Games": https://violetrecording.com/how-to-design-sound-effects-for-games/
- Freesound FAQ (CC0): https://freesound.org/help/faq/
- LihFolk Vault V2: "Feedback Timing - Sound Visual and Haptic Sync", lihfolk-sfx skill (cosmetic sounds on the client).

Related: [[SFX Recipe Book]] · [[SFX Recipe - Whoosh Light and Heavy]] · [[Game Feel MOC]]
