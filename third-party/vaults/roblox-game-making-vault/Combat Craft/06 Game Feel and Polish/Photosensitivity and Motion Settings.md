---
tags: [game-feel, accessibility, photosensitivity, epilepsy, flashing, wcag, motion-sickness, reduced-motion, camera-shake, fov, impact-frames, roblox]
source_confidence: medium-high for thresholds (WCAG 2.3.1 Understanding page and XAG 118, read 2026-11-05); medium for Roblox behaviour (docs); per-effect budgets are rule of thumb; Luau sketch untested
updated: 2026-11-05
---
# Photosensitivity and Motion Settings

> [!tldr]
> - **Photosensitivity is safety, motion is comfort.** Treat them as two separate settings groups. XAG 118 says removing seizure triggers is better than a warning screen, because many people don't know they're photosensitive.
> - **The rule (WCAG 2.3.1):** no more than **3 flashes in any 1 s**, unless the flash is small (≤ 25% of a 10° visual field, about a 341×256 area on a 1024×768 screen) or weak (luminance change < 10%, or the darker state ≥ 0.80). **Saturated red** flashes are judged more strictly. XAG 118 uses about **20% of the screen** as its area line and also fails high-contrast stripe patterns.
> - **Anime combat breaks this easily:** impact frames (white → black → white in 3–6 frames), parry flashes, lightning, and three players' ultimates at once. Put every large flash through **one FlashGate** that allows ≤ 2 per rolling second (margin under 3) and falls back to a soft, non-flashing version.
> - **Motion:** camera shake slider (0–100%), FOV-kick slider, speed lines, blur, hit-stop camera punch, and *no gameplay camera roll*. `GuiService.ReducedMotionEnabled` sets the **defaults** (shake 0, FOV kicks 50%, flashes off); explicit player choices override it.
> - Roblox's docs define `ReducedMotionEnabled` for **UI tweens** (snap or fade instead of slide). Extending it to camera and VFX is our choice, and a sensible one ([[Camera Shake]], [[Impact Frames and Screen Effects]]).

Revised 2026-11-05: [[Feel Preset Library]] conflicts 7–9 picked this note's rules (±6° FOV kick sum, hit-stop kept under reduced motion, low-HP visual pulse ≤ 1 Hz), and they are now propagated to the source notes; the stacking mistake now names the ±6° clamp.

Labels: **[WCAG]** · **[XAG]** · **[GAG]** · **[Docs]** · **[LihFolk]** · **[Rule of thumb]**.

## 1. The thresholds, plainly

| Term | Definition | Source |
|---|---|---|
| General flash | A pair of opposite luminance changes (up then down, or the reverse), each ≥ 10% of max relative luminance, with the darker state below 0.80 | [WCAG] |
| Red flash | A pair of opposite transitions involving a saturated red (R / (R+G+B) ≥ 0.8 in one state) | [WCAG], [XAG] |
| Frequency limit | More than 3 flashes in any 1 s fails. Three or fewer passes without analysis | [WCAG] |
| Area escape | Flashing area ≤ 0.006 sr (25% of any 10° field) at typical viewing distance passes | [WCAG] |
| XAG area | Fails at roughly ≥ 20% of the screen | [XAG] |
| Duration | Lower-intensity flashing can still fail if it continues for a long time | [XAG] |
| Spatial pattern | High-contrast alternating bands (> 10% contrast difference) over ~20% of the screen fail | [XAG] |
| Testing tool | Harding FPA (video analysis) | [XAG] |

**What that means on a phone held at arm's length:** the "10° field" is a large part of a small screen, so on mobile almost any full-screen flash counts as large. Assume every full-screen effect is in scope on every device **[Rule of thumb]**.

XAG 118 cites about 1 in 4,000 people being susceptible, and notes that autistic players, migraine sufferers and players with sensory processing disorder are also affected by repetitive flashing **[XAG]**.

## 2. Audit of this vault's flashy effects

| Effect (note) | Typical shape | Risk | Default treatment |
|---|---|---|---|
| Impact frame W→B→W ([[Impact Frames and Screen Effects]]) | 2–3 full-screen luminance swings in ~0.1 s | **Fails alone** if it alternates more than once; three ults in a second certainly fail | Through FlashGate; the sequence counts as **one flash per opposite pair**. Use one dark frame + an eased return, not W→B→W→B |
| Inverted impact frame | Contrast negative, full screen | Large luminance change | Gate; in "reduced flashing", replace with desaturation only (Saturation −1, no contrast swing) |
| Parry flash / white hit flash on a body ([[Screen Effects]]) | Small area (a character) | Usually under the area line | Not gated, but **never full-screen** on M1 parries |
| Low-HP pulse ([[Low HP and Clutch Feedback]]) | Edge vignette, ~1 Hz | Slow and edge-only, so fine | Keep ≤ 1 Hz, no saturated red full-screen fill |
| Lightning bolts ([[Element Themes]]) | Re-randomised every 2–3 frames | Strobing if bolts flash the sky or screen | Bolts are small; a **sky/ambient flash** must be gated |
| Ultimate cinematics ([[Ultimate Move Staging]]) | Multiple cuts + flashes | Cuts between bright and dark shots also count as flashes | Author against the 3/s rule; run a recording through Harding or a luminance script |
| Domain intros, strobing auras | Repeating pulses | Pattern + frequency | ≤ 3 Hz, or slow fades |
| Bloom on huge additive cards | Brightness spikes | Can flash on spawn | Brightness by screen area ([[Color and Value for Readable VFX]]) |

**Red rule of thumb:** no saturated-red full-screen flash in the game at all. A red damage vignette is fine at the edges, as a fade, at ≤ 1 Hz **[LihFolk]**.

## 3. FlashGate: one limiter for the client

Pattern from LihFolk "Motion Sensitivity and Camera Comfort": every large flash asks the gate first; a refused caller plays its fallback.

- **Budget ≤ 2 per rolling 1 s** (margin under 3, because two flashes can come from systems you didn't author, such as a teammate's ult) **[LihFolk]**.
- **Other players' effects go through the same gate.** That's exactly where flashes stack ([[Combat Moment Event Bus]] is the natural place to call it).
- **Fallback, not silence:** desaturation, a soft vignette, or a small flash on the character instead of the screen.
- **Separate toggle from reduced motion.** Some players are fine with shake but not flashes, and the reverse **[LihFolk]**.

## 4. Motion sensitivity

What causes it (LihFolk, XAG 117): camera motion the player didn't cause (shake, knockback cameras, cutscene swoops), rotation (roll is the worst), FOV changes, narrow FOV on big close screens, abrupt acceleration, low frame rate, and large parts of the screen moving together (speed lines, blur).

| Effect | Setting | Default | Reduced-motion default | Note |
|---|---|---|---|---|
| Camera shake | Slider 0–100% | 100% | **0%** | Trauma model in [[Camera Shake]]; directional kicks scale too |
| Camera roll on hits | None (don't ship it) | — | — | Roll is the strongest trigger **[LihFolk]** |
| FOV kicks (dash, heavy hit, ult) | Slider 0–100% | 100% | **50%** | One FOV owner ([[Combat Camera]]); kicks clamp to ±6° |
| Base FOV | 60–100 | 70 | 70 | `Camera.FieldOfView`; XAG 117 asks for an adjustable FOV |
| Speed lines | On/off | On | Off | Full-screen motion |
| Motion blur / radial blur | Slider | 100% | 0% | `BlurEffect` bursts; Halo Infinite exposes blur, shake, full-screen effects and speed lines as 0–100% sliders **[XAG]** |
| Hit-stop camera punch | On/off | On | Off (hit-stop itself stays: it's timing) | [[Hit-Stop and Impact Frames]] |
| Cinematic cameras (ults, grabs) | Full / Reduced / Off | Full | Reduced: one static shot, no orbit | Gameplay timing must be identical in every mode ([[Multiplayer Cinematics and Fairness]]) |
| Air-combo camera assists | On/off | On | Off | [[Air Combo Camera and Feel]] |
| UI tweens (pop-ins, bounces) | follows reduced motion | Slide/bounce | **Fade or snap** | Roblox docs: TweenInfo time 0, or fade a `CanvasGroup` |
| Slow motion | On/off | On | On (it's not camera motion) | [[Slow Motion and Time Effects]] |

**Fairness:** comfort settings change only the viewer's presentation. A player with shake at 0 sees the same telegraphs at the same times. Nobody gets an *advantage* from turning effects off beyond clarity, and clarity is a fine thing to give everyone. If "effects off" becomes the competitive meta, the defaults are too noisy; fix the defaults ([[Graphics Quality and VFX Scaling]]).

## 5. Roblox specifics

- `GuiService.ReducedMotionEnabled`: read-only boolean, client only, not replicated, **changes at runtime**, so listen with `GetPropertyChangedSignal("ReducedMotionEnabled")` **[Docs]**. The docs' accessibility page frames it as a request to reduce or remove UI animations and tweens.
- There's no platform shake or flash setting; build both **[LihFolk]**.
- `UserGameSettings` (via `UserSettings():GetService("UserGameSettings")`) holds Roblox's own sensitivity and invert settings. Respect them in custom cameras; don't re-expose them **[LihFolk]**.
- Post-processing (`ColorCorrectionEffect`, `BlurEffect`, `BloomEffect`) doesn't affect `ScreenGui`s, but **ScreenGui flash frames do flash**. A white `Frame` at transparency 0 is a full-screen flash and goes through the gate too.

## 6. Strict Luau sketch: Comfort + FlashGate

> [!warning] Untested sketch
> Uses documented APIs only (`GuiService.ReducedMotionEnabled`, `GetPropertyChangedSignal`, `os.clock`, `BindableEvent`). Not run in Studio. The settings store in [[Accessibility Settings Menu for Combat Games]] owns persistence; this module only combines values.

```lua
--!strict
-- Comfort (client): combines the platform reduced-motion flag with player overrides,
-- and gates large flashes to at most MAX_FLASHES per rolling second.
local GuiService = game:GetService("GuiService")

export type ComfortValues = {
	shake: number, -- 0..1
	fovKick: number, -- 0..1
	blur: number, -- 0..1
	speedLines: boolean,
	flashes: boolean, -- impact frames and full-screen flashes
	cinematic: "Full" | "Reduced" | "Off",
}

local NORMAL: ComfortValues = { shake = 1, fovKick = 1, blur = 1, speedLines = true, flashes = true, cinematic = "Full" }
local REDUCED: ComfortValues = { shake = 0, fovKick = 0.5, blur = 0, speedLines = false, flashes = false, cinematic = "Reduced" }

local MAX_FLASHES = 2
local WINDOW = 1.0

local Comfort = {}
local overrides: { [string]: any } = {}
local recent: { number } = {}
local changed = Instance.new("BindableEvent")
Comfort.Changed = changed.Event

function Comfort.get(): ComfortValues
	local base = if GuiService.ReducedMotionEnabled then REDUCED else NORMAL
	local out = table.clone(base)
	for key, value in overrides do
		(out :: any)[key] = value
	end
	return out
end

-- Called by the settings store with only the keys the player explicitly set.
function Comfort.setOverrides(newOverrides: { [string]: any })
	overrides = {}
	for key, value in newOverrides do
		if (NORMAL :: any)[key] ~= nil and typeof(value) == typeof((NORMAL :: any)[key]) then
			overrides[key] = value
		end
	end
	changed:Fire(Comfort.get())
end

-- Returns true if a large flash may play now. On false, play the fallback.
function Comfort.requestFlash(): boolean
	if not Comfort.get().flashes then
		return false
	end
	local now = os.clock()
	local kept: { number } = {}
	for _, t in recent do
		if now - t < WINDOW then
			table.insert(kept, t)
		end
	end
	recent = kept
	if #recent >= MAX_FLASHES then
		return false
	end
	table.insert(recent, now)
	return true
end

GuiService:GetPropertyChangedSignal("ReducedMotionEnabled"):Connect(function()
	changed:Fire(Comfort.get())
end)

return Comfort
```

Wiring: `TraumaShake.setIntensity(Comfort.get().shake)` on `Comfort.Changed` ([[Camera Shake]]); `playImpactFrame` checks `Comfort.requestFlash()` instead of its local `reduceFlashing` flag ([[Impact Frames and Screen Effects]]); the camera FOV owner multiplies kicks by `fovKick`.

## Common mistakes

- A start-up warning screen instead of fixing the flashes (XAG 118 prefers removal).
- Gating only your own effects, not other players' ultimates.
- Counting an impact-frame sequence as "one effect" when it contains three luminance reversals.
- Reduced motion that turns off hit-stop: that changes timing feel, not camera motion.
- One "comfort" checkbox for both flashes and shake.
- Camera roll on heavy hits; FOV kicks from several systems stacking past the ±6° clamp.
- Ignoring runtime changes to `ReducedMotionEnabled`.
- Saturated-red full-screen damage flashes.

## Checklist

- [ ] Every full-screen or ≥ 20%-of-screen flash goes through one FlashGate (≤ 2 per rolling second).
- [ ] Impact frames redesigned to one reversal plus an eased return; inverted frames have a no-flash fallback.
- [ ] No saturated-red full-screen flashes; vignettes ≤ 1 Hz.
- [ ] Ultimate and domain recordings checked with a luminance analysis (Harding FPA or a frame-luminance script).
- [ ] Separate Flashes toggle and Motion sliders (shake, FOV kick, blur, speed lines, cinematic mode).
- [ ] `ReducedMotionEnabled` sets defaults and is re-read on change; explicit player choices win.
- [ ] No gameplay camera roll; one FOV owner; base FOV slider.

## Sources

- W3C, Understanding SC 2.3.1 Three Flashes or Below Threshold (general and red flash definitions, 0.006 sr / 25% of 10° field, 341×256 at 1024×768, saturated red ratio): https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
- Microsoft, XAG 118 Photosensitivity (≈1 in 4,000, removal over warnings, ~20% screen area, red flash, spatial patterns, Harding FPA): https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/118
- Microsoft, XAG 117 Visual distractions and motion settings (disable shake, bob and blur; adjustable FOV; Halo Infinite sliders; Cyberpunk additive camera motion): https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/117
- Game Accessibility Guidelines, "Avoid flickering images and repetitive patterns", "Avoid any sudden unexpected movement or events": https://gameaccessibilityguidelines.com/full-list/
- Roblox docs, Accessibility guidelines (Reduce Motion maps to `ReducedMotionEnabled`; tween time 0 or fade via CanvasGroup): https://create.roblox.com/docs/production/publishing/accessibility ; GuiService reference: https://create.roblox.com/docs/reference/engine/classes/GuiService
- LihFolk Vault V2: "Motion Sensitivity and Camera Comfort" (causes, comfort module, FlashGate at 2 per second, red flash rule), "Comfort Toggles - Flashes Damage Numbers and Hit-Stop"

Related: [[Camera Shake]] · [[Impact Frames and Screen Effects]] · [[Screen Effects]] · [[Combat Camera]] · [[Accessibility Settings Menu for Combat Games]] · [[Game Feel MOC]]
