---
tags: [marketing, trailer, capture, freecam, captureservice, obs, depth-of-field, dev-tools, camera, roblox, luau]
source_confidence: medium (free camera and CaptureService facts from the Roblox docs read 2026-11-05; capture workflow built on the LihFolk trailer and short-form notes; OBS values are common community practice, not checked against OBS docs; the capture-mode Luau is untested)
updated: 2026-11-05
---
# Capturing Combat for Trailers

> [!tldr]
> - **Use the built-in free camera first.** In the live client it works for the owner and anyone with edit permission. Toggle with Left Shift + P. It has a config menu (Up arrow) with stiffness, **Player Lock**, and custom depth of field and colour post-processing, plus Ctrl + Left Shift + **G / C / B / N** to hide core UI, ScreenGuis, BillboardGuis and nameplates. The config menu needs `Workspace.PlayerScriptsUseInputActionSystem` set to Enabled **[Docs]**.
> - **Add a dev-only capture mode for what freecam can't do:** freeze time (anchor roots on the server, pause animations and particles on clients), presentation slow-mo, a HUD-off switch your UI respects, and auto-focus depth of field. Gate it through `DevAccess` as a tool that **never runs in live public servers**.
> - **Film in a capture place:** a copy of the live place with identical lighting, team or test accounts, and a private server. No real players' names, no voice chat.
> - **Record clean:** OBS at a constant 60 fps (120 if you plan slow-mo in the edit), a high-quality CQP/CRF setting, MKV remuxed to MP4, game audio on its own track. Also capture a pass at mid graphics as an **honesty check**.
> - **`CaptureService` now lists video** (`StartVideoCaptureAsync` / `StopVideoCapture`), but no length, resolution or fps is documented. It's a player feature (save to gallery, share), not a production recorder. LihFolk V2 still calls video capture unverified, so that note is dated.

Labels: **[Docs]** Roblox creator docs, read 2026-11-05 · **[LihFolk]** · **[Reported]** · **[Rule of thumb]** · **[Untested]**.

## 1. Tool stack

| Need | Tool | Notes |
|---|---|---|
| Smooth fly-through, orbit, dutch | Built-in freecam | Low stiffness plus Shift (slow) gives dolly moves without scripting **[Docs, LihFolk]** |
| Follow a fighter | Freecam **Player Lock** | Cycle targets. Best for real duels between team accounts |
| Hide UI | Ctrl + Left Shift + G (core), C (ScreenGuis), B (BillboardGuis), N (nameplates) | Same users as freecam, always in Studio **[Docs]** |
| Depth of field, bloom, grading | Freecam custom post-processing | It **replaces** the game's effects while on **[Docs]**. Keep it subtle for the store video |
| Freeze time, slow-mo, orbit a frozen hit | **Capture mode** (§4) | Our tool |
| Re-shoot one real fight from new angles | Server trace replay from [[Spectating and Kill Cams]] | Anchored dummy rigs re-play a recorded fight. Still real gameplay, so it's honest |
| Scripted, repeatable ult shots | The ult sequencer in [[Cinematic Camera for Ultimates]] | The in-game camera **is** the trailer shot, so the footage stays authentic |
| Player-made clips | `CaptureService` (§3) | Free marketing from players, not your pipeline |
| Recording | OBS Studio (§5) | Or GPU vendor recorders. Constant frame rate matters most |

## 2. The capture place

1. **Copy the live place** into a capture place in the same universe. Keep lighting, post-processing and graphics features **identical** ([[Lighting for Combat Readability]]).
2. **Accounts:** the team's alts or test accounts, all with readable, neutral names. Hide nameplates anyway. Never film real players without consent, and never record voice chat **[LihFolk]**.
3. **Private server or Team Test**, so randoms don't wander into shots.
4. **Capture flags**, gated by `DevAccess` and listed in `TEST_PLACES` ([[Developer-only Combat Tools and Permissions]]): unlock all moves, full ult meter, set HP, spawn a labelled dummy. They make shots possible. They must never change what a move **does**.
5. **Graphics:** record at quality level 10, then do a second pass at a mid level as an honesty check. If the trailer looks like a different game from what a phone player sees, it's misleading ([[Combat Trailer and Clip Editing]] §6, [[Graphics Quality and VFX Scaling]]).
6. **Frame rate:** check the Roblox client's frame-rate cap. Newer clients reportedly have a maximum frame rate setting above 60 **[Reported, check your client]**. Recording 120 fps needs the game to render 120 fps.

### Shot list for a combat game **[Rule of thumb]**

| Shot | Camera | Takes |
|---|---|---|
| Clean 4-hit M1 string into ender with knockback | Player cam (shift-lock), then a low 3/4 freecam | 5 to 10 |
| Parry clash close-up | Freecam, side-on, FOV 40 to 50, DOF on the blades | 10+ (timing is hard) |
| Guard break into punish | Player cam | 5 |
| Each ultimate, full cinematic | The game's own sequencer, plus one freecam wide | 3 each |
| Wall splat and ground slam | Freecam, low, debris in the foreground | 5 |
| Air combo | Player Lock on the attacker | 5 |
| Team fight wide (4v4) | High freecam, slow push-in | 3 |
| KO with the game's slow-mo | Player cam and a freecam reverse | 5 |
| Frozen hero frame (for thumbnails and the trailer's end) | Capture mode freeze, then orbit | Many |
| Movement: dash, wall-run, sprint | Tracking Player Lock | 3 |

Log every usable take with one line (move, angle, good or bad) as you go **[LihFolk]**.

## 3. CaptureService (what it is for)

**[Docs]** members, read 2026-11-05:
- **Screenshots:** `TakeScreenshotCaptureAsync(onCaptureReady, captureParams)` (the sample passes a `UICaptureMode` option) and the older `CaptureScreenshot(onCaptureReady)`.
- **Video:** `StartVideoCaptureAsync(onCaptureReady, captureParams)` yields and returns `Enum.VideoCaptureStartedResult` (`Success`, `OtherError`, `CapturingAlready`, `NoDeviceSupport`, `NoSpaceOnDevice`). `StopVideoCapture()` ends it. The callback gets an `Enum.VideoCaptureResult`, and the sample treats `Success` and `TimeLimitReached` as usable, so a time limit exists, but its length isn't documented.
- **Gallery and sharing:** `PromptSaveCapturesToGallery`, `PromptShareCapture(content, launchData, onAccepted, onDenied)`, `PromptCaptureGalleryPermissionAsync`, `ReadCapturesFromGalleryAsync`, `UploadCaptureAsync` / `StartUploadCaptureAsync`. Events: `CaptureBegan`, `CaptureEnded`.
- The methods need the Capture capability. The page doesn't say client-only or list rate limits.

**Use it for:** a player "Clip that" button after a KO or clutch, which records the next few seconds or saves a screenshot and prompts a share with launch data. Hide the HUD on `CaptureBegan`. **Don't use it for:** trailer masters. Resolution, bitrate and fps aren't documented, and saving goes through the player's gallery prompts.

## 4. Dev-only capture mode (strict Luau, UNTESTED)

Adds to `DevAccess.TOOLS`: `capture = { minRole = 2, live = "no" }`. Because of `live = "no"`, the commands only run in Studio and in `TEST_PLACES`, so the capture place has to be listed there. Remotes: `ReplicatedStorage.Remotes.CaptureCmd` (client → server) and `CaptureState` (server → all clients).

**What it does**
- **Freeze:** the server anchors every character root and every model tagged `CaptureFreeze`. Each client pauses animation tracks (`AdjustSpeed(0)`) and particles (`ParticleEmitter.TimeScale = 0`). Then fly freecam around the frozen hit.
- **Slow-mo:** the same scaling at 0.5 or 0.25 on clients. **Presentation only**: physics, knockback flight and server timers run in real time ([[Slow Motion and Time Effects]]). For clean slow-mo of a whole exchange, record at 120 fps and slow it down in the edit.
- **HUD off:** sets a `CaptureMode` attribute your HUD code checks (so UI scripts don't re-enable themselves mid-shot), disables ScreenGuis and turns off the core GUI. Use the built-in B and N shortcuts for billboards and nameplates.
- **Auto-focus DOF:** a `DepthOfFieldEffect` on the camera whose `FocusDistance` tracks a chosen fighter every frame. Don't combine it with freecam's custom post-processing, which replaces game effects.

```lua
--!strict
-- ServerScriptService/Debug/CaptureServer.server.luau  (UNTESTED sketch)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CollectionService = game:GetService("CollectionService")
local DevAccess = require(script.Parent.DevAccess)

local remotes = ReplicatedStorage:WaitForChild("Remotes")
local cmdRemote = remotes:WaitForChild("CaptureCmd") :: RemoteEvent
local stateRemote = remotes:WaitForChild("CaptureState") :: RemoteEvent

local frozen = false
local timeScale = 1
local anchoredByUs: { [BasePart]: boolean } = {}
local lastCmd: { [Player]: number } = {}

local function rootOf(model: Instance): BasePart?
	if not model:IsA("Model") then
		return nil
	end
	local root = model:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		return root
	end
	return model.PrimaryPart
end

local function setFrozen(on: boolean)
	if on == frozen then
		return
	end
	frozen = on
	if on then
		local models: { Instance } = CollectionService:GetTagged("CaptureFreeze")
		for _, p in Players:GetPlayers() do
			if p.Character then
				table.insert(models, p.Character)
			end
		end
		for _, m in models do
			local root = rootOf(m)
			if root and not root.Anchored then
				root.Anchored = true
				anchoredByUs[root] = true
			end
		end
	else
		for root in anchoredByUs do
			if root.Parent then
				root.Anchored = false
			end
		end
		table.clear(anchoredByUs)
	end
end

cmdRemote.OnServerEvent:Connect(function(player: Player, cmd: any, value: any)
	if type(cmd) ~= "string" or #cmd > 16 then
		return
	end
	local t = os.clock()
	if (lastCmd[player] or 0) > t - 0.2 then
		return
	end
	lastCmd[player] = t
	if not DevAccess.allowed(player, "capture") then
		return -- live servers always land here (live = "no")
	end
	if cmd == "freeze" and type(value) == "boolean" then
		setFrozen(value)
	elseif cmd == "timeScale" and type(value) == "number" and value == value then
		timeScale = math.clamp(value, 0.1, 1)
	else
		return
	end
	print(string.format("[Capture] %d %s=%s frozen=%s scale=%.2f", player.UserId, cmd, tostring(value), tostring(frozen), timeScale))
	stateRemote:FireAllClients(frozen, timeScale)
end)

Players.PlayerAdded:Connect(function(p)
	stateRemote:FireClient(p, frozen, timeScale)
end)

Players.PlayerRemoving:Connect(function(p)
	lastCmd[p] = nil
end)
```

```lua
--!strict
-- StarterPlayerScripts/CaptureClient.client.luau  (UNTESTED sketch)
-- Every client applies freeze/slow-mo. Only role >= 2 gets the keys (cosmetic gate; the server re-checks).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local StarterGui = game:GetService("StarterGui")
local Workspace = game:GetService("Workspace")

local player = Players.LocalPlayer
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local cmdRemote = remotes:WaitForChild("CaptureCmd") :: RemoteEvent
local stateRemote = remotes:WaitForChild("CaptureState") :: RemoteEvent

local frozen = false
local timeScale = 1
local trackBase: { [AnimationTrack]: number } = {}
local emitterBase: { [ParticleEmitter]: number } = {}

local function currentScale(): number
	return if frozen then 0 else timeScale
end

-- Capture place only: a full Workspace scan is acceptable at this size.
local function applyTime()
	local scale = currentScale()
	for _, inst in Workspace:GetDescendants() do
		if inst:IsA("Animator") then
			for _, track in inst:GetPlayingAnimationTracks() do
				local base = trackBase[track]
				if base == nil then
					base = if track.Speed ~= 0 then track.Speed else 1
					trackBase[track] = base
				end
				track:AdjustSpeed(base * scale)
			end
		elseif inst:IsA("ParticleEmitter") then
			local base = emitterBase[inst]
			if base == nil then
				base = inst.TimeScale
				emitterBase[inst] = base
			end
			inst.TimeScale = base * scale
		end
	end
	if scale == 1 then
		table.clear(trackBase)
		table.clear(emitterBase)
	end
end

stateRemote.OnClientEvent:Connect(function(f: any, s: any)
	if type(f) ~= "boolean" or type(s) ~= "number" then
		return
	end
	frozen = f
	timeScale = math.clamp(s, 0.1, 1)
	applyTime()
end)

-- New tracks and emitters started during a freeze get caught by a slow rescan.
task.spawn(function()
	while true do
		task.wait(0.25)
		if currentScale() ~= 1 then
			applyTime()
		end
	end
end)

-- Operator controls ---------------------------------------------------------------
local hudHidden = false
local guiWasEnabled: { [ScreenGui]: boolean } = {}

local function setHud(hidden: boolean)
	hudHidden = hidden
	player:SetAttribute("CaptureMode", hidden) -- HUD code must check this before re-enabling
	local pg = player:FindFirstChildOfClass("PlayerGui")
	if pg then
		for _, gui in pg:GetChildren() do
			if gui:IsA("ScreenGui") then
				if hidden then
					guiWasEnabled[gui] = gui.Enabled
					gui.Enabled = false
				elseif guiWasEnabled[gui] ~= nil then
					gui.Enabled = guiWasEnabled[gui] :: boolean
				end
			end
		end
	end
	if not hidden then
		table.clear(guiWasEnabled)
	end
	StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.All, not hidden)
end

local dof: DepthOfFieldEffect? = nil
local focusIndex = 0

local function focusTarget(): BasePart?
	if focusIndex == 0 then
		return nil
	end
	local list = Players:GetPlayers()
	local p = list[((focusIndex - 1) % #list) + 1]
	local ch = p and p.Character
	local root = ch and ch:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root else nil
end

RunService.RenderStepped:Connect(function()
	local cam = Workspace.CurrentCamera
	local target = focusTarget()
	if cam == nil or target == nil then
		if dof then
			dof.Enabled = false
		end
		return
	end
	if dof == nil then
		local e = Instance.new("DepthOfFieldEffect")
		e.InFocusRadius = 6 -- starting values (rule of thumb); tune per shot
		e.FarIntensity = 0.45
		e.NearIntensity = 0.25
		e.Parent = cam
		dof = e
	end
	local e = dof :: DepthOfFieldEffect
	e.Enabled = true
	e.FocusDistance = (cam.CFrame.Position - target.Position).Magnitude
end)

local SCALES = { 1, 0.5, 0.25 }
local scaleIndex = 1

UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
	if processed or (player:GetAttribute("DevRole") or 0) < 2 then
		return
	end
	local key = input.KeyCode
	if key == Enum.KeyCode.F6 then
		cmdRemote:FireServer("freeze", not frozen)
	elseif key == Enum.KeyCode.F7 then
		setHud(not hudHidden)
	elseif key == Enum.KeyCode.F8 then
		scaleIndex = scaleIndex % #SCALES + 1
		cmdRemote:FireServer("timeScale", SCALES[scaleIndex])
	elseif key == Enum.KeyCode.F9 then
		focusIndex = (focusIndex + 1) % (#Players:GetPlayers() + 1) -- 0 = DOF off
	end
end)
```

Known limits of the sketch:
- Client-simulated projectiles and tweens your VFX code drives won't freeze unless that code reads a shared time scale. Give the VFX layer a `CaptureTimeScale` value to multiply by, like the hit-stop catch-up does ([[Hit-Stop and Impact Frames]]).
- Trails stop growing once parts stop moving. Beams with animated textures keep scrolling.
- Sounds aren't paused. Record audio from a separate real-time pass.
- F-keys can clash with Studio shortcuts in playtests. Rebind if so.
- `DevRole` comes from `DevAccess.role`. Make sure `role()` runs for each player on join so the attribute exists.

## 5. Recording settings (OBS) **[Rule of thumb, common community practice]**

| Setting | Value | Why |
|---|---|---|
| Source | Window Capture of the Roblox window (or Display Capture if it shows black) | Game Capture may not hook every client build |
| Base and output resolution | Native monitor resolution (1920×1080 or 2560×1440), no downscale | Crop 9:16 later from a big frame |
| FPS | Common 60, or 120 for planned slow-mo | 60 fps on a 30 fps timeline gives clean 50% slow-mo |
| Output mode | Advanced | Exposes rate control |
| Encoder | Hardware (NVENC, AMF or QuickSync) | Keeps the game's frame rate stable |
| Rate control | CQP / CQ about 16 to 20 (lower is better), or CBR 50 to 80 Mbps at 1080p60 | Edit masters need headroom. Fast VFX and particles fall apart at streaming bitrates |
| Container | MKV, then File → Remux to MP4 | A crash doesn't lose the take |
| Audio tracks | Track 1 game audio, music muted in-game if possible, no mic | Re-mix in the edit. Music is added there |
| Keyframe interval | 1 to 2 s | Smoother scrubbing |

Before recording: close overlays and notifications, hide the mouse, turn off dev overlays (no `DEV TOOLS ON` watermark in shots), and confirm a constant frame rate (variable frame rate drifts audio in editors **[LihFolk]**).

## Common mistakes

- Filming in public servers with other players' names and voice chat.
- Capture flags that change damage, range or VFX size, so the footage shows a game that doesn't exist.
- Freecam custom post-processing pushed hard, then used for the store video (graphics enhanced beyond what players see).
- A capture tool with `live = "yes"`: freeze is griefing in a real server.
- Recording at streaming bitrates, so particles turn to mush.
- Relying on `CaptureService` video for trailer masters.
- No honesty pass at mid graphics.

## Checklist

- [ ] Capture place copied from live with identical lighting. Listed in `TEST_PLACES`.
- [ ] `capture` tool added to `DevAccess` with `live = "no"`. Commands logged.
- [ ] `PlayerScriptsUseInputActionSystem` Enabled, so the freecam config menu works.
- [ ] Team or test accounts, private server, nameplates hidden.
- [ ] Shot list filmed with 3 to 10 takes each, and logged.
- [ ] OBS: constant 60 or 120 fps, high-quality rate control, MKV remuxed, separate game-audio track.
- [ ] Mid-graphics honesty pass recorded.

## Related

[[Combat Trailer and Clip Editing]] · [[Cinematic Camera for Ultimates]] · [[Anime Fight Cinematography]] · [[Developer-only Combat Tools and Permissions]] · [[Spectating and Kill Cams]] · [[Game Feel MOC]]

## Sources

- Roblox docs, free camera: https://create.roblox.com/docs/workspace/camera/free-camera
- Roblox docs, CaptureService and StartVideoCaptureAsync: https://create.roblox.com/docs/reference/engine/classes/CaptureService · https://create.roblox.com/docs/reference/engine/classes/CaptureService/StartVideoCaptureAsync
- Roblox docs, VideoCaptureStartedResult: https://create.roblox.com/docs/reference/engine/enums/VideoCaptureStartedResult
- Roblox DevForum, "Captures APIs are now available" (screenshots first, video later): https://devforum.roblox.com/t/captures-apis-are-now-available/2838188
- LihFolk Vault V2: "Game Trailers and Clean Footage - Capture, Freecam and Editing", "Short-Form Video Marketing", "Photo Mode and In-Game Screenshots with CaptureService" (dated on video capture)
