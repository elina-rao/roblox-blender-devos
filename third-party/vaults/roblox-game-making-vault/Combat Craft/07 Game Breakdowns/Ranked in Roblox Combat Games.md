---
tags: [breakdown, ranked, matchmaking, elo, deepwoken, type-soul, tsb, jjs, roblox, pvp]
source_confidence: low-medium (fan wikis and guides through search excerpts, official patch notes mirrored on wikis; the Deepwoken Chime of Conflict page was read in full through the wiki API on 2026-11-05; the Type Soul and TSB Fandom pages returned HTTP 402 to direct fetches, so those came through excerpts; no developer statements on the rating maths)
updated: 2026-11-05
---
# Ranked in Roblox Combat Games

> [!tldr]
> - **Deepwoken, Chime of Conflict:** an arena you unlock at Power 5. It has 1v1 (Chime Solos, straight into matchmaking), 2v2, 3v3 and a "Challenge: Gladiator" mode. **One round, and a kill wins**; a death circle shrinks the arena and covers all of it at about **4 minutes**. You're matched within **±5 Power**, and resonances are disabled in 1v1. Rating starts at **800** with a floor of **500**; rank titles go by rating band (Initiate 500–899 up to Oathkeeper 1400+), and **name accents** go by leaderboard position (#1 "Sovereign of Conflict", 2–10 Godseeker, 11–50 Grandmaster, 51–250 Silver, 251–1000 Bronze). Rewards are EXP, chests and bell progression (wiki).
> - **Type Soul:** 1v1 / 2v2 / 3v3 queues, gated at **Elite Grade**, with an Elo leaderboard. Rewards are **power items** (rerolls, True Hogyoku, skill boxes, SP elixirs), with rarity odds rising with Elo. Since May 2026 queues pop in 0–1 s whenever anyone is queued, and a stats tab shows Elo history ([[Type Soul Combat Breakdown]]).
> - **TSB:** ranked 1v1 and 2v2 with named Elo tiers (from WOLF at 100 to COSMIC THREAT at 2600, per the community wiki). **Duos are rated by the higher rank, not the average**, and there's an opt-in **strict matchmaking** that waits for a similar rank instead of pairing anyone after a minute. 3v3 Elo with a global matchmaking menu came in the Cosmic Update (May 2026). Base stats are equal.
> - **Shared pattern:** every one rates on an Elo-style number, gates entry, and separates queues by team size. None of them publishes its maths. The two RPGs **don't equalise builds** (Deepwoken bands by Power; Type Soul doesn't band at all).
> - **Take:** progression gate, position-based apex titles, max-rated duos, strict-queue option, preloading before the fight, Elo history tab. **Leave:** power rewards, a pay-gated character in ranked, unequalised stats, "always pair" queues as the only mode.

Revised 2026-11-05: the Deepwoken Chime of Conflict facts now come from a full read of the wiki page through its API (single round, kill wins, death circle ~4 min, ±5 Power, resonances off in 1v1, rating start 800 / floor 500, rank-title bands, name accents); the HTTP 402 caveat now covers only Type Soul and TSB. Read for [[1v1 Arena Mode Spec]].

Confidence: **M** = official patch notes mirrored on a wiki, or a wiki page · **L** = one guide, or a search excerpt of a wiki page · **Gap** = not found. All game details are third-party; re-verify in-game before quoting.

## Comparison

| | Deepwoken (Chime of Conflict) | Type Soul (Ranked) | TSB (Ranked) | JJS |
|---|---|---|---|---|
| Modes | 1v1 (Chime Solos), 2v2, 3v3 (arenas TBA), Challenge: Gladiator (3–20 players vs a named opponent) · M | 1v1, 2v2, 3v3; team queues need a party · M | 1v1, 2v2; 3v3 since May 2026 · L | Ranked exists (video titles) · L |
| Gate | Unlocked from an NPC after Power 5; unusable in the Depths · M | Elite Grade (one guide says Special Grade 1) · M/L | Gap | Gap |
| Format | One round, a kill wins; elimination in 2v2/3v3; a shrinking death circle drains HP, kills knocked players outside it and covers the whole arena at about 4 min · M | Gap | Gap; a guide's "+5 ultimate game / +4 game" scoring suggests multi-game sets (conflicting) · L | Gap |
| Matching | Within ±5 Power levels; earlier patch weighed resonance and enchanted weapons · M | Similar Elo; 0–1 s pops whenever anyone is queued (May 2026) · M | Similar rank; duo = higher rank; opt-in strict mode, otherwise anyone after ~1 min · L | Gap |
| Build parity | **No**: Power banding; resonances off in 1v1 only · M | **No**: race, clan, rarity, SP all count · M | **Yes**: equal base stats · M (vault) | **Yes** · M (vault) |
| Rating | Elo-style, account-wide; starts at 800, floor 500 · M | Elo; leaderboard; a 50K Elo "Gold Rank" claim implies a cumulative score · L | Elo tiers 100 → 2600 · L | Gap |
| Tiers | Rank titles by rating band (Initiate 500–899 … Oathkeeper 1400+) plus name accents by board position (top 1000) · M | Leaderboard placement; no tier list found · L | Named tiers by Elo threshold · L | Gap |
| Rewards | EXP + chests (1 for 1v1, 3 for team modes) + bell progression (about 25 wins per stage) · M | Power items with Elo-weighted rarity; first reward's rarity sets the rest · L | Gap | Gap |
| Leaving | Patch fixed losing Elo after a disconnect during the countdown · M | Gap (open-world combat-logging costs currency) · M | Gap | Gap |
| Seasons | Gap | No fixed schedule published · L | "Current season" referenced for a 3v3 gamepass character · L | Gap |

## Deepwoken: Chime of Conflict

- **Access** (wiki · M): the Chime of Conflict is obtained from an NPC (Yamaketzal, Songseeker Temple) after Power 5, and is unusable in the Depths. Chime Solos sends you straight into matchmaking; Duos and Trios gather a team in a small area first, and team queues start only when everyone is ready. 1v1 maps (five, e.g. Temple Sparring Hall) differ from 2v2 maps (three); 3v3 arenas are listed as TBA. **Challenge: Gladiator** lets a player pick 3–20 entrants and name an opponent by user ID or username.
- **Format** (wiki · M): **one round**; killing your opponent wins the match and returns you to the lobby. In 2v2/3v3 a death eliminates you. A **death circle** forms shortly after the start and shrinks: outside it HP drains fast and knocked players die at once, and at about **4 minutes** it covers the whole arena, so everyone takes constant damage.
- **Fairness levers** (wiki, patch notes · M): opponents are within **±5 Power levels**. **Resonances are disabled in 1v1** (so an offensive resonance never meets a support one) but allowed in 2v2/3v3. Patch 1.83a made arena matchmaking consider resonance and enchanted weapons, so players without them face equipped players less often. That's banding by gear rather than equalising it.
- **Rating and tiers** (wiki · M): one account-wide ranking, earned only in the Chime. **Every account starts at 800**, and the lowest possible is **500**. **Rank titles** by rating band: Initiate 500–899, Novice 900–999, Apprentice 1000–1099, Journeyman 1100–1199, Pathfinder 1200–1299, Vowbearer 1300–1399, Oathkeeper 1400+. **Name accents** by leaderboard position: no accent by default, Bronze 1000th–251st, Silver 250th–51st, Grandmaster 50th–11th, Godseeker 10th–2nd, "Sovereign of Conflict" for 1st. The page is loose at the edges: its intro says the top 250 get a placement title (but Bronze starts at 1000th), and its trivia says you get a ranking once in the top 2500.
- **Patch history** (Version History mirror · M, via search excerpts): **2.12b** added a global ranking display for Arena 1v1, showed players whose rank is too low as "Unranked", added ranks (Godseeker, Grandmaster, Master) and a viewable **top-200 leaderboard**. **2.19b** fixed losing Elo when you disconnected or crashed during the **countdown**, and added a performance rating for Arena 1v1s. The tier names differ between the patch note and today's wiki (Master vs Bronze/Silver), so the ladder has changed since 2.12b.
- **Rewards** (wiki · M): EXP, chests (one for 1v1, three for 2v2/3v3) and bell progression (heavily boosted by your path; about 25 wins per stage). The wiki marks "better chests on a win streak or against a high-level player" as anecdotal and untested.
- **History** (wiki · M): the Chime once used daily skulls (three per day, lose one per loss, regain one per win; lose all three and you were sent to the Depths). It was removed after player and creator backlash.
- **Elo swing size**: one clip shows a 12-Elo loss (TikTok · L). That's consistent with a K around 20–30 at an even match, but it's one sample.
- **Design read:** rating-band titles give everyone a ladder, position-based accents keep the top scarce without inflation, and a floor at 500 (300 below the 800 start) stops "tanking" to farm easy opponents. The ~4 min death circle caps match length without a round timer. The weak spot is that power progression still leaks in (Power ±5, gear). For a duel-first game that's a fairness tax.

## Type Soul: Ranked

From the existing breakdown (wiki and update log · M) plus guides (L):
- **Queues**: 1v1, 2v2, 3v3. Gated at Elite Grade; one guide claims Special Grade 1 (conflict). Title screen → Matchmaking → Ranked.
- **May 2026 log** (M): queues pop in **0–1 s** whenever anyone is queued, a **stats tab** shows Elo history, and the Elo rules were changed in the players' favour (recorded in [[Type Soul Combat Breakdown]] as "wins never cost Elo"; the exact rule is unverified). Ranked waits for the server to **preload assets**, so the first use of a move doesn't hitch.
- **Rewards** (M/L): legendary rerolls, True Hogyoku, skill boxes, +5 SP elixirs, accessories. Higher Elo raises the odds of rarer rewards, and the first reward's rarity sets the rest (droidgamers, Sept 2025 · L). A guide says the Hell update made rewards "primarily down to chance". Ranked grips also give extra Bankai/Res progress.
- **"Gold Rank" at 50K Elo** (guide · L): if true, Type Soul's "Elo" is a **cumulative score**, not a zero-sum rating. That matches the generous May 2026 change and means its leaderboard rewards volume as much as skill.
- **Population** (vault): ~30 CCU on 2026-11-05, which explains the "pair anyone instantly" policy.
- **Design read:** ranked as a **power faucet** for the open world. It makes ranked feel rewarding, makes boosting worth paying for, and snowballs top players. The instant-pop queue suits a tiny population but gives up match quality.

## TSB: Ranked

Community wiki via search excerpts, plus games.gg (L unless marked):
- **Modes**: 1v1 and 2v2 with a special rank system. **3v3 Elo** with a **global matchmaking menu** arrived in the Cosmic Update (games.gg, 2026-05-21), which the guide calls the first ranked structure for team play.
- **Tiers**: named Elo thresholds from **WOLF (100 Elo)** to **COSMIC THREAT (2600 Elo)** (wiki excerpt). Intermediate tiers weren't readable this pass.
- **Points**: one guide lists **+5 / −5 for an "ultimate game"** and **+4 / −4 for a "game"**. That conflicts with an Elo scale running to 2600. It may describe a separate points layer or an older system. Unresolved.
- **Duo fix**: a July update (year not shown on the wiki) made duos with a large rank gap use the **higher rank instead of the average**, to stop high players carrying low partners. The same update added an opt-in **strict rank-based matchmaking** that waits for a similar-rank opponent instead of pairing with anyone after a minute.
- **Monetisation in ranked**: a new character (Undying Hero) was usable in **ranked 3v3 only through a 119 Robux early-access pass until the current season ends** (games.gg · L).
- **Design read:** equal stats make TSB's rating meaningful. The duo-max rule and the strict queue are exactly the right fixes. The paid early-access character in ranked is the wrong one.

## JJS

Ranked exists and drives character tier discussion (video titles, [[Jujutsu Shenanigans Combat Breakdown]] · L). No rules found this pass.

## Take / leave for our Deepwoken-style game

| Take | From | Our version |
|---|---|---|
| Progression gate before ranked | Deepwoken (Power 5), Type Soul (Elite Grade) | Level/hours gate plus account age ([[Ranked Integrity - Smurfs Leavers Boosting]]) |
| Position-based apex titles, a top-N board | Deepwoken | Master by points, top 50 / 10 / #1 by position ([[Seasons Tiers and Leaderboards]]) |
| Rating floor | Deepwoken (500) | Visible points floor at 0; no tanking below tier floors |
| Duo rated by the higher member | TSB | Party rating = max ([[Cross-Server Matchmaking on Roblox]]) |
| Opt-in strict queue vs fast queue | TSB | "Strict" (window grows slowly) vs default; both ranked |
| Separate queues per team size | All | One rating per queue ([[Rating Systems for PvP]]) |
| Preload before the fight starts | Type Soul | Match server waits for both clients to report "assets ready" or 10 s |
| Elo history tab | Type Soul | Visible points history per season, not hidden MMR |
| Countdown-phase disconnects decided explicitly | Deepwoken 2.19b | Disconnect before "Fight!" = void; after = loss |

| Leave | From | Why |
|---|---|---|
| Ranked rewards that add power | Type Soul | Snowballs, invites boosting ([[Type Soul Combat Breakdown]]) |
| Unequalised builds in ranked | Deepwoken (banded), Type Soul | Ranked should measure reads, not grind. Equalise stats or use fixed loadouts ([[Kit Structures in TSB JJS and Deepwoken]]) |
| Paid early access to a character in ranked | TSB | Pay-to-compete perception; ship new kits to unranked first |
| Cumulative "Elo" that only goes up | Type Soul (as reported) | Rewards volume, not skill; the board stops meaning anything |
| Instant pairing as the only policy | Type Soul | Fine at 30 CCU, bad at 3,000. Make the window a config value |

## Common mistakes when copying these systems

- Copying the **tier names and thresholds** without the rating maths behind them. Nobody publishes it; design your own ([[Rating Systems for PvP]]).
- Copying Type Soul's reward table into a duel game: ranked becomes a grind for power.
- Assuming "Elo" in a Roblox game means real Elo. Several are cumulative points.
- Leaving countdown and loading phases undefined. Deepwoken had to patch exactly that.
- Treating a gamepass character as harmless in ranked.

## Checklist

- [ ] Ranked uses equal stats or fixed loadouts.
- [ ] Gate, duo rule, strict-queue option and countdown rule decided.
- [ ] Rewards cosmetic; titles by position at the top.
- [ ] New kits go to unranked first, ranked next season.
- [ ] Re-verify each reference game's ranked rules in-game before quoting numbers.

## Gaps

- The Type Soul and TSB Fandom pages returned HTTP 402 to direct fetches on 2026-11-05, so those rows came through search excerpts and third-party guides. The Deepwoken Chime of Conflict page was read in full through the MediaWiki API (`api.php?action=parse&prop=wikitext`); next pass, try the same route for Type Soul Ranked and TSB Ranked.
- No game publishes its rating formula, K value, decay or season-reset rule.
- TSB's tier list between WOLF and COSMIC THREAT, and the "+5/+4" points claim, are unresolved.
- Leaver penalties in all three are undocumented.
- Deepwoken patch dates for 1.83a, 2.12b and 2.19b weren't visible in the excerpts.

## Related

[[Rating Systems for PvP]] · [[Cross-Server Matchmaking on Roblox]] · [[Ranked Integrity - Smurfs Leavers Boosting]] · [[Seasons Tiers and Leaderboards]] · [[Deepwoken Combat Breakdown]] · [[Type Soul Combat Breakdown]] · [[The Strongest Battlegrounds Combat Breakdown]] · [[Reference Game Comparison]] · [[Game Breakdowns MOC]]

## Sources

- Deepwoken wiki, Chime of Conflict (read in full via the wiki API on 2026-11-05): https://deepwoken.fandom.com/wiki/Chime_of_Conflict · API: https://deepwoken.fandom.com/api.php?action=parse&page=Chime_of_Conflict&prop=wikitext&format=json
- Deepwoken patch notes mirrored on the wiki (1.83a, 2.12b, 2.19b via search excerpts): https://deepwoken.fandom.com/wiki/Version_History/2022-2021 · https://deepwoken.fandom.com/wiki/Version_History/Uncollapsed
- Type Soul: existing vault breakdown (wiki Ranked page and update log, read in an earlier pass) · typesoul.pages.dev Ranked (updated 2026-04-13): https://typesoul.pages.dev/ranked · droidgamers ranked rewards (2025-09-10): https://www.droidgamers.com/guides/type-soul-ranked-rewards/ · Sportskeeda Type Soul ranked guide (search excerpt): https://www.sportskeeda.com/roblox-news/type-soul-ranked-guide
- TSB community wiki, Ranked and Updates (search excerpts): https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Ranked · https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Updates · games.gg Cosmic Update rundown (2026-05-21): https://games.gg/roblox/guides/the-strongest-battlegrounds-cosmic-update-rundown/
- TikTok clip of a 12-Elo loss (anecdote): https://www.tiktok.com/discover/chime-of-conflict
