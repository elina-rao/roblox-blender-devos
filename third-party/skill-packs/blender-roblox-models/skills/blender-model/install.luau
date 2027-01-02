-- Turns an uploaded file into finished models. In Studio (Edit): insert the asset into Workspace, set the two names, run this.
-- Models of the same name in TARGET are replaced, nothing else is touched. Use a folder of its own.
local IMPORT, TARGET = "Props", "ReplicatedStorage.Models"

local LOOK = {
	smooth = Enum.Material.SmoothPlastic, studs = Enum.Material.Plastic, glow = Enum.Material.Neon, metal = Enum.Material.Metal,
	foil = Enum.Material.Foil, glass = Enum.Material.Glass, slate = Enum.Material.Slate, marble = Enum.Material.Marble,
}
local import = assert(workspace:FindFirstChild(IMPORT), "insert the asset into Workspace first")
local parts = {}
for _, part in import:GetDescendants() do
	if part:IsA("BasePart") then
		parts[(part.Name:gsub("%.%d+$", ""))] = part
	end
end
-- The three marker cubes undo any turn, shift or scale of the import. Roblox turns it by 180 degrees.
local origin = parts.Marker_Origin__smooth.Position
local front, right = parts.Marker_Front__smooth.Position - origin, parts.Marker_Right__smooth.Position - origin
local scale = front.Magnitude / 20
local frame = CFrame.fromMatrix(origin, right.Unit, right.Unit:Cross(front.Unit), -front.Unit)

local models = {}
for name, part in parts do
	local piece, finish = name:match("^(.-)__(%a+)$")
	if not piece or piece:find("^Marker") then
		continue
	end
	local model = models[piece] or Instance.new("Model")
	models[piece], model.Name = model, piece
	local spot = frame:ToObjectSpace(part.CFrame)
	part.Size /= scale
	part.CFrame = CFrame.new(spot.Position / scale) * spot.Rotation
	-- The colours are painted on the mesh. Roblox's glow brightens so much that amber turns lemon yellow, so it is toned down.
	part.Name, part.Material, part.Color = finish, LOOK[finish], if finish == "glow" then Color3.new(0.7, 0.7, 0.7) else Color3.new(1, 1, 1)
	if finish == "studs" and game:GetService("MaterialService"):FindFirstChild("Studs") then
		part.MaterialVariant = "Studs"
	elseif finish == "glass" then
		part.Transparency = 0.35
	end
	part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery = true, false, false, false
	part.Parent = model
end

local target = game
for name in TARGET:gmatch("[^%.]+") do
	local inside = target:FindFirstChild(name)
	if not inside then
		inside = Instance.new("Folder")
		inside.Name = name
		inside.Parent = target
	end
	target = inside
end
for name, model in models do
	model.WorldPivot = CFrame.new() -- the spot that was 0, 0, 0 in Blender
	local old = target:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	model.Parent = target
	print(name, model:GetExtentsSize())
end
import:Destroy()
