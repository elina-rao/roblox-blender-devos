-- Stand-ins for the FiveM functions server.lua calls. This is not a FiveM server.
-- Run from this folder: cat world.luau server.lua checks.luau > /tmp/treat.luau && luau /tmp/treat.luau
local vector = {}
vector.__index = vector
vector.__sub = function(a, b)
	return setmetatable({ x = a.x - b.x, y = a.y - b.y, z = a.z - b.z }, vector)
end
vector.__len = function(v)
	return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)
end
local function at(x)
	return setmetatable({ x = x, y = 0, z = 0 }, vector)
end

local events, sent, clock = {}, {}, 0
local medics = { [1] = true, [3] = true }
local peds = { [1] = 101, [2] = 102, [3] = 103, [4] = 104 }
local places = { [101] = at(0), [102] = at(2), [103] = at(1), [104] = at(50) }
function RegisterNetEvent(name, run) events[name] = run end
function AddEventHandler(name, run) events[name] = run end
function GetGameTimer() return clock end
function GetPlayerPed(player) return peds[player] or 0 end
function GetEntityCoords(ped) return places[ped] end
function TriggerClientEvent(name, player) table.insert(sent, `{name}>{player}`) end
function IsOnDuty(player, job) return job == 'ambulance' and medics[player] == true end

