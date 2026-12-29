--!strict
-- The same shop button in Fusion 0.3.
local Fusion = require(script.Parent.Packages.Fusion) :: any

return function(parent: Instance, props: any): () -> ()
	local scope = Fusion.scoped(Fusion)
	local cash = scope:Value(props.player:GetAttribute("Cash") or 0)
	table.insert(
		scope,
		props.player:GetAttributeChangedSignal("Cash"):Connect(function()
			cash:set(props.player:GetAttribute("Cash") or 0)
		end)
	)
	local canPay = scope:Computed(function(use)
		return use(cash) >= props.price
	end)
	scope:New("TextButton")({
		Parent = parent,
		Size = UDim2.fromOffset(220, 60),
		AutoButtonColor = canPay,
		Interactable = canPay,
		BackgroundColor3 = scope:Computed(function(use)
			return if use(canPay) then Color3.fromRGB(40, 160, 80) else Color3.fromRGB(90, 90, 90)
		end),
		TextColor3 = Color3.new(1, 1, 1),
		BorderSizePixel = 0, -- set these two: React-Lua keeps the old engine defaults, Fusion brings its own
		FontFace = Font.fromEnum(Enum.Font.BuilderSansBold),
		TextSize = 22,
		Text = `{props.item} – ${props.price}`,
		[Fusion.OnEvent("Activated")] = props.onBuy,
	})
	return function()
		scope:doCleanup()
	end
end
