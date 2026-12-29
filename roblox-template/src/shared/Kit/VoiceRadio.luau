--!strict
-- Push-to-talk radio with channels, on top of Roblox voice chat. Server only.
-- Each listener gets a private output with a narrow "radio" sound. A speaker is wired to it only while talking.
local Players = game:GetService("Players")

type Set = { member: { [Player]: string }, box: { [Player]: AudioEqualizer }, wires: { [Player]: { Wire } } }

local VoiceRadio = {}
VoiceRadio.__index = VoiceRadio
export type Radio = typeof(setmetatable({} :: Set, VoiceRadio))

function VoiceRadio.new(): Radio
	local self = setmetatable({ member = {}, box = {}, wires = {} } :: Set, VoiceRadio)
	Players.PlayerRemoving:Connect(function(player)
		self:leave(player)
	end)
	return self
end

local function wire(from: Instance, to: Instance): Wire
	local w = Instance.new("Wire")
	w.SourceInstance, w.TargetInstance = from, to
	w.Parent = to
	return w
end

-- The caller has already checked that this player may use this channel (job, rank, owns a radio).
function VoiceRadio.join(self: Radio, player: Player, channel: string)
	self:leave(player)
	local sound = Instance.new("AudioEqualizer")
	sound.Name = "RadioSound"
	sound.LowGain, sound.MidGain, sound.HighGain = -30, 3, -20
	local output = Instance.new("AudioDeviceOutput")
	output.Player = player -- only this player hears it
	output.Parent = sound
	wire(sound, output)
	sound.Parent = player
	self.member[player], self.box[player] = channel, sound
	-- someone may be talking already
	for speaker, wires in self.wires do
		local microphone = speaker:FindFirstChildOfClass("AudioDeviceInput")
		if speaker ~= player and self.member[speaker] == channel and microphone then
			table.insert(wires, wire(microphone, sound))
		end
	end
end

function VoiceRadio.stopTalking(self: Radio, player: Player)
	for _, w in self.wires[player] or {} do
		w:Destroy()
	end
	self.wires[player] = nil
end

-- Returns how many players hear the speaker. 0 also means "no microphone" (voice off, under 13, muted device).
function VoiceRadio.startTalking(self: Radio, player: Player): number
	self:stopTalking(player)
	local microphone = player:FindFirstChildOfClass("AudioDeviceInput")
	local channel = self.member[player]
	if not microphone or not channel then
		return 0
	end
	local wires = {}
	for other, theirs in self.member do
		if other ~= player and theirs == channel then
			table.insert(wires, wire(microphone, self.box[other]))
		end
	end
	self.wires[player] = wires
	return #wires
end

function VoiceRadio.leave(self: Radio, player: Player)
	self:stopTalking(player)
	if self.box[player] then
		self.box[player]:Destroy() -- wires from people who are talking right now sit inside it and go too
	end
	self.member[player], self.box[player] = nil, nil
end

return VoiceRadio
