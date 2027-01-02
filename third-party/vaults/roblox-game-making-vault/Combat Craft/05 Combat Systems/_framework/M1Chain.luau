--!strict
-- M1Chain.luau  ->  ReplicatedStorage/Shared/Combat/M1Chain.luau
-- Server-owned M1 step tracker with bank pacing. ADAPTED from M1Tracker in M1 Combo System:
-- clock injected, chain data from ChainDef, finisher lock set by the caller from the real move end.
local Types = require("./Types")
local Tuning = require("./Tuning")

export type Track = { step: number, last: number, nextAllowed: number, lockUntil: number }

local M1Chain = {}

function M1Chain.newTrack(): Track
	return { step = 0, last = -math.huge, nextAllowed = 0, lockUntil = 0 }
end

-- Returns (stepIndex, startAt, isFinisher) or nil when the press must be refused.
-- An early press (up to M1_BANK before nextAllowed) is accepted and its start pushed back,
-- so bunched packets after a lag spike are not eaten.
function M1Chain.tryStep(tr: Track, chain: Types.ChainDef, now: number): (number?, number?, boolean)
	if now < tr.lockUntil then
		return nil, nil, false
	end
	if now - tr.last > chain.resetAfter then
		tr.step = 0
		tr.nextAllowed = 0
	end
	if now < tr.nextAllowed - Tuning.M1_BANK then
		return nil, nil, false
	end
	local startAt = math.max(now, tr.nextAllowed)
	local step = tr.step % #chain.steps + 1
	tr.step = step
	tr.last = now
	local finisher = step == #chain.steps
	if finisher then
		tr.step = 0
		tr.nextAllowed = 0
	else
		tr.nextAllowed = startAt + chain.minGap[step]
	end
	return step, startAt, finisher
end

-- Finisher cooldown runs from the end of the finisher (caller passes that time).
function M1Chain.lockUntil(tr: Track, t: number)
	tr.lockUntil = math.max(tr.lockUntil, t)
end

-- On stun, feint, death: the string starts over.
function M1Chain.reset(tr: Track)
	tr.step = 0
	tr.nextAllowed = 0
end

return M1Chain
