---
tags: [combat, spacing, footsies, whiff-punish, poke, neutral, reach, latency, deepwoken, tsb, jjs, mordhau, design]
source_confidence: medium-low (definitions paraphrased from Infil's glossary; Mordhau footwork from community guides; Deepwoken and JJS from their wikis via MediaWiki API; TSB from guides; spacing arithmetic computed from the vault's rule-of-thumb speeds and reach tiers)
updated: 2026-11-05
---
# Spacing Footsies and Whiff Punishing

> [!tldr]
> - **Footsies** is the fight over the range in front of you: get to the range you like and deny the one your opponent likes, using pokes, movement and the threat of whiff punishes [Glossary]. The neutral loop is **poke beats walking in, whiff punish beats a poke, standing still or walking in beats a whiff punisher's wait.**
> - **Roblox makes space fuzzy.** The attacker sees the defender `a/2 + d/2 + I` late; at walk speed 16 studs/s and 100 ms each way that's about **3.2 studs of position error**, and the server's rewind (≤ 0.25 s) gives that error to the attacker. Reach tiers closer than about **3 studs** feel identical.
> - **Whiff punishing on reaction needs about 0.65 s of recovery** at 100 ms ping (0.7 s at 150 ms). M1 whiffs (0.15–0.20 s) and most heavies can only be punished **pre-emptively**: press into the space where the whiff will land. Design which moves are reaction-punishable and give them the recovery.
> - **Punish in space, not just time:** the extended hurtbox from [[Hitboxes vs Hurtboxes and Reach]] lets a defender hit a whiffed spear's shaft from outside the attacker's body range.
> - In the reference games, footsies is mostly **movement**: TSB hook dashes and counter dashes, JJS side dashes and an anti-run rule, Deepwoken running attacks (more range, stops in place, more endlag) and **airswings** (cheap whiffs used to bait parries).

Revised 2026-11-05: range row and tier example updated to the new 3-stud tiers (5 → 8 → 11; the old 5 → 7 → 9 example contradicted this note's own rule) now in [[Hitboxes vs Hurtboxes and Reach]]; reaction whiff-punish recovery recomputed without the double-counted attacker one-way (0.63 / 0.68 s at 100 / 150 ms, was 0.68 / 0.75), following the receive-time model in [[Ping and Parry Fairness]] raised by [[Frame Advantage and Pressure in Roblox Combat]].

Theory: [[Offense Theory for 3D Melee]]. Reach and hurtboxes: [[Hitboxes vs Hurtboxes and Reach]]. Movement verbs: [[Combat Movement Tech]]. Labels: **[Glossary]** Infil · **[Wiki]** · **[Guide]** · **[Computed]** · **[Rule of thumb]**.

## 1. Vocabulary in 3D

| Term | Meaning (paraphrased) | Our translation |
|---|---|---|
| **Range** | How far apart the fighters are; "good range" = where your moves work [Glossary] | Root-to-root distance compared with reach tiers (fists 4.5–5.5, swords 7.5–8.5, spears 10.5–11.5 studs from [[Hitboxes vs Hurtboxes and Reach]]) |
| **Poke** | A long, low-risk attack that occupies space and warns the opponent not to come closer [Glossary] | Max-range M1 or a safe skill with short recovery; Deepwoken zoning crits (First Light) [Wiki] |
| **Counter-poke** | Hitting the opponent's poke with your own [Glossary] | Longer-reach tier hits the shorter tier's extended hurtbox |
| **Whiff** | An attack that neither hits nor is blocked; sometimes thrown on purpose to fake or control space [Glossary] | Deepwoken **airswing**: a deliberate whiff to bait a parry [Wiki] |
| **Whiff punish** | Hitting someone in the recovery of a missed attack; possible on reaction with long recovery, otherwise by standing at the right range with good pokes [Glossary] | Recovery state + punish-counter bonus; extended hurtboxes for long moves |
| **Neutral** | The phase where nobody is hitting or blocking and each looks for a way in [Glossary] | JJS guides split matches into neutral and combo phases ([[Jujutsu Shenanigans Combat Breakdown]]) |
| **Pushback** | How far the attacker is pushed away on hit or block; an unsafe move can be "safe" if it pushes out of range [Glossary] | Our M1 knockback 2–4 studs and 4th-hit shove; pushback decides whether a −0.2 s move is really punishable |

## 2. The neutral loop

```
 Walk in / dash in ──beaten by──▶ Poke at max range
        ▲                              │
        │                         beaten by
  beats │                              ▼
 Wait at edge  ◀──beaten by── Whiff punish (step back, then hit the recovery)
```

Mordhau's community footwork guides describe the same loop with swords: stand just outside the enemy's reach, bait a swing, step back, then push in on the miss. Start an attack from out of range and feint it to catch someone who tries to punish the fake [Guide]. Mordhau also adds **drag and accel**: turning during a swing delays or speeds up when it lands, which turns spacing into a timing read [Guide]. And since Mordhau swings cost stamina only on a miss, whiffing is the expensive mistake [Guide]. That's a clean whiff penalty to borrow ([[Anti-Spam and Whiff Penalties]]).

## 3. Space under latency [Computed]

| Quantity | Formula | 50 ms each | 100 ms each | 150 ms each |
|---|---|---|---|---|
| Delay before the attacker sees the defender move | `a/2 + d/2 + I` (I = 0.1 s) | 0.15 s | 0.20 s | 0.25 s |
| Position error at walk speed 16 studs/s | speed × delay | 2.4 studs | 3.2 studs | 4.0 studs |
| Same at combat walk 12 studs/s (suggested) | | 1.8 | 2.4 | 3.0 |
| Distance a defender walks during a 0.22 s M1 startup | 16 × 0.22 | 3.5 studs | | |
| Dash distance (60–80 studs/s × 0.2–0.25 s) | | 14–18 studs | | |

Consequences:
1. **Tier spacing ≥ 3 studs.** [[Hitboxes vs Hurtboxes and Reach]] derives 2 studs from punish startup alone. Add the latency error and the practical minimum is about 3 studs at ordinary ping. Fists (5) → swords (8) → spears (11) passes; the old 5 → 7 → 9 ladder did not, and anything between the tiers doesn't add a real range.
2. **Walking back beats any M1 by pure spacing**, because 3.5 studs of retreat during startup exceeds most reach margins. It isn't a reaction (0.22 s is unreactable); it's a habit. That's healthy footsies, but only if the attacker has an answer: a **lunge or running attack** that covers the retreat (Deepwoken's running attack has extra range, stops in place and has more endlag [Wiki]), or a dash-in.
3. **Slow the combat walk** (12–14 studs/s while blocking or locked on; JJS slows blocking players [Wiki]) to shrink the fuzz, and **stop or slow the attacker during startup** so reach is consistent.
4. **Rewind gives the attacker the benefit of the doubt in space**, which is why "hit at max range while walking away" complaints exist. Keep the rewind cap (0.25 s) and the reach validation slack from [[Server Validation and Lag Compensation]]; don't widen boxes on top of rewind.

## 4. Whiff punish windows

| Kind | Requirement on the whiffing move's recovery | 100 ms | 150 ms | Who it's for |
|---|---|---|---|---|
| **Reaction punish** (see the whiff, then press) | `d + I + R + S` (+ travel) | 0.63 s | 0.68 s | Big skills, ultimates, whiffed grabs, whiffed counter stances |
| **Pre-emptive punish** (press into where it will whiff) | `S + travel + jitter` | ≈ 0.25–0.35 s | same | Heavies, running attacks, lunges |
| **Spatial punish** (hit the extended hurtbox) | Extended hurtbox live through recovery; a punisher in range of it | — | — | Long weapons (spears, scythes) |

`S` = punish startup (0.18 s fist M1), `R` = 0.25 s reaction, `I` = 0.1 s, travel = gap ÷ dash speed (6 studs at 70 studs/s ≈ 0.09 s) [Computed]. The whiffing move's recovery runs on the server clock from when its request arrived, so the whiffer's own one-way (`a/2`) is not in the sum; the punisher pays `d/2 + I` to see the whiff and `d/2` for the punish to arrive (same receive-time model as [[Ping and Parry Fairness]]). The earlier `a/2 + d + …` form gave 0.68 / 0.75 s.

Design consequences:
- **Grab whiff recovery 0.5–0.8 s (normal) and 0.8–1.2 s (command)** from [[Grab Escapes Techs and Edge Cases]] is in the reaction band. Good: a whiffed grab should be punishable on sight.
- **Counter stances** (JJS Manji Kick 0.6 s window, TSB counters) need whiff recovery ≥ 0.7 s so baiting them out pays ([[Move Roles and Counterplay]]).
- **Skills with "endlag on whiff"**: JJS gives most moves endlag precisely as a punish window, and notes some moves have endlag even on hit while others have none even on whiff or block [Wiki]. Put the rule per move in data.
- **Punish-counter bonus** (SF6: +20% damage, +4 frames hitstun when hitting recovery [Glossary]) makes whiff punishes feel earned. Flag it in the hit result.
- **Recovery state is checked at server time**, never rewound. Rewind decides *where* the target was, not *what state* it was in ([[Ping and Parry Fairness]]).

## 5. Footsies in the reference games

| Game | Main neutral tools | Whiff-punish tools | What it teaches us |
|---|---|---|---|
| **Deepwoken** | Weapon reach (wiki ranges dagger 6.5, sword 8, spear 9), running attack, chase attack, air counter vs climbers; zoning crits [Wiki] | Parry and roll on reads; airswing bait into the parry cooldown; roll-cancel ("spot dodge") then counter [Wiki] | Cheap whiffs make spacing a parry-baiting game; heavy commitments (running attack, uppercut whiff) are the punish targets |
| **TSB** | Dashes: forward, side (hook dash beside the target, then attack), back; counter dash (dash into a dash to end up behind) [Guide] | Counter skills; punishing dashes; wall combos after the 4th-hit shove near a wall [Guide] | Footsies is dash spacing; dash cooldowns are the "whiff" to punish |
| **JJS** | Side dash (about 17.5 studs, 2 s cooldown, [[Combat Movement Tech]]); big 8×8×8 M1 box; anti-run gives a chaser repeat side dashes on a fleeing target [Wiki] | Endlag after missed or blocked moves; blocked M1 double endlag [Wiki] | A huge M1 box shrinks melee footsies to almost nothing; spacing lives in skill ranges and dash cooldowns |
| **Mordhau** | Footwork at the edge of reach, drags and accels [Guide] | Step back and punish the miss; stamina cost only on miss [Guide] | The cleanest 3D melee footsies model to copy for weapons |

## 6. Rules for your game

1. **Reach tiers ≥ 3 studs apart**; each class's best range is distinct ([[Hitboxes vs Hurtboxes and Reach]]).
2. **Every poke is safe on block but punishable on whiff in space** (extended hurtbox for tier 3) **or in time** (recovery ≥ 0.3 s for pre-emptive punishes).
3. **Reaction-punishable moves get ≥ 0.7 s of whiff recovery**, and a tell that the move missed (the attacker stumbles or overextends).
4. **Answer to walking back:** one lunge, running attack or dash-attack per kit, with more endlag than a normal M1.
5. **Slow combat walk and attacker movement during startup** so spacing is readable under latency.
6. **Decide the airswing question.** If whiffed M1s should not be a free feint, add 0.05–0.1 s whiff recovery to M1s (not to hits or blocks) ([[Anti-Spam and Whiff Penalties]]).
7. **Dash cooldowns are visible** (HUD or VFX), because punishing a spent dash is the battlegrounds version of a whiff punish ([[Combat Movement Tech]]).

## Common mistakes

- Reach tiers 1 to 1.5 studs apart that feel the same at real ping.
- Wide boxes added on top of rewind, so max-range hits connect from visibly far away.
- "Punish on reaction" design with M1-sized recovery.
- Rewinding the target's state (recovery or startup) along with its position.
- No answer to walking back, so neutral becomes a backpedal stand-off.
- A huge default M1 box (JJS-style) in a game that wants weapon spacing.

## Checklist

- [ ] Reach tiers ≥ 3 studs apart; combat walk speed decided (12–14 suggested).
- [ ] Each move tagged: reaction-punishable (≥ 0.7 s whiff recovery), pre-emptive only, or spatial (extended hurtbox).
- [ ] Punish-counter bonus and VFX on hits into recovery.
- [ ] One anti-backpedal tool per kit.
- [ ] Whiff penalty for M1s decided (airswing allowed or not).
- [ ] Spaced whiff-punish test at 50, 150 and 250 ms on [[Training Dummies for Combat Testing]].

## Sources

- [Infil: The Fighting Game Glossary](https://glossary.infil.net/) (Footsies, Poke, Whiff, Whiff Punish, Neutral, Range, Pushback, Punish Counter)
- Mordhau community guides: [gameplay.tips Footwork and Perk-Free Dodging](https://gameplay.tips/guides/6305-mordhau.html) · [SegmentNext: Drag and Accel](https://segmentnext.com/mordhau-drag-and-accel-guide) · [Magic Game World: Rules of Survival](https://www.magicgameworld.com/?p=33307) · [Magic Game World: Weapon Stats](https://magicgameworld.com/?p=33443) (stamina only on miss) · [Aleforge tips](https://aleforge-homepage.pages.dev/blog/tips-for-playing-mordhau) (early-era, may be dated)
- [Deepwoken wiki: Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) and [Terminology (game)](https://deepwoken.fandom.com/wiki/Terminology_(game)) via MediaWiki API
- [JJS wiki: Template:CombatTabs](https://jujutsu-shenanigans.fandom.com/wiki/Template:CombatTabs) and [Template:MechanicsTabs](https://jujutsu-shenanigans.fandom.com/wiki/Template:MechanicsTabs) via MediaWiki API
- [TSB community wiki: Fun Facts and Tips](https://strongest-battlegrounds-roblox.fandom.com/wiki/Fun_Facts_and_Tips_about_Strongest_Battlegrounds) (hook dash) · [games.gg TSB combat guide](https://games.gg/roblox/guides/the-strongest-battlegrounds-combat-guide/)

Related: [[Offense Theory for 3D Melee]] · [[Frame Advantage and Pressure in Roblox Combat]] · [[Hitboxes vs Hurtboxes and Reach]] · [[Combat Movement Tech]] · [[Movement in Deepwoken TSB and JJS]] · [[Combat Systems MOC]]
