---
tags: [audio, sfx, recipe, parry, signature, defence, outcome, combat, roblox]
source_confidence: medium-low (parry-ring anatomy and "identical every time" rule from the vault's layering and Deepwoken notes; search terms, processing values and bank numbers are rule of thumb, not auditioned)
updated: 2026-11-05
---
# SFX Recipe - Parry Ring

> [!tldr]
> - **The signature sound of the game.** Players learn it and listen for it. Sharp metal transient + a **clean tonal ring** with a clear pitch + a short **rising** sweep, 400 to 800 ms.
> - **Identical every time**: no pitch or volume jitter, 1 take (2 at most, near-identical). A symbol that changes stops being a symbol. Design it **in-house** from CC0 parts; never sound like Deepwoken's or an anime's parry.
> - Server-confirmed only, heard by **both duelists** at fixed loudness on the never-ducked **Defensive** bus (priority 5). The parry **attempt** gets a quiet local whoosh at input; that is a different sound.
> - Unarmed parries may add a small dull flavour layer, but the ring core stays the same for every class.
> - Pairs with `Parry_Spark` (T1) in [[Forge Recipe - Block Spark and Perfect-Parry Flash]]: transient with the 5-frame star at f0, ring tail under the ring opening f1 to f10 and beyond.

Labels and shared defaults: [[SFX Recipe Book]]. The louder T2 version is [[SFX Recipe - Perfect Parry]].

## Spec card
| | |
|---|---|
| Role | "The turn swapped": a successful parry |
| Priority tier | 1, bank priority 5 (nothing steals it) · onlookers 2 |
| Moment tier | T1 Accent ([[Special Moment Feedback Tiers]]) |
| Final length | 400 to 800 ms |
| Files | `sh_parry_ring_01` (+ `sh_parry_attempt_01…03` for the input whoosh) |
| Hit-stop | 60 to 90 ms total for both |

## Layers
| Layer | What it is | Band | Length | Level |
|---|---|---|---|---|
| Transient | Hard metal strike: pipe or anvil hit, high-passed | 2 to 8 kHz | 5 to 15 ms | 0 dB |
| Body | Short bright clash: two blades or metal bars struck | 500 Hz to 5 kHz | 60 to 120 ms | −3 dB |
| Tail (the ring) | **Tonal** ring with a clear pitch: tuning fork, bell, singing bowl strike, struck sword with a clean note. Pick a pitch around 1 to 2 kHz with harmonics up to 4 kHz (phones) | 1 to 4 kHz fundamental + partials | 350 to 700 ms | −4 dB |
| Sweetener | Short **rising** sweep (a reversed shimmer or a pitch bend +3 to +5 st over 150 ms) under the ring's start | 2 to 8 kHz | 120 to 200 ms | −10 dB |
| Sub | none on the T1 parry (the perfect parry adds it) | | | |

**Free source search terms**
| Layer | Freesound (CC0 filter) | Sonniss GDC bundles | Kenney (CC0) |
|---|---|---|---|
| Transient | `anvil hit`, `pipe hit metal`, `metal strike`, `sword clash` | `METAL IMPACT`, `ANVIL`, `SWORD CLASH` **[Unverified naming]** | Impact Sounds (metal impacts) |
| Body | `sword clash`, `blade hit blade`, `metal bar strike` | `SWORD HIT`, `BLADE CLASH`, `METAL HIT` | Impact Sounds (metal plates) **[Unverified file names]** |
| Ring | `tuning fork`, `singing bowl strike`, `bell ding clean`, `sword ring`, `glass ring` | `BELL`, `TUNING FORK`, `METAL RING`, `RESONANCE` | none |
| Sweetener | `shimmer`, `reverse cymbal short`, `magic rise short`, `sparkle swell` | `SHIMMER`, `RISER SHORT`, `MAGIC` | none |

## Processing chain
| Step | Value | Audacity **[Unverified]** | Reaper **[Unverified]** |
|---|---|---|---|
| Clean | High-pass 200 Hz on all layers | High-Pass Filter | ReaEQ |
| Trim and fade in | Transient on the first sample, 0.5 ms | Fade In | Item fade |
| Transient EQ | High-pass 1.5 kHz | High-Pass | ReaEQ |
| Ring tuning | Pitch the ring to one chosen note and keep it for every parry asset forever (write the note in the manifest) | Change Pitch (semitones) | Item pitch, or ReaPitch |
| Ring EQ | Notch inharmonic clutter so one note dominates; gentle −3 dB at 6 kHz to soften fizz | Filter Curve EQ | ReaEQ narrow bells |
| Sweetener | Reverse a short shimmer or apply a +3 to +5 st pitch envelope; start 10 ms after the transient | Reverse, Change Pitch | Item reverse, pitch envelope |
| Saturation | Light on the body for bite | Soft Clipping, low | JS: Saturation 10 % |
| Glue | 2:1, attack 10 ms, release 150 ms | Compressor | ReaComp |
| Reverb | Small plate, 8 to 12 % wet, decay under 0.6 s. Exception to "dry for 3D": the ring's tail is part of the symbol, so bake it identically for every listener | Reverb, small room, wet low | ReaVerbate or ReaVerb, low wet |
| Fade out | 150 to 250 ms (let the ring die, not cut) | Fade Out | Item fade |
| Normalise | Peak −1 dBFS | Normalize | Normalize, peak |
| Export | Mono 48 kHz (WAV if OGG smears the ring's attack) | Export | Render |

## Variations
- **1 take.** If you must have 2, they differ only in the transient take; the ring and its pitch are identical.
- **No jitter.** `PlaybackSpeed` 1, `volumeJitterDb` 0.
- **Parry attempt** (input whoosh, local only): 3 takes, quiet, short (80 to 120 ms), jitter allowed; it must never resemble the ring.

## Sync (60 fps, f0 = server outcome)
| Frame | VFX (`Parry_Spark`) | Sound |
|---|---|---|
| input | — | parry attempt whoosh (local, quiet) |
| f0 | amber star (5 f) + streaks | transient + body |
| f1 to f10 | ring opens | the tonal ring blooms; rising sweep f1 to f10 |
| f0 to ≈ f5 | 60 to 90 ms shared hit-stop | ring continues through it |
| ≈ f24 to f48 | — | ring fades out |
Deepwoken's parry spark stays bright about 5 to 6 frames ([[Deepwoken Parry Feint and Posture Numbers]]); the transient and body sit inside that window, the ring outlives it.

## Roblox playback
- From the reliable `CombatOutcome` remote; never predicted ([[Client Prediction of Combat Feedback]]).
- **Duelists:** 2D, **Defensive** bus, priority 5, fixed volume. **Onlookers:** `@far` 3D, Combat bus, priority 2, roll-off 8 to 12 / 120 to 150, 0.7×.
- Optional: duck other fights 4 to 6 dB for 300 ms for the duelists ([[Combat Mix and Priority]]).
- **Auto-parry risk:** cheats listen to the same cues. The ring is played after the result, so it leaks nothing; the incoming **telegraph** is what auto-parry reads ([[Auto-Parry Detection and Cue Design]]).

```lua
-- UNTESTED; placeholder ids
sh_parry_ring = { ids = { "rbxassetid://REPLACE_ME" }, volume = 1.0, volumeJitterDb = 0,
	pitchMin = 1, pitchMax = 1, priority = 5, minGap = 0.1, bus = "Defensive", spatial = false },
["sh_parry_ring@far"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.7, volumeJitterDb = 0,
	pitchMin = 1, pitchMax = 1, priority = 2, minGap = 0.1, bus = "Combat", spatial = true, near = 10, far = 150 },
sh_parry_attempt = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.5, volumeJitterDb = 1.5,
	pitchMin = 0.96, pitchMax = 1.04, priority = 3, minGap = 0.1, bus = "Combat", spatial = false },
```

## Common mistakes
- Pitch-randomised parry rings.
- Per-class parry sounds players can't learn as one cue.
- Reusing the parry ring's pitch for a UI "ready" blip.
- Copying a recognisable parry from Deepwoken, Sekiro or an anime.
- Parry ducked under ability sounds or stolen by a distant hit.
- Playing the ring on the parry attempt instead of the result.

## Checklist
- [ ] One ring, one fixed pitch, written in the manifest.
- [ ] No jitter; Defensive bus; priority 5.
- [ ] Attempt whoosh separate, quiet, local.
- [ ] Phone check: the ring's fundamental or partials sit in 1 to 4 kHz.
- [ ] Blind test: fresh players name "parry" by sound alone.

## Sources
- Vault: [[Hit Sound Layering Recipes]] (parry ring, keep it identical), [[Weapon Class Sound Sets]] (shared outcome sounds), [[Deepwoken Combat Audio and UI Cues]], [[Special Moment Feedback Tiers]], [[Free Combat SFX Sources and Licences]] (design signature sounds in-house).
- Freesound FAQ (CC0): https://freesound.org/help/faq/
- Deepwoken Wiki, Combat Mechanics (parry sound cue): https://deepwoken.fandom.com/wiki/Combat_Mechanics
- LihFolk Vault V2: "Combat Sound Design and Feedback" (a symbol that changes stops being a symbol), lihfolk-sfx skill (no jitter on signature cues).

Related: [[SFX Recipe Book]] · [[SFX Recipe - Perfect Parry]] · [[SFX Recipe - Block Thud and Chip]] · [[Game Feel MOC]]
