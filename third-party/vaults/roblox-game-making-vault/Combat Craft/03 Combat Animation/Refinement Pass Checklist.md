---
tags: [combat-animation, critique, polish, review, checklist, workflow]
source_confidence: medium (synthesised from animator critiques, AAA workflow coverage and the LihFolk review checklist)
updated: 2026-11-04
---
# Refinement Pass Checklist

> [!tldr]
> - Polish in **passes**, each with one question: blocking → timing → spacing and arcs → overlap → contact and impact → in-game feel → readability → cleanup.
> - Always review **in-game**, at real speed, from the **player camera and a bystander camera**, with hit-stop, VFX and SFX on. Studio playback lies.
> - Critique with the **frame-step + silhouette + slow-motion + mirror** toolkit: step frame by frame for pops, black-out for silhouettes, watch at 0.25x for arcs, flip horizontally for fresh eyes.
> - Ask "**does it feel instant? does it read? does it hit? does it hand off cleanly?**" for every move.
> - Animators spend days polishing single fast moves (New Frame Plus on Smash). Budget for it on the core verbs (M1s, block, dash) because players see them thousands of times.

## Pass order

### Pass 1: Blocking (poses only, stepped)
- [ ] Stance, wind-up, contact, follow-through keys exist and read as silhouettes alone
- [ ] Line of action changes between wind-up and contact
- [ ] Direction of attack obvious from the wind-up
- [ ] Start and end poses match the stance (or the chain link)

### Pass 2: Timing (move keys in time, still stepped or linear)
- [ ] Startup, active and recovery match the move spec (see [[Combat Animation Timing]])
- [ ] Something moves on f1
- [ ] Contrast: slow load, 1 to 3 f strike, long follow-through
- [ ] Holds exist where intended (coil, contact moving hold)

### Pass 3: Spacing and arcs (splines on)
- [ ] Contact segment accelerates in; decelerates after
- [ ] Hand, fist or blade tip travel on clean arcs (trace them frame by frame)
- [ ] No unintended InOut stops on every key (robotic)
- [ ] Dense keys through wide strikes (every 2 f or fewer)

### Pass 4: Overlap and follow-through
- [ ] Torso leads the arm into the strike by 1 to 2 f, and the arm overshoots
- [ ] Head settles last; off-arm counter-moves
- [ ] Recoil after contact
- [ ] No two body parts start and stop on the same frame unless intended (a "hit" snap)

### Pass 5: Contact and impact
- [ ] Contact pose crisp and committed, good frozen for hit-stop
- [ ] Markers on correct frames (see [[Markers for Hitboxes and VFX]])
- [ ] Trail or smear covers the strike frames only
- [ ] Hit reaction on the victim snaps in and is directional (see [[Hit Reactions and Stun]])

### Pass 6: In-game feel
- [ ] Played with real inputs at 60 fps; input-to-visible-change under 2 frames on the client
- [ ] Chains flow at full mashing speed and at slow cadence
- [ ] Cancels into dash and block feel available when expected
- [ ] Root travel matches the feet; no skating (see [[Root Motion vs Velocity in Roblox]])
- [ ] Hit-stop, shake, SFX and VFX on: does it hit hard? (see [[Hit-Stop and Impact Frames]])

### Pass 7: Readability
- [ ] Viewed from behind (attacker camera), side and front
- [ ] Viewed from 40+ studs (bystander) and at thumbnail size
- [ ] Viewed with 150 to 250 ms simulated latency on a second client: does the strike still read without the wind-up?
- [ ] Heavies and crits distinguishable from M1s within 6 to 8 f

### Pass 8: Cleanup
- [ ] No joint pops at 60 Hz or 144 Hz (frame-step the in-game recording)
- [ ] No arm-through-torso clipping on key frames (fast-frame clipping is acceptable)
- [ ] Last frame within a few degrees of the stance or next link
- [ ] Priority, looping and upper-body copies set correctly
- [ ] Marker times re-exported to move data

## Critique questions (use in reviews)

1. If I cut to black right before the strike, can I tell what was coming? (New Frame Plus' anticipation test)
2. Which single frame would I screenshot for this move? Is it the contact frame?
3. Where is the weight? Which foot (hip) carries it at contact?
4. What is the slowest part? Should it be?
5. What does the victim do, and does it match the attacker's power?
6. Would a new player recognise this move the second time they see it?

## Getting feedback

- Post side-by-side clips: the in-game player camera and a side view at 0.5x.
- DevForum critique threads routinely flag the same issues: abrupt starts and stops (fix the easing), missing wind-ups, missing follow-through, a torso that doesn't lag. Pre-check those before posting.
- Use real reference: film yourself or find martial arts breakdowns. Tutorials stress that reference is where good poses come from.

## Common mistakes

- Polishing spacing before timing is locked, then redoing the work.
- Reviewing only in the editor at the wrong frame rate.
- Reviewing without VFX and SFX. Half the impact is missing, so animators over-exaggerate the body.
- Reviewing only your own client. Bystanders see a different (later, partial) move.

## Checklist

- [ ] All eight passes done for every core verb
- [ ] In-game review on two clients with latency
- [ ] Critique questions answered
- [ ] Data (markers, timings) re-exported after the last change

## Related
[[Combat Animation MOC]] · [[Common Beginner Animation Mistakes]] · [[Combat Animation Principles for R6]] · [[Styl Animator MOC]]

## Sources
- New Frame Plus, Smash Bros Link breakdown (days of polish per move; frame-by-frame critique): https://www.youtube.com/watch?v=3kTYazhO3fs
- New Frame Plus, Anticipation (cut-to-black test): https://www.youtube.com/watch?v=28s1Hv3Zqlo
- Class Creatives, AAA attack workflow (cube blocking, layer-by-layer refinement): https://www.youtube.com/watch?v=82Jt_lSp7Bc
- DevForum, "How could I improve on the impact of these anims?": https://devforum.roblox.com/t/how-could-i-improve-on-the-impact-of-these-anims/1741255
- DevForum, "Tips on smooth animation": https://devforum.roblox.com/t/tips-on-smooth-animation/1025384
- "Roblox Animation for Beginners, M1 Combos" (use reference and breakdowns): https://www.youtube.com/watch?v=2FwaIG87LYo
- LihFolk Vault V2: "Combat Animation Craft" checklist, "Animation Review Checklist"
