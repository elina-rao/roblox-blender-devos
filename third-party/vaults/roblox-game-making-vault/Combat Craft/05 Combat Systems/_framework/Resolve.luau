--!strict
-- Resolve.luau  ->  ReplicatedStorage/Shared/Combat/Resolve.luau
-- The pure half of the ONE applyHit (Top 50 Rules 2): build Victim/Hit from the server's own Fighter
-- records and the frozen move, ask Priority.contact (i-frames -> parry -> block/posture -> armor -> hit),
-- then turn the Contact into consequences: stuns, combo scaling, hitstun decay, counter bonus, moments, hooks.
-- commit() writes the result back into the Fighter records. The Roblox wrapper then mirrors attributes
-- and calls Bodies / FX / moments; it never decides anything itself.
-- Replaces the earlier Resolve sketch in Automated Combat Tests (that module's order is kept by Priority).
local Types = require("./Types")
local Tuning = require("./Tuning")
local Priority = require("./Priority")
local StateCore = require("./StateCore")
local Guard = require("./Guard")
local Timeline = require("./Timeline")

type Fighter = Types.Fighter
type Resolution = Types.Resolution

export type HitContext = {
	at: number, -- the hit's scheduled server time (contact is judged at this time)
	attacker: Fighter,
	victim: Fighter,
	def: Types.MoveDef,
	hitIndex: number,
	token: number, -- the attacker's cast token
	front: boolean, -- facing check from the Roblox side (victim's server CFrame, BLOCK_HALF_ANGLE)
	-- set by CombatCore when the victim's own hit met this one inside the clash window:
	-- "trade" = both landed (no counter bonus either way), "won" = this one won the exchange
	-- (at most a CounterHit, never a PunishCounter for being 0.02 s later)
	exchange: ("trade" | "won")?,
}

local Resolve = {}

-- Victim phase at time t, from its cast plan (historical, so the hold-back does not change it).
function Resolve.phaseAt(f: Fighter, t: number): Types.Phase
	if f.stunUntil > t then
		return "Stunned"
	end
	local mv = f.move
	if mv then
		local p = Timeline.phaseAt(mv.plan, mv.outcome, t)
		if p then
			return p
		end
	end
	return "Idle"
end

function Resolve.comboScale(f: Fighter, t: number): (number, number)
	local hits = if t < f.combo.untilT then f.combo.hits else 0
	return math.max(Tuning.COMBO_FLOOR, Tuning.COMBO_SCALE ^ hits), hits
end

-- Hitstun multiplier for a hit that finds `hits` landed hits already in the victim's combo.
-- Every landed hit counts (starter, M1s, skills, any attacker): the counter is the victim's.
function Resolve.hitstunScale(hits: number): number
	return math.max(Tuning.HITSTUN_FLOOR, Tuning.HITSTUN_DECAY ^ hits)
end

local function tagSetOf(def: Types.MoveDef): { [string]: boolean }
	local s: { [string]: boolean } = {}
	for _, t in def.tags do
		s[t] = true
	end
	return s
end

function Resolve.buildHit(ctx: HitContext, scale: number): Types.Hit
	local def = ctx.def
	local h = def.hits[ctx.hitIndex]
	local tags = tagSetOf(def)
	return {
		now = ctx.at,
		kind = if tags.Grab then "Throw" elseif tags.Projectile then "Projectile" else "Strike",
		tier = def.tier or 1,
		front = ctx.front,
		damage = h.damage * scale,
		postureDmg = h.posture,
		tags = {
			Unblockable = tags.Unblockable == true,
			GuardBreak = tags.GuardBreak == true,
			Unparryable = tags.Parryable ~= true, -- schema 1 marks parryable moves, not unparryable ones
		},
	}
end

function Resolve.victimArmorAt(v: Fighter, t: number): Types.Armor
	return if t >= v.armorFrom then v.armor else Priority.NO_ARMOR
end

function Resolve.buildVictim(v: Fighter, t: number, exchange: ("trade" | "won")?): Types.Victim
	local g = v.guard
	local phase = Resolve.phaseAt(v, t)
	if exchange == "trade" and phase ~= "Stunned" then
		phase = "Idle"
	elseif exchange == "won" and phase == "Recovery" then
		phase = "Active"
	end
	local blocking = (v.state == "Blocking" or v.state == "Blockstun") and v.blockFrom <= t
	return {
		dead = v.dead,
		invuln = { strike = v.iframeUntil, throw = v.iframeUntil, projectile = v.iframeUntil },
		parryUntil = if Guard.parryOpenAt(g, t) then g.parryUntil else 0,
		blocking = blocking,
		posture = g.posture,
		maxPosture = g.maxPosture,
		armor = Resolve.victimArmorAt(v, t),
		phase = phase,
	}
end

function Resolve.applyHit(ctx: HitContext): Resolution
	local t = ctx.at -- the caller ticked both fighters at the real server time already
	local h = ctx.def.hits[ctx.hitIndex]
	local scale, comboHits = Resolve.comboScale(ctx.victim, t)
	local c = Priority.contact(Resolve.buildVictim(ctx.victim, t, ctx.exchange), Resolve.buildHit(ctx, scale))

	local res: Resolution = {
		outcome = c.outcome,
		damage = c.damage,
		posture = c.posture,
		armor = c.armor,
		victimStun = nil,
		attackerStun = nil,
		knockback = nil,
		attackerOutcome = nil,
		moment = nil,
		hooks = h.hooks,
		comboHits = comboHits,
	}
	local o = c.outcome
	if o == "Parried" then
		res.attackerStun = { state = "Hitstun", duration = Tuning.PARRY_ATTACKER_STUN }
		res.moment = "Parry"
	elseif o == "Blocked" then
		res.victimStun = { state = "Blockstun", duration = h.blockstun }
		res.attackerOutcome = "block"
	elseif o == "GuardBreak" then
		res.victimStun = { state = "GuardBroken", duration = Tuning.GUARD_BREAK_STUN }
		res.attackerOutcome = "block"
		res.moment = "GuardBreak"
	elseif o == "Armored" then
		res.attackerOutcome = "hit" -- connected, but no stun and no combo count
	elseif o == "Thrown" or o == "Hit" or o == "ArmorBroken" or o == "CounterHit" or o == "PunishCounter" then
		local bonus = if o == "CounterHit" then Tuning.COUNTER_HITSTUN_BONUS
			elseif o == "PunishCounter" then Tuning.PUNISH_HITSTUN_BONUS
			else 0
		-- decay the move's hitstun by the hits already in the combo; the counter-hit bonus is added undecayed
		res.victimStun = { state = "Hitstun", duration = h.hitstun * Resolve.hitstunScale(comboHits) + bonus }
		res.knockback = if h.knockback.strength > 0 then h.knockback else nil
		res.attackerOutcome = "hit"
		res.comboHits = comboHits + 1
		res.moment = if o == "CounterHit" then "CounterHit" elseif o == "PunishCounter" then "WhiffPunish" else nil
	end
	-- "Ignored" / "Invulnerable": nothing changes; the attacker keeps its whiff recovery
	return res
end

function Resolve.commit(ctx: HitContext, res: Resolution)
	local t, a, v = ctx.at, ctx.attacker, ctx.victim
	Guard.setPosture(v.guard, res.posture, t)
	v.armor = res.armor
	if res.outcome == "Parried" then
		Guard.onParried(v.guard, t)
	end
	if res.victimStun then
		StateCore.interrupt(v, res.victimStun.state, res.victimStun.duration, t)
	end
	if res.comboHits > (if t < v.combo.untilT then v.combo.hits else 0) then
		v.combo.hits = res.comboHits
		v.combo.untilT = t + Tuning.COMBO_RESET
	end
	if res.attackerStun then
		StateCore.interrupt(a, res.attackerStun.state, res.attackerStun.duration, t)
	elseif res.attackerOutcome then
		StateCore.setOutcome(a, ctx.token, res.attackerOutcome)
	end
end

return Resolve
