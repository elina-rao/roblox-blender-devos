---
tags: [audio, sfx, recipe, impact, pierce, thrust, spear, rapier, m1, combat, roblox]
source_confidence: medium-low (pierce anatomy from the vault's layering and class-sound notes; search terms, processing values, lengths and bank numbers are rule of thumb, not auditioned)
updated: 2026-11-05
---
# SFX Recipe - Pierce Thrust

> [!tldr]
> - A spear or rapier thrust connecting with a body: **fast whip snap + narrow "thock" + short dry spray**, 120 to 220 ms. Narrow and pointed, not wide: no blade "shing", **no metal ring** (ring means "blocked"), no sub on M1s.
> - It must tell apart from the blade hit with eyes closed. The blade hit is bright tick + wet cut + cloth tail ([[SFX Recipe - Blade Hit]]); the pierce is a **hollow, woody thock** with almost no tail, and its whoosh **stops dead at contact**.
> - 4 takes, pitch 0.96 to 1.04 (spears ±4 %), ±1.5 dB, +1 semitone per string step (cap 4). The heavy and crit thrusts use their own files.
> - Predicted for the attacker (2D) on the client hit test; server-confirmed copies for the victim (3D) and onlookers (3D, 0.7×). **Emit at the spearhead contact point**, not the attacker's root.
> - Pairs with [[Forge Recipe - Pierce Thrust]] (`Pierce_Thrust`): transient on **f0**, the `Hit` marker, with the 4-frame puncture flash.

Labels and shared defaults: [[SFX Recipe Book]]. Class values (pitch range, takes, hit-stop) from [[Weapon Class Sound Sets]]; layer idea from [[Hit Sound Layering Recipes]] ("Pierce").

## Spec card
| | |
|---|---|
| Role | "It went in": spear and rapier thrust M1s (`spear_m1_1`, `spear_m1_2`), plus the thrust beats of the heavy, crit and running attack |
| Priority tier | 2 own (bank priority 4) · 3 opponent (3) · 4 others (2) |
| Moment tier | T0 |
| Final length | 120 to 220 ms (heavy 250 to 350 ms) |
| Files | `wpn_spear_hit_pierce_01…04`, `wpn_spear_hit_pierce_heavy_01…03`, `wpn_spear_whoosh_thrust_01…04` |
| Hit-stop it sits in | 2 to 4 frames (heavy 4 to 6) |

## Layers
| Layer | What it is | Band | Length | Level |
|---|---|---|---|---|
| Transient | Fast whip or switch snap, very short; the "tip arrived" | 3 to 9 kHz | 5 to 15 ms | 0 dB (sets the timing) |
| Body | Narrow "thock": a stick pushed into wet sand, a skewer into a melon, a knife into a cabbage; hollow and woody, not wet | 250 Hz to 2.5 kHz, peak 500 to 900 Hz | 60 to 120 ms | −2 dB |
| Tail | Short dry spray or cloth puff as the tip exits (PG: no gore squelch) | 2 to 7 kHz | 40 to 90 ms | −12 dB |
| Haft (optional, spear only) | A faint wooden creak or knock from the shaft taking the load | 300 Hz to 2 kHz | 30 to 60 ms | −14 dB |
| Sub | none on M1s (heavy: see Variations) | | | |
Three layers are the top end for an M1. The haft layer is what separates spear from rapier, so leave it out of rapier takes.

**Free source search terms**
| Layer | Freesound (CC0 filter) | Sonniss GDC bundles | Kenney (CC0) |
|---|---|---|---|
| Transient | `whip crack short`, `switch swish snap`, `stick whip`, `rod snap` | `WHIP`, `SNAP`, `SWISH SHORT` **[Unverified naming]** | Impact Sounds (sharp light impacts) |
| Body | `stick into sand`, `skewer melon`, `knife stab cabbage`, `stab vegetable`, `dart thud` | `STAB`, `IMPALE`, `ARROW IMPACT FLESH`, `DART HIT` (pick the least squishy) | Impact Sounds: short wood thuds **[Unverified file names]** |
| Tail | `cloth puff`, `fabric flick`, `sand spray small`, `dust puff short` | `CLOTH`, `FABRIC`, `SPRAY SMALL` | none |
| Haft | `wooden pole creak`, `broom handle knock`, `bamboo knock` | `WOOD CREAK`, `WOOD KNOCK SMALL` | Impact Sounds: light wood |
| Thrust whoosh | `whip swish`, `fast swish short`, `stick swish` | `WHOOSH FAST`, `SWISH THIN` | none |
Arrow and dart impacts are the closest library category to a pierce; they usually come with a wooden shaft knock already in them.

## Processing chain
| Step | Value | Audacity **[Unverified]** | Reaper **[Unverified]** |
|---|---|---|---|
| Clean | High-pass 60 Hz on everything | High-Pass Filter | ReaEQ |
| Trim and fade in | Transient on the first sample, 0.5 to 1 ms fade | Fade In | Item fade |
| Transient EQ | High-pass 2.5 kHz; low-pass 10 kHz (no sizzle) | High-Pass + Low-Pass Filter | ReaEQ |
| Body EQ | Band 250 Hz to 3 kHz; +2 dB at 700 Hz for the hollow "thock"; −3 dB at 200 Hz so it doesn't turn into a fist thud | Filter Curve EQ | ReaEQ |
| Tail EQ | High-pass 1 kHz | High-Pass Filter | ReaEQ |
| Align | All transient peaks on one sample | Time Shift tool + label | Snap items to a marker |
| Pitch | Body +1 st for rapiers (lighter, higher); spear at base | Change Pitch | Item pitch |
| Saturation | Light, on the body only, so the thock survives phone speakers | Distortion → Soft Clipping, low | JS: Saturation 10 % |
| Glue | 3:1, attack 5 ms, release 40 ms, 2 dB reduction | Compressor | ReaComp |
| Reverb | None (3D sounds stay dry) | — | — |
| Fade out | 15 to 30 ms (short: the pierce has almost no tail) | Fade Out | Item fade |
| Normalise | Peak −1 dBFS | Normalize | Normalize, peak |
| Export | Mono 48 kHz, one file per variant | Export Multiple | Render regions |
**Thrust whoosh** (its own files, played on the swing): 120 to 200 ms whip-like swish, 30 ms rise, peak 2 frames before contact, then a **hard 10 to 15 ms fade at the contact point**. It must end at contact instead of trailing past it; that cut is what reads as "it reached" ([[Weapon Class Sound Sets]]). Sweeps (`spear_m1_3`) keep the longer, continuing whoosh from [[SFX Recipe - Whoosh Light and Heavy]].

## Variations
- **4 takes**; swap body and transient takes, offset the tail ±10 ms. Never the same take twice in a row.
- `PlaybackSpeed` 0.96 to 1.04, volume ±1.5 dB.
- Escalation: +1 st per thrust in the string (the spear chain's links 1 and 2 are thrusts), capped at 4; the finisher (`spear_m1_4`, overhead slam) is not a pierce and uses the blade hit plus shaft creak.
- **Heavy (`spear_heavy`, thrust half of `spear_crit`)**: 3 takes, body pitched −2 st, tail 150 to 200 ms, and the shared `sh_sub_*` at −6 dBFS as a runtime layer that fills the 4 to 6 frame hit-stop. Pitch 0.97 to 1.03. Pairs with `Pierce_Heavy` (sparks frozen through the stop, exit spray).
- **Crit (`spear_crit`)**: two-part per [[Weapon Class Sound Sets]]: this heavy thock on the thrust, then a rising whip on the launch. **No pitch jitter** on either part: crit cues are never randomised ([[Weapon Class Sound Sets]]).
- **Rapier**: same recipe with no haft layer, body +1 st, total under 160 ms.

## Sync (60 fps, f0 = `Hit` marker = contact)
| Frame | VFX ([[Forge Recipe - Pierce Thrust]]) | Sound |
|---|---|---|
| f−10 to f0 | spearhead trail (character code) | thrust whoosh rises, peaks by f−2, **cut at f0** |
| **f0** | puncture flash (to f4); streak (to f6) | transient on the first sample |
| f0 to f4 | 2 to 4 f hit-stop | body plays through the stop; never paused |
| f0 to f11 | sparks along the axis; tip ring f1 to f11 | tail (exit spray) |
| ≈ f8 to f13 | screen clear at f12 | file ends (≈ 130 to 220 ms) |
The spear's hit lands at f12 of the clip, 11 studs from the attacker at full reach. If the hit test fires on an earlier marker, delay the sound to the contact frame; early reads worse than late ([[SFX Recipe Book]]: never early, 0 to 30 ms late fuses).

## Roblox playback
- Audio API `CombatAudio`, bank triplet ([[SFX Recipe Book]]). Emit at the **hit position from the hitbox** (the spearhead), never the attacker's root. At tier-3 reach the root is 9 to 11 studs away, which pans the sound to the wrong place for the victim and onlookers.
- **Attacker:** 2D bank on the own client-side hit test (predicted neutral contact) plus the thrust whoosh on the swing.
- **Victim:** `@3d` bank on the server's hit event (reliable). **Onlookers:** `@far` from the `UnreliableRemoteEvent` broadcast, 0.7× volume, no sub.
- A blocked or parried thrust plays the outcome sounds ([[SFX Recipe - Block Thud and Chip]] with the spear's wooden haft knock, [[SFX Recipe - Parry Ring]]), never this file.
- Roll-off: M1 category, 6 to 10 studs full, silent at 80 to 120. `minGap` 0.03 s.

```lua
-- UNTESTED; placeholder ids
spear_pierce = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.9, volumeJitterDb = 1.5,
	pitchMin = 0.96, pitchMax = 1.04, priority = 4, minGap = 0.03, bus = "Combat", spatial = false },
["spear_pierce@3d"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.85, volumeJitterDb = 1.5,
	pitchMin = 0.96, pitchMax = 1.04, priority = 3, minGap = 0.03, bus = "Combat", spatial = true, near = 8, far = 100 },
["spear_pierce@far"] = { ids = { "rbxassetid://REPLACE_ME" }, volume = 0.6, volumeJitterDb = 1.5,
	pitchMin = 0.96, pitchMax = 1.04, priority = 2, minGap = 0.03, bus = "Combat", spatial = true, near = 6, far = 80 },
```
Call `CombatAudio.play("spear_pierce", hitPosition, 1.059 ^ (step - 1))` for the escalation (steps 1 and 2 of the spear chain).

## Common mistakes
- Reusing the blade hit with a shorter tail. The wet cut still reads as a slash; the pierce needs the hollow thock.
- A metal ring or "shing" on a body hit: it tells the attacker "blocked".
- A whoosh that carries on past contact, so the thrust sounds like a miss that happened to connect.
- Emitting at the attacker. At 11 studs the victim hears the hit behind the attacker.
- A sub on every thrust, leaving nothing for the heavy.
- Gore squelch for the exit; it pushes the maturity questionnaire, and a dry cloth or sand puff sells it.

## Checklist
- [ ] 4 takes, 120 to 220 ms, transient on the first sample; heavy and whoosh files separate.
- [ ] No ring, no shing, no sub on M1s, no reverb.
- [ ] Thrust whoosh cut at contact; sweeps keep the long whoosh.
- [ ] Transient lands on f0 with the puncture flash; emitted at the spearhead.
- [ ] Blind test: pierce vs blade vs fist vs block named correctly with eyes closed.

## Sources
- Vault: [[Hit Sound Layering Recipes]] (pierce: thock body, whip transient, whoosh that ends at contact), [[Weapon Class Sound Sets]] (spear column: whip whoosh, narrow thock + short spray, ±4 %, 4 takes, 2 to 4 f hit-stop, two-part crit, emit at the spearhead), [[Weapon Trails and Impact VFX by Class]] (pierce family: short "thock" + whip whoosh), [[Spears Polearms and Scythes]], [[Weapon Movesets - Full Data]] (spear rows), [[Editing and Mastering Combat SFX]], [[Combat Audio in Roblox - Sound vs Audio API]], [[Free Combat SFX Sources and Licences]].
- Violet Recording, "How to Design Weapon Sounds for Games": https://violetrecording.com/how-to-design-weapon-sounds/
- Violet Recording, impact sound guide: https://violetrecording.com/how-to-make-impact-sounds/
- Freesound FAQ (licences, CC0 filter): https://freesound.org/help/faq/
- Kenney, Impact Sounds (130 files, CC0): https://kenney.nl/assets/impact-sounds

Related: [[SFX Recipe Book]] · [[SFX Recipe - Blade Hit]] · [[Forge Recipe - Pierce Thrust]] · [[Game Feel MOC]]
