---
tags: [combat-animation, mistakes, beginner, debugging, r6, roblox]
source_confidence: medium-high (recurring issues across DevForum critique threads, tutorials and the LihFolk vault)
updated: 2026-11-04
---
# Common Beginner Animation Mistakes

> [!tldr]
> - The top five: **no wind-up**, **easing into contact (soft hits)**, **arm-only motion (static torso)**, **abrupt starts and stops (linear or no easing)**, **no follow-through or recoil**.
> - The top five Roblox-specific ones: **wrong priority** (walk overrides the attack), **default 0.1 s fade** eating the wind-up, **RootJoint used for travel**, **clips ending far from the stance**, and **hit-stop baked into the clip**.
> - Most are fixable in minutes once spotted. Use this as a pre-review scan before [[Refinement Pass Checklist]].

## Craft mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| No wind-up | Punches pop from nowhere; no power | Add a coil: torso away, arm cocked, 2 to 10 f (see [[Anticipation Contact Follow-through]]) |
| Wind-up too long on M1s | Feels laggy | Pose-pop on f1, shorter coil; put the power in follow-through |
| Ease Out into contact | Soft, floaty hit | Ease In or linear into contact; Out after |
| Linear or default easing everywhere | Robotic; abrupt starts and stops | Set ease per key (try Cubic first, as DevForum suggests); smooth torso curves in the curve editor |
| InOut on every key | Stops dead at every pose | Use moving holds and overlapping keys |
| Arm-only motion | Robot arm on a statue | RootJoint yaw and pitch; torso leads the arm by 1 to 2 f |
| Torso and arm perfectly synced | Stiff, mechanical | Offset keys 1 to 2 f (overlap) |
| No follow-through or recoil | Move stops dead; no weight | Overshoot 10 to 30 degrees, recoil, settle |
| Symmetrical poses | Stiff, puppet-like | Asymmetry in arms, legs and weight |
| Side-view-only posing | Unreadable from the player camera | Pose and review from behind |
| Every move huge | Nothing feels big | Contrast: small normals, big finishers |
| No reference | Poses look wrong for the martial art or weapon | Film yourself or use breakdown videos |
| Mirrored links left as-is | The combo looks copy-pasted; weapon hand swaps | Re-pose mirrored links |

## Roblox and R6 pipeline mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Priority left at Core or Movement | Walk or idle overrides the attack; the torso moves oddly in-game | Set `track.Priority` in code (see [[Animation Priorities Blending and Layering in Roblox]]) |
| `Play()` with the default 0.1 s fade | Wind-up invisible; attacks look late | `Play(0.03 to 0.05)` for attacks |
| Weapon not rigged with a Motor6D | Sword doesn't move in-game even though it did in the editor | Animate the weapon via its own Motor6D; make sure the in-game rig matches the animation rig |
| RootJoint used for travel | The body snaps back; hitboxes and camera wrong | Move the HRP with velocity (see [[Root Motion vs Velocity in Roblox]]) |
| Clip ends far from the stance | 0.3 s slide back to idle after every move | End on the stance pose |
| Hit-stop baked in | Whiffs look like hits | Runtime hit-stop on confirmed hits (see [[Hit-Stop and Impact Frames]]) |
| Damage on `task.wait()` timings | Hits drift from visuals after a retime | Marker-driven times exported to data (see [[Markers for Hitboxes and VFX]]) |
| Tracks not preloaded | First use plays late | Load and cache tracks on spawn or equip |
| Editor at 30 fps grid, numbers quoted as 60 | Timing specs off by 2x | Agree on 60 fps frames and convert |
| Animation owned by the wrong account or group | Plays in Studio, not in game | Publish under the experience owner (group or user) |
| Playing the attacker's M1 from the server | Feels delayed | Play on the owning client (it replicates); the server validates damage |

## R6-specific posing traps

- Trying to fake elbows by bending the arm part. You can't; translate the shoulder and use arcs and smears instead.
- Leaving detached limbs visible in long holds.
- Forgetting the Neck: the face drifts off target during twists.
- Treating hips as only "legs". On R6 they are your knees too (rotate plus torso drop).

## Common mistakes

(This whole note is the list. The meta-mistake is fixing these by eye in the editor without testing in-game at real speed.)

## Checklist

- [ ] Ran the craft table against every core move
- [ ] Ran the pipeline table against the project setup
- [ ] Verified in-game, not only in the editor

## Related
[[Combat Animation MOC]] · [[Refinement Pass Checklist]] · [[Combat Animation Principles for R6]] · [[Styl Animator MOC]]

## Sources
- DevForum, "How could I improve on the impact of these anims?" (easing, follow-through, torso lag, recoil): https://devforum.roblox.com/t/how-could-i-improve-on-the-impact-of-these-anims/1741255
- DevForum, "Why is my animation playing incorrectly" (torso moving oddly, sword not moving in game): https://devforum.roblox.com/t/why-is-my-animation-playing-incorrectly/3173475
- DevForum, "How to animate a basic fight scene" (step in, bring the arm back, more acceleration): https://devforum.roblox.com/t/how-to-animate-a-basic-fight-scene/524070
- DevForum, "Need help with combat system animations": https://devforum.roblox.com/t/need-help-with-combat-system-animations/3545392
- DevForum, "How to animate Tool Parts": https://devforum.roblox.com/t/how-to-animate-tool-parts-guns-knifes-etc/359484/1
- "How to Animate Combos in Roblox Studio in 3 minutes" (curve editor on the torso): https://www.youtube.com/watch?v=7cMjUAtkB8k
- LihFolk Vault V2: "Combat Animation Craft" (common mistakes table)
