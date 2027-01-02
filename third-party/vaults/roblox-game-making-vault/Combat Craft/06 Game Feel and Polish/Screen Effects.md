---
tags: [game-feel, screen-effects, highlight, color-correction, blur, post-processing, roblox, vfx]
source_confidence: medium-high
updated: 2026-11-05
---
# Screen Effects

> [!tldr]
> - Screen effects are the loudest feedback layer: a victim **flash** (`Highlight`), a **colour pulse** (`ColorCorrectionEffect`), a **blur** burst (`BlurEffect`), and full-screen **impact frames**. Use them in that order of rarity.
> - Every hit can flash the victim; only heavies pulse colour; only dashes and ultimates blur; only climaxes get impact frames.
> - All are client-side, short (1 to 6 frames or under 0.2 s), and must end at exactly their resting value.
> - Respect the `Highlight` limit (raised from 31 to 255 on 2025-11-10; the Highlight reference and Highlighting guide now both say 255 simultaneous on the client, extras silently ignored, disabled ones still count; checked 2026-11-05) by pooling one per character, and gate flashes behind a photosensitivity toggle.

Revised 2026-11-05: parry colour is an open decision (yellow/gold vs amber (255,170,40) vs blue); the colour named in this note is provisional until the single decision row in the open questions is settled.

## The toolbox (real Roblox instances)

| Effect | Instance and key properties | Typical combat use |
|---|---|---|
| Victim hit flash | `Highlight` with `FillColor` white, `FillTransparency` animated 0.2 → 1, `OutlineTransparency` 1, `DepthMode` Occluded | Every confirmed hit, 0.08 to 0.15 s (rule of thumb) |
| Parry / perfect flash | Same `Highlight`, coloured (gold, cyan), plus a ring VFX | Parry, perfect block, perfect timing hit |
| Colour pulse | `ColorCorrectionEffect` in `Lighting` or the camera: `Saturation`, `Contrast`, `Brightness`, `TintColor` | Heavy hit (brief desaturate), low health (red tint), ultimate (strong grade) |
| Blur | `BlurEffect.Size` (default 24; the docs state no maximum, the community wiki says the visual cap is 56, unverified) | Dash, being launched, ultimate start; 0.05 to 0.15 s |
| Depth of field | `DepthOfFieldEffect` (`FarIntensity`, `FocusDistance`, `InFocusRadius`) | Ultimate cutscenes, focus on two fighters |
| Bloom | `BloomEffect` (`Intensity`, `Size`, `Threshold`) | Bright neon VFX glow (Type Soul style rims); keep threshold high |
| Vignette / speed lines | `ImageLabel` on a `ScreenGui` | Low health, charging, ultimate |
| Impact frames | `ColorCorrectionEffect` contrast/invert-style, black `Highlight`s, or a drawn `ImageLabel` sheet | Climax hits only; see [[Hit-Stop and Impact Frames]] |

Notes:
- `Highlight` draws in the 3D pass; `ScreenGui` draws over everything. Use Highlights to flash characters and GUIs for full-screen overlays.
- `Highlight` with `DepthMode` AlwaysOnTop makes a character visible through walls. Fine for a 0.1 s flash on your own target, risky as a constant indicator (information leak in PvP).
- Post-processing effects parented to `Lighting` affect everyone only if set on the server; set them on the client for per-player effects (a LocalScript changing `Lighting` children only changes that client's view).

## Timing rules

- **Fire on confirmed hit**, at the same moment as hit-stop starts, so the flash and the pause read as one event.
- **Short attack, slower release**: snap to full in 0 to 1 frame, fade over 0.08 to 0.2 s (rule of thumb).
- **Frame-count the full-screen ones**. A 1/30 s effect is 8 frames at 240 fps. Count `RunService.PreRender` callbacks for impact frames.
- **One owner per property**. If a low-health tint and a heavy-hit pulse both tween `Saturation`, they fight. Keep a stack of named contributions and sum them each frame, like the camera envelopes in [[Camera Shake]].

## Hit flash sketch

> [!warning] Untested sketch
> Uses `Highlight` and `TweenService`. Pool highlights so you never exceed the per-client limit.

```lua
--!strict
local TweenService = game:GetService("TweenService")

local FLASH_INFO = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local pool: { Highlight } = {}

local function getHighlight(): Highlight
	local h = table.remove(pool)
	if h then
		return h
	end
	local new = Instance.new("Highlight")
	new.OutlineTransparency = 1
	new.DepthMode = Enum.HighlightDepthMode.Occluded
	return new
end

local function flash(character: Model, color: Color3)
	local h = getHighlight()
	h.FillColor = color
	h.FillTransparency = 0.15
	h.Adornee = character
	h.Parent = character
	local tween = TweenService:Create(h, FLASH_INFO, { FillTransparency = 1 })
	tween.Completed:Once(function()
		h.Adornee = nil
		h.Parent = nil
		table.insert(pool, h)
	end)
	tween:Play()
end

return flash
```

If two hits land within the fade, the second call takes a second highlight; cap simultaneous flashes per character to one by reusing the active one.

## Style guidance for an anime R6 game

- **Value contrast first**. Type Soul's slashes in ranked footage are near-black cores with bright neon rims (cyan, red), which read against any background; JJS's map is plain pastel city blocks so effects pop (observed in footage). See [[Anime Impact VFX Anatomy]].
- **Desaturate the world, not the fighters**, for climax hits; a brief grey world with full-colour VFX is a common anime-game trick.
- **Damage numbers and combo counters** are screen feedback too: Blox Fruits shows large stacked damage numbers and a running total; GPO shows an "N HIT" counter (observed in footage). Deepwoken shows almost none, relying on bars and sound. Pick deliberately: numbers reward, minimalism immerses.

## Common mistakes

- Flash on whiffs or on the attacker's own screen only.
- Leaving a `ColorCorrectionEffect` a few percent off after an interrupted tween.
- Many scripts each creating their own Highlights until the limit silently drops some.
- Blur on every hit (reads as lag or a dirty screen).
- Through-wall Highlights left on, giving wallhacks for free.
- Full-screen white flashes at high frequency (photosensitivity risk).

## Checklist

- [ ] Victim flash on every confirmed hit, coloured variants for parry and perfects.
- [ ] Colour pulses only on heavies; impact frames only on climaxes.
- [ ] All effects frame-counted or time-based with a guaranteed reset.
- [ ] Highlights pooled; one per character at a time.
- [ ] One owner per post-processing property.
- [ ] Flash toggle and reduced-motion respected.

## Related

[[Hit-Stop and Impact Frames]] · [[Camera Shake]] · [[Combat Camera]] · [[Slow Motion and Time Effects]] · [[Anime Impact VFX Anatomy]] · [[VFX Forge MOC]] · [[Game Feel MOC]]

## Sources

- Roblox docs, Highlight: https://create.roblox.com/docs/reference/engine/classes/Highlight
- Roblox docs, ColorCorrectionEffect: https://create.roblox.com/docs/reference/engine/classes/ColorCorrectionEffect
- Roblox docs, BlurEffect: https://create.roblox.com/docs/reference/engine/classes/BlurEffect
- Roblox docs, DepthOfFieldEffect: https://create.roblox.com/docs/reference/engine/classes/DepthOfFieldEffect
- Roblox docs, post-processing effects: https://create.roblox.com/docs/environment/post-processing-effects
- Footage: Type Soul ranked (https://www.youtube.com/watch?v=LcAOWzENDzI), JJS (https://www.youtube.com/watch?v=3j60dyc7Hvg), Blox Fruits (https://www.youtube.com/watch?v=GyMizRKYI-0), GPO (https://www.youtube.com/watch?v=Qkx4L8cSxTc)
- LihFolk Vault V2: "Hit Reactions Stagger and Hit-Stop" (hit flash), "Comfort Toggles - Flashes Damage Numbers and Hit-Stop"

- [Lights, Camera, More Highlights! (DevForum, Nov 2025)](https://devforum.roblox.com/t/lights-camera-more-highlights/4061534)
- creator-docs Highlight.yaml (255 limit) and BlurEffect.yaml (no Size range stated), checked 2026-11-05: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/Highlight.yaml
- Roblox docs, Highlighting guide (255, mobile cost, rebuild spikes): https://create.roblox.com/docs/effects/highlighting
- Community wiki, BlurEffect (max 56): https://roblox.fandom.com/wiki/Class:BlurEffect
- See [[API Facts Checked]]
