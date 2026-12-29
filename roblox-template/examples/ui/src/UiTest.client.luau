--!strict
-- Runs the same checks on both versions. Prints UI lines.
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Ui")
local player = game:GetService("Players").LocalPlayer
local gui = Instance.new("ScreenGui")
gui.ResetOnSpawn = false
gui.Parent = player:WaitForChild("PlayerGui")

local function check(name: string, ok: boolean, detail: any)
	print(`UI {if ok then "PASS" else "FAIL"} {name}: {detail}`)
end

for i, name in { "ShopReact", "ShopFusion" } do
	local make = require(Shared:WaitForChild(name)) :: any
	local holder = Instance.new("Frame")
	holder.Name, holder.Size, holder.BackgroundTransparency = name, UDim2.fromOffset(220, 60), 1
	holder.Position = UDim2.fromOffset(40, 120 + 80 * i)
	holder.Parent = gui
	local source = Instance.new("Folder")
	source:SetAttribute("Cash", 50)
	local remove = make(holder, {
		player = source,
		item = "Rope",
		price = 100,
		onBuy = function()
			print(`UI CLICK {name}`)
		end,
	})
	task.wait(0.5)
	local button = holder:FindFirstChildWhichIsA("TextButton", true)
	check(`{name} is built`, button ~= nil, button and button.Text)
	if button then
		check(`{name} is off without the money`, not button.Interactable, "Cash 50")
		source:SetAttribute("Cash", 150)
		task.wait(0.3)
		check(`{name} turns on with the money`, button.Interactable, "Cash 150")
		local kept = holder:FindFirstChildWhichIsA("TextButton", true) == button
		check(`{name} keeps the same button`, kept, "no rebuild on change")
		remove()
		task.wait(0.3)
		check(`{name} is removed`, holder:FindFirstChildWhichIsA("TextButton", true) == nil, "nothing left")
		source:SetAttribute("Cash", 10)
		-- A second one stays on screen, to try with a real click.
		source:SetAttribute("Cash", 150)
		make(holder, {
			player = source,
			item = name,
			price = 100,
			onBuy = function()
				print(`UI CLICK {name}`)
			end,
		})
	end
end
print("UI DONE")
