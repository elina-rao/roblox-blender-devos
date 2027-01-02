--!strict
-- Place this in a Script (inside a folder preferably) with RunContext set to Plugin, place the ModuleScript from src/ as a child of this script, 
-- and export the folder as a plugin using RightClick > Save / Export > Save as Local Plugin.

if not plugin then return end

local CollectionService = game:GetService("CollectionService")

local ISM = require("@self/IllusionScaleManager")

local TAG = "SCALETEXT"

local toolbar = plugin:CreateToolbar("Scale Text")
local toggleButton = toolbar:CreateButton(
	"ToggleScaling",
	"Enable or disable automatic text scaling",
	""
)

toggleButton.ClickableWhenViewportHidden = true

local enabled = false
local initialized = {}
local connections = {}

local function CleanupTextLabel(textLabel: Instance)
	local controller = initialized[textLabel]
	if not controller then return end

	initialized[textLabel] = nil

	controller:Destroy()
end

local function InitializeTextLabel(textLabel: Instance)
	if not enabled or not textLabel:IsA("TextLabel") then
		return
	end

	if initialized[textLabel] then return end

	local controller = ISM.new(textLabel)
	if controller then initialized[textLabel] = controller end
end

local function DisableScaling()
	enabled = false
	toggleButton:SetActive(false)

	for _, connection in connections do
		connection:Disconnect()
	end

	table.clear(connections)

	for textLabel in initialized do
		CleanupTextLabel(textLabel)
	end
end

local function EnableScaling()
	if enabled then	return end

	enabled = true
	toggleButton:SetActive(true)

	table.insert(
		connections,
		CollectionService:GetInstanceAddedSignal(TAG):Connect(InitializeTextLabel)
	)

	table.insert(
		connections,
		CollectionService:GetInstanceRemovedSignal(TAG):Connect(CleanupTextLabel)
	)

	for _, textLabel in CollectionService:GetTagged(TAG) do
		InitializeTextLabel(textLabel)
	end
end

toggleButton.Click:Connect(function()
	if enabled then
		DisableScaling()
	else
		EnableScaling()
	end
end)

plugin.Unloading:Connect(DisableScaling)
