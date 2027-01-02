---
tags: [game-feel, accessibility, settings, remapping, hold-toggle, one-handed, text-size, preferredtextsize, cognitive-load, persistence, luau, roblox, pvp]
source_confidence: medium (settings and defaults are rule of thumb built on GAG, XAG 101/104/117 and the reference games; Roblox API facts from the docs read 2026-11-05; Luau store is an untested sketch)
updated: 2026-11-05
---
# Accessibility Settings Menu for Combat Games

> [!tldr]
> - **Six groups players look for:** Visual (palette, text, HUD), Audio and captions, Comfort (flashes, motion), Controls (remap, hold/toggle, layouts), Assists (presentation only in PvP), Interface and learning (HUD simplification, tutorial replay). Plus **presets** (Vision, Hearing, Motor, Comfort) that set many options at once, as The Last of Us Part II does.
> - **Sane defaults:** read the platform first (`ReducedMotionEnabled`, `PreferredTextSize`, `PreferredTransparency`). Subtitles on. Captions for sounds off but offered on first launch. Flashes on unless reduced motion. Hold-to-block. Hold-to-repeat M1 on.
> - **Timing assists vs fairness:** in PvP, assists may change **how** an input is made (toggle, hold-to-repeat, one-button route, remap, input buffer for everyone), never **when** it succeeds (parry window, i-frames, hitboxes). Wider windows and slow-mo live only in training, PvE and a labelled casual mode.
> - **Text:** never `TextScaled` on content text, or `PreferredTextSize` can't help; use `AutomaticSize` and wrapping. Also offer an in-game text/HUD scale (XAG: up to 200%).
> - **Persistence:** one shared schema (type, range, default) used by the client to build the UI and by the server to sanitise. Save only the keys that differ from the default, on the profile autosave, never a DataStore write per slider tick.

Revised 2026-11-05: the Comfort table now states that hit-stop stays under reduced motion and that the low-HP visual pulse is ≤ 1 Hz while the heartbeat sound keeps its tempo ([[Feel Preset Library]] conflicts 8–9).

Labels: **[Docs]** · **[XAG]** · **[GAG]** · **[Reported]** · **[LihFolk]** · **[Rule of thumb]** · **[Ours]**.

## 1. Settings list with defaults

Defaults marked "platform" read a `GuiService` preference and fall back to the value shown.

### Visual
| Setting | Options | Default | Notes |
|---|---|---|---|
| Colour palette | Default / Protan-Deutan / Tritan | Default | Theme data swap ([[Colour-blind Safe Combat]]) |
| Team / ally / enemy marker colour | Picker (8 safe swatches) | Blue / orange | Plus emblem shape always |
| Text size | Platform / 100–200% | Platform (`PreferredTextSize`) | Section 4 |
| HUD scale | 75–150% | 100% | One `UIScale` controller ([[Combat HUD Design]]) |
| HUD background opacity | 0–100% | Platform (`PreferredTransparency`) | Multiply `BackgroundTransparency` by it **[Docs]** |
| Overhead bars | Off / Target only / All | Target only | Clutter control |
| Damage numbers | Off / On | Off | [[Damage Numbers and Hit Indicators]] |
| Enemy telegraph outline boost | Off / On | Off | Thicker glyphs and rims for low vision; same timing |
| Own VFX opacity | 50–100% | 100% | Lets enemy tells stand out ([[Color and Value for Readable VFX]]) |

### Audio and captions
| Setting | Options | Default |
|---|---|---|
| Volumes | Master, Combat, Defensive cues, Music, Ambience, UI, Voice | 0.8 / 0.8 / 1.0 / 0.6 / 0.6 / 0.7 / 0.9 |
| Mono audio | Off / On | Off (headphone-in-one-ear and single-speaker players) |
| Subtitles (voiced lines) | Off / On | **On** |
| Sound captions | Off / Danger only / All important | Off; offered on first launch |
| Callout captions (PARRY, GUARD BREAK) | Off / On | Off |
| Caption size / plate opacity | 100–200% / 0–100% | 100% / 60% |
| Direction sting for off-screen attacks | Off / On | On |
| Sound direction indicator | Off / Attacks only / All audible | Off ([[Audio and Visual Cue Redundancy]]) |
| Extra audio cues (distance tick, height variants) | Off / On, each with volume | Off |

A mono toggle on Roblox means routing to a mono mix. That's possible with the Audio API (your own fader graph), but not with a single global switch; mark it **[Unverified effort]** until built.

### Comfort ([[Photosensitivity and Motion Settings]])
| Setting | Options | Default | Reduced-motion default |
|---|---|---|---|
| Flashes and impact frames | On / Reduced / Off | On | Off |
| Camera shake | 0–100% | 100% | 0% |
| FOV kicks | 0–100% | 100% | 50% |
| Blur and speed lines | 0–100% / On-Off | 100% / On | 0% / Off |
| Cinematic cameras | Full / Reduced / Off | Full | Reduced |
| Base FOV | 60–100 | 70 | 70 |
| Hit-stop | Not a setting | Full | Full: it is timing, not camera motion; only the camera punch goes ([[Feel Preset Library]]) |
| Low-HP heartbeat sound | On / Off | On | On (own toggle; keeps 70 → 120 bpm). The low-HP visual pulse is ≤ 1 Hz and goes steady ([[Low HP and Clutch Feedback]]) |

### Controls
| Setting | Options | Default | Notes |
|---|---|---|---|
| Rebind | Per action, per device family | Studio defaults | IAS `InputBinding.KeyCode` ([[Combat Controls Accessibility and Device Fairness]]) |
| Block | Hold / Toggle | Hold | Toggle keeps the parry on the first press |
| Run | Hold / Toggle / Auto | Hold (Auto on touch) | |
| Lock-on | Off / Toggle / Hold | Toggle | |
| M1 | Hold to repeat | On | Server cadence, no extra speed |
| Mash prompts (grab escapes, struggle) | Mash / Hold | Mash | "Hold" fills at the **same average rate** as a fair mash, so no advantage **[Ours]** |
| One-handed layout | Off / Left hand (KBM) / Right hand (pad preset) | Off | Section 3 |
| Touch layout editor | Size 0.75–1.5×, opacity, position | Default | [[Mobile Combat Button Layout]] |
| Deadzones, vibration | Sliders | 0.2 / 0.1, On | [[Gamepad Combat Mapping]], [[Haptics and Rumble]] |

### Assists (labels say where they apply)
| Setting | PvP | Training / PvE / casual |
|---|---|---|
| Aim / facing assist strength | Off / Low / Standard (pad and touch) | Same |
| Telegraph outline boost | Allowed (presentation) | Allowed |
| Practice slow-motion | — | 50% / 75% game speed in the training room |
| Wider parry window | **Never** | PvE "Story" difficulty and dummies only |
| Auto-parry / auto-dodge | **Never** (this is what cheat configs do) | Never |

### Interface and learning
| Setting | Options | Default |
|---|---|---|
| HUD mode | Full / Simple / Minimal | Full; "Simple" hides kill feed, combo counter, overhead bars and secondary meters |
| Hints | Off / Contextual | Contextual |
| Tutorial replay | Button: replay any lesson from [[Combat Onboarding and Tutorials]] | Always available |
| Move list with tells | Each move: what it looks like, sounds like, the answer | Always available |
| Pause in solo | (Only private/solo training) | |

## 2. Presets

The Last of Us Part II ships Vision, Hearing and Motor presets that switch on recommended bundles which players then fine-tune **[Reported]**. Ours:

| Preset | Turns on |
|---|---|
| Vision | Text 150%, HUD 125%, telegraph outline boost, extra audio cues, direction sting, sound indicator (attacks only), high-opacity plates |
| Hearing | Subtitles, sound captions "Danger only", callout captions, sound indicator (attacks only), haptics on |
| Motor | Toggle block, auto run, hold-to-repeat M1, mash → hold, larger touch buttons, one-handed layout prompt |
| Comfort | Flashes off, shake 0%, FOV kicks 0%, blur 0%, cinematic Reduced |

A preset writes ordinary overrides; nothing is a separate "mode" with its own rules.

## 3. Input accessibility details

- **Full remapping** with the Input Action System: one `InputContext` per mode, one `InputAction` per mechanic with a stable name (the save key), one `InputBinding` per device family. Disable the combat context during capture, reject reserved keys (Escape, ButtonStart, F9), offer a swap on conflict, apply saved bindings **before** enabling the context **[LihFolk]**. Every prompt reads its glyph from the binding (`UserInputService:GetStringForKeyCode` / `GetImageForKeyCode`).
- **Hold vs toggle for block** is the most requested combat toggle (GAG: "Avoid / provide alternatives to requiring buttons to be held down"). Toggle rule: the first press **is** a block press, so it opens the parry window exactly like hold does; attacking or pressing again drops guard.
- **One-handed layouts (KBM):** everything on the left half of the keyboard plus the mouse (WASD, Space, Shift, Q/E/R/F, 1–4, mouse buttons for M1/block). The mouse-only variant puts block on Mouse2 and parry-dodge on a side button. Pad: a "Shoulders" preset that keeps all verbs reachable without leaving the sticks ([[Gamepad Combat Mapping]]). The parity audit in [[Combat Controls Accessibility and Device Fairness]] applies: no tech needs two simultaneous inputs.
- **Repeated inputs:** mash-to-escape is a GAG intermediate barrier ("Avoid repeated inputs"). Offer hold-to-fill at the same expected rate.
- **Timing assists and PvP fairness:** a universal input buffer (for example 0.1 s for everyone) is fine because it's the same rule for all. A per-player wider window is not. XAG and GAG both suggest game-speed or difficulty options; in PvP the honest place for those is **training and PvE**. SF6 offers simplified control schemes in all modes but its fully automatic "Dynamic" scheme only offline **[Reported, CIPT]**. That's the model: simplify the *input*, keep the *decision*.

## 4. Text size on Roblox (`PreferredTextSize`)

- `GuiService.PreferredTextSize` is a read-only, client-only enum: **Medium (default), Large, Larger, Largest** **[Docs]**. It can change during a session.
- Roblox applies it **at the rendering level as a fixed offset**, so small text grows proportionally more than big text **[DevForum announcement]**.
- **Exempt:** `TextScaled = true` text is not scaled; a `UITextSizeConstraint` caps it at `MaxTextSize` **[Docs]**. So content text must not use `TextScaled`, and constraints shouldn't cap it below the largest setting.
- **Layout:** `AutomaticSize` lets frames grow with text; `TextWrapped` wraps within the element; `TextService:GetTextSize` and `GetTextBoundsAsync` return the scaled size **[Docs]**. Use `UIListLayout`/flex so a bigger caption pushes nothing under the thumbs.
- **Combat exceptions:** damage numbers and floating callouts may use fixed sizes with a constraint (they're transient and must not cover fighters), but give them their own size slider.
- **Floors:** XAG 101 asks for at least 18 px (PC, 1080p), 26 px (console, 1080p) and density-scaled sizes on mobile, scalable to **200%**. The vault's HUD floor is 14 px body text on phones and 12 px hard floor **[LihFolk]**, which is below XAG; treat XAG as the target for captions and important prompts.

## 5. Cognitive load

- **HUD simplification:** "Simple" HUD mode as above. GAG advanced: "Provide an option to turn off / hide all non interactive elements".
- **Tutorial replay** and a sandbox with no failure (GAG intermediate: "Include a means of practicing without failure"). Every lesson replayable from the menu, not only on first join.
- **Move list with tells:** each move's look, sound and answer, so players can learn reads outside a live fight.
- **Explain settings in plain words** with a one-line description and a live preview (XAG 104's Forza caption preview; XAG 117's FOV explanation).
- **Settings reachable on every device**, before the first fight, and from the pause menu. Gamepad navigation needs `GuiService.SelectedObject` set on open **[LihFolk]**.
- **First-launch prompt:** a 3-card screen (text size, subtitles/captions, flashes and motion) before the tutorial, skippable, showing the platform defaults it detected.

## 6. Strict Luau sketch: settings schema and store

> [!warning] Untested sketch
> Written against documented APIs (`RemoteEvent`, `RemoteFunction`, `GuiService` properties, `BindableEvent`, `task.delay`). Not run in Studio. `PlayerProfile` stands for your session-locked profile wrapper ([[Anti-Exploit for Combat]] covers remote validation; LihFolk "Settings Menu Essentials and Persistence" has the full pattern). Remotes are assumed to exist in `ReplicatedStorage.Remotes`.

```lua
--!strict
-- ReplicatedStorage/Shared/AccessSchema
-- One line per setting. The client builds the menu from it; the server sanitises with it.
export type Spec = {
	kind: "number" | "bool" | "choice",
	default: any,
	min: number?,
	max: number?,
	step: number?,
	options: { string }?,
	platform: string?, -- name of a GuiService preference that supplies the default
}

local Schema: { [string]: Spec } = {
	palette = { kind = "choice", default = "Default", options = { "Default", "ProtanDeutan", "Tritan" } },
	textScale = { kind = "number", default = 1, min = 1, max = 2, step = 0.1, platform = "PreferredTextSize" },
	hudScale = { kind = "number", default = 1, min = 0.75, max = 1.5, step = 0.05 },
	subtitles = { kind = "bool", default = true },
	soundCaptions = { kind = "choice", default = "Off", options = { "Off", "Danger", "All" } },
	flashes = { kind = "choice", default = "On", options = { "On", "Reduced", "Off" }, platform = "ReducedMotionEnabled" },
	shake = { kind = "number", default = 1, min = 0, max = 1, step = 0.05, platform = "ReducedMotionEnabled" },
	blockMode = { kind = "choice", default = "Hold", options = { "Hold", "Toggle" } },
	mashMode = { kind = "choice", default = "Mash", options = { "Mash", "Hold" } },
	hudMode = { kind = "choice", default = "Full", options = { "Full", "Simple", "Minimal" } },
}

local M = { Schema = Schema, MAX_KEYS_PER_PATCH = 24 }

function M.sanitize(key: string, value: any): any
	local spec = Schema[key]
	if spec == nil then
		return nil
	end
	if spec.kind == "number" then
		if typeof(value) ~= "number" or value ~= value then -- rejects NaN
			return nil
		end
		local lo, hi = spec.min :: number, spec.max :: number
		local step = spec.step or 1
		local clamped = math.clamp(value, lo, hi)
		return math.clamp(lo + math.round((clamped - lo) / step) * step, lo, hi)
	elseif spec.kind == "bool" then
		return if typeof(value) == "boolean" then value else nil
	end
	if typeof(value) ~= "string" or not table.find(spec.options :: { string }, value) then
		return nil
	end
	return value
end

return M
```

```lua
--!strict
-- ServerScriptService/AccessSettingsService
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local AccessSchema = require(ReplicatedStorage.Shared.AccessSchema)
local PlayerProfile = require(script.Parent.PlayerProfile) -- your session-locked profile wrapper

local remotes = ReplicatedStorage:WaitForChild("Remotes")
local setRemote = remotes:WaitForChild("SetAccessSettings") :: RemoteEvent
local getRemote = remotes:WaitForChild("GetAccessSettings") :: RemoteFunction

local lastPatch: { [Player]: number } = {}
local MIN_GAP = 0.5 -- seconds between patches per player; the client batches

setRemote.OnServerEvent:Connect(function(player: Player, patch: unknown)
	if typeof(patch) ~= "table" then
		return
	end
	local now = os.clock()
	if now - (lastPatch[player] or 0) < MIN_GAP then
		return
	end
	lastPatch[player] = now
	local profile = PlayerProfile.get(player)
	if profile == nil then
		return
	end
	local stored: { [string]: any } = profile.Data.access
	local count = 0
	for key, value in patch :: { [any]: any } do
		count += 1
		if count > AccessSchema.MAX_KEYS_PER_PATCH then
			break
		end
		if typeof(key) ~= "string" then
			continue
		end
		if value == "default" then -- explicit reset of one key
			stored[key] = nil
			continue
		end
		local clean = AccessSchema.sanitize(key, value)
		if clean ~= nil then
			-- Store overrides only, so changing a default later reaches everyone who never touched it.
			stored[key] = clean
		end
	end
end)

getRemote.OnServerInvoke = function(player: Player): { [string]: any }
	local profile = PlayerProfile.waitFor(player, 15)
	return if profile then table.clone(profile.Data.access) else {}
end

Players.PlayerRemoving:Connect(function(player: Player)
	lastPatch[player] = nil
end)
```

```lua
--!strict
-- StarterPlayerScripts/AccessSettings (ModuleScript): apply instantly, send batched.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GuiService = game:GetService("GuiService")
local AccessSchema = require(ReplicatedStorage.Shared.AccessSchema)

local remotes = ReplicatedStorage:WaitForChild("Remotes")
local setRemote = remotes:WaitForChild("SetAccessSettings") :: RemoteEvent
local getRemote = remotes:WaitForChild("GetAccessSettings") :: RemoteFunction

local AccessSettings = {}
local overrides: { [string]: any } = {}
local pending: { [string]: any } = {}
local flushQueued = false
local changed = Instance.new("BindableEvent")
AccessSettings.Changed = changed.Event -- fires (key: string?, values)

local TEXT_SCALE_FOR: { [Enum.PreferredTextSize]: number } = {
	[Enum.PreferredTextSize.Medium] = 1,
	[Enum.PreferredTextSize.Large] = 1.2,
	[Enum.PreferredTextSize.Larger] = 1.4,
	[Enum.PreferredTextSize.Largest] = 1.6,
} -- our own HUD scale hint; Roblox scales plain text itself

local function platformDefault(key: string): any
	local spec = AccessSchema.Schema[key]
	if spec.platform == "ReducedMotionEnabled" and GuiService.ReducedMotionEnabled then
		if key == "flashes" then
			return "Off"
		elseif key == "shake" then
			return 0
		end
	elseif spec.platform == "PreferredTextSize" then
		return TEXT_SCALE_FOR[GuiService.PreferredTextSize] or spec.default
	end
	return spec.default
end

function AccessSettings.get(key: string): any
	local v = overrides[key]
	if v ~= nil then
		return v
	end
	return platformDefault(key)
end

function AccessSettings.all(): { [string]: any }
	local out = {}
	for key in AccessSchema.Schema do
		out[key] = AccessSettings.get(key)
	end
	return out
end

local function flush()
	flushQueued = false
	if next(pending) == nil then
		return
	end
	setRemote:FireServer(pending)
	pending = {}
end

function AccessSettings.set(key: string, value: any)
	local clean = AccessSchema.sanitize(key, value)
	if clean == nil then
		return
	end
	overrides[key] = clean
	pending[key] = clean
	changed:Fire(key, AccessSettings.all())
	if not flushQueued then
		flushQueued = true
		task.delay(1, flush) -- one patch per second at most while dragging sliders
	end
end

function AccessSettings.reset(key: string)
	overrides[key] = nil
	pending[key] = "default"
	changed:Fire(key, AccessSettings.all())
	if not flushQueued then
		flushQueued = true
		task.delay(1, flush)
	end
end

function AccessSettings.load()
	local ok, saved = pcall(function()
		return getRemote:InvokeServer()
	end)
	if ok and typeof(saved) == "table" then
		for key, value in saved :: { [any]: any } do
			if typeof(key) == "string" then
				local clean = AccessSchema.sanitize(key, value)
				if clean ~= nil then
					overrides[key] = clean
				end
			end
		end
	end
	changed:Fire(nil, AccessSettings.all())
end

for _, prop in { "ReducedMotionEnabled", "PreferredTextSize", "PreferredTransparency" } do
	GuiService:GetPropertyChangedSignal(prop):Connect(function()
		changed:Fire(nil, AccessSettings.all())
	end)
end

return AccessSettings
```

Notes:
- `TEXT_SCALE_FOR` values are **our** HUD-scale hints, not Roblox's offsets. Roblox doesn't expose the exact text offset (the announcement said an API was planned); measure with `TextService:GetTextSize` if you need it.
- Comfort values feed the `Comfort` module in [[Photosensitivity and Motion Settings]]; caption options feed [[Audio and Visual Cue Redundancy]]; `blockMode` feeds the input layer ([[Cross-Device Combat Input Architecture]]). Each consumer listens to `Changed`.
- The server never trusts these for gameplay. `blockMode = "Toggle"` changes only how the client turns presses into block intents; the server checks the same block and parry timings for everyone.

## Common mistakes

- Accessibility options scattered across five menus, or reachable only after the first fight.
- A "colour-blind mode" checkbox that is a screen filter, and nothing else.
- `TextScaled` on every label, which silently disables the player's text-size preference.
- Assist options that change parry windows or hitboxes in PvP.
- Toggle block that loses the parry on the first press.
- Saving on every slider tick (DataStore budget) or trusting client values without sanitising (NaN FOV, huge text scales).
- Presets implemented as separate code paths instead of plain overrides.
- No preview: players can't see what a caption plate or palette looks like until a fight.

## Checklist

- [ ] Six groups + four presets; every option has a one-line description and, where visual, a preview.
- [ ] Defaults read `ReducedMotionEnabled`, `PreferredTextSize`, `PreferredTransparency` and update on change.
- [ ] First-launch prompt: text size, captions, flashes and motion.
- [ ] Remap, hold/toggle block, mash → hold, one-handed presets; parity audit passed.
- [ ] PvP assists are presentation or input-shape only; timing assists only in training and PvE.
- [ ] No `TextScaled` on content text; captions and prompts scale to 200%.
- [ ] Shared schema, server sanitise, overrides-only save on profile autosave, batched patches.
- [ ] Menu fully navigable by gamepad and touch.

## Sources

- Game Accessibility Guidelines, full list (remapping, hold alternatives, repeated inputs, practice without failure, resizable interfaces, hide non-interactive elements, settings saved, accessibility info in game): https://gameaccessibilityguidelines.com/full-list/
- Microsoft, XAG 101 Text display (18 px PC / 26 px console at 1080p, scaling to 200%): https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101 ; XAG 104 (caption options, preview): https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/104 ; XAG 117 (motion options): https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/117
- Roblox docs, Accessibility guidelines (PreferredTextSize, TextScaled exemption, UITextSizeConstraint, AutomaticSize, PreferredTransparency, ReducedMotionEnabled, separate volumes): https://create.roblox.com/docs/production/publishing/accessibility ; Enum.PreferredTextSize: https://create.roblox.com/docs/reference/engine/enums/PreferredTextSize ; GuiService: https://create.roblox.com/docs/reference/engine/classes/GuiService
- DevForum, Introducing Text Scaling Setting [Studio Beta] (rendering-level fixed offset, AutomaticSize advice): https://devforum.roblox.com/t/introducing-text-scaling-setting-studio-beta/3136967
- PlayStation Blog, The Last of Us Part II accessibility features detailed (presets, hold/toggle, repeated presses to hold): https://blog.playstation.com/2020/06/09/the-last-of-us-part-ii-accessibility-features-detailed
- Can I Play That?, Street Fighter 6 accessibility review (Dynamic controls offline only): https://caniplaythat.com/?p=12195
- LihFolk Vault V2: "Settings Menu Essentials and Persistence" (schema, sanitise, overrides-only save), "Rebinding Controls with the Input Action System", "GuiService - Engine Reference Card"

Related: [[Combat Controls Accessibility and Device Fairness]] · [[Photosensitivity and Motion Settings]] · [[Audio and Visual Cue Redundancy]] · [[Colour-blind Safe Combat]] · [[Combat HUD Design]] · [[Combat Onboarding and Tutorials]] · [[Game Feel MOC]]
