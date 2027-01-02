---
tags: [audio, music, adaptive-music, vertical-layering, horizontal-resequencing, stingers, intensity, combat, roblox, audio-api]
source_confidence: medium-low (techniques from Game Developer GDC coverage and Splice's history of adaptive music; Doom from interviews and secondary articles; Roblox APIs from the docs via the read-only LihFolk vault; state values and fades are rule of thumb)
updated: 2026-11-05
---
# Adaptive Combat Music

> [!tldr]
> - Two building blocks: **vertical layering** (synchronised stems faded in and out by intensity) and **horizontal resequencing** (switching sections at bar lines). Vertical is the common, cheaper start; combat games usually mix both (Super Mario Odyssey's bosses and Just Cause 4 drive each with a different variable).
> - Drive music from a **smoothed intensity** with a few **states**: Explore → Tension (combat-tagged) → Combat → Clash (close duel, both low or a long exchange) → After (win/loss stinger and a quiet tail). Smooth over seconds and add hysteresis so music does not flicker with every hit.
> - **Stingers** mark special moments (perfect parry, guard break, knock, KO). They duck the music, and the biggest ones follow a short **silence** ([[KO and Finishing Blow Presentation]]). A late stinger is worse than an off-beat one: quantise only if the next beat is very close.
> - In a Deepwoken-style **open world**, music is per-player and state-based (your combat tag, your duel), never global. An open server can't share one soundtrack.
> - Roblox: stems as `AudioPlayer`s started together with `Play(atTime)` on `SoundService:GetMixerTime()`; per-stem `AudioFader`s; one music bus that the combat bus sidechain-ducks ([[Combat Mix and Priority]]); a low-pass `AudioFilter` for the low-HP muffle ([[Low HP and Clutch Feedback]]).

Labels: **[Article]** Game Developer / Splice · **[Interview]** · **[Docs]** · **[LihFolk]** · **[Rule of thumb]**.

## 1. Techniques

| Technique | How it works | Strength | Cost | Example |
|---|---|---|---|---|
| **Context switch** | Different track per context (explore, combat), crossfaded | Simple, clear | Abrupt if transitions are poor | Most Roblox games; the LihFolk reference shop music fades in over 1 s and resumes the old track where it paused **[LihFolk]** |
| **Vertical layering** | Stems of one piece (pads, drums, bass, lead) play in sync; intensity fades layers | Smooth, reacts in under a second | The composer must write every layer to work when others drop out **[Article]** | Doom's combat layers add guitars, drums and bass as intensity rises (secondary article) |
| **Horizontal resequencing** | Short sections chosen at sync points (usually bar starts) | Big musical changes, real structure | Transitions can sound abrupt; bridges needed **[Article]** | ABZU switched tracks at measure starts with transition pieces; FFXV added a dense-sync-point "pre-end" section so combat music could end almost instantly with a flourish **[Article]** |
| **Hybrid** | Horizontal sections, each with vertical layers | Best of both | Most composing work | Super Mario Odyssey bosses: a combat-intensity value drives sections, layer count follows how many enemies are engaged **[Article, Splice]** |
| **Parameter on pitch/tempo** | A game value bends the music | Very cheap | Can sound gimmicky | Plants vs. Zombies Heroes raised the music a whole step when 5 points ahead, two when 10 ahead **[Article]** |
| **Stingers** | Short one-shots over or instead of the music | Mark moments exactly | Fatigue if frequent | Standard; the LihFolk reference levels stingers near the top of the loudness targets and ducks music under them **[LihFolk]** |

Mick Gordon described scoring Doom by following what is happening to the player, building and easing with the action **[Interview]**. The goal for us is the same in a smaller form: music says "you are in a fight", "this fight is close", "it's over".

A small game gets most of the value from **context switching plus stingers**; full adaptive scores are expensive to compose **[LihFolk]**. Start there, add vertical layers for Combat and Clash only.

## 2. State machine for a PvP combat game

| State | Enter when | Leave when | Music |
|---|---|---|---|
| **Explore** | Default | Combat-tagged | Zone bed or playlist, low ([[Arena Lighting Presets]] zones share the lookup) |
| **Tension** | You are combat-tagged but have not traded hits for 3+ s, or an enemy is locked on to you | Hit exchanged → Combat; tag expires → Explore (after 4 to 6 s) | Pulse layer only, low drums |
| **Combat** | Hits traded in the last 4 s | No hits for 6 s → Tension | Drums + bass + mid layer |
| **Clash** | Combat **and** (both duelists under 35% HP, or an exchange lasting 20+ s, or you are outnumbered) | Condition false for 4 s | Full stems + lead; low-HP filter may sit on top |
| **After: win** | You knocked or killed your opponent | 4 to 8 s later | Short victory stinger, then a quiet tail; back to Explore |
| **After: loss** | You were knocked or died | Respawn | Music cut; a low drone or silence under the death cam |
| **Ultimate / cinematic** | A cinematic owns the screen ([[Ultimate Move Staging]]) | Cinematic ends | Music drops for the silence beat, the ultimate's own cue plays, then returns at the previous state |

Rules **[Rule of thumb]**:
- **Hysteresis everywhere**: entering Combat is fast (one exchange), leaving is slow (6 s), so music doesn't flap during pauses in a duel.
- **Smooth intensity**: a 0-to-1 value with 1 to 3 s smoothing drives layer volumes inside a state.
- **Priority stack** for contexts: cinematic > after > clash > combat > tension > explore, like the grade stack in [[Screen Effects]].
- **Per player.** In an open server each client computes its own state from its own tag and duel. Don't play a server-wide combat track because two strangers are fighting across the map.
- **Music never carries gameplay information that sound effects don't.** Players mute music; a "Clash" layer is mood, not a cue.

## 3. Stinger rules

| Moment | Stinger | Music behaviour |
|---|---|---|
| Perfect parry, guard break (T2) | Short tonal hit (under 0.5 s), high register | Duck music 3 to 4 dB for 300 ms |
| Knock / kill (T3) | Kill stinger with a tail (0.5 to 1.5 s) | Music drops out on the hit; After state |
| Match KO / clutch KO (T4) | 100 to 300 ms silence, then the big stinger | Full stop, results music after the end frame |
| Combo milestone (T1) | None; use the SFX tick | No change |
| First blood (arena, T2) | Short sting for the killer | No change for others |

- Pick stingers that sit in the **music key** if your score has one; otherwise use unpitched or very short hits.
- Quantise to the next beat only when it is under about 100 ms away; otherwise play now **[Rule of thumb]**. The LihFolk note gives the same rule: if the music has a strong pulse, quantise, but a late stinger is worse than an off-beat one.
- Stingers live on the **music bus** (muted with music) unless they carry gameplay meaning, in which case they are SFX and go on the combat bus.

## 4. Roblox implementation notes

| Need | API | Note |
|---|---|---|
| Sample-aligned stems | `AudioPlayer:Play(atTime)` with `SoundService:GetMixerTime()` **[Docs, via LihFolk]** | Sequential `Play()` calls can drift by frames |
| Per-stem volume | `AudioPlayer` → `AudioFader` → music bus via `Wire`s | Tween `AudioFader.Volume` for layer fades |
| Section changes at bar lines | Compute the next bar from BPM and mixer time; schedule the next section's `Play(atTime)` and the current one's `Stop(atTime)` **[LihFolk]** | Cancel scheduled changes if state flips back first |
| Crossfades between tracks | Two decks with equal-power (Sine InOut) fades, starting before the track end **[LihFolk]** | `Ended` fires too late for a crossfade |
| Ducking under combat | `AudioCompressor` with the combat bus wired into its `"Sidechain"` pin ([[Combat Mix and Priority]]) | Release 250 to 500 ms to avoid pumping |
| Low-HP muffle | `AudioFilter` low-pass on the music fader; tween `Frequency` | Never filter the combat or defensive buses |
| Player control | Music slider, saved with player settings | A slider that reaches zero; many players play with music off |

```lua
--!strict
-- Start all stems of a combat piece on the same mixer-time sample (UNTESTED sketch).
local SoundService = game:GetService("SoundService")

local function startStems(stems: { AudioPlayer }, leadIn: number)
	local at = SoundService:GetMixerTime() + leadIn -- e.g. 0.1 s so every Play call is scheduled in time
	for _, stem in stems do
		stem.TimePosition = 0
		stem:Play(at)
	end
end

return startStems
```

Per-stem target volumes come from a table per state (for example Combat = drums 1, bass 1, mid 0.8, lead 0) and are tweened on the faders when the state or the smoothed intensity changes. Keep all stems running, even at zero volume, so they stay in sync.

Licensing: every track must be owned or licensed; Creator Store library music is free to use in experiences, and uploads are limited to 7 minutes and 20 MB **[Docs, via LihFolk]**. See [[Free Combat SFX Sources and Licences]] for sound licences.

## Common mistakes

- Music state driven by raw hits, so it flips between Combat and Tension every second.
- One global combat track in an open server.
- Starting stems one by one, so drums drift off the bass.
- Stingers on every hit or every parry; by minute ten they are noise.
- Music that keeps playing straight through a KO.
- Low-HP filter applied to the master bus, muffling parry cues too.
- Gameplay information carried only by music (players mute it).
- An adaptive score written before the game loop is stable; context switching and stingers first.

## Checklist

- [ ] States defined with enter/leave rules and hysteresis.
- [ ] Per-player state from the local combat tag and duel.
- [ ] Stems scheduled together on mixer time; faders per stem.
- [ ] Stinger table by tier; silence before T4 stingers.
- [ ] Music bus sidechain-ducked by combat; low-HP muffle on music and ambience only.
- [ ] Music slider reaches zero; no gameplay cue lives only in music.
- [ ] Every track licensed or owned.

## Related

[[Special Moment Feedback Tiers]] · [[Low HP and Clutch Feedback]] · [[KO and Finishing Blow Presentation]] · [[Combat Moment Event Bus]] · [[Combat Mix and Priority]] · [[Combat Audio in Roblox - Sound vs Audio API]] · [[Combat Sound Design]] · [[Ultimate Move Staging]] · [[Combat Tagging and Combat Logging]] · [[Game Feel MOC]]

## Sources

- Winifred Phillips, "Video game music systems at GDC 2017: tools and tips for composers", Game Developer (2017): https://gamedeveloper.com/audio/video-game-music-systems-at-gdc-2017-tools-and-tips-for-composers
- Winifred Phillips, hybrid linear/dynamic music (GDC 2021 coverage), Game Developer: https://gamedeveloper.com/blogs/hybrid-linear-dynamic-music-for-game-composers-from-spyder-to-sackboy-gdc-2021-
- Dale Crowley, "Composing adaptive music for video games using Elias", Game Developer (horizontal vs vertical): https://gamedeveloper.com/audio/composing-adaptive-music-for-video-games-using-elias
- Splice, "The history of adaptive music in video games" (Super Mario Odyssey combat intensity, Just Cause 4): https://splice.com/blog/adaptive-music-video-games/
- Bethesda, "Behind the music of DOOM (2016) with Mick Gordon": https://bethesda.net/en-AU/news/behind-the-music-of-doom-2016-with-mick-gordon-part-1
- Ensigame, Doom adaptive soundtrack (secondary; layer claims less certain): https://ensigame.com/articles/gaming/secrets-of-dooms-music-mick-gordons-adaptive-soundtrack-and-its-impact-on-gameplay-2
- Roblox docs, audio objects: https://create.roblox.com/docs/audio/objects
- LihFolk Vault V2: "Music and Adaptive Audio" (two decks, context priority, `Play(atTime)`, bar scheduling, stingers, licensing), "The Audio API - Players Emitters Wires and Effects" (AudioFilter, sidechain), "SoundService - Engine Reference Card" (GetMixerTime)
