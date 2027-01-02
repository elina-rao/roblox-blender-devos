---
tags: [combat-animation, block, parry, dodge, dash, defense, deepwoken, battlegrounds]
source_confidence: medium (structure sound; frame windows partly measured in other games, Roblox values rule of thumb)
updated: 2026-11-05
---
# Block Parry and Dodge Animations

> [!tldr]
> - Defensive animations are judged by **how fast they read**. Block must show its guard shape within **2 to 4 f**. Parry must look different from block. Dodge must move the body at once.
> - Split each defence into clips: **block raise → block hold loop → block-hit recoil → guard break**, and **parry attempt → parry success → parry fail or whiff**.
> - Parry windows elsewhere: Sekiro's deflect is about **12 f** in one community measurement. Our window is **12 f (0.20 s) plus 0.05 to 0.10 s ping grace**, with a **1.0 s** whiff cooldown so parry isn't mashable ([[Choosing Parry and Feint Values for Roblox]]); the whiff clip itself is 15 to 30 f.
> - Dashes and dodges: 18 to 30 f total. The animation is a **pose**; the travel is **velocity on the HumanoidRootPart**. Directional dashes need four clips (front, back, left, right), or at least front, back and side.
> - The **success** animation (parry clash, perfect block) is the reward. Give it a snap, a spark and hit-stop on **both** players.

Revised 2026-11-05: parry window (6–12 f → 12 f + grace), whiff penalty (15–30 f → 1.0 s cooldown; the clip stays 15–30 f) and parried-attacker stun (30–60 f → 24 f / 0.40 s) aligned with [[Choosing Parry and Feint Values for Roblox]].
Revised 2026-11-05: roll i-frames changed from 8–14 f to 15–21 f (0.25–0.35 s), matching [[Dodge Dash and I-frames]] and [[Combat Balancing Numbers]].

## Block

| Clip | Length | Priority | Notes |
|---|---|---|---|
| Block raise | 2 to 4 f to the guard pose | Action | Snap; fade-in of 0.03 s or less |
| Block hold (loop) | 30 to 60 f breathing loop | Action | Upper body only if blocking while walking is allowed |
| Block-hit recoil | 8 to 15 f | Action2 | Push the torso back 5 to 15 degrees, arms jolt, slide back via velocity |
| Guard break | 30 to 60 f | Action3 | Arms flung open, torso pitched back. Clearly helpless; reads as a stun |
| Block drop | 4 to 8 f | Action | Return to stance |

R6 guard shapes: crossed arms in front of the head (fist), weapon held horizontal across the body (sword), or angled blade (katana). The torso turns 10 to 30 degrees to present a shoulder. The head ducks a little (Neck pitch down 5 to 15 degrees).

## Parry

| Clip | Length | Notes |
|---|---|---|
| Parry attempt | 12 f (0.20 s) base window plus grace inside a 15 to 25 f clip | Must differ from block: a forward sweep or deflect motion, not a static guard |
| Parry success (defender) | 10 to 20 f | Snappy deflect, weapon or arm sweeps the attack aside, short hold at the clash |
| Parried (attacker) | 24 f (0.40 s) of stun in data; the clip may run longer if it is cancellable at 24 f | Weapon knocked away, torso thrown back. The LihFolk reference project's parried enemies were stunned 2.2 s (PvE) |
| Parry whiff | 15 to 30 f | Visible exposed recovery |

- Hit-stop on both players at the clash, then the parried player's stun clip snaps in.
- Deepwoken community: some talents grant auto-parry frames right after a feint (unverified). Mechanics like that need an animation reading. A brief guard flash on the body lets opponents learn it.
- Keep the success pose readable for 4 to 8 f. It's the moment both players need to understand.

## Dodge and dash

| Type | Total | I-frames | Animation content |
|---|---|---|---|
| Side dash | 18 to 24 f | 0 to 10 f (design choice) | Torso leans into the direction 15 to 30 degrees, legs splay, arms trail |
| Forward dash | 18 to 30 f | Often none (approach tool) | Low forward lean 20 to 35 degrees, arms back (anime run pose) |
| Back dash | 18 to 24 f | 6 to 10 f | Torso pitched back, arms forward guarding |
| Roll (Deepwoken-style) | 24 to 36 f | 15 to 21 f (0.25 to 0.35 s, [[Dodge Dash and I-frames]]) | R6 rolls are hard; use a fast tuck pose plus a RootJoint spin and a dust trail |

TSB community: dashing is not possible in M1 stun, and players time forward dashes to land on a target's ragdoll get-up (unverified). Design implication: dash clips need to be **interruptible by hit reactions** and to start cleanly from any stance.

### Animation versus travel
- Do not animate the RootJoint across the floor. Animate the pose (lean, limbs) and push the HumanoidRootPart with a `LinearVelocity` (or set CFrame) for the dash duration (see [[Root Motion vs Velocity in Roblox]]).
- Pick the clip by the dash direction **relative to the character's facing**. DevForum threads show dash direction bugs when `AutoRotate` turns the character mid-dash. Cache the direction at dash start.
- Use a speed curve: fast start, ease out over the last 30 to 40 % so the body settles into the stance.

## Common mistakes

- Parry and block using the same pose, so neither player can tell them apart.
- Block raise with the default 0.1 s fade, so the guard reads late and players think block "didn't come out".
- Block-hit recoil on the same priority as the block hold, so they average into nothing.
- A dash animation that moves the RootJoint, leaving the HumanoidRootPart (and hitbox) behind.
- No whiff animation for parry, so spamming has no visible cost.
- Guard break that looks like a normal flinch. It must read as "open and punishable".

## Checklist

- [ ] Guard shape visible by f2 to f4
- [ ] Block hold loop works upper-body over walking (if allowed)
- [ ] Block-hit recoil at Action2, with a small slide back
- [ ] Parry has a distinct motion, success clip, attacker-parried stun and a whiff recovery
- [ ] Dash clips per direction; travel by velocity; direction cached
- [ ] Guard break reads as helpless and lasts the full punish window

## Related
[[Combat Animation MOC]] · [[Hit Reactions and Stun]] · [[Combat Animation Timing]] · [[Root Motion vs Velocity in Roblox]] · [[Hitbox Design]] · [[Hit-Stop and Impact Frames]]

## Sources
- Nexus Mods article (12-frame deflect window measured from animation data): https://www.nexusmods.com/stellarblade/articles/199
- Deepwoken PvP digest (feints, auto-parry frames): https://recapio.com/digest/top-5-pvp-mechanics-you-need-to-learn-deepwoken-by-spidersdw
- TSB techniques (no dash in M1 stun, dash on get-up): https://bloxodes.com/wiki/the-strongest-battlegrounds/techniques
- DevForum, "Inaccurate Dash Angles" (AutoRotate and cached direction): https://devforum.roblox.com/t/inaccurate-dash-angles/3869031
- DevForum, "Dashing through LinearVelocity makes the character go into wrong position": https://devforum.roblox.com/t/dashing-through-linearvelocity-makes-the-character-go-into-wrong-position/3934830
- DevForum, "Someone knows how to do a good combat and parry system?": https://devforum.roblox.com/t/someone-knows-how-to-do-a-good-combat-and-parry-system/1700810
- LihFolk Vault V2: "Hit Reactions Stagger and Hit-Stop" (2.2 s parried stun)
