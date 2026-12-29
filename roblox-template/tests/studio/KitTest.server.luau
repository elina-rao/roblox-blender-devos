--!strict
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local Kit = game:GetService("ReplicatedStorage"):WaitForChild("Kit") :: any
local Sea = require(Kit.Sea) :: any
local BoatRig = require(Kit.BoatRig) :: any
local TowLine = require(Kit.TowLine) :: any
local Helicopter = require(Kit.Helicopter) :: any

local function check(name: string, ok: boolean, detail: any)
	print(`KIT {if ok then "PASS" else "FAIL"} {name}: {detail}`)
end
local function block(size: Vector3, at: Vector3): Part
	local p = Instance.new("Part")
	p.Size, p.Position, p.CustomPhysicalProperties = size, at, PhysicalProperties.new(0.5, 0.3, 0.2)
	p.Parent = workspace
	p:SetNetworkOwner(nil)
	return p
end
local Y = 200 -- the sea of the test, high above the baseplate
local options = { draft = 2, topSpeed = 60, acceleration = 20, turnRate = 0.6, calmY = Y }
local function sail(
	rigs: { any },
	sea: any,
	seconds: number,
	throttle: number,
	steer: number,
	each: ((number) -> ())?
)
	local start = os.clock()
	while os.clock() - start < seconds do
		local _, dt = RunService.Stepped:Wait()
		for i, rig in rigs do
			rig:step(
				sea,
				workspace:GetServerTimeNow(),
				dt,
				if i == 1 then throttle else 0,
				if i == 1 then steer else 0
			)
		end
		if each then
			each(dt)
		end
	end
end

-- Independent groups run at the same time, far apart, so the whole test takes about 25 seconds.
local groups: { [string]: () -> () } = {}

groups.boat = function()
	-- Boat at rest, at speed, turning, in a gale
	local hull = block(Vector3.new(14, 6, 40), Vector3.new(0, Y + 4, 0))
	local rig = BoatRig.new(hull, options)
	local calm = Sea.state(0, 0)
	sail({ rig }, calm, 5, 0, 0)
	local bottom = hull.Position.Y - 3
	check(
		"boat floats at its draft",
		math.abs(bottom - (Y - 2)) < 0.3,
		`bottom {string.format("%.2f", bottom - Y)}, wanted -2`
	)
	sail({ rig }, calm, 12, 1, 0)
	local speed = hull.AssemblyLinearVelocity.Magnitude
	check("boat reaches top speed", speed > 50 and speed < 62, string.format("%.1f of 60", speed))
	local before = hull.CFrame.LookVector
	sail({ rig }, calm, 2, 1, 1)
	local turned = math.deg(math.acos(math.clamp(before:Dot(hull.CFrame.LookVector), -1, 1)))
	local right = before:Cross(hull.CFrame.LookVector).Y < 0
	check(
		"steer +1 turns to starboard",
		turned > 30 and right,
		string.format("%.0f degrees in 2 s, right=%s", turned, tostring(right))
	)
end

groups.gale = function()
	local hull = block(Vector3.new(14, 6, 40), Vector3.new(1000, Y + 1, 0))
	local rig = BoatRig.new(hull, options)
	local gale = Sea.state(8, 1)
	local worst = 1
	sail({ rig }, gale, 15, 0.4, 0, function()
		worst = math.min(worst, hull.CFrame.UpVector.Y)
	end)
	check(
		"boat stays upright in force 8",
		worst > 0.5,
		string.format("worst lean %.0f degrees", math.deg(math.acos(worst)))
	)
end

groups.tow = function()
	-- Tow
	local calm = Sea.state(0, 0)
	local hull = block(Vector3.new(14, 6, 40), Vector3.new(-1000, Y + 1, 0))
	local rig = BoatRig.new(hull, options)
	local casualty = block(Vector3.new(10, 5, 28), Vector3.new(-1000, Y + 1, 90))
	local towed = BoatRig.new(casualty, options)
	local stern, bow = Instance.new("Attachment"), Instance.new("Attachment")
	stern.Position, stern.Parent = Vector3.new(0, 1, 20), hull
	bow.Position, bow.Parent = Vector3.new(0, 1, -14), casualty
	local line = TowLine.new(stern, bow, 60, 1)
	local peak, state = 0, "slack"
	sail({ rig, towed }, calm, 14, 0.4, 0, function()
		state = line:step()
		peak = math.max(peak, line.load / line.breakLoad)
	end)
	check(
		"tow follows without breaking",
		state ~= "broken" and casualty.AssemblyLinearVelocity.Magnitude > 8,
		string.format(
			"%s, %.0f studs/s, peak load %.0f %%",
			state,
			casualty.AssemblyLinearVelocity.Magnitude,
			peak * 100
		)
	)
	hull.AssemblyLinearVelocity = hull.CFrame.LookVector * 140
	sail({ rig, towed }, calm, 3, 1, 0, function()
		state = line:step()
	end)
	check("a hard jerk breaks the line", state == "broken" and line.rope.Parent == nil, state)
end

groups.helicopter = function()
	-- Helicopter and winch
	local body = block(Vector3.new(8, 8, 26), Vector3.new(200, Y + 80, 0))
	local hook = block(Vector3.new(2, 2, 2), Vector3.new(205, Y + 72, 0))
	local craft = Helicopter.new(body, hook, 70)
	local function fly(seconds: number, stick: Vector3, yaw: number)
		local start = os.clock()
		while os.clock() - start < seconds do
			local _, dt = RunService.Stepped:Wait()
			craft:step(dt, stick, yaw)
		end
	end
	local height = body.Position.Y
	fly(3, Vector3.zero, 0)
	check(
		"helicopter hovers",
		math.abs(body.Position.Y - height) < 1,
		string.format("moved %.2f", body.Position.Y - height)
	)
	craft:setWinch(40)
	fly(8, Vector3.zero, 0)
	local hang = body.Position.Y - hook.Position.Y
	check("winch lowers", hang > 38 and hang < 48, string.format("%.1f studs below", hang))
	craft:setWinch(6)
	fly(8, Vector3.zero, 0)
	check(
		"winch lifts",
		body.Position.Y - hook.Position.Y < 16,
		string.format("%.1f studs below", body.Position.Y - hook.Position.Y)
	)
	fly(5, Vector3.new(0, 0, -1), 0)
	check(
		"helicopter flies forward, nose down",
		body.AssemblyLinearVelocity.Z < -55 and body.CFrame.LookVector.Y < -0.1,
		string.format("%.0f studs/s, nose %.2f", -body.AssemblyLinearVelocity.Z, body.CFrame.LookVector.Y)
	)
end

groups.rest = function()
	-- Procedural dock
	local model = Instance.new("ProceduralModel")
	model.Size = Vector3.new(8, 3, 40)
	model.Generator = Kit.DockGenerator
	model.Parent = workspace
	model:WaitForGenerationAsync()
	local function planks(): number
		local n = 0
		for _, d in model:GetDescendants() do
			n += if d.Name == "Plank" then 1 else 0
		end
		return n
	end
	local first = planks()
	model.Size = Vector3.new(8, 3, 80)
	task.wait(1)
	model:WaitForGenerationAsync()
	check(
		"dock rebuilds for a new size",
		first == 28 and planks() == 57,
		`{first} then {planks()} planks, error "{model.GenerationError}"`
	)

	-- Terrain slot
	local Paint = require(Kit.TerrainPaint) :: any
	workspace.Terrain:FillBlock(CFrame.new(0, 60, 400), Vector3.new(32, 16, 32), Enum.Material.Rock)
	local slot = Paint.newSlot(Enum.Material.Rock, Color3.fromRGB(70, 80, 85))
	local changed =
		Paint.repaint(Vector3.new(-16, 52, 384), Vector3.new(0, 68, 416), Enum.Material.Rock, slot)
	local back = workspace.Terrain:ReadVoxelChannels(
		Region3.new(Vector3.new(-8, 56, 396), Vector3.new(-4, 60, 400)),
		4,
		{ "SolidMaterialIndex" }
	) :: any
	check(
		"terrain slot paints one half",
		changed > 0 and back.SolidMaterialIndex[1][1][1] == slot,
		`slot {slot}, {changed} voxels`
	)

	-- Input, lever, sign, arrival
	local InputMap = require(Kit.InputMap) :: any
	local helm = InputMap.create("Helm", 2000, true, InputMap.HELM)
	check("helm has three actions", #helm:GetChildren() == 3, #helm:GetChildren())
	local Lever = require(Kit.Lever) :: any
	local handle = block(Vector3.new(1, 4, 1), Vector3.new(0, 20, 30))
	handle.Anchored = true
	check(
		"lever builds",
		Lever.new(handle, 90, function() end):IsA("DragDetector"),
		"built, not dragged by a player"
	)
	local player = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
	local ready = false
	require(Kit.Arrival :: any).whenReady(player, function()
		ready = true
	end)
	task.wait(2)
	check("player presence reaches Connected", ready, tostring(player.Presence))
	local Sign = require(Kit.SignText) :: any
	local text, why = Sign.submit(player, "Fjordvakt 1", 24)
	local again, second = Sign.submit(player, "Fjordvakt 2", 24)
	check(
		"sign text filters and limits",
		(text ~= nil or why ~= nil) and again == nil and second ~= nil,
		`{text} / {why} / {second}`
	)
	check("sign text refuses junk", Sign.submit(player, 5, 24) == nil, "number refused")
end

groups.more = function()
	-- Radio: wiring only. Nobody can hear a test, so sound quality needs two people with voice chat.
	local player = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
	local radio = (require(Kit.VoiceRadio) :: any).new()
	radio:join(player, "sea-1")
	local box = radio.box[player]
	local output = box:FindFirstChildOfClass("AudioDeviceOutput")
	check(
		"radio output is private",
		output.Player == player and output:FindFirstChildOfClass("Wire").Connected,
		"wired"
	)
	check("radio alone reaches nobody", radio:startTalking(player) == 0, "0 listeners")
	radio:leave(player)
	check("radio cleans up", box.Parent == nil and radio.member[player] == nil, "gone")

	-- Pathfinding link: an NPC crosses a gap that walking cannot
	local function slab(x: number): (Part, Attachment)
		local p = block(Vector3.new(30, 2, 30), Vector3.new(x, 40, -600))
		p.Anchored = true
		local a = Instance.new("Attachment")
		a.Position = Vector3.new(if x < 0 then 12 else -12, 1, 0)
		a.Parent = p
		return p, a
	end
	local _, a = slab(-40)
	local _, b = slab(40)
	local link = Instance.new("PathfindingLink")
	link.Attachment0, link.Attachment1, link.Label, link.IsBidirectional = a, b, "Ferry", true
	link.Parent = workspace
	task.wait(1.5) -- the navigation mesh needs a moment
	local path = game:GetService("PathfindingService"):CreatePath({ Costs = { Ferry = 2 } })
	path:ComputeAsync(Vector3.new(-50, 42, -600), Vector3.new(50, 42, -600))
	local used = false
	for _, w in path:GetWaypoints() do
		used = used or w.Label == "Ferry"
	end
	check("path uses the ferry link", path.Status == Enum.PathStatus.Success and used, path.Status.Name)

	-- Style sheet: one token drives many labels
	local tokens, sheet = Instance.new("StyleSheet"), Instance.new("StyleSheet")
	tokens:SetAttribute("Accent", Color3.fromRGB(255, 140, 0))
	local derive = Instance.new("StyleDerive")
	derive.StyleSheet, derive.Parent = tokens, sheet
	local rule = Instance.new("StyleRule")
	rule.Selector = "TextLabel.Alert"
	rule:SetProperty("TextColor3", "$Accent")
	rule.Parent = sheet
	check(
		"style rule accepts a token",
		rule:GetProperty("TextColor3") == "$Accent" and rule.SelectorError == "",
		rule.Selector
	)

	-- R15 joints after the avatar joint upgrade
	local character = player.Character or player.CharacterAdded:Wait()
	task.wait(1)
	local kinds = {}
	for _, d in character:GetDescendants() do
		if d:IsA("AnimationConstraint") or d:IsA("Motor6D") then
			kinds[d.ClassName] = (kinds[d.ClassName] or 0) + 1
		end
	end
	check(
		"joints found by class",
		next(kinds) ~= nil,
		`AnimationConstraint {kinds.AnimationConstraint or 0}, Motor6D {kinds.Motor6D or 0}`
	)
end

groups.review = function()
	-- Fixes from the 2026-12-28 review
	local calm = Sea.state(0, 0)
	local tug, wreck =
		block(Vector3.new(14, 6, 40), Vector3.new(-2000, Y + 1, 0)),
		block(Vector3.new(10, 5, 28), Vector3.new(-2000, Y + 1, 90))
	local stern, bow = Instance.new("Attachment"), Instance.new("Attachment")
	stern.Parent, bow.Parent = tug, wreck
	local rig = BoatRig.new(tug, options)
	local line = TowLine.new(stern, bow, 60, 1)
	sail({ rig }, calm, 1, 0, 0, function()
		line:step()
	end)
	wreck:Destroy()
	local ok, result = pcall(function()
		return line:step()
	end)
	check("tow survives a despawned boat", ok and result == "broken", result)
	local lever = block(Vector3.new(1, 4, 1), Vector3.new(0, 20, 60))
	lever.Anchored = true
	check(
		"lever refuses a half turn or more",
		not pcall((require(Kit.Lever) :: any).new, lever, 270, function() end),
		"270 degrees"
	)
end

groups.advanced = function()
	local Pack = require(Kit.Pack) :: any
	local layout =
		{ { name = "x", bits = 16, min = -2048, max = 2048 }, { name = "on", bits = 1, min = 0, max = 1 } }
	local packed = Pack.encode(layout, { { x = 12.5, on = 1 }, { x = -700, on = 0 } })
	local rows = Pack.decode(layout, packed, 2)
	check(
		"packed rows",
		buffer.len(packed) == 5 and math.abs(rows[2].x + 700) < 0.04,
		`{buffer.len(packed)} bytes`
	)

	-- Build a generated floor with real walls and let the engine find a way from the first room to every other.
	local Rooms = require(Kit.Rooms) :: any
	local at = Vector3.new(3000, 10, 0)
	local rooms, doors = Rooms.split(80, 60, 16, 7, 4)
	local floor = block(Vector3.new(80, 1, 60), at + Vector3.new(40, -0.5, 30))
	floor.Anchored = true
	local function wall(x: number, z: number, along: string)
		for _, door in doors do
			if door.along == along and math.abs(door.x - x) < 2.1 and math.abs(door.z - z) < 2.1 then
				return
			end
		end
		local size = if along == "x" then Vector3.new(2, 10, 1) else Vector3.new(1, 10, 2)
		block(size, at + Vector3.new(x, 5, z)).Anchored = true
	end
	for _, room in rooms do
		for x = room.x + 1, room.x + room.width - 1, 2 do
			wall(x, room.z, "x")
			wall(x, room.z + room.depth, "x")
		end
		for z = room.z + 1, room.z + room.depth - 1, 2 do
			wall(room.x, z, "z")
			wall(room.x + room.width, z, "z")
		end
	end
	task.wait(3) -- the navigation mesh needs a moment
	local function middle(room: any): Vector3
		return at + Vector3.new(room.x + room.width / 2, 1, room.z + room.depth / 2)
	end
	local reached = 0
	local path = game:GetService("PathfindingService"):CreatePath({ AgentRadius = 1.5, AgentCanJump = false })
	for i = 2, #rooms do
		path:ComputeAsync(middle(rooms[1]), middle(rooms[i]))
		if path.Status == Enum.PathStatus.Success then
			reached += 1
		end
	end
	check(
		"generated rooms can be walked",
		reached == #rooms - 1,
		`{reached} of {#rooms - 1} rooms, {#doors} doors`
	)
end

local waiting = 0
for name, group in groups do
	waiting += 1
	task.spawn(function()
		local ok, err = pcall(group)
		check(`group {name} finished`, ok, err or "no error")
		waiting -= 1
	end)
end
while waiting > 0 do
	task.wait(0.2)
end
print("KIT DONE")
