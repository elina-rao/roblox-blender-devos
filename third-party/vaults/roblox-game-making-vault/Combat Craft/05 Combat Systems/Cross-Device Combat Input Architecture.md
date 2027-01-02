---
tags: [combat, input, input-action-system, mobile, gamepad, cross-platform, roblox]
source_confidence: medium
updated: 2026-11-05
---
# Cross-Device Combat Input Architecture

> [!tldr]
> - One **verb list** (M1, Block, Dash, Skill1–4, Ultimate, Run, LockOn), not one per device. Each verb is an `InputAction` with three bindings: keyboard/mouse, gamepad and a touch `GuiButton` via `InputBinding.UIButton`. The combat code reads verbs and never checks key codes.
> - Build new combat input on the **Input Action System** (IAS). It is fully released (June 2026), and Roblox's own player scripts move onto it: default-on is planned for early 2027 and the old scripts go away in mid 2027. Use `ContextActionService` only for old code and for the "B closes menus" binding pattern. Use `UserInputService` for device detection (`PreferredInput`) and glyphs.
> - Clients send **intents** (`"Dash", dir`). The server checks state, cooldowns and direction and applies the same rules on every device. Input devices change how an intent is produced, never what it is allowed to do.
> - Show touch UI and glyphs from `UserInputService.PreferredInput` and listen for changes, because players switch devices mid-match. Don't use `TouchEnabled`, which is true on touchscreen laptops.
> - Mash speed must not be a device advantage. The server runs the M1 chain at a fixed cadence and holding M1 repeats it, so a thumb on glass keeps up with a mouse.

Canonical name: `CombatIntent` is `Intent(verb, seq, ...)`; see [[Combat Network Protocol]].

## Which API for what (as of November 2026)

| Need | Use | Why |
|---|---|---|
| Combat verbs on all devices | **Input Action System**: `InputContext` > `InputAction` > `InputBinding` | Bindings are data you can change at runtime (rebinding), one touch button drives the same action as a key, contexts handle priority and sinking |
| Menu open blocks combat | Disable the `Combat` context (`Enabled = false`), or enable a higher-priority menu context with `Sink = true` | Docs: a sinking context consumes its bound key codes at its priority |
| Gamepad B closes the top panel only while one is open | `ContextActionService:BindActionAtPriority` while the panel stack is non-empty, unbind when empty | Proven pattern (LihFolk field note). Moving it to an IAS menu context also works |
| Which device is the player using now | `UserInputService.PreferredInput` + `GetPropertyChangedSignal("PreferredInput")` | Values: `KeyboardAndMouse`, `Gamepad`, `Touch`, `MicroGamepad` (engine enum) |
| Glyphs | `InputActionLabel` (beta), or `InputAction.PreferredBinding`, or `UserInputService:GetImageForKeyCode` / `GetStringForKeyCode` | `GetImageForKeyCode` returns the right image for the connected pad type (PlayStation vs Xbox) |
| Raw touch gestures (swipe, camera drag) | `UserInputService.TouchStarted/TouchMoved/TouchEnded/TouchSwipe` | Only for gestures. Core verbs belong on buttons (see [[Mobile Combat Button Layout]]) |
| Hide Roblox's own thumbstick and jump button | `GuiService.TouchControlsEnabled = false` | Replaces deprecated `UserInputService.ModalEnabled`. Restore it afterwards |

### Input Action System members checked (engine API dump plus reference pages, 2026-11-05)

- `InputContext`: `Enabled`, `Priority`, `Sink`, `GetInputActions()`, `InputActionsChanged`.
- `InputAction`: `Type` (`Bool`, `Direction1D`, `Direction2D`, `Direction3D`, `ViewportPosition`), `Enabled`, `DisplayName`, read-only `BoolState` / `Direction2DState` / ..., `PreferredBinding`, `GetState()`, `GetInputBindings()`, `GetPreferredBindingList()`, events `Pressed` and `Released` (Bool only) and `StateChanged`.
- `InputBinding`: `KeyCode`, composite `Up/Down/Left/Right/Forward/Backward`, `PrimaryModifier`, `SecondaryModifier`, `UIButton`, `UIModifier`, `PressedThreshold`, `ReleasedThreshold`, `Deadzone`, `Scale`, `Vector2Scale`, `Vector3Scale`, `ResponseCurve`, `ClampMagnitudeToOne`, `PointerIndex`, `DisplayName`, `DisplayImage`, `Type` (`Automatic`/`Scriptable`), method `Fire(state)`.
- New touch key codes: `TouchPosition`, `TouchPinch`, `TouchDelta` (full-release post).

> [!warning] Flags: the IAS is new, so check these in Studio
> - **`InputAction:Fire()` is deprecated** (confirmed in the docs 2026-11-05: "Use `InputBinding:Fire()` with a `Scriptable` binding instead"). `InputBinding:Fire(state)` only works when the binding's `Type` is `Scriptable`. Older notes, including LihFolk's "Input - UserInputService and ContextActionService", still say `InputAction:Fire()`. Inject inputs in tests through a binding instead.
> - **Defaults (checked 2026-11-05):** `PressedThreshold` 0.5 and `ReleasedThreshold` 0.2 (docs; each is clamped against the other), `ResponseCurve` 1 (1-10, Direction2D thumbsticks only), `Scale` 1. `Deadzone` is in the engine dump as a NumberRange defaulting to 0.1-1 but has no docs entry, so its semantics are unverified.
> - **Where contexts must live.** The docs guide puts contexts in a `ReplicatedStorage/Inputs` folder (a convention). Under Server Authority (`Workspace.AuthorityMode = Server`), LihFolk reports that contexts must be descendants of the `Player` and that simulation reads input from `InputAction`s. Decide this before you build.
> - **UIButton release.** A full-release bug fix made bindings reset when the touch is released rather than when the finger slides off a pressed `UIButton`. So a held touch Block stays held even if the thumb drifts off the button. Confirm this on a device.
> - **Chords** (`PrimaryModifier`): it is not documented whether the plain binding on the same key also fires while the modifier is held. Test before relying on chords for gamepad skills.

## The verb list (shared data)

| Verb | Type | KBM | Gamepad (default preset) | Touch | Buffer |
|---|---|---|---|---|---|
| M1 | Bool, hold repeats | Left mouse | RB / R1 | M1 button (largest) | 0.15 s |
| Block (tap = parry; during own startup = feint) | Bool, level | F | LB / L1 | Block button | 0 (never) |
| Feint (extra PC bind) | Bool | Right mouse | (via Block) | (via Block) | 0 |
| Dash | Bool + direction at press | Q | B / Circle | Dash button | 0.10 s |
| Skill1–4 | Bool | 1–4 | RT, LT, X, Y | 4 skill buttons in an arc | 0.12 s |
| Ultimate | Bool | G | D-pad Up | Ult button, set apart | 0 |
| Run | Bool toggle, or auto | double-tap W / LeftControl | L3 | Auto-run past a stick threshold, or a toggle | n/a |
| LockOn | Bool | Middle mouse / T | R3 | Small lock toggle | n/a |

Feint is folded into Block on every device. That keeps touch and pad at the same button count as PC and mirrors the "context-sensitive feint" option in [[Input Buffering Cancels and Feints]]. Gamepad reasoning: [[Gamepad Combat Mapping]]. Touch layout: [[Mobile Combat Button Layout]].

## Pipeline

1. **Bindings** produce verb events (IAS).
2. **Router** applies context rules: menu open, stunned, grabbed (contexts off), Block-during-startup becomes Feint.
3. **Buffer** keeps one slot, latest wins, with a window per verb ([[Input Buffering Cancels and Feints]]). Parry is never buffered on any device.
4. **Assist** (touch and pad only): soft facing toward a target at attack start ([[Mobile Targeting and Soft Lock-on]]).
5. **Prediction**: play the animation and VFX at once ([[Combat Architecture Overview]]).
6. **Intent remote** `{verb, dir?}` goes to the server, which validates ([[Server Validation and Lag Compensation]], [[Anti-Exploit for Combat]]).

### Dash direction is device-neutral

Read `Humanoid.MoveDirection` when the dash is pressed. It is world space and already camera-relative, and it comes from WASD, the left thumbstick or the touch thumbstick alike. So "stick direction + Dash" works the same everywhere, and touch players need no swipe gestures. A neutral stick means a forward dash (TSB's plain Q is a forward dash). This is a data choice: a souls-like might use a backstep instead. With a soft-lock target, express the direction relative to the target so a sideways stick circles the opponent ([[Dodge Dash and I-frames]]).

## Sketch (strict Luau, UNTESTED)

> [!warning] Untested sketch
> Member names checked against the engine API dump and reference pages on 2026-11-05. Not run in Studio. `CombatClient` is your existing client combat module (state, prediction, remotes).

```lua
--!strict
-- StarterPlayerScripts/Combat/CombatInput.client.luau  (UNTESTED)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local CombatClient = require(script.Parent:WaitForChild("CombatClient"))
-- expected API: canDo(verb): boolean, perform(verb, dir: Vector3?), inOwnStartup(): boolean,
-- setBlock(on: boolean), setAssistProfile(mode: Enum.PreferredInput), settings: { blockToggle: boolean }

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui") :: PlayerGui
local touchGui = playerGui:WaitForChild("TouchCombat") :: ScreenGui

type Spec = {
	name: string,
	kbm: { Enum.KeyCode },
	pad: { Enum.KeyCode },
	touch: string?, -- GuiButton name inside TouchCombat
	buffer: number, -- seconds; 0 = never buffered
}

local K = Enum.KeyCode
local SPECS: { Spec } = {
	{ name = "M1", kbm = { K.MouseLeftButton }, pad = { K.ButtonR1 }, touch = "M1", buffer = 0.15 },
	{ name = "Block", kbm = { K.F }, pad = { K.ButtonL1 }, touch = "Block", buffer = 0 },
	{ name = "Feint", kbm = { K.MouseRightButton }, pad = {}, touch = nil, buffer = 0 },
	{ name = "Dash", kbm = { K.Q }, pad = { K.ButtonB }, touch = "Dash", buffer = 0.10 },
	{ name = "Skill1", kbm = { K.One }, pad = { K.ButtonR2 }, touch = "Skill1", buffer = 0.12 },
	{ name = "Skill2", kbm = { K.Two }, pad = { K.ButtonL2 }, touch = "Skill2", buffer = 0.12 },
	{ name = "Skill3", kbm = { K.Three }, pad = { K.ButtonX }, touch = "Skill3", buffer = 0.12 },
	{ name = "Skill4", kbm = { K.Four }, pad = { K.ButtonY }, touch = "Skill4", buffer = 0.12 },
	{ name = "Ultimate", kbm = { K.G }, pad = { K.DPadUp }, touch = "Ultimate", buffer = 0 },
}

local BUFFER: { [string]: number } = {}

-- 1. Build the context (docs convention: a folder named Inputs in ReplicatedStorage).
--    Under Server Authority, parent contexts under the Player instead (see flags).
local inputs = ReplicatedStorage:WaitForChild("Inputs")
local context = Instance.new("InputContext")
context.Name = "Combat"
context.Priority = 1000
context.Sink = false
context.Enabled = false -- enable only after saved rebinds are applied
context.Parent = inputs

local actions: { [string]: InputAction } = {}

local function addBinding(action: InputAction, name: string): InputBinding
	local b = Instance.new("InputBinding")
	b.Name = name -- stable names are save keys for rebinding: "KBM", "Gamepad", "Touch"
	b.Parent = action
	return b
end

for _, spec in SPECS do
	local action = Instance.new("InputAction")
	action.Name = spec.name
	action.Type = Enum.InputActionType.Bool
	action.Parent = context
	for i, key in spec.kbm do
		addBinding(action, if i == 1 then "KBM" else `KBM{i}`).KeyCode = key
	end
	for i, key in spec.pad do
		local b = addBinding(action, if i == 1 then "Gamepad" else `Gamepad{i}`)
		b.KeyCode = key
		if key == K.ButtonL2 or key == K.ButtonR2 then
			-- Triggers have travel. A low threshold keeps skills snappy. Values are placeholders:
			-- read the engine defaults in Studio first.
			b.PressedThreshold = 0.3
			b.ReleasedThreshold = 0.2
		end
	end
	if spec.touch then
		local button = touchGui:FindFirstChild(spec.touch, true)
		if button and button:IsA("GuiButton") then
			addBinding(action, "Touch").UIButton = button
		end
	end
	BUFFER[spec.name] = spec.buffer
	actions[spec.name] = action
end

-- 2. One-slot buffer with per-verb windows (latest press wins).
local buffered: string? = nil
local bufferedAt = 0
local bufferedDir: Vector3? = nil

local function dashDirection(): Vector3?
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local root = (char and char:FindFirstChild("HumanoidRootPart")) :: BasePart?
	if not (hum and root) then
		return nil
	end
	local move = Vector3.new(hum.MoveDirection.X, 0, hum.MoveDirection.Z)
	if move.Magnitude < 0.2 then
		return root.CFrame.LookVector -- neutral stick = forward dash (data choice)
	end
	return move.Unit
end

local function press(verb: string)
	local dir = if verb == "Dash" then dashDirection() else nil
	if CombatClient.canDo(verb) then
		CombatClient.perform(verb, dir)
		buffered = nil
		return
	end
	if (BUFFER[verb] or 0) > 0 then
		buffered, bufferedAt, bufferedDir = verb, os.clock(), dir
	end
end

for name, action in actions do
	if name ~= "Block" then
		action.Pressed:Connect(function()
			press(name)
		end)
	end
end

-- 3. Block is a level: tap = parry (the server times it), hold = guard, press during own startup = feint.
local blockToggled = false
actions.Block.Pressed:Connect(function()
	if CombatClient.inOwnStartup() then
		press("Feint")
		return
	end
	if CombatClient.settings.blockToggle then
		blockToggled = not blockToggled
		CombatClient.setBlock(blockToggled)
	else
		CombatClient.setBlock(true)
	end
end)
actions.Block.Released:Connect(function()
	if not CombatClient.settings.blockToggle then
		CombatClient.setBlock(false)
	end
end)

-- 4. Per frame: holding M1 keeps the chain going (fair across devices), and the buffer drains.
RunService.Heartbeat:Connect(function()
	if actions.M1.BoolState and buffered == nil then
		press("M1")
	end
	local verb = buffered
	if verb == nil then
		return
	end
	if os.clock() - bufferedAt > (BUFFER[verb] or 0) then
		buffered = nil
	elseif CombatClient.canDo(verb) then
		buffered = nil
		CombatClient.perform(verb, bufferedDir)
	end
end)

-- 5. Device follow: touch HUD and assist profile track the active input, live.
local function applyDevice()
	local mode = UserInputService.PreferredInput
	touchGui.Enabled = mode == Enum.PreferredInput.Touch
	CombatClient.setAssistProfile(mode)
end
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(applyDevice)
applyDevice()

-- 6. Menus: turn combat off and release held levels, because a Released inside a disabled context may never arrive.
local function setCombatEnabled(on: boolean)
	context.Enabled = on
	if not on then
		blockToggled = false
		CombatClient.setBlock(false)
		buffered = nil
	end
end

-- Apply saved rebinds here (edit binding KeyCodes), then:
setCombatEnabled(true)

return { setCombatEnabled = setCombatEnabled, actions = actions }
```

### Server side (shape only)

- One remote, `CombatIntent`, with payload `(verb: string, dir: Vector3?)`. Check the verb against an allow-list. For `dir`, require a `Vector3`, finite, roughly unit length, then flatten and normalise on the server.
- Use the same validation for every device: state machine ([[Combat State Machine]]), cooldowns ([[Cooldowns Stamina and Resources]]), rate limits ([[Anti-Exploit for Combat]]). The server never learns or cares which device sent the intent, apart from optional analytics.
- M1 cadence is server-timed ([[M1 Combo System]]), so presses faster than the chain allows are dropped or buffered, never queued.

## Buffering across devices

| Issue | Rule (rule of thumb) |
|---|---|
| Touch buttons that fire on release | `GuiButton.Activated` fires when a click completes. Drive combat from the press: IAS `UIButton` press, or `InputBegan`. A release-fired M1 feels about one tap late |
| Triggers have travel | Low `PressedThreshold` on trigger skills. Keep timing-critical verbs (parry, dash) on digital buttons |
| Mashing on glass is slower and tiring | Hold M1 repeats at the server cadence. The same buffer windows in seconds apply on every device |
| Thumb leaves the camera to press a skill | Buffer skills slightly longer (0.12 s) than dash (0.10 s). Parry stays at 0 everywhere |
| Device switch mid-buffer | Clear the buffer on a `PreferredInput` change |

## Common mistakes

- Combat code that checks `KeyCode.Q` or `MouseButton1` directly. Touch and pad then need forked logic, and rebinding becomes impossible.
- Detecting mobile with `TouchEnabled`, which shows touch buttons on touchscreen laptops. Or deciding the device once at startup.
- Touch buttons connected to `Activated` (fires on release) for M1 or parry.
- A separate Feint button on touch. The cluster gets crowded and feints become a touch-only reach problem. Fold Feint into Block.
- Leaving the Combat context enabled while a shop is open, so Q dashes the character behind the UI.
- Held Block stuck on after a menu opens, because the release went to the menu context.
- Trusting a client "assist target" or the dash direction for hit results.
- Using `InputAction:Fire()` (deprecated) in tests.

## Checklist

- [ ] Every verb is an `InputAction` with KBM, gamepad and touch bindings, named stably.
- [ ] Combat code consumes verbs only; no raw key checks outside the input layer.
- [ ] `PreferredInput` drives the touch HUD, glyphs and assist profile, and updates live.
- [ ] Touch fires on press; Block is a level; Feint is folded into Block on every device.
- [ ] Dash direction from `Humanoid.MoveDirection` at press time; the server normalises it.
- [ ] Hold-to-repeat M1; server-timed chain; parry never buffered.
- [ ] The context is disabled during menus and held levels are released.
- [ ] Flags checked in Studio: threshold defaults, context parenting under Server Authority, chord behaviour, UIButton release.

## Sources

- [Roblox docs: Input Action System guide](https://create.roblox.com/docs/input/input-action-system) (contexts in `ReplicatedStorage/Inputs`, `UIButton` for touch, thresholds, `InputActionLabel` beta, display priority)
- [Roblox docs: InputAction](https://create.roblox.com/docs/reference/engine/classes/InputAction), [InputBinding](https://create.roblox.com/docs/reference/engine/classes/InputBinding), [InputContext](https://create.roblox.com/docs/reference/engine/classes/InputContext) (member lists; `InputAction:Fire` marked deprecated)
- [Roblox docs: UserInputService](https://create.roblox.com/docs/reference/engine/classes/UserInputService) (`PreferredInput`, touch events, `GetImageForKeyCode`, `ModalEnabled` deprecated)
- [Roblox docs: Mobile input](https://create.roblox.com/docs/input/mobile) and [Gamepad input](https://create.roblox.com/docs/input/gamepad) (PreferredInput guidance, common gamepad schema)
- [DevForum: Full Release, Input Action System and newly converted player scripts (June 2026)](https://devforum.roblox.com/t/full-release-input-action-system-ias-newly-converted-player-scripts/4678416) (touch key codes, `UIModifier`, `ClampMagnitudeToOne`, UIButton release fix, rollout phases, known issues)
- LihFolk Vault V2: "Server Authority and Input Migration 2026", "Input - UserInputService and ContextActionService", "Rebinding Controls with the Input Action System", "Shift-Lock Sprint and Gamepad B for Menus", "Controller Support QoL"; engine API dump in `_tools/roblox_api.json` (member and enum names)
- creator-docs InputAction.yaml (Fire tagged Deprecated: "Use InputBinding:Fire() with a Scriptable binding instead") and InputBinding.yaml (PressedThreshold 0.5, ReleasedThreshold 0.2, ResponseCurve 1), checked 2026-11-05: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/InputBinding.yaml
- Engine API dump 0.746 (InputBinding.Deadzone default NumberRange 0.1-1, undocumented): https://github.com/MaximumADHD/Roblox-Client-Tracker/blob/roblox/Mini-API-Dump.json
- Fact-check 2026-11-05: [[API Facts Checked]]

Related: [[Mobile Combat Button Layout]] · [[Gamepad Combat Mapping]] · [[Mobile Targeting and Soft Lock-on]] · [[Combat Controls Accessibility and Device Fairness]] · [[Input Buffering Cancels and Feints]] · [[Combat Architecture Overview]] · [[Combat Systems MOC]]
