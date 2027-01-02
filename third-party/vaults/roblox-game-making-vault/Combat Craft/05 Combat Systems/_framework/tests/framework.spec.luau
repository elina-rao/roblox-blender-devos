--!strict
-- tests/framework.spec.luau   run from the _framework folder:  lune run tests/framework.spec.luau
-- Pure tests for the Starter Combat Framework core. No Roblox APIs.
local Types = require("../Types")
local Tuning = require("../Tuning")
local MoveData = require("../MoveData")
local MoveRegistry = require("../MoveRegistry")
local Timeline = require("../Timeline")
local StateCore = require("../StateCore")
local Guard = require("../Guard")
local Priority = require("../Priority")
local Resolve = require("../Resolve")
local HitQueue = require("../HitQueue")
local M1Chain = require("../M1Chain")
local CombatCore = require("../CombatCore")

local passed, failed = 0, 0
local function test(name: string, fn: () -> ())
	local ok, err = pcall(fn)
	if ok then
		passed += 1
		print(`PASS {name}`)
	else
		failed += 1
		print(`FAIL {name}: {err}`)
	end
end
local function eq(got: any, want: any, what: string)
	if got ~= want then
		error(`{what}: want {tostring(want)}, got {tostring(got)}`, 2)
	end
end
local function near(got: number, want: number, what: string, tol: number?)
	if math.abs(got - want) > (tol or 1e-6) then
		error(`{what}: want {want}, got {got}`, 2)
	end
end
local function deepCopy<T>(t: T): T
	if type(t) ~= "table" then return t end
	local out = {}
	for k, v in t :: any do out[k] = deepCopy(v) end
	return out :: any
end
-- xorshift32 (same numbers under Lune and Roblox), from Automated Combat Tests
local function rng(seed: number): () -> number
	local x = seed % 4294967296
	if x == 0 then x = 2463534242 end
	return function(): number
		x = bit32.bxor(x, bit32.lshift(x, 13))
		x = bit32.bxor(x, bit32.rshift(x, 17))
		x = bit32.bxor(x, bit32.lshift(x, 5))
		return x / 4294967296
	end
end

local FRAME = 1 / 60
local REG = MoveRegistry.build(deepCopy(MoveData), true)

-- A world where everyone is in range and facing each other unless a test says otherwise.
type Opts = { behind: { [string]: boolean }?, outOfRange: { [string]: boolean }?, rtt: number? }
local function world(ids: { string }, opts: Opts?, holdback: number?): CombatCore.World
	local o: Opts = opts or {}
	local w: CombatCore.World
	w = CombatCore.newWorld(REG, {
		targets = function(attacker, _def, _i, _at)
			local out = {}
			for id in w.fighters do
				if id ~= attacker.id and not (o.outOfRange and o.outOfRange[id]) then
					table.insert(out, id)
				end
			end
			table.sort(out)
			return out
		end,
		front = function(_a, v, _at)
			return not (o.behind and o.behind[v.id])
		end,
		oneWay = function() return 0 end,
		rtt = function() return o.rtt or 0 end,
	}, holdback)
	for _, id in ids do
		CombatCore.addFighter(w, id)
	end
	return w
end
-- Run the server loop at 60 Hz from t0 to t1, collecting hit records.
local function run(w: CombatCore.World, t0: number, t1: number, each: ((now: number) -> ())?): { CombatCore.HitRecord }
	local all = {}
	local now = t0
	while now <= t1 + 1e-9 do
		if each then each(now) end
		for _, r in CombatCore.step(w, now) do table.insert(all, r) end
		now += FRAME
	end
	return all
end
local function outcomes(records: { CombatCore.HitRecord }): string
	local parts = {}
	for _, r in records do
		table.insert(parts, if r.res then r.res.outcome else r.verdict)
	end
	return table.concat(parts, ",")
end

----------------------------------------------------------------------------------------------
-- 1. Move data
----------------------------------------------------------------------------------------------
test("sample move data passes every rule", function()
	local errs = MoveRegistry.validate(MoveData)
	eq(#errs, 0, table.concat(errs, " | "))
end)

test("validator catches six injected bugs", function()
	local b = deepCopy(MoveData)
	b.moves.fist_m1_1.startup = 0.20 -- re-timed without moving the hit
	b.moves.fist_m1_2.hits[1].damage = 0 / 0 -- NaN
	b.moves.fist_heavy.recovery.block = 0.40 -- heavy only -0.15 on block
	b.moves.fist_heavy.windows.feint = { from = 0, to = 0.35 } -- feint open 0.15 s before the hit
	b.moves.fist_m1_1.hits[1].blockstun = 0.12 -- blocked gap 0.30 - 0.12 = 0.18: centre of the jitter band
	b.moves.fist_m1_3.hits[1].hitstun = 0.50 -- no longer combos into the finisher
	local errs = MoveRegistry.validate(b)
	eq(#errs, 6, table.concat(errs, " | "))
end)

test("hit-frame floor rejects a 10 f M1", function()
	local b = deepCopy(MoveData)
	b.moves.fist_m1_1.startup = 10 / 60
	b.moves.fist_m1_1.hits[1].at = 10 / 60
	local errs = MoveRegistry.validate(b)
	assert(#errs >= 1 and string.find(table.concat(errs), "hit-frame floor", 1, true) ~= nil, table.concat(errs, " | "))
end)

test("live build disables only the broken move and its chain", function()
	local b = deepCopy(MoveData)
	b.moves.fist_m1_2.hits[1].damage = 0 / 0
	local r = MoveRegistry.build(b, false)
	eq(r.disabled.fist_m1_2, true, "broken move disabled")
	eq(r.disabled["chain:fist_m1"], true, "its chain disabled")
	eq(r.disabled.fist_heavy, nil, "heavy still playable")
	local ok = pcall(function() MoveRegistry.build(deepCopy(b), true) end)
	eq(ok, false, "strict build throws")
end)

test("registry is deep-frozen", function()
	local ok = pcall(function() (REG.set.moves.fist_heavy.hits[1] :: any).damage = 99 end)
	eq(ok, false, "write to nested move data should error")
end)

----------------------------------------------------------------------------------------------
-- 2. Timeline
----------------------------------------------------------------------------------------------
test("timeline: speed, capped lead, recovery per outcome, feint close", function()
	local heavy = REG.set.moves.fist_heavy
	local p = Timeline.plan(heavy, 10, 1, 0.2) -- 200 ms one-way: lead capped at 0.06
	near(p.lead, Tuning.ATTACKER_LEAD_CAP, "lead cap")
	near(p.hitTimes[1], 10.49, "hit time = cast + 0.55 - 0.06")
	near(p.recoveryEnd.block, 10.49 + FRAME + 0.55, "block recovery from end of active")
	near(p.feintCloseAt :: number, 10.24, "feint closes 0.25 s before the server hit")
	local fast = Timeline.plan(heavy, 10, 1.25, 0)
	near(fast.hitTimes[1], 10.44, "1.25x speed divides data times")
	eq(Timeline.phaseAt(p, "whiff", 10.48), "Startup", "phase before hit")
	eq(Timeline.phaseAt(p, "whiff", 10.49), "Active", "phase at hit")
	eq(Timeline.phaseAt(p, "whiff", 10.55), "Recovery", "phase after hit")
	eq(Timeline.phaseAt(p, "whiff", 20), nil, "done")
	eq(Timeline.canFeint(p, 10.24), true, "feint at the close edge")
	eq(Timeline.canFeint(p, 10.25), false, "feint after close")
end)

----------------------------------------------------------------------------------------------
-- 3. StateCore
----------------------------------------------------------------------------------------------
test("interrupt never shortens a longer stun (sketch bug fixed)", function()
	local f = StateCore.new("a")
	StateCore.interrupt(f, "GuardBroken", 1.0, 10)
	StateCore.interrupt(f, "Hitstun", 0.3, 10.1)
	near(f.stateUntil, 11.0, "state deadline is the merged stun")
	eq(StateCore.canDo(f, "M1", 10.9), false, "still stunned at 10.9")
	eq(StateCore.canDo(f, "M1", 11.0), true, "free at 11.0")
end)

test("token: interrupt voids pending hits, a voluntary next cast does not", function()
	local f = StateCore.new("a")
	local def = REG.set.moves.fist_heavy
	local t1 = StateCore.startMove(f, def, Timeline.plan(def, 0), 0)
	StateCore.interrupt(f, "Hitstun", 0.3, 0.2)
	eq(StateCore.hitLive(f, t1, 0.55), false, "hit after the interrupt is void")
	local g = StateCore.new("b")
	local m1 = REG.set.moves.fist_m1_1
	local k1 = StateCore.startMove(g, m1, Timeline.plan(m1, 0), 0)
	StateCore.startMove(g, m1, Timeline.plan(m1, 0.2), 0.2) -- chained into the next step
	eq(StateCore.hitLive(g, k1, 0.18), true, "earlier hit still lands")
end)

test("dead never acts; blocking resumes after blockstun", function()
	local f = StateCore.new("a")
	StateCore.setBlock(f, true, 0)
	eq(f.state, "Blocking", "blocking")
	StateCore.interrupt(f, "Blockstun", 0.2, 1)
	StateCore.tick(f, 1.25)
	eq(f.state, "Blocking", "back to blocking while held")
	StateCore.kill(f, 2)
	eq(StateCore.canDo(f, "Parry", 3), false, "dead cannot parry")
end)

----------------------------------------------------------------------------------------------
-- 4. Guard
----------------------------------------------------------------------------------------------
test("parry grace = 0.05 + RTT/2, capped at 0.10", function()
	near(Guard.graceFor(0), 0.05, "0 ms")
	near(Guard.graceFor(0.08), 0.09, "80 ms RTT")
	near(Guard.graceFor(0.30), 0.10, "300 ms RTT capped")
	near(Guard.graceFor(0 / 0), 0.05, "NaN treated as 0")
end)

test("whiff cooldown 1.0 s, refund and 0.35 s auto-parry on success", function()
	local g = Guard.new()
	eq(Guard.pressParry(g, 0, 0), true, "first press")
	eq(Guard.pressParry(g, 0.5, 0), false, "whiffed: still on cooldown at 0.5")
	eq(Guard.pressParry(g, 1.0, 0), true, "ready at 1.0")
	Guard.onParried(g, 1.1)
	near(g.parryReadyAt, 1.1, "refunded")
	near(g.parryUntil, 1.45, "auto-parry until success + 0.35")
end)

test("posture regen waits 1.2 s and pauses while blocking", function()
	local g = Guard.new()
	Guard.setPosture(g, 50, 0)
	Guard.regen(g, 1.0, 1.0, false)
	eq(g.posture, 50, "no regen before the delay")
	Guard.regen(g, 1.3, 0.1, true)
	eq(g.posture, 50, "no regen while blocking")
	Guard.regen(g, 1.3, 1.0, false)
	near(g.posture, 35, "15 per second")
end)

----------------------------------------------------------------------------------------------
-- 5. Priority (re-run of the boundary and order rules after the adaptation)
----------------------------------------------------------------------------------------------
test("priority: window edge, armor over tier, order independence", function()
	local a, b = Priority.exchange({ at = 1, tier = 1, absorbs = false }, { at = 1.05, tier = 2, absorbs = false })
	eq(`{a}/{b}`, "Cancel/Proceed", "window edge inclusive")
	a, b = Priority.exchange({ at = 1, tier = 2, absorbs = true }, { at = 1, tier = 3, absorbs = false })
	eq(`{a}/{b}`, "Proceed/Proceed", "armor beats higher tier")
	local evs: { Types.Event } = {
		{ id = "A:1:1:B", attacker = "A", victim = "B", at = 1.00, tier = 1, victimAbsorbs = false },
		{ id = "B:1:1:A", attacker = "B", victim = "A", at = 1.02, tier = 1, victimAbsorbs = false },
		{ id = "C:1:1:D", attacker = "C", victim = "D", at = 1.00, tier = 2, victimAbsorbs = false },
		{ id = "D:1:1:C", attacker = "D", victim = "C", at = 1.01, tier = 2, victimAbsorbs = false },
		{ id = "E:1:1:F", attacker = "E", victim = "F", at = 1.00, tier = 1, victimAbsorbs = false },
		{ id = "F:1:1:E", attacker = "F", victim = "E", at = 1.10, tier = 3, victimAbsorbs = false },
	}
	local ref = Priority.resolveStep(evs)
	local r = rng(7)
	for _ = 1, 200 do
		local sh = table.clone(evs)
		for i = #sh, 2, -1 do
			local j = math.floor(r() * i) + 1
			sh[i], sh[j] = sh[j], sh[i]
		end
		local v = Priority.resolveStep(sh)
		for id, verdict in ref do
			eq(v[id], verdict, `shuffled verdict for {id}`)
		end
	end
	eq(ref["A:1:1:B"], "Proceed", "lights trade")
	eq(ref["C:1:1:D"], "Clash", "heavies clash")
	eq(ref["F:1:1:E"], "Cancel", "F stunned 0.1 s earlier")
end)

----------------------------------------------------------------------------------------------
-- 6. M1 chain pacing
----------------------------------------------------------------------------------------------
test("M1 chain: bank pushes early presses, reset after 1.2 s, finisher lock", function()
	local chain = REG.set.chains.fist_m1
	local tr = M1Chain.newTrack()
	local s1, at1 = M1Chain.tryStep(tr, chain, 0)
	eq(s1, 1, "step 1")
	near(at1 :: number, 0, "starts now")
	local s2, at2 = M1Chain.tryStep(tr, chain, 0.1) -- 0.2 early: inside the 0.25 bank
	eq(s2, 2, "step 2 accepted")
	near(at2 :: number, 0.30, "pushed to minGap")
	local s3 = M1Chain.tryStep(tr, chain, 0.31) -- 0.29 early: refused
	eq(s3, nil, "too early")
	local s4 = M1Chain.tryStep(tr, chain, 2.0) -- > 1.2 s since the last press
	eq(s4, 1, "reset to step 1")
end)

----------------------------------------------------------------------------------------------
-- 7. The whole loop (CombatCore): one M1 chain, block, parry, feint, trades, clashes
----------------------------------------------------------------------------------------------
-- Presses M1 on the earliest frame the chain allows (like a perfect player with the client buffer).
local function mashChain(w: CombatCore.World, id: string): (now: number) -> ()
	local presses = 0
	return function(now: number)
		if presses < 4 and CombatCore.tryM1(w, id, "fist_m1", now) then
			presses += 1
		end
	end
end

test("4-hit chain on an idle dummy is a true combo with x0.92 scaling", function()
	local w = world({ "A", "D" })
	local press = mashChain(w, "A")
	local hits: { CombatCore.HitRecord } = {}
	local gaps = 0
	local now = 1
	while now <= 3 do
		press(now)
		for _, r in CombatCore.step(w, now) do
			if r.res then table.insert(hits, r) end
		end
		if #hits >= 1 and #hits < 4 and StateCore.canDo(w.fighters.D, "M1", now) then
			gaps += 1 -- the true-combo checker: the victim must never be free inside the string
		end
		now += FRAME
	end
	eq(#hits, 4, "four hits landed")
	eq(outcomes(hits), "Hit,Hit,Hit,Hit", "all clean hits")
	near(hits[2].item.at - hits[1].item.at, 0.30, "link gap", 1e-6)
	near(hits[4].item.at - hits[3].item.at, 0.46, "finisher gap", 1e-6)
	near((hits[2].res :: Types.Resolution).damage, 2.5 * 0.92, "2nd hit scaled")
	near((hits[4].res :: Types.Resolution).damage, 4 * 0.92 ^ 3, "finisher scaled")
	eq(gaps, 0, "victim never free between hit 1 and the finisher")
end)

test("blocked chain: links 1-3 are traps, the finisher link is a real gap", function()
	local w = world({ "A", "D" })
	CombatCore.setBlock(w, "D", true, 0)
	local recs = run(w, 1, 3, mashChain(w, "A"))
	eq(outcomes(recs), "Blocked,Blocked,Blocked,Blocked", "all blocked")
	near(w.fighters.D.guard.posture, 45, "posture 3 x 10 + finisher 15 (no regen while blocking)", 1e-6)
	local t = {}
	for _, r in recs do table.insert(t, r.item.at) end
	local trap, gap = t[2] - t[1] - 0.20, t[4] - t[3] - 0.20
	near(trap, 0.10, "link 1 gap on block", 1e-6)
	near(gap, 0.26, "finisher gap on block", 1e-6)
	assert(trap <= Tuning.FASTEST_DEFENDER_M1 - Tuning.JITTER_BAND + 1e-6, "trap is clear of the jitter band")
	assert(gap >= Tuning.FASTEST_DEFENDER_M1 + Tuning.JITTER_BAND - 1e-6, "gap is clear of the jitter band")
end)

test("defender M1 in the finisher gap beats the finisher; mashing in a trap gap loses", function()
	-- Defender blocks, releases and presses M1 the moment it is free after blockstun.
	local function scenario(afterHit: number): string
		local w = world({ "A", "D" })
		CombatCore.setBlock(w, "D", true, 0)
		local press = mashChain(w, "A")
		local seen = 0
		local mashed = false
		local log = {}
		local now = 1
		while now <= 3 do
			press(now)
			if seen == afterHit and not mashed then
				local d = w.fighters.D
				if StateCore.canDo(d, "M1", now) or (d.state == "Blocking" and d.stunUntil <= now) then
					CombatCore.setBlock(w, "D", false, now)
					mashed = CombatCore.tryM1(w, "D", "fist_m1", now)
				end
			end
			for _, r in CombatCore.step(w, now) do
				if r.item.attacker == "A" then seen += 1 end
				table.insert(log, `{r.item.attacker}>{if r.res then r.res.outcome else r.verdict}`)
			end
			now += FRAME
		end
		return table.concat(log, ",")
	end
	local gapLog = scenario(3) -- free after hit 3: 0.26 s gap vs a 0.18 s M1
	assert(string.find(gapLog, "D>CounterHit") ~= nil, "defender's M1 counter-hits the finisher startup: " .. gapLog)
	local trapLog = scenario(1) -- free after hit 1: only 0.10 s before hit 2
	assert(string.find(trapLog, "A>CounterHit") ~= nil, "attacker's hit 2 counter-hits the mash: " .. trapLog)
end)

test("parry: heavy parried inside the window, attacker stunned 0.40 s, cooldown refunded", function()
	local w = world({ "A", "D" })
	CombatCore.tryStartMove(w, "A", "fist_heavy", 1) -- hit at 1.55
	local recs = run(w, 1, 2.5, function(now)
		if math.abs(now - 1.45) < FRAME / 2 then
			eq(CombatCore.tryParry(w, "D", now), true, "parry accepted")
		end
	end)
	eq(outcomes(recs), "Parried", "parried")
	local a = w.fighters.A
	near(a.stunUntil, 1.55 + Tuning.PARRY_ATTACKER_STUN, "attacker parry stun from the hit time")
	near(w.fighters.D.guard.parryReadyAt, 1.55, "whiff cooldown refunded at the parry")
end)

test("parry pressed too early whiffs; window = 0.20 + grace", function()
	local w = world({ "A", "D" }, { rtt = 0.08 }) -- grace 0.09, window ends press + 0.29
	CombatCore.tryStartMove(w, "A", "fist_heavy", 1)
	local recs = run(w, 1, 2.5, function(now)
		if math.abs(now - 1.25) < FRAME / 2 then CombatCore.tryParry(w, "D", now) end -- open until 1.54, hit at 1.55
	end)
	eq(outcomes(recs), "Hit", "hit lands 0.01 s after the window closed")
end)

test("counter-hit: M1 into a heavy's startup cancels the heavy", function()
	local w = world({ "A", "B" })
	CombatCore.tryStartMove(w, "B", "fist_heavy", 1) -- B's hit would be at 1.55
	local recs = run(w, 1, 2.5, function(now)
		if math.abs(now - 1.10) < FRAME / 2 then CombatCore.tryM1(w, "A", "fist_m1", now) end -- A hits at 1.28
	end)
	eq(outcomes(recs), "CounterHit", "only A's hit resolves")
	near((recs[1].res :: Types.Resolution).damage, 2.5 * 1.1, "counter x1.1")
	near(w.fighters.B.stunUntil, recs[1].item.at + 0.45 + Tuning.COUNTER_HITSTUN_BONUS, "hitstun + 0.05")
end)

test("feint before the lockout removes the hit; after it, refused", function()
	local w = world({ "A", "D" })
	CombatCore.tryStartMove(w, "A", "fist_heavy", 1)
	eq(CombatCore.tryFeint(w, "A", 1.20), true, "feint at 0.20 s into the cast")
	local recs = run(w, 1, 2.5)
	eq(#recs, 0, "no hit after a feint")
	local w2 = world({ "A", "D" })
	CombatCore.tryStartMove(w2, "A", "fist_heavy", 1)
	eq(CombatCore.tryFeint(w2, "A", 1.35), false, "0.35 s: inside the 0.25 s lockout (closes at 0.30)")
end)

test("simultaneous M1s trade; simultaneous heavies clash; heavy beats light", function()
	local w = world({ "A", "B" })
	CombatCore.tryM1(w, "A", "fist_m1", 1)
	CombatCore.tryM1(w, "B", "fist_m1", 1.02)
	eq(outcomes(run(w, 1, 2)), "Hit,Hit", "lights trade, no counter bonus on either side")

	local w2 = world({ "A", "B" })
	CombatCore.tryStartMove(w2, "A", "fist_heavy", 1)
	CombatCore.tryStartMove(w2, "B", "fist_heavy", 1.03)
	local c = run(w2, 1, 2.5)
	eq(outcomes(c), "Clash,Clash", "heavies clash")
	near(w2.fighters.A.stunUntil, 1.55 + Tuning.CLASH_REBOUND, "A rebound")
	near(w2.fighters.B.stunUntil, 1.58 + Tuning.CLASH_REBOUND, "B rebound (same length)")

	local w3 = world({ "A", "B" })
	CombatCore.tryM1(w3, "A", "fist_m1", 1.35) -- light hits at 1.53
	CombatCore.tryStartMove(w3, "B", "fist_heavy", 1) -- heavy hits at 1.55
	local r3 = run(w3, 1, 2.5)
	local byAttacker = {}
	for _, r in r3 do byAttacker[r.item.attacker] = if r.res then r.res.outcome else r.verdict end
	eq(byAttacker.A, "Cancel", "light cancelled")
	eq(byAttacker.B, "CounterHit", "heavy proceeds")
end)

test("guard break: a blocked hit that fills posture breaks guard for 1.0 s", function()
	local w = world({ "A", "D" })
	CombatCore.setBlock(w, "D", true, 0)
	Guard.setPosture(w.fighters.D.guard, 95, 0)
	CombatCore.tryM1(w, "A", "fist_m1", 1)
	local recs = run(w, 1, 2)
	eq(outcomes(recs), "GuardBreak", "guard broken")
	eq((recs[1].res :: Types.Resolution).moment, "GuardBreak", "moment for the bus")
	near(w.fighters.D.stunUntil, recs[1].item.at + Tuning.GUARD_BREAK_STUN, "1.0 s stun")
	eq(w.fighters.D.guard.posture, 0, "posture reset")
end)

test("block is front-only; a hit from behind lands", function()
	local w = world({ "A", "D" }, { behind = { D = true } })
	CombatCore.setBlock(w, "D", true, 0)
	CombatCore.tryM1(w, "A", "fist_m1", 1)
	eq(outcomes(run(w, 1, 2)), "Hit", "behind the guard")
end)

test("dash i-frames make the hit Invulnerable", function()
	local w = world({ "A", "D" })
	CombatCore.tryStartMove(w, "A", "fist_heavy", 1)
	CombatCore.tryDash(w, "D", 1.30) -- i-frames 1.30-1.60
	eq(outcomes(run(w, 1, 2.5)), "Invulnerable", "rolled through")
end)

test("hold-back 0 gives first-hit-wins instead of a trade (the open decision)", function()
	local w = world({ "A", "B" }, nil, 0)
	CombatCore.tryM1(w, "A", "fist_m1", 1)
	CombatCore.tryM1(w, "B", "fist_m1", 1.02)
	local o = outcomes(run(w, 1, 2))
	eq(o, "CounterHit", "B's hit is lost: " .. o)
end)

----------------------------------------------------------------------------------------------
-- 7b. Hitstun decay: x0.93 per landed hit already in the victim's combo, starters included
----------------------------------------------------------------------------------------------
local FIST_HITSTUN = { 0.45, 0.48, 0.71 }

test("decay: hitstunScale is 0.93^hits with a 0.50 floor; COMBO_RESET 1.2", function()
	near(Resolve.hitstunScale(0), 1, "first hit undecayed")
	near(Resolve.hitstunScale(1), 0.93, "second hit")
	near(Resolve.hitstunScale(3), 0.93 ^ 3, "fourth hit")
	near(Resolve.hitstunScale(20), Tuning.HITSTUN_FLOOR, "floor")
	near(Tuning.HITSTUN_DECAY, 0.93, "tuning value")
	near(Tuning.COMBO_RESET, 1.2, "combo reset aligned with ComboTracker")
end)

test("decay: Resolve applies it to every hit of a raw chain", function()
	local w = world({ "A", "D" })
	local press = mashChain(w, "A")
	local stunAfter: { number } = {}
	local ats: { number } = {}
	local now = 1
	while now <= 3 do
		press(now)
		for _, r in CombatCore.step(w, now) do
			if r.res and r.res.outcome == "Hit" then
				table.insert(ats, r.item.at)
				table.insert(stunAfter, w.fighters.D.stunUntil)
			end
		end
		now += FRAME
	end
	eq(#ats, 4, "four hits")
	for k = 1, 3 do
		near(stunAfter[k], ats[k] + FIST_HITSTUN[k] * 0.93 ^ (k - 1), `hit {k} stun = base x 0.93^{k - 1}`)
	end
end)

test("decay: a starter counts, and the fist chain is still a true combo after it", function()
	local w = world({ "A", "D" })
	CombatCore.tryStartMove(w, "A", "fist_heavy", 1) -- starter hits at 1.55 (hitstun 0.80, first hit: no decay)
	local presses = 0
	local hits: { CombatCore.HitRecord } = {}
	local gaps = 0
	local now = 1
	while now <= 4 do
		if presses < 4 and CombatCore.tryM1(w, "A", "fist_m1", now) then
			presses += 1
		end
		for _, r in CombatCore.step(w, now) do
			if r.res then
				table.insert(hits, r)
				local m1 = #hits - 1 -- which M1 this is (0 = the starter)
				if r.res.outcome == "Hit" and m1 >= 1 and m1 <= 3 then
					near(((r.res :: Types.Resolution).victimStun :: any).duration, FIST_HITSTUN[m1] * 0.93 ^ m1, `M1 {m1} stun decayed by the starter too`)
				end
			end
		end
		if #hits >= 1 and #hits < 5 and StateCore.canDo(w.fighters.D, "M1", now) then
			gaps += 1 -- the victim must never be free between the starter and the finisher
		end
		now += FRAME
	end
	eq(outcomes(hits), "Hit,Hit,Hit,Hit,Hit", "heavy + 4 M1s")
	eq(gaps, 0, "victim never free between the starter and the finisher")
end)

test("decay: the combo (and its decay) ends after COMBO_RESET without a hit", function()
	local w = world({ "A", "D" })
	CombatCore.tryM1(w, "A", "fist_m1", 1) -- hit at 1.18
	run(w, 1, 1.5)
	local d = w.fighters.D
	eq(d.combo.hits, 1, "one hit in the combo")
	local t2 = 1 + 85 * FRAME -- next hit at t2 + 0.18 = 1.18 + 1.2167: just past COMBO_RESET
	run(w, 1.5 + FRAME, t2 - FRAME)
	eq(CombatCore.tryM1(w, "A", "fist_m1", t2), true, "second press accepted")
	local recs = run(w, t2, t2 + 0.5)
	eq(outcomes(recs), "Hit", "second hit lands")
	assert(recs[1].item.at - 1.18 > Tuning.COMBO_RESET, "test spacing")
	near(d.stunUntil, recs[1].item.at + 0.45, "full hitstun again (new combo)")
	eq(d.combo.hits, 1, "counter restarted")
end)

test("validator: chains are checked with decay after 1 starter hit by default", function()
	eq(#MoveRegistry.validate(MoveData), 0, "sample passes with 1 starter")
	eq(#MoveRegistry.validate(MoveData, 0), 0, "and as a raw string")
	local old = deepCopy(MoveData)
	old.moves.fist_m1_2.hits[1].hitstun = 0.45 -- the pre-2026-11-05 values
	old.moves.fist_m1_3.hits[1].hitstun = 0.65
	eq(#MoveRegistry.validate(old, 0), 0, "old values pass a raw string")
	local errs = MoveRegistry.validate(old)
	eq(#errs, 2, table.concat(errs, " | "))
	assert(string.find(errs[1], "link 2", 1, true) and string.find(errs[2], "link 3", 1, true), table.concat(errs, " | "))
	local two = MoveRegistry.validate(MoveData, 2)
	eq(#two, 3, "two starter hits break every fist link: " .. table.concat(two, " | "))
	assert(string.find(two[3], "0.93^4", 1, true), two[3])
	local neg = MoveRegistry.validate(MoveData, -1)
	assert(#neg >= 1 and string.find(neg[1], "starterHits", 1, true), "negative starterHits rejected")
end)

test("hit-frame floor is 11 f: 0.18 s lands on f11 and passes, 0.15 s (f9) fails", function()
	near(Tuning.MIN_HIT_FRAME, 11 / 60, "floor = 11 frames")
	eq(#MoveRegistry.validate(MoveData), 0, "0.18 s fist hits accepted")
	local b = deepCopy(MoveData)
	b.moves.fist_m1_1.startup = 0.15
	b.moves.fist_m1_1.hits[1].at = 0.15
	local errs = MoveRegistry.validate(b)
	assert(#errs >= 1 and string.find(table.concat(errs), "f9", 1, true) ~= nil, table.concat(errs, " | "))
end)

----------------------------------------------------------------------------------------------
-- 8. Stuck-state fuzzer over the whole loop
----------------------------------------------------------------------------------------------
local function fuzzOnce(seed: number, buggy: boolean): string?
	local r = rng(seed)
	local w = world({ "A", "B" })
	local now = 1
	for step = 1, 300 do
		local who = if r() < 0.5 then "A" else "B"
		local x = r()
		if x < 0.30 then CombatCore.tryM1(w, who, "fist_m1", now)
		elseif x < 0.40 then CombatCore.tryStartMove(w, who, "fist_heavy", now)
		elseif x < 0.48 then CombatCore.tryParry(w, who, now)
		elseif x < 0.56 then CombatCore.setBlock(w, who, r() < 0.5, now)
		elseif x < 0.60 then CombatCore.tryFeint(w, who, now)
		elseif x < 0.64 then CombatCore.tryDash(w, who, now)
		elseif buggy and x < 0.645 then
			local f = w.fighters[who]
			f.state = "GuardBroken"; f.stateUntil = 0 -- injected: a timed state with no deadline
		end
		CombatCore.step(w, now)
		for id, f in w.fighters do
			if StateCore.isTimed(f.state) and f.stateUntil <= 0 then
				return `seed {seed}: {id} in {f.state} with no deadline at step {step}`
			end
		end
		now += r() * 0.1
	end
	-- release block and let everything expire
	for id in w.fighters do CombatCore.setBlock(w, id, false, now) end
	run(w, now, now + 5)
	for id, f in w.fighters do
		StateCore.tick(f, now + 5)
		if f.state ~= "Idle" then
			return `seed {seed}: {id} stuck in {f.state}`
		end
	end
	return nil
end

test("fuzz 1,000 seeded two-fighter brawls: no stuck states", function()
	for seed = 1, 1000 do
		local err = fuzzOnce(seed, false)
		assert(err == nil, err)
	end
end)

test("fuzzer catches an injected untimed GuardBroken", function()
	local first: string? = nil
	for seed = 1, 1000 do
		first = fuzzOnce(seed, true)
		if first then break end
	end
	assert(first ~= nil, "fuzzer missed the injected bug")
	print(`  (caught: {first})`)
end)

print(`\npassed: {passed}, failed: {failed}`)
if failed > 0 then
	error(`{failed} failed`)
end
