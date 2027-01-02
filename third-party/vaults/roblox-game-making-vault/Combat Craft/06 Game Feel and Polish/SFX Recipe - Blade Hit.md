---
tags: [audio, sfx, recipe, impact, blade, sword, katana, m1, combat, roblox]
source_confidence: medium-low (blade-bite anatomy from the vault's layering note and weapon-sound guides; search terms, processing values and bank numbers are rule of thumb, not auditioned)
updated: 2026-11-05
---
# SFX Recipe - Blade Hit

> [!tldr]
> - A sword or katana connecting with a body: **bright tick + wet cut + short cloth or spray tail**, 150 to 300 ms. **No metal ring**: ring means "blocked" ([[SFX Recipe - Block Thud and Chip]]).
> - Bright, short and wet versus the fist's dull and dry. The two must be told apart with eyes closed.
> - 4 takes, pitch 0.95 to 1.05, ±1.5 dB, +1 st per string step. A crit adds a **tonal "shing" sting** that is never pitch-jittered (not part of this file).
> - Predicted for the attacker (2D) on the client hit test; server-confirmed copies for victim (3D) and onlookers (3D, 0.7×).
> - Pairs with [[Forge Recipe - Light Slash Arc]]: transient at the **contact frame f2**, two frames after the `Slash` marker.

Labels and shared defaults: [[SFX Recipe Book]]. Daggers and greatswords reuse the recipe with the changes in [[Weapon Class Sound Sets]].

## Spec card
| | |
|---|---|
| Role | "The blade bit": sword and katana M1s |
| Priority tier | 2 own (4) · 3 opponent (3) · 4 others (2) |
| Moment tier | T0 |
| Final length | 150 to 300 ms |
| Files | `wpn_sword_hit_flesh_01…04` (+ `wpn_sword_crit_01`, separate) |
| Hit-stop | 2 to 4 frames |

## Layers
| Layer | What it is | Band | Length | Level |
|---|---|---|---|---|
| Transient | Bright tick or snap: whip crack, small knife tap on wood, celery snap | 3 to 8 kHz | 10 to 20 ms | 0 dB |
| Body | Wet cut: cabbage or melon stab, cloth tear, meat slice | 200 Hz to 3 kHz | 80 to 150 ms | −2 dB |
| Tail | Short cloth flutter or liquid spray (keep it PG: no gore squelch) | 2 to 8 kHz | under 300 ms (often 80 to 150) | −10 dB |
| Edge (optional) | Very faint airy "shhk" of the blade passing through, not a ring | 4 to 10 kHz | 40 to 80 ms | −14 dB |
| Sub | none | | | |

**Free source search terms**
| Layer | Freesound (CC0 filter) | Sonniss GDC bundles | Kenney (CC0) |
|---|---|---|---|
| Transient | `whip crack short`, `knife tap`, `celery snap`, `stick snap` | `WHIP`, `SNAP`, `CRACK SMALL` **[Unverified naming]** | Impact Sounds (sharp light impacts) |
| Body | `cabbage stab`, `melon stab`, `vegetable cut`, `cloth tear`, `knife stab meat` | `STAB`, `SLICE`, `FLESH`, `GORE LIGHT` (pick the least squishy) | none |
| Tail | `cloth flutter`, `fabric rip short`, `water splash small` | `CLOTH`, `FABRIC TEAR`, `LIQUID SPLASH SMALL` | none |
| Edge | `sword swish`, `blade slice air` | `SWORD SLICE`, `BLADE SWISH` | none |

## Processing chain
| Step | Value | Audacity **[Unverified]** | Reaper **[Unverified]** |
|---|---|---|---|
| Clean | High-pass 60 Hz on everything | High-Pass Filter | ReaEQ |
| Trim and fade in | Transient on the first sample, 0.5 to 1 ms fade | Fade In | Item fade |
| Transient EQ | High-pass 2 kHz; +2 dB shelf at 6 kHz | High-Pass, Filter Curve | ReaEQ |
| Body EQ | Band 200 Hz to 4 kHz; −3 dB at 300 Hz to keep it from going "thuddy" | Filter Curve EQ | ReaEQ |
| Tail EQ | High-pass 500 Hz | High-Pass Filter | ReaEQ |
| Pitch | Body +1 to +2 st for katanas, −1 st for longswords | Change Pitch | Item pitch |
| Saturation | none or very light (brightness already cuts through) | — | — |
| Glue | 3:1, attack 5 to 10 ms, release 40 ms | Compressor | ReaComp |
| Reverb | None | — | — |
| Fade out | 20 to 50 ms | Fade Out | Item fade |
| Normalise | Peak −1 dBFS | Normalize | Normalize, peak |
| Export | Mono 48 kHz | Export Multiple | Render regions |
Check the sum for harshness at 2 to 4 kHz on cheap earbuds: blade hits fire often and fatigue fast (15-minute fatigue test, [[Combat Mix and Priority]]).

## Variations
- 4 takes; swap body and transient takes, offset the tail ±10 ms.
- `PlaybackSpeed` 0.95 to 1.05, ±1.5 dB, no repeats in a row. Daggers: 5 to 6 takes, 0.92 to 1.08, total under 150 ms. Greatswords: deep chop + body thump, 0.97 to 1.03, sub on enders only.
- Escalation +1 st per M1, cap 4; ender at base pitch plus a tail.

## Sync (60 fps, f0 = `Slash` marker, contact f2)
| Frame | VFX ([[Forge Recipe - Light Slash Arc]]) | Sound |
|---|---|---|
| f−6 to f2 | glint (f0 to f6) | whoosh swell, peak by f2 ([[SFX Recipe - Whoosh Light and Heavy]]) |
| **f2** | arc appears at contact | transient on the first sample |
| f2 to f6 | 2 to 4 f hit-stop | body through the stop |
| f3 to f13 | wind streaks | tail |
| ≈ f14 to f20 | arc fades, screen clear at f20 | file ends |
If your hit test fires on the `Slash` marker rather than at true contact, delay the hit sound by 2 frames (`task.delay(2/60)`) or put the marker on the contact frame; a hit sound 33 ms before the arc is "early", which reads worse than late.

## Roblox playback
- Audio API `CombatAudio`, bank triplet ([[SFX Recipe Book]]). Emit at the **blade contact point** (the hit position from the hitbox), not the attacker's root; for spears this matters most.
- Roll-off M1: 6 to 10 studs full, silent at 80 to 120.

```lua
-- UNTESTED; placeholder ids
sword_hit = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.9, volumeJitterDb = 1.5,
	pitchMin = 0.95, pitchMax = 1.05, priority = 4, minGap = 0.03, bus = "Combat", spatial = false },
["sword_hit@3d"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.85, volumeJitterDb = 1.5,
	pitchMin = 0.95, pitchMax = 1.05, priority = 3, minGap = 0.03, bus = "Combat", spatial = true, near = 8, far = 100 },
```

## Common mistakes
- A metal ring on flesh hits, which tells the attacker "blocked".
- Gore squelch that pushes the game's maturity questionnaire; a cloth tear sells the cut.
- Too bright and too frequent: ear fatigue by minute ten.
- Hit sound fired on the `Slash` marker two frames before the arc lands.
- Crit sting baked into the hit, so it gets pitch-jittered.

## Checklist
- [ ] Bright, short, wet; no ring.
- [ ] 4 takes, jitter and escalation set; crit sting separate and fixed pitch.
- [ ] Transient lands on the contact frame, not the marker before it.
- [ ] Emitted at the contact point.
- [ ] Blind test: blade vs fist vs block named correctly.

## Sources
- Vault: [[Hit Sound Layering Recipes]] (blade bite), [[Weapon Class Sound Sets]] (sword, dagger, greatsword rows), [[Swords and Katanas]], [[Editing and Mastering Combat SFX]].
- Violet Recording, "How to Design Weapon Sounds for Games": https://violetrecording.com/how-to-design-weapon-sounds/
- Violet Recording, impact sound guide: https://violetrecording.com/how-to-make-impact-sounds/
- A Sound Effect, God of War sound interview (simple layers pushed up to sell speed; reworked fleshy hits): https://asoundeffect.com/god-of-war-sound/
- LihFolk Vault V2: "Combat Sound Design and Feedback" (outcome matrix: blocked = dry, no flesh layer).

Related: [[SFX Recipe Book]] · [[SFX Recipe - Block Thud and Chip]] · [[SFX Recipe - Parry Ring]] · [[Game Feel MOC]]
