---
tags: [combat, live-ops, balance, public-test, pts, release, rollout, configservice, experiments, datastore, places, universes, hotfix, seasons, luau]
source_confidence: medium (experience access options from the Roblox publishing page read 2026-11-05; server restart options, place join restrictions, ConfigService targeting and dev/live universe split from LihFolk V2 notes citing Roblox docs as of Oct 2026; Open Cloud restartServers listed on the Universes reference page, behaviour not described there; League PBE timing from secondary esports sources; Overwatch tournament testing from Blizzard's blog; the cadence, gates and EnvInfo sketch are ours, strict Luau, UNTESTED)
updated: 2026-11-05
---
# Public Test Servers and Balance Rollouts

> [!tldr]
> - Ship balance at **three speeds**: a **hotfix** (any day; bugs, exploits and emergency numbers through a config override), a **balance patch** (a fixed day every 2–4 weeks, after public testing) and a **season patch** (season start; big systems, reworks, resets). Freeze balance during tournaments and the last week of a season.
> - Roblox has **no built-in public test realm**. Build one of three: a **separate test experience** (isolated data, the safest; access by Playtest roles, up to 10 invited early testers, or public but excluded from recommendations); a **test place inside the live universe**, reached only by a lobby teleport with "Secure within universe only" (real profiles, but you must keep stores apart); or **per-player config targeting** on live servers (`GetConfigForPlayerAsync`) for small number tests.
> - Rules for a PTS: **nothing earned there is saved to live**, loadouts are unlocked so testers can try the changed kits, every telemetry event is tagged `env=pts` and the build version, and feedback goes into a structured in-game form, not a Discord thread.
> - Rollout: dev → PTS (3–7 days for a balance patch, a full week or more for a season) → publish with the new things **behind flags** → turn on → watch → fold or revert. **Restart only outdated servers**, with a bleed-off delay of 1–60 minutes, so players finish their fights.
> - Write the **abort criteria before the release** (crash rate, win-rate band, parry-whiff rate, report volume). A rollback is a config change or a republish of the previous place version followed by a restart.

Labels: **[Docs]** · **[LihFolk]** (citing docs as of Oct 2026) · **[Riot]** · **[Blizzard]** · **[Ours]** · **[Unverified]**.

## 1. Release types

| Type | Contents | Cadence | Testing | Notes style |
|---|---|---|---|---|
| **Hotfix** | Crashes, exploits, stuck states, one broken number | Any day | Repro + [[Automated Combat Tests]] smoke; numbers via override first | Short list ([[Writing Combat Patch Notes]]) |
| **Balance patch** | Number changes, small kit adjustments, ranked conditions | Fixed weekday, every 2–4 weeks | PTS 3–7 days + QA matrix change tier ([[Combat QA Test Matrix]]) | Full template |
| **Season patch** | New kits, reworks, system changes, rating soft reset | Every 8–12 weeks ([[Seasons Tiers and Leaderboards]]) | PTS 1–2 weeks, load test ([[Combat Load Testing Plan]]) | Full template + summary article |

References: League ships about every two weeks, with changes appearing on its public beta servers roughly one to two weeks earlier (secondary sources). Overwatch 2 puts its big balance at the start of 9-week seasons, adds mid-season patches when needed, and tested launch changes in a live pro tournament first **[Blizzard]**. Deepwoken's history mixes weekly content updates with lettered patches (`Patch 3.2.20a`) and "Hotfixes" or "Hotchanges" sections **[Wiki]** ([[Competitive Support in Roblox Combat Games]]).

**Freeze windows [Ours]:** no balance patch in the 7 days before a tournament or during it, and none in a season's last week. Ranked players accept big swings at a reset, not just before a final rank is locked ([[Seasons Tiers and Leaderboards]]).

## 2. Building a public test server on Roblox

| Option | How | Data | Who can join | Best for | Risks |
|---|---|---|---|---|---|
| **A. Separate test experience** ("Game [PTS]") | Same places published from the same Rojo commit to a second universe ([[Roblox Packages for Combat Content]]) | DataStores, configs and products are **isolated per universe** **[LihFolk]** | Unreleased: creator, Edit/Playtest access and group roles; up to **10 invited early testers** (similar age, preview watermark) **[Docs]**. Or public with **Exclude from recommendations** **[Docs]** | Season patches, risky systems, large tests | Different product and badge ids; players start from scratch unless you seed profiles |
| **B. Test place in the live universe** | Extra place, join restriction **Secure within universe only**, reached by a server teleport from the lobby **[LihFolk]** | Shares the universe's DataStores, so use **separate store names** for anything written | Anyone the lobby lets through (opt-in toggle, tester role) | Balance patches on real builds | Touching live profiles by mistake; a place left open to direct joins |
| **C. Config targeting on live** | `ConfigService:GetConfigForPlayerAsync(player)` returns values targeted at that player; experiments use the same system **[LihFolk]** | Live | Whoever is targeted | One number, many players, real matchmaking | Ranked fairness: never run a balance experiment in ranked |

**Our default [Ours]:** use B for balance patches (the playerbase can get to it, and real characters load read-only) and A for seasons and anything that writes new data shapes. Only use C in casual modes, for one number at a time.

### Option B details
- **Profiles read-only.** The PTS server reads the live profile once (builds, cosmetics, unlocks) and writes **only** to a `PTS_` store. Every save path checks the environment (section 4).
- **Unlock everything** for testing (all kits and weapons, fixed stats). Testers should play the changed kits, not their own builds. Use the `template` or `fixed` policy from [[Normalised PvP Modes]].
- **Nothing earned is saved to live.** No currency, no rating, no drops. A cosmetic "PTS tester" title granted on the **live** side through a flag (counted by feedback forms filed, not playtime) is enough reward.
- **The way in** is a lobby NPC or menu button that teleports the party to the PTS place. Gate it with a config flag (`pts_open`), a minimum account age or level, and a tester role if needed.
- **Watermark** the screen ("PTS v43-rc2: changes may not ship") so clips can't be passed off as live.

### Option A details
- Seed tester profiles through a server in the live universe that copies a sanitised snapshot into a MemoryStore or an external backend keyed by a one-time code, which the PTS reads. Or skip seeding and unlock everything (simpler; usually enough for combat). Open Cloud DataStore APIs can copy data between universes from an outside tool **[LihFolk]**.
- Products: don't sell anything in a test experience. Disable shops by environment.

## 3. The rollout pipeline

```
sheet edit -> exporter diff -> PR -> CI (validator, tests)            [Spreadsheet to Luau Move Data Pipeline]
   -> publish to PTS (same commit, all places)   -> PTS window 3-7 days
   -> triage feedback + PTS telemetry           -> adjust or cut
   -> publish live with new kits/systems behind release flags (default off)
   -> enable flag (or plain publish for number-only patches)
   -> restart outdated servers, delay 10-30 min                         [LihFolk: Server management]
   -> watch 24 h against abort criteria         -> hold / override / revert
   -> fold overrides into the sheet next patch                           [Live Tuning and Balance Configs]
```

Facts used above:
- **Server restarts:** Creator Dashboard server management can restart servers with **"Restart only servers with outdated versions"** and **"Delay server restart"** (1 to 60 minutes of bleed-off) **[LihFolk]**. Open Cloud lists `POST /cloud/v2/universes/{universe_id}:restartServers` as stable. The reference page doesn't say whether it restarts only outdated servers, so check before automating it **[Docs]**.
- **Restoring an old place version** in Creator Hub doesn't reach players until it is **published and servers are restarted** **[LihFolk]**.
- **Configs:** a published config value reaches servers in about 15 s–1 min. "Publish over 15 min" gives a gradual rollout. There is no built-in "5% of players" dial, so you build sticky percentage buckets yourself **[LihFolk]** ([[Live Tuning and Balance Configs]]).

### Abort criteria (write them before release) [Ours]

| Signal | Source | Abort or override if |
|---|---|---|
| Server error rate / crashes | Error reports, `LogService` counts | 2× the previous patch's baseline for 1 h |
| A kit's ranked win rate | [[Build Meta Management and Telemetry]] | The whole 95% interval outside 42–58% after the sample gate |
| Move usage share | Combat telemetry tagged with version | One move > 50% of openers in Silver+ |
| Parry-whiff or trade rate | Combat telemetry | Changed by > 30% with no intended cause |
| Stuck-state / desync reports | [[In-game Bug Reports with Combat Logs]] | Any reproducible stuck state in ranked |
| Player reports mentioning the change | Report tags | Clear spike; read them, don't just count |

The first response is a **live override** (numbers) or a **kill switch** (disable a move). A republish of the previous version comes after that. Every response gets a hotfix note.

## 4. Environment module (strict Luau, UNTESTED)

One module answers "where am I?" so saves, shops, telemetry and watermarks all agree. It hard-codes ids and never trusts the client.

```lua
--!strict
-- ReplicatedStorage/Shared/EnvInfo.luau  (UNTESTED sketch; ids are placeholders)
-- Server is authoritative; the client only reads the replicated attribute for UI.
local RunService = game:GetService("RunService")

export type Env = "Studio" | "Live" | "PTS" | "Dev"

local LIVE_UNIVERSE = 0     -- game.GameId of the live experience
local PTS_UNIVERSE = 0      -- option A: separate test experience
local PTS_PLACE = 0         -- option B: test place inside the live universe

local EnvInfo = {}

function EnvInfo.get(): Env
	if RunService:IsStudio() then
		return "Studio"
	end
	if game.GameId == PTS_UNIVERSE or game.PlaceId == PTS_PLACE then
		return "PTS"
	end
	if game.GameId == LIVE_UNIVERSE then
		return "Live"
	end
	return "Dev" -- unknown universe: treat as non-live, never write live stores
end

-- Store names: PTS and Dev never share a name with live, even in the same universe.
function EnvInfo.storeName(base: string): string
	local env = EnvInfo.get()
	if env == "Live" then
		return base
	end
	return `{env}_{base}`
end

-- May this server save progression, rating or currency to live stores?
function EnvInfo.writesLive(): boolean
	return EnvInfo.get() == "Live"
end

-- Tag for every analytics event, so PTS data never mixes with live balance data.
function EnvInfo.tag(): string
	return `{EnvInfo.get()}:{game.PlaceVersion}` -- PlaceVersion: read-only, server-side
end

if RunService:IsServer() then
	workspace:SetAttribute("Env", EnvInfo.get())
	workspace:SetAttribute("Build", game.PlaceVersion) -- for the watermark and bug reports
end

return EnvInfo
```

Usage rules:
- The profile service calls `EnvInfo.storeName("Profiles_v3")` **for writes**. In option B it may *read* `Profiles_v3` once, and only on the PTS place.
- Shops and receipt handlers refuse to run unless `writesLive()` is true ([[Purchases and Receipts for Combat Cosmetics]]).
- Telemetry includes `EnvInfo.tag()` in a custom field ([[Build Meta Management and Telemetry]] has 3 custom fields; spend one on version).
- The client reads `workspace:GetAttribute("Env")` to show the watermark. That's cosmetic only.

## 5. Collecting PTS feedback

- **In-game form, one per match:** kit played, a 1–5 "felt fair" rating, one optional free-text box (filter it with `TextService` before showing it to anyone else), and an automatic attachment of the last match's combat log ([[In-game Bug Reports with Combat Logs]]).
- **Targeted questions per patch:** "Did Gale Step feel punishable on block?" gets better answers than "thoughts?".
- **Recruit across skill bands.** PTS volunteers skew towards high-skill players. Weight the feedback, or invite by rating band ([[Rating Systems for PvP]]).
- **Close the loop:** the live patch note says what changed because of PTS ("Downburst radius 8.5 in PTS → 8 live: too easy to hit from mid range"). Testers who see their effect keep testing.
- Discord is fine for discussion. Since in-game Discord links aren't allowed, put the sign-up on the game and community pages ([[Writing Combat Patch Notes]]).

## Common mistakes
- A PTS place in the live universe that writes the real profile store.
- PTS telemetry mixed with live balance data (no env tag), so a 3-day PTS meta skews the numbers.
- Making testers grind to the changed kit instead of unlocking it.
- Running balance experiments in ranked.
- Publishing live without restarting outdated servers, so two versions fight in matchmaking for hours. Or restarting with no bleed-off and killing ranked matches mid-fight.
- No abort criteria, so the rollback decision becomes a mood.
- Patching balance the week of a tournament.
- Forgetting that restoring a version needs a publish and a restart.
- Test experience left public and in recommendations, which splits the playerbase.

## Checklist
- [ ] Release type chosen; freeze windows on the calendar.
- [ ] PTS option picked (A for seasons, B for balance patches); `EnvInfo` in every save, shop and telemetry path.
- [ ] PTS: all kits unlocked, nothing saved to live, watermark, `pts_open` flag.
- [ ] Feedback form with match log attached; questions written per patch.
- [ ] Release flags default off; abort criteria written; override and kill switch ready.
- [ ] Restart only outdated servers with a 10–30 min delay; hotfix note template ready.
- [ ] Overrides folded into the sheet next patch.

## Sources
- Roblox docs: [Publish games and places](https://create.roblox.com/docs/production/publishing/publish-games-and-places) (unreleased access, Playtest access, up to 10 early testers with watermark, Friends toggle, Exclude from recommendations) · [Open Cloud: Universes](https://create.roblox.com/docs/cloud/reference/features/universes) (`restartServers` listed, behaviour not described) · [DataModel](https://create.roblox.com/docs/reference/engine/classes/DataModel) (`PlaceVersion`, `PrivateServerId`)
- Blizzard: [Overwatch 2 Developer Blog: Tuning Hero Balance for Launch](https://overwatch.blizzard.com/en-us/news/23824005)
- League cadence and PBE timing: secondary esports schedule pages (e.g. [Dexerto 2024 patch schedule](https://www.dexerto.com/league-of-legends/league-of-legends-2024-patch-schedule-2456892)); Riot's own PBE FAQ URL now redirects, not re-read
- Deepwoken patch structure: [Version History 2026](https://deepwoken.fandom.com/wiki/Version_History/2026) via api.php, 2026-11-05
- LihFolk Vault V2: Places Universes and Experience Settings (environments, join restrictions, server management restarts); Feature Flags and Staged Rollouts; Global State and Live Config; Release Process and Rollbacks

Related: [[Writing Combat Patch Notes]] · [[Live Tuning and Balance Configs]] · [[Spreadsheet to Luau Move Data Pipeline]] · [[Roblox Packages for Combat Content]] · [[Custom Servers and Tournament Mode]] · [[Combat Systems MOC]]
