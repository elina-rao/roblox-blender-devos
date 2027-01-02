---
tags: [breakdown, armor, hyperarmor, poise, super-armor, drive-impact, for-honor, souls, smash, sf6, deepwoken, tsb, jjs, clash, counters]
source_confidence: medium-low (Fextralife, SmashWiki, Infil, the Ubisoft terminology guide and patch notes, and the Deepwoken, For Honor, TSB and JJS Fandom wikis read through their APIs on 2026-11-05; community wikis can be out of date, and the TSB/JJS pages are community-edited without dates on each claim; no footage was frame-stepped for this note; Elden Ring hyperarmor specifics are not in the source read)
updated: 2026-11-05
---
# Armor in Souls For Honor SF6 and Roblox Games

> [!tldr]
> - Every game that ships armor pairs it with an **answer that ignores it**: Souls has poise breaks and hyperarmor that only lives on certain swings; For Honor keeps parry, dodge and guard break working on uninterruptible attacks; SF6's Drive Impact loses to throws, three hits, your own Drive Impact, jumps and supers; Smash super armor still gets grabbed; Deepwoken hyperarmor breaks to Vent and Shock.
> - **Armor lives in a short, telegraphed window** on a slow move: Souls heavy-weapon swings, For Honor heavy startups, a 26-frame Drive Impact, Deepwoken heavy criticals. Nobody gives armor to fast pokes.
> - **Limited armor beats unlimited armor for PvP**: SF6 counts hits (2), Smash counts damage (Byleth 30%, Focus Attack 14–28%), Souls counts poise. Unlimited armor (Smash super armor, Deepwoken True Hyperarmor) is reserved for rare moves, transformations and cinematics.
> - **Roblox battlegrounds games use armor as a kit identity**: TSB's Hero Hunter gets armor on landed skills, while Saitama's base kit has almost none and wins with unblockables instead. JJS tags armor by type (melee armor on grab moves, bullet armor).
> - The worst lesson to copy: **Deepwoken True Hyperarmor looks the same as normal hyperarmor**, so players spend breakers on armor that can't break.

Labels: **[Wiki]** fan wiki or guide · **[Official]** developer page · **[Vault]** an earlier vault note · **[Unverified]**.

## 1. Souls: poise vs hyperarmor

| Fact | Detail | Source |
|---|---|---|
| Two systems | Poise is a pool drained by poise damage; hyperarmor ("active poise") is the frames where that pool actually prevents stagger | DS3, Fextralife **[Wiki]** |
| Who has hyperarmor (DS3) | Ultra greatsword, great hammer and greataxe R1s, two-handed greatsword R1s, full-charge R2s, most weapon skills, medium and heavy rolls; patch 1.08 added two-handed hammers | **[Wiki]** |
| Reset | DS3: refills every 30 s or when broken; Elden Ring: full reset after 30 s without being hit | **[Wiki]** |
| Armor poise | DS3: reduces incoming poise damage by its value as a percentage (30 poise turns 30 into 21); pieces combine with diminishing returns | **[Wiki]** |
| Breaking it | Big hits drain the pool; Elden Ring NPC poise = stance, and breaking it opens a critical | **[Wiki]** |

Take: a hidden pool is hard to read in PvP, but "**heavy weapons ignore one light hit during the swing**" is a great feel rule. In our model that is `Threshold` armor on heavy-weapon swings ([[Armor Types and Hyperarmor]]). Leave: a hidden meter players can't see; we already show posture ([[Block Parry and Posture]]).

## 2. For Honor: uninterruptible stance

| Fact | Detail | Source |
|---|---|---|
| Definition | An attack that at some point in its animation can't be stopped; hitting the attacker doesn't cancel it | Ubisoft terminology guide **[Official]** |
| Where it lives | Many heroes' heavies have it during **startup**; Shugoki's finisher heavies get it earlier than most | For Honor Wiki, Shugoki moveset **[Wiki]** |
| What still works | Parry and dodge; deflecting is often a bad trade for low-health deflect heroes | **[Official]** |
| Trading | Hitokiri and Shugoki deliberately trade damage for damage with it | **[Official]** |
| Revenge | Outnumbered players fill a meter; Revenge gives a 120 HP shield, +30% damage, infinite stamina and hyper armor on all actions, but **full guard-break vulnerability** during those actions; their guard break ignores the opponent's guard-break invulnerability | For Honor Wiki, Revenge **[Wiki]** |
| Damage reduction | Revenge used to give damage reduction and lost it because the shield already covered it; a 2024 patch cut a 50% damage-reduction feat to 20% | **[Wiki]**, patch notes **[Official]** |
| Gank fix | June 2024: guard-break throws no longer give the thrown victim uninterruptible stance, because in ganks it let several attackers hit a victim who couldn't be interrupted | Patch notes 2.51.1 **[Official]** |

Take: armor in startup (you can still react to the move), parry/dodge always work, and **armor is the comeback tool in outnumbered fights** with a grab weakness. Leave: stacking damage reduction on top of armor and shields. Lesson for teams: armor states interact with multi-attacker pressure in ways a 1v1 test won't show ([[Team Fights and Outnumbered Combat]]).

## 3. Street Fighter 6: Drive Impact

| Fact | Detail | Source |
|---|---|---|
| Move | 26-frame armored mid, costs 1 Drive bar, safe on block | Infil SF6 beta notes **[Wiki]** |
| Armor | Absorbs at least 2 hits; the game slows down when armor absorbs a hit | **[Wiki]** |
| Reward | A punish-counter hit crumples (free combo, at least 30% damage); blocked in the corner it can wall-splat into a combo | **[Wiki]** |
| Answers | Jump, throw, super through it, hit it 3 times, parry it, or Drive Impact back on reaction; being countered costs at least 2.5 bars plus 30%+ damage | **[Wiki]** |
| What it beats | Strong non-cancelable pokes, buffered moves, long-range control moves, overheads | **[Wiki]** |
| Punish counter | Hitting recovery: +20% damage, +4 frames advantage, Drive drain | Infil glossary **[Wiki]** |

Take: **counted armor** (2 hits), a **slow-down on absorb** so both players see it, a **mirror answer** (DI beats DI), and a heavy price for guessing wrong. Leave: meter economics we don't have. Our `Hits` armor with `hits = 2` on a single anti-pressure skill per kit is the direct translation.

## 4. Smash: super armor, damage armor, clanks

| Fact | Detail | Source |
|---|---|---|
| Super armor | Unlimited; no flinch or knockback, not breakable normally, but **grabs still work**; windboxes still push | SmashWiki **[Wiki]** |
| Damage-based armor | Absorbs until a hit passes a threshold: Byleth's Aymr 30% from frame 34; Ryu/Ken Focus Attack 14% rising 0.24% per frame to 28%, one hit only; most heavyweight thresholds are 8% or less | **[Wiki]** |
| Cumulative vs not | Kirby's Stone accumulates damage across hits; Snake's Cypher doesn't | **[Wiki]** |
| Knockback-based armor | Measured in knockback; subtractive versions take only the excess | **[Wiki]** |
| Clanks | Ground hitboxes within 9% damage of each other clank (both rebound); above 9% the stronger wins; aerials don't clank; transcendent hitboxes never clank | SmashWiki Priority **[Wiki]** |
| Intangible vs invincible | Intangible: not hit at all, no hitlag, a lingering hitbox can hit later; invincible: hit with hitlag but no damage | SmashWiki Intangibility **[Wiki]** |

Take: grabs beat all armor; thresholds that are **cumulative**; the clank-or-win rule (as tiers, see [[Clashes Trades and Attack Priority]]); intangible vs invincible as two flags ([[Invincibility Types]]). Leave: damage-gap clank rules in a game that retunes damage weekly.

## 5. Deepwoken

| Fact | Detail | Source |
|---|---|---|
| Hyperarmor | Attacks become uninterruptible and immune to most stun; **Vent** and Thundercall **Shock** break it; red highlight; ends early if you cast a mantra | Wiki, Status Effects **[Wiki]** |
| Sources | Most heavy-weapon criticals, the Brace mantra, many others; heavy weapons' first M1 after a successful parry ("return swing") | **[Wiki]**, [[Deepwoken Parry Feint and Posture Numbers]] **[Vault]** |
| True hyperarmor | Nothing interrupts it (Vent and Shock do nothing); Darksteel Greatsword critical, Stoneheart charge, Chorus of Agonies critical, Iron Hug; **visually identical** to normal hyperarmor | **[Wiki]** |
| Shock | 1 s stun that interrupts hyperarmor but not parrying, 25% slow, posture regen off 1 s; adds only about 0.1 s over the 0.9 s base hitstun | **[Wiki]** |
| Guard-break telegraph | Attacks that instantly guard-break if blocked carry a coloured indicator (default greatsword and club criticals are white) | Wiki, Combat Mechanics **[Wiki]** |
| Vent | Needs 40 Tempo; pushes nearby players away; can be parried, blocked or rolled; a failed vent stuns you | **[Wiki]** |

Take: hyperarmor on heavy criticals with a **universal breaker** (Vent) that has its own risk; armor ending on cancel; a red highlight. Leave: true hyperarmor that looks the same.

## 6. TSB and JJS

| Game | Fact | Source |
|---|---|---|
| TSB | Hero Hunter (Garou): every skill grants armor once it lands; his awakening opener "bypasses most armor" | TSB Wiki via [[Kit Structures in TSB JJS and Deepwoken]] **[Vault]** |
| TSB | The Strongest Hero (Saitama): base kit has almost no armor; three of four skills are unblockable on a direct hit | **[Vault]** |
| TSB | Blade Master: Split Second Counter teleports behind the attacker; ultimate moves list "armor during attack", "armor on successful grab", "bypasses armor", "can hit ragdolled opponents" | TSB Wiki, Blade Master **[Wiki]** |
| TSB | Ragdoll cancel / evasive on Q while ragdolled; some moves are tagged as able to hit ragdolled players | **[Wiki]**, [[The Strongest Battlegrounds Combat Breakdown]] **[Vault]** |
| JJS | Gap-closing abilities commonly lack armor, so they can be interrupted into a combo; grab moves have **melee armor** (M1s won't interrupt them, but other attacks may) | JJS Wiki, Tips & Techs **[Wiki]** |
| JJS | Move property tags include unblockable, interruptible, bypasses ragdoll, bullet armor; Manji Kick is a 0.6 s counter | **[Vault]** |

Take: armor and its opposite as **kit identity** (armored grappler vs unblockable glass cannon), **typed armor** (melee-only, bullet-only) as tags, and move text that says "bypasses armor" so players learn the breakers. Leave: armor descriptions only on a wiki; show them in-game. **[Unverified]** how TSB/JJS resolve simultaneous hits; no source describes it.

## 7. Take / leave

| Take | From | Our version |
|---|---|---|
| Armor window in startup/active of slow moves only | For Honor, Souls, SF6 | Validator rejects armor in recovery |
| Counted or thresholded armor for PvP | SF6, Smash, Souls | `Hits` and `Threshold` kinds |
| Throws beat armor | Smash, SF6, For Honor (guard break) | `kind = "Throw"` skips armor |
| Universal breaker with its own risk | Deepwoken Vent | One `ArmorBreak` tool per kit, with a whiff penalty |
| Slow-down / thud on absorb, shatter on break | SF6, SF4 | Cues in [[Armor Types and Hyperarmor]] |
| Typed armor (melee vs bullet) | JJS | Armor `vs` filter by hit kind (future schema field) |
| Armor as comeback with a grab weakness | For Honor Revenge | Candidate for our Resolve meter in [[Team Fights and Outnumbered Combat]] |
| Clank-or-win | Smash | Tier ladder in [[Clashes Trades and Attack Priority]] |

| Leave | Why |
|---|---|
| Identical visuals for breakable and unbreakable armor | Players waste breakers |
| Damage reduction stacked on armor and shields | Ubisoft removed or cut it twice |
| Hidden poise meter in PvP | Unreadable; we have posture |
| Damage-gap clank thresholds | Balance patches change clash results silently |

## Common mistakes
- Copying "hyperarmor on heavies" without copying the answers (parry, dodge, throw, breaker).
- Reading TSB/JJS wiki tags as current frame data; they are community text with no dates per claim.
- Treating Smash "super armor" and our old "super armor" as the same thing.

## Checklist
- [ ] Each armored move in our kits names its answer (throw, parry, dodge, breaker, out-wait).
- [ ] TSB/JJS armor claims re-checked in-game or by frame-stepping ([[Frame-Stepping Method for Combat Footage]]) before they drive balance.
- [ ] Take/leave rows reflected in [[Armor Types and Hyperarmor]] and the kit sheets ([[Move Sheet Template]]).

## Sources
- Fextralife, Dark Souls 3 Poise: https://darksouls3.wiki.fextralife.com/Poise
- Fextralife, Elden Ring Poise: https://eldenring.wiki.fextralife.com/Poise
- Ubisoft, For Honor terminology guide (2021): https://www.ubisoft.com/en-us/game/for-honor/news-updates/6XEM2qUiwcokp753uCzgkz/for-honor-terminology-guide
- Ubisoft, For Honor patch notes 2.51.1 (June 2024): https://www.ubisoft.com/en-gb/game/for-honor/news-updates/OPiocYhVYNwaM6SclB9cD/patch-notes-2511-for-honor
- For Honor Wiki, Revenge and Shugoki/Moveset (MediaWiki API, read 2026-11-05): https://forhonor.fandom.com/wiki/Revenge · https://forhonor.fandom.com/wiki/Shugoki/Moveset
- Infil, SF6 beta notes part 2 (Drive Impact): https://words.infil.net/w03-sf6beta-p2.html
- Infil, The Fighting Game Glossary (Punish Counter, Armor, Armor Break): https://glossary.infil.net/
- Prima Games, How to beat Drive Impact (answers; secondary): https://primagames.com/gaming/street-fighter-6-beat-drive-impact
- SmashWiki: Armor https://www.ssbwiki.com/Armor · Priority https://www.ssbwiki.com/Priority · Intangibility https://www.ssbwiki.com/Intangibility
- Deepwoken Wiki, Status Effects and Combat Mechanics (MediaWiki API, read 2026-11-05): https://deepwoken.fandom.com/wiki/Status_Effects · https://deepwoken.fandom.com/wiki/Combat_Mechanics
- TSB Wiki, Blade Master (MediaWiki API, read 2026-11-05): https://the-strongest-battlegrounds.fandom.com/wiki/Blade_Master
- JJS Wiki, Tips & Techs (MediaWiki API, read 2026-11-05): https://jujutsu-shenanigans.fandom.com/wiki/Tips_%26_Techs

Related: [[Armor Types and Hyperarmor]] · [[Clashes Trades and Attack Priority]] · [[Invincibility Types]] · [[Deepwoken Combat Breakdown]] · [[Kit Structures in TSB JJS and Deepwoken]] · [[Game Breakdowns MOC]]
