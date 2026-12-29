--!strict
-- Run: luau tests/Kit.spec.luau   (from roblox-template/)
local Casualty = require("../src/shared/Kit/Casualty")
local Dispatch = require("../src/shared/Kit/Dispatch")
local Fire = require("../src/shared/Kit/Fire")
local Sea = require("../src/shared/Kit/Sea")
local Search = require("../src/shared/Kit/Search")

local function near(a: number, b: number, tolerance: number)
	assert(math.abs(a - b) <= tolerance, `expected {b}, got {a}`)
end

-- Sea: flat at force 0, never above the stated height, same answer twice, slope matches the surface.
local calm = Sea.state(0, 0)
near(Sea.heightAt(calm, 10, 20, 5), 0, 1e-9)
local gale = Sea.state(8, 1)
near(gale.height, 5.5 / 0.28, 1e-6)
local top = 0
for i = 1, 4000 do
	top = math.max(top, math.abs(Sea.heightAt(gale, i * 3.1, i * 1.7, i * 0.37)))
end
assert(top <= gale.height / 2 + 1e-6 and top > gale.height * 0.35, "wave height out of range")
local bigTime = 1.8e9
local dx = Sea.slopeAt(gale, 50, 60, bigTime)
near(dx, (Sea.heightAt(gale, 50.01, 60, bigTime) - Sea.heightAt(gale, 49.99, 60, bigTime)) / 0.02, 1e-3)
assert(Sea.state(8, 0, 0.2).height < gale.height * 0.21, "harbour is sheltered")

-- Search
local datum = Search.datum({ x = 0, z = 0 }, 100, { x = 1, z = 0 }, { x = 0, z = 10 }, 0.03)
near(datum.x, 100, 1e-6)
near(datum.z, 30, 1e-6)
local square = Search.expandingSquare({ x = 0, z = 0 }, 10, 4, 0)
assert(#square == 5)
near(square[5].x, -10, 1e-6)
near(square[5].z, -10, 1e-6)
local sector = Search.sector({ x = 5, z = 5 }, 100, 0)
assert(
	#sector == 10 and sector[4].x == 5 and sector[7].x == 5 and sector[10].z == 5,
	"crosses the datum three times"
)
for i = 2, #sector do
	near(math.sqrt((sector[i].x - sector[i - 1].x) ^ 2 + (sector[i].z - sector[i - 1].z) ^ 2), 100, 1e-6)
end
assert(#Search.parallel({ x = 0, z = 0 }, 100, 300, 25) == 8)
assert(Search.chance(20, 10) > Search.chance(20, 40))

-- Dispatch
local board = Dispatch.new()
assert(board:create(0, "nonsense", 1, 0, 0, "") == nil, "unknown kinds are refused")
board:setUnit("boatFar", "sea", 900, 0)
board:setUnit("boatNear", "sea", 100, 0)
local call = board:create(1, "personInWater", 9, 0, 0, "Person overboard")
assert(call and call.priority == 3)
local missing = board:autoAssign(2, call.id)
assert(#missing == 1 and missing[1] == "ambulance", "reports the service nobody covers")
assert(
	board.units.boatNear.status == "enRoute" and board.units.boatFar.status == "available",
	"nearest unit goes"
)
assert(not board:assign(3, call.id, "boatNear"), "a busy unit cannot be assigned twice")
assert(board:arrive(4, "boatNear") and call.status == "onScene")
board:removeUnit(5, "boatNear")
assert(call.status == "new" and next(call.units) == nil, "a call that lost its unit is open again")
board:autoAssign(6, call.id)
assert(board:close(7, call.id, "boatFar") and board.units.boatFar.status == "available" and board.open == 0)
assert(not board:close(8, call.id, "boatFar"), "closing twice does nothing")
for _ = 1, 100 do
	board:create(9, "theft", 2, 0, 0, "")
end
assert(board.open == 60, "spam is capped")

local roles = Dispatch.new()
roles:setUnit("p1", "police", 0, 0)
assert(roles:setUnit("p1", "ambulance", 0, 0).service == "ambulance", "a unit can change service")

-- Casualty
local cold = Casualty.new(0)
local sea = { inWater = true, waterTemperature = 6, suit = false }
local seconds = 0
while Casualty.isConscious(cold) do
	Casualty.tick(cold, 1, sea)
	seconds += 1
end
assert(seconds > 120 and seconds < 400, `unconscious after {seconds} s`)
local drowned = Casualty.new(0)
while drowned.pulse do
	Casualty.tick(drowned, 1, sea)
end
assert(not drowned.stable, "a patient without a pulse is not stable")
local suited = Casualty.new(0)
for _ = 1, seconds do
	Casualty.tick(suited, 1, { inWater = true, waterTemperature = 6, suit = true })
end
assert(Casualty.isConscious(suited), "a survival suit buys time")
local bleeding = Casualty.new(3)
local dry = { inWater = false, waterTemperature = 6, suit = false }
while bleeding.pulse do
	Casualty.tick(bleeding, 1, dry)
end
assert(not Casualty.treat(bleeding, "defibrillate", 1), "no shock before CPR and bandage")
Casualty.treat(bleeding, "openAirway", 1)
Casualty.treat(bleeding, "bandage", 3)
Casualty.treat(bleeding, "cpr", 25)
assert(Casualty.treat(bleeding, "defibrillate", 1) and bleeding.stable)

-- Fire
local grid = Fire.new(10, 10, 60)
Fire.ignite(grid, 5, 5)
for _ = 1, 100 do
	Fire.tick(grid, 0.25, { x = 0.7, y = 0 })
end
local spread = Fire.burning(grid)
assert(spread > 1, "fire spreads")
local right, left = Fire.at(grid, 7, 5), Fire.at(grid, 3, 5)
assert(right and left and right.heat > left.heat, "wind pushes the fire")
assert(not Fire.water(grid, 5, 5, 10), "one splash is not enough")
assert(Fire.water(grid, 5, 5, 40), "enough water puts it out")
for _ = 1, 4000 do
	Fire.tick(grid, 0.25, { x = 0, y = 0 })
end
assert(Fire.burning(grid) == 0, "a fire without fuel dies")

print("kit: all tests passed")
