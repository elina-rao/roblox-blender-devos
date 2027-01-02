---
tags: [audio, sfx, recipe, guard-break, posture, special-moment, t2, defence, combat, roblox]
source_confidence: medium-low (guard-break anatomy from the vault's layering and tier notes; search terms, processing values and bank numbers are rule of thumb, not auditioned; matching Forge VFX recipe added 2026-11-05)
updated: 2026-11-05
---
# SFX Recipe - Guard Break

> [!tldr]
> - "Your guard is open": **big clang + crack + low boom with sub + a descending ring**, 0.6 to 1 s. The descending element makes it sound like failure for the victim.
> - **Louder and longer than a parry, rarer than both.** T2 Callout. One shared sound for every class (a heavy weapon on block plays it when the guard actually breaks).
> - No jitter, 1 take, server-confirmed, Defensive bus, priority 5, both duelists; onlookers get a 3D copy without the sub.
> - Sync: crack and sub at the break frame, the boom fills the ~120 ms hit-stop, the descending ring runs while the posture bar shatters.
> - **Visual twin:** [[Forge Recipe - Guard Break]] (`Guard_Break`: crack glint, broken steel ring, cracked pane, shards frozen through the stop, then falling). The posture-bar shatter is in [[Health and Posture Bars - Implementation]].

Revised 2026-11-05: the Forge VFX recipe now exists ([[Forge Recipe - Guard Break]]); sync rows below point at its frames.

Labels and shared defaults: [[SFX Recipe Book]].

## Spec card
| | |
|---|---|
| Role | Posture broken, defender open |
| Priority tier | 1, bank priority 5 · onlookers 2 |
| Moment tier | **T2 Callout** |
| Final length | 0.6 to 1 s |
| Files | `sh_guardbreak_01` (+ `sh_guardbreak_far_01` without sub) |
| Hit-stop | 120 ms ([[Special Moment Feedback Tiers]]); 8 to 12 frames in [[Weapon Trails and Impact VFX by Class]] |

## Layers
| Layer | What it is | Band | Length | Level |
|---|---|---|---|---|
| Transient | Big metal clang: pipe or plate struck hard | 1 to 8 kHz | 10 to 20 ms | 0 dB |
| Body (crack) | Snapped wood plank, ice crack or a glass break (short, not a full shatter) | 1 to 6 kHz | 100 to 200 ms | −2 dB |
| Boom | Low punch: a pitched-down door slam or drum hit | 60 to 400 Hz | 200 to 350 ms | −3 dB |
| Tail (descending ring) | A metal ring pitch-bent **down** 3 to 5 st over 400 ms, plus a few glass tinkles | 500 Hz to 4 kHz | 400 to 700 ms | −8 dB |
| Sub | Sine 60 → 35 Hz, high-passed at 30 Hz | 30 to 80 Hz | 250 to 400 ms | −6 dB in the stack |
| Sweetener | none (the descending ring is the identity) | | | |

**Free source search terms**
| Layer | Freesound (CC0 filter) | Sonniss GDC bundles | Kenney (CC0) |
|---|---|---|---|
| Transient | `metal plate hit`, `pipe hit hard`, `metal clang big` | `METAL IMPACT HEAVY`, `CLANG` **[Unverified naming]** | Impact Sounds (heavy metal) |
| Crack | `wood snap`, `plank break`, `ice crack`, `glass crack`, `branch snap` | `WOOD BREAK`, `ICE CRACK`, `GLASS BREAK SMALL` | none |
| Boom | `door slam heavy`, `drum hit low`, `boom impact`, `bass drum` | `BOOM`, `IMPACT LOW`, `DOOR SLAM` | none |
| Tail | `metal ring`, `sword ring`, `glass tinkle`, `bell decay` | `METAL RING`, `RESONANCE`, `GLASS DEBRIS` | none |
| Sub | Generate a sine chirp; or `sub drop` | `SUB DROP` | none |

## Processing chain
| Step | Value | Audacity **[Unverified]** | Reaper **[Unverified]** |
|---|---|---|---|
| Clean | High-pass 35 Hz (not the sub); crack and tail high-pass 300 Hz | High-Pass Filter | ReaEQ |
| Trim and fade in | Transient on the first sample, 0.5 to 1 ms | Fade In | Item fade |
| Crack | Start 3 to 5 ms after the clang, so they read as one "crack-clang" | Time Shift | Nudge |
| Boom | Pitch down 4 to 6 st with Change Speed; low-pass 1 kHz | Change Speed, Low-Pass | Playback rate, ReaEQ |
| Descending ring | Pitch bend −3 to −5 st over 400 ms (sliding, not stepped) | Sliding Stretch (pitch) | Pitch envelope on the item |
| Saturation | Moderate on the boom for phone harmonics | Soft Clipping | JS: Saturation 20 % |
| Glue | 4:1, attack 10 ms, release 150 ms, 4 dB reduction | Compressor | ReaComp |
| Reverb | Small hall 10 % wet on the ring only, decay under 0.8 s | Reverb on the tail track | ReaVerbate on the tail track |
| Fade out | 200 to 300 ms | Fade Out | Item fade |
| Normalise | Peak −1 dBFS | Normalize | Normalize, peak |
| Export | Mono 48 kHz, plus the onlooker render without the sub | Export twice | Two regions |

## Variations
- 1 take, no pitch or volume jitter ([[Weapon Class Sound Sets]]: never randomise guard break).
- A class may add a tiny flavour layer (heavier crunch for greatswords) in a separate runtime sweetener, but the core file stays shared.

## Sync (60 fps, f0 = server guard-break event)
| Frame | Visual | Sound |
|---|---|---|
| f0 | posture bar shatter, crack glint and pane (`Guard_Break`), victim-screen kick | clang + crack + sub on one sample |
| f0 to ≈ f7 | ~120 ms hit-stop | boom and sub fill it |
| f7 to f40 | "GUARD BREAK" callout (both duelists), stagger; shards unfreeze and fall (to f45) | descending ring falls |
| ≈ f40 to f60 | | fades out |
Duck other fights and music 4 to 6 dB, release 300 ms ([[Combat Mix and Priority]]). In a group fight keep the sound, drop the duck.

## Roblox playback
- Reliable server outcome event; never predicted.
- **Duelists:** 2D, Defensive bus, priority 5. **Onlookers:** `@far` 3D, Combat bus, priority 2, roll-off 8 to 12 / 120 to 150, 0.7×, no sub.
- Visual twin for sound-off players: the posture shatter and the state text ([[Audio and Visual Cue Redundancy]]).

```lua
-- UNTESTED; placeholder ids
sh_guardbreak = { ids = { "rbxassetid://REPLACE_ME" }, volume = 1.0, volumeJitterDb = 0,
	pitchMin = 1, pitchMax = 1, priority = 5, minGap = 0.3, bus = "Defensive", spatial = false },
["sh_guardbreak@far"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.7, volumeJitterDb = 0,
	pitchMin = 1, pitchMax = 1, priority = 2, minGap = 0.3, bus = "Combat", spatial = true, near = 12, far = 150 },
```

## Common mistakes
- A guard break that sounds like a big parry (both tonal, both rising). The break **falls**.
- Same length and loudness as a heavy hit, so it isn't special.
- Pitch jitter on a learned cue.
- A per-class guard-break sound that players can't learn as one.
- Silence during the hit-stop.

## Checklist
- [ ] Clang + crack + boom + sub + descending ring, 0.6 to 1 s.
- [ ] One shared file, no jitter, Defensive bus, priority 5.
- [ ] Onlooker render without sub.
- [ ] Ducks music and other fights for the duelists.
- [ ] Blind test: guard break distinct from parry and heavy hit.
- [x] Forge VFX recipe for guard break: [[Forge Recipe - Guard Break]].

## Sources
- Vault: [[Hit Sound Layering Recipes]] (guard break: clang + crack + low boom + descending element), [[Special Moment Feedback Tiers]] (T2, crack + glass-like tail, 120 ms), [[Weapon Class Sound Sets]], [[Block Parry and Posture]].
- Violet Recording, impact sound guide: https://violetrecording.com/how-to-make-impact-sounds/
- Source Audio, impact hits (transient + body + sub): https://www.sourceaudio.com/?p=5135
- LihFolk Vault V2: "Combat Sound Design and Feedback" (outcome matrix, no jitter on learned cues).

Related: [[SFX Recipe Book]] · [[SFX Recipe - Perfect Parry]] · [[SFX Recipe - Block Thud and Chip]] · [[Game Feel MOC]]
