---
tags: [combat, anti-exploit, auto-parry, parry, telegraph, sound-cue, reaction-time, statistics, deepwoken, luau]
source_confidence: medium-low (latency arithmetic computed and consistent with Ping and Parry Fairness; Deepwoken cue history from official patch notes via the wiki; human reaction figures are widely cited rules of thumb, not measured on our players; thresholds are starting guesses for shadow mode; code untested)
updated: 2026-11-05
---
# Auto-Parry Detection and Cue Design

> [!tldr]
> - **An auto-parry bot reads what the defender's client is meant to see** (attack animation, sounds, telegraph hints, move timings) and presses the legitimate parry input at the right moment. You **can't block it**. You can (1) make perfect timing worth less, (2) avoid leaking the hit time earlier or more exactly than a human could see it, and (3) catch it statistically and send it to review.
> - **Measure on the server, per parry:** `reaction = recvAt − startAt − defenderRTT − I` (I ≈ 0.1 s assumed interpolation) and `lead = hitAt − recvAt`. A human reacting to a windup can't get much below **~0.15-0.2 s** of `reaction` (rule of thumb). Humans who parry fast are **reading rhythm**, and readers also whiff early sometimes. **Bot signature:** many successful parries with `reaction < 0.12 s` on moves tagged "parry on reaction", **very tight `lead`** (SD below ~20 ms), and **almost no early whiffs** or feint baits.
> - **Cue design:** cue = what's visible, never more. No hint remote carrying an exact `parryAt`. Telegraphs come from **server intent**, so animation hides don't work. Every reaction move gets a **feint or delay variant**. Use **±1-2 frames of server-side jitter** that humans can't feel but that breaks fixed-offset scripts. Parry **whiffs cost** something (cooldown).
> - **Accessibility vs leakage:** Deepwoken added a "subtle sound cue for when M1's become parryable" (Jun 2024), dynamic telegraphs that show which reaction avoids the hit (May 2025), and a windup sound whose **pitch rises as the windup gets shorter** (Feb 2026). These are great for humans and also machine-readable. Keep them, but drive them from the same timing the animation already reveals, and lean on the statistics.
> - **Response:** shadow-log from day one, compare each player with their rating band, send outliers to **human review with a replay**. Never auto-ban on parry stats alone ([[Anti-Cheat Response Ladder and Ban API]]).

Labels: **[Patch]** Deepwoken official patch notes via the wiki · **[Docs]** · **[Computed]** · **[Rule of thumb]** · **[Inference]** · **[Unverified]**.

## 1. How an auto-parry bot works (high level only)

The defender must be able to learn that an attack is coming, or nobody could parry. Every channel that informs the human also informs a script:

| Channel the client receives | What it reveals | Can you hide it? |
|---|---|---|
| Attacker's replicated animation track (id, speed, time position) | Which move and how far into the windup | No. Animations from the owning client replicate. Observers must see attacks |
| Server hint for telegraph or VFX (`moveId`, `t0`) | Move and start time | You can trim it: send no `hitAt` or `parryAt` field |
| Windup sound or telegraph flash | Start of windup, sometimes windup length (pitch) | Content yes, timing no |
| Move-data `ModuleScript` in `ReplicatedStorage` | Exact startup per move | Partly. Observers don't need other kits' frame data, though scripts can record timings offline anyway |
| Attacker position and facing | Range, whether the attack will reach | No |

The bot then fires the same parry input a human would. The server sees a well-formed request at a plausible rate. **Detection has to be statistical.** [Inference] Client anti-tamper doesn't help either: a DevForum poster claimed that tools which don't inject, including autoparry, can't be caught that way [DevForum, community claim].

## 2. Reaction-time model

### Definitions (all server clock, `Workspace:GetServerTimeNow()`)
- `startAt`: when the server began the attack's startup (the server swing record).
- `hitAt`: the scheduled server hit time, or the cancel time for a feint.
- `recvAt`: when the server received the defender's parry input.
- `RTT_d`: the defender's smoothed `Player:GetNetworkPing()` (returns round-trip seconds) [Docs].
- `I`: replication and interpolation buffer, about 0.1 s assumed ([[Network Feel and Latency Budgets]]).

The defender's client shows the windup at about `startAt + RTT_d/2 + I`, and the parry reaches the server `RTT_d/2` later. So the human's own reaction time is:

`reaction = recvAt − startAt − RTT_d − I` [Computed]

`lead = hitAt − recvAt` is how early before the hit the parry arrived.

### What humans look like [Rule of thumb]
- Simple visual reaction time is commonly cited around **0.2-0.25 s**, and auditory around **0.15-0.18 s**. A choice ("parry, dodge or jump?") is slower. Practised players go a bit faster on one familiar cue.
- **Anticipation breaks the floor.** A player who reads the third M1 in a string can press at `reaction ≈ 0` or earlier. So a low **minimum** proves nothing. What rhythm readers also produce is **early whiffs**, **feint baits** and a **wide `lead` spread**.
- Our existing rule ([[Anti-Exploit for Combat]], [[Ping and Parry Fairness]]): `reaction < 0.12 s` on a move meant to be parried on reaction is suspicious.

### What bots look like [Inference]
| Bot style | Signature | What catches it |
|---|---|---|
| Fixed delay after cue | `reaction` tightly clustered at one low value | Fast-share and reaction SD |
| Fixed lead before computed hit | `lead` SD of a few ms, regardless of move or ping | Lead SD |
| "Humanised" random delay (e.g. 0.18-0.26 s) | Looks human on reaction | Not much. But its success rate on fast moves drops to human level, so the exploit has lost most of its value. **That's a win** |
| Parries every cue | Bites every feint and delay variant | Feint bait rate (a human tell too, but bots are extreme) |

### Strongest signals, in order
1. **Fast successes on reaction-class moves:** the share of successful parries with `reaction < 0.12 s`, computed only on moves tagged `reactionClass = true` in move data (heavies, crits, mantras with startup ≥ 0.45 s). M1s are excluded because they are parried on rhythm.
2. **Lead SD** across successful parries on varied moves and pings. Humans spread by tens of milliseconds. A fixed-lead bot spreads by roughly the jitter you inject (section 3.4).
3. **Early-whiff rate** (parries that ended before the hit) close to zero over a large sample, combined with 1 or 2.
4. **Delay-variant performance:** parries timed to the *normal* version against a delayed variant (bait), or perfect on both with no learning curve.
5. **Population-relative:** compare each metric with the player's rating band. Our best honest players set the ceiling. Thresholds come from the shadow-mode distribution, not from this note.

Weak or misleading signals: parries against attackers behind the character (the camera can look behind), high overall parry rate (skill), and one session's data.

## 3. Cue design that doesn't hand bots the answer

### 3.1 Cue = what's visible, never earlier or more exact
- A telegraph may begin when the windup becomes visible. It must not carry the **hit time** as data. Send `moveId`, `t0` and a seed, and let the client animate. Never send `parryAt`. Deepwoken fixed "generic telegraph cues being too early" (Jul 2025) [Patch], so an early cue was a real bug there, for humans too.
- Don't replicate **other kits'** frame tables to every client if you can avoid it. Each client needs its own kit's timings for prediction ([[Client Prediction of Combat Feedback]]). Observers need only animation ids and VFX. This only raises the cost of building a timing table. Scripts can record timings offline. [Inference]

### 3.2 Telegraphs from server intent (defeats animation hiding)
- The attacker's replicated animation can be hidden or spoofed by a modified client, and by honest animation-priority bugs. Deepwoken has patched many of those (Gale Dash, Ardour Scream, Slide Jump, Gun Critical) ([[Exploit Case Studies in Roblox Combat]]).
- Each observer's client spawns the telegraph (highlight, flash, sound) from the **server's attack-start hint**. Deepwoken's 2025 Dynamic Telegraph system is a shipped example of a telegraph layer separate from the animation, also used by its mob AI [Patch, May 2025]. The cue's timing then equals the server's timing, not the attacker client's.

### 3.3 Feints and delay variants on every reaction move
- A bot that parries on cue bites feints. A bot that waits for the real hit is a "perfect reaction" machine, which the statistics see. Either way the bot is exposed or punished. Deepwoken: feint endlag is tiny but the feint cooldown is real. Feinting removes the feinter's own post-parry autoparry frames so predicted feints can be punished (Mar 2024) [Patch] ([[Feint and Mix-up Design Across Games]], [[Input Buffering Cancels and Feints]]).
- **Delay variants** (a held windup frame, a slower second half) are readable to humans who watch the pose, but they break any fixed-offset script.

### 3.4 Server-side micro-jitter
- Per swing, the server picks a startup offset of ±1-2 frames (±16-33 ms at 60 fps), applies it to its hit schedule, and sends the same offset in the hint so observers adjust animation speed to match. Humans don't feel ±30 ms. A script reading the track's time position still adapts, but a fixed-offset script and a fixed-lead fingerprint get noisy. [Inference, Unverified]
- Keep jitter **below** your parry window plus grace, so honest timing never fails because of it. With an assumed ~0.2 s window ([[Choosing Parry and Feint Values for Roblox]]) that leaves plenty of room.
- Don't use large random timing as an anti-bot tool. Consistent timing is what lets humans learn a move. Big randomness hurts players more than scripts.

### 3.5 Sound cues
- Deepwoken's history shows sound cues are a big readability win: windup sounds for Thunder Kick, Storm Blades and Gaze (2023). Gaze's activation sound was moved to play *before* the hit (Jun 2024). Then came the M1 parryable cue (Jun 2024), the unblockable and blockbreak cue (Jul 2025), and the pitch-by-windup-length cue (Feb 2026) [Patch].
- Every one is also a clean trigger for a script. A pitch that encodes windup length gives a bot the startup without a timing table. **Our rule:** the sound starts with the visible windup (never earlier), carries move **class** rather than an exact duration, and plays from the server-intent telegraph. Accept the leak for accessibility ([[Combat Controls Accessibility and Device Fairness]]) and let statistics do the catching.
- Deepwoken added a setting to turn attack telegraphs off entirely (Sep 2026) [Patch]. That helps players who find them noisy, but it does nothing for anti-cheat.

### 3.6 Make the perfect parry less decisive
- **Whiff cost:** a cooldown after a missed parry (Deepwoken 1.2 s) makes baiting work against both humans and bots.
- **More than one correct answer:** unparryable and guard-break moves that need a dodge or jump. Bots must classify the telegraph. A telegraph that names the right answer helps humans and bots alike, so use colour classes rather than per-move data.
- **Posture:** parries don't fully reset pressure ([[Block Parry and Posture]]). A perfect parrier still loses to good mix-ups.

### 3.7 Decoy cues (honeypot idea) [Inference, Unverified]
Now and then, send a hint on the normal telegraph channel that the legitimate client is coded to **ignore** (for example an attack id flagged as a decoy, or from an attacker the client knows is out of view). An honest player never reacts. A script that listens to the channel and fires a parry within ~0.3 s, repeatedly, gives a near-certain signal. Limits: the decoy rule lives in client code that script authors can read, and scripts that read animations instead of remotes won't see it. Rotate the scheme, and treat hits as strong but not "certain" until reviewed.

## 4. Strict Luau sketch: parry statistics (UNTESTED)

```lua
--!strict
-- ServerScriptService/Combat/ParryStats.luau  (UNTESTED sketch, not run in Studio)
-- Records server-side parry timing and reports aggregate signals to the suspicion scorer.
local Players = game:GetService("Players")

export type Outcome = "success" | "whiff" | "baited" -- baited = parried a feint or decoy
export type Attempt = {
	startAt: number,        -- server time the attack's startup began
	hitAt: number,          -- scheduled server hit time (or feint cancel time)
	recvAt: number,         -- server receive time of the parry input
	outcome: Outcome,
	reactionClass: boolean, -- move data tag: meant to be parried on reaction (not M1 rhythm)
}
export type Reporter = (player: Player, ruleId: string, info: { [string]: any }) -> ()

local CFG = {
	Interp = 0.10,        -- s, assumed replication/interpolation buffer
	Ring = 128,           -- samples kept per player
	MinSuccess = 30,      -- reaction-class successes needed before judging
	EvalEvery = 30,       -- s between evaluations
	FastReaction = 0.12,  -- s
	FastShareFlag = 0.30, -- share of fast successes that raises a flag (tune from shadow data)
	LeadSdFlag = 0.020,   -- s
	EarlyWhiffMax = 0.02, -- whiff share below which "never early" counts
	MaxPing = 0.35,       -- s; above this, samples are skipped
	MaxPingSd = 0.05,     -- s; unstable connections are skipped
}

type Sample = { reaction: number, lead: number, outcome: Outcome, rc: boolean }
type Stats = {
	ring: { Sample }, head: number, size: number,
	pingMean: number, pingVar: number, pingN: number,
	lastEval: number,
}

local stats: { [Player]: Stats } = {}
local report: Reporter = function() end

local ParryStats = {}

function ParryStats.setReporter(fn: Reporter)
	report = fn
end

local function get(player: Player): Stats
	local s = stats[player]
	if not s then
		s = { ring = {}, head = 0, size = 0, pingMean = 0, pingVar = 0, pingN = 0, lastEval = os.clock() }
		stats[player] = s
	end
	return s
end

local function updatePing(s: Stats, ping: number)
	-- Exponentially weighted mean and variance; alpha 0.1
	if s.pingN == 0 then
		s.pingMean, s.pingVar = ping, 0
	else
		local d = ping - s.pingMean
		s.pingMean += 0.1 * d
		s.pingVar = 0.9 * (s.pingVar + 0.1 * d * d)
	end
	s.pingN += 1
end

local function mean(xs: { number }): number
	local t = 0
	for _, x in xs do t += x end
	return if #xs > 0 then t / #xs else 0
end

local function sd(xs: { number }, m: number): number
	if #xs < 2 then return 0 end
	local t = 0
	for _, x in xs do t += (x - m) ^ 2 end
	return math.sqrt(t / (#xs - 1))
end

local function evaluate(player: Player, s: Stats)
	local reactions: { number } = {}
	local leads: { number } = {}
	local whiffs, baited, total = 0, 0, 0
	for i = 1, s.size do
		local smp = s.ring[i]
		total += 1
		if smp.outcome == "whiff" then
			whiffs += 1
		elseif smp.outcome == "baited" then
			baited += 1
		elseif smp.rc then
			table.insert(reactions, smp.reaction)
			table.insert(leads, smp.lead)
		end
	end
	local n = #reactions
	local fast = 0
	for _, r in reactions do
		if r < CFG.FastReaction then fast += 1 end
	end
	local leadMean = mean(leads)
	local info: { [string]: any } = {
		n = n, total = total,
		fastShare = if n > 0 then fast / n else 0,
		reactionMean = mean(reactions),
		leadMean = leadMean, leadSd = sd(leads, leadMean),
		whiffShare = if total > 0 then whiffs / total else 0,
		baitShare = if total > 0 then baited / total else 0,
		ping = s.pingMean,
	}
	report(player, "parry.aggregate@1", info) -- weight 0: population baseline for tuning
	if n < CFG.MinSuccess then return end
	local neverEarly = info.whiffShare < CFG.EarlyWhiffMax
	if info.fastShare > CFG.FastShareFlag and neverEarly then
		report(player, "parry.fastReaction@1", info)
	end
	if info.leadSd < CFG.LeadSdFlag and neverEarly then
		report(player, "parry.fixedLead@1", info)
	end
end

-- Call once per parry attempt the server resolves (success, whiff, or baited by a feint/decoy).
function ParryStats.record(player: Player, a: Attempt)
	local s = get(player)
	local ping = math.clamp(player:GetNetworkPing(), 0, 1)
	updatePing(s, ping)
	if s.pingMean > CFG.MaxPing or math.sqrt(s.pingVar) > CFG.MaxPingSd then
		return -- unstable or very high ping: timing is too noisy to judge
	end
	if a.recvAt < a.startAt or a.hitAt < a.startAt then
		return -- clock or bookkeeping error; never judge it
	end
	s.head = s.head % CFG.Ring + 1
	s.ring[s.head] = {
		reaction = a.recvAt - a.startAt - s.pingMean - CFG.Interp,
		lead = a.hitAt - a.recvAt,
		outcome = a.outcome,
		rc = a.reactionClass,
	}
	s.size = math.min(s.size + 1, CFG.Ring)
	local now = os.clock()
	if now - s.lastEval >= CFG.EvalEvery then
		s.lastEval = now
		evaluate(player, s)
	end
end

Players.PlayerRemoving:Connect(function(p)
	stats[p] = nil
end)

return ParryStats
```

Wiring: the damage pipeline's parry branch ([[Combat Architecture Overview]] `applyHit`) calls `record` with the swing record's `startAt` and `hitAt`. The feint handler calls it with `"baited"` for defenders who parried inside the feint. Feed `report` into the scorer from [[Anti-Exploit for Combat]], with both rules in **shadow** mode, category `combat`, and a per-rule cap below the action threshold. Persist `parry.aggregate@1` per session (analytics or a capped DataStore list) so you can build per-rating-band distributions and **cross-session** evidence. One session of 30 parries is not a case.

## 5. False positives and how to avoid them
- **Rhythm readers and experts** have fast reactions. Restricting the stats to reaction-class moves and requiring "never early" removes most of them. Review whatever remains.
- **Ping mis-estimates** shift `reaction`. Skip unstable pings, use the smoothed mean, and check the flags by ping band ([[Ping and Parry Fairness]]).
- **Your own timing bugs.** A move whose server `startAt` is earlier than its visible windup (animation desync, as with Deepwoken's Rising Wind fix in Jul 2024) makes everyone look slow. One whose `startAt` is late makes everyone look superhuman. Compare flags by move id. A spike on one move is a bug.
- **Post-parry auto frames** (if we copy Deepwoken's mechanic) produce "parries" with no input. Exclude them from the stats.
- **Assistive input** (one-switch players) may be very regular. Review with context, and never punish on timing alone ([[Combat Controls Accessibility and Device Fairness]]).

## Common mistakes
- Trying to block auto-parry on the client, or expecting Roblox's anti-tamper to catch it.
- Hint payloads that include the exact hit or parry time.
- Using a low *minimum* reaction time as proof. Anticipation produces it legitimately.
- Including M1s (rhythm-parried) in the reaction statistics.
- Large random timing as an anti-bot measure. It hurts humans more than scripts.
- Telegraphs driven by the attacker's replicated animation, so hides (bug or cheat) remove the cue.
- Auto-banning on parry statistics, or judging from a single session.
- Forgetting to tag new moves `reactionClass`, so the stats drift after content updates.

## Checklist
- [ ] Move data has `reactionClass` and feint or delay variants for every reaction move.
- [ ] Hints carry `moveId`, `t0` and seed only; no hit or parry time.
- [ ] Telegraph and sound driven by server intent; starts no earlier than the visible windup.
- [ ] ±1-2 frame jitter on the server schedule, mirrored in the hint (test that it stays inside window + grace).
- [ ] Parry whiff cost in place.
- [ ] `ParryStats` in shadow mode; aggregates persisted across sessions; per-rating-band distributions reviewed before any weight.
- [ ] Flags reviewed with replay ([[Replay Systems on Roblox]]) before any action.
- [ ] Decoy-cue experiment run in shadow first.

## Sources
- Deepwoken official patch notes via the wiki API, Version History [2023](https://deepwoken.fandom.com/wiki/Version_History/2023), [2024](https://deepwoken.fandom.com/wiki/Version_History/2024), [2025](https://deepwoken.fandom.com/wiki/Version_History/2025), [2026](https://deepwoken.fandom.com/wiki/Version_History/2026): sound cues (Oct-Nov 2023, Jun 2024, Jul 2025, Feb 2026), Dynamic Telegraphs (24 May 2025), early telegraph fix (Jul 2025), feints and autoparry frames (Mar 2024), Rising Wind desync (Jul 2024), telegraph off setting (Sep 2026)
- Roblox docs: [Player:GetNetworkPing](https://create.roblox.com/docs/reference/engine/classes/Player#GetNetworkPing) · [Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow) · [Server-side detection and consequencing](https://create.roblox.com/docs/scripting/security/server-side-detection) (suspicion score from multiple, varied detections)
- DevForum: [Anti-Cheat Release: Visionary, page 6](https://devforum.roblox.com/t/anti-cheat-release-visionary/3235037?page=6) (non-injecting tools claim)
- LihFolk Vault V2: Autoclicker and Macro Detection for Combat Remotes (timing stats as soft signals only) · False Positives Lag and Fair Enforcement (base rates, shadow rules, categories) · Detecting Combat Exploits - Reach Rate and Aim (aim signals go to review, not bans)
- Human reaction-time ranges: general rule of thumb, not sourced to a study here (gap)

Related: [[Exploit Case Studies in Roblox Combat]] · [[Ping and Parry Fairness]] · [[Deepwoken Parry Feint and Posture Numbers]] · [[Boss Telegraphs and Fairness]] · [[Combat Sound Design]] · [[Combat Systems MOC]]
