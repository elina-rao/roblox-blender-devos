---
tags: [combat-animation, anticipation, contact, follow-through, recovery, principles]
source_confidence: high (structure documented by Sakurai, New Frame Plus, gameanim); medium for exact frame counts
updated: 2026-11-04
---
# Anticipation Contact Follow-through

> [!tldr]
> - Every attack has four phases: **stance (standby) → wind-up → strike → follow-through** (Sakurai's framework, used across the industry under different names).
> - Player wind-ups are short (2 to 10 f for M1s), so **pop to the wind-up pose on frame 1** and favour it for the first few frames. Sakurai does this on purpose: it shows the input was accepted and warns the opponent at once.
> - The **contact pose must be crisp**. Hit-stop freezes the game on it, so whatever is on screen at contact is what everyone sees for 3 to 10 frames.
> - Put weight into **follow-through, not wind-up**. Smash's Link spends more than half his jab in follow-through. Recovery sells power, gives the defender a punish window, and lets the brain back-fill a strike it barely saw.
> - Follow-through is also where the **cancel window** lives. Let the player act before the clip finishes.

## Phase by phase

### 1. Stance (standby)
The pose the move starts from: combat idle, run, or air. Attacks must start cleanly from all of them, so keep the stance consistent (see [[Combat Idle and Stances]]).

### 2. Wind-up (anticipation)
- **Jobs:** sell power, show direction, confirm input to the attacker, give the defender a tell.
- **Player moves:** short. A New Frame Plus analysis notes Smash attacks often land about a tenth of a second after input. One frame of anticipation still helps (Skullgirls animator Mariel Cartwright: players don't see it, but they feel it).
- **The pose pop:** instead of easing out of stance, jump most of the way to the wind-up on f1, then refine over f2 to f3 (Smash Link: big change on f1, key wind-up on f2, frames 1 to 3 all favour it).
- **Hide it in the chain:** in combos the previous link's follow-through *is* the next wind-up (see [[M1 Combo Chains]]).
- **Enemy and heavy moves:** long and clear, because the opponent must react (see [[Heavy and Critical Attacks]]).
- **Zero-time anticipation:** when there is no time at all, imply it. Celeste stretches Madeline on take-off so the eye infers a crouch that never happened (New Frame Plus). On R6: the first strike frame can over-extend (detached shoulder, extra torso pitch) to imply the coil.

### 3. Strike (contact)
- **Accelerate into contact.** Use ease In or linear on the segment before contact. Ease Out into contact is the number one cause of "soft" punches (DevForum critique: the punch "needs more acceleration coming in").
- **1 to 3 frames** from coil to extension on light moves. Add smears or trails for the gap.
- **Key contact pose rules:** body fully committed (torso past square, weight on the front side), weapon or fist at the target, clear silhouette, eye line on target.
- **Moving hold:** 2 to 4 f of near-zero but non-zero motion at contact. Hit-stop is added at runtime on top, never baked (see [[Hit-Stop and Impact Frames]]).
- **Energy transfer:** in the 3rd Strike Ryu analysis, the hips lead, the torso drops as the leg rises (counter-motion), and the off-arm thrusts. Weight added to the strike reads as power.

### 4. Follow-through (recovery)
- **Overshoot:** the limb continues past the target 10 to 30 degrees, then the body catches it.
- **Overlap:** the torso settles after the arm; the head settles last.
- **Recoil:** a small bounce back opposite to the strike direction (the "recoil" pose in Roblox M1 tutorials).
- **Use the whole duration:** Sakurai warns against drifting near the idle pose during locked recovery. Act out the exertion so the time feels earned.
- **Cancel window:** mark it (see [[Markers for Hitboxes and VFX]]). Sakurai notes that early Smash had no cancel frames and felt heavy and cramped as a result.
- **Clarity:** the follow-through pose is often the most readable frame of the move. It lasts long enough for the brain to process, so it explains the strike after the fact.

## Typical proportions (rule of thumb)

| Move | Wind-up | Strike | Follow-through |
|---|---|---|---|
| Light M1 | 20 to 30 % | 5 to 10 % | 60 to 75 % |
| Heavy | 35 to 50 % | 5 to 10 % | 40 to 55 % |
| Enemy or boss telegraph | 50 to 60 % | 5 % | 35 to 45 % |

Smash Link jab (measured): strike around f6 to f8, follow-through from about f9 to f28. That is about 70 % follow-through.

## Common mistakes

- A long, smooth ease out of the idle into the wind-up. The input feels laggy.
- Ease Out into contact, so the hit is soft.
- Baking a freeze at contact. Whiffs then look like hits.
- Drifting back to idle during locked recovery. The player feels robbed of control without seeing why.
- Making recovery long **and** uncancellable on M1s.
- Wind-up on only the arm. The torso must coil too.

## Checklist

- [ ] f1 shows a clear pose change toward the wind-up
- [ ] Wind-up direction tells where the strike comes from
- [ ] Contact segment accelerates (In or linear), decelerates after
- [ ] Contact pose is crisp, committed and readable frozen
- [ ] Overshoot, overlap and recoil in follow-through
- [ ] Cancel window marked; locked recovery acted, not idle

## Related
[[Combat Animation MOC]] · [[Combat Animation Timing]] · [[Combat Animation Principles for R6]] · [[Posing and Silhouette on R6]] · [[Hit-Stop and Impact Frames]]

## Sources
- Masahiro Sakurai, attack-motion breakdown (Japanese; pose skip on f1, crisp hit pose for hit-stop, use follow-through time, cancel frames): https://www.youtube.com/watch?v=LewXWM7HDd8
- New Frame Plus, Smash Bros Link breakdown (frame-by-frame): https://www.youtube.com/watch?v=3kTYazhO3fs
- New Frame Plus, Anticipation (extend recovery instead of wind-up; Celeste stretch): https://www.youtube.com/watch?v=28s1Hv3Zqlo
- Siliconera, coverage of Mariel Cartwright's Skullgirls GDC talk: https://www.siliconera.com/fluid-powerful-animations-skullgirls-achieved/
- GDC Vault, "Animation Bootcamp: Fluid and Powerful Animation within Frame Restrictions": https://gdcvault.com/play/1020575/Animation-Bootcamp-Fluid-and-Powerful
- gameanim.com (anticipation, apex, recoil): https://www.gameanim.com/?p=115
- "Analysis: Street Fighter 3rd Strike's Amazing Animation": https://www.youtube.com/watch?v=jm_amA_-Ad4
- DevForum, "How to animate a basic fight scene": https://devforum.roblox.com/t/how-to-animate-a-basic-fight-scene/524070
