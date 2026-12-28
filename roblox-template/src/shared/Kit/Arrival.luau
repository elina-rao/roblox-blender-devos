--!strict
-- Runs a callback once the player's device has loaded the game and any pre-roll ad is over.
local Arrival = {}

function Arrival.whenReady(player: Player, callback: (Player) -> ())
	if player.Presence == Enum.PlayerPresence.Connected then
		task.spawn(callback, player)
		return
	end
	local changed: RBXScriptConnection
	changed = player:GetPropertyChangedSignal("Presence"):Connect(function()
		if player.Presence == Enum.PlayerPresence.Connected then
			changed:Disconnect()
			callback(player)
		end
	end)
	player.Destroying:Once(function()
		changed:Disconnect()
	end)
end

return Arrival
