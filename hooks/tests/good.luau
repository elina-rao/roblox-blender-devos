--!strict
-- wait(1) in a comment must not be reported
task.wait(1)
task.spawn(function() end)
task.delay(2, function() end)
local t = os.clock()
local p = Instance.new("Part")
p.Parent = workspace
game.Players.PlayerAdded:Connect(function() end)
local ev = script.Done
ev.Event:Wait()
local x = tool:wait_for_it()
