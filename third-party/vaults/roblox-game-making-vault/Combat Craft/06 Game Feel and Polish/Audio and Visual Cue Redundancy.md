---
tags: [game-feel, accessibility, audio, captions, subtitles, sound-indicator, telegraph, parry, unblockable, deaf, blind, roblox, pvp]
source_confidence: medium (rules from XAG 103/104 and GAG; Fortnite indicator from Epic's help page and guides; SF6/MK1/Killer Instinct from Can I Play That? and XAG; Luau sketches written against documented APIs and untested)
updated: 2026-11-05
---
# Audio and Visual Cue Redundancy

> [!tldr]
> - **Every combat cue that changes what a player should do gets at least two channels** (XAG 103): telegraph = pose + sound + glyph; parry = spark + clash sound + (optional) rumble; off-screen attack = 3D sound + edge indicator. Haptics never count as one of the two, because many devices have none.
> - **Audio for visual telegraphs:** each *answer* gets its own sound family (parry-able, must-dodge unblockable, grab, feint-able). Attacks from **off-screen** get a 3D source sound plus a short, priority-1 "behind you" sting so they survive a crowded mix ([[Combat Mix and Priority]]).
> - **Visuals for audio:** (1) **sound captions** for information-bearing sounds only ("[Unblockable, behind]"), short, with direction; (2) a **Fortnite-style sound radar**: a ring around the screen centre with arcs pointing at nearby important sounds.
> - **Fairness rule: visualise only what's audible.** Same range, same roll-off, same occlusion as the sound. A visualiser must never become a wallhack that hearing players don't get.
> - Captions for **callouts** (PARRY, GUARD BREAK, "Domain Expansion!") and voiced ult lines go in the caption lane, with a speaker name. Roblox has no built-in captions for game audio, so you build them ([[Accessibility Settings Menu for Combat Games]] stores the options).

Labels: **[XAG]** · **[GAG]** · **[Docs]** · **[Reported]** press or reviews · **[LihFolk]** · **[Rule of thumb]** · **[Ours]**.

## 1. The cue matrix (fill this for every move)

| Information | Visual | Audio | Haptic (bonus) | Caption (if on) |
|---|---|---|---|---|
| Normal attack wind-up (parry-able) | Wind-up pose, weapon glint | Wind-up whoosh by weapon class | — | — (too frequent) |
| **Unblockable / must-dodge** | Answer glyph + red-orange rim pulse | **Unique sharp sting** shared by *every* unblockable | Short double pulse on the target | `[Unblockable]` + direction |
| Grab | Grab glyph, reaching pose | Grab "hook" sound | — | `[Grab]` |
| Feint | Cancel flash on the weapon | Feint "fizzle" | — | — |
| Incoming hit from off-screen | **Edge indicator** at the screen border | 3D sound + "behind" sting | — | `[Attack, behind]` |
| Your parry lands | Big spark + ring | Bright clash (high, tonal) | Strong short pulse | `[Parried]` (optional) |
| Your block holds | Dull spark | Dull thud | Light pulse | — |
| Guard break (yours or theirs) | Posture bar shatter + stagger | Glass-metal crack | Long pulse | `GUARD BREAK` callout |
| Status onset / cleanse | Burst at the limb | One-shot onset sound | — | `[Burning]`, `[Burn cleansed]` |
| Ultimate starting nearby | Cinematic / aura | Charge-up + voiced line | — | `Garou: "..."` + direction |
| Low posture / low HP warning | Bar pulse, vignette | Heartbeat or posture creak | — | — (HUD carries it) |

Rules: **one sound family per answer** (the Birkhead lesson in [[Boss Telegraphs and Fairness]]); unblockable stings are the same across every kit, so a blind or low-vision player learns one sound, not 40; cosmetic sound packs may never replace answer sounds ([[Combat Mix and Priority]] section 6).

## 2. Audio cues for visual telegraphs

### What reference games do

- **Killer Instinct**: attack, hit and block sounds are properly stereo-panned, so a blind player can track both fighters by ear **[XAG]**.
- **Street Fighter 6**: extra sound cues for distance to the opponent, attack height (high, mid, low, cross-up), vitality and gauge levels. Each has its own volume slider. Built with blind players from ePARA **[Reported, CIPT/Automaton]**.
- **The Last of Us Part II**: audio and vibration cues for incoming melee attacks, being aimed at, and landing hits **[Reported, PlayStation Blog]**.
- **Mortal Kombat 1**: preset groups of extra audio cues with per-cue volume; audio-described fatalities **[Reported]**.

Details are in [[Accessibility in Fighting and Action Games]].

### Mapping to a 3D Roblox brawler

1. **Spatialise every opponent wind-up** with a 3D source (a `Sound` parented to the attacker's root part, or an `AudioEmitter` on the character with the Audio API; see [[Combat Audio in Roblox - Sound vs Audio API]]). Panning gives direction for free.
2. **Off-screen boost.** When an attack targets *you* and the attacker is outside the viewport (`Camera:WorldToViewportPoint` returns `onScreen = false`) or behind you, also play a short 2D **direction sting** (left / right / behind variants) at tier-1 priority. The server already tells your client that the attack started, so this adds no new information.
3. **Distance cue (optional, duel mode):** an SF6-style tick whose rate rises as your lock-on target gets closer. It's useful for blind and low-vision players and harmless for everyone else. Off by default, in an "Audio cues" group.
4. **Height cue (optional):** low sweeps vs overheads get a pitch-shifted variant of the same family. Only matters if your game has high/low mix-ups.
5. **Telegraph lead ≥ 0.5 s** so a learned sound can be reacted to **[LihFolk]**. If a move is faster than that, its visual is the only real tell and it should be parry-able, not unblockable.

## 3. Visual cues for audio

### 3.1 Captions and subtitles

XAG 104 and GAG rules translated to combat **[XAG, GAG]**:

| Rule | Value for us |
|---|---|
| Subtitles for speech | All voiced ult lines and NPC/boss dialogue, with **speaker name** on change of speaker |
| Captions for sounds | Only sounds that change what you'd do: unblockables, grabs, off-screen attacks, boss roars, ult start nearby, combat-tag start/end |
| Direction | `<` / `>` arrows or "behind", like Minecraft and Far Cry in XAG 104 |
| Lines | ≤ 2 on screen (3 in exceptional cases), ≤ ~40 characters per line |
| Size | Default at or above body text; scalable to **200%**; respects `PreferredTextSize` |
| Background | Plate with player-adjustable opacity 0–100% (multiply by `GuiService.PreferredTransparency`) |
| Toggles | Speech subtitles, sound captions and callout captions **independently** (XAG 104, Outer Worlds example) |
| Default | Subtitles on (or asked on first launch) so the first ult cinematic is readable |
| Preview | Show a sample caption in the settings menu |
| Position | Bottom centre, above the touch cluster and the HUD vitals; never over the fighters |

**Callout captions in combat**: merge repeats ("[Parried] ×3"), and drop a caption that would expire before it can be read, rather than queueing stale information. A combat caption older than ~1 s is wrong information **[Rule of thumb]**. Reading time for normal captions: about 0.5 s + 0.06 s per character, clamped to 1.5–7 s **[LihFolk]**; combat sound captions use the short end (1.0–1.5 s).

### 3.2 Sound direction indicator (Fortnite-style)

Fortnite's **Visualize Sound Effects** draws a ring at the screen centre whose markers point toward nearby gunshots, footsteps, chests, vehicles and similar sounds **[Reported, Epic help + guides]**. Guides frame it as a big help for players without headphones, and it also gives a competitive edge, which is the fairness risk.

Our version:
- A ring (radius ~18% of the short screen side) around the crosshair or character, with up to **6 arcs**. Arc **shape** encodes the class (sharp chevron = attack on you, dot = footsteps, wide arc = ultimate/explosion), and **size** encodes loudness. Colour is a bonus only ([[Colour-blind Safe Combat]]).
- **Only sounds the player could hear:** within the sound's own `RollOffMaxDistance`, attenuated by the same occlusion if you use any, and never sounds the server didn't already replicate to this client.
- **Others' footsteps: off by default in ranked**, or equalised so everyone gets it (one global option for all players is fairer than an opt-in advantage). Attack-on-you arcs are always allowed: they answer "where is the hit coming from", which hearing players already know.
- Under reduced motion, arcs fade in and out without sliding.

## 4. Strict Luau sketch: direction helper, off-screen sting and indicator

> [!warning] Untested sketch
> Written against documented APIs (`Camera:WorldToViewportPoint`, `CFrame:PointToObjectSpace`, `GuiObject.Rotation`, `TweenService`, `GuiService.ReducedMotionEnabled`). Not run in Studio. Wire `onIncomingAttack` to your existing attack-start event; it must not need any new remote.

```lua
--!strict
-- CueRedundancy (client): direction words, an off-screen sting and an edge indicator.
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local GuiService = game:GetService("GuiService")
local Workspace = game:GetService("Workspace")

export type Direction = "ahead" | "left" | "right" | "behind"
export type CueSettings = {
	stingEnabled: boolean,
	indicatorEnabled: boolean,
	captionsEnabled: boolean,
}

local CueRedundancy = {}

local settings: CueSettings = { stingEnabled = true, indicatorEnabled = true, captionsEnabled = false }
local stings: { [Direction]: Sound } = {} -- 2D sounds under SoundService, filled in mount()
local indicator: ImageLabel? = nil -- a chevron centred on screen, AnchorPoint (0.5, 0.5)
local captionSink: ((text: string, priority: number) -> ())? = nil

-- Angle 0 = straight ahead, +90 = right (camera space, flattened).
local function angleTo(worldPos: Vector3): (number?, number)
	local camera = Workspace.CurrentCamera
	if not camera then
		return nil, 0
	end
	local rel = camera.CFrame:PointToObjectSpace(worldPos)
	local flat = Vector3.new(rel.X, 0, rel.Z)
	if flat.Magnitude < 3 then
		return nil, flat.Magnitude
	end
	return math.deg(math.atan2(rel.X, -rel.Z)), flat.Magnitude
end

function CueRedundancy.direction(worldPos: Vector3): Direction?
	local angle = angleTo(worldPos)
	if angle == nil then
		return nil
	end
	local a = math.abs(angle)
	if a <= 35 then
		return "ahead"
	elseif a >= 145 then
		return "behind"
	end
	return if angle > 0 then "right" else "left"
end

local function isOnScreen(worldPos: Vector3): boolean
	local camera = Workspace.CurrentCamera
	if not camera then
		return false
	end
	local _, onScreen = camera:WorldToViewportPoint(worldPos)
	return onScreen
end

local function flashIndicator(angle: number)
	local img = indicator
	if not img then
		return
	end
	img.Rotation = angle -- chevron art points up = ahead
	local radius = 0.36 -- fraction of the screen; keep it outside the centre third
	local rad = math.rad(angle)
	img.Position = UDim2.fromScale(0.5 + math.sin(rad) * radius * 0.5, 0.5 - math.cos(rad) * radius)
	img.ImageTransparency = 0
	local info = TweenInfo.new(if GuiService.ReducedMotionEnabled then 0.25 else 0.45)
	TweenService:Create(img, info, { ImageTransparency = 1 }):Play() -- fade only, no slide
end

-- Call when the server says an attack targeting the local player has started.
function CueRedundancy.onIncomingAttack(attackerRoot: BasePart, isUnblockable: boolean)
	local pos = attackerRoot.Position
	local dir = CueRedundancy.direction(pos)
	local offScreen = not isOnScreen(pos)
	if offScreen and dir and dir ~= "ahead" then
		if settings.stingEnabled then
			local s = stings[dir]
			if s then
				SoundService:PlayLocalSound(s)
			end
		end
		if settings.indicatorEnabled then
			local angle = angleTo(pos)
			if angle then
				flashIndicator(angle)
			end
		end
	end
	if settings.captionsEnabled and captionSink and (isUnblockable or offScreen) then
		local label = if isUnblockable then "Unblockable" else "Attack"
		local suffix = if dir and dir ~= "ahead" then `, {dir}` else ""
		captionSink(`[{label}{suffix}]`, if isUnblockable then 10 else 8)
	end
end

function CueRedundancy.configure(newSettings: CueSettings)
	settings = table.clone(newSettings)
end

function CueRedundancy.mount(stingSounds: { [Direction]: Sound }, chevron: ImageLabel, sink: (string, number) -> ())
	stings = stingSounds
	indicator = chevron
	captionSink = sink
	chevron.ImageTransparency = 1
end

return CueRedundancy
```

Notes:
- `SoundService:PlayLocalSound` plays a 2D sound only on this client, which is what a direction sting should be. Keep each sting under ~0.25 s and put it in the Defensive bus so it's never ducked ([[Combat Mix and Priority]]).
- The ellipse maths (`radius * 0.5` on X) is a starting point for 16:9. Use the viewport aspect ratio in production.
- Captions use the queue from LihFolk "Captions and Audio Accessibility" (priority, merge, max 3 lines).

## 5. Fairness and anti-exploit

- **The client already knows everything shown here.** An attack-start event reaches the client either way; the indicator and caption only re-present it. Never send extra data (attacker position through walls, hidden cooldowns) just for an accessibility feature.
- **Auto-parry cheats read the same events** ([[Deepwoken Combat Audio and UI Cues]], [[Anti-Exploit for Combat]]). Redundancy doesn't make that worse, but it's another reason the *server* validates parry timing.
- **Visualiser range = audible range.** Clamp to the sound's roll-off distance and to replicated, streamed-in characters only.
- **One setting for everyone** where an option is an advantage (footstep radar in ranked). Accessibility options must not become a must-enable meta that hearing players feel forced into, so cap what the radar shows rather than banning it.

## Common mistakes

- Unblockable signalled only by a red tint, or only by a sound.
- Each kit inventing its own unblockable sound, so nobody can learn "the" danger sound.
- Captioning every hit and whoosh, so the caption lane becomes noise and hides the one unblockable warning.
- Captions that queue: a "[Grab, left]" caption appearing 2 s late is worse than none.
- A footstep radar that shows players beyond earshot or through walls.
- Haptics as the only second channel (keyboard and many phones have none).
- Paid kill sounds or announcer packs masking parry and telegraph sounds.

## Checklist

- [ ] Cue matrix filled for every move: ≥ 2 channels for every "answer" cue, haptics extra.
- [ ] One sound family per answer, shared across kits; unblockable sting unique.
- [ ] Off-screen attacks on you: 3D sound + direction sting + edge indicator.
- [ ] Captions: speech, sound and callouts toggled separately; ≤ 2 lines; 200% scale; adjustable plate; preview in settings.
- [ ] Sound radar limited to audible range; ranked behaviour decided and equal for all.
- [ ] Silence test passed (sound off, every danger readable) and blind test passed (eyes closed, every outcome named) ([[Combat Mix and Priority]] section 7).

## Sources

- Microsoft, XAG 103 Additional channels for visual and audio cues (multi-sensory rule, Killer Instinct panning, Grounded direction halo, haptics never alone): https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/103
- Microsoft, XAG 104 Subtitles and captions (speaker names, directional arrows, independent toggles, ≤ 40 characters, ≤ 2 lines, 200% scaling, background opacity 0–100%, preview, on by default): https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/104
- Game Accessibility Guidelines, full list ("Ensure no essential information is conveyed by sounds alone", "Provide captions or visuals for significant background sounds", "Use distinct sound / music design for all objects and events"): https://gameaccessibilityguidelines.com/full-list/
- Epic Games help, Visualize Sound Effects: https://www.epicgames.com/help/fortnite-battle-royale-c-202300000001636/a202300000009892 ; Charlie Intel guide: https://charlieintel.com/fortnite/fortnite-how-to-turn-on-visualize-sound-effects-setting-231210
- Can I Play That?, SF6 takes the fight to blind accessibility: https://caniplaythat.com/?p=11891
- PlayStation Blog, The Last of Us Part II accessibility features detailed: https://blog.playstation.com/2020/06/09/the-last-of-us-part-ii-accessibility-features-detailed
- Roblox docs, Accessibility guidelines (sound non-reliance, separate volume groups): https://create.roblox.com/docs/production/publishing/accessibility ; Camera (WorldToViewportPoint): https://create.roblox.com/docs/reference/engine/classes/Camera
- LihFolk Vault V2: "Captions and Audio Accessibility" (caption kinds, timing formula, direction words, caption queue)

Related: [[Combat Mix and Priority]] · [[Combat Sound Design]] · [[Deepwoken Combat Audio and UI Cues]] · [[Boss Telegraphs and Fairness]] · [[Haptics and Rumble]] · [[Colour-blind Safe Combat]] · [[Game Feel MOC]]
