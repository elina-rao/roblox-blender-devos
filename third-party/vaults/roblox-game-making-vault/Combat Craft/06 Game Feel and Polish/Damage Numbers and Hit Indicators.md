---
tags: [game-feel, ui, hud, damage-numbers, combo-counter, hit-marker, parry, lock-on, kill-feed, billboardgui, luau, roblox]
source_confidence: medium-low (design rules are rules of thumb and secondary UX write-ups; game observations from wikis and earlier breakdowns; code is an untested sketch)
updated: 2026-11-05
---
# Damage Numbers and Hit Indicators

> [!tldr]
> - **Hits are confirmed by the character, not by text.** Victim flash, spark and layered sound come first ([[Screen Effects]], [[Combat Sound Design]]). Text is for **state changes** players must not miss: PARRIED, GUARD BREAK, COUNTER.
> - **Damage numbers: optional, off by default** in our Deepwoken-style mode. Deepwoken shows almost none, TSB and JJS show small ones, and Blox Fruits and GPO show big ones ([[Reference Game Comparison]]). When on, show them **only to the attacker**, **only after the server confirms**, and **merged per target** into one running total that pops on each hit (LihFolk reference: merge within 0.55 s, at most 12 live).
> - **Combo counter**: attacker-side, near the target, and **it resets the moment the victim could have acted**. A counter that keeps counting through gaps lies about combos (GPO critique, [[Grand Piece Online Combat Breakdown]]).
> - **Lock-on marker**: a small reticle on the target's torso. It changes shape (not just colour) when the target is guard-broken. It never draws through walls without a line-of-sight check.
> - **Kill feed**: arena and duel modes only. Built on the server, 4–6 lines, fades after 4–6 s, rapid multi-kills merged (LihFolk "Kill Credit, Assists, Kill Feed and Death Recaps").

Revised 2026-11-05: parry colour is an open decision (yellow/gold vs amber (255,170,40) vs blue); the colour named in this note is provisional until the single decision row in the open questions is settled.

## 1. The feedback ladder for one hit

| Layer | Fires on | Who sees it | Required? |
|---|---|---|---|
| Swing whoosh, trail | Input (predicted) | Everyone nearby | Yes |
| Victim flash + spark + impact sound | Server-confirmed hit | Attacker, victim, nearby | Yes ([[Replicating VFX and Sounds]]) |
| Hit-stop | Confirmed hit | Attacker and victim | Yes ([[Hit-Stop and Impact Frames]]) |
| Health/posture bar change | Replicated state | Anyone who sees that bar | Yes |
| Callout text (PARRIED, GUARD BREAK) | Result type | Both players involved | For state changes |
| Damage number | Confirmed hit | Attacker (optional setting) | No |
| Combo counter | Consecutive true-combo hits | Attacker | Optional |

Rule: **never show a number before the confirm**. A number that turns into "blocked" erodes trust ([[Client Prediction of Combat Feedback]]). Latency budget: a confirmed number may arrive up to about 250 ms after the swing ([[Network Feel and Latency Budgets]]).

## 2. Damage numbers: whether, and how

**Arguments for**: players learn move values and combo routes, it rewards, and it helps PvE.
**Arguments against** (our core mode): clutter in group fights, it hides the tells, it turns reads into maths, and it makes balance arguments louder. Deepwoken's restraint is part of why big moves stand out ([[Deepwoken Combat Breakdown]]).

**Recommendation:** setting "Damage numbers: Off / Mine / Mine + received", default **Off** in the open world and **Mine** in training and arena modes.

Presentation rules (rule of thumb unless noted):

| Rule | Value |
|---|---|
| Size | 20 px rendered or more on phones for normal hits; crits about 1.4×; blocked chip about 0.75× and grey (LihFolk "Readable Text and UI Scale") |
| Outline | Always a dark `UIStroke` (1.5–2 px); write-ups call stroke on damage numbers essential for readability |
| Font | Bold sans-serif with open counters; no condensed display fonts |
| Pop | Scale 1.35 → 1 over about 0.12 s (Back out), on spawn and on each merge |
| Motion | Rise 1 stud over its life; small random x-jitter (±0.3 studs) only if not merged |
| Life | About 0.8 s visible, fading over the last 0.25 s (the fade starts only after the merge window closes). Lingering numbers clog the view (UX write-ups) |
| Merge | Same target within 0.55 s adds to one number (LihFolk reference project) |
| Cap | 12 live numbers; drop the oldest (LihFolk) |
| Encoding | Size and colour **and** a glyph for kind: "!" crit, shield icon for chip. Keep separate damage types apart so "12" and "4" never read as "124" (Tim Cain's damage-number notes, via a secondary summary) |
| Posture damage | No numbers. The posture bar shows it |
| Reduced motion | No pop or rise; fade only |

Where to draw: a pooled `BillboardGui` per target (Size in **offset** pixels so it stays readable, `AlwaysOnTop = true` so VFX don't bury it). AlwaysOnTop is acceptable here because the number only spawns on a confirmed hit you made and lives under a second. The alternative is a `ScreenGui` label positioned each frame with `Camera:WorldToViewportPoint`, which avoids billboard cost when many numbers are live.

## 3. Merged damage numbers (strict Luau, untested)

> [!warning] Untested sketch
> Client module, called from the confirmed-hit event handler. Real APIs only. Pooled; one billboard per target.

```lua
--!strict
-- StarterPlayerScripts/DamageNumbers.luau  (UNTESTED sketch)
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local GuiService = game:GetService("GuiService")

export type Kind = "Hit" | "Crit" | "Chip"

type Entry = {
	gui: BillboardGui,
	label: TextLabel,
	stroke: UIStroke,
	scale: UIScale,
	total: number,
	lastAt: number,
	gen: number,
	target: Model?,
}

local MERGE_WINDOW = 0.55
local LIFE = 0.8 -- fade starts at 0.55 s, after the merge window closes
local FADE = 0.25
local MAX_LIVE = 12
local COLORS: { [Kind]: Color3 } = {
	Hit = Color3.fromRGB(255, 255, 255),
	Crit = Color3.fromRGB(255, 200, 60),
	Chip = Color3.fromRGB(170, 170, 170),
}

local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
local pool: { Entry } = {}
local live: { [Model]: Entry } = {}
local order: { Model } = {}

local function make(): Entry
	local gui = Instance.new("BillboardGui")
	gui.Size = UDim2.fromOffset(160, 48)
	gui.AlwaysOnTop = true
	gui.LightInfluence = 0
	gui.MaxDistance = 120
	gui.ResetOnSpawn = false
	gui.Enabled = false
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.GothamBlack
	label.TextSize = 28
	label.Parent = gui
	local stroke = Instance.new("UIStroke")
	stroke.Thickness = 2
	stroke.Color = Color3.new(0, 0, 0)
	stroke.Parent = label
	local scale = Instance.new("UIScale")
	scale.Parent = label
	gui.Parent = playerGui
	return { gui = gui, label = label, stroke = stroke, scale = scale, total = 0, lastAt = 0, gen = 0, target = nil }
end

local function release(target: Model, e: Entry)
	e.gen += 1 -- cancels any pending fade callbacks for this entry
	e.gui.Enabled = false
	e.gui.Adornee = nil
	e.target = nil
	live[target] = nil
	local i = table.find(order, target)
	if i then
		table.remove(order, i)
	end
	table.insert(pool, e)
end

local function scheduleFade(target: Model, e: Entry)
	e.gen += 1
	local myGen = e.gen
	e.label.TextTransparency = 0
	e.stroke.Transparency = 0
	task.delay(LIFE - FADE, function()
		if e.gen ~= myGen then return end
		local info = TweenInfo.new(FADE)
		TweenService:Create(e.label, info, { TextTransparency = 1 }):Play()
		TweenService:Create(e.stroke, info, { Transparency = 1 }):Play()
		task.delay(FADE, function()
			if e.gen == myGen then
				release(target, e)
			end
		end)
	end)
end

local function pop(e: Entry)
	if GuiService.ReducedMotionEnabled then
		e.scale.Scale = 1
		return
	end
	e.scale.Scale = 1.35
	TweenService:Create(e.scale, TweenInfo.new(0.12, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

local DamageNumbers = {}

function DamageNumbers.show(target: Model, amount: number, kind: Kind)
	if amount ~= amount or amount <= 0 then return end
	local head = target:FindFirstChild("Head")
	if not (head and head:IsA("BasePart")) then return end
	local now = os.clock()
	local e = live[target]
	if e and now - e.lastAt <= MERGE_WINDOW then
		e.total += amount
	else
		if e then
			release(target, e)
		end
		if #order >= MAX_LIVE then
			local oldest = order[1]
			local old = live[oldest]
			if old then
				release(oldest, old)
			end
		end
		e = table.remove(pool) or make()
		e.total = amount
		e.target = target
		e.gui.Adornee = head
		e.gui.StudsOffsetWorldSpace = Vector3.new(0, 2.2, 0)
		e.gui.Enabled = true
		live[target] = e
		table.insert(order, target)
	end
	local entry = e :: Entry
	entry.lastAt = now
	entry.label.Text = (if kind == "Crit" then "!" else "") .. tostring(math.floor(entry.total + 0.5))
	entry.label.TextColor3 = COLORS[kind]
	pop(entry)
	scheduleFade(target, entry)
end

return DamageNumbers
```

Notes: a merged total takes the colour of the latest hit. If you want a crit inside a combo to stay gold, keep a `hadCrit` flag on the entry. Rise motion is left out to keep the sketch short. Tween `StudsOffsetWorldSpace` if you want it.

## 4. Combo counter

- Shown to the **attacker only**, next to the target (or right side of the screen in a duel layout): "7 HITS", with an optional running total underneath.
- **Counts only true-combo hits.** The server already knows: a hit counts if the victim was still in hitstun or blockstun from the previous one. Send the count with the confirm (`comboIndex`) instead of counting on the client ([[Combo Scaling Resets and Air Combos]], [[Stun Hitstun and Knockback]]).
- **Resets visibly** (fade, grey "DROPPED") when the victim recovers, so players learn where their combo broke. This teaches more than a big number does.
- Escalate gently: size +5% per 5 hits, capped. No screen shake from the counter.
- Fighting games (SF6, Tekken, GGST) show the hit counter on the attacker's side, and training modes add damage and true-combo info (general genre knowledge; specific SF6/GGST HUD pages were blocked when checked).

## 5. Hit markers, parry and crit indicators

| Event | Primary cue | Secondary cue | Text callout? |
|---|---|---|---|
| Normal hit | Victim white flash, spark, impact sound | Bar drop, number (optional) | No |
| Blocked | Blue-grey spark, dull clank, blockstun pose | Posture bar rises | No |
| Shaky block / near break | Victim's arms shake; posture outline pulses red | Orange near-break colour | No |
| **Guard break** | Distinct crack sound, posture bar flashes and empties | Victim stagger | **GUARD BREAK** (both players) |
| **Parry** | Large yellow spark + sharp clash for **both** players (Deepwoken) | Attacker stagger pose | **PARRIED** (small, both) |
| Counter / punish hit | Bigger spark, heavier sound | Short extra hit-stop | **COUNTER** (attacker) |
| Critical / telegraphed move | Coloured glyph and distinct sound at **startup** (Deepwoken telegraphs; Sekiro flashes a red kanji for unblockable "perilous" attacks per Fextralife) | Weapon glow | Glyph, not text |
| Hit by an off-screen attacker | Red arc at the screen edge pointing to the source | Hit sound panned | No |

- Callout text goes in **one lane** (upper centre, under the target bars), lasts under 1 s, and a new callout replaces the old one. It never stacks.
- The off-screen damage arc comes from FPS damage-indicator practice and matters in Roblox group fights, where the third-party attacker is the usual killer (rule of thumb).
- Telegraphs are attack surface: auto-parry cheats key on them ([[Deepwoken Combat Audio and UI Cues]]). Send the telegraph at animation start, not earlier.

## 6. Lock-on / target indicator

- A small reticle (diamond or bracket) on the target's **torso**, not the head, so it doesn't sit on the overhead bar. An offset-sized `BillboardGui` adorned to the `Torso` (R6).
- **State by shape**: normal = open brackets; guard-broken or posture full = closed diamond that pulses (steady with reduced motion); out of range = dimmed.
- AlwaysOnTop only while a 10 Hz line-of-sight raycast passes. Otherwise break the lock or hide the marker ([[Combat Camera]]).
- On touch, soft-target candidates get a faint marker so players can see what tap-to-attack will face ([[Mobile Targeting and Soft Lock-on]]).

## 7. Kill feed

From LihFolk "Kill Credit, Assists, Kill Feed and Death Recaps" (rule of thumb):
- The server builds each line from its damage ledger: killer display name, move icon, victim, flags (assist count, environment). Sent reliably.
- Newest on top, 4–6 lines, each fades after 4–6 s. The local player's kills and deaths are highlighted (bold plus an icon, not colour alone). Rapid multi-kills merge ("×3").
- Custom text (clan tags, custom move names) must be filtered before others see it.
- Open-world Deepwoken-style servers: consider no global feed (it advertises fights and encourages third-partying). Use a **death recap** for the victim instead: top damage sources and the biggest hit.
- An input-device icon in the feed is an option to discuss ([[Combat Controls Accessibility and Device Fairness]]).

## Common mistakes
- Numbers shown on prediction, then quietly missing or changed after the server says "blocked".
- One billboard per number in a 10-hit combo: a column of overlapping digits and 10× the billboard cost. Merge per target.
- Numbers and callouts in the same lane, fighting each other.
- Combo counters computed on the client and counting through gaps the victim could have blocked in.
- Parry feedback only on the parrier's screen.
- Lock-on markers drawn through walls.
- A kill feed in an open-world server that pulls third parties into every fight.
- Damage text with no outline over a white flash.

## Checklist
- [ ] Hit confirmed by flash + spark + sound before any text.
- [ ] Callouts only for parry, guard break and counter; one lane; under 1 s.
- [ ] Damage numbers optional (default off in the open world), confirmed-only, merged per target, capped at 12, outlined, reduced-motion path.
- [ ] Combo counter from the server's `comboIndex`; resets visibly when the victim could act.
- [ ] Off-screen hit arc for group fights.
- [ ] Lock-on reticle on the torso, state by shape, LOS-gated.
- [ ] Kill feed only in arena modes; death recap everywhere.

## Sources
- Roblox docs (2026-11-05): [BillboardGui](https://create.roblox.com/docs/reference/engine/classes/BillboardGui) (offset vs scale sizing, AlwaysOnTop), [TweenService](https://create.roblox.com/docs/reference/engine/classes/TweenService), [GuiService](https://create.roblox.com/docs/reference/engine/classes/GuiService) (`ReducedMotionEnabled`)
- UX write-ups, secondary: search summaries of Tim Cain's damage-number notes (types reading as one number; colour, size and motion carry meaning), [gamejuice: damage numbers](https://gamejuice.pages.dev/articles/damage-numbers-satisfying-feedback) (stroke, toggle), [Neverwinter dev post on damage text readability](https://forum.arcgames.com/Neverwinter/roletracker/jump/1266779), [A UX analysis of FPS damage indicators](https://medium.com/@jasper.stephenson/a-ux-analysis-of-first-person-shooter-damage-indicators-59ac9d41caf8). Treat their specific figures as rules of thumb
- [Fextralife Sekiro Wiki: Posture](https://sekiroshadowsdietwice.wiki.fextralife.com/Posture) (perilous attacks flash a red kanji and can't be blocked)
- DevForum: [Billboard GUI causing FPS lag](https://devforum.roblox.com/t/billboard-gui-causing-fps-lag/3542255) (combine indicators, cap the count)
- LihFolk Vault V2: "HUD Design" (numbers pooled, cap 12, merge within 0.55 s), "Readable Text and UI Scale" (20 px numbers on phones), "Game Feel and Juice" (confirmed layer follows the server), "Kill Credit, Assists, Kill Feed and Death Recaps"

Related: [[Combat HUD Design]] · [[Health and Posture Bars - Implementation]] · [[Cooldown and Status Display]] · [[Screen Effects]] · [[Combat HUDs Compared]] · [[Game Feel MOC]]
