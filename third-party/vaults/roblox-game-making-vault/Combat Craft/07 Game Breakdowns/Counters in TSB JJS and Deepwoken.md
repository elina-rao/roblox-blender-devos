---
tags: [breakdown, counter, reversal, burst, evasive, tsb, jjs, deepwoken, comparison]
source_confidence: medium (all values from the three games' Fandom wikis read through the MediaWiki API on 2026-11-05; community-maintained and patch-dependent; TSB pages give cooldowns but no windows; no footage watched)
updated: 2026-11-05
---
# Counters in TSB JJS and Deepwoken

> [!tldr]
> - **TSB:** only two base kits have a counter (Hero Hunter's **Prey's Peril** and Blade Master's **Split Second Counter**, both 17 s). The big counters are **ultimate moves**: Saitama's **Death Counter** (10 s invisible window, guaranteed kill, one use) and Brutal Demon's **Death Blow** (125%, one use, slams anyway if not triggered). The wiki keeps **lists of moves that bypass Death Counter** on almost every character page: counterplay is written as data.
> - **JJS:** counters are a defined class with a **published counter × attack-type table** (melee, bullet, swarm, explosion, domain). Windows are listed: **0.35–1.1 s**. Many counters **cost nothing if they land** (Supernova, Eye Catching). Counters grant i-frames and **disable the victim's ragdoll cancel**.
> - **Deepwoken:** the wiki defines a counter as negating an attack and retaliating automatically without block, parry or dodge. Counters are **mantras** (Prediction, Punishment), **oath abilities** (Equalizer, Illusory Counter), a **weapon-crit enchant** (Unbidden Counter) and a **Resonance** (Payback, nicknamed "Full Counter"). Punishment is the best-documented: 0.2 s vulnerable windup, 0.55 s window, 0.7 s whiff endlag.
> - Shared lessons: counters are **narrow by attack type**, **refunded on success**, **countered by grabs, multi-hits and bypass moves**, and often **lock both players into a short cinematic**.

Labels: **[Wiki]** Fandom via MediaWiki API, 2026-11-05 · **[Computed]** · **[Opinion]**.

## 1. TSB [Wiki]

| Move | Kit | Damage | Cooldown | Behaviour | Weaknesses listed |
|---|---|---|---|---|---|
| Prey's Peril | Hero Hunter (Garou) base | 21% | 17 s | Hand at the face; on hit, drags to the attacker and juggles with jabs, last hit knocks back. Grants armor. Against a projectile it spins and reflects it (no armor on that variant, no timing needed) | Fails if the user turns away; its juggle can be countered by Prey's Peril, Split Second Counter, Death Counter and Death Blow |
| Split Second Counter | Blade Master base | 10% (30% AoE) | 17 s | Sword raised; on hit, dashes behind the attacker and sheathes; unblockable AoE on anyone near the target; doesn't ragdoll, so the user can combo after | Single target; doesn't deflect projectiles |
| Death Counter | Saitama awakening | Kill | One use (20 s with the private-server infinite-awakening setting) | **10 s window**, no visible indicator except HP regen; on trigger teleports behind, shows 死, punches for a guaranteed death | Can't counter Saitama's ults, The Final Hunt, Speedblitz Dropkick, Atomic Slash, Death Blow, or the last slam of Brutal Beatdown |
| Death Blow | Brutal Demon awakening | 125% (25–55% if missed) | One use | Bat raised; on hit, cutscene: block, shove, walk behind, slam into the ground. Usable during the windups of two other moves as bait. Has i-frames while playing. **Missed** or hit from far/ranged → slams anyway, uncounterable, bypasses most armor | Punished by long-range attacks (Flamewave Cannon, Incinerate) |
| Burst Out | Destructive Cyborg passive | 9–14% | Evasive | Ragdoll cancel on the ground explodes and stuns nearby | Can be blocked and triggers Death Counter / Death Blow |

**Counter-bypass as data.** Character pages note which moves "can be countered", which "bypass Death Counter", and which can't be countered at all (Atomic Slash; Sorcerer can't die to Death Counter while Infinity is up). The Cyborg page contradicts itself: one line says Burst Out can't be countered, another says it triggers Death Counter and Death Blow. Hero Hunter's page says every ult move except The Final Hunt can be countered by the two base counters. Deadly Ninja's page lists "no move that bypasses Death Counter" as a weakness.

**TSB lessons [Opinion]:**
1. A **hidden** counter is only fair as a **one-use ult with a published bypass list**.
2. **Bait counters with your own windups**: Death Blow can be fired during other moves' startups.
3. **A counter whose whiff still does something** (Death Blow's slam) removes the "just wait it out" answer; that's why it's single-use.
4. Counter-chains (counter the counter-attack) are fun but cascade; four moves can counter Prey's Peril's juggle.

## 2. JJS [Wiki]

### Counter × attack-type table (Mechanics tab)

✓ counters · ◯ evades or blocks without counter-attacking · ✗ can't.

| Counter (character) | Melee | Bullet | Swarm | Explosion | Domain |
|---|---|---|---|---|---|
| Manji Kick (Vessel) | ✓ | ✓ | ✗ | ✗ | ✗ |
| Door Guard (Restless Gambler) | ✓ | ◯ | ✗ | ✗ | ✗ |
| Parry (Mahoraga) | ✓ | ✓ | ✓ | ✓ | ✗ |
| Head Splitter (Perfection) | ✓ | ✓ | ✗ | ✗ | ✗ |
| Supernova (Blood Manipulator) | ✓ | ✗ | ✗ | ✗ | ✗ |
| Brothers (Switcher) | ✓ | ✗ | ✗ | ✗ | ✗ |
| Outburst (Cursed Partners) | ◯ | ◯ | ✗ | ✗ | ✗ |
| Vengeance (Head of the Hei) | ✓ | ✗ | ✗ | ✗ | ✗ |
| Eye Catching (Aspiring Mangaka) | ✓ | ✓ | ◯ if blockable | ◯ if blockable | ✗ |
| Shut Up! / Foresight (Aspiring Mangaka) | ✓ | ✗ | ✗ | ✗ | ✗ |
| Miracle (Lucky Coward) | ◯ | ◯ | ✗ | ✗ | ✗ |
| Turbulence (Sky Bender) | ◯ | ✗ | ✗ | ✗ | ✗ |

Two attacks (World Cutting Slash, Dismantle Net) are uncounterable by anything. A sixth "special" damage type is neither counterable nor adaptable.

### Windows, costs, rewards

| Counter | Window | Cooldown | Reward |
|---|---|---|---|
| Manji Kick | 0.6 s | 20 s | 8.5; kick vs melee, dodge-in vs bullets |
| Door Guard | 0.6 s | 16 s | 5 vs melee; doors just shatter vs bullets |
| Supernova | 0.6 s | 15 s if missed, **none if landed** | 14 + 4 Convergence orbs without spending awakening |
| Eye Catching | 0.75 s | 14 s, **none if landed** | Spin-dodge and knockdown; vs projectiles, travels to the shooter |
| Mahoraga Defense Mode Parry | 0.35 s (replaces M1) | — | 15; deflects some projectiles |
| Adaptation (Mahoraga) | 0.4 s | 5 s miss, **2 s success**, 15 s vs special domains | Heal 15, Ritual Bar refill, damage reduction vs that type (10% → 70% max) |
| Shut Up! | During the windup | 16 s | Speeds up the thrust and drops its endlag on miss |
| Foresight (awakening) | 1 s | 40% awakening on hit/miss, 80% if interrupted | 40 damage |
| Brothers (awakening) | 1.1 s | 45 s | 80 damage Black Flash, total i-frames after the swap, endlag after either way |

Rules from the Mechanics tab: a counter is a brief stance; if hit, the user gets i-frames, evades or blocks, then strikes back **while disabling the attacker's ragdoll cancel**. Patch history shows tuning by window and cooldown: Supernova's window was extended and it stopped going on cooldown on success, then its failed-cooldown was raised. Ten Shadows' patch log flips moves between counterable and not (Nue, Toad, Rabbit Escape, Max Elephant): **"counterable" is a balance lever**.

Readiness tell: Aspiring Mangaka's staff turns red as awakening fills, so careful opponents know Foresight is coming.

**JJS lessons [Opinion]:**
1. **Publish the type table.** Players learn exactly what each counter eats.
2. **Free on success, 14–20 s on miss** is the standard.
3. **Counters as Special-key or M1 replacements** (Door Guard as Special, Mahoraga's Parry replacing M1s) keep them in reach without a skill slot.
4. **Counterable flag per move** is tuned in patches like damage.

## 3. Deepwoken [Wiki]

| Counter | Source | Cost | Numbers | Behaviour |
|---|---|---|---|---|
| Punishment | Mantra (50 Heavy Weapon) | 30 Ether counter + 30 follow-up | 0.2 s windup (hit = cancelled), **0.55 s window, 0.7 s whiff endlag**; follow-up windup 0.35 s, still parryable | White circle on the torso turns red on catch. Recast for an AoE swing: 10–30 base + 40–100% of the countered damage by level; posture damage too |
| Prediction | Mantra (50 Intelligence) | 100 Ether | Upgrades lengthen the i-frames; Successive Prediction talent adds multi-hit coverage; Twelve Steps Ahead halves the cooldown on success (min 2 s), doubles it on whiff (max 30 s) | White pattern on the floor; deflects the attack back; can't proc on-hit effects |
| Unbidden Counter | Curse of the Unbidden enchant (replaces weapon crit) | 25% max Ether | **8 s cooldown, 6 s on success** | Stuns the attacker; slight hyperarmor and i-frames; +15% Ether, +30% posture; deals no damage |
| Equalizer | Oath: Contractor | 50 Ether | Whip 20 damage; aura stuns the next attacker ~2 s | Landing the whip gives a blue aura that negates the next attack; non-humanoids bypass it; can be vented out of |
| Illusory Counter | Oath: Visionshaper | 70 Ether | Clone lasts ~2.5 s or 3 hits | Negate, swap places, spawn a clone. The wiki warns the animation plays before the counter is live, so users get hit "during" it |
| Payback ("Full Counter") | Resonance | 22.5 s + duration | Variants reflect for ~1.25–2.5 s; 80% of damage absorbed while charging | Green circle shrinks until it ends; reflects damage, posture and even status effects |
| Cruel Counter | Krulian Knife weapon talent | — | Status lasts 20 s | Interrupting an attack with the knife's charge marks the target for bonus crit damage |
| Sovereign's Counter | Inquisitor's Greatsword talent | — | Unbidden posture 30% → 40%; Payback window +0.7 s | Buffs most non-oath counters |

Deepwoken also has an **Air Counter** that isn't a counter in this sense: a feint-key chase that closes on someone wall-jumping or using vertical mobility, dealing no damage (Combat Mechanics page). See [[Movement in Deepwoken TSB and JJS]].

**Deepwoken lessons [Opinion]:**
1. Counters **cost a resource** (Ether), not just a cooldown, which fits a game where every mantra spends Ether.
2. **Vulnerable windup + parryable follow-up** (Punishment) keeps a counter honest in a parry game.
3. **Escalating cooldown on whiff** (Twelve Steps Ahead) is a soft anti-spam that rewards accurate reads.
4. **Show the window** (Payback's shrinking circle) and **show the catch** (Punishment's red flip).
5. Counters often skip damage entirely (Unbidden) and pay in **posture and Ether** instead.

## 4. Side by side

| | TSB | JJS | Deepwoken |
|---|---|---|---|
| Where counters live | 2 base skills; ultimates | Skill slot, Special key, M1 replacement, awakening | Mantra, oath, weapon enchant, Resonance |
| Window | Unpublished (base); 10 s (Death Counter) | 0.35–1.1 s, published | 0.55 s (Punishment); ~1.25–2.5 s (Payback) |
| Cost | 17 s; one use for ults | 14–20 s miss, often free on hit | Ether + cooldown; refunds and talents |
| Type coverage | Melee; Prey's Peril reflects projectiles | Published table per type | Mostly melee; Prediction and Payback reflect |
| Beaten by | Bypass list, ranged pressure, turning away | Types outside the table, uncounterable moves | Windup hits, non-humanoids (some), feints, parry on follow-up |
| Cinematic | Yes on ults (Death Counter, Death Blow) | Brothers, some flashy counter-attacks | Rare |
| Escape after | Evasive (ragdoll cancel) | Ragdoll cancel disabled during the counter-attack | Vent ([[Deepwoken Dodge Roll and Tempo]]) |

## 5. Take / leave for a Deepwoken-style R6 anime PvP game

| Take | From | Leave | Why |
|---|---|---|---|
| Counter × damage-type table in data and in the move guide | JJS | — | Counterplay you can test and teach ([[Move Roles and Counterplay]]) |
| Free or half cooldown on success | JJS, Deepwoken | Death Counter's 10 s invisible window outside ults | A hidden long window kills neutral |
| Vulnerable windup + parryable follow-up | Deepwoken Punishment | — | Fits a parry-centric game |
| Bypass / counter-break flag on chosen moves | TSB, Tekken 8 | Bypass lists that grow every patch | Keep the list short and tied to one visual tell |
| Counter disables the victim's burst during the counter-attack | JJS | Counter chains | One cinematic, then neutral |
| Shrinking window ring, colour flip on catch | Deepwoken | Different colour per counter | One counter colour family |
| Single-use ult counters | TSB | Ult counters that one-shot | Our ult cap is ~30% HP ([[Power Budget and Kit Balancing]]) |

Systems side: [[Counter Stances and Reversals]] · bursts: [[Combo Breakers and Bursts]] · animation: [[Animating Counter Moves on R6]].

## Common mistakes

- Reading TSB's base counters as typical: only two of the roster's base kits have one; most counter play there is around ults.
- Copying JJS's "free if landed" without its 14–20 s miss cooldown.
- Copying Deepwoken's Ether costs into a cooldown-only game, so counters become free.
- Treating Payback's multi-second window as a counter window: it's an absorb-and-reflect buff on a 22.5 s+ cooldown.
- Trusting a wiki window without a date; JJS changed Supernova's window and cooldowns several times.

## Checklist

- [ ] Every counter in our roster has a row in a TSB/JJS-style table: window, cooldown (miss/hit), types, reward, beaten by.
- [ ] A short bypass list per counter, each bypass with a tell.
- [ ] Success refund decided per counter.
- [ ] Cinematic counters reviewed against [[Multiplayer Cinematics and Fairness]].
- [ ] Frame-step footage to measure TSB windows when video access returns ([[Frame-Stepping Method for Combat Footage]]).

## Sources

- TSB Wiki (MediaWiki API, 2026-11-05): [The Strongest Hero](https://the-strongest-battlegrounds.fandom.com/wiki/The_Strongest_Hero) · [Hero Hunter](https://the-strongest-battlegrounds.fandom.com/wiki/Hero_Hunter) · [Blade Master](https://the-strongest-battlegrounds.fandom.com/wiki/Blade_Master) · [Brutal Demon](https://the-strongest-battlegrounds.fandom.com/wiki/Brutal_Demon) · [Destructive Cyborg](https://the-strongest-battlegrounds.fandom.com/wiki/Destructive_Cyborg) · [Wild Psychic](https://the-strongest-battlegrounds.fandom.com/wiki/Wild_Psychic) · [Deadly Ninja](https://the-strongest-battlegrounds.fandom.com/wiki/Deadly_Ninja) · [Sorcerer](https://the-strongest-battlegrounds.fandom.com/wiki/Sorcerer)
- JJS Wiki (MediaWiki API, 2026-11-05): [Controls & Mechanics](https://jujutsu-shenanigans.fandom.com/wiki/Controls_%26_Mechanics) (counter table via the MechanicsTabs template) · [Blood Manipulator](https://jujutsu-shenanigans.fandom.com/wiki/Blood_Manipulator) · [Restless Gambler](https://jujutsu-shenanigans.fandom.com/wiki/Restless_Gambler) · [Mahoraga](https://jujutsu-shenanigans.fandom.com/wiki/Mahoraga) · [Aspiring Mangaka](https://jujutsu-shenanigans.fandom.com/wiki/Aspiring_Mangaka) · [Switcher](https://jujutsu-shenanigans.fandom.com/wiki/Switcher) · [Ten Shadows](https://jujutsu-shenanigans.fandom.com/wiki/Ten_Shadows) · [Tips & Techs](https://jujutsu-shenanigans.fandom.com/wiki/Tips_%26_Techs)
- Deepwoken Wiki (MediaWiki API, 2026-11-05): [Terminology](https://deepwoken.fandom.com/wiki/Terminology_(game)) · [Attunement-less Mantras](https://deepwoken.fandom.com/wiki/Attunement-less_Mantras) · [Curse of the Unbidden](https://deepwoken.fandom.com/wiki/Curse_of_the_Unbidden) · [Oath: Contractor](https://deepwoken.fandom.com/wiki/Oath:_Contractor) · [Oath: Visionshaper](https://deepwoken.fandom.com/wiki/Oath:_Visionshaper) · [Payback](https://deepwoken.fandom.com/wiki/Payback) · [Krulian Knife](https://deepwoken.fandom.com/wiki/Krulian_Knife) · [Inquisitor's Greatsword](https://deepwoken.fandom.com/wiki/Inquisitor%27s_Greatsword) · [Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics)

Related: [[Kit Structures in TSB JJS and Deepwoken]] · [[Grabs in TSB JJS and Deepwoken]] · [[The Strongest Battlegrounds Combat Breakdown]] · [[Jujutsu Shenanigans Combat Breakdown]] · [[Deepwoken Combat Breakdown]] · [[Game Breakdowns MOC]]
