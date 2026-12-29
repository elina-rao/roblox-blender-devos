--!strict
-- Gives one area its own terrain look (for example wet harbour rock) without changing that material everywhere.
local TerrainPaint = {}

function TerrainPaint.newSlot(base: Enum.Material, tint: Color3, variant: string?): number?
	local terrain = workspace.Terrain
	for index = 23, 63 do -- 0 to 22 are air, water and the default materials
		if terrain:GetMaterialSlot(index) == nil then
			terrain:SetMaterialSlot(index, base, variant or "", tint)
			return index
		end
	end
	return nil
end

-- Repaints one material inside a box. Returns how many voxels changed. Keep boxes below about 256 studs a side.
function TerrainPaint.repaint(from: Vector3, to: Vector3, old: Enum.Material, slot: number): number
	local region = Region3.new(from:Min(to), from:Max(to)):ExpandToGrid(4)
	local ids = { "SolidMaterial", "SolidMaterialIndex", "SolidOccupancy" }
	local voxels = workspace.Terrain:ReadVoxelChannels(region, 4, ids) :: any
	local changed = 0
	for x = 1, voxels.Size.X do
		for y = 1, voxels.Size.Y do
			for z = 1, voxels.Size.Z do
				if voxels.SolidMaterial[x][y][z] == old then
					voxels.SolidMaterialIndex[x][y][z] = slot
					changed += 1
				end
			end
		end
	end
	workspace.Terrain:WriteVoxelChannels(region, 4, {
		SolidMaterialIndex = voxels.SolidMaterialIndex,
		SolidOccupancy = voxels.SolidOccupancy,
	})
	return changed
end

return TerrainPaint
