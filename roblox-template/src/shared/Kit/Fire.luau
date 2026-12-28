--!strict
-- Fire on a grid. One cell is one room corner, one car or one deck section. The server ticks it a few times a second.

export type Cell = { fuel: number, heat: number, burning: boolean }
export type Grid = { width: number, height: number, cells: { Cell } }

local IGNITE = 60
local Fire = {}

function Fire.new(width: number, height: number, fuel: number): Grid
	local cells: { Cell } = {}
	for i = 1, width * height do
		cells[i] = { fuel = fuel, heat = 0, burning = false }
	end
	return { width = width, height = height, cells = cells }
end

function Fire.at(grid: Grid, x: number, y: number): Cell?
	if x < 1 or y < 1 or x > grid.width or y > grid.height then
		return nil
	end
	return grid.cells[(y - 1) * grid.width + x]
end

function Fire.ignite(grid: Grid, x: number, y: number)
	local cell = Fire.at(grid, x, y)
	if cell and cell.fuel > 0 then
		cell.heat = 100
		cell.burning = true
	end
end

-- wind: extra spread per side, for example { x = 1, y = 0 } pushes the fire towards +x.
function Fire.tick(grid: Grid, dt: number, wind: { x: number, y: number })
	local gain = table.create(#grid.cells, 0)
	for y = 1, grid.height do
		for x = 1, grid.width do
			local i = (y - 1) * grid.width + x
			if grid.cells[i].burning then
				for _, step in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
					local nx, ny = x + step[1], y + step[2]
					if Fire.at(grid, nx, ny) then
						local push = 1 + math.max(-0.8, step[1] * wind.x + step[2] * wind.y)
						gain[(ny - 1) * grid.width + nx] += 4 * push * dt
					end
				end
			end
		end
	end
	for i, cell in grid.cells do
		if cell.burning then
			cell.fuel = math.max(0, cell.fuel - 1.5 * dt)
			cell.heat = math.min(100, cell.heat + 10 * dt)
			if cell.fuel == 0 then
				cell.burning = false
			end
		elseif cell.fuel > 0 then
			cell.heat = math.max(0, cell.heat + gain[i] - 1 * dt)
			cell.burning = cell.heat >= IGNITE
		else
			cell.heat = math.max(0, cell.heat - 5 * dt)
		end
	end
end

-- Water cools first and puts out second, so one splash is not enough. Returns true when the cell went out.
function Fire.water(grid: Grid, x: number, y: number, litres: number): boolean
	local cell = Fire.at(grid, x, y)
	if not cell then
		return false
	end
	cell.heat = math.max(0, cell.heat - litres * 2)
	if cell.burning and cell.heat < IGNITE * 0.5 then
		cell.burning = false
		return true
	end
	return false
end

function Fire.burning(grid: Grid): number
	local count = 0
	for _, cell in grid.cells do
		count += if cell.burning then 1 else 0
	end
	return count
end

return Fire
