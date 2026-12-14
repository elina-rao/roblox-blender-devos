--!strict
-- Example server-authoritative remote: a player asks to clock in to a job.
-- The client only sends intent (a job id). The server checks everything and owns the result.
-- Replace JOBS and the permission check with the game's real job system.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Guard = require(ReplicatedStorage.Shared.Guard)

local JOBS: { [string]: boolean } = { Police = true, EMS = true, Fire = true, Mechanic = true, Taxi = true }
local CLOCK_IN_COOLDOWN = 5 -- seconds

local remote = Instance.new("RemoteEvent")
remote.Name = "RequestClockIn"
remote.Parent = ReplicatedStorage

local limiter = Guard.newRateLimiter(CLOCK_IN_COOLDOWN)

local function canTakeJob(_player: Player, _jobId: string): boolean
	-- Permission hook: whitelist, rank or group checks go here (server data only).
	return true
end

remote.OnServerEvent:Connect(function(player: Player, jobId: unknown)
	if not Guard.isOneOf(jobId, JOBS) then
		return
	end
	if not limiter:allow(player, os.clock()) then
		return
	end
	local id = jobId :: string
	if not canTakeJob(player, id) then
		return
	end
	player:SetAttribute("Job", id)
end)

Players.PlayerRemoving:Connect(function(player)
	limiter:forget(player)
end)
