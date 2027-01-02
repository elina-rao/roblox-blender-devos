---
tags: [game-feel, low-health, heartbeat, vignette, desaturation, music, clutch, comeback, accessibility, roblox, pvp]
source_confidence: medium-low (Roblox APIs from the docs via the read-only LihFolk vault; Tekken, SF6 and Plants vs. Zombies Heroes examples from wikis and Game Developer coverage; heartbeat complaints from a Battlefield 2042 forum thread; thresholds and timings are rule of thumb)
updated: 2026-11-05
---
# Low HP and Clutch Feedback

> [!tldr]
> - Low HP is a **level, not a pulse**: one persistent 0-to-1 value drives the vignette, desaturation, heartbeat and music filter together. Hits stay pulses on top ([[Screen Effects]]).
> - Enter at about **25% HP**, leave at about **35%** (hysteresis), so the effect does not flicker on every heal tick. Tekken's Rage sits near 20 to 25%, SF6 unlocks Critical Arts at 25%, and the LihFolk reference uses 30%.
> - Low-HP feedback is **for the hurt player**. It must **narrow attention, not blind**: edge vignette and mild desaturation (Saturation about −0.3 to −0.5 at full level), never a darkened centre, never over the parry cues. The opponent only learns what the health bar already shows, unless low HP is a mechanic both see (Tekken Rage aura).
> - Audio: a **muffled music and ambience bus** (low-pass) plus a quiet heartbeat that speeds up as HP falls. Combat cues stay unfiltered. Heartbeats make some players queasy (Battlefield 2042 players asked for a toggle), so ship one.
> - **Clutch and comeback** are detected on the server (won under 10 to 15% HP, won while outnumbered, swung a big HP deficit) and paid **after** the exchange, never by taking the camera mid-fight. The reward: the filter lifts with a swell, a "CLUTCH" tag in the result and kill feed, and a promoted KO preset ([[KO and Finishing Blow Presentation]]).

Revised 2026-11-05: the visual pulse is capped at ≤ 1 Hz and decoupled from the heartbeat; the heartbeat sound keeps 70 → 120 bpm (layer table, sketch and checklist), per [[Feel Preset Library]] conflict 9.

Labels: **[Docs]** · **[Wiki]** · **[Press]** · **[LihFolk]** · **[Rule of thumb]**.

## 1. What low-HP feedback is for

| Job | For whom | Danger if overdone |
|---|---|---|
| "You are close to dying, play safe" | The hurt player | Panic, tunnel vision, can't read attacks |
| Raise tension and stakes | Both duelists, spectators | Fatigue if a fight sits at low HP for a long time |
| Set up a comeback story | Everyone watching | A comeback mechanic that feels unfair to the leader |

Reference points:
- **Tekken 7/8 Rage** **[Wiki]**: once per round, around 20 to 25% HP the character gets a red aura and a flashing bar, deals more damage, and can spend it on a Rage Art or Rage Drive (which ends the state). Here low HP is a **mechanic**, so the opponent sees it too.
- **SF6 Critical Arts** **[Press]**: the level-3 super upgrades to a Critical Art at 25% HP or lower. The low-HP state is advertised by the threat, not by screen filters.
- **Plants vs. Zombies Heroes** **[Game Developer, GDC 2017 coverage]**: a Wwise parameter tied to relative health shifted the music up a whole step when you were 5 points ahead and two steps when 10 ahead. Music can follow who is winning, not only your own HP.
- **Roblox community** **[DevForum]**: common recipes are a ColorCorrection desaturate toward greyscale under about 30%, a blur, a slow heartbeat, and a GUI vignette. Blur is the part to drop in PvP; it reads as lag and hides tells.
- **Player pushback** **[Forum]**: a Battlefield 2042 player asked for the low-health heartbeat to be toggleable because it made them queasy. Titan Quest used a single clang warning instead, which a Grim Dawn forum poster preferred for cutting through combat.

## 2. The low-HP layer stack

`level` = 0 above the enter threshold, rising to 1 at about 5% HP, smoothed over 0.3 to 0.5 s.

| Layer | Implementation | At level 1 | Rule |
|---|---|---|---|
| Edge vignette | `ImageLabel` with an authored radial-gradient texture on a `ScreenGui` with `IgnoreGuiInset = true`. There is no vignette post effect in the API **[LihFolk, Docs]** | Red-black edge, `ImageTransparency` about 0.35 | Edges only; test that mobile buttons stay readable |
| Visual pulse | The vignette's transparency dips on a slow pulse, decoupled from the heartbeat sound | ≤ 1 Hz (about 0.6 → 1.0 Hz as level rises) | Photosensitivity cap ([[Photosensitivity and Motion Settings]]); steady (no pulse) with reduced motion |
| Desaturation | `ColorCorrectionEffect.Saturation` on the client, owned by one module | −0.3 to −0.5 | Never fully grey: element colours and telegraph glyphs must survive |
| Red tint | `TintColor` slightly warm | Very light | Pair red with a non-colour cue for colour-blind players **[LihFolk]** |
| Music/ambience muffle | `AudioFilter` (low-pass `FilterType`) on the music and ambience fader; tween `Frequency` from about 20 kHz down to 800 to 1500 Hz | Muffled bed | Never on the combat or defensive buses ([[Combat Mix and Priority]]) |
| Heartbeat sound | 2D loop, volume and `PlaybackSpeed` follow level | Quiet, under combat SFX; tempo 70 → 120 bpm as level rises | Own toggle; off by default for "reduced effects" players |
| Breath / tinnitus | Optional one-shot when you enter | One-shot | Not a loop |
| HUD | Health bar edge pulses, number turns warning colour | Pulse | Shape or icon change too, not colour alone ([[Health and Posture Bars - Implementation]]) |

What the **opponent** sees by default: only your health bar ([[Combat HUD Design]]). If you add a visible low-HP state to the opponent (aura, breathing pose), make it a mechanic both players can act on, as Tekken does, or it is just a free "go in for the kill" signal.

## 3. Thresholds and hysteresis

| Parameter | Start value | Why |
|---|---|---|
| Enter | 25% HP | Matches the genre (Tekken ~20 to 25%, SF6 25%) |
| Exit | 35% HP | Gap stops flicker on regen ticks and small heals |
| Full intensity | 5% HP | Leaves room for the effect to grow |
| Fade in / out | 0.4 s in, 1.0 s out | The LihFolk reference fades out over 1 s on heal |
| On death, knock or respawn | Reset to 0 immediately | A stuck red screen after respawn is the classic bug **[LihFolk]** |

Use the replicated health value (or your own health attribute) on the client; it is the hurt player's own state, so it needs no remote. Clear it on `Humanoid.Died`, on knock, and when the character is removed.

## 4. Clutch and comeback

Define them on the server, at the end of an exchange or a fight, from data it already has ([[Combat Tagging and Combat Logging]], the damage ledger):

| Moment | Server rule (starting point) | Reward |
|---|---|---|
| **Clutch save** | You were under 15% HP for at least 3 s and then left low HP without dying (healed, opponent fled, or you knocked them) | T3 self-only: filter lifts with a swell, small "CLUTCH" tag after combat ends |
| **Clutch KO** | You knock or kill while under 10% HP, or while tagged by 2+ enemies | Promote the KO one tier (T3 → T4) |
| **Comeback** | You win a duel after trailing by 50%+ of max HP at any point | "COMEBACK" in the result screen and kill feed |
| **Reversal** | A perfect parry or guard break while under 15% HP | Promote the moment's sound (add a sting), not its camera |

Rules:
- **Pay after, not during.** Mid-fight camera or slow-mo for a "clutch" would cost the player the very fight they are clutching. The swell and tag come when the threat ends.
- **Comeback mechanics stall, they don't win** ([[Team Fights and Outnumbered Combat]]). If you add a Rage-like buff, keep it small and visible to both players. Feedback can celebrate a comeback without the system handing one out.
- **No fake clutch.** Don't trigger clutch feedback when the player was never really in danger (an opponent who disconnected or fled at full HP).
- **Spectators love it.** Send clutch tags to spectators and the kill feed; they are the audience for comeback stories.

## 5. Roblox sketch: one low-HP level

> [!warning] Untested sketch
> Strict Luau against documented APIs (`Humanoid.HealthChanged`, `ColorCorrectionEffect`, `ImageLabel`, `AudioFilter.Frequency`, `GuiService.ReducedMotionEnabled`, `RunService.PreRender`). Not run in Studio. It must be the only writer of these properties; if a shared screen-effects owner exists, feed `level` into it instead ([[Screen Effects]]).

```lua
--!strict
-- LowHpLayer (client). Drives vignette, desaturation, heartbeat and music muffle from one level.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local ENTER, EXIT, FULL = 0.25, 0.35, 0.05
local RISE, FALL = 1 / 0.4, 1 / 1.0 -- level units per second

export type Deps = {
	vignette: ImageLabel, -- authored radial texture, ScreenGui IgnoreGuiInset = true
	musicFilter: AudioFilter?, -- low-pass FilterType set in Studio, wired on the music fader
	heartbeat: AudioPlayer?, -- looping heartbeat, routed to the UI/2D bus
	heartbeatEnabled: () -> boolean, -- player setting
}

local LowHpLayer = {}

function LowHpLayer.start(deps: Deps): () -> ()
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "LowHpCC"
	local camera = Workspace.CurrentCamera
	cc.Parent = camera

	local target = 0 -- desired level from health
	local level = 0 -- smoothed level actually shown
	local active = false
	local beatPhase = 0
	local conns: { RBXScriptConnection } = {}

	local function onHealth(humanoid: Humanoid)
		local max = humanoid.MaxHealth
		local frac = if max > 0 then humanoid.Health / max else 1
		if humanoid.Health <= 0 then
			active = false
		elseif not active and frac <= ENTER then
			active = true
		elseif active and frac >= EXIT then
			active = false
		end
		target = if active then math.clamp((ENTER - frac) / (ENTER - FULL), 0.15, 1) else 0
	end

	local function hookCharacter(character: Model)
		local humanoid = character:WaitForChild("Humanoid", 10)
		if not (humanoid and humanoid:IsA("Humanoid")) then
			return
		end
		target, level, active = 0, 0, false -- reset on respawn
		onHealth(humanoid)
		table.insert(conns, humanoid.HealthChanged:Connect(function()
			onHealth(humanoid)
		end))
		table.insert(conns, humanoid.Died:Connect(function()
			target, level, active = 0, 0, false
		end))
	end

	local player = Players.LocalPlayer
	if player.Character then
		task.spawn(hookCharacter, player.Character)
	end
	table.insert(conns, player.CharacterAdded:Connect(hookCharacter))

	table.insert(conns, RunService.PreRender:Connect(function(dt: number)
		local rate = if target > level then RISE else FALL
		level += math.clamp(target - level, -rate * dt, rate * dt)

		local reduced = GuiService.ReducedMotionEnabled
		-- Visual pulse <= 1 Hz (photosensitivity); the heartbeat SOUND keeps 70 -> 120 bpm below.
		local pulseHz = 0.6 + 0.4 * level
		beatPhase = (beatPhase + dt * pulseHz) % 1
		local pulse = if reduced then 0 else math.max(0, 1 - beatPhase * 4) * 0.15 * level

		deps.vignette.ImageTransparency = 1 - (0.65 * level + pulse)
		cc.Saturation = -0.45 * level
		cc.TintColor = Color3.new(1, 1 - 0.08 * level, 1 - 0.1 * level)

		if deps.musicFilter then
			-- 20 kHz (open) down to about 1.2 kHz at full level; exponential feels more even than linear
			deps.musicFilter.Frequency = 20000 * (1200 / 20000) ^ level
		end
		local hb = deps.heartbeat
		if hb then
			local want = level > 0.01 and deps.heartbeatEnabled()
			if want and not hb.IsPlaying then
				hb:Play()
			elseif not want and hb.IsPlaying then
				hb:Stop()
			end
			hb.Volume = 0.5 * level
			hb.PlaybackSpeed = (70 + 50 * level) / 70 -- loop authored at 70 bpm: 70 -> 120 bpm (pitch rises too; author two loops if that sounds wrong)
		end
	end))

	return function()
		for _, c in conns do
			c:Disconnect()
		end
		cc:Destroy()
		deps.vignette.ImageTransparency = 1
		if deps.musicFilter then
			deps.musicFilter.Frequency = 20000
		end
		if deps.heartbeat then
			deps.heartbeat:Stop()
		end
	end
end

return LowHpLayer
```

Notes: Deepwoken-style knocks set health to a floor rather than 0 in some designs; call your knock handler to reset `target` too. If `Workspace.CurrentCamera` is replaced on respawn, re-parent the effect (LihFolk note). Confirm `AudioFilter.Frequency` range and the `IsPlaying` property in Studio before relying on them.

## Common mistakes

- A low-HP effect that darkens the centre of the screen or blurs, hiding the next attack exactly when reading it matters most.
- Filtering the combat bus along with music, so parry and telegraph sounds go dull at low HP.
- No hysteresis: the vignette flashes on and off with every regen tick.
- Effect stays on after death, knock or respawn.
- A loud, constant heartbeat with no toggle.
- Showing the opponent a big "this player is weak" signal that is not a mechanic.
- Celebrating "clutch" mid-fight with camera moves or slow-mo.
- A comeback mechanic so strong that leading feels like a trap.

## Checklist

- [ ] One 0-to-1 level drives every low-HP layer; hits stay pulses.
- [ ] Enter 25% / exit 35% hysteresis, smoothed level.
- [ ] Edges only; desaturation capped; no blur in PvP.
- [ ] Music and ambience muffled; combat and defensive buses untouched.
- [ ] Heartbeat sound has its own toggle and keeps 70 → 120 bpm; the visual pulse stays ≤ 1 Hz and goes steady with reduced motion.
- [ ] Reset on death, knock and respawn.
- [ ] Clutch, clutch KO and comeback detected on the server; paid after the exchange.
- [ ] Opponent sees only the health bar unless low HP is a shared mechanic.

## Related

[[Special Moment Feedback Tiers]] · [[KO and Finishing Blow Presentation]] · [[Adaptive Combat Music]] · [[Combat Moment Event Bus]] · [[Screen Effects]] · [[Combat Mix and Priority]] · [[Health and Posture Bars - Implementation]] · [[Combat HUD Design]] · [[Team Fights and Outnumbered Combat]] · [[Combat Tagging and Combat Logging]] · [[Combat Controls Accessibility and Device Fairness]] · [[Game Feel MOC]]

## Sources

- Tekken Rage (fan wiki mirror): https://breezewiki.discard.no/tekken/wiki/Rage
- Street Fighter 6 (Critical Art at 25% HP): https://en.wikipedia.org/wiki/Street_Fighter_6
- Winifred Phillips, "Video game music systems at GDC 2017", Game Developer (PvZ Heroes health-linked pitch): https://gamedeveloper.com/audio/video-game-music-systems-at-gdc-2017-tools-and-tips-for-composers
- DevForum: "LowHealth effect" https://devforum.roblox.com/t/lowhealth-effect/1305692 and "Low Health Effects Feedback" https://devforum.roblox.com/t/★-low-health-effects-feedback-skeletal-frenzy/1977663
- EA forums, Battlefield 2042 heartbeat toggle request: https://forums.ea.com/discussions/battlefield-2042-general-discussion-en/please-make-the-new-heartbeat-sound-a-toggle/7096981
- Grim Dawn forum, low-health audible warning (Titan Quest clang): https://forums.crateentertainment.com/t/low-health-audible-warning/31431
- Roblox docs: ColorCorrectionEffect https://create.roblox.com/docs/reference/engine/classes/ColorCorrectionEffect, GuiService https://create.roblox.com/docs/reference/engine/classes/GuiService, audio objects https://create.roblox.com/docs/audio/objects
- LihFolk Vault V2: "Screen Damage Effects - Hit Flash, Low-Health Vignette and Blur" (level vs pulse, 30% threshold, 1 s fade, no VignetteEffect, reset on respawn), "The Audio API - Players Emitters Wires and Effects" (AudioFilter), "Comfort Toggles - Flashes Damage Numbers and Hit-Stop"
