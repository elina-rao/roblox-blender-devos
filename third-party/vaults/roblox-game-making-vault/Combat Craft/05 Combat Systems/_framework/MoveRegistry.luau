--!strict
-- MoveRegistry.luau  ->  ReplicatedStorage/Shared/Combat/MoveRegistry.luau
-- Pure: validate -> deep-freeze -> publish. Runs under Lune in CI and at server boot.
-- Adapted from MoveValidator (Validating Move Data at Startup) and DeepFreeze (Move Data Schema), plus the
-- framework's game rules: 11 f hit floor, feint lockout, heavy punish limit, true-combo (with hitstun decay
-- after N starter hits) and trap-or-gap chains.
local Types = require("./Types")
local Tuning = require("./Tuning")

type MoveDef = Types.MoveDef
type ChainDef = Types.ChainDef
type MoveSet = Types.MoveSet

local SCHEMA = 1
local EPS = 1e-6

local TAGS: { [string]: boolean } = {
	Melee = true, Projectile = true, Parryable = true, Feintable = true, Unblockable = true,
	GuardBreak = true, HyperArmor = true, HitsAirborne = true, Grab = true,
}

-- Sanity ranges (rule of thumb from Validating Move Data at Startup).
local RANGES: { [string]: { number } } = {
	startup = { 0.05, 1.5 }, recovery = { 0, 2.5 }, cooldown = { 0, 120 }, maxRange = { 0, 200 },
	speed = { 0.25, 3 }, damage = { 0, 60 }, posture = { 0, 100 }, hitstun = { 0, 3 }, blockstun = { 0, 2 },
}

local MoveRegistry = {}
MoveRegistry.SCHEMA = SCHEMA

-- table.freeze is shallow and errors on an already-frozen table, so walk and skip frozen ones.
function MoveRegistry.deepFreeze<T>(t: T): T
	if type(t) == "table" and not table.isfrozen(t :: any) then
		for _, v in t :: any do
			MoveRegistry.deepFreeze(v)
		end
		table.freeze(t :: any)
	end
	return t
end

local function finite(x: number): boolean
	return type(x) == "number" and x == x and x > -math.huge and x < math.huge
end

-- Returns sorted "id: message" strings and the set of ids (moves and "chain:<id>") that failed.
-- starterHits: landed hits before M1 1 that the chain must survive (default Tuning.CHAIN_STARTER_HITS = 1).
function MoveRegistry.validate(set: MoveSet, starterHits: number?): ({ string }, { [string]: boolean })
	local errs: { string } = {}
	local badIds: { [string]: boolean } = {}
	local function bad(id: string, msg: string)
		table.insert(errs, `{id}: {msg}`)
		badIds[id] = true
	end
	local function range(id: string, field: string, key: string, v: number)
		local r = RANGES[key]
		if not finite(v) then
			bad(id, `{field} is not a finite number`)
		elseif r and (v < r[1] or v > r[2]) then
			bad(id, `{field}={v} outside [{r[1]}, {r[2]}]`)
		end
	end

	local moves = set.moves
	for key, m in moves do
		local id = m.id
		if key ~= id then bad(key, `key does not match id {id}`) end
		if m.schema ~= SCHEMA then bad(id, `schema {m.schema}, expected {SCHEMA}`) end
		if not string.match(m.anim.id, "^rbxassetid://%d+$") then bad(id, "anim.id must be rbxassetid://<digits>") end
		range(id, "anim.speed", "speed", m.anim.speed)
		range(id, "startup", "startup", m.startup)
		range(id, "recovery.hit", "recovery", m.recovery.hit)
		range(id, "recovery.block", "recovery", m.recovery.block)
		range(id, "recovery.whiff", "recovery", m.recovery.whiff)
		range(id, "cooldown", "cooldown", m.cooldown)
		range(id, "maxRange", "maxRange", m.maxRange)

		local tier = m.tier or 1
		if not (tier == 1 or tier == 2 or tier == 3 or tier == 4) then bad(id, `tier {tier} must be 1-4`) end

		local tagSet: { [string]: boolean } = {}
		for _, tag in m.tags do
			if not TAGS[tag] then bad(id, `unknown tag {tag}`) end
			tagSet[tag] = true
		end
		if tagSet.Unblockable and tagSet.GuardBreak then bad(id, "Unblockable and GuardBreak together (pick one)") end
		if #m.hits == 0 and not tagSet.Grab then bad(id, "no hits") end

		local last = -math.huge
		local markers: { [string]: boolean } = {}
		for i, h in m.hits do
			local where = `hits[{i}]`
			if h.at < last then bad(id, `{where} not sorted by time`) end
			last = h.at
			if markers[h.marker] then bad(id, `{where} duplicate marker {h.marker}`) end
			markers[h.marker] = true
			range(id, `{where}.damage`, "damage", h.damage)
			range(id, `{where}.posture`, "posture", h.posture)
			range(id, `{where}.hitstun`, "hitstun", h.hitstun)
			range(id, `{where}.blockstun`, "blockstun", h.blockstun)
			if h.shape.kind == "Box" then
				local s = h.shape.size
				if not (s.x > 0 and s.y > 0 and s.z > 0) then bad(id, `{where} box size must be positive`) end
			elseif h.shape.radius <= 0 then
				bad(id, `{where} sphere radius must be positive`)
			end
		end
		if #m.hits > 0 then
			if math.abs(m.hits[1].at - m.startup) > EPS then
				bad(id, `first hit at {m.hits[1].at} but startup is {m.startup}`)
			end
			-- framework rule: no hit earlier than the 11 f floor (Combat Balancing Numbers). The hit lands on the
			-- first 60 fps frame at or after startup / speed, so 0.18 s is f11 and 10/60 s is f10.
			local hitFrame = math.ceil(m.startup / m.anim.speed / Tuning.FRAME - EPS)
			if hitFrame * Tuning.FRAME < Tuning.MIN_HIT_FRAME - EPS then
				bad(id, `startup {m.startup} hits on f{hitFrame}, under the 11 f hit-frame floor`)
			end
			-- framework rule: heavies and above are punishable on block at the last active frame
			local lastHit = m.hits[#m.hits]
			local onBlock = lastHit.blockstun - m.recovery.block
			if tier >= 2 and onBlock > Tuning.PUNISH_LIMIT + EPS then
				bad(id, `tier {tier} is {string.format("%.2f", onBlock)} on block, needs <= {Tuning.PUNISH_LIMIT}`)
			end
		end

		local feint = m.windows.feint
		if tagSet.Feintable and not feint then bad(id, "Feintable without a feint window") end
		if feint and feint.to > m.startup - Tuning.FEINT_LOCKOUT + EPS then
			bad(id, `feint window must close {Tuning.FEINT_LOCKOUT} s before the first hit`)
		end
		for name, w in m.windows :: { [string]: Types.Window } do
			if w.from > w.to then bad(id, `window {name} has from > to`) end
		end
		if tagSet.HyperArmor and not m.windows.armor then bad(id, "HyperArmor without an armor window") end

		for _, c in m.cancels do
			if c.window.from > c.window.to then bad(id, "cancel window from > to") end
			for _, target in c.into do
				if not moves[target] then bad(id, `cancels into unknown move {target}`) end
			end
		end
	end

	-- Chains: true-combo rule and trap-or-gap rule (M1 Combo System, Frame Advantage and Pressure in Roblox Combat).
	-- True combo uses DECAYED hitstun: the link's hit finds `starterHits` + every earlier chain hit already in the
	-- combo, exactly as Resolve applies it (Combo Scaling Resets and Air Combos).
	local F, band = Tuning.FASTEST_DEFENDER_M1, Tuning.JITTER_BAND
	local S = starterHits or Tuning.CHAIN_STARTER_HITS
	if not finite(S) or S < 0 then
		bad("validate", `starterHits {S} must be a number >= 0`)
		S = Tuning.CHAIN_STARTER_HITS
	end
	for key, c in set.chains do
		local prior = S -- landed hits before the current step's first hit
		local cid = `chain:{key}`
		if #c.steps < 2 then bad(cid, "needs at least 2 steps") end
		if #c.minGap ~= #c.steps - 1 then bad(cid, `needs {#c.steps - 1} minGap entries, has {#c.minGap}`) end
		for n = 1, #c.steps - 1 do
			local a, b = moves[c.steps[n]], moves[c.steps[n + 1]]
			local gapStart = c.minGap[n]
			if not a or not b then
				bad(cid, `step {n} or {n + 1} is not a move`)
				continue
			end
			local before = prior
			prior += #a.hits
			if not finite(gapStart) or gapStart <= 0 then
				bad(cid, `minGap[{n}] must be a positive number`)
				continue
			end
			local hitA, hitB = a.hits[#a.hits], b.hits[1]
			if not hitA or not hitB then continue end
			local nextHit = gapStart - hitA.at + hitB.at -- time from hit n to hit n+1
			local priorAtA = before + #a.hits - 1 -- hits already in the combo when hitA lands
			local stun = hitA.hitstun * math.max(Tuning.HITSTUN_FLOOR, Tuning.HITSTUN_DECAY ^ priorAtA)
			if stun < nextHit + Tuning.TRUE_COMBO_MARGIN - EPS then
				bad(cid, string.format("link %d: hitstun %.2f x %.2f^%d = %.3f < %.3f + %.2f after %d starter hit(s) (not a true combo)",
					n, hitA.hitstun, Tuning.HITSTUN_DECAY, priorAtA, stun, nextHit, Tuning.TRUE_COMBO_MARGIN, S))
			end
			local gapOnBlock = nextHit - hitA.blockstun
			if gapOnBlock > F - band + EPS and gapOnBlock < F + band - EPS then
				bad(cid, `link {n}: blocked gap {string.format("%.2f", gapOnBlock)} in the jitter band around {F}`)
			end
		end
	end

	table.sort(errs)
	return errs, badIds
end

export type Registry = {
	set: MoveSet, -- deep-frozen
	disabled: { [string]: boolean }, -- move ids and chain ids the runner must refuse
	errors: { string },
	version: number,
}

local version = 0

-- strict = true (Studio, CI): any error throws. strict = false (live): broken moves are disabled,
-- chains that use a disabled move are disabled, everything else stays playable.
function MoveRegistry.build(raw: MoveSet, strict: boolean, starterHits: number?): Registry
	local errs, badIds = MoveRegistry.validate(raw, starterHits)
	if strict and #errs > 0 then
		error("move data invalid:\n" .. table.concat(errs, "\n"), 2)
	end
	local disabled: { [string]: boolean } = {}
	for id in badIds do
		disabled[id] = true
	end
	for key, c in raw.chains do
		for _, step in c.steps do
			if disabled[step] then
				disabled[`chain:{key}`] = true
			end
		end
	end
	version += 1
	return { set = MoveRegistry.deepFreeze(raw), disabled = disabled, errors = errs, version = version }
end

return MoveRegistry
