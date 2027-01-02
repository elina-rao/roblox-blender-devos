---
tags: [combat-animation, roblox, root-motion, velocity, dash, lunge, r6]
source_confidence: medium-high (engine behaviour from docs and common DevForum findings; recommended values rule of thumb)
updated: 2026-11-04
---
# Root Motion vs Velocity in Roblox

> [!tldr]
> - Roblox's Animator does **not** extract root motion for Humanoid characters. Animating an R6 **RootJoint** offset moves the Torso (the visible body) **away from the HumanoidRootPart**. The HRP, which carries collisions, hitboxes, camera and network position, stays put.
> - Rule: **animate the pose, move the root in code.** Lunges, dashes, step-ins and knockbacks use a `LinearVelocity` (or an `AlignPosition`, or a CFrame set on the HRP) for the move's duration.
> - Small RootJoint offsets are fine: torso drop, lean, sidestep of 0.1 to 1 stud, which reads as weight. Anything larger (over about 1 to 2 studs) or anything that must end displaced belongs on the HRP.
> - Match the code travel to the animation's foot plant. Tune the velocity curve so the feet don't skate: fast start, ease out.
> - Run root travel where the character is **network-owned** (the player's own client for their character), and have the server validate distance.

## Why RootJoint travel breaks things

| What you animate | What happens |
|---|---|
| RootJoint forward 10 studs in a dash punch | The body appears 10 studs ahead, but the HRP (camera focus, hitbox origin, collision) stays. At the clip's end the body snaps back |
| RootJoint drop 0.4 studs | Fine: looks like bent knees. The HRP doesn't need to move |
| RootJoint yaw 40 degrees | Fine: torso twist. Hitboxes that use the HRP's LookVector won't follow it, which is usually desired |

## Moving the root properly

- **`LinearVelocity`** on an attachment in the HRP. DevForum threads converge on `RelativeTo = World`, a large `MaxForce`, and plane mode (`VelocityConstraintMode.Plane`) for ground dashes so jumps and gravity are not fought. A cached world direction avoids drift when the character turns mid-dash.
- **Direction:** `Humanoid.MoveDirection` when moving, else the HRP's LookVector. Cache it at dash start; consider `AutoRotate = false` during the dash.
- **Duration and curve:** set the velocity each frame from a curve (for example full speed for the first 40 to 60 %, then ease out) rather than a constant, so the body settles into the end pose.
- **Remove the mover on time:** destroy or disable it at the end (and on stun, death and ragdoll), or characters slide forever.
- **Deprecated movers:** `BodyVelocity` and `BodyPosition` still appear in old tutorials. Use the constraint movers (`LinearVelocity`, `AlignPosition`) in new work.

## Matching animation to travel

1. Author the clip **in place**, with a reference marker in Moon Animator or the editor showing where the root should travel (some animators animate a separate cube or root part to plan travel, as in the AAA cube workflow from Class Creatives).
2. Record the travel distance and timing from that plan (for example 12 studs over frames 4 to 14).
3. In code, drive the HRP to cover the same distance over the same frames.
4. Iterate until foot slide disappears. On R6 there are no foot contacts to IK, so match the timing of the leg swing.

## Typical travel values (rule of thumb)

| Move | Distance | Frames (60 fps) |
|---|---|---|
| M1 step-in | 0.5 to 1.5 studs | During startup to active |
| M1 finisher lunge | 2 to 5 studs | 6 to 12 |
| Side dash | 8 to 15 studs | 12 to 20 |
| Forward dash | 12 to 25 studs | 15 to 25 |
| Dash punch ability | 15 to 40 studs | 8 to 20 |
| Victim M1 slide | 0.5 to 2 studs | 6 to 12 |
| Finisher knockback | 15 to 60 studs | Physics |

## Common mistakes

- Animating long travel on the RootJoint, then wondering why hitboxes, the camera and other players see the character in the wrong place.
- Constant velocity for the full move, so the feet skate at the end.
- Movers that persist after a stun or death.
- Running the mover on the server for the player's own character, which creates a delay and rubber-banding versus client ownership.
- Not validating dash distance on the server (exploiters teleport).

## Checklist

- [ ] RootJoint offsets kept small (drop, lean, small shift)
- [ ] All real travel on the HRP via LinearVelocity, AlignPosition or CFrame
- [ ] Travel plan (distance and frames) recorded next to the clip
- [ ] Velocity curve matches the animation; no foot slide
- [ ] Mover removed on end, stun, death and ragdoll
- [ ] Server sanity-checks distance and cooldown

## Related
[[Combat Animation MOC]] · [[Block Parry and Dodge Animations]] · [[Heavy and Critical Attacks]] · [[Hitbox Design]] · [[Animation Priorities Blending and Layering in Roblox]]

## Sources
- DevForum, "Dashing through LinearVelocity makes the character go into wrong position" (RelativeTo World, LookVector drift): https://devforum.roblox.com/t/dashing-through-linearvelocity-makes-the-character-go-into-wrong-position/3934830
- DevForum, "How to make LinearVelocity not freeze the character" (plane velocity): https://devforum.roblox.com/t/how-to-make-linearvelocity-not-freeze-the-character/3118785
- DevForum, "LinearVelocity causing a flick effect" (MaxForce, plane mode): https://devforum.roblox.com/t/linearvelocity-causing-a-flick-effect-with-my-character-unsure-why/2028969/6
- DevForum, "Inaccurate Dash Angles" (AutoRotate, cached direction): https://devforum.roblox.com/t/inaccurate-dash-angles/3869031
- DevForum, "Can you use CFrame from Moon Animator on rigs or tween the movement in the script…": https://devforum.roblox.com/t/can-you-use-cframe-from-moon-animator-on-rigs-or-tween-the-movement-in-the-script-when-trying-to-do-skills-similar-to-most-battlegrounds-games/3310698
- Roblox Creator Docs, LinearVelocity: https://create.roblox.com/docs/reference/engine/classes/LinearVelocity
- Class Creatives (cube root-motion blocking): https://www.youtube.com/watch?v=82Jt_lSp7Bc
