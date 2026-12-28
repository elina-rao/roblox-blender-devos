--!strict
-- Search planning on a flat map. Points are {x, z} in studs. Headings are radians, 0 = +X.

export type Point = { x: number, z: number }

local Search = {}

-- Where the person has probably drifted to: current plus a share of the wind (leeway).
function Search.datum(last: Point, seconds: number, current: Point, wind: Point, leeway: number): Point
	return {
		x = last.x + (current.x + wind.x * leeway) * seconds,
		z = last.z + (current.z + wind.z * leeway) * seconds,
	}
end

-- Small area, good last position. Legs: 1, 1, 2, 2, 3, 3 ... times the spacing.
function Search.expandingSquare(datum: Point, spacing: number, legs: number, heading: number): { Point }
	local points = { datum }
	local x, z = datum.x, datum.z
	for leg = 1, legs do
		local length = math.ceil(leg / 2) * spacing
		local angle = heading + (leg - 1) * math.pi / 2
		x += math.cos(angle) * length
		z += math.sin(angle) * length
		table.insert(points, { x = x, z = z })
	end
	return points
end

-- Very good last position. Three triangles that cross the datum, so the most likely spot is searched three times.
function Search.sector(datum: Point, radius: number, heading: number): { Point }
	local points = { datum }
	for _, degrees in { 0, 60, -1, 240, 300, -1, 120, 180, -1 } do
		if degrees < 0 then
			table.insert(points, datum)
		else
			local angle = heading + math.rad(degrees)
			table.insert(
				points,
				{ x = datum.x + math.cos(angle) * radius, z = datum.z + math.sin(angle) * radius }
			)
		end
	end
	return points
end

-- Large area, poor last position. Several boats can take one strip each.
function Search.parallel(centre: Point, width: number, length: number, spacing: number): { Point }
	local points: { Point } = {}
	local rows = math.max(1, math.floor(width / spacing))
	for row = 1, rows do
		local z = centre.z - width / 2 + (row - 0.5) * (width / rows)
		local a = { x = centre.x - length / 2, z = z }
		local b = { x = centre.x + length / 2, z = z }
		if row % 2 == 0 then
			a, b = b, a
		end
		table.insert(points, a)
		table.insert(points, b)
	end
	return points
end

-- Chance that one pass finds the target. sweepWidth shrinks at night, in rain and in high waves.
function Search.chance(sweepWidth: number, spacing: number): number
	return 1 - math.exp(-sweepWidth / math.max(spacing, 0.01))
end

return Search
