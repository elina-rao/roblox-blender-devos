---
tags: [audio, sfx, recipe, slam, crater, debris, sub, heavy, ultimate, combat, roblox]
source_confidence: medium-low (heavy slam anatomy from the vault's layering and mix notes; timing from the Forge crater and shockwave recipes; search terms, processing values and bank numbers are rule of thumb, not auditioned)
updated: 2026-11-05
---
# SFX Recipe - Ground Slam and Crater

> [!tldr]
> - The heaviest non-ultimate impact: **pre-impact silence** (others ducked 100 to 300 ms) → **rock crack** transient → **low punch** body → **sub drop** (40 to 70 Hz, 150 to 400 ms) → **debris and rumble tail** 0.8 to 1.5 s. Plus an optional, quiet **rock-settle** file when the chunks land about 1.5 to 2.5 s later.
> - The sub fills the hit-stop. The tail matches the dust and rocks, not the whole 6 s crater life.
> - 3 takes, pitch 0.97 to 1.03, ±1 dB. Subs only here, on heavies and on ultimates.
> - Widest roll-off in the kit (20 to 40 studs full, silent at 300 to 600): a slam is meant to be heard across the arena, as a distant rumble for far players.
> - Pairs with [[Forge Recipe - Ground Crater with Rocks]] and [[Forge Recipe - Shockwave Ring]] (`Shockwave_Ground`): crack at f0 with the debris launch, sub under the f0 to f26 shake, tail under the dust card and puff.

Labels and shared defaults: [[SFX Recipe Book]].

## Spec card
| | |
|---|---|
| Role | Heavy ender, ground slam, ultimate impact (the ultimate adds its own sting) |
| Priority tier | 2 own (4) · 3 opponent (4: the area hit is danger) · 4 others (2) |
| Moment tier | T0 for a skill slam; the ultimate version follows T4 rules (silence then sting) |
| Final length | 1 to 1.8 s baked; sub 150 to 400 ms; settle 0.4 to 0.8 s |
| Files | `mv_slam_01…03`, shared `sh_sub_slam_01…02`, `mv_slam_settle_01…02` |

## Layers
| Layer | What it is | Band | Length | Level |
|---|---|---|---|---|
| Pre-impact | **Silence** for the duelists: duck music, ambience and other fights 100 to 300 ms before contact | — | — | scripted ([[Combat Mix and Priority]]) |
| Transient | Big crack: rock break, concrete hit, close thunder snap | 1 to 8 kHz | 15 to 30 ms | 0 dB |
| Body | Low punch: heavy bag drop on concrete, big drum, pitched-down body hit | 60 Hz to 1 kHz | 200 to 350 ms | −1 dB |
| Tail | Debris and gravel scatter + a low ground rumble | 100 Hz to 6 kHz | 0.8 to 1.5 s | −6 dB, fading |
| Sub (runtime) | Sine 70 → 40 Hz drop or filtered kick, high-passed at 30 Hz | 30 to 80 Hz | 150 to 400 ms | separate file, −6 dBFS |
| Sweetener | Weapon material (greatsword clang) or element (earth crunch, [[Element Themes]]) | per move | 100 to 300 ms | runtime, −8 dB |
| Settle (separate, optional) | Small rocks landing and rolling | 1 to 6 kHz | 0.4 to 0.8 s | own file, quiet |

**Free source search terms**
| Layer | Freesound (CC0 filter) | Sonniss GDC bundles | Kenney (CC0) |
|---|---|---|---|
| Transient | `rock break`, `concrete hit`, `stone crack`, `thunder clap close` | `ROCK IMPACT`, `CONCRETE BREAK`, `DESTRUCTION` **[Unverified naming]** | Impact Sounds (heavy hard impacts) |
| Body | `heavy impact`, `bag drop concrete`, `big drum hit`, `body slam floor` | `IMPACT HEAVY`, `BODY FALL HEAVY`, `BOOM` | none |
| Tail | `gravel scatter`, `debris fall`, `rubble`, `rocks falling`, `earth rumble` | `DEBRIS`, `RUBBLE`, `ROCKS FALL`, `RUMBLE` | none |
| Sub | Generate a sine chirp; or `sub drop`, `808 kick`, `boom low` | `SUB DROP`, `LOW END` | none |
| Settle | `pebbles drop`, `small rocks roll`, `stones tumble` | `ROCKS SMALL`, `PEBBLES` | none |

## Processing chain
| Step | Value | Audacity **[Unverified]** | Reaper **[Unverified]** |
|---|---|---|---|
| Clean | High-pass 35 Hz on everything but the sub | High-Pass Filter | ReaEQ |
| Trim and fade in | Crack on the first sample, 1 ms | Fade In | Item fade |
| Transient EQ | High-pass 800 Hz | High-Pass | ReaEQ |
| Body | Pitch down 3 to 5 st with Change Speed; +3 dB at 80 Hz; −4 dB at 300 to 500 Hz | Change Speed, Filter Curve | Playback rate, ReaEQ |
| Tail | High-pass 120 Hz on the debris; rumble low-passed 400 Hz; tail starts 20 to 40 ms after the crack | Filters, Time Shift | ReaEQ, nudge |
| Saturation | Moderate on body and rumble (phone harmonics) | Soft Clipping | JS: Saturation 20 to 25 % |
| Glue | 4:1, attack 15 ms, release 150 ms, 4 to 6 dB reduction; limiter at −1 dBFS | Compressor, Limiter | ReaComp + ReaLimit (or JS limiter) |
| Reverb | 3D copy: dry (the game supplies space). Own 2D copy: optional 8 to 10 % short hall, decay under 1 s | Reverb | ReaVerbate |
| Fade out | 300 to 500 ms on the tail | Fade Out | Item fade |
| Sub file | Sine 70 → 40 Hz, 300 ms, high-pass 30 Hz, peak −6 dBFS | Generate → Chirp | ReaSynth |
| Normalise | Baked −1 dBFS; sub −6 dBFS; settle −3 dBFS | Normalize | Normalize, peak |
| Export | Mono 48 kHz (stereo only for a 2D ultimate version) | Export Multiple | Render regions |

## Variations
- 3 baked takes (swap crack and debris takes), 2 sub takes shared with every heavy, 2 settle takes.
- `PlaybackSpeed` 0.97 to 1.03, ±1 dB; sub fixed.
- Slams are rare: no string escalation.

## Sync (60 fps, f0 = slam contact)
| Frame | VFX ([[Forge Recipe - Ground Crater with Rocks]], [[Forge Recipe - Shockwave Ring]]) | Sound |
|---|---|---|
| f−18 to f0 | wind-up, heavy whoosh ([[SFX Recipe - Whoosh Light and Heavy]]) | duelists: duck music and others 100 to 300 ms before f0 |
| f0 | chunks launch, shake starts | crack + body + sub on one sample |
| f0 to f26 | shake; hit-stop | sub fills the stop |
| f1 to f19 | crack decal, inner rocks pop, hot ring expands | body decays, debris tail starts (f1 to f2) |
| f2 to f70 | dust card, dust puff | tail and rumble, fading by ≈ f60 to f100 |
| f90 to f150 | chunks land | optional settle file (quiet, low priority) |
| f240 to f372 | rocks sink | silence; no sound for the sinking |

## Roblox playback
- Attacker 2D (predicted impact if your slam is predicted; otherwise on server confirm). Victim and opponent: `@3d` + 2D sub. Onlookers: `@far`, no sub, no duck.
- Roll-off: ultimates-and-slams category, 20 to 40 studs full, silent at 300 to 600. Use a custom curve so far players hear a dull rumble, not a crisp crack: Audio API emitters take a distance curve with `SetDistanceAttenuation` (studs → volume) **[Docs]**, and an `AudioFilter` low-pass on the far copy if you want it duller.
- Ducking: music and ambience 3 to 6 dB, attack 10 ms, release 250 to 500 ms.

```lua
-- UNTESTED; placeholder ids
mv_slam = { ids = { "rbxassetid://REPLACE_ME" }, volume = 1.0, volumeJitterDb = 1.0,
	pitchMin = 0.97, pitchMax = 1.03, priority = 4, minGap = 0.2, bus = "Combat", spatial = false },
["mv_slam@3d"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 1.0, volumeJitterDb = 1.0,
	pitchMin = 0.97, pitchMax = 1.03, priority = 4, minGap = 0.2, bus = "Combat", spatial = true, near = 25, far = 400 },
["mv_slam@far"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.7, volumeJitterDb = 1.0,
	pitchMin = 0.97, pitchMax = 1.03, priority = 2, minGap = 0.2, bus = "Combat", spatial = true, near = 20, far = 400 },
mv_slam_settle = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.4, volumeJitterDb = 1.5,
	pitchMin = 0.95, pitchMax = 1.05, priority = 1, minGap = 0.5, bus = "Combat", spatial = true, near = 10, far = 80 },
```

## Common mistakes
- A 6-second tail matched to the crater's life; it buries the next exchanges.
- Sub on far copies, so a busy server rumbles non-stop.
- No pre-impact dip, so the slam lands into a wall of other sounds.
- Sub below 30 Hz: phones play nothing and the limiter pumps.
- A crisp crack at 300 studs; far slams should be dull.

## Checklist
- [ ] Crack, body and sub aligned on one sample; sub high-passed at 30 Hz.
- [ ] Tail 0.8 to 1.5 s; settle file optional and quiet.
- [ ] Pre-impact duck and post-impact music duck for duelists only.
- [ ] Roll-off 20 to 40 / 300 to 600 with a dull far curve.
- [ ] Phone check: the slam still reads through saturation harmonics.

## Sources
- Vault: [[Hit Sound Layering Recipes]] (heavy slam recipe, sub fills the hit-stop), [[Combat Mix and Priority]] (pre-impact silence, ducking), [[Combat Audio in Roblox - Sound vs Audio API]] (roll-off table), [[Ground Debris and Craters]], [[Forge Recipe - Ground Crater with Rocks]].
- Roblox docs, AudioEmitter (`SetDistanceAttenuation` curve of studs to volume): https://create.roblox.com/docs/reference/engine/classes/AudioEmitter
- Source Audio, impact hits (transient + body + sub): https://www.sourceaudio.com/?p=5135
- LihFolk Vault V2: "Combat Sound Design and Feedback" (silence during a freeze reads as a bug), lihfolk-sfx skill (explosion roll-off 30 / 450).

Related: [[SFX Recipe Book]] · [[SFX Recipe - Fist Hit Heavy]] · [[SFX Recipe - Lightning Crack]] · [[Game Feel MOC]]
