--!strict
-- Generator for a ProceduralModel: a floating dock that fits any size. X = width, Z = length, Y = freeboard.
local Dock = {}

Dock.Attributes = {
	PlankWidth = 1.4,
	Fenders = true,
	Deck = Color3.fromRGB(139, 110, 82),
}

type Params = { Size: Vector3, Attributes: typeof(Dock.Attributes), Pause: (self: any) -> () }

local function part(
	parent: Instance,
	name: string,
	size: Vector3,
	at: Vector3,
	material: Enum.Material,
	color: Color3
)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.Position = at
	p.Material = material
	p.Color = color
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

function Dock.OnGenerate(params: Params, container: Instance)
	local size, look = params.Size, params.Attributes
	local top = size.Y / 2
	local thick = 0.4
	local count = math.clamp(math.floor(size.Z / math.max(look.PlankWidth, 0.5)), 1, 200)
	local step = size.Z / count
	for i = 1, count do
		local z = -size.Z / 2 + (i - 0.5) * step
		local plank = Vector3.new(size.X, thick, step - 0.1)
		part(
			container,
			"Plank",
			plank,
			Vector3.new(0, top - thick / 2, z),
			Enum.Material.WoodPlanks,
			look.Deck
		)
		if i % 25 == 0 then
			params:Pause()
		end
	end
	local floatHeight = math.max(0.5, size.Y - thick)
	for _, side in { -1, 1 } do
		local x = side * (size.X / 2 - 0.6)
		local tube = Vector3.new(1.2, floatHeight, size.Z)
		local at = Vector3.new(x, top - thick - floatHeight / 2, 0)
		part(container, "Pontoon", tube, at, Enum.Material.Plastic, Color3.fromRGB(60, 64, 70))
		if look.Fenders then
			for z = -size.Z / 2 + 3, size.Z / 2 - 3, 8 do
				local where = Vector3.new(side * (size.X / 2 + 0.3), top - 1, z)
				local fender = part(
					container,
					"Fender",
					Vector3.new(0.6, 1.6, 0.6),
					where,
					Enum.Material.Rubber,
					Color3.new(0, 0, 0)
				)
				fender.CanCollide = false
			end
		end
	end
end

return Dock
