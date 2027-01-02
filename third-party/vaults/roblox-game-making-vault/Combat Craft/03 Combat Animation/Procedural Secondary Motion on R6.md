---
tags: [combat-animation, secondary-motion, procedural, cape, hair, scarf, cloth, bones, springs, verlet, r6, client-only, performance, readability]
source_confidence: medium (API facts from Roblox docs; patterns from the LihFolk vault and DevForum module threads; cost and tuning numbers are rule of thumb; code untested)
updated: 2026-11-05
---
# Procedural Secondary Motion on R6

> [!tldr]
> - Secondary motion means capes, scarves, hair, sashes, sheaths and coat tails that lag behind the body and swing with movement and hits. On R6 it has to be **added**: a rigid accessory just follows one body part (a cape on `BodyBackAttachment` stays stiff on the Torso), and layered clothing reportedly doesn't render on R6.
> - **Default approach: a client-only spring/verlet chain in code.** Simulate a few points per strand with no physics bodies, then draw them by moving the `Bone`s of a skinned mesh, or by moving anchored, client-made parts with `Workspace:BulkMoveTo`. It's stable, cheap and easy to art-direct, and it never touches the network.
> - **Physical constraints** (`BallSocketConstraint`, `HingeConstraint`, `RopeConstraint` between unanchored parts) are the quick prototype, but they're the wrong default. Parts joined only by constraints are **separate assemblies, so `Massless` does nothing for them**. Their mass pulls on the character and changes knockback, and if the server makes them, their motion replicates.
> - **Clipping into the slab-shaped R6 torso:** angle limits alone don't stop it. Add one **back plane** (a half-space in Torso space) that every cape point is pushed out of, plus a leg allowance below the hips. Real collisions are the expensive, jittery option.
> - **Budget and LOD:** about 5 to 8 points per strand and 3 strands per character. Run full rate within about 30 studs, half rate out to about 60, and freeze or hide beyond that and offscreen. Respect `GuiService.ReducedMotionEnabled`.
> - **Readability rule:** secondary motion never hides a telegraph. During attack startup, stiffen the chains so they hug the body, keep capes short (no lower than mid-thigh), and never give cosmetics telegraph colours ([[R6 Silhouette and Readability]], [[Boss Telegraphs and Fairness]]).

Revised 2026-11-05: parry colour is an open decision (yellow/gold vs amber (255,170,40) vs blue); the colour named in this note is provisional until the single decision row in the open questions is settled.

Labels: **[Docs]** Roblox Creator Docs · **[LihFolk]** LihFolk vault · **[DevForum]** anecdotal · **[Rule of thumb]** · **[Unverified]**.

## 1. Why R6 needs this

- An `Accessory` is welded to exactly one body part through matching attachments. A cape on `BodyBackAttachment` therefore follows the Torso rigidly and never swings. [LihFolk]
- R6 has **one rigid part per limb**, with no waist, elbows or knees, so the body itself has almost no overlap. A swinging cloth piece is one of the few ways to get follow-through on an R6 silhouette ([[Anticipation Contact Follow-through]]).
- Layered clothing relies on skinned meshes and is reported as not rendering on R6 player avatars. The current docs hint that it may work with a manual weld, but don't plan on it. **[Reported]** ([[R6 Silhouette and Readability]])
- Player-owned UGC hair and capes are rigid meshes. You can't add bones to them. Secondary motion is therefore for **game-issued items** (clan capes, faction scarves, story coats, weapon sheaths), which [[Avatar Filtering for Fair Combat]] already lets through with `GameItem = true`.

## 2. Approaches compared

| Approach | How | Cost per character | Network | Art control | Verdict |
|---|---|---|---|---|---|
| **A. Spring/verlet chain in code → Bones** | A skinned MeshPart (cape, scarf, hair) with a bone chain. A client script simulates points and writes each bone every frame | Low CPU (points × iterations) plus GPU skinning | None: Bone transforms are not replicated **[Docs]** | High: stiffness, cone, gravity and wind per item | **Default** for capes, scarves, hair and coat tails |
| **B. Spring/verlet chain → anchored parts** | Client-made anchored, non-collide, non-query parts, moved together with `Workspace:BulkMoveTo` | Low CPU plus one batched move | None (the parts exist only on the client) | High; looks segmented | Good for **sashes, tassels, chain links and prayer beads**, and for prototyping before the mesh exists |
| **C. Single-joint spring** | One angle spring on a Motor6D/weld `C0`, driven by torso acceleration | Trivial | None if run on each client | Medium | **Sheaths, scabbards, pouches and earrings** (one pivot) |
| **D. Physical constraints** | Unanchored parts joined by `BallSocketConstraint`/`HingeConstraint`/`RopeConstraint` | Physics solver per part and constraint, plus contacts | Replicates if the server creates them; client-made ones are local | Low: jitters, depends on mass | Prototypes and loose world props. **Avoid on fighters** |
| **E. Keyed in clips** | Animate a cape Motor6D chain inside each combat clip | Animation tracks only | Track state replicates | Exact | Hero cinematics and ultimates only. You'd have to redo it in every clip |
| **F. Aerodynamics** | `Workspace.FluidForces` = Experimental, with `EnableFluidForces` on parts | Physics per part | As D | None | **Never on characters.** DevForum users turn it off on characters and vehicles to cut lag **[Docs + DevForum]** |

Why D is a trap on a combat character:
- **`Massless` only counts inside an assembly.** It removes a part's mass from the assembly it's welded into, and it's ignored for an assembly's root part. [LihFolk/Docs] A cape segment attached only by a `BallSocketConstraint` is its own assembly (and its own root), so its full mass swings on the Torso. Knockback, dash distance and the [[Detecting Clients That Ignore Knockback]] checks all shift slightly per outfit. Low-density `CustomPhysicalProperties` reduce the pull but don't remove it.
- **Ownership.** If the server creates the cape parts on a player character, the owning client simulates them and the engine replicates their motion to everyone else. That bandwidth buys nothing. If each client creates its own copy instead, the motion is free but the constraint solver still runs per character.
- **Stability.** Long chains of light parts are the classic unstable case. The LihFolk rule for physical chains is 8 to 15 fat links with matched masses, no self-collision and limits on. A cape needs more resolution than that. [LihFolk]

## 3. Wind

- `Workspace.GlobalWind` (a Vector3) sets the experience's wind direction and strength. **[Docs]** It drives terrain grass, dynamic clouds and particles. Particles follow it only when `WindAffectsDrag` is on and `Drag` is above 0; `Fire` and `Smoke` follow it by default. **[Docs]**
- It **does not move your capes**. The Global Wind docs list only grass, clouds and particles. Your chain script reads `GlobalWind` and adds a force per point, with `math.noise` gusts, so capes, grass and ember particles all agree. [Docs + LihFolk]
- "Wind Direction" is a **Studio widget** (Speed, Yaw, Pitch) that edits `GlobalWind`. It isn't a separate property. **[Docs]**
- Scale wind way down for fighters: about 10 to 20% of what the grass gets. A cape blowing sideways across the attacking arm is a readability bug. [Rule of thumb]
- Players with Reduce Motion on see slower grass per the docs. Do the same: read `GuiService.ReducedMotionEnabled` (hidden but documented) and halve wind and idle sway. **[Docs]**

## 4. Clipping into the R6 torso: limits vs collision

R6 Torso: 2 × 2 × 1 studs. The back face is at local +Z 0.5, because a part's LookVector is −Z. The legs are 1 stud deep and swing forward and back about the hip line when running.

| Method | Stops torso clipping | Stops leg clipping | Cost | Notes |
|---|---|---|---|---|
| Cone (angle) limit per segment | Partly: limits bend, not position | No | Trivial | Still needed so the cape doesn't fold back on itself |
| **Back plane (half-space in Torso space)** | **Yes** | With a leg allowance, mostly | Trivial: one `PointToObjectSpace` per point | Push any point with `z < 0.5 + thickness` back to the plane |
| Leg allowance: the plane moves back below the hips | n/a | Mostly | Trivial | `offset += max(0, −(y + 1)) × k`. Points further below the hips are pushed further back, to clear the running legs |
| Sphere/capsule colliders per leg | Yes | Yes | Low (a few distance checks per point) | Use for long coats only |
| Real physics collision (approach D) | Yes, with jitter | Yes, with jitter | High | Overlap fights at the attachment cause the jitter |
| Raycasts per point | Yes (world too) | Yes | High | Only a few points, at low rate, if you need world collision at all [LihFolk] |

Keep the cape **short**. Every extra stud below the hips costs leg clipping and readability. [Rule of thumb]

## 5. Cost, LOD and culling

| Lever | Starting value | Source |
|---|---|---|
| Points per strand | 5 to 8 (cape: 3 strands × 6; scarf tail: 1 × 6; hair: 2 to 4 × 3) | Rule of thumb |
| Constraint iterations | 2 to 4 (more = stiffer, costlier) | LihFolk (verlet note: 4 to 10 for ropes) |
| Step | `RunService.PreRender`, `dt` clamped to 1/30 | LihFolk: visual sim belongs before render; clamping stops hitches whipping the cloth |
| Full rate | Within about 30 studs of the camera | Rule of thumb |
| Half rate | 30 to 60 studs (step every 2nd frame with accumulated `dt`) | Rule of thumb |
| Frozen (rest pose) or hidden | Past 60 studs, or offscreen (`Camera:WorldToViewportPoint` returns an on-screen flag) | Rule of thumb |
| Max simulated characters | Nearest 12; the rest hold rest pose | Rule of thumb |
| Allocation | None per frame: Vector3 is a value type in Luau | LihFolk |

A 6 × 8 cloth grid (48 points) costs well under 1 ms per frame per the LihFolk rule of thumb. Chains of 5 to 8 points are a fraction of that. 12 characters × 25 points = 300 points per frame, which is trivial. **Profile on the lowest phone you support** ([[Profiling Combat with the MicroProfiler]], [[Combat Performance Budget at 20+ Players]]).

Skinning has a GPU cost too: budget by "bones × visible characters", not per asset. [LihFolk] A 6-bone cape on 20 visible fighters is 120 bone evaluations. Fine, but don't give every cosmetic a 20-bone chain.

## 6. Network rules

- **Cosmetic, client-only, every client runs its own.** The server writes at most one attribute per character (`Cape = "ClanRed"`), and each client builds and simulates the cape locally. Two players see slightly different folds, and nobody can tell. [LihFolk]
- **Never replicate per-point positions or physics.** `Bone.Transform` doesn't replicate **[Docs]**, which is what you want.
- Hitboxes never read cosmetics. Raycasts must exclude cape parts: set `CanQuery = false`, `CanTouch = false` and `CanCollide = false` on approach B parts ([[Hitboxes vs Hurtboxes and Reach]]).

## 7. Readability: secondary motion must not hide telegraphs

| Risk | Rule |
|---|---|
| Cape swings across the attacking arm from behind | **Calm factor:** while the owner's `Action` state is Startup or Active, raise stiffness and lower gravity so the chain hugs the back. Restore it in recovery |
| Long coat or cape hides leg-based tells (kicks, crouch feints) | Max length mid-thigh. Coat tails split at the sides so the legs show |
| Cape colour or emissive glow looks like a telegraph flash | Cosmetics never use telegraph colours (red/yellow unblockable, blue parry flash) or neon ([[Color and Value for Readable VFX]]) |
| Hair or scarf whips forward on every hit and reads as a new attack | Cap the impulse from hits. The flinch kick goes to the body ([[Procedural Flinch Layer]]), and cloth gets about 30% of it |
| Many capes in a team fight become noise | LOD: past 30 studs, half amplitude, past 60, rest pose |
| Cape in a paired grab or execution clips through the partner | Freeze or hide chains while `Caught`/`Executing` ([[Paired Grab Animations]]) |

The vault's honesty rule still holds: what you see is what you can hit, within about half a stud. A cape is outside the hurtbox, so keep it close to the body and short ([[R6 Silhouette and Readability]]).

## 8. Spring chain sketch (client, strict Luau, UNTESTED)

> [!warning] Untested sketch
> Not run in Studio. It assumes an R6 character with a `Torso`, a pinned root `Attachment` on the Torso, and a renderer: either a list of `Bone`s (root to tip) in a skinned MeshPart welded to the Torso, or client-made anchored parts. Check bone axis conventions on your mesh (`boneFix`).

```lua
--!strict
-- StarterPlayerScripts/Cosmetics/SpringChain.luau  (UNTESTED sketch)
-- Client-only verlet chain with per-segment cone limits, an R6 back plane and wind.
local Workspace = game:GetService("Workspace")
local RunService = game:GetService("RunService")
local GuiService = game:GetService("GuiService")

export type Config = {
	segmentLength: number, -- studs between points
	gravityScale: number,  -- 0..1 of Workspace.Gravity (cloth looks better under 1)
	damping: number,       -- velocity kept per 1/60 s (0.9 = floaty, 0.75 = heavy)
	stiffness: number,     -- pull toward the rest direction per 1/60 s (0..1)
	coneDeg: number,       -- max bend between neighbouring segments
	windScale: number,     -- fraction of GlobalWind applied
	backOffset: number,    -- R6 torso half depth + cloth thickness (0.5 + 0.08)
	legAllowance: number,  -- extra push-back per stud below the hips (0 for hair)
	iterations: number,    -- 2..4
}

export type Chain = {
	config: Config,
	torso: BasePart,
	anchor: Attachment,
	restDir: Vector3,      -- rest hang direction in Torso space (for example -Y, tilted +Z)
	pos: { Vector3 },      -- [1] is the pinned root
	prev: { Vector3 },
	bones: { Bone }?,      -- renderer A (root to tip, one per segment)
	parts: { BasePart }?,  -- renderer B (anchored, client-made, one per segment)
	boneFix: CFrame,       -- rotates "look along segment" into the bone's own axis
	calm: number,          -- 0 normal .. 1 hug the body (set during attack startup)
	accum: number,         -- for half-rate LOD
	seed: number,
}

local SpringChain = {}
local chains: { [Chain]: true } = {}
local partBuf: { BasePart } = {}
local cfBuf: { CFrame } = {}

local FULL_RATE_DIST = 30
local HALF_RATE_DIST = 60

function SpringChain.new(torso: BasePart, anchor: Attachment, restDir: Vector3, count: number,
	config: Config, bones: { Bone }?, parts: { BasePart }?, boneFix: CFrame?): Chain
	local pos: { Vector3 } = table.create(count + 1)
	local prev: { Vector3 } = table.create(count + 1)
	local root = anchor.WorldPosition
	local dirWorld = torso.CFrame:VectorToWorldSpace(restDir.Unit)
	for i = 1, count + 1 do
		local p = root + dirWorld * config.segmentLength * (i - 1)
		pos[i] = p
		prev[i] = p
	end
	local chain: Chain = {
		config = config, torso = torso, anchor = anchor, restDir = restDir.Unit,
		pos = pos, prev = prev, bones = bones, parts = parts,
		boneFix = boneFix or CFrame.identity, calm = 0, accum = 0,
		seed = math.random() * 1000,
	}
	chains[chain] = true
	return chain
end

function SpringChain.destroy(chain: Chain)
	chains[chain] = nil
end

-- Rotate `dir` toward `ref` until the angle between them is at most `maxAngle` (radians).
local function clampCone(dir: Vector3, ref: Vector3, maxAngle: number): Vector3
	local d = dir:Dot(ref)
	local cosMax = math.cos(maxAngle)
	if d >= cosMax then
		return dir
	end
	local perp = dir - ref * d
	if perp.Magnitude < 1e-4 then
		return ref
	end
	return ref * cosMax + perp.Unit * math.sin(maxAngle)
end

local function step(chain: Chain, dt: number, now: number, reducedMotion: boolean)
	local c = chain.config
	local torsoCF = chain.torso.CFrame
	local pos, prev = chain.pos, chain.prev
	local L = c.segmentLength
	local frames = dt * 60
	local keep = c.damping ^ frames
	local stiff = math.clamp(c.stiffness + chain.calm * 0.5, 0, 0.95)
	local pull = 1 - (1 - stiff) ^ frames
	local restWorld = torsoCF:VectorToWorldSpace(chain.restDir)

	local gust = 0.6 + 0.4 * math.noise(now * 0.7, chain.seed)
	local windMul = c.windScale * (1 - chain.calm) * (if reducedMotion then 0.5 else 1)
	local accel = Vector3.new(0, -Workspace.Gravity * c.gravityScale * (1 - 0.5 * chain.calm), 0)
		+ Workspace.GlobalWind * windMul * gust

	-- 1. Integrate free points (verlet), plus a pull toward the rest shape.
	pos[1] = chain.anchor.WorldPosition
	prev[1] = pos[1]
	for i = 2, #pos do
		local p = pos[i]
		local vel = (p - prev[i]) * keep
		prev[i] = p
		p += vel + accel * dt * dt
		local restTarget = pos[i - 1] + restWorld * L
		pos[i] = p + (restTarget - p) * pull
	end

	-- 2. Constraints: length, cone, back plane.
	local maxAngle = math.rad(c.coneDeg)
	for _ = 1, c.iterations do
		for i = 2, #pos do
			local parent = pos[i - 1]
			local ref = if i == 2 then restWorld else (parent - pos[i - 2]).Unit
			local d = pos[i] - parent
			local dir = if d.Magnitude > 1e-4 then d.Unit else ref
			dir = clampCone(dir, ref, maxAngle)
			local p = parent + dir * L

			-- Back plane in Torso space: R6 back face is +Z 0.5. Push further back below the hips.
			local lp = torsoCF:PointToObjectSpace(p)
			if math.abs(lp.X) < 1.3 then
				local minZ = c.backOffset + math.max(0, -(lp.Y + 1)) * c.legAllowance
				if lp.Z < minZ then
					p = torsoCF:PointToWorldSpace(Vector3.new(lp.X, lp.Y, minZ))
				end
			end
			pos[i] = p
		end
	end
end

local function render(chain: Chain)
	local pos = chain.pos
	local up = chain.torso.CFrame.LookVector * -1 -- segment "up" faces away from the back
	local bones, parts = chain.bones, chain.parts
	for i = 1, #pos - 1 do
		local a, b = pos[i], pos[i + 1]
		if (b - a).Magnitude < 1e-4 then
			continue
		end
		local look = CFrame.lookAt(a, b, up)
		if bones and bones[i] then
			-- Root to tip, so each parent bone is placed before its child. Assigning an absolute
			-- frame avoids the "multiply onto Transform accumulates" trap for bones no clip keys.
			bones[i].WorldCFrame = look * chain.boneFix
		elseif parts and parts[i] then
			table.insert(partBuf, parts[i])
			table.insert(cfBuf, look * CFrame.new(0, 0, -chain.config.segmentLength / 2))
		end
	end
end

RunService.PreRender:Connect(function(rawDt: number)
	local dt = math.min(rawDt, 1 / 30) -- a hitch must not whip the cloth
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end
	local camPos = camera.CFrame.Position
	local now = os.clock()
	local reduced = GuiService.ReducedMotionEnabled
	table.clear(partBuf)
	table.clear(cfBuf)

	for chain in chains do
		if not chain.torso.Parent then
			chains[chain] = nil
			continue
		end
		local torsoPos = chain.torso.Position
		local dist = (torsoPos - camPos).Magnitude
		local _, onScreen = camera:WorldToViewportPoint(torsoPos)
		if dist > HALF_RATE_DIST or not onScreen then
			continue -- frozen: the last pose stays (or hide the mesh past this range)
		end
		chain.accum += dt
		if dist > FULL_RATE_DIST and chain.accum < 2 / 60 then
			continue -- half rate
		end
		step(chain, math.min(chain.accum, 1 / 30), now, reduced)
		chain.accum = 0
		render(chain)
	end

	if #partBuf > 0 then
		Workspace:BulkMoveTo(partBuf, cfBuf, Enum.BulkMoveMode.FireCFrameChanged)
	end
end)

return SpringChain
```

Notes on the sketch:
- **Calm factor:** a small controller listens to the character's replicated action state (`Action` attribute from [[Combat State Machine]]) and tweens `chain.calm` to 1 during Startup/Active and back to 0 in Recovery. That one number covers the whole readability rule.
- **Hit impulse:** to make cloth react to a hit, add `push * 0.3` to `pos[i] - prev[i]` (velocity) for the tip points on the replicated hit event, with the same seed as the flinch ([[Procedural Flinch Layer]]).
- **Teleports and dashes:** if the torso moves more than about 8 studs in one frame (a blink or respawn), re-seed `pos`/`prev` along the rest direction. Otherwise the cape stretches across the map for one frame. [Rule of thumb]
- **Ragdoll:** keep stepping. The chain follows the Torso wherever it tumbles, and the back plane keeps working in Torso space ([[Ragdoll on R6]]).
- **Starting tunings** [Rule of thumb]: cape `L = 0.5, gravityScale 0.35, damping 0.85, stiffness 0.08, cone 35, backOffset 0.58, legAllowance 0.5`. Scarf tail: lighter gravity (0.2), looser (stiffness 0.04, cone 50). Hair spikes: stiff (stiffness 0.35, cone 15, no leg allowance). Cloth springs in the LihFolk reference project were loose and bouncy (2.6 to 3.4 Hz, damping ratio 0.34 to 0.42) next to stiff spines (7 Hz, 0.72). Aim for that "lag and whip" contrast.

## Common mistakes
- Building the cape from unanchored parts with `BallSocketConstraint`s on the server: replicated physics, mass that changes knockback, and jitter in fights.
- Trusting `Massless` on a part joined only by a constraint. It's its own assembly, so `Massless` is ignored.
- Expecting `GlobalWind` to blow a cape on its own. It moves grass, clouds and particles only, so the script must read it.
- Turning on `FluidForces` aerodynamics for cloth on characters.
- Multiplying onto `Bone.Transform` for bones no clip keys. It accumulates every frame and spins. Assign absolute frames.
- No `dt` clamp: one hitch flings the cloth.
- Angle limits only: the cape folds into the torso when the character turns or walks backwards.
- A long cape or coat covering leg tells and the attacking arm from behind.
- Simulating every character in the server at full rate, even offscreen ones.
- Raycast hitboxes or hit VFX colliding with cape parts that kept `CanQuery = true`.

## Checklist
- [ ] Only game-issued items get secondary motion; the server replicates just an attribute.
- [ ] Approach chosen per item: chain → Bones (cloth, hair), chain → parts (sashes, tassels), single spring (sheaths).
- [ ] Back plane plus leg allowance; cone limit per segment.
- [ ] `dt` clamped; re-seed on teleport; frozen past 60 studs and offscreen; half rate past 30.
- [ ] Wind reads `GlobalWind` at 10 to 20% strength; `ReducedMotionEnabled` halves it.
- [ ] Calm factor during attack startup; cape no longer than mid-thigh; no telegraph colours.
- [ ] Cosmetic parts: anchored, `CanCollide`/`CanQuery`/`CanTouch` off, client-made.
- [ ] Profiled with 12+ characters on a low-end phone.

## Sources
- [Roblox docs: Bone](https://create.roblox.com/docs/reference/engine/classes/Bone) (Transform is the animated offset from CFrame; bones are not replicated or serialized; TransformedWorldCFrame)
- [Roblox docs: Global wind](https://create.roblox.com/docs/environment/global-wind) (GlobalWind affects terrain grass, dynamic clouds and particles; WindAffectsDrag plus Drag above 0; Fire and Smoke by default; Wind Direction widget; Reduce Motion slows grass)
- [Roblox docs: Workspace](https://create.roblox.com/docs/reference/engine/classes/Workspace) (GlobalWind, BulkMoveTo) · [GuiService](https://create.roblox.com/docs/reference/engine/classes/GuiService) (ReducedMotionEnabled) · [FluidForces enum](https://create.roblox.com/docs/reference/engine/enums/FluidForces) (aerodynamics only with Experimental plus EnableFluidForces)
- [Roblox docs: RopeConstraint](https://create.roblox.com/docs/reference/engine/classes/RopeConstraint) · [BallSocketConstraint](https://create.roblox.com/docs/reference/engine/classes/BallSocketConstraint) · [HingeConstraint](https://create.roblox.com/docs/reference/engine/classes/HingeConstraint)
- DevForum: [Introducing Aerodynamic Forces](https://devforum.roblox.com/t/introducing-aerodynamic-forces-beta/2569269) (EnableFluidForces off on characters to cut lag; strong wind moved a bus) · [SmartBone](https://devforum.roblox.com/t/smartbone-an-optimized-module-for-dynamically-simulated-bones/2087131) and [SmartBone 2](https://devforum.roblox.com/t/smartbone-2-simulated-physics-and-collision-solution-for-bones/2728928) (bone simulation modules used for capes; reported drift and off-screen root issues) · [PhysBone plugin](https://devforum.roblox.com/t/physbone-streamlined-bone-simulation-plugin/4969167) (root-to-tip chains, first bone fixed, cape preset) · [Cloth physics simulation](https://devforum.roblox.com/t/cloth-physics-simulation/2620873) (part-per-bone with ropes: the physical approach)
- LihFolk Vault V2: Ropes Chains and Soft Bodies; Springs Damping and Smoothing; Idle Breathing and Secondary Motion; Bones and Skinned Meshes; Accessories and Armor That Follow Animation

Related: [[Capes Hair and Sheaths - Setup Options]] · [[Procedural Flinch Layer]] · [[Persistent Body VFX on R6]] · [[R6 Silhouette and Readability]] · [[Character Customisation for Combat Games]] · [[Combat Animation MOC]]
