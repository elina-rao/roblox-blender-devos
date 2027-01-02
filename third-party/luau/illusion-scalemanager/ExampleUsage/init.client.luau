--!strict
-- Place this in a Script in ReplicatedStorage, change its RunContext to "Client", and place the ModuleScript from src/ as a child of this script.

local CollectionService = game:GetService("CollectionService")

local ISM = require("@self/IllusionScaleManager")

local TAG = "SCALETEXT"

local function InitializeTextLabel(textLabel: Instance)
	if textLabel:IsA("TextLabel") then
		ISM.new(textLabel)
	end
end

CollectionService:GetInstanceAddedSignal(TAG):Connect(InitializeTextLabel)

for _, obj in CollectionService:GetTagged(TAG) do
	InitializeTextLabel(obj)
end

CollectionService:GetInstanceRemovedSignal(TAG):Connect(function(textLabel: Instance)
	if textLabel:IsA("TextLabel") then
		ISM.Destroy(textLabel)
	end
end)
