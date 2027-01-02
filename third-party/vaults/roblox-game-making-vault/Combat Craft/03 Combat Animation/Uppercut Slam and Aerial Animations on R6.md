---
tags: [combat-animation, r6, uppercut, launcher, downslam, aerial, air-combo, juggle, hit-reaction]
source_confidence: medium-low (craft rules from this vault's animation notes and fighting-game references; frame counts rule of thumb at 60 fps; TSB/Deepwoken specifics observed in footage)
updated: 2026-11-05
---
# Uppercut Slam and Aerial Animations on R6

> [!tldr]
> - An air combo needs **two clip sets**: the attacker's (uppercut, air M1s, air finisher/spike, slam, landing) and the victim's (launch, air hitstun loop, spike/fall, slam impact, bounce, knockdown, get-up). Ground M1 clips **do not** work in the air: the planted legs look wrong.
> - **Uppercut anticipation = crouch:** RootJoint drop 0.5-0.9 studs, torso pitched forward, punching arm low and back, held 3-6 f. Then full upward extension in 2-3 f, ending with the arm at or above the head line. The crouch is the tell; it must differ from M1s in the first 6-8 f.
> - **Airborne poses:** legs bent and trailing (never straight down like standing), torso tilted 10-30 degrees, and a slight lean toward the opponent. The victim's air hitstun is **body tilted back 30-60 degrees, legs trailing, arms flung**, a short loop that re-triggers on every air hit.
> - **Slam:** attacker raises both arms (double axe-handle) or an axe kick, holds 4-8 f, strikes in 2 f. The victim's **slam impact pose** is flat or folded on contact, with 1-2 bounce frames before the knockdown pose. Ground contact sells the weight.
> - Play air clips at `Action` priority (or higher) and **stop or override the default Fall animation**, or the Animate script's freefall pose blends in and flattens every air pose.

Revised 2026-11-05: the uppercut's marker is `Hit` (Value `1`), not `Launch`, matching the move rows' hit names ([[Styl Weapon Recipe Book]], inconsistency 8).
Revised 2026-11-05: air M1, air finisher and air slam startups now start at **11 f** (were 10, 8 and 10 f), the hit-frame floor every attack meets ([[Combat Balancing Numbers]], [[Weapon Classes Overview]]). The weapon aerials in [[Weapon Movesets - Full Data]] hit at 12–18 f (conflict 10).

## Clip list

| Clip | Owner | Length (60 fps) | Notes |
|---|---|---|---|
| Uppercut (ground launcher) | Attacker | Startup 12-20 f, active 3 f, recovery 20-30 f (whiff) | Crouch coil hold, then rising strike. Optional hop: the attacker rises with the victim (a velocity, not RootJoint travel) |
| Uppercut follow (jump-cancel) | Attacker | 8-12 f | A short rise pose that blends into air M1s (for TSB-style "uppercut, dash, air M1s") |
| Air M1 x2-3 | Attacker | Hit on 11-16 f each (never under the 11 f hit-frame floor) | Alternate hands, hips swing, legs stay tucked. Separate from ground M1s |
| Air finisher / spike | Attacker | Startup 11-14 f (11 f floor) | Overhead hammer or downward kick, big contact hold 4-6 f |
| Ground slam (from air) | Attacker | 11-18 f startup | Body inverts or both arms high; ends in a crouched landing |
| Air landing | Attacker | 8-14 f | Absorb: RootJoint drops 0.4-0.7 studs, then settle into stance |
| Launch reaction | Victim | 6-10 f, then loop | Head snaps back first, chest leads, legs follow (overlap) |
| Air hitstun loop | Victim | 12-20 f loop | Body tilted back, limbs drifting; restart on each air hit with a 2-3 f "pop" |
| Spiked / falling | Victim | Loop | Head-down or flat, limbs up (drag) |
| Slam impact | Victim | 4-8 f | Flatten on contact; 1-2 f squash pose is fine even on R6 (bend everything) |
| Ground bounce | Victim | 10-16 f | Small upward pose (limbs loose), then fall into knockdown |
| Knockdown / OTG idle | Victim | Loop | Readable "down" pose; hits on it play a small twitch clip |
| Tech / get-up | Victim | 12-24 f | See [[Ragdoll and Get-up]] |

## The uppercut, step by step

1. **Commit pop (f1-3):** torso drops (RootJoint Y -0.5 to -0.9), punching shoulder rotates back. The silhouette goes low and wide, unlike any M1 (which stays upright).
2. **Coil hold (3-6 f, moving hold):** a tiny creep down. Glint or charge VFX here for heavies (Deepwoken criticals that launch).
3. **Rise (2-3 f):** legs extend, torso pitches back 10-20 degrees, arm drives straight up past the face. Smear frames or a trail on the fist.
4. **Contact hold (3-5 f):** the arm at or above the head line, body stretched vertically. This is where hit-stop lands.
5. **Branch:** on hit, cut to the follow clip (the attacker hops after the victim) or end; on whiff, a long recovery with the arm dropping (punishable).

Rule: the uppercut must look **vertical**. If the fist ends at chest height it reads as a punch and players won't expect the victim to rise.

## Airborne posing on R6 (no feet IK, no ground)

- **No planted feet.** R6 legs are single pieces, so bend at the hip only: one leg forward-up, one trailing back. Both legs straight down looks like a standing character pasted in the air.
- **Lean toward the opponent:** the air combo happens on a vertical axis; pitch the torso toward the victim (attacker below: tilt up; attacker above: tilt down).
- **Overlap in the limbs:** air poses need more drag than ground poses (no ground to stop them). Arms and legs lag the torso by 2-4 f.
- **Rotation in the air is cheap and good:** a 360-degree torso spin on a spike or a launch spin (RootJoint rotation) is fine, as rotation does not displace the HumanoidRootPart. Large *translation* belongs on the root ([[Root Motion vs Velocity in Roblox]]).
- **Victim facing:** keep the victim turned toward the attacker during air hitstun (set the root orientation in code, not with the clip) so the attacker's hits always land on the front.

## The slam, both sides

| Beat | Attacker | Victim |
|---|---|---|
| Wind-up | Both arms high or leg raised, torso arched back, hold 4-8 f | Still in air hitstun, drifting up slightly |
| Strike | 2 f, whole body folds forward | Snaps into the "spiked" pose: head toward the ground |
| Travel | Attacker falls slower (or hovers) | Fast fall, 4-10 f depending on height |
| Impact | Optional landing crouch | **Slam impact pose**: flat (face down or back down), limbs splayed. 1-2 f of exaggerated squash |
| Bounce | — | Rises 1-3 studs with loose limbs, 10-16 f |
| Down | Recovery to stance | Knockdown loop until get-up or OTG window ends |

## Roblox plumbing
- **Default Animate script:** while the victim is in `Freefall`, the Animate script plays its fall animation. Play combat air clips at `Action` (or `Action2`-`Action4` for finishers) so they win, and stop the fall track during the juggle if it still bleeds in ([[Animation Priorities Blending and Layering in Roblox]]). In the `Physics` state the Animate script's state-based clips don't run, which is one reason to use it for the victim's air time.
- **Who plays what:** each client plays its own character's clips (the attacker's client the attacker clip, the victim's client the reaction), so the tracks replicate from their owners. A reaction played on the server for a player character fights the owner's tracks.
- **Markers:** `Hit` on the uppercut's hit frame (a launcher uses its data row's hit name; the old `Launch` marker is retired, [[Markers for Hitboxes and VFX]]), `Hit` (each air M1), `Spike`, `Land`. The server uses data timers equal to these markers ([[Hit Timing - Markers vs Timers]]).
- **Separate the hop from the clip:** the attacker's rise after an uppercut is a velocity on the HumanoidRootPart ([[Launchers and Air Combo System]]), not RootJoint translation.

## Common mistakes
- Reusing ground M1 clips in the air: legs plant on nothing.
- Uppercut that starts like an M1 (no crouch), so the launcher is unreadable.
- Animating the attacker's rise into the clip with RootJoint Y travel: the body goes up, the hitbox and camera stay on the ground.
- Victim air hitstun that doesn't restart per hit, so hits 2-5 look like nothing happened.
- No slam impact pose: the victim falls through into a ragdoll with no contact moment.
- The default Fall animation blending over air poses.

## Checklist
- [ ] Separate attacker and victim air clip sets, listed above.
- [ ] Uppercut crouch tell in the first 6-8 f; vertical contact pose.
- [ ] Air poses: tucked legs, lean toward opponent, extra overlap.
- [ ] Victim air hitstun re-triggers per hit; victim faces attacker in code.
- [ ] Slam: wind-up hold, spiked pose, impact squash, bounce, knockdown.
- [ ] Air clips at Action+ priority; Fall animation suppressed.
- [ ] Markers match server timers.

## Sources
- Builds on [[Heavy and Critical Attacks]] (uptilt / downslam rows), [[Hit Reactions and Stun]] (air stun pose), [[Anticipation Contact Follow-through]], [[Root Motion vs Velocity in Roblox]]
- [Roblox docs: AnimationTrack and priorities](https://create.roblox.com/docs/animation/using) · [Humanoid states](https://create.roblox.com/docs/reference/engine/enums/HumanoidStateType)
- [YouTube: How to make an Anime Fighter in Roblox, EP6 - Juggles and Air Combos](https://www.youtube.com/watch?v=LjfSuv1UVeA)
- [YouTube: TSB uppercut dash](https://www.youtube.com/watch?v=KICWkiluWSg) · [Deepwoken PvP School: uppercuts](https://www.youtube.com/watch?v=cpRiBJNeZ2I)
- New Frame Plus / Sakurai attack-motion breakdowns (anticipation and contact holds), as cited in [[Combat Animation MOC]]

Related: [[Launchers and Air Combo System]] · [[Ground Slams Bounces and OTG]] · [[Slam and Launch VFX]] · [[Combat Animation MOC]]
