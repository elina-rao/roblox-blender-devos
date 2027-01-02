---
tags: [audio, sfx, recipe, impact, fists, heavy, ender, sub, combat, roblox]
source_confidence: medium-low (heavy-hit anatomy from the vault's layering note and impact guides; search terms, processing values and bank numbers are rule of thumb, not auditioned)
updated: 2026-11-05
---
# SFX Recipe - Fist Hit Heavy

> [!tldr]
> - The M1 ender, heavy punch or kick: the light punch's **knuckle transient** plus a **deeper thump**, an **air burst** and a short **sub drop** that fills the hit-stop. 300 to 500 ms baked, sub as a separate runtime layer.
> - **Weight comes from layers, not volume.** Peak the same as the light hit (−1 dBFS); the heavy sounds bigger because it has more low end and a tail, not because it is louder.
> - The **sub fills the hit-stop**. Silence during a freeze reads as a bug.
> - 3 to 4 takes, pitch 0.97 to 1.03, ±1 dB, played at **base pitch** at the end of an escalating string.
> - Pairs with [[Forge Worked Example - Full Punch Impact]] (`Punch_Impact`): transient on f0, sub under the hit-stop and shake, tail under the ring and rocks.

Labels and shared defaults: [[SFX Recipe Book]].

## Spec card
| | |
|---|---|
| Role | "That one hurt": M1 ender, heavy punch, kick knockback |
| Priority tier | 2 own (bank priority 4) · 3 opponent (3) · 4 others (2) |
| Moment tier | T0 (a counter-hit on it adds the T1 sweetener) |
| Final length | 300 to 500 ms baked; sub 150 to 300 ms |
| Files | `wpn_fist_hit_heavy_01…04` + shared `sh_sub_thump_01…02` |

## Layers
| Layer | What it is | Band | Length | Level |
|---|---|---|---|---|
| Transient | Knuckle crack or wood snap, a touch brighter than the light hit | 2 to 6 kHz | 10 to 20 ms | 0 dB |
| Body | Heavy bag thump or big leather punch, pitched down 2 to 3 st | 80 Hz to 1 kHz | 150 to 250 ms | −1 dB |
| Air burst (sweetener) | Short low whoomp: a pitched-down air puff or a fast reversed whoosh cut at the peak | 200 Hz to 2 kHz | 80 to 150 ms | −6 dB |
| Tail | Body shake, cloth flap, a few dust grains (knockback) | 1 to 5 kHz | 150 to 250 ms | −10 dB |
| Sub (runtime) | Sine 70 → 45 Hz drop or a filtered kick, high-passed below 30 Hz | 30 to 80 Hz | 150 to 300 ms | separate file, −6 dBFS peak |

**Free source search terms**
| Layer | Freesound (CC0 filter) | Sonniss GDC bundles | Kenney (CC0) |
|---|---|---|---|
| Transient | `bone crack`, `wood snap`, `knuckle crack loud` | `CRACK`, `SNAP`, `BONE` **[Unverified naming]** | Impact Sounds (hard wood impacts) |
| Body | `heavy punch`, `punching bag`, `body blow`, `thud heavy`, `boxing bag` | `PUNCH HEAVY`, `BODY IMPACT`, `FIGHT` | Impact Sounds (heavy soft impacts) |
| Air burst | `air burst`, `whoomp`, `pressure puff`, `whoosh reverse short` | `WHOOSH IMPACT`, `AIR BURST` | none |
| Tail | `cloth flap`, `dust small`, `body fall short` | `CLOTH`, `DEBRIS SMALL` | RPG Audio cloth **[Unverified]** |
| Sub | Make it: a sine sweep in Audacity (Generate → Tone or Chirp) or ReaSynth; or `kick drum sub`, `808 kick` (CC0) | `LOW END`, `SUB DROP`, `BOOM` | none |

## Processing chain
| Step | Value | Audacity **[Unverified]** | Reaper **[Unverified]** |
|---|---|---|---|
| Clean | High-pass 35 Hz (not on the sub) | High-Pass Filter | ReaEQ |
| Trim and fade in | Transient on the first sample, 1 ms fade | Fade In | Item fade |
| Body EQ | Low-pass 2.5 kHz, +3 dB at 120 Hz, −3 dB at 450 Hz | Filter Curve EQ | ReaEQ |
| Body pitch | −2 to −3 st with Change Speed (slower, bigger) | Change Speed | Playback rate, preserve pitch off |
| Air burst | High-pass 200 Hz, start 5 ms after the transient (not on it) | Time Shift | Nudge item |
| Saturation | Moderate on body and air burst, gives the low end harmonics phones can play | Distortion → Soft Clipping | JS: Saturation 20 % |
| Glue | 4:1, attack 10 to 15 ms, release 80 ms, 3 to 4 dB reduction | Compressor | ReaComp on folder |
| Reverb | None on the 3D copy. 2D own copy: optional 5 % wet short room, tail under 0.3 s | Reverb, room size small, wet low | ReaVerbate, small, low wet |
| Fade out | 60 to 100 ms | Fade Out | Item fade |
| Sub file | Sine 70 → 45 Hz over 200 ms, 1 ms fade in, 80 ms fade out, high-pass 30 Hz, peak −6 dBFS | Generate → Chirp, then Fade Out | ReaSynth + pitch envelope, or a kick sample |
| Normalise | Baked hit peak −1 dBFS; sub −6 dBFS (it is summed at runtime) | Normalize | Normalize, peak |

## Variations
- 3 to 4 baked takes (swap body and air-burst takes). 2 sub takes shared with every heavy in the game.
- `PlaybackSpeed` 0.97 to 1.03, ±1 dB; the sub never jitters (pitch changes on a sub change perceived weight).
- No escalation on the ender: base pitch after the climbing M1s ([[Weapon Class Sound Sets]]).

## Sync (60 fps, f0 = confirmed heavy hit)
| Frame | VFX ([[Forge Worked Example - Full Punch Impact]]) | Sound |
|---|---|---|
| f−18 to f0 | wind-up | heavy whoosh swells ([[SFX Recipe - Whoosh Light and Heavy]]) |
| f0 | flash, star burst, hit-stop starts | transient + sub start on the same frame |
| hit-stop | freeze, shake | body and sub fill it; nothing is paused |
| after the stop | ring, rocks, knockback | air burst done, tail under the ring |
| ≈ f24 to f30 | | file ends |
Music and ambience duck 3 to 6 dB, attack 10 ms, release 250 to 500 ms ([[Combat Mix and Priority]]).

## Roblox playback
- Audio API via `CombatAudio`. Two banks fire together: the baked hit and `sh_sub` (2D for the attacker and the victim only; onlookers get **no** sub, per the "others' fights are simpler" rule).
- Roll-off: M1 range 6 to 10 / 80 to 120 for the hit; the onlooker `@far` copy plays without the sub.
- Who hears: attacker predicted 2D; victim server-confirmed (`@3d` + 2D sub); onlookers `@far` via the unreliable broadcast.

```lua
-- UNTESTED; placeholder ids
fist_hit_heavy = { ids = { "rbxassetid://REPLACE_ME" }, volume = 1.0, volumeJitterDb = 1.0,
	pitchMin = 0.97, pitchMax = 1.03, priority = 4, minGap = 0.05, bus = "Combat", spatial = false },
sh_sub = { ids = { "rbxassetid://REPLACE_ME", "rbxassetid://REPLACE_ME" }, volume = 0.8, volumeJitterDb = 0,
	pitchMin = 1, pitchMax = 1, priority = 4, minGap = 0.12, bus = "Combat", spatial = false },
```

## Common mistakes
- Making the heavy louder instead of fuller; it then clips or makes the light hits feel weak.
- A sub that starts a few ms after the transient: you hear a flam.
- Sub content below 30 Hz that phones can't play and that eats headroom.
- Sending the sub to onlookers, so a crowded server rumbles constantly.
- Silence during a long hit-stop.

## Checklist
- [ ] Transient and sub aligned on one sample; sub high-passed at 30 Hz.
- [ ] Peak equal to the light hit; heavier by layers only.
- [ ] Sub plays only for the attacker and victim.
- [ ] Music duck on heavy hits.
- [ ] Phone check: the thump still reads through saturation harmonics.

## Sources
- Vault: [[Hit Sound Layering Recipes]] (heavy slam with sub, sub fills the hit-stop), [[Weapon Class Sound Sets]], [[Editing and Mastering Combat SFX]], [[Combat Mix and Priority]], [[Hit-Stop and Impact Frames]].
- Violet Recording, impact sound guide (transient, body, low layer): https://violetrecording.com/how-to-make-impact-sounds/
- Source Audio, "Audio Production Essentials: How to Create Impact Hits" (transient + body + sub, glued): https://www.sourceaudio.com/?p=5135
- LihFolk Vault V2: "Combat Sound Design and Feedback" (hit-stop and sound), "Spatial Audio and Mixing" (onlookers simpler).

Related: [[SFX Recipe Book]] · [[SFX Recipe - Fist Hit Light]] · [[SFX Recipe - Ground Slam and Crater]] · [[Game Feel MOC]]
