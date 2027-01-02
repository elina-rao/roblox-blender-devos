---
tags: [game-feel, audio, sound-design, combat, layering, roblox]
source_confidence: medium
updated: 2026-11-04
---
# Combat Sound Design

> [!tldr]
> - Sound is the cheapest, most effective feel layer ("Juice it or lose it" calls it the most cost-effective addition). A silent hit with great VFX still feels empty.
> - Build each hit from **layers**: whoosh (anticipation) → transient (the crack) → body (the thump) → tail (debris, ring, reverb) → optional sweetener (element, character signature).
> - Line the **peak** of the impact layer up with the contact frame, not the file start. Trim lead-in silence.
> - Fight repetition with **variation**: a bag of 3 to 5 takes, small pitch variance, and limits on how many copies of one sound play at once.
> - Give important events **signature sounds** players learn: Deepwoken's parry "ping" is a well-known cue (community guide). Parry, block, guard break, critical and perfect hits must each sound distinct.
> - More bass on big hits (Nijman), and a beat of silence before the very biggest.

## Anatomy of a hit sound

| Layer | Job | Length (rule of thumb) | Notes |
|---|---|---|---|
| Whoosh / swing | Tells the victim an attack is coming and how fast | 80 to 250 ms, peaks just before contact | Plays on input, client side, even on whiffs |
| Transient | The sharp "crack" that marks the contact frame | 5 to 30 ms | Mid-high frequencies; what makes a hit feel instant |
| Body | Weight: a punch thump, a blade bite | 50 to 200 ms | Low-mid; pitch down for heavy |
| Tail | Space and consequence: debris, ringing, reverb, ground rumble | 0.3 to 1.5 s | Lets the ear hear the aftermath; cut short for light hits |
| Sweetener | Identity: fire crackle, electric zap, a character's signature tone | varies | Shared across a moveset for recognisability |

Light M1s can be transient + body. Enders add a tail. Abilities add a sweetener. Ultimates get every layer plus a sub-bass drop.

## Timing

- **Peak on the beat**: many impact files have a few ms to tens of ms of build before their loudest point. Start the sound at `contactTime - peakOffset` or trim it so the peak is at time 0. Use `Sound.TimePosition` to skip lead-in if needed.
- **Whooshes start on input**, before the server confirms anything. Impacts play on confirmed hit.
- **Sync with hit-stop**: the transient lands at the start of the stop; the tail continues through it (do not slow sound playback during hit-stop unless you mean a slow-mo moment).
- **Silence before the climax**: duck music and ambient for 100 to 300 ms before an ultimate's impact, then hit everything at once (rule of thumb).

## Variation and voice limits

- **Bags**: 3 to 5 recordings per sound role, pick randomly but never the same take twice in a row.
- **Pitch variance**: about ±3 to ±8% via `Sound.PlaybackSpeed` (which also changes length) or a `PitchShiftSoundEffect` (pitch only). Rule of thumb; too much makes punches sound cartoonish.
- **Volume variance**: ±1 to 2 dB.
- **Voice limits**: one voice per sound role per character; a new hit cuts the old one's tail or chokes it. Overlapping identical files cause a hollow, phasey sound in fast combos (vault symptom).
- **Escalation in a chain**: raise pitch or add a layer on each M1 in the chain so the 4th hit sounds like an ending. A combo should sound like a phrase, not a loop.

## Mixing for PvP

- Your hits, hits on you, and other people's fights are three priority levels. Duck others' fights by distance (3D `RollOffMaxDistance`, or Audio API emitters) so your duel stays clear in a 15 to 30 player server.
- Defensive cues (parry, block, guard break, incoming unblockable) are gameplay information; mix them above flashy ability sounds.
- Keep the low end for big moments. If every M1 has sub-bass, the ultimate has nowhere to go.
- Test on phone speakers and cheap earbuds: bass disappears, so the transient must carry the hit.

## Roblox specifics

- Classic `Sound` objects: `Volume`, `PlaybackSpeed`, `TimePosition`, `RollOffMaxDistance`, `SoundGroup` for buses. Effects such as `PitchShiftSoundEffect`, `EqualizerSoundEffect`, `ReverbSoundEffect` parent under the Sound or SoundGroup.
- The newer Audio API (`AudioPlayer` → `Wire` → `AudioEmitter` / `AudioDeviceOutput`, with `AudioFader`, `AudioEqualizer`, `AudioPitchShifter`) gives real routing and per-listener mixing. Choose one system per project to avoid two mixers.
- Preload combat sounds on spawn (`ContentProvider:PreloadAsync`) so the first hit after joining is not silent or late.
- Play combat sounds on the client from the confirmed-hit event. Server-played sounds arrive late and double up with client prediction.
- Asset permissions: audio you do not own or that is not public may silently fail in your experience; test in a published place.

## What the reference games do (observed or reported)

- Deepwoken: a crisp, distinctive parry sound players listen for; weighty, grounded weapon sounds; little music during fights (community guide, footage).
- TSB: punchy, short, comic-like impacts; paid **kill sounds** are sold as a gamepass, which shows how much players care about audio identity (vault, observed pass list).
- JJS: kill sounds and emotes as cosmetics; a distinct sound for timing-based special hits (vault, unverified guides).

## Common mistakes

- One impact file for every hit: machine-gun repetition.
- Sound started on click, so whiffs sound like hits.
- Impact peak 30 to 80 ms after the contact frame: hits feel late even when the VFX is on time.
- Server-side playback: late, doubled, and sent to everyone.
- Same loudness for M1s and ultimates.
- Parry, block and hit sharing similar sounds, so the defender cannot tell what happened.

## Checklist

- [ ] Every hit has transient + body; enders add tail; abilities add sweetener.
- [ ] Impact peaks aligned to contact frames.
- [ ] 3 to 5 takes per role, pitch and volume variance, no repeats in a row.
- [ ] Voice limits per role per character.
- [ ] Parry, block, guard break, crit and perfect hit are all distinct.
- [ ] Others' fights ducked by distance.
- [ ] Sounds preloaded; played on the client.
- [ ] Checked on phone speakers.

## Related

[[Game Feel Principles for Combat]] · [[Hit-Stop and Impact Frames]] · [[Haptics and Rumble]] · [[Combat Animation Timing]] · [[Deepwoken Combat Breakdown]] · [[Game Feel MOC]]

## Sources

- Martin Jonasson and Petri Purho, "Juice it or lose it": https://www.youtube.com/watch?v=Fy0aCDmgnxg
- Jan Willem Nijman, "The art of screenshake" (more bass, sound basics): https://www.youtube.com/watch?v=AJdEqssNZ-U
- Roblox docs, Sound: https://create.roblox.com/docs/reference/engine/classes/Sound
- Roblox docs, Audio API overview: https://create.roblox.com/docs/audio/objects
- Roblox docs, PitchShiftSoundEffect: https://create.roblox.com/docs/reference/engine/classes/PitchShiftSoundEffect
- Deepwoken parry sound cue (community guide, via search): https://deepwoken.fandom.com/wiki/Controls
- LihFolk Vault V2: "Sound Design for Games", "Sound Design Pitfalls - Reused Ids Onsets and Layered Loops", "Case Study - The Strongest Battlegrounds"
