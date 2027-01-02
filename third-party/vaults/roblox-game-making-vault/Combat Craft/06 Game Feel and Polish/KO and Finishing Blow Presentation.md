---
tags: [game-feel, ko, finisher, kill, knock, execute, slow-motion, camera, stinger, first-blood, death-cam, pvp, roblox]
source_confidence: medium-low (Smash, Tekken, SF5, MK11 behaviour from wikis and press; Game Developer 2005 article; Deepwoken knock/grip from earlier vault breakdowns; beat timings are rule of thumb, not frame-stepped)
updated: 2026-11-05
---
# KO and Finishing Blow Presentation

> [!tldr]
> - The finishing blow is the **one moment every player in the fight is waiting for**. Give it the full stack, in order: **long hit-stop → (impact frame for match KOs) → slow-mo on the two bodies → camera hold → silence then stinger → "K.O." → return**. About 0.8 to 1.5 s for a kill, up to 2.5 s for a match-winning KO.
> - **Only after the server applies the lethal damage.** Smash's Finish Zoom sometimes promises a KO that never happens, and Tekken slows down for round-winning hits that whiff. Fighting games run at 1 to 3 frames of delay; on Roblox the lie would be obvious. Pay late rather than lie.
> - **Scale by stakes**: knock (Deepwoken down) T3-lite, open-world kill T3, round KO T3, match KO and clutch KO T4 ([[Special Moment Feedback Tiers]]). In a **knock-gate** game the knock is the climax of the fight and the grip/execute is a second, quieter beat ([[Death and Execution Animations]]).
> - **The killer keeps control; the victim gets the cinema.** The dead player can have a taken camera (they have nothing to do); the living killer gets slow-mo on the two bodies and an additive camera move only, because third parties can still hit them. Onlookers get a world-space burst and a 3D sound, nothing else.
> - **Finish type is a reward.** SF5 Arcade Edition gave a special gold KO to Critical Art finishes; Smash uses red-background Finish Zoom for likely game-enders. Give ultimates, perfect-parry punishes and clutch KOs a variant, and keep the plain KO plain.

Revised 2026-11-05: parry colour is an open decision (yellow/gold vs amber (255,170,40) vs blue); the colour named in this note is provisional until the single decision row in the open questions is settled.

Labels: **[Wiki]** · **[Press]** · **[Article]** · **[Vault]** earlier notes · **[Rule of thumb]**.

## 1. What other games do

| Game | Finishing presentation | Note |
|---|---|---|
| **Smash Ultimate** | Finish Zoom: when a hit will likely end the game, zoom to the impact, brief slowdown, red background, a fixed ping-and-slash sound, a shocked face on the victim; nearly absent with more than two players **[Wiki]** | Predicted from knockback and angle only, so it can trigger on hits that DI saves. The wiki lists the false positives as a known issue |
| **Sakurai** | His first "Creating Games" lesson covers stop effects; coverage notes he explains zooming and slowing on the finishing hit to build tension **[Press]** | Same principle as hit-stop, scaled up for the most important hit |
| **Tekken 7/8** | Slow-motion when a round-winning hit is about to land; it can fire when nothing connects **[Press]** | Tension before the result; accepted in a local-input game, not in ours |
| **SF5 Arcade Edition** | A Critical Art KO got gold triangles and a golden "K.O." beaming in with a blue effect **[Press]** | The finish type changes the KO graphic |
| **Mortal Kombat 11** | Fatal Blow and Fatality slow-mo finishing shots; the team said they wanted a final image someone would hang on a wall **[Press]** | Compose the end frame like a poster |
| **Action games (2005 survey)** | Brief slow motion on finishing moves (Prince of Persia's two-sword finisher) makes them clearer and more dramatic; screen flashes and replays for big moves **[Article]** | Slow-mo is for clarity as much as drama |
| **Deepwoken** | At 0 HP the body is knocked and stays down; the real kill is a grip, which is interruptible **[Vault]** | Two beats: knock (loud), grip (quiet, risky) |
| **TSB / JJS** | Ultimates end with their own impact frames and camera; a normal kill is a ragdoll launch and sound ([[TSB Awakenings and JJS Domains Shot Breakdown]]) **[Vault]** | Big finish only when the move itself was big |

## 2. Kill types and their budget

| Kill type | Tier | Total presentation | Camera (killer) | Camera (victim) | Onlookers |
|---|---|---|---|---|---|
| **Knock** (Deepwoken-style down) | T3-lite | 0.5 to 0.8 s | Small push-in, no slow-mo if anyone else is tagged | Short hold on the killer, then free camera while downed | 3D thud |
| **Grip / execute** | T3 (quiet) | The clip itself, 1.5 to 3 s | Player camera; executor stays vulnerable | Taken: orbit or close-up | Clip visible in world, 3D sound |
| **Open-world kill** | T3 | 0.8 to 1.2 s | Additive push-in, slow-mo on the two bodies only | Taken death cam 1.5 to 2.5 s, then death recap | 3D sound, ragdoll |
| **Arena round KO** | T3 | 1.0 to 1.5 s | Additive push-in + slow-mo | Taken death cam | Spectators: full killer view |
| **Match-winning KO** | T4 | 1.5 to 2.5 s then results | Taken camera allowed (match is over, no third party) | Taken | Spectators: full |
| **Clutch / ultimate / perfect-parry finish** | T4 variant | As match KO, plus a finish-type flourish | As above | As above | As above |

**[Rule of thumb]** for all numbers. A kill in an open server must not leave the killer staring at slow-mo while a third player lands a free combo. If the killer is tagged by anyone else, skip slow-mo on their screen and keep only the stinger and the flash.

## 3. The beat sheet (open-world kill, T3)

t = 0 is the server-confirmed lethal hit arriving on the client.

| Beat | t (s) | Length | What happens | Owner |
|---|---|---|---|---|
| 1. Freeze | 0 | 0.15 to 0.25 | Long hit-stop on both bodies ([[Hit-Stop and Impact Frames]]), victim white flash, music and ambience duck to near silence | HitStop, ScreenFX, Mix |
| 2. Impact | 0.2 | 1 to 2 frames | T4 only: impact frame ([[Impact Frames and Screen Effects]]). T3: a strong colour pulse instead | ScreenFX |
| 3. Slow-mo | 0.2 | 0.3 to 0.6 | Victim's launch or ragdoll and the killer's follow-through at 0.25 to 0.35x on this client only ([[Slow Motion and Time Effects]]); particles' `TimeScale` lowered; ragdoll starts after (physics cannot be slowed) | Slow-mo, VFX |
| 4. Stinger | 0.25 | 0.5 to 1.5 | Kill stinger lands on the slow-mo start: a short tonal hit with a tail. The music then **drops out** or swaps to a quiet "after" bed ([[Adaptive Combat Music]]) | Mix |
| 5. Callout | 0.3 | 0.6 to 0.9 | Killer: small "K.O." or kill icon in the callout lane; victim: "DEFEATED" plus killer name | UI |
| 6. Return | 0.7 to 1.0 | 0.2 to 0.3 | Slow-mo eases back to 1x, camera blends home, music returns over 1 to 2 s if the area is still hot | Camera, Mix |

Victim side after beat 3: a death cam (taken camera) that holds on the killer for 1.5 to 2.5 s, desaturated, then the death recap: one cause, top damage sources, the biggest hit ([[First Match and New-Player Protection]]).

### Match-winning KO (T4) differences
- Add the impact frame and a 100 to 300 ms **silence beat** before the stinger ([[Ultimate Move Staging]]).
- Slow-mo 0.6 to 1.0 s at 0.2 to 0.3x, a camera orbit or push-in to a composed end frame (both bodies, low angle, the killer's silhouette readable).
- A finish-type flourish: ultimate finish gets the ultimate's colour, perfect-parry finish gets the parry gold, clutch KO gets a heartbeat that stops on the hit ([[Low HP and Clutch Feedback]]).
- Then results. Hold the end frame 0.5 to 1 s before the results panel covers it.

## 4. Fairness and network rules

- **Confirm first.** The client starts the KO preset only when the server has applied the lethal damage (a reliable "moment" event, [[Combat Moment Event Bus]]). Hit-stop may already be running from the normal hit confirm; extend it rather than starting a second one.
- **Never pause the server.** All of it is per-client presentation; the server's clock and the ragdoll's physics run in real time ([[Multiplayer Cinematics and Fairness]]).
- **Third parties keep real time.** No slow-mo, no camera change for players not involved. Onlookers within about 60 studs get a world burst and a 3D stinger at reduced volume; beyond that, nothing.
- **Protect the killer only if you take their camera.** In a match-end T4 nobody can be hit. In open world, either keep the killer's camera free or grant a very short server-side cinematic lock (under 1 s), never both a taken camera and vulnerability.
- **Disconnects and drowning.** Deaths with no killer (fall, environment, combat log) get the victim's death cam but no killer reward and no stinger for anyone else ([[Combat Tagging and Combat Logging]]).
- **Simultaneous kills.** Trades get the T3 preset on both screens; neither gets a "winner" flourish.

## 5. First blood and kill streaks

- **First blood** only matters in arena or team modes with a clear start. Give the killer a T2 banner and stinger; others get a kill-feed line. In an open world there is no "first", so skip it.
- **Streaks** (3, 5, 10 kills without dying): a growing feed tag and a short stinger for the player. Avoid server-wide announcements in open-world games: they advertise a target and invite third-party hunts ([[Damage Numbers and Hit Indicators]] on kill feeds).
- League of Legends announcer lines (first blood, ace, multikills) work because a MOBA match is a closed arena with a shared start; a 30-player open server is not.

## Common mistakes

- KO slow-mo that starts on prediction and plays for a hit the server rejected.
- A kill-cam that freezes the killer's control while a third party is attacking.
- Every kill getting the T4 package, so a match win feels like any other kill.
- Ragdoll physics started during client slow-mo (it runs at full speed and pops).
- Music playing straight through the finishing blow; nothing marks the end.
- A long death cam plus a long respawn timer, so the victim waits through both.
- KO presets that ignore reduced motion (orbit cameras are the worst offender).
- Server-wide streak announcements in an open world.

## Checklist

- [ ] Kill types mapped to tiers; match KO is the only default T4.
- [ ] KO preset starts only on the server's lethal-damage event.
- [ ] Freeze → (impact frame) → slow-mo → stinger → callout → return, with timings.
- [ ] Killer keeps control in open world; victim gets the death cam and recap.
- [ ] Onlookers: world burst and 3D sound within range only.
- [ ] Ragdoll and knockback start after the slow-mo ends.
- [ ] Finish-type variants for ultimates, perfect-parry finishes and clutch KOs.
- [ ] Reduced motion: no orbit, no slow-mo, shorter freeze; stinger and text stay.

## Related

[[Special Moment Feedback Tiers]] · [[Low HP and Clutch Feedback]] · [[Combat Moment Event Bus]] · [[Adaptive Combat Music]] · [[Death and Execution Animations]] · [[Carry Grip and Execute]] · [[Ragdoll and Get-up]] · [[Slow Motion and Time Effects]] · [[Cinematic Camera for Ultimates]] · [[Multiplayer Cinematics and Fairness]] · [[Ultimate Move Staging]] · [[Game Feel MOC]]

## Sources

- SmashWiki, Special Zoom and Finish Zoom: https://www.ssbwiki.com/Finish_Zoom
- Destructoid on Sakurai's "Creating Games" (stop effects, KO zoom): https://www.destructoid.com/smash-boss-sakurais-big-surprise-is-a-new-youtube-channel/
- EventHubs, Tekken 8 slow-down on potential round-winning hits (2024): https://www.eventhubs.com/news/2024/may/15/tekken-8-emotions-roller-coaster
- EventHubs, SF5 Arcade Edition Critical Art KO sequence (2017): https://www.eventhubs.com/news/2017/oct/17/all-new-critical-art-ko-sequence-spotted-street-fighter-5-arcade-edition
- GoNintendo on MK11 slow-mo Fatality shots: https://gonintendo.com/stories/326935-mortal-kombat-11-s-slow-mo-fatality-moments-were-very-painful-t
- Jiesang Song, "Improving the Combat 'Impact' of Action Games", Game Developer (2005): https://www.gamedeveloper.com/audio/improving-the-combat-impact-of-action-games
- League of Legends wiki, Ace: https://wiki.leagueoflegends.com/en-us/Ace
- Roblox docs, ParticleEmitter (TimeScale): https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter
- LihFolk Vault V2: "Music and Adaptive Audio" (stingers duck music), "Comfort Toggles - Flashes Damage Numbers and Hit-Stop"
