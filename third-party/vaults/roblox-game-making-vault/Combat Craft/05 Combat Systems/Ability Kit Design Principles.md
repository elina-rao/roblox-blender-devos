---
tags: [combat, abilities, kit-design, moveset, identity, archetypes, design, mantras]
source_confidence: medium (Riot and Blizzard principles from their own dev posts; fighting-game archetypes from community guides that disagree on labels; TSB/JJS/Deepwoken structure from Fandom wikis read 2026-11-05; the rules for your game are rule of thumb)
updated: 2026-11-05
---
# Ability Kit Design Principles

> [!tldr]
> - A kit is a **game plan with a weakness**, not a list of cool moves. Write one sentence before any move: *"Wins by ___ at ___ range; loses when ___."* Every move must serve that sentence or the weakness.
> - Use a fixed **slot grammar** so players can read any kit: M1 string + 4 skills (starter, extender/ender, mobility or zoning, defensive/counter) + one special rule + ultimate. TSB and JJS both ship 4 skills + ultimate/awakening; Deepwoken fixes slots by *type* (3 combat, 1 support, 1 mobility, 1 wildcard).
> - **Identity comes from one rule that bends the shared grammar**, not from more moves: TSB Garou's moves all grant armor when they land; TSB Saitama's direct hits are mostly unblockable but he has almost no armor; JJS Vessel's special cancels any windup for free.
> - **Counterplay scales with impact** (Riot): the bigger the payoff, the longer the telegraph, the bigger the whiff punish, or the narrower the condition.
> - Avoid the "do everything" kit. Riot and Blizzard both list it as their most common launch mistake: mobility, damage, safety and control in one kit with no offsetting weakness.
> - Fun first, then balance (Blizzard). But keep every number in data from day one ([[Ability Framework]]), so balancing is cheap.

Labels: **[Riot]** / **[Blizzard]** official dev posts · **[Wiki]** Fandom wikis · **[FG]** fighting-game community guides · **[Rule of thumb]** our recommendation.

## 1. Start from the game plan, not the moves

Fighting-game guides sort characters by **where they want the fight to happen and how they win there** [FG]. Most real characters blend two archetypes.

| Archetype | Wants | Win condition | Typical tools | Built-in weakness |
|---|---|---|---|---|
| Rushdown | Close range, always | Pressure on block into big combos | Fast gap closer, plus-on-block starters, strong extenders | Fragile; stalls when kept out |
| Zoner | Long range | Chip and control while the enemy walks in | Projectiles, long pokes, traps | Low combo damage, weak up close |
| Mid-range / footsie | Just outside enemy reach | Whiff punishing | Long normals, one gap closer, a counter-poke | Never best at any one thing |
| Grappler | Point blank, after a read | Command grab / guard break mix-up | Armor to walk in, grabs into knockdown | Slow, few safe approaches, lowest mobility |
| Setplay / trapper | Opponent getting up | Mix-ups on wake-up | Knockdown enders, placed traps, overhead/cross-up | Lower raw damage |
| All-rounder | Any range | Solid fundamentals | One of everything, none best | No overwhelming strength |

One community model maps these to three ways of playing neutral: zoners **react**, rushdowns **establish** (force their position), grapplers **pre-empt** (make the opponent afraid to move). Rough triangle: rushdown beats zoner, zoner beats grappler, and grapplers often lose to rushdown in modern games [FG, opinion].

For an R6 anime PvP game the archetype also decides **the kit's ultimate**: rushdown ults are hit-confirmed cinematics, zoners get area or field ults, grapplers get a command-grab ult ([[Ultimate Move Staging]]).

### The identity sentence (write it first)

| Field | Example (Sable, the worked kit in [[Move Sheet Template]]) |
|---|---|
| Fantasy | Storm-step martial artist; wind gusts, sharp lightning cracks |
| Range | Close to mid (lunges in from about 14 studs) |
| Win condition | Land a lunge, extend into an air string, end with a guard-breaking slam |
| Special rule | Landing a skill refunds part of the dash cooldown |
| Weakness | No projectile, no armor, every starter is punishable on block |
| Answer to bad matchups | A counter stance for rushdown mirrors; nothing for a turtling zoner (on purpose) |

If you can't fill **Weakness**, the kit isn't done.

## 2. Slot grammar

A shared grammar means a player who learns one kit can read the next. Players arrive already knowing the battlegrounds grammar (LihFolk playbook: four abilities, a 4-hit M1 chain, a meter ultimate) [Rule of thumb].

| Slot | Default job | Notes |
|---|---|---|
| M1 string | Pressure, combo starter, combo filler | Shared across kits; variants change the last hit (TSB Garou's M1 ender launches higher) [Wiki] |
| Skill 1 | **Starter** (opens a combo from neutral) | Readable startup, punishable on block |
| Skill 2 | **Extender** (only good when already hitting) | Gives combo length; low neutral value |
| Skill 3 | **Ender** or **mobility/zoning** | Ender creates spacing/knockdown; mobility decides who picks the fight |
| Skill 4 | **Defensive / counter** | Turn-steal; lowest damage per cooldown second in both TSB and JJS kits |
| Special | One rule that bends the grammar | JJS has a dedicated special key per character [Wiki] |
| Ultimate | Climax | Meter-earned; transforms the moveset (TSB, JJS) or one big move |

Roles in detail: [[Move Roles and Counterplay]].

Deepwoken solves the same problem from the other side: the player builds the kit, but **slots are typed** (3 combat, 1 support, 1 mobility, 1 wildcard; extra slots from an Oath or a 35-Mind talent) [Wiki]. Typed slots stop a build from being six damage spells. If your game has build-your-own kits, copy this.

## 3. Identity comes from rules, not move count

| Kit | One rule | What it does to play | Source |
|---|---|---|---|
| TSB Hero Hunter (Garou) | Every skill grants armor once it lands; heals on finisher kills | Wins trades and scrambles; rewards finishing | [Wiki] |
| TSB Strongest Hero (Saitama) | Three of four skills are unblockable on a direct hit; ult meter fills twice as fast; almost no armor | Pure read-and-punish; loses scrambles | [Wiki] |
| JJS Vessel | Special cancels any windup with no endlag and keeps the skill off cooldown (2 s CD) | Feint-heavy, bait counters | [Wiki] |
| JJS Vessel awakened | M1s reach 24 studs instead of 8 but become blockable from all sides; uppercut/downslam disabled | Range bought with defensive weakness | [Wiki] |
| Deepwoken elements | Each element has one signature status (burn, chill, shock, wind slow and mantra lockout, ether drain) | Identity shared by every mantra of that element | [Wiki] |

Pattern: **the rule gives a strength and a matching weakness**. Saitama's unblockables come with no armor; awakened Vessel's range comes with 360° blockability.

## 4. Principles from MOBA and hero-shooter design

| Principle | What the source says (paraphrased) | Translation for our kits |
|---|---|---|
| Counterplay is a pillar | Riot defines counterplay as any action, choice or strategy that blunts an enemy threat; it lists counterplay among League's core design values (2014) and avoids moves with no chance to react [Riot] | Every skill row in the move sheet has an "answer" column |
| Tactical vs strategic counterplay | Tactical = in-the-moment answers (dodge, interrupt, block line of fire). Strategic = matchup and planning answers [Riot] | Tactical: parry/block/dodge/jump. Strategic: the kit's weakness and the archetype triangle |
| Impact and counterplay scale together | Ashe's arrow stuns longer the further it flies, giving more time to dodge [Riot] | A 25% move needs a 0.5 s+ telegraph or a hard condition |
| Design around strengths | Build the counterplay from what the champion is good at; weaknesses should be moderate, not hard counters [Riot] | Weakness = "loses at range" not "dies to one specific kit" |
| Mobility costs power | Mobile champions trade away damage, range or defense; low-cooldown, free-aim mobility that both engages and escapes leaves no answer; a kit shouldn't always pick when to enter and leave (Scruffy, 2021) [Riot] | A kit with a long dash skill gets less damage; mobility either engages or escapes, rarely both |
| Clarity | Players should be challenged by opponents, not by hidden information [Riot] | Visible telegraph per move; no invisible counter stances in duels |
| Clear strengths and weaknesses | OW lead hero designer said some recent heroes did too much well at launch with no offsetting weakness (2023 retrospective, via search excerpt) [Blizzard] | Run the "do everything" test in section 5 |
| Fewer hard counters | OW2 keeps strengths and weaknesses but wants fewer hard counters and more viable picks [Blizzard, search excerpt] | No move that only one kit can answer |
| Buff strengths before removing weaknesses | A developer said they usually make a hero better at what it already does rather than erase its weaknesses [Blizzard forum, search excerpt] | When a kit is weak, buff its win condition |
| Fun first | Easier to balance a fun design than make a balanced design fun; a perfectly balanced game isn't automatically fun (Noh) [Blizzard] | Prototype feel before numbers; numbers in data anyway |
| Noticeable effects | Lúcio's ult that silently charged teammates was cut because nobody noticed it (Goodman) [Blizzard] | Every effect must show on screen; invisible buffs are dead weight |
| Fantasy in gameplay | A hero's personality should show in how it plays (Goodman) [Blizzard] | The identity sentence's fantasy line drives animation and VFX |
| Low floor, high ceiling | Goal for every hero, though not always reachable (Goodman, interview) [Blizzard, search excerpt] | One simple route for beginners, a variant or timing hit for experts (JJS Black Flash) |

## 5. The "do everything" test

Score the kit 0–2 on each axis (0 = none, 1 = some, 2 = best in class). **Total must be ≤ 7 of 12**, and at least one axis must be 0 [Rule of thumb].

| Axis | Sable (example) |
|---|---|
| Burst damage per opening | 2 |
| Range / zoning | 0 |
| Mobility | 1 |
| Defensive safety (armor, counters, i-frames) | 1 |
| Control (stuns, launches, guard break) | 2 |
| Sustain / utility | 0 |
| **Total** | **6** |

## 6. Kit synergy

- **Moves should want each other.** The extender only works after the starter; the ender cashes out the extender's launch. A kit whose moves are interchangeable has no routes.
- **Synergy through state, not through stacking damage.** Good links: "this move launches", "that move hits airborne targets", "the passive refunds dash on skill hit". Bad links: "+20% damage if X" that players never see.
- **Cross-kit synergy only in team modes.** In a free-for-all, combos between kits become group-lock.
- **Deepwoken shows synergy via build:** hybrid attunement paths and talents change what mantras do (sparks change behaviour, e.g. a homing projectile that detonates) [Wiki]. Same idea for us: modifiers change shape, not raw power ([[Kit Structures in TSB JJS and Deepwoken]]).

## Common mistakes

- Designing moves first and the game plan last, so the kit has four cool moves and no reason to use them in order.
- A kit with no weakness, or a weakness that is only "slightly less damage".
- Mobility that both engages and escapes on a short cooldown.
- Identity carried only by VFX colour; mechanically the kit plays like the others (the vault's TSB breakdown warns about "movesets that look different but play the same").
- Invisible effects (silent buffs, hidden counter stances) in a duel game.
- Hard counters: one kit that cannot win a matchup at all.
- Fixing a weak kit by removing its weakness instead of sharpening its strength.

## Checklist

- [ ] Identity sentence written: fantasy, range, win condition, special rule, weakness.
- [ ] Kit fills the slot grammar (starter, extender/ender, mobility/zoning, defensive) or breaks it on purpose.
- [ ] One rule gives the identity, with a matching weakness.
- [ ] Every move has an answer column ([[Move Roles and Counterplay]]).
- [ ] "Do everything" score ≤ 7/12 with one zero.
- [ ] Budget and TTK checked ([[Power Budget and Kit Balancing]]).
- [ ] Move sheet filled ([[Move Sheet Template]]).

## Sources

- Riot (Morello): [Dev Blog: The Design Values of League of Legends](https://archive.runeterra.net/na/riot-official/m1tKGoHQ) (May 2014, archive)
- Riot (Scruffy): [Quick Gameplay Thoughts: May 14](https://www.leagueoflegends.com/en-us/news/dev/quick-gameplay-thoughts-may-14/) (counterplay, 2021) · [Quick Gameplay Thoughts: May 28](https://www.leagueoflegends.com/en-us/news/dev/quick-gameplay-thoughts-may-28/) (mobility, 2021)
- Blizzard: [Inside Overwatch: Balance Design and the Experimental Card](https://overwatch.blizzard.com/en-us/news/23652236) · [Overwatch 2 Developer Blog: Designing heroes for a new era](https://overwatch.blizzard.com/en-us/news/23816408) · Alec Dawson 2023 retrospective and forum posts (search excerpts only; not read in full)
- Fighting-game archetypes: [Critical Points: How to Pick a Fighting Game Character](https://critpoints.net/2023/06/03/how-to-pick-a-fighting-game-character/) · [Redefining Fighting Game Archetypes](https://lucio.bearblog.dev/fgc-archetype-three-structure/)
- Wikis via MediaWiki API (2026-11-05): [TSB Hero Hunter](https://the-strongest-battlegrounds.fandom.com/wiki/Hero_Hunter) · [TSB The Strongest Hero](https://the-strongest-battlegrounds.fandom.com/wiki/The_Strongest_Hero) · [JJS Vessel](https://jujutsu-shenanigans.fandom.com/wiki/Vessel) · [Deepwoken Mantras](https://deepwoken.fandom.com/wiki/Mantras)
- LihFolk Vault V2: Genre Playbook - Battlegrounds and Arena Fighters; Ability Kits Architecture

Related: [[Move Roles and Counterplay]] · [[Power Budget and Kit Balancing]] · [[Move Sheet Template]] · [[Kit Structures in TSB JJS and Deepwoken]] · [[Ability Framework]] · [[Feint and Mix-up Design Across Games]] · [[Combat Systems MOC]]
