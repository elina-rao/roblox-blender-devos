--!strict
-- The work both versions do: a ray straight down, then some arithmetic.
-- RaycastParams must be ready before the parallel part: changing them there is an error.
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = { workspace:WaitForChild("TestFloor") }

return function(x: number, z: number, steps: number): number
	local hit = workspace:Raycast(Vector3.new(x, 500, z), Vector3.new(0, -1000, 0), params)
	local value = if hit then hit.Position.Y else 0
	for i = 1, steps do
		value += math.noise(x * 0.1, z * 0.1, i) * 0.001
	end
	return value
end
