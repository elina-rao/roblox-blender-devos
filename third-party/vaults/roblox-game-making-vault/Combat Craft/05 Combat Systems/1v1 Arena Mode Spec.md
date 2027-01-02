---
tags: [combat, pvp, ranked, arena, 1v1, matchmaking, rounds, reserved-servers, teleportservice, memorystore, rating, spectating, telemetry, hud, qa, luau, lune, spec]
source_confidence: medium (spec synthesised from this vault's notes; Chime of Conflict rules from the full Deepwoken wiki page read through api.php on 2026-11-05; fighting-game round rules are tournament conventions from event rulesets, not official ranked docs; Roblox API facts via the linked vault notes and LihFolk reference cards; ArenaRules.luau ran in Lune 0.10.5 with 45 checks; ArenaMatch.luau is an UNTESTED sketch; every number is a starting value, nothing is playtested)
updated: 2026-11-05
---
# 1v1 Arena Mode Spec

> [!tldr]
> - **What it is:** a Chime-of-Conflict-style ranked duel. You queue from a **lobby NPC or the menu**, a leased matcher pairs you through MemoryStore, both players teleport into a **reserved server** (`TeleportOptions.ReservedServerId` = a GUID), and the fight runs on the 96-stud ranked ring with **template stats** (race and enchant numbers off).
> - **Rounds (our pick, not Deepwoken's):** Deepwoken's Chime is **one round, one kill**, with a death circle that covers the arena at about 4 minutes. We use **best of 3** (best of 5 for finals): 3 s frozen countdown, **120 s** rounds, ring shrinks **48 → 16 studs between 60 and 110 s** (10% max HP/s outside). At time-over a **5-point HP lead** wins. Otherwise there is **20 s of sudden death** (first opponent damage wins), then a **drawn round** that scores nothing. A **5-round cap** ends it: more wins takes the match, equal wins is a rated draw.
> - **Between rounds:** full HP, posture, stamina, cooldowns and status reset. Meter **carries, capped at 50%** (open decision). Awakening ends at the bell.
> - **Results:** applied **on the match server**, to both **session-locked profiles**, in **one idempotent change** with the `matchId` ring buffer. Glicko-2 from **pre-match** values. Players see visible points, not MMR. The match is logged by `matchId`. Under **20 s of total fight time** it's unrated. **Leaving = loss**, applied in `PlayerRemoving` before the profile is released. A quick forfeit pays the stayer nothing. A server crash or no-show = **void**.
> - **Rewards are cosmetic only.** Anti-abuse: progression gate plus `AccountAge`, recent-opponent block, a per-opponent daily cap, minimum fight time, no arena or opponent choice, logs first, bans last.
> - **Code:** pure `ArenaRules.luau` (rounds, ring, judgment, sudden death, draws, forfeits, pause, rated flags) **passes 45 checks in Lune 0.10.5**. The `ArenaMatch` server state machine is a strict-Luau sketch: **untested, not type-checked**.

Labels: **[Docs]** Roblox creator docs (as of Oct–Nov 2026, through the linked notes) · **[Wiki]** game wiki · **[FG]** fighting-game tournament convention · **[Vault]** an existing note in this vault · **[Measured]** ran in Lune · **[Ours]** a design choice made here · **[Rule of thumb]** · **[Unverified]**.

## 1. Reference: what Deepwoken and fighting games do

### Deepwoken's Chime of Conflict [Wiki, full page via api.php, 2026-11-05]

| Rule | Chime of Conflict | Ours | Why we differ |
|---|---|---|---|
| Access | Talent and item from the NPC Yamaketzal (Songseeker Temple) at **Power 5**; unusable in the Depths | Lobby NPC + menu button, gated by progression level + account age | Same idea: gate by real play ([[Ranked Integrity - Smurfs Leavers Boosting]]) |
| Modes | Solos 1v1 (straight to queue), Duos, Trios (party gathers around the user first), "Challenge: Gladiator" (pick an opponent by name, 3–20 entrants) | 1v1 ranked + 1v1 casual. Challenges go to custom servers ([[Custom Servers and Tournament Mode]]) | Named challenges are win-trading tools in ranked |
| Arenas | Five 1v1 maps, separate from team maps | One ranked ring geometry, 2–3 visual skins | Fairness needs the same metrics on every map |
| Matching | At most **5 Power** apart | Rating window (75 → 400) on template stats | We normalise stats instead of banding them ([[Normalised PvP Modes]]) |
| Rounds | **One round**; a kill wins | **Best of 3** | One round makes a single misread final. Rounds give a comeback and a read on the opponent |
| Anti-stall | **Death circle** shrinks soon after the start; outside drains HP fast and kills knocked players; full coverage at about **4 min** | Ring 48 → 16 studs between 60 and 110 s; sudden death at 120 s | Same tool, shorter per round |
| Restrictions | **Resonances disabled in 1v1** | Template stats: race numbers, enchant numbers and number-only talents off | Remove whatever can't be compared |
| Rewards | EXP, a chest (better with streaks or a strong opponent, anecdotal), bell progression | Cosmetic currency, titles, season cosmetics | Power rewards make boosting worth paying for ([[Ranked in Roblox Combat Games]]) |
| Rating | Everyone starts at **800**; floor **500**; ranking shown once you're in the top 2,500. Named rank bands Initiate (500–899) … Oathkeeper (1400+). Name accents by position: Sovereign (#1), Godseeker (2–10), Grandmaster (11–50), Silver (51–250), Bronze (251–1000) | Glicko-2 MMR hidden; visible tiers + apex titles by position ([[Seasons Tiers and Leaderboards]]) | We keep the position-title idea |
| History | An early **skull system** (3 daily skulls; lose all three and you're sent to the Depths) was **removed after player outcry** | No real-world loss tied to ranked | Ranked shouldn't punish the open-world character |

The wiki gives no round timer, draw rule or disconnect rule. The vault notes that a Deepwoken patch fixed an Elo loss for disconnects **during the pre-fight countdown** ([[Ranked Integrity - Smurfs Leavers Boosting]]), so the phases that count are a decision we have to write down (section 9).

### Fighting-game round conventions [FG]

| Convention | Typical value | Source type | Our take |
|---|---|---|---|
| Rounds per game | First to 2 (best of 3) in SF6 events; best of 5 rounds in Tekken 8 (Evo Japan 2026) | Event rulesets | Best of 3; best of 5 for finals and tournaments |
| Round timer | **99 s** default in almost every SF6 ruleset | Event rulesets | 120 s, about 4.5× our 20–30 s duel TTK ([[Power Budget and Kit Balancing]]) |
| Time-over | The fighter with more health wins the round | Common practice (not confirmed in the rulesets found) | HP lead ≥ 5 points wins, else sudden death |
| Double KO / draw | Classic Street Fighter treats double KO and double time-out alike, and a judgment decides only the final round at 1–1 (Strevival, SF history). Evo Japan replays a drawn game under the same conditions | Community history, Evo Japan general rules (search excerpt) | Drawn round = no point; a 5-round cap ends the match |
| Character changes | Winner keeps their character, loser may switch (SF6 events, Tekken 8 at Evo Japan) | Event rulesets | Build locked for the whole match (we have no character select) |
| Meter between rounds | SF6 Super and GGST Burst carry over ([[Designing a Combat Meter]]) | Game design | Carry, capped at 50% |

## 2. The mode at a glance

| Item | Ranked 1v1 | Casual 1v1 |
|---|---|---|
| Entry | Lobby NPC (`ProximityPrompt`) or menu button | Same panel, other tab |
| Gate | Progression level (our "Power 5") + `Player.AccountAge` ≥ 30 days + not queue-locked | Progression level only |
| Queue | `RQ_1v1` sorted map, leased matcher, mutual window 75 → 400, region relax 30 s, fallback at 120 s | `CQ_1v1`, wider window, always pair after 30 s |
| Server | Reserved server per match (GUID) | Same |
| Stats | **Template** policy | **Compress**, keep 0.25 |
| Format | Best of 3 (5-round cap) | Best of 3 |
| Rating | Glicko-2 + visible points | None (hidden casual MMR optional) |
| Rewards | Cosmetic currency, season cosmetics, titles | Small cosmetic currency, daily cap |
| Spectators | Friends of either fighter, up to 6, follow-cam only | Same, plus free cam within bounds |
| Leaving | Loss + strike | Strike only |

Worst-case match length: 5 rounds × (3 + 120 + 20 s) + 4 intermissions × 6 s ≈ **12.3 min**. A typical best of 3 at our 20–30 s TTK is **2–4 min** [Computed]. The matcher's match-record TTL must outlive that (use 1,800 s, not the 600 s in the matchmaking sketch), or late spectators can't be checked against it.

## 3. Entry points

| Entry | Build | Server checks |
|---|---|---|
| **Lobby NPC** (the Yamaketzal equivalent) | `ProximityPrompt` on the NPC; `Triggered` fires on the server with the player | Distance re-check (prompt range + 2 studs), rate limit, then open the Arena panel through a remote to that client |
| **Menu button** (HUD rail) | Opens the same panel on the client | None until the player presses Queue |
| **Queue button** | One `RemoteEvent` with **no arguments** (`ArenaQueue:FireServer("Ranked")` carries only a mode id from a fixed list) | `canQueue`: profile loaded, gate passed, `lockedUntil` in the past, not combat-tagged ([[Combat Tagging and Combat Logging]]), not in a party, not already searching. Reject anything else silently with a reason code |
| **Requeue** (results screen) | Same remote, sent from the lobby after the return teleport | Same checks; recent-opponent list now includes the last opponent |

The client never sends a rating, region, build or arena. The panel shows: rank card (tier, points, provisional badge), season timer, live "N searching" count (broadcast by the leader), current lockout and the leave rule in one line ("Leaving a match counts as a loss").

## 4. Queue flow

Built on [[Cross-Server Matchmaking on Roblox]] without changes to the pairing logic:

1. The lobby writes a ticket `{id, userId, rating, at, region, recent}` to the `RQ_1v1` sorted map (TTL 60 s, refreshed every ~20 s). `rating` is the **hidden MMR** read from the session-locked profile ([[Rating Systems for PvP]]). `recent` holds opponents from the last 30 min.
2. One leader (lease in `RQ_State`) runs `Pairing.run` every 2 s: oldest ticket first, closest compatible rating, **mutual** window, recent-opponent block from both sides.
3. The leader claims both tickets (CAS `UpdateAsync`) and writes the match record (below). Then it writes `assign_<userId>` and publishes on MessagingService (fast path; the lobbies' poll is the reliable path).
4. **No accept screen at launch [Ours].** The queue is opt-in, and an accept step is where dodging happens. Cancelling before the pop costs nothing; after the pop, see section 9.
5. After 120 s: offer casual or a labelled practice bot ([[PvP Practice Bots]]), honestly worded. Never fake a match.

**Match record (extends the matchmaking note's `MatchRecord`) [Ours]:**

```lua
-- MemoryStore hash map "RQ_State", key "match_<matchId>", TTL 1800 s. Written by the leader only.
{
	serverId = "<GUID>", -- TeleportOptions.ReservedServerId; never sent to clients
	members = { userIdA, userIdB }, -- index = slot
	createdAt = os.time(),
	mode = "Ranked1v1",
	policy = "template", -- StatPolicy id
	arena = "Ring_Temple", -- picked at random by the leader from arenas with identical metrics
	buildId = "<leader's ReplicatedStorage BuildId>", -- trusted diagnostic
	spectators = {}, -- appended by lobbies with UpdateAsync, capped at 6
}
```

## 5. Match server creation and teleport data

- **Reserved server:** the lobby calls `TeleportService:TeleportAsync(ARENA_PLACE_ID, {player}, options)` with `options.ReservedServerId = record.serverId`. The first use creates the server and later uses join it **[Docs]**. Don't use `ReserveServerAsync`: the TeleportService reference marks it deprecated. Wrap the call in `pcall` and handle `TeleportInitFailed`, retrying with the same options. A failure that persists unclaims the player, and the match voids on the arena side through the arrival timeout.
- **Teleport data** (`options:SetTeleportData`) carries `{ matchId, buildId }` and nothing of value. It passes through the client, so it's **spoofable** **[Docs]**. The match server uses `matchId` only to find the MemoryStore record, then checks `members`. `buildId` is the drift diagnostic from [[Roblox Packages for Combat Content]]: compare it with the arena place's own `ReplicatedStorage` `BuildId` attribute, and with the **record's** `buildId` (written by a server, so it can be trusted). On a mismatch, log it. You can't refuse a player who has already arrived, and both fighters run the arena place's code anyway.
- **Server-kind check:** `game.PrivateServerId ~= ""` and `game.PrivateServerOwnerId == 0` means a reserved server **[Docs, via [[Custom Servers and Tournament Mode]]]**. Anything else kicks on join. Whether `PrivateServerId` equals the GUID you passed isn't documented **[Unverified]**, so don't rely on it. Only a server that holds the GUID can send players in. The record check plus default-deny on `members` is the guard.
- **Release order:** publish the arena place **before** the lobby, and restart arena servers first, so a new lobby never sends a new payload to an old arena build ([[Roblox Packages for Combat Content]], LihFolk "Server Shutdowns Soft Updates and Migration").
- **Characters:** `Players.CharacterAutoLoads = false`. The server calls `Player:LoadCharacterAsync()` for fighters only. Spectators never get a character. Without a character, StarterGui isn't cloned, so spectator UI lives in `ReplicatedFirst` or `PlayerScripts` (LihFolk "ScreenGui Fundamentals").

## 6. Match lifecycle

```mermaid
stateDiagram-v2
    [*] --> Queued: Queue remote passes canQueue
    Queued --> Idle: cancel / ticket TTL lapses
    Queued --> Fallback: waited 120 s
    Fallback --> [*]: casual or practice bot offered
    Queued --> Teleporting: leader claims both tickets, writes record
    Teleporting --> Void: TeleportAsync fails after retries
    Teleporting --> Arrival: player joins reserved server
    Arrival --> Void: 40 s timeout, profile load fails, or a fighter leaves before round 1
    Arrival --> InMatch: both fighters loaded, template stats applied

    state InMatch {
        [*] --> Countdown
        Countdown --> Fighting: 3 s deadline (both released together)
        Fighting --> RoundOver: KO / double KO
        Fighting --> RoundOver: time-over, HP lead >= 5 pts
        Fighting --> SuddenDeath: time-over, lead < 5 pts
        SuddenDeath --> RoundOver: first opponent damage
        SuddenDeath --> RoundOver: 20 s, no damage (drawn round)
        RoundOver --> Countdown: 6 s, match undecided
    }

    InMatch --> MatchOver: a round makes the score 2, or hits the 5-round cap
    InMatch --> MatchOver: fighter leaves (forfeit = loss)
    InMatch --> Void: server shutdown (BindToClose)
    MatchOver --> Results: apply rating once by matchId, log, telemetry
    Results --> [*]: 10 s, release profiles, TeleportAsync to lobby
    Void --> [*]: no rating change, teleport to lobby
    Idle --> [*]
```

`ArenaRules` sets `MatchOver` straight from inside `endRound` when a round decides the match, so there is no intermission after the deciding round. Every transition uses its **deadline** as its timestamp, so a late server tick gives the same result as an on-time one [Measured].

## 7. Loadout and stat policy

| Layer | Ranked (template) | Casual (compress 0.25) | Source |
|---|---|---|---|
| Kit, weapon class, behaviour talents | Kept (build identity) | Kept | [[Normalised PvP Modes]] |
| HP, damage multipliers, armour, posture, CDR, move speed | **Template per archetype** | 25% of the saved gap | [[Normalised PvP Modes]] |
| Number-only talents, conditional numbers (low-HP buffs, on-parry speed) | Converted to template value or off | Compressed | [[Normalised PvP Modes]] |
| Race numbers / race hit hooks | **Off / off**; features on (identity) | Compressed / on | [[Races and Passive Traits in PvP]] |
| Enchant numbers / behaviours | **Off**; behaviours off or a whitelisted behaviour at a fixed value | 25% / on | [[Weapon Enchants and Modifiers]] |
| Quality / upgrade level | Ignored (template) | Compressed | [[Weapon Enchants and Modifiers]] |
| Consumables, heals | Banned | Banned | [[Normalised PvP Modes]] |
| Cosmetics | On, telegraph layer locked | On | [[Cosmetic Monetisation for Combat Games]] |
| Hitbox-changing cosmetics | Normalised hitboxes | Normalised | [[Hitbox Design]] |

Rules: `StatPolicy.apply` runs **on the match server, at match start, in memory**, before round 1. The build is read from the profile, and the profile is session-locked, so it can't change between queueing and arrival. **The build is locked for the whole match** [Ours]. We don't copy the fighting-game "loser may switch" rule: a mid-match respec is a counter-pick tool that fixed stats don't need. Log the policy id with the match result.

## 8. Arena choice, rounds and timers

### Arena

- **Geometry:** the ranked duel ring from [[PvP Arena Design for Melee]] section 9. 96 studs across (radius 48), flat single-material floor, a 14-stud boundary wall that is all `SplatWall` + `NoParkour`, an invisible barrier to 40 studs, no cover, no hazards, spawns 64 studs apart and 16+ studs from the wall, under 400 parts, Day lighting preset ([[Arena Lighting Presets]]).
- **Ranked has no ring-outs and no lethal hazards** ([[Walls Ledges and Hazards in Combat]]). One wall splat per combo, with climb and wall-jump off during wall stun. A server **fall line 30 studs under the floor** returns a fallen player to their spawn point at the same HP (a glitch is not a kill), and the incident is logged.
- **Variety without unfairness:** 2–3 visual skins (temple, archive, cavern) on **identical collision geometry**. The leader picks one at random and writes it into the record. Players never choose an arena (no queue sniping).

### Round rules [Ours, Measured in ArenaRules]

| Rule | Value | Notes |
|---|---|---|
| Format | First to 2 (best of 3); first to 3 for finals | `roundsToWin` |
| Round cap | 5 (best of 3), 7 (best of 5) | Drawn rounds count toward the cap |
| Countdown | 3 s, both frozen and immune | Released on the same server deadline |
| Round time | 120 s | About 4.5× duel TTK |
| Ring | Radius 48 until 60 s, linear to 16 at 110 s | Revised from the arena note's single-round "shrink from 90 s, 16 at 180 s". That timing assumed one long round like Chime |
| Ring damage | 10% max HP/s outside, true damage | No meter, no combo credit, never counts as a sudden-death hit. A ring KO is a normal round loss |
| Time-over | HP-fraction lead ≥ 0.05 wins | HP only; posture isn't judged |
| Sudden death | 20 s, ring radius 12, first opponent **HP damage** wins | Chip damage counts; ring damage doesn't |
| Drawn round | SD expires, or a double KO in the same server step | No point for either |
| Match draw | Cap reached with equal wins | Rated as 0.5 each (Glicko-2 handles draws) |
| Intermission | 6 s | 2.5 s KO presentation, then the reset and the next countdown |
| Unrated threshold | Under 20 s total fight time | Integrity rule; damage-based checks run offline |

Why sudden death instead of a straight draw at time-over: in a parry game, two cautious players can time out at even HP. A short, small-ring "first touch" phase rewards whoever commits. Why 5 points of margin: a single chip hit shouldn't decide a 120 s round on time.

## 9. Countdown, spawn protection and between-round reset

**Countdown and protection [Ours, after [[PvP Arena Design for Melee]]]:**
- At `Countdown`, the server resets both fighters, pivots them to their spawn `CFrame`s, and sets `locked` (no movement, no actions, immune to damage). The client shows 3-2-1 from `PhaseEndsAt` with `workspace:GetServerTimeNow()`.
- At `Fight`, both are unlocked on the same deadline. **No protection after GO.** The spawns are 64 studs apart, so nothing can land in the first second.
- **Inputs during the countdown are dropped, not buffered.** A buffered input would let the faster connection act on frame 1 ([[Ping and Parry Fairness]]). Every `tryStartMove` checks `ArenaMatch.canDamage()`, and hits whose action token started before GO are discarded.
- After the bell (`RoundOver`), both are locked again: no free hits on a KO'd or winning opponent.

**Between-round reset:**

| Resource | Reset | Source / reason |
|---|---|---|
| HP | Full | Round = fresh duel |
| Posture | Full (no posture damage), guard-break state cleared | [[Block Parry and Posture]] |
| Stamina / dash charges | Full | [[Cooldowns Stamina and Resources]] |
| Cooldowns | All ready | Avoids "won on cooldown" rounds |
| Status effects, combo scaling, CC diminishing returns | Cleared | [[Status Effects]], [[Crowd Control Diminishing Returns]] |
| **Meter** | **Carry, capped at 50% of the bar** | [[Designing a Combat Meter]] lists reset vs carry as the choice. A cap keeps "bank it for the next round" strategy without a round-3 full-bar snowball. Open decision |
| Active awakening / install | Ends at the bell | [[Ultimate and Awakening Meters]] |
| Ultimate mid-cinematic at the bell | The cinematic finishes; damage after `RoundOver` is discarded | [[Multiplayer Cinematics and Fairness]] |

## 10. Results and rating writes

Order on the match server (the `finishMatch` path in the sketch):

1. `ArenaRules.result(state)` → winner, reason, round score, **per-slot `rated` flags**, rating score (1 / 0 / 0.5).
2. **One idempotent profile change per player** while both profiles are still loaded: skip if `matchId` is already in `appliedMatches` (a ring of 20). Otherwise compute Glicko-2 for **both** from **pre-match** values (`tau = 0.5`), update visible points (`base 20 ± 8` convergence, demotion shield), strikes, `recent` opponents, the per-opponent daily counter and rewards, and push `matchId`, all in the **same** change ([[Rating Systems for PvP]], [[Seasons Tiers and Leaderboards]]).
3. Log once to a `RankedMatches` data store keyed by `matchId`: members, ratings before and after, round history, fight time, damage each way, parries, end reason, ping p50/p90, region, input type, JobId, both build ids.
4. Leaderboards are written **from the profile on an interval**, never per match (the ordered-store write budget is `30 + 5 × players` per minute) ([[Seasons Tiers and Leaderboards]]).
5. Show the result. After 10 s, release the profiles, then `TeleportAsync` to the lobby. If that fails, kick with a "rejoin" message (the profile is already saved).

| End | Winner rated | Loser rated | Notes |
|---|---|---|---|
| Score 2–0 / 2–1 | Yes, if fight time ≥ 20 s | Same | Normal |
| Cap, unequal wins | Same | Same | Leader wins |
| Cap, equal wins | 0.5 each | 0.5 each | Rated draw |
| Forfeit (left mid-match) | **Only if fight time ≥ 20 s** | **Always** (loss) | Stops quick-leave feeding [Ours] |
| Void (no-show, crash, shutdown, load failure) | No | No | "Match voided" on return |

Season rollover is lazy (on profile load). A match applied after a season boundary goes to the **new** season block, and the old block is archived first ([[Seasons Tiers and Leaderboards]]).

## 11. Leaving and disconnects

Roblox can't tell a crash from Alt+F4. `PlayerRemoving` only gives `Unknown`, `PlatformKick` or `CreatorKick` **[Docs, via [[Combat Tagging and Combat Logging]]]**. So:

| When | Outcome | Penalty |
|---|---|---|
| Teleport fails / never arrives | Void | No-show strike **only** if logs show the player was in the lobby when the teleport fired |
| Arrives, leaves before round 1's countdown | Void | **Dodge strike** (they saw who they drew) |
| Leaves at any point from round 1's countdown to the result | **Forfeit loss** | Leave strike; lockout ladder 0 / 5 / 15 / 60 min / 24 h, one strike removed per clean game ([[Ranked Integrity - Smurfs Leavers Boosting]]) |
| Opponent leaves | Stayer wins (rated only if fight time ≥ 20 s) | None |
| Server shutdown (`BindToClose`) or crash | Void | None. Never guess a result |
| Own kick (exploit detection) | Forfeit loss | Through the anti-cheat ladder ([[Anti-Cheat Response Ladder and Ban API]]) |

- **No reconnect grace at launch [Ours].** The loss is written in `PlayerRemoving`, before `releaseProfile`, so it saves even on a crash. A grace period would mean either holding the session open or reversing a written result. `ArenaRules.pause/resume` exists for tournament auto-pause ([[Custom Servers and Tournament Mode]]), where results aren't written to ranked profiles.
- Show the rule **before** it bites: in the Arena panel, on the loading screen and in our own "Leave match" button ("Counts as a loss and adds a queue lock"). The Roblox menu's Leave can't be intercepted, so the warning has to come earlier.
- **Crash hardening (open decision):** LihFolk's "abandoned match" flag writes `activeMatch = matchId` into the profile on load and clears it in the result change. If a later load finds it still set, and the match log shows no result, apply a pending leave penalty. This covers the case where the arena server itself dies after the leaver's session was lost.

## 12. Spectators

Follow [[Spectating and Kill Cams]]:
- **Who:** friends of either fighter, from a "Watch" button on the friend's lobby card. The lobby appends the UserId to `record.spectators` (hash-map `UpdateAsync`, cap 6) and teleports them with the same `ReservedServerId`. The arena server re-reads the record for unknown arrivals and kicks anyone not listed.
- **What:** no character (`CharacterAutoLoads = false`), `Camera.CameraSubject` cycles between the two fighters' Humanoids (Q/E, shoulder buttons, on-screen buttons), and the camera returns to the subject after a fighter's character respawns. **No free cam in ranked.** The spectator HUD shows what both fighters already see: both HP and posture bars, round pips and timer. No cooldowns.
- **Ghosting in 1v1 is low stakes.** There's no teammate to inform, and both fighters see each other. The only leak is camera angle (a spectator can see behind a fighter). Accept it for friends. Tournament spectating uses the delayed, server-buffered view ([[Custom Servers and Tournament Mode]]).
- **Kill cam:** level 1 ("frame the killer", 2.5 s) during the intermission for everyone in the server. The level-3 server replay of the last 4 s before a round-ending KO is a later addition (about 3 KB per character, [[Spectating and Kill Cams]]). Fighters see "N watching" in a corner.
- Spectators are excluded from every hitbox query and collision group (they have no character, so this is free here).

## 13. Rewards (cosmetic only)

| Reward | Rule | Anti-farm |
|---|---|---|
| Arena Marks (cosmetic-only currency) | Win 10, loss 3, draw 0, only on **rated** matches | None during placement (first 10 games); daily cap of 150; zero from unrated or void matches |
| Season cosmetics | By **wins at a tier** (e.g. 20 wins at Gold), granted at lazy rollover, idempotent by season | Peak-only rewards invite boosting; games-at-tier doesn't ([[Seasons Tiers and Leaderboards]]) |
| Apex name accents | By leaderboard position (top 1 / 10 / 50 / 250 / 1000), like Chime | Removed by the integrity ladder |
| Win-streak flair | A cosmetic aura tier at 3 / 6 / 10 streak, ranked only, ends on a loss | Streak counts rated wins only |
| Season title | Highest tier held for 10+ games | |

Never: stats, cooldowns, rerolls, tradable items, Robux-purchasable skips of the gate ([[Cosmetic Monetisation for Combat Games]]). Chime's chests and Type Soul's power rewards are the cautionary examples ([[Ranked in Roblox Combat Games]]).

## 14. Anti-abuse

| Abuse | Guard in this mode | Source |
|---|---|---|
| Smurfs / alts | Progression gate + `AccountAge` ≥ 30 days, Glicko-2 RD 350 fast placement, provisional badge, no rewards in placement | [[Ranked Integrity - Smurfs Leavers Boosting]] |
| Win trading | Recent-opponent block (30 min) in `Pairing.compatible`; per-opponent daily cap (full, full, half, zero); unrated under 20 s fight time; quick forfeit pays the stayer nothing | Same |
| Alt farming / feeding | All of the above, plus the offline flag "loser dealt under 5% of normal damage", pair frequency over 5 in 24 h, alternating W/L over 6+ | Same |
| Queue sniping | No arena choice, no opponent preview, no per-band queue counts, no named challenges in ranked | Same |
| Draw farming | Draws pay no marks; repeated draws between one pair are flagged | LihFolk "Arena Rounds with Teams and Spectating End to End" (don't reward draws) |
| Stalling | The ring, sudden death, round cap | Section 8 |
| Exploits deciding a match | Server-authoritative combat, parry reaction-time stats (best sample in ranked) | [[Anti-Exploit for Combat]], [[Auto-Parry Detection and Cue Design]] |
| Enforcement | Score → review → void and recompute from the match log → board removal → season suspension → `Players:BanAsync` (alts included unless `ExcludeAltAccounts = true`) | [[Anti-Cheat Response Ladder and Ban API]] |

## 15. Telemetry

AnalyticsService: `LogCustomEvent(player, name, value, customFields)` is server only, published games only, up to **3 custom fields**, string values, **≤ 8,000 unique field combinations**, **≤ 100 event names** **[Docs, via [[Build Meta Management and Telemetry]]]**. Seven event names here:

| Event | Value | Field 1 | Field 2 | Field 3 | Question |
|---|---|---|---|---|---|
| `ArenaQueue` | seconds waited | Outcome (`Matched`/`Cancelled`/`Timeout`) | Region (6) | Tier band (7) | Is the queue healthy per region? |
| `ArenaMatchStart` | 1 | Mode | Arena skin | BuildMatch (`Yes`/`No`) | Drift between places |
| `ArenaRoundEnd` | round seconds | Reason (KO, DoubleKO, TimeOver, SuddenDeath, Draw) | Round (`R1`–`R7`) | Outcome | Is the ring or the timer deciding rounds? |
| `ArenaMatchEnd` | fight seconds | End reason | Outcome | Tier band | Match length, forfeit rate |
| `ArenaLeave` | 1 | Phase | Round | Tier band | When do people leave? |
| `PvPResult`, `PvPMatchup` | 1 | (as defined in the meta note) | | | Build win rate and matchup matrix |

Health targets [Rule of thumb]: queue p50 under 30 s and p90 under 90 s per region; time-over rounds under 15% and sudden-death rounds under 5% (higher means the timer or ring is too generous or the meta too passive); forfeit rate under 5%; ranked ping p90 under 150 ms ([[Cross-Server Matchmaking on Roblox]]). Matchup matrices need your own aggregation per match, not AnalyticsService ([[Build Meta Management and Telemetry]]).

## 16. UI flow

```
Lobby ── NPC prompt / menu ──▶ Arena panel (Ranked | Casual tabs, rank card, season, rule line, Queue)
   │                                   │ Queue
   │                                   ▼
   │                       Searching banner (time, "N searching", Cancel)  ──▶ timeout: fallback offer
   │                                   │ match found (no accept step)
   │                                   ▼
   │                       Teleport screen (TeleportService:SetTeleportGui on the client; static, light)
   ▼                                   ▼
Return ◀── Results (W/L, round score, points ±, tier bar, marks, Requeue / Lobby) ◀── Match HUD
```

**Match HUD** ([[Combat HUD Design]]: status at the edges, feedback in the centre):
- **Top-centre, fighting-game style:** both HP bars mirrored (you on the left), posture segments under each, round pips under the bars, round timer between them, and small ping bars for both (cuts "lag" accusations).
- **Centre, under 1 s each:** "3-2-1-FIGHT", "ROUND 2", "SUDDEN DEATH", "TIME", KO callouts ([[KO and Finishing Blow Presentation]]).
- **Ring:** an in-world ring wall plus a screen-edge vignette, an "OUTSIDE" label and a low pulse sound when outside. Colour is never the only channel ([[Colour-blind Safe Combat]]). The timer turns into a ring-closing bar from 60 s.
- Own skills and meter stay where the normal HUD has them ([[Mobile Combat Button Layout]] on touch). Respect `CoreUISafeInsets`, `PreferredTextSize` and `ReducedMotionEnabled`.
- **Results:** visible points change and tier progress only. **Never show MMR** ([[Rating Systems for PvP]]). A "Provisional" badge shows during placement.
- **Spectator HUD:** both bars, pips, timer, the name being followed, cycle buttons.

## 17. Code

### ArenaRules.luau (pure round logic) [Measured: 45 checks pass, Lune 0.10.5, 2026-11-05]

```lua
--!strict
-- ArenaRules.luau: pure round logic for a 1v1 arena match.
-- No Roblox APIs. Time is injected (pass workspace:GetServerTimeNow() on the server).
-- Slots are 1 and 2. Deadlines, not task.delay, drive every transition.

export type Slot = number
export type Phase = "Countdown" | "Fighting" | "SuddenDeath" | "RoundOver" | "MatchOver"
export type RoundEnd = "KO" | "DoubleKO" | "TimeOver" | "SuddenDeath" | "Draw"
export type MatchEnd = "Score" | "MaxRounds" | "Forfeit" | "Void"

export type Config = {
	roundsToWin: number, -- 2 = best of 3, 3 = best of 5
	maxRounds: number, -- hard cap including drawn rounds
	countdown: number, -- frozen pre-round countdown (s)
	roundTime: number, -- fight time before time-over judgment (s)
	ringShrinkStart: number, -- seconds into the round
	ringShrinkEnd: number,
	ringRadiusStart: number, -- studs
	ringRadiusEnd: number,
	ringDps: number, -- fraction of max HP per second outside the ring
	suddenDeathTime: number,
	suddenDeathRadius: number,
	judgeMargin: number, -- HP-fraction lead needed to win on time
	intermission: number, -- between rounds (s)
	minRatedFightTime: number, -- total fight seconds below which a match is unrated
}

export type RoundRecord = { round: number, winner: Slot?, reason: RoundEnd, fightTime: number }

export type State = {
	cfg: Config,
	phase: Phase,
	round: number,
	roundId: number, -- bumps every round; stale callbacks compare it
	phaseEndsAt: number,
	fightStartedAt: number, -- start of the current round's fight
	wins: { number },
	history: { RoundRecord },
	fightTime: number, -- seconds spent fighting, all rounds
	pausedAt: number?,
	winner: Slot?, -- match winner; nil while running or on a draw/void
	endReason: MatchEnd?,
}

export type Event = { kind: string, round: number, winner: Slot?, reason: string? }

export type Result = {
	winner: Slot?,
	reason: MatchEnd,
	score: { number },
	rated: { boolean }, -- per slot: does this match change that player's rating?
	ratingScore: { number }, -- 1 win, 0 loss, 0.5 draw (Glicko-2 input)
}

local ArenaRules = {}

ArenaRules.RANKED_BO3 = table.freeze({
	roundsToWin = 2,
	maxRounds = 5,
	countdown = 3,
	roundTime = 120,
	ringShrinkStart = 60,
	ringShrinkEnd = 110,
	ringRadiusStart = 48,
	ringRadiusEnd = 16,
	ringDps = 0.10,
	suddenDeathTime = 20,
	suddenDeathRadius = 12,
	judgeMargin = 0.05,
	intermission = 6,
	minRatedFightTime = 20,
}) :: Config

local function other(slot: Slot): Slot
	return if slot == 1 then 2 else 1
end

function ArenaRules.new(cfg: Config, now: number): State
	return {
		cfg = cfg,
		phase = "Countdown",
		round = 1,
		roundId = 1,
		phaseEndsAt = now + cfg.countdown,
		fightStartedAt = 0,
		wins = { 0, 0 },
		history = {},
		fightTime = 0,
		pausedAt = nil,
		winner = nil,
		endReason = nil,
	}
end

function ArenaRules.canDamage(s: State): boolean
	return (s.phase == "Fighting" or s.phase == "SuddenDeath") and s.pausedAt == nil
end

function ArenaRules.ringRadius(s: State, now: number): number
	local c = s.cfg
	if s.phase == "SuddenDeath" then
		return c.suddenDeathRadius
	elseif s.phase ~= "Fighting" then
		return c.ringRadiusStart
	end
	local t = (s.pausedAt or now) - s.fightStartedAt
	if t <= c.ringShrinkStart then
		return c.ringRadiusStart
	elseif t >= c.ringShrinkEnd then
		return c.ringRadiusEnd
	end
	local a = (t - c.ringShrinkStart) / (c.ringShrinkEnd - c.ringShrinkStart)
	return c.ringRadiusStart + (c.ringRadiusEnd - c.ringRadiusStart) * a
end

-- Damage for one tick of dt seconds at `distance` studs from the arena centre (horizontal).
function ArenaRules.ringDamage(s: State, now: number, distance: number, maxHp: number, dt: number): number
	if not ArenaRules.canDamage(s) or distance <= ArenaRules.ringRadius(s, now) then
		return 0
	end
	return s.cfg.ringDps * maxHp * dt
end

local function finish(s: State, winner: Slot?, reason: MatchEnd, events: { Event })
	s.phase = "MatchOver"
	s.winner = winner
	s.endReason = reason
	s.phaseEndsAt = math.huge
	table.insert(events, { kind = "MatchOver", round = s.round, winner = winner, reason = reason })
end

local function endRound(s: State, at: number, winner: Slot?, reason: RoundEnd, events: { Event })
	local fought = math.max(0, at - s.fightStartedAt)
	s.fightTime += fought
	table.insert(s.history, { round = s.round, winner = winner, reason = reason, fightTime = fought })
	if winner then
		s.wins[winner] += 1
	end
	table.insert(events, { kind = "RoundOver", round = s.round, winner = winner, reason = reason })
	local c = s.cfg
	if winner and s.wins[winner] >= c.roundsToWin then
		finish(s, winner, "Score", events)
	elseif #s.history >= c.maxRounds then
		local w: Slot? = nil
		if s.wins[1] ~= s.wins[2] then
			w = if s.wins[1] > s.wins[2] then 1 else 2
		end
		finish(s, w, "MaxRounds", events)
	else
		s.phase = "RoundOver"
		s.phaseEndsAt = at + c.intermission
	end
end

-- Run every deadline that has passed. hp = current HP fractions {slot1, slot2} (0..1),
-- only read at time-over. Transitions use the deadline as their timestamp, so a late
-- tick gives the same result as an on-time one.
function ArenaRules.advance(s: State, now: number, hp: { number }): { Event }
	local events: { Event } = {}
	while s.pausedAt == nil and s.phase ~= "MatchOver" and now >= s.phaseEndsAt do
		local at = s.phaseEndsAt
		local c = s.cfg
		if s.phase == "Countdown" then
			s.phase = "Fighting"
			s.fightStartedAt = at
			s.phaseEndsAt = at + c.roundTime
			table.insert(events, { kind = "Fight", round = s.round })
		elseif s.phase == "Fighting" then
			local lead = hp[1] - hp[2]
			if math.abs(lead) >= c.judgeMargin then
				endRound(s, at, if lead > 0 then 1 else 2, "TimeOver", events)
			else
				s.phase = "SuddenDeath"
				s.phaseEndsAt = at + c.suddenDeathTime
				table.insert(events, { kind = "SuddenDeath", round = s.round })
			end
		elseif s.phase == "SuddenDeath" then
			endRound(s, at, nil, "Draw", events)
		elseif s.phase == "RoundOver" then
			s.round += 1
			s.roundId += 1
			s.phase = "Countdown"
			s.phaseEndsAt = at + c.countdown
			table.insert(events, { kind = "Countdown", round = s.round })
		end
	end
	return events
end

-- One or two players reached 0 HP in the same server step. Stale roundIds are ignored.
function ArenaRules.onKO(s: State, now: number, roundId: number, losers: { Slot }): { Event }
	local events: { Event } = {}
	if roundId ~= s.roundId or not ArenaRules.canDamage(s) or #losers == 0 then
		return events
	end
	if #losers >= 2 and losers[1] ~= losers[2] then
		endRound(s, now, nil, "DoubleKO", events)
	else
		endRound(s, now, other(losers[1]), "KO", events)
	end
	return events
end

-- Sudden death: the first server-confirmed HP damage from the opponent wins the round.
-- Ring damage must not be reported here.
function ArenaRules.onSuddenDeathHit(s: State, now: number, roundId: number, victim: Slot): { Event }
	local events: { Event } = {}
	if roundId ~= s.roundId or s.phase ~= "SuddenDeath" or s.pausedAt ~= nil then
		return events
	end
	endRound(s, now, other(victim), "SuddenDeath", events)
	return events
end

function ArenaRules.onForfeit(s: State, now: number, leaver: Slot): { Event }
	local events: { Event } = {}
	if s.phase == "MatchOver" then
		return events
	end
	if ArenaRules.canDamage(s) then
		s.fightTime += math.max(0, now - s.fightStartedAt)
	end
	finish(s, other(leaver), "Forfeit", events)
	return events
end

function ArenaRules.void(s: State): { Event }
	local events: { Event } = {}
	if s.phase ~= "MatchOver" then
		finish(s, nil, "Void", events)
	end
	return events
end

-- Pause stops every clock (tournament referee or auto-pause). Resume shifts deadlines.
function ArenaRules.pause(s: State, now: number)
	if s.pausedAt == nil and s.phase ~= "MatchOver" then
		s.pausedAt = now
	end
end

function ArenaRules.resume(s: State, now: number)
	local p = s.pausedAt
	if p == nil then
		return
	end
	local d = math.max(0, now - p)
	s.phaseEndsAt += d
	s.fightStartedAt += d
	s.pausedAt = nil
end

function ArenaRules.result(s: State): Result?
	if s.phase ~= "MatchOver" or s.endReason == nil then
		return nil
	end
	local reason = s.endReason :: MatchEnd
	local w = s.winner
	local longEnough = s.fightTime >= s.cfg.minRatedFightTime
	local rated = { false, false }
	local score = { 0.5, 0.5 }
	if w then
		score[w], score[other(w)] = 1, 0
	end
	if reason == "Forfeit" and w then
		rated[other(w)] = true -- the leaver always takes the loss
		rated[w] = longEnough -- a quick forfeit pays the stayer nothing (anti-feeding)
	elseif reason == "Score" or reason == "MaxRounds" then
		rated[1], rated[2] = longEnough, longEnough
	end
	return {
		winner = w,
		reason = reason,
		score = table.clone(s.wins),
		rated = rated,
		ratingScore = score,
	}
end

return ArenaRules
```

What the 45 checks cover: the countdown → fight deadline; ring radius at 60 / 85 / 115 s and ring damage inside, outside and during the countdown; a 2–0 best of 3 with rated flags and fight time; a stale-`roundId` KO ignored (the classic `task.delay` bug); KOs ignored during the countdown and intermission; time-over judgment and its fight time; close HP → sudden death → first hit wins; sudden death expiring → drawn round, and a sudden-death hit ignored outside sudden death; one late tick catching up through four deadlines on deadline timestamps; double KO = drawn round; the 5-round cap → rated match draw, and the cap with a 1–0 lead; quick vs late forfeit rated flags and forfeit-after-end ignored; a 10 s 2–0 being unrated; void; pause freezing damage, time-over and the ring, and resume shifting deadlines; best of 5 (2–0 continues, 3–0 ends).

### ArenaMatch.luau (server state machine) [UNTESTED: not run, not type-checked]

```lua
--!strict
-- ServerScriptService/Arena/ArenaMatch.luau
-- UNTESTED SKETCH: not run, not type-checked. Needs a two-account live test (teleports and
-- reserved servers do not work in Studio). Round logic lives in ArenaRules (ran in Lune).
local AnalyticsService = game:GetService("AnalyticsService")
local MemoryStoreService = game:GetService("MemoryStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TeleportService = game:GetService("TeleportService")

local ArenaRules = require(script.Parent.ArenaRules)

local LOBBY_PLACE_ID = 0 -- set per universe
local ARRIVAL_TIMEOUT = 40 -- both fighters loaded or the match is void
local TICK = 0.1 -- server step for deadlines, ring damage and attribute writes
local RESULTS_HOLD = 10 -- seconds on the results screen before teleporting home
local MAX_SPECTATORS = 6

type Rules = ArenaRules.State
type MatchRecord = {
	members: { number }, -- [1] = slot 1, [2] = slot 2
	spectators: { number }?,
	mode: string, -- "Ranked1v1" | "Casual1v1"
	policy: string, -- StatPolicy id: "template" (ranked) | "compress" (casual)
	arena: string, -- arena model name, picked by the matcher, never by a player
	buildId: string, -- the lobby build that formed the match (server-written, trusted)
}

-- Everything game-specific is injected so this file only owns the lifecycle.
export type Deps = {
	loadProfile: (Player) -> boolean, -- session-locked load; false = failed
	releaseProfile: (Player) -> (),
	applyMatchStats: (Player, policy: string) -> (), -- StatPolicy, in memory only
	resetFighter: (Player, meterKeep: number) -> (), -- HP, posture, stamina, cooldowns, statuses, meter
	setLocked: (Player, locked: boolean) -> (), -- frozen + immune to damage (countdown, intermission)
	hpFraction: (Player) -> number,
	dealRingDamage: (Player, amount: number) -> (), -- true damage, no meter, no combat credit
	spawnCFrame: (slot: number) -> CFrame,
	arenaCentre: Vector3,
	-- Writes rating, visible points, rewards and matchId into both loaded profiles in one
	-- idempotent change (matchId ring buffer). Returns false if a profile was not loaded.
	applyResult: (matchId: string, fighters: { Player }, result: ArenaRules.Result) -> boolean,
	logMatch: (matchId: string, summary: { [string]: any }) -> (), -- RankedMatches store, keyed by matchId
	tierBand: (Player) -> string, -- fixed label list for analytics
}

local ArenaMatch = {}

local deps: Deps
local stateMap = MemoryStoreService:GetHashMap("RQ_State") -- same map the matcher writes
local record: MatchRecord? = nil
local matchId: string? = nil
local fighters: { Player } = {} -- index = slot
local loaded: { [Player]: boolean } = {}
local spectators: { [Player]: boolean } = {}
local rules: Rules? = nil
local finished = false
local shuttingDown = false
local startedAt = 0

local stateFolder = Instance.new("Configuration")
stateFolder.Name = "ArenaState" -- clients read attributes only
stateFolder.Parent = ReplicatedStorage

local function now(): number
	return workspace:GetServerTimeNow()
end

local function field(i: number): string
	local keys = { Enum.AnalyticsCustomFieldKeys.CustomField01, Enum.AnalyticsCustomFieldKeys.CustomField02, Enum.AnalyticsCustomFieldKeys.CustomField03 }
	return keys[i].Name
end

local function logEvent(player: Player, name: string, value: number, a: string, b: string, c: string)
	pcall(function()
		AnalyticsService:LogCustomEvent(player, name, value, { [field(1)] = a, [field(2)] = b, [field(3)] = c })
	end)
end

local function slotOf(player: Player): number?
	for slot, p in fighters do
		if p == player then
			return slot
		end
	end
	return nil
end

local function publish(s: Rules)
	-- Attribute writes are cheap when unchanged values are skipped.
	local function set(name: string, value: any)
		if stateFolder:GetAttribute(name) ~= value then
			stateFolder:SetAttribute(name, value)
		end
	end
	set("Phase", s.phase)
	set("Round", s.round)
	set("PhaseEndsAt", if s.phaseEndsAt == math.huge then 0 else s.phaseEndsAt)
	set("FightStartedAt", s.fightStartedAt) -- client draws the ring from config + this
	set("Wins1", s.wins[1])
	set("Wins2", s.wins[2])
	set("Paused", s.pausedAt ~= nil)
end

------------------------------------------------------------------ results

local function teleportHome()
	local list = Players:GetPlayers()
	if #list == 0 then
		return
	end
	local ok, err = pcall(function()
		TeleportService:TeleportAsync(LOBBY_PLACE_ID, list)
	end)
	if not ok then
		warn(`[Arena] home teleport failed: {err}`)
		for _, p in list do
			p:Kick("Match finished. Rejoin to return to the lobby.")
		end
	end
end

local function finishMatch(s: Rules)
	if finished then
		return
	end
	finished = true
	local result = ArenaRules.result(s)
	local id = matchId
	if result == nil or id == nil then
		return
	end
	-- 1. Apply to profiles while every profile is still loaded (leavers included).
	local applied = result.reason ~= "Void" and deps.applyResult(id, fighters, result)
	-- 2. Log once by matchId for appeals and integrity review.
	deps.logMatch(id, {
		members = record and record.members,
		mode = record and record.mode,
		reason = result.reason,
		winner = result.winner and fighters[result.winner] and fighters[result.winner].UserId,
		score = result.score,
		rated = result.rated,
		rounds = s.history,
		fightTime = s.fightTime,
		applied = applied,
		jobId = game.JobId,
		buildId = ReplicatedStorage:GetAttribute("BuildId"),
	})
	-- 3. Telemetry: aggregates only, fixed label sets.
	for slot, p in fighters do
		if p.Parent then
			local outcome = if result.winner == nil then "Draw" elseif result.winner == slot then "Win" else "Loss"
			logEvent(p, "ArenaMatchEnd", math.floor(s.fightTime), result.reason, outcome, deps.tierBand(p))
		end
	end
	stateFolder:SetAttribute("ResultReason", result.reason)
	stateFolder:SetAttribute("ResultWinner", result.winner or 0)
	task.delay(RESULTS_HOLD, function()
		for _, p in fighters do
			if loaded[p] then
				loaded[p] = nil
				deps.releaseProfile(p) -- save and release, then teleport
			end
		end
		teleportHome()
	end)
end

------------------------------------------------------------------ rounds

local function onEvents(s: Rules, events: { ArenaRules.Event })
	for _, e in events do
		if e.kind == "Countdown" then
			for slot, p in fighters do
				deps.resetFighter(p, 0.5) -- meter carries, capped at 50% (open decision)
				deps.setLocked(p, true)
				local character = p.Character
				if character then
					character:PivotTo(deps.spawnCFrame(slot))
				end
			end
		elseif e.kind == "Fight" then
			for _, p in fighters do
				deps.setLocked(p, false) -- released together on the server deadline
			end
		elseif e.kind == "RoundOver" then
			for _, p in fighters do
				deps.setLocked(p, true) -- no free hits after the bell
			end
			local winner = if e.winner then fighters[e.winner] else nil
			for _, p in fighters do
				logEvent(p, "ArenaRoundEnd", math.floor(s.history[#s.history].fightTime), e.reason or "?", `R{e.round}`, if winner == nil then "Draw" elseif winner == p then "Win" else "Loss")
			end
		elseif e.kind == "MatchOver" then
			finishMatch(s)
		end
	end
	publish(s)
end

-- Combat calls this in the same server step that HP reached 0 (one call for a double KO).
function ArenaMatch.reportKO(losers: { Player })
	local s = rules
	if s == nil then
		return
	end
	local slots: { number } = {}
	for _, p in losers do
		local slot = slotOf(p)
		if slot then
			table.insert(slots, slot)
		end
	end
	onEvents(s, ArenaRules.onKO(s, now(), s.roundId, slots))
end

-- Combat calls this for opponent HP damage (not ring damage). Only matters in sudden death.
function ArenaMatch.reportHit(victim: Player)
	local s = rules
	local slot = slotOf(victim)
	if s and slot and s.phase == "SuddenDeath" then
		onEvents(s, ArenaRules.onSuddenDeathHit(s, now(), s.roundId, slot))
	end
end

-- Combat asks this before every hit and every damage application.
function ArenaMatch.canDamage(): boolean
	local s = rules
	return s ~= nil and ArenaRules.canDamage(s)
end

local function runMatch()
	local cfg = ArenaRules.RANKED_BO3
	local s = ArenaRules.new(cfg, now())
	rules = s
	startedAt = os.time()
	for _, p in fighters do
		deps.applyMatchStats(p, if record then record.policy else "template")
	end
	onEvents(s, { { kind = "Countdown", round = 1 } })
	local acc = 0
	local conn: RBXScriptConnection
	conn = RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < TICK then
			return
		end
		local step = acc
		acc = 0
		if s.phase == "MatchOver" then
			conn:Disconnect()
			return
		end
		local t = now()
		local hp = { deps.hpFraction(fighters[1]), deps.hpFraction(fighters[2]) }
		onEvents(s, ArenaRules.advance(s, t, hp))
		for _, p in fighters do
			local character = p.Character
			local root = character and character:FindFirstChild("HumanoidRootPart")
			if root and root:IsA("BasePart") then
				local offset = (root.Position - deps.arenaCentre) * Vector3.new(1, 0, 1)
				local amount = ArenaRules.ringDamage(s, t, offset.Magnitude, 1, step)
				if amount > 0 then
					deps.dealRingDamage(p, amount) -- fraction of max HP
				end
			end
		end
	end)
end

------------------------------------------------------------------ arrivals

local function bindRecord(hint: any): boolean
	if record then
		return true
	end
	if type(hint) ~= "string" or #hint > 64 then
		return false
	end
	local ok, value = pcall(function()
		return stateMap:GetAsync("match_" .. hint)
	end)
	if not ok or type(value) ~= "table" or type(value.members) ~= "table" or #value.members ~= 2 then
		return false
	end
	record = value :: MatchRecord
	matchId = hint
	local mine = ReplicatedStorage:GetAttribute("BuildId")
	if value.buildId ~= mine then
		warn(`[Arena] build mismatch: lobby {value.buildId}, match {mine}`) -- diagnostic only
	end
	return true
end

local function onPlayerAdded(player: Player)
	local join = player:GetJoinData()
	local data = join and join.TeleportData
	local hint = if type(data) == "table" then data.matchId else nil -- a hint: the record decides
	if not bindRecord(hint) or matchId ~= hint then
		player:Kick("This match is not available.")
		return
	end
	local rec = record :: MatchRecord
	if type(data) == "table" and data.buildId ~= ReplicatedStorage:GetAttribute("BuildId") then
		warn(`[Arena] {player.UserId} came from build {tostring(data.buildId)}`) -- spoofable, log only
	end
	local slot = table.find(rec.members, player.UserId)
	if slot == nil then
		-- Spectators are appended to the record by the lobby after the match started: re-read it.
		local okR, fresh = pcall(function()
			return stateMap:GetAsync("match_" .. (matchId :: string))
		end)
		local specs = if okR and type(fresh) == "table" and type(fresh.spectators) == "table" then fresh.spectators else {}
		local count = 0
		for _ in spectators do
			count += 1
		end
		if table.find(specs, player.UserId) and count < MAX_SPECTATORS then
			spectators[player] = true
			player:SetAttribute("ArenaRole", "Spectator") -- no character; UI lives in PlayerScripts
			return
		end
		player:Kick("This match is private.")
		return
	end
	if finished or fighters[slot] ~= nil then
		player:Kick("This match has already started.") -- no rejoin into a running ranked match
		return
	end
	fighters[slot] = player
	player:SetAttribute("ArenaRole", `Fighter{slot}`)
	if not deps.loadProfile(player) then
		player:Kick("Could not load your data. The match was voided.")
		return
	end
	loaded[player] = true
	player:LoadCharacterAsync()
end

local function onPlayerRemoving(player: Player)
	spectators[player] = nil
	local slot = slotOf(player)
	if slot and not finished then
		local s = rules
		if s == nil then
			-- Left before the first countdown: void, never a loss (teleport failures look the same).
			finished = true
		elseif shuttingDown then
			onEvents(s, ArenaRules.void(s))
		else
			local phase, round = s.phase, s.round
			onEvents(s, ArenaRules.onForfeit(s, now(), slot)) -- applies the loss while the profile is loaded
			logEvent(player, "ArenaLeave", 1, phase, `R{round}`, deps.tierBand(player))
		end
	end
	if loaded[player] then
		loaded[player] = nil
		deps.releaseProfile(player) -- only after the result is written
	end
end

function ArenaMatch.start(injected: Deps)
	deps = injected
	-- Reserved servers only: PrivateServerId set, no owner.
	if game.PrivateServerId == "" or game.PrivateServerOwnerId ~= 0 then
		Players.PlayerAdded:Connect(function(p)
			p:Kick("Arena servers are created by matchmaking.")
		end)
		return
	end
	Players.CharacterAutoLoads = false -- fighters spawn on demand; spectators never do
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(onPlayerRemoving)
	for _, p in Players:GetPlayers() do
		task.spawn(onPlayerAdded, p)
	end
	game:BindToClose(function()
		shuttingDown = true
		local s = rules
		if s and not finished then
			onEvents(s, ArenaRules.void(s)) -- never guess a result on shutdown
		end
	end)
	-- Both fighters loaded within the timeout, or void (no rating change; no-show rules apply).
	task.spawn(function()
		local deadline = os.clock() + ARRIVAL_TIMEOUT
		while os.clock() < deadline and not finished do
			if fighters[1] and fighters[2] and loaded[fighters[1]] and loaded[fighters[2]] then
				runMatch()
				return
			end
			task.wait(0.5)
		end
		finished = true
		stateFolder:SetAttribute("ResultReason", "Void")
		task.delay(5, teleportHome)
	end)
end

return ArenaMatch
```

Known gaps: kill cam, results UI and the lobby side are not shown; `deps.applyResult` must be the idempotent profile change from section 10; the `RankedMatches` write is behind `deps.logMatch`; the countdown pivot assumes the character has loaded (wait for `CharacterAdded` in real code); spectator cycling is client code; ping sampling (`Player:GetNetworkPing()`) for the match log isn't shown.

## 18. QA checklist (run on a published place with two accounts; Studio can't teleport)

| # | Case | Expected |
|---|---|---|
| 1 | Queue from the NPC and from the menu | Same panel; a spoofed remote with extra args is ignored |
| 2 | Queue while combat-tagged, queue-locked, under the gate, or profile not loaded | Rejected with a reason code |
| 3 | Two accounts queue in different lobbies | Paired within one leader cycle; both land in one reserved server |
| 4 | Third account joins the arena with a copied `matchId` in teleport data | Kicked (not in `members`) |
| 5 | Arena place joined as a public server | Everyone kicked |
| 6 | Lobby and arena on different builds | Mismatch logged by both checks; match still plays |
| 7 | One player never arrives | Void at 40 s, no rating change, no strike if a teleport failure is logged |
| 8 | Leave after arriving, before the countdown | Void + dodge strike |
| 9 | Leave in round 2 | Loss written before release; opponent wins; rated flags per section 10 |
| 10 | Leave 10 s into round 1 | Leaver loses rating; stayer gets a win with no rating |
| 11 | Inputs mashed during the countdown | Nothing executes before GO; both released on the same deadline |
| 12 | Round ends on a KO while an ultimate cinematic plays | Cinematic finishes, no damage after the bell |
| 13 | Stand outside the ring at 115 s | 10% HP/s; no meter; KO credited as a normal round loss |
| 14 | Time out at 60% vs 40% / 51% vs 50% | Round to the leader / sudden death |
| 15 | Sudden death, no hit for 20 s | Drawn round, no point, cap counter advances |
| 16 | Double KO in one server step | Drawn round |
| 17 | Five drawn or split rounds | Match ends at the cap; equal wins → rated draw |
| 18 | Between rounds | HP, posture, stamina, cooldowns and statuses reset; meter ≤ 50%; awakening ended |
| 19 | Result applied twice (simulate a retry) | Second apply skipped by `appliedMatches` |
| 20 | Server shutdown mid-round | Void; nobody's rating changes |
| 21 | Rematch the same opponent immediately | Not paired for 30 min (ranked) |
| 22 | Same pair, third win of the day | Half rating; fifth: zero |
| 23 | Friend spectates | No character, follow-cam only, cycles fighters, can't be hit, "1 watching" shown |
| 24 | Non-listed account tries to spectate | Kicked |
| 25 | Phone layout | HUD inside safe insets; ring warning readable; buttons not covered |
| 26 | Telemetry | All seven events appear the next day with the expected field values |
| 27 | Season rollover between queue and result | Result goes to the new season block; old block archived |

Add these rows to [[Combat QA Test Matrix]] when the mode is built.

## 19. Open decisions

| Decision | Default here | Alternatives |
|---|---|---|
| Format | Best of 3 ranked, best of 5 finals | One round like Chime (shorter, swingier) |
| Round timer / ring | 120 s; ring 60 → 110 s | 99 s (FG); the arena note's 90 → 180 s single-round timing |
| Meter between rounds | Carry, capped at 50% | Reset to 0; carry fully (SF6/GGST) |
| Reconnect grace | None (leave = loss) | 30–60 s grace with a paused round and a result reversal |
| Abandoned-match flag on load | Recommended, not in the sketch | Rely on `PlayerRemoving` alone |
| Accept screen | None | Accept step with dodge strikes |
| Spectators in ranked | Friends, follow-cam, no delay | Off in ranked; delayed only |
| Time-over judge | HP only, 5-point margin | Include posture; damage dealt |
| Casual MMR | Hidden casual rating for pairing only | None (pair anyone) |
| Ranked gate value | Progression level + 30-day account age | Hours played; Elite-Grade-style milestone |

## Common mistakes

- Copying Chime's **one-round** format without its pacing: a single misread ends the match, and players blame lag. If you keep one round, keep the death circle.
- Driving rounds with bare `task.delay` callbacks. Old timers end new rounds. Use deadlines plus a `roundId` guard (tested above).
- Buffering inputs during the countdown, so the lower-ping player acts first on GO.
- Trusting teleport data (`matchId`, `buildId`) for anything but lookup and diagnostics.
- Voiding the match when someone leaves (a free dodge), or writing the leave loss after the profile was released (it never saves).
- Paying the stayer full rating for a 5-second forfeit (a feeding loop between two accounts).
- Updating one player's rating, then feeding the new value into the other's update. Use pre-match values for both.
- Showing MMR or exact hidden deltas, or letting players pick the arena or a named opponent in ranked.
- Ring damage that gives meter, combo credit or sudden-death wins.
- Rewards with power (chests, rerolls) that make boosting worth paying for.
- A match-record TTL shorter than the longest possible match.
- Releasing the lobby place before the arena place.

## Checklist

- [ ] Entry: NPC prompt + menu, one no-argument queue remote, `canQueue` gate (level, `AccountAge`, lockout, combat tag, party).
- [ ] Queue: tickets with server-side rating/region/recent only; leased leader; CAS claims; record with mode, policy, arena, buildId; TTL ≥ 1,800 s.
- [ ] Teleport: `TeleportOptions.ReservedServerId` GUID, `pcall` + `TeleportInitFailed` retry, teleport data = `{matchId, buildId}` only.
- [ ] Arena server: reserved-only check, default-deny on `members`, both-loaded-or-void at 40 s, `CharacterAutoLoads = false`.
- [ ] Template stats applied in memory; race/enchant numbers off; build locked for the match.
- [ ] Ring built to the 96-stud spec; no hazards or ring-outs; fall line returns, not kills.
- [ ] `ArenaRules` in the repo with its Lune spec in CI.
- [ ] Countdown locks and drops inputs; release on the server deadline; lock again at the bell.
- [ ] Between-round reset list implemented, meter cap decided.
- [ ] Results: one idempotent change per profile, pre-match Glicko-2, match log by `matchId`, interval leaderboard writes.
- [ ] Leave = loss before release; void on shutdown, crash and no-show; strikes and lockouts.
- [ ] Spectators: record list, no character, follow-cam, no ranked free cam.
- [ ] Rewards cosmetic, none during placement, daily cap.
- [ ] Seven telemetry events plus the match log; health targets reviewed weekly.
- [ ] HUD: mirrored top-centre bars, pips, timer, ping, ring warning on two channels; results show points only.
- [ ] QA table above passed on a published place with two accounts.

## Related

[[Cross-Server Matchmaking on Roblox]] · [[Rating Systems for PvP]] · [[Seasons Tiers and Leaderboards]] · [[Ranked Integrity - Smurfs Leavers Boosting]] · [[Normalised PvP Modes]] · [[PvP Arena Design for Melee]] · [[Walls Ledges and Hazards in Combat]] · [[Designing a Combat Meter]] · [[Combat Tagging and Combat Logging]] · [[Spectating and Kill Cams]] · [[Build Meta Management and Telemetry]] · [[Combat HUD Design]] · [[Custom Servers and Tournament Mode]] · [[Ranked in Roblox Combat Games]] · [[Roblox Packages for Combat Content]] · [[Combat Systems MOC]] · [[Build Roadmap - From Zero to First Playable Combat]]

## Sources

- Deepwoken Wiki, Chime of Conflict (full wikitext via `api.php?action=parse&page=Chime_of_Conflict&prop=wikitext`, read 2026-11-05): https://deepwoken.fandom.com/wiki/Chime_of_Conflict. Covers access, modes, arenas, the Power range, one round, the death circle (about 4 min), resonances off in 1v1, rewards, ranking start (800) and floor (500), rank titles, position accents and the removed skull system.
- Evo Japan 2026, Tekken 8 rules (best of 5 rounds; best of 3 games, top 8 best of 5; winner keeps character): https://www.evojapan.gg/en/rules/tk8
- Evo Japan general rules (a drawn game is replayed under the same conditions; search excerpt only, page not fetched in full): https://evojapan.gg/rules?lng=en
- SF6 event rulesets on start.gg (99 s timer, first to 2 rounds, winner keeps character), e.g. https://www.start.gg/tournament/crossover-2025/event/street-fighter-6 and PlayVS SF6 match instructions https://help.playvs.com/en/articles/9689490-street-fighter-6-match-instructions
- Strevival, Street Fighter design history (double KO and double time-out handling, final-round judgment): https://strevival.com/?p=24716
- Roblox docs (via the linked vault notes and LihFolk V2 reference cards): TeleportService / TeleportOptions (`ReservedServerId`, `SetTeleportData`, `ReserveServerAsync` deprecated), Player `GetJoinData`, `LoadCharacterAsync`, `Players.CharacterAutoLoads`, `PlayerRemoving` exit reasons, `BindToClose`, MemoryStore hash maps, AnalyticsService `LogCustomEvent` limits, `Camera.CameraSubject`, `Players:BanAsync`
- LihFolk Vault V2: Arena Rounds with Teams and Spectating End to End (round-id guard, abandoned-round flag, don't reward draws); Teleporting and Multi-Place Games; Server Shutdowns Soft Updates and Migration; ScreenGui Fundamentals (StarterGui not cloned without a character)
- Vault notes linked throughout; `ArenaRules.luau` and its spec are ours (Lune 0.10.5)
