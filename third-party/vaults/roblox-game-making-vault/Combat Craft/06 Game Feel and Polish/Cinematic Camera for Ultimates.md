---
tags: [game-feel, camera, cinematics, ultimates, scriptable-camera, bindtorenderstep, tweenservice, letterbox, dolly-zoom, roblox, luau]
source_confidence: medium (camera API from Roblox docs and the official Roblox Creators camera video; shot grammar from the reference project via LihFolk; the Luau sequencer is untested)
updated: 2026-11-05
---
# Cinematic Camera for Ultimates

> [!tldr]
> - Take the camera with `Camera.CameraType = Enum.CameraType.Scriptable`, drive `CFrame` and `FieldOfView` from **one** `RunService:BindToRenderStep` callback at `Enum.RenderPriority.Camera.Value + 1`, and give it back by setting `CameraSubject` to the **current** character's Humanoid and then `CameraType = Custom`. Restore on finish, death, `CharacterRemoving`, interrupt and a watchdog.
> - Author every shot **relative to a frozen anchor** (the attacker's cast CFrame, flattened, sent by the server), not the live root, so a jittery or knocked-back root never shakes the shot.
> - Keyframes = `{ t, offset CFrame, FOV, easing, cut? }`. Ease with `TweenService:GetValue`; a `cut` key snaps instead of interpolating.
> - Blend out over 0.3-0.55 s into the player's real camera: switch to `Custom` first, then lerp from the last shot toward what the camera module writes each frame, undoing your write before the module runs again (the pattern from the official Roblox camera video).
> - Old tutorials use `Camera:Interpolate` and tween `CameraType` with strings. Use the render-step sequencer or `TweenService` instead.

Labels: **[Docs]** · **[Official video]** Roblox Creators "How to manipulate the camera" · **[Ref]** reference project via LihFolk · **[Rule of thumb]** · **[Untested]**.

## 1. What the default camera does (what you are taking over)

- The PlayerModule camera scripts write `workspace.CurrentCamera.CFrame` every frame from a render step at `Enum.RenderPriority.Camera` (200). Input runs at 100, Character at 300 **[Ref, Docs]**.
- `CameraType = Scriptable` stops them writing; your code owns `CFrame` and `FieldOfView` **[Docs]**.
- `FieldOfView` is **vertical**, 1-120, default 70 **[Docs]**.
- Set `Camera.Focus` near what you are looking at; some rendering detail (lights, LOD) is based on distance from the focus **[Docs, Official video]**.
- Back to `Custom`: the module follows `CameraSubject`. Setting `CFrame` right after switching to Custom does nothing; the subject drives it. If the player respawned during the cutscene, the saved subject is the dead Humanoid, so look up the new one (DevForum reset threads).

## 2. Shot vocabulary for ultimates

| Shot | Framing (relative to anchor) | Use | Notes |
|---|---|---|---|
| HERO | Low (eye at waist height), close, looking up at the attacker, slight dutch (3-7° roll) | Cut-in, awakening reveal | Low angle = imposing (Broly breakdown). Push in slowly |
| ESTABLISH | Wide behind the attacker, victim in frame | Wind-up | Shows the space before the hit |
| OTS | Over the attacker's shoulder at the victim | Charge, aim | Classic fighting-game ult framing |
| TRACK | Side-on, moving with a travelling attacker | Dash-in ults | Keep the camera speed below the attacker's |
| LOW 3/4 PAST VICTIM | Low three-quarter from behind the victim, attacker facing camera | Release / climax | The attacker strikes *toward* the lens (see [[Anime Fight Cinematography]]) |
| SMASH CUT REVERSE | 180° reverse on the impact frame | Top-tier climax | Hide the cut under the impact frames |
| CRANE / AFTERMATH | Pull up and back, wide | Result | Shows where the victim flew |
| TOP-DOWN | High overhead | Huge AoE, destruction radius | JJS footage uses high overheads for destruction **[Observed]** |

Grammar rules **[Ref]**: cut on action, a wide after the big moment, raycast every eye clear of walls, return to the player's own camera.

## 3. Camera tricks in Roblox terms

| Trick | How | Numbers (rule of thumb) |
|---|---|---|
| **FOV punch** | Snap FOV −3 to −8° (in) or +6 to +12° (out) in 0.05-0.12 s, ease back over 0.2-0.5 s | Ref tier table: punch −3 to −8, widen +5 to +14, kick −3 to −8 **[Ref]** |
| **Dolly zoom** (vertigo) | Move the camera along its look while changing FOV so the subject stays the same size: `d2 = d1 * tan(fov1/2) / tan(fov2/2)` (angles in radians) | 0.4-0.8 s on a reveal; FOV 70 → 35 roughly doubles the distance |
| **Push-in** | Lerp the offset forward 1-3 studs over the shot, Sine/Quad Out | Hero shots |
| **Dutch tilt** | Multiply the offset by `CFrame.Angles(0, 0, math.rad(roll))` | 3-7°; ease it out |
| **Hard cut** | `cut = true` key: hold, then snap | Cut on contact, under an impact frame |
| **Letterbox** | Two black Frames, top and bottom, tween height to 9.5-12% of the screen | Draw over the HUD in cutscenes; under the HUD for additive onlooker effects **[Ref]** |
| **Camera slow-mo** | Evaluate the shot at a warped time that runs slower for a moment | See §6 |
| **Shake** | Add Perlin offset after the shot is computed, inside the same callback | Shake *after* the hit-stop freeze ends ([[Camera Shake]]) |

## 4. The sequencer (strict Luau)

> [!warning] Untested sketch
> Written against the documented Camera, RunService and TweenService APIs and the patterns in the official Roblox camera video and the LihFolk "Cameras and Cutscenes" note. Not run in Studio. Test with shift-lock on, in first person, on respawn mid-cutscene and with two clients.

```lua
--!strict
-- CinematicCamera (ModuleScript in ReplicatedStorage, required by a LocalScript).
-- One cinematic at a time. Shots are relative to a frozen anchor CFrame.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

export type Key = {
	t: number, -- seconds from the start of the cinematic
	offset: CFrame, -- camera CFrame relative to the anchor
	fov: number, -- vertical FOV, 1-120
	style: Enum.EasingStyle?, -- easing INTO this key (default Sine)
	dir: Enum.EasingDirection?, -- default InOut
	cut: boolean?, -- true: hold the previous key, then snap to this one at t
}

export type Options = {
	anchor: CFrame, -- frozen cast CFrame from the server (flat, attacker root)
	keys: { Key }, -- sorted by t; keys[1].t must be 0
	startAt: number?, -- seconds already elapsed (late start; from server time)
	blendOut: number?, -- seconds to blend back to the player camera (default 0.45)
	subjectHeight: number?, -- studs above the anchor used for wall checks (default 2.5)
	ignore: { Instance }?, -- excluded from wall raycasts (characters, VFX)
	onFinished: (() -> ())?,
}

local BIND_SHOT = "UltCinematicShot"
local BIND_UNDO = "UltCinematicUndo"
local WATCHDOG_NO_FRAME = 0.6

local CinematicCamera = {}

local stopActive: ((immediate: boolean) -> ())? = nil

local function sample(keys: { Key }, t: number): (CFrame, number)
	local first = keys[1]
	if t <= first.t then
		return first.offset, first.fov
	end
	for i = 2, #keys do
		local k1 = keys[i]
		if t < k1.t then
			local k0 = keys[i - 1]
			if k1.cut then
				return k0.offset, k0.fov
			end
			local span = math.max(k1.t - k0.t, 1e-3)
			local a = TweenService:GetValue(
				math.clamp((t - k0.t) / span, 0, 1),
				k1.style or Enum.EasingStyle.Sine,
				k1.dir or Enum.EasingDirection.InOut
			)
			return k0.offset:Lerp(k1.offset, a), k0.fov + (k1.fov - k0.fov) * a
		end
	end
	local last = keys[#keys]
	return last.offset, last.fov
end

-- Pull the eye toward the subject if a wall is between them.
local function clearEye(subject: Vector3, eye: CFrame, params: RaycastParams): CFrame
	local delta = eye.Position - subject
	local hit = workspace:Raycast(subject, delta, params)
	if hit then
		local pos = hit.Position + hit.Normal * 0.5
		return eye.Rotation + pos
	end
	return eye
end

local function currentHumanoid(): Humanoid?
	local char = Players.LocalPlayer.Character
	return if char then char:FindFirstChildOfClass("Humanoid") else nil
end

function CinematicCamera.isActive(): boolean
	return stopActive ~= nil
end

function CinematicCamera.stop(immediate: boolean)
	if stopActive then
		stopActive(immediate)
	end
end

function CinematicCamera.play(opts: Options): boolean
	if stopActive or #opts.keys == 0 then
		return false
	end
	local player = Players.LocalPlayer
	local camera = workspace.CurrentCamera
	local keys = opts.keys
	local length = keys[#keys].t
	local blendOut = opts.blendOut or 0.45
	local startAt = opts.startAt or 0
	if startAt >= length then
		return false -- arrived too late; skip the cinematic entirely
	end

	local savedFov = camera.FieldOfView
	local savedSubject = camera.CameraSubject
	local subject = opts.anchor.Position + Vector3.new(0, opts.subjectHeight or 2.5, 0)

	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = opts.ignore or {}

	local t0 = os.clock() - startAt
	local lastFrame = os.clock()
	local phase = "shot" -- "shot" | "blend" | "done"
	local lastShotCF = camera.CFrame
	local lastShotFov = savedFov
	local blendStart = 0
	local moduleCF: CFrame? = nil
	local connections: { RBXScriptConnection } = {}

	local function finish()
		if phase == "done" then
			return
		end
		phase = "done"
		RunService:UnbindFromRenderStep(BIND_SHOT)
		RunService:UnbindFromRenderStep(BIND_UNDO)
		for _, c in connections do
			c:Disconnect()
		end
		if moduleCF then
			camera.CFrame = moduleCF -- leave no offset for the module to read back
		end
		camera.FieldOfView = savedFov
		camera.CameraSubject = currentHumanoid() or savedSubject
		camera.CameraType = Enum.CameraType.Custom
		stopActive = nil
		if opts.onFinished then
			task.spawn(opts.onFinished)
		end
	end

	local function beginBlend()
		if phase ~= "shot" then
			return
		end
		phase = "blend"
		blendStart = os.clock()
		camera.CameraSubject = currentHumanoid() or savedSubject
		camera.CameraType = Enum.CameraType.Custom -- the module resumes next frame
	end

	stopActive = function(immediate: boolean)
		if immediate then
			finish()
		else
			beginBlend()
		end
	end

	camera.CameraType = Enum.CameraType.Scriptable

	-- Before the camera module: hand back the CFrame the module wrote last frame,
	-- so our blended write never leaks into its next update.
	RunService:BindToRenderStep(BIND_UNDO, Enum.RenderPriority.Camera.Value - 1, function()
		if phase == "blend" and moduleCF then
			camera.CFrame = moduleCF
		end
	end)

	RunService:BindToRenderStep(BIND_SHOT, Enum.RenderPriority.Camera.Value + 1, function()
		local now = os.clock()
		lastFrame = now
		if phase == "shot" then
			local t = now - t0
			if t >= length then
				beginBlend()
			else
				local offset, fov = sample(keys, t)
				lastShotCF = clearEye(subject, opts.anchor * offset, params)
				lastShotFov = fov
				camera.CFrame = lastShotCF
				camera.FieldOfView = fov
				camera.Focus = CFrame.new(subject)
			end
		end
		if phase == "blend" then
			moduleCF = camera.CFrame -- what the module produced this frame
			local a = TweenService:GetValue(
				math.clamp((now - blendStart) / blendOut, 0, 1),
				Enum.EasingStyle.Sine,
				Enum.EasingDirection.Out
			)
			camera.CFrame = lastShotCF:Lerp(moduleCF :: CFrame, a)
			camera.FieldOfView = lastShotFov + (savedFov - lastShotFov) * a
			if a >= 1 then
				finish()
			end
		end
	end)

	-- Exit paths: death and character removal snap back at once.
	local hum = currentHumanoid()
	if hum then
		table.insert(connections, hum.Died:Connect(finish))
	end
	table.insert(connections, player.CharacterRemoving:Connect(finish))

	-- Watchdog: frames stopped, or the cinematic overran.
	task.spawn(function()
		while phase ~= "done" do
			task.wait(0.25)
			local now = os.clock()
			if now - lastFrame > WATCHDOG_NO_FRAME or now - t0 > length + blendOut + 2 then
				finish()
			end
		end
	end)

	return true
end

return CinematicCamera
```

Notes on the sketch:
- **Anchor**: the server sends `CFrame.lookAt(root.Position, root.Position + flatLook)` at confirm time. Attacker and victim clients both use it, so they see the same shots in the same world place.
- **Late start**: pass `startAt = workspace:GetServerTimeNow() - serverStartTime`. A client that receives the event 120 ms late starts 120 ms in and ends with everyone else. Do the same for the animation tracks (`TimePosition` after `Play`).
- **FOV ownership**: while `isActive()` is true, your FOV envelope system and kit shake helpers must yield ([[Combat Camera]] layering). The reference project gates every kit camera helper through one check **[Ref]**.
- **Wall check** pulls the eye in when blocked. Snap in immediately; easing in lets the wall cover the subject for a few frames **[Ref]**.
- **First person / VR**: skip the cinematic (or only do grade and letterbox) when the player is zoomed into first person or in VR **[Ref]**.

### Example keys (standard-tier strike, about 2.9 s)

```lua
local K = CFrame.new
local A = CFrame.Angles
local keys = {
	{ t = 0.00, offset = K(1.5, 0.6, -4.5) * A(math.rad(14), math.rad(160), math.rad(5)), fov = 50 }, -- HERO: low, in front, looking back up
	{ t = 0.60, offset = K(1.2, 0.8, -3.6) * A(math.rad(12), math.rad(160), 0), fov = 46 }, -- push-in, dutch eases out
	{ t = 0.62, offset = K(3, 4, 9) * A(math.rad(-12), math.rad(15), 0), fov = 60, cut = true }, -- ESTABLISH behind
	{ t = 1.20, offset = K(2.5, 3.5, 7.5) * A(math.rad(-10), math.rad(18), 0), fov = 58 },
	{ t = 1.22, offset = K(-4, 1, -14) * A(math.rad(8), math.rad(200), 0), fov = 55, cut = true }, -- LOW 3/4 past victim
	{ t = 1.40, offset = K(-3.5, 1, -12.5) * A(math.rad(8), math.rad(200), 0), fov = 64, style = Enum.EasingStyle.Quad, dir = Enum.EasingDirection.Out }, -- climax FOV kick out
	{ t = 2.10, offset = K(-3.3, 1.2, -12) * A(math.rad(8), math.rad(200), 0), fov = 62 }, -- slow drift in slow-mo
	{ t = 2.12, offset = K(0, 14, 16) * A(math.rad(-38), 0, 0), fov = 70, cut = true }, -- AFTERMATH crane
	{ t = 2.90, offset = K(0, 18, 20) * A(math.rad(-40), 0, 0), fov = 70 },
}
```
The rotations above are placeholders. Author the real values by posing a camera in Studio relative to a dummy at the origin and copying `anchor:ToObjectSpace(camera.CFrame)`, or export them from your animator's camera track ([[Ultimate Animation Workflow]]).

## 5. Letterbox and HUD hiding

```lua
--!strict
-- Letterbox (client). Untested sketch.
local TweenService = game:GetService("TweenService")
local Players = game:GetService("Players")

local gui = Instance.new("ScreenGui")
gui.Name = "Letterbox"
gui.IgnoreGuiInset = true
gui.ScreenInsets = Enum.ScreenInsets.None -- full screen, ignore safe areas
gui.DisplayOrder = 50 -- above the HUD during cinematics
gui.ResetOnSpawn = false
gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

local function bar(anchorY: number): Frame
	local f = Instance.new("Frame")
	f.BackgroundColor3 = Color3.new(0, 0, 0)
	f.BorderSizePixel = 0
	f.AnchorPoint = Vector2.new(0, anchorY)
	f.Position = UDim2.fromScale(0, anchorY)
	f.Size = UDim2.fromScale(1, 0)
	f.Parent = gui
	return f
end
local top, bottom = bar(0), bar(1)

local function setLetterbox(fraction: number, seconds: number)
	local info = TweenInfo.new(seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	for _, f in { top, bottom } do
		TweenService:Create(f, info, { Size = UDim2.fromScale(1, fraction) }):Play()
	end
end

return setLetterbox -- setLetterbox(0.11, 0.3) in; setLetterbox(0, 0.3) out
```
- On phones the bars misbehaved until the ScreenGui ignored safe areas and was excluded from the game's UI auto-scaler **[Ref]**.
- Hide other ScreenGuis by remembering which were enabled and restoring only those; hide CoreGui with `StarterGui:SetCoreGuiEnabled` inside `pcall` **[Ref]**.

## 6. Camera-time slow motion

Slow the **camera's clock**, not the world: evaluate the shot at a warped time `u` that runs at rate `k` for `d` seconds after the climax, then ramps back to 1 **[Ref]**. Animations and particles are slowed separately ([[Slow Motion and Time Effects]]); the server is untouched.

```lua
-- Warped time: real seconds t -> shot seconds u. climax c, slow length d, rate k, ramp r.
local function warp(t: number, c: number, d: number, k: number, r: number): number
	if t <= c then return t end
	if t <= c + d then return c + (t - c) * k end
	local x = math.min(t - c - d, r)
	-- quadratic ramp from rate k to 1 over r seconds keeps velocity continuous
	local ramp = k * x + (1 - k) * x * x / (2 * r)
	return c + d * k + ramp + math.max(t - c - d - r, 0)
end
```
A warped shot ends later in real time than its keys say. Either author the keys in warped time and extend `length`, or pass `warp` into `sample` and compute the real end.

## Common mistakes

- Restoring with only `CameraType = Custom` while `CameraSubject` still points at the dead Humanoid: camera stuck where the player died (DevForum).
- `Camera:Interpolate` from old tutorials; string camera types. Use the sequencer or TweenService.
- Shots relative to the **live** root: knockback or jitter shakes the whole shot.
- Two scripts writing `FieldOfView` (kit FOV punch plus the cinematic).
- No blend back: the camera snaps to a different yaw and zoom.
- Forgetting `Focus`, so lighting looks wrong in far shots **[Official video]**.
- Eyes inside walls on tight maps; no raycast.
- Wide 16:9 framing with the subject near the edge; on 4:3 tablets it is off screen. Keep subjects in the centre 60% **[Ref]**.
- Locking the camera of a player in first person or VR.

## Checklist

- [ ] One render step at `Camera + 1` writes CFrame, FOV and Focus.
- [ ] Shots relative to a server-sent frozen anchor.
- [ ] Restore sets subject (current Humanoid) then `Custom`, restores FOV; runs on finish, death, `CharacterRemoving`, interrupt and watchdog.
- [ ] Blend out 0.3-0.55 s into the player's camera.
- [ ] Late start supported via server time.
- [ ] Letterbox ignores safe areas; HUD restored to its previous state.
- [ ] Wall raycast on every eye.
- [ ] Reduced motion: cuts instead of swoops, no dutch, no shake (`GuiService.ReducedMotionEnabled` per the official video; check current docs).

## Related

[[Ultimate Move Staging]] · [[Multiplayer Cinematics and Fairness]] · [[Combat Camera]] · [[Camera Shake]] · [[Slow Motion and Time Effects]] · [[Screen Effects]] · [[Styl Camera Tracks and Shake]] · [[Ultimate Animation Workflow]] · [[Game Feel MOC]]

## Sources

- Roblox docs, Camera guide: https://create.roblox.com/docs/workspace/camera · Camera class: https://create.roblox.com/docs/reference/engine/classes/Camera · RunService (BindToRenderStep): https://create.roblox.com/docs/reference/engine/classes/RunService · TweenService (GetValue, SmoothDamp): https://create.roblox.com/docs/reference/engine/classes/TweenService
- Roblox Creators, "How to manipulate the camera on Roblox" (TweenService cutscene, blending back to Custom with GetValue at Camera+1, resetting the CFrame after render, Focus, reduced motion): https://www.youtube.com/watch?v=Iht0ddcLWFU
- DevGabe, "Camera Movement Cutscenes" (Scriptable plus Camera:Interpolate, CameraSubject on return; shows the old pattern): https://www.youtube.com/watch?v=m2G0XwHE9WM
- Ludius, "How To Make Cutscenes Like A Pro" (camera rig, RenderStepped follow, restore): https://www.youtube.com/watch?v=6D9T4iaQHAc
- DevForum: "Camera is stuck in the air when the CameraType is back to custom": https://devforum.roblox.com/t/camera-is-stuck-in-the-air-when-the-cameratype-is-back-to-custom/909434 · "Resetting camera is not working?": https://devforum.roblox.com/t/resetting-camera-is-not-working/639838 · "How do I make the camera go back to the player after a cutscene?": https://devforum.roblox.com/t/how-do-i-make-the-camera-go-back-to-the-player-after-a-cutscene/3655403
- LihFolk Vault V2: "Cameras and Cutscenes" (undo/apply at Camera±1, watchdog, letterbox on phones), "Cinematic Ultimates" (shot grammar, camera-time slow-mo, tier values)
