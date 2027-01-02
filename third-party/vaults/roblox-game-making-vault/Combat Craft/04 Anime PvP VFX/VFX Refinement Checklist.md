---
tags: [vfx, checklist, polish, review, qa, roblox, anime]
source_confidence: medium (synthesis of this folder plus vault blind-review lessons; a process, not measurements)
updated: 2026-11-04
---
# VFX Refinement Checklist

> [!tldr]
> - Refine in passes, in this order: **shape → timing → value → colour → secondary detail → performance → integration**. Fix a failing earlier pass before polishing a later one.
> - Review at **gameplay camera distance, on a phone-size window, in greyscale, inside a combo, with 4+ players fighting**. An effect that only looks good in isolation isn't finished.
> - Step through frame by frame (VFX Forge retime ×0.5, or record and scrub). Most problems are phases that run too long.
> - When it feels weak, **cut and sharpen** before adding layers. When it feels busy, remove the layer with the least job.
> - Sign-off needs the budget numbers, the frame-by-frame review and a phone test.

## Pass 1: Shape and read

- [ ] It reads as a silhouette in a 1-second glance, with a clear direction (arcs frontal, sparks along the swing).
- [ ] Hit, block, parry and whiff are distinguishable by shape and value, not only colour.
- [ ] It does not cover the opponent's body for more than 1-3 frames.
- [ ] Its tier matches the move's importance ([[VFX Principles for Combat]]).

## Pass 2: Timing

- [ ] Fires from animation markers, and the contact frame matches damage ([[Combat Animation Timing]]).
- [ ] Flash 1-3 frames; body pops in and eases out; peak in the first ~25% of the life.
- [ ] Transparency curves hold, then fade (no immediate linear fade).
- [ ] The tail clears before the next hit of the combo.
- [ ] Hit-stop behaviour decided: VFX frozen via `TimeScale`, or not ([[Hit-Stop and Impact Frames]]).

## Pass 3: Value and colour

- [ ] White core, element body and **saturated** dark layer in every frame ([[Color and Value for Readable VFX]]).
- [ ] Brightness inversely proportional to sprite size; no white-out on snow or sand maps.
- [ ] One dominant hue plus at most one accent; it fits the element language ([[Element Themes]]).
- [ ] `LightInfluence` explicitly 0 on VFX; looks right at graphics quality 1 and 10.

## Pass 4: Secondary detail

- [ ] Sparks, debris and dust support the direction and weight and do not compete with the body.
- [ ] Repeats are varied (random rotation, size range, 2-3 texture variants).
- [ ] Ground anchoring present on heavies (ring, crater, dust) ([[Ground Debris and Craters]]).
- [ ] At most one growing environmental element per move.

## Pass 5: Performance

- [ ] Cost audit within the tier budget: particles, pieces, large pieces, lights, life ([[VFX Performance Budgets]]).
- [ ] Streams ≤ 100/s; bursts via `Emit`; no per-frame property writes.
- [ ] Pooled; meshes non-collidable, non-queryable, no shadows.
- [ ] `MinDetail` set on decor layers; reads at detail 0.35.
- [ ] Phone test in an 8-player brawl.

## Pass 6: Integration

- [ ] Client-only rendering; the server sends a registry id; the caster is not doubled ([[Client-side VFX Replication Pattern]]).
- [ ] Sound, camera shake ([[Camera Shake]]) and hit-stop land on the same frame.
- [ ] Screen effects local only, with the reduce-flashing option respected ([[Impact Frames and Screen Effects]]).
- [ ] Textures preloaded with the move set ([[Textures and Flipbooks]]).
- [ ] Logged in the effect library with tier, cost and owner ([[Building an Effect Library]]).

## Diagnosis table

| Symptom | Likely cause | Fix |
|---|---|---|
| White blob | all additive, big bright sprites | add a dark non-additive layer; lower brightness on large pieces |
| Floaty or slow | linear growth, long holds | ease-out, cut every phase by 30-50% |
| Muddy | grey dark layers | saturate the dark |
| Flat | no white core or no dark | add a thin hot edge and a dark smear |
| Busy | identical repeats, too many layers | vary repeats; remove the weakest layer |
| Weak hit | no anticipation, no hit-stop, no sound sync | add a telegraph and a 1-frame flash; sync hit-stop and shake |
| Lags only up close | overdraw | shrink and fade large pieces; fewer stacked layers |
| Hitches in long fights | Clone/Destroy churn | pools |
| Effect missing for others | built on the server or a client-only remote passthrough | registry broadcast pattern |

## Common mistakes

- Polishing secondary detail while the timing is still wrong.
- Reviewing only in an empty baseplate at high graphics.
- Adding layers to fix "weak" when the real problem is long phases or missing hit-stop and sound.
- Signing off without a cost audit or a phone test.
- Judging impact frames and flashes out of combo context.

## Checklist

- [ ] All six passes done in order.
- [ ] Frame-by-frame review recorded (notes per beat).
- [ ] Budget numbers logged in the library.
- [ ] Phone test in a crowded fight passed.
- [ ] A second person (or a blind review) confirmed the read: what hit, where, how hard.

## Sources

- LihFolk Vault V2: VFX Design Playbook, VFX Readability and Value - Lessons from Blind Reviews, Escalation and Grandeur Without Clutter, VFX Performance Budgets and Culling
- VFX Apprentice, What is timing in VFX: https://www.vfxapprentice.com/blog/the-soul-of-effects-what-is-timing-in-vfx
- League of Legends VFX style guide: https://nexus.leagueoflegends.com/wp-content/uploads/2017/10/VFX_Styleguide_final_public_hidpjqwx7lqyx0pjj3ss.pdf
- Twist VFX, How to Make Slash VFX (frame-by-frame retime review): https://www.youtube.com/watch?v=zlKdwujvP2A

Related: [[Anime PvP VFX MOC]] · [[VFX Forge MOC]] · [[Anime Impact VFX Anatomy]]
