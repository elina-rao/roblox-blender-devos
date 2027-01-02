---
tags: [combat, pve, dungeons, raids, world-bosses, encounter-design, pacing, rewards, scaling, server-cost, streaming, deepwoken, blox-fruits, gpo, type-soul, roblox]
source_confidence: medium (raid, dungeon and event rules from the Deepwoken, Blox Fruits, Grand Piece Online and Type Soul Fandom wikis via the MediaWiki API, read 2026-11-05, some pages marked stub or possibly outdated; spawn director and NPC cost levers from LihFolk (rule of thumb or measured in one game); Roblox API facts from vault notes checked earlier; pacing numbers and server caps are [Ours], untested)
updated: 2026-11-05
---
# Dungeons, Raids and Encounter Pacing

> [!tldr]
> - **Four formats, four jobs.** *Open-world events* (Blox Fruits Pirate Raid every 1 h 15 min with a 20 s warning) gather a server. *Instanced dungeons* (GPO Impel Down, 1 to 8 players, 5 floors; Deepwoken Trial of One, 9 challenges) teach in order. *Raids and world bosses* (Blox Fruits raids: 5 islands, 4 players, one life; GPO Colosseum: 10 waves with bosses on 5 and 10) test a group. *Faction raids* (Type Soul, every 30 min) are PvP with an objective.
> - **Pace in build, peak, relax.** Rooms of 45 to 90 s of fighting, 15 to 30 s breathers, a peak before each boss [Ours]. GPO's Impel Down starts floor 1 in a room of chests and ends each floor with a wave before the teleport. A spawn director with credits makes the curve instead of per-pad timers [LihFolk].
> - **Scale counts, not hits.** Deepwoken's Depths Trial adds one enemy per player and sends the Heart of Enmity boss against groups of 5+. GPO's Colosseum raises enemy health and damage with player count, and the wiki suggests a private server to keep the group small. Scale HP, adds and waves; keep damage per hit, telegraphs and punish windows fixed ([[Multiplayer Boss Scaling and Aggro]]).
> - **Pay contribution, not the last hit.** The Blox Fruits Pirate Raid gives a random fruit to whoever lands the final blow on the tanky enemy, which pays kill-stealing. Its fragment reward (100 for anyone with 1 kill) is the better rule. Pay by a low contribution floor and run time, as Blox Fruits raids do (300 to 1,000 fragments by time and island reached).
> - **Failure rules shape behaviour.** Blox Fruits raids: die once and you can't rejoin. Impel Down: 3 lives (2 on Nightmare). GPO's Whole Cake tower lets you return without redoing floors. Deepwoken's Trial of One: once per life. Pick by what the run teaches: one life for tension, checkpoints for long puzzles.
> - **Server cost is the body count.** One boss is cheap; waves of rigs are not. Cap alive mobs per encounter, sleep brains beyond about 200 studs, pool models, put instanced dungeons on reserved servers (`TeleportOptions.ReservedServerId`), and stream boss models as `Persistent`.

Labels: **[Wiki]** · **[LihFolk]** · **[Vault]** · **[Docs]** · **[Rule of thumb]** · **[Ours]**.

Companion notes: [[PvE Loop That Trains PvP]], [[Mob Archetypes for Combat Games]], [[Boss Combat Design]], [[PvE in Deepwoken GPO Blox Fruits and Type Soul]].

## 1. Formats

| Format | Reference | Players | Trigger | Failure | Reward |
|---|---|---|---|---|---|
| Open-world event | Blox Fruits Pirate Raid at Castle on the Sea | Anyone nearby | Every 1 h 15 min; 20 s warning message | Pirates leave if not cleared in time | Random fruit to the final blow on the tanky enemy; 100 fragments to anyone with 1 kill [Wiki] |
| Timed objective | Blox Fruits Factory | Anyone | Every 1 h 30 min after the last one ends; 30 s warning | Core not destroyed in 5 min: poison kills everyone inside [Wiki] | Random fruit to top core damage [Wiki] |
| Wave arena | GPO Colosseum Raid | Anyone in the area | Every 15 min after server creation, not synced across servers | n/a | Wave 5: random boss from a pool. Wave 10: Lucy; everyone gets a Rare or better fruit [Wiki] |
| Instanced dungeon | GPO Impel Down Raid | Queue 1 to 8 | Queue at Impel Base | Normal and Hard 3 lives, Nightmare 2 lives | Impel Points spent in an end shop; nothing else saves [Wiki] |
| Puzzle tower | GPO Whole Cake (Tower) Raid | Party | Open on a new server; reopens after the Mochi Emperor dies | Return without redoing cleared floors | Two exclusive bosses [Wiki] |
| Skill dungeon | Deepwoken Trial of One | Solo, Power 1 only, no equipment | Once per life | Death | XP per challenge, attribute points [Wiki] |
| Escape trial | Deepwoken Depths Trial | Solo or group | Leave the First Layer | Death in the Depths | Escape; a Whisper Draw the first time [Wiki] |
| Raid | Blox Fruits raids | Up to 4; join at level 700, host at 1100 | Buy a microchip (money or a fruit) | Die once: you can't rejoin | 300 to 1,000 fragments by time and island; fruit awakening [Wiki] |
| Faction raid | Type Soul Universal Raids | Factions | Every 30 min server time (Hell raids also 30 min; Karakura every hour) | Art of the Soul: 2 lives | Faction win, raid points, loot boxes for everyone [Wiki] |

## 2. Encounter pacing

### 2.1 The curve [LihFolk + Ours]

The LihFolk spawn director runs **build, peak, relax** phases. Each enemy has a credit cost (fodder 1, ranged 3, tank 8, elite 20, mini-boss 60), the director earns credits per second, credits cap at 2 to 3 times the most expensive enemy, and saving up for an elite makes peaks [LihFolk, rule of thumb]. Scale on **active participants**, sub-linear and smoothed, never on server population [LihFolk].

Dungeon rhythm [Ours, untested]:

| Beat | Length | Content |
|---|---|---|
| Arrival | 10 to 20 s | Safe room; chests, a campfire or a shop. Impel Down floor 1 opens in a chest room [Wiki] |
| Build | 45 to 90 s | Fodder and one new archetype; teaches the room's verb |
| Breather | 15 to 30 s | Loot, heal, a lever or a short puzzle |
| Peak | 60 to 120 s | Mixed pack with an elite, or a mini-boss |
| Boss | 2 to 5 min | Per [[Boss Combat Design]] |
| Exit | Under 30 s | Rewards on screen, teleport out |

A 5-room dungeon then runs about 10 to 15 minutes. Blox Fruits raids pay more fragments for faster clears, which rewards fighting well rather than waiting [Wiki].

### 2.2 Rules

- **One new idea per room.** Each room is one curriculum stage ([[PvE Loop That Trains PvP]] 2).
- **Verb tests before monsters.** The Trial of One opens with a parry check (projectiles you must parry; one parry clears a whole volley) [Wiki]. Start a dungeon by checking its main verb.
- **Hazards that teach.** Impel Down uses landmines in a maze, snowball turrets you have to outrun and falling poison [Wiki]. Hazards should exercise movement verbs ([[Walls Ledges and Hazards in Combat]]).
- **Puzzles must not need colour vision.** The GPO wiki warns that colour blindness "will greatly complicate" floors 2 and 3 of the Whole Cake tower [Wiki]. Pair every colour with a shape or sound.
- **Optional risk for more reward.** Impel Down's Nightmare mode can swap enemy waves for special bosses that heal the party and drop chests [Wiki]. Deepwoken's Shrine of Courage adds 50 to the trial's difficulty score for 15 free training points [Wiki].
- **Soft timers over hard enrage.** Blox Fruits pays by clear time; the Factory uses a hard 5-minute wipe [Wiki]. Hard wipes are fine for short, loud events and poor for long dungeons.

## 3. Scaling with group size

| Game | Rule | Effect |
|---|---|---|
| Deepwoken Depths Trial | Highest difficulty score picks the enemy type; one enemy per player | A Power 17 with two Power 10s faces 3 Enforcers [Wiki] |
| Deepwoken Depths Trial | 5+ players with one at score 60+ face the Heart of Enmity | A boss built to punish escaping in large numbers [Wiki] |
| GPO Colosseum | Enemy health and damage rise with participants | The wiki suggests a private server to limit participants [Wiki] |
| GPO Impel Down | Difficulty multiplies NPC health and damage: Hard 1.5×, Nightmare 2× | Damage per hit changes with difficulty, not group size [Wiki] |
| Blox Fruits raids | Fixed island waves, max 4 players | More players simply makes it easier; the wiki says to gather more [Wiki] |

Our rules [Ours, consistent with [[Multiplayer Boss Scaling and Aggro]]]:
- Scale **count** (enemies per wave, adds per player) and **HP pools**. Don't scale damage per hit with player count, because the Colosseum rule makes a big group worse than a small one and pushes players to private servers.
- Difficulty modes may raise damage (Impel Down's 1.5× and 2×), because players choose them.
- Per-player adds (Deepwoken's one enemy per player) keep every player busy and stop attention dilution.

## 4. Rewards

| Rule | Example | Verdict |
|---|---|---|
| Last hit | Pirate Raid fruit to the final blow [Wiki] | **Leave.** Pays kill-stealing and hurts groups |
| Top damage | Factory fruit to top core damage [Wiki] | Leave for anything valuable; it pays the strongest build only |
| Contribution floor | Pirate Raid 100 fragments for 1 kill [Wiki]; Deepwoken boss contribution gates ([[Multiplayer Boss Scaling and Aggro]]) | **Take**, with a low floor |
| Everyone who finishes | Colosseum: every participant gets a Rare+ fruit [Wiki]; Type Soul loot boxes for all factions after a raid [Wiki] | **Take** for events that gather a server |
| Points to a shop | Impel Points (500 to 4,000 by difficulty) spent at an end shop; the points save even if you leave [Wiki] | **Take.** Choice beats random drops, and points are safe from disconnects |
| Time-scaled | Blox Fruits raids: 300 to 1,000 fragments by time or island [Wiki] | **Take** |

Contribution counts parries, posture damage and revives, not damage alone, so defensive play earns too ([[Multiplayer Boss Scaling and Aggro]] threat rules).

## 5. PvP around PvE

- **Raid entrances are hotspots.** Players arrive wounded or leave carrying loot. Contested zones and combat tags apply at the door ([[Bounties Flags and Safe Zones]], [[Combat Tagging and Combat Logging]]).
- **Faction raids are the bridge.** Type Soul's Conquest (capture A to D; first to 800 points), Art of the Soul (2 lives each, last faction standing) and Gladiators (2 per faction in the arena, replaced on death) are PvP modes on a PvE schedule [Wiki]. Our Contested events end the same way: the PvE phase drops a prize, then the server fights over it ([[Territory Wars and Sieges]]).
- **Instances stay PvP-free** unless the mode says otherwise, so dungeons stay a safe place to learn.

## 6. Server cost and streaming on Roblox

| Lever | Value | Source |
|---|---|---|
| Alive cap per encounter | Start at 12 to 20 simple mobs, plus up to 2 duelists, per instance; tune from load tests | [Ours]; [[Combat Load Testing Plan]] |
| Rig choice | A few dozen: Humanoid, server-owned. Dozens to hundreds: AnimationController + movers. Hundreds: anchored roots or proxies with client visuals | [LihFolk] via [[NPC Knockback Juggles and Ragdoll]] |
| Brain rate | 5 to 10 Hz, staggered, only within about 200 studs of a player | [LihFolk, measured] |
| Sleep | No player in range: brain off, movers off, anchored; despawn after a timeout and return to the pool | [Rule of thumb] |
| Hit queries | Only at move hit times, never per frame | [[Boss AI Architecture on Roblox]] |
| Player-spawned mobs | Per-player and per-server caps | Deepwoken's uncapped Megalodaunt Bait flood [Wiki] |
| Instanced dungeons | Reserved servers: teleport the party with `TeleportOptions.ReservedServerId = HttpService:GenerateGUID(false)`; `ReserveServerAsync` is deprecated | [Vault] [[Cross-Server Matchmaking on Roblox]] |
| Streaming: bosses | `Model.ModelStreamingMode = Persistent` so the cast message never arrives before the model | [Docs] via [[Boss AI Architecture on Roblox]] |
| Streaming: mobs | Leave mobs streamable so far-away rigs cost clients nothing; client code must handle a mob that isn't streamed in. `Atomic` mode streams a model as one unit, so a client never sees half a rig [Docs, not re-checked this pass] | [Docs] |
| Server simulation | Streaming saves client memory only. The server still runs every awake mob, so sleep rules matter more than streaming | [Rule of thumb] |
| Profiling | MicroProfiler before rewrites; in the LihFolk reference project the cost was replicating unanchored parts and server animation, not AI logic | [LihFolk] |

Open-world events gather the whole server in one spot. Load-test the event itself (all players + event mobs + VFX at once), not average play ([[Combat Performance Budget at 20+ Players]]).

## Common mistakes

- **No breathers.** Constant waves wear players out and teach nothing new.
- **Last-hit or top-damage loot** for valuable drops.
- **Damage per hit scaled with player count.** Big groups get punished; players retreat to private servers.
- **Colour-only puzzles.**
- **Rewards lost on disconnect** in long dungeons. Save points as you go (Impel Points save when you leave [Wiki]).
- **Per-pad spawn timers** instead of one director with an alive cap.
- **Streaming assumed to save server CPU.** It doesn't; sleeping brains does.
- **Event load never tested.** The scheduled event is the worst minute of the server's life.

## Checklist

- [ ] Each dungeon lists its rooms, the verb each teaches and the boss's test sentence.
- [ ] Build / breather / peak / boss rhythm with lengths written down.
- [ ] Spawn director with credits and an alive cap; scaling on active participants.
- [ ] Group scaling on counts and HP only; difficulty modes are the only damage multipliers.
- [ ] Rewards by contribution floor, completion or points; no last-hit loot.
- [ ] Failure rule chosen on purpose (one life, lives, checkpoints) and saved progress for long runs.
- [ ] Colour cues paired with shape or sound.
- [ ] Instanced dungeons on reserved servers; boss models `Persistent`; client code handles unstreamed mobs.
- [ ] Brains sleep beyond about 200 studs; event minute load-tested.

## Sources

- Blox Fruits wiki via the MediaWiki API, read 2026-11-05: Raids, Pirate Raid, Factory, Enemies.
- Grand Piece Online wiki: Impel Down Raid (marked stub), Colosseum Raid, Whole Cake Raid (Tower Raid), Bosses, Sea Serpent.
- Deepwoken wiki: Cathedral of the Interstice (Depths Trial), Trial of One, The Depths, Megalodaunt.
- Type Soul wiki: Raids (it notes some market items may have been removed).
- LihFolk Vault V2: Spawn Director - Credit Budgets and Player-Count Scaling, Drop Tables Rarity and Pity Systems, Physics Performance.
- Roblox docs (via vault notes): [Model.ModelStreamingMode](https://create.roblox.com/docs/reference/engine/classes/Model#ModelStreamingMode), [TeleportOptions](https://create.roblox.com/docs/reference/engine/classes/TeleportOptions).
- Vault: [[Multiplayer Boss Scaling and Aggro]], [[Boss AI Architecture on Roblox]], [[NPC Knockback Juggles and Ragdoll]], [[Cross-Server Matchmaking on Roblox]], [[Combat Load Testing Plan]].
