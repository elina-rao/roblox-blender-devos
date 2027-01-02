---
tags: [combat, healing, anti-heal, grievous-wounds, regen, revive, knocked, support, pacing, ttk, pvp, design]
source_confidence: medium (League Grievous Wounds value and patch history from the League Fandom wiki; Overwatch Biotic Grenade, passive regen, Resurrect and save rules from the Overwatch Fandom wiki; Deepwoken anti-heal, combat tag and Blood Poisoning from the Deepwoken Fandom wiki; all read via api.php on 2026-11-05; revive rules partly from the LihFolk vault (rule of thumb); TTK figures are our arithmetic on the vault's own targets; our values are rule of thumb, not playtested)
updated: 2026-11-05
---
# Anti-heal and Recovery Pacing

> [!tldr]
> - Healing stretches time to kill by `HP pool ÷ (damage rate − heal rate)`. Against our 25 s duel target, Roblox's default 1%/s regen makes it **33 s**, 20% lifesteal on both sides makes it **31 s**, and 20% lifesteal on **one** side is worth **+25% HP** to that player **[Computed]**.
> - **Anti-heal** is the counter, and every game that ships healing ships one. League's **Grievous Wounds**: −40% healing and regen, doesn't stack, doesn't touch shields, and was retuned six times (50 → 40 → 60 enhanced → 30/50 → 25/40 → **40 flat**) [Wiki]. Overwatch's **Biotic Grenade**: **−100% healing for 3 s** in 4 m, 12 s cooldown, +50% healing for allies [Wiki]. Deepwoken: purple mist, all healing reduced by a potency that scales with the source, but **health from knocking an enemy is exempt** [Wiki].
> - Anti-heal is weak against **out-of-combat regen**; the League wiki's own advice is to *keep the target in combat*. That's what the **combat tag** is for: regen off while tagged, back on 6 s after the last hit once the tag expires ([[Combat Tagging and Combat Logging]]).
> - **Revives** are a channel, not a button. Overwatch moved Mercy's Resurrect from a 15 m mass ultimate to a **1.75 s single-target cast**, 30 s cooldown, −75% move speed [Wiki]. Our rescue: 3 s, interrupted by damage to the reviver, 25% HP, 1 s grab and hit immunity.
> - Support healers stay small: **shields, peel and anti-heal beat raw healing** ([[Team Fights and Outnumbered Combat]]). All healing on one target shares that target's window cap, so two healers can't stack past it.

Labels: **[Wiki]** · **[LihFolk]** · **[Computed]** · **[Ours]**.

Heal kinds, casts, lifesteal and the server sketch are in [[Healing and Lifesteal in PvP]].

## 1. How healing changes time to kill [Computed]

Model: equal duelists, our target duel TTK **25 s** ([[Power Budget and Kit Balancing]]), so each loses **4% HP per second** of fight. TTK = pool ÷ (4 − heal rate).

| Case | Heal | TTK | Change |
|---|---|---|---|
| No healing | 0 | 25.0 s | baseline |
| Roblox default `Health` script left in | 1%/s always | 33.3 s | +33% |
| Mirror lifesteal 10% / 15% / 20% / 30% | % of damage dealt | 27.8 / 29.4 / 31.3 / 35.7 s | +11% to +43% |
| One side 20% lifesteal | that side loses 3.2%/s | dies at 31.3 s vs 25 s | = **+25% HP** for that side |
| Two 22% flasks, ×0.5 in combat, both drunk | +22% pool | 30.5 s | +22% |
| Same flasks at full strength | +44% pool | 36.0 s | +44% |
| Window cap hit every window (15% per 10 s) | 1.5%/s | 40.0 s | +60% (worst case) |

What this means:
- A **+25% HP edge** turns into a break-even opening share of `E ÷ (1 + E)` = 1.25 ÷ 2.25 ≈ **56%** ([[Progression vs Skill in PvP]]): the opponent needs to win 56% of the exchanges just to tie. One-sided lifesteal is a stat, not flavour.
- The window cap is a **ceiling**, not a target. In duels the real sources (one flask per 20 s, a little lifesteal) sit near +20%. Use **10% per 10 s in duels** and 15% in team modes, where healers exist.
- Heals scale **pacing**, not just survival: OTK 3–4 at 25–35% per route ([[Power Budget and Kit Balancing]]). A heal of 15% undoes half a route; keep every single heal at or below that in combat.

## 2. Anti-heal in reference games [Wiki]

| Game | Effect | Numbers | Rules worth copying |
|---|---|---|---|
| League | Grievous Wounds | −40% healing and health regen | Doesn't stack (refreshes); shields unaffected; removed by death and resurrection; applies to healing from allies too |
| League history | Grievous Wounds tuning | V5.22 50 → 40%; V10.23 adds a 60% "enhanced" tier; V12.10 30/50; V12.11 25/40; V13.1b items 40%; V13.3 all sources **40%** | Two tiers confused players; Riot went back to one flat value |
| Overwatch | Biotic Grenade (Ana) | Enemies **cannot be healed for 3 s**; allies +50% healing received; 4 m radius; 12 s cooldown | Blocks shield regen too; the wiki's strategy section says it's often more useful as anti-heal than as a heal |
| Overwatch | Healing reduction from damage (global passive) | −30% (non-tanks) / −15% (tanks) for 3 s after taking damage | The wiki marks it **removed**: a universal anti-heal was later taken out |
| Deepwoken | Anti-Heal status | All healing reduced or disabled (regen, spit, support oaths, gems, campfire); potency scales with the source; Mudskipper Broodlord's is 80% | Highest potency wins, no stacking; **not** applied to allies or guildmates; **knock health packs exempt**; shown as purple mist |
| Deepwoken | Blood Poisoning (Bloodrend) | 40% BP → −25% healing; 50% → −12.5% damage dealt | Anti-heal that **ramps** in long fights and decays, so it's weak against groups |
| Deepwoken | Hemorrhaging Blow (talent) | After a blood-mantra block break, the target's non-passive healing becomes **damage 1:1 for 8 s** | An inversion: rare, gated behind a block break, a hard counter to potion drinkers |

### Our anti-heal rules [Ours]

| Rule | Value | Why |
|---|---|---|
| Tiers | **Wound −40%** (common: 1 move per element or a talent) and **Sever −100%** (one long-cooldown ability per counter kit, 3 s) | League's one flat tier for the common case; Overwatch's full stop as a committed, aimed tool |
| Duration | Wound 4–6 s, refreshed by the same source; Sever 3 s | Long enough to cover one heal cast |
| Stacking | Strongest active wins; equal potency refreshes; never adds | League and Deepwoken both refuse stacking |
| What it hits | Potions, ability heals, lifesteal, ally heals, regen | Everything that raises the real bar |
| What it skips | Shields and temporary health; knock rewards; revives | League (shields), Deepwoken (knock health), League (resurrection removes Wounds) |
| Allies | Never applied by friendly hits | Deepwoken rule; friendly fire shouldn't cripple your own healer |
| Inversions (heal → damage) | At most one in the game, behind a block break or posture break | Strong and memorable; two of them make healing pointless |
| Status data | A normal status def with `healMult` and a stack rule of `Strongest` | Lives with the others in [[Status Effects]] and [[Crowd Control Diminishing Returns]] |

## 3. Recovery between fights

| Game | Out-of-combat recovery | In-combat recovery |
|---|---|---|
| Overwatch | 10 HP + 5%/s after 6 s without damage (3 s for supports); 200 HP heroes get ~10%/s | Health packs, supports |
| Deepwoken | Natural regen; much faster at a campfire; food "Heal" buff +30% regen | Regen slowed, campfire healing reduced; in PvP only knock health packs |
| League | Champions like Garen regenerate out of combat; the wiki says Grievous Wounds is the wrong tool and you must keep them in combat | Lifesteal, heals, Grievous Wounds |
| Roblox default | `Health` script, 1%/s, always on [LihFolk] | Same 1%/s |

**Our pacing [Ours].** Last hostile event → PvP tag 30–45 s ([[Combat Tagging and Combat Logging]]) → regen starts 6 s after the last damage once untagged → **5%/s** → 30% to full in about **14 s** **[Computed]**. A full reset takes about a minute from the last hit. That's long enough that disengaging mid-fight doesn't reset it (the tag holds), and short enough that the open world doesn't need a campfire after every duel.

| Pacing knob | Duel / ranked | 3v3 | Open world |
|---|---|---|---|
| In-combat regen | 0 | 0 | 0 |
| Out-of-combat regen | Full heal between rounds | 5%/s after tag | 5%/s after tag; ×2 at a campfire (attackable, refused while tagged) |
| Consumable charges | 0 | 1 | 3 per life |
| Window cap | 10% / 10 s | 15% / 10 s | 15% / 10 s |
| Anti-heal | Only if kits carry heals | Yes | Yes |
| Revive | None | Rescue channel, 1 per player per round | Rescue channel; knock timer per [[Carry Grip and Execute]] |

**Kiting to regen.** If the tag were short, a mobile kit could run, drop it and regen. Our 30–45 s tag is refreshed by **both** sides' hostile events (blocks, parries, dodges count, as in Deepwoken), so running only works if the chaser stops chasing.

## 4. Revives and knocked recovery

| Source | Rule |
|---|---|
| Deepwoken [Wiki] | 0 HP knocks; allies carry the body away, enemies grip; no revive item in the core loop ([[Carry Grip and Execute]]) |
| Overwatch Resurrect [Wiki] | Was an ultimate: 15 m radius, all dead allies, 1 s cast. Now an ability: one ally within 5.5 m, **1.75 s cast**, **30 s cooldown**, Mercy slowed **−75%** |
| League [Wiki] | Resurrection clears Grievous Wounds |
| LihFolk (rule of thumb) | Revive at 25–40% HP with a 1–2 s shield; bleed-out pauses while being revived; each down in the same life is shorter (30 → 20 → 10 s); revives validated on the server, team-only prompt |

Our rescue revive **[Ours]**:
- **Who:** an ally, on a knocked (not gripped) body, within 6 studs, not carried.
- **Channel:** 3 s, both stationary; reviver slowed to 0, can cancel; **any damage or stun to the reviver cancels it**; progress lost.
- **Result:** clear `Knocked`, then `applyHeal(target, 0.25, "Revive")` ([[Healing and Lifesteal in PvP]]). 1 s of grab and hit immunity, no attacks for 0.5 s.
- **Limits:** 1 revive per player per round in 3v3; in the open world the next knock timer is halved after each revive in the same fight.
- **Readability:** the channel shows a ring on the ground and a rising sound for everyone in range; enemies get a clear "stop it" window, like the grip ([[Carry Grip and Execute]]).
- **Anti-heal:** doesn't affect revives (League clears Wounds on resurrection). The counter to a revive is hitting the reviver.

## 5. Support healers in team fights

| Rule | Value | Source |
|---|---|---|
| Heals are small and slow | HoT over 3–5 s, cancelled by a hit; burst heals ≤ 15% on 30+ s cooldowns | [[Team Fights and Outnumbered Combat]] |
| Shared cap | Every heal on a target (self, ally, lifesteal) counts toward **that target's** window cap | Two healers can't double the ceiling **[Ours]** |
| Shields over heals | Shields absorb a fixed amount, expire, ignore anti-heal | League shields vs Grievous Wounds |
| Healer pressure | Anti-heal + dive is the answer to a pocket healer | Overwatch Ana strategy text |
| Save credit | Healing ≥ 10% max HP in the 2 s before damage that would have knocked the target counts as a "save" for the healer | Overwatch: ≥ 50 healing, lethal damage within 2 s **[adapted]** |

**2v1 with a healer [Computed].** Two attackers at 4%/s each focus one target: 12.5 s to knock. A healer adding 2%/s on that target: 16.7 s (+33%). With a 40% Wound on the target: 14.7 s. With a 3 s Sever: back to 12.5 s while it lasts. The healer buys about four seconds, which is enough for a peel or a rescue and not enough to flip a 2v1. That's the target.

## 6. Readability of counters

- **Anti-heal must be visible on the target to both sides**: purple mist and a cracked-plus icon over the nameplate (Deepwoken purple mist; League has a dedicated icon). Keep it away from poison's acid yellow-green and regen's mint ([[Status Effect VFX Language]]).
- **Heals completed through anti-heal** play a weak, broken version of the heal pulse, so the drinker learns why the bar barely moved.
- **Inversion (heal → damage)** needs its own loud cue on the victim's screen the first time it fires, or it reads as a bug.
- **Revive channels** and **grip channels** share one visual language (a ring that fills), so players learn one rule: rings can be stopped.
- Colour is never the only signal: add the icon and a sound ([[Audio and Visual Cue Redundancy]], [[Colour-blind Safe Combat]]).

## 7. Telemetry

Log per fight, server side ([[Build Meta Management and Telemetry]]):
- healing received ÷ damage taken (flag any build above about 25% in duels),
- heals started vs completed vs interrupted (if under 20% are interrupted, casts are too safe),
- anti-heal uptime on targets that healed,
- revives started vs completed, and time from knock to revive,
- TTK with and without healing sources in the fight.

## Common mistakes
- Shipping healing without anti-heal, then adding a universal anti-heal later. Overwatch removed its global one; design the counter into kits from the start.
- Stacking anti-heal sources to 100% by accident. Strongest wins.
- Two or more anti-heal tiers with no clear visual difference (League's enhanced tier, later removed).
- Anti-heal that blocks revives or knock rewards, so ending a fight gets harder than fighting it.
- Out-of-combat regen with no tag gate: players kite to regen mid-fight.
- Revive as an instant button or a mass ultimate. Overwatch moved away from both.
- Support kits whose heal total isn't capped per target, so two healers make a tank immortal.
- No interrupt counts in telemetry, so nobody notices that heals are never punished.

## Checklist
- [ ] TTK checked with every healing source on (target band holds).
- [ ] One common anti-heal tier (−40%) and one committed full stop (−100%, 3 s) exist in the kit pool.
- [ ] Anti-heal: strongest wins, no friendly application, skips shields, knock rewards and revives.
- [ ] Regen off while tagged; 6 s after the last damage once untagged.
- [ ] Per-mode table set: charges, cap, regen, revive.
- [ ] Rescue revive: 3 s channel, cancelled by damage to the reviver, 25% HP, 1 s immunity.
- [ ] Per-target window cap shared by all healers.
- [ ] Anti-heal and revive cues visible to both teams, with an icon and a sound.
- [ ] Telemetry on heal share, interrupts, anti-heal uptime and revives.

## Sources
- [League Wiki: Grievous Wounds](https://leagueoflegends.fandom.com/wiki/Grievous_Wounds) (−40%, no stacking, shields unaffected, patch history V5.22–V13.7; api.php, 2026-11-05)
- [Overwatch Wiki: Ana](https://overwatch.fandom.com/wiki/Ana) (Biotic Grenade: −100% for 3 s, +50% allies, 4 m, 12 s; strategy notes)
- [Overwatch Wiki: Global Passive Abilities](https://overwatch.fandom.com/wiki/Global_Passive_Abilities) (out-of-combat regen 10 + 5%/s after 6 s; removed healing reduction from damage −30%/−15%)
- [Overwatch Wiki: Healing](https://overwatch.fandom.com/wiki/Healing) (save rule, supports' 3 s regen delay)
- [Overwatch Wiki: Mercy](https://overwatch.fandom.com/wiki/Mercy) (Resurrect 1.75 s, 30 s, 5.5 m, −75% speed; old 15 m ultimate)
- [Deepwoken Wiki: Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (Anti-heal status, exemptions) · [Status Effects](https://deepwoken.fandom.com/wiki/Status_Effects) (Blood Poisoning, 80% Broodlord anti-heal) · [Bloodrend](https://deepwoken.fandom.com/wiki/Bloodrend) (Hemorrhaging Blow) · [Combat Tag](https://deepwoken.fandom.com/wiki/Combat_Tag)
- LihFolk Vault V2: Downed, Revive and Bleed-Out States (revive HP, shield, bleed-out rules); Characters and Humanoids (default regen); Kill Credit, Assists, Kill Feed and Death Recaps (non-damage contributions as assists)

Related: [[Healing and Lifesteal in PvP]] · [[Team Fights and Outnumbered Combat]] · [[Combat Tagging and Combat Logging]] · [[Carry Grip and Execute]] · [[Power Budget and Kit Balancing]] · [[Status Effects]] · [[Low HP and Clutch Feedback]] · [[Combat Systems MOC]]
