---
tags: [game-feel, movement, coyote-time, input-buffer, camera, momentum, wall-run, slide, celeste, titanfall]
source_confidence: medium (Celeste tricks from Maddy Thorson's 2020 thread via a reader mirror, no frame counts given; Titanfall points from a Game Developer designer interview; Roblox values are rule of thumb)
updated: 2026-11-05
---
# Movement Feel - Leniency Camera and Momentum

> [!tldr]
> - Movement feels good when the game **quietly forgives timing and position**: coyote time after leaving a ledge, a buffered jump just before landing, wall-jumps that work from slightly away from the wall, and a little extra reach on ledges. Celeste's designer listed ten such tricks; none of them is visible to the player.
> - **Reward speed with speed.** Titanfall made wall-running worth it by giving it a speed boost, and jumping off a wall adds more. Slides give a small boost and chains build speed. If a movement verb is slower than running, players skip it.
> - **Signal state with the camera and the body**: tilt the view away from a wall-run (starting as the player jumps toward the wall), FOV push on dashes and slides, landing dip scaled by fall height. Keep the tilt small to avoid motion sickness.
> - **Never kill momentum by accident.** Exits from vaults, climbs, slides and landings should keep or convert speed, not stop dead. Kill momentum only on purpose (a hit, a stop attack, a debuff).
> - In PvP, leniency must stay on the **mover's own client and in movement only**. Never widen hitboxes or i-frames as "leniency".

Revised 2026-11-05: dash FOV punch +5 to +6° (was +5 to +10°); dash, slide and momentum creep together stay inside the ±6° kick clamp ([[Feel Preset Library]] conflict 7).

## 1. Leniency tricks (Celeste) and Roblox equivalents

Maddy Thorson's 2020 thread on Celeste listed these. Only the half-gravity value was given as a number; the rest are described without frame counts.

| Celeste trick | What it does | Roblox version (rule of thumb) |
|---|---|---|
| Coyote time | Jump still works briefly after walking off a ledge | Keep `lastGroundedAt`; allow a jump or slide-jump for 0.08–0.12 s after leaving the ground |
| Jump buffer | Jump pressed just before landing fires on the landing frame | Buffer jump 0.1–0.15 s ([[Input Buffering Cancels and Feints]]); same for landing rolls and wall-jumps |
| Half gravity at the apex | Holding jump halves gravity near the top of the arc | Optional: a small upward `VectorForce` near the apex while jump is held. Makes slide-jumps easier to aim |
| Jump corner correction | Bumping a corner with your head nudges you around it | Raycast up-and-forward; if a ceiling lip blocks the jump by under 0.5 studs, shift the root sideways |
| Dash corner correction | Dashing into a ledge corner pops you up onto it | If a dash or slide hits a ledge under about 1 stud high, step up (vault) instead of stopping |
| Lift momentum storage | Jumping off a moving platform keeps its speed for a few frames | Add the floor's velocity (`GetVelocityAtPosition`) to jump velocity for 0.1 s after leaving it |
| Wall-jump distance | Wall-jumps work from 2 pixels away from the wall (in a 320×180 game) | Wall probe reach 2–2.5 studs from the HRP centre, not touching distance |
| Super wall-jump leniency | Even more distance for the special wall-jump | Climb probe slightly longer than the wall-jump probe |
| Stamina refund | A fast push-away after an upward wall-jump refunds stamina | If players climb then kick off within 0.15 s, treat it as one action for cost |

The theme: players blame themselves when they miss by a lot and blame the game when they miss by a little. Forgive the little misses.

## 2. Speed as the reward (Titanfall)

From the Game Developer interview with Titanfall's designers:
- Wall-running began as a pull toward walls instead of falling, with gravity gradually pulling the player down.
- It needed a **speed boost** to be worth using, because running on the ground was already enough. Jumping off a wall adds more speed.
- Sliding gives a small starting boost, reduces stopping and turning control, and chained slides and slide-hops keep building speed. Top speed is about 30 mph, more than twice sprint speed.
- The wall detection had to tell walls from slopes and ignore step sides. Scanning constantly was expensive.
- In Titanfall 2, players who started a wall-run near the top of a wall no longer fell off when the arc carried them over the edge.
- Players didn't trust wall-runs at first and jumped off early. The answer was level design and forced early wall-runs in the campaign.

For a Roblox fighter: a slide should exit faster than the sprint that started it (boost 1.2–1.35x, decaying), a wall-kick should add speed, and momentum should visibly build ([[Combat Movement Tech]]). Cap the totals so the chaser can still catch up, and so the server's speed budget stays predictable.

## 3. Camera language

| Event | Camera | Value (rule of thumb) |
|---|---|---|
| Wall-run | Roll away from the wall; start the roll as the player jumps toward the wall | 3–5°, inside the roll cap of [[Combat Camera]] (vault reference: 4°) |
| Dash, air dash | FOV punch | +5 to +6°, 0.05–0.1 s in, 0.2–0.3 s out (the vault's measured +9° is clamped: all gameplay kicks sum to ±6° or less) |
| Slide | Small FOV push and slight camera drop | +3 to +5°; drop the `Humanoid.CameraOffset` Y by 0.5–1 stud |
| Momentum built | Very small FOV creep | +2 to +4° at full momentum; counts toward the ±6° sum with dash and slide |
| Landing | Dip scaled by fall speed | 0.2–0.6 studs of `CameraOffset`, spring back over 0.2 s |
| Climb | None, or a slight pitch-up assist | Avoid moving the camera the player didn't move |

Titanfall's designers tied motion sickness to camera motion the player didn't cause, or a mismatch between what they see and what they intend. Keep camera roll and bob small, let players turn them off, and never roll the camera during combat hits and movement at the same time beyond the cap. One system writes the camera ([[Camera Shake]]).

## 4. Momentum rules

1. **Exits keep speed.** After a vault, climb or mantle, give exit velocity along the move direction (LihFolk parkour rule). After a slide ends on the ground, blend to sprint speed, not to zero.
2. **Turning costs speed, not control.** Slides reduce turning (Titanfall), so committing to a slide is a decision.
3. **Momentum is visible**: wind trails building, a deeper lean ([[Animating Movement Tech on R6]]), a footstep sound that changes at full speed.
4. **Momentum dies on purpose only**: on taking a hit, a dodge against a Going Nowhere-style talent, a stop attack such as Deepwoken's running attack, or a debuff ([[Movement in Deepwoken TSB and JJS]]).
5. **Attacks decide whether they carry momentum**, written in move data, not left to leftover velocity.

## 5. Latency and fairness

- All of the above runs on the mover's client and costs the server nothing except a larger movement budget. Grant budgets per verb so leniency doesn't read as cheating ([[Slide Wall-run and Climb on Roblox]]).
- Coyote time and buffers apply to **movement inputs**. Parry stays unbuffered ([[Input Buffering Cancels and Feints]]); i-frames are never extended for feel.
- Observers see fast movement in snapshots. Smooth the look with intent-driven animation and trails, and accept that their view lags ([[Network Feel and Latency Budgets]]).

## Common mistakes
- Exact-contact wall-jumps and no coyote time, so the movement feels broken on 30 fps phones.
- Movement verbs slower than sprinting, so nobody uses them.
- Dead stops after vaults, climbs and slide ends.
- Large camera rolls and bob that make players sick, with no setting to turn them off.
- Using "feel" to widen i-frames or hitboxes in PvP.
- Unbounded speed chaining, so a skilled runner can never be caught.

## Checklist
- [ ] Coyote time and jump buffer on jumps, slide-jumps, wall-jumps and landing rolls.
- [ ] Wall probes reach 2–2.5 studs; corner correction on dashes and jumps.
- [ ] Slide and wall-kick add speed; totals capped.
- [ ] Camera roll, FOV and landing dip owned by one camera system, with settings.
- [ ] Exit velocity on every traversal move.
- [ ] Server budgets cover the leniency.

## Sources
- Maddy Thorson, Twitter thread on Celeste's forgiveness mechanics (March 2020), read via [Thread Reader mirror](https://threadreaderapp.com/thread/1238338574220546049.html); coverage: [Gigazine](https://gigazine.net/gsc_news/en/20200317-celeste-action-feel-things), [GameSpot](https://www.gamespot.com/articles/celeste-dev-explains-how-they-made-their-game-feel/1100-6474775/). The original Medium essay "Celeste and Forgiveness" returned 403.
- [Game Developer: Designer interview, getting Titanfall's controls just right](https://www.gamedeveloper.com/design/designer-interview-getting-i-titanfall-i-s-controls-just-right) (wall-run speed boost, camera tilt, slide, motion sickness)
- [EA: Titanfall 2 tech test and your feedback](https://ea.com/games/titanfall/titanfall-2/amp/news/tech-test-and-feedback) (faster air and wall-run speed after the tech test)
- LihFolk Vault V2: Parkour Moves - Vault, Ledge Grab, Mantle and Wall-Run (exit velocity)

Related: [[Game Feel Principles for Combat]] · [[Combat Camera]] · [[Combat Movement Tech]] · [[Game Feel MOC]]
