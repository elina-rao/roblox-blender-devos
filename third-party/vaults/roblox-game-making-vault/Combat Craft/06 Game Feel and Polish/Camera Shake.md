---
tags: [game-feel, camera, camera-shake, trauma, perlin-noise, luau, roblox]
source_confidence: medium-high
updated: 2026-11-04
---
# Camera Shake

> [!tldr]
> - Use **trauma**: hits add a 0-to-1 value that decays linearly; visible shake = trauma squared (or cubed). Small hits barely register, stacked hits build, big hits are violent (Squirrel Eiserloh, GDC 2016).
> - Drive offsets with **smooth noise** (`math.noise`, a separate seed per axis), not `math.random` per frame. Noise works in slow-mo, is frame-rate independent and looks like a real camera.
> - In a 3D third-person game, shake mostly by **rotation** (yaw, pitch, roll). Translation clips the camera into walls and barely moves distant scenery.
> - Add **directional kicks** for hits with a direction (Vlambeer's trick: push the camera away from the force). Kicks are separate from random shake.
> - Apply shake on top of the camera, then undo it before the camera module runs next frame. Never let shake touch aim or the character.
> - Ship a shake slider. Shake is the first thing motion-sensitive players disable.

## The model (Eiserloh, "Juicing Your Cameras With Math")

1. Keep a hidden **trauma** value from 0 to 1.
2. Events add trauma: a big hit might add 0.5, a small one 0.1 to 0.2.
3. Trauma decreases at a constant linear rate every frame.
4. Shake magnitude = trauma^2 (or ^3). Eiserloh's demo shows why: with linear shake a large hit shakes for a long time then cuts off suddenly, and medium and large feel similar. With squared shake the difference between small, medium and large is obvious, and several small hits add up into one big one, like a spring settling.
5. Each axis offset = max angle * shake * noise(seed_axis, time * frequency).

His comparisons:
- **2D**: translation plus rotation together feels best.
- **3D first/third person**: translation looks wrong (near ground jitters, far islands barely move) and can push the camera into walls. Rotation-only feels better and keeps position safe. Tune yaw, pitch and roll amplitudes separately.
- **VR**: do not shake.
- **Noise over random**: per-frame random has effectively infinite frequency, so in slow-motion it still jitters at full speed. Perlin noise is a function of time, so it slows down with time scale, has a tunable frequency, and is reproducible. Use different seeds per axis or the axes move together (always dipping when it yaws left).
- Do not mutate the real camera; compute a shaken copy for rendering.

## Directional kicks and recoil

Random shake says "something big happened". A **kick** says "from there". Nijman's "The art of screenshake" adds a small camera push opposite to the firing direction on top of shake. For melee:

| Event | Kick | Label |
|---|---|---|
| You land a heavy hit | Short pitch-down or push toward the target, about 0.5 to 1.5 degrees, return in 0.1 to 0.2 s | Rule of thumb |
| You get hit | Rotate away from the attacker's direction, slightly larger | Rule of thumb |
| Ground slam | Vertical (pitch) kick, plus trauma | Rule of thumb |
| Dash | FOV punch, not shake | Rule of thumb; see [[Combat Camera]] |

Kicks use a spring or a finite envelope back to zero, not noise.

## Roblox specifics

- Bind at render priority **after** the default camera: `RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 1, fn)` and multiply `Camera.CFrame` by the offset.
- **Undo before the camera module.** Some camera code reads the current `Camera.CFrame` to compute the next frame; if your offset is still there, rotation drifts. Bind a second step at `Camera.Value - 1` that removes last frame's offset (the vault's "Camera Shake and Camera FX" describes the same undo/redo pattern).
- `math.noise` returns 0 at integer coordinates (Roblox docs). Use non-integer seeds and multiply time by a non-integer frequency.
- `math.noise` mostly stays well inside -1 to 1 (roughly -0.5 to 0.5 in practice; Roblox docs say values can occasionally fall outside -1..1). Scale by about 2 and clamp.
- Frame-rate bug seen in older modules: a DevForum thread on the EZ Camera Shake port reports shake that is much stronger at 400 fps than at 30 fps. Time-based noise plus `dt`-based decay avoids it.
- At low frame rates, high-frequency noise aliases into random jitter. The vault suggests capping frequency to about 0.4 x smoothed fps (rule of thumb).
- Onlookers: scale trauma from other players' hits by distance (for example full at 20 studs, zero at 100; rule of thumb) and by a lower factor (0.3x).

## Strict Luau trauma shake

> [!warning] Untested sketch
> Written against documented APIs (`RunService:BindToRenderStep`, `Enum.RenderPriority`, `math.noise`, `Camera.CFrame`, `CFrame.Angles`). Not run in Studio. Test in a place with the default camera and with shift-lock before shipping.

```lua
--!strict
-- TraumaShake: client-only camera shake with trauma^2, per-axis Perlin noise,
-- rotation-only offsets, directional kicks, and undo before the camera module.
local RunService = game:GetService("RunService")

local TraumaShake = {}

-- Tunables (rule-of-thumb starting points)
local DECAY_PER_SECOND = 1.3 -- trauma lost per second (linear)
local EXPONENT = 2 -- 2 = squared, 3 = cubed
local FREQUENCY = 17.3 -- noise speed in Hz-ish; non-integer on purpose
local MAX_YAW = math.rad(2.5)
local MAX_PITCH = math.rad(2.5)
local MAX_ROLL = math.rad(4)
local KICK_STIFFNESS = 22 -- how fast kicks return (per second)
local KICK_EPSILON = 1e-4

local SEED_YAW, SEED_PITCH, SEED_ROLL = 13.37, 71.91, 151.43 -- non-integers

local trauma = 0
local intensity = 1 -- player setting 0..1 (shake slider)
local clock = 0
local kickPitch, kickYaw = 0, 0
local lastOffset = CFrame.identity
local bound = false

local function noise(seed: number, t: number): number
	return math.clamp(math.noise(seed, t * FREQUENCY, 0.5) * 2, -1, 1)
end

function TraumaShake.addTrauma(amount: number)
	trauma = math.clamp(trauma + amount, 0, 1)
end

-- Directional kick in degrees (positive pitch tilts the view up).
function TraumaShake.kick(pitchDegrees: number, yawDegrees: number)
	kickPitch += math.rad(pitchDegrees)
	kickYaw += math.rad(yawDegrees)
end

function TraumaShake.setIntensity(scale: number)
	intensity = math.clamp(scale, 0, 1)
end

local function undo()
	local camera = workspace.CurrentCamera
	if camera and lastOffset ~= CFrame.identity then
		camera.CFrame = camera.CFrame * lastOffset:Inverse()
	end
	lastOffset = CFrame.identity
end

local function apply(dt: number)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	clock += dt
	trauma = math.max(0, trauma - DECAY_PER_SECOND * dt)

	-- Kicks return exponentially, snapped to exactly zero when tiny.
	local keep = math.exp(-KICK_STIFFNESS * dt)
	kickPitch *= keep
	kickYaw *= keep
	if math.abs(kickPitch) < KICK_EPSILON then kickPitch = 0 end
	if math.abs(kickYaw) < KICK_EPSILON then kickYaw = 0 end

	local shake = (trauma ^ EXPONENT) * intensity
	local yaw = MAX_YAW * shake * noise(SEED_YAW, clock) + kickYaw * intensity
	local pitch = MAX_PITCH * shake * noise(SEED_PITCH, clock) + kickPitch * intensity
	local roll = MAX_ROLL * shake * noise(SEED_ROLL, clock)

	if yaw == 0 and pitch == 0 and roll == 0 then
		return
	end
	local offset = CFrame.Angles(pitch, yaw, 0) * CFrame.Angles(0, 0, roll)
	camera.CFrame = camera.CFrame * offset
	lastOffset = offset
end

function TraumaShake.start()
	if bound then
		return
	end
	bound = true
	RunService:BindToRenderStep("TraumaShakeUndo", Enum.RenderPriority.Camera.Value - 1, function(_dt: number)
		undo()
	end)
	RunService:BindToRenderStep("TraumaShakeApply", Enum.RenderPriority.Camera.Value + 1, apply)
end

function TraumaShake.stop()
	if not bound then
		return
	end
	bound = false
	RunService:UnbindFromRenderStep("TraumaShakeUndo")
	RunService:UnbindFromRenderStep("TraumaShakeApply")
	undo()
	trauma, kickPitch, kickYaw = 0, 0, 0
end

return TraumaShake
```

Usage: `TraumaShake.start()` once from a LocalScript; on a confirmed heavy hit, `TraumaShake.addTrauma(0.3)` and `TraumaShake.kick(-0.8, 0)`. Wire `setIntensity` to the settings slider and to 0 under reduced motion.

Things to verify in Studio: that undoing at `Camera - 1` does not fight a custom camera you write later (if you own the camera with a `Scriptable` type, just add the offset in your own update instead); behaviour in first person (consider halving amplitudes); and that roll does not disorient with shift-lock.

## Tuning starting points (rule of thumb)

| Event | Trauma added | Notes |
|---|---|---|
| Light M1 | 0 | Shake on light hits is noise |
| M1 ender / block break | 0.10 to 0.15 | Squared, so barely visible alone |
| Ability hit / parry | 0.25 to 0.35 | |
| Ultimate impact / kill | 0.5 to 0.7 | Plus impact frames |
| Onlooker of someone else's ultimate | 0.3x with distance falloff | |

Vault reference (measured in one game): ultimate shake at 16 Hz noise, 1.45 trauma/s decay, 2.6 degree base amplitude.

## Common mistakes

- `math.random` offsets each frame: jittery, frame-rate dependent, broken in slow-mo.
- Same noise channel for all axes, so the camera moves diagonally in lockstep.
- Translation shake in third person: camera clips through walls during the biggest moments.
- Writing `Camera.CFrame` without undoing it: slow drift in rotation after many hits.
- Shake on every hit; players stop seeing it and start disabling it.
- Integer inputs to `math.noise`, giving zero.
- Shaking the character or the aim direction instead of the render camera.
- No slider, no reduced-motion path.

## Checklist

- [ ] Trauma 0-1, linear decay, shake = trauma^2 or ^3.
- [ ] Per-axis noise with distinct non-integer seeds.
- [ ] Rotation only in third person; translation only if you own collision.
- [ ] Directional kicks for directional hits, returning to exactly zero.
- [ ] Undo before the camera module, apply after.
- [ ] Onlooker falloff and per-source caps.
- [ ] Shake slider and reduced motion.

## Related

[[Combat Camera]] · [[Hit-Stop and Impact Frames]] · [[Screen Effects]] · [[Haptics and Rumble]] · [[Slow Motion and Time Effects]] · [[Game Feel Principles for Combat]] · [[Game Feel MOC]]

## Sources

- Squirrel Eiserloh, "Math for Game Programmers: Juicing Your Cameras With Math", GDC 2016 (video): https://www.youtube.com/watch?v=tu-Qe66AvtY
- GDC Vault entry: https://gdcvault.com/play/1023146/Math-for-Game-Programmers-Juicing
- Game Developer summary: https://www.gamedeveloper.com/programming/video-sprucing-up-cameras-with-math
- Bevy 2D screen shake example (follows the talk): https://bevy.org/examples/camera/2d-screen-shake/
- Jan Willem Nijman, "The art of screenshake": https://www.youtube.com/watch?v=AJdEqssNZ-U
- DevForum, EZ Camera Shake ported to Roblox (frame-rate issue in thread): https://devforum.roblox.com/t/ez-camera-shake-ported-to-roblox/98482
- DevForum, CameraShakeUpdated: https://devforum.roblox.com/t/camerashakeupdated-simple-camerascreen-shaking-module/3621709
- Roblox docs, math library (noise): https://create.roblox.com/docs/reference/engine/libraries/math
- Roblox docs, RunService BindToRenderStep: https://create.roblox.com/docs/reference/engine/classes/RunService
- LihFolk Vault V2: "Camera Shake and Camera FX", "Hit-Stop and Screen Shake Tuning by Numbers"
