---
tags: [breakdown, competitive, tournament, private-servers, custom-servers, patch-notes, ranked, deepwoken, chime-of-conflict, tsb, jjs, community]
source_confidence: medium (Deepwoken Chime of Conflict page and Version History 2023-2026, TSB Private Server+, Ranked and Updates pages, JJS Private Servers, Gamemodes and Update Log pages, all read from Fandom via api.php on 2026-11-05; wikis are community-edited and the TSB Updates page is flagged Outdated; dates are as the wiki gives them; the take/leave verdicts are ours)
updated: 2026-11-05
---
# Competitive Support in Roblox Combat Games

> [!tldr]
> - **Deepwoken** supports competition **inside the game's rules**. Chime of Conflict gives instanced 1v1, 2v2 and 3v3 plus a **Gladiator challenge** (choose 3–20 participants and name the opponent by user ID or username). Patches add **Chime-only conditions** (resonances off in 1v1, downgradeable weapons downgraded, a passive-regen cap, no assassinations), server anti-cheat enforces out-of-bounds, and a **public log of ranked Chime matches** is posted in its community server. Official tournaments stopped; the team now helps the community run events through its mods.
> - **TSB** supports competition **through the owner's panel**. Private Server+ (499 R$) has toggles, 0–10× multipliers, awakening controls, a shrinking **storm** with its own multipliers, lock, kick-on-death and server refresh. Ranked duels use 2 lives, a 10 s character pick plus a 3 s countdown, and Elo stealing (5 even, 1 or 10 when ranks differ).
> - **JJS** supports competition **through hosting**. Private servers are **free**, and **Custom Servers** list player-hosted servers by name and icon (used for builds and tournaments). The owner panel includes **"Roulette Changes" and "Creator Clash Changes"** balance presets, a **DPS cap**, voice-chat whitelist, votekick/voteban and per-player kit toggles. Ranked uses Elo from 0, no match at a gap of 50+, ±1–10 per game and a heavy loss for leaving.
> - **Patch-note maturity runs Deepwoken > JJS > early TSB.** Deepwoken labels every line with an icon, often gives numbers, marks "As polled" and "Experimental" changes, and keeps separate Hotfix sections and a Q&A corner. JJS groups its in-game notebook and Discord `#updates` log by Characters, Features and Bug Fixes, but sometimes writes "adjusted the damage of certain skills". Early TSB wrote "damage buffed a little".
> - **Take:** mode-specific balance conditions announced in patch notes, rule presets, a challenge mode, hosted custom servers, public match logs, polls for direction. **Leave:** unbounded multipliers, vague balance lines, losses that send you out of the arena (Deepwoken's removed skulls).

Confidence: **M** = wiki page or official notes mirrored on a wiki · **L** = single wiki line, anecdotal, or a page flagged outdated · **Gap** = not found.

## 1. Deepwoken: Chime of Conflict as the competitive layer

| Feature | Detail | Conf. |
|---|---|---|
| Access | Talent and item from Yamaketzal at Songseeker Temple, from **Power 5**; can't be used in the Depths | M |
| Modes | Solos (1v1, straight to queue), Duos (2v2, gather a partner in a small zone), Trios (3v3), **Challenge: Gladiator** (slider for 3–20 participants, then name the opponent by user ID or username) | M |
| Gladiator arena | Crucible of the Unbroken: teams on two sides, sent in duos, cycling players as others die | L (stub page) |
| Match rules | ±5 Power band; one round; elimination in team modes; **death circle** that shrinks and covers the whole arena after about 4 minutes; resonances off in 1v1 | M |
| Rating | Account-wide, starts at 800, minimum 500; titles by rating band; placement accents by leaderboard position (#1 Sovereign of Conflict, 2–10 Godseeker, 11–50 Grandmaster, 51–250 Silver, 251–1000 Bronze) ([[Ranked in Roblox Combat Games]]) | M |
| Cross-lobby matchmaking | "Chime lobbies can now matchmake between lobby servers" for faster, fairer queues in a region (Patch 2.71b, 2024) | M |
| Ally rules | Allies in Chime come from your **party only**, ignoring guild and vow (2023) | M |
| Chime-only balance | Illusory Realm much shorter in Chime but on a lower cooldown, ending early if it catches nobody (2024); no assassinations in Chime (2024); **"As polled"**, downgradeable weapons temporarily downgraded in Chime (Sep 2026); **"New Chime condition"**: passive regen capped at base resting regen (Sep 2026); circle damage reduced "to not hand free wins to cheese builds" | M |
| Enforcement | "Going out of bounds in chime is now fully prevented and enforced by the server anti-cheat" (Aug 2026); fixes for being jailed or exiled inside Chime | M |
| Visibility | Top 10 / 50 / 250 get coloured usernames in game (2023); **public log of Chime matches in the community server**, ranked players only (May 2025) | M |
| Removed rule | **Chime skulls** (3 a day; losing them all sent you to the Depths) removed "following popular demand" after outcry from players and YouTubers (2024) | M |
| Tournaments | In a community Q&A (2025), the team says it has been helping the community run its own events with the mod team, and would like another official tournament | M (one Q&A line) |

**Patch-note style [M]:** icon per line (💡 new, ⏫ buff, ⏬ nerf, ⚖️ adjust, 🔧 change, 🩹 fix, ⚙️ performance, 💣 removal or revert, 🔀 port, 📰 news), lettered patches (`Patch 3.2.20a; pv_SEP_10_03:44a`), "Hotfixes" or "Hotchanges" blocks, a "Community Questions Corner", and some numbers ("Duskguard Axe, 26 DMG -> 24", "Curved Blade of Winds length decreased from 8 to 7.5") next to vague ones ("Moderately lowered the damage of Ice Smash"). Experimental batches say they'll be watched, for example the 2024 ping-compensation batch: "attacks … can land up to 0.1s later if you have higher ping". ([[Writing Combat Patch Notes]], [[Ping and Parry Fairness]])

## 2. TSB: private servers as a sandbox

| Feature | Detail | Conf. |
|---|---|---|
| Private server price | 75 → 25 R$ (Feb 17, 2023), then made free ("getting rid of monthly payment") | L (Outdated page) |
| Private Server+ | 499 R$ (was 399 until May 2024). Commands only work in private servers. Includes the PS+-only character Sorcerer | M |
| General | God mode, respawn, bring, heal | M |
| Toggles | Teleport dash, no dash cooldown, no cooldown, no ragdoll, no jump fatigue, no attack, no block, **no stun** (the wiki warns it breaks the game), no respawn | M |
| Awakening | Infinite, instant, none, give, remove, force-activate | M |
| Multipliers | Attack speed, damage, health, regen, run speed, gravity: **0.0–10.0×**, ±0.5 per click | M |
| Movesets | Random moveset, dual moveset, finishers only | M |
| Arena | Build mode (blocks with deadly, moveset-modifier and gear-spawner properties; saved builds), skill builder, hide map, **storm** (shrinking damage zone with damage and speed multipliers) | M |
| Server | Lock server, **kick on death**, shutdown, refresh (new server and link) | M |
| Chat commands | `/ban /unban /kick /godmode /fly /size /announce /respawn /bring /goto /builder` | M |
| Ranked | 1v1, 2v2, 3v3; **2 lives**; character pick until 10 s after both load, then a 3 s countdown; Elo steal 5 at even ranks, 1 if the higher rank wins a big-gap match, 10 if the lower rank wins; duos rated by the higher rank when the gap is large; tiers WOLF 100 to GOD 3700 | M |
| Patch notes | Early notes (2023) are short bullets per character: "damage buffed a little", "nerfed hero hunter wall combos just a little more", few numbers or reasons | L (Outdated page) |

## 3. JJS: free private servers, custom servers and presets

| Feature | Detail | Conf. |
|---|---|---|
| Private servers | **Free**; owner gets a "+" panel | M |
| Server section | Destruction and destruction respawns, Overpowered characters, friendly fire, team icons, item delivery, gravity (196.2), debris size (2), knockback and damage multipliers (1), walk speed (16), jump power (40), **server name and icon** for the custom list, logic-block tick speed, dummy spawns (normal, attacking, low HP, immortal, bullet, blocking, counter, evasive) | M |
| Moderation section | Lock, **voice-chat whitelist**, **Roulette Changes** and **Creator Clash Changes** (apply those modes' balance measures, e.g. disabling specific abilities, overbearing visuals and one-shot hitboxes), **DPS cap**, votekick, voteban, kill feed | M |
| Players section | Per-player or "All Players" with **Apply To New Users**; grant PS+ menu; flight, free build, workshop access; kick, kill, heal, bring, go; no cooldowns, infinite awakening, no stun; respawns, kick on death; toggles for skills, melee, parkour, evasive and awakening | M |
| Custom Servers | Players host publicly listed servers with owner commands, used "to showcase builds, movesets, host tournaments, and more"; search by title, typing a region abbreviation filters by region | M |
| Duels | Casual (random **Binding Vows** buff/debuff picks, up to 2 rematch votes) vs Ranked (no vows, 5 s countdown); lives 3 in 1v1, 5 in 2v2 and up; on timeout, most lives wins; parties up to 4 | M |
| Ranked Elo | Starts at 0, can't go below 0; **no match when the gap is 50+**; ±1–10 per game by gap; leaving costs heavily; highest-Elo leaderboard in the Duels menu | M |
| Other modes | **Roulette** (voted minigames with randomised movesets and special rules), **Creator Clash** (fights with workshop-uploaded custom movesets; later updates limit others' VFX by range and add universal VFX limits) | M |
| Patch notes | Version numbers (V1.83.2); shown in game via a **notebook icon** and in the official Discord `#updates`; grouped into Additions, Changes and Bug Fixes since V1.27; now a table by Characters, Features, Bug Fixes; many specific lines, some vague ("Adjusted the damage of certain skills") | M |

## 4. Patterns across the three

| Pattern | Deepwoken | TSB | JJS | Our take |
|---|---|---|---|---|
| Competitive venue | Instanced arena + challenge | Ranked + private sandbox | Ranked + hosted custom servers | Ranked queue + tournament mode ([[Custom Servers and Tournament Mode]]) |
| Mode-specific balance | Yes, announced as "Chime conditions" | Ranked equal stats | Presets copied from event modes | Ranked conditions block in every patch note |
| Rule presets | Fixed by mode | None (raw toggles) | Roulette / Creator Clash presets | Practice / Casual / Tournament |
| Number caps | n/a | 0–10× | Multipliers + DPS cap | Bounded spec, 0.25–3× damage |
| Match transparency | Public ranked match log | — | Elo leaderboard | Results feed + replay codes |
| Community events | Mod-assisted community events | PS+ hosts | Custom server list | Tournament mode open to verified hosts |
| Patch notes | Icons, numbers, polls, experimental tags | Terse | Grouped, in-game notebook | Template in [[Writing Combat Patch Notes]] |

## 5. Take / leave

**Take**
- Announce mode-only conditions under their own heading ("Ranked conditions"), as Deepwoken does with Chime.
- A **challenge mode**: name an opponent, set team size, use the standard rules. It's the cheapest way to organise fights without a full tournament.
- **Presets drawn from real events** (JJS) instead of 30 raw toggles.
- **Hosted custom servers** with a filtered name and icon, listed in game; tournaments then happen on their own.
- **A public match log** for top-rated matches (Deepwoken) as a trust and content feed.
- **"As polled"** for direction choices; **"Experimental"** with a review date.

**Leave**
- 10× multipliers and "no stun" (TSB). Bound everything.
- Vague balance lines in any game.
- Consequences that throw players out of the competitive mode (Deepwoken's skulls, since removed).
- Paid admin passes that include a character. It's acceptable only if that character never touches ranked.

## Gaps
- No primary source for Deepwoken, TSB or JJS **tournament** tooling (brackets, spectator slots, pause). The wikis only mention hosting and community events.
- No first-party data on how JJS builds Custom Servers (assumed reserved servers made for a host).
- Deepwoken's Trello/roadmap and its Discord announcement format weren't read (no written source fetched).
- TSB's current patch-note style (2025–26) wasn't checked; its Updates page is flagged outdated.
- The Deepwoken Gladiator mode's participant-count wording on the wiki is ambiguous (slider of 3–20 "people to enter with").

## Sources
- Deepwoken Fandom: [Chime of Conflict](https://deepwoken.fandom.com/wiki/Chime_of_Conflict) · [Crucible of the Unbroken](https://deepwoken.fandom.com/wiki/Crucible_of_the_Unbroken) · [Version History 2026](https://deepwoken.fandom.com/wiki/Version_History/2026) · [2025](https://deepwoken.fandom.com/wiki/Version_History/2025) · [2024](https://deepwoken.fandom.com/wiki/Version_History/2024) · [2023](https://deepwoken.fandom.com/wiki/Version_History/2023)
- TSB Fandom: [Private Server+ Gamepass](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Private_Server%2B_Gamepass) · [Ranked](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Ranked) · [Updates](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Updates)
- JJS Fandom: [Private Servers](https://jujutsu-shenanigans.fandom.com/wiki/Private_Servers) · [Gamemodes](https://jujutsu-shenanigans.fandom.com/wiki/Gamemodes) · [Update Log](https://jujutsu-shenanigans.fandom.com/wiki/Update_Log)
- All read through `api.php?action=parse&prop=wikitext` on 2026-11-05.

Related: [[Ranked in Roblox Combat Games]] · [[Monetisation in Roblox Combat Games]] · [[Deepwoken Builds and Progression]] · [[Custom Servers and Tournament Mode]] · [[Writing Combat Patch Notes]] · [[Public Test Servers and Balance Rollouts]] · [[Game Breakdowns MOC]]
