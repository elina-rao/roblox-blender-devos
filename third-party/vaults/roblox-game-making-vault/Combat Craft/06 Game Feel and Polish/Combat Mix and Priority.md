---
tags: [audio, mixing, priority, ducking, sidechain, voice-limits, pvp, roblox, accessibility, combat]
source_confidence: medium (priority and ducking practice from the LihFolk combat-audio notes and the God of War interview; Audio API members from the docs; numbers are rule of thumb)
updated: 2026-11-05
---
# Combat Mix and Priority

> [!tldr]
> - In a 15 to 30 player PvP server, the mix decides **which few sounds you hear**. Rank them: **(1) danger to you and defensive outcomes** (incoming telegraph, parry, guard break, your hurt) → **(2) your own hits** → **(3) your opponent's swings** → **(4) other fights** → **(5) ambience and music**.
> - **Defensive cues are gameplay information.** They sit above flashy ability sounds and never get stolen by them. Duck impacts **under** telegraphs, not the other way round.
> - **Loudness is shared; layers aren't.** Escalate with layers (sub, tail, sting), not volume. The loudest sound in the game should be something the player caused and wanted.
> - **Duck around big moments:** music and ambience down 3 to 6 dB under heavy hits, release 250 to 500 ms; 100 to 300 ms of near-silence before an ultimate's impact. Audio API: an `AudioCompressor` with the combat bus wired into its `"Sidechain"` pin.
> - **Others' fights are quieter and simpler:** about 0.7× volume, no 2D layers, no kill confirms, roll-off so far duels become a distant rumble.

Labels: **[Docs]** · **[LihFolk]** · **[Reported]** studio interview · **[Rule of thumb]**.

## 1. Priority tiers

| Tier | Sounds | Priority (for stealing) | Space | Volume share |
|---|---|---|---|---|
| 1. Danger and defence | Telegraph on you, parry clash, guard break, block on you, your hurt, low posture warning | 5 | 3D at source + a small 2D floor for telegraphs | Highest clarity, not necessarily loudest |
| 2. Your actions | Your whooshes, your hits, your crits, kill confirm | 4 | 2D or near-2D (camera is behind you) | Loudest overall |
| 3. Your opponent | Their whooshes and wind-ups, their abilities | 3 to 4 | 3D | Close to yours; their wind-up must be audible |
| 4. Other fights | Everyone else's combat | 2 | 3D, short roll-off, 0.7× volume | Background |
| 5. World | Footsteps (1 to 2), ambience, music | 1 | 3D / 2D bed | Bed under everything |

**Steal low, never high.** When the voice cap is full, a parry clash steals a distant footstep; nothing steals a hurt or parry sound [[Combat Audio in Roblox - Sound vs Audio API]].

**"Your opponent" is dynamic.** Track the player you're locked on to, or whoever damaged or was damaged by you in the last few seconds, and promote their sounds from tier 4 to tier 3. That keeps your duel clear when another fight is closer to your camera.

## 2. Bus layout

```
own SFX (2D) --------\
Combat listener -----> [Combat fader] ----\
Defensive listener --> [Defensive fader] ---> [Master] -> [Compressor] -> [Limiter -1 dB] -> Output
UI (2D) -------------> [UI fader] --------/
Music + ambience ----> [Duck compressor] -> [Music fader] -/
                         ^ Sidechain: Combat + Defensive
```

- **Defensive** gets its own bus so it can stay un-ducked and be raised by an accessibility slider.
- **Sliders for players:** Master, Combat, Music, Ambience, UI (LihFolk: a player who turns combat down is telling you the mix is wrong).
- Classic `Sound` version: `SoundGroup`s with the same names; `CompressorSoundEffect.SideChain` for ducking, or script it (tween the music SoundGroup down ~30 % over 30 ms, back over 400 ms).

## 3. Ducking

| Event | What ducks | Amount | Attack / release |
|---|---|---|---|
| Any heavy hit nearby | Music, ambience | 3 to 6 dB | 10 ms / 250 to 500 ms |
| Parry, guard break (yours) | Other fights, music | 4 to 6 dB | fast / 300 ms |
| Ultimate impact | Everything except the ultimate | Near silence for 100 to 300 ms **before** impact, then everything hits | scripted |
| Boss or telegraph on you | Impacts (tier 3 and 4) | 2 to 4 dB | fast / 200 ms |

God of War (2018) mixed smaller characters and weaker attacks down when something bigger happened, and used side-chain compression around big enemy attacks and to keep the final fight's dialogue intelligible **[Reported, A Sound Effect]**. Fast releases pump audibly; slow ones keep music low through a whole combo, which can be right for a boss.

```lua
--!strict
-- Sidechain ducking with the Audio API (UNTESTED). Run once on the client after CombatAudio loads.
local SoundService = game:GetService("SoundService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CombatAudio = require(ReplicatedStorage.Client.CombatAudio)

local function wire(source: Instance, target: Instance, targetPin: string?): Wire
	local w = Instance.new("Wire")
	w.SourceInstance = source
	w.TargetInstance = target
	if targetPin then
		w.TargetName = targetPin
	end
	w.Parent = target
	return w
end

local musicFader = Instance.new("AudioFader") -- wire music/ambience AudioPlayers into this
musicFader.Name = "Music"
musicFader.Parent = SoundService

local duck = Instance.new("AudioCompressor")
duck.Name = "CombatDuck"
duck.Threshold = -30 -- starting values (rule of thumb); confirm units and feel in Studio
duck.Ratio = 4
duck.Attack = 0.01
duck.Release = 0.35
duck.Parent = SoundService

wire(musicFader, duck)
wire(CombatAudio.bus("Combat"), duck, "Sidechain")
wire(CombatAudio.bus("Defensive"), duck, "Sidechain")

-- Send the ducked music into the same master as everything else.
wire(duck, CombatAudio.master())
```

A fader's output can feed several wires, so the combat bus still reaches the master as well as the sidechain **[LihFolk]**.

## 4. Spectrum and loudness budget

- **Frequency lanes:** subs only on heavies, slams and ultimates; parry ring and crit stings tonal and high; blocks dry and mid; hurt low with some mid. Two outcomes that differ only in volume collapse into one after distance and compression **[LihFolk]**.
- **Phones:** every tier-1 and tier-2 cue needs content at 1 to 4 kHz.
- **Category loudness shape [LihFolk, one game's measurements]:** own swings > own hits ≈ abilities > enemy sounds > stingers only for big moments > UI far below > music and ambience as a bed. Copy the shape, not the numbers.
- Check: after levelling, the loudest thing in a recorded fight is a finisher or ultimate, not a UI click or ambience loop.

## 5. Voice budget

| Limit | Value [Rule of thumb, LihFolk reference project] |
|---|---|
| Live combat one-shots per client | ~24, with priority stealing |
| Same bank restart gap | ~30 ms (hits), 1 s (alerts) |
| Copies of one file at once | 2 to 3, choke the oldest |
| Own swing voices | ~7, a new swing chokes the previous same-layer swing |
| Distance gate | Don't start sounds beyond their max roll-off distance |
| Onlooker volume | ~0.7× |

Twenty players hit by one AoE should produce one or two transients plus a few different keys, not twenty copies of one file; copies sound thin and phasey, variety sounds bigger.

## 6. Fairness and accessibility
- Every tier-1 sound has a **visual twin** (posture glow, spark, telegraph glyph) for players with sound off ([[Deepwoken Combat Audio and UI Cues]]).
- Keep defensive cues the same loudness for every player regardless of weapon cosmetics. Paid kill sounds (as TSB sells) must never mask parry or telegraph sounds.
- Telegraph leads of 0.5 s or more for normal attacks so a learned sound can be reacted to **[LihFolk]**.
- Remember auto-parry cheats read the same cues; see [[Anti-Exploit for Combat]].

## 7. Mix test protocol
1. **Blind outcome test:** a tester names each outcome with eyes closed (hit, block, parry, guard break, crit).
2. **Crowd test:** 10+ players fighting in one area. Can you still hear your duel's parries?
3. **Latency test:** 200 to 300 ms simulated lag; contact must still feel attached to the swing.
4. **Phone test:** cheap earbuds and phone speaker.
5. **15-minute fatigue test:** anything irritating by minute ten is too loud, too frequent or too uniform.
6. **Silence test:** sound off; every danger still readable.

## Common mistakes
- Ability sounds louder than parry and block, so defenders miss the information.
- Everything at full volume and full spectrum; nothing stands out.
- Other players' fights as loud as yours.
- Music never ducks, so big hits feel small.
- Pumping duck (release under 150 ms).
- Paid cosmetic sounds overriding gameplay cues.

## Checklist
- [ ] Priority tiers written; each bank has a priority number.
- [ ] Separate Defensive bus, never ducked.
- [ ] Music and ambience sidechain-ducked under combat.
- [ ] Opponent promotion from tier 4 to tier 3.
- [ ] Voice caps, per-bank gaps, distance gate, onlookers at ~0.7×.
- [ ] Player sliders for Master, Combat, Music, Ambience, UI.
- [ ] Blind, crowd, latency, phone, fatigue and silence tests passed.

## Sources
- A Sound Effect, God of War sound interview (mixing down weaker attacks, side-chain ducking): https://asoundeffect.com/god-of-war-sound/
- Roblox docs, audio objects: https://create.roblox.com/docs/audio/objects
- LihFolk Vault V2: "Combat Sound Design and Feedback" (outcome matrix, priority stealing, ducking, telegraph timing, test protocol), "Spatial Audio and Mixing" (category loudness, voice caps, onlooker volume), "The Audio API - Players Emitters Wires and Effects" (sidechain pin, buses)
- GDC "Audio Choreography for Battle Design" (YouTube q6Vs3d6CrUc): queued, refused with a bot check on 2026-11-05, not watched

Related: [[Combat Sound Design]] · [[Combat Audio in Roblox - Sound vs Audio API]] · [[Hit Sound Layering Recipes]] · [[Deepwoken Combat Audio and UI Cues]] · [[Game Feel MOC]]
