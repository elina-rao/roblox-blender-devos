--!strict
-- A tow line that stretches, shows its load and breaks. RopeConstraint alone cannot tell you the load.

export type Result = "slack" | "towing" | "straining" | "broken"

local TowLine = {}
TowLine.__index = TowLine
type Fields = {
	from: Attachment,
	to: Attachment,
	length: number,
	stiffness: number,
	breakLoad: number,
	load: number,
	pullFrom: VectorForce,
	pullTo: VectorForce,
	rope: RopeConstraint,
	broken: boolean,
}
export type Line = typeof(setmetatable({} :: Fields, TowLine))

local function pull(at: Attachment): VectorForce
	local force = Instance.new("VectorForce")
	force.RelativeTo = Enum.ActuatorRelativeTo.World
	force.Attachment0 = at
	force.Force = Vector3.zero
	force.Parent = at
	return force
end

-- strength: 1 is a normal line for the towed boat. The line stretches 10 % at a load equal to its weight.
function TowLine.new(from: Attachment, to: Attachment, length: number, strength: number): Line
	local towed = to.Parent :: BasePart
	local weight = towed.AssemblyMass * workspace.Gravity
	local rope = Instance.new("RopeConstraint") -- only for looks, and as a hard stop well past the break point
	rope.Attachment0, rope.Attachment1 = from, to
	rope.Length = length * 1.5
	rope.Visible = true
	rope.Thickness = 0.3
	rope.Parent = towed
	return setmetatable(
		{
			from = from,
			to = to,
			length = length,
			stiffness = weight / (length * 0.1),
			breakLoad = weight * 1.2 * strength,
			load = 0,
			pullFrom = pull(from),
			pullTo = pull(to),
			rope = rope,
			broken = false,
		} :: Fields,
		TowLine
	)
end

function TowLine.destroy(self: Line)
	self.broken = true
	self.rope:Destroy()
	self.pullFrom:Destroy()
	self.pullTo:Destroy()
end

function TowLine.step(self: Line): Result
	if self.broken then
		return "broken"
	end
	-- a boat that was despawned takes its attachment with it
	if not self.from:IsDescendantOf(workspace) or not self.to:IsDescendantOf(workspace) then
		TowLine.destroy(self)
		return "broken"
	end
	local gap = self.to.WorldPosition - self.from.WorldPosition
	local stretch = gap.Magnitude - self.length
	if stretch <= 0 then
		self.load = 0
		self.pullFrom.Force, self.pullTo.Force = Vector3.zero, Vector3.zero
		return "slack"
	end
	local a, b = self.from.Parent :: BasePart, self.to.Parent :: BasePart
	local along = gap.Unit
	local opening = (b:GetVelocityAtPosition(self.to.WorldPosition) - a:GetVelocityAtPosition(
		self.from.WorldPosition
	)):Dot(along)
	local lighter = math.min(a.AssemblyMass, b.AssemblyMass)
	self.load = math.max(0, stretch * self.stiffness + opening * lighter * 1.5)
	if self.load > self.breakLoad then
		TowLine.destroy(self)
		return "broken"
	end
	self.pullFrom.Force = along * self.load
	self.pullTo.Force = -along * self.load
	return if self.load > self.breakLoad * 0.7 then "straining" else "towing"
end

return TowLine
