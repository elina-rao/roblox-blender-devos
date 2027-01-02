---
tags: [combat, bosses, npc, pve, design, move-pools, phases, posture, parry, perilous, deepwoken, sekiro, souls, mmo]
source_confidence: medium (Deepwoken boss facts from the Fandom wiki through the MediaWiki API, read 2026-11-05; Sekiro facts from Fextralife; design rules from Game Developer articles by Birkhead 2011 and Couture 2018 and the LihFolk notes; frame numbers are rule of thumb unless labelled)
updated: 2026-11-05
---
# Boss Combat Design

> [!tldr]
> - **A boss is an exam on the verbs players already know** (parry, block, dodge, jump, crouch, feint-read, posture pressure). Write one sentence each for what it **tests, teaches and gates** before you write a move list. Deepwoken's Enforcer is the model: low stats, but it feints, blocks and parries like a player, so it is "a skill check, not a stat check" (wiki).
> - **Every move gets the same contract as a player move** ([[Move Roles and Counterplay]]): a readable tell, a named answer, and a punish window. For bosses, add a **commit point** (aim locks at least 0.45 s before the hit) and a **danger rating**. The Deepwoken wiki rates every boss move with 1 to 3 stars.
> - **Structure the move pool, don't just randomise it.** Draw from per-phase **pattern bags** (each move once per cycle, no back-to-back repeats, filtered by range). Use **trigger moves** for a fixed rhythm: Duke Erisia uses about 3 mantras, then Strong Left, then 3 golem-arm attacks, and the golem attacks only ever follow Strong Left. Each one asks for a different answer (jump, dodge, block).
> - **Answer mix is the boss's personality.** Primadon's stomps can be parried but not blocked, its grab can be blocked but not parried, and its kick needs a dodge. Sekiro's perilous attacks (thrust, sweep, grab, lightning) each have one specific counter. Aim for **mostly parryable moves plus 20 to 40% that need another answer** [Rule of thumb], and make each non-parry answer look different.
> - **Punish windows must be long enough to use.** Allow at least one full combo plus the time to walk back in (Birkhead). Deepwoken's Ferryman marks every **attack opportunity** with a spin, then **teleports away and attacks if you stay close** after it ends. That is a clean anti-greed rule.
> - **Phases add one new thing.** Duke: an invulnerable parry shield that breaks under damage, then a hand-to-hand phase where he blocks often and summons adds. Primadon: Enrage at 50% (red mist, faster attacks). Chaser: you break the arena's blood jars to open vulnerability cycles. **Bosses use posture too**, but with resistances: Duke is immune to instant guard breaks but has a low posture pool, and the Enforcer has permanent hyperarmor.

Labels: **[Wiki]** Deepwoken Fandom wiki · **[Fextralife]** Sekiro wiki · **[GameDev]** Game Developer articles · **[LihFolk]** LihFolk vault (measured in one production game) · **[Rule of thumb]** · **[Ours]** our proposal · **[Unverified]**.

Companion notes: [[Boss Telegraphs and Fairness]] (how attacks are read), [[Boss AI Architecture on Roblox]] (the server brain), [[Multiplayer Boss Scaling and Aggro]] (groups), [[Deepwoken Bosses Breakdown]] (the reference fights).

## 1. What the fight is for

| Question | Weak answer | Strong answer (example) |
|---|---|---|
| What does it **test**? | "Do you have enough Power?" | "Can you tell a feint from a swing and dodge instead of parrying after a whiffed parry?" (Enforcer [Wiki]) |
| What does it **teach**? | Nothing new | "Read the arm: after Strong Left, the golem arm tells you jump, dodge or block" (Duke [Wiki]) |
| What does it **gate**? | Everything after it | Attribute uncaps, a mantra (Pillars of Erisia), Resonance progress (Duke [Wiki]) |

Deepwoken players have a word for a boss you beat with stats alone: you "stat check" it, as opposed to fighting it with skill ([Wiki] Terminology). The wiki describes the Ferryman as a boss you have to watch and listen to, unlike the monsters before it that you could power-check. That is the bar: **the boss is unbeatable by stats alone at the intended level, and beatable by skill a little under it.**

Design order [Ours]:
1. The test sentence and the 2 or 3 verbs it stresses.
2. The **answer mix** (section 4).
3. The move list: 6 to 11 moves in total, about 3 new ones per phase [LihFolk: measured range].
4. The pattern structure (section 2), punish windows (section 3) and phases (section 5).
5. Numbers: HP from a target time to kill ([[Multiplayer Boss Scaling and Aggro]]), telegraph timing ([[Boss Telegraphs and Fairness]]).

## 2. Move pools and attack patterns

### 2.1 Three ways to pick the next move

| Method | How it works | Good for | Risk |
|---|---|---|---|
| **Pure random with filters** | Weighted pick from valid moves (range, cooldown) | Mobs | Streaks and droughts: a move can fail to show up for 10 cycles, or repeat 3 times in a row |
| **Pattern bag** | Shuffle the phase's moves, draw without replacement, refill when empty, never repeat across the refill [LihFolk] | Most bosses | The cycle length becomes guessable. Fine: that is learnable |
| **Scripted string / trigger** | A fixed sequence, or a move that unlocks a follow-up set | Signature moments, teaching beats | Fully memorisable; keep it to one or two per phase |

Deepwoken mixes them. Duke Erisia uses about 3 of his regular mantras, then **Strong Left** (charge, teleport to the target, punch), then about 3 **Stonelife** golem-arm attacks, and the cycle repeats. He can chain Strong Left up to three times before the Stonelife attacks start, and the Stonelife moves **only** appear after Strong Left [Wiki]. The structure is a bag (the regular mantras) plus a trigger (Strong Left opens the golem set). Players learn "Strong Left means the quiz is next" without being able to predict which question comes first.

### 2.2 Range and situation filters

- **Range bands.** Primadon only punches or grabs players in front of it and away from its legs. Players near its feet get stomps [Wiki]. Melee bosses shouldn't fire their ranged attack at point-blank range [LihFolk].
- **Situation variants.** Primadon's kick becomes a fast swat if the target is above its waist [Wiki]. That stops players from standing on high ground to dodge it. It is also the move the wiki calls very hard to react to, which shows the cost: **a variant aimed at a position exploit can stay fast, but a variant players hit by accident must keep the normal tell.**
- **Anti-kite moves.** The Enforcer's Space Pull is used at the start and when a player **runs too far away** [Wiki]. Every melee boss needs one gap-closer or pull, or ranged players and runners cheese it.
- **Anti-turtle moves.** Duke's Shield Breaker talent makes his blunt damage do full posture damage to shields [Wiki]. Bosses can carry passives that close a dominant defensive strategy.

### 2.3 Strings and combos

A boss string is a list of hits where each link is a separate read. Rules [LihFolk + Ours]:
- **At least 0.5 s between links** that need different answers. Below that, players have to memorise the string rather than read it.
- **Only the last link may be unblockable** (gold). An unblockable link mid-string forces a dodge, and the next link then punishes the dodge recovery.
- **Same-answer runs may be fast.** The Ferryman's Lightning Assault teleports in front of you three times (facing side, then left, then right). Once you parry a link, the boss's own auto-parry rules carry the rest: in phase two only the first link needs a manual parry [Wiki]. Speed is fine when the answer doesn't change.
- **Cap string length** to what one stamina or posture bar survives on block. A string that guard-breaks a full posture bar on block has made block the wrong answer. Tag it so.

### 2.4 Delayed attacks

A delayed attack holds the wind-up longer than the player expects, so an early dodge or parry whiffs. It is the boss version of a feint.

- **Elden Ring** leaned on delays so heavily that "delayed attacks" became a community meme by 2022. Players argue they exist to catch panic rolls and buffered rolls (Automaton coverage; Steam threads). Guides for Margit tell players not to dodge on reaction and to wait until he commits.
- **The Enforcer** feints its swings, and only its swings. The wiki's advice: if it feints and your parry whiffs, dodge the next attack instead of parrying [Wiki]. It's a fair mix-up because the follow-up has a known answer.
- **Our rule** [Ours]: a delayed variant is a **separate move id** with its own data row and a distinct tell element (a different hold pose, a held breath sound, a weapon glint at release). Delays should be **recognisable while they happen**. They shouldn't only make sense after you get hit. At most one delay variant per base move, and none in the first phase of the first boss.
- Delays are also our best tool against **auto-parry configs** ([[Deepwoken Combat Audio and UI Cues]]): a fixed reaction offset keyed to the wind-up start fails against a variable hold. That works only if the release is timed from a cue a human also sees.

## 3. Punish windows and tempo

| Rule | Value | Source |
|---|---|---|
| Free time after a big attack | At least one full combo, plus the time to reach the boss | Birkhead [GameDev] |
| Punish window after an attack | 0.6 to 1.5 s, longer after bigger attacks | [LihFolk] |
| Boss recovery between attacks | About 0.4 s base for bosses (0.6 to 1.2 s for mobs) | [LihFolk, measured] |
| Damage reward | Big damage in the window keeps the fight fair without making it easy. If players watch the health bar, the window is too stingy | Birkhead [GameDev] |

Deepwoken patterns worth stealing:
- **Signalled openings.** The Ferryman's attack opportunities are almost always marked by a **spin**, and their length varies by move [Wiki]. The opening has a tell of its own, just like the attack.
- **Anti-greed teleport.** If you're still next to the Ferryman when the opening ends, he uses Displacement: he un-staggers, teleports to one of six fixed spots and attacks again [Wiki]. Overstaying is punished by a rule, not by a hidden frame trap.
- **Earned openings.** Parrying Lightning Assault after two quick parries, or Grand Volley after four, grants an extra opening [Wiki]. Openings that come from defending well tie offence to the parry skill the fight tests.
- **Interrupt windows.** Hitting the Ferryman during Lightning Strike cancels the strike's damage [Wiki], and block-breaking Duke while he rises cancels Binding Tempest [Wiki]. Aggression during a cast is a valid answer, which suits a game built on pressure.
- **Phase 2 can be easier to punish.** The Ferryman's second phase attacks faster but gives **longer** openings [Wiki]. Faster tempo plus bigger windows feels like escalation without feeling unfair.
- **Stillness as a tell.** When Duke stands still he is preparing a mantra, which gives medium and heavy weapons room for up to three safe hits. Players then have to stop and brace [Wiki].

Tempo knobs to expose in config [LihFolk]: first attack after aggro (0.4 to 0.7 s), recovery multiplier, gap between strings, re-engage delay. Most "the boss feels slow / unfair" feedback is a tempo change, not a moveset change.

## 4. Parryable vs other answers

### 4.1 The answer vocabulary

| Answer | Deepwoken glyph / tag | Sekiro equivalent | Notes |
|---|---|---|---|
| Parry, block or dodge (any) | No glyph; `parry.y, block.y, dodge.y` | Normal attack (deflect) | The default. Most of the moveset |
| Parry or dodge, not block | Guardbreak glyph (circle) | n/a | Blocking guard-breaks you. Aero Spear [Wiki] |
| Block or dodge, not parry | High-posture glyph; `parry.n` | n/a | Primadon Grab: block or dodge only [Wiki] |
| Dodge only | Dodge glyph | Perilous grab (jump or sidestep) | Stonelife Jab, Gale Stomp [Wiki] |
| Jump | Jump glyph | Perilous sweep (jump, then jump off the head) | Stonelife Quake, Tempest Kick [Wiki] |
| Crouch / duck | Duck glyph | n/a | Wind Slicer [Wiki] |
| Specific counter | n/a | Perilous thrust: Mikiri counter; lightning: Lightning Reversal | High posture reward for the right answer [Fextralife] |
| Don't attack | Counter stance (`unavoidable`) | n/a | Duke's Shields of Erisia reflect any hit [Wiki] |
| Avoid the area | Avoid glyph | n/a | Room-wide hazards |

Sekiro's perilous attacks flash a red "danger" kanji, and the right counter does big posture damage [Fextralife]. **That reward is the point**: a non-parry answer should pay as well as a parry, or players feel robbed when the boss takes their best tool away.

### 4.2 Choosing the mix [Rule of thumb + Ours]

- **60 to 80% of moves accept a parry** in a parry-centric game (Deepwoken and us). The rest each need one clearly different answer. Deepwoken spans the range: the Ferryman is 3 of 3 parryable, the Enforcer 4 of 5, Primadon 5 of 7, and Duke Erisia only 4 of 11, because his fight is built as an answer quiz ([[Deepwoken Bosses Breakdown]]). Go below the band only when the quiz *is* the fight.
- **Pair answers with body parts and silhouettes.** Primadon's wiki entries name the limb for every move (right foot stomp, left-foot trample, left-arm punch, right-arm grab) [Wiki]. Side and limb are readable even at 25 m tall.
- **Use a non-parry answer to break a parry habit, not to punish parry spam at random.** Duke's three Stonelife attacks need jump, dodge and block respectively [Wiki]. The fight asks "which?" at a moment you already expect a question.
- **Feints only on moves that accept a block fallback.** Holding the parry button turns a whiffed parry into a block in Deepwoken ([[Deepwoken Parry Feint and Posture Numbers]]). A feinted unblockable has no fallback.
- **Tag it in data**, not in folklore: `Parryable`, `Unblockable`, `GuardBreak` and the rest already exist in [[Move Data Schema]]. Add `answer` (the glyph to show) and `danger` (1 to 3) for boss moves ([[Boss AI Architecture on Roblox]]).

## 5. Phases

What a phase change should do, in order of value [LihFolk + GameDev]:
1. **Add one new mechanic.** Death's Gambit's designers wanted each boss to keep throwing new things at the player as the fight goes on (Couture [GameDev]).
2. **Change tempo** (faster wind-ups or shorter recovery), and re-check every telegraph (section 6 of [[Boss Telegraphs and Fairness]]).
3. **Change the look**, so players know without reading a bar: Primadon's red mist [Wiki], Chaser's red highlight during Blood Frenzy [Wiki].
4. **Give a breath**: the transition is untouchable, its hits still land, hazards start after it, and it opens with a knock-back that resets spacing [LihFolk].

Deepwoken phase shapes:

| Boss | Trigger | Change | Lesson |
|---|---|---|---|
| Duke Erisia | Shield HP (15k per player) depleted | Phase 1: a Galebreathe shield parries every attack and mantra, and he parries vents. Phase 2: no shield; he lets himself be hit for a while, then blocks often, adds a counter stance and summons servants | Phase 1 tests offence against a wall; phase 2 tests posture pressure [Wiki] |
| Primadon | 50% HP | Enrage: chest-beat, insanity on nearby players, much faster attacks for the rest of the fight | One clear threshold, a clear visual, one variable changed [Wiki] |
| Chaser | Arena objects (blood jars) | Phase 1: break the lit jars to knock him down, then he heals. Phase 2 (no jars): Blood Frenzy strings of up to 4 casts. Phase 3 (low HP): a room-wide danger zone with one safe spot under him, and body slams that push you out | The arena is the health bar [Wiki] |
| Ferryman | HP | Clones replaced by a slower, high-posture javelin volley; faster attacks with longer openings | Swap a move rather than stack one [Wiki] |

Phase rules [LihFolk]: health floors at each threshold, so burst damage can't skip a phase. The transition is untouchable. Hazards start after the transition clip. Prefer a soft time limit over a hard enrage on Roblox, where group strength varies by an order of magnitude.

## 6. Posture and stagger on bosses

Bosses need a way to be opened up that isn't HP. Otherwise a parry-centric game turns into hitting a sponge. Three references:

| Game | Boss posture model | Source |
|---|---|---|
| **Sekiro** | Enemies have a posture bar. When it fills, they're open to a deathblow, and if you wait a few seconds they recover a little. Deflects do high posture damage to the attacker; correct perilous counters do massive posture damage. Enemy posture has no recovery delay; low vitality slows posture recovery (the wiki states it for the player; it's widely believed to apply to enemies too [Unverified]) | [Fextralife] |
| **Elden Ring** | Hidden stance meter (about 80 to 120 for bosses per guides). Breaking it opens a critical; players read it from the stagger animation | [[Combat HUDs Compared]] |
| **Deepwoken** | Bosses use the player posture system with resistances. Duke is immune to instant guard breaks (a white deflect visual and sound play) but has a low posture pool, so heavy weapons break him. The Enforcer has permanent hyperarmor and can't be stunned by M1s, but heavy attacks can posture-break it | [Wiki] |

Our rules [Ours]:
- **Visible posture bar on bosses** (Sekiro style). Players need to see their parries working. The bar sits under the boss HP bar ([[Health and Posture Bars - Implementation]]).
- **Posture damage sources ranked:** perfect answer to a non-parry move > parry > blocked heavy > hits. Hits alone shouldn't break a boss faster than about once per minute solo.
- **Stagger is a reward window, not a stun-lock.** About 2 to 4 s of open time, then a short stagger immunity, and posture resets to about 50% rather than 0. LihFolk measured bosses with 0.9 s hit-staggers against 1.6 s for regular enemies, and status crowd-control scaled down on bosses.
- **Instant guard breaks** (player GB moves) either do a fixed chunk of boss posture or are resisted outright, as on Duke. Show the resist with its own effect.
- **Hyperarmor flags** (`ArmorUntil`) cover boss wind-ups that must not be interrupted. Don't give whole fights permanent hyperarmor unless, like the Enforcer, the fight is about posture instead.

## 7. Souls, Sekiro and MMO raids: what transfers to Roblox

| Source | What it does | Take | Leave |
|---|---|---|---|
| **Sekiro** | Deflect-centric duel; perilous attacks with a kanji warning and one counter each; posture deathblows | Answer-coded warnings, posture as the win condition, a big reward for the right counter | Its one-on-one camera, which assumes a single player |
| **Elden Ring / Souls** | Long wind-ups, delayed swings, roll-catching | Readable silhouettes; variety that stops pure memorisation | Delay spam, and tracking that never commits (bad at 150 ms ping) |
| **Death's Gambit** (Couture [GameDev]) | A signature mechanic per boss, attacks that punish careless dodging, harder modes add twists instead of HP | "Heroic" variants = one or two twists, not bigger numbers | n/a |
| **Birkhead** (Vigil Games [GameDev]) | Distinct telegraphs per attack, 1 to 1.5 s sweet-spot wind-up, at least a full combo of punish, obvious weak points | The whole list | n/a |
| **MMO raids** (WoW, FFXIV) | Threat tables, tank busters on the aggro target, raidwides, spread and stack markers | Per-player markers, stack/spread as co-op without voice, a clear "who is targeted" marker | Role-locked tanking. Our players have no tank role ([[Multiplayer Boss Scaling and Aggro]]) |

## Common mistakes

- **Stat-check bosses.** Health and damage high enough that only gear matters. Players stat-check them and remember nothing.
- **Random picks with no bag.** A move a player needs to learn may not appear for minutes, while another repeats three times.
- **Taking the parry away with no reward.** Unparryable moves that also give no opening or posture payoff.
- **Unblockable links in the middle of strings**, which punish the correct dodge with the next hit.
- **Delays you can only recognise afterwards.** A held wind-up with no tell of its own is a coin flip.
- **Punish windows shorter than the walk back.** The opening is real on paper and useless in play.
- **Phase changes that only add HP or speed.** Nothing new is taught. Or phases skipped by burst damage because there are no health floors.
- **Infinite stagger.** Groups of 4 lock a boss in posture breaks for a whole phase. Add stagger immunity and a posture reset.
- **Variants that fix one exploit and create unreadable hits for honest players** (Primadon's fast swat when the target is above the waist).

## Checklist

- [ ] Test / teach / gate sentences written; the verbs it stresses listed.
- [ ] 6 to 11 moves; about 3 new per phase; each has tell, answer, commit point, punish window and danger rating.
- [ ] Pattern bag per phase, plus at most one or two scripted strings or trigger moves.
- [ ] Range filters, an anti-kite move and an anti-turtle rule.
- [ ] Answer mix: 60 to 80% parryable; each other answer visually distinct; right answers pay posture.
- [ ] Strings: 0.5 s between different-answer links; only the last link unblockable; feints only on block-fallback moves.
- [ ] Delayed variants are separate move ids with their own tell.
- [ ] Punish windows ≥ one combo plus walk-in; openings signalled; anti-greed rule.
- [ ] Phases: one new mechanic each, visible change, untouchable transition, health floors.
- [ ] Boss posture bar visible; stagger window, immunity and partial reset tuned.
- [ ] Every rule tested against a dummy group in [[Training Dummies for Combat Testing]] style playtests.

## Sources

- Deepwoken Fandom wiki through the MediaWiki API (`action=parse&prop=wikitext`), read 2026-11-05: Duke Erisia, Primadon, Ferryman, Chaser, Enforcer, Bosses, Terminology (game), Combat Mechanics.
- [Sekiro wiki (Fextralife): Perilous Attacks](https://sekiroshadowsdietwice.wiki.fextralife.com/Perilous+Attacks) and [Posture](https://sekiroshadowsdietwice.wiki.fextralife.com/Posture).
- [Mike Birkhead, "Opinion: Boss Design - Tips from a Combat Designer", Game Developer, Oct 2011](https://www.gamedeveloper.com/design/opinion-boss-design---tips-from-a-combat-designer).
- [Joel Couture, "Die, die, die: Boss battle design in Death's Gambit", Game Developer, Oct 2018](https://www.gamedeveloper.com/design/die-die-die-boss-battle-design-in-i-death-s-gambit-i-).
- [Nayan Ramachandran, "Opinion: Boss Design - Trial & Punishment 2", Game Developer, Jun 2008](https://www.gamedeveloper.com/design/opinion-boss-design---trial-punishment): bosses as a final exam of the level's tools; allow more than one strategy.
- Elden Ring delayed-attack discussion: Automaton (2022) coverage of the meme, Steam community threads, and the Windows Central Margit guide. Opinion sources, used only to describe the debate.
- LihFolk Vault V2: Boss Fight Design Patterns, Boss Animation and Phases, NPC AI and Behaviour.
- Vault: [[Move Roles and Counterplay]], [[Block Parry and Posture]], [[Deepwoken Mantra VFX Language]], [[Parry Systems Across Games - Numbers]], [[Feint and Mix-up Design Across Games]].
