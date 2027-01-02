---
tags: [breakdown, elements, attunements, reactions, surfaces, deepwoken, genshin, divinity-original-sin-2, magicka, status-effects, design]
source_confidence: medium (all game facts from fan wikis read through their MediaWiki APIs on 2026-11-05: Deepwoken Wiki, Genshin Impact Wiki, Divinity Wiki, Magicka Wiki; Genshin gauge numbers are community research, not official; the Divinity surfaces page found describes Original Sin 1 and is flagged; no video sources)
updated: 2026-11-05
---
# Elements in Deepwoken Genshin and DOS2

> [!tldr]
> - **Deepwoken** makes each attunement a full kit with one signature status (burn, chill, shock, winded, Ether drain, rods, blood poison). Cross-element interaction is **opt-in through hybrid talents** (Flashboil 30/30 makes steam; Twisted Puppets 40/40 blends shadow and flame), not a global reaction system. Readable, slow to learn, easy to balance per attunement.
> - **Genshin** has a global **aura → trigger** system: the first element lingers as a decaying aura, the second consumes it in a reaction. Gauge units, an 80% aura tax, reaction coefficients (2, 1, 0.5), a 2.5 s / 3-hit application cooldown and a priority table make it deterministic. Built for PvE and team swapping.
> - **Divinity: Original Sin 2** puts elements **on the ground and in the air**: water, blood, fire, oil, poison, steam. Surfaces combine (fire + water = steam; electrified water stuns; frozen water knocks down). Statuses are gated by armour, and hard CC grants immunity to other statuses.
> - **Magicka** treats elements as spell ingredients with **opposites that can't combine** and element-type priority (beam over projectile over spray). Lightning does double damage to wet or armoured targets: a hard counter that works in co-op chaos and would break a duel.
> - For your game: take Deepwoken's one-verb-per-element kits, Genshin's aura/trigger/ICD data model (simplified to one reaction per hit), DOS2's "opposites cancel" and "hard CC blocks other statuses", and Magicka's opposites rule. Leave type multipliers and big persistent surfaces. Design side: [[Elemental Mechanics Design]].

Labels: **[Wiki]** fan wiki statement (paraphrased) · **[Community]** community research hosted on a wiki · **[Unverified]** single source or second-hand.

## 1. Deepwoken: attunements as kits

### How elements are acquired and costed **[Wiki]**

- Four base attunements (Flamecharm, Frostdraw, Thundercall, Galebreathe) at character creation; three more (Shadowcast, Ironsing, Bloodrend) unlocked in the world and then permanently available.
- Up to **two** at creation; more can be learned from trainers with elemental ingredients. Each costs investment points, so breadth costs depth. Choosing **none** refunds 10 points.
- Attunements can't be unlearned except by wiping. Mantra levels unlock at 20/40/60/80 investment.
- Mantra slots: 3 combat, 1 mobility, 1 support, 1 wildcard ([[Kit Structures in TSB JJS and Deepwoken]]).

### Identity per attunement **[Wiki]**

| Attunement | Identity | Signature status | Notable numbers and rules |
|---|---|---|---|
| Flamecharm | Damage over time and area; close-range hits are easy; few horizontal movers | Burn | 3.33 per tick, 2.4 ticks/s (8 DPS at 0, 12 at 100 investment); stops base passive regen; rolling, sliding, water or rain put it out with 2 s burn immunity; burn can't be applied to an already burning target |
| Frostdraw | Area denial and debuffs; slightly slower; defensive | Chill (slow) → Frozen | Frozen: can't move, block, parry or dodge; any non-Frostdraw hit shatters it; mash or Vent to escape. Frozen Legs: chill stops rolling for its first 0.75 s. Frostbite: chilled enemies can't heal. Chill doesn't go through block without a talent |
| Thundercall | Speed, stuns, movement, unpredictability | Shock; Electrified (talent) | Shock: 1 s stun that breaks hyperarmor, 25% slow, posture regen off 1 s; only about 0.1 s more than the 0.9 s base hitstun |
| Galebreathe | Movement, projectiles, big areas, lowers attack speed | Winded; Suffocate | Winded -5% swing speed (-15% Specter path); Suffocate blocks mantras and ticks 1 damage; flourishing into a wall suffocates (talent); Air Force forces the target to stop blocking |
| Shadowcast | Drains Ether and returns it to the caster; slightly lower damage | Stacking black particles | Shadow Travel teleport costs Ether, or health at longer ranges |
| Ironsing | Stack Metal Rods, then Pull | Metal Rods | Rods last 30 s each, 5 to pull (10 with talents); 3+ rods slow dodges (talent); Conductor rod reverses the victim's next elemental mantra back onto them; flourish steals armour (Scrapsinger) |
| Bloodrend | Ramps in long fights; counters enemy sustain while sustaining | Blood Poison (on the blood bar) | 40% → 25% anti-heal; 50% → 12.5% less damage dealt; temporary health on hit; counter it by staying close, since it lacks quick close-range casts |

### Interactions between elements **[Wiki]**

| Interaction | Rule | Kind |
|---|---|---|
| **Flashboil** (30 Flamecharm + 30 Frostdraw) | Frost damage on a burning target, or fire damage on a chilled one, removes burn and makes a stationary steam cloud: 2 typeless damage per tick at 6 ticks/s, unparryable and unblockable, lasts 5 s, 5 s per-target cooldown | Cancel into a zone |
| **Boiling Point** (needs Flashboil) | A fire mantra on your steam cloud detonates it for 10 typeless area damage | Detonate |
| **Twisted Puppets** (40 Flamecharm + 40 Shadowcast) | Shadow damage applies Shadow Burn (75% weaker); burn becomes Puppet Burn (87.5% weaker) that drains Ether and spawns puppets | Hybrid path |
| **Cool Head** style rules | Some talents block or halve burn on yourself | Status hook |
| **Conductor rod** (Ironsing) | Reverses the elemental effect of the victim's next mantra back onto them | Counter to casting |
| **Flame Blind + Concussive Flash** | Blind upgraded to Daze | Status upgrade |
| Shadowcast grab | Extinguishes burn on the grabbed target | Status hook |

**Lesson:** Deepwoken gets cross-element depth from **named build choices**, so each interaction is balanced for the players who paid for it. The cost is that most players never see a reaction.

## 2. Genshin Impact: the aura model

### Core rules **[Wiki, Community]**

- Applying an element leaves an **aura** that decays. A second element applied to it triggers a **reaction** and consumes part or all of the aura.
- Pyro, Hydro, Electro, Cryo and Dendro can leave auras; **Anemo and Geo can't**. They only trigger (Swirl, Crystallize).
- **Gauge units** (1, 1.5, 2, 4, 8) measure application strength. The aura gets 80% of it ("aura tax"). Base duration is `2.5 × gauge + 7` s (1U → 9.5 s, 2U → 12 s, 4U → 17 s).
- Reaction cost: `aura − coefficient × trigger`. Coefficient 2 for forward Melt, forward Vaporize and Dendro Bloom; 0.5 for reverse Melt and Vaporize, Hydro Bloom, Crystallize and Swirl; 1 for Overloaded, Superconduct, Frozen and Quicken.
- **Amplifying** reactions (Melt, Vaporize) multiply the triggering hit by 2× (forward) or 1.5× (reverse). **Transformative** reactions (Overloaded, Superconduct, Swirl, Shatter and others) deal their own damage that can't crit and scales on level and Elemental Mastery.
- **Internal cooldown (ICD):** most abilities apply their element on the 1st hit, then on every 3rd hit or after 2.5 s, counted **per attacker and per target**. The 3-hit reset doesn't restart the 2.5 s timer.
- **Simultaneous auras:** a published priority table per applied element decides which reaction fires first; leftover gauge can trigger the next.
- **Frozen** (Hydro + Cryo) immobilises; a blunt or Geo hit on a frozen target triggers **Shatter**. Most bosses are freeze-immune.
- The wiki's trivia says the reaction system was designed before combat numbers, as modular and intuitive rules (citing a developer video) **[Unverified: second-hand from a video]**.

### Reaction grid (simplified) **[Wiki]**

| Aura ↓ / trigger → | Pyro | Hydro | Electro | Cryo |
|---|---|---|---|---|
| Pyro | · | Vaporize 2× | Overloaded | Melt 1.5× |
| Hydro | Vaporize 1.5× | · | Electro-Charged | Frozen |
| Electro | Overloaded | Electro-Charged | · | Superconduct |
| Cryo | Melt 2× | Frozen | Superconduct | · |

Anemo on any of these: Swirl (spreads the element). Geo on any: Crystallize (a shield pickup).

**Lesson:** the aura/trigger/ICD model is exactly the right *data model*: it's explicit, order-independent and tunable. Its PvE assumptions (2× multipliers, long auras, four-character swapping, multiple reactions per hit) don't fit a 1v1 parry game. [[Elemental Reactions as Data]] keeps the model and drops those assumptions.

## 3. Divinity: Original Sin 2: elements in the world

### Surfaces and clouds

The surface page found on the Divinity Wiki describes **Original Sin 1**; DOS2 keeps the same core interactions and adds blessed and cursed versions **[Wiki, partly DOS1]**:

| Surface or cloud | Effect | Combines with |
|---|---|---|
| Water / blood | Wets characters | Freeze it → icy surface that knocks down; electrify it → stuns |
| Fire | Burning | Water douses it and makes steam |
| Oil | Slows | Fire ignites it (fire surface + smoke) |
| Poison cloud | Poisons | Fire makes it explode |
| Steam cloud | Blocks sight, allows movement | Can be electrified to stun everyone inside |
| Smoke | Blocks line of sight | Wind clears it |

### Status logic in DOS2 **[Wiki]**

- Elemental statuses are normally **resisted while the matching armour is above 0**. Armour is a gate, not a percentage.
- **Wet** ignores armour and immunities; it lowers air and water resistance. **Burning turns Wet into Warm.**
- **Stunned** comes from **Shocked twice** or **Shocked + Wet**. Chilled → Frozen likely follows the same build-up pattern, but the pages read here don't state it **[Unverified]**.
- **Frozen** makes the target immune to bleeding, poison, shock, stun, sleep and more; **Stunned** makes it immune to frozen. Hard CC states block other hard CC.
- Blessed and cursed surfaces change the effect (cursed fire is necrofire that can't be put out).

**Lesson:** two rules transfer well to real-time PvP: **opposites cancel** (burning dries wet; fire melts ice), and **a hard-CC state blocks other hard CC** (no frozen-into-stunned chains). Big persistent surfaces don't: in a 3D melee game they turn into camping zones and cost a lot to replicate and draw ([[Walls Ledges and Hazards in Combat]] has the hazard rules).

## 4. Magicka: elements as ingredients **[Wiki]**

- Eight base elements (water, lightning, life, arcane, shield, earth, cold, fire) plus three combinations (water + fire = steam, water + cold = ice, water + arcane = poison).
- **Opposites can't be queued together**: water/lightning, life/arcane, cold/fire, earth/lightning, shield/shield. Adding an opposite cancels the existing element.
- **Element type priority** decides the spell's form: arcane's beam overrides water's spray; earth's projectile overrides ice shards.
- Lightning deals **double damage to wet and armoured targets** and jumps to nearby units; cold freezes wet targets.

**Lesson:** the opposites rule is a clean, explainable way to stop impossible combinations, and it maps directly to our `opposes` field. The double-damage interactions are hard counters, fine for friendly-fire chaos and wrong for a duel.

## 5. Side by side

| Question | Deepwoken | Genshin | DOS2 | Magicka |
|---|---|---|---|---|
| Where elements live | On the victim (statuses) | On the victim (auras) | On the ground, in clouds, on the victim | In the caster's spell queue |
| How they combine | Hybrid talents only | Any aura + trigger | Surface + element, status + status | Queue combinations |
| Counter model | Per-attunement weaknesses, universal answers (roll out burn, Vent out of ice) | Element resistance, freeze-immune bosses | Armour gates statuses | Opposites, shields |
| Spam control | Burn can't stack on burning targets; 5 s steam cooldown | ICD 2.5 s / 3 hits per attacker and target | Turn-based | Cast time |
| Fit for 1v1 real-time PvP | High | Medium (data model yes, numbers no) | Low (turn-based) | Low |

## 6. Take / leave for your game

| Take | From | Where it lands |
|---|---|---|
| One verb + one signature status per element | Deepwoken | [[Elemental Mechanics Design]] section 2 |
| Universal answers (roll out burn, Vent out of freeze, block stops chill) | Deepwoken | Same, section 2 |
| Aura / trigger / gauge / coefficient as data | Genshin | [[Elemental Reactions as Data]] |
| ICD per attacker and target | Genshin | Same |
| Priority table for simultaneous auras | Genshin | Same (one reaction per hit) |
| Per-target reaction cooldown | Deepwoken Flashboil | Same |
| Opposites cancel | DOS2, Magicka | `opposes` field |
| Hard CC blocks other hard CC | DOS2 | [[Crowd Control Diminishing Returns]] |
| Hybrid builds as named choices with a stat price | Deepwoken | Primary/secondary rule |
| Element pips on the target | Genshin | [[Elemental Reaction VFX]] |

| Leave | Why |
|---|---|
| 2× amplifying reactions | One reaction decides a duel |
| Long auras (10-17 s) | Fights are 20-30 s; auras would always be up |
| Big persistent surfaces | Camping, replication and draw cost |
| Damage multipliers vs a type | Hard counters break 45-55% matchups |
| Unblockable 5 s steam | Too long for a parry game; we use 3 s and tiny damage |

## Gaps

- No official Deepwoken statement on design intent for elements; all identity text is wiki-written.
- Genshin gauge numbers are community research (the wiki labels the page as such).
- The DOS2 surfaces page found was the DOS1 page; DOS2 surface specifics (blessed/cursed variants, exact durations) weren't read.
- No written source found on PvP balance of elemental systems specifically; the 45-55% band and ±4 point edges are our rule of thumb, checked only by arithmetic.

## Common mistakes

- Copying Genshin's numbers into a duel game along with its model.
- Assuming Deepwoken has a global reaction system; it doesn't, and most interactions are talent-gated.
- Treating DOS1 surface pages as DOS2 facts.
- Reading "lightning beats water" type rules from PvE games as balanced PvP design.

## Checklist

- [ ] Each borrowed rule mapped to a design or data note.
- [ ] Every "leave" item checked against our element design before a kit review.
- [ ] Wiki facts re-checked when the games patch (Deepwoken patches attunements often).

## Sources

- Deepwoken Wiki via the MediaWiki API (read 2026-11-05): Attunements, Flamecharm, Frostdraw, Thundercall, Galebreathe, Shadowcast, Ironsing, Bloodrend, Status Effects: https://deepwoken.fandom.com/wiki/Attunements · https://deepwoken.fandom.com/wiki/Status_Effects
- Genshin Impact Wiki: Elemental Reaction, Elemental Gauge Theory, Simultaneous Reaction Priority, Internal Cooldown, Frozen: https://genshin-impact.fandom.com/wiki/Elemental_Reaction · https://genshin-impact.fandom.com/wiki/Elemental_Gauge_Theory · https://genshin-impact.fandom.com/wiki/Internal_Cooldown · https://genshin-impact.fandom.com/wiki/Frozen
- Divinity Wiki: Original Sin Environmental Effects (DOS1), Status Effects (Original Sin 2), Wet (Status), Shocked (Status): https://divinity.fandom.com/wiki/Original_Sin_Environmental_Effects · https://divinity.fandom.com/wiki/Status_Effects_(Original_Sin_2)
- Magicka Wiki, Elements: https://magicka.fandom.com/wiki/Elements

Related: [[Elemental Mechanics Design]] · [[Elemental Reactions as Data]] · [[Elemental Reaction VFX]] · [[Status Effects in Reference Games]] · [[Deepwoken Builds and Progression]] · [[Deepwoken Mantra VFX Language]] · [[Game Breakdowns MOC]]
