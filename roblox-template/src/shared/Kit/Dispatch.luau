--!strict
-- Calls and units for police, fire, ambulance and sea rescue. No Roblox APIs: the server owns one instance of this.

export type CallStatus = "new" | "assigned" | "onScene" | "closed"
export type UnitStatus = "available" | "enRoute" | "onScene" | "offDuty"
export type Call = {
	id: number,
	kind: string,
	priority: number, -- 1 = life at risk, 3 = can wait
	x: number,
	z: number,
	text: string,
	status: CallStatus,
	units: { [string]: boolean },
	createdAt: number,
}
export type Unit = { id: string, service: string, status: UnitStatus, x: number, z: number, call: number? }
export type Event = { at: number, what: string, call: number?, unit: string? }

-- Which services a call needs. Edit this table, not the logic.
local NEEDS: { [string]: { string } } = {
	personInWater = { "sea", "ambulance" },
	engineFailure = { "sea" },
	grounding = { "sea" },
	boatFire = { "sea", "fire" },
	buildingFire = { "fire", "ambulance" },
	trafficAccident = { "ambulance", "police", "fire" },
	medical = { "ambulance" },
	theft = { "police" },
}
local MAX_LOG = 200
local MAX_OPEN = 60

local Dispatch = {}
Dispatch.__index = Dispatch

type Fields = {
	calls: { [number]: Call },
	units: { [string]: Unit },
	log: { Event },
	nextId: number,
	open: number,
}
export type Dispatch = typeof(setmetatable({} :: Fields, Dispatch))

function Dispatch.new(): Dispatch
	return setmetatable({ calls = {}, units = {}, log = {}, nextId = 1, open = 0 } :: Fields, Dispatch)
end

local function note(self: Dispatch, at: number, what: string, call: number?, unit: string?)
	table.insert(self.log, { at = at, what = what, call = call, unit = unit })
	if #self.log > MAX_LOG then
		table.remove(self.log, 1)
	end
end

function Dispatch.isKind(kind: string): boolean
	return NEEDS[kind] ~= nil
end

-- Returns nil when the kind is unknown or the board is full, so spam cannot grow the table for ever.
function Dispatch.create(
	self: Dispatch,
	now: number,
	kind: string,
	priority: number,
	x: number,
	z: number,
	text: string
): Call?
	if not NEEDS[kind] or self.open >= MAX_OPEN then
		return nil
	end
	local call: Call = {
		id = self.nextId,
		kind = kind,
		priority = math.clamp(math.floor(priority), 1, 3),
		x = x,
		z = z,
		text = text,
		status = "new",
		units = {},
		createdAt = now,
	}
	self.nextId += 1
	self.open += 1
	self.calls[call.id] = call
	note(self, now, "created", call.id)
	return call
end

function Dispatch.setUnit(self: Dispatch, id: string, service: string, x: number, z: number): Unit
	local unit = self.units[id]
	if unit then
		unit.service, unit.x, unit.z = service, x, z
		return unit
	end
	local fresh: Unit = { id = id, service = service, status = "available", x = x, z = z }
	self.units[id] = fresh
	return fresh
end

function Dispatch.assign(self: Dispatch, now: number, callId: number, unitId: string): boolean
	local call, unit = self.calls[callId], self.units[unitId]
	if not call or call.status == "closed" or not unit or unit.status ~= "available" then
		return false
	end
	unit.status = "enRoute"
	unit.call = callId
	call.units[unitId] = true
	if call.status == "new" then
		call.status = "assigned"
	end
	note(self, now, "assigned", callId, unitId)
	return true
end

-- Sends the nearest free unit of every service that the call still lacks. Returns services nobody could cover.
function Dispatch.autoAssign(self: Dispatch, now: number, callId: number): { string }
	local missing = {}
	local call = self.calls[callId]
	if not call then
		return missing
	end
	for _, service in NEEDS[call.kind] do
		local covered = false
		for unitId in call.units do
			covered = covered or self.units[unitId].service == service
		end
		if not covered then
			local best: Unit?, bestDistance = nil, math.huge
			for _, unit in self.units do
				if unit.service == service and unit.status == "available" then
					local distance = (unit.x - call.x) ^ 2 + (unit.z - call.z) ^ 2
					if distance < bestDistance then
						best, bestDistance = unit, distance
					end
				end
			end
			if best then
				Dispatch.assign(self, now, callId, best.id)
			else
				table.insert(missing, service)
			end
		end
	end
	return missing
end

function Dispatch.arrive(self: Dispatch, now: number, unitId: string): boolean
	local unit = self.units[unitId]
	if not unit or unit.status ~= "enRoute" or not unit.call then
		return false
	end
	unit.status = "onScene"
	self.calls[unit.call].status = "onScene"
	note(self, now, "onScene", unit.call, unitId)
	return true
end

local function release(self: Dispatch, unitId: string)
	local unit = self.units[unitId]
	if unit then
		unit.status = "available"
		unit.call = nil
	end
end

function Dispatch.close(self: Dispatch, now: number, callId: number, by: string): boolean
	local call = self.calls[callId]
	if not call or call.status == "closed" then
		return false
	end
	for unitId in call.units do
		release(self, unitId)
	end
	call.status = "closed"
	self.calls[callId] = nil
	self.open -= 1
	note(self, now, "closed", callId, by)
	return true
end

-- Call this from PlayerRemoving. A call that loses its last unit goes back to "new".
function Dispatch.removeUnit(self: Dispatch, now: number, unitId: string)
	local unit = self.units[unitId]
	if not unit then
		return
	end
	local call = if unit.call then self.calls[unit.call] else nil
	if call then
		call.units[unitId] = nil
		if next(call.units) == nil then
			call.status = "new"
		end
	end
	self.units[unitId] = nil
	note(self, now, "left", if call then call.id else nil, unitId)
end

return Dispatch
