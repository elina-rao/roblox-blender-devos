-- Treat a patient. The client only says who. The server decides everything else.
local REACH = 3.0 -- metres
local PAUSE = 3000 -- milliseconds between two treatments
local last = {}

-- Replace with your framework's own server-side check. Refuses everyone until you do.
IsOnDuty = IsOnDuty or function(_player, _job)
	return false
end

RegisterNetEvent('rescue:treat', function(target)
	local src = source -- copy it: it changes as soon as another event runs
	if type(target) ~= 'number' or target % 1 ~= 0 or target < 1 or target == src then return end

	local now = GetGameTimer()
	if last[src] and now - last[src] < PAUSE then return end
	last[src] = now

	if not IsOnDuty(src, 'ambulance') then return end
	local me, them = GetPlayerPed(src), GetPlayerPed(target)
	if me == 0 or them == 0 then return end
	if #(GetEntityCoords(me) - GetEntityCoords(them)) > REACH then return end

	TriggerClientEvent('rescue:treated', target) -- the patient's own client plays the healing
end)

AddEventHandler('playerDropped', function()
	last[source] = nil
end)
