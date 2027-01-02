---
tags: [combat, meter, resources, ultimate, awakening, super-meter, drive-gauge, tension, heat, rage, revenge, ult-charge, comparison, reference]
source_confidence: medium (fighting-game and For Honor/Overwatch numbers from SuperCombo, Dustloop, Wavu, For Honor and Overwatch wikis via MediaWiki APIs on 2026-11-05; JJS and Deepwoken from Fandom wikis the same day; TSB numbers from a secondary guide and are low confidence; derived seconds are our arithmetic)
updated: 2026-11-05
---
# Meter Systems Across Games

> [!tldr]
> - A meter is a **resource earned during the fight** (unlike a cooldown, which is earned by waiting). Every meter answers four questions: **what fills it** (dealing, taking, blocking, parrying, moving forward, time), **what drains it** (decay, spending, getting hit, running away), **what it buys** (an install/awakening, a super, an escape, defence), and **who sees it**.
> - **Fill sources set the meter's politics.** Dealt-only meters snowball (JJS awakening: ~286 damage *dealt*). Taken-weighted or deficit-scaled meters are comebacks (Tekken Rage, GGST Burst refill speed, For Honor Revenge). Symmetric meters are neutral clocks that give every fight a climax (SF6 Super gauge gives the defender 70% of the attacker's gain on hit).
> - **Fighting games punish passivity through the meter**: GGST Negative Penalty wipes Tension and Burst for running away; SF6 Drive drains when you block and burns you out at 0; SF6 and GGST both build meter for walking forward.
> - **No big game lets meter buy an unanswerable move.** Supers are blockable or punishable on block; Tekken Heat Burst and SF6 Drive Reversal **cannot KO**; Rage Arts are −18 on block; Revenge is still guard-breakable; Overwatch ults can be interrupted and are not refunded.
> - Roblox references: **TSB** awakening from damage (standard meter ~350 per a guide, Saitama fills twice as fast per the wiki), **JJS** awakening from damage dealt only plus a separate evasive meter from dealt and taken, **Deepwoken** has no ultimate: Ether pays for mantras and **Tempo** (from hitting and being hit) pays for Vent and in-combat Ether regen. See [[Meters in TSB JJS and Deepwoken]].

Labels: **[FG]** SuperCombo / Dustloop / Wavu / Infil glossary · **[Wiki]** Fandom wikis (For Honor, Overwatch, JJS, TSB, Deepwoken) · **[Guide]** secondary guide · **[Computed]** our arithmetic · **[Vault]** existing notes.

## 1. The comparison table

| Game · meter | Fills from | Drains / lost on | Buys | Comeback or snowball? | Key numbers | Conf. |
|---|---|---|---|---|---|---|
| **SF6 Super Art gauge** | Attacks connecting on hit or block; throw escapes. **No gain on whiff.** Defender gains 70% of attacker's base on hit, 25% on block | Spent; carries over between rounds | SA1 (1 bar), SA2 (2), SA3 (3); SA3 becomes a **Critical Art** under 25% HP | Mild comeback (defender build, CA bonus) | 3 bars max; not affected by counter-hit or combo scaling; Drive Impact, Drive Reversal and supers build no Super meter | H [FG] |
| **SF6 Drive Gauge** | Passive regen, attacking (hit/block/parry/armor), **walking forward**, successful parry | Blocking (chip on the gauge), being hit by Super/Drive Impact/Punish Counter, spending | Drive Impact (1 bar), Parry (½ + hold), Drive Rush (½ from parry, 3 as cancel), OD specials (2), Drive Reversal (2) | **Anti-turtle**: blocking drains it; 0 = **Burnout** | 6 bars × 10,000. Regen 40/frame = 0.24 bar/s; 20/frame in hitstun or jumping; walking forward +20 then doubles base. Burnout: +4 f blockstun on everything you block, chip from specials, corner Drive Impact stuns. Parrying a normal = +1 bar; a super = +2 | H [FG] |
| **GGST Tension** | Attacking, **moving toward the opponent**, specials on startup, small gain when hit or blocking (Instant Block doubles) | Spending; **Negative Penalty** for retreating/idling wipes all Tension and Burst + 10 s cooldown | Roman Cancel (50%), Overdrive (usually 50%), Faultless Defense (drain while held) | Rewards aggression | 0–10,000. Gain multiplier = Tension Balance (50%–150%) × distance (100/80/60%) × R.I.S.C. bonus. After any RC or Overdrive, all Tension gain is −90% for ~180 f | H [FG] |
| **GGST R.I.S.C.** | Blocking | Getting hit | Nothing; it is a **liability**: defence −1% per 2% filled, full = guaranteed counter-hit | Anti-turtle; but defender gains +20/+50/+100% Tension at 1–50/51–74/76%+ R.I.S.C. | Damage +33% at half, +100% full | H [FG] |
| **GGST Positive Bonus** | Breaking the wall, Finish Blow, Gold Burst, max Tension Balance | Ends after 5 s | +8.4% Tension/s, +50% Tension gain, +10% damage dealt, −10% taken, +4.8% Burst/s | Snowball on purpose (wall break reward) | 300 f | H [FG] |
| **GGST Burst** | Time (faster when low HP) and damage taken | Spending; carries over rounds | Psych Burst (100%), Deflect Shield / Counter Blitz (50%) | **Comeback** | 15,000 units; 80/s >50% HP, 160/s ≤50%, 200/s ≤25%; full from empty ≈ 187 s / 94 s / 75 s **[Computed]** | H [FG] |
| **Tekken 8 Heat** | **Not earned**: every player gets one per round | 900 f timer (15 s) drains; hits and blocks shorten it (2 f per HP lost on hit); Heat Smash/Dash consume the rest | Chip on block, faster recoverable-health regain, Heat Smash, Heat Dash, character Heat moves | Neutral (both get one) | Heat Burst costs 300 f of the 900, i16, power crush f7–16, **can't KO**. Heat Engager grants ≥30 recoverable HP | H [FG] |
| **Tekken 8 Rage** | Low HP (≤45 HP of 180 in Season 3; was 43 and 47 in S1/S2) | Spent by Rage Art | +10% damage; −70% chip taken; one Rage Art | **Comeback** | Rage Art: i20, −18 on block, 55 base damage scaled by HP left, armor −25% damage. Infil's glossary says "under 20%"; Wavu's S3 number is 25% of 180 HP (conflict, dated) | M–H [FG] |
| **SFV V-Gauge** | Taking damage and landing V-Skill | Spent / timer | V-Trigger install | Comeback | — | M [FG: Infil] |
| **For Honor Revenge** | **Only when outnumbered** (more tags than your opponent): parry > block > perfect dodge > damage taken; CC bashes give a flat 30 | After 5 s unlocked: −20% of the bar per second | 0.1 s start, 0.9 s auto-parry, then 7.5 s: 120 HP shield, +30% damage, infinite stamina, super armor, enhanced attacks | **Outnumbered comeback**, gated on tag counts | Gain ×0.6 / ×0.8 / ×0.9 at +1 / +2 / +3 tags. More max HP = more to fill. Meter hidden from enemies until a later season made it visible | H [Wiki] |
| **Overwatch ult charge** | 5 points/s passive, plus 1 point per damage dealt or healing done | Spent at activation (never refunded on interrupt); no gain while active | One ultimate | Neutral-to-snowball (damage dealers charge faster); passive floor keeps it from pure snowball | Damage on tanks gives 40% less; overhealth half; switching hero keeps ≤15% of the new cost; ultimates' own damage builds nothing | H [Wiki] |
| **TSB awakening** | Damage dealt (guide); Brutal Demon also gets ~50% of damage taken as meter (passive) | Drains as a **timer while active** (since Sept 2023); kept on death (guide) | Awakening moveset, one-use ultimate moves | Mostly snowball, softened by being kept on death | Standard ~350 points; The Strongest Hero 200 (guide) vs "twice as fast" (wiki) | L [Guide/Wiki] |
| **JJS awakening** | **Damage dealt only** | Lost when switching character; Specials may spend some | Heal + invulnerable intro, ~60 s awakening moveset | Snowball | Full at ~286 damage (2000/7) | M–H [Wiki] |
| **JJS evasive bar** | Damage taken (~77 to fill above 50 HP) or dealt (~200); faster at ≤50 HP; kills refill | Spent by ragdoll cancel | 1 s i-frame escape | **Comeback** | 62.5 taken / 100 dealt at ≤50 HP | M–H [Vault: [[Combo Breakers and Bursts]]] |
| **Deepwoken Ether** | Regen in combat scaled by Tempo; 0.5%/s with no Tempo; faster out of combat | Mantra casts (modifiers raise cost); feinting a mantra does not refund | Mantras | Neutral | Base 120; +2 per INT, +1.5 per CHA, +25 per Erudition point | M–H [Wiki] |
| **Deepwoken Tempo** | Hitting or being hit | Decays 1% per 0.6 s (bar empties in ~60 s **[Computed]**); stored out of combat | Vent (40), in-combat Ether regen | Both sides fill; Vent is a comeback escape | Base 120; Erudition +5 Tempo and +5% regen per point (max 6) | M–H [Wiki], [Vault: [[Deepwoken Dodge Roll and Tempo]]] |

## 2. What the table says

1. **Two families.** *Spend meters* (SF6 Super, GGST Tension, Ether) are spent in pieces on many moves, so they shape every exchange. *Climax meters* (TSB/JJS awakening, Overwatch ult, Revenge, Rage) fill once and change the fight for a while. Your game wants both, kept apart: a small spend meter in the kit and one climax meter ([[Designing a Combat Meter]]).
2. **Defensive meters are where fighting games innovate.** SF6 Drive turns blocking into a cost, GGST R.I.S.C. turns blocking into a liability. Both exist so a turtle can't run out the clock. A Deepwoken-style game already does this with **posture** ([[Block Parry and Posture]]); don't add a second anti-turtle meter.
3. **Comeback is done with multipliers, not refunds.** GGST doubles Burst refill below half HP, JJS speeds the evasive below 50 HP, Tekken gives +10% damage. Nobody hands the losing player a free kill.
4. **Gains are capped or decayed somewhere.** GGST's −90% Tension penalty after a spend, Revenge's 20%/s decay, Tempo's 1% per 0.6 s, Overwatch's "no charge while active" and "ults don't charge ults". Without one of these, meter loops (spend → gain → spend) appear.
5. **Visibility matters.** For Honor made Revenge visible after players called hidden meters unfair. SF6, GGST and Tekken show every gauge to both players. TSB and JJS show yours plus an obvious awakening VFX. See [[Cooldown and Status Display]].

## 3. Take / leave for your game

| Take | From | Why |
|---|---|---|
| Defender builds part of the attacker's gain (70% on hit) | SF6 Super | The losing side still reaches its super |
| Walking forward builds meter | SF6 Drive, GGST Tension | Rewards approach; cheap anti-runaway |
| Penalty for spending (gain −90% for a few seconds) | GGST | Stops spend-gain loops |
| Can't KO with the burst-type spend | Tekken Heat Burst, SF6 Drive Reversal | Escapes stay escapes |
| Bar becomes a timer when active | TSB, Tekken Heat, SF6 install supers | One UI element answers "how long left?" |
| Outnumbered-only gain | For Honor Revenge | Already our Resolve ([[Team Fights and Outnumbered Combat]]) |
| Passive floor (5/s) | Overwatch | A stomped player still gets one ult eventually |

| Leave | From | Why |
|---|---|---|
| Dealt-only climax meter | JJS awakening | Pure snowball in a duel game; the winner gets the transformation first |
| A third anti-turtle bar | SF6 Drive on top of posture | Posture already does this job |
| Guaranteed install every round regardless of play | Tekken Heat | Fine for 1v1 rounds, meaningless in open-world fights with no rounds |
| Hidden meters | Old For Honor Revenge | Felt unfair |

## Common mistakes
- Copying a number without its context: SF6's 0.24 bar/s regen sits beside 60 fps frame data and round timers; JJS's 286-damage awakening sits in 25-player servers where damage is everywhere.
- Calling every meter "comeback". A dealt-only meter rewards the winner; check the fill sources before naming it.
- Two meters filled by the same events (awakening and burst both from damage taken) so one exchange fills both.
- Meter that fills on whiff: every fighting game in the table avoids it (SF6 states it outright).
- Forgetting the drain side: no decay, no spend penalty, no "no gain while active", so meters loop.

## Checklist
- [ ] Each meter has a written row: fills from, drains from, buys, comeback/snowball, numbers.
- [ ] At most one spend meter and one climax meter per player, plus posture.
- [ ] Every meter purchase has a counter (blockable, punishable, can't KO, or interruptible).
- [ ] Both players can see the meters that matter to the other.

## Sources
- [SuperCombo: SF6 Gauges](https://wiki.supercombo.gg/w/Street_Fighter_6/Gauges) (Drive costs, Burnout, regen per frame, Super gain table, SA drive drain)
- [Dustloop: GGST Mechanics](https://www.dustloop.com/w/GGST/Mechanics) (Tension Gauge, Tension Balance, distance, Tension Penalty, Positive Bonus, Negative Penalty, Burst Gauge, R.I.S.C.)
- [Wavu Wiki: Heat](https://wavu.wiki/t/Heat) · [Wavu Wiki: Rage](https://wavu.wiki/t/Rage)
- [Infil's Fighting Game Glossary](https://glossary.infil.net/) (Super Meter, Comeback Mechanic, Rage, V-Trigger, Install, Burnout, Negative Penalty)
- [For Honor Wiki: Revenge](https://forhonor.fandom.com/wiki/Revenge)
- [Overwatch Wiki: Ultimate ability](https://overwatch.fandom.com/wiki/Ultimate_ability)
- [JJS Wiki: Controls & Mechanics, Combat tab (Awakenings)](https://jujutsu-shenanigans.fandom.com/wiki/Controls_%26_Mechanics) · [Deepwoken Wiki: Ether](https://deepwoken.fandom.com/wiki/Ether) · [Deepwoken Wiki: Character Stats](https://deepwoken.fandom.com/wiki/Character_Stats) · [Deepwoken Wiki: Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics)
- [TSB Wiki: The Strongest Hero](https://the-strongest-battlegrounds.fandom.com/wiki/The_Strongest_Hero) · [RBLXGUIDE: TSB Awakening guide](https://rblxguide.com/games/the-strongest-battlegrounds/updates/awakening-guide) (seen via search summary only; the page returned 502 on 2026-11-05)

Related: [[Designing a Combat Meter]] · [[Ultimate and Awakening Meters]] · [[Meters in TSB JJS and Deepwoken]] · [[Cooldowns Stamina and Resources]] · [[Combo Breakers and Bursts]] · [[Combat HUDs Compared]] · [[Combat Systems MOC]]
