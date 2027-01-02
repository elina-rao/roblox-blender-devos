---
tags: [combat-animation, weapons, spear, polearm, halberd, scythe, reach, lunge, r6, deepwoken]
source_confidence: medium (Deepwoken spear stats documented; scythe conventions from the LihFolk vault; frame targets rule of thumb; Sekiro thrust lesson from a game analysis)
updated: 2026-11-05
---
# Spears Polearms and Scythes

> [!tldr]
> - Long-hafted weapons are the **reach class**. A Deepwoken Iron Spear has range 9 with a **Lunge** range type, 0.9x swing speed and a 0.7 s listed attack (documented), so it out-ranges swords (8) and steps in on M1.
> - Spears **thrust** (a line) and **sweep** (an arc). Polearms and halberds mix in chops. Scythes **hook and pull**: wide arcs that cut on the way back toward the user.
> - Timing (rule of thumb): spear startup **11 to 14 f** (hit frame), active **3 to 5 f**, link gap **27 f** (30 f into the finisher) with **0.20 s blockstun**, so every blocked spear link is a clear gap; scythe startup **12 to 18 f**, active **4 to 6 f**, link gap **30 f** (33 f into the spin finisher) with **0.24 s blockstun**, so every blocked scythe link is a clear gap.
> - Hitbox: a **narrow, deep box** for thrusts (about 3 × 4 × 9) and a wide frontal arc for sweeps. Reach must cost something up close.
> - On R6 the off hand only **points at** the shaft; plan poses so the Left Arm lands near the haft at key frames. Put trail attachments on the **head**, not the whole shaft.

Revised 2026-11-05: M1 damage set from the string budget in [[Combat Balancing Numbers]]: spear 3 / 3 / 3 / 4 (11.4 %), scythe 2.5 / 2.5 / 2.5 / 1.5 + 2.5 (9.9 %), conflict 13 in [[Weapon Movesets - Full Data]].
Revised 2026-11-05: thrust box moved to centre 6 to 7 studs ahead (far edge 10.5 to 11.5) to match the 3-stud reach tiers in [[Hitboxes vs Hurtboxes and Reach]], found by [[Spacing Footsies and Whiff Punishing]].
Revised 2026-11-05: added a scythe chain with 30 f / 33 f link gaps and 0.24 s blockstun, so every blocked link is clearly a gap (jitter-band check from [[Frame Advantage and Pressure in Roblox Combat]]).
Revised 2026-11-05: spear startups raised to 11 f or later (the 0.18 s fastest M1 in [[Combat Balancing Numbers]]), and spear blockstun and link gaps added (0.20 s, 27 f / 30 f; blocked gaps 0.25 and 0.38 s, both clear gaps).
Revised 2026-11-05: spear hitstun 0.60 / 0.60 / 0.80 → 0.61 / 0.65 / 0.86 s and scythe 0.65 / 0.65 / 0.87 → 0.66 / 0.71 / 0.95 s, from the 2026-11-05 decay rule in [[Stun Hitstun and Knockback]]: decay ×0.93 counts every landed hit, starter included, and every M1 chain stays a true combo after one starter hit.

Labels: **Documented** · **Measured** · **Rule of thumb** · **Unverified**.

## 1. Family overview

| Weapon | Main motions | Reach | Speed | Weakness to design in |
|---|---|---|---|---|
| Spear | Thrust, short sweep, lunge | Longest medium (range 9, Lunge) | 0.9x | Weak when the enemy is inside the tip |
| Polearm / halberd (Deepwoken: heavy greataxe) | Chop, sweep, thrust | Long (range 9) | 0.8x | Slow, big recovery |
| Staff | Spins, both-end strikes | Medium | Medium | Low damage |
| Scythe | Wide sweeps, hooking pull-cuts, spins | Long, wide | Slow | Dead zone near the shaft |

Deepwoken's halberd sits in the heavy **greataxe** type (range 9, 0.8x, documented). Scythes are not a Deepwoken weapon category I could find; the advice below is rule of thumb plus LihFolk's scythe conventions.

Community spear notes (Deepwoken): spears can be played passively (range) or aggressively with the **two-part critical** and the hitbox. The SpidersDW guide argues the aggressive style is stronger.

## 2. Animation craft

### Spear
- **Thrust is a line.** The tip travels straight along the look vector. Drive it from the back foot: hips forward, shoulder forward, arms extend last. Root travel of 1 to 2 studs via velocity sells the lunge ([[Root Motion vs Velocity in Roblox]]).
- **Wind-up is a pull back.** Draw the spear 1 to 2 studs back along its own axis, so the defender reads "thrust" from frame 1.
- **Sweeps** use the shaft's length: torso yaw does almost all the work, and the head travels a wide arc.
- **Two-part crit:** thrust, then a follow-up sweep or a launch. Keep each part's silhouette distinct.

Spear chain (rule of thumb, 60 fps):

| Link | Motion | Startup | Active | Notes |
|---|---|---|---|---|
| 1 | Quick thrust | 11 to 12 | 3 | Lunge 1 stud |
| 2 | Thrust from the other side or a short sweep | 11 to 13 | 3 to 4 | Changes the read |
| 3 | Wide sweep | 11 to 14 | 4 to 5 | Covers people who side-step the thrust |
| 4 (finisher) | Overhead slam or spinning sweep | 14 to 20 | 4 to 6 | Knockback |

Spear server timing (rule of thumb; same formulas as [[M1 Combo System]] and [[Combat Balancing Numbers]]):

| Link | Hit at | Next link after | Blockstun | Gap on block | Verdict vs a 0.18 s M1 |
|---|---|---|---|---|---|
| 1 | 0.20 s (12 f) | 27 f (0.45 s) | 0.20 | **0.25** | Gap by 0.07 |
| 2 | 0.20 s (12 f) | 27 f (0.45 s) | 0.20 | **0.25** | Gap by 0.07 |
| 3 | 0.20 s (12 f) | 30 f (0.50 s) | 0.20 | **0.38** (into the 0.28 s finisher) | Gap by 0.20 |
| 4 (finisher) | 0.28 s (17 f) | — | — | — | — |

Hitstun is 0.61 / 0.65 / 0.86 s on links 1 / 2 / 3, so the chain combos on hit after ×0.93 decay with one starter hit counted ([[Stun Hitstun and Knockback]]). Every blocked spear link gives the defender a turn, which is part of what the reach costs. Don't shorten the link gap below 27 f: at 26 f the blocked gap is 0.233 s, inside the jitter band. Damage **3 / 3 / 3, finisher 4** (13 raw, 11.4 % HP after ×0.92 scaling, inside the 8–12 % string target in [[Combat Balancing Numbers]]).

### Scythe
- **Hook, don't just slash.** The blade faces back toward the wielder, so the strongest scythe motion is reach out, then **pull** across the target.
- **Wide, flowing arcs and spins.** Use the long haft for momentum: a spin carries into the next cut.
- **Grip convention (LihFolk measured):** held by the handle about 1.1 studs from the butt, shaft along the hand's −Z, head on the hand's +Y side, off hand forward on the shaft. The first scythe set in that project failed QA because heads were rotated 90 degrees and the left hand gripped about 1 stud off the shaft. Fix the convention on one weapon before animating a set.

Scythe chain (rule of thumb; hit times match the 14 f and 20 f startups in [[Scythe Move Sets]], server timing from [[M1 Combo System]] and [[Combat Balancing Numbers]]):

| Link | Motion | Hit at | Next link after | Blockstun | Gap on block | Verdict vs a 0.18 s M1 |
|---|---|---|---|---|---|---|
| 1 | Outward sweep | 0.23 s | 30 f (0.50 s) | 0.24 | **0.26** | Gap by 0.08 |
| 2 | Return pull-cut | 0.23 s | 30 f (0.50 s) | 0.24 | **0.26** | Gap by 0.08 |
| 3 | Overhead chop | 0.23 s | 33 f (0.55 s) | 0.24 | **0.41** (into the 0.33 s spin) | Gap by 0.23 |
| 4 (finisher) | Spin | 0.33 s | — | — | — | — |

Hitstun 0.66 / 0.71 s on links 1 / 2 and 0.95 s on the chop before the spin, so the chain still combos on hit after ×0.93 decay with one starter hit counted. Damage **2.5 / 2.5 / 2.5, spin 1.5 + 2.5** (11.5 raw, 9.9 % HP after ×0.92 scaling): the scythe sells control, not damage ([[Scythe Move Sets]]).

### R6 two-handed grips
- No hands or elbows: the Left Arm can only rotate at the shoulder. Pose the shaft so it passes through where the left hand would be, and keep the gap small at contact frames.
- Long hafts clip through the torso on backswings. Fix with arm and torso angles, not by moving the weapon in the hand ([[Weapon Rigging on R6]]).

## 3. Hitbox and reach

| Motion | Shape | Size (rule of thumb) | Notes |
|---|---|---|---|
| Thrust | Narrow box | 3 × 4 × 9, centred 6 to 7 ahead (far edge 10.5 to 11.5, the long tier in [[Hitboxes vs Hurtboxes and Reach]]) | Or a Blockcast along the thrust during active frames |
| Lunge thrust | Sweep from last root to current root plus an overlap at start | Same | Fast travel needs a sweep ([[Hitbox Design]]) |
| Sweep | Wide box | 8 × 5 × 7 | Frontal 120 to 180 degrees only |
| Scythe pull | Box at the head path, sampled 2 to 3 times | 7 × 5 × 6 | Optional dead zone near the shaft (within 2 studs deals less) |

**Defender read (Sekiro lesson):** Sekiro asks for a different answer to thrusts and sweeps. Its analysts describe the core feel as choosing one of several defences from the enemy's body language, quickly. Make spear thrusts and sweeps read differently from the first frames. Then you can tie answers to them, such as side-step beats thrusts and jump beats low sweeps.

## 4. VFX and sound
- **Spear thrust:** a short, narrow streak along the thrust plus a ring at the tip on hit ([[Slash and Arc VFX]] thrust variant). Trail Lifetime 0.08 to 0.12, attachments on the spearhead only.
- **Sweeps and scythe arcs:** trail on the head, Lifetime 0.15 to 0.25, curved crescent cards on crits.
- **Sound:** a "whip" whoosh for thrusts (short and rising), a long airy whoosh for sweeps, and a wooden-shaft creak or rattle as a sweetener for polearms.

## 5. Balance hooks
- **Reach must cost something:** slower startup, a dead zone close in, or a long recovery when whiffed.
- Lunges give spears a gap-closer. Don't also give them the dagger's speed.
- Penetration suits thrusts (the Iron Spear lists 10 % pen, documented), so spears beat armour.
- Scythes: wide arcs hit multiple targets. Cap multi-target damage in group fights.

## Common mistakes
- Thrusts animated as arcs (the tip curves, so the read and the hitbox disagree).
- Wide sweep hitboxes on thrust animations.
- Trail along the whole shaft, which draws a huge sheet.
- Scythe heads rotated wrong for the grip convention.
- No weakness up close, so spears out-trade everything.

## Checklist
- [ ] Thrust wind-up is a pull back along the shaft; strike is a straight line.
- [ ] Sweeps and thrusts are distinct from frame 1 to 6.
- [ ] Thrust hitbox narrow and deep; lunges use a sweep plus a start overlap.
- [ ] Trail attachments on the head only.
- [ ] Scythe grip convention fixed and checked on one model first.
- [ ] Reach cost (dead zone or recovery) defined.
- [ ] Spear links hit at 11 f or later; blocked spear links are clear gaps (27 f / 30 f, 0.20 s blockstun).

## Related
[[Weapon Classes Overview]] · [[Weapon Swing Arcs]] · [[M1 Combo Chains]] · [[Hitbox Design]] · [[Slash and Arc VFX]] · [[Weapon Rigging on R6]] · [[Greatswords and Heavy Weapons]] · [[Scythe Move Sets]] · [[Two-handed Grips on R6]] · [[Hitboxes vs Hurtboxes and Reach]]

## Sources
- Deepwoken Wiki, Iron Spear: https://deepwoken.fandom.com/wiki/Spear
- Deepwoken Wiki, Halberd: https://deepwoken.fandom.com/wiki/Halberd
- Deepwoken Wiki, Weapons (range types Sweep and Lunge): https://deepwoken.fandom.com/wiki/Weapons
- SpidersDW, Deepwoken weapon classes (spear play styles, two-part crit): https://www.youtube.com/watch?v=qEv_LVPkY5k
- "How Sekiro Elevates Combat // Game Analysis": https://www.youtube.com/watch?v=ExKbZMRLG50
- LihFolk Vault V2: "Custom Rigs - Weapons and Props" and "Weapon and Combat Animation" (scythe and staff conventions, scythe QA case study)
