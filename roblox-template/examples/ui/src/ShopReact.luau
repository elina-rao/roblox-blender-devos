--!strict
-- A shop button in React-Lua. It shows the price and is greyed out while the player cannot pay.
local Packages = script.Parent.Packages
local React = require(Packages.React) :: any
local ReactRoblox = require(Packages.ReactRoblox) :: any

local function useAttribute(instance: Instance, name: string): any
	local value, setValue = React.useState(instance:GetAttribute(name))
	React.useEffect(function()
		local connection = instance:GetAttributeChangedSignal(name):Connect(function()
			setValue(instance:GetAttribute(name))
		end)
		setValue(instance:GetAttribute(name)) -- it may have changed before the connection was made
		return function()
			connection:Disconnect()
		end
	end, { instance, name } :: { any })
	return value
end

local function BuyButton(props: { player: Instance, item: string, price: number, onBuy: () -> () })
	local canPay = (useAttribute(props.player, "Cash") or 0) >= props.price
	return React.createElement("TextButton", {
		Size = UDim2.fromOffset(220, 60),
		AutoButtonColor = canPay,
		Interactable = canPay,
		BackgroundColor3 = if canPay then Color3.fromRGB(40, 160, 80) else Color3.fromRGB(90, 90, 90),
		TextColor3 = Color3.new(1, 1, 1),
		BorderSizePixel = 0, -- set these two: React-Lua keeps the old engine defaults, Fusion brings its own
		FontFace = Font.fromEnum(Enum.Font.BuilderSansBold),
		TextSize = 22,
		Text = `{props.item} – ${props.price}`,
		[React.Event.Activated] = props.onBuy,
	})
end

-- Returns a function that removes the button and its connections.
return function(parent: Instance, props: any): () -> ()
	local root = ReactRoblox.createRoot(parent)
	root:render(React.createElement(BuyButton, props))
	return function()
		root:unmount()
	end
end
