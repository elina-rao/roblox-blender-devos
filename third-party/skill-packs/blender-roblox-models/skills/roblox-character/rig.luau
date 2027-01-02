-- Joins the limbs of one character into a Roblox R15 character. body.py fills in the numbers: run export/<Name>_rig.luau, not this file.
-- In Studio (Edit), after install.luau has put the limbs in ReplicatedStorage.Models. The character goes to ReplicatedStorage.Characters.
local NAME, MODELS, TARGET = "NAME", game.ReplicatedStorage.Models, "Characters"
local SCALE = 1
-- limb, joint, the limb it hangs on, place of the joint, middle of the limb, size of the limb
local LIMBS = {
	--ROWS
}

local character = Instance.new("Model")
character.Name = NAME
local function part(name: string, place: Vector3, size: Vector3): Part
	local made = Instance.new("Part")
	made.Name, made.Size, made.Position = name, size, place
	made.Transparency, made.CanCollide, made.CanTouch = 1, false, false
	made.Parent = character
	return made
end

local hips = LIMBS[1][5] -- the height of the first joint: Roblox keeps the bottom of the root part this far above the ground
local parts = { HumanoidRootPart = part("HumanoidRootPart", Vector3.new(0, hips + SCALE, 0), Vector3.new(2, 2, 1) * SCALE) }
for _, row in LIMBS do
	local name, joint, on, jx, jy, jz, x, y, z, w, h, d = table.unpack(row)
	local limb, spot = part(name, Vector3.new(x, y, z), Vector3.new(w, h, d)), Vector3.new(jx, jy, jz)
	parts[name] = limb
	local motor = Instance.new("Motor6D")
	motor.Name, motor.Part0, motor.Part1 = joint, parts[on], limb
	motor.C0, motor.C1 = CFrame.new(spot - parts[on].Position), CFrame.new(spot - limb.Position)
	motor.Parent = limb

	local look = assert(MODELS:FindFirstChild(NAME .. "_" .. name), `{NAME}_{name} is not in {MODELS:GetFullName()}`):Clone()
	for _, mesh in look:GetDescendants() do
		if mesh:IsA("BasePart") then
			mesh.Anchored, mesh.Massless = false, true
			local weld = Instance.new("WeldConstraint")
			weld.Part0, weld.Part1, weld.Parent = limb, mesh, mesh
		end
	end
	look.Name = "Look"
	look.Parent = limb
end
for side, x in { Left = -1, Right = 1 } do -- where a tool is held
	local grip = Instance.new("Attachment")
	grip.Name, grip.CFrame, grip.Parent = side .. "GripAttachment", CFrame.Angles(math.rad(-90), 0, 0), parts[side .. "Hand"]
end

local humanoid = Instance.new("Humanoid")
humanoid.RigType, humanoid.HipHeight, humanoid.AutomaticScalingEnabled = Enum.HumanoidRigType.R15, hips, false
humanoid.Parent = character
Instance.new("Animator").Parent = humanoid
character.PrimaryPart = parts.HumanoidRootPart

-- Roblox's own movements, read from its standard character, so no number here can go out of date.
local moves = Instance.new("Folder")
moves.Name, moves.Parent = "Moves", character
local standard = game:GetService("Players"):CreateHumanoidModelFromDescriptionAsync(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R15)
for _, name in { "idle", "walk", "run", "jump", "fall" } do
	local move = standard:FindFirstChild("Animate"):FindFirstChild(name):FindFirstChildWhichIsA("Animation"):Clone()
	move.Name, move.Parent = name, moves
end
standard:Destroy()

local folder = game.ReplicatedStorage:FindFirstChild(TARGET) or Instance.new("Folder")
folder.Name, folder.Parent = TARGET, game.ReplicatedStorage
local old = folder:FindFirstChild(NAME)
if old then
	old:Destroy()
end
character.Parent = folder
return `{NAME}: {character:GetExtentsSize()} studs, {#character:GetDescendants()} objects, hips at {hips}`
