---
tags: [game-feel, slow-motion, time-scale, ultimates, roblox, multiplayer]
source_confidence: medium
updated: 2026-11-05
---
# Slow Motion and Time Effects

> [!tldr]
> - Slow-mo is hit-stop's big sibling: for kills, ultimates and match-deciding parries. Use it rarely or it stops meaning anything.
> - Roblox has **no global time scale**, and in multiplayer you cannot slow the world for one player anyway. Fake it locally: slow animation tracks (`AdjustSpeed`), particles (`ParticleEmitter.TimeScale`), sounds (`PlaybackSpeed` or pitch effects), and the camera.
> - Keep server simulation real-time. Slow-mo is presentation on the clients involved, short (0.3 to 1.0 s; rule of thumb), and must catch up or end cleanly.
> - Nijman's cheap trick: drop the visible frame rate at a climactic kill and it reads as slow-mo.

Revised 2026-11-05: the slow-mo push-in is −5 to −6° (was −5 to −10°), inside the ±6° kick clamp; inside a taken-camera film the film owns FOV ([[Feel Preset Library]] conflict 7).

## Where it fits

| Moment | Effect | Label |
|---|---|---|
| Final kill of a round / duel | 0.5 to 1.0 s at 0.2x to 0.35x on the two fighters, camera push-in | Rule of thumb |
| Ultimate impact | 0.2 to 0.4 s at 0.1x to 0.3x after the hit-stop, then normal speed with knockback | Rule of thumb |
| Perfect parry / timing hit | 0.15 to 0.3 s slow on the parried attacker only | Rule of thumb |
| Every hit | Never | — |

Fighting games use it the same way: SugarPunch notes that 3D fighters like Tekken lean on extreme slow-motion for match-ending blows instead of long freezes.

## Building it on Roblox (client side)

| Thing | How to slow it | Note |
|---|---|---|
| Character animations | `AnimationTrack:AdjustSpeed(speed * factor)` for every playing track on the involved characters | Restore saved speeds afterwards; see [[Hit-Stop and Impact Frames]] for catch-up |
| Particles | `ParticleEmitter.TimeScale` (0 to 1) | Beams and trails have no time scale; tween their properties instead |
| Tweens | Create slowed versions or pause and restart | `TweenService` has no global scale |
| Sound | `Sound.PlaybackSpeed` (pitch drops too, which sells slow-mo) or a low-pass on the music bus | Duck music for drama |
| Physics | Cannot be slowed per client. Anchor or hold the involved bodies locally only if they are client-owned visuals, or schedule knockback to start after the slow-mo | Never anchor server parts for a visual effect |
| Camera | Push in (FOV down 5 to 6 degrees as an additive kick inside the ±6° clamp; inside a film the film owns FOV), slow orbit, desaturate the world | See [[Combat Camera]], [[Screen Effects]] |

Network rules:
- The server keeps running at real time; the slowed clients catch up when slow-mo ends (by running animation fast briefly, or by snapping to the server state during a cut or flash that hides it).
- Only the involved players (and maybe spectators) see the slow-mo. Third parties in the same arena must not lose real-time control, so do not slow anything that affects their input.
- Grant brief invulnerability or a "cinematic lock" on the server if the slow-mo moment would otherwise let a third player punish the fighters unfairly. Make it short.

## Common mistakes

- Slowing on the server (anchoring, waits) and freezing everyone.
- Forgetting particles or sounds, so half the scene runs at full speed.
- Slow-mo on frequent events (players lose the sense of rhythm and the game feels laggy).
- No catch-up: animations end 0.5 s behind the server.
- Long kill-cams in an open arena where others can still attack.

## Checklist

- [ ] Reserved for kills, ultimates and perfect parries.
- [ ] Tracks, particles, sounds and camera all slowed together, then restored.
- [ ] Server unchanged; clients catch up or hide the snap.
- [ ] Third parties unaffected.
- [ ] Respects reduced-motion settings (shorter or none).

## Related

[[Hit-Stop and Impact Frames]] · [[Screen Effects]] · [[Combat Camera]] · [[Combat Sound Design]] · [[Game Feel MOC]]

## Sources

- Jan Willem Nijman, "The art of screenshake" (frame-rate drop as slow-mo): https://www.youtube.com/watch?v=AJdEqssNZ-U
- SugarPunch, "What Is Hitstop?": https://www.youtube.com/watch?v=s4HKw7Hqqd0
- Roblox docs, ParticleEmitter (TimeScale): https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter
- Roblox docs, AnimationTrack: https://create.roblox.com/docs/reference/engine/classes/AnimationTrack
- Roblox docs, Sound: https://create.roblox.com/docs/reference/engine/classes/Sound
