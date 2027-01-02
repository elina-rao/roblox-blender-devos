---
tags: [breakdown, meter, awakening, ether, tempo, evasive, tsb, jjs, deepwoken, comparison]
source_confidence: medium-low (JJS and Deepwoken from Fandom wikis via MediaWiki API on 2026-11-05; TSB's Fandom wiki was last edited in 2024 and has almost no meter detail, so TSB numbers come from one secondary guide seen only via a search summary; derived seconds are our arithmetic)
updated: 2026-11-05
---
# Meters in TSB JJS and Deepwoken

> [!tldr]
> - **TSB**: one meter, the **awakening** bar. Fills from dealing damage (guide), standard size ~350 points with The Strongest Hero at 200 (guide) or "twice as fast" (wiki); Brutal Demon also turns ~50% of damage taken into meter (guide). Kept on death (guide). Drains as a **timer while active** since Sept 2023. The evasive's cost is unpublished. Low confidence overall.
> - **JJS**: **two meters**. The **awakening** bar fills **only from damage dealt** (~286 = 2000/7), is lost on character switch, and buys an invulnerable intro, a heal and about a minute of a new moveset. The **evasive** bar fills from damage taken (~77) or dealt (~200), faster at ≤50 HP, and buys a 1 s i-frame ragdoll cancel. Snowball meter + comeback meter, split cleanly.
> - **Deepwoken**: **no ultimate**. **Ether** (base 120) pays for mantras; **Tempo** (base 120, from hitting and being hit, decays 1% per 0.6 s) speeds in-combat Ether regen and pays 40 for **Vent**. With no Tempo, Ether regenerates at 0.5% per second. The climax is a big mantra, not a meter.
> - Lesson: battlegrounds games use a **damage-fed climax meter** because a 25-player server always has damage happening; a duel game should feed the climax from both sides or it becomes a winner's reward ([[Designing a Combat Meter]]).

Labels: **[Wiki]** Fandom via MediaWiki API, 2026-11-05 · **[Guide]** RBLXGUIDE (search summary) · **[Vault]** existing notes · **[Computed]**.

## 1. Side by side

| | TSB | JJS | Deepwoken |
|---|---|---|---|
| Climax meter | Awakening bar | Awakening bar | None |
| Fills from | Damage dealt **[Guide]**; some passives change it | **Damage dealt only** **[Wiki]** | — |
| Size | ~350 points standard; The Strongest Hero 200 **[Guide]**; "twice as fast" **[Wiki]** | ~286 damage (2000/7) **[Wiki]** | — |
| Kept on death | Yes **[Guide]** | Implied (only "loses all progress when switching characters") **[Wiki]** | — |
| Buys | Awakening: new moveset, one-use ultimate moves (Garou 40 s Rampage; Saitama Serious Mode until a move is used) **[Vault]** | Heal + invulnerable intro, then the awakening moveset for "typically a minute"; some characters have Super Awakenings **[Wiki]** | — |
| While active | Bar drains as a timer (since 13 Sept 2023) **[Guide, via [[Combat HUDs Compared]]]** | Timer | — |
| Escape meter | Evasive (Q while ragdolled); cost unpublished **[Wiki]** | Evasive bar: ~77 taken / ~200 dealt above 50 HP; 62.5 / 100 at ≤50 HP; kills and anti-team burst refill **[Vault: [[Combo Breakers and Bursts]]]** | Tempo → Vent at 40 **[Wiki]** |
| Skill resource | Cooldowns only | Cooldowns; some Specials spend awakening (Vessel: 3%) **[Vault]** | **Ether** per mantra; modifiers raise the cost; feinting a mantra doesn't refund it **[Wiki]** |
| Regen | — | — | Ether regen in combat scales with Tempo; 0.5% of the bar per second with no Tempo; faster out of combat **[Wiki]** |
| Decay | — (drains only while active) | — | Tempo 1% per 0.6 s (≈1.67%/s, empty in ~60 s **[Computed]**); stored out of combat **[Wiki]** |
| Stats that change it | Character passives | Character | INT +2, CHA +1.5, Erudition +25 Ether per point; Erudition +5 Tempo and +5% Tempo regen per point, max 6 **[Wiki]** |
| HUD | Small bar above the skill row | Bar above the skill boxes, flashes white when full with the key prompt **[Wiki]** | Ether bar (light green) under health; Tempo bar with a notch at 40 **[Wiki]** |

## 2. TSB

- The Fandom wiki pages read (Hero Hunter, The Strongest Hero) mention the bar only in passing: Saitama's passive makes the **Ultimate Bar charge twice as fast**; Garou has low skill cooldowns during his ultimate; every awakened Garou move except The Final Hunt can be countered by the two counter characters **[Wiki]**.
- The guide's numbers (350 standard, 200 for The Strongest Hero, 420–450 for Brutal Demon depending on the page, and Brutal Demon's ~50% of damage taken) conflict across its own pages. Treat them as approximate. "Twice as fast" (wiki) vs 200/350 = 1.75× (guide) is a small conflict.
- A Private Server+ game pass has an "Activate Awakening" button and an "Infinite Awakening" setting **[Wiki]**; private-server only, but it shows the meter is also a test lever. Our equivalent belongs in training mode ([[Training Dummies for Combat Testing]]).
- Why it works there: free-for-all servers, damage everywhere, keeping the bar on death, and the awakening as a show for everyone nearby.

## 3. JJS

- **Clean split**: the awakening is fed by offence (snowball), the evasive by defence and low HP (comeback). One fight can contain both: the winner awakens, the loser always has an escape ready.
- Activation is protected (invulnerable sequence) and heals, which also makes it a defensive tool when used at low HP **[Wiki]**. Vessel's awakening heals 45 HP **[Vault]**.
- Exceptions on the Combat tab: some characters must meet extra conditions before awakening; "base-only" characters swap the awakening for one very strong ability; early-access characters may just heal or reset cooldowns **[Wiki]**.
- The anti-team burst refills the evasive when 2+ attackers hit you within 1.75 s **[Vault]**, the battlegrounds answer to For Honor's Revenge.

## 4. Deepwoken

- Ether is a **spend meter**, Tempo a **momentum meter** that feeds it. Hitting and being hit both build Tempo, so both players' Ether keeps flowing during a real fight, and a player who disengages slowly loses the regen.
- The Verse 2 change from Reservoir to Tempo **[Wiki: Reservoir]** moved Ether regen from "drink and campfire" to "fight": the old Reservoir only refilled when Ether was full or at a campfire.
- Vent is the comeback spend: 40 Tempo, punishable if missed, parried or blocked; Tempo Fatigue doubles the next Vent's cost **[Vault: [[Deepwoken Dodge Roll and Tempo]]]**.
- Max Ether is a build stat (base 120, up to about 750 without gear; the wiki lists 1,173 as the current maximum with everything). Build choices change how many mantras a fight allows ([[Deepwoken Builds and Progression]]).

## 5. Take / leave

| Take | From | Why |
|---|---|---|
| Split climax and escape meters by fill source | JJS | One meter rewards winning, the other protects losing |
| Bar → timer while active | TSB | One UI element |
| Momentum meter feeding the spend meter | Deepwoken Tempo → Ether | Ties mana to engagement instead of waiting |
| Threshold notch on the bar | Deepwoken Tempo at 40 | Readable spend point ([[Cooldown and Status Display]]) |
| Protected awakening intro, short | JJS | Stops cheap interrupts; keep it under 1 s |

| Leave | From | Why |
|---|---|---|
| Dealt-only climax meter in a duel game | JJS, TSB | Snowball in 1v1 |
| Minute-long awakening | JJS | Too long for 20–30 s duels |
| Unpublished costs | TSB evasive | Players can't plan around a hidden meter |

## Common mistakes
- Copying JJS's 286-damage awakening into a 1v1 game: in a duel that's almost three full HP bars dealt, so it never fills.
- Copying TSB's kept-on-death awakening into ranked rounds: it decides the next round.
- Treating Deepwoken's lack of an ultimate as a missing feature; it's a choice that keeps duels about reads.
- Trusting the TSB guide's numbers as exact; they disagree with each other.

## Checklist
- [ ] Our climax meter fed from both sides (not dealt-only).
- [ ] Escape meter separate from the climax meter.
- [ ] Skill resource (Ether-like) regen tied to engagement.
- [ ] Every meter's size and cost shown or documented in game.

## Sources
- [JJS Wiki: Controls & Mechanics](https://jujutsu-shenanigans.fandom.com/wiki/Controls_%26_Mechanics) (Combat tab: Awakenings, Specials; Mechanics tab: Ragdoll Cancel/Evasive) · [JJS Wiki: Vessel](https://jujutsu-shenanigans.fandom.com/wiki/Vessel)
- [TSB Wiki: The Strongest Hero](https://the-strongest-battlegrounds.fandom.com/wiki/The_Strongest_Hero) · [TSB Wiki: Hero Hunter](https://the-strongest-battlegrounds.fandom.com/wiki/Hero_Hunter) · [RBLXGUIDE: TSB Awakening guide](https://rblxguide.com/games/the-strongest-battlegrounds/updates/awakening-guide) (search summary only; page returned 502)
- [Deepwoken Wiki: Ether](https://deepwoken.fandom.com/wiki/Ether) · [Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (Ether bar, Tempo, Vent, spell feint doesn't refund) · [Character Stats](https://deepwoken.fandom.com/wiki/Character_Stats) · [Reservoir](https://deepwoken.fandom.com/wiki/Reservoir)
- Vault: [[Combo Breakers and Bursts]] · [[Deepwoken Dodge Roll and Tempo]] · [[Kit Structures in TSB JJS and Deepwoken]] · [[Combat HUDs Compared]]

Related: [[Meter Systems Across Games]] · [[Ultimate and Awakening Meters]] · [[The Strongest Battlegrounds Combat Breakdown]] · [[Jujutsu Shenanigans Combat Breakdown]] · [[Deepwoken Combat Breakdown]] · [[Game Breakdowns MOC]]
