---
tags: [combat, ai, bots, practice, npc, reaction-time, difficulty, mix-ups, conditioning, matchmaking, luau, lune]
source_confidence: medium-low (fighting-game AI designs from written coverage of the SF6 CEDEC 2024 talk, the Killer Instinct Shadow write-up and Tekken 8 guides; human reaction figures are rule-of-thumb values already used in this vault; the pure BotBrain module and its spec RAN under Lune 0.10.5, 28/28 checks, not type-checked by luau-analyze; the Roblox wrapper is UNTESTED)
updated: 2026-11-05
---
# PvP Practice Bots

> [!tldr]
> - A practice bot is **an NPC that plays by player rules**: same `MoveData`, same `CombatService.tryStartMove`, same cooldowns, posture and parry windows ([[One Combat Path for Players and NPCs]]). It must also carry **the same handicaps as a human**: it sees the world late, reacts late, and sometimes fumbles. A bot that is hard because it reads inputs or ignores rules teaches nothing.
> - **Four layers, cheapest first:** (0) spacing, (1) turn, i.e. who should act given frame advantage, (2) option choice (attack mix or defence answer), (3) adaptation to the player's habits. Each layer is a few numbers, so difficulty is a parameter table ([[Bot Difficulty Without Cheating]]).
> - **Honest reaction model:** the bot only knows what a player would see. Perception delay ≈ a typical opponent's `RTT/2 + interpolation` (0.15 s at 100 ms ping). Reaction is **log-normal** (right-skewed) around a median of 0.22-0.42 s with a floor of 0.16-0.25 s. Computed: a Master-tier bot reacts in time to a 0.45 s tell 76% of the time and to a 0.30 s M1 **never**, which matches the vault's "under ~0.40–0.46 s (100–150 ms) nothing is reactable" rule ([[Offense Theory for 3D Melee]]).
> - **Unreactable moves are guesses, made early, from habits.** The bot keeps decayed counts of what the player did in each situation (after a blocked string, on wake-up, when minus) and picks a best response against that prediction, blended with an honest flat mix. In the Lune spec, a player who rolls 80% of the time after blocked strings drops a Veteran bot's grab use from 9.7% to 2.0% and raises feint-or-delay from 88% to 95%; when the player switches to blocking, the read flips after **7** observations.
> - **References:** SF6's CPU draws "cards" (actions) from situation decks, with an execution skill that rises with level and a pressure gauge that makes it fumble inputs. Killer Instinct's Shadow AI stores 400-700 patterns per match as cases and retrieves them by nearest neighbour over 40+ situation metrics. Tekken 8's Super Ghost learns from your matches and keeps adapting while you fight it. We take the SF6 shape (decks and parameters) plus a tiny KI-style habit memory.
> - **Label every bot.** In low-population queues, offer a bot after the wait timer, show `[BOT]` and the tier, give no ranked rating, and pay reduced rewards. Disguised bots poison trust and corrupt rating data ([[Ranked Integrity - Smurfs Leavers Boosting]]).

Revised 2026-11-05: the quoted reactable floor is now ~0.40–0.46 s at 100–150 ms (was ~0.45 s), as in [[Ping and Parry Fairness]].

Labels: **[Docs]** Roblox creator docs · **[Article]** written coverage of a talk or system (named in Sources) · **[Guide]** player guide · **[Ran]** under Lune · **[Computed]** · **[Ours]** · **[Rule of thumb]** · **[Unverified]**.

## 1. What a "player-like" bot means

| Players do | So the bot must | Never |
|---|---|---|
| See the opponent about `RTT/2 + I` late | Read a **perception buffer** delayed by the same amount | Read live server state (the "psychic bot") |
| React in 0.2-0.3 s to one familiar cue, slower to a choice [Rule of thumb] | Sample a reaction time per decision, log-normal, with a floor | Answer at the frame the tell starts |
| Guess on fast moves (rhythm parry, abare) | Commit guesses early from habits and its own style | React to an M1 that no human can react to |
| Misinput under pressure | Fail a share of correct reads (accuracy) | Execute perfectly every time |
| Have habits, and learn yours | Keep a small habit memory with decay | Read the player's **pressed input** before the move starts (input reading) |
| Respect cooldowns, stamina, posture | Go through `tryStartMove` | Call `applyHit` or `TakeDamage` directly |
| Take turns | Attack when plus, defend when minus, sometimes greed | Attack constantly because the brain runs every frame |

The input-reading point matters most. In fighting games the commonest complaint about CPUs is that they answer the button, not the animation. On our server the bot's brain receives the move **when the server starts it**, which is before any client sees it. So the bot must only learn a move's identity when its **tell** becomes visible to a human (cast time + perception delay), and only for moves whose tell is readable (`reactionClass` in move data, see [[Auto-Parry Detection and Cue Design]]). For everything else it knows "an attack started" and has to guess.

## 2. Reaction and perception numbers

| Quantity | Value we use | Basis |
|---|---|---|
| Perception delay | 0.15 s (= virtual RTT 0.10 / 2 + 0.10 interpolation) | Latency chain in [[Network Feel and Latency Budgets]] and [[Ping and Parry Fairness]] [Computed] |
| Bot input lag | 0.05 s (= virtual RTT / 2) before `tryStartMove` counts | Same handicap as a 100 ms player [Ours] |
| Simple visual reaction | 0.2-0.25 s median; auditory 0.15-0.18 s | [[Auto-Parry Detection and Cue Design]] [Rule of thumb] |
| Fighting-game players | about 12-19 frames at 60 fps (0.20-0.32 s) to a signal | KI Shadow write-up [Article] |
| Game-AI floor | Never below about 0.15 s on reaction moves, or it reads as aimbotting | LihFolk: AI Difficulty Tuning [Rule of thumb] |
| Spread | Log-normal sigma 0.18-0.30 (mean > median, long slow tail) | Human reaction distributions are right-skewed [Rule of thumb] |

**Chance the bot reacts in time** (perception 0.15 s + reaction + input lag 0.05 s ≤ startup; 20,000 samples per cell, tier parameters from section 5) [Computed, Ran]:

| Tier | 0.30 s | 0.40 s | 0.45 s | 0.50 s | 0.60 s | 0.70 s | 0.80 s |
|---|---|---|---|---|---|---|---|
| Rookie | 0% | 0% | 4% | 13% | 44% | 72% | 88% |
| Regular | 0% | 3% | 16% | 40% | 82% | 96% | 99% |
| Veteran | 0% | 9% | 42% | 76% | 98% | 100% | 100% |
| Master | 0% | 30% | 76% | 96% | 100% | 100% | 100% |

Reading: M1s (≈0.3 s) are never reacted to, at any tier, so even a Master parries M1s only by reading rhythm. Heavies and crits at 0.5-0.6 s separate the tiers. This is the same reactable/unreactable line our human players live on, which is the whole point. Then multiply by `accuracy` (0.60-0.95) for the chance the read is also executed.

Don't lower perception below the human value to make a tier harder. Harder tiers get faster reactions, sharper choices and better reads, not a lower ping than a real opponent could have.

## 3. Decision layers

```
every brain tick (10 Hz)            on events
┌──────────────────────────┐        ┌───────────────────────────────────┐
│ 0 Spacing: hold reach +  │        │ Opponent move started → schedule  │
│   margin, with noise     │        │   chooseDefence at tell + delay   │
│ 1 Turn: plus → Attack;   │        │ Exchange resolved → record the    │
│   minus → Defend (greed%)│        │   player's choice in its situation│
│ 2 Attack: chooseAttack   │        │ Bot stunned → clear plans         │
└──────────────────────────┘        └───────────────────────────────────┘
          │ all actions → virtual input lag → CombatService.tryStartMove
```

**Layer 0, spacing.** Hold a band just outside the opponent's reach (reach + 1-2 studs), with noise so it doesn't sit on an exact line; step in when the bot wants the turn, back off when inside reach and minus ([[Spacing Footsies and Whiff Punishing]]). Use direct `Humanoid:Move` toward or away from the target in an arena; pathfinding is only for leaving obstacles.

**Layer 1, turn.** Use the frame advantage the server already knows (`victim StunUntil − attacker recovery end`, [[Frame Advantage and Pressure in Roblox Combat]]). Plus: attack. Even or minus: defend, except a tier-dependent **greed** chance (`attackWhenEven`) that copies the human habit of mashing. Low tiers mash a lot (45%), which is exactly what teaches a player to frame-trap them.

**Layer 2a, offence.** Expected value of each attack option (Strike, Feint, Grab, Delay) against the predicted defender mix, using a small payoff table shaped like the defence loop in [[Offense Theory for 3D Melee]], then a **softmax** with a tier temperature. High temperature = near random (Rookie); low = sharp (Master). KI's Shadow does the same thing in spirit: usually the top-ranked option, occasionally a lower one to stay unpredictable [Article].

**Layer 2b, defence.** On an opponent's move: sample a reaction. If the move's tell is readable and `tell + reaction + input lag ≤ hit`, the bot picks the right answer (grab → roll, strike → parry, feint → hit the endlag) with probability `accuracy`. Otherwise it **guesses** from its habit model, and commits the guess *before* the hit, like a human read.

**Layer 3, adaptation (conditioning).** After each exchange the server knows what the player chose. Record it under a situation key (`afterBlock`, `wakeup`, `minus`, `neutral`) with exponential decay. `predict` turns those counts into a distribution with a flat prior. The `exploit` weight blends the honest flat values with the read; 0 means the bot never adapts (good for Rookie and for drills), 0.9 means it punishes habits hard.

What we **don't** copy:
- KI-style full imitation ("a shadow of player X") needs a pattern parser, 40+ metrics and many matches per matchup; the write-up says three matches give basic competence and 40 matches can still be too few [Article]. Possible later as a "fight your own ghost" mode built on our replay event stream ([[Replay Systems on Roblox]]), not for v1.
- Tekken 8 ghosts reportedly learn from mirror matches against you, and a guide warns they can pick up your mistakes and take time to unlearn them [Guide]. One preview says they use Q-learning [Unverified]. Reinforcement learning on Roblox servers is out of scope; our decayed counts are the cheap version of "keeps learning while you fight it".

## 4. Pure decision module (strict Luau, RAN under Lune)

`ReplicatedStorage/Combat/Bots/BotBrain.luau`. No Roblox APIs: time, randomness and observations are passed in, so the same module runs in Lune, in Studio specs and on the server. Its seeded RNG makes a logged bot fight repeat exactly ([[Reproducing Combat Desyncs]]).

```lua
--!strict
-- BotBrain.luau : pure decision module for PvP practice bots.
-- No Roblox APIs: time, randomness and observations are passed in, so it runs in Lune and in Roblox.

local BotBrain = {}

---------------------------------------------------------------------------
-- Seeded RNG (xorshift32). Deterministic per seed so a logged bot fight replays.
---------------------------------------------------------------------------
export type Rng = { state: number }

function BotBrain.rng(seed: number): Rng
	local s = math.floor(seed) % 4294967296
	if s == 0 then s = 2463534242 end
	return { state = s }
end

function BotBrain.next(r: Rng): number -- [0, 1)
	local x = r.state
	x = bit32.bxor(x, bit32.lshift(x, 13))
	x = bit32.bxor(x, bit32.rshift(x, 17))
	x = bit32.bxor(x, bit32.lshift(x, 5))
	r.state = x
	return x / 4294967296
end

local function normal(r: Rng): number -- Box-Muller
	local u1 = math.max(BotBrain.next(r), 1e-12)
	local u2 = BotBrain.next(r)
	return math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
end

---------------------------------------------------------------------------
-- Parameters. Difficulty is ONLY these numbers; damage, speed and frame data stay the player's.
---------------------------------------------------------------------------
export type Params = {
	reactMedian: number,   -- s, median visual reaction
	reactSpread: number,   -- log-normal sigma (0.15-0.3 looks human)
	reactMin: number,      -- s, hard floor (never below ~0.15 on reaction moves)
	perception: number,    -- s, extra delay before the bot "sees" a snapshot
	accuracy: number,      -- 0-1, chance a correct read is executed correctly
	temperature: number,   -- softmax temperature: high = random, low = sharp
	exploit: number,       -- 0-1, how much the bot leans on the player's habits
	habitDecay: number,    -- 0-1, per observation; older habits fade
	attackWhenEven: number,-- 0-1, chance to keep attacking when not plus (abare / greed)
}

export type AttackOpt = "Strike" | "Feint" | "Grab" | "Delay"
export type DefendOpt = "Block" | "Parry" | "Roll" | "Mash"

BotBrain.ATTACKS = { "Strike", "Feint", "Grab", "Delay" } :: { AttackOpt }
BotBrain.DEFENDS = { "Block", "Parry", "Roll", "Mash" } :: { DefendOpt }

-- Attacker payoff (% HP-ish) when the attacker is plus. Rule-of-thumb values, zero-sum.
-- Shape follows the defence loop in Offense Theory for 3D Melee; tune from your own data.
BotBrain.PAYOFF = {
	Strike = { Block = 1, Parry = -6, Roll = -2, Mash = 3 },
	Feint = { Block = 0, Parry = 6, Roll = 4, Mash = -4 },
	Grab = { Block = 6, Parry = 5, Roll = -6, Mash = -4 },
	Delay = { Block = 1, Parry = 5, Roll = -2, Mash = 4 },
} :: { [string]: { [string]: number } }

---------------------------------------------------------------------------
-- Reaction time: log-normal around the median, floored. Humans are right-skewed.
---------------------------------------------------------------------------
function BotBrain.sampleReaction(p: Params, r: Rng): number
	local t = p.reactMedian * math.exp(p.reactSpread * normal(r))
	return math.max(t, p.reactMin)
end

---------------------------------------------------------------------------
-- Perception buffer: the bot reads the world as it was `delay` seconds ago.
---------------------------------------------------------------------------
export type Snapshot = { t: number, [string]: any }
export type Perception = { delay: number, buf: { Snapshot }, max: number }

function BotBrain.perception(delay: number, max: number?): Perception
	return { delay = delay, buf = {}, max = max or 64 }
end

function BotBrain.observe(per: Perception, snap: Snapshot)
	table.insert(per.buf, snap)
	if #per.buf > per.max then table.remove(per.buf, 1) end
end

function BotBrain.seen(per: Perception, now: number): Snapshot?
	local cutoff = now - per.delay
	for i = #per.buf, 1, -1 do
		if per.buf[i].t <= cutoff then return per.buf[i] end
	end
	return nil
end

---------------------------------------------------------------------------
-- Habit model: decayed counts of what the player chose in a situation.
---------------------------------------------------------------------------
export type Habits = { [string]: { [string]: number } } -- situation -> option -> weight

function BotBrain.habits(): Habits
	return {}
end

function BotBrain.record(h: Habits, situation: string, option: string, decay: number)
	local row = h[situation]
	if not row then
		row = {}
		h[situation] = row
	end
	for k, v in row do row[k] = v * (1 - decay) end
	row[option] = (row[option] or 0) + 1
end

-- Predicted distribution with a flat prior of `prior` pseudo-counts per option.
function BotBrain.predict(h: Habits, situation: string, options: { string }, prior: number): { [string]: number }
	local row = h[situation] or {}
	local total = 0
	local out: { [string]: number } = {}
	for _, o in options do
		local w = (row[o] or 0) + prior
		out[o] = w
		total += w
	end
	for _, o in options do out[o] /= total end
	return out
end

---------------------------------------------------------------------------
-- Choice helpers
---------------------------------------------------------------------------
local function softmaxPick(values: { [string]: number }, options: { string }, temp: number, r: Rng): string
	local maxV = -math.huge
	for _, o in options do maxV = math.max(maxV, values[o]) end
	local weights = {}
	local total = 0
	for i, o in options do
		local w = math.exp((values[o] - maxV) / math.max(temp, 1e-3))
		weights[i] = w
		total += w
	end
	local x = BotBrain.next(r) * total
	for i, o in options do
		x -= weights[i]
		if x <= 0 then return o end
	end
	return options[#options]
end

-- Expected value of each attack against a predicted defender mix.
function BotBrain.attackValues(defMix: { [string]: number }): { [string]: number }
	local v: { [string]: number } = {}
	for _, a in BotBrain.ATTACKS do
		local s = 0
		for _, d in BotBrain.DEFENDS do s += defMix[d] * BotBrain.PAYOFF[a][d] end
		v[a] = s
	end
	return v
end

function BotBrain.defendValues(atkMix: { [string]: number }): { [string]: number }
	local v: { [string]: number } = {}
	for _, d in BotBrain.DEFENDS do
		local s = 0
		for _, a in BotBrain.ATTACKS do s -= atkMix[a] * BotBrain.PAYOFF[a][d] end
		v[d] = s
	end
	return v
end

-- Blend a flat "honest" value table with the exploit table: exploit = 0 ignores habits.
local function blend(flat: { [string]: number }, read: { [string]: number }, w: number, options: { string })
	local out: { [string]: number } = {}
	for _, o in options do out[o] = (1 - w) * flat[o] + w * read[o] end
	return out
end

---------------------------------------------------------------------------
-- Layer 1: turn. Who should act, from frame advantage (seconds, + = bot is plus).
---------------------------------------------------------------------------
export type Turn = "Attack" | "Defend" | "Neutral"

function BotBrain.turn(p: Params, advantage: number?, inRange: boolean, r: Rng): Turn
	if advantage == nil then return if inRange then "Attack" else "Neutral" end
	if advantage > 0.03 then return "Attack" end
	if BotBrain.next(r) < p.attackWhenEven then return "Attack" end -- abare / greed, a human habit
	return "Defend"
end

---------------------------------------------------------------------------
-- Layer 2a: offence. Pick an attack option against the player's habits.
---------------------------------------------------------------------------
function BotBrain.chooseAttack(p: Params, h: Habits, situation: string, r: Rng): AttackOpt
	local flatMix = BotBrain.predict({}, situation, BotBrain.DEFENDS, 1)
	local readMix = BotBrain.predict(h, situation, BotBrain.DEFENDS, 1)
	local values = blend(BotBrain.attackValues(flatMix), BotBrain.attackValues(readMix), p.exploit, BotBrain.ATTACKS)
	return softmaxPick(values, BotBrain.ATTACKS, p.temperature, r) :: AttackOpt
end

---------------------------------------------------------------------------
-- Layer 2b: defence. React if the tell is visible in time, otherwise guess from habits.
---------------------------------------------------------------------------
export type Threat = {
	kind: AttackOpt?,      -- the real option, known only if its tell is readable (reaction-class)
	tellAt: number,        -- server time the tell became visible to the bot (after perception delay)
	hitAt: number,         -- server time of the hit
	inputLag: number,      -- time from bot decision to the action counting on the server (0.03-0.05)
}

export type Defence = { option: DefendOpt, reacted: boolean, decideAt: number }

function BotBrain.chooseDefence(p: Params, h: Habits, situation: string, threat: Threat, r: Rng): Defence
	local reaction = BotBrain.sampleReaction(p, r)
	local decideAt = threat.tellAt + reaction
	local canReact = threat.kind ~= nil and decideAt + threat.inputLag <= threat.hitAt
	if canReact then
		local kind = threat.kind :: AttackOpt
		-- best answer to the known option
		local best: DefendOpt = "Block"
		local bestV = -math.huge
		for _, d in BotBrain.DEFENDS do
			local v = -BotBrain.PAYOFF[kind][d]
			if v > bestV then
				bestV = v
				best = d
			end
		end
		if BotBrain.next(r) < p.accuracy then
			return { option = best, reacted = true, decideAt = decideAt }
		end
		-- execution slip: falls through to a guess, like a dropped input
	end
	local flatMix = BotBrain.predict({}, situation, BotBrain.ATTACKS, 1)
	local readMix = BotBrain.predict(h, situation, BotBrain.ATTACKS, 1)
	local values = blend(BotBrain.defendValues(flatMix), BotBrain.defendValues(readMix), p.exploit, BotBrain.DEFENDS)
	-- A guess is committed early (a read), not after the hit: decide at the tell plus a short think.
	local guessAt = math.min(decideAt, threat.hitAt - threat.inputLag - 0.05)
	return {
		option = softmaxPick(values, BotBrain.DEFENDS, p.temperature, r) :: DefendOpt,
		reacted = false,
		decideAt = math.max(guessAt, threat.tellAt),
	}
end

---------------------------------------------------------------------------
-- Layer 0: spacing. Desired distance band with noise; returns -1 back off, 0 hold, 1 approach.
---------------------------------------------------------------------------
function BotBrain.spacing(distance: number, reach: number, margin: number, noise: number, r: Rng): number
	local target = reach + margin + (BotBrain.next(r) * 2 - 1) * noise
	if distance > target + 1 then return 1 end
	if distance < reach - 0.5 then return -1 end
	return 0
end

return BotBrain
```

### What the spec checked [Ran]

`lune run spec.luau` (Lune 0.10.5), 28/28 checks in about 0.1 s:

| Check | Result |
|---|---|
| Reaction floor per tier; right skew (mean > median); tiers ordered | Rookie mean 0.441 s (p90 0.617) → Master 0.224 s (p90 0.277) |
| Perception buffer returns the snapshot `delay` seconds old; nothing before the first one | Pass |
| Unreadable 0.30 s M1 is never "reacted" | 0 of 2,000 |
| Readable 0.60 s grab, Veteran: reacted / answered with Roll | 90.6% / 97.9% |
| Rookie vs a readable 0.25 s tell | 0 reactions |
| No decision before the tell; no reacted decision before tell + floor (5,000 Master trials) | Pass |
| Player rolls 80% after blocked strings → Veteran grab share / feint+delay share | 9.7% → 2.0% / 88.2% → 95.2% |
| Rookie (`exploit = 0`) ignores habits | Identical shares |
| Habit switch Roll → Block: observations until the read flips | 7 |
| Greed when minus: Rookie vs Master | 44.1% vs 5.6% |
| Same seed → same choices; spacing directions | Pass |

The spec's tier table is the one in [[Bot Difficulty Without Cheating]]. Note what the flat (habit-free) mix does with this payoff table: a Veteran with no reads already uses Feint and Delay about 88% of the time when plus, because those options beat both parry and roll. If that looks wrong in playtests, the payoff table is wrong, not the bot; tune the table to your measured outcomes.

## 5. Roblox wrapper (strict Luau, UNTESTED)

Server-only. Assumes three hooks from our combat layer (add them if missing): `CombatService.tryStartMove(model, moveId, opts) -> boolean`, a `CombatService.MoveStarted` signal `(attacker, moveId, startT, hitAt)`, and a `CombatService.Resolved` signal `(attacker, defender, defenderChoice: string, situation: string)` fired after each exchange. Move data gets two optional fields: `tags.reactionClass` and `botKind` (`"Strike" | "Feint" | "Grab" | "Delay"`).

```lua
--!strict
-- ServerScriptService/Combat/Bots/PracticeBot.luau  (UNTESTED sketch)
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BotBrain = require(ReplicatedStorage.Combat.Bots.BotBrain)
local CombatService = require(script.Parent.Parent.CombatService)
local MoveData = require(ReplicatedStorage.Combat.MoveData)

local TICK = 0.1          -- 10 Hz brain; events are handled when they arrive
local VIRTUAL_RTT = 0.10  -- the bot plays as if it had 100 ms ping
local INPUT_LAG = VIRTUAL_RTT / 2
local REACH = 6           -- studs; read from the bot's kit in real code

-- Bot verbs → move ids in our kit
local DEFEND_MOVE = { Block = "BlockStart", Parry = "Parry", Roll = "Roll", Mash = "M1" }
local ATTACK_MOVE = { Strike = "M1", Feint = "M1Feint", Grab = "Grab", Delay = "M1" }

export type Bot = {
	model: Model,
	humanoid: Humanoid,
	root: BasePart,
	target: Model?,
	params: BotBrain.Params,
	rng: BotBrain.Rng,
	habits: BotBrain.Habits,
	per: BotBrain.Perception,
	planToken: number,
	conns: { RBXScriptConnection },
}

local PracticeBot = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function stunned(model: Model): boolean
	local untilT = model:GetAttribute("StunUntil") :: number? or 0
	return untilT > now()
end

-- Every bot action goes through the player path, after the same input lag a player has.
local function press(bot: Bot, moveId: string, extraDelay: number?)
	local token = bot.planToken
	task.delay(INPUT_LAG + (extraDelay or 0), function()
		if token ~= bot.planToken or stunned(bot.model) then return end -- plan cancelled by a hit
		local aim = if bot.target then (bot.target:FindFirstChild("HumanoidRootPart") :: BasePart?) else nil
		CombatService.tryStartMove(bot.model, moveId, { aim = if aim then aim.Position else nil })
	end)
end

local function onOpponentMove(bot: Bot, attacker: Model, moveId: string, startT: number, hitAt: number)
	if attacker ~= bot.target then return end
	local def = MoveData.get(moveId)
	if not def then return end
	local readable = def.tags ~= nil and def.tags.reactionClass == true
	local threat: BotBrain.Threat = {
		kind = if readable then def.botKind else nil, -- identity only if a human could read the tell
		tellAt = startT + bot.params.perception,
		hitAt = hitAt,
		inputLag = INPUT_LAG,
	}
	local d = BotBrain.chooseDefence(bot.params, bot.habits, "underAttack", threat, bot.rng)
	bot.planToken += 1
	local delayLeft = math.max(d.decideAt - now(), 0) - INPUT_LAG -- press() adds the lag back
	press(bot, DEFEND_MOVE[d.option], math.max(delayLeft, 0))
end

local function tick(bot: Bot)
	local target = bot.target
	if not target or stunned(bot.model) then return end
	local troot = target:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not troot then return end
	local t = now()
	BotBrain.observe(bot.per, { t = t, pos = troot.Position, state = target:GetAttribute("CombatState") })
	local seen = BotBrain.seen(bot.per, t)
	if not seen then return end

	local seenPos = seen.pos :: Vector3
	local offset = seenPos - bot.root.Position
	local dist = offset.Magnitude
	local dir = BotBrain.spacing(dist, REACH, 1.5, 1.0, bot.rng)
	bot.humanoid:Move(if dist > 0.01 then offset.Unit * dir else Vector3.zero, false)

	local adv = bot.model:GetAttribute("FrameAdvantage") :: number? -- written by the pipeline after each exchange
	if BotBrain.turn(bot.params, adv, dist <= REACH, bot.rng) == "Attack" and dist <= REACH then
		local opt = BotBrain.chooseAttack(bot.params, bot.habits, "botPlus", bot.rng)
		bot.planToken += 1
		press(bot, ATTACK_MOVE[opt], if opt == "Delay" then 0.15 else 0)
	end
end

function PracticeBot.start(model: Model, params: BotBrain.Params, seed: number): Bot
	local humanoid = model:FindFirstChildOfClass("Humanoid") :: Humanoid
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart
	model:SetAttribute("Bot", true)                 -- UI shows [BOT] from this
	model:SetAttribute("BotTier", model.Name)
	local bot: Bot = {
		model = model, humanoid = humanoid, root = root, target = nil, params = params,
		rng = BotBrain.rng(seed), habits = BotBrain.habits(), per = BotBrain.perception(params.perception),
		planToken = 0, conns = {},
	}
	local acc = 0
	table.insert(bot.conns, RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < TICK then return end
		acc = 0
		debug.profilebegin("Combat.BotBrain")
		local ok, err = pcall(tick, bot)
		debug.profileend()
		if not ok then warn("[Bot] " .. tostring(err)) end
	end))
	table.insert(bot.conns, CombatService.MoveStarted:Connect(function(attacker, moveId, startT, hitAt)
		onOpponentMove(bot, attacker, moveId, startT, hitAt)
	end))
	table.insert(bot.conns, CombatService.Resolved:Connect(function(attacker, defender, choice, situation)
		if attacker == bot.model and defender == bot.target then
			BotBrain.record(bot.habits, situation, choice, params.habitDecay) -- learn the player's answers
		end
	end))
	model.Destroying:Connect(function()
		for _, c in bot.conns do c:Disconnect() end
	end)
	return bot
end

return PracticeBot
```

Notes on the sketch:
- `planToken` is the brain's own action token: every new plan bumps it, and `press` re-checks `StunUntil` and the token when the delay ends, and the combat state machine refuses moves while stunned anyway ([[Combat State Machine]]).
- `MoveStarted` fires on the server when the move *starts*. The sketch only uses `startT`/`hitAt` and the readable-tell rule, so the bot does not get the early knowledge the server has.
- `Humanoid:Move` with a world direction is the same call the default controls use. The body is server-owned (`NpcBody`), so knockback is applied on the server; see the dummy notes on why that differs slightly from a player body ([[Training Dummies for Combat Testing]], section 5).
- Profiling label `Combat.BotBrain` follows [[Profiling Combat with the MicroProfiler]].

## 6. Tick rate and cost

| Item | Choice | Why |
|---|---|---|
| Brain tick | 10 Hz (accumulator on `Heartbeat`) | Spacing and turn decisions don't need more; humans don't re-decide 60 times a second [Rule of thumb] |
| Defence | Event-driven, scheduled with `task.delay` | Exact timing without a fast loop |
| Perception snapshots | One per tick, 64-entry ring | Enough for a 0.15 s delay at 10 Hz with headroom |
| Brain CPU | A handful of table operations per tick | Negligible next to the body [Rule of thumb; measure with the label] |
| **Body** | A full R6 Humanoid rig, server-owned, animated, replicated to every client | This is the real cost: physics, animation replication and VFX like any player ([[Combat Performance Budget at 20+ Players]]) |
| Per server | Cap bots so `players + bots` stays inside the fighter budget you load-tested ([[Combat Load Testing Plan]]) | The load plan already uses synthetic NPC brawlers through `tryStartMove`; practice bots are the same thing with a better brain |

## 7. Honest bots in queues and training

| Rule | Detail |
|---|---|
| Always labelled | `[BOT]` prefix plus tier in the name plate, scoreboard and kill feed; a `Bot` attribute every UI reads |
| Same rules as players | `tryStartMove`, same stats as the player's mode (in normalised modes the bot gets the template too, [[Normalised PvP Modes]]) |
| Opt-in fill | After the queue timer (for example 45 s), offer "Fight a practice bot while you wait?" and keep the player in the queue ([[Cross-Server Matchmaking on Roblox]]) |
| No ranked effect | No rating change, no leaderboard entries, no ranked rewards ([[Rating Systems for PvP]]) |
| Reduced rewards | A small, capped reward, so bot farming is not the best XP per hour |
| New players | A Rookie-tier first fight is a good tutorial step ([[First Match and New-Player Protection]], [[Combat Onboarding and Tutorials]]) |
| Telemetry | Log bot matches separately; never mix them into balance win rates ([[Build Meta Management and Telemetry]]) |

## Common mistakes
- The bot reacts to `MoveStarted` the moment it fires: it is reading the server, earlier than any human sees the move.
- Reacting to M1s: no human reacts to a 0.3 s M1 after latency, so the bot feels like a cheat even when it "only" has 0.2 s reaction.
- Difficulty by stats (more HP, more damage, shorter cooldowns). Players learn the wrong lessons and call it cheap.
- Perfect execution of correct reads: no misses, no dropped inputs. Give every tier an accuracy below 1.
- Uniform random reaction times: real ones have a long slow tail; uniform ranges look robotic.
- Adapting too fast or never forgetting: decay keeps the bot's read honest and lets the player win the conditioning game back.
- A brain that runs every frame and presses buttons every frame. Turn-taking and a 10 Hz tick look human; spam does not.
- Bots that call `applyHit` or skip the action token, so players can't interrupt or parry them.
- Unlabelled bots in matchmaking, or bot wins counting for rating.
- Ignoring the bot's body cost when filling servers.

## Checklist
- [ ] Bots go through `tryStartMove` with virtual input lag; no direct damage calls.
- [ ] Perception buffer at a human delay; identity of a move known only for readable tells, after the tell.
- [ ] Log-normal reaction with a floor; accuracy below 1 at every tier.
- [ ] Turn layer from server frame advantage; tier greed chance.
- [ ] Attack choice by expected value plus softmax temperature; defence by reaction-or-guess.
- [ ] Habit memory per situation with decay; `exploit = 0` for drills and Rookie.
- [ ] Seeded RNG; bot fights replay from the log.
- [ ] `[BOT]` label everywhere, no ranked effect, capped rewards, separate telemetry.
- [ ] `Combat.BotBrain` profiler label; bots counted in the fighter budget.
- [ ] Spec run in CI with the pure module ([[Automated Combat Tests]]).

## Sources
- Builds on [[One Combat Path for Players and NPCs]], [[Boss AI Architecture on Roblox]] (HFSM, interrupts, server-side brain), [[Training Dummies for Combat Testing]], [[Offense Theory for 3D Melee]], [[Auto-Parry Detection and Cue Design]] (reaction model), [[Ping and Parry Fairness]]
- [Game Developer: The Killer Groove, the Shadow AI of Killer Instinct (Tommy Thompson, 2017)](https://www.gamedeveloper.com/programming/the-killer-groove-the-shadow-ai-of-killer-instinct) (case-based reasoning; 400-700 patterns per match; 40+ metrics; nearest neighbour; occasional lower-ranked choice; 40-match limit)
- [Game Developer: Designing competitive game AI the Killer Instinct way (GDC 2016 talk by Derek Neal and Bruce Hayles)](https://www.gamedeveloper.com/design/video-designing-competitive-game-ai-the-i-killer-instinct-i-way)
- [AUTOMATON: Street Fighter 6's CPU is designed to feel pressured like a human and make input mistakes (2024-08-27, CEDEC 2024)](https://automaton-media.com/en/news/street-fighter-6s-cpu-is-designed-to-feel-pressured-just-like-a-human-and-make-input-mistakes/) (cards, tactical decks, execution ability, pressure gauge)
- [GameBusiness.jp: CEDEC 2024 report on the SF6 CPU (2024-09-06, Japanese)](https://www.gamebusiness.jp/article/2024/09/06/23466.html) (levels 1/3/5/8, card decks into plans, teaching vs versus roles, conditional branches after hit or block)
- [GGRecon: Tekken 8 Super Ghost Battle explained (2024-01-25)](https://www.ggrecon.com/guides/tekken-8-super-ghost-battle) (learns from your play; mirror-match caveat)
- [Push Square: Tekken 8 beta AI ghost battles (2023)](https://www.pushsquare.com/news/2023/10/tekken-8s-upcoming-beta-will-boast-impressive-ai-ghost-battles) (preview coverage of ghosts learning during play)
- [Game Developer: Intelligent Mistakes, How to Incorporate Stupidity Into Your AI Code](https://www.gamedeveloper.com/programming/intelligent-mistakes-how-to-incorporate-stupidity-into-your-ai-code)
- [Roblox docs: Humanoid:Move](https://create.roblox.com/docs/reference/engine/classes/Humanoid#Move) · [Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow) · [RunService.Heartbeat](https://create.roblox.com/docs/reference/engine/classes/RunService#Heartbeat)
- LihFolk Vault V2: AI Difficulty Tuning - Reaction Time, Aim Error and Fair Misses (perception pipeline, 0.15 s floor, tier reaction bands); Visual AI Debugging (brain debug records)

Related: [[Bot Difficulty Without Cheating]] · [[Combat Debug Overlays]] · [[Feint and Mix-up Design Across Games]] · [[Combat Systems MOC]]
