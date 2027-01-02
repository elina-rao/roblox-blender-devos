---
tags: [combat-animation, m1, combo, chain, battlegrounds, deepwoken, r6]
source_confidence: medium (structure is community standard; numbers are rule of thumb plus one measured reference)
updated: 2026-11-05
---
# M1 Combo Chains

> [!tldr]
> - Battlegrounds standard: **4 (sometimes 5) M1s**, the last one a finisher that knocks back or ragdolls, then a short end lag. Deepwoken-style weapon chains vary by weapon class.
> - Each link = **wind-up, hit, recoil**. Each link's **end pose is the next link's wind-up**, so the chain flows while every clip still starts from frame 0.
> - Rhythm: **fast, fast, fast, big**. Every link **moves on frame 1 to 3** (first visible motion), but contact, the hit frame, comes no earlier than **11 f**: openers hit at 11 f (fists, daggers) to 12 f (swords), finishers at 16 to 20 f with a longer recovery. The first hit sets the feel of the whole chain.
> - **Alternate sides** (right, left, right, then a different finisher: uppercut, kick, spin, or two-hand slam) so silhouettes differ hit to hit.
> - Export each link as a **separate animation**. Mirror-and-paste is fine for blocking, but hand-fix mirrored links so they don't look copy-pasted.

Revised 2026-11-05: link gaps changed to 18–19 f (trap on block) for links 1–3 and 20–24 f (clear gap) into the finisher, matching [[M1 Combo System]]; the old 20 to 26 f gaps sat in the jitter band found by [[Frame Advantage and Pressure in Roblox Combat]].
Revised 2026-11-05: the sword's 0.32 s link gap is written **20 f** (19.2 f rounds up to the first frame at or after the data time), so links 1–3 are 18–20 f, and the fists' 0.34 s finisher gap is 21 f (20.4 f), so 21–24 f into the finisher; trail markers are `TrailStart` / `TrailEnd` ([[Styl Weapon Recipe Book]], inconsistencies 1 and 3).
Revised 2026-11-05: the startup column now gives the **hit frame**, at least 11 f (0.183 s), as defined in [[Weapon Classes Overview]]; the old 6 to 10 f link and 10 to 16 f finisher values were earlier contact frames. A new column gives the first visible motion (frame 1 to 3).
Revised 2026-11-05: marker names now `Hit` / `HitEnd` / `CanChain`, with the `HitStart` / `CancelOpen` aliases from [[Markers for Hitboxes and VFX]].

## Anatomy of a 4-hit chain (rule of thumb, 60 fps)

| Link | Content | First visible motion | Hit frame (startup), fists / swords | Active | Link gap to next | Victim reaction |
|---|---|---|---|---|---|---|
| M1 1 | Right jab or straight | f1 | 11 / 12 | 2 to 3 | 18 fists / 19 swords (trap on block) | Flinch, light stun |
| M1 2 | Left hook or cross | f1 to 2 | 11 to 12 / 12 to 13 | 2 to 3 | 18 fists / 19 swords (trap on block) | Flinch, opposite side |
| M1 3 | Right body or rising hit | f1 to 2 | 12 to 13 / 13 to 15 | 2 to 4 | 20 fists / 24 swords (clear gap on block before the finisher) | Flinch, longer stun so the finisher still combos on hit; downslam or uppercut branch often allowed here |
| M1 4 (finisher) | Spin kick, two-hand hammer, heavy cross | f1 to 3 | 16 to 20 (18 = 0.30 s server hit) | 3 to 5 | n/a (end lag 30 to 50 total) | Knockback or ragdoll |

Link gaps come from [[M1 Combo System]] (0.30 / 0.32 s for links 1–3, 0.34 / 0.40 s into the finisher). With blockstun 0.20 s (fists) and 0.22 s (swords) they leave a blocked gap of 0.10 s (a clear frame trap against a 0.18 s M1) and 0.26 s before the finisher (a clear gap). The old 20 to 26 f gaps left 0.14–0.20 s, where jitter decides whether mashing wins ([[Frame Advantage and Pressure in Roblox Combat]]). Animate links 1–3 so the next wind-up can cancel the recoil at the link gap. The hit frames match the server `hitTime` values in [[M1 Combo System]] (fists 0.18–0.22 s, swords 0.20–0.25 s, finishers 0.30 s); put the `Hit` marker there, not on the first frame that moves.

Measured anchor: the LihFolk reference sword set lands at 0.20 / 0.20 / 0.217 / **0.367 s** with a 0.42 s minimum gap. Fast openers, a slower finisher. Class Creatives describes the same AAA pattern: a quick first hit, a slightly slower second, building to a heavy third that ends the chain.

### Branches battlegrounds players expect
- **Uptilt / uppercut:** M1 held or jump plus M1 on the 3rd or 4th hit launches the victim (air combo).
- **Downslam:** in the air, or on the last M1, slams to the ground. TSB guides mention down-slamming off the 3rd M1's stun so the victim can't ragdoll-cancel.
- **Delayed M1s:** TSB players pace M1s slowly because M1 stun outlasts the swing interval. That means **victim stun > attacker link gap**, as in the timing rule in [[Combat Animation Timing]].
- **Combo reset:** after the chain or after about 1 to 1.5 s without an input, the index returns to 1 (rule of thumb).

## Authoring workflow (from Roblox tutorials, adapted)

1. **Block the core poses** for the whole chain on one timeline: stance, wind-up, hit, recoil per link. Keep every link the same length while blocking; retime later.
2. **Exaggerate** the key poses so each has a distinct silhouette (the INKTOBER M1 tutorial insists these are core poses, not in-betweens).
3. **Hold the wind-up:** copy the wind-up key and paste it a few frames later to create a brief moving hold, then alter it slightly so it's not stiff (combo-in-3-minutes tutorial).
4. **Lead with the torso** in the direction of the swing, then smooth the torso curves in the curve editor (avoid linear curves on the torso).
5. **Chain link:** take link N's end pose as link N+1's wind-up, then adjust so it doesn't look awkward.
6. **Split and export:** cut each link into its own clip, starting on its wind-up and ending right before the next link's idle. Name them `Fist_M1_1` … `Fist_M1_4`.
7. **Last link returns to stance**, or to a small flourish pose, so the end fade is invisible.

## Making links feel connected but distinct

- **Footwork:** step forward a little each link (root travel of 0.5 to 1.5 studs per link via velocity, see [[Root Motion vs Velocity in Roblox]]). Class Creatives stresses footwork and momentum build in a 3-hit chain.
- **Alternate strike planes:** horizontal, diagonal down, rising, then a big circle. Silhouettes repeat less.
- **Escalate:** each link a little bigger in torso yaw, travel and VFX, so the finisher feels earned.
- **Mirror carefully:** mirrored links must be re-posed. Weapon hand, weight and eye line rarely mirror cleanly.

## Implementation notes for the animator

- Each link: `Hit` (alias `HitStart`) / `HitEnd` markers on the active frames, `CanChain` (alias `CancelOpen`) on the start of the cancel window, `TrailStart` / `TrailEnd` markers for weapon trails (see [[Markers for Hitboxes and VFX]]).
- Play links at **Action** with a 0.03 to 0.05 s fade; stop the previous link with the same fade (same-priority crossfade, see [[Animation Priorities Blending and Layering in Roblox]]).
- Upper-body copies for moves usable while running. Finishers stay full body.
- Play the M1 on the **attacker's client immediately** (it replicates). Damage is decided by the server.

## Common mistakes

- All links the same speed and shape, so the chain reads as one long punching loop.
- A slow first hit "for weight", which makes the whole chain sluggish.
- Links ending far from the next link's start. A 0.05 s fade can't hide a 90 degree jump.
- Finisher recovery that is cancellable, so there is no punish window and M1 spam wins.
- Leaving mirrored links un-retouched (the weapon hand switches, eye line wrong).
- Victim stun shorter than the gap, so the chain is escapable and the animation desyncs from gameplay.

## Checklist

- [ ] 4 links (or a documented exception), alternating sides and planes
- [ ] Each link end pose = next link start pose (within a few degrees)
- [ ] Opener moves on f1 and hits at 11 to 12 f (never earlier than 11); finisher hits at 16 to 20 f, visibly bigger and slower
- [ ] Finisher has knockback or ragdoll and a punishable end lag
- [ ] Each link exported separately with markers
- [ ] Uptilt / downslam branches considered
- [ ] Victim stun timing checked against the link gap
- [ ] Each blocked link is clearly a trap or clearly a gap (not within 0.06 s of the fastest M1 startup)

## Related
[[Combat Animation MOC]] · [[Combat Animation Timing]] · [[Heavy and Critical Attacks]] · [[Hit Reactions and Stun]] · [[Hitbox Design]] · [[Hit-Stop and Impact Frames]]

## Sources
- "Roblox Animation for Beginners, part 6: M1 Combos" (four core poses, equal durations, splitting and exporting): https://www.youtube.com/watch?v=2FwaIG87LYo
- "How to Animate Combos in Roblox Studio in 3 minutes" (wind-up hold, torso leads, curve editor, end pose becomes next wind-up): https://www.youtube.com/watch?v=7cMjUAtkB8k
- MonkeyDev, "How to make PUNCH animations in Roblox Studio (Moon Animator)" (load, brief pause, fast punch, finish): https://www.youtube.com/watch?v=WZyvOpIiaYE
- Class Creatives, "How Game of the Year Attack Animations are Created": https://www.youtube.com/watch?v=82Jt_lSp7Bc
- TSB techniques (downslam off 3rd M1, delayed M1s): https://rblxguide.com/games/the-strongest-battlegrounds/techs and https://bloxodes.com/wiki/the-strongest-battlegrounds/techniques
- DevForum, "Creating basic M1s in a battleground game": https://devforum.roblox.com/t/creating-basic-m1s-in-a-battle-ground-game/1446335
- DevForum, "Feedback on R6 combo animation": https://devforum.roblox.com/t/feedback-on-r6-combo-animation/707780
- LihFolk Vault V2: "Combat Animation Craft", "Genre Playbook - Battlegrounds and Arena Fighters"
