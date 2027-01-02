--!strict
-- StateCore.luau  ->  ReplicatedStorage/Shared/Combat/StateCore.luau
-- Pure state machine with an injected clock: one primary state, flags, server-time deadlines merged
-- with max, an action token that cancels pending hits. ADAPTED from Combat State Machine (StateRules +
-- CombatState) and the StateCore API in Automated Combat Tests. The server's FighterService is a thin
-- wrapper that passes GetServerTimeNow() and mirrors fields to attributes; the client runs the same
-- canDo against those attributes for its local checks.
-- Change from the sketch: interrupt() uses the MERGED deadline for stateUntil, so a short hit never
-- shortens a longer stun that is already running (the sketch called set(s, duration)).
local Types = require("./Types")
local Timeline = require("./Timeline")
local Priority = require("./Priority")
local Guard = require("./Guard")

type Fighter = Types.Fighter
type State = Types.State
type ActionKind = Types.ActionKind

local StateCore = {}

-- [current state] -> allowed actions (Combat State Machine). Chain pacing, cooldowns and the feint
-- window are checked by their own modules on top of this table.
local ALLOWED: { [State]: { [ActionKind]: boolean } } = {
	Idle = { M1 = true, Heavy = true, Skill = true, Block = true, Parry = true, Dash = true, Jump = true },
	Startup = { Feint = true },
	Active = {},
	Recovery = { M1 = true, Dash = true },
	Blocking = { Parry = true, Dash = true },
	Parrying = {},
	Dashing = { M1 = true, Skill = true },
	Hitstun = {},
	Blockstun = {},
	GuardBroken = {},
	Knocked = {},
	Dead = {},
}
StateCore.ALLOWED = ALLOWED

local UNTIMED: { [State]: boolean } = { Idle = true, Blocking = true, Dead = true }
function StateCore.isTimed(s: State): boolean
	return not UNTIMED[s]
end

function StateCore.new(id: string, maxPosture: number?): Fighter
	return {
		id = id,
		state = "Idle",
		stateUntil = 0,
		stunUntil = 0,
		iframeUntil = 0,
		actionToken = 0,
		voided = {},
		dead = false,
		blockHeld = false,
		blockFrom = math.huge,
		lockUntil = 0,
		armorFrom = 0,
		armor = Priority.NO_ARMOR,
		move = nil,
		guard = Guard.new(maxPosture),
		combo = { hits = 0, untilT = 0 },
	}
end

local function settle(f: Fighter, now: number)
	if f.blockHeld then
		f.state = "Blocking"
		if f.blockFrom == math.huge then
			f.blockFrom = now -- block becomes effective when the fighter is free to block
		end
	else
		f.state = "Idle"
	end
	f.stateUntil = 0
end

local function clearMove(f: Fighter)
	f.move = nil
	f.armor = Priority.NO_ARMOR
	f.armorFrom = 0
end

-- Involuntary ends (interrupt, feint, death) void the current token: its hits scheduled after `now`
-- never land. Voluntary ends (next M1, dash cancel) do not, so a hit already due still resolves.
local function void(f: Fighter, now: number)
	f.voided[f.actionToken] = now
	f.actionToken += 1
end

-- Is a hit from cast `token` at time `at` still allowed to land?
function StateCore.hitLive(f: Fighter, token: number, at: number): boolean
	local v = f.voided[token]
	return v == nil or at < v
end

-- Lazy expiry: call before every read.
function StateCore.tick(f: Fighter, now: number)
	for token, t in f.voided do
		if t < now - 2 then
			f.voided[token] = nil
		end
	end
	if f.dead then
		return
	end
	local mv = f.move
	if mv then
		local phase = Timeline.phaseAt(mv.plan, mv.outcome, now)
		if phase then
			f.state = phase
			f.stateUntil = Timeline.phaseEnd(mv.plan, mv.outcome, now)
			return
		end
		clearMove(f)
		settle(f, now)
		return
	end
	if f.stateUntil > 0 and now >= f.stateUntil then
		settle(f, now)
	end
end

function StateCore.canDo(f: Fighter, kind: ActionKind, now: number): boolean
	StateCore.tick(f, now)
	if f.dead or f.stunUntil > now or f.lockUntil > now then
		return false
	end
	local allowed = ALLOWED[f.state]
	if not (allowed and allowed[kind] == true) then
		return false
	end
	if kind == "Feint" then
		local mv = f.move
		return mv ~= nil and Timeline.canFeint(mv.plan, now)
	end
	return true
end

-- Starts a cast. Returns the new action token (also written into plan.token).
function StateCore.startMove(f: Fighter, def: Types.MoveDef, plan: Types.CastPlan, now: number, seq: number?): number
	f.actionToken += 1
	plan.token = f.actionToken
	f.move = { def = def, plan = plan, outcome = "whiff", nextHit = 1, seq = seq or f.actionToken }
	f.armor = plan.armor
	f.armorFrom = plan.armorFrom
	StateCore.tick(f, now)
	return f.actionToken
end

local RANK: { [Types.Outcome3]: number } = { whiff = 0, block = 1, hit = 2 }

-- The attacker's recovery row follows the best outcome of the cast (hit > block > whiff).
function StateCore.setOutcome(f: Fighter, token: number, outcome: Types.Outcome3)
	local mv = f.move
	if mv and mv.plan.token == token and RANK[outcome] > RANK[mv.outcome] then
		mv.outcome = outcome
	end
end

-- Hit reactions: cancel pending hits, end armor, merge the stun deadline with max.
function StateCore.interrupt(f: Fighter, s: State, duration: number, now: number)
	if f.dead then
		return
	end
	void(f, now)
	clearMove(f)
	f.stunUntil = math.max(f.stunUntil, now + duration)
	f.state = s
	f.stateUntil = f.stunUntil
end

-- Feint or other voluntary cancel: cancel pending hits, short endlag in which nothing can start.
function StateCore.cancel(f: Fighter, now: number, endlag: number)
	void(f, now)
	clearMove(f)
	f.state = "Recovery"
	f.stateUntil = now + endlag
	f.lockUntil = now + endlag
end

-- Block is an intent: holding it while busy makes the fighter block as soon as it is free.
function StateCore.setBlock(f: Fighter, held: boolean, now: number)
	StateCore.tick(f, now)
	f.blockHeld = held
	if not held then
		f.blockFrom = math.huge
		if f.state == "Blocking" then
			f.state = "Idle"
		end
	elseif f.state == "Idle" and not f.dead and f.stunUntil <= now and f.lockUntil <= now then
		f.state = "Blocking"
		f.blockFrom = now
	end
end

function StateCore.startParry(f: Fighter, now: number, duration: number)
	f.state = "Parrying"
	f.stateUntil = now + duration
end

function StateCore.startDash(f: Fighter, now: number, duration: number, iframes: number)
	f.actionToken += 1 -- a dash cancel ends any cast in progress
	clearMove(f)
	f.state = "Dashing"
	f.stateUntil = now + duration
	f.iframeUntil = math.max(f.iframeUntil, now + iframes)
end

function StateCore.kill(f: Fighter, now: number)
	void(f, now)
	clearMove(f)
	f.dead = true
	f.state = "Dead"
	f.stateUntil = 0
end

return StateCore
