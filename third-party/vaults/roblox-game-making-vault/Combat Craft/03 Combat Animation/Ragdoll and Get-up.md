---
tags: [combat-animation, ragdoll, get-up, knockdown, physics, r6]
source_confidence: medium (Roblox mechanics from docs and the LihFolk vault; timings rule of thumb or community)
updated: 2026-11-05
---
# Ragdoll and Get-up

> [!tldr]
> - Ragdoll is the **punctuation** at the end of a battlegrounds combo: it ends the combo, reads from across the map, and makes clips. TSB and JJS both use it heavily.
> - Typical flow: **launch pose (keyed) → ragdoll (physics, 1 to 2 s) → get-up clip (18 to 30 f) → short protection (about 0.5 to 1 s)**. TSB players describe a roughly 0.5 s no-stun window after rising (community, unverified).
> - On R6, ragdoll means swapping the six Motor6Ds for `BallSocketConstraint`s (with dedicated attachments, not copied `C0`/`C1`) and putting the Humanoid in a physics state. Restore the Motor6Ds before the get-up clip.
> - The **get-up needs two variants** (face-up and face-down), chosen by the torso's orientation when the ragdoll ends. One clip from the wrong side pops visibly.
> - Blend the get-up's first frame to match the ragdoll's final pose as closely as you can: a lying pose on the correct side, plus a short fade (0.1 to 0.15 s).

Revised 2026-11-05: the R6 swap now says to use dedicated socket attachments with per-joint limits instead of matching attachments (copied Motor6D `C0`/`C1` misaim the cones), found by [[R6 Ragdoll Joint Limits and Setup]].

## Phases

| Phase | Driven by | Length (rule of thumb) | Animation work |
|---|---|---|---|
| Launch | Keyed clip + velocity | 6 to 15 f | Snap pose: arched back, limbs flung, head back |
| Flight / tumble | Physics (ragdoll) or keyed air loop | Until ground | Optional keyed tumble before ragdoll for control |
| Ground impact | Physics + VFX | 1 frame plus hit-stop | Dust, crater decal, camera shake on the attacker |
| Lying | Physics settling | 0.5 to 1.5 s | Nothing; let it settle |
| Get-up | Keyed clip | 18 to 30 f (0.3 to 0.5 s) | Face-up and face-down variants |
| Protection | Gameplay | 0.5 to 1 s | Optional flicker, or a stance pose with a guard |

## Roblox mechanics (keep the API real)

- R6 joints to swap: RootJoint (often kept, or the HRP is welded), Neck, Left/Right Shoulder, Left/Right Hip. Each Motor6D is disabled (`Enabled = false`) or removed, and a `BallSocketConstraint` is created between **dedicated** `Attachment`s on both parts. Don't copy the Motor6D `C0`/`C1` into them: R6 motor frames are rotated 90°, so the cones aim forward. Constraint limits (`LimitsEnabled`, `UpperAngle`, `TwistLimitsEnabled`) stop limbs from bending into the torso. Starting values: neck cone 30 / twist ±40, shoulders 110 / ±85 (cone axis out of the torso), hips 40 / −5 to 80 as a hinge. Layout and builder: [[R6 Ragdoll Joint Limits and Setup]].
- Set the Humanoid to the `Physics` state (`Humanoid:ChangeState(Enum.HumanoidStateType.Physics)`) or disable `GettingUp` and `Ragdoll` state transitions as needed so the Humanoid doesn't fight the ragdoll.
- **Network ownership:** a player's character is simulated by their client. Ragdoll physics therefore needs to run where the character is owned, or the server must take ownership temporarily. Mismatches cause rubber-banding and limbs snapping.
- `BreakJointsOnDeath = false` keeps death ragdolls intact.
- See the LihFolk notes "Ragdolls and Physics-Based Animation" and "Snippets - Ragdoll" for tested code, and test it yourself: R6 ragdoll code on the DevForum varies in quality.

## Get-up animation craft

1. **Detect orientation:** if the Torso's LookVector points up, the character is face-up, otherwise face-down. Pick the matching clip.
2. **Re-orient the root:** before playing, align the HumanoidRootPart's yaw to the Torso's facing on the ground so the clip doesn't spin the character.
3. **First frame = lying pose** on that side. Use a 0.1 to 0.15 s fade to hide the difference from the physics pose.
4. **Fast and readable:** push up (arms) → knee-equivalent (hip rotation + torso drop) → stand. 18 to 30 f. Anime style uses a kip-up or flip for flair (on R6: RootJoint spin plus a jump in the HRP).
5. **End on the combat stance**, not the default idle, so the next action is immediate.

## Design notes

- Get-up protection prevents infinite re-ragdolls. The LihFolk battlegrounds playbook suggests 0.5 to 1 s.
- TSB players time forward dashes to the exact rise frame. That only works if rising is consistent. Keep get-up timing deterministic (fixed clip length) even if ragdoll length varies.
- Ragdolls are expensive in 25-player servers. Cap the duration and skip extra physics on distant characters.

## Common mistakes

- One get-up clip for both sides: face-down characters flip through the floor.
- Playing the get-up before Motor6Ds are restored, so the clip does nothing or limbs fly.
- The Humanoid auto-recovering (GettingUp) mid-ragdoll, fighting the physics.
- A long lying time with no counterplay. It feels bad for the victim; keep it to about 1 to 2 s.
- No protection after rising, so the victim is immediately re-ragdolled.

## Checklist

- [ ] Launch pose keyed and snapped
- [ ] Motor6D ↔ BallSocketConstraint swap with dedicated attachments and per-joint limits (not copied `C0`/`C1`)
- [ ] Ownership handled; tested with two clients and latency
- [ ] Face-up and face-down get-ups; root yaw re-aligned
- [ ] Get-up ends on the combat stance; protection window defined
- [ ] Ragdoll duration capped

## Related
[[Combat Animation MOC]] · [[Hit Reactions and Stun]] · [[Root Motion vs Velocity in Roblox]] · [[Anime Impact VFX Anatomy]]

## Sources
- TSB techniques (0.5 s no-stun after ragdoll get-up; dash on rise): https://rblxguide.com/games/the-strongest-battlegrounds/techs and https://bloxodes.com/wiki/the-strongest-battlegrounds/techniques
- Roblox Creator Docs, BallSocketConstraint: https://create.roblox.com/docs/reference/engine/classes/BallSocketConstraint
- Roblox Creator Docs, HumanoidStateType: https://create.roblox.com/docs/reference/engine/enums/HumanoidStateType
- LihFolk Vault V2: "Ragdolls and Physics-Based Animation", "Snippets - Ragdoll", "Teardown - Jujutsu Shenanigans", "Genre Playbook - Battlegrounds and Arena Fighters"
