---
tags: [combat-animation, roblox, animator, priorities, blending, layering, r6]
source_confidence: high (engine rules from Roblox docs); medium (layout recommendations are community rule of thumb)
updated: 2026-11-04
---
# Animation Priorities Blending and Layering in Roblox

> [!tldr]
> - Roblox resolves animation **per joint**: the highest-priority track that keys a joint wins it; tracks on the same priority blend by weight (Roblox docs).
> - A combat game needs a fixed **priority ladder** agreed by the whole team: Idle stance < Movement (run, walk) < Action (M1s, carry) < Action2 (hit reactions) < Action3 (stuns, grabs) < Action4 (cutscene-style criticals, ultimates).
> - Partial-body clips are the main layering tool: a joint that is not keyed in a clip is left to lower tracks. Upper-body M1s over a running lower body come from leaving the hips unkeyed.
> - Combat fades are short: 0.03 to 0.08 s into attacks, 0.1 to 0.2 s out of recoveries (rule of thumb). The default 0.1 s fade on `Play()` swallows the first 6 frames of a 60 fps attack.

R6 has only six Motor6D joints (RootJoint, Neck, Left/Right Shoulder, Left/Right Hip). That makes layering simpler than on R15, and also less forgiving. If one track owns the RootJoint, it owns the whole silhouette. See [[Combat Animation Principles for R6]] for why the RootJoint carries most of the pose.

## How the engine decides (Roblox docs)

| Rule | Meaning for combat |
|---|---|
| Priorities from low to high: Core, Idle, Movement, Action, Action2, Action3, Action4 | Core is reserved for Roblox defaults. Use Idle through Action4 for your own clips |
| Evaluated per joint from high to low until the summed weight reaches 1 | A full-weight Action2 flinch on the torso hides the Action M1 underneath. The M1 keeps playing and keeps firing markers |
| Same priority: blended in proportion to weight, normalised if over 1 | Two M1s on Action crossfade cleanly. Use this for chain links |
| Unkeyed joints are not claimed | Upper-body variants leave the legs to locomotion |

Engine API used here (all real members): `Animator:LoadAnimation`, `AnimationTrack:Play(fadeTime, weight, speed)`, `:Stop(fadeTime)`, `:AdjustWeight(weight, fadeTime)`, `:AdjustSpeed(speed)`, `.Priority`, `.TimePosition`, `.Looped`, `:GetMarkerReachedSignal(name)`, and the `Stopped` and `Ended` events.

## A priority ladder for an R6 PvP game (rule of thumb)

| Priority | Clips | Why here |
|---|---|---|
| Idle | Combat stance loop, weapon idle | Anything should be able to override it |
| Movement | Combat run, sprint, strafe, air loop | Must lose to attacks on the upper body |
| Action | M1 chain, heavies, block hold, carry pose, dash | Normal combat verbs. Same-priority crossfade between links |
| Action2 | Hit flinches, block-hit recoil, parry success | Must show over an attack the victim is still in |
| Action3 | Stun loops, guard break, grabbed, knockback air | Helpless states must beat flinches (skip-rule ladder, see [[Hit Reactions and Stun]]) |
| Action4 | Criticals or ultimates with cinematic posing, executions | Nothing may interrupt them visually |

Keep the ladder in one shared module, never typed by hand per clip. A clip that is published with the wrong priority set inside the asset and then overridden in code is a classic source of "works on my machine" bugs. Set `track.Priority` explicitly in code after loading.

## Layering patterns

1. **Upper-body attack copies.** Publish `M1_1` (full body) and `M1_1_Upper` (hips and legs unkeyed). Use the upper copy while the player is moving so the legs keep running. Root motion, lunges and heavies stay full body. Pitfall: if both copies play, every marker fires twice. Listen to one.
2. **Carry layer.** A one-arm clip at Action holds the weapon between swings. Fade it out during swings and fade it back in over the swing's last ~0.2 s. The carry pose must equal the swing's end pose. See [[Combat Idle and Stances]].
3. **Flinch overlay.** A 0.2 to 0.4 s flinch at Action2 with a 0.05 s fade sits over whatever the victim is doing (rule of thumb). For PvP M1 stun you usually **stop** the victim's attack instead, so the hit interrupts it (see [[Hit Reactions and Stun]]).
4. **Weight-based aim or lean.** `AdjustWeight` on a lean clip (0 to 1) driven by turn speed or by the camera gives a cheap procedural lean on top of locomotion.

## Fade-time guide (rule of thumb, 60 fps)

| Transition | Fade in | Fade out of previous |
|---|---|---|
| Idle or run into M1 | 0.03 to 0.05 s (2 to 3 f) | same |
| M1 link to next M1 | 0.03 to 0.05 s | 0.05 s |
| Into heavy or critical | 0.05 to 0.08 s | 0.05 to 0.08 s |
| Any action into hit reaction | 0 to 0.05 s (snap reads as impact) | 0 to 0.05 s |
| Recovery back to stance | n/a | 0.15 to 0.25 s |
| Stun or ragdoll get-up to stance | n/a | 0.2 to 0.3 s |

A one-shot that ends holds its last pose and fades out over about 0.3 s (measured in the LihFolk reference project). End clips on the stance pose so this fade is invisible.

## Common mistakes

- Leaving `Play()` at the default 0.1 s fade on attacks. The wind-up is half gone before it is visible.
- Hit reactions on the same priority as attacks. The victim's swing and the flinch average out into mush.
- Upper-body attack clips that still key the RootJoint. The torso is attached to the RootJoint, so keying it moves the whole body and fights locomotion. Decide per move whether RootJoint twist belongs in the upper copy. Usually it does, but at reduced amplitude.
- Stopping tracks without a fade (`Stop(0)`) on recoveries. Snapping back to idle reads as a glitch. Snapping **into** a hit reaction reads as impact.
- Creating a new track with `LoadAnimation` on every swing without caching. This costs memory and delays the first play. Preload and cache per clip.

## Checklist

- [ ] Priority ladder written in one module and applied in code
- [ ] Attack fade-in 0.05 s or less
- [ ] Upper-body copies for moves usable while running, listening to markers on one copy only
- [ ] Reactions above attacks; helpless states above reactions
- [ ] Clips end on (or very near) the stance pose
- [ ] Tracks cached and preloaded when the character spawns or equips

## Related
[[Combat Animation MOC]] · [[Root Motion vs Velocity in Roblox]] · [[Markers for Hitboxes and VFX]] · [[M1 Combo Chains]] · [[Styl Animator MOC]]

## Sources
- Roblox Creator Docs, AnimationPriority enum: https://create.roblox.com/docs/reference/engine/enums/AnimationPriority
- Roblox Creator Docs, Animation events: https://create.roblox.com/docs/animation/events
- DevForum, "How to make a smooth combat system" (AdjustWeight blending tip): https://devforum.roblox.com/t/how-to-make-a-smooth-combat-system/1640766
- LihFolk Vault V2: "Combat Animation Craft" (upper-body copies, carry layer, 0.3 s end fade)
