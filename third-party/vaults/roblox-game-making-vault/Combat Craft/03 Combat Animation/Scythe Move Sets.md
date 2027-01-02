---
tags: [combat-animation, weapons, scythe, move-set, type-soul, elden-ring, soulcalibur, zasalamel, r6, deepwoken-style]
source_confidence: medium-low (Zasalamel from SuperCombo via its MediaWiki API; Elden Ring from Fextralife; Type Soul wiki lists scythes but documents no move data; the move set template is rule of thumb)
updated: 2026-11-05
---
# Scythe Move Sets

> [!tldr]
> - A scythe's identity is **control, not damage**: wide horizontal arcs that stop side-steps, hooks that **pull** the target, and reach that beats swords while losing up close. Soulcalibur's Zasalamel is the clearest model: fast horizontals for "step containment", long pull-in moves, strong reverse ring-outs, and weak fast punishes beyond close range (SuperCombo).
> - Elden Ring's Reapers: long reach, a sweeping move set suited to **chipping blockers** from proper spacing, innate bleed, and a sickle-style **anti-block** property (light attacks ignore 50 % of block negation; heavies ignore more) (Fextralife).
> - Type Soul: the Scythe is a **Legendary (3 %)** Shinigami shikai weapon and Nnoitora's Scythe is an Arrancar weapon, but the wiki has no move data (missing GIFs). Treat Type Soul as visual reference only.
> - Template for your game: a 4-hit chain of **outward sweep → return pull-cut → overhead chop → spin**, a critical that **hooks and drags** the target 2 to 3 studs, a dead zone near the shaft, and an extended hurtbox on sweeps.

Revised 2026-11-05: spin radius 7 → **8** (7 put the far edge below the mid tier); critical startup 22–28 → **28–30 f** (22–23 f missed the 24 f telegraph floor in [[Weapon Arts and Criticals]]; the move data uses 0.47 s = f29, in the fast-crit band); running attack keeps 14 f / 24 f with blockstun 0.15 s (−0.25 s on block) as a class override of the generic running row. Resolves conflicts 7–9 in [[Weapon Movesets - Full Data]].

Labels: **Documented** · **Rule of thumb** · **Unverified**. Frames at 60 fps. Base scythe timing, grip convention and VFX are in [[Spears Polearms and Scythes]]; this note adds move sets.

## 1. References

### Zasalamel, Soulcalibur VI (Documented, SuperCombo)
- **Game plan:** limit the opponent's movement. Fast horizontals, pull-in moves, pokes with wide coverage and a strong ring-out game condition the opponent to slow down; then he mixes in throws, lows and counter-hit bait.
- **Step containment:** several mid-range strings (for example a two-hit string that is +6 on block) catch side-steps. The second hit of some strings can be ducked or reversed, and the follow-up variant punishes players who try.
- **Pull-in:** one long-range move "draws the opponent in" and deals guard damage at range; another hook ("Hook of Namtar") on counter hit is one of the game's strongest **reverse ring-outs** (it sends the opponent out behind him).
- **Weaknesses:** no fast block punish at range (his 12 to 14 frame punishers are close-range moves), modest damage outside his curse resource. A community stats site rates his range 6/10 and mobility 3/10 (Dashfight, Unverified).
- **Resource:** curses stack up to 3 from specific hits and are spent all at once on time-freeze moves. A good pattern for a scythe "harvest" mechanic.

### Elden Ring Reapers (Fextralife)
- Long reach and a unique sweeping move set; good at chipping enemies behind shields with proper spacing.
- Anti-block: lights ignore 50 % of the target's block damage negation; heavy and charged attacks ignore more. Innate blood-loss buildup.
- The base Scythe's heavy uses a **double-hit windup** instead of a single sweep, which is better for building status. Default skill: Spinning Slash.
- Patch 1.08 sped up some Reaper attacks and shortened recovery; a later patch sped up the first uncharged heavy. Scythes started too slow; the fixes cut recovery, not reach.

### Type Soul (Documented, Type Soul Fandom)
- Shinigami shikai weapon pools: Common 97 % (katana, greatsword, spear, twinblade and others), Legendary 3 % (longsword, dagger, **scythe**), Mythic 1 %. Arrancar weapons include Nnoitora's Scythe.
- No M1 or critical data on the wiki. Scythe rarity tells you players see it as a prestige weapon, so the move set should look special (spins, wide crescents), which matches anime source material.

## 2. Move set template for your game (rule of thumb)

| Input | Motion | Startup | Active | Recovery | Hitbox | Property |
|---|---|---|---|---|---|---|
| M1-1 | Outward horizontal sweep, blade leads | 12 to 14 | 4 to 5 | to link | Wide arc 8 × 4 × 7, front 150° | Catches side-steps |
| M1-2 | Return **pull-cut**: blade hooks back toward the user | 12 to 14 | 4 | to link | 7 × 4 × 6, sampled 2 to 3 times | Pulls the target 1 stud toward you on hit |
| M1-3 | Overhead chop | 14 to 16 | 4 | to link | Narrow 3 × 6 × 8 | Beats side-steppers who learned to step the sweeps |
| M1-4 (finisher) | Full spin, two blade passes | 16 to 20 | 4 + 4 | 28 to 36 | Radius 8 around the user (far edge in the mid tier, 7.5 to 8.5) | Knockback; long whiff recovery |
| Critical | **Hook and drag**: reach out, hook behind the target, pull | 28 to 30 (telegraph; never under the 24 f floor) | 5 | 30 to 40 | Thin box at the blade head, 9 deep | Drags the target 2 to 3 studs and turns them 180° (our "reverse ring-out"): sets up a back-hit or wall splat |
| Running attack | Low sweep at the feet | 14 | 4 | 24 (on block) | Low wide box | Jump beats it. Blockstun 0.15 s, so it is −0.25 s on block on the last active frame. This scythe timing replaces the generic running row (0.30 s / 0.50 s) in [[Combat Balancing Numbers]] |
| Aerial | Downward crescent | 12 | 4 | 20 | Box below and ahead | — |

Chains still have to pass the combo rule in [[Combat Animation Timing]] (victim stun longer than the link gap plus latency margin).

**Mechanics to borrow:**
- **Pull, don't push.** Pull-cuts move the victim toward the user (owner-applied velocity, server decided; see [[Stun Hitstun and Knockback]]). Keep pulls short (1 to 3 studs) and never into a guaranteed true combo unless designed.
- **Anti-block chip:** scythe hits on block deal +50 % chip or posture (Elden Ring's anti-block, in posture terms). This is the scythe's answer to shields ([[Shields and Off-hand Weapons]]).
- **Dead zone:** targets within 2 studs of the user take reduced damage from sweeps (the shaft hits, not the blade), so daggers and fists beat scythes up close.
- **Extended hurtbox** on sweeps and the spin, so whiffs are punishable in space ([[Hitboxes vs Hurtboxes and Reach]]).
- **Harvest resource (optional):** marks from specific hits, spent all at once by one move (Zasalamel's curses). Cap at 3.

## 3. Animation notes for R6
- **Horizontal arcs must stay flat.** Step containment only reads if the blade travels on a level plane at torso height. Drive the sweep with torso yaw through the RootJoint; arms follow.
- **The hook reads from the blade orientation.** The blade must visibly point back toward the user before the pull starts. Hold the hooked pose 3 to 4 f at full reach as the critical's tell.
- **Pull-cut follow-through:** the user leans back and steps back as the blade comes in, selling force toward them.
- **Spin:** two full rotations at most; hold the end pose with the blade trailing behind for 4 to 6 f so the recovery is readable.
- Grip convention, head orientation and two-handed posing: [[Spears Polearms and Scythes]] and [[Two-handed Grips on R6]]. Trails on the blade head only ([[Weapon Trails and Impact VFX by Class]]).

## Common mistakes
- Scythe as a slow greatsword: big damage, no control. Its job is movement denial and pulls.
- Pulls long enough to create infinite loops or true combos into a guard break.
- No dead zone, so the longest weapon also wins point-blank.
- Arcs that tilt, so the sweep looks horizontal but the box doesn't cover the side-step.
- Copying Type Soul move data that doesn't exist on the wiki; measure with frame-stepping instead ([[Frame-Stepping Method for Combat Footage]]).

## Checklist
- [ ] 4-hit chain with distinct reads: sweep, pull-cut, overhead, spin.
- [ ] Critical hook-and-drag with a held hooked tell of 3 to 4 f.
- [ ] Pull distances 1 to 3 studs, server decided, owner applied.
- [ ] Anti-block posture bonus and a close-range dead zone in data.
- [ ] Extended hurtboxes on sweeps and spin.
- [ ] Chains pass the combo rule at 150 ms.

## Related
[[Combat Animation MOC]] · [[Spears Polearms and Scythes]] · [[Weapon Classes Overview]] · [[Weapon Swing Arcs]] · [[M1 Combo Chains]] · [[Heavy and Critical Attacks]] · [[Hitboxes vs Hurtboxes and Reach]] · [[Two-handed Grips on R6]] · [[Type Soul Combat Breakdown]]

## Sources
- SuperCombo Wiki via MediaWiki API: [Soulcalibur VI/Zasalamel](https://wiki.supercombo.gg/w/Soulcalibur_VI/Zasalamel), [Soulcalibur VI/Zasalamel/Strategy](https://wiki.supercombo.gg/w/Soulcalibur_VI/Zasalamel/Strategy)
- [Dashfight: Zasalamel (SC6)](https://dashfight.com/sc6/characters/zasalamel-1387) (ratings, search excerpt)
- Fextralife Elden Ring Wiki: [Reapers](https://eldenring.wiki.fextralife.com/Reapers), [Scythe](https://eldenring.wiki.fextralife.com/Scythe)
- Type Soul Fandom via MediaWiki API: [Shikai](https://type-soul.fandom.com/wiki/Shikai), [Weapons](https://type-soul.fandom.com/wiki/Weapons)
- LihFolk Vault V2: "Weapon and Combat Animation" (scythe grip convention, via [[Spears Polearms and Scythes]])
