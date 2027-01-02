--!strict
-- IllusionScaleManager.luau
--[[-------------------------------------------
///////////////////////////////////////////////
\\       	 Illusion's ScaleManager		 \\
//	    A Better TextScaled Alternative		 //
\\                By Illusion                \\
///////////////////////////////////////////////
-------------------------------------------]]--

export type ScaledText = {
	TextLabel: TextLabel,
	UIScale: UIScale,
	BaseWidth: number,
	BaseSize: UDim2,

	Update: (self: ScaledText) -> (),
	Destroy: (self: ScaledText) -> (),
}

const DEFAULT_BASE_WIDTH = 1920

local ActiveManagers: { [TextLabel]: ScaledText } = {}
local viewportConn: RBXScriptConnection? = nil
local cameraConn: RBXScriptConnection? = nil
local activeCount = 0

local function applyScale(manager: ScaledText, viewportX: number)
	local scale = math.max(0.05, viewportX / manager.BaseWidth)
	local inv = 1 / scale
	local bs = manager.BaseSize
	manager.UIScale.Scale = scale
	manager.TextLabel.Size = UDim2.new(
		bs.X.Scale * inv,
		bs.X.Offset * inv,
		bs.Y.Scale * inv,
		bs.Y.Offset * inv
	)
end

local function updateAll()
	local camera = workspace.CurrentCamera
	if not camera then return end
	local viewportX = camera.ViewportSize.X
	for _, manager in pairs(ActiveManagers) do
		applyScale(manager, viewportX)
	end
end

local function bindSharedViewport()
	if viewportConn then
		viewportConn:Disconnect()
		viewportConn = nil
	end

	local camera = workspace.CurrentCamera
	if not camera then return end

	viewportConn = camera:GetPropertyChangedSignal("ViewportSize"):Connect(updateAll)
end

local function ensureSharedListeners()
	if cameraConn then return end
	bindSharedViewport()
	cameraConn = workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function()
		bindSharedViewport()
		updateAll()
	end)
end

local function releaseSharedListenersIfEmpty()
	if activeCount > 0 then return end
	if viewportConn then
		viewportConn:Disconnect()
		viewportConn = nil
	end
	if cameraConn then
		cameraConn:Disconnect()
		cameraConn = nil
	end
end

local ScaleManager = {}

--[[ 
For Optimal results, it is recommended that the TextLabel has the following properties: 
	textLabel.Parent:IsA("GuiObject") == true; 
	TextScaled == false; 
	BackgroundTransparency == 1 
]]--
function ScaleManager.new(textLabel: TextLabel, baseWidth: number?): ScaledText
	local existing = ActiveManagers[textLabel]
	if existing then existing:Destroy() end

	local existingScale = textLabel:FindFirstChildOfClass("UIScale")
	local uiScale = existingScale or Instance.new("UIScale")
	uiScale.Parent = textLabel

	local resolvedBaseWidth = if baseWidth and baseWidth > 0 then baseWidth else DEFAULT_BASE_WIDTH
	local baseSize = textLabel.Size
	local destroyed = false
	local destroyingConn: RBXScriptConnection? = nil

	local self = {
		TextLabel = textLabel,
		UIScale = uiScale,
		BaseWidth = resolvedBaseWidth,
		BaseSize = baseSize,
	} :: ScaledText

	function self:Update()
		local camera = workspace.CurrentCamera
		if not camera then return end
		applyScale(self, camera.ViewportSize.X)
	end

	function self:Destroy()
		if destroyed then return end
		destroyed = true

		if destroyingConn then
			destroyingConn:Disconnect()
			destroyingConn = nil
		end

		if ActiveManagers[self.TextLabel] == self then
			ActiveManagers[self.TextLabel] = nil
			activeCount -= 1
			releaseSharedListenersIfEmpty()
		end

		if existingScale == nil and self.UIScale.Parent ~= nil then
			self.UIScale:Destroy()
		end
	end

	self:Update()

	destroyingConn = textLabel.Destroying:Once(function()
		self:Destroy()
	end)

	ActiveManagers[textLabel] = self
	activeCount += 1
	ensureSharedListeners()

	return self
end

function ScaleManager.Destroy(textLabel: TextLabel)
	local existing = ActiveManagers[textLabel]
	if existing then
		existing:Destroy()
	end
end

return ScaleManager