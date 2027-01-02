---
tags: [combat, bounty, pvp-flag, safe-zones, griefing, ganking, open-world-pvp, deepwoken, gpo, blox-fruits, ultima-online, roblox]
source_confidence: medium (Blox Fruits Safe Zone and Allying, GPO Bounty System, Deepwoken Guilds/Chime pages from Fandom wikis via api.php on 2026-11-05; Deepwoken bounty and Blox Fruits kill rules as already recorded in this vault's notes; UO lessons from interview/column search summaries (low); our rules and numbers are rule of thumb, not playtested)
updated: 2026-11-05
---
# Bounties, Flags and Safe Zones

> [!tldr]
> - Open-world PvP needs three controls working together: **who can be attacked** (flags and levels), **where** (safe zones and open zones), and **what it costs to keep doing it** (bounty and heat). Missing any one makes it a farm.
> - **Safe zones must not be an escape.** Blox Fruits: a player who is already "In Combat" isn't protected by a safe zone until the combat indicator ends, there's a ~1 s delay on entry, and the first area of each sea is safe so you don't die on spawn. Its own wiki also lists the holes: portals that lead to safe zones as a getaway, and a death-in-combat glitch that leaves you hittable inside.
> - **Flags:** GPO lets players turn PvP off **until 10k bounty**, then it's forced on, and players reach bounty boards at 125k. Bounty also grants up to **+25% HP and +20% damage**, so the hunted are stronger: a stat buff we won't copy ([[Progression vs Skill in PvP]]).
> - **Bounty should be a heat score for bad behaviour, not a trophy for power.** Deepwoken's bounty board lists low-reputation players with stars from their power, lets the hunter track them (location every 2 min), and **pays the target if the hunter loses**. Blox Fruits stops paying bounty for kills more than 25% below your level and after 3 kills of the same victim.
> - The UO lesson (via a Rich Vogel interview): griefing was driven by **mechanics that paid for it** (full loot, killable pets) and ganking became the best income. Trammel's opt-in mirror world fixed the griefing but emptied the PvP world. Keep PvP **opt-in by place** (zones, Shrines, wars) rather than an all-or-nothing switch.

Labels: **[Wiki]** · **[Vault]** = already sourced in another note here · **[Secondary]** · **[Ours]**.

## 1. Reference rules

| Game | Who can be attacked | Safe zones | Stakes |
|---|---|---|---|
| Deepwoken **[Vault]** | Everyone in the open world; guildmates, vow allies and friends don't tag each other | Guild bases can't be opened in combat, near enemies or in hostile faction land; can't enter carrying a body **[Wiki]** | Death, loot, permadeath in the Depths; bounty board for low-reputation players; hunter sees target every 2 min; target gets the chest if they win |
| GPO **[Wiki]** | PvP toggle off allowed under 10k bounty; forced on above | Most grinding spots have safe zones; the wiki's advice for avoiding hunters is "don't leave safe zones" | Bounty stolen by gripping; 10 bounty from a zero-bounty grip; bounty board at 125k (with tracking); cap 2M; bounty buffs except in Arena, BR, Impel Down |
| Blox Fruits **[Wiki/Vault]** | PvP from level 20; crew and allies can't damage each other; Marines can't ally Pirates | ~12 listed safe zones; in-combat players stay hittable by their opponent; speed about 37.5% slower inside; "Friendly PvP" private servers ignore safe zones but give no bounty | Bounty/honor; none from targets >25% below; max 3 rewarded kills per victim; victim gets 10-15 min PvP immunity after death |

## 2. Our zone model [Ours]

| Zone | PvP | Notes |
|---|---|---|
| **Sanctuary** (towns, spawns, guild base doors) | Off | No protection for a player tagged in PvP until the tag ends ([[Combat Tagging and Combat Logging]]). Attacking from inside removes your own protection for the tag duration. Movement slow inside (Blox Fruits' 37.5% idea, we use 20%) so it's a poor fighting spot. Entry protection starts after 1 s **and** only once fully inside |
| **Wilds** (default open world) | Opt-in by flag | Flag off = can't attack or be attacked by flagged players, except in Contested areas, active wars and bounty hunts |
| **Contested** (Shrines, boss arenas, high-value nodes) | Always on | Clear border VFX + "Contested: PvP on" banner on entry. Best rewards live here. See [[Territory Wars and Sieges]] |
| **Arenas / ranked** | Rules of the mode | Normalised stats ([[Normalised PvP Modes]]) |

**Flag rules [Ours]:**

| Rule | Value | Why |
|---|---|---|
| Toggle | Only in a Sanctuary; turning off takes 30 s out of combat | Stops flag-off as an escape mid-fight |
| Flag on reward | +10% PvE drops and access to Contested rewards | Gives a reason to opt in without stat power |
| Heat lock | Players with heat 3+ can't flag off until it decays | GPO's forced-on rule, but tied to behaviour, not wealth |
| Level band | Flagged players can't attack players more than 15 levels lower in the Wilds (they can in Contested) | Blox Fruits' 25% band idea |
| New players | Flag forced off for the first 3 hours played, or until level 10 ([[First Match and New-Player Protection]]) | Protects first sessions |

## 3. Bounty as heat [Ours]

| Event | Heat change |
|---|---|
| Kill a flagged player at or above your level band, in a fair fight (attackers <= defenders + 1) | 0 |
| Kill a player 10+ levels lower | +1 |
| Kill as part of a group of 3+ against 1 | +1 (Deepwoken shows how many tagged you; we use the same count) |
| Kill the same player again within 30 minutes | +2, and no loot or score |
| Kill near a Sanctuary exit (spawn camping radius) | +2 |
| Decay | -1 per 20 minutes played (not offline time) |

| Heat | Effect |
|---|---|
| 1-2 | Name tinted; no effect yet |
| 3-4 | On the bounty board; can't flag off; shown on the map to hunters every 2 minutes (Deepwoken's refresh) |
| 5+ | Location every 60 s; Sanctuary NPC services refused |

**Hunts:** a hunter takes a contract at a board. The target is told they're being hunted (no ambush without warning). Payout comes from a **game-generated pool scaled by heat**, not from the target's wallet (stops friends farming each other's bounties). If the target kills the hunter, the **target** gets the payout (Deepwoken). Contracts can't be taken on guildmates, allies or players you've been in a party with in the last 24 h (anti-boost, as in [[Ranked Integrity - Smurfs Leavers Boosting]]). Hunt kills need a grip/execute ([[Carry Grip and Execute]]), so a stray AoE doesn't complete one.

**What bounty never does:** give damage, HP or defence. GPO and Blox Fruits both do, and their own wiki numbers show the snowball (see [[Grand Piece Online Combat Breakdown]], [[Blox Fruits PvP Breakdown]]).

## 4. Griefing controls [Ours]

| Grief | Control |
|---|---|
| Spawn camping | Respawn protection that ends when you attack or leave the Sanctuary; respawn point chosen away from your killer; heat for kills near exits |
| Repeat-killing one player | No loot or score after the first kill in 30 min; victim gets 10 min of PvP immunity after death (Blox Fruits: 10-15 min) |
| Body/loot denial | Loot only for contributors; corpse loot limited (no full-loot of equipped gear) |
| Kill-stealing third parties | Damage-window credit and first-loot claim for the original fighter ([[Combat Tagging and Combat Logging]]) |
| Guild zerg on solo players | Heat for 3v1 kills; outnumbered buff ([[Team Fights and Outnumbered Combat]]) |
| Training-dummy abuse of allies | Ally damage rules per mode ([[Friendly Fire and AoE Rules]]) |
| Blocking doors, NPCs, quest items | Players and NPCs in Sanctuaries use a no-collide collision group with each other |
| Name and tag harassment | Filtered names, report button on the player card, guild report that reaches the leader record ([[Guild System Architecture]]) |
| Server-hopping to dodge a hunt | Contract stays active across servers for 30 min; hop with heat 3+ = location shown immediately on join |

**Implementation notes.** Heat and flag live in the session-locked profile (heat with a `decayPlayedSeconds` counter). Zone membership is server-side: a CFrame-in-box test against zone parts on the server's own heartbeat (never trust a client "I'm in the safe zone" remote). Damage gating goes through the single `relation(attacker, victim)` function in the damage core so zones, flags, guilds, allies and wars are decided in one place ([[Friendly Fire and AoE Rules]]).

## Common mistakes
- Safe zones that protect tagged players. The zone becomes the escape (Blox Fruits' own tips describe portal escapes).
- Instant protection on entry with no delay. Players dance on the border.
- A PvP toggle that can be flipped mid-fight or anywhere.
- Bounty paid from the target's wallet or tradeable. Friends farm each other.
- Bounty that grows with power and grants stats. The hunted outclass the hunters.
- No limit on repeat kills of the same player.
- Forcing PvP on everyone with no place to be safe. UO-style ganking, then the population leaves.
- Making PvP fully opt-in everywhere with no reason to opt in. The Trammel problem: the PvP world empties.
- Zone checks on the client.

## Checklist
- [ ] Sanctuary / Wilds / Contested / Arena zones defined and visible on the map and on entry.
- [ ] Tagged players aren't protected; attacking from a Sanctuary removes protection.
- [ ] Flag toggles only in Sanctuaries with a 30 s out-of-combat delay; heat locks it on.
- [ ] New-player and level-band protections in place.
- [ ] Heat rules for down-level kills, 3v1 kills, repeat kills and spawn camping; decay by play time.
- [ ] Bounty payouts from a game pool; target wins the payout if they beat the hunter; no contracts on allies or recent party members.
- [ ] Bounty never changes combat stats.
- [ ] Repeat-kill immunity and loot limits.
- [ ] Zones checked server-side; all gating in one `relation()` function.

## Sources
- [Blox Fruits Wiki: Safe Zone](https://blox-fruits.fandom.com/wiki/Safe_Zone) (in-combat exception, ~1 s delay, first area of each sea safe, speed about 37.5% slower, portal escapes, death glitch, Friendly PvP servers; api.php, 2026-11-05)
- [Blox Fruits Wiki: Allying](https://blox-fruits.fandom.com/wiki/Allying) (crew auto-ally, Marines can't ally Pirates)
- [Grand Piece Online Wiki: Bounty System](https://grand-piece-online.fandom.com/wiki/Bounty_System) (10k forced PvP, 125k board, 2M cap, grip steals bounty, +25% HP / +20% damage, safe-zone advice)
- [Deepwoken Wiki: Chime of Dwelling](https://deepwoken.fandom.com/wiki/Chime_of_Dwelling) (no base in combat, near enemies, hostile land; no entry carrying a body)
- Deepwoken bounty rules and Blox Fruits kill rules: as cited in [[Combat Tagging and Combat Logging]] and [[Blox Fruits PvP Breakdown]]
- [Secondary] UO lessons: [PC Gamer interview with Rich Vogel](https://www.pcgamer.com/pioneering-mmo-designer-details-the-hard-lessons-learned-about-griefing-skinning-pets-and-time-to-penis); [Massively OP column on opt-out PvP](https://massivelyop.com/2023/10/05/vague-patch-notes-why-people-cant-just-ignore-things-they-dont-want-in-mmorpgs/) (search summaries only, not read directly)
- LihFolk Vault V2: Spawn Points Safe Zones and Respawn Flow (as cited in [[Combat Tagging and Combat Logging]])

Related: [[Guild System Architecture]] · [[Territory Wars and Sieges]] · [[Guilds and Crews in Roblox Combat Games]] · [[Combat Tagging and Combat Logging]] · [[Team Fights and Outnumbered Combat]] · [[Combat Systems MOC]]
