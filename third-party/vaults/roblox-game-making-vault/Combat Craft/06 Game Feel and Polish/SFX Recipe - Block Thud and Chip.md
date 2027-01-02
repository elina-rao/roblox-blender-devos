---
tags: [audio, sfx, recipe, block, chip, defence, outcome, combat, roblox]
source_confidence: medium-low (block anatomy and outcome rules from the vault's layering, mix and Forge notes; search terms, processing values and bank numbers are rule of thumb, not auditioned)
updated: 2026-11-05
---
# SFX Recipe - Block Thud and Chip

> [!tldr]
> - Two outcome sounds in one note. **Block thud**: a **dry, mid, dull** impact with **no flesh layer** and **no ring** for unarmed blocks (muted leather slap on a forearm), 100 to 200 ms. **Chip**: the block plus a runtime **crunch-and-grit** sweetener, for blocked hits that still chip posture or HP, total 250 to 350 ms.
> - Dry and mid is what tells the attacker "no damage". Weapon-on-weapon blocks use the per-class **clang** from [[Weapon Class Sound Sets]]; the chip sweetener sits on top of either.
> - **Never predicted**: the server outcome decides. Both duelists hear it at full, fixed loudness on the **Defensive** bus (priority 5, never ducked); onlookers get a quiet 3D copy.
> - 3 to 4 takes, small jitter (0.97 to 1.03). Chip sweetener 3 takes, no escalation.
> - Pairs with `Block_Spark` and `Block_Spark_Chip` in [[Forge Recipe - Block Spark and Perfect-Parry Flash]]: thud on f0 with the steel pop, grit tail f1 to f18 with the falling grit.

Labels and shared defaults: [[SFX Recipe Book]].

## Spec card
| | Block thud | Chip |
|---|---|---|
| Role | "Blocked, no damage" | "Blocked, but it still cost you" |
| Priority tier | 1 (danger and defence), bank priority 5 for duelists · 4 others (2) | same |
| Moment tier | T0 | T0 |
| Final length | 100 to 200 ms (unarmed); class clang 200 to 500 ms | block + 200 to 300 ms grit |
| Files | `sh_block_fist_01…04` (class clangs: `wpn_<class>_block_0n`) | `sh_chip_01…03` (runtime sweetener) |

## Layers
| Layer | What it is | Band | Length | Block | Chip sweetener |
|---|---|---|---|---|---|
| Transient | **Dropped** for unarmed (that is what separates it from a clean punch); a hard wood knock for hafted weapons | — / 1 to 4 kHz | — / 10 ms | — | — |
| Body | Muted leather slap on padding: palm on a leather sofa, glove on a pad | 150 Hz to 1.5 kHz | 80 to 150 ms | yes | — |
| Tail | Tiny cloth push | 1 to 3 kHz | 50 ms | yes, −12 dB | — |
| Crunch (sweetener) | Gravel or a stiff cardboard crush, short | 1 to 5 kHz | 40 to 80 ms | — | yes, starts 1 frame after the block |
| Grit (sweetener tail) | Fine sand or small grit trickling | 3 to 8 kHz | 150 to 250 ms | — | yes, −8 dB |
| Ring, sub, flesh | **none** | | | | |

**Free source search terms**
| Layer | Freesound (CC0 filter) | Sonniss GDC bundles | Kenney (CC0) |
|---|---|---|---|
| Body | `leather slap`, `pad hit`, `glove pad`, `cushion punch`, `palm slap leather` | `BLOCK`, `PAD HIT`, `LEATHER IMPACT` **[Unverified naming]** | Impact Sounds (soft, muffled impacts) |
| Tail | `cloth push`, `sleeve rustle` | `CLOTH` | none |
| Crunch | `gravel crunch short`, `cardboard crush`, `crunch small` | `CRUNCH`, `GRAVEL`, `CARDBOARD` | Impact Sounds (crunchy impacts) **[Unverified file names]** |
| Grit | `sand trickle`, `grit fall`, `small debris fall`, `pebbles drop` | `DEBRIS SMALL`, `SAND POUR`, `DIRT TRICKLE` | none |

## Processing chain
| Step | Value | Audacity **[Unverified]** | Reaper **[Unverified]** |
|---|---|---|---|
| Clean | High-pass 80 Hz (blocks are mid, not low) | High-Pass Filter | ReaEQ |
| Trim and fade in | Body starts on its first swing, 1 ms fade | Fade In | Item fade |
| Body EQ | Low-pass 3 kHz, −4 dB at 150 Hz (no weight), slight +2 dB at 800 Hz | Filter Curve EQ | ReaEQ |
| Compression | 4:1, fast attack 2 to 5 ms: squash it so it sounds stopped and dull | Compressor | ReaComp |
| Saturation | none | — | — |
| Reverb | none | — | — |
| Fade out | 15 to 30 ms | Fade Out | Item fade |
| Chip crunch | High-pass 800 Hz, low-pass 6 kHz | Filters | ReaEQ |
| Chip grit | High-pass 2 kHz; fade out 80 to 120 ms so it trails off | High-Pass, Fade Out | ReaEQ, item fade |
| Normalise | Block peak −1 dBFS; chip sweetener −6 dBFS (summed at runtime) | Normalize | Normalize, peak |
| Export | Mono 48 kHz | Export Multiple | Render regions |

## Variations
- Block thud: 3 to 4 takes, `PlaybackSpeed` 0.97 to 1.03, ±1 dB. Blocks repeat a lot under pressure, so takes matter more than jitter.
- Chip: 3 takes, 0.97 to 1.03; no escalation (escalating chip sounds read as "posture almost broken", which is the posture bar's job, [[Health and Posture Bars - Implementation]]).
- Optional: a "shaky block" variant (low posture) with a slightly brighter crunch, if your posture system has that state ([[Deepwoken Combat Audio and UI Cues]]).

## Sync (60 fps, f0 = server outcome at the contact point)
| Frame | VFX ([[Forge Recipe - Block Spark and Perfect-Parry Flash]]) | Block | Chip |
|---|---|---|---|
| f0 | steel pop (3 f) + sparks | body on the first sample | block plays |
| f1 | chip: grit starts falling | | crunch (sweetener) |
| f1 to f18 | grit falls | | grit tail |
| f12 / f18 | block / chip VFX end | block file ends ≈ f9 to f12 | grit fades out by ≈ f18 to f20 |
Blocks get a **shorter, duller** hit-stop than hits ([[Hit-Stop and Impact Frames]]); the sound is never paused by it.

## Roblox playback
- Outcome sounds come from the server's **reliable** `CombatOutcome` RemoteEvent ([[Combat Audio in Roblox - Sound vs Audio API]]). Never on the attacker's prediction.
- **Duelists (attacker and blocker):** 2D bank on the **Defensive** bus, priority 5, same loudness for every player whatever their weapon cosmetics.
- **Onlookers:** `@far` 3D on the Combat bus, priority 2, 0.7×, roll-off 8 to 12 / 120 to 150 (parry-block category).
- Chip plays the block bank and `sh_chip` together.

```lua
-- UNTESTED; placeholder ids
sh_block_fist = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.9, volumeJitterDb = 1.0,
	pitchMin = 0.97, pitchMax = 1.03, priority = 5, minGap = 0.03, bus = "Defensive", spatial = false },
sh_chip = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.7, volumeJitterDb = 1.0,
	pitchMin = 0.97, pitchMax = 1.03, priority = 5, minGap = 0.05, bus = "Defensive", spatial = false },
["sh_block_fist@far"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.6, volumeJitterDb = 1.0,
	pitchMin = 0.97, pitchMax = 1.03, priority = 2, minGap = 0.03, bus = "Combat", spatial = true, near = 10, far = 130 },
```

## Common mistakes
- A block that sounds like a softer hit: the attacker can't tell they did no damage.
- Ring on an unarmed block; ring belongs to weapon clangs and the parry.
- Predicting the block on the attacker's client, then correcting to "hit".
- Chip as a separate full impact instead of a sweetener, doubling voices.
- Blocks ducked under ability sounds.

## Checklist
- [ ] Block: dry, mid, no flesh, no ring (unarmed); class clangs for weapons.
- [ ] Chip = block + crunch/grit sweetener, aligned to the falling grit.
- [ ] Server outcome only; Defensive bus, priority 5, never ducked.
- [ ] Visual twin present (steel spark) for players with sound off.
- [ ] Blind test: hit vs block vs chip vs parry named correctly.

## Sources
- Vault: [[Hit Sound Layering Recipes]] (clang, unarmed block), [[Weapon Class Sound Sets]] (block row), [[Combat Mix and Priority]] (tier 1, Defensive bus), [[Block Parry and Posture]], [[Forge Recipe - Block Spark and Perfect-Parry Flash]].
- Violet Recording, impact sound guide: https://violetrecording.com/how-to-make-impact-sounds/
- Kenney, Impact Sounds (CC0): https://kenney.nl/assets/impact-sounds
- LihFolk Vault V2: "Combat Sound Design and Feedback" (outcome matrix: blocked = dry, no flesh layer; never predict block).

Related: [[SFX Recipe Book]] · [[SFX Recipe - Parry Ring]] · [[SFX Recipe - Guard Break]] · [[Game Feel MOC]]
