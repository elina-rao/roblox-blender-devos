---
tags: [combat, deepwoken, reference, posture, parry, feint, design]
source_confidence: medium (pass 3: official patch notes from the wiki's Version History pages 2021-2026, wiki revisions Oct-Nov 2026, community videos, and my own 60 fps frame counts; the base parry window is inferred, not published)
updated: 2026-11-05
---
# Deepwoken Mechanics Reference

> [!tldr]
> - Deepwoken (Monad Studios East) is a commitment-based, souls-like PvP/PvE game with Sekiro-inspired parries and posture (the wiki says so). Core verbs: **M1 string with an automatic flourish, block (hold F), parry (press F), roll and roll-cancel (Q, then M2), feint (M2), critical (R), uppercut (Ctrl+M1), Vent (G)**, and mantras (Ether-cost abilities).
> - Best-supported numbers: **parry cooldown 1.2 s (from 1.5 s, Feb 2026), reset on success; 0.45 s auto-parry after a success (from 0.3 s, Mar 2026); guard-break stun 1.05 s; base hitstun about 0.9 s; roll i-frames 0.3 s against most damage; +0.5 s cooldown on the roll after a roll-cancel; M1 feint endlag about 0.15 s at most; Tempo 120, Vent at 40; two-handed +10% posture damage.** See the table below for confidence per row.
> - **Base parry window:** still unpublished. Pass 3 inferred about **0.2 s** from patch notes (low confidence). Since Mar 2024 the roll's i-frames against M1s and crits equal that window. Parry stun is about 0.4 s between equal weapons (derived).
> - **Best source found in pass 3:** the official patch notes. Deepwoken has no official Trello. The wiki's Version History pages copy the Discord update posts, and they record every parry, roll and feint number change since 2021.
> - "Momentum" in Deepwoken means two things: **Tempo** (a meter that fills when you hit or get hit, fuels Ether regen and Vent) and **sprint momentum** (about 1.15x after 3 s of running, with white trails). There is no stamina bar.
> - Copy the *grammar*, not the numbers: readable windups, a parry whiff penalty with a success refund, feints with costs, glyph telegraphs, and a defensive answer to every offence.

Detail lives in four pass-2 notes: [[Deepwoken Parry Feint and Posture Numbers]] · [[Deepwoken Dodge Roll and Tempo]] · [[Deepwoken Mantra Casting Animation]] · [[Deepwoken Mantra VFX Language]] · [[Deepwoken Combat Audio and UI Cues]].

## Controls and verbs (wiki, Combat Mechanics, rev. Oct 2026)

| Verb | Input | Notes |
|---|---|---|
| M1 string | M1 | Usually 3 swings, then an automatic **flourish** kick (the 4th action) that knocks the target away and ends the string. Rifles flourish after 4. Two-handed twinblades never flourish. Flourish endlag can be skipped by casting a mantra |
| Block | Hold F (after the parry stance ends) | Front-only, fills posture. If you're hit, your block is disabled |
| Parry | Press F (tap or hold, same thing) | Works from any direction; 1.2 s cooldown, reset on success |
| Feint | M2 during weapon pull-back | Hold M2 to feint as early as possible; feint cooldown icon |
| Mantra feint | M2 during mantra windup | Ether isn't refunded; the mantra doesn't go on cooldown |
| Critical | R or M3 | Weapon-specific. Most can't be feinted. Heavy crits usually give hyperarmor, guard break and knockdown |
| Roll / air dash | Q | 0.3 s i-frames; in the air it's an air dash that counts as a roll |
| Roll cancel | Feint key during a roll | Keeps i-frames until the cancel, grants another roll, adds +0.5 s to the following roll's cooldown |
| Uppercut | Ctrl + M1 (or M2) | Launcher; fixed "windup speed 0.9" for every weapon (units unclear) |
| Running attack | M1 while sprinting | Lunge; only feintable with a mantra |
| Slide | Ctrl while sprinting | Slide jump at about 37° |
| Vent | G at 40+ Tempo | Push-away burst; stuns you if it's parried, blocked or misses |
| Taunt ("spit") | T | Face to face: blurs their vision, heals about 2% HP, restores posture |
| Stance swap | Y | One-handed or two-handed; two-handed gives +10% posture damage |
| Air counter | Feint key in the air vs a climber or leaper | Gap closer, no damage |
| Ragdoll cancel | Feint key while ragdolled | Backflip out of some ragdolls |

## Numbers table (pass 3)

Confidence: **High** = two or more independent current sources agree · **Medium** = one current wiki statement or patch note, consistent with guides · **Low** = one guide or test, a dated statement, or my own derivation · **Unknown** = nothing reliable found. **Measured (pass 3)** = my frame count ([[Frame-Stepping Method for Combat Footage]]).

| Mechanic | Value | Source | Confidence |
|---|---|---|---|
| Parry cooldown | 1.2 s (1.5 s before 16 Feb 2026) | Patch 16 Feb 2026; Wiki Combat Mechanics | High |
| Parry cooldown reset on success | Yes | Wiki; DW-inspired mod copies it | Medium-high |
| Auto-parry after a successful parry | **0.45 s** (0.3 s before 21 Mar 2026; the wiki overview is stale) | Patch 21 Mar 2026 | Medium-high |
| Base parry active window | **About 0.2 s, inferred**. The fan Q&A's 0.5 s is wrong | Derived from Patch 22 Mar 2024 (dodge frames vs M1 = parry window; Safety Dance arithmetic) | Low |
| Ping compensation | Up to +0.1 s parry frames, +0.05 s dodge frames | Patch Feb and Mar 2024 | Medium |
| Parry stun on the attacker | 0.2–0.4 s by swing-speed difference, 0.3 s at equal speed (Oct 2024); +~33% on M1s (Nov 2025), so about 0.4 s now | Patch; current value derived | Medium / Low |
| Parry-trade cycle (spark to spark, M1s only) | 27–35 frames = 0.45–0.58 s (n = 5, 2024 footage) | Measured (pass 3), SpidersDW 60 fps | Medium (for 2024) |
| M1 feint endlag | About 0.15 s max now; none at 0.6x swing speed or slower | Patch 2023–2026, derived | Medium |
| M1 feint cooldown | Over 1 s (an M1 hit lowers it to 1 s); "2 s" per SpidersDW | Patch Mar 2024; Guide | Low-medium |
| Base roll cooldown | Unpublished; bounded 0.5–2.4 s, likely about 1.3–2 s | Derived from Wiki Talents and Patch | Low |
| Parry frame modifiers | Training Wheels +20%; Defensive Stance more at low HP | Wiki Talents, Beginner's Brace | Medium |
| On-parry speed boost | 12.5% for 0.5 s (Fast Blade: 27.5% for 1.5 s) | Wiki Talents | Medium |
| Guard-break stun | 1.05 s | Wiki Combat Mechanics **and** Talents (Rending Impact) | High |
| Posture after a guard break | Resets | Wiki Terminology, Talents (Aegis of Tenacity exception) | Medium |
| Posture-damage multiplier caps | Soft 1.5x (excess halved), hard 1.75x; damage taken never below 0.5x | Wiki Combat Mechanics | Medium |
| Two-handed posture bonus | +10% | Wiki Combat Mechanics **and** Weapons | High |
| Max flat posture | 70 (as of Feb 2025) | Wiki trivia | Low (dated) |
| Posture regen rate | Not published; "extremely slow" passively | Wiki (exists); wtfnickhax (rate) | Low |
| Base hitstun | about 0.9 s | Wiki Status Effects (Shock note) | Medium |
| Shock | 1 s stun, breaks hyperarmor, 25% slow, posture regen off 1 s | Wiki Status Effects | Medium |
| Shaky block | Scales with swing speed, −20% cap at 1.2x | Wiki Combat Mechanics | Medium |
| M1 feint endlag | Resolved: very slight (about 0.15 s max). SpidersDW's 2 s is the feint cooldown | Wiki + Patch vs SpidersDW | Medium |
| Base posture | 20 (19 before Feb 2026) | Patch 16 Feb 2026 | Medium-high |
| Posture back to a parried attacker | 75% of the move's posture damage (50% floor) | Guide (posture guide) | Medium |
| Mantra windups | 0.45–0.7 s typical (0.35–1.6 s range) | Wiki attunement pages | Medium |
| Mantra cooldowns | 8–20 s typical | Wiki attunement pages | Medium |
| Roll i-frames | 0.3 s; 0.35 s with Safety Dance; about +0.1 s with Observation on instant cancel | Wiki Talents (two talent entries agree on the base) | Medium-high |
| Roll after a roll-cancel | +0.5 s cooldown (Tap Dancer removes it) | Wiki Talents | Medium |
| Dead gap between chained rolls | about 10 frames at 60 fps (≈0.17 s; the video wrote 0.06 s) | CometSH-MING test | Low |
| Tempo | Base 120, decays 1% per 0.6 s, Vent at 40; about 75% at fight start | Wiki; wtfnickhax (start) | Medium / Low |
| Ether regen without Tempo | 0.5% per s | Wiki | Medium |
| Sprint momentum | about 1.15x after 3 s; trails | Wiki Movement (has its own "?") | Low-medium |
| Health | 220 base (224 at Power 1), +10 per Vitality, +4 per Power | Wiki | Medium |
| Ranged mantra falloff | Starts at 30 studs, full ranged resistance at 60 | Wiki Mantras | Medium |
| Assassination | 15% max HP (up to 25% with Agility) vs players | Wiki | Medium |
| Dodge i-frames (pass-1 value) | 0.3 s | Confirmed by pass 2 | Medium-high |
| Guard-break stun (pass-1 value) | 1.05 s | Confirmed by pass 2 | High |

## Disagreements (recorded, not resolved)

1. **Parry window.** Wiki and patch notes: no number given. Fan Q&A: about 0.5 s. Pass 3 inference: about 0.2 s (low). Still open.
2. **M1 feint endlag.** *Resolved in pass 3:* the patch notes confirm the wiki (0.2–0.3 s, halved in Feb 2026). SpidersDW's 2 s is the feint cooldown.
2b. **Auto-parry length.** Wiki overview 0.3 s vs patch 0.45 s (Mar 2026). *Patch wins.*
2c. **Safety Dance.** Wiki +0.05 s vs patch +0.02 s flat (Mar 2024). Unresolved.
3. **Roll-parry input order.** Frznmt: roll, then parry. prince kofa: F first, then Q right after (ping-dependent).
4. **Lightspeed Reflexes.** Pass 1 (from a guide): auto-parry after a feint. Current wiki: a 60% speed boost for 5 s when you parry after feinting. *Corrected to the wiki.*
5. **Mantra feint input.** Wiki: M2 during windup. wtfnickhax (Verse 2 era): M1 and M2 together. Possibly changed by a patch.
6. **Cooldown icons.** Wiki now: roll, parry, block, feint/cancel, resonance, critical. Older video: roll, parry, feint, potion.
7. **Chained-roll gap.** The video says 0.06 s, but its own frame count gives 0.167 s. The wiki adds an explicit +0.5 s after roll-cancels.

## Design patterns to borrow

1. **Every attack is a commitment.** Readable windups, punishable endlag, and a flourish that ends strings so infinites can't happen.
2. **Parry is the skill test; block is the safety net.** Block costs posture, parry refunds it. Parry works from any direction, block only from the front.
3. **Whiff penalty plus success refund.** 1.2 s cooldown, reset on success, 0.45 s auto-parry (0.3 s before Mar 2026). Multi-hit strings stay parryable and feints stay valuable.
4. **Parry trade = turn priority.** Parry stun guarantees the parrier the next swing. Aerials and uppercuts reportedly bypass it, which is the escape valve.
5. **Feints have costs and shapes:** M1 feints have endlag and a cooldown, mantra feints cost Ether, and mantra-cancelling an M1 is the premium feint.
6. **Telegraph by required answer.** Glyph shape = parry, block, dodge, duck, jump or avoid; colour = element ([[Deepwoken Mantra VFX Language]]).
7. **Comeback meter.** Tempo fills from taking hits and pays for a punishable Vent.
8. **Hits cancel mantra hitboxes** while the VFX keeps playing.
9. **Server-side windows.** Validate parry, dodge and block windows with server timestamps ([[Block Parry and Posture]]). Plan for auto-parry cheats ([[Deepwoken Combat Audio and UI Cues]]).

## Mapping to this vault's systems

| Deepwoken idea | Implement in |
|---|---|
| Posture, guard break, parry rules | [[Block Parry and Posture]], [[Deepwoken Parry Feint and Posture Numbers]] |
| Feint, mantra feint, roll cancel | [[Input Buffering Cancels and Feints]], [[Dodge Dash and I-frames]], [[Deepwoken Dodge Roll and Tempo]] |
| Critical attacks, uppercut, running attack, flourish | [[M1 Combo System]], [[Heavy and Critical Attacks]] |
| Mantras, Ether, Tempo | [[Ability Framework]], [[Cooldowns Stamina and Resources]], [[Deepwoken Mantra Casting Animation]] |
| Knocked, carry/grip | [[Ragdoll on R6]], [[Stun Hitstun and Knockback]] |
| Burn, chill, shock, daze, hyperarmor | [[Status Effects]] |
| Combat tag on leave | [[Anti-Exploit for Combat]] |
| HUD and sound cues | [[Deepwoken Combat Audio and UI Cues]] |

## Common mistakes when copying Deepwoken
- Copying wiki numbers as gospel. They change with patches; check the revision date.
- Quoting the auto-parry (0.3 s, now 0.45 s) as the parry window.
- Reading the wiki overview pages without checking Version History. Pass 3 found the overview's auto-parry number eight months out of date.
- Feints without a parry whiff penalty, or a whiff penalty without feints.
- Instant guard breaks with no glyph or sound.
- Free roll cancels. Deepwoken adds +0.5 s to the next roll.
- Zero-endlag cancel chains. Deepwoken itself had a reported zero-endlag feint exploit through mantra cancels (January 2026 bug report).
- Permadeath with client-authoritative death or unclear causes.

## Checklist
- [ ] Verb set: M1 with auto-flourish, block, parry, roll and roll-cancel, feint, critical, uppercut, Vent, abilities.
- [ ] Posture meter with weight-based damage, caps, regen, guard break and parry refund.
- [ ] Parry cooldown, reset on success, post-success auto-parry, omnidirectional parry vs frontal block (or a deliberate deviation).
- [ ] Feint costs: M1 feint cooldown and endlag, ability-feint resource cost.
- [ ] Roll i-frames, roll-cancel penalty, re-roll gap.
- [ ] Comeback meter and burst escape with a fail state.
- [ ] Glyph telegraphs.
- [ ] Every number measured in your own playtests.

## Patch history of the core numbers (pass 3)

Official patch notes as mirrored on the wiki's Version History pages. Paraphrased; dates are patch dates.

| Date | Change |
|---|---|
| Mar 2022 | Mantra (spell) feints get a 2 s cooldown |
| Sep 2022 | Parry stun cut across the board and set by weapon class |
| Nov 2023 | Roll-cancel refunds the roll, but the next roll gets +0.5 s (Tap Dancer removes it). M1 feint endlag 0.25 → 0.2 s |
| Dec 2023 | Feint endlag scales with swing speed (none at 0.6x or slower). Parry stun set by the swing-speed difference. M1 input buffering during parry stun |
| Feb 2024 | High ping gives up to +0.1 s of parry frames |
| Mar 2024 | Landing an M1 lowers feint cooldown to 1 s. Post-cancel re-roll wait 1.8 → 2.5 s. Feinting clears auto-parry. Base dodge frames vs M1s and crits set equal to the parry window (0.3 s kept for everything else). Dodge ping compensation +0.05 s. Whiffing a parry in hitstun: cooldown 1.5 → 1 s |
| Oct 2024 | Parry stun 0.2–0.4 s, 0.3 s at equal speed. Feint endlag max 0.2 → 0.3 s. Shaky block scales with swing speed |
| Dec 2024 | Parry stun, block stun and shaky block account for swing-speed buffs |
| Nov 2025 | M1 parry stun +~33% |
| Feb 2026 | Parry cooldown 1.5 → 1.2 s. M1 feint endlag halved. Base HP 200 → 210, base posture 19 → 20 |
| Mar 2026 | Auto-parry 0.3 → 0.45 s. Tempo Fatigue on Vent |
| Sep 2026 | Fixed rolling during stun; fixed dodge animation and frame stacking |

**Official Trello and Discord:** no official Trello exists (several guide sites say the commonly linked board is fan-made, and its JSON needs a login). Reddit (old and new) and the Wayback Machine were blocked or offline on 5 Nov 2026. The Discord update posts are effectively available through the Version History mirror above.

## Sources
- Official patch notes mirrored on the wiki: [Version History](https://deepwoken.fandom.com/wiki/Version_History) and its year subpages 2022-2021, 2023, 2024, 2025, 2026 (MediaWiki API, 5 Nov 2026)
- Pass-3 frame counts: SpidersDW [Parry Trade tips](https://www.youtube.com/watch?v=Fsc2AeipoJY) and [Feinting tips](https://www.youtube.com/watch?v=dRDYEj9Wt1A); method in [[Frame-Stepping Method for Combat Footage]]
- miggys, [The COMPLETE Posture Guide](https://www.youtube.com/watch?v=grTY5Wd0kVA)
- Trello status: [progameguides: Deepwoken Trello, Discord and social links](https://progameguides.com/roblox/deepwoken-trello-discord-and-social-links-roblox/) · [primagames: Deepwoken Trello link](https://primagames.com/tips/roblox-deepwoken-trello-link-how-to-view-use)
- Deepwoken Wiki (Fandom; the web pages return HTTP 402 to fetchers, so I read them through `api.php?action=parse` on 5 Nov 2026): [Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (rev. 11 Oct 2026) · [Talents](https://deepwoken.fandom.com/wiki/Talents) (rev. 5 Nov 2026) · [Status Effects](https://deepwoken.fandom.com/wiki/Status_Effects) · [Movement](https://deepwoken.fandom.com/wiki/Movement) · [Weapons](https://deepwoken.fandom.com/wiki/Weapons) · [Mantras](https://deepwoken.fandom.com/wiki/Mantras) · [Terminology](https://deepwoken.fandom.com/wiki/Terminology_(game)) · attunement pages
- [Deepwoken Wiki discussion: Parry frames](https://deepwoken.fandom.com/f/p/4400000000000533285)
- YouTube: SpidersDW [Top 5 PvP Mechanics](https://www.youtube.com/watch?v=ijaYMFGxQVY), [Parry Trade](https://www.youtube.com/watch?v=Fsc2AeipoJY), [240 vs 60 FPS](https://www.youtube.com/watch?v=7KouRKzjTj0) · wtfnickhax [Beginners Combat Guide](https://www.youtube.com/watch?v=J8wrS-1WUFw) · CometSH-MING [Rollcaught](https://www.youtube.com/watch?v=vvR4aMMdNnY) · prince kofa [Roll Parrying](https://www.youtube.com/watch?v=NnLB0XZPXAk) · Akashi [Mantra Feints](https://www.youtube.com/watch?v=HyN6MC3Ylxk) · cjtrin [AutoParry Problem](https://www.youtube.com/watch?v=-WT49yojLew) · Surgee [All Mantras Showcase](https://www.youtube.com/watch?v=L3usd3GH_l0) · Frznmt [Feinting Masterclass](https://www.youtube.com/watch?v=vsyeUJs7nTU)
- [progameguides: All Deepwoken Controls](https://progameguides.com/roblox/all-controls-for-roblox-deepwoken/) · [itemlevel: heavy weapon guide](https://itemlevel.net/deepwoken-heavy-weapon-guide-combos-instant-uppercut/)
- [BetaHub: Zero Endlag Feint Exploit report](https://app.betahub.io/projects/pr-8346521607/issues/4654) · [BetaHub: Parried attacks still apply damage and posture](https://app.betahub.io/projects/pr-8346521607/issues/298)
- LihFolk V2: Teardown - Deepwoken

Related: [[Combat Systems MOC]] · [[Frame-Stepping Method for Combat Footage]] · [[Combat Animation Timing]] · [[Deepwoken Combat Breakdown]]
