---
tags: [breakdown, deepwoken, souls-like, parry, posture, feint, roblox, pvp]
source_confidence: medium-low
updated: 2026-11-05
---
# Deepwoken Combat Breakdown

> [!tldr]
> - Deepwoken (Monad Studios East) is a paid-access, permadeath souls-like RPG. Its combat is the closest Roblox reference for a **deliberate, read-and-punish** PvP game: M1s, feints, parries, posture, rolls and mantras (abilities).
> - Feel comes from **commitment and mind games**, not spectacle: every swing can be feinted, every parry can be baited, and posture turns repeated defence into a guard break.
> - Presentation is grounded: close over-the-shoulder camera, muted world palette, translucent white slash arcs, bright elemental mantra VFX, and a distinctive parry sound players listen for.
> - Lesson for an anime R6 game: the defensive layer (parry, feint, posture) is what gives M1s depth. Copy the readability and the feint rules, not the slow onboarding.

## Snapshot

| Field | Value | Label |
|---|---|---|
| Creator | Monad Studios East | Measured (vault, Roblox API, 29 Oct 2026) |
| Access | 400 Robux paid access | Measured (vault) |
| All-time peak CCU | about 62K (Dec 2022, "Verse 2" layer 2 release) | Measured (vault, Rolimons) |
| Server size | 30 | Measured (vault) |
| Combat model | Real-time souls-like, posture, permadeath stakes | Observed |

## What the combat looks like (observed in footage)

- **Camera**: tight over-the-shoulder shift-lock view; the character fills a large part of the frame. Fights are read at close range.
- **HUD**: vertical bars at the bottom left (health and resources), a horizontal bar centre-bottom above the hotbar, a combat-tag warning ("in danger") at the top centre, and a large ability hotbar. Very few floating numbers.
- **M1 visuals**: wide, semi-transparent white swing arcs that show the weapon's reach; elemental mantras add bright fire/ice/lightning particles on top of a desaturated world.
- **Palette**: earthy, foggy environments so VFX and silhouettes pop.

## The combat grammar

| Element | What it does | Label |
|---|---|---|
| M1 chain | Weapon-type swings; light weapons fastest, heavy weapons slow but strong against posture | Community guides (unverified numbers) |
| Feint | Cancel your M1 mid-swing (or cancel into a mantra) to bait a parry, then hit or circle behind for a back hit | Feinting guide video |
| Parry | Tap block right before impact; negates damage and swings posture in your favour | Community guides |
| Block | Hold block; absorbs hits but builds your posture | Community guides |
| Posture | A bar that fills when your block is hit or you get parried; full posture = guard break / stun | Feinting guide video |
| Posture stacking | Pressuring blocks and getting your heavy attacks parried until the opponent's posture fills | Feinting guide video |
| Roll / dodge | Avoids an attack without spending a parry; counter to feint pressure ("roll then parry") | Feinting guide video |
| Flourish | After 3 consecutive M1s the 4th action is an automatic kick that knocks the target away and ends the string; only feintable with a mantra | Wiki (pass 2) |
| Auto-parry | A successful parry grants 0.3 s of auto-parry and resets the 1.2 s parry cooldown; some crits and mantras grant auto-parry when parried, which hides animations | Wiki + SpidersDW (pass 2) |
| Talents and criticals | Change timing (for example +0.05 s roll i-frames, +20% parry frames, speed on parry). Pass 1 said Lightspeed Reflexes gives auto-parry after a feint; the current wiki says a 60% speed boost instead | Wiki (pass 2) |
| Telegraph glyphs | Coloured glyph plus a sharp sound marks attacks that need a specific answer (guard break, dodge, parry, and others); colour = element | Wiki (pass 2) |
| Perfect cast | A sound cue during the cast; clicking on it casts faster | Wiki (pass 2) |

A subtle design: the more posture damage your attack would do, the more posture **you** take back when it is parried (feinting guide). That turns heavy attacks into a risk, not just a reward.

## Timing and hit feel

- No frame data was measured for this note. Pass 2 collected wiki numbers (parry cooldown 1.2 s, guard-break stun 1.05 s, roll i-frames 0.3 s, base hitstun about 0.9 s, mantra windups 0.45–0.7 s) in [[Deepwoken Mechanics Reference]] and [[Deepwoken Parry Feint and Posture Numbers]]. The M1 feint endlag is disputed (wiki "very slight" vs a guide's "2 s").
- Hit-stop looks short and understated on M1s compared to battlegrounds games (observed, not frame-counted). Weight comes from animation, sound and posture consequence rather than long freezes.
- The defining feedback is the **parry**: a distinct sharp sound and flash that both players recognise instantly. Guides tell players to listen for it.

## Why it feels good

1. **Every input is a commitment.** You can be punished for swinging, so landing a hit feels earned.
2. **Mind games at M1 level.** Feint versus parry versus roll is rock-paper-scissors at 0.3 s scale; a basic attack is never just a basic attack.
3. **Readable windows.** Wind-ups and recoveries are visible, so deaths feel fair (important when death can be permanent).
4. **Audio-first defence cues.** Parry and block sounds carry information the screen does not.
5. **Restraint.** Few damage numbers, muted palette, short VFX on M1s: when a big mantra lands, it stands out.

## What to take for an anime R6 PvP game

- A feint rule for M1s (cancel window + a cost) and a parry that rewards timing with posture swing.
- A posture or guard meter that makes turtling lose over time.
- A distinct parry audio-visual signature. See [[Combat Sound Design]] and [[Screen Effects]].
- Close shoulder camera for duels. See [[Combat Camera]].
- Avoid: punishing onboarding and unreadable deaths (vault teardown's main warning), server-only parry checks that feel late on high ping.

## Common mistakes when copying this style

- Parry window copied from footage without measuring your own latency budget; on Roblox the parry check usually needs some server-side grace.
- Feints with no cost, so offence always wins.
- Posture bar with no UI, so guard breaks feel random.
- Adding battlegrounds-style long hit-stop to every M1, which slows the mind-game rhythm.

## Checklist

- [ ] M1 feint window and cost defined.
- [ ] Parry: window, reward (posture swing, stun), and distinct sound/flash.
- [ ] Posture visible and readable.
- [ ] Roll as an alternative defence with its own risk.
- [ ] Wind-ups readable at shoulder-camera distance.

## Related

[[Deepwoken Mantra VFX Language]] · [[Deepwoken Combat Audio and UI Cues]] · [[Deepwoken Mantra Casting Animation]] · [[Deepwoken Dodge Roll and Tempo]] · [[Reference Game Comparison]] · [[What Top Combat Games Share]] · [[Type Soul Combat Breakdown]] · [[Combat Animation Timing]] · [[Hitbox Design]] · [[Game Feel Principles for Combat]] · [[Game Breakdowns MOC]]

## Sources

- Footage: "Saving Freshie From Gankers... | Deepwoken" (SoloXI): https://www.youtube.com/watch?v=hpSXEwRTLyA
- "Feinting Masterclass: An In Depth PVP Guide | Deepwoken" (Frznmt): https://www.youtube.com/watch?v=vsyeUJs7nTU
- Recapio summary, "Top 5 PvP Mechanics YOU NEED to Learn | Deepwoken": https://recapio.com/digest/top-5-pvp-mechanics-you-need-to-learn-deepwoken-by-spidersdw
- Deepwoken wiki, Controls: https://deepwoken.fandom.com/wiki/Controls
- itemlevel.net heavy weapon guide (feint into parry): https://itemlevel.net/deepwoken-heavy-weapon-guide-combos-instant-uppercut/
- LihFolk Vault V2: "Teardown - Deepwoken"
