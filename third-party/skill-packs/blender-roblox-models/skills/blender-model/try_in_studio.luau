-- Step 2 of try_in_studio.py, in Studio (Edit). Puts each file into Workspace as a model that looks like a fresh import,
-- so install.luau, or the game's own installer, runs on it unchanged. Delete the models before saving the place.
local AssetService, HttpService = game:GetService("AssetService"), game:GetService("HttpService")
local list = HttpService:JSONDecode((game:GetObjects("rbxasset://blender_try/list.rbxmx")[1] :: any).Value)
local made, failed, nextOne, running = {}, {}, 1, 16
for _ = 1, running do -- sixteen at a time: 1,300 pieces take 25 seconds
	task.spawn(function()
		while nextOne <= #list do
			local batch, name, file, x, y, z = table.unpack(list[nextOne])
			nextOne += 1
			local ok, part = pcall(AssetService.CreateMeshPartAsync, AssetService, Content.fromUri("rbxasset://blender_try/" .. file))
			if ok then
				part.Name, part.CFrame, part.Anchored = name, CFrame.new(x, y, z), true
				made[batch] = made[batch] or Instance.new("Model")
				part.Parent = made[batch]
			else
				table.insert(failed, name .. ": " .. tostring(part))
			end
		end
		running -= 1
	end)
end
while running > 0 do
	task.wait(0.1)
end
for batch, model in made do
	model.Name = batch
	model.Parent = workspace
end
return `{#list - #failed} of {#list} parts in Workspace\n{table.concat(failed, "\n")}`
