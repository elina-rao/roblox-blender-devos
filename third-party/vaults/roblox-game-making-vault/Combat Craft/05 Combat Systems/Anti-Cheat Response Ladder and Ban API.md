---
tags: [combat, anti-exploit, enforcement, ban-api, banasync, device-trust, integrityservice, moderation, appeals, ranked, luau]
source_confidence: medium-high for API facts (Roblox Players and Device trust docs fetched 5 Nov 2026; LihFolk reference Oct 2026); medium for the ladder and thresholds (Roblox guidance plus rules of thumb); code untested
updated: 2026-11-05
---
# Anti-Cheat Response Ladder and Ban API

> [!tldr]
> - **The ladder:** log → quiet mitigation → soft flag / review → restrict (ranked, leaderboards, trusted servers) → kick → temporary ban → permanent ban. This follows the Roblox docs' consequence ladder (silent logging, quiet mitigation, temporary restrictions, visible enforcement). Move up only on **multiple, varied** signals, unless a **certain** signal fired (honeypot, wrong-direction remote).
> - **Classify signals by confidence before wiring actions.** *Certain:* honeypot or wrong-direction remote, which the docs say to log and kick. *Strong:* repeated rewound reach or teleport at stable ping. *Statistical:* parry timing, cadence, aim. **Statistical signals never cause a visible consequence alone.**
> - **Delay visible consequences** (minutes, randomised) so cheaters can't tell which action tripped which check. Show a **neutral message with a case id**, never "speed detected".
> - **Ban API facts [Docs]:** `Players:BanAsync({UserIds ≤ 50, Duration (s, -1 = permanent), DisplayReason ≤ 400, PrivateReason ≤ 1000, ApplyToUniverse = true, ExcludeAltAccounts = false, ApplyDeviceBlock = false})`. **Alt propagation is on by default.** `ApplyDeviceBlock` blocks the device for 24 h and only `UnbanAsync` lifts it. `Players.BanningEnabled` is set in Studio. Studio validates input but applies no ban. Escalate durations from `GetBanHistoryAsync`.
> - **Device Trust [Docs]:** `Player.DeviceTrustLevel` (`Pending`, `Unknown`, `None`, `Standard`, `Full`) plus the `IntegrityService.EvaluatePlayerDeviceTrust` callback. The docs suggest **separate servers for `Unknown`/`None` in battlegrounds and fighting games**. But **Windows reports `Unknown` until supported**, so for now it's mainly an Android, Chromebook and Quest filter. Use it to **route** (ranked), not to reject.
> - In a permadeath, paid-progress game a false ban is catastrophic: a human reviews every permanent ban, with an appeal path and per-rule appeal-grant tracking.

Labels: **[Docs]** Roblox creator docs (fetched 5 Nov 2026) · **[LihFolk]** · **[Patch]** Deepwoken patch notes via the wiki · **[Rule of thumb]** · **[Inference]**.

## 1. Signal confidence classes

| Class | Examples | Precision | Max action alone |
|---|---|---|---|
| **Certain** | Honeypot remote fired; server→client remote fired from the client; impossible enum or schema from a remote no UI can produce | Near 100% (unless your own code misfires; test it) | Log + kick now, ban after a delay and a quick review [Docs: honeypot → log and kick] |
| **Strong** | Repeated rewound-reach rejections at stable ping; teleport through geometry; hits without a swing record; actions during server stun or after death | High after shadow tuning | Restrict + review; ban only with a second category |
| **Statistical** | Parry reaction stats ([[Auto-Parry Detection and Cue Design]]), action cadence, aim, win rate | Low to medium; base rates make most flags innocent [LihFolk] | Review queue only |
| **Context** | New account, `DeviceTrustLevel = None`, unstable ping | Not evidence | Routing and weighting only |

Base-rate reminder [LihFolk]: with 1% cheaters, 95% detection and a 2% false-positive rate, only about **32%** of flagged players are cheaters. Two **independent** categories fix that. Two checks of the same lag spike don't.

## 2. The ladder

| Rung | What happens | Visible to the player? | Reversible? | Trigger (starting point) |
|---|---|---|---|---|
| 0. Log | Case record with signal, rule version, ping, device, place version | No | n/a | Every rejection and every flag, any mode |
| 1. Quiet mitigation | Drop the request, rubber-band, refuse the hit, correct the position | Barely | Yes | Every failed validation, immediately |
| 2. Soft flag / review | Player enters the review queue; logging detail raised | No | Yes | Score ≥ review threshold (any categories) |
| 3. Restrict | Removed from ranked queue and leaderboards; routed to separate servers; shadow-drop hits on others | Partly | Yes | Score ≥ restrict threshold with ≥ 2 categories, or one certain signal |
| 4. Kick | `Player:Kick(neutralMessage)` | Yes | Yes | Certain signal, or active griefing now |
| 5. Temporary ban | `BanAsync` with duration from history (1 d → 7 d → 30 d) | Yes | Yes (`UnbanAsync`) | Score ≥ ban threshold with ≥ 2 categories, reviewed if possible |
| 6. Permanent ban | `BanAsync` with `Duration = -1`, alts included | Yes | Yes, but damage done | Repeat offence after a temporary ban, or certain plus strong evidence, **human-reviewed** |

Roblox guidance on this ladder [Docs: Server-side detection and consequencing]: prevent harm first, be proportional and reversible ("assume false positives can happen"), delay visible consequences, match severity to the exploit, version your detection rules, and track consequence rates.

**Ranked tie-in:** rung 3 is where ranked integrity lives. Remove the board entry, freeze or roll back season rating, and void matches against flagged players without banning ([[Ranked Integrity - Smurfs Leavers Boosting]]).

**Shadow-drop hits** (the flagged player's hits stop landing on others while their screen looks normal) works well against kill aura and reach. Use it only at rung 3 and above, because an honest player would experience it as broken combat. [Inference, from [[Anti-Exploit for Combat]]]

## 3. Ban API reference [Docs]

| Item | Fact |
|---|---|
| Enable | `Players.BanningEnabled`, set in Studio (Players properties); can't be set from Luau |
| `BanAsync(config)` | Server-only, yields. `UserIds` (required, ≤ 50), `Duration` (required, seconds; `-1` permanent; `0` and other negatives invalid), `DisplayReason` (required, ≤ 400 chars, text-filtered, shown on join attempts), `PrivateReason` (required, ≤ 1000, unfiltered, never sent to clients, returned in history), `ApplyToUniverse` (default `true`), `ExcludeAltAccounts` (default `false`), `ApplyDeviceBlock` (default `false`; blocks the device from rejoining for 24 h; only `UnbanAsync` lifts it) |
| `UnbanAsync(config)` | `UserIds`, `ApplyToUniverse`. An unban only lifts a ban of the **same scope** [LihFolk] |
| `GetBanHistoryAsync(userId)` | `BanHistoryPages` with `Ban`, `DisplayReason`, `PrivateReason`, `StartTime`, `Duration`, `PlaceId`. Production servers only. The docs' sample suggests choosing durations from it |
| Studio | Validates input; bans are not applied in Studio, Team Create or Team Test |
| Errors | Each id is a separate backend call; failures are combined into one error. `pcall` and retry per id [LihFolk] |
| Out of game | Open Cloud User Restrictions API and the Creator Hub dashboard; rate limits include about 2 updates per minute for the same user; the logs endpoint is the audit trail [LihFolk, Oct 2026] |

**Alt accounts.** Propagation is on unless `ExcludeAltAccounts = true`, and you can't see which accounts were linked. LihFolk's default is to **exclude alts for temporary and statistical cases** and include them only for permanent, high-confidence bans. DevForum replies to Roblox's Sept 2025 security-docs post say alt detection feels weak and banned users return quickly. Design (progression that takes time to rebuild, ranked gates) does more than alt bans.

## 4. Device Trust in a combat game [Docs]

| Level | Meaning | Our policy (proposal) |
|---|---|---|
| `Pending` | Still checking; may stay Pending all session; always Pending in Studio | Casual play yes; ranked queue waits up to ~10 s, then treat as `Unknown` |
| `Unknown` | Unsupported platform (Windows, macOS, iOS, Xbox, PlayStation as of Nov 2026) or a Roblox-side error | Casual and ranked (otherwise we'd lock out all PC players) |
| `None` | Failed, or a platform that can't be verified (web browser) | Casual only, separate servers; no ranked |
| `Standard` / `Full` | Passed some / all checks | Everything |

- The docs' starting policy for **battlegrounds or fighting**: `Unknown` and `None` go to **separate servers**, `Standard` and `Full` to **trusted servers**. Until Windows is supported, following that literally would put every PC player in the "untrusted" pool. Revisit when platform coverage changes. [Docs + Inference]
- Read the level **on the server** when a decision is needed (joining ranked, trading). Other clients see `Pending`, and exploiters control what their own client does with it.
- Rejecting players: return `Enum.PlayerDeviceTrustDecision.Reject` from the callback, and do it only as a last resort. Routing and feature gates are the docs' preferred responses.
- The **Anti-cheat** page under Safety on Creator Hub estimates DAU, playtime and revenue by trust level. Check it before choosing a policy.
- Device Trust describes the device, not the player. It is context, never evidence of cheating.

## 5. Strict Luau sketch: consequence dispatcher (UNTESTED)

Connects suspicion levels (from the scorer in [[Anti-Exploit for Combat]] or LihFolk's `Suspicion2`) to rungs. Evidence is recorded first, visible actions are delayed, and ban durations escalate from history.

```lua
--!strict
-- ServerScriptService/Moderation/Consequences.luau  (UNTESTED sketch, not run in Studio)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")

export type Level = "none" | "review" | "restrict" | "ban"
export type Case = {
	caseId: string, userId: number, level: Level,
	categories: { [string]: number }, certain: boolean,
	summary: string, at: number,
}

local LADDER = { 24 * 3600, 7 * 24 * 3600, 30 * 24 * 3600 } -- temp bans; permanent is human-only
local NEUTRAL = "Removed for unfair play. Case %s."

local Consequences = {}

-- Injected by the game: persistent case log, ranked/leaderboard restriction, review queue.
Consequences.saveCase = function(_case: Case) end
Consequences.restrict = function(_player: Player, _on: boolean) end
Consequences.enqueueReview = function(_case: Case) end

local function newCaseId(): string
	return (HttpService:GenerateGUID(false):gsub("-", "")):sub(1, 8):upper()
end

local function priorBans(userId: number): number
	if RunService:IsStudio() then return 0 end -- history is production-only
	local ok, pages = pcall(function() return Players:GetBanHistoryAsync(userId) end)
	if not ok or not pages then return 0 end
	local count = 0
	while true do
		for _, entry in pages:GetCurrentPage() do
			if entry.Ban then count += 1 end
		end
		if pages.IsFinished then break end
		if not pcall(function() pages:AdvanceToNextPageAsync() end) then break end
	end
	return count
end

local function tempBan(case: Case)
	local prior = priorBans(case.userId)
	if prior >= #LADDER then
		Consequences.enqueueReview(case) -- next step would be permanent: a human decides
		return
	end
	local config = {
		UserIds = { case.userId },
		Duration = LADDER[prior + 1],
		DisplayReason = NEUTRAL:format(case.caseId),
		PrivateReason = ("case=%s prior=%d %s"):format(case.caseId, prior, case.summary):sub(1, 1000),
		ApplyToUniverse = true,
		ExcludeAltAccounts = true, -- temporary and statistical: never propagate to alts
	}
	for attempt = 1, 3 do
		local ok, err = pcall(function() Players:BanAsync(config) end)
		if ok then return end
		warn(("[Consequences] BanAsync failed (%d): %s"):format(attempt, tostring(err)))
		task.wait(2 ^ attempt)
	end
	local p = Players:GetPlayerByUserId(case.userId)
	if p then p:Kick(config.DisplayReason) end -- fallback: at least remove from this server
end

-- Called by the suspicion scorer when a player's level changes.
function Consequences.onLevel(player: Player, level: Level, categories: { [string]: number }, summary: string)
	local case: Case = {
		caseId = newCaseId(), userId = player.UserId, level = level,
		categories = categories, certain = categories["certain"] ~= nil,
		summary = summary, at = os.time(),
	}
	Consequences.saveCase(case) -- evidence before any action
	if level == "review" then
		Consequences.enqueueReview(case)
	elseif level == "restrict" then
		Consequences.restrict(player, true)
		Consequences.enqueueReview(case)
	elseif level == "ban" then
		Consequences.restrict(player, true)
		if case.certain then
			player:Kick(NEUTRAL:format(case.caseId)) -- honeypot class: remove now (docs guidance)
		end
		-- Delay the visible ban so the trigger can't be learned; 2 to 10 minutes.
		task.delay(120 + math.random() * 480, tempBan, case)
	end
end

return Consequences
```

Notes: `task.delay` dies with the server. For a long delay, persist "ban pending" in the case log and have the next server or an Open Cloud job apply it. Permanent bans and `ApplyDeviceBlock` are reserved for moderator tools that log the acting moderator ([[In-game Bug Reports with Combat Logs]] covers capturing evidence on demand).

## 6. Appeals and fairness metrics
- Ban messages carry the **case id** and an appeal route that follows Roblox's rules on off-platform links. Review the evidence before reading the player's story. Grant the appeal if the rule version that fired has a known false-positive problem [LihFolk].
- Track, per rule version: flags per 1,000 sessions, review precision, appeals and grant rate, flags by **ping band and device**, and flags by **place version**. A flag spike right after a patch is almost always your bug.
- Deepwoken's patch notes are a reminder: players were **banned for setting too many keybinds** (Nov 2024), and killed or rubber-banded by the anti-cheat on spawns, ships and new moves (2024-2026) [Patch] ([[Exploit Case Studies in Roblox Combat]]). Automatic fallback to shadow mode on flag spikes is worth building.
- Publish a short enforcement policy: what's banned (exploits, macros beyond what the game allows, combat logging), the ladder, alt propagation, appeals, and that detection details are never discussed.

## Common mistakes
- Kicking on the first signal (teaches the cheater, loses the honest player).
- Kicks only. Kicked exploiters rejoin in seconds; confirmed cases need `BanAsync`.
- Specific ban reasons that name the detector.
- Alt propagation on statistical cases (shared devices and siblings).
- Rejecting `DeviceTrustLevel ~= Full` in a PC-heavy game (Windows is `Unknown`).
- Reading `DeviceTrustLevel` on the client, or treating `Pending` as trusted.
- Unbanning with a different `ApplyToUniverse` scope than the ban.
- Expecting to test real ban effects in Studio.
- Evidence kept only in server output.
- Permanent bans without human review in a permadeath game.

## Checklist
- [ ] `Players.BanningEnabled` on; one consequence module; evidence saved before every action.
- [ ] Signals tagged certain / strong / statistical / context; statistical never visible alone.
- [ ] Two-category rule for rungs 3+, except certain signals.
- [ ] Randomised delay before visible bans; neutral message with case id.
- [ ] Durations from `GetBanHistoryAsync`; permanent only through a moderator; alts excluded for temp bans.
- [ ] Device Trust policy written per level; ranked routing tested in a private production place.
- [ ] Appeal route published; per-rule appeal-grant rates tracked; auto-fallback to shadow on spikes.

## Sources
- Roblox docs (fetched 5 Nov 2026): [Players reference (BanAsync, UnbanAsync, GetBanHistoryAsync, BanningEnabled)](https://create.roblox.com/docs/reference/engine/classes/Players) · [Server-side detection and consequencing](https://create.roblox.com/docs/scripting/security/server-side-detection) · [Device trust](https://create.roblox.com/docs/scripting/security/device-trust) · [IntegrityService](https://create.roblox.com/docs/reference/engine/classes/IntegrityService)
- DevForum: [Security Tactics and Cheat Mitigation Docs Update (Sept 2025)](https://devforum.roblox.com/t/security-tactics-and-cheat-mitigation-docs-update/3959613) (developer replies on alt detection and enforcement)
- Deepwoken patch notes via the wiki: [Version History/2024](https://deepwoken.fandom.com/wiki/Version_History/2024) (keybind ban fix, Nov 2024), [/2026](https://deepwoken.fandom.com/wiki/Version_History/2026)
- LihFolk Vault V2: Logging Bans and Appeals (Ban API table, Open Cloud limits, enforcement module, alt policy; Common mistakes and Checklist read in full) · False Positives Lag and Fair Enforcement (base rates, categories, shadow and canary; Common mistakes and Checklist read in full)

Related: [[Exploit Case Studies in Roblox Combat]] · [[Anti-Exploit for Combat]] · [[Ranked Integrity - Smurfs Leavers Boosting]] · [[Remote Hardening for Combat]] · [[Combat Systems MOC]]
