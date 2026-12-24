--!strict
wait(1)
spawn(function() end)
delay(2, function() end)
local t = tick()
local p = Instance.new("Part", workspace)
game.Players.PlayerAdded:connect(function() end)
local r = remote:InvokeClient(player)
local e = getfenv(1)
