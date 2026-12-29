--!strict
-- Builds one InputContext from a table: the same action on keyboard, gamepad and touch.

export type Binding = { [string]: any } -- InputBinding properties, for example { KeyCode = Enum.KeyCode.E }
export type Action = { name: string, type: Enum.InputActionType, label: string?, bindings: { Binding } }

local InputMap = {}

function InputMap.create(name: string, priority: number, sink: boolean, actions: { Action }): InputContext
	local context = Instance.new("InputContext")
	context.Name = name
	context.Priority = priority
	context.Sink = sink
	context.Enabled = false -- the game turns it on, for example when the player takes the helm
	for _, spec in actions do
		local action = Instance.new("InputAction")
		action.Name = spec.name
		action.Type = spec.type
		action.DisplayName = spec.label or spec.name
		for _, properties in spec.bindings do
			local binding = Instance.new("InputBinding")
			for key, value in properties do
				(binding :: any)[key] = value
			end
			binding.Parent = action
		end
		action.Parent = context
	end
	return context
end

-- The helm of a boat. Add a touch binding with { UIButton = button } from the HUD.
InputMap.HELM = {
	{
		name = "Steer",
		type = Enum.InputActionType.Direction2D,
		bindings = {
			{ Up = Enum.KeyCode.W, Down = Enum.KeyCode.S, Left = Enum.KeyCode.A, Right = Enum.KeyCode.D },
			{ KeyCode = Enum.KeyCode.Thumbstick1 },
		},
	},
	{
		name = "BlueLights",
		type = Enum.InputActionType.Bool,
		label = "Blue lights",
		bindings = { { KeyCode = Enum.KeyCode.Q }, { KeyCode = Enum.KeyCode.ButtonY } },
	},
	{
		name = "Horn",
		type = Enum.InputActionType.Bool,
		bindings = { { KeyCode = Enum.KeyCode.H }, { KeyCode = Enum.KeyCode.ButtonL3 } },
	},
} :: { Action }

return InputMap
