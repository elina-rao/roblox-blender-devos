---
tags: [combat, guilds, territory, sieges, guild-wars, war-declaration, open-world-pvp, deepwoken, gpo, eve-online, albion-online, rust, roblox]
source_confidence: medium (Deepwoken War Mode and Guild Banners, GPO crew capturing from Fandom wikis via api.php on 2026-11-05; EVE sovereignty and war declarations from EVE University wiki via api.php on 2026-11-05; Rust Tool Cupboard from the Rust Fandom wiki; Albion prime-time rules only from secondary sources (official wiki blocked) so low; our design and numbers are rule of thumb, not playtested)
updated: 2026-11-05
---
# Territory Wars and Sieges

> [!tldr]
> - On Roblox a "world" is many small servers, so there are two kinds of territory. **Per-server, temporary** control (Deepwoken Guild Banners, GPO island captures: resets after 30 minutes or on server close) is cheap and works at launch. **Persistent, cross-server** control (EVE sovereignty, Albion castles) needs **scheduled fights in a reserved server**, because you can't have a fight that's spread across 40 public servers.
> - **Schedule the attack, don't let it land at 4 a.m.** EVE structures are only vulnerable in the owner's chosen window (18 h, shrinking to 3 h with defender activity). A successful first attack only puts the structure into **reinforce for about 48 h**, then the real fight starts at a random time in the next window. Albion (secondary sources) only lets attacks be declared in a region's prime time. The lesson: **two steps, a delay between them, and a time the defenders chose**.
> - **Reward holding and using land:** EVE's Activity Defense Multiplier makes an attack take up to 6x longer (10 min to 60 min) in a system the owner actually lives in. Unused land is cheap to take. That's the cure for big guilds claiming everything.
> - **Punish zerging:** Deepwoken War Mode cuts point gain when a guild has too many members in the server, needs **10+ players from 2+ guilds** and 4 bell-ringers to start, and ends early with no reward if the war chest doesn't reach 300 points in 10 minutes. EVE: more attackers don't capture faster (1 entosis link = 100 links).
> - **Declared wars need cost, a warning and an exit:** EVE charges a weekly fee, gives a **24 h prep window**, lets the defender surrender (then **2 weeks** without a new war between them), keeps a **24 h cool-down** after any end, and only allows wars against corporations that **own a structure**. A guild with nothing to defend can't be war-dec'd into misery.

Labels: **[Wiki]** · **[Secondary]** = third-party guide or news, not official · **[Ours]** · **[Unverified]**.

## 1. Reference systems

### Deepwoken: Guild Banners and War Mode [Wiki]

| Rule | Value |
|---|---|
| Banners | Fixed capture points around the map (about 17 listed). Control pays **4-21 notes every 30 s** to the guild treasury, **more when more players from other guilds are in the server** |
| Capture | Stand near a rival's banner to drain its health, then it flips. Banners regain health on their own when uncontested. Marker colours: white (uncontested), red (contested), green (owner nearby), orange (several guilds contest) |
| War Mode start | Ring the Warcaller Bell: **10+ players from 2+ guilds** in the server, **4 players** must ring. Short prep, then **20 minutes** |
| War Mode rules | Server shows "[WAR]" in the browser and is pushed up the list for top-level players. Max-level (Power 20) players are marked with their emblem; kills on marked players give a chest and points; marked players deal and take **half damage** vs lower-level players. PvE spawns mostly off. Long-range teleport resonances heavily weakened |
| Points | Marked kill 100; each held banner 10 per tick, only after the war chest passes 300 |
| Fail state | War chest under 300 after 10 minutes: ends early, no rewards |
| Anti-zerg | Point-gain penalty if a guild has too many members in the server |
| Reward | Highest-scoring guild wins; the chest's value scales with the total; one chest per **living** member |

### GPO: crew island capture [Wiki]

Capturing an island earns **50 Infamy + 5 Conquest Points every 10 minutes** for the crew, times an island multiplier (1.0x to 1.75x), plus a bounty bonus. A player can hold one island at a time. Islands **unclaim after 30 minutes** or when a rival crew drains capture progress to 0%. Infamy is the crew leaderboard and is **lost when members die to rival crews**; top 25 crews get a prestige weapon for a month. Conquest Points buy from a rotating crew shop (a rank permission), including random fruits and chests, and pay for crew-size expansions. The shop rerolls every 24 h, or instantly for 150 Robux (see [[Monetisation in Roblox Combat Games]] on paid randomness).

### EVE Online: sovereignty and war declarations [Wiki]

| Rule | Value |
|---|---|
| Vulnerability window | Owner sets it ("prime time"). Length = **18 h / ADM**, from 18 h down to **3 h** at ADM 6 |
| First attack | Entosis link on the Sov Hub during the window. **Uncontested** time needed = 10 min x ADM (10-60 min). Defender's link pauses progress; extra attacker links add nothing |
| Reinforce | About **48 h**, ends at a random time in the next window |
| Second phase | Command nodes spawn across the **constellation** (4 at first, more over time). Bar starts at 60%; each node capture moves it 7%; 100% = defenders win, 0% = attackers win |
| ADM | 1 + military index (NPC kills) + industrial index (mining) + strategic index (days held, level 5 after about 100 days); max 6. One **capital** system gets +2; moving it takes 7 days |
| War declaration | CEO or director; **500M ISK per week**; **24 h** before fighting starts; lasts a week, renewable. Only corps that own a structure or customs office can be at war either way |
| Mutual war | Defender can accept: no fee, doesn't expire, no allies |
| Ending | Unpaid fee, surrender (optionally with payment; **no new war between them for 2 weeks**), or the attacker's war HQ structure destroyed. **24 h** cool-down after any end, still hostile |

### Albion Online: prime time and seasons [Secondary, low]

Third-party summaries and patch-note coverage say territory attacks can only be declared during a region's **prime time** (about an hour), stored territory energy turns into **Season Points** at the end of each prime time, servers have **six prime-time slots** in a recent season, territory resets each season, and season rewards need **51% of the season** in the guild. The official wiki returned 403 to every request, so none of this is checked.

### Rust: the Tool Cupboard [Wiki]

One placed object defines a base: within roughly 50 m only authorised players can build or upgrade. **Upkeep** comes out of its 24 slots; when it runs out, the base **decays**. The wiki's tip is to place and lock it first, or someone else will claim your base. Upkeep is the reason abandoned bases don't fill the map forever. Rust's official clans (added July 2026 per community guides **[Secondary]**, cap reported as 100) are team management (ranks, logs, notes, MOTD) without territory rules.

## 2. What makes territory healthy vs toxic [Ours, from the above + Vogel interview]

| Healthy | Toxic |
|---|---|
| Defender picks the window; attacks come in two steps with a long delay | Attacks at any time; the result decided while defenders sleep |
| Holding land costs upkeep or activity (Rust upkeep, EVE ADM) | Free holding: one big guild owns everything, forever |
| Reward per point falls as one guild holds more (diminishing) | Linear rewards: winners snowball, everyone else quits |
| More bodies help but don't multiply (EVE entosis, Deepwoken anti-flood penalty) | Biggest zerg wins every time |
| Fights have a fail-state with no reward (Deepwoken 300 points in 10 min) | Empty-server captures pay the same as contested ones |
| Rewards are cosmetic, prestige or guild utilities | Rewards are PvP stats (Blox Fruits and GPO bounty buffs, see [[Progression vs Skill in PvP]]) |
| Small guilds have a lane (GPO: one capture per player; Albion outposts reportedly for solo guilds [Secondary]) | Only alliances can play |
| Clear season end and reset | Permanent standings no newcomer can climb |

UO producer Rich Vogel's point (PC Gamer interview, via search) is that griefing came from **mechanics that rewarded it**, not from PvP existing. Design the rewards first.

## 3. Our design [Ours]

### 3.1 Layer 1, at launch: per-server Shrines

| Rule | Value | Why |
|---|---|---|
| Shrines per map | 4-6 per open-world server, fixed places | Deepwoken has ~17 across a huge map; our servers are smaller |
| Capture | Stand in a 20-stud radius; 45 s uncontested; anyone from another guild in the radius pauses it | Contesting by presence, like Deepwoken/GPO |
| Hold | Until contested or **30 min** (GPO) or server close | No persistence = no cross-server bugs |
| Pays | Guild treasury coins + guild score per 5 min. Pays **0** if no player from another guild is in the server, **more** with more rival guilds present (Deepwoken) | Stops empty-server farming |
| Cap | One Shrine per guild per server at a time; second capture releases the first | Stops one guild sweeping a server |
| Combat | Shrine radius = open PvP even for flagged-off players ([[Bounties Flags and Safe Zones]]); entering it shows a warning | Opt-in by walking in |
| Tag | Capturing counts as a PvP action for combat tag ([[Combat Tagging and Combat Logging]]) | No capture then log out |

### 3.2 Layer 2, later: scheduled Sieges for persistent Strongholds

| Step | Rule |
|---|---|
| Hold | A guild owns a Stronghold (one of N on the world map), stored in its own data store key `S_<id>` (`owner`, `window`, `siegeAt`, `heldSince`, `activity`) |
| Window | Owner picks a 2-hour window per week day (EVE/Albion idea). Windows shrink to 1 h with activity (ADM idea) |
| Declare | A guild with **its own Stronghold or base** declares, paying treasury coins; at most one declaration per Stronghold per week (EVE eligibility idea) |
| Delay | Siege set **24-48 h** later, inside the owner's window. Both guilds get a notice (MessagingService template + mail on next join) |
| Fight | Both rosters teleport to a **reserved server** with `TeleportOptions.ReservedServerId` from a GUID, as in [[Cross-Server Matchmaking on Roblox]]; match server checks arrivals against the siege record |
| Rosters | Equal caps (e.g. 10 v 10), members who joined the guild in the last 24 h excluded, normalised stats optional ([[Normalised PvP Modes]]) |
| Win | Points from control objectives over 15 min, not kills only (the defender's bar starts at 60% like EVE) |
| Result | Written once, idempotently, to `S_<id>` with `UpdateAsync` keyed by `siegeId`. Losing attacker can't redeclare for 2 weeks (EVE surrender cooldown) |
| No-show | Defenders who don't show lose; attackers who don't show forfeit the fee |
| Upkeep | Strongholds cost treasury coins weekly; unpaid = unowned (Rust upkeep) |

### 3.3 Guild wars (declared feuds) [Ours]

| Rule | Value |
|---|---|
| Declare | Leader or Lieutenant, treasury fee, against a guild of similar size (member count within 2x) |
| Prep | 24 h before it's active (EVE) |
| While active (7 days) | Members of both guilds are always hostile to each other in the open world, even if flagged off; kills between them give war score, not bounty |
| Accept | Defender can make it mutual (no fee, ends only when both agree) |
| Surrender | Ends it; no new war between them for 14 days |
| Cool-down | 24 h of still-hostile after any end (no ending a war to dodge a fight) |
| Limits | One active war declared per guild at a time; can't declare on a guild that has had wars declared on it 3 times this week (stops pile-ons) |
| Hopping | Can't leave or join either guild while the war is active ([[Guild System Architecture]]) |

## Common mistakes
- Persistent land that can be taken at any hour. Whoever plays at 4 a.m. owns the map.
- Captures that pay the same in an empty server. Players server-hop to farm empty Shrines.
- Rewards that grow with land held. One guild snowballs; the leaderboard freezes.
- Combat stat rewards from territory. Winners get stronger and the gap never closes.
- Letting any guild war-dec anyone for free, forever. Small guilds get farmed and quit (EVE requires assets and a weekly fee).
- Running a "siege" across public servers. Half the attackers end up in other servers; use a reserved server.
- Writing territory state on every tick. Use per-server memory for Shrines and one write per siege result.
- No fail state. A war mode with three players in it pays full loot.

## Checklist
- [ ] Layer 1 Shrines are per-server only; reward scales with rival presence and is 0 with none.
- [ ] One Shrine per guild per server; 30-minute decay.
- [ ] Shrine radius is clearly marked open PvP; capture tags the player.
- [ ] Sieges: owner window, 24-48 h delay, reserved server, equal rosters, idempotent result.
- [ ] Holding costs upkeep or activity; rewards diminish with land held.
- [ ] Wars: fee, 24 h prep, surrender with 14-day lockout, 24 h cool-down, pile-on cap, guild-hop lock.
- [ ] Rewards are cosmetic, prestige or guild utilities, never PvP stats.
- [ ] A fail-state ends low-turnout events with no reward.

## Sources
- [Deepwoken Wiki: War Mode](https://deepwoken.fandom.com/wiki/War_Mode) (bell, 10 players / 2 guilds, 4 ringers, 20 min, marks, half damage vs lower Power, points, 300 in 10 min, anti-flood penalty; api.php, 2026-11-05)
- [Deepwoken Wiki: Guild Banners](https://deepwoken.fandom.com/wiki/Guild_Banners) (4-21 notes per 30 s, capture states)
- [Grand Piece Online Wiki: Crews](https://grand-piece-online.fandom.com/wiki/Crews) (capture rewards, multipliers, 30-minute unclaim, Infamy, crew shop)
- [EVE University Wiki: Sovereignty](https://wiki.eveuniversity.org/Sovereignty) (vulnerability window, entosis, reinforce, command nodes, ADM table, capital; api.php, 2026-11-05)
- [EVE University Wiki: Corporation diplomacy](https://wiki.eveuniversity.org/Corporation_diplomacy) (war eligibility, 500M ISK per week, 24 h start, mutual wars, surrender 2-week lockout, 24 h cool-down)
- [Rust Wiki: Tool Cupboard](https://rust.fandom.com/wiki/Tool_Cupboard) (building privilege, upkeep, decay)
- Albion [Secondary]: [guildorder.com: Seasons and Territory Warfare](https://guildorder.com/games/albion/wiki/seasons-and-territory-warfare); search summaries of the "Crystal Raiders" patch notes on primagames.com and massivelyop.com (pages returned 403; not read directly)
- Rust clans [Secondary]: [Rustafied: The Clans System (2022)](https://www.rustafied.com/updates/2022/4/28/the-clans-system); [Corrosion Hour clan guide](https://www.corrosionhour.com/rust-clan-system-guide/) (search summary only)
- Rich Vogel on UO griefing: [PC Gamer interview](https://www.pcgamer.com/pioneering-mmo-designer-details-the-hard-lessons-learned-about-griefing-skinning-pets-and-time-to-penis) (search summary only)

Related: [[Guild System Architecture]] · [[Bounties Flags and Safe Zones]] · [[Guilds and Crews in Roblox Combat Games]] · [[Team Fights and Outnumbered Combat]] · [[Cross-Server Matchmaking on Roblox]] · [[Seasons Tiers and Leaderboards]] · [[Combat Systems MOC]]
