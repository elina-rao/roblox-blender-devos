--!strict
-- Priority.luau  ->  ReplicatedStorage/Shared/Combat/Priority.luau
-- Pure armor, invulnerability, counter-hit and exchange rules. No engine calls.
-- ADAPTED from the tested module in Clashes Trades and Attack Priority (Lune 0.10.5, 2026-11-05).
-- Changes: types now come from Types.luau, CLASH_WINDOW from Tuning.luau. The logic is unchanged.
local Types = require("./Types")
local Tuning = require("./Tuning")

export type HitKind = Types.HitKind
export type Tier = Types.Tier
export type ArmorKind = Types.ArmorKind
export type Phase = Types.Phase
export type Armor = Types.Armor
export type Victim = Types.Victim
export type Hit = Types.Hit
export type Outcome = Types.Outcome
export type Contact = Types.Contact
export type Swing = Types.Swing
export type Verdict = Types.Verdict
export type Event = Types.Event

local Priority = {}

Priority.NO_ARMOR = table.freeze({ kind = "None", untilT = 0, hitsLeft = 0, damageLeft = 0, dr = 1 }) :: Armor
Priority.COUNTER_MULT = 1.1 -- hit during the victim's startup or active time
Priority.PUNISH_MULT = 1.2 -- hit during the victim's recovery
Priority.CLASH_WINDOW = Tuning.CLASH_WINDOW
local EPS = 1e-6 -- 1.05 - 1 is 0.05000000000000004 in doubles; without this the window edge flips

local function invulnTo(v: Victim, h: Hit): boolean
	local deadline = if h.kind == "Strike" then v.invuln.strike
		elseif h.kind == "Throw" then v.invuln.throw
		else v.invuln.projectile
	return deadline > h.now
end

local function armorActive(a: Armor, now: number): boolean
	return a.kind ~= "None" and now < a.untilT
end

-- Can the armor take this hit without the victim being interrupted? Returns (absorbs, newArmor).
function Priority.absorb(a: Armor, h: Hit): (boolean, Armor)
	if not armorActive(a, h.now) or a.kind == "Reduction" then
		return false, a
	end
	if h.kind == "Throw" then
		return false, a -- throws ignore armor
	end
	if a.kind == "TrueHyper" then
		return true, a
	end
	if h.tags.ArmorBreak then
		return false, Priority.NO_ARMOR
	end
	if a.kind == "Hyper" then
		return true, a
	elseif a.kind == "Hits" then
		if a.hitsLeft >= 1 then
			return true, table.freeze({ kind = a.kind, untilT = a.untilT, hitsLeft = a.hitsLeft - 1, damageLeft = a.damageLeft, dr = a.dr })
		end
		return false, Priority.NO_ARMOR
	elseif a.kind == "Threshold" then
		if h.damage <= a.damageLeft then
			return true, table.freeze({ kind = a.kind, untilT = a.untilT, hitsLeft = a.hitsLeft, damageLeft = a.damageLeft - h.damage, dr = a.dr })
		end
		return false, Priority.NO_ARMOR
	end
	return false, a
end

local function result(outcome: Outcome, damage: number, stun: boolean, posture: number, armor: Armor): Contact
	return { outcome = outcome, damage = damage, stun = stun, posture = posture, armor = armor }
end

-- One hit against one victim. Order: dead, invulnerability (per kind), throw, parry, block, armor, hit.
function Priority.contact(v: Victim, h: Hit): Contact
	local p, a = v.posture, v.armor
	if v.dead then return result("Ignored", 0, false, p, a) end
	if invulnTo(v, h) then return result("Invulnerable", 0, false, p, a) end

	if h.kind == "Throw" then
		return result("Thrown", h.damage, true, p, Priority.NO_ARMOR)
	end

	if v.parryUntil > h.now and h.front and not h.tags.Unparryable then
		return result("Parried", 0, false, p, a)
	end

	if v.blocking and h.front and not h.tags.Unblockable then
		if h.tags.GuardBreak or p + h.postureDmg >= v.maxPosture then
			return result("GuardBreak", 0, true, 0, a)
		end
		return result("Blocked", 0, true, p + h.postureDmg, a)
	end

	local reduced = if armorActive(a, h.now) then h.damage * a.dr else h.damage
	local absorbs, newArmor = Priority.absorb(a, h)
	if absorbs then
		return result("Armored", reduced, false, p, newArmor)
	end
	if armorActive(a, h.now) and a.kind ~= "Reduction" then
		return result("ArmorBroken", h.damage, true, p, newArmor)
	end

	if v.phase == "Startup" or v.phase == "Active" then
		return result("CounterHit", reduced * Priority.COUNTER_MULT, true, p, a)
	elseif v.phase == "Recovery" then
		return result("PunishCounter", reduced * Priority.PUNISH_MULT, true, p, a)
	end
	return result("Hit", reduced, true, p, a)
end

-- Two characters hitting each other. Returns the verdict for A's hit and for B's hit.
function Priority.exchange(a: Swing, b: Swing): (Verdict, Verdict)
	if math.abs(a.at - b.at) <= Priority.CLASH_WINDOW + EPS then
		if a.absorbs or b.absorbs then
			return "Proceed", "Proceed"
		end
		if a.tier == b.tier then
			if a.tier >= 2 then return "Clash", "Clash" end
			return "Proceed", "Proceed"
		end
		if a.tier > b.tier then return "Proceed", "Cancel" end
		return "Cancel", "Proceed"
	end
	if a.at < b.at then
		return "Proceed", if b.absorbs then "Proceed" else "Cancel"
	end
	return if a.absorbs then "Proceed" else "Cancel", "Proceed"
end

local function before(x: Event, y: Event): boolean
	if x.at ~= y.at then return x.at < y.at end
	if x.tier ~= y.tier then return x.tier > y.tier end
	return x.id < y.id
end

-- All hits queued in one server step, resolved in an order that never depends on arrival order.
function Priority.resolveStep(events: { Event }): { [string]: Verdict }
	local list = table.clone(events)
	table.sort(list, before)
	local verdict: { [string]: Verdict } = {}
	local stunnedAt: { [string]: number } = {}
	local reboundAt: { [string]: number } = {}

	local function interrupted(who: string, t: number): boolean
		local s, r = stunnedAt[who], reboundAt[who]
		if r ~= nil and r <= t then return true end
		return s ~= nil and s < t - Priority.CLASH_WINDOW - EPS
	end
	local function stun(who: string, t: number)
		local s = stunnedAt[who]
		stunnedAt[who] = if s then math.min(s, t) else t
	end

	for i, e in list do
		if verdict[e.id] then continue end
		if interrupted(e.attacker, e.at) then
			verdict[e.id] = "Cancel"
			continue
		end
		local mirror: Event? = nil
		for j = i + 1, #list do
			local f = list[j]
			if f.at - e.at > Priority.CLASH_WINDOW + EPS then break end
			if not verdict[f.id] and f.attacker == e.victim and f.victim == e.attacker
				and not interrupted(f.attacker, f.at) then
				mirror = f
				break
			end
		end
		if mirror then
			local va, vb = Priority.exchange(
				{ at = e.at, tier = e.tier, absorbs = mirror.victimAbsorbs },
				{ at = mirror.at, tier = mirror.tier, absorbs = e.victimAbsorbs }
			)
			verdict[e.id], verdict[mirror.id] = va, vb
			if va == "Clash" then
				reboundAt[e.attacker] = e.at
				reboundAt[mirror.attacker] = mirror.at
			end
			if va == "Proceed" and not e.victimAbsorbs then stun(e.victim, e.at) end
			if vb == "Proceed" and not mirror.victimAbsorbs then stun(mirror.victim, mirror.at) end
		else
			verdict[e.id] = "Proceed"
			if not e.victimAbsorbs then stun(e.victim, e.at) end
		end
	end
	return verdict
end

return Priority
