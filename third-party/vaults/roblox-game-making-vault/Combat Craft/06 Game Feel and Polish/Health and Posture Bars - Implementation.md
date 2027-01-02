---
tags: [game-feel, ui, hud, health-bar, posture, billboardgui, tweenservice, uistroke, uigradient, luau, roblox]
source_confidence: medium (API behaviour from Roblox docs read 2026-11-05; BillboardGui cost from DevForum measurements; code is an untested sketch)
updated: 2026-11-05
---
# Health and Posture Bars - Implementation

> [!tldr]
> - A good health bar has **two fills**: the real value, which drops at once, and a lighter **damage chunk** behind it that holds for about 0.35–0.5 s and then slides down. **Each new hit restarts the hold**, so a whole combo builds one chunk that drains when the combo ends. Fighting games use the same two-tone idea for recoverable or "white" damage (SF4, SFxT, Tekken 8, Darkstalkers).
> - Posture is the reverse: **fuller is worse**. Grow it from the centre (Sekiro style), snap up on hits, glide down on regen, and add a **red pulsing outline during shaky block** ([[Deepwoken Combat Audio and UI Cues]]).
> - Drive bars from replicated state only: `Humanoid.HealthChanged` for health, `GetAttributeChangedSignal("Posture")` for posture. The server throttles posture writes (change ≥ 1 or at most 10 Hz) and the client tweens between them.
> - **Overhead bars are `BillboardGui`s you create on the client**: Size in scale (studs), finite `MaxDistance`, `LightInfluence = 0`, `AlwaysOnTop = false`, shown only for the lock-on target or recently hit enemies. `AlwaysOnTop = true` draws through walls (an information leak) and ignores lighting.
> - BillboardGuis cost real frame time. One DevForum report went from 240 to about 90–150 FPS with NPC bars on, and Roblox staff confirmed the overhead. Cap how many are visible and only tween them briefly.

## 1. Anatomy of a bar

```
Plate (Frame, dark, BackgroundTransparency 0.35, UICorner, UIStroke 1-2 px near-black)
 ├─ Chunk (Frame, ZIndex 1, pale colour: white/yellow for HP)   <- delayed
 ├─ Fill  (Frame, ZIndex 2, main colour, optional UIGradient for a top-light sheen)
 ├─ Ticks (Frame, ZIndex 3, four 1-2 px dividers at 0.2/0.4/0.6/0.8)
 └─ Label (TextLabel, optional "143/200", ZIndex 4)
```

- **Fill direction**: health anchored left (`AnchorPoint = Vector2.new(0, 0.5)`). Posture anchored centre (`AnchorPoint = Vector2.new(0.5, 0.5)`, `Position = UDim2.fromScale(0.5, 0.5)`) so it grows outward from the middle. Size changes do the rest.
- **Segments**: Deepwoken's bars have 5 segments of 20% (wiki). Ticks let players read "two more M1s" without numbers.
- **Colour**: don't use a green→red blend (it fails for red-green colour blindness). Use one hue with a lightness change and pulse at low health. The Roblox HUD-meter tutorial blends five colours from red to green. That's fine for a tutorial, but swap it for colour-blind safe steps.
- **Sheen**: a `UIGradient` on the fill with a fixed `Transparency` ramp gives the light-top look. Set it once. The docs warn that setting `Color` or `Transparency` often is expensive and say to animate `Offset` or `Rotation` instead.
- **Outline**: a `UIStroke` on the plate. Tween its `Color` or `Transparency` for the shaky pulse, not `Thickness`. The docs warn that tweening thickness on text objects causes flicker and cost. A `UIGradient` parented to a `UIStroke` makes a gradient outline.
- **Alternative fill technique**: keep the fill full size and move a hard-edged `UIGradient` transparency step with `Offset.X = fraction - 0.5`. This keeps `UICorner` rounding correct at low values, where a shrinking frame becomes a tiny pill (DevForum suggestion). Offset is a fraction of the parent's size per the docs. Unverified in this vault: test the edge behaviour with `TileMode` before using it.

## 2. Delayed chunk bar (strict Luau, untested)

> [!warning] Untested sketch
> Not run in Studio. Uses real APIs only (`TweenService:Create`, `Tween:Play`, `Tween:Cancel`, `task.delay`). `Tween:Cancel` stops a tween where it is without reverting the property, which is what makes the chunk freeze mid-drain when a new hit lands.

```lua
--!strict
-- ReplicatedStorage/UI/ChunkBar.luau  (UNTESTED sketch)
local TweenService = game:GetService("TweenService")

export type Config = {
	holdTime: number,   -- chunk waits this long after the LAST loss
	drainTime: number,  -- chunk slide duration
	lossTime: number,   -- fill drop duration (0 = snap)
	gainTime: number,   -- fill rise duration on heal
}

export type ChunkBar = {
	set: (fraction: number, instant: boolean?) -> (),
	destroy: () -> (),
}

local DEFAULT: Config = { holdTime = 0.45, drainTime = 0.4, lossTime = 0.05, gainTime = 0.3 }

local ChunkBar = {}

function ChunkBar.new(fill: Frame, chunk: Frame, cfg: Config?): ChunkBar
	local c: Config = cfg or DEFAULT
	local current = 1
	local generation = 0
	local fillTween: Tween? = nil
	local chunkTween: Tween? = nil

	local function sizeFor(f: number): UDim2
		return UDim2.fromScale(f, 1)
	end

	local function tweenTo(obj: Frame, f: number, duration: number, style: Enum.EasingStyle): Tween?
		if duration <= 0 then
			obj.Size = sizeFor(f)
			return nil
		end
		local t = TweenService:Create(obj, TweenInfo.new(duration, style, Enum.EasingDirection.Out), { Size = sizeFor(f) })
		t:Play()
		return t
	end

	local function stop(t: Tween?)
		if t then
			t:Cancel()
		end
	end

	local function set(fraction: number, instant: boolean?)
		if fraction ~= fraction then
			return -- NaN guard (MaxHealth 0 during respawn)
		end
		local f = math.clamp(fraction, 0, 1)
		generation += 1
		local myGen = generation
		stop(fillTween)

		if instant then
			stop(chunkTween)
			fill.Size = sizeFor(f)
			chunk.Size = sizeFor(f)
		elseif f < current then
			-- Loss: fill drops now, chunk freezes where it is and restarts its hold.
			fillTween = tweenTo(fill, f, c.lossTime, Enum.EasingStyle.Quad)
			stop(chunkTween)
			chunkTween = nil
			task.delay(c.holdTime, function()
				if myGen == generation then
					chunkTween = tweenTo(chunk, f, c.drainTime, Enum.EasingStyle.Quad)
				end
			end)
		else
			-- Gain: chunk jumps under the new value, fill rises.
			stop(chunkTween)
			chunkTween = nil
			chunk.Size = sizeFor(math.max(f, chunk.Size.X.Scale))
			fillTween = tweenTo(fill, f, c.gainTime, Enum.EasingStyle.Sine)
			task.delay(c.gainTime, function()
				if myGen == generation then
					chunk.Size = sizeFor(f)
				end
			end)
		end
		current = f
	end

	local function destroy()
		generation += 1
		stop(fillTween)
		stop(chunkTween)
	end

	return { set = set, destroy = destroy }
end

return ChunkBar
```

Binding your own health (client, untested):

```lua
--!strict
-- StarterPlayerScripts/HealthHud.client.luau  (UNTESTED sketch)
local Players = game:GetService("Players")
local StarterGui = game:GetService("StarterGui")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ChunkBar = require(ReplicatedStorage.UI.ChunkBar)

StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Health, false)

local player = Players.LocalPlayer
local hud = player:WaitForChild("PlayerGui"):WaitForChild("HUD_Static") :: ScreenGui
local plate = hud:WaitForChild("Vitals"):WaitForChild("Health") :: Frame
local bar = ChunkBar.new(plate:WaitForChild("Fill") :: Frame, plate:WaitForChild("Chunk") :: Frame)

local conn: RBXScriptConnection? = nil

local function bind(character: Model)
	if conn then
		conn:Disconnect()
	end
	local humanoid = character:WaitForChild("Humanoid") :: Humanoid
	local function update(instant: boolean?)
		if humanoid.MaxHealth > 0 then
			bar.set(humanoid.Health / humanoid.MaxHealth, instant)
		end
	end
	update(true) -- no chunk animation on spawn
	conn = humanoid.HealthChanged:Connect(function()
		update(false)
	end)
end

if player.Character then
	bind(player.Character)
end
player.CharacterAdded:Connect(bind)
```

`HUD_Static` needs `ResetOnSpawn = false`, or the bar references die on respawn.

## 3. Posture bar with shaky-block pulse (untested)

```lua
--!strict
-- Posture: grows from the centre; red outline pulse while ShakyUntil > server time.
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local GuiService = game:GetService("GuiService")
local Workspace = game:GetService("Workspace")

local RISE = TweenInfo.new(0.06, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local FALL = TweenInfo.new(0.12, Enum.EasingStyle.Linear) -- smooths 10 Hz server updates

local NORMAL_STROKE = Color3.fromRGB(20, 20, 24)
local SHAKY_STROKE = Color3.fromRGB(235, 60, 50)

local function bindPosture(character: Model, fill: Frame, stroke: UIStroke): () -> ()
	local last = 0
	local function num(name: string, default: number): number
		local v = character:GetAttribute(name)
		return if typeof(v) == "number" and v == v then v else default
	end
	local function update()
		local maxP = math.max(1, num("PostureMax", 100))
		local f = math.clamp(num("Posture", 0) / maxP, 0, 1)
		TweenService:Create(fill, if f > last then RISE else FALL, { Size = UDim2.fromScale(f, 1) }):Play()
		last = f
	end
	update()
	local a = character:GetAttributeChangedSignal("Posture"):Connect(update)
	local b = character:GetAttributeChangedSignal("PostureMax"):Connect(update)
	local r = RunService.RenderStepped:Connect(function()
		local shaky = num("ShakyUntil", 0) > Workspace:GetServerTimeNow()
		if not shaky then
			stroke.Color = NORMAL_STROKE
			stroke.Transparency = 0
		elseif GuiService.ReducedMotionEnabled then
			stroke.Color = SHAKY_STROKE -- steady, no pulse
			stroke.Transparency = 0
		else
			stroke.Color = SHAKY_STROKE
			stroke.Transparency = 0.5 - 0.5 * math.cos(os.clock() * 20) -- ~3 Hz pulse
		end
	end)
	return function()
		a:Disconnect()
		b:Disconnect()
		r:Disconnect()
	end
end

return bindPosture
```

Creating a tween on every attribute change is fine at 10 Hz. Each new tween on `Size` overrides the previous one. Add a **near-break colour** (orange above about 80%, as Sekiro flashes orange when close to breaking per Fextralife) together with the outline. That way the warning isn't colour alone.

**Server side**: the guard sketch in [[Block Parry and Posture]] writes `Posture` every Heartbeat during regen. Quantise it: write only when the value changes by 1 or more, or at most every 0.1 s, plus always on a hit, a parry or a break ([[Cooldowns Stamina and Resources]] uses the same rule for stamina). Set `ShakyUntil` as a server timestamp, so the client needs no extra event.

## 4. What the chunk should mean

| Option | Chunk shows | Used by | Use when |
|---|---|---|---|
| Cosmetic trail | Damage of the current string, then drains | Many action games; the LihFolk reference project (hold 0.35 s, slide 0.45 s) | Default for us |
| Recoverable health | Damage you can still win back | Tekken 8 (grey segment, healed by Heat Engager/Dash), SF4 (grey; lost if hit again), SFxT (transparent yellow), Darkstalkers 3 (white), DNF Duel (white from blocked hits) | Only if a mechanic heals it. Otherwise players read it as a promise |
| Chip warning | Blocked chip that becomes real if you're hit again | Fighting-game "white damage" | If block chip exists in our design |

Don't make the chunk look like recoverable health unless it is.

## 5. Overhead bars (BillboardGui)

Facts from the BillboardGui docs (2026-11-05):

| Property | Behaviour | Use for overhead bars |
|---|---|---|
| `Size` | Scale = **studs** in the world; Offset = fixed pixels | Scale (e.g. `UDim2.fromScale(3.5, 0.35)`) so it feels attached and shrinks with distance |
| `MaxDistance` | Stops rendering beyond it; `0` or `inf` (default) = always | 50–80 studs for enemies (rule of thumb) |
| `AlwaysOnTop` | Draws over 3D content, ScreenGui-like colours, `LightInfluence` treated as 0, `Brightness` ignored | **false** for enemies |
| `LightInfluence` | 0–1; 1 = lit by the scene | 0 so bars read in dark arenas |
| `StudsOffsetWorldSpace` / `ExtentsOffsetWorldSpace` | Offset on world axes, in studs / half-extents | Above the R6 head; prefer a named attachment as `Adornee` |
| `PlayerToHideFrom` | Hides from one player | Hide your own overhead bar |
| `DistanceStep` | `CurrentDistance` `Changed` only fires when > 0 | Leave 0 unless you need distance events |
| Appearance cache | Recomputed after any descendant or property change | Every frame of a tween re-renders the gui. Keep tweens short |

**Visibility policy (client-side tag manager, rule of thumb):**
- Show a bar for: the lock-on target (always, with posture), enemies hit by anyone in the last 4 s within `MaxDistance`, and party members.
- At most about 8 visible at once. Sort by distance, but keep the target and party first. Refresh the tiers every 0.25 s from one loop, not per tag (LihFolk "Nametags and Overhead Bars").
- Create the guis on the client (in PlayerGui, `Adornee` = the head or an attachment, `ResetOnSpawn = false`) so visibility can differ per viewer. Server-made billboards replicate the same to everyone.
- Set `Humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None` so the default name and health don't draw on top.
- Keep each tag light: plate, chunk, fill and nothing else. No text stroke or gradient per tag. Each `TextLabel`, `UIStroke` and `UIGradient` renders per tag (LihFolk).

### AlwaysOnTop pitfalls

- **Through walls.** It shows positions behind cover. That's a wallhack you ship yourself. Only use it for the lock-on target, and hide it when a 10 Hz camera-to-head raycast is blocked.
- **Over everything.** It also draws over the target's own VFX and your character, so it can hide the tell you need to read. Keep it small and low on the body.
- **Unlit.** It ignores scene lighting and `Brightness`, so it looks pasted on in dark scenes. That's usually acceptable for one target marker.
- **Without it**, depth-tested bars can clip into hair and accessories (DevForum report). Raise the `StudsOffsetWorldSpace` a little or adorn to an attachment above the head instead of switching on AlwaysOnTop.

### Cost

- DevForum report (2025, high-end PC): 240 FPS with NPC billboards off, about 90–150 FPS with them on. Another user saw 240 → about 130 FPS with about 20 visible. Roblox staff replied that billboard and text rendering both have significant cost and that work is ongoing. Measured by the community, not by us.
- Staff and community mitigations from the same threads: show bars only on hover or recent damage, merge indicators, cap the count.
- A separate thread reports billboards continuing to update while out of range. Disable (`Enabled = false`) the ones you hide instead of relying on `MaxDistance` alone.
- Profile with 25 dummies in a test place on a low-end phone before shipping ([[VFX Performance Budgets]]).

## Common mistakes
- One bar that tweens slowly on every hit. It feels laggy, and the real value is hidden mid-combo. Drop the fill at once and let the chunk carry the motion.
- A chunk timer that doesn't restart on new hits, so it drains in steps in the middle of a combo (DevForum).
- Animating a chunk on spawn or respawn (use `instant`).
- Dividing by `MaxHealth` while it's 0, which gives NaN sizes.
- Writing the posture attribute every Heartbeat on the server.
- Server-created overhead bars with `AlwaysOnTop`.
- Tweening `UIStroke.Thickness` or `UIGradient.Transparency` every frame.
- Green→red health gradients as the only state signal.

## Checklist
- [ ] Fill drops instantly; chunk holds 0.35–0.5 s, restarting on each hit, then drains in about 0.4 s.
- [ ] Spawn and respawn set the bar instantly; NaN guarded.
- [ ] Posture grows from the centre; orange near break; red outline pulse in shaky block (steady with reduced motion).
- [ ] Server posture writes quantised; `ShakyUntil` is a server timestamp.
- [ ] Overheads: client-made, scale-sized, `MaxDistance` set, `LightInfluence` 0, `AlwaysOnTop` false, at most about 8 visible.
- [ ] Lock-on target bar may use AlwaysOnTop only with a line-of-sight check.
- [ ] Default Humanoid displays off; own overhead hidden.
- [ ] Profiled with 25 characters on a low-end phone.

## Sources
- Roblox docs (read 2026-11-05): [BillboardGui](https://create.roblox.com/docs/reference/engine/classes/BillboardGui) (MaxDistance, AlwaysOnTop, Size, DistanceStep, caching), [UIGradient](https://create.roblox.com/docs/reference/engine/classes/UIGradient) (Offset units, 6-stop advice, avoid frequent Color/Transparency writes, parent only), [UIStroke](https://create.roblox.com/docs/reference/engine/classes/UIStroke) (gradient child, Thickness tween warning, BorderStrokePosition), [TweenService](https://create.roblox.com/docs/reference/engine/classes/TweenService), [Create HUD meters](https://create.roblox.com/docs/tutorials/use-case-tutorials/ui/create-hud-meters)
- DevForum: [Healthbar damage effect](https://devforum.roblox.com/t/healthbar-damage-effect/1240580) (restart the delay on each hit), [Dark Souls type health tween](https://devforum.roblox.com/t/how-would-i-go-about-making-a-dark-souls-type-health-tween/3280418), [Customizable health bar](https://devforum.roblox.com/t/customizable-health-bar/1065326) (gradient offset), [Billboard GUI causing FPS lag](https://devforum.roblox.com/t/billboard-gui-causing-fps-lag/3542255), [Billboards continue to update whilst out of range](https://devforum.roblox.com/t/billboards-continue-to-update-and-render-whilst-out-of-range/2743567), [Help with rendering BillboardGui healthbar](https://devforum.roblox.com/t/help-with-rendering-billboardgui-healthbar/2310425)
- Fighting-game recoverable health: [SuperCombo SF4 White Damage](https://srk.shib.live/w/Street_Fighter_IV/Game_Systems/White_Damage), [SFxT HUD](https://srk.shib.live/w/Street_Fighter_X_Tekken/HUD), [Darkstalkers 3 HUD](https://srk.shib.live/w/Darkstalkers_3/HUD), [Dustloop DNF Duel HUD](https://www.dustloop.com/w/DNFD/HUD), [esports.gg: Health in Tekken 8](https://esports.gg/guides/tekken-8/health-in-tekken-8-explained) (search summaries; pages partly blocked)
- [Fextralife Sekiro Wiki: Posture](https://sekiroshadowsdietwice.wiki.fextralife.com/Posture) (orange near break, red when vitality limits regen, regen-by-vitality table)
- Deepwoken Wiki, Combat Mechanics (5 segments of 20%, shaky-block red glow), via [[Deepwoken Combat Audio and UI Cues]]
- LihFolk Vault V2: "World-Space UI - BillboardGui and SurfaceGui" (damage-ghost pattern, hold 0.35 s / slide 0.45 s), "Nametags and Overhead Bars - Cost and Visibility Rules", "BillboardGui - Engine Reference Card"

Related: [[Combat HUD Design]] · [[Block Parry and Posture]] · [[Deepwoken Parry Feint and Posture Numbers]] · [[Cooldown and Status Display]] · [[Combat HUDs Compared]] · [[Game Feel MOC]]
