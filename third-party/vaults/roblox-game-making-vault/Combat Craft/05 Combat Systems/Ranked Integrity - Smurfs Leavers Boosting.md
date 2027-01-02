---
tags: [combat, ranked, anti-smurf, alt-detection, win-trading, boosting, leavers, dodging, penalties, anti-exploit, roblox]
source_confidence: medium (Roblox API facts high via LihFolk reference cards; detection heuristics are rules of thumb from competitive-game practice; Roblox-specific signals partly unverified)
updated: 2026-11-05
---
# Ranked Integrity - Smurfs Leavers Boosting

> [!tldr]
> - On Roblox an alt account is **free and instant**, so you can't stop smurfing at the door. Make it **pointless and short**: gate ranked behind real play (Type Soul needs Elite Grade, Deepwoken needs Power 5), let uncertainty-based ratings (Glicko-2 RD, volatility) **fast-track** a winning new account to its true level within ~10 games, and keep rewards cosmetic so alts farm nothing.
> - **Leaving = loss**, always, resolved on the server before the profile session ends. Dodging in the queue or at the accept screen costs a **queue lockout that escalates** (5 → 15 → 60 min) and decays after clean games. A disconnect gets one short **reconnect grace** at most, never a free void.
> - **Win-trading and boosting** show up in data: the same pair over and over, very short matches, one player never dealing damage, alternating wins, the ratings of a pair moving in lockstep. Block **rematches within N minutes**, cap **rating gained per opponent per day**, and log every match by `matchId` so you can review and roll back.
> - **Boosting by a stronger friend** (account sharing or "carry" duos): rate duo queues by the **higher** rating (TSB switched from averaging to the higher rank, per its wiki), restrict duo rating gaps, and watch for sudden skill jumps.
> - Enforcement: **score, review, then act**. Remove the board entry and roll back the season rating first. Ban only for sustained abuse, with `Players:BanAsync` (whose alt-account propagation is **on by default**; `ExcludeAltAccounts = true` turns it off).

Labels: **Docs** · **Game** = observed in a reference game (source named) · **Rule of thumb** · **Unverified**.

## Threat table

| Abuse | What it looks like | Prevention | Detection |
|---|---|---|---|
| **Smurfing** (good player on a new account) | Fresh account stomps low ranks | Ranked gate (level/hours), high starting RD so it climbs fast, conservative display rating, no ranked rewards for the first N games | Win rate over 80% in the first 20 games with large damage margins → fast-track MMR |
| **Alt for dodging a bad rating** | Main stalls high, alt grinds | Season rating is per account; rewards tied to peak *verified* rank | Shared group/IP signals are not exposed to you; see below |
| **Win-trading** (two accounts trade wins) | Same pair, short games, alternating results | Recent-opponent block, per-opponent daily rating cap, minimum match length to count | Pair frequency, match duration, damage dealt by the loser |
| **Feeding/boosting an alt** | Main loses on purpose to the alt | Same as above, plus the per-opponent daily cap (see the note below the table) | The loser dealt ~0 damage; the loser's account is much older/higher |
| **Account sharing / paid boosting** | Account skill jumps suddenly, play style changes | Hard to prevent; don't reward rank with tradable value | Volatility spike in Glicko-2, device/input type change, time-of-day change |
| **Duo carry** | High + low friend queue together, the pair is rated low | Duo rating = max (or `0.7 max + 0.3 mean`), cap the rating gap inside a party | Party rating gap distribution |
| **Leaving to dodge a loss** | Alt-F4 when losing | Leave = loss, resolved before session end | Leave rate per player |
| **Queue dodging** (cancel at accept/arrival to avoid an opponent) | Repeated no-shows | Escalating lockout; the opponent isn't penalised and is requeued with priority | No-show rate |
| **Exploits deciding the match** (autoparry, speed, knockback immunity) | Inhuman parry timing | [[Anti-Exploit for Combat]], [[Detecting Clients That Ignore Knockback]] | Parry reaction-time stats are strongest in ranked, where the sample per player is large |
| **Combat-log farming** | Fight in the open world, leave when losing | Out of scope for ranked; the combat tag in [[Status Effects]] | |

Note on feeding: a fresh alt gains a lot per win (its own RD is high), and beating a settled main is worth a lot. Meanwhile the **main's** loss to a high-RD account costs it little (the `g(φ)` term shrinks results against uncertain opponents). So feeding an alt is fast for the alt and cheap for the main. The rating maths doesn't stop it; the per-opponent cap, the rematch block and the ranked gate do.

## Smurfs: make it pointless, then short

Roblox doesn't hand you an "alt account" flag you can read in-game. What you have (Docs unless marked):

| Signal | Available? | Use |
|---|---|---|
| Account age (`Player.AccountAge`, days) | Yes | Gate ranked (e.g. ≥ 30 days old) or put young accounts in a provisional pool |
| Your own playtime/level in this game | Yes | The best gate: Type Soul **Elite Grade**, Deepwoken **Power 5** for Chime of Conflict ([[Ranked in Roblox Combat Games]]) |
| Verified/ID-checked or age-checked status | Partly, via platform features and policy APIs; check current docs before relying on it | Unverified for gating |
| Same household/IP | **No** (not exposed). Roblox's own matchmaking Friends signal treats "sharing the joining player's IP" as preferred internally (Docs) but doesn't give it to you | |
| Ban propagation to alts | **Yes**: `Players:BanAsync` applies to suspected alternate accounts unless `ExcludeAltAccounts = true` (Docs via LihFolk) | Roblox does the alt linking for bans; you can't query it |

Design, in order:
1. **Gate**: level or hours played, plus account age. That costs a smurf 5–20 hours per alt. Type Soul and Deepwoken both gate by progression.
2. **Fast-track**: start new ranked accounts at RD 350. Glicko-2 moves a winning newcomer ~160 points per early win ([[Rating Systems for PvP]], measured). Add a **smurf boost**: if win rate is over 80% across the first 15 games and the average damage margin is large, add a one-time +200 MMR jump (Rule of thumb). Overwatch- and Valorant-style games publicly describe similar "fast placement" behaviour (Unverified details).
3. **No reward for the first N ranked games**, and seasonal rewards based on **games played at a tier** (e.g. 20 wins at Gold), not on one peak.
4. **Show the opponent's games played** (or a "Provisional" badge), so a stomp by a 3-game account reads as "placement", not "unfair matchmaking".

## Leavers and dodgers

| Event | Rating | Penalty | Notes |
|---|---|---|---|
| Leaves during the fight | **Loss** (full) | Leave strike | Resolve in `PlayerRemoving` *before* the profile's `EndSession` ([[Cross-Server Matchmaking on Roblox]]) |
| Disconnect (crash, network) | Loss unless they return within the **reconnect grace** | Leave strike after the grace | Grace 60 s max, fight paused for the remaining player only if your game supports it; otherwise no grace (Rule of thumb) |
| No-show after match found | Match **void** | No-show strike **only** if logs show they were in the lobby at teleport time | Teleport failures aren't the player's fault |
| Cancels at the accept screen | No match | Dodge strike | Opponent requeued with priority and original `at` |
| Opponent leaves | **Win** for the stayer, at full value | | Some games give reduced loss protection to teammates in team modes |
| Server crash | Void | None | Never guess a result |

**Escalating lockout** (Rule of thumb): strikes in the last 24 h → queue lockout of 0 / 5 / 15 / 60 min / 24 h. Each clean game removes one strike. Store strikes and `lockedUntil` in the profile, and check them in `canQueue`. Deepwoken's patch notes record fixing an Elo loss for disconnects **during the pre-fight countdown**. So decide explicitly which phases count ([[Ranked in Roblox Combat Games]]).

Player-facing rule: **show the penalty before it happens** ("Leaving now counts as a loss and adds a 15 min queue lock"). That alone cuts leaves.

## Win-trading and boosting

### Prevention (cheap, do all of it)

- **Recent-opponent block**: no rematch with the same opponent within 10–30 min (Rule of thumb). Implemented in `Pairing.compatible` via `recent` ([[Cross-Server Matchmaking on Roblox]], tested in Lune). At low population, relax it only after `maxWait`, and then only for unranked.
- **Per-opponent daily cap**: rating from one opponent counts fully for the first 2 games a day, then half, then zero.
- **Minimum match length**: a match under ~20 s (or with under X total damage dealt) counts as no contest. Pick X from your own TTK numbers ([[Power Budget and Kit Balancing]]).
- **No queue sniping**: don't show who is queueing, don't let players pick a server or arena, don't expose the leader's queue count per rating band.
- **Duo rating = higher member's rating** (or a max-weighted blend). Cap the gap allowed inside a party (e.g. 400).

### Detection (log first, act later)

Log per `matchId`: both userIds, pre/post ratings, duration, damage dealt each way, hits landed, parries, end reason, region, ping, input type. Then flag:

| Signal | Threshold idea (tune) |
|---|---|
| Pair frequency | Same pair over 5 times in 24 h |
| Alternating results in a pair | W/L/W/L over 6+ games |
| Loser dealt ~0 damage | Under 5% of a normal match's damage, repeatedly |
| Very short matches | Under 20 s, repeatedly |
| Rating lockstep | Two accounts' ratings climbing together on a small set of opponents |
| Volatility spike | Glicko-2 σ jumps (account shared or sold) |
| Input/device switch with a skill jump | Report-only signal ([[Combat Controls Accessibility and Device Fairness]]) |

Run the scoring on an interval (an Open Cloud job reading the match log, or a server job), not in the match path. Feed flags into the suspicion score from [[Anti-Exploit for Combat]].

## Enforcement ladder

1. **Silent**: void the suspicious matches and recompute both accounts' season rating from the match log (that's why you log by matchId).
2. **Board removal**: remove the entry from the leaderboard and set a profile flag so it isn't re-written on next join.
3. **Ranked suspension** for the season (profile flag checked by `canQueue`).
4. **Ban** for repeated or commercial boosting: `Players:BanAsync({ UserIds, Duration, DisplayReason, PrivateReason, ApplyToUniverse, ExcludeAltAccounts })`. Alts are included unless you opt out (Docs via LihFolk). Keep an appeal path and an audit log.

Never auto-ban on one heuristic. Lag, a friend's dead controller or a genuinely bad game look identical to "throwing" in a single match.

## Common mistakes

- Treating smurfs as a ban problem. On a free platform you can't win that. Make smurfing useless and short.
- Voiding the match when someone leaves. That turns leaving into a free dodge.
- Penalising teleport failures as no-shows.
- Applying the leave loss after the profile session ended, so it never saves.
- Averaging duo ratings (TSB moved away from this; see [[Ranked in Roblox Combat Games]]).
- Rank rewards with stats or trade value (Type Soul's power rewards make boosting worth paying for; [[Type Soul Combat Breakdown]]).
- No match log, so you can't undo a win-trading ring after you find it.
- Showing exact MMR changes, which lets players time dodges.
- Auto-banning on a single flag.

## Checklist

- [ ] Ranked gate: progression level plus minimum `AccountAge`.
- [ ] New accounts: high RD, provisional badge, no rewards for the first N games, smurf fast-track rule.
- [ ] Leave = loss resolved before the session ends; reconnect grace policy decided.
- [ ] No-show vs dodge vs teleport failure distinguished in logs.
- [ ] Escalating queue lockout stored in the profile; strikes decay with clean games.
- [ ] Recent-opponent block, per-opponent daily cap, minimum match length.
- [ ] Duo rating = max; party rating-gap cap.
- [ ] Every match logged by `matchId` with damage, duration, end reason.
- [ ] Weekly integrity report: pair frequency, short matches, zero-damage losses, volatility spikes.
- [ ] Enforcement ladder written down; BanAsync alt propagation decision made.

## Related

[[Rating Systems for PvP]] · [[Cross-Server Matchmaking on Roblox]] · [[Seasons Tiers and Leaderboards]] · [[Ranked in Roblox Combat Games]] · [[Anti-Exploit for Combat]] · [[Status Effects]] · [[Combat Controls Accessibility and Device Fairness]] · [[Combat Systems MOC]]

## Sources

- Roblox docs (via LihFolk reference cards verified 2026-10-29): Players:BanAsync config incl. `ExcludeAltAccounts` default false; Player.AccountAge
- Roblox docs, Attributes and signals (Friends signal treats shared IP as a preferred player): https://create.roblox.com/docs/matchmaking/attributes-and-signals
- TSB community wiki, Ranked/Updates pages (duos rated by the higher rank instead of the average; strict matchmaking option), via search excerpts 2026-11-05: https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Ranked · https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Updates
- Deepwoken patch notes as mirrored on the wiki's Version History (2.19b disconnect-during-countdown Elo fix), via search excerpt 2026-11-05: https://deepwoken.fandom.com/wiki/Version_History/2022-2021
- Riot support, Placements, promotions, demotions and decay: https://support.riotgames.com/en-us/league-of-legends/gameplay/placements-promotions-series-demotions-and-decay/
- LihFolk Vault V2: Matchmaking Queues with MemoryStore (party rating max/blend, client must not send rating); Logging Bans and Appeals; Players - Engine Reference Card
