---
tags: [audio, sfx, layering, impact, whoosh, parry, guard-break, footsteps, magic, ui, combat]
source_confidence: medium (layer anatomy agrees across game-audio guides and the LihFolk combat audio notes; God of War points from the A Sound Effect interview; lengths and frequencies are rule of thumb)
updated: 2026-11-05
---
# Hit Sound Layering Recipes

> [!tldr]
> - A combat event is **whoosh → transient → body → tail**, plus an optional **sweetener** (element, signature). Line every layer up so the transients land on **the same sample**; then they fuse into one hit instead of a flam.
> - **Outcome is told by spectrum and envelope, not volume:** blade bite = bright, short, wet; blunt thud = low-mid, dull, no ring; clang = metallic, inharmonic ring; parry = a clean **tonal ring** that rises; guard break = clang + crack + low boom.
> - **Weight comes from extra layers**, not decibels. A heavy slam adds a **sub layer** (40 to 70 Hz sine drop, 150 to 400 ms) and a debris tail. Keep subs off light hits so the big moments have room.
> - Every high-priority cue needs content in the **1 to 4 kHz** band so it survives phone speakers.
> - Build sound-alikes from legal sources ([[Free Combat SFX Sources and Licences]]). Never copy an anime or a rival game's file.

Labels: **[Rule of thumb]** unless stated. Lengths are for the finished, trimmed file.

## 1. Layer roles

| Layer | Job | Band | Length | Source ideas |
|---|---|---|---|---|
| **Whoosh** | Anticipation, speed, direction | Broadband noise, swept | 80 to 300 ms, peak just before contact | Swung stick, cane, rope, cloth flap; pitch down for heavies |
| **Transient** | The "crack": marks the contact frame | 2 to 8 kHz | 5 to 30 ms | Whip snap, wood click, knuckle crack, small metal tick, snapped celery |
| **Body** | Weight and material | 80 Hz to 1 kHz | 50 to 250 ms | Punched leather, slapped meat, cabbage hit, sandbag, pipe hit |
| **Tail** | Space and consequence | Varies | 0.2 to 1.5 s | Ring, debris, gravel, room reverb, cloth settle |
| **Sub** (heavy only) | Felt weight | 30 to 80 Hz | 150 to 400 ms | Synth sine with a pitch drop, filtered kick drum |
| **Sweetener** | Identity | Above or around the body | Varies | Fire crackle, electric zap, wind gust, a signature tone |

A strong body with no transient sounds muffled; a transient with no body sounds thin (game-audio guides). Trim dead air before the transient; a few ms of silence already feels laggy.

## 2. Recipes per event

### Attack whoosh (M1 and abilities)
- **Light (dagger, fist):** short, high, sharp start and stop, 80 to 150 ms. One layer is enough.
- **Medium (sword):** 150 to 220 ms, a mid "swish" with a faint metallic edge (a filtered blade scrape at -12 dB).
- **Heavy (greatsword):** 250 to 400 ms, pitched down 3 to 6 semitones, a low "vwoom" starting **during the wind-up**. It's part of the telegraph.
- Play on the animation marker, client side, even on whiffs ([[Combat Sound Design]]). A whiff is the whoosh alone; never add a "miss" sting.

### Blade bite (blade hits body)
1. Transient: bright tick or snap, 10 to 20 ms.
2. Body: wet cut (cabbage or celery stab, cloth tear), 80 to 150 ms.
3. Tail: short cloth or spray, under 300 ms. No metal ring; ring means "blocked".
4. Optional: thin high "shing" sweetener on criticals only.

### Blunt thud (fist, pommel, hammer)
1. Transient: knuckle or wood click, low-passed above about 8 kHz.
2. Body: leather punch or sandbag, 100 to 200 ms, peak around 150 to 300 Hz.
3. Tail: a little body-cloth rustle. Hammers add debris.
4. No ring, no sparkle. Dull reads as blunt.

### Pierce (spear, rapier thrust)
- Short "thock" body (stick into wet sand or a melon), a fast whip transient, and a short whoosh that **ends** at contact instead of continuing.

### Clang (blade on block)
1. Transient: hard metal hit (pipe or anvil, high-passed at about 300 Hz).
2. Body: a short scrape, 50 to 100 ms.
3. Tail: **inharmonic** metallic ring, 200 to 500 ms, damped quickly.
- A dry, mid, ring-but-no-flesh sound is what tells the attacker "no damage" (LihFolk outcome matrix: blocked = dry, no flesh layer).
- Unarmed block (fist on forearm): a muted leather slap with no ring, distinct from a clean hit by dropping the transient.

### Parry ring
- **The signature sound.** Players learn it and listen for it (Deepwoken's parry clash is the most recognised cue in that game, [[Deepwoken Combat Audio and UI Cues]]).
- Layers: sharp metal transient + a **tonal** ring (a bell, a tuning fork or a struck sword with a clear pitch) + a short **rising** sweep or upward pitch bend, 400 to 800 ms total.
- Keep it **identical every time**: no pitch randomisation, maybe 2 takes at most. A symbol that changes stops being a symbol (LihFolk).
- Plays for both players on the server-confirmed result; the parry **attempt** gets a quiet local whoosh at input.

### Guard break
- Big clang + a **crack** (snapped wood, ice crack or glass) + a **low boom** with a sub layer, about 0.6 to 1 s.
- Add a descending element so it sounds like failure for the victim, for example a pitched-down ring.
- Louder and longer than a parry, rarer than both. Pair with the 8 to 12 frame hit-stop from [[Weapon Trails and Impact VFX by Class]].

### Heavy slam (greatsword ender, ground slam, ultimate impact)
1. Pre-impact silence: duck others for 100 to 300 ms ([[Combat Mix and Priority]]).
2. Transient: big crack (rock break, close thunder snap).
3. Body: low punch plus the weapon's material.
4. **Sub:** 40 to 70 Hz sine or kick, pitch dropping, 150 to 400 ms, high-passed below about 30 Hz so speakers don't choke.
5. Tail: debris, gravel scatter, ground rumble, 0.8 to 1.5 s ([[Ground Debris and Craters]]).
- The sub fills the hit-stop. Silence during a long freeze reads as a bug (LihFolk).

### Body fall
- Two hits: body (a heavy bag drop, 150 ms) then a softer limb or gear rattle 80 to 150 ms later, plus a cloth rustle. Armoured characters add a short metal clatter.
- Ragdoll falls: trigger on the first ground contact above a speed threshold, once per ragdoll ([[Ragdoll on R6]]).

### Footsteps
- 4 to 8 takes per surface (stone, wood, grass, sand, water), 60 to 150 ms. Material from the floor under the character.
- Sprinting: add a cloth swish layer. Dash: one whoosh plus a scuff, not footsteps ([[Dodge Dash and I-frames]]).
- In PvP, enemy footsteps are information: keep them audible within about 40 to 60 studs and quieter than combat.

### Magic and elements (sweeteners on top of the weapon recipe)

| Element | Cast / charge | Impact sweetener | Source ideas |
|---|---|---|---|
| Fire | Rising roar, crackle bed | Burst "whump" + crackle tail | Torch whoosh, gas burner, crackling wood |
| Ice | Crystalline shimmer | Shatter + frosty hiss | Glass shards, ice cubes, dry ice |
| Lightning | Electric buzz, rising whine | Sharp zap + thunder crack | Arc welder, Tesla coil recordings, synth noise bursts |
| Wind | Swirling gust | Air punch + whistle | Mouth blow, flapped sheet, wind recordings |
| Shadow / void | Reversed swell | Deep thud + reversed tail | Reversed cymbal, pitched-down whoosh |
| Earth | Rumble build | Rock crunch + debris | Gravel, bricks, rocks dropped |

Use the same element sweetener on every move of that element so the element is audible even off-screen (Thunder Kick's thunderclap in Deepwoken is an example). Loud startups make good **feint bait**.

### UI
- Cooldown ready: a soft, short tonal blip (high, 50 to 120 ms), quieter than any combat sound.
- Parry or dodge ready (if you cue it): one distinct pitch per verb; never reuse the parry ring.
- Menu hover/click: Kenney interface sounds, very quiet. Errors: a low, short buzz.
- UI is 2D, on its own bus, and never randomised in pitch.

## 3. Assembling the layers

1. Put each layer on its own track in Reaper or Audacity. Align every **transient peak** to one marker.
2. Shape each layer with EQ so they don't fight: high-pass the transient, low-pass the body, high-pass the tail below 150 Hz unless it's the sub.
3. Short fades on every layer edge.
4. Glue: light bus compression (2:1 to 4:1, fast attack off so the transient survives), then a limiter at -1 dBFS.
5. Render the stack as **one file** per variant. In-engine layering of separate files costs voices and drifts in timing; layer offline, and keep only the sweetener and the sub as separate runtime layers when they are reused across many moves.
6. Render 3 to 5 variants by swapping the transient or body take, not just pitch.

Details on trimming and loudness: [[Editing and Mastering Combat SFX]].

## 4. What God of War (2018) did (A Sound Effect interview)
- Small layer counts where it matters: the axe catch is just a hand hitting a baseball bat plus some library wood "thwaps", pushed **up** in the mix to sell speed.
- A dedicated pass reworked enemy hits to sell fleshy impacts, and Baldur's punches were made distinct from Kratos's. Identity per attacker, not one shared punch.
- Weaker attacks and smaller enemies were mixed down when something bigger happened, using side-chain compression.

## Common mistakes
- Layers offset by 10 to 30 ms: you hear a flam, two hits instead of one.
- Every layer full-range, so they mask each other and sound muddy.
- Ring tails on flesh hits, which confuses "hit" with "blocked".
- Sub layers on every M1, leaving nothing for slams and ultimates.
- Pitch-randomised parry and guard-break sounds.
- Long tails on fast M1s that pile up in a 4-hit string.

## Checklist
- [ ] Each event has a written layer stack and a target length.
- [ ] Blade, blunt, pierce, clang, parry and guard break all distinct with eyes closed.
- [ ] Transients aligned to one sample and the file starts on (or just before) the peak.
- [ ] Subs only on heavy, slam and ultimate events.
- [ ] Element sweeteners shared across each element's moves.
- [ ] Phone-speaker check: every cue audible without bass.

## Sources
- A Sound Effect, "The Sound of God of War" (Mike Niederquell interview): https://asoundeffect.com/god-of-war-sound/
- GDC Vault, "The Sound Design for God of War" (description only): https://www.gdcvault.com/play/1026054/The-Sound-Design-for-God
- Violet Recording, "How to Make Impact and Hit Sounds" and "How to Design Weapon Sounds": https://violetrecording.com/how-to-make-impact-sounds/ · https://violetrecording.com/how-to-design-weapon-sounds/
- Pixflow, punch and impact sounds for fight scenes: https://pixflow.net/blog/punch-impact-sound-effects-for-fight-scenes/
- Deepwoken Wiki, Combat Mechanics (parry, telegraph and mantra sound cues): https://deepwoken.fandom.com/wiki/Combat_Mechanics
- LihFolk Vault V2: "Combat Sound Design and Feedback" (outcome matrix, hit-stop rules), "Sound Design for Games"
- YouTube videos queued for this note (all refused with a bot check on 2026-11-05, not watched): "Designing Combat Sound Effects" (3Z33U1DwnrA), "The 4 Secret Layers Behind Epic Sword Sound Effects" (dQNWtltN6qg), GDC "Audio Choreography for Battle Design" (q6Vs3d6CrUc)

Related: [[Combat Sound Design]] · [[Weapon Class Sound Sets]] · [[Editing and Mastering Combat SFX]] · [[Combat Mix and Priority]] · [[Game Feel MOC]]
