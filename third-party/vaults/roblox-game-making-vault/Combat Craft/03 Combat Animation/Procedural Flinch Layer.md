---
tags: [combat-animation, procedural, flinch, motor6d, transform, springs, r6, luau]
source_confidence: medium (Transform timing from Roblox docs; spring and compose pattern from the LihFolk reference project; R6 counter-rotation and all amplitudes are our rule of thumb; code untested)
updated: 2026-11-05
---
# Procedural Flinch Layer

> [!tldr]
> - A **procedural flinch** is a damped spring kick on the R6 joints (RootJoint, Neck, shoulders), written on top of whatever clip is playing. It needs no clips, never repeats, follows the exact hit direction, and layers over attacks with hyperarmor and over the stun loop. Use it **alone** for cheap reactions (blocked hits, mobs, chip damage) or **as a layer** on top of directional clips ([[Directional Hit Reactions on R6]]).
> - Roblox docs: `Motor6D.Transform` is the CFrame the Animator manipulates. Writes are not applied immediately but **in a batch after `RunService.PreSimulation`, just before physics**, and the Animator usually overwrites it every frame. So: **compose in `PreSimulation`, every frame**, and restore your base in `PreAnimation` so joints that no clip keys don't accumulate.
> - Express the kick in the **parent part's axes** and conjugate by the joint's C0 rotation: `Transform = (C0rot⁻¹ · R · C0rot) · animated`. R6 C0s are rotated (RootJoint and Neck C0s swap the Y and Z axes), so a raw `CFrame.Angles` on `Transform` tilts the wrong way.
> - **R6 catch:** the RootJoint pivots at the torso centre and the legs hang off the torso, so tilting the RootJoint swings the legs too. Counter-rotate both hips by the inverse kick (or keep RootJoint kicks under about 10°).
> - Cosmetic only. Every client runs it locally from the replicated hit event. The server never runs it and hitboxes never depend on it.

## When to use which

| Situation | Clip | Procedural | Both |
|---|---|---|---|
| Blocked hit, chip damage | | Yes (Neck 8 to 12°, arms) | |
| Hit while the victim has hyperarmor (attack keeps playing) | | Yes: the only way to show it | |
| M1 flinch, PvP player | Directional clip | | Light kick for variety |
| Re-hit during a stun loop | | Yes: avoids the stun-over-flinch priority problem in [[Hit Reactions and Stun]] | |
| Heavy, launch, knockdown | Clip | | Optional on Neck only |
| Crowds of NPCs | | Yes | |
| Ragdolled or knocked bodies | No | No (motors are disabled or the body is down) | |

The Game Developer article on hit effects describes the same split for an action game: enemy attacks often can't be cancelled by player hits, so additive shakes show the hit while the attack continues.

## Roblox rules (docs)

- `Motor6D.Transform`: the internal CFrame changed when the motor is animated. The docs recommend it over `C0`/`C1` for custom animation.
- Transform changes are applied as a batch in a parallel job **after `RunService.PreSimulation`**, immediately before physics. A `C0` write applies at once.
- With an Animator present, `Transform` is usually overwritten every frame. Writing it in `PreRender` or `Heartbeat` does nothing visible on keyed joints.
- Joint relation used by [[Two-handed Grips on R6]]: `Part0.CFrame * C0 * Transform == Part1.CFrame * C1`.
- Frame order (RunService docs, summarised in the LihFolk note "Frame Order and RunService Timing"): PreRender → render → **PreAnimation** → Animator step → **PreSimulation** → Transform batch → physics → PostSimulation → Heartbeat.
- On frames where the Animator skipped evaluation (`Animator.EvaluationThrottled` true, per LihFolk; check the docs), skip the layer.
- LihFolk reports a known issue: with `Workspace.UseFixedSimulation` (Server Authority), Transform writes may not take effect while an animation plays. Retest this layer before adopting Server Authority.

## The maths

1. **Push direction** in the victim root's space: `p = root.CFrame:VectorToObjectSpace((root.Position - attackerPos) * (1, 0, 1)).Unit`.
2. **Tip axis:** `axis = Y × p`. A positive rotation about it moves the top of the body along the push. Check: attacker in front, push towards +Z (backwards), axis = +X, so the top tips back.
3. **Spring per joint:** rotation vector `x` (radians, in parent axes), velocity `v`. A hit adds `v += axis * impulse` (a velocity kick, never a position jump). Step with `a = -ω²x - 2ζωv`, where `ω = 2πf`.
4. **Peak angle from impulse:** for ζ ≈ 0.5 the peak of an impulse response is about `0.55 · v₀ / ω`. To aim for a peak angle, use `v₀ = peak · ω / 0.55`.
5. **Compose:** `R = CFrame.fromAxisAngle(x.Unit, |x|)`, `B = C0 rotation`, `Transform = (B:Inverse() * R * B) * animatedTransform`. Multiplying on the **left** rotates the animated pose about the joint in the parent's axes, so the clip is preserved underneath.
6. **Hip counter-rotation:** apply `-x_root` (scaled 0.8 to 1) to Left Hip and Right Hip so the legs stay roughly planted while the torso tilts. The pivots differ (torso centre versus hip), so the feet still slide slightly. Keep the RootJoint peak small.

## Rule-of-thumb tuning (60 fps feel, R6)

| Joint | Peak at strength 1 | f (Hz) | ζ | Max clamp | Notes |
|---|---|---|---|---|---|
| RootJoint | 9° | 5 | 0.45 | 18° | Hips counter-rotate |
| Neck | 18° | 4 | 0.4 | 35° | Head snaps more than the spine: overlap for free |
| Left/Right Shoulder | 22° | 3 | 0.35 | 45° | Loose arms wobble on. Skip the weapon arm if it clips |
| Left/Right Hip | −x of RootJoint | n/a | n/a | n/a | Driven, not sprung |

Strength multipliers: blocked 0.5, Light 0.8, Medium 1.0, Heavy 1.4 (cap). Add 20 to 25% random noise per joint (LihFolk's enemy layer used 25%). The LihFolk reference project's enemy layer used head 5.5 rad/s and spine 3.2 rad/s as raw impulses with a 6 Hz, ζ 0.5 root spring. Those are impulses, not peaks, at different frequencies; the table above is our own starting point, so tune by eye.

## Code (client, strict Luau, UNTESTED)

```lua
--!strict
-- StarterPlayerScripts/Combat/ProceduralFlinch.luau
-- UNTESTED sketch. Cosmetic spring flinch over R6 animation. One instance per visible character.
local RunService = game:GetService("RunService")

local ProceduralFlinch = {}

type Joint = {
	motor: Motor6D,
	rest: CFrame,        -- rotation-only part of C0
	x: Vector3,          -- rotation vector (rad), parent axes
	v: Vector3,          -- angular velocity (rad/s)
	omega: number,
	zeta: number,
	peak: number,        -- rad at strength 1
	maxAngle: number,    -- rad clamp
	base: CFrame?,       -- animated Transform we composed onto this frame
}

export type Rig = {
	root: BasePart,
	animator: Animator,
	spring: { Joint },
	rootJoint: Joint,
	hips: { Joint },     -- driven by -rootJoint.x, no spring of their own
	awake: boolean,
}

local function makeJoint(motor: Motor6D, peakDeg: number, hz: number, zeta: number, maxDeg: number): Joint
	return {
		motor = motor,
		rest = motor.C0.Rotation,
		x = Vector3.zero,
		v = Vector3.zero,
		omega = 2 * math.pi * hz,
		zeta = zeta,
		peak = math.rad(peakDeg),
		maxAngle = math.rad(maxDeg),
		base = nil,
	}
end

function ProceduralFlinch.new(character: Model): Rig?
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local torso = character:FindFirstChild("Torso") :: BasePart?
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	if not (root and torso and animator) then return nil end
	local function m(parent: Instance, name: string): Motor6D?
		return parent:FindFirstChild(name) :: Motor6D?
	end
	local rj, neck = m(root, "RootJoint"), m(torso, "Neck")
	local ls, rs = m(torso, "Left Shoulder"), m(torso, "Right Shoulder")
	local lh, rh = m(torso, "Left Hip"), m(torso, "Right Hip")
	if not (rj and neck and ls and rs and lh and rh) then return nil end
	local rootJoint = makeJoint(rj, 9, 5, 0.45, 18)
	return {
		root = root,
		animator = animator,
		rootJoint = rootJoint,
		spring = {
			rootJoint,
			makeJoint(neck, 18, 4, 0.4, 35),
			makeJoint(ls, 22, 3, 0.35, 45),
			makeJoint(rs, 22, 3, 0.35, 45),
		},
		hips = { makeJoint(lh, 0, 1, 1, 18), makeJoint(rh, 0, 1, 1, 18) },
		awake = false,
	}
end

-- strength: 0.5 blocked, 0.8 light, 1 medium, up to 1.4 heavy.
function ProceduralFlinch.kick(rig: Rig, fromPos: Vector3, strength: number, seed: number)
	local push = (rig.root.Position - fromPos) * Vector3.new(1, 0, 1)
	if push.Magnitude < 0.05 then push = -rig.root.CFrame.LookVector end
	local p = rig.root.CFrame:VectorToObjectSpace(push.Unit)
	local axis = Vector3.yAxis:Cross(p)
	if axis.Magnitude < 1e-3 then return end
	axis = axis.Unit
	local rng = Random.new(seed) -- same seed on every client: same wobble
	local k = math.clamp(strength, 0, 1.4)
	for _, j in rig.spring do
		local impulse = j.peak * j.omega / 0.55 * k
		local noise = Vector3.new(rng:NextNumber() - 0.5, rng:NextNumber() - 0.5, rng:NextNumber() - 0.5)
		j.v += axis * impulse + noise * impulse * 0.25
	end
	rig.awake = true
end

local function rotOf(x: Vector3): CFrame
	local a = x.Magnitude
	return if a > 1e-5 then CFrame.fromAxisAngle(x / a, a) else CFrame.identity
end

local function compose(j: Joint, x: Vector3)
	local base = j.motor.Transform -- the Animator's value for this frame (or our restored base)
	j.base = base
	j.motor.Transform = (j.rest:Inverse() * rotOf(x) * j.rest) * base
end

-- PreAnimation: undo last frame's write so unkeyed joints never accumulate.
function ProceduralFlinch.restore(rig: Rig)
	for _, j in rig.spring do
		if j.base then j.motor.Transform = j.base; j.base = nil end
	end
	for _, h in rig.hips do
		if h.base then h.motor.Transform = h.base; h.base = nil end
	end
end

-- PreSimulation: step springs and compose over the animated pose.
function ProceduralFlinch.step(rig: Rig, dt: number)
	if not rig.awake or rig.animator.EvaluationThrottled then return end
	if not rig.rootJoint.motor.Enabled then -- ragdolled: stop and reset
		for _, j in rig.spring do j.x, j.v = Vector3.zero, Vector3.zero end
		rig.awake = false
		return
	end
	dt = math.min(dt, 1 / 30) -- clamp after hitches and backgrounding
	local settled = true
	for _, j in rig.spring do
		local a = -(j.omega * j.omega) * j.x - 2 * j.zeta * j.omega * j.v
		j.v += a * dt
		j.x += j.v * dt
		local mag = j.x.Magnitude
		if mag > j.maxAngle then j.x = j.x * (j.maxAngle / mag) end
		if mag > 1e-3 or j.v.Magnitude > 1e-2 then settled = false end
		compose(j, j.x)
	end
	local counter = -rig.rootJoint.x * 0.9
	for _, h in rig.hips do compose(h, counter) end
	if settled then
		for _, j in rig.spring do j.x, j.v = Vector3.zero, Vector3.zero end
		rig.awake = false
	end
end

-- One dispatcher for every rig, so ordering is explicit.
local rigs: { [Model]: Rig } = {}
function ProceduralFlinch.track(character: Model): Rig?
	local rig = ProceduralFlinch.new(character)
	if rig then
		rigs[character] = rig
		character.Destroying:Connect(function() rigs[character] = nil end)
	end
	return rig
end

RunService.PreAnimation:Connect(function()
	for _, rig in rigs do ProceduralFlinch.restore(rig) end
end)
RunService.PreSimulation:Connect(function(dt: number)
	for _, rig in rigs do ProceduralFlinch.step(rig, dt) end
end)

return ProceduralFlinch
```

Verify in Studio: the RootJoint kick direction for an attacker in front, behind and on each side (it is the easiest thing to get mirrored); the hips stay planted under a Heavy kick; no drift after 50 rapid hits on an idle dummy with the idle clip stopped (the unkeyed-joint case); and the interaction with an IK or grip correction that also writes `Transform` in `PreSimulation`. Run both from **one** dispatcher in a fixed order: flinch first, then grip correction, as in [[Two-handed Grips on R6]].

## Performance

- Sleep when settled (the code does this). An idle server of 25 players with nobody fighting costs nothing.
- Only kick rigs within about 100 to 150 studs of the camera. Distant flinches aren't visible.
- One `PreAnimation` and one `PreSimulation` connection total, not per rig.

## Common mistakes

- Writing `Transform` in `PreRender` or `Heartbeat`: the Animator overwrites it and nothing shows.
- Composing onto a joint no clip keys, without restoring: the head spins away over a few hits.
- `CFrame.Angles` applied straight to `Transform` without conjugating by C0: the RootJoint rolls when it should pitch, because R6 C0s swap Y and Z.
- Big RootJoint kicks with no hip counter-rotation: the legs swing out like a pendulum.
- Running the layer on the server or feeding it into hit detection. It is cosmetic.
- Spring kicks on a ragdolled body (motors disabled) or during a paired grab clip. The pair loses contact.
- No `dt` clamp: the first frame after a phone resumes flings every joint.

## Checklist

- [ ] One dispatcher. Restore in `PreAnimation`, compose in `PreSimulation`.
- [ ] Kick expressed in parent axes and conjugated by the C0 rotation.
- [ ] Hips counter-rotate the RootJoint kick.
- [ ] Clamp angles and `dt`. Sleep when settled. Distance cull.
- [ ] Off while ragdolled, knocked, grabbed or in an execution.
- [ ] Seeded noise so all clients match.
- [ ] Retested if Server Authority or fixed simulation is turned on.

## Related
[[Combat Animation MOC]] · [[Directional Hit Reactions on R6]] · [[Hit Reactions and Stun]] · [[Animation Priorities Blending and Layering in Roblox]] · [[Two-handed Grips on R6]] · [[Hit-Stop and Impact Frames]]

## Sources
- Roblox Creator Docs, Motor6D (Transform: recommended for custom animation, applied in a batch after PreSimulation before physics, usually overwritten by the Animator; read via creator-docs YAML, Nov 2026): https://create.roblox.com/docs/reference/engine/classes/Motor6D
- Roblox Creator Docs, RunService (PreAnimation, PreSimulation): https://create.roblox.com/docs/reference/engine/classes/RunService
- Roblox Creator Docs, CFrame (fromAxisAngle, VectorToObjectSpace, Rotation): https://create.roblox.com/docs/reference/engine/datatypes/CFrame
- Game Developer, "The role of animations in hit effects" (additive shakes on enemies whose animation isn't cancelled): https://gamedeveloper.com/programming/the-role-of-animations-in-hit-effects
- Unreal forum, "How to do directional additive hit animations?" (practitioner layering approaches): https://forums.unrealengine.com/t/how-to-do-directional-additive-hit-animations/2063951
- LihFolk Vault V2: "Procedural Death Knockdown and Hit Reactions" (spring impulses, `(B⁻¹·rot·B)·animated`, restore in PreAnimation, sleep when settled, 25% noise), "Frame Order and RunService Timing" (frame order, EvaluationThrottled, fixed-simulation Transform issue), "Procedural Animation"
