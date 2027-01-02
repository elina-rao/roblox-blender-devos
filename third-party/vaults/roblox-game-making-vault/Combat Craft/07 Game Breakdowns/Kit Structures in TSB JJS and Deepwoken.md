---
tags: [breakdown, kit-design, tsb, jjs, deepwoken, mantras, awakening, moveset, comparison]
source_confidence: medium (all three games read from their Fandom wikis through the MediaWiki API on 2026-11-05; wiki values are community-maintained and change with patches; ratios are computed here; no footage watched for this note)
updated: 2026-11-05
---
# Kit Structures in TSB JJS and Deepwoken

> [!tldr]
> - **TSB**: fixed character = shared 4-hit M1 + **4 skills** (10–20 s cooldowns, 7–30% HP each) + **passive** + **awakening** that swaps in a new moveset. Identity comes from one rule per character (Garou: armor on every landed skill; Saitama: unblockable direct hits, double meter gain, ult moves that one-shot but are single-use).
> - **JJS**: fixed character = M1 + **4 skills** (14–20 s) + a **Special** key with its own rule + **awakening** (60 s for Vessel) that replaces all four skills and changes M1s. Almost every skill has **variants** (air, interruption, timing "use twice", chain), and the wiki tags every move with properties (unblockable, 360-blockable, interruptible, bypasses ragdoll, melee/bullet).
> - **Deepwoken**: the player builds the kit. Default **6 typed mantra slots** (3 combat, 1 support, 1 mobility, 1 wildcard), 13 mantras from draws over a character's life, 5 upgrade levels per mantra (one per 20 stat points), **modifiers** that trade one stat for another and add Ether cost, and **sparks** that change a mantra's behaviour. Damage scales with stat investment by a published formula.
> - For your game: take TSB/JJS's **fixed slot grammar and one identity rule**, JJS's **variants and property tags**, and Deepwoken's **typed slots and trade-off modifiers** if builds are customisable.

Labels: **[Wiki]** Fandom via MediaWiki API, 2026-11-05 · **[Computed]** · **[Opinion]** our reading.

## 1. Side by side

| | TSB | JJS | Deepwoken |
|---|---|---|---|
| Who builds the kit | Developer (character pick) | Developer (character pick) | Player (mantra draws, slots, mods) |
| Basic attack | 4-hit M1, last hit knocks back; some characters change it (Garou's launches higher) | M1 string with uptilt/downslam variants; awakening can rewrite M1s | 3 swings + automatic flourish ([[Deepwoken Mechanics Reference]]) |
| Skills | 4 | 4 + Special key | 3 combat + 1 support + 1 mobility + 1 wildcard (more via Oath or talent) |
| Cooldowns | 10–20 s (two characters read) | 14–20 s; Special 2 s (Vessel) | 8–20 s typical (vault reference) |
| Damage per skill | 7–30% HP | 10–17.5 of 85 HP (12–21%) | Base × stat scaling; ranged falloff from 30 studs |
| Resource | Cooldown only | Cooldown; some specials cost awakening meter | Ether per cast; modifiers raise the cost |
| Feint | Not covered in the pages read | Vessel's Special cancels any windup, no endlag, skill stays off cooldown | M2 at cast: costs Ether, no cooldown |
| Climax | Awakening (meter), new moveset | Awakening (meter), new moveset, heals | Big mantras; no meter ultimate |
| Identity tool | Passive + one rule | Special + variants | Element status effects + build |

## 2. TSB: four skills, a passive, an awakening [Wiki]

### Hero Hunter (Garou)

| Move | Role | Damage | CD | Key rule |
|---|---|---|---|---|
| M1 | Starter/filler | 14% over 4 hits | 2 s | Final hit launches higher than other characters' (passive "Martial Artist") |
| Flowing Water | Starter | 24% | 17 s | Lunge, then a locked 10-hit chest flurry; extra knockback if blocked; armor |
| Lethal Whirlwind Stream | Grab ender | 18% (28% variant) | 20 s | Neck grab and drag; variant when thrown from height; armor; variant can be evaded out of |
| Hunter's Grasp | Throw / positional | 10% + 12% on collision | 15 s | Throws the target the way you face; more damage into surfaces; armor |
| Prey's Peril | Counter | 21% | 17 s | Guard pose; if hit, drags the attacker into a juggle; reflects projectiles (no armor on that variant); fails if turned away |

- **Passive "Siphon"**: heals 20–50% HP depending on which move scores the kill. Rewards finishing with specific moves.
- **Identity rule**: every skill grants armor once it lands. The wiki calls the character one of the easiest to combo with, good for beginners and experts.
- **Awakening "Rampage"** (40 s): an opening ground smash (15–30% by distance, bypasses most armor), a new moveset including an unblockable barrage that can be countered, and **The Final Hunt** at 68% that is **one use** per awakening.

### The Strongest Hero (Saitama)

| Move | Role | Damage | CD | Key rule |
|---|---|---|---|---|
| M1 | Filler | 14% over 4 hits | 2 s | 4th hit knocks back |
| Normal Punch | Ender | 30% (11% ranged) | 20 s | Direct hit unblockable, ragdoll; ragdoll cancel avoids the fall damage |
| Consecutive Punches | Extender | 15% | 15 s | Hits ragdolled players |
| Shove | Utility | 7% | 10 s | Unblockable; reflects most projectiles if timed |
| Uppercut | Launcher | 15% | 20 s | Unblockable; the victim can still ragdoll-cancel |

- **Passive**: ultimate meter fills **twice as fast**.
- **Identity rule**: three of four skills are unblockable on a direct hit; the wiki notes the base kit has almost no armor (only a wall combo).
- **Awakening "Serious Mode"**: lasts until a move is used; **no HP regen** while active. Four one-shot ultimate moves (Death Counter: a 10 s invisible counter; Table Flip; Serious Punch; Omni-Directional Punch), each **one use** per awakening.
- **Finishers**: each skill has a kill animation that triggers below an HP threshold (10–20%). Pure presentation that makes the kill feel authored.

### TSB lessons [Opinion]

1. **Three of four skills unblockable** works only because the kit has no armor and no projectile answer except a timed shove. Strength and weakness come as a pair.
2. **Single-use ultimate moves** cap the damage of a one-shot ult without lowering its spectacle.
3. **HP-threshold finishers** reward the kill without affecting balance.
4. **Kill-based healing** keeps a winner in a free-for-all going; in a duel game it would snowball.

## 3. JJS: four skills, a Special, variants everywhere [Wiki]

Vessel (Yuji / Sukuna), HP 85.

| Move | Role | Damage | CD | Variants and rules |
|---|---|---|---|---|
| Special: Combat Instincts | Feint tool | — | 2 s | Cancels an M1 or skill windup with no endlag and keeps the skill off cooldown; near a throwable it punches the object forward (costs 3% awakening meter) |
| Cursed Strikes | Starter | 17.5 | 14 s | Slide in, flurry, stun; bullet i-frames during the flurry; saves the M1 count; air variant is an unblockable dropkick that grounds the target |
| Crushing Blow | Grab | 12 | 15 s | Unblockable; slams twice then launches; whiff makes a weak shockwave; air variant dashes through the air (feint it to use the hop as mobility) |
| Divergent Fist | Ender / anti-press | 10 (5 + 5) | 18 s | Punch, then a **delayed** second impact; if the delayed impact interrupts an action it stuns instead of ragdolling; **press again on the white flash for Black Flash** (10, or 20 on interrupt); Black Flash on the back chains up to 4 times and refreshes side dash |
| Manji Kick | Counter | 8.5 | 20 s | 0.6 s window; counters melee with a kick and bullets with a dodge-in |

- **Awakening "King of Curses"** (60 s, heals 45 HP): all four skills replaced; M1s become 24-stud slashes (3× the range) but **blockable from all sides**, and uptilt/downslam are disabled. The Special becomes Cleave, a grab dealing 40% of current HP (minimum 10).
- **Property tags** on every move: unblockable / 360-blockable / semi-blockable, interruptible, bypasses ragdoll, melee / bullet, bullet armor, no evasive, no lock-on. This is the clearest public example of counterplay written as data.
- **Roster shape** (Characters page): 15 finished characters, each listed as 4 numbered skills + a Special + an awakening set of 4.

### JJS lessons [Opinion]

1. **Variants multiply depth without adding buttons.** Air, interrupt and timing versions give each slot 2–4 behaviours.
2. **The delayed second hit** (Divergent Fist) beats players who press buttons right after blocking: a built-in anti-mash.
3. **Timing upgrades** (Black Flash) are the skill ceiling; the base move is the floor.
4. **The Special as identity**: one key per character with a rule nobody else has.
5. **Awakening trades**: range for 360° blockability, a heal for a fixed 60 s.

## 4. Deepwoken: build-your-own kit [Wiki]

| System | Rule |
|---|---|
| Getting mantras | A Whisper Draw at Power 2, 4, 6, 8, 9, 10, 12, 14, 16, 18, 19 and 20, plus one bonus draw: 13 in total. Each draw can be swapped for 2 talents instead |
| Slots | 3 combat, 1 support, 1 mobility, 1 wildcard by default. Wisp mantras take the support slot unless a talent unlocks a wisp slot. Extra slots from an Oath or the 35-Mind talent |
| Stars | 1–3 stars per mantra, tied to its stat requirement and strength |
| Levels | 1–5; each level needs 20 more points in the governing stat and costs notes (1,000 total, 1,500 at a guild Songwright). Some mantras become **instant guard breaks at level 5** |
| Regular modifiers | Each trades one stat for another: size vs speed, range vs size, duration vs range, speed vs duration; AoE vs duration. Basic +2/−1, upgraded +3/−1. Each adds 10 or 20 Ether cost. Max 18 mods, 3 per type |
| Sparks | Mantra-specific modifiers that change *behaviour* (more projectiles, homing, detonation, a shorter-range faster swap). Applying an incompatible spark destroys it and the other mods in that attempt |
| Damage scaling | `Base × (1 + Scaling/1000 × Investment × (1 + Songchant × 0.075))`; attunement-less mantras mostly scale at 1.65, attuned ones at 2.75 |
| Cancel | M2 right after cast: costs the Ether, doesn't start the cooldown |
| Ranged | Falloff from 30 studs, full ranged resistance at 60 |

**Element identities** (each element's mantras share a theme and a status):

| Element | Kit identity |
|---|---|
| Flamecharm | Large area denial and crowd control; burn |
| Thundercall | Fast, quickly recharging spells; short startups for closing distance; shock |
| Frostdraw | Slows, freezes and ice walls that reshape the arena; chill |
| Galebreathe | Mobility and close-range combos; slows attack speed; can stop the target casting mantras |
| Shadowcast | Drains enemy Ether into your own |
| Ironsing | Widest-ranged mantras; punishes mistakes; armor siphon and pull rods |
| Bloodrend | Debuffs through blood poison; can kill through blood loss |

Physical (attunement-less) mantras follow the core stats: Strength and Weapon mantras lean offensive, Charisma and Fortitude lean support and debuff.

### Deepwoken lessons [Opinion]

1. **Typed slots stop degenerate builds** (no six-nuke loadouts).
2. **Modifiers trade, they don't add**: every +2 costs −1 somewhere plus Ether. A good model for customisation without power creep.
3. **Sparks change shape, not size.** Behaviour changes keep builds varied without raising the damage budget.
4. **Element = status**: one status per element gives a whole family of moves an identity, and counterplay (cleanse, avoid stacking).
5. **Scaling has a published formula**, so players can reason about builds.

## 5. Take / leave for a Deepwoken-style R6 anime PvP game

| Take | From | Leave | Why |
|---|---|---|---|
| Fixed 4 skills + ultimate per character | TSB, JJS | — | Readable; easy to balance ([[Ability Kit Design Principles]]) |
| One identity rule per kit, paired with a weakness | TSB (armor vs unblockable) | Kill-based healing in duels | Snowballs in 1v1 |
| Special key with a rule | JJS | A free feint with only a 2 s cooldown | Too cheap for a parry-centric game ([[Feint and Mix-up Design Across Games]]) |
| Variants (air, interrupt, timing) | JJS | — | Depth without buttons |
| Move property tags as data | JJS wiki | — | Counterplay you can test ([[Move Roles and Counterplay]]) |
| Single-use ult moves | TSB | One-shot ultimates | Our OTK target caps the ult at about 30% |
| HP-threshold finisher animations | TSB | — | Cosmetic payoff ([[Death and Execution Animations]]) |
| Typed slots, trade-off modifiers, behaviour sparks | Deepwoken | 13-draw random acquisition for a PvP-first game | Randomness fights balance in ranked |
| Element statuses | Deepwoken | Stat-scaled damage in ranked | Equalise stats in ranked (as GPO does in BR, [[Reference Game Comparison]]) |

## Common mistakes

- Copying a TSB kit's damage (55–75% HP across four skills) into a slower, parry-centric game, so one rotation kills ([[Power Budget and Kit Balancing]]).
- Copying unblockables without the matching "no armor" weakness.
- Adding variants without telling players: every variant needs its own tell.
- Customisable builds with untyped slots.
- Modifiers that only add power.

## Checklist

- [ ] Slot grammar chosen (fixed like TSB/JJS, or typed like Deepwoken).
- [ ] Each kit has one identity rule and a matching weakness.
- [ ] Variants listed in the move sheet with their own tells ([[Move Sheet Template]]).
- [ ] Property tags defined game-wide.
- [ ] Ultimate rules: meter, single-use moves or duration, damage cap.
- [ ] If builds are customisable: typed slots, trade-off modifiers, behaviour-only sparks.

## Sources

- TSB Wiki (Fandom, MediaWiki API, 2026-11-05): [Hero Hunter](https://the-strongest-battlegrounds.fandom.com/wiki/Hero_Hunter) · [The Strongest Hero](https://the-strongest-battlegrounds.fandom.com/wiki/The_Strongest_Hero)
- JJS Wiki (Fandom, MediaWiki API, 2026-11-05): [Vessel](https://jujutsu-shenanigans.fandom.com/wiki/Vessel) · [Characters](https://jujutsu-shenanigans.fandom.com/wiki/Characters)
- Deepwoken Wiki (Fandom, MediaWiki API, 2026-11-05): [Mantras](https://deepwoken.fandom.com/wiki/Mantras) · [Mantra Modifiers](https://deepwoken.fandom.com/wiki/Mantra_Modifiers)
- LihFolk Vault V2: Case Study - The Strongest Battlegrounds; Teardown - Jujutsu Shenanigans

Related: [[The Strongest Battlegrounds Combat Breakdown]] · [[Jujutsu Shenanigans Combat Breakdown]] · [[Deepwoken Combat Breakdown]] · [[TSB Awakenings and JJS Domains Shot Breakdown]] · [[Grabs in TSB JJS and Deepwoken]] · [[Air Combos in TSB JJS and Deepwoken]] · [[Game Breakdowns MOC]]
