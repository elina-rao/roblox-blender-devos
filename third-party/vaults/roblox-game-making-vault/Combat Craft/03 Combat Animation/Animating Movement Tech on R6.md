---
tags: [combat-animation, r6, movement, slide, wall-run, climb, lean, procedural, locomotion, blending]
source_confidence: medium (engine rules from the Roblox animation docs as summarised in the vault; pose and timing values are rule of thumb; Titanfall camera-tilt point from a Game Developer interview; procedural layer is an UNTESTED sketch adapted from LihFolk)
updated: 2026-11-05
---
# Animating Movement Tech on R6

> [!tldr]
> - **Author every clip in place; code moves the HumanoidRootPart.** RootJoint offsets are only for lean, drop and twist ([[Root Motion vs Velocity in Roblox]]). The one big exception is the slide's **body drop** (about 1.2–1.6 studs), which is fine because the HRP still travels and the server tracks a separate low posture.
> - **Priority plan:** slide, wall-run, climb and air loops on **Movement**. Dashes, rolls and wall-kick one-shots on **Action**. Attacks stay on Action and above. Leave the hips unkeyed in upper-body attack variants, so you can swing during a slide and keep the slide's legs ([[Animation Priorities Blending and Layering in Roblox]]).
> - **Read the move in its silhouette:** slide = low and leaning back with the lead leg out; wall-run = body tilted 15–25° away from the wall; climb = alternating reach; momentum = forward lean that grows with speed. Players read speed from the lean before they read trails.
> - Add a **procedural lean layer** on the R6 RootJoint, written in `RunService.PreSimulation`: pitch from acceleration and roll from turn rate, capped at about 9–12°. Every client computes it for every nearby character from the replicated velocity, so it costs no bandwidth.
> - Fades: into movement loops 0.06–0.1 s, out 0.12–0.2 s; one-shots (wall-kick, vault) 0.03–0.05 s in. Match loop speed to travel speed with `AdjustSpeed` so feet don't skate.

## 1. Clip list and priorities

| Clip | Type | Priority | Length (60 fps) | Notes |
|---|---|---|---|---|
| Sprint loop | Loop | Movement | 16–20 f per cycle | Forward lean 10–15° in the clip; the procedural layer adds more at speed |
| Momentum sprint (optional) | Loop | Movement | Same cycle | Deeper lean, arms back (anime run). Crossfade by speed, or leave it to the procedural lean |
| Slide enter | One-shot | Movement | 4–6 f | Drop and lean back fast. Most of the "snap" is here |
| Slide loop | Loop | Movement | 12–20 f | Nearly static held pose with a small shake; hand trailing on the ground |
| Slide exit | One-shot | Movement | 8–12 f | Rise and step out; skip it if the slide ends in a jump |
| Slide-jump | One-shot into air loop | Action | 10–14 f | Knees tucked, arms forward, then extend for the air loop |
| Air loop | Loop | Movement | 20–30 f | Small limb drift. Replace the default fall clip |
| Wall-run loop (left / right) | Loop | Movement | 14–18 f per cycle | Mirror clips; tilt away from the wall; the outer arm swings wide |
| Wall-kick (left / right) | One-shot | Action | 8–12 f | Push off with the wall-side leg; body twists away |
| Climb loop | Loop | Movement | 12–16 f per cycle | Alternating hand reach; legs kick |
| Ledge hang | Loop | Movement | 30+ f | Arms up, small sway. Arm aim can be corrected with `IKControl` (aim-only on R6) |
| Mantle / vault | One-shot | Action | 18–36 f | One hand plants on top at a marker; code follows an authored curve |
| Landing roll | One-shot | Action | 18–24 f | Fast tuck plus a RootJoint spin; dust on contact |
| Dash, side dash, back dash, roll | One-shot | Action | 18–36 f | Poses and timings in [[Block Parry and Dodge Animations]] |

Load them once per character, set `track.Priority` in code (don't trust the value saved in the asset) and keep a dictionary by name.

## 2. Poses that read

R6 has six joints, so the **RootJoint (HumanoidRootPart to Torso) carries the silhouette** ([[Posing and Silhouette on R6]]). Get the torso angle right first, then the limbs.

| Move | Torso (RootJoint) | Legs | Arms | Read test |
|---|---|---|---|---|
| Momentum sprint | Pitch forward 12–25° (grows with speed) | Long stride, high back kick | Pumping, or swept back for an anime run | Speed reads without trails |
| Slide | Drop 1.2–1.6 studs, pitch back 30–45°, slight yaw toward the lead leg | Lead leg straight forward, trailing leg folded under | One hand on the ground behind, the other forward or guarding | Looks below hip height from 30 studs |
| Slide-jump | Pitch forward 10–20° at take-off | Both knees tucked | Swing forward and up | The jump looks driven by the slide, not a standing hop |
| Air dash | Stretched along the dash, pitch 30–60° toward it | Together and trailing | Tight to the body or one leading | A clear arrow shape |
| Wall-run | Roll 15–25° away from the wall, slight forward pitch | Wall-side leg plants high on the wall | Outer arm swings wide for balance | Which wall, and which way, at a glance |
| Wall-kick | Twist away from the wall, then extend | Wall-side leg drives, the other tucks | Reach in the travel direction | Direction of the kick is obvious |
| Climb | Pitch toward the wall 5–10° | Alternating knee lifts | Alternating overhead reaches | Rhythm, 2–3 reaches per second |
| Duck (if used) | Drop 1–1.5 studs, pitch forward 20–30° | Deep bend | Guard over the head | Clearly lower than any high attack |

The slide drop is the one big RootJoint offset worth keeping: it moves the visible body down, not across the floor. The **hurtbox doesn't follow animation** in a server-authoritative game, so the server needs the posture flag (`LowUntil` in [[Slide Wall-run and Climb on Roblox]]) for the slide to dodge anything.

## 3. Timing rules

- **Slide enter is short (4–6 f) and strong.** Overshoot the drop by about 10% and settle. A slow drop reads as crouching, not sliding.
- **Hold the slide pose.** Slides read as one held drawing with shake, in the anime-hold spirit ([[Anime Holds and Limited Animation on R6]]). Don't cycle legs.
- **Wall-run cycle speed follows travel speed.** At 24 studs/s with a clip authored for 20, `AdjustSpeed(24 / 20)`. Store each loop's authored ground speed as data.
- **Climb reaches land on hand-contact markers**, with a small dust or scrape VFX on the marker ([[Markers for Hitboxes and VFX]]).
- **Wall-kick fires the velocity on the push frame**, not on the press. Put the push 3–5 f into the clip, or the character flies off before the leg extends. If the delay hurts responsiveness, shorten the anticipation rather than desync the push.
- **A small overshoot on settle** makes short clips feel physical. A LihFolk reference dash lean (0.3 s) added a key at 0.045 s that pushed the lean 45% further, and a settle at 0.255 s that overshot upright by 18%.

## 4. Blending with locomotion

- The default `Animate` script plays walk, run, jump and fall on low priority. A Movement-priority loop claims every joint it keys, so the slide, wall-run and climb loops override the default run without touching the script. Stop the loop on every exit path, or the character runs in a slide pose.
- Upper-body attacks during movement: author `M1_UpperBody` variants with no hip keys and with the RootJoint left unkeyed or light. Played on Action, they keep the slide's legs and drop. Keep a full-body version for standing attacks.
- **Same-priority crossfades** between slide loop and air loop (both Movement) blend by weight, so a slide-jump goes slide → slide-jump (Action one-shot) → air loop without a pop.
- Mirror left and right clips. Pick the side from the wall normal in the root's local space: `root.CFrame:VectorToObjectSpace(normal).X < 0` means the wall is on the right.
- Hit reactions on Action2 and above must interrupt every movement loop. Stop the loop when the server's stun arrives, not only when the flinch finishes.

## 5. Procedural lean layer (UNTESTED sketch)

R6's RootJoint is a `Motor6D` in the HumanoidRootPart, with Part0 = HumanoidRootPart and Part1 = Torso. Its `C0` is rotated, so rotate in the root's space by conjugating: `Transform' = C0:Inverse() * R * C0 * base`, from `Part1 = Part0 * C0 * Transform * C1:Inverse()`.

```lua
--!strict
-- StarterPlayerScripts/Animation/MovementLean.client.luau  (UNTESTED sketch)
-- Pitch from forward acceleration and speed, roll from turn rate or wall tilt. R6 RootJoint.
-- Runs for every nearby character; velocity replicates with physics, so no remotes are needed.
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local MAX_PITCH = math.rad(12)
local MAX_ROLL = math.rad(10)
local RANGE = 120 -- studs from the camera

type Lean = {
	joint: Motor6D, root: BasePart, c0: CFrame, c0Inv: CFrame,
	base: CFrame, written: CFrame?, lastVel: Vector3, lastLook: Vector3,
	pitch: number, roll: number,
}
local leans: { [Model]: Lean } = {}

local function approach(cur: number, target: number, rate: number, dt: number): number
	return cur + (target - cur) * (1 - math.exp(-rate * dt)) -- critically damped enough for a lean
end

local Lean = {}

function Lean.track(char: Model)
	local root = char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local joint = root and root:FindFirstChild("RootJoint") :: Motor6D?
	if not root or not joint then return end
	leans[char] = {
		joint = joint, root = root, c0 = joint.C0, c0Inv = joint.C0:Inverse(),
		base = CFrame.identity, written = nil, lastVel = Vector3.zero,
		lastLook = root.CFrame.LookVector, pitch = 0, roll = 0,
	}
end

function Lean.untrack(char: Model)
	leans[char] = nil
end

RunService.PreSimulation:Connect(function(dt: number)
	if dt <= 0 then return end
	local cam = Workspace.CurrentCamera
	for char, l in leans do
		if not l.root.Parent then leans[char] = nil; continue end
		if cam and (l.root.Position - cam.CFrame.Position).Magnitude > RANGE then continue end

		local vel = l.root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
		local look = l.root.CFrame.LookVector * Vector3.new(1, 0, 1)
		local speedK = math.clamp(vel.Magnitude / 30, 0, 1)
		local accel = l.root.CFrame:VectorToObjectSpace((vel - l.lastVel) / dt)
		local turn = 0
		if look.Magnitude > 1e-3 and l.lastLook.Magnitude > 1e-3 then
			local a, b = l.lastLook.Unit, look.Unit
			turn = math.atan2(a:Cross(b).Y, a:Dot(b)) / dt -- rad/s, + = turning left
		end
		l.lastVel, l.lastLook = vel, look

		-- Forward lean from speed plus acceleration (-Z is forward, so accel.Z < 0 leans forward).
		local wantPitch = math.clamp(speedK * math.rad(6) - accel.Z * 0.003, -MAX_PITCH, MAX_PITCH)
		local wantRoll = math.clamp(turn * 0.05 * speedK, -MAX_ROLL, MAX_ROLL)
		local tilt = char:GetAttribute("WallTilt") -- set locally by the movement controller (+ = lean left)
		if typeof(tilt) == "number" then wantRoll = math.clamp(tilt, -math.rad(25), math.rad(25)) end
		l.pitch = approach(l.pitch, wantPitch, 10, dt)
		l.roll = approach(l.roll, wantRoll, 12, dt)

		-- Track the Animator's pose: if Transform isn't what we wrote, the Animator wrote a new one.
		local cur = l.joint.Transform
		if l.written == nil or cur ~= l.written then l.base = cur end
		local r = CFrame.Angles(-l.pitch, 0, l.roll) -- in root space: -X pitch = top forward, +Z roll = top left
		local out = l.c0Inv * r * l.c0 * l.base
		l.joint.Transform = out
		l.written = out
	end
end)

return Lean
```

Notes:
- Write in `PreSimulation`. The Animator writes `Transform` before it, so this lands on top of the current pose. A write in `Heartbeat` or `PreRender` gets overwritten next frame (LihFolk procedural-motion rules).
- **Never compound** (`Transform = Transform * offset`). When the Animator is throttled or no track keys the RootJoint, the offset stacks every frame and the torso winds away. The `base` tracking above avoids that.
- `WallTilt` is a local attribute (attributes the client sets on its own character don't replicate). For observers, set it from the intent broadcast (`MoveFx`) and the wall normal from a local raycast, or skip wall tilt on others and let the clip carry it.
- Turn the layer off (untrack, or fade to zero) during attacks with authored torso work, ragdoll and cutscenes.
- Keep the total added lean small (under about 20° on top of a clip, per LihFolk) or poses break.

## 6. Camera and VFX pairing

- **Wall-run camera roll away from the wall**, 3–5°, started as the player jumps toward the wall. Titanfall's designers said that tilting the view before the run starts noticeably improved the feel (Game Developer interview). Keep it inside the camera's roll cap ([[Combat Camera]]).
- Slide: small FOV push (+3–5°) and a low dust trail on the trailing hand. Dash and air dash: FOV punch and body trail ([[Dash and Movement Trails]]).
- Momentum: thin wind trails while momentum builds, like Deepwoken's white streaks, so opponents can read full speed ([[Deepwoken Dodge Roll and Tempo]]).
- Landing: dust ring scaled by fall speed; a landing roll keeps it small.

## Common mistakes
- Authoring a slide with the RootJoint travelling forward, so the body leaves the hitbox and snaps back.
- Default run or fall clip showing through a movement loop because a joint was left unkeyed in the loop.
- Movement loops that aren't stopped on stun, death or landing (sliding pose while standing).
- Wall-run clips with no left/right mirror, so half the wall-runs lean into the wall.
- Procedural lean written in `Heartbeat`, or compounded onto `Transform`.
- Large procedural lean stacked on an authored lean, so the character lies flat at sprint speed.
- A slide that looks low but has no server posture flag.
- Wall-kick velocity applied before the push frame.

## Checklist
- [ ] Clip list made, priorities set in code from one shared ladder.
- [ ] Slide enter 4–6 f with overshoot; held slide pose; exit or jump branch.
- [ ] Mirrored wall-run and wall-kick clips; side picked from the wall normal.
- [ ] Upper-body attack variants with unkeyed hips for attacking out of movement.
- [ ] Loop speeds matched to travel speed with `AdjustSpeed`.
- [ ] Procedural lean in `PreSimulation`, base-tracked, capped, distance-culled.
- [ ] Camera roll, FOV and trails paired with each verb.

## Sources
- Roblox docs (via [[Animation Priorities Blending and Layering in Roblox]]): per-joint priority resolution, unkeyed joints left to lower tracks, `AnimationTrack:AdjustSpeed`
- [Roblox docs: Motor6D](https://create.roblox.com/docs/reference/engine/classes/Motor6D) (`Transform`, `C0`, `C1`) · [RunService.PreSimulation](https://create.roblox.com/docs/reference/engine/classes/RunService#PreSimulation)
- [Game Developer: Designer interview, getting Titanfall's controls just right](https://www.gamedeveloper.com/design/designer-interview-getting-i-titanfall-i-s-controls-just-right) (camera tilt away from the wall, tilting before the run starts; slide pose)
- LihFolk Vault V2: Snippets - Procedural Motion (lean into turns and acceleration; PreSimulation; never compound Transform; 20° cap) · Locomotion Systems (dash lean overshoot keys; authored ground speed) · Parkour Moves - Vault, Ledge Grab, Mantle and Wall-Run (hand-contact markers, IKControl on the ledge)
- Deepwoken Wiki: [Movement](https://deepwoken.fandom.com/wiki/Movement) (momentum trails)

Related: [[Combat Movement Tech]] · [[Block Parry and Dodge Animations]] · [[Combat Animation Principles for R6]] · [[Combat Animation MOC]]
