---
tags: [audio, sfx, weapons, weapon-classes, fists, swords, greatswords, daggers, spears, randomisation, combat]
source_confidence: medium (class identities follow the vault's Weapon Classes Overview and Deepwoken wiki stats; sound choices, file counts and pitch ranges are rule of thumb)
updated: 2026-11-05
---
# Weapon Class Sound Sets

> [!tldr]
> - Each class needs its own **sound family**, so the defender knows what hit them with their eyes closed. The sound has to promise the same speed and weight as the animation ([[Weapon Classes Overview]]).
> - **Shape per class:** fists = short, dry, punchy; daggers = tiny, high, rapid; swords/katanas = clean "shing" and crisp clangs; spears = whip whoosh and a narrow "thock"; greatswords = slow low whoosh, deep body, sub on enders, heavy clangs.
> - **Pitch randomisation scales inversely with weight:** daggers ±8 %, fists and swords ±5 %, spears ±4 %, greatswords ±3 %. Volume ±1 to 2 dB. **Never** randomise parry, guard break, crit or UI cues.
> - **Escalate along the string:** about +1 semitone per M1 (factor 1.059), capped at 4 steps, and give the ender a tail or sub. A string should sound like a phrase.
> - Budget about **25 to 35 files per class**, shared outcome sounds (parry, guard break) on top. Name files so a script can build banks.

Labels: **[Rule of thumb]** unless stated. Frames at 60 fps.

## 1. Master table

| Role | Fists / martial arts | Daggers / dual | Swords / katanas | Spears / polearms | Greatswords / heavy |
|---|---|---|---|---|---|
| **Whoosh** | 80 to 150 ms, cloth swish; kicks lower and longer | 60 to 120 ms, thin, high; dual = alternate L/R takes | 150 to 220 ms, mid swish with a faint blade edge | 120 to 200 ms, **whip-like**, ends abruptly on thrusts; sweeps longer | 250 to 400 ms, pitched down, starts in the wind-up |
| **Hit (body)** | Leather punch + knuckle click; dull | Tiny tick + short wet cut | Bright tick + wet cut, short cloth tail | Narrow "thock" + short spray | Deep chop + body thump; enders add sub and debris |
| **Block (clang)** | Muted slap on forearm, no ring | Small light metal tick | Crisp clang, medium ring 200 to 400 ms | Wooden haft knock + metal tick | Heavy clang, low ring, slight crunch |
| **Crit / special** | Bone-ish crunch + air burst | Flurry: rapid ticks, then one sharp sting | Clean high "shing" sting (tonal) | Two-part: thrust thock then a rising whip | Big crack + sub boom |
| **Equip / draw** | Knuckle crack, wrap tighten | Two small metal slides | Sheath draw "shing" | Haft spin whoosh + grip | Heavy lift grunt-free metal scrape |
| **Running attack** | Wind gust (Deepwoken back-attack tell) | Same | Same | Same | Same, lower |
| **Pitch jitter (PlaybackSpeed)** | 0.95 to 1.05 | 0.92 to 1.08 | 0.95 to 1.05 | 0.96 to 1.04 | 0.97 to 1.03 |
| **Volume jitter** | ±1.5 dB | ±2 dB | ±1.5 dB | ±1.5 dB | ±1 dB |
| **Takes per role** | 4 to 5 | 5 to 6 (fast strings repeat more) | 4 | 4 | 3 to 4 |
| **Hit-stop it pairs with** | 1 to 2 f | 0 to 1 f | 2 to 4 f | 2 to 4 f | 5 to 9 f |

Hit-stop values from [[Weapon Trails and Impact VFX by Class]]. Longer stops earn longer tails.

## 2. Class notes

### Fists and martial arts ([[Fists and Martial Arts]])
- Hard to read in Deepwoken because there is no visible weapon. Give fists a **distinct whoosh** so the defender still gets an audio tell.
- Jabs short and bright, hooks and kicks deeper, enders a heavy "thump" with a low body. Style swaps (Deepwoken fist styles) can swap the body layer.
- No metal anywhere. A blocked punch is a muffled slap, a parried punch still uses the shared parry ring.

### Daggers and dual-wield ([[Daggers and Dual-wield]])
- The fastest strings repeat the most, so they need the most takes and the widest pitch range.
- Keep each hit very short (under 150 ms total) or a 5-hit flurry turns into a smear. Choke the previous dagger hit when a new one starts.
- Bleed can have its own quiet "drip" sweetener on the status tick, not on every hit.

### Swords and katanas ([[Swords and Katanas]])
- The reference weapon. Medium everything; the clang is the cleanest metal in the game.
- Katana variant: a sharper draw and a slightly higher, shorter whoosh than a longsword.
- The crit sting is tonal and high, above the hit's range (LihFolk: crits need a tonal sting, not just a louder hit).

### Spears, polearms and scythes ([[Spears Polearms and Scythes]])
- Lunge-type range: the whoosh must **end at contact** on thrusts, which reads as "it reached".
- The haft makes wooden knocks on block. Scythes get a long, hooked, rising whoosh and a ripping hit.
- At long reach the hit plays far from the attacker: emit it at the **spearhead contact point**, not at the attacker's root.

### Greatswords and heavy weapons ([[Greatswords and Heavy Weapons]])
- The whoosh is part of the **telegraph**: start it in the wind-up so the defender hears the heavy coming (the greatsword note says the same).
- Enders and guard-break moves get the sub layer; plain M1s don't.
- Heavy clangs are lower and crunchier than sword clangs. Heavy on block plays the guard-break family when it actually breaks the guard.

## 3. Shared outcome sounds (not per class)

| Sound | Why shared |
|---|---|
| Parry ring | One learned symbol for "the turn swapped" ([[Hit Sound Layering Recipes]]) |
| Guard break | One learned symbol for "guard is open" |
| Parry attempt whoosh | Same input cue for every class |
| Kill confirm | 2D, killer only |
| Hurt (victim) | 2D, victim only, never predicted |

A class can add a **small** flavour layer to the shared sound (a duller parry for fists), but the core ring must stay recognisable.

## 4. File naming and bank layout

```
wpn_<class>_<role>_<variant>.ogg
wpn_sword_whoosh_01 … _04
wpn_sword_hit_flesh_01 … _04
wpn_sword_block_01 … _04
wpn_sword_crit_01
wpn_sword_equip_01
sh_parry_ring_01 (shared), sh_guardbreak_01, sh_kill_01
```

A build script reads names into banks: `{ ids = {...}, pitchMin, pitchMax, volumeJitterDb, priority, minGap }`. That shape matches the player in [[Combat Audio in Roblox - Sound vs Audio API]].

## 5. Escalation along an M1 string

| Hit | Change |
|---|---|
| M1 1 | Base take, base pitch |
| M1 2 | +1 semitone (×1.059) |
| M1 3 | +2 semitones (×1.122) |
| M1 4 / ender | Base pitch, **plus** tail (and sub for heavies), longer hit-stop |

Reset after a gap longer than the combo window ([[M1 Combo System]]). Combine with the random jitter by multiplying: `speed = escalation * random(pitchMin, pitchMax)`.

## Common mistakes
- One impact sound for all classes: daggers and greatswords then feel the same weight.
- Heavy weapon whoosh starting at the active frame, so the telegraph is silent.
- Dagger hits with long tails that pile up in flurries.
- Spear hits emitted at the attacker instead of the spearhead.
- Randomising pitch so wide (±15 %) that punches sound cartoonish.
- Per-class parry sounds that players can't learn as one cue.

## Checklist
- [ ] Each class has whoosh, hit, block, crit and equip banks.
- [ ] Pitch and volume jitter set per class; none on shared outcome cues.
- [ ] String escalation and an ender tail.
- [ ] Heavy whooshes start in the wind-up.
- [ ] Blind test: a tester can name the class of each hit.
- [ ] File names follow the convention so banks build automatically.

## Sources
- Vault: [[Weapon Classes Overview]] (Deepwoken wiki class stats, SpidersDW class descriptions), class notes linked above.
- LihFolk Vault V2: "Combat Sound Design and Feedback" (semitone escalation, tonal crit stings, no pitch jitter on stings), "Sound Design for Games".
- Deepwoken Wiki, Combat Mechanics (running attack wind gust): https://deepwoken.fandom.com/wiki/Combat_Mechanics
- A Sound Effect, God of War interview (distinct punches per character): https://asoundeffect.com/god-of-war-sound/

Related: [[Hit Sound Layering Recipes]] · [[Combat Sound Design]] · [[Combat Mix and Priority]] · [[Game Feel MOC]]
