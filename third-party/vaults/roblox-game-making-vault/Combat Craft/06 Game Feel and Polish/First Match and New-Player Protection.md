---
tags: [game-feel, onboarding, matchmaking, new-player, spawn-protection, retention, analytics, fairness, roblox, pvp]
source_confidence: medium-low (matchmaking and analytics APIs from the Roblox docs; protection patterns from the LihFolk battlegrounds playbook and reference-game observation; numbers are rule of thumb; nothing tested)
updated: 2026-11-05
---
# First Match and New-Player Protection

> [!tldr]
> - **The newcomer problem:** in an open PvP server, a player with 10 minutes meets one with 300 hours. Battlegrounds games lose new players to being comboed by veterans. The LihFolk TSB case study links TSB's lower vote ratio (about 84%) to this frustration.
> - **Protect with *who* and *where*, not with hidden damage changes.** Use matchmaking signals, rookie servers or zones, spawn shields, bounties on dominant players and a guaranteed combo escape. Hidden damage reduction for low-skill victims makes good players feel cheated (LihFolk playbook).
> - **Roblox matchmaking can be customised:** weight the built-in signals and add **at most 2 custom signals** per experience, backed by custom attributes from your data stores **[Docs]**. A "hours played" or "rookie" numeric signal can bias joins toward similar players. Too strong a bias empties servers.
> - **The first real match must end with an explanation:** a death recap with one cause and one tip ("Parried 3× → try a feint"). Readable deaths keep players in hard games (LihFolk Deepwoken teardown).
> - **Measure it:** server-side onboarding funnel, `FirstMatchStarted/Finished`, deaths in the first 10 minutes, quits within 60 s of a death. Discovery counts sessions under about 60 s and between 1 and 3 minutes against you **[Docs via LihFolk]**.

Labels: **[Docs]** · **[LihFolk]** · **[Observed]** · **[Rule of thumb]** · **[Unverified]**.

## 1. The first ten minutes after the tutorial

| Minute | What should happen | Mechanism |
|---|---|---|
| 0–1 | Leaves the tutorial into a *real* server, in a rookie zone or a rookie server | Matchmaking signal, or a server-side rookie flag on the spawn |
| 1–3 | First fight against someone of similar skill, or a clearly labelled bot | Rookie zone pairing; labelled "Training Bot" if no human is available |
| 3–5 | First kill *or* a death with a recap | Death recap UI |
| 5–10 | First goal: a kit unlock, mastery level 1, a daily challenge | Next-goal chain ([[Combat Onboarding and Tutorials]], section 6) |
| 10+ | Leaves the rookie flag automatically | Hours played / wins threshold |

## 2. Protection toolbox

| Tool | How | Cost / risk | Label |
|---|---|---|---|
| **Custom matchmaking signal** | Custom attribute `HoursPlayed` (or a rating) → custom numeric signal, weighted against latency and friends | Only 2 custom signals; a strong weight splits a small population | **[Docs]** |
| **Rookie servers** | Players under N hours prefer servers flagged rookie | Needs CCU. With low CCU, fall back to a rookie zone | **[Rule of thumb]** |
| **Rookie zone** | A spawn area where players over N hours deal no damage to rookies, or can't enter | Easy to exploit as a safe zone: the rookie flag must expire | **[Rule of thumb]** |
| **Spawn shield** | 2 s invulnerability after respawn, ended early by attacking. Multiple spawn points; never spawn next to the last killer | Too long a shield is abused for free first hits | **[LihFolk]** playbook: 2–5 s respawn, 2 s shield |
| **Combo escape** | An evasive/burst on a long cooldown that works in hitstun ([[Combo Scaling Resets and Air Combos]], [[Dodge Dash and I-frames]]) | Must have counterplay (a fail state, like Deepwoken's Vent) | **[LihFolk]**: TSB has an evasive while ragdolled |
| **Combo limit / scaling** | Hard juggle cap and damage proration | None. Needed for everyone | [[Combo Scaling Resets and Air Combos]] |
| **Bounty on dominant players** | A high kill streak marks the player and pays extra to whoever ends it | Pulls veterans toward each other, away from rookies | **[LihFolk]** |
| **Anti-teaming / anti-camping** | Respawn away from recent killers; a kill-credit split when many attack one target | Tuning effort | **[LihFolk]** |
| **Training queue while waiting** | Rookie queue → training room with dummies until a match is found | None | [[Training Dummies for Combat Testing]] |
| **Hidden damage reduction for rookies** | **Avoid** | Veterans feel cheated; teaches wrong values | **[LihFolk]** playbook |

**If we use rounds or ranked duels** (not only open servers): place new players with 3 to 5 placement duels before showing a rank. Keep a hidden rating for unranked queues too. The full design is the open queue item "Ranked PvP and matchmaking".

## 3. Bots in the first match

- If a rookie would otherwise wait, fill the gap with a **bot that is labelled as a bot** (name tag "Training Bot"). Presenting bots as real players is deceptive. Players notice, and it erodes trust **[Rule of thumb]**.
- The bot uses the real pipeline at real speed ([[One Combat Path for Players and NPCs]]) with lower aggression (0.5–0.7), a few deliberate mistakes (blocks late 30% of the time) and no feints for the first fight.
- Never let bot kills feed leaderboards or progression beyond a small first-win reward.

## 4. The death recap (the most important screen)

| Field | Example | Source of truth |
|---|---|---|
| Killer and kit | "Ryo (Gale Fist)" | Server combat log |
| Main cause, one line | "Your attacks were parried 3 times" | Most frequent negative event in the last 10 s |
| One tip, linked to a drill | "Feints beat parries → Drill: Feint" | Map from cause to tip |
| Damage taken by move (top 3) | "Gale Rush 34 · M1 22 · Slam 18" | Server hit log |
| Respawn timer | 3 s, with "Spectate killer" | – |

Rules: one cause, one tip, never a wall. Compute it on the server from the same per-hit rows the dummy readout uses ([[Training Dummies for Combat Testing]]). Show the full recap during the first 2 hours of play, then shrink it to one line (a setting can keep it on).

Cause → tip map (starter): parried → feint; guard broken → "stop blocking forever, dodge or parry"; comboed long → "use your evasive"; hit by unblockables → "dash through red attacks"; ran out of stamina → stamina explanation.

## 5. Deepwoken-style stakes and new players

If the game adds loss on death (gear drops, lives, a wipe):
- **The first N deaths are free** (no loss) and labelled as such ("Rookie lives: 3 left").
- **Combat tag** so leaving mid-fight is not an escape. This is mandatory before any loss on death (LihFolk Deepwoken teardown).
- Every death that costs something must be readable: a recap with the cause.
- Permadeath-level stakes stay out of the first session entirely **[Rule of thumb]**.

## 6. Measuring

| Event | Call (server, published game) | Use |
|---|---|---|
| Tutorial steps | `AnalyticsService:LogOnboardingFunnelStepEvent(player, step, stepId)` | Drop-off for each tutorial step **[Docs via LihFolk]** |
| Tutorial skipped | `LogCustomEvent(player, "TutorialSkipped", 1, fields)` with the open step id | Steps people want out of |
| First match | Continue the funnel: `FirstMatchStarted`, `FirstKillOrDeath`, `FirstMatchFinished` | Where the first match loses players |
| Early deaths | Custom event `EarlyDeath` with the cause category | Which cause drives quits |
| Quit after death | Leave within 60 s of a death, as a custom event at `PlayerRemoving` | The real cost of a bad death |

Read these by platform (phone players drop at different steps) and by new vs returning. Compare D1 by join-date cohort after one change at a time. Benchmarks for context: GameAnalytics reports a median Roblox D1 of about 10% and about 22% for the top 1%. Roblox's analytics pages show similar-experience benchmarks (50th to 90th percentile). Use your own cohort deltas, not absolute targets.

## Common mistakes
- Dropping tutorial graduates straight into a full veteran server with no rookie preference.
- Protecting rookies with hidden damage multipliers.
- A rookie safe zone that never expires and becomes an exploit.
- Bots disguised as players.
- Spawn shields that last long enough to win the first exchange.
- No death recap, or a recap with five stats and no tip.
- Loss on death before combat tags exist.
- Matchmaking weight so strong that small populations split into empty servers.

## Checklist
- [ ] Rookie flag on the server (hours or wins threshold) that expires automatically.
- [ ] Custom matchmaking attribute and signal (at most 2 custom signals) tested in the preview tool.
- [ ] Spawn shield about 2 s, broken by attacking; spawns away from recent killers.
- [ ] Combo cap, scaling and an escape with a fail state.
- [ ] Bounties on dominant players.
- [ ] Death recap: one cause, one tip, linked drill.
- [ ] Labelled bots only, in the real pipeline, lower aggression.
- [ ] Funnel and first-match events logged on the server; read by platform and cohort.

## Sources
- Roblox docs: [Customize your matchmaking configuration](https://create.roblox.com/docs/matchmaking/customize-matchmaking) (weighted signals, custom signals need custom attributes, 2 custom signals per experience, preview tool) · [Onboarding](https://create.roblox.com/docs/production/game-design/onboarding) · [Analytics](https://create.roblox.com/docs/production/analytics)
- [DevForum: similar-experience benchmarks](https://devforum.roblox.com/t/analytics-similar-experience-benchmarks-broader-access/2210285)
- GameAnalytics, [2025 Roblox report](https://www.gameanalytics.com/cn/reports/2025-roblox-report) (D1/D7/D30 medians and top-percentile values)
- LihFolk Vault V2: Genre Playbook - Battlegrounds and Arena Fighters (newcomer problem, spawn protection, bounties, matchmaking signals); Case Study - The Strongest Battlegrounds (vote ratio, evasive while ragdolled); Teardown - Deepwoken (readable deaths, combat tag); Measuring Onboarding - Funnels, Drop-off and A-B Tests

Related: [[Combat Onboarding and Tutorials]] · [[Combat Controls Accessibility and Device Fairness]] · [[Combat HUD Design]] · [[Game Feel MOC]]
