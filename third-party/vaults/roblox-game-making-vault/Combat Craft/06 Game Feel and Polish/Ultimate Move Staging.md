---
tags: [game-feel, ultimates, awakening, cinematics, staging, beat-sheet, roblox, pvp, anime]
source_confidence: medium (beat timings frame-stepped from TSB/JJS showcase footage at 2-4 fps, so ±0.25-0.5 s; tier numbers are rule of thumb; reference-project numbers via the read-only LihFolk vault)
updated: 2026-11-05
---
# Ultimate Move Staging

> [!tldr]
> - An ultimate is a **short film with a gameplay contract**. Build it as a beat sheet: **Trigger → Cut-in → Wind-up hold → Release → Climax (impact frame + hit-stop + slow-mo) → Aftermath wide → Return**. Every beat has a duration, an owner (animation, camera, VFX, server) and a marker.
> - Size the film by **what is at stake**: a hit-confirmed ultimate on one victim gets 1.5-3 s of taken camera (**hard cap 3.0 s** in this game); a self-buff **awakening** gets 2-5 s and may run longer only if the caster is protected; a **domain** is a 1-1.5 s cut-in plus a transition, then it becomes a *gameplay state* with the player's own camera. Frame-stepped footage: TSB Hunter's Mark's cinematic part is about 4 s, JJS domain intros are about 5 s from banner to arena, TSB's Zombieman awakening runs about 14-16 s (observed).
> - Anime rhythm: **impact, short pause, bigger impact, longer pause** (Demon Slayer breakdown). Fast-fast-hold. Hold the money pose for 0.5-1.5 s; a famous Broly punch holds about 38 frames.
> - The ultimate only starts its cinematic **after the server confirms the hit** (or for awakenings, after the server grants protection). Whiffs play a short non-cinematic version.
> - One owner per layer: the cinematic owns camera, FOV, grade and letterbox while it runs; kits' own shake/FOV helpers must yield. See [[Cinematic Camera for Ultimates]] and [[Multiplayer Cinematics and Fairness]].

Revised 2026-11-05: the climax FOV change is a film shot owned by [[Cinematic Camera for Ultimates]], not a gameplay kick; any FOV kick outside a taken camera clamps to ±6° ([[Feel Preset Library]] conflict 7).

Revised 2026-11-05: the film-length rule is now one number. **Every taken-camera film is ≤ 3.0 s**, and protection is capped at film + 0.25 s = 3.25 s ([[Multiplayer Cinematics and Fairness]]). Why 3 s and not ~4 s: in this game the only taken-camera ults are one-use awakening finishers ([[Ultimate and Awakening Meters]]), so the finisher rule and the top tier are the same thing; a duel is 20-30 s, and every second of film is a second neither player plays. The ~4 s top tier was the TSB Hunter's Mark observation and stays as reference only; a "top-tier" film gets its weight from a second action shot that replaces the wind-up hold, not from extra time. Found by [[Ultimate Showcase]].

Labels: **[Observed]** frame-stepped footage · **[Docs]** Roblox docs · **[Ref]** reference project via the LihFolk vault · **[Rule of thumb]**.

## 1. Three kinds of "big move"

| Kind | What it is | Camera | Typical length | Example |
|---|---|---|---|---|
| **Cinematic ultimate** | Hit-confirmed strike or grab that plays a scene on attacker and victim | Taken (Scriptable) for attacker and victim; additive for onlookers | 1.5-3 s of taken camera (hard cap 3.0 s; TSB's ~4 s is reference only), after 0.2-1 s of normal-camera setup | TSB Garou "Hunter's Mark": grab and hits on the normal camera, then about 4 s of black screen, kanji, ink impact frame and red tunnel **[Observed]** |
| **Awakening / transformation** | Self-buff that swaps moveset, aura and music | Taken for the caster only, or additive | 2-5 s recommended; TSB's Zombieman runs about 14-16 s **[Observed]** | TSB awakenings (meter-earned) |
| **Domain / field** | Changes the arena (sky, floor, rules) for a while | Cut-in banner on screen; player keeps their camera | 1-1.5 s banner + 2-4 s transition, then a state lasting many seconds | JJS domains **[Observed]** |

Long awakenings work in TSB because the server is a free-for-all brawl where awakening is the climax of a fight and the caster is protected. In a Deepwoken-style duel game, keep taken-camera time short; every second of cinematic is a second neither player is playing.

## 2. The beat sheet (cinematic ultimate, standard tier)

Times are from the confirmed hit (t = 0). They are a starting point **[Rule of thumb]**, informed by the TSB/JJS frame-steps in [[TSB Awakenings and JJS Domains Shot Breakdown]] and the reference-project grammar **[Ref]**.

| Beat | t (s) | Length | Animation | Camera | VFX / screen | Server |
|---|---|---|---|---|---|---|
| 0. Trigger | −0.3 to 0 | 0.2-0.5 | Startup of the ult move on the normal camera (a grab, a dash-in) | Player camera, small FOV punch in (−3 to −5°) | Charge glint, release flash | Hit confirm → set `CinematicUntil` on both, freeze anchor CFrame |
| 1. Cut-in | 0 | 0.4-1.0 | Attacker snaps to a held **hero pose** (stepped keys) | Hard cut to HERO: low, close, slight dutch, slow push-in | Diagonal **cut-in banner** with portrait and move name, letterbox in over 0.3 s, world grade shifts | Nothing new; both players locked |
| 2. Wind-up hold | 0.6 | 0.3-0.8 | Coil pose held, small breathing motion, hair/cloth overlap | ESTABLISH: wide behind the attacker, victim in frame, or a slow orbit | Converging specks, rising sound, world darkens | — |
| 3. Release | 1.2 | 0.1-0.25 | Snap to contact on 1-2 frames, smear | Cut **on action** to a low three-quarter past the victim | Speed lines (radial, to the contact point) | — |
| 4. Climax | 1.4 | 0.2-0.5 | Contact pose **held** (hit-stop on both rigs) | Push-in or smash cut to reverse angle on the impact frame; FOV shot +6 to +10° outward (inside the taken-camera film this is a camera shot owned by [[Cinematic Camera for Ultimates]], not a gameplay kick; outside a film, kicks clamp to ±6°) | **Impact frames** 2-4 at 30 fps, colour inversion, shake after the freeze | Damage applied at the climax time (server time) |
| 5. Slow-mo | 1.6 | 0.3-0.6 | Victim launch at 0.2-0.35x | Camera time slowed, slight drift | Debris, shockwave, particles `TimeScale` lowered | Nothing; server runs real time |
| 6. Aftermath | 2.1 | 0.5-0.9 | Victim flies / ragdolls; attacker recovery pose | Wide crane up and back, shows the result | Crater, dust, lingering ring; grade eases out | Knockback velocity applied when slow-mo ends |
| 7. Return | 2.8 | 0.3-0.55 | Attacker back to stance | **Blend** into the player's own camera (their zoom and yaw) | Letterbox out, HUD back | Clear `CinematicUntil` (or let it expire) |

Total taken camera: about 3 s, which is also the hard cap. A light-tier ult can cut beats 2 and 5 (about 1.5 s); a top-tier ult swaps the wind-up hold for a second action shot and a smash cut and stays ≤ 3.0 s (TSB's top tier runs about 4 s; we don't copy that length). The reference project scales the same grammar by tier: climax cut 0.24-0.34 s before the climax, slow-mo 0.16-0.34 s at 0.32-0.16x, letterbox bars 9.5-12% **[Ref]**.

### Awakening beat sheet

| Beat | Length | Content |
|---|---|---|
| Anticipation | 0.5-1.2 s | Crouch or rise, aura converging, ground vortex, music cuts out |
| Cut-in | 0.5-1.0 s | Portrait banner or a close-up on the eyes |
| Burst | 0.2-0.4 s | Impact frame, dome blast, crater, ground ring, shake for nearby players |
| Reveal hold | 0.5-1.0 s | Hero pose in the new aura, low angle, music swap lands |
| Return | 0.3-0.5 s | Blend back; awakened HUD state |

See [[Auras and Charge-ups]] for the VFX side and [[Ultimate VFX Escalation]] for how far to push each beat.

### Domain beat sheet (JJS model)

1. **Banner** (about 1-1.25 s **[Observed]**): a slanted strip across the upper screen with the portrait and "DOMAIN EXPANSION", while the caster holds a hand-sign pose. The 3D camera does not move.
2. **Transition** (about 2-4 s **[Observed]**): the world is covered (white smoke flood, black ink wipe, a speed-line tunnel), sometimes monochrome first, then colour pops in.
3. **State**: the new skybox and floor stay for the duration; the player's normal camera returns and fighting continues inside. Constant ambient VFX (slash lines in Malevolent Shrine) tell everyone the rules changed.

The transition hides the swap of the environment (skybox, lighting, floor parts) the same way an anime cut hides a background change.

## 3. Anime pacing rules that transfer

- **Contrast of timing.** Impact, short pause, bigger impact, longer pause. Do not run 3 s at the same intensity (Demon Slayer breakdown).
- **Fast moves, held poses.** The Broly breakdown notes quick camera shifts for speed, then long holds before the punch; the punch itself held about 38 frames for drama (at 24 fps that is about 1.6 s). On Roblox, hold for 0.5-1.5 s inside a cinematic only; never in neutral.
- **Cut on action.** Cut at contact or on a big motion, so the eye follows movement across the cut.
- **Several close angles can fake one rotation.** Demon Slayer's neck slice is three quick cuts at similar angles that read as one orbit. Three 0.15 s hard cuts are cheaper to keep wall-free than one orbit.
- **A wide after the big moment.** The aftermath shot lets players see the result (who flew where).
- **Light is a beat.** Darken the world before the release; flash at contact.

Composition and anime techniques in detail: [[Anime Fight Cinematography]].

## 4. Gameplay contract

| Question | Answer to decide per ultimate |
|---|---|
| When does the film start? | On server hit confirm. Never on button press. |
| What if it whiffs? | A short non-cinematic recovery animation and full cooldown (or partial meter refund). |
| Who is protected? | Attacker and victim, capped at the film length + 0.25 s, hard cap 3.25 s. See [[Multiplayer Cinematics and Fairness]]. |
| Where does damage happen? | Server time at the climax; the client plays the impact on its local climax frame. |
| Where does the victim end up? | Defined landing point (anchor + offset), raycast to the floor; no free physics during the film. |
| Can it be interrupted? | Only by attacker death or disconnect (both restore at once). |

## Common mistakes

- Starting the cinematic on button press, so whiffs take both cameras.
- Same intensity for 3 s: no pauses, so nothing reads as the climax.
- A long awakening with no protection in a 15-player server.
- Damage applied before the victim is in place, so the victim dies away from the explosion **[Ref]**.
- Kits firing their own shake and FOV during the ult, doubling the camera effects **[Ref]**.
- No aftermath wide: players never see what the move did.

## Checklist

- [ ] Beat sheet written with times, owners and markers.
- [ ] Taken-camera time within the tier budget (light 1.5 s; standard and top ≤ 3.0 s hard cap).
- [ ] Starts on server confirm; whiff version exists.
- [ ] One climax marker; damage scheduled to it.
- [ ] Hero pose and climax pose read from the HERO and CLIMAX camera angles.
- [ ] Aftermath wide and blended return.
- [ ] Reduced-motion and flashing settings respected.

## Related

[[Cinematic Camera for Ultimates]] · [[Multiplayer Cinematics and Fairness]] · [[Ultimate Animation Workflow]] · [[Ultimate VFX Escalation]] · [[Anime Fight Cinematography]] · [[TSB Awakenings and JJS Domains Shot Breakdown]] · [[Slow Motion and Time Effects]] · [[Combat Camera]] · [[Hit-Stop and Impact Frames]] · [[Game Feel MOC]]

## Sources

- Footage, frame-stepped for this note: "MONSTER & COSMIC GAROU | FULL SHOWCASE" (Foxou): https://www.youtube.com/watch?v=B8M7Pjsh_4E · "ZOMBIE MAN AWAKENING + ALL NEW VARIENTS FULL SHOWCASE" (Av Gamer): https://www.youtube.com/watch?v=JSHPE43t3DM · "Every Domain Expansion in Jujutsu Shenanigans (2026)" (Tirepin): https://www.youtube.com/watch?v=SGez4ZSv5ys
- "Yuya Takahashi: Animation Breakdown - Vegeta VS Broly" (ForgottenRelics): https://www.youtube.com/watch?v=Gjvb0mP2fSE
- "The Secret Behind Demon Slayer's Animation! | VISUALS BREAKDOWN" (Damon Billiot): https://www.youtube.com/watch?v=lEkLJX0q6gs
- "How To Make Cutscenes Like A Pro | Roblox Studio" (Ludius): https://www.youtube.com/watch?v=6D9T4iaQHAc
- LihFolk Vault V2: "Cinematic Ultimates" (shot grammar, tier table, anchor contract), "Cameras and Cutscenes"
