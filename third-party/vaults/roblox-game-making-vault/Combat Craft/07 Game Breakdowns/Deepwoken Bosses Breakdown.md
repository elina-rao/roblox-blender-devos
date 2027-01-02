---
tags: [breakdown, deepwoken, bosses, pve, npc, telegraph, phases, posture, scaling, duke-erisia, primadon, ferryman, chaser, enforcer]
source_confidence: medium-low (all boss facts from the Deepwoken Fandom wiki through the MediaWiki API, read 2026-11-05; community-written, not frame-measured, and the game changes often; answer counts computed from the wiki's attack tags; no footage watched this pass)
updated: 2026-11-05
---
# Deepwoken Bosses Breakdown

> [!tldr]
> - Deepwoken bosses reuse the **player combat language**: the same parry, block, dodge and posture rules, and the same answer glyphs (dodge, jump, duck, guardbreak) and sharp sound cues. The wiki tags every boss move with its allowed answers and a **1 to 3 star danger rating**. Players who learn PvP can read bosses, and the reverse.
> - Each boss has **one signature idea**. **Duke Erisia**: a parry shield you have to break, then an answer quiz after a trigger move (only 4 of his 11 attacks accept a parry). **Primadon**: a 25 m ape whose moves are told by limb and side, with one Enrage at 50%. **Ferryman**: a rhythm fight of loud cues, spin-signalled openings, parry chains that earn openings, and an anti-greed teleport. **Chaser**: a caster whose vulnerability comes from breaking arena objects. **Enforcer** (mini-boss): low stats, but it feints, blocks and parries like a player.
> - **Bosses carry talents and passives** that bend the rules: Duke is immune to instant guard breaks and drops instantly if carried, the Enforcer has permanent hyperarmour, all bosses resist move-disabling statuses, and the Ferryman kills outright at 0 HP.
> - **Scaling varies wildly.** Duke 15k HP per player; Chaser 25k + 2.5k per player; Ferryman 30k + 22.5k per player plus speed and damage scaling, so the wiki recommends soloing him. Contribution gates (Primadon 20%, Chaser 35%) decide who gets rewards.
> - **Take:** shared answer language, signature mechanic per boss, signalled openings, arena-driven phases, per-player adds. **Leave:** silence as a tell, hidden instant-death rules, per-player speed and damage scaling, and the arena bugs the wiki lists (instant casts under pipes, pulls into the void, hitting through walls).

Labels: **[Wiki]** Deepwoken Fandom wiki · **[Computed]** our count from the wiki's attack tags · **[Ours]** our reading. The wiki's "AttackTags" use `parry.y/n`, `block.y/n`, `dodge.y/n` and extra tags (`jump`, `crouch`, `ragdoll`, `grab`, `autogrip`, `teleport`, `summon`, `counter`).

Related: [[Deepwoken Combat Breakdown]] · [[Deepwoken Mechanics Reference]] · [[Deepwoken Mantra VFX Language]] · [[Deepwoken Combat Audio and UI Cues]] · [[Boss Combat Design]] · [[Boss Telegraphs and Fairness]] · [[Multiplayer Boss Scaling and Aggro]].

## 1. What makes something a boss in Deepwoken

The wiki defines a boss by whether it counts toward the Chain of Perfection echo. Bosses usually also have [Wiki]:
- a unique summon or a fixed spawn;
- unique end-game drops, Resonance progress, Knowledge and relic materials;
- a **unique health bar**;
- a **wider camera zoom-out while you're in their combat tag**.

Tiers: story bosses (Pathfinder and Vow of Iron), **world bosses** that may need several players, temporary event bosses with gimmicks, and **mini-bosses** that meet most criteria (the Enforcer, Aska and others) [Wiki].

## 2. Snapshot

| Boss | HP and scaling | Phases | Signature mechanic | Parryable attacks [Computed] | Finisher |
|---|---|---|---|---|---|
| **Duke Erisia** | 15,000 per player; shield 5,000 to 10,000 per player | Shield → hand-to-hand | Parry-everything wind shield; answer quiz after Strong Left; counter stance; servants as health packs | **4 of 11** (36%) | Wind moves kill instantly when you're low; a pin-and-bash execute |
| **Primadon** | 40,000 fixed | Normal → Enrage at 50% | Giant with limb-coded moves; Enrage (red mist, faster attacks) | **5 of 7** (71%) | Double stomp execution |
| **Ferryman** | 30,000 + 22,500 per player, plus speed, damage and mantra potency per player | Two | Spin-signalled openings, parry chains earn openings, Displacement anti-greed teleport | **3 of 3** (100%) | None needed: 0 HP = death |
| **Chaser** | 25,000 + 2,500 per player | Three | Break the blood jars to knock him down; he heals after each vulnerable state | **5 of 8** (63%) | Nearly every move executes |
| **Enforcer** (mini) | 3,600 to 4,100 by variant (much higher for corrupted ones) | One | Feints, blocks and parries like a player; permanent hyperarmour; Space Pull on runners | **4 of 5** (80%) | Headsplitter execute |

The parryable share is our count of attack rows (summons and feints excluded). It shows each boss's identity: the Ferryman is a pure parry-rhythm test, and Duke is a "which answer?" test.

## 3. Duke Erisia

**Structure** [Wiki]
- **Phase 1, Tempest Shield:** a Galebreathe shield **instantly parries all attacks and mantras**. Players break it by landing hits; it holds 15k per player. Vents are parried while it's up. He is most aggressive here, which is hardest on solo players.
- **Phase 2, hand-to-hand:** the shield drops. He lets himself be hit for a while, then **blocks often**. He adds **Shields of Erisia** (a counter stance that reflects any hit, at any range, with heavy damage and a ragdoll; he laughs when it triggers) and **Mindless Servants** teleported to players (3 per player, up to the 10 pods).
- **Rhythm:** about 3 regular mantras, then Strong Left (sometimes chained up to 3 times), then about 3 Stonelife golem-arm attacks, repeating. **Stonelife attacks only follow Strong Left.**

**The answer quiz** [Wiki + Computed]

| Move | Answer |
|---|---|
| Strong Left (charge, teleport, punch) | Parry, block or dodge |
| Stonelife Quake (golem arm smash) | **Jump** only |
| Stonelife Jab (wind rush, punch) | **Dodge** only |
| Stonelife Sweep (right hook) | **Block** or crouch |
| Wind Slicer | **Crouch** |
| Tempest Kick (three gusts from the air) | **Jump** |
| Binding Tempest (homing air balls that grab) | Parry, block or dodge |
| Aero Spear (guardbreak glyph) | Parry or dodge |
| Gale Stomp (dodge glyph) | Block or dodge |
| Cyclone Bomb (large AoE, more likely after big damage, usually below half HP) | Any |
| Shields of Erisia | **Don't attack** |

**Readability notes** [Wiki]
- Standing still means a mantra is coming, which gives a window for up to 3 safe hits with a medium or heavy weapon.
- His mantras have low wind-ups, and Strong Left especially is hard to read.
- Binding Tempest vs Aero Spear: both start with him rising. Binding Tempest is told by **no sound while rising** and a longer cast; Aero Spear has an audio cue and a fast cast.
- Guard-break immunity plays a **unique white deflect effect and sound**, so players learn why their guard break failed.
- Posture pool is low; heavy weapons (Enforcer axe or hammer) break him in phase 2.

**Rule-benders (boss talents)** [Wiki]: Impervious Slumber (hitting him while knocked doesn't reset his knock timer; he can't be carried), Shield Breaker (his blunt damage does full posture damage to shields), Air Pressure (after dodging or being blocked, his next dash is a Gale Dash), Showstopper (rolling through his physical attacks makes him stomp, dazing everyone nearby), Brassneck (20% damage resistance for 15 s after he knocks someone), Collapsed Lung (no Vent for 8 s after he block-breaks you).

**Lessons** [Ours]
- A **trigger move that opens a quiz** is a great teaching structure: players know a question is coming and must read which one.
- **A phase 1 wall** (the shield) makes the opening about sustained offence. Phase 2 flips it to posture pressure against a blocking boss.
- **Talents that punish one dominant habit** (rolling through attacks, shield turtling, carrying) are a cheap way to keep players honest.
- Weak spots: silence as a tell, a 36% parry share that makes him feel unlike the rest of the game, and servants that "may not be summoned at all" (the wiki warns about this in capitals). A safety valve that doesn't always appear isn't a safety valve.

## 4. Primadon

**Structure** [Wiki]: summoned at a bonfire with monster drop offerings; 3-minute respawn, account-wide for the summoner and anyone who damaged it. One threshold: **Enrage below 50%** (chest-beat, insanity on nearby players, red mist, much faster attacks for the rest of the fight; the wiki says it leaves room for about one hit between attacks).

| Move | Limb | Answer |
|---|---|---|
| Stomp | Right foot, once | Parry or dodge (not block) |
| Trample | Left foot, three quick stomps | Parry or dodge |
| Punch | Left arm; only at players in front and away from its legs | Any |
| Kick (dodge glyph) | Right leg; wall impact dazes; swat variant if the target is above its waist | Dodge (parry only with the Force Your Way talent) |
| Grab (dodge glyph) | Right arm; crouches first; only at players in front | Block or dodge, never parry |
| Rock Throw (dodge glyph) | Right arm, 3 rocks | Any (very hard to parry) |
| Disengage | Jumps back, throws 1 rock | Any |

Passives: lifesteal resistance and 25% physical damage resistance. Trivia worth noting: you can kill it with about 80 parries using a talent that makes parries deal damage [Wiki].

**Lessons** [Ours]
- **Limb and side as the tell** scale to any size. Name every boss move by limb in your move sheet.
- **Position-filtered moves** (in front vs at the legs, above vs below the waist) make the arena position part of the read.
- **One threshold with one visual and one variable** (attack speed) is the simplest good phase change. Re-check telegraph floors after the speed-up ([[Boss Telegraphs and Fairness]] section 2.3).
- The **swat variant** is fast and nearly unreadable. That's acceptable only because it targets a height exploit.

## 5. The Ferryman

**Structure** [Wiki]: summoned by lighting 4 campfires in a ritual circle; everyone in the ring is teleported to an instanced arena (not combat-tagged players). The wiki says he scales greatly with player count, recommends fighting him alone, and calls him easy solo for repeat players.

| Move | What it does | Answer and boss rule |
|---|---|---|
| Displacement | Teleports to one of 6 fixed spots, un-staggering himself, then attacks. Used if you're still close when the opening ends; never lands next to you; phase 2 adds a pulse | The anti-greed rule |
| Lightning Clones (phase 1) | Summons 4 clones that run in and slash; gives an opening while summoning | Kill or defend; ranged mantras don't trigger Displacement |
| Lightning Strike | Spins (long opening), rains bolts that target your area and movement (only in front of a moving player) | Move sideways or back, or hit him: **hitstun on him cancels the strike damage**. Parrying one bolt auto-parries the following ones that hit you |
| Lightning Assault | Teleports in front 3 times (your facing side, then left, then right) | Parry; boss auto-parry rules carry later links. **Two quick parries earn an extra opening.** Always the first move of the fight |
| Grand Volley (phase 2) | 4 slow purple javelins at every player; near-instant guard break | Run anywhere but toward him; **four parries earn an opening** (multiple players parrying count) |

Talents: Inverse Chain (each hit makes him take more damage; the wiki says it currently doesn't work), Electrify interactions, and Resilience (immune to move-disabling statuses, like every boss) [Wiki].

**Readability notes** [Wiki]: "incredibly" loud and telegraphed moves, so turning the volume up helps; openings almost always marked with a **spin**, their length varying by move; phase 2 is faster but gives **longer** openings, and the wiki calls it easier once the parry timing is learned.

**Lessons** [Ours]
- **Openings get their own tell** (the spin), and **overstaying is punished by a visible rule** (Displacement).
- **Defence earns offence**: parry chains open the boss, which ties the boss to the game's core skill.
- **Aggression as an answer**: hitting him mid-cast cancels the strike. That suits a pressure game, but give heavy weapons a way in too. The wiki notes some can't keep him stunned.
- **Leave**: per-player speed, damage and potency scaling that makes groups worse; and instant death at 0 HP, which needs to be shown upfront.

## 6. Chaser

**Structure** [Wiki]: a humanoid boss who never melees; he casts blood mantras channelled through jars around the cathedral.
- **Phase 1:** random regular attacks. Players break the currently linked jars (marked by a trail to Chaser or by their light). When a cycle's jars are broken he collapses and can be hit, then heals about 1,250 HP with Transfusion.
- **At 80% HP** he collapses the ceiling, using Stalactite Fall one last time. The fallen stalactites stay for about 10 minutes, and the move is gone for the rest of the fight.
- **Phase 2:** no jars left, so no healing. Adds **Blood Frenzy**: a laugh in mid-air and a **red highlight**, then 1 to 4 chained casts; it costs him 250 HP. He goes down after about 4 attacks, for longer than in phase 1.
- **Phase 3 (under about 6,000 HP):** Last Resort makes the whole arena a damage zone except the circle under him. Body Slams push players out of that circle, with a scripted slam-attack-slam-slam pattern, and he dies on his own at the end.

Answers [Wiki]: Triple Blood Appendage (any; parry it, since blocking all three costs lots of posture), **Powerful Blood Appendage** (dodge glyph plus the **unparriable sound cue**; block or dodge; pulls and grabs), Burning Blood Explosion (any; faster, low posture), Miasma Blast (jump; the wiki notes it's currently purely visual because of a bug), Stalactite Fall (any), Sanguine Repulsion (any; a vent-like push after he gets up), Last Resort (block or dodge), Body Slam (any).

Rewards: 2 Knowledge on first kill, 1 per kill at ≥ 35% contribution, and +1 for a solo kill [Wiki].

**Lessons** [Ours]
- **The arena is the health bar**: breaking objects to open the boss turns a caster fight into a movement and target-priority fight.
- **A permanent arena change mid-fight** (ceiling collapse) is a strong phase marker and removes a move cleanly.
- **Desperation phase with one safe spot** plus a push-out move is a readable set piece. Keep its pattern scripted, as Chaser's is.
- **Leave**: nearly every move executing, and a bugged move that shows a jump glyph but does nothing (cue drift breaks trust).

## 7. Enforcer (mini-boss)

[Wiki] Low HP and ordinary heavy-weapon damage, but the wiki calls it the definition of a **skill check rather than a stat check**: it chains parries, feints, basic attacks and specials.

| Move | Answer | Note |
|---|---|---|
| High Swing | Any | Slow; high HP and posture damage |
| Low Swing | Any | Faster, lower damage |
| Kick | Any | Daze and knockback; often followed by Whirlwind |
| Whirlwind | Any | Walks toward the nearest player while spinning; has auto-parry frames; can be outrun |
| Space Pull | Dodge only | At fight start or when a player **runs too far away**; removed in Hell Mode after too many players were pulled into the void |
| Feint | n/a | Only on its swings; after a feint and a whiffed parry, **dodge** the next attack |

Permanent hyperarmour, so M1s don't stun it; heavy attacks and burst posture damage break it. Known cheeses: running away and throwing items, hitting it through walls from outside the room, and using its own weapon's critical after a parry [Wiki].

**Lessons** [Ours]: the best training boss for a PvP game is a **player-shaped** one that uses the same feints and defence. It also exposes AI bugs: the wiki notes certain mantras can make it turn its back. Test your boss against every player kit.

## 8. Cross-boss patterns

| Pattern | Where | Copy? |
|---|---|---|
| Shared glyph and sound language with PvP | All | **Yes**: one language ([[Deepwoken Mantra VFX Language]]) |
| Wiki-visible answer tags and danger stars | All | **Yes**: put `answer` and `danger` in data ([[Boss AI Architecture on Roblox]]) |
| Signature mechanic per boss | Shield, giant, rhythm, jars, duelist | **Yes** |
| Trigger move opens a follow-up set | Duke | **Yes** |
| Signalled openings + anti-greed rule | Ferryman | **Yes** |
| Defence earns offence | Ferryman parry chains | **Yes**, counted per targeted player |
| Arena objects drive phases | Chaser | **Yes** |
| Per-player adds | Duke | **Yes** |
| Boss talents bending rules | Duke, Ferryman, Primadon | **Yes, sparingly**; show each with its own effect (Duke's white deflect) |
| Combat-tag camera zoom-out | All bosses | **Yes** |
| Silence as a tell | Duke | **No** |
| Per-player speed and damage scaling | Ferryman | **No** for co-op bosses |
| Hidden instant-death and execute rules | Ferryman, Chaser, Duke's Wind Collapse | **Only if announced** |
| Safety valves that may not appear | Duke's servants | **No** |

## Common mistakes when copying Deepwoken bosses

- Copying the **numbers** (15k per player, 40k) instead of deriving HP from your own TTK and group damage.
- Copying Duke's **36% parry share** into a game whose identity is parrying, without his clear quiz structure.
- Copying the Ferryman's scaling and wondering why nobody groups up.
- Treating boss passives as hidden rules. Every rule-bender needs a visible or audible tell.
- Shipping arenas with the same bug classes: geometry at boss head height, kill-planes that eat loot, pulls near void edges, hits through walls.

## Checklist

- [ ] One signature idea per boss written down before the move list.
- [ ] Every move tagged with allowed answers and a danger rating; parryable share chosen on purpose.
- [ ] Openings have a tell; overstaying has a visible rule.
- [ ] Boss passives each have an effect players can see or hear.
- [ ] Scaling checked at 1, 2 and 4 players; contribution gate ≤ 100 / group size.
- [ ] Arena swept for the wiki's bug classes.

## Sources

Deepwoken Fandom wiki, pages read through `https://deepwoken.fandom.com/api.php?action=parse&page=<Page>&prop=wikitext&format=json` on 2026-11-05: **Duke Erisia**, **Primadon**, **Ferryman**, **Chaser**, **Enforcer**, **Bosses**, **Combat Mechanics** (telegraphed attacks section), **Terminology (game)**. All wording paraphrased; counts computed from the AttackTags fields. Pages for Kyrsewinter and some others didn't exist under those titles and weren't used.
