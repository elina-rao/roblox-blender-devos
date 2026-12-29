--!strict
-- Compares one script with several Actors on the same work. Prints PARALLEL lines.
local COUNT, SIDE, ACTORS = 20000, 200, 16
local folder = script.Parent
local floor = Instance.new("Part")
floor.Name, floor.Size, floor.Anchored = "TestFloor", Vector3.new(400, 1, 400), true
floor.Position = Vector3.new(100, 20, 100)
floor.Parent = workspace
local height = require(folder.Heights) :: any

local actors: { Actor } = {}
for i = 1, ACTORS do
	local actor = folder.Worker:Clone()
	actor.Name = "Worker" .. i
	actor.Script.Enabled = true
	actor.Parent = folder
	actors[i] = actor
end
for _, actor in actors do
	while not actor:GetAttribute("Ready") do
		task.wait()
	end
end
task.wait(1)

local function ms(seconds: number): number
	return math.round(seconds * 1000)
end
local function share(i: number): (number, number)
	return math.floor((i - 1) * COUNT / ACTORS) + 1, math.floor(i * COUNT / ACTORS)
end

for _, steps in { 0, 50, 200, 1000 } do
	local start = os.clock()
	local serial = table.create(COUNT)
	for i = 1, COUNT do
		serial[i] = height(i % SIDE, math.floor(i / SIDE), steps)
	end
	local line = `PARALLEL {steps} steps per item: one script {ms(os.clock() - start)} ms`
	task.wait(0.3)

	for _, topic in { "Each", "Packed" } do
		local results = SharedTable.new({ done = 0 }) :: any
		start = os.clock()
		for i, actor in actors do
			local first, last = share(i)
			actor:SendMessage(topic, results, i, first, last, SIDE, steps)
		end
		while results.done < ACTORS do
			task.wait()
		end
		local values = table.create(COUNT)
		for i = 1, ACTORS do
			local first, last = share(i)
			local data = if topic == "Packed" then buffer.fromstring(results[i]) else nil
			for item = first, last do
				values[item] = if data then buffer.readf64(data, (item - first) * 8) else results[item]
			end
		end
		local time, different = os.clock() - start, 0
		for i = 1, COUNT do
			if values[i] ~= serial[i] then
				different += 1
			end
		end
		line ..= `, {topic} {ms(time)} ms ({different} different)`
		task.wait(0.3)
	end
	print(line)
end
print("PARALLEL DONE")
