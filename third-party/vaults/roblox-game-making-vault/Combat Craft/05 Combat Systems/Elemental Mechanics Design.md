---
tags: [combat, elements, attunements, kit-design, status-effects, reactions, counters, balance, matchups, deepwoken, genshin, design]
source_confidence: medium (Deepwoken attunement and status facts from the wiki via the MediaWiki API, read 2026-11-05; Genshin, DOS2 and Magicka facts from their wikis; the element identities, matchup wheel, edges and budgets are ours and rule of thumb; the win-rate arithmetic ran in Lune)
updated: 2026-11-05
---
# Elemental Mechanics Design

> [!tldr]
> - **An element is a verb, not a colour.** Each element owns one way of changing the fight: fire = pressure through damage over time and zones, ice = control through slows and freezes, lightning = speed and chaining, wind = displacement and tempo denial, shadow = deception and resource drain, metal = armour and stacking setups, blood = sustain paid for with your own health. If two elements share a verb, one of them is a palette swap.
> - **Give every element a designed weakness and a universal answer.** Deepwoken does this in plain text: Flamecharm rarely moves you horizontally, so range and mobility beat it; Bloodrend lacks close-range quick casts, so close pressure beats it; rolling puts out burn; venting breaks ice.
> - **Counter by verb, never by a type multiplier.** Slows hurt anything that depends on speed, so ice is soft-strong against lightning. Use small edges (about **±4 percentage points per matchup**, never past 40/60) instead of Pokémon-style or Magicka-style double damage. Our wheel gives every element 2-3 good and 2-3 bad matchups; with uniform picks the expected win rates come out at **49.4-50.6%** (computed in Lune).
> - **Reactions reward setup, not button mashing.** Two elements on one target make one short reaction (steam, shatter, conduct). Rules: one reaction per hit, a per-target cooldown of 5-10 s, at most 2 auras per target, reaction value capped at about 10-15% of a combo. The data and resolver are in [[Elemental Reactions as Data]].
> - **Multi-element builds cost something.** Deepwoken lets you start with up to two attunements and charges investment points for each; hybrid talents need 30/30 or 40/40 in two attunements; going without an attunement refunds 10 points. Copy the shape: primary + optional secondary, and pay for breadth with depth.

Labels: **[Wiki]** game wikis (Deepwoken, Genshin, Divinity, Magicka) · **[Ran]** computed by the Lune script in [[Elemental Reactions as Data]] · **[Rule of thumb]** our recommendation, not yet playtested.

## 1. Why colours are not enough

[[Element Themes]] gives each element a palette and a motion signature. That makes an element *look* different. This note is about making it *play* different. The test is simple. Hide the VFX and play a match. If you can't tell which element your opponent picked from what they make you do (stop rolling, keep distance, stop blocking, watch your Ether, cash out early), the element has no mechanical identity.

Deepwoken's wiki states the identity of each attunement in one sentence, and each has a matching status **[Wiki]**:

| Attunement | Wiki identity (paraphrased) | Status it applies | Built-in weakness (wiki) |
|---|---|---|---|
| Flamecharm | Damage over time and area; easy close-range hits | Burn (8 DPS at 0 investment, 12 at 100; ticks 2.4 times a second; stops passive regen) | Mantras rarely move you horizontally and often slow or root you, so range and movement builds do well against it |
| Frostdraw | Area denial and debuffs; slightly slower; suits defensive players | Chill (slow); Frozen on guard break of a chilled target (talent) | Slower casts |
| Thundercall | Speed, stun and movement; unpredictable | Shock: 1 s stun that breaks hyperarmor, 25% slow, posture regen off 1 s | Shock only adds about 0.1 s over the 0.9 s base hitstun, so its value is the hyperarmor break, not stun length |
| Galebreathe | Movement, projectiles, big areas; lowers enemy attack speed | Winded (-5% swing speed, -15% with Specter path); Suffocate (no mantras, 1 damage per tick) | Low lingering damage |
| Shadowcast | Drains Ether from those hit and returns it to the caster | Black stacking particles; Ether drain | Damage "a little lower" than other attunements |
| Ironsing | Applies Metal Rods; enough rods allow an Iron Pull | Metal Rods (30 s each, 5 to pull, up to 10 with talents) | Needs time to stack rods |
| Bloodrend | Ramps in long fights; counters enemy sustain while sustaining itself | Blood Poison (40%: enemies get 25% less healing; 50%: they deal 12.5% less damage) | Weak in multi-target fights; lacks close-range quick casts, so stay close and pressure |

## 2. Our seven identities

All numbers are **[Rule of thumb]** starting values, consistent with [[Status Effects]] and [[Status Effect VFX Language]].

| Element | Verb (one sentence) | Status on the victim | Self-side mechanic | Designed weakness | Universal answer anyone has |
|---|---|---|---|---|---|
| **Fire** | Forces the opponent to move or take damage over time | Burn: 2 dmg / 0.5 s for 3 s, intensity ×3, stops passive regen | Lingering fire zones (2-4 s) that deny ground | Few horizontal movers; long recovery on zone casts | Roll or slide puts out burn and gives 2 s burn immunity (Deepwoken rule); leave the zone |
| **Ice** | Takes away movement options | Chill: speed ×0.7 for 2 s; no roll for the first 0.5 s of a chill (like Deepwoken's Frozen Legs, which lasts 0.75 s); Freeze on posture break of a chilled target | Ice patches; one self-encase defensive | Startup 10-20% slower than other elements | Block stops chill (no chill through block without a talent); mash or burst out of freeze ([[Combo Breakers and Bursts]]) |
| **Lightning** | Wins races: fastest startups, gap closers, chains to a second target | Shock: 0.2 s stun on top of hitstun that **breaks hyperarmor**; Charged aura | Dash-casts; chain hits jump to one extra target at 50% | Lowest damage per hit; most moves are close range | Space it out; parry its short, fast strings ([[Block Parry and Posture]]) |
| **Wind** | Moves people: push, pull, unblock, wall-splat | Winded: swing speed -5%; wall splat → 1 s Suffocate (no skills) | Air dashes; projectiles that push | Little damage over time; weaker in open arenas with no walls | Stay off walls; block early (pushes don't guard break) |
| **Shadow** | Makes you guess and starves your resource | Gloom: drains 5 Ether/s for 4 s; lock-on range -20% | Decoys, cheap mantra feints, a long-windup teleport that costs health | Lowest raw damage; the decoy must be readable on a second look | Area hits pop decoys; tracking the real body (decoys have no hurtbox sound) |
| **Metal** | Gets tougher and sets up a payoff | Rods: 1 per hit, last 12 s, 3+ rods slow the victim's roll, 5 rods → Pull | Armour: casts grant 1-hit armour ([[Armor Types and Hyperarmor]]); steal armour on pull | Slowest walk speed while armoured; rods take time | Lightning and grabs answer armour; avoid hits to deny rods |
| **Blood** | Trades your own health for sustain and a long-fight edge | Blood Poison builds to thresholds: 40% → -25% healing, 50% → -12.5% damage dealt | Casts cost health or blood bar; heal on hit; temporary health | Weak up close; the health cost loses to burst and damage over time | Close pressure; anti-heal from ice (Frostbite rule) |

### What each element must never get

The "do everything" kit is the most common launch mistake ([[Ability Kit Design Principles]]). Per element:

- **Fire** never gets a long, fast horizontal dash; its weakness is its counterplay.
- **Ice** never chains freeze into freeze. Freeze spends the victim's control budget and grants immunity ([[Crowd Control Diminishing Returns]]).
- **Lightning** never gets high damage per hit *and* the fastest startup.
- **Wind** never gets a damage-over-time status.
- **Shadow** never gets a truly invisible tell. Deception means delayed, varied or doubled telegraphs, not missing ones. The opponent must still be able to parry what they saw ([[Move Roles and Counterplay]]).
- **Metal** never gets mobility and armour together.
- **Blood** never heals without a cost, and never heals through anti-heal at full rate.

## 3. Counters without rock-paper-scissors

### Principles

1. **Counter through verbs.** Ice beats lightning because slows punish anything that relies on speed. Lightning beats metal because Shock breaks hyperarmor (Deepwoken's own rule) and lightning conducts through rods. No line in the code says "ice beats lightning."
2. **Small edges only.** A soft counter shifts the matchup by about **4 percentage points** (54/46). Fighting-game matchup charts treat 6-4 as a large edge, so cap any cell at 60/40 and patch anything past it **[Rule of thumb]**.
3. **No damage-type multipliers in PvP.** Magicka's lightning does double damage against wet or armoured targets **[Wiki]**. That's fun in co-op PvE chaos and decisive in a duel. Use small resistances (5-15% from gear, like Deepwoken's 10% Reclaimed Glass) instead of weaknesses.
4. **Every element has universal answers** (section 2), so a bad matchup is harder, not hopeless.
5. **Counters target behaviour, not the label.** Ironsing's Conductor rod reverses the elemental effect of the *next mantra the victim casts* back onto them **[Wiki]**. It punishes casting, so it counters every element a little instead of one element a lot.
6. **Show the element before the fight starts.** Weapon glow, idle aura or an overhead pip ([[Status Effects in Reference Games]] section 5) lets players adjust their play. Counter-picking in a loadout screen turns matchups into coin flips; adjusting your play keeps them skill-based.

### Our soft-counter wheel

Rows beat columns by about 4 points (`+`), lose by 4 (`-`), or are even (`=`).

| vs → | Fire | Ice | Lightning | Wind | Shadow | Metal | Blood | W/L |
|---|---|---|---|---|---|---|---|---|
| **Fire** | · | = | - | - | + | + | + | 3/2 |
| **Ice** | = | · | + | + | - | = | = | 2/1 |
| **Lightning** | + | - | · | - | - | + | + | 3/3 |
| **Wind** | + | - | + | · | = | - | - | 2/3 |
| **Shadow** | - | + | + | = | · | - | - | 2/3 |
| **Metal** | - | = | - | + | + | · | - | 2/3 |
| **Blood** | - | = | - | + | + | + | · | 3/2 |

Why each `+` (the verb behind it):

| Edge | Reason |
|---|---|
| Fire > Blood | Burn stops passive regen and punishes health-cost casting |
| Fire > Metal | Damage over time ignores armour hits |
| Fire > Shadow | Area zones catch decoys and teleport landings |
| Ice > Lightning | Slow and no-roll windows blunt the speed advantage |
| Ice > Wind | Slowed players can't keep spacing for pushes |
| Lightning > Fire | Gap closers get inside the zone before it's placed |
| Lightning > Metal | Shock breaks hyperarmor; Conduct detonates rods |
| Lightning > Blood | Close pressure; blood lacks quick close-range answers (Deepwoken advice) |
| Wind > Fire | Range and pushes keep you out of fire's close-range areas (Deepwoken advice) |
| Wind > Lightning | Pushes deny the close range lightning needs |
| Shadow > Lightning | Decoys and feints bait the fast reactor |
| Shadow > Ice | Ether drain starves slower casts; teleport escapes ice patches |
| Metal > Wind | Armour shrugs off pushes; rods track runners |
| Metal > Shadow | Armour tanks low chip damage; rods mark the real body |
| Blood > Wind | Mid-to-long range is blood's best range; poison outlasts pokes |
| Blood > Metal | Attrition and -12.5% damage outlast armour |
| Blood > Shadow | Sustain outlasts low damage |

Expected win rate with uniform picks and mirrors at 50% **[Ran]**: Fire, Ice and Blood 50.57%; Lightning 50.00%; Wind, Shadow and Metal 49.43%. If Fire is picked three times as often, Shadow and Metal fall to 48.67% and everything stays inside 45-55. The wheel is the *starting* matrix; real numbers come from telemetry (section 6).

## 4. Reactions: what two elements do together

Reactions follow Genshin's model, simplified for PvP **[Wiki]**: the first element leaves an **aura** on the target; a second element **triggers** a reaction and consumes some of it.

| Reaction | Aura + trigger | Kind | Effect | Per-target cooldown |
|---|---|---|---|---|
| Steam | Fire ↔ Ice | Cancel | Both removed; 3 s steam cloud (sight block, tiny damage). Fire and ice can't coexist even when Steam is on cooldown | 5 s (Deepwoken Flashboil uses 5 s) |
| Shatter | Ice ↔ Lightning | Transform | Posture burst (15) + small damage | 6 s |
| Swirl | Fire / Ice / Lightning / Shadow + Wind | Spread | Spreads the aura to others within 8 studs at half strength, plus a push | 3 s |
| Conduct | Metal + Lightning | Detonate | All rods detonate (4 damage per rod), chains to rod-bearers within 15 studs | 8 s |
| Brittle Steel | Metal + Ice | Transform | Armour break for 4 s | 8 s |
| Boil | Blood + Fire | Detonate | Blood Poison cashed out as damage (6 per unit) | 10 s |
| Shadowflame | Shadow + Fire | Transform | Next burn also drains Ether (Deepwoken's Twisted Puppets hybrid does this) | 6 s |

Blood has only one reaction on purpose: its identity is a self-contained duel engine, and Bloodrend in Deepwoken barely combos with others. Wind never lingers as an aura (like Genshin's Anemo), so it can only trigger.

**Status hooks are not reactions.** "Posture break on a chilled target freezes it" and "chilled targets can't heal" are rules on a single status. Keep them in the status definition ([[Status Effects]]), not in the reaction table.

### Reaction rules **[Rule of thumb]**

| Rule | Value | Why |
|---|---|---|
| Reactions per hit | 1 | One readable event per hit ([[Elemental Reaction VFX]]) |
| Auras per target | 2 | Two overhead pips are readable; three aren't |
| Element application cooldown (ICD) | 2.5 s or every 3rd hit, per attacker and move group | Genshin's standard ICD; stops multi-hit moves spamming reactions |
| Per-target reaction cooldown | 5-10 s | Deepwoken steam uses 5 s; stops one player looping two elements |
| Reaction value | ≤ 10-15% of the combo it sits in | A reaction is a bonus for setup, not the win condition |
| Reaction-made applications | Can't spread again | No chain loops in team fights |
| Unblockable reaction damage | ≤ 2-3% max HP | Deepwoken's steam is unblockable, so it must stay small |

## 5. Multi-element builds

| Model | Example | Good | Bad |
|---|---|---|---|
| Point-budgeted breadth | Deepwoken: up to 2 attunements at creation, more learned later, each costs investment; attunement-less gets +10 points **[Wiki]** | Breadth has a real price; respec rules apply | Players can't see the "right" split |
| Hybrid paths | Deepwoken Flashboil (30 Flamecharm + 30 Frostdraw) makes steam; Twisted Puppets (40 + 40) blends shadow and flame **[Wiki]** | Two-element identity is a deliberate, named build | Balance surface grows with every pair |
| Team composition | Genshin: four characters, swap to combine elements | Reactions are teamwork | Doesn't fit 1v1 duels |
| Spell crafting | Magicka: 8 base elements, combine up to 5, opposites can't mix **[Wiki]** | Huge expression | Unbalanceable for PvP |

**Our model [Rule of thumb]:** one **primary** element (full move list, full scaling) and an optional **secondary** (tier-1 moves only, about 60% scaling). Choosing no element gives a flat stat refund, like Deepwoken's 10 points. Self-reactions (both elements from one player) are allowed but go through the same per-target cooldown, so a dual-element build gets one reaction every 5-10 s, not one per combo. In 2v2 the per-target rule lets teammates combo elements. That rewards teamwork without double-dipping. Teams still go through [[Team Fights and Outnumbered Combat]] and [[Friendly Fire and AoE Rules]].

## 6. Balancing elements

1. **Bucket telemetry by element** (primary, secondary, none) as the archetype label in [[Build Meta Management and Telemetry]]. Track win rate with a confidence interval, pick rate, and the element × element matrix.
2. **Act only when the whole 95% interval leaves 45-55%.** With 7 elements there are 21 matchup cells; at ±3% each cell needs about 1,068 games, so roughly 22,000 decided duels for a full matrix. Until then, balance overall win rates, not cells.
3. **Nerf the outlier move, not the element.** If Fire is at 56%, find the move driving it ([[Power Budget and Kit Balancing]]). Count reaction damage as follow-up in the move's budget.
4. **Watch reaction share.** Log the share of damage from reactions per element pair. If one pair's reactions exceed 15% of its damage, raise that reaction's cooldown first, then its numbers.
5. **Change matchups by changing verbs.** If Ice crushes Lightning, shorten the no-roll window (verb), don't add lightning resistance (label).
6. Tune live with [[Live Tuning and Balance Configs]]; the reaction table is plain data, so a cooldown change doesn't need a code change.

## Common mistakes

- Elements that only differ in colour and damage numbers.
- A type chart with 2× damage multipliers in a duel game. One element becomes unplayable against another.
- An element with no designed weakness, or a weakness the game never tests (fire with a long dash).
- Deception with no tell: invisible windups, decoys with hurtboxes and sounds identical to the real body.
- Reactions on every hit: multi-hit moves with no application cooldown turn reactions into a damage aura.
- Self-reaction loops: one player alternating fire and ice for constant steam.
- Three or more auras per target, so nobody knows which reaction comes next.
- Status hooks hidden in the reaction table, so designers can't find the freeze rule.
- Balancing one matchup cell from 80 games.
- Elemental immunity on gear.

## Checklist

- [ ] Each element has one verb sentence, a victim status, a self-side mechanic, a designed weakness and a universal answer.
- [ ] The "never gets" list is written and checked in kit reviews.
- [ ] Matchup wheel written; no cell designed past 60/40; uniform-pick expected rates inside 45-55.
- [ ] Reaction table is data, with one reaction per hit, 2 auras max, ICD and per-target cooldowns ([[Elemental Reactions as Data]]).
- [ ] Reaction VFX are short and distinct ([[Elemental Reaction VFX]]).
- [ ] Primary/secondary rules and their cost decided; no-element option compensated.
- [ ] Telemetry buckets by element; act only on intervals outside 45-55.
- [ ] Reaction share of damage logged per element pair.

## Sources

- Deepwoken Wiki via the MediaWiki API (read 2026-11-05): Attunements (two at creation, attunement-less +10 points, hybrid paths), Flamecharm (identity, weakness, burn numbers, Flashboil 30/30 and 5 s steam cooldown, Twisted Puppets 40/40), Frostdraw (Chill, Frozen Legs 0.75 s, Fragile Freeze, Frostbite, Reclaimed Glass 10%), Thundercall (identity, Electrified), Galebreathe (identity, Winded, Suffocate), Shadowcast (Ether drain, lower damage), Ironsing (rods, pull, Conductor), Bloodrend (identity, counter advice, Blood Poison thresholds), Status Effects (Burn, Shock, Chill, Frozen, Winded, Suffocate): https://deepwoken.fandom.com/wiki/Attunements · https://deepwoken.fandom.com/wiki/Status_Effects
- Genshin Impact Wiki: Elemental Reaction, Elemental Gauge Theory, Internal Cooldown: https://genshin-impact.fandom.com/wiki/Elemental_Reaction · https://genshin-impact.fandom.com/wiki/Internal_Cooldown
- Magicka Wiki, Elements (opposites, lightning double damage vs wet and armoured): https://magicka.fandom.com/wiki/Elements
- Divinity Wiki, Status Effects (Original Sin 2): https://divinity.fandom.com/wiki/Status_Effects_(Original_Sin_2)
- LihFolk Vault V2: Status Effects Buffs and Stacking Rules (sum percent adds, clamp slows, DR per category)

Related: [[Elemental Reactions as Data]] · [[Elemental Reaction VFX]] · [[Elements in Deepwoken Genshin and DOS2]] · [[Element Themes]] · [[Status Effects]] · [[Ability Kit Design Principles]] · [[Build Meta Management and Telemetry]] · [[Deepwoken Builds and Progression]] · [[Combat Systems MOC]]
