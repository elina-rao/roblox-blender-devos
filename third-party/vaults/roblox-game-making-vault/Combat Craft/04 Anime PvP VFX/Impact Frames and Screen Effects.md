---
tags: [vfx, impact-frame, screen-effects, colorcorrection, highlight, blur, fov, accessibility, roblox, anime]
source_confidence: medium (Roblox post-processing behaviour from the docs and tutorials; anime rules from sakuga breakdowns; numbers rule of thumb)
updated: 2026-11-04
---
# Impact Frames and Screen Effects

> [!tldr]
> - An **impact frame** is 1-3 frames of extreme contrast on the biggest hits: the screen goes black and white or inverted, characters become flat silhouettes, and spiky lines appear. Then it snaps back. Anime uses it **sparingly**; overuse kills it (Nakamura breakdown).
> - The Roblox recipe: a `ColorCorrectionEffect` in Lighting (Saturation -1, Contrast high, Brightness negative), black-and-white **Highlight** swaps on the attacker and victim, optional slash lines on a ScreenGui, all **set instantly** and **tweened back** over about 0.3 s.
> - Sequence ideas: white → black → white with each tone held 1-3 frames at 60 fps (AzurusDIY), or inverted (Contrast negative), then a shadow frame, then normal.
> - Screen effects are **local**. Play them for the attacker, the victim and players within a radius, scaled by distance. Never for the whole server on every hit.
> - Provide a **"reduce flashing" setting** that turns off impact frames and full-screen flashes. Rapid luminance flashes are a photosensitivity risk.

Labels: **[Docs]** · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. What anime impact frames do

From the Yutaka Nakamura breakdown and sakuga practice:
- A few highly contrasted frames sit just before or during a release of energy, and each frame contrasts sharply with the next: a negative frame, then a shadow frame, then a dissipation frame.
- **Rhythm matters.** Random flashing looks bad, but alternating with a beat reads as power. Star flares grow over 2 frames and engulf the screen on the 3rd.
- Holding one pose and **animating the light source** (lighting from below, then above, then behind) sells a huge hit without new drawings.
- They look poor out of context. Judge them in the full combo.

Roblox equivalents: a ColorCorrection flip, Highlight colour swaps (silhouettes), a moving PointLight, a hit-stop freeze ([[Hit-Stop and Impact Frames]]), and camera shake ([[Camera Shake]]).

## 2. Building blocks

| Tool | Properties | Use |
|---|---|---|
| `ColorCorrectionEffect` (in Lighting or the Camera) | `Saturation` (-1 = greyscale), `Contrast` (high crushes to black and white; negative inverts darks and lights per AzurusDIY), `Brightness`, `TintColor` | the core impact-frame flip, coloured flashes |
| `Highlight` | `FillColor`, `FillTransparency` 0 = flat silhouette, `OutlineColor`, `DepthMode` | turn characters into pure black or white shapes |
| `BlurEffect` | `Size` | a brief radial-ish blur on big hits (0 → 8 → 0 over 0.15 s) |
| `Camera.FieldOfView` | +4 to +10 kick, return over 0.2 s | punch-in or punch-out |
| ScreenGui frames | white or black slash bars, speed lines, vignette | anime lines; set `IgnoreGuiInset = true` |
| `ParticleEmitter.TimeScale` / `AnimationTrack:AdjustSpeed(0)` | 0 freezes | hold the frame |

The vault's teardown notes say only TSB- and JJS-tier ultimates and finishers use full-screen impact frames. M1s get at most a 1-frame victim flash **[Unverified, observed]**.

## 3. Impact frame (Luau, client)

```lua
--!strict
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

export type ImpactFrameOptions = {
	holdSeconds: number, -- about 0.05-0.1
	recoverSeconds: number, -- about 0.25-0.35
	invert: boolean,
	participants: { Model }, -- attacker and victim to silhouette
}

local cc = Instance.new("ColorCorrectionEffect")
cc.Name = "ImpactFrameCC"
cc.Enabled = true
cc.Parent = Lighting

local busy = false
local reduceFlashing = false -- wire to your settings menu

local function silhouette(models: { Model }, fill: Color3): { Highlight }
	local made: { Highlight } = {}
	for _, m in models do
		local h = m:FindFirstChild("VFXHighlight")
		if h and h:IsA("Highlight") then
			h.FillColor = fill
			h.FillTransparency = 0
			h.OutlineTransparency = 1
			table.insert(made, h)
		end
	end
	return made
end

local function playImpactFrame(opts: ImpactFrameOptions)
	if busy or reduceFlashing then
		return
	end
	busy = true
	-- Snap in: no tween on the way in.
	cc.Saturation = -1
	cc.Contrast = if opts.invert then -3 else 3
	cc.Brightness = -0.3
	local highlights = silhouette(opts.participants, if opts.invert then Color3.new(1, 1, 1) else Color3.new(0, 0, 0))

	task.delay(opts.holdSeconds, function()
		local info = TweenInfo.new(opts.recoverSeconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		TweenService:Create(cc, info, { Saturation = 0, Contrast = 0, Brightness = 0 }):Play()
		for _, h in highlights do
			TweenService:Create(h, info, { FillTransparency = 1 }):Play()
		end
		task.delay(opts.recoverSeconds, function()
			busy = false
		end)
	end)
end
```

- `Contrast` 3 is a starting point. AzurusDIY used values up to 10 for very harsh frames, and MrWonderHow used negative Brightness (-0.3) to deepen the darks. Tune per map **[Rule of thumb]**.
- This reuses the persistent `VFXHighlight` from [[Auras and Charge-ups]], so it doesn't create Highlights per hit.
- When animating in an animator plugin (Moon or Eclipse), set **Constant** interpolation on held keys, or the flash tweens and loses its snap (AzurusDIY).

### Slash lines overlay
Following MrWonderHow, a ScreenGui (`IgnoreGuiInset = true`, high `DisplayOrder`) gets 4-6 thin white frames at alternating angles (±20-50°). Each grows from width 0 to about 1.6× the screen width in 0.06 s (Quart Out), 0.035 s apart, and fades out. Pool the frames and don't recreate them.

## 4. Who sees what

| Viewer | Gets |
|---|---|
| Attacker | the full impact frame, FOV kick, shake |
| Victim | the full impact frame, a stronger shake, possibly a red or white flash vignette |
| Bystander within about 40 studs and on screen | a reduced version (CC at half strength, no FOV), small shake by distance |
| Far or off-screen | nothing |

This pairs with the replication pattern, where the client decides locally from its distance to the event ([[Client-side VFX Replication Pattern]]).

## 5. Other screen effects

- **Hit vignette** on the victim: a red-edged ImageLabel, transparency 0.4 → 1 over 0.3 s.
- **Speed lines** while dashing or charging (local only, [[Dash and Movement Trails]]).
- **Low health:** a desaturation pulse via the same CC (Saturation -0.3).
- **Domain or ultimate cutscene:** letterbox bars and TintColor grading for 1-2 s. Never lock control in PvP without a design reason.

## Common mistakes

- Impact frames on every hit. They lose meaning and exhaust players.
- Tweening *into* the flash, which kills the snap.
- Two effects writing the same ColorCorrection, so one leaves it stuck grey. Use one owner with a `busy` gate, or separate CC instances per purpose.
- Creating Highlights per impact frame (rebuild spikes) **[Docs]**.
- Screen effects sent to every player in the server.
- No accessibility toggle for flashing.

## Checklist

- [ ] Used only on finishers, ultimates and parries (decide the list).
- [ ] Instant in, eased out (about 0.3 s); holds 1-3 frames.
- [ ] One owner of the ColorCorrection; persistent Highlights reused.
- [ ] Attacker, victim and nearby bystanders only, scaled by distance.
- [ ] Reduce-flashing setting implemented and respected.
- [ ] Synced with hit-stop and shake.

## Sources

- AzurusDIY, How to Animate IMPACT FRAMES (Eclipse Animator): https://www.youtube.com/watch?v=549Bk_To56g
- MrWonderHow, How to Make Impact Frames in Roblox Studio: https://www.youtube.com/watch?v=8XsfwlHTmZY
- Sakuga breakdown, Yutaka Nakamura's impact frames: https://www.youtube.com/watch?v=xDBH0ehRqQs
- Roblox docs, ColorCorrectionEffect: https://create.roblox.com/docs/reference/engine/classes/ColorCorrectionEffect
- Roblox docs, Highlighting: https://create.roblox.com/docs/effects/highlighting
- LihFolk Vault V2: Screen Damage Effects - Hit Flash, Low-Health Vignette and Blur; Camera Shake and Camera FX

Related: [[Anime PvP VFX MOC]] · [[Hit-Stop and Impact Frames]] · [[Camera Shake]] · [[Combat Animation Timing]]
