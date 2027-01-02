---
tags: [audio, sfx, recipe, whoosh, swing, telegraph, m1, heavy, combat, roblox]
source_confidence: medium-low (layer anatomy and lengths from the vault's sound notes and game-audio guides; search terms, processing values and bank numbers are rule of thumb, not auditioned or playtested)
updated: 2026-11-05
---
# SFX Recipe - Whoosh Light and Heavy

> [!tldr]
> - Two whooshes in one note. **Light** (M1, jab, dagger, katana): 80 to 220 ms, one or two layers, sharp start and stop. **Heavy** (greatsword, heavy punch, enders): 250 to 400 ms, pitched down 3 to 6 semitones, starts **in the wind-up** because it is part of the telegraph.
> - The whoosh's **loudest point lands just before the contact frame**, not its start on the animation start. Keep a 30 to 60 ms swell; a whoosh trimmed to its peak reads as "instant" and detached from the swing.
> - Played **locally** on the animation marker, even on whiffs. A whiff is the whoosh alone, never a "miss" sting. Others hear it from the same replicated animation marker, in 3D.
> - Priority: **tier 2** for your own (2D, loudest category), **tier 3** for your opponent's. The opponent's heavy whoosh must stay audible: it is their reaction cue.
> - Pairs with [[Forge Recipe - Light Slash Arc]] (light) and the air variant of [[Forge Recipe - Shockwave Ring]] (heavy).

Labels: **[Vault]** from the linked vault notes · **[LihFolk]** read-only V2 notes · **[Guide]** published game-audio guide · **[Rule of thumb]** · **[Unverified]** menu names or library naming, check your version. Shared defaults (bank triplet, naming, peak targets): [[SFX Recipe Book]].

Revised 2026-11-05: weapon-trail markers renamed `TrailOn` / `TrailOff` → **`TrailStart` / `TrailEnd`** (Value `Blade`, or `BladeL` for an off-hand blade), the one pair in [[Markers for Hitboxes and VFX]] (inconsistency 3 in [[Styl Weapon Recipe Book]]).

## Spec card
| | Light whoosh | Heavy whoosh |
|---|---|---|
| Role | Speed, direction, "I swung" | Weight, and the **telegraph** of a slow attack |
| Priority tier ([[Combat Mix and Priority]]) | 2 own (bank priority 4) · 3 opponent (3) · 4 others (2) | 2 own (4) · 3 opponent (**4**, a wind-up must survive stealing) · 4 others (2) |
| Moment tier ([[Special Moment Feedback Tiers]]) | T0 | T0 |
| Final length | 80 to 150 ms (fist, dagger) · 150 to 220 ms (sword) | 250 to 400 ms |
| Layers | body (+ optional edge) | body + low "vwoom" + optional edge |
| Files | `wpn_<class>_whoosh_01…05` | `wpn_<class>_whoosh_heavy_01…04` |

## Layers
| Layer | What it is | Band | Length | Light | Heavy |
|---|---|---|---|---|---|
| Body | Broadband air swish, swept (a stick, cane or rope swung past the mic) | 300 Hz to 6 kHz | the whole file | yes | yes, pitched down 3 to 6 st |
| Edge (sweetener) | Faint blade scrape or metal ring, only for blades | 3 to 8 kHz | 40 to 100 ms around the peak | swords only, −12 dB | swords and greatswords, −10 dB |
| Low "vwoom" | Slow, low swing (large flag, sheet, pitched-down pole) | 80 to 300 Hz | 200 to 400 ms | no | yes |
| Cloth | Sleeve flap for unarmed | 1 to 4 kHz | 50 to 100 ms | fists only | heavy punches and kicks |
| Transient, tail, sub | none: a whoosh has no contact, the hit recipe supplies it | | | | |

**Free source search terms** (describe, don't download from here; licences in [[Free Combat SFX Sources and Licences]]):
| Layer | Freesound (licence filter set to CC0 / "Creative Commons 0") | Sonniss GDC bundles (search file and folder names) | Kenney (CC0) |
|---|---|---|---|
| Body | `whoosh swing stick`, `cane swish`, `rope swing`, `swoosh short`, `air pass fast` | `WHOOSH`, `SWISH`, `SWING`, `PASS BY` (many bundles use UCS-style names such as `WHSH`; **[Unverified]** naming varies per publisher) | Impact Sounds pack has none; use Kenney only for cloth |
| Edge | `sword swing metal`, `blade swish`, `knife whoosh`, `sword draw scrape` | `SWORD SWING`, `BLADE`, `METAL SCRAPE` | none |
| Low vwoom | `big whoosh low`, `flag flap whoosh`, `pole swing heavy`, `whoosh deep` | `WHOOSH HEAVY`, `WHOOSH LARGE`, `TURBULENT` | none |
| Cloth | `cloth flap`, `jacket swish`, `fabric whoosh` | `CLOTH`, `FABRIC MOVEMENT` | RPG Audio pack cloth sounds **[Unverified pack contents]** |

## Processing chain
| Step | Value | Audacity **[Unverified menus]** | Reaper **[Unverified actions]** |
|---|---|---|---|
| Trim head | Keep a 30 to 60 ms swell before the peak (LihFolk: shorter reads as instant) | Selection + Delete, Z for zero crossings | Item left edge |
| Fade in | 15 to 40 ms (light), 40 to 80 ms (heavy). **Exception to the 1 ms rule**: a whoosh has no transient to protect | Effect → Fading → Fade In | Item fade-in handle |
| High-pass | 120 Hz light, 50 Hz heavy | Effect → EQ and Filters → High-Pass Filter | ReaEQ band 1 high-pass |
| Cut mud | −3 dB at 250 to 400 Hz on light ones | Filter Curve EQ | ReaEQ bell |
| Pitch | Light: as recorded or +1 to +2 st. Heavy: −3 to −6 st **with** length change (Change Speed) so it gets slower too | Effect → Pitch and Tempo → Change Speed | Item properties → Playback rate, "preserve pitch" off |
| Saturation | none (light) · light soft clip on the vwoom for phone audibility | Distortion → Soft Clipping, low amount | JS: Saturation, ~10 to 20 % |
| Compression | none on a single layer; glue 2:1 when layered | Compressor 2:1 | ReaComp on the folder, 2:1 |
| Reverb | **Dry** for every 3D copy. 2D own copy: none | — | — |
| Fade out | 30 to 60 ms (light), 60 to 120 ms (heavy) | Fade Out | Item fade-out |
| Normalise | Peak −1 dBFS | Normalize −1 dB | Item properties → Normalize, peak |
| Export | Mono, 48 kHz, OGG or WAV | Export Multiple from labels | Render regions, mono |

## Variations
| | Light | Heavy |
|---|---|---|
| Takes | 4 to 6 (daggers 5 to 6) | 3 to 4 |
| Pitch jitter (`PlaybackSpeed`) | per class: daggers 0.92 to 1.08, fists and swords 0.95 to 1.05 ([[Weapon Class Sound Sets]]) | 0.97 to 1.03 |
| Volume jitter | ±1.5 to 2 dB | ±1 dB |
| String escalation | +1 st per M1 (×1.059), cap 4 steps; the ender drops back to base pitch | none |
| Choke | a new own swing stops the previous same-layer swing (cap ~7 own swing voices) | same |

Swap takes, not just pitch. Keep the peak at the same time in every take so one `startOffset` fits the whole bank ([[Editing and Mastering Combat SFX]]).

## Sync (60 fps)
| Recipe | Marker | Rule | Result |
|---|---|---|---|
| Light slash ([[Forge Recipe - Light Slash Arc]]) | `Slash` marker = f0, contact f2 | Start the whoosh on the earlier `TrailStart` marker (about f−6), so its peak (≈ 100 ms into the file) falls at f0 to f2. Without that marker, play from f0 with `startOffset` = peak time − 33 ms | Glint at f0 and the whoosh peak together; the hit's transient at f2 |
| Light punch ([[Forge Recipe - Punch Impact Light Variant]]) | `Hit` marker = f0 | Start 4 to 6 frames before `Hit` (a `Swing` marker) | Whoosh peak at f−1 to f0; the hit takes over |
| Heavy ([[Forge Recipe - Shockwave Ring]] air variant, [[Forge Worked Example - Full Punch Impact]]) | `WindUp` marker | Start = contact − peak time. With a 300 ms peak, start 18 frames before contact | The vwoom swells through the wind-up and peaks at f−2 to f0; air rings at f0 |
Never early relative to the visual contact; 0 to 30 ms late fuses **[LihFolk]**. Interrupted swings (feint, stun) **stop** the whoosh: a feint must not leave a full heavy whoosh playing, or the feint lies twice ([[Choosing Parry and Feint Values for Roblox]]).

## Roblox playback
- **System:** Audio API through the pooled `CombatAudio` player in [[Combat Audio in Roblox - Sound vs Audio API]]. Bank triplet from [[SFX Recipe Book]]: own (2D), `@3d` (opponent), `@far` (onlookers).
- **Who hears it:** the attacker plays the 2D bank on the marker; every other client plays the `@3d` / `@far` bank from the **replicated animation's own marker** (no remote). Whiffs included.
- **Roll-off:** M1 category, full volume inside 6 to 10 studs, silent at 80 to 120 (light). Heavy: 8 to 12 / 120 to 150, so a wind-up is heard across a duel ring.

```lua
-- CombatSoundBanks rows (UNTESTED; ids are placeholders, volumes relative, re-level by measurement)
sword_whoosh = { ids = { "rbxassetid://REPLACE_ME" }, volume = 1.0, volumeJitterDb = 1.5,
	pitchMin = 0.95, pitchMax = 1.05, priority = 4, minGap = 0.05, bus = "Combat", spatial = false },
["sword_whoosh@3d"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.9, volumeJitterDb = 1.5,
	pitchMin = 0.95, pitchMax = 1.05, priority = 3, minGap = 0.05, bus = "Combat", spatial = true, near = 8, far = 100 },
gs_whoosh_heavy = { ids = { "rbxassetid://REPLACE_ME" }, volume = 1.0, volumeJitterDb = 1.0,
	pitchMin = 0.97, pitchMax = 1.03, priority = 4, minGap = 0.1, bus = "Combat", spatial = false },
["gs_whoosh_heavy@3d"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 1.0, volumeJitterDb = 1.0,
	pitchMin = 0.97, pitchMax = 1.03, priority = 4, minGap = 0.1, bus = "Combat", spatial = true, near = 10, far = 140 },
```

## Common mistakes
- Trimming the whoosh to its loudest sample, so the swing sounds like a click with no motion.
- Heavy whoosh started at the active frame: the telegraph is silent and the heavy feels unfair.
- Long whoosh tails on fast strings that smear into the next swing.
- A "miss" sting on whiffs.
- Pitch jitter wider than ±8 %, which turns punches cartoonish.
- Baked reverb on the 3D copy; it sounds wrong at range.

## Checklist
- [ ] Light and heavy whoosh banks per class, 3 to 6 takes each, peak at the same time in every take.
- [ ] Peak lands at f−2 to f0 of contact; heavy starts in the wind-up.
- [ ] Feint or stun stops the whoosh.
- [ ] Own copy 2D; opponent and onlooker copies 3D from replicated markers.
- [ ] Heavy `@3d` bank priority 4 so it is never stolen by distant hits.
- [ ] Phone check: audible without bass.

## Sources
- Vault: [[Hit Sound Layering Recipes]] (whoosh lengths and pitch-down), [[Weapon Class Sound Sets]] (class lengths, jitter, escalation), [[Editing and Mastering Combat SFX]], [[Combat Mix and Priority]], [[Combat Audio in Roblox - Sound vs Audio API]].
- Violet Recording, "How to Design Weapon Sounds for Games": https://violetrecording.com/how-to-design-weapon-sounds/
- Freesound FAQ (CC0 terms, licence filter): https://freesound.org/help/faq/
- Sonniss GDC bundle licence: https://sonniss.com/gdc-bundle-license/
- LihFolk Vault V2: "Sound Design Pitfalls - Reused Ids Onsets and Layered Loops" (30 to 60 ms whoosh swell), "Feedback Timing - Sound Visual and Haptic Sync" (never early, 0 to 30 ms fuses), lihfolk-sfx skill (start whooshes on `TrailStart`).

Related: [[SFX Recipe Book]] · [[SFX Recipe - Fist Hit Light]] · [[SFX Recipe - Blade Hit]] · [[Game Feel MOC]]
