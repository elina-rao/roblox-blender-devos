--!strict
-- Floats and drives one hull on the scripted sea. Step it on whichever machine owns the hull's physics.
-- The bow points along -Z of the hull part. Do not put the hull in terrain water as well: it would float twice.
local Sea = require("./Sea")

export type Options = {
	draft: number, -- how deep it sits at rest, studs
	topSpeed: number, -- studs per second
	acceleration: number,
	turnRate: number, -- radians per second at speed
	calmY: number, -- height of the still sea
}
type Float = { attachment: Attachment, force: VectorForce }

local DAMPING = 0.6
local SIDE_DRAG = 2.5 -- a keel: sideways drag is many times the forward drag

local BoatRig = {}
BoatRig.__index = BoatRig
type Fields = {
	hull: BasePart,
	options: Options,
	floats: { Float },
	drive: VectorForce,
	turn: Torque,
	wet: number,
}
export type Rig = typeof(setmetatable({} :: Fields, BoatRig))

function BoatRig.new(hull: BasePart, options: Options): Rig
	local half = hull.Size / 2
	local floats: { Float } = {}
	for _, corner in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 }, { 0, 0 } } do
		local attachment = Instance.new("Attachment")
		attachment.Name = "Float"
		attachment.Position = Vector3.new(corner[1] * half.X * 0.8, -half.Y, corner[2] * half.Z * 0.8)
		attachment.Parent = hull
		local force = Instance.new("VectorForce")
		force.RelativeTo = Enum.ActuatorRelativeTo.World
		force.Attachment0 = attachment
		force.Force = Vector3.zero
		force.Parent = attachment
		table.insert(floats, { attachment = attachment, force = force })
	end
	local centre = Instance.new("Attachment")
	centre.Name = "Drive"
	centre.Parent = hull
	local drive = Instance.new("VectorForce")
	drive.RelativeTo = Enum.ActuatorRelativeTo.World
	drive.ApplyAtCenterOfMass = true
	drive.Attachment0 = centre
	drive.Force = Vector3.zero
	drive.Parent = centre
	local turn = Instance.new("Torque")
	turn.RelativeTo = Enum.ActuatorRelativeTo.World
	turn.Attachment0 = centre
	turn.Torque = Vector3.zero
	turn.Parent = centre
	return setmetatable(
		{ hull = hull, options = options, floats = floats, drive = drive, turn = turn, wet = 0 } :: Fields,
		BoatRig
	)
end

-- throttle and steer: -1 to 1, already validated. t: workspace:GetServerTimeNow().
function BoatRig.step(self: Rig, sea: Sea.State, t: number, dt: number, throttle: number, steer: number)
	local hull, options = self.hull, self.options
	local mass = hull.AssemblyMass
	local share = mass / #self.floats
	local stiffness = share * workspace.Gravity / options.draft
	local damping = 2 * DAMPING * math.sqrt(stiffness * share)
	local wet = 0
	for _, float in self.floats do
		local p = float.attachment.WorldPosition
		local surface = Sea.heightAt(sea, p.X, p.Z, t)
		local depth = options.calmY + surface - p.Y
		local lift = 0
		if depth > 0 then
			wet += 1
			local rise = (surface - Sea.heightAt(sea, p.X, p.Z, t - dt)) / dt
			local speed = hull:GetVelocityAtPosition(p).Y - rise
			lift = math.max(0, math.min(depth, options.draft * 3) * stiffness - speed * damping)
		end
		float.force.Force = Vector3.new(0, lift, 0)
	end
	self.wet = wet / #self.floats

	-- A propeller in the air does nothing, so everything below scales with how much of the hull is wet.
	local look, right = hull.CFrame.LookVector, hull.CFrame.RightVector
	local forward = Vector3.new(look.X, 0, look.Z).Unit
	local side = Vector3.new(right.X, 0, right.Z).Unit
	local velocity = hull.AssemblyLinearVelocity
	local ahead, across = velocity:Dot(forward), velocity:Dot(side)
	local push = throttle * options.acceleration - ahead * options.acceleration / options.topSpeed
	self.drive.Force = (forward * push - side * across * SIDE_DRAG) * mass * self.wet

	local spin = hull.AssemblyAngularVelocity
	local inertia = mass * (hull.Size.X ^ 2 + hull.Size.Z ^ 2) / 12
	local bite = math.clamp(ahead / (options.topSpeed * 0.3), -1, 1) -- no turning on the spot
	local yaw = -steer * options.turnRate * bite - spin.Y
	self.turn.Torque = Vector3.new(-spin.X * 0.8, yaw * 3, -spin.Z * 0.8) * inertia * self.wet
end

return BoatRig
