---
tags: [combat-animation, weapons, weapon-classes, balance, deepwoken, tsb, jjs, r6, reference-table]
source_confidence: medium (Deepwoken stats are documented on the community wiki and may change with patches; frame targets are rule of thumb; TSB and JJS style notes are community videos)
updated: 2026-11-05
---
# Weapon Classes Overview

> [!tldr]
> - A weapon class is a **trade on four axes: speed, damage, reach and posture damage**. Pick one or two strengths per class and make the rest a weakness the opponent can see and use.
> - Deepwoken splits weapons into **Light, Medium and Heavy**, and each class scales with its matching attribute (LHT, MED, HVY). Wiki stats show the trade clearly: a dagger swings at **1.2x** with range 6 and posture 4, a sword at **1x** with range 8 and posture 5, a greatsword at **0.8x** with range 9 and posture 9 plus 0.1 s of extra endlag (documented, community wiki).
> - Class identity has to show in the **animation first**: wind-up length, arc size, how much of the body moves, and the stance. The numbers only confirm what the motion already promises.
> - Battlegrounds games (TSB, JJS) mostly **standardise M1s** and put the differences in kits. Deepwoken puts the differences in the weapon itself. A Deepwoken-style game needs real per-class M1 timing, reach and posture values.
> - Each class has its own note: [[Fists and Martial Arts]], [[Swords and Katanas]], [[Greatswords and Heavy Weapons]], [[Daggers and Dual-wield]], [[Spears Polearms and Scythes]]. Rigging is in [[Weapon Rigging on R6]], and VFX in [[Weapon Trails and Impact VFX by Class]].

Revised 2026-11-05: reach column moved to tiers at least 3 studs apart (close 4.5–5.5, mid 7.5–8.5, long 10.5–11.5; greatswords and scythes now share the mid band), found by [[Spacing Footsies and Whiff Punishing]]; fists and sword link gaps changed to 18/20 f and 19/24 f so blocked links are clearly traps or gaps, found by [[Frame Advantage and Pressure in Roblox Combat]].
Revised 2026-11-05: dagger, scythe and greatsword link gaps set to 15/23 f, 30/33 f and 39 f with blockstun 0.15 / 0.24 / 0.35 s, so each blocked link is clearly a trap or a gap; the missing blockstun data was flagged by [[Frame Advantage and Pressure in Roblox Combat]].
Revised 2026-11-05: the M1 startup column is now the hit frame and starts at 11 f (0.18 s, the `FastestM1Startup` in [[Combat Balancing Numbers]]): fists 11–13, daggers 11, swords 12–15, spears 11–14 (were 5–8, 4–7, 8–12 and 9–14). Spear link gaps set to 27 f / 30 f with 0.20 s blockstun.
Revised 2026-11-05: punish test now states the vault margin (≤ −0.23 s on the last active frame) from [[Combat Balancing Numbers]].
Revised 2026-11-05: startup column now lists the finisher hit frame too (fists 18, daggers 12, swords 18, spears 17, scythe spin 20 / 26, greatswords 24); dagger reach 4.5 to 5 → **4.5 to 5.5** (the tier; links 5.0, finisher 5.5); damage column gets the per-hit numbers from the M1 string budget in [[Combat Balancing Numbers]] (scythe Mid to high → Low to mid: its job is control). Conflicts 11–13 in [[Weapon Movesets - Full Data]].
Revised 2026-11-05: worked-example contact frames quoted as 11 / 11 / 18 (changed from 11 / 12 / 16 in [[Styl Worked Example - 3-Hit R6 M1 Chain]]).
Revised 2026-11-05: sword link gap 19 → **20 f**. minGap stays 0.32 s ([[M1 Combo System]]); 0.32 × 60 = 19.2 f, and a frame column always rounds up to the first frame at or after the data time, so `CanChain` sits on f20. The same rule makes the fists' 0.34 s finisher gap **21 f** (20.4 f; was written 20). The sword data rows hit at 0.22 s = f14 ([[Weapon Movesets - Full Data]], inconsistency 1 in [[Styl Weapon Recipe Book]]).

Labels: **Documented** (wiki or docs) · **Measured** · **Rule of thumb** · **Unverified**. Frames are at 60 fps.

## 1. The master comparison (rule of thumb for an R6 Deepwoken-style game)

| Class | M1 startup, hit frame (f): links; finisher | Active (f) | Link gap (f) | Reach (hitbox depth, studs) | Damage per hit (% HP: links; finisher) | Posture per hit | Signature |
|---|---|---|---|---|---|---|---|
| Fists / martial arts | 11 to 13; finisher 18 | 2 to 3 | 18; 21 into the finisher | 4.5 to 5.5 (tier 1) | Low (2.5–3; 4) | Low to mid | Hard to read, almost no endlag, grabs and kicks |
| Daggers / dual-wield | 11 (the floor); finisher 12 | 2 | 15; 23 into the finisher | 4.5 to 5.5 (tier 1; links 5.0, finisher 5.5) | Lowest (2; 3) | Lowest | Fastest strings, bleed, gets inside reach |
| Swords / katanas | 12 to 15 (data rows: 14); finisher 18 | 3 to 4 | 20; 24 into the finisher | 7.5 to 8.5 (tier 2) | Mid (2.5–3; 4.5) | Mid | All-rounder, strong crit, clean arcs |
| Spears / polearms | 11 to 14; finisher 17 | 3 to 5 (thrust) | 27; 30 into the finisher | 10.5 to 11.5, narrow (tier 3) | Mid (3; 4) | Mid | Reach, lunges, weak up close |
| Scythes | 12 to 18; spin finisher 20 (+26) | 4 to 6 | 30; 33 into the finisher | 7.5 to 8.5, wide arc (tier 2) | Low to mid (2.5; spin 1.5 + 2.5) | Mid | Wide sweeps, hooks and pulls |
| Greatswords / heavy | 14 to 22; finisher 24 | 4 to 6 | 39 on every link | 7.5 to 8.5, wide (tier 2) | High (3.5; 5) | Highest | Breaks guards, hyperarmor, slow and punishable |

Reach tiers sit **at least 3 studs apart** (close 4.5–5.5, mid 7.5–8.5, long 10.5–11.5; [[Hitboxes vs Hurtboxes and Reach]]). Closer tiers feel the same at real ping ([[Spacing Footsies and Whiff Punishing]]), so greatswords and scythes share the sword band and win on width, posture and armor instead. The fists and sword link gaps are the animation-side view of [[M1 Combo System]]: fists 18 f (0.30 s) between links and 20 f into the finisher, swords 19 f and 24 f, so blocked links are clearly a trap or clearly a gap. Daggers (blockstun 0.15 s): 15 f trap links (blocked gap 0.10 s) and 23 f into the finisher (gap 0.25 s). Greatswords (blockstun 0.35 s, 39 f) and scythes (blockstun 0.24 s, 30 f and 33 f into the spin) leave a clear gap on every blocked link (0.30 / 0.40 s and 0.26 / 0.41 s): their strings give the defender a turn, paid back by width, posture and armor. Spears (blockstun 0.20 s, 27 f and 30 f into the finisher) also leave a clear gap on every blocked link (0.25 / 0.38 s): the long reach tier pays on block. Full rows: [[Combat Balancing Numbers]].

**The startup column is the hit frame**, for links and, after the semicolon, for the finisher (finishers are slower on purpose and are exempt from the link rules; frames match [[Weapon Movesets - Full Data]]). It counts up to the first active frame (inclusive convention, [[Combat Animation Timing]]) and starts at **11 f = 0.183 s**, the first frame at or after the 0.18 s `FastestM1Startup` the balance checks use. Daggers sit on that floor and get their speed from the 15 f link gap, not from a faster hit. Fists (0.18–0.22 s), swords (0.20–0.25 s) and spears (0.20 s links) match the server hit times in [[M1 Combo System]]. The wind-up can still pop on frame 1, but the contact frame and the `Hit` marker go no earlier than 11 f ([[Styl Worked Example - 3-Hit R6 M1 Chain]] uses 11, 11 and 18).

How to use it: pick the class row, write per-move numbers into your move data, then check every chain with the combo rule in [[Combat Animation Timing]] (victim stun longer than the link gap plus a latency margin).

## 2. Deepwoken's weapon system (documented, community wiki, checked 2026-11-04)

### Classes, types and scaling
- Every weapon is **Light, Medium or Heavy**. Each class has a matching weapon attribute (LHT, MED, HVY). You train it by landing hits or parrying with that class, and your investment raises the bonus damage from the weapon's scaling.
- **Light:** daggers, fists (cestus), rapiers, pistols. **Medium:** swords, clubs, spears, staves, rifles, twinblades, bows. **Heavy:** greataxes, greatswords, greathammers, greatcannons.
- Weapons usually scale off the attribute needed to wield them, but some scale off other attributes, including attunements (elemental stats), and some scale off two at once.
- **Quality stars** (up to 3): each star adds +2 % damage, +5 % penetration or +4 % weight (posture). That small random spread gives players a reason to keep farming without breaking the class balance.

### Stat vocabulary worth copying

| Stat | Meaning | Why it is a good design lever |
|---|---|---|
| Base damage | Damage with no scaling investment | Sets the class floor |
| Scaling | Damage gained from attribute points (shown per attribute, e.g. "MED: 2.5"; the exact formula is not on the page) | Lets one weapon type serve early and late game |
| Weight | **Posture damage** dealt. Two-handed stance adds 10 % | Decouples guard pressure from HP damage |
| Penetration | % of armour ignored (caps at 50 % unless a talent lifts it) | Gives armour a counter without new systems |
| Chip | % of damage that goes through block (not on guard breaks) | Rewards pressure on turtles |
| Range | Horizontal reach, not counted in studs; range type is **Sweep** or **Lunge** | Lunge weapons (spear, rapier) step in on M1 |
| Swing speed | M1 speed relative to the default sword (1x) | One multiplier tunes a whole class |
| Endlag | Extra self-stun after M1s on some weapons (heavies list 0.1 s) | The punish window, as data |

### Base-weapon samples (documented, wiki infoboxes)

| Weapon | Class / type | Damage | Weight (posture) | Range | Range type | Swing speed | Listed attack duration | Extra endlag |
|---|---|---|---|---|---|---|---|---|
| Iron Cestus | Light / fist | 13.5 blunt | 5 | 6 | Sweep | 1.11x | 0.5 s (30 f) | none listed |
| Central Dirk | Light / dagger | 16 slash | 4 | 6.5 | Sweep | 1.2x | 0.5 s (30 f) | none listed |
| Apprentice Rapier | Light / rapier | 13 slash | 4 | 8 | Lunge | 1.06x | 0.6 s (36 f) | none listed |
| Sword (starter) | Medium / sword | 18 slash | 5 | 8 | Sweep | 1x | 0.6 s (36 f) | none listed |
| Katana | Medium / sword | 18 slash | 5 | 8 | Sweep | 1x | 0.6 s (36 f) | none listed |
| Iron Spear | Medium / spear | 17 slash, 10 % pen | 5 | 9 | Lunge | 0.9x | 0.7 s (42 f) | none listed |
| Iron Twinblade | Medium / twinblade | 15 slash, 30 % chip | 4 | 7 | Sweep | 1x | 0.6 s (36 f) | none listed |
| Battleaxe | Heavy / greataxe | 20 slash | 6 | 8 | Sweep | 0.83x | 0.9 s (54 f) | 0.1 s (6 f) |
| Darksteel Greatsword | Heavy / greatsword | 26 slash | 9 | 9 | Sweep | 0.8x | 0.9 s (54 f) | 0.1 s (6 f) |
| Great Maul | Heavy / greathammer | 25 blunt, 10 % chip | 10 | 9 | Sweep | 0.85x | 0.9 s (54 f) | 0.1 s (6 f) |

Read across the table. Light trades about 25 to 35 % of the damage and half the posture for 10 to 20 % more swing speed and less reach. Heavy trades 20 % swing speed and extra endlag for about 45 % more damage and nearly double the posture. Medium is the 1x reference everything else is tuned against.

### Stances (documented)
- Light weapons are locked to one-handed. Fists swap **fighting styles** instead of stances (8 s cooldown), and each style changes the animations and the critical.
- Most medium weapons swap freely between one-handed (allows an offhand: shield, gun or side dagger) and two-handed (**+10 % posture damage**).
- Heavy weapons are locked two-handed until 40 HVY investment.
- Heavy classes take **−15 % damage on aerial attacks**, and after a parry their next light attack gains **hyperarmor**.
- **Dual wield** counts as one-handed for posture (no 2H bonus) but blocks offhands like 2H.

### How top players describe each class (SpidersDW video, community opinion, patch-dependent)
- **Dagger:** fastest swing in the game. Stay glued to the opponent because the range is short. A 0.5 range nerf was noticeable in fights.
- **Fist:** strong because the animations are **hard to read** (no visible weapon) and there is **almost no endlag**, so hitstun combos flow.
- **Rapier:** defined by its critical, a flurry of light hits that each do full damage.
- **Sword:** balanced. You can't be as aggressive as with light weapons or you get punished for the slower swing.
- **Spear:** can be played passive (range) or aggressive (the two-part critical and the hitbox).
- **Heavies:** big range and very strong uppercuts. Greathammers have the highest weight and are played aggressively with feints to break guards.

## 3. How TSB and JJS differentiate by fighting style (community videos, unverified)

Battlegrounds games standardise most mechanics. One JJS analyst points out that normal attacks are **not** slowed down like a fighting-game grappler, or shortened like a fighting-game rushdown, so identity lives in the kit and in mobility.

| Game | Character (style) | What makes it play differently |
|---|---|---|
| TSB | Strongest Hero (fists) | All basics, close range, no mobility or range tools |
| TSB | Hero Hunter (martial arts) | Grab-based kit, heals on finishers, close range only |
| TSB | Martial Artist (martial arts) | Very fast M1 swing rate, long-reach kick |
| TSB | Blade Master (sword) | Has a counter. Moves are **slow and telegraphed**, so it is easy to counter |
| TSB | Brutal Demon (bat) | **Slowest M1 swing rate** in the game; mixed range kit |
| TSB | Deadly Ninja (ninja tools) | Almost all moves ranged; weak up close |
| JJS | Mahito (stance character) | Swaps **blade / fist / club** modes: fast pressure with low damage, average everything, or slow, interruptible, high damage. This is the whole weapon triangle inside one character |
| JJS | Mei Mei (axe) | Bruiser: hits extremely hard, punishable on block, little mobility |
| JJS | Yuta (katana) | Rushdown with a punish slash for reckless players |

Lesson: even when M1 timing is shared, the **weapon fantasy** is sold by swing rate, telegraph length and which defensive answer beats it. A Deepwoken-style game can go further, because its M1s are allowed to differ.

## 4. Design rules that hold across games

1. **Simple to use, deep to master** (a Monster Hunter weapon-design rule). Every class needs one easy job (the M1 string) and one skill expression (dagger bleed timing, spear spacing, greatsword hyperarmor trades).
2. **Each class must feel like a different character**, not a re-skin. If two classes share timing, reach and answer, merge them.
3. **Design the class, not one weapon.** Leave room for themed variants (element, enchant, legendary crit) on top of the class's motion.
4. **Every attack type tells the defender which answer to use.** Sekiro asks for deflect, dodge, jump or a counter depending on the attack's body language. Thrusts, sweeps and overheads should read differently from frame 1 to 6.
5. **Weight is delay plus effort.** A heavier object takes longer to get moving, and the whole body (back, then shoulders, then arms) has to drive it. Strength shows in how quickly the character overcomes that delay.

## 5. Balance checks per class

- **Damage per second vs posture per second.** Light classes should win HP DPS against an open target. Heavy classes should win posture per second against a blocker. If one class wins both, it is the meta.
- **Punish test:** every heavy M1 and critical must be minus on block by at least the fastest M1 startup plus 0.05 s (≤ −0.23 s), checked on the last active frame (see the automated check in [[Combat Balancing Numbers]]).
- **Reach vs speed:** the spear's reach must cost it something up close (a slower recovery, or a dead zone near the shaft).
- **Telegraph floor:** anything that guard-breaks or is reactable needs 24 f or more of readable wind-up ([[Combat Animation Timing]]).
- **Latency:** fast classes (dagger, fist) are the first to break at 150 ms ping. Test their chains with the latency matrix.

## Common mistakes

- Balancing on damage only and forgetting posture, so heavies are just slow swords.
- Giving the fast class the long hitbox as well (the "best at everything" dagger).
- Classes that differ in numbers but share animations, so players can't read what's coming.
- Copying Deepwoken wiki numbers as exact. They are patch-dependent, and "range" is not in studs.
- Shared M1 timing for every class in a game whose fantasy is weapon mastery.

## Checklist

- [ ] Every class has one or two named strengths and a visible weakness.
- [ ] Per-class startup, active, link gap, reach, damage, posture, chip and endlag in data.
- [ ] Two-handed or stance modifiers defined (posture +10 % style).
- [ ] Each attack type (thrust, sweep, overhead, grab) maps to a defensive answer.
- [ ] Class DPS and posture-per-second compared in a sheet.
- [ ] Chains tested at 50, 150 and 250 ms.

## Related
See also: [[Weapon Movesets - Full Data]] (every class's M1 chain, heavy, critical, running and aerial attack as validated move data rows).

[[Combat Animation MOC]] · [[Ranged Weapons in Melee Games]] · [[Shields and Off-hand Weapons]] · [[Weapon Swing Arcs]] · [[M1 Combo Chains]] · [[Heavy and Critical Attacks]] · [[Combat Idle and Stances]] · [[Combat Balancing Numbers]] · [[Hitbox Design]] · [[Deepwoken Mechanics Reference]] · [[Deepwoken Combat Breakdown]] · [[Jujutsu Shenanigans Combat Breakdown]] · [[The Strongest Battlegrounds Combat Breakdown]] · [[Block Parry and Posture]]

## Sources
- Deepwoken Wiki, Weapons (classes, stances, terminology, quality stars): https://deepwoken.fandom.com/wiki/Weapons
- Deepwoken Wiki, Attributes (weapon attributes and training): https://deepwoken.fandom.com/wiki/Attributes
- Deepwoken Wiki infoboxes: [Sword](https://deepwoken.fandom.com/wiki/Sword), [Katana](https://deepwoken.fandom.com/wiki/Katana), [Iron Spear](https://deepwoken.fandom.com/wiki/Spear), [Central Dirk](https://deepwoken.fandom.com/wiki/Central_Dirk), [Iron Cestus](https://deepwoken.fandom.com/wiki/Iron_Cestus), [Apprentice Rapier](https://deepwoken.fandom.com/wiki/Apprentice_Rapier), [Iron Twinblade](https://deepwoken.fandom.com/wiki/Iron_Twinblade), [Battleaxe](https://deepwoken.fandom.com/wiki/Battleaxe), [Darksteel Greatsword](https://deepwoken.fandom.com/wiki/Darksteel_Greatsword), [Great Maul](https://deepwoken.fandom.com/wiki/Great_Maul), [Greatswords](https://deepwoken.fandom.com/wiki/Greatswords), [Fists](https://deepwoken.fandom.com/wiki/Fists)
- SpidersDW, "How to EFFECTIVELY use every weapon class in six minutes! | Deepwoken Tips": https://www.youtube.com/watch?v=qEv_LVPkY5k
- "Classifying EVERY Jujutsu Shenanigans Character!": https://www.youtube.com/watch?v=OwgeoTi6l_o
- "Every Strongest Battlegrounds Character and their Weaknesses": https://www.youtube.com/watch?v=B3JeKLbSHrg
- "What makes a good monster hunter weapon?": https://www.youtube.com/watch?v=eWjrQi2Ui-M
- "How Sekiro Elevates Combat // Game Analysis": https://www.youtube.com/watch?v=ExKbZMRLG50
- "Animating HEAVY Weight (Objects, Punches, Throwing)": https://www.youtube.com/watch?v=ZYKAMCZq2UI
- LihFolk Vault V2: "Weapon and Combat Animation" (weapon classes as data), "Time-to-Kill Math and a Weapon Balance Sheet"
