---
tags: [lighting, presets, regions, transitions, tweenservice, luau, atmosphere, bloom, roblox]
source_confidence: medium (property names and ranges from creator-docs; preset values are rule of thumb adapted from LihFolk recipes; code untested)
updated: 2026-11-05
---
# Arena Lighting Presets

> [!tldr]
> - A preset is a **bundle**: `Lighting` properties, `Atmosphere`, a world `BloomEffect`, a world `ColorCorrectionEffect` and `SunRaysEffect`, plus a `VFXBrightnessScale` for the effect player. Store presets as data and blend between them; never hand-edit Lighting per map.
> - Four starting presets: **Day** (toon arena), **Dusk**, **Night** (readable, blue, not black), **Depths** (dark teal dungeon with exposure lift). All values are rule of thumb. Tune them on a phone in sunlight.
> - Transitions: **1.5 to 3 s** walking between regions, **0.3 to 0.6 s** behind a teleport fade, **instant** on spawn **[LihFolk rule of thumb]**. `ClockTime` must tween the short way around midnight.
> - The **client** owns the presets (Lighting changes from a LocalScript don't replicate). One switcher writes them; ultimates, domains and cutscenes set a lock attribute and the switcher steps aside.
> - The strict Luau switcher below is **untested**. Run it in a test place first.

Labels: **[Docs]** · **[LihFolk]** · **[Rule of thumb]** · **[Untested]**.

## 1. The four presets

Colours are RGB 0 to 255. `LightingStyle` and `PrioritizeLightingQuality` are **not** in the presets. Set them once in Studio ([[Lighting for Combat Readability]]); switching shading paths at runtime isn't something to tween.

| Field | Day | Dusk | Night | Depths |
|---|---|---|---|---|
| `Ambient` | 70, 70, 85 | 85, 70, 75 | 55, 65, 100 | 30, 50, 60 |
| `OutdoorAmbient` | 100, 100, 115 | 120, 100, 95 | 75, 90, 130 | 45, 70, 80 |
| `Brightness` | 2 | 1.8 | 0.6 | 0.3 |
| `ColorShift_Top` | 255, 225, 190 | 255, 185, 120 | 150, 170, 255 | 90, 200, 210 |
| `ColorShift_Bottom` | 20, 20, 40 | 60, 40, 80 | 20, 25, 60 | 10, 30, 40 |
| `EnvironmentDiffuseScale` | 0.2 | 0.3 | 0.2 | 0.1 |
| `EnvironmentSpecularScale` | 0.05 | 0.1 | 0.1 | 0.3 |
| `ExposureCompensation` | 0 | 0 | 0.2 | 0.4 |
| `ClockTime` | 15.5 | 17.6 | 0 | 0 |
| Atmosphere `Density` / `Offset` / `Haze` / `Glare` | 0.3 / 0.15 / 1 / 0 | 0.35 / 0.2 / 1.5 / 0.4 | 0.3 / 0 / 0.5 / 0 | 0.45 / 0 / 1 / 0 |
| Atmosphere `Color` / `Decay` | 180,190,210 / 90,100,130 | 255,200,160 / 200,120,110 | 60,75,120 / 30,35,70 | 40,90,110 / 15,30,45 |
| Bloom `Intensity` / `Size` / `Threshold` | 0.8 / 32 / 1 | 0.7 / 32 / 1 | 0.8 / 30 / 0.95 | 1 / 30 / 0.9 |
| Grade `Brightness` / `Contrast` / `Saturation` | 0 / 0.1 / -0.05 | 0 / 0.1 / 0.05 | 0 / 0.1 / -0.1 | 0.02 / 0.12 / -0.15 |
| Grade `TintColor` | 255, 255, 255 | 255, 245, 235 | 220, 230, 255 | 215, 240, 245 |
| SunRays `Intensity` / `Spread` | 0.05 / 0.6 | 0.08 / 0.6 | 0 / 0.6 | 0 / 0.6 |
| `VFXBrightnessScale` | 1 | 1 | 0.85 | 0.75 |
| Outline Highlights on fighters | off | off | on | on |

Notes:
- Every `Ambient` channel ≤ `OutdoorAmbient` **[Docs: Ambient above OutdoorAmbient leaks outdoors]**.
- **Depths** idea: a cold, dark teal field, an exposure lift instead of bright ambient, and a few warm or bright accents (braziers, crystals, enemy eyes) that mean danger or reward. Bloom threshold dips so those props glow. VFX brightness drops so mantras don't blow out (see [[Post-processing and VFX Interaction]]).
- Dusk faces players **across** the sun. Back-lit fighters go muddy.
- Bloom threshold values assume the threshold caps at 1. If your Studio test shows values above 1 work, raise Day to about 1.5 ([[Post-processing and VFX Interaction]]).

## 2. Regions and transitions

| Situation | Fade | Mechanism |
|---|---|---|
| Spawn, respawn, first load | 0 (instant) | apply on `CharacterAdded` |
| Walking through a region border | 1.5 to 3 s | region volumes (parts tagged `LightingRegion`), checked a few times a second |
| Teleport / dungeon entry | 0.3 to 0.6 s, under a black screen fade | call `apply(name, 0.4)` from the teleport code |
| Weather | 5 to 20 s | out of scope; same API with a long fade |
| Ultimate / domain / cutscene | the switcher **steps aside** | player attribute `LightingLocked = true`; on release the switcher re-applies the current region |

Region volume setup: an invisible, `CanCollide`/`CanQuery`/`CanTouch` false, Anchored Part per region with tag `LightingRegion` and attributes `LightingPreset` (string), `Priority` (number, higher wins where volumes overlap) and optional `FadeTime` (number). The client tests its own root position against each box. Rotated boxes are supported through `CFrame:PointToObjectSpace`.

With StreamingEnabled, region parts must be available on the client. Put them in a non-streamed container (a Model with `ModelStreamingMode` Persistent) or in ReplicatedStorage.

## 3. Preset switcher (strict Luau, untested)

> [!warning] Untested
> Written against the documented API (`TweenService:Create`, `Lighting`, `Atmosphere`, `BloomEffect`, `ColorCorrectionEffect`, `SunRaysEffect`, `CollectionService`). Not run in Studio. Check the types under your Luau solver and test it in an empty place with all four presets.

```lua
--!strict
-- ArenaLighting (client ModuleScript). One owner for the world lighting layer.
-- UNTESTED.
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

export type Preset = {
	Ambient: Color3,
	OutdoorAmbient: Color3,
	Brightness: number,
	ColorShift_Top: Color3,
	ColorShift_Bottom: Color3,
	EnvironmentDiffuseScale: number,
	EnvironmentSpecularScale: number,
	ExposureCompensation: number,
	ClockTime: number,
	atmosphere: { Density: number, Offset: number, Haze: number, Glare: number, Color: Color3, Decay: Color3 },
	bloom: { Intensity: number, Size: number, Threshold: number },
	grade: { Brightness: number, Contrast: number, Saturation: number, TintColor: Color3 },
	sunRays: { Intensity: number, Spread: number },
	vfxBrightnessScale: number,
	outlines: boolean,
}

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

local PRESETS: { [string]: Preset } = {
	Day = {
		Ambient = rgb(70, 70, 85), OutdoorAmbient = rgb(100, 100, 115), Brightness = 2,
		ColorShift_Top = rgb(255, 225, 190), ColorShift_Bottom = rgb(20, 20, 40),
		EnvironmentDiffuseScale = 0.2, EnvironmentSpecularScale = 0.05, ExposureCompensation = 0, ClockTime = 15.5,
		atmosphere = { Density = 0.3, Offset = 0.15, Haze = 1, Glare = 0, Color = rgb(180, 190, 210), Decay = rgb(90, 100, 130) },
		bloom = { Intensity = 0.8, Size = 32, Threshold = 1 },
		grade = { Brightness = 0, Contrast = 0.1, Saturation = -0.05, TintColor = rgb(255, 255, 255) },
		sunRays = { Intensity = 0.05, Spread = 0.6 },
		vfxBrightnessScale = 1, outlines = false,
	},
	Dusk = {
		Ambient = rgb(85, 70, 75), OutdoorAmbient = rgb(120, 100, 95), Brightness = 1.8,
		ColorShift_Top = rgb(255, 185, 120), ColorShift_Bottom = rgb(60, 40, 80),
		EnvironmentDiffuseScale = 0.3, EnvironmentSpecularScale = 0.1, ExposureCompensation = 0, ClockTime = 17.6,
		atmosphere = { Density = 0.35, Offset = 0.2, Haze = 1.5, Glare = 0.4, Color = rgb(255, 200, 160), Decay = rgb(200, 120, 110) },
		bloom = { Intensity = 0.7, Size = 32, Threshold = 1 },
		grade = { Brightness = 0, Contrast = 0.1, Saturation = 0.05, TintColor = rgb(255, 245, 235) },
		sunRays = { Intensity = 0.08, Spread = 0.6 },
		vfxBrightnessScale = 1, outlines = false,
	},
	Night = {
		Ambient = rgb(55, 65, 100), OutdoorAmbient = rgb(75, 90, 130), Brightness = 0.6,
		ColorShift_Top = rgb(150, 170, 255), ColorShift_Bottom = rgb(20, 25, 60),
		EnvironmentDiffuseScale = 0.2, EnvironmentSpecularScale = 0.1, ExposureCompensation = 0.2, ClockTime = 0,
		atmosphere = { Density = 0.3, Offset = 0, Haze = 0.5, Glare = 0, Color = rgb(60, 75, 120), Decay = rgb(30, 35, 70) },
		bloom = { Intensity = 0.8, Size = 30, Threshold = 0.95 },
		grade = { Brightness = 0, Contrast = 0.1, Saturation = -0.1, TintColor = rgb(220, 230, 255) },
		sunRays = { Intensity = 0, Spread = 0.6 },
		vfxBrightnessScale = 0.85, outlines = true,
	},
	Depths = {
		Ambient = rgb(30, 50, 60), OutdoorAmbient = rgb(45, 70, 80), Brightness = 0.3,
		ColorShift_Top = rgb(90, 200, 210), ColorShift_Bottom = rgb(10, 30, 40),
		EnvironmentDiffuseScale = 0.1, EnvironmentSpecularScale = 0.3, ExposureCompensation = 0.4, ClockTime = 0,
		atmosphere = { Density = 0.45, Offset = 0, Haze = 1, Glare = 0, Color = rgb(40, 90, 110), Decay = rgb(15, 30, 45) },
		bloom = { Intensity = 1, Size = 30, Threshold = 0.9 },
		grade = { Brightness = 0.02, Contrast = 0.12, Saturation = -0.15, TintColor = rgb(215, 240, 245) },
		sunRays = { Intensity = 0, Spread = 0.6 },
		vfxBrightnessScale = 0.75, outlines = true,
	},
}

local DEFAULT_PRESET = "Day"
local DEFAULT_FADE = 2
local POLL_SECONDS = 0.25
local REGION_TAG = "LightingRegion"
local LOCK_ATTRIBUTE = "LightingLocked"

local player = Players.LocalPlayer

-- World-layer instances, created once and reused. Named so they don't collide
-- with the camera grade stack used by hit feedback (see Screen Effects).
local function getAtmosphere(): Atmosphere
	local existing = Lighting:FindFirstChildOfClass("Atmosphere")
	if existing then
		return existing
	end
	local a = Instance.new("Atmosphere")
	a.Parent = Lighting
	return a
end

local function getBloom(): BloomEffect
	local existing = Lighting:FindFirstChild("ArenaBloom")
	if existing and existing:IsA("BloomEffect") then
		return existing
	end
	local b = Instance.new("BloomEffect")
	b.Name = "ArenaBloom"
	b.Parent = Lighting
	return b
end

local function getGrade(): ColorCorrectionEffect
	local existing = Lighting:FindFirstChild("ArenaGrade")
	if existing and existing:IsA("ColorCorrectionEffect") then
		return existing
	end
	local c = Instance.new("ColorCorrectionEffect")
	c.Name = "ArenaGrade"
	c.Parent = Lighting
	return c
end

local function getSunRays(): SunRaysEffect
	local existing = Lighting:FindFirstChild("ArenaSunRays")
	if existing and existing:IsA("SunRaysEffect") then
		return existing
	end
	local s = Instance.new("SunRaysEffect")
	s.Name = "ArenaSunRays"
	s.Parent = Lighting
	return s
end

local ArenaLighting = {}

local activeTweens: { Tween } = {}
local clockConnection: RBXScriptConnection? = nil
local currentName: string? = nil

local function cancelAll()
	for _, t in activeTweens do
		t:Cancel()
	end
	table.clear(activeTweens)
	if clockConnection then
		clockConnection:Disconnect()
		clockConnection = nil
	end
end

-- goals is `any` so the typed preset sub-tables pass without a cast.
local function tween(target: Instance, info: TweenInfo, goals: any)
	local t = TweenService:Create(target, info, goals)
	table.insert(activeTweens, t)
	t:Play()
end

-- ClockTime wraps at 24, so tween a proxy and take the short way round.
local function tweenClock(target: number, info: TweenInfo)
	local start = Lighting.ClockTime
	local delta = ((target - start + 12) % 24) - 12
	local proxy = Instance.new("NumberValue")
	proxy.Value = 0
	clockConnection = proxy.Changed:Connect(function(alpha: number)
		Lighting.ClockTime = (start + delta * alpha) % 24
	end)
	local t = TweenService:Create(proxy, info, { Value = 1 })
	t.Completed:Once(function()
		proxy:Destroy()
	end)
	table.insert(activeTweens, t)
	t:Play()
end

local function setInstant(p: Preset)
	Lighting.Ambient = p.Ambient
	Lighting.OutdoorAmbient = p.OutdoorAmbient
	Lighting.Brightness = p.Brightness
	Lighting.ColorShift_Top = p.ColorShift_Top
	Lighting.ColorShift_Bottom = p.ColorShift_Bottom
	Lighting.EnvironmentDiffuseScale = p.EnvironmentDiffuseScale
	Lighting.EnvironmentSpecularScale = p.EnvironmentSpecularScale
	Lighting.ExposureCompensation = p.ExposureCompensation
	Lighting.ClockTime = p.ClockTime
	local a = getAtmosphere()
	a.Density, a.Offset, a.Haze, a.Glare = p.atmosphere.Density, p.atmosphere.Offset, p.atmosphere.Haze, p.atmosphere.Glare
	a.Color, a.Decay = p.atmosphere.Color, p.atmosphere.Decay
	local b = getBloom()
	b.Intensity, b.Size, b.Threshold = p.bloom.Intensity, p.bloom.Size, p.bloom.Threshold
	local g = getGrade()
	g.Brightness, g.Contrast, g.Saturation, g.TintColor = p.grade.Brightness, p.grade.Contrast, p.grade.Saturation, p.grade.TintColor
	local s = getSunRays()
	s.Intensity, s.Spread = p.sunRays.Intensity, p.sunRays.Spread
end

local function publish(name: string, p: Preset)
	-- Other client systems read these instead of the Lighting values.
	player:SetAttribute("LightingPreset", name)
	player:SetAttribute("VFXBrightnessScale", p.vfxBrightnessScale)
	player:SetAttribute("FighterOutlines", p.outlines)
end

function ArenaLighting.apply(name: string, fadeSeconds: number?)
	local p = PRESETS[name]
	if p == nil then
		warn(`ArenaLighting: unknown preset {name}`)
		return
	end
	currentName = name
	if player:GetAttribute(LOCK_ATTRIBUTE) == true then
		return -- an ultimate or cutscene owns lighting; re-applied on unlock
	end
	cancelAll()
	publish(name, p)
	local fade = fadeSeconds or DEFAULT_FADE
	if fade <= 0 then
		setInstant(p)
		return
	end
	local info = TweenInfo.new(fade, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	tween(Lighting, info, {
		Ambient = p.Ambient,
		OutdoorAmbient = p.OutdoorAmbient,
		Brightness = p.Brightness,
		ColorShift_Top = p.ColorShift_Top,
		ColorShift_Bottom = p.ColorShift_Bottom,
		EnvironmentDiffuseScale = p.EnvironmentDiffuseScale,
		EnvironmentSpecularScale = p.EnvironmentSpecularScale,
		ExposureCompensation = p.ExposureCompensation,
	})
	tweenClock(p.ClockTime, info)
	tween(getAtmosphere(), info, p.atmosphere)
	tween(getBloom(), info, p.bloom)
	tween(getGrade(), info, p.grade)
	tween(getSunRays(), info, p.sunRays)
end

-- Region lookup: the highest-priority tagged box containing the point.
local function regionAt(position: Vector3): (string, number)
	local bestName, bestPriority, bestFade = DEFAULT_PRESET, -math.huge, DEFAULT_FADE
	for _, inst in CollectionService:GetTagged(REGION_TAG) do
		if inst:IsA("BasePart") then
			local presetName = inst:GetAttribute("LightingPreset")
			if typeof(presetName) == "string" and PRESETS[presetName] then
				local localPos = inst.CFrame:PointToObjectSpace(position)
				local half = inst.Size * 0.5
				if math.abs(localPos.X) <= half.X and math.abs(localPos.Y) <= half.Y and math.abs(localPos.Z) <= half.Z then
					local priority = inst:GetAttribute("Priority")
					local pr = if typeof(priority) == "number" then priority else 0
					if pr > bestPriority then
						local fade = inst:GetAttribute("FadeTime")
						bestName, bestPriority = presetName, pr
						bestFade = if typeof(fade) == "number" then fade else DEFAULT_FADE
					end
				end
			end
		end
	end
	return bestName, bestFade
end

function ArenaLighting.start()
	player:GetAttributeChangedSignal(LOCK_ATTRIBUTE):Connect(function()
		if player:GetAttribute(LOCK_ATTRIBUTE) ~= true and currentName then
			ArenaLighting.apply(currentName, 0.6) -- hand back after an ultimate
		end
	end)

	player.CharacterAdded:Connect(function(character: Model)
		local root = character:WaitForChild("HumanoidRootPart", 5)
		if root and root:IsA("BasePart") then
			local name = regionAt(root.Position)
			ArenaLighting.apply(name, 0) -- instant on spawn
		end
	end)

	task.spawn(function()
		while true do
			task.wait(POLL_SECONDS)
			local character = player.Character
			local root = if character then character:FindFirstChild("HumanoidRootPart") else nil
			if root and root:IsA("BasePart") then
				local name, fade = regionAt(root.Position)
				if name ~= currentName then
					ArenaLighting.apply(name, fade)
				end
			end
		end
	end)
end

function ArenaLighting.getPreset(name: string): Preset?
	return PRESETS[name]
end

return ArenaLighting
```

### Wiring
- One LocalScript: `require(path.ArenaLighting).start()`. Nothing else writes `Lighting` properties, the Atmosphere, `ArenaBloom`, `ArenaGrade` or `ArenaSunRays`.
- The effect player multiplies `Brightness` by `player:GetAttribute("VFXBrightnessScale")` at emit, with a floor of 0.8 on telegraph layers ([[Building an Effect Library]]).
- The persistent-body applier ([[Persistent Body VFX on R6]]) reads `FighterOutlines` and sets each fighter's pooled Highlight to outline-only (FillTransparency 1, OutlineTransparency about 0.7). Change transparency rather than adding or removing Highlights, which rebuilds geometry **[Docs]**.
- Ultimates and domains: set `LightingLocked` true on the local player, do their own grade or environment swap, restore what they changed, then set it false. The switcher re-applies the region over 0.6 s ([[Ultimate VFX Escalation]], [[TSB Awakenings and JJS Domains Shot Breakdown]]).
- `player:SetAttribute` on the client stays on that client (it doesn't replicate to the server), which is what you want here.

### Known limits (read before shipping)
- The 0.25 s poll means a region change can start up to a quarter-second late, which is invisible under a 2 s fade. A sprint across the corner of two regions can retrigger; add hysteresis (require the new region for 2 polls) if it flickers.
- If a region swap happens mid-tween, `cancelAll` freezes the halfway values and the new tween starts from there, so you get no pop.
- The Sky object isn't swapped. If regions need different skies, preload them (`ContentProvider:PreloadAsync`) and parent the new one at the midpoint of the fade **[LihFolk]**.

## Common mistakes

- Several scripts (weather, region, ultimate) each tweening `Ambient`. The last writer wins every frame and you get flicker. Use one owner plus a lock.
- `ClockTime` tweened linearly from 23 to 1, so the sun swings through the whole day.
- An Edit-mode preview left applied, which becomes the "base" at Play. Snapshot and restore around previews **[LihFolk]**.
- A server script writing world lighting while clients also run the switcher.
- New presets that only change `ClockTime`. Night becomes dim day.
- VFX tuned in Day only; the Depths VFX blow out.
- Region parts streamed out, so the client falls back to Day inside a dungeon.

## Checklist

- [ ] Four presets defined as data; every field explicit.
- [ ] `Ambient` ≤ `OutdoorAmbient` per channel in every preset.
- [ ] Spawn instant, border 1.5 to 3 s, teleport under a fade.
- [ ] One client owner; the lock attribute honoured by ultimates, domains and cutscenes.
- [ ] VFX brightness scale and fighter outlines published and consumed.
- [ ] Region volumes available on the client under streaming.
- [ ] Each preset checked: greyscale test, quality level 1, phone in daylight.

## Sources

- creator-docs Lighting.yaml, Atmosphere.yaml, BloomEffect.yaml, ColorCorrectionEffect.yaml, SunRaysEffect.yaml (property names, ranges), read 2026-11-05: https://github.com/Roblox/creator-docs/tree/main/content/en-us/reference/engine/classes
- Roblox docs, TweenService: https://create.roblox.com/docs/reference/engine/classes/TweenService
- Roblox docs, Highlighting (geometry rebuild on add and remove): https://create.roblox.com/docs/effects/highlighting
- LihFolk Vault V2: Stylized Lighting Recipes (toon arena, golden hour, readable night, crystal cave recipes; transition durations) · Lighting Mood and Time of Day · Lighting Technologies and Settings (snapshot and restore, one owner per property) · Atmosphere Sky Clouds and Post-Processing (sky preload)

Related: [[Game Feel MOC]] · [[Lighting for Combat Readability]] · [[Post-processing and VFX Interaction]] · [[Graphics Quality and VFX Scaling]] · [[Screen Effects]]
