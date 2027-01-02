---
tags: [game-feel, playtesting, iteration, process, footage, frame-stepping]
source_confidence: medium
updated: 2026-11-04
---
# Feel Refinement Process

> [!tldr]
> - Feel is found by iteration: change one thing, play, record, compare, repeat. Numbers only give a starting point.
> - Record footage at 60 fps, **frame-step** it, and compare side by side with a reference game doing the same action.
> - Expose every feel value (hit-stop, trauma, flash, knockback) as live-tunable data so you can change it in a running test without republishing.
> - Fresh testers decide. The developer stops noticing juice (Nijman) and stops noticing lag.
> - Test on the worst device and connection you support, not your PC.

## The loop

1. **Pick one moment.** "The 4th M1 does not feel like an ender", not "combat feels off".
2. **Record the current state** at 60 fps (Roblox's built-in recorder, OBS, or a phone capture for mobile).
3. **Record the reference.** The same action in a game that does it well (for example a TSB chain ender, a Deepwoken parry). See [[How to Break Down a Combat Game]].
4. **Frame-step both** (any video player with frame-advance, or extract a contact sheet). Note frame numbers for: input, first anticipation pose, contact, hit-stop start and end, knockback start, recovery end.
5. **Write the difference as numbers**: "ours: contact at frame 14 after input, no stop, flash 3 frames; reference: contact frame 9, 4-frame stop, flash 6 frames".
6. **Change one variable** in live data. Play it, record again.
7. **Blind check** with a tester: A/B two versions without saying which is new.
8. **Lock it** in the data with a short note of why, then move to the next moment.

## Frame-stepping tips

- At 60 fps one frame is about 16.7 ms. Count frames, then convert.
- Use a visible cue for input: an on-screen key display or a debug label that flashes on press. Without it you cannot measure input-to-action delay.
- Make a **contact sheet**: extract frames at 20 to 60 fps over 1 to 3 s and tile them (for example with ffmpeg `fps` + `tile` filters). Patterns jump out: where the pose holds (hit-stop), where the camera moves, how long the flash lasts.
- Health bars and damage numbers are timestamps: the frame they change tells you when the server applied the hit.
- Compare **victim view and attacker view**. Many feel bugs only show on the victim's screen (late knockback, missing flash).
- Record with simulated latency too. Studio's network simulation settings (incoming replication lag) show what a 150 ms player sees.

## Make feel data-driven

- One table per move: per-hit strength, hit-stop, trauma, kick, flash colour, sound set, knockback vector and duration. See [[Combat Animation Timing]] for where hit markers come from.
- Read it from a `ModuleScript` or attributes so a debug panel can edit values in a running test session.
- Add a **debug overlay**: show the last hit's strength, stop length, trauma, and the budget used. You will catch stacking bugs immediately.
- Keep a changelog of feel changes with before/after clips. Feel regressions are common when systems change underneath.

## How studios iterate (patterns from talks)

- **Stack one effect at a time** and judge each ("Juice it or lose it" builds a Breakout clone up layer by layer; Nijman's talk adds about 30 small changes to a bland shooter one by one).
- **Exaggerate, then pull back.** Push a value until it is clearly too much, then reduce. It is faster to find the range from both ends.
- **Small details accumulate.** Sakurai closes his hit-stop video saying each technique is invisible alone, but stacking them improves the game.
- **Playtest with fresh people often.** Your tolerance for shake and your memory of input timings drift.

## What to measure in a playtest

| Metric | How | Target (rule of thumb) |
|---|---|---|
| Input to animation start | Frame count from key display | 0 to 2 frames |
| Input to contact (fastest M1) | Frame count | Design choice; know your number |
| Hit-stop share of a combo | Debug log | Under about 15% of combo time (vault) |
| Time with visible shake | Debug log | Under about 10% of combat time (vault) |
| "Did that hit?" confusion | Ask testers after clips | Near zero |
| Motion discomfort | Ask; watch for players disabling shake | Nobody disables it in the first session |

## Common mistakes

- Changing five values at once and not knowing which one helped.
- Tuning only on a high-end PC at 0 ping.
- Judging from memory instead of side-by-side footage.
- Only the developer playtests feel.
- Hard-coded feel values buried in scripts, so every tweak needs a code change and republish.
- Copying a reference game's numbers without checking that its animation lengths and camera distance match yours.

## Checklist

- [ ] Feel values live in data and are editable at runtime.
- [ ] Debug overlay shows last hit's feel values.
- [ ] Reference clips collected for each core action.
- [ ] Footage frame-stepped and differences written as numbers.
- [ ] One change per iteration; before/after clips saved.
- [ ] Tested on a low-end phone and with simulated latency.
- [ ] Fresh tester session every week of combat work.

## Related

[[How to Break Down a Combat Game]] · [[Polish Checklist]] · [[Game Feel Principles for Combat]] · [[Reference Game Comparison]] · [[Combat Animation Timing]] · [[Styl Animator MOC]] · [[Game Feel MOC]]

## Sources

- Martin Jonasson and Petri Purho, "Juice it or lose it": https://www.youtube.com/watch?v=Fy0aCDmgnxg
- Jan Willem Nijman, "The art of screenshake": https://www.youtube.com/watch?v=AJdEqssNZ-U
- Masahiro Sakurai, "Eight Hit Stop Techniques": https://www.youtube.com/watch?v=tycbMSjDDLg
- Roblox docs, testing modes and network simulation in Studio: https://create.roblox.com/docs/studio/testing-modes
- FFmpeg filters documentation (fps, tile): https://ffmpeg.org/ffmpeg-filters.html
- LihFolk Vault V2: "Hit-Stop and Screen Shake Tuning by Numbers" (budgets, tuning workflow)
