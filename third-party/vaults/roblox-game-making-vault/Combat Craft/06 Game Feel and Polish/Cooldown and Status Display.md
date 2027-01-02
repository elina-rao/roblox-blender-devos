---
tags: [game-feel, ui, hud, cooldown, hotbar, stamina, ether, tempo, status-effects, icons, uigradient, luau, roblox]
source_confidence: medium (Roblox API facts from docs; Deepwoken HUD from the wiki; layout and timing values are rules of thumb; code is an untested sketch)
updated: 2026-11-05
---
# Cooldown and Status Display

> [!tldr]
> - **One icon per decision.** Deepwoken gives roll, parry, block, feint and resonance their own readiness icons, because the fight turns on *whose defensive option is on cooldown* ([[Deepwoken Combat Audio and UI Cues]]). Skills go on a hotbar (PC/pad) or **on the touch buttons themselves**.
> - **Wipe style by length**: a short defensive cooldown (under 2 s) is a greyed icon with a fast vertical wipe and a **ready flash**. Skills (3 s or more) get a wipe plus whole seconds. Long ultimates or awakenings get a charge ring, and the bar doubles as a timer once active (TSB made the awakening bar a timer in 2023, per a guide).
> - **Resource meters**: stamina, ether and tempo are thin segmented bars under health. Mark thresholds with a **notch** (Deepwoken's Tempo bar has one at the 40-point Vent cost). Show regen delay and exhaustion lockout as distinct states, not just "low".
> - **Status icons**: a capped row (about 6), sorted by priority (hard CC first), each with a timer ring and a stack count. Buffs and debuffs differ by **border shape**, not just colour. Hard CC also shows on the body (Deepwoken's yellow daze stars).
> - Implementation: cooldowns are server `readyAt` timestamps in `CD_<id>` attributes. One client loop updates only the active icons from `workspace:GetServerTimeNow()`. Animate the wipe with `Size` or `UIGradient.Offset`/`Rotation`, never by rewriting gradient sequences each frame.

## 1. Cooldown display options

| Style | How it reads | Cost in Roblox | Use for |
|---|---|---|---|
| Greyscale + vertical wipe | Fills or empties bottom to top; clear on small icons | Cheapest: one overlay `Frame` resized | Defensive verbs, touch buttons, most skills |
| Radial sweep (clock) | Familiar from MOBAs and MMOs; reads well at 48 px or more | Two clipped halves with a `UIGradient` step, animating `Rotation` only; or a conic gradient (needs sequence rewrites, which the docs warn are expensive) | Hotbar skills on PC, touch skill buttons |
| Bar under the icon | Precise, takes space | Cheap | Long ultimates, charge meters |
| Number only | Precise but slow to read | Text re-render per change | Add to a wipe for anything 3 s or longer |
| Named list (Deepwoken's "cooldown indicators") | Text list with seconds at the screen edge | Cheap; low frequency | Passive talents, item specials, anything without a button |

**Ready feedback** matters as much as the countdown: a 0.15 s white overlay flash and a one-frame scale pop (skipped with `ReducedMotionEnabled`). Optionally add a soft tick sound for **defensive verbs only**. A ready-sound for every skill becomes noise.

**Fairness**: show the same cooldown state on every device. A touch player who can't see the parry cooldown is at a disadvantage ([[Combat Controls Accessibility and Device Fairness]]).

### Radial sweep with two halves (technique)

1. A square `Frame` holds two half-width `Frame`s with `ClipsDescendants = true` (left and right).
2. Each half contains a full-size circle `ImageLabel` (offset so it's centred on the square) with a `UIGradient` whose `Transparency` is a hard step: `0` up to 0.5, then `1`.
3. Rotating each gradient's `Rotation` from 0 to 180° reveals that half. The right half runs during the first 50% of the cooldown and the left half during the second.
4. Only `Rotation` changes per frame, which the UIGradient docs list as the cheap property to animate. The sequences are set once.

The docs list a `Type` property on `UIGradient` (Linear, Radial, Elliptical, Conical). A conical gradient could draw a pie directly, but it needs a `Transparency` sequence rewrite per update. Unverified in this vault; test cost before using it for 10+ icons.

## 2. Hotbar and defensive row layout

- **PC/pad**: the defensive row (roll, parry, feint, block state) sits directly above the vitals; skills 1–4 plus ultimate are centred at the bottom. Keybind glyphs come from the binding (`InputBinding` labels), never hard-coded ([[Gamepad Combat Mapping]]).
- **Touch**: no hotbar. Every combat button draws its own wipe and number. Block greys out when posture is broken ([[Mobile Combat Button Layout]]).
- **Global cooldown**: show the GCD (about 0.2–0.4 s, [[Cooldowns Stamina and Resources]]) as a faint uniform dim on all skill icons, not as a wipe, so it doesn't look like every skill went on cooldown.
- **Unavailable but not cooling** (stunned, no ether, silenced): a different treatment from cooldown, such as a red-tinted icon with a small lock or droplet glyph. "Why can't I press it?" needs an answer.

## 3. Resource meters (stamina, ether, tempo)

| Meter | Visual | States to show | Note |
|---|---|---|---|
| Stamina | Thin bar, 4–5 segment ticks | Spending (instant drop), **regen delay** (bar holds, slightly dimmed), regenerating, **exhausted lockout** (bar flashes, grey for the lockout) | Lockout about 1.5 s at 0 ([[Cooldowns Stamina and Resources]]) |
| Ether / mana | Thin bar, distinct hue | Cost preview: when a skill is selected or held, ghost the amount it will spend | Deepwoken: ether regen depends on Tempo in combat (wiki) |
| Tempo / meter | Bar with a **notch at the spend threshold** | Below/above threshold (notch lights up), draining while active | Deepwoken Tempo notch at 40 = Vent (wiki); TSB awakening bar becomes a timer when active |
| Posture | See [[Health and Posture Bars - Implementation]] | Shaky block, near break | Fuller is worse |
| Ultimate / awakening | Ring around the ultimate button, or a bar | Charging, **ready** (persistent glow, not looping motion), active (draining timer) | Calm when ready: no flashing loop |

- **Replication**: the server writes stamina and ether attributes at most about 10 Hz and only on a change of 1 or more. The client tweens between values (0.1 s linear).
- **Predict your own spend**: drop the stamina bar on your dash input, then let the server value correct it ([[Client Prediction of Combat Feedback]]).
- **Colour plus shape**: each meter differs by hue, lightness and position. No two adjacent meters use hues that collapse under deuteranopia (for example green stamina next to orange ether).

## 4. Status-effect icons

| Rule | Value (rule of thumb) |
|---|---|
| Where | Own: above the health bar, left-aligned. Lock-on target: under their top bar. Other enemies: hard CC only, on the overhead bar |
| Max visible | 6, then a "+N" chip |
| Order | Hard CC (stun, guard broken, frozen) > DoT (burn, bleed) > slows > buffs |
| Buff vs debuff | Border **shape**: round = buff, angular/spiked = debuff; colour is secondary |
| Timer | Ring sweep or bottom wipe on the icon; seconds text only above 5 s |
| Stacks | Small number in the corner (×3) |
| Expiring | Fade or blink in the last 1 s (fade only with reduced motion) |
| New effect | A 0.1 s pop the first time, never on refresh |
| On the body | Hard CC and big DoTs also show as VFX on the character (Deepwoken: yellow stars for daze, element particles for burns; [[Deepwoken Combat Audio and UI Cues]]) |

**Data shape**: [[Status Effects]] replicates a comma-separated `Statuses` attribute (ids only). For timer rings you also need expiry. Extend it with per-effect attributes `SE_<id>` = server `expiresAt` (and `SEStacks_<id>` if stacking), set and cleared by the server's status loop. Attribute names allow letters, digits and underscores up to 100 characters ([[Cooldowns Stamina and Resources]]).

## 5. Cooldown controller (strict Luau, untested)

> [!warning] Untested sketch
> Reads the server's `CD_<id>` attributes (server `readyAt` timestamps from [[Cooldowns Stamina and Resources]]). Base durations come from shared move data so the wipe fraction stays right after refunds. One `RenderStepped` connection updates only the active icons.

```lua
--!strict
-- StarterPlayerScripts/CooldownHud.luau  (UNTESTED sketch)
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local GuiService = game:GetService("GuiService")
local Workspace = game:GetService("Workspace")

export type Icon = {
	id: string,
	wipe: Frame,          -- dark overlay, AnchorPoint (0,1), Position (0,1)
	timer: TextLabel,
	flash: Frame,         -- white overlay, BackgroundTransparency 1 at rest
	baseDuration: number, -- from shared move data
}

local active: { [Icon]: number } = {} -- icon -> readyAt
local loop: RBXScriptConnection? = nil
local FLASH_IN = TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

local function readyFlash(icon: Icon)
	icon.flash.BackgroundTransparency = if GuiService.ReducedMotionEnabled then 0.6 else 0.2
	TweenService:Create(icon.flash, FLASH_IN, { BackgroundTransparency = 1 }):Play()
end

local function finish(icon: Icon)
	active[icon] = nil
	icon.wipe.Size = UDim2.fromScale(1, 0)
	icon.timer.Text = ""
	readyFlash(icon)
end

local function step()
	local now = Workspace:GetServerTimeNow()
	for icon, readyAt in active do
		local remaining = readyAt - now
		if remaining <= 0 then
			finish(icon)
		else
			local f = math.clamp(remaining / icon.baseDuration, 0, 1)
			icon.wipe.Size = UDim2.fromScale(1, f)
			local text = if icon.baseDuration >= 3 then tostring(math.ceil(remaining)) else ""
			if icon.timer.Text ~= text then
				icon.timer.Text = text -- only touch text when it changes
			end
		end
	end
	if next(active) == nil and loop then
		loop:Disconnect()
		loop = nil
	end
end

local function track(icon: Icon, readyAt: number)
	if readyAt <= Workspace:GetServerTimeNow() then
		if active[icon] then
			finish(icon) -- refunded or reset (e.g. successful parry)
		end
		return
	end
	active[icon] = readyAt
	if not loop then
		loop = RunService.RenderStepped:Connect(step)
	end
end

local CooldownHud = {}

function CooldownHud.bind(character: Model, icons: { Icon }): () -> ()
	local conns: { RBXScriptConnection } = {}
	for _, icon in icons do
		local name = "CD_" .. icon.id
		local function read()
			local v = character:GetAttribute(name)
			if typeof(v) == "number" and v == v then
				track(icon, v)
			end
		end
		read()
		table.insert(conns, character:GetAttributeChangedSignal(name):Connect(read))
	end
	return function()
		for _, c in conns do
			c:Disconnect()
		end
		for _, icon in icons do
			active[icon] = nil
		end
	end
end

return CooldownHud
```

- **Predicted start**: for snappy feel, call `track(icon, now + baseDuration)` on your own input. If the server's attribute hasn't changed within about 0.3 s, assume a rejection and clear it. The server is still the authority ([[Client Prediction of Combat Feedback]]).
- Put these icons in the **dynamic** `ScreenGui`, not the static one ([[Combat HUD Design]] section 7).
- Parry success resets the cooldown in Deepwoken. The attribute jumps to "now", and `track` fires the ready flash. That flash is useful feedback in its own right.

## Common mistakes
- One generic "on cooldown" state for both "cooling" and "can't use right now" (stunned, no ether).
- Cooldown wipes computed from the client's `tick()` against the server's clock.
- Showing the GCD as a full wipe on every skill.
- A looping glow on the ready ultimate that pulls the eye all fight.
- Status icons that differ only by colour, or that pop again on every refresh.
- A status row that grows without limit and pushes the health bar off-screen on phones.
- Rebuilding `UIGradient.Transparency` every frame for radial sweeps on 10 icons.
- Cooldowns visible on the PC hotbar but not on the touch buttons.

## Checklist
- [ ] Separate readiness icon for each defensive verb; skills on hotbar or touch buttons.
- [ ] Wipe on everything; whole seconds for 3 s or more; ready flash (reduced-motion safe).
- [ ] GCD and "unavailable" states look different from cooldown.
- [ ] Stamina shows regen delay and exhaustion lockout; tempo has a threshold notch; ether previews cost.
- [ ] Status row capped at 6, priority-sorted, shape-coded, timer rings, stack counts.
- [ ] `CD_<id>` and `SE_<id>` attributes are server timestamps; one client loop over active icons only.
- [ ] Same information on PC, pad and touch.

## Sources
- Roblox docs (2026-11-05): [UIGradient](https://create.roblox.com/docs/reference/engine/classes/UIGradient) (Rotation/Offset cheap to animate, Color/Transparency rewrites expensive, Type values, parent-only), [Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow), [Attributes](https://create.roblox.com/docs/scripting/attributes), [GuiService](https://create.roblox.com/docs/reference/engine/classes/GuiService)
- [Deepwoken Wiki: Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (GUI: cooldown icons, cooldown indicators list, Tempo notch, segmented bars), via [[Deepwoken Combat Audio and UI Cues]]
- [RBLXGUIDE: TSB Awakening guide](https://rblxguide.com/games/the-strongest-battlegrounds/updates/awakening-guide) (awakening bar as a timer since the 13 Sept 2023 update; secondary source)
- [Game Accessibility Guidelines: colour alone](https://gameaccessibilityguidelines.com/ensure-no-essential-information-is-conveyed-by-a-colour-alone/)
- LihFolk Vault V2: "Colour-Blind Safe Design" (status pips as a mistake), "HUD Design" (slot rows), "Nametags and Overhead Bars - Cost and Visibility Rules"

Related: [[Combat HUD Design]] · [[Health and Posture Bars - Implementation]] · [[Damage Numbers and Hit Indicators]] · [[Cooldowns Stamina and Resources]] · [[Status Effects]] · [[Deepwoken Dodge Roll and Tempo]] · [[Game Feel MOC]]
