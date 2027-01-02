--!strict
-- Guard.luau  ->  ReplicatedStorage/Shared/Combat/Guard.luau
-- Pure defender state: parry window, whiff cooldown, refund, auto-parry, posture and regen.
-- ADAPTED from the Guard sketch in Block Parry and Posture, with the clock injected and the
-- current values: base window 0.20 s + grace (0.05 s + half the smoothed RTT, capped at 0.10 s),
-- whiff cooldown 1.0 s refunded on success, auto-parry 0.35 s after a success
-- (Choosing Parry and Feint Values for Roblox, Ping and Parry Fairness).
-- Block / parry / guard-break DECISIONS are made by Priority.contact; this module only holds state.
local Types = require("./Types")
local Tuning = require("./Tuning")

type GuardState = Types.GuardState

local Guard = {}

function Guard.new(maxPosture: number?): GuardState
	return {
		parryFrom = -math.huge,
		parryUntil = 0,
		parryReadyAt = 0,
		posture = 0,
		maxPosture = maxPosture or Tuning.POSTURE_MAX,
		lastPostureHit = -math.huge,
	}
end

-- rtt: the defender's SMOOTHED round trip in seconds (server-side estimate, clamped by the caller).
function Guard.graceFor(rtt: number): number
	local r = if rtt == rtt and rtt > 0 then math.min(rtt, 2) else 0
	return math.min(Tuning.PARRY_GRACE_BASE + r / 2, Tuning.PARRY_GRACE_MAX)
end

-- Opens the window at SERVER RECEIVE TIME. Returns false while the whiff cooldown runs.
function Guard.pressParry(g: GuardState, now: number, rtt: number): boolean
	if now < g.parryReadyAt then
		return false
	end
	g.parryFrom = now
	g.parryUntil = now + Tuning.PARRY_WINDOW + Guard.graceFor(rtt)
	g.parryReadyAt = now + Tuning.PARRY_WHIFF_COOLDOWN
	return true
end

-- Is the window open at time t (a hit's scheduled server time)?
function Guard.parryOpenAt(g: GuardState, t: number): boolean
	return g.parryFrom <= t and t < g.parryUntil
end

function Guard.onParried(g: GuardState, now: number)
	g.parryReadyAt = now -- success refunds the whiff cooldown
	g.parryUntil = math.max(g.parryUntil, now + Tuning.AUTO_PARRY_AFTER_SUCCESS)
	g.parryFrom = math.min(g.parryFrom, now)
	g.posture = math.max(0, g.posture - Tuning.PARRY_POSTURE_REFUND)
end

function Guard.setPosture(g: GuardState, value: number, now: number)
	if value ~= g.posture then
		g.lastPostureHit = now -- a block raising it, or a guard break resetting it, both delay regen
	end
	g.posture = math.clamp(value, 0, g.maxPosture)
end

function Guard.regen(g: GuardState, now: number, dt: number, blocking: boolean)
	if not blocking and g.posture > 0 and now - g.lastPostureHit >= Tuning.POSTURE_REGEN_DELAY then
		g.posture = math.max(0, g.posture - Tuning.POSTURE_REGEN_RATE * dt)
	end
end

return Guard
