--!strict
-- Timeline.luau  ->  ReplicatedStorage/Shared/Combat/Timeline.luau
-- Turns one MoveDef into absolute server times for one cast. Pure.
-- Rules: data times are seconds from cast start at base speed (Move Data Schema); an attack-speed
-- multiplier divides them (Hit Timing - Markers vs Timers); the attacker's latency lead is capped
-- (Ping and Parry Fairness); feints close FEINT_LOCKOUT before the first server hit
-- (Choosing Parry and Feint Values for Roblox). Recovery runs from the last hit, per outcome.
local Types = require("./Types")
local Tuning = require("./Tuning")
local Priority = require("./Priority")

type MoveDef = Types.MoveDef
type CastPlan = Types.CastPlan

local Timeline = {}

-- castAt: server time the server accepted the cast (receive time, or the M1 bank's pushed start).
-- speed: attack-speed multiplier (1 = base). attackerOneWay: smoothed one-way latency in seconds.
function Timeline.plan(def: MoveDef, castAt: number, speed: number?, attackerOneWay: number?): CastPlan
	local s = speed or 1
	assert(s > 0 and s == s, "speed must be positive")
	local lead = math.clamp(attackerOneWay or 0, 0, Tuning.ATTACKER_LEAD_CAP)
	local function at(x: number): number
		return castAt + x / s
	end

	local hitTimes: { number } = {}
	for i, h in def.hits do
		hitTimes[i] = math.max(castAt, at(h.at) - lead)
	end
	local first = hitTimes[1] or at(def.startup) - lead
	local last = hitTimes[#hitTimes] or first
	local activeEnd = math.max(last, first + Tuning.FRAME)

	local feintCloseAt: number? = nil
	local feint = def.windows.feint
	if feint then
		feintCloseAt = math.min(at(feint.to), first - Tuning.FEINT_LOCKOUT)
	end

	local armor = Priority.NO_ARMOR
	local armorFrom = 0
	local aw = def.windows.armor
	if aw and table.find(def.tags, "HyperArmor") then
		-- schema 1 only knows one armor kind; schema 2 adds kind/hits/threshold/dr records
		armorFrom = at(aw.from)
		armor = table.freeze({ kind = "Hyper", untilT = at(aw.to), hitsLeft = 0, damageLeft = 0, dr = 1 }) :: Types.Armor
	end

	local iw = def.windows.iframes
	return {
		moveId = def.id,
		token = 0,
		castAt = castAt,
		speed = s,
		lead = lead,
		startupEnd = first,
		activeEnd = activeEnd,
		hitTimes = hitTimes,
		recoveryEnd = {
			hit = activeEnd + def.recovery.hit / s,
			block = activeEnd + def.recovery.block / s,
			whiff = activeEnd + def.recovery.whiff / s,
		},
		feintCloseAt = feintCloseAt,
		armorFrom = armorFrom,
		armor = armor,
		iframes = if iw then { from = at(iw.from), to = at(iw.to) } else nil,
	}
end

-- Which attack phase is this cast in? nil once recovery for `outcome` is over.
function Timeline.phaseAt(plan: CastPlan, outcome: Types.Outcome3, now: number): ("Startup" | "Active" | "Recovery")?
	if now < plan.startupEnd then
		return "Startup"
	elseif now < plan.activeEnd then
		return "Active"
	elseif now < plan.recoveryEnd[outcome] then
		return "Recovery"
	end
	return nil
end

-- Deadline of the phase `now` is in (used as the state machine's stateUntil).
function Timeline.phaseEnd(plan: CastPlan, outcome: Types.Outcome3, now: number): number
	if now < plan.startupEnd then
		return plan.startupEnd
	elseif now < plan.activeEnd then
		return plan.activeEnd
	end
	return plan.recoveryEnd[outcome]
end

function Timeline.canFeint(plan: CastPlan, now: number): boolean
	local close = plan.feintCloseAt
	return close ~= nil and now >= plan.castAt and now <= close
end

return Timeline
