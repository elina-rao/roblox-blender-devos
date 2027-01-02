--!strict
-- CombatCore.luau  ->  ReplicatedStorage/Shared/Combat/CombatCore.luau (required by the SERVER only)
-- The whole server combat loop without Roblox: action entry points for players AND NPCs
-- (One Combat Path for Players and NPCs: tryStartMove), cooldowns, M1 chain, feint, parry, block,
-- dash, scheduling hits from the Timeline, batching them through HitQueue/Priority, and the one
-- applyHit (Resolve). The engine-facing bits are injected as Hooks: hitbox query (with rewind),
-- facing check and latency. CombatService (Roblox) is a thin wrapper around this.
local Types = require("./Types")
local Tuning = require("./Tuning")
local Priority = require("./Priority")
local Timeline = require("./Timeline")
local StateCore = require("./StateCore")
local Guard = require("./Guard")
local M1Chain = require("./M1Chain")
local HitQueue = require("./HitQueue")
local Resolve = require("./Resolve")
local MoveRegistry = require("./MoveRegistry")

type Fighter = Types.Fighter
type MoveDef = Types.MoveDef

export type Hooks = {
	-- fighter ids inside hit `hitIndex` of `def` at server time `at` (server box + target rewind)
	targets: (attacker: Fighter, def: MoveDef, hitIndex: number, at: number) -> { string },
	-- is the attacker inside the victim's front arc (BLOCK_HALF_ANGLE) at `at`?
	front: (attacker: Fighter, victim: Fighter, at: number) -> boolean,
	oneWay: (f: Fighter) -> number, -- smoothed one-way latency, seconds (0 for NPCs)
	rtt: (f: Fighter) -> number, -- smoothed round trip, seconds (0 for NPCs)
}

export type HitRecord = {
	item: HitQueue.Queued,
	verdict: Types.Verdict,
	ctx: Resolve.HitContext?,
	res: Types.Resolution?,
}

export type World = {
	registry: MoveRegistry.Registry,
	hooks: Hooks,
	holdback: number,
	fighters: { [string]: Fighter },
	tracks: { [string]: M1Chain.Track },
	readyAt: { [string]: { [string]: number } }, -- fighter -> move -> cooldown end
	feintReadyAt: { [string]: number },
	dashReadyAt: { [string]: number },
	chainOf: { [string]: string }, -- move id -> chain id, for M1 steps
	queue: HitQueue.Queue,
	lastStep: number,
}

local CombatCore = {}

function CombatCore.newWorld(registry: MoveRegistry.Registry, hooks: Hooks, holdback: number?): World
	local chainOf: { [string]: string } = {}
	for cid, c in registry.set.chains do
		for _, step in c.steps do
			chainOf[step] = cid
		end
	end
	return {
		registry = registry,
		hooks = hooks,
		holdback = holdback or Tuning.HIT_HOLDBACK,
		fighters = {},
		tracks = {},
		readyAt = {},
		feintReadyAt = {},
		dashReadyAt = {},
		chainOf = chainOf,
		queue = HitQueue.new(),
		lastStep = 0,
	}
end

-- Live tuning: new casts use the new registry; casts in flight keep the def they captured.
function CombatCore.swapRegistry(w: World, registry: MoveRegistry.Registry)
	w.registry = registry
end

function CombatCore.addFighter(w: World, id: string, maxPosture: number?): Fighter
	local f = StateCore.new(id, maxPosture)
	w.fighters[id] = f
	w.tracks[id] = M1Chain.newTrack()
	w.readyAt[id] = {}
	return f
end

function CombatCore.removeFighter(w: World, id: string)
	HitQueue.dropAttacker(w.queue, id)
	w.fighters[id] = nil
	w.tracks[id] = nil
	w.readyAt[id] = nil
	w.feintReadyAt[id] = nil
	w.dashReadyAt[id] = nil
end

function CombatCore.kill(w: World, id: string, now: number)
	local f = w.fighters[id]
	if f then
		StateCore.kill(f, now)
		HitQueue.dropAttacker(w.queue, id)
	end
end

local function begin(w: World, f: Fighter, def: MoveDef, castAt: number, now: number, seq: number?): Types.CastPlan
	local plan = Timeline.plan(def, castAt, 1, w.hooks.oneWay(f))
	StateCore.startMove(f, def, plan, now, seq)
	return plan
end

-- Skills and heavies. Returns (ok, reason). Reasons are for logs and NPC brains, never shown to players.
function CombatCore.tryStartMove(w: World, id: string, moveId: string, now: number, seq: number?): (boolean, string)
	local f = w.fighters[id]
	if not f then return false, "no fighter" end
	local def = w.registry.set.moves[moveId]
	if not def then return false, "unknown move" end
	if w.registry.disabled[moveId] then return false, "disabled" end
	if w.chainOf[moveId] then return false, "chain step (use tryM1)" end
	local kind: Types.ActionKind = if (def.tier or 1) >= 2 then "Heavy" else "Skill"
	if not StateCore.canDo(f, kind, now) then return false, "state" end
	local ready = w.readyAt[id][moveId] or 0
	if now < ready - (1 - Tuning.COOLDOWN_TOLERANCE) * def.cooldown then return false, "cooldown" end
	begin(w, f, def, now, now, seq)
	w.readyAt[id][moveId] = now + def.cooldown
	return true, "ok"
end

function CombatCore.tryM1(w: World, id: string, chainId: string, now: number, seq: number?): (boolean, string)
	local f = w.fighters[id]
	if not f then return false, "no fighter" end
	local chain = w.registry.set.chains[chainId]
	if not chain then return false, "unknown chain" end
	if w.registry.disabled[`chain:{chainId}`] then return false, "disabled" end
	if not StateCore.canDo(f, "M1", now) then return false, "state" end
	local step, startAt, finisher = M1Chain.tryStep(w.tracks[id], chain, now)
	if not step or not startAt then return false, "pacing" end
	local moveId = chain.steps[step]
	local def = w.registry.set.moves[moveId]
	local plan = begin(w, f, def, startAt, now, seq)
	if finisher then
		M1Chain.lockUntil(w.tracks[id], plan.recoveryEnd.whiff + chain.finisherCooldown)
	end
	return true, moveId
end

function CombatCore.tryFeint(w: World, id: string, now: number): boolean
	local f = w.fighters[id]
	if not f or not StateCore.canDo(f, "Feint", now) then return false end
	if now < (w.feintReadyAt[id] or 0) then return false end
	StateCore.cancel(f, now, Tuning.FEINT_ENDLAG)
	w.feintReadyAt[id] = now + Tuning.FEINT_COOLDOWN
	M1Chain.reset(w.tracks[id])
	return true
end

function CombatCore.tryParry(w: World, id: string, now: number): boolean
	local f = w.fighters[id]
	if not f or not StateCore.canDo(f, "Parry", now) then return false end
	if not Guard.pressParry(f.guard, now, w.hooks.rtt(f)) then return false end
	StateCore.startParry(f, now, Tuning.PARRY_WINDOW)
	return true
end

function CombatCore.setBlock(w: World, id: string, held: boolean, now: number)
	local f = w.fighters[id]
	if f then
		StateCore.setBlock(f, held, now)
	end
end

function CombatCore.tryDash(w: World, id: string, now: number): boolean
	local f = w.fighters[id]
	if not f or not StateCore.canDo(f, "Dash", now) then return false end
	if now < (w.dashReadyAt[id] or 0) then return false end
	StateCore.startDash(f, now, Tuning.ROLL_DURATION, Tuning.ROLL_IFRAMES)
	w.dashReadyAt[id] = now + Tuning.DASH_COOLDOWN
	M1Chain.reset(w.tracks[id])
	return true
end

-- Call once per server frame (Heartbeat). Returns every resolved hit, clash and cancel in order.
function CombatCore.step(w: World, now: number): { HitRecord }
	local dt = if w.lastStep > 0 then math.max(0, now - w.lastStep) else 0
	w.lastStep = now

	-- 1. Expire states, regenerate posture, query every hit whose time has come.
	for id, f in w.fighters do
		StateCore.tick(f, now)
		Guard.regen(f.guard, now, dt, f.state == "Blocking" or f.state == "Blockstun")
		local mv = f.move
		if mv then
			local plan = mv.plan
			while mv.nextHit <= #plan.hitTimes and plan.hitTimes[mv.nextHit] <= now do
				local i = mv.nextHit
				local at = plan.hitTimes[i]
				for _, vid in w.hooks.targets(f, mv.def, i, at) do
					if vid ~= id and w.fighters[vid] then
						HitQueue.push(w.queue, {
							id = `{id}:{mv.seq}:{i}:{vid}`,
							attacker = id, victim = vid, at = at, tier = mv.def.tier or 1,
							token = plan.token, seq = mv.seq, moveId = mv.def.id, hitIndex = i, def = mv.def,
						})
					end
				end
				mv.nextHit += 1
			end
		end
	end

	-- 2. Resolve hits older than the hold-back as one sorted batch.
	local drained = HitQueue.drain(w.queue, now - w.holdback, function(it: HitQueue.Queued): boolean
		local a = w.fighters[it.attacker]
		return a ~= nil and w.fighters[it.victim] ~= nil and StateCore.hitLive(a, it.token, it.at)
	end, function(it: HitQueue.Queued): boolean
		local v = w.fighters[it.victim]
		local a = w.fighters[it.attacker]
		local probe: Resolve.HitContext = {
			at = it.at, attacker = a, victim = v, def = it.def, hitIndex = it.hitIndex, token = it.token, front = true,
		}
		local absorbs = Priority.absorb(Resolve.victimArmorAt(v, it.at), Resolve.buildHit(probe, 1))
		return absorbs
	end)

	-- exchange flag: did the victim's own hit meet this one inside the clash window?
	local function exchangeOf(it: HitQueue.Queued): ("trade" | "won")?
		for _, o in drained do
			local m = o.item
			if m.attacker == it.victim and m.victim == it.attacker
				and math.abs(m.at - it.at) <= Priority.CLASH_WINDOW + 1e-6 then
				return if o.verdict == "Proceed" then "trade" elseif o.verdict == "Cancel" then "won" else nil
			end
		end
		return nil
	end

	local out: { HitRecord } = {}
	for _, d in drained do
		local it = d.item
		local a, v = w.fighters[it.attacker], w.fighters[it.victim]
		if d.verdict == "Proceed" then
			local ctx: Resolve.HitContext = {
				at = it.at, attacker = a, victim = v, def = it.def, hitIndex = it.hitIndex,
				token = it.token, front = w.hooks.front(a, v, it.at), exchange = exchangeOf(it),
			}
			local res = Resolve.applyHit(ctx)
			Resolve.commit(ctx, res)
			if res.victimStun then M1Chain.reset(w.tracks[v.id]) end
			if res.attackerStun then M1Chain.reset(w.tracks[a.id]) end
			table.insert(out, { item = it, verdict = d.verdict, ctx = ctx, res = res })
		elseif d.verdict == "Clash" then
			StateCore.interrupt(a, "Hitstun", Tuning.CLASH_REBOUND, it.at) -- same rebound for both sides
			M1Chain.reset(w.tracks[a.id])
			table.insert(out, { item = it, verdict = d.verdict })
		else
			table.insert(out, { item = it, verdict = d.verdict })
		end
	end
	return out
end

return CombatCore
