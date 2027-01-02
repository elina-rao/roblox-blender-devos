---
tags: [live-ops, patch-notes, balance, communication, community, discord, roadmap, update-announcements, experience-notifications, deepwoken, tsb, jjs, league, overwatch, template]
source_confidence: medium (update-announcement limits and the "be specific" guidance from the Roblox Experience events and updates page read 2026-11-05; experience notification rules and the 2026 in-game external-link ban from LihFolk V2 notes citing Roblox docs and announcements, not re-checked here; Overwatch cadence from Blizzard's Overwatch 2 launch-balance blog; Riot process from Riot staff posts relayed on devtrackers.gg and a 2013 Riot post relayed by a fan site; Deepwoken, TSB and JJS note styles from their Fandom wikis via api.php on 2026-11-05; the template and rules are ours)
updated: 2026-11-05
---
# Writing Combat Patch Notes

> [!tldr]
> - Players trust notes that are **specific, numbered and explained**. Every combat line gets a **label** (buff, nerf, adjust, new, fix, removal), the **old → new number** for anything a player can measure, and **one sentence of why**. Riot calls it "context" and has the person who made the change write it. Overwatch puts "Developer Comments" under each hero.
> - **Show** everything a player can measure (damage, cooldown, range, startup, frame advantage, timers, respec costs, paid-item odds). **Don't show** hidden rating maths, anti-cheat thresholds, detection methods or unreleased content. For exploits, say *what* was fixed, never *how* it worked. A silent nerf will be found and turned into a "SECRET NERF" video.
> - Three kinds of release, each labelled: a **hotfix** (bugs and emergency numbers, no new content, can be config-only), a **balance patch** (on a fixed day, every 2–4 weeks) and a **season patch** (big changes and resets) ([[Public Test Servers and Balance Rollouts]]).
> - On Roblox, the **in-game What's New panel is the full patch note**. Update announcements are **60 characters, at most one every 3 days**, and reach under-13 followers. Experience notifications are for **personal, actionable** messages only, never patch notes. Since 2026 you **can't link Discord from inside the game**, so Discord, Trello and the game page all copy the in-game note.
> - Deepwoken is the best Roblox model to copy: icon labels (⏫ buff, ⏬ nerf, ⚖️ adjust, 🩹 fix, 💣 removal or revert), "As polled" when the community voted, "Experimental" tags with a promise to watch the result, separate **Hotfixes** sections and a **Community Questions** corner. JJS groups its in-game log by Characters, Features and Bug Fixes. Early TSB notes ("damage buffed a little") are what to avoid.

Labels: **[Docs]** Roblox docs · **[LihFolk]** · **[Riot]** · **[Blizzard]** · **[Wiki]** Fandom, community-edited · **[Ours]**.

## 1. What a trustworthy note does

| Property | Why players care | How |
|---|---|---|
| Specific | "Bug fixes" tells nobody anything. Roblox's own update guidance uses it as the bad example **[Docs]** | Name the move, the number and the situation |
| Numbered | Numbers can be checked, and players check them anyway | `old → new` with units |
| Explained | "Contextualised change" matters most because a sudden nerf to someone's main is a shock (Riot, 2013) **[Riot]** | One-line *why*, written by whoever made the change |
| Labelled | People scan for their main and want to know straight away whether it got better or worse | Buff, nerf, adjust icons per line |
| Complete | One missing change found by a datamine damages every later note | Generate the numbers from the data diff ([[Spreadsheet to Luau Move Data Pipeline]]) |
| Followed up | Shows the change was a test, not a final verdict | "We'll watch X for a week" and a real follow-up |

How Riot does it **[Riot]**: the person who made each change writes its context first, often informally. Section owners then review their parts, and an editor checks grammar late in the week. Riot staff have blamed past errors on context that went stale when a change was edited after the write-up, and on skipped review steps. Lesson: write the *why* when you change the number, and recheck it against the final data before publishing.

How Blizzard does it **[Blizzard]**: Overwatch 2 runs 9-week seasons. The big balance changes come at season start, with mid-season patches "if the need arises". Decisions use beta and live win rates plus feedback from players and pros. Launch changes were tested in a live pro tournament first. Patch notes put a **Developer Comments** paragraph under each hero.

## 2. Labels

Use one label per line. Give a move with mixed changes a single overall verdict, and label each sub-line too ([[Spreadsheet to Luau Move Data Pipeline]] already prints a per-field `(buff)`/`(nerf)` direction).

| Label | Icon (Deepwoken's set **[Wiki]**) | Use for |
|---|---|---|
| New | 💡 | New moves, mechanics, modes, ranked conditions |
| Buff | ⏫ | Strictly better for the user |
| Nerf | ⏬ | Strictly worse for the user |
| Adjust | ⚖️ | A trade-off (faster but weaker), or a change that is better in some matchups and worse in others |
| Change | 🔧 | Feel, visuals, UI, QoL with no power change |
| Fix | 🩹 | Bugs. **Also label a fix that changes power** ("Fixed Gale Step hitting twice: this is a big nerf in practice") |
| Performance | ⚙️ | Optimisation |
| Removal / revert | 💣 | Removed or reverted things. Always say what replaces them |
| Rework / port | 🔀 | Systems merged or moved between modes |
| News | 📰 | Headline, event, season start |

Pair the icons with a word or a colour in the in-game panel, because icon-only labels fail colour-blind and screen-reader players ([[Colour-blind Safe Combat]]).

## 3. Numbers: shown vs hidden

| Show | Hide | Why hidden |
|---|---|---|
| Damage, posture damage, cooldown, startup, active time, recovery | Hidden MMR formula, matchmaking widening steps | Hiding them stops people gaming queues; publish what they mean in words ([[Rating Systems for PvP]]) |
| On-block and on-hit advantage (derived) | Anti-cheat thresholds, detection signals, honeypot remotes | Publishing them tells cheaters where the line is ([[Anti-Cheat Response Ladder and Ban API]]) |
| Hitbox size or range (studs), knockback distance | How an exploit worked | Say what was fixed: "Fixed a way to skip move cooldowns" |
| Ranked rules: bands, lives, round time, banned items | Unreleased kits and move ids | Leaks and scam bait |
| Respec costs, refunds, compensation | Telemetry-only numbers (win rates) unless you choose to share them | Optional. Sharing a top-5 pick share per season builds trust ([[Build Meta Management and Telemetry]]) |
| **Odds of paid random items** | (never hide) | A policy and compliance requirement, not a choice ([[Cosmetic Monetisation for Combat Games]]) |

Translate the number players actually feel. "−0.45 on block (was −0.35)" tells a player more than a raw recovery change ([[Combat Balancing Numbers]]). Deepwoken mixes the two ("Duskguard Axe, 26 DMG -> 24" next to "Moderately lowered the damage of Ice Smash") **[Wiki]**. The vague lines are the ones players then test and argue about.

## 4. Template

Copy this into the notes config ([[Live Tuning and Balance Configs]] stores notes as JSON next to the overrides).

```
v42 · Balance patch · 2026-11-19                     <- version and release type always on top
HEADLINE (<= 60 chars, reused as the update announcement)
"Gale Fist starters toned down, Downburst buffed"

📰 Summary (2-3 lines, plain words)
Starters from Gale Fist were too safe on block, so trading with them never paid.
We also opened up slower heavy users with a bigger Downburst.

⚔ Kits
⏬ Gale Step (Sable) – nerf
   Cooldown 11 s → 12 s · Damage 6 → 5.5 · On block −0.35 → −0.45
   Why: 71% of ranked duels opened with it; it was safe to throw out with no read.
⏫ Downburst (Sable) – buff
   Slam radius 7 → 8 studs
   Why: whiff rate was 64%, the highest of any ender.

🛡 Systems
⚖️ Parry whiff lockout 0.35 s → 0.40 s (experimental: we will review this in v43)

🏆 Ranked and Chime-style modes
💡 Ranked condition: passive regen capped at base resting regen.

🩹 Fixes
🩹 Fixed Cyclone hitting twice on wall splat (big nerf in practice; it was a bug).
🩹 Fixed spectators sometimes keeping the dead player's camera.

🧾 Compensation
Free respec for Gale Fist users until 2026-11-26.

⚠ Known issues
Rarely, the awakening bar shows full after death. Workaround: respawn.

👀 Watching next
Starter usage and Sable win rate in Silver+ over the next week.
```

Rules for the template **[Ours]**:
- **Version and release type** go on the first line. Players and bug reports then share a version ([[In-game Bug Reports with Combat Logs]]). Show `game.PlaceVersion` in settings next to it: it's a read-only server property, not replicated, so the server sends it to the UI **[Docs]**.
- **"Why" uses evidence, never insults.** "It was safe with no read" is fine. "People who main it are bad" is not.
- **Experimental lines get a review date.** Deepwoken marks experimental changes and says it will watch them, for example the water-fight change "based on the polls" and its 2024 ping-compensation batch **[Wiki]**.
- **"As polled"** is worth writing when it's true. Deepwoken uses it for Chime weapon downgrades and animation reworks **[Wiki]**. It shares ownership of the change with players. Don't poll balance numbers, only direction or priority.
- **Compensation scales with investment.** Earned power gets a respec or refund. Bought power gets compensation as near-mandatory ([[Build Meta Management and Telemetry]] covers respec). **[LihFolk]**
- **Fixes that change power get a power label too.** A fixed double-hit is a nerf for everyone who relied on it.

## 5. Channels on Roblox

| Channel | Limits | Use | Source |
|---|---|---|---|
| In-game What's New panel | Yours | **The full notes.** Show once per version, skip brand-new players, never block play, keep the last few versions behind a news button | **[LihFolk]** (panel code in LihFolk "Patch Notes and Player Communication") |
| Update announcement (Creator Dashboard, Engagement > Events & Updates) | **60 characters**, at most **once every three days**, goes to players who opted in to notifications. History shows views, visit rate and unfollow rate | The headline only | **[Docs]** |
| Experience notifications | Opted-in users **13+**, **1 per user per day**, 99-character strings, must be personal and actionable; generic "new update" messages are discouraged | "Your bracket match starts in 10 minutes", never patch notes | **[LihFolk]** citing docs |
| Experience Events | Up to **10** ongoing or upcoming at once | Season starts, tournament days | **[Docs]** |
| Game description | Plain text | One "Latest: v42 …" line | **[LihFolk]** |
| In-game banner (config string) | Yours. A config change reaches servers in about 15 s–1 min | Incidents, hotfix in progress, rollback notices | **[Docs]** via [[Live Tuning and Balance Configs]] |
| Discord / X / Trello | Off-platform. **No links or handles allowed in game text** since January 2026. Social links on game and community pages show only to age-checked 16+ viewers | Long-form notes, roadmaps, discussion, public test sign-ups | **[LihFolk]** citing Roblox announcements (re-check the current policy) |
| Roblox Community (group) page | On-platform | Mirror of the news, roles for testers | **[LihFolk]** |

Consequences:
- **Write once, in game, then derive the rest:** headline → announcement, full notes → Discord post, roadmap items → Trello card. A code or a notice that exists only on Discord shuts out every player who can't or shouldn't join it. **[LihFolk]**
- **Roadmaps promise content, not dates.** A roadmap card says "Next: spear kit (in testing)", not "Dec 1". A slipped date costs more trust than vague timing. **[LihFolk]**
- **Developer Q&A** in the notes works: Deepwoken added a "Community Questions Corner" to its notes and said it would try to make the Q&As regular **[Wiki]**.

## 6. Handling backlash

1. **Read the first day before replying.** Separate *the change is wrong* (data can settle it) from *the change was surprising* (a communication failure) from *the change cost me something* (compensation).
2. **One reply, pinned**, in game (banner or news entry) and on Discord: what you heard, what data you will look at, and when you'll decide. Keep that date.
3. **Revert in the open.** A 💣 revert line with a reason ("the nerf removed the move's only role") builds more trust than a silent rollback. Deepwoken writes reverts openly, for example "Reverted the change to human mobs that made them parry…" **[Wiki]**.
4. **Change systems when the outcry is about a system.** Deepwoken removed the Chime skull system (losing all 3 daily skulls sent you to the Depths) "following popular demand" after players and well-known YouTubers objected **[Wiki]**. Losing a rule players hate is cheaper than defending it.
5. **Never argue numbers with individual players in public.** Post the evidence once ([[Build Meta Management and Telemetry]] sample-size rules) and move on.
6. **No promises like "this will never happen again".** Say what changed in your process instead. **[LihFolk]**

## 7. Hotfix and incident notes

- A hotfix note fits on a phone screen: version, the 1–5 fixes, and any number changed through a live override ([[Live Tuning and Balance Configs]]) with its old → new value. Overrides folded into the sheet next patch are listed again in the full notes.
- Incident banner pattern: what's affected, what's safe, what to do, when you'll update. "Ranked is paused while we fix a rating bug. No rating is lost. Casual is open." Keep it under about 120 characters. **[LihFolk]**
- A disabled move (kill switch) shows a reason in the kit UI rather than a silently greyed-out slot.

## Common mistakes
- "Bug fixes and balance changes" as the whole note.
- Numbers typed from memory instead of taken from the data diff, so the note disagrees with the game.
- Fixes that change power hidden in the fix list without a power label.
- Context written before the final numbers and never updated (Riot's own failure mode).
- Patch notes only on Discord, which you can't link from the game anyway.
- Using experience notifications for "new update!". Low click-through shrinks your future reach.
- Explaining how an exploit worked in the fix line.
- Hiding paid-random-item odds changes.
- Dates on a roadmap that then slip.
- Defending a hated system for weeks instead of changing it.

## Checklist
- [ ] Version and release type on top; `PlaceVersion`/build shown in settings.
- [ ] Every combat line has a label, old → new numbers and a why.
- [ ] Numbers generated from the snapshot diff; live overrides included.
- [ ] Hidden list respected (MMR maths, anti-cheat, exploit details, leaks).
- [ ] Headline ≤ 60 characters for the update announcement.
- [ ] Compensation stated for nerfs to invested or bought power.
- [ ] Known issues and "watching next" sections filled.
- [ ] In-game panel first; Discord, Trello and game page copied from it, no in-game links.
- [ ] Experimental lines have a review version.

## Sources
- Roblox docs: [Experience events and updates](https://create.roblox.com/docs/production/promotion/experience-events) (60-character updates, once every three days, "bug fixes" as the vague example, history stats, 10 events) · [DataModel](https://create.roblox.com/docs/reference/engine/classes/DataModel) (`PlaceVersion` read-only, not replicated)
- Blizzard: [Overwatch 2 Developer Blog: Tuning Hero Balance for Launch](https://overwatch.blizzard.com/en-us/news/23824005) (9-week seasons, mid-season patches, data plus feedback, tournament testing)
- Riot: staff posts relayed on [devtrackers.gg](https://devtrackers.gg/leagueoflegends/p/8b773b19-has-the-quality-of-riot-patch-notes-been-decreasing) (how context is written and reviewed) · [2013 Riot post relayed by Surrender@20](https://www.surrenderat20.net/2013/07/red-post-collection-explaining-pbe.html) (why contextualised change matters; second-hand)
- Fandom wikis via `api.php?action=parse` on 2026-11-05: [Deepwoken Version History 2026](https://deepwoken.fandom.com/wiki/Version_History/2026), [2025](https://deepwoken.fandom.com/wiki/Version_History/2025), [2024](https://deepwoken.fandom.com/wiki/Version_History/2024) · [JJS Update Log](https://jujutsu-shenanigans.fandom.com/wiki/Update_Log) · [TSB Updates](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Updates) (page flagged Outdated)
- LihFolk Vault V2: Patch Notes and Player Communication; Experience Notifications and Return Prompts; Discord Servers for Roblox Games; Live Ops Events and Updates; Update Cadence and Hype Cycles

Related: [[Public Test Servers and Balance Rollouts]] · [[Spreadsheet to Luau Move Data Pipeline]] · [[Live Tuning and Balance Configs]] · [[Build Meta Management and Telemetry]] · [[Competitive Support in Roblox Combat Games]] · [[Game Feel MOC]]
