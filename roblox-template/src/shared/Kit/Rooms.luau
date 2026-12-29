--!strict
-- Splits a floor into rooms with doors. The same seed always gives the same floor, and every room can be reached.
local Rooms = {}

export type Room = { x: number, z: number, width: number, depth: number }
export type Door = { x: number, z: number, along: "x" | "z", a: Room, b: Room }

-- Own generator, so a seed gives the same floor in Studio, on a server and in tests.
function Rooms.random(seed: number): () -> number
	local state = seed % 2147483647
	if state == 0 then
		state = 1
	end
	return function()
		state = state * 48271 % 2147483647
		return state / 2147483647
	end
end

local function touches(room: Room, x: number, z: number): boolean
	return x >= room.x and x <= room.x + room.width and z >= room.z and z <= room.z + room.depth
end

-- width and depth are in studs, whole multiples of grid. No room gets a side shorter than smallest.
function Rooms.split(
	width: number,
	depth: number,
	smallest: number,
	seed: number,
	grid: number
): ({ Room }, { Door })
	assert(
		width % grid == 0 and depth % grid == 0 and smallest % grid == 0 and smallest >= 2 * grid,
		"sizes must fit the grid"
	)
	assert(width >= smallest and depth >= smallest, "the floor is smaller than one room")
	local random = Rooms.random(seed)
	local rooms: { Room } = {}
	local walls: { { along: "x" | "z", at: number, from: number, to: number } } = {}

	local function cut(room: Room)
		local alongX = if room.width == room.depth then random() < 0.5 else room.width < room.depth
		local length = if alongX then room.depth else room.width
		local choices = (length - 2 * smallest) / grid
		if choices < 0 then
			table.insert(rooms, room)
			return
		end
		local first = smallest + math.floor(random() * (choices + 1)) * grid
		if alongX then
			table.insert(
				walls,
				{ along = "x" :: "x", at = room.z + first, from = room.x, to = room.x + room.width }
			)
			cut({ x = room.x, z = room.z, width = room.width, depth = first })
			cut({ x = room.x, z = room.z + first, width = room.width, depth = room.depth - first })
		else
			table.insert(
				walls,
				{ along = "z" :: "z", at = room.x + first, from = room.z, to = room.z + room.depth }
			)
			cut({ x = room.x, z = room.z, width = first, depth = room.depth })
			cut({ x = room.x + first, z = room.z, width = room.width - first, depth = room.depth })
		end
	end
	cut({ x = 0, z = 0, width = width, depth = depth })

	-- One door in every wall that was made joins the two halves, so the whole floor stays connected.
	local doors: { Door } = {}
	for _, wall in walls do
		local spots: { Door } = {}
		for middle = wall.from + grid, wall.to - grid, grid / 2 do
			local a: Room?, b: Room? = nil, nil
			for _, room in rooms do
				local before, after, start, finish
				if wall.along == "x" then
					before, after = room.z + room.depth == wall.at, room.z == wall.at
					start, finish = room.x, room.x + room.width
				else
					before, after = room.x + room.width == wall.at, room.x == wall.at
					start, finish = room.z, room.z + room.depth
				end
				if middle - grid / 2 >= start and middle + grid / 2 <= finish then
					a, b = if before then room else a, if after then room else b
				end
			end
			if a and b then
				local x, z =
					if wall.along == "x" then middle else wall.at,
					if wall.along == "x" then wall.at else middle
				table.insert(spots, { x = x, z = z, along = wall.along, a = a, b = b })
			end
		end
		assert(#spots > 0, "no place for a door")
		table.insert(doors, spots[1 + math.floor(random() * #spots)])
	end
	return rooms, doors
end

-- The room that holds a point, or nil outside the floor.
function Rooms.at(rooms: { Room }, x: number, z: number): Room?
	for _, room in rooms do
		if touches(room, x, z) then
			return room
		end
	end
	return nil
end

return Rooms
