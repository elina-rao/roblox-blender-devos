---
tags: [game-feel, checklist, polish, combat, qa]
source_confidence: medium
updated: 2026-11-05
---
# Polish Checklist

> [!tldr]
> - A single pass-or-fail list for combat feel before a playtest or release. Each line links to the note that explains it.
> - Order: responsiveness, contact feedback, consequence, clarity, comfort, performance. Fix in that order; later layers cannot save earlier ones.

Revised 2026-11-05: reduced motion keeps hit-stop instead of shortening it ([[Feel Preset Library]] conflict 8).

## 1. Responsiveness

- [ ] Attacker animation starts on the input frame on the client. [[Combat Animation Timing]]
- [ ] Whoosh plays on input, impact only on confirmed hit. [[Combat Sound Design]]
- [ ] Inputs buffered during recovery and hit-stop come out on time, not late.
- [ ] Measured input-to-contact for every M1 and ability, written down. [[Feel Refinement Process]]

## 2. Contact feedback (per hit tier)

- [ ] Hit-stop on both bodies, length from strength, catch-up keeps sync. [[Hit-Stop and Impact Frames]]
- [ ] Victim visual shake (not hurtbox), horizontal when grounded.
- [ ] Victim flash; parry and perfect variants coloured. [[Screen Effects]]
- [ ] Spark/impact VFX at the contact point, short lifetime. [[Anime Impact VFX Anatomy]]
- [ ] Layered impact sound, peak on contact, variation, voice limits. [[Combat Sound Design]]
- [ ] Trauma shake only from medium tier up; kicks for directional hits. [[Camera Shake]]
- [ ] Rumble on gamepad, victim stronger. [[Haptics and Rumble]]
- [ ] Light M1s clearly smaller than enders, abilities and ultimates. [[Game Feel Principles for Combat]]

## 3. Consequence

- [ ] Knockback starts after hit-stop, eases out, lands with feedback. [[Knockback Feel]]
- [ ] Knockback distances designed against dash range and combo routes.
- [ ] Wall and ground impacts handled.
- [ ] Ragdoll and stun have maximum durations and escape rules.
- [ ] Health/posture bars update on the same frame as the hit feedback.

## 4. Clarity (PvP)

- [ ] Every attack has a readable wind-up; unblockables look different. [[Combat Animation Timing]]
- [ ] Parry, block, guard break, crit and perfect hit look and sound different.
- [ ] VFX clear within a few frames; next attack readable through them. [[VFX Forge MOC]]
- [ ] Camera keeps the opponent framed; lock-on (if any) is optional. [[Combat Camera]]
- [ ] Other players' fights are quieter and less shaky than your own.
- [ ] Hitboxes match what the animation shows. [[Hitbox Design]]

## 5. Comfort and accessibility

- [ ] Shake slider (0 to 100%) applied at the sum point.
- [ ] Flash toggle; no repeated full-screen strobes.
- [ ] Reduced motion keeps hit-stop (timing) and shortens or removes slow-mo and FOV punches.
- [ ] Rumble toggle.
- [ ] Damage numbers toggle (if used).

## 6. Robustness and performance

- [ ] Every effect resets on interruption, death, respawn and leaving.
- [ ] One owner each for `FieldOfView`, post-processing properties and camera offset.
- [ ] Highlights pooled; particles pooled or emitted with `Emit`.
- [ ] Tested at 30 fps on a phone and with 150 ms simulated latency.
- [ ] Feel values in data, debug overlay available.

## Common mistakes

- Running this list once at the end instead of per feature.
- Ticking boxes from memory instead of from recorded footage.
- Skipping section 5 because "players can turn down graphics".

## Related

[[Game Feel MOC]] · [[Feel Refinement Process]] · [[What Top Combat Games Share]] · [[Styl Animator MOC]] · [[VFX Forge MOC]]

## Sources

- Compiled from the notes linked above and their sources.
- LihFolk Vault V2: "Comfort Toggles - Flashes Damage Numbers and Hit-Stop", "Motion Sensitivity and Camera Comfort"
