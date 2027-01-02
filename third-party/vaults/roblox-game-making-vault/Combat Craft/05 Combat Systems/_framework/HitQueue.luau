--!strict
-- HitQueue.luau  ->  ReplicatedStorage/Shared/Combat/HitQueue.luau
-- Hits are queued when their scheduled time arrives and resolved in sorted batches by
-- Priority.resolveStep, so trades and clashes never depend on remote arrival or task order
-- (Clashes Trades and Attack Priority, section 5). Pure.
-- Rules:
--  * Event ids include the victim (attacker:seq:hit:victim); without it a multi-target hit collides.
--  * Stale hits (cast voided by an interrupt, feint or death before the hit time) are dropped BEFORE
--    resolving, so a feinted or interrupted swing can never pair up as a trade partner.
--  * Liveness is checked once, here. Inside a batch the verdict is final: a trade partner still lands
--    even though the first hit of the pair interrupted its attacker a few ms earlier.
local Types = require("./Types")
local Priority = require("./Priority")

export type Queued = {
	id: string,
	attacker: string,
	victim: string,
	at: number,
	tier: number,
	token: number,
	seq: number, -- the client's action seq (for HitResult / Ack records)
	moveId: string,
	hitIndex: number,
	def: Types.MoveDef, -- the def captured at cast time
}
export type Queue = { items: { Queued } }
export type Drained = { item: Queued, verdict: Types.Verdict }

local EPS = 1e-6

local HitQueue = {}

function HitQueue.new(): Queue
	return { items = {} }
end

function HitQueue.push(q: Queue, item: Queued)
	table.insert(q.items, item)
end

function HitQueue.dropAttacker(q: Queue, attacker: string)
	local keep: { Queued } = {}
	for _, it in q.items do
		if it.attacker ~= attacker then
			table.insert(keep, it)
		end
	end
	q.items = keep
end

-- cutoff: resolve every live hit with at <= cutoff (server now - HIT_HOLDBACK).
-- Mirror hits (victim hitting the attacker back) up to CLASH_WINDOW later join the batch.
function HitQueue.drain(
	q: Queue,
	cutoff: number,
	isLive: (Queued) -> boolean,
	previewAbsorb: (Queued) -> boolean
): { Drained }
	local live: { Queued } = {}
	for _, it in q.items do
		if isLive(it) then
			table.insert(live, it)
		end
	end

	local inBatch: { [string]: boolean } = {}
	local batch: { Queued } = {}
	for _, it in live do
		if it.at <= cutoff then
			inBatch[it.id] = true
			table.insert(batch, it)
		end
	end
	if #batch == 0 then
		q.items = live
		return {}
	end
	local due = table.clone(batch)
	for _, it in live do
		if not inBatch[it.id] then
			for _, d in due do
				if it.attacker == d.victim and it.victim == d.attacker
					and it.at - d.at <= Priority.CLASH_WINDOW + EPS then
					inBatch[it.id] = true
					table.insert(batch, it)
					break
				end
			end
		end
	end

	local events: { Types.Event } = {}
	for _, it in batch do
		table.insert(events, {
			id = it.id, attacker = it.attacker, victim = it.victim,
			at = it.at, tier = it.tier, victimAbsorbs = previewAbsorb(it),
		})
	end
	local verdicts = Priority.resolveStep(events)

	local rest: { Queued } = {}
	for _, it in live do
		if not inBatch[it.id] then
			table.insert(rest, it)
		end
	end
	q.items = rest

	table.sort(batch, function(x: Queued, y: Queued): boolean
		if x.at ~= y.at then return x.at < y.at end
		if x.tier ~= y.tier then return x.tier > y.tier end
		return x.id < y.id
	end)
	local out: { Drained } = {}
	for _, it in batch do
		table.insert(out, { item = it, verdict = verdicts[it.id] })
	end
	return out
end

return HitQueue
