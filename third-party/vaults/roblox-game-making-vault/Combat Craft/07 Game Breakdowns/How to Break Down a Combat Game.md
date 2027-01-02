---
tags: [breakdown, method, footage, frame-stepping, template, research]
source_confidence: medium
updated: 2026-11-04
---
# How to Break Down a Combat Game

> [!tldr]
> - A repeatable method for turning reference footage into numbers and design decisions: collect clips, frame-step them, fill a template, and compare against your own game.
> - Prefer your own recordings at 60 fps with an input display. YouTube clips are often edited (speed ramps, meme edits, cuts) and lose frames.
> - Label everything: **measured** (you counted frames), **observed** (seen, not counted), **unverified** (guides, wikis, comments).

## 1. Collect

- Record yourself playing the reference at 60 fps with an on-screen key display. Capture both attacker and victim perspectives if you can (two accounts or a friend).
- Grab 5 clips per core action: M1 chain, each ender, block, parry, dodge, a heavy ability, an ultimate, a kill.
- If using YouTube, pick **tutorial or raw gameplay** videos. Montage channels speed-ramp and cut on impact, which ruins timing (the TSB combo video checked for this vault was mostly meme edits).
- Note the game version or date; combat gets patched often.

## 2. Frame-step

- Extract frames with ffmpeg at the source rate for short windows (for example 1 to 3 s), or make a contact sheet: `fps=20` (or 60) plus `tile=10x6`. Crop to the fighters first so they are large enough to read.
- Use the HUD as a clock: the frame a health bar or number changes is when the hit registered on that client.
- Mark these frames: input, first anticipation pose, active (contact), hit-stop start/end (pose holds while time passes), knockback start, landing, recovery end, next possible input.
- Convert frames to milliseconds (60 fps: about 16.7 ms per frame).

## 3. Fill the template

Copy this block into a new note for each action you analyse.

```markdown
### <Game> - <Action>
- Source: <your recording or URL>, <date / version>
- Input → first motion: <frames> (measured / observed)
- Input → contact: <frames>
- Hit-stop: <frames> attacker / <frames> victim
- Victim reaction: <flinch / stagger / launch / ragdoll>, travel <studs est.>
- Recovery to next input: <frames>
- Camera: <shake? kick? FOV? zoom?>
- Screen: <flash colour, duration; colour grade; impact frames?>
- Sound layers heard: <whoosh / transient / body / tail / sweetener>
- UI feedback: <numbers, counters, bars>
- Defence options at this moment: <block / parry / dodge / escape>
- What makes it feel good: <one sentence>
- What we copy / what we change: <one sentence each>
```

## 4. Compare

- Put the same action from your game next to the reference, same camera distance, same frame rate.
- Write the differences as numbers ("our ender has no stop; reference has 5 frames").
- Change one thing at a time in your game ([[Feel Refinement Process]]).
- Do not copy numbers blindly: if your animations are longer or your camera is closer, equivalent feel needs different values.

## 5. Watch for traps

- **Editing**: speed ramps, zoom-ins and cut-on-impact in highlight videos.
- **Latency**: footage from a high-ping player shows late hits that are not the game's design.
- **Frame rate**: 30 fps captures can hide 1 to 2 frame stops entirely.
- **Confirmation bias**: watch for what is really there; ask a second person to count frames.
- **Copyright**: keep clips for private study; paraphrase what you learn.

## Common mistakes

- Analysing montages instead of raw play.
- Measuring only the attacker's screen.
- Writing impressions ("feels heavy") without frame counts.
- Mixing patch versions in one breakdown.

## Checklist

- [ ] Raw 60 fps clips with input display, both perspectives.
- [ ] Key frames marked and converted to ms.
- [ ] Template filled per action, labels on every number.
- [ ] Side-by-side comparison with your game, differences as numbers.

## Related

[[Feel Refinement Process]] · [[Reference Game Comparison]] · [[What Top Combat Games Share]] · [[Combat Animation Timing]] · [[Game Breakdowns MOC]]

## Sources

- FFmpeg filters documentation (fps, crop, tile): https://ffmpeg.org/ffmpeg-filters.html
- Method used for the TSB measurement in [[The Strongest Battlegrounds Combat Breakdown]] (tutorial video https://www.youtube.com/watch?v=GcAAtd-i6iU)
- Masahiro Sakurai, "Eight Hit Stop Techniques" (what to look for during a stop): https://www.youtube.com/watch?v=tycbMSjDDLg
