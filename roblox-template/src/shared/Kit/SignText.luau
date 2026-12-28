--!strict
-- Player-written text for boat names, signs and MDT notes. Server only.
local TextService = game:GetService("TextService")

local COOLDOWN = 60 -- Roblox asks for at most one submission per player per minute
local last: { [Player]: number } = {}

local SignText = {}

-- Returns text that is safe to show to everyone, or nil and a reason to show to the author.
function SignText.submit(player: Player, value: unknown, maxLength: number): (string?, string?)
	if type(value) ~= "string" or #value == 0 or #value > maxLength * 4 then
		return nil, "Write something shorter."
	end
	local length = utf8.len(value)
	if not length or length > maxLength then
		return nil, "Write something shorter."
	end
	if last[player] and os.clock() - last[player] < COOLDOWN then
		return nil, "Wait a minute before you change it again."
	end
	last[player] = os.clock()
	local ok, filtered = pcall(function()
		return TextService:FilterStringAsync(value, player.UserId):GetNonChatStringForBroadcastAsync()
	end)
	if not ok then
		return nil, "Could not check the text. Try again later." -- never show unfiltered text
	end
	return filtered, nil
end

function SignText.forget(player: Player)
	last[player] = nil
end

return SignText
