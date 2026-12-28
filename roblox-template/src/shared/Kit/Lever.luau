--!strict
-- A lever or valve you grab and turn, on any device. Use it for throttles, hydrants and hatches.
local Lever = {}

-- part must be anchored and turn around its own X axis. onChange gets 0 to 1 on the server.
function Lever.new(part: BasePart, degrees: number, onChange: (Player, number) -> ()): DragDetector
	local detector = Instance.new("DragDetector")
	detector.DragStyle = Enum.DragDetectorDragStyle.RotateAxis
	detector.ResponseStyle = Enum.DragDetectorResponseStyle.Geometric
	detector.Axis = Vector3.xAxis
	detector.MinDragAngle = 0
	detector.MaxDragAngle = degrees
	detector.MaxActivationDistance = 12
	detector.RunLocally = false -- the server moves it, so everyone sees the same lever
	local rest = part.CFrame
	detector.DragContinue:Connect(function(player: Player)
		local turned = rest:ToObjectSpace(part.CFrame):ToEulerAnglesXYZ()
		onChange(player, math.clamp(math.abs(math.deg(turned)) / degrees, 0, 1))
	end)
	detector.Parent = part
	return detector
end

return Lever
