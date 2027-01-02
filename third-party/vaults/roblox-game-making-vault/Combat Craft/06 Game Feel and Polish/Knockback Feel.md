---
tags: [game-feel, knockback, ragdoll, physics, combat, roblox, network-ownership]
source_confidence: medium
updated: 2026-11-04
---
# Knockback Feel

> [!tldr]
> - Knockback is the **consequence** layer: the hit pauses (hit-stop), then the victim flies. Launch **after** the pause ends, not during it, or the pause is lost.
> - Good knockback has a shape: a fast start that eases out (ease-out curve), a little lift, then a landing with its own small impact (dust, sound, bounce).
> - Distance is a design number, not a feel number: it decides whether a combo can continue. In battlegrounds games the chain ender (4th M1) shoves or launches to end the string (observed in TSB footage and guides).
> - On Roblox the victim's client usually owns their character's physics, so the **victim's client** must simulate the push. Server-created movers replicate and run there; direct velocity writes on the server often do nothing.
> - Ragdoll is spectacle plus a state; give the victim a readable way out (TSB and JJS both have a ragdoll escape / evasive).

## Shape of a good knockback

| Phase | What happens | Rule-of-thumb timing |
|---|---|---|
| Hit-stop | Both bodies pause; flash, transient sound | 0 to 150 ms by tier |
| Launch | Velocity applied along the hit direction, plus a small upward component | Peak speed on the first frame |
| Travel | Ease-out: speed falls over 0.15 to 0.4 s; a trail or dust streak shows path | Light shove 0.15 s, heavy launch 0.4 s+ |
| Contact | Wall or ground impact: extra small hit-stop, debris, thud, small shake if heavy | 30 to 60 ms stop |
| Recovery | Get-up animation or ragdoll; invulnerability or escape window if your design needs it | Design-dependent |

A constant-velocity slide reads like ice. A purely physics-driven launch can be inconsistent across devices and ping. Many games script the travel (tweened or constraint-driven with decaying target velocity) and use physics only for ragdoll flourishes.

## Direction and consistency

- Use the **attacker's facing** (or the hitbox's forward) for direction, not `victim.Position - attacker.Position`. Position difference flips when characters overlap and makes combos inconsistent.
- Keep knockback **predictable** for combo moves. Players learn "after the uppercut, dash then M1"; random distance kills that.
- Wall splat or ground slam: detect the collision (raycast ahead along the travel direction each step) and convert remaining travel into an impact with its own feedback. Wall bounces are a cheap way to make positioning matter.
- Vertical launches (uppercuts) need the camera to follow upward or the victim leaves the frame; pull back or tilt.

## Roblox implementation notes

**Network ownership.** By default each player's client owns the physics of their own character. Consequences:
- Setting `AssemblyLinearVelocity` or calling `BasePart:ApplyImpulse` on another player's root part from the server is unreliable, because the owning client keeps simulating its own state. (`ApplyImpulse` docs: the impulse should be applied by whoever owns the assembly.)
- Two common working patterns:
  1. **Server creates a mover** (`LinearVelocity` with an `Attachment` in the victim's `HumanoidRootPart`, `MaxForce` high, `VectorVelocity` set, removed after the duration). The constraint replicates and the owning client simulates it. Simple; the push starts one replication delay late on the victim's screen.
  2. **Server tells the victim's client** (a RemoteEvent with direction, speed and duration) and that client applies the mover locally. Same delay, but you control the curve on the client; the server still validates where the victim ends up.
- Taking ownership away (`SetNetworkOwner(nil)` on the victim) makes knockback server-authoritative but makes that player's own movement laggy. Avoid for player characters except during long grabs or cutscenes.
- During knockback, disable the victim's movement input influence (for example set `Humanoid.WalkSpeed` to 0 or use a stun state your controller respects) so their stick does not fight the push.

**Ease-out with `LinearVelocity`.** Update `VectorVelocity` each physics step from a curve (for example `v = v0 * (1 - t/d)^2`), then remove the constraint. Keep `RelativeTo` world, and include a small Y so the character does not drag on the floor (rule of thumb: 10 to 25% of horizontal speed).

**Ragdoll.** For R6, ragdoll usually means disabling `Motor6D`s and enabling `BallSocketConstraint`s, plus `Humanoid:ChangeState(Enum.HumanoidStateType.Physics)` on the owning client. Restore joints on get-up. Ragdoll on the owning client to avoid jitter.

## Feel tuning (rule of thumb)

| Hit | Distance | Lift | Duration |
|---|---|---|---|
| M1 1 to 3 | 0 to 1 stud (keeps victim in range) | none | — |
| M1 ender shove | 6 to 12 studs | slight | 0.2 to 0.3 s |
| Heavy / launcher | 15 to 30 studs | moderate | 0.3 to 0.5 s |
| Ultimate finisher | 40+ studs, wall splat | high | 0.5 s+ with slow-mo |

Tie distances to your dash range: if a dash covers 15 studs, an ender that sends 12 studs allows a dash follow-up; one that sends 30 does not.

## Common mistakes

- Launching during hit-stop, so the pause is invisible.
- Server writes velocity to a player-owned root part and the push never happens on the victim's screen.
- Constant-speed slides with no ease-out and no landing.
- Direction from position difference, flipping when characters overlap.
- Ragdolls with no escape and no maximum duration (infinite combos).
- No wall or ground contact feedback: victims stop dead against walls.
- Knockback that varies with frame rate because velocity is integrated by hand without `dt`.

## Checklist

- [ ] Launch starts when hit-stop ends.
- [ ] Ease-out travel, small lift, landing feedback.
- [ ] Direction from attacker facing; distances designed against dash range.
- [ ] Mover runs where the victim's physics is owned.
- [ ] Victim input suppressed during knockback; restored on every exit path.
- [ ] Wall and ground impacts handled.
- [ ] Ragdoll has a maximum duration and an escape rule.

## Related

[[Hit-Stop and Impact Frames]] · [[Camera Shake]] · [[Combat Camera]] · [[Hitbox Design]] · [[Combat Animation Timing]] · [[The Strongest Battlegrounds Combat Breakdown]] · [[Grand Piece Online Combat Breakdown]] · [[Game Feel MOC]]

## Sources

- Roblox docs, LinearVelocity: https://create.roblox.com/docs/reference/engine/classes/LinearVelocity
- Roblox docs, BasePart ApplyImpulse: https://create.roblox.com/docs/reference/engine/classes/BasePart#ApplyImpulse
- Roblox docs, network ownership: https://create.roblox.com/docs/physics/network-ownership
- Jan Willem Nijman, "The art of screenshake" (enemy and player knockback): https://www.youtube.com/watch?v=AJdEqssNZ-U
- TSB tips video (ragdoll cancel, counter-dash): https://www.youtube.com/watch?v=TWQ124jwLyg
- JJS beginner guide (ragdoll escape), games.gg: https://games.gg/fr/roblox/guides/jujutsu-shenanigans-guide-du-d%C3%A9butant-commandes-combos-et-bases-du-combat/
- LihFolk Vault V2: "Mover Constraints and Physics Controllers", "Hit Reactions Stagger and Hit-Stop"
