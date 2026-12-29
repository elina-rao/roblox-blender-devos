--!strict
-- Rescue helicopter: holds the velocity you ask for, leans into it, and has a winch with a real hanging load.

local Helicopter = {}
Helicopter.__index = Helicopter
type Fields = {
	body: BasePart,
	move: LinearVelocity,
	level: AlignOrientation,
	winch: RopeConstraint,
	heading: number,
	maxSpeed: number,
}
export type Craft = typeof(setmetatable({} :: Fields, Helicopter))

function Helicopter.new(body: BasePart, hook: BasePart, maxSpeed: number): Craft
	local centre = Instance.new("Attachment")
	centre.Parent = body
	local move = Instance.new("LinearVelocity")
	move.Attachment0 = centre
	move.RelativeTo = Enum.ActuatorRelativeTo.World
	move.VectorVelocity = Vector3.zero
	-- Enough to lift itself and a load, not enough to act like a wall.
	move.MaxForce = (body.AssemblyMass + hook.AssemblyMass) * workspace.Gravity * 4
	move.Parent = body
	local level = Instance.new("AlignOrientation")
	level.Mode = Enum.OrientationAlignmentMode.OneAttachment
	level.Attachment0 = centre
	level.MaxTorque = math.huge
	level.Responsiveness = 8
	level.Parent = body
	local top, bottom = Instance.new("Attachment"), Instance.new("Attachment")
	top.Position = Vector3.new(body.Size.X / 2 + 1, -body.Size.Y / 2, 0) -- over the side door
	top.Parent = body
	bottom.Position = Vector3.new(0, hook.Size.Y / 2, 0)
	bottom.Parent = hook
	local winch = Instance.new("RopeConstraint")
	winch.Attachment0, winch.Attachment1 = top, bottom
	winch.Length = 4
	winch.Visible = true
	winch.WinchEnabled = true
	winch.WinchForce = math.huge
	winch.WinchSpeed = 6
	winch.WinchTarget = 4
	winch.Parent = body
	return setmetatable(
		{
			body = body,
			move = move,
			level = level,
			winch = winch,
			heading = select(2, body.CFrame:ToOrientation()),
			maxSpeed = maxSpeed,
		} :: Fields,
		Helicopter
	)
end

-- stick: x = right, z = back, y = up, each -1 to 1. yaw: -1 to 1. Step on the machine that owns the physics.
function Helicopter.step(self: Craft, dt: number, stick: Vector3, yaw: number)
	self.heading -= yaw * 1.2 * dt
	local facing = CFrame.Angles(0, self.heading, 0)
	local wanted = facing * (Vector3.new(stick.X, stick.Y * 0.5, stick.Z) * self.maxSpeed)
	self.move.VectorVelocity = self.move.VectorVelocity:Lerp(wanted, 1 - math.exp(-1.5 * dt)) -- weight in the controls
	self.level.CFrame = facing * CFrame.Angles(stick.Z * 0.3, 0, -stick.X * 0.3)
end

-- length: 4 to 120 studs of cable.
function Helicopter.setWinch(self: Craft, length: number)
	self.winch.WinchTarget = math.clamp(length, 4, 120)
end

return Helicopter
