---
tags: [audio, sfx, recipe, lightning, element, skill, zap, thunder, combat, roblox]
source_confidence: medium-low (element sweetener rules from the vault's layering note; timing from the Forge lightning recipe; search terms, processing values and bank numbers are rule of thumb, not auditioned)
updated: 2026-11-05
---
# SFX Recipe - Lightning Crack

> [!tldr]
> - A sky-to-ground strike: optional **warning buzz** during the telegraph → **sharp zap crack** at the strike → **electric stutter** matching the bolt flicker → **thunder roll** tail. 0.8 to 1.5 s, plus a short sub only for the big version.
> - The crack and stutter are the **lightning element sweetener**: reuse them on every lightning move so the element is audible off-screen ([[Element Themes]]).
> - The **warning buzz is the gameplay part**: it gives the 0.4 s dodge window an audio twin, so it is tier 1 for the target.
> - 3 takes, pitch 0.96 to 1.04, ±1 dB. Chains of strikes: `minGap` 0.12 s and choke, so a barrage doesn't stack into noise.
> - Pairs with [[Forge Recipe - Lightning Strike]]: buzz under the f−24 warning ring, crack at f0 with bolt A and the flash, stutter hits at f3 and f6 with bolts B and A′, thunder under the smoke.

Labels and shared defaults: [[SFX Recipe Book]].

## Spec card
| | Warning buzz | Strike |
|---|---|---|
| Role | Telegraph: "move" | "Lightning hit here" |
| Priority tier | 1 for the target (5) · 3 for others near it (3) | 2 own (4) · 3 opponent (4) · 4 others (2) |
| Moment tier | — | T0 (an ultimate version follows T4 rules) |
| Final length | 0.3 to 0.5 s, ending at f0 | 0.8 to 1.5 s |
| Files | `el_lightning_warn_01` | `el_lightning_strike_01…03` (+ `sh_sub_slam` on the big one) |

## Layers
| Layer | What it is | Band | Length | Level |
|---|---|---|---|---|
| Warning (separate) | Rising electric buzz or hum, gets brighter toward f0 | 100 Hz to 6 kHz | 0.3 to 0.5 s | own file |
| Transient | Sharp zap: a static spark snap, a whip crack, a close thunder snap | 2 to 10 kHz | 10 to 25 ms | 0 dB |
| Body | Electric burst: arc-welder or Tesla-coil crackle, cut short | 300 Hz to 8 kHz | 100 to 200 ms | −2 dB |
| Stutter (sweetener) | Two short zaps at +50 ms and +100 ms (the bolt re-flickers) | 2 to 8 kHz | 20 to 40 ms each | −6 dB |
| Tail | Thunder roll: rumble with a few crackles | 50 Hz to 2 kHz | 0.6 to 1.2 s | −8 dB, fading |
| Sub | Big strike or ultimate only: the shared slam sub | 30 to 80 Hz | 150 to 300 ms | runtime |

**Free source search terms**
| Layer | Freesound (CC0 filter) | Sonniss GDC bundles | Kenney (CC0) |
|---|---|---|---|
| Warning | `electric hum rising`, `tesla coil buzz`, `power up electric`, `transformer hum` | `ELECTRICITY HUM`, `BUZZ`, `CHARGE ELECTRIC` **[Unverified naming]** | Sci-fi Sounds pack (zaps, hums) **[Unverified pack contents]** |
| Transient | `static spark`, `electric snap`, `thunder crack close`, `whip crack` | `ELECTRICITY SPARK`, `ZAP`, `THUNDER CRACK` | Sci-fi Sounds (zaps) |
| Body | `arc welder`, `tesla coil`, `electric arc`, `taser crackle` | `ELECTRIC ARC`, `TESLA`, `SPARKS` | none |
| Stutter | `zap short`, `spark short`, `electric click` | `ZAP SHORT`, `SPARK` | Sci-fi Sounds |
| Tail | `thunder roll`, `thunder rumble distant`, `storm thunder` | `THUNDER`, `WEATHER STORM` | none |

## Processing chain
| Step | Value | Audacity **[Unverified]** | Reaper **[Unverified]** |
|---|---|---|---|
| Clean | High-pass 40 Hz (tail), 300 Hz (zaps) | High-Pass Filter | ReaEQ |
| Trim and fade in | Crack on the first sample, 0.5 ms | Fade In | Item fade |
| Transient | High-pass 2 kHz, +2 dB at 5 kHz; keep it short | Filters | ReaEQ |
| Body | Cut to 150 ms; −3 dB at 2 to 3 kHz to tame harshness | Filter Curve | ReaEQ |
| Stutter | Copy two zaps at +50 and +100 ms, each 2 to 3 dB quieter | Duplicate, Time Shift | Duplicate items |
| Tail | Low-pass 2 kHz on the thunder; start 30 to 60 ms after the crack; no artificial delay for distance (gameplay over physics) | Low-Pass, Time Shift | ReaEQ, nudge |
| Warning | Rising pitch envelope +3 to +5 st and a volume ramp; must **end** exactly at f0 (render with the crack's position marked) | Sliding Stretch, Envelope | Pitch and volume envelopes |
| Saturation | Light bit of distortion on the body for grit | Distortion (soft) | JS: Saturation 15 % |
| Glue | 3:1, attack 5 ms, release 100 ms | Compressor | ReaComp |
| Reverb | Dry for 3D. Thunder already carries its own space | — | — |
| Fade out | 300 to 500 ms on the thunder | Fade Out | Item fade |
| Normalise | Strike −1 dBFS; warning −3 dBFS | Normalize | Normalize, peak |
| Export | Mono 48 kHz | Export Multiple | Render regions |

## Variations
- 3 strike takes (swap crack and thunder), 1 warning take (it is a learned telegraph: no jitter).
- Strike `PlaybackSpeed` 0.96 to 1.04, ±1 dB. Other lightning moves reuse the crack + stutter as a runtime sweetener on their own impact.

## Sync (60 fps, f0 = strike)
| Frame | VFX ([[Forge Recipe - Lightning Strike]]) | Sound |
|---|---|---|
| f−24 to f0 | ground warning ring shrinks in (0.4 s dodge window) | warning buzz rises, ends at f0 |
| f0 to f4 | bolt A, glow, ground flash, light pop | crack + body on the first sample |
| f1 to f25 | sparks | body crackle |
| f3 to f7 | bolt B | stutter zap 1 (≈ +50 ms) |
| f6 to f9 | bolt A′ | stutter zap 2 (≈ +100 ms) |
| f3 to f50 | smoke | thunder roll |
| f0 to f17 | shake | big version: sub |
| f1 to f120 | scorch fades | silence after ≈ f60 to f90 |
Photosensitivity rules gate the flashes, not the sound; but if a FlashGate drops a strike's flash, keep its sound so the information survives ([[Photosensitivity and Motion Settings]]).

## Roblox playback
- **Warning:** played by every client in range from the server's telegraph event (reliable), spatial at the target point. The **target** gets it on the Defensive bus, priority 5 (danger to you); others on Combat, priority 3. Never louder than a parry.
- **Strike:** caster 2D, others spatial from the impact broadcast. Roll-off: abilities 10 to 15 / 150 to 250; the ultimate version 20 to 40 / 300 to 600.

```lua
-- UNTESTED; placeholder ids
el_lightning_warn = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.8, volumeJitterDb = 0,
	pitchMin = 1, pitchMax = 1, priority = 5, minGap = 0.2, bus = "Defensive", spatial = true, near = 12, far = 150 },
el_lightning_strike = { ids = { "rbxassetid://REPLACE_ME" }, volume = 1.0, volumeJitterDb = 1.0,
	pitchMin = 0.96, pitchMax = 1.04, priority = 4, minGap = 0.12, bus = "Combat", spatial = false },
["el_lightning_strike@3d"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.9, volumeJitterDb = 1.0,
	pitchMin = 0.96, pitchMax = 1.04, priority = 3, minGap = 0.12, bus = "Combat", spatial = true, near = 12, far = 220 },
```
For onlookers who are not the target, register a `el_lightning_warn@3d` copy on the Combat bus at priority 3.

## Common mistakes
- No warning sound, so the strike is only dodgeable by sight.
- A long thunder tail on a move that chains 3 to 5 strikes.
- Thunder delayed for "realism", so the sound arrives after the damage.
- A different zap on every lightning move, so the element has no audio identity.
- Strike louder than parry and block.

## Checklist
- [ ] Warning buzz ends exactly at f0; no jitter; Defensive bus for the target.
- [ ] Crack + stutter matched to bolts A, B and A′.
- [ ] Thunder 0.6 to 1.2 s; chains choke and gap.
- [ ] Crack and stutter reused as the lightning sweetener.
- [ ] Sound kept when a flash is gated.

## Sources
- Vault: [[Hit Sound Layering Recipes]] (lightning: electric buzz, rising whine, zap + thunder crack; shared element sweeteners), [[Element Themes]], [[Forge Recipe - Lightning Strike]], [[Photosensitivity and Motion Settings]], [[Combat Mix and Priority]].
- Roblox docs, AudioEmitter: https://create.roblox.com/docs/reference/engine/classes/AudioEmitter
- Freesound FAQ (CC0): https://freesound.org/help/faq/
- Sonniss GDC bundle licence: https://sonniss.com/gdc-bundle-license/
- LihFolk Vault V2: "Combat Sound Design and Feedback" (telegraph leads, audio twins).

Related: [[SFX Recipe Book]] · [[SFX Recipe - Ground Slam and Crater]] · [[SFX Recipe - Charge-up Loop and Release]] · [[Game Feel MOC]]
