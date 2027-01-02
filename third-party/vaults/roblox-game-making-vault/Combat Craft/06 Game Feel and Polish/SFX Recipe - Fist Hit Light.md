---
tags: [audio, sfx, recipe, impact, fists, m1, blunt, combat, roblox]
source_confidence: medium-low (blunt-thud anatomy from the vault's layering note and impact-sound guides; search terms, processing values and bank numbers are rule of thumb, not auditioned)
updated: 2026-11-05
---
# SFX Recipe - Fist Hit Light

> [!tldr]
> - The M1 punch that plays most often in the game: **knuckle click + leather punch + a hint of cloth**, 120 to 200 ms, **dull, dry, no ring, no sub**. Dull reads as blunt.
> - It has to be short: fist hit-stop is 1 to 2 frames and M1 gaps are 0.25 to 0.4 s, so anything with a long tail piles up in a 4-hit string.
> - **Transient on the first sample** (within 1 to 5 ms), peak-normalised to −1 dBFS, mono, 4 to 5 takes, pitch 0.95 to 1.05, ±1.5 dB, +1 semitone per string step.
> - The attacker **predicts** this neutral contact locally (2D). The victim and onlookers hear the server-confirmed copy in 3D. Never predict hurt, crit or block.
> - Pairs with [[Forge Recipe - Punch Impact Light Variant]]: transient on the `Hit` marker at f0, with the white flash f0 to f3.

Labels and shared defaults: [[SFX Recipe Book]].

## Spec card
| | |
|---|---|
| Role | "That connected" for unarmed M1s 1 to 3 |
| Priority tier | 2 own hit (bank priority 4) · 3 opponent (3) · 4 others (2) |
| Moment tier | T0 hit stack |
| Final length | 120 to 200 ms |
| Files | `wpn_fist_hit_01…05` |
| Hit-stop it sits in | 1 to 2 frames ([[Weapon Class Sound Sets]]) |

## Layers
| Layer | What it is | Band | Length | Level |
|---|---|---|---|---|
| Transient | Knuckle crack, wood click or snapped celery, low-passed | 2 to 6 kHz | 5 to 20 ms | 0 dB (sets the timing) |
| Body | Leather jacket punch, sandbag or slapped meat; peak around 150 to 300 Hz | 100 Hz to 1 kHz | 80 to 150 ms | −2 dB |
| Tail | Short cloth rustle or body shake | 1 to 4 kHz | 50 to 100 ms | −10 dB |
| Sweetener | none on light hits (counter-hit adds one, [[Special Moment Feedback Tiers]]) | | | |
| Sub | **none**. Subs are for heavies and slams only | | | |

**Free source search terms**
| Layer | Freesound (CC0 filter) | Sonniss GDC bundles | Kenney (CC0) |
|---|---|---|---|
| Transient | `knuckle crack`, `celery snap`, `wood click short`, `finger snap dry` | `FOLEY SNAP`, `CRACK SMALL`, `BONE CRACK` (**[Unverified]** naming varies) | Impact Sounds pack (130 files, CC0): short wood and soft impacts as transient layers |
| Body | `punch leather`, `jacket punch`, `sandbag hit`, `meat slap`, `body punch` | `PUNCH`, `BODY HIT`, `FIGHT IMPACT`, `HAND COMBAT` | Impact Sounds: soft/"punch"-style impacts **[Unverified file names]** |
| Tail | `cloth rustle short`, `jacket movement`, `fabric shake` | `CLOTH`, `FABRIC` | RPG Audio cloth **[Unverified]** |

Pixflow's guide says fight audio usually stacks two to four impacts and warns against repeating one punch at one level **[Guide]**. Three layers is the top end for a light hit.

## Processing chain
| Step | Value | Audacity **[Unverified]** | Reaper **[Unverified]** |
|---|---|---|---|
| Clean | High-pass 40 Hz on all layers | High-Pass Filter | ReaEQ high-pass |
| Trim | Each layer starts on its transient | Delete, Z | Item edges |
| Fade in | 0.5 to 1 ms | Fade In | Item fade handle |
| Transient EQ | High-pass 1.5 kHz, low-pass 8 kHz (blunt, no sizzle) | High-Pass + Low-Pass Filter | ReaEQ HP + LP bands |
| Body EQ | Low-pass 2 kHz; +2 dB at 200 Hz; cut 400 to 600 Hz boxiness −3 dB | Filter Curve EQ | ReaEQ |
| Tail EQ | High-pass 300 Hz | High-Pass Filter | ReaEQ |
| Align | All transient peaks on one sample | Time Shift tool + label | Snap items to a marker |
| Pitch | Body −1 to −2 st for a fuller fist; transient untouched | Change Pitch | Item pitch adjust |
| Saturation | Light, on the body only, so it survives phones | Distortion → Soft Clipping, low | JS: Saturation 10 to 15 % |
| Glue | 3:1, attack 10 ms (transient passes), release 50 ms, 2 to 3 dB reduction | Compressor | ReaComp on the folder |
| Reverb | None (3D sounds stay dry) | — | — |
| Fade out | 15 to 30 ms | Fade Out | Item fade |
| Normalise | Peak −1 dBFS | Normalize | Normalize, peak |
| Export | Mono, 48 kHz, one file per variant | Export Multiple | Render regions |

## Variations
- **4 to 5 takes**, built by swapping the transient or body take ([[Editing and Mastering Combat SFX]]).
- `PlaybackSpeed` 0.95 to 1.05, volume ±1.5 dB, never the same take twice in a row.
- String escalation: M1 1 base, M1 2 ×1.059, M1 3 ×1.122; the 4th hit is the heavy recipe ([[SFX Recipe - Fist Hit Heavy]]). Multiply escalation by jitter.

## Sync (60 fps, f0 = Styl `Hit` marker / confirmed hit)
| Frame | VFX ([[Forge Recipe - Punch Impact Light Variant]]) | Sound |
|---|---|---|
| f−4 to f0 | — | light whoosh peaks ([[SFX Recipe - Whoosh Light and Heavy]]) |
| f0 | flash (to f3) | transient on the first sample (`startOffset` 0 if trimmed) |
| f0 to f2 | 1 to 2 f hit-stop | body plays through the stop; never paused |
| f1 to f15 | sparks | body decays, cloth tail |
| f10 to f12 | — | file ends (≈ 180 ms) |
| f27 | VFX clear | silent before the next M1 |
Onlookers get the server broadcast 50 to 150 ms late by design; that is fine for them, never for the attacker.

## Roblox playback
- Audio API, `CombatAudio` pooled player ([[Combat Audio in Roblox - Sound vs Audio API]]). Bank triplet per [[SFX Recipe Book]].
- **Attacker:** 2D bank on the own client-side hit test (predicted neutral contact).
- **Victim:** `@3d` bank on the server's hit event (reliable), plus the victim's own 2D hurt sound (not in this recipe).
- **Onlookers:** `@far` bank from the server's `UnreliableRemoteEvent` broadcast, 0.7× volume.
- Roll-off: M1 category, 6 to 10 studs full, silent at 80 to 120. `minGap` 0.03 s stops 20 copies in one frame.

```lua
-- UNTESTED; placeholder ids
fist_hit = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.9, volumeJitterDb = 1.5,
	pitchMin = 0.95, pitchMax = 1.05, priority = 4, minGap = 0.03, bus = "Combat", spatial = false },
["fist_hit@3d"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.85, volumeJitterDb = 1.5,
	pitchMin = 0.95, pitchMax = 1.05, priority = 3, minGap = 0.03, bus = "Combat", spatial = true, near = 8, far = 100 },
["fist_hit@far"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.6, volumeJitterDb = 1.5,
	pitchMin = 0.95, pitchMax = 1.05, priority = 2, minGap = 0.03, bus = "Combat", spatial = true, near = 6, far = 80 },
```
Call `CombatAudio.play("fist_hit", nil, 1.059 ^ (step - 1))` for the escalation.

## Common mistakes
- Ring or metal in a fist hit: it reads as "blocked".
- A sub on every jab, leaving nothing for enders and slams.
- 10 to 30 ms of silence at the file head (or MP3 padding): every punch feels late.
- One file with pitch jitter only; a 4-hit string sounds like a machine gun.
- Victim hears a predicted hit that the server then rejected.

## Checklist
- [ ] 4 to 5 takes, 120 to 200 ms, transient on the first samples.
- [ ] No ring, no sub, no reverb.
- [ ] Escalation +1 st per step, capped.
- [ ] Attacker predicted (2D), victim and onlookers server-driven (3D).
- [ ] Blind test: distinct from block thud and blade hit with eyes closed.

## Sources
- Vault: [[Hit Sound Layering Recipes]] (blunt thud), [[Weapon Class Sound Sets]] (fists row), [[Editing and Mastering Combat SFX]], [[Client Prediction of Combat Feedback]], [[Fists and Martial Arts]].
- Violet Recording, "How to Make Impact and Hit Sounds": https://violetrecording.com/how-to-make-impact-sounds/
- Pixflow, punch and impact sound effects for fight scenes (two to four stacked impacts; vary repeats): https://pixflow.net/blog/punch-impact-sound-effects-for-fight-scenes/
- Kenney, Impact Sounds (130 files, CC0): https://kenney.nl/assets/impact-sounds
- LihFolk Vault V2: "Combat Sound Design and Feedback" (predict only the neutral contact), lihfolk-sfx skill (onset within ~10 ms).

Related: [[SFX Recipe Book]] · [[SFX Recipe - Fist Hit Heavy]] · [[SFX Recipe - Block Thud and Chip]] · [[Game Feel MOC]]
