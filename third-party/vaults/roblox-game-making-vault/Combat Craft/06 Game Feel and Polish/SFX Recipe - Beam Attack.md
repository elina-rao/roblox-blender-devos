---
tags: [audio, sfx, recipe, beam, loop, hold, skill, telegraph, combat, roblox, luau]
source_confidence: medium-low (loop structure follows the charge-up recipe and the LihFolk loop-layering note; timing from the Forge beam recipe; search terms, processing values, bank numbers and the Luau sketch are rule of thumb and untested; nothing auditioned)
updated: 2026-11-05
---
# SFX Recipe - Beam Attack

> [!tldr]
> - Four files plus one runtime layer: a **beam start** one-shot (ignite crack and whoomp), a **hold loop built from two separate layers** (low **roar** + high **crackle**) that follows the caster, an **impact loop** that sits on the beam's end point (the sizzle where it hits the wall or the target), and a **beam end** one-shot (power-down whoosh and fizzle). The shared sub plays on the start only.
> - The hold loop is **information**: everyone should hear how long the beam has been firing and where it is hitting. It is never pitch-jittered. Intensity comes from layers, not from randomness.
> - Keep the loop layers as **separate players**. In a crowd the crackle can be dropped without losing the roar (LihFolk field note). Loops are loudness-normalised (about −20 LUFS) and one-shots peak-normalised (−1 dBFS).
> - The impact loop needs an emitter that **moves with the visual end point**. The sketch below keeps its own attachment on Terrain and moves it each frame from the same client raycast that `BeamFx` uses.
> - Pairs with [[Forge Recipe - Beam Attack]]: start at f0 (`Beam` marker, muzzle flash), loops in at f3 (beams open), end one-shot at the fade (f3 + 0.9H), loops out over 120 ms, smoke tail under the end file.

Labels and shared defaults: [[SFX Recipe Book]].

## Spec card
| | Start | Hold loop (roar + crackle) | Impact loop | End |
|---|---|---|---|---|
| Role | "Beam fired" | Telegraph: "it is still firing" | "It is hitting here" | "It stopped": safe to move in |
| Priority tier | 2 own (4) · 3 opponent (4) · 4 others (2) | 2 own (4) · 3 opponent (**4**) · 4 others (2) | 3 opponent and the player being hit (4) · 4 others (2) | 2 own (4) · 3 opponent (4) · 4 others (2) |
| Moment tier | T0 (ultimate beams follow T4 rules) | — | — | T0 |
| Length | 300 to 500 ms | 2 to 3 s seamless | 1.5 to 2 s seamless | 0.5 to 0.9 s |
| Files | `mv_beam_start_01…02` | `mv_beam_roar_loop_01`, `mv_beam_crackle_loop_01` | `mv_beam_impact_loop_01` | `mv_beam_end_01…02` |

## Layers
| Layer | What it is | Band | Length | Level |
|---|---|---|---|---|
| Start transient | Air crack or electric snap | 2 to 8 kHz | 15 to 30 ms | 0 dB |
| Start body | Big whoomp / ignition burst, a gas burner lighting pitched down | 100 Hz to 3 kHz | 150 to 300 ms | −2 dB |
| Start tail | Short air rush that leads into the loop (no hard ending) | 300 Hz to 6 kHz | 150 to 250 ms | −6 dB |
| Sub (start only) | The shared sub (`sh_sub_*`), runtime layer | 30 to 80 Hz | 150 to 300 ms | −3 to −6 dBFS |
| Roar (loop) | Steady heavy flow: jet engine, flamethrower, waterfall or a hard wind roar, low-passed | 60 Hz to 2 kHz | 2 to 3 s loop | −20 LUFS |
| Crackle (loop) | Element texture: electric crackle, static sizzle; void uses a granular hiss with reversed shimmer | 2 to 8 kHz | same loop length, different from the roar so the seams don't line up | −22 LUFS |
| Impact (loop) | Grinding sizzle and rumble: welding arc, steam vent, frying, rock grind under it | 200 Hz to 6 kHz | 1.5 to 2 s loop | −22 LUFS |
| End | A falling whoosh (pitched down 2 to 4 st), an air puff and a crackle fizzle that thins out | 150 Hz to 6 kHz | 0.5 to 0.9 s | −1 dBFS peak |
| Sweetener | Element sweetener on the start and end only ([[Hit Sound Layering Recipes]]), never in the loop | | | runtime |

**Free source search terms**
| Layer | Freesound (CC0 filter) | Sonniss GDC bundles | Kenney (CC0) |
|---|---|---|---|
| Start | `energy blast`, `fire ignite whoosh`, `gas burner ignite`, `electric snap` | `MAGIC BLAST`, `IGNITE`, `ENERGY BURST` **[Unverified naming]** | Sci-fi Sounds (laser and blast) **[Unverified]** |
| Roar | `jet engine loop`, `flamethrower loop`, `waterfall loop`, `wind roar loop` | `JET`, `FLAMETHROWER`, `ROAR LOOP`, `WIND HEAVY` | none |
| Crackle | `electric crackle loop`, `static loop`, `sizzle loop`, `tesla coil` | `ELECTRIC ARC`, `CRACKLE`, `STATIC` | Sci-fi Sounds (hums) **[Unverified]** |
| Impact | `welding arc`, `steam vent loop`, `frying sizzle`, `grinder loop` | `WELDING`, `STEAM`, `GRIND` | none |
| End | `power down`, `whoosh down`, `fizzle out`, `air release` | `POWER DOWN`, `WHOOSH`, `DEFLATE` | none |

## Processing chain
| Step | Value | Audacity **[Unverified]** | Reaper **[Unverified]** |
|---|---|---|---|
| Loop cut | 2 to 3 s (roar) and 1.5 to 2 s (impact) with no obvious events; cut at zero crossings | Z (zero crossings) | Snap to zero crossing |
| Seamless loop | Copy the head, 80 to 150 ms equal-power crossfade into the tail, then trim | Crossfade Clips | Item crossfade + glue |
| Roar EQ | Low-pass 2 kHz; high-pass 50 Hz; cut 300 Hz −3 dB so the crackle and hits sit on top | Filters | ReaEQ |
| Crackle EQ | High-pass 1.5 kHz; −3 dB at 4 kHz (fatigue on a 1 to 3 s hold) | Filters | ReaEQ |
| Impact EQ | High-pass 150 Hz; low-pass 6 kHz | Filters | ReaEQ |
| Compression | Roar 3:1, attack 30 ms, to keep the hold even | Compressor | ReaComp |
| Saturation | Light on the roar for phone speakers | Soft Clipping | JS: Saturation 15 % |
| Reverb | Dry (3D adds the space) | — | — |
| Loop loudness | −20 LUFS (roar), −22 LUFS (crackle, impact); peak under −3 dBFS | Loudness Normalization | Normalize to LUFS |
| Start and end | Transient on the first sample (start), 0.5 to 1 ms fade in; end with a 30 ms rise and a 150 to 250 ms fade out; peak −1 dBFS | Fade In/Out, Normalize | Item fades, Normalize peak |
| Export | Mono 48 kHz; loop each loop for a minute to check the seam | Export | Render |

## Variations
- Hold loops: 1 take per layer, **no jitter**. A fixed `PlaybackSpeed` 1.0, with no ramp: a beam is at full power from f3, which is different from a charge. Under a long hold (over 2 s), the crackle may breathe ±1.5 dB on a slow 0.5 Hz LFO in code. That movement is deterministic.
- Impact loop: 1 take, no jitter. Its volume follows the end point's distance from the listener through the emitter's attenuation, not code.
- Start and end: 2 takes each, 0.97 to 1.03, ±1 dB.

## Sync (60 fps; f0 = `Beam` marker; hold H = 72 f by default)
| Frame | VFX ([[Forge Recipe - Beam Attack]]) | Sound |
|---|---|---|
| f0–f2 | muzzle flash | start transient on the first sample, plus the sub |
| f0 → f3 | muzzle glow begins | start body and tail; its rush leads into the loop |
| f3 | beams open (Out Expo) | roar and crackle start, faded in over 50 ms (the start's tail covers the join) |
| f3 → f3+H | hold, End follows the raycast, hit sparks stream | roar + crackle on the caster; impact loop on the end point |
| f3 + 0.9H (≈ f68) | beams start to fade (Transparency_Scale, In Expo) | end one-shot starts; all loops fade out over 120 ms |
| f3+H → +36 | smoke tail clears | end file's fizzle runs under it |
Cut short (`BeamEnd`, stun, death): loops fade over 80 to 120 ms (never hard-cut, never left running), and the end file plays at 0.7× because "the beam stopped" is still useful to the opponent. A beam that never started (cast rejected) plays nothing beyond the start.

## Roblox playback
- **State events** from the reliable `VfxState` remote: `BeamStart` (character, hold) and `BeamEnd` (character), as in [[Forge Recipe Book]]. A lost stop must not leave a loop running, so the client also stops on death, on stun, and at `hold + 0.5 s` as a timeout.
- **Caster:** roar and crackle 2D on the Combat bus; the impact loop 3D at the end point (it tells you where you are hitting). **Others:** roar and crackle spatial, following the caster's HumanoidRootPart, with ability roll-off 10–15 / 150–250 studs; impact loop spatial at the end point. The player being hit hears the impact loop at priority 4.
- Start and end: one-shot banks through `CombatAudio` (2D own, `@3d` / `@far` others; `@far` drops the sub).
- Voice budget: each live beam costs 3 loop voices plus one-shots. In a crowded server, drop the crackle for beams more than 60 studs away; roar and impact stay.

```lua
--!strict
-- BeamLoopAudio (UNTESTED sketch). Roar + crackle follow the caster; impact follows the beam end.
-- Assumes the CombatAudio bus graph from "Combat Audio in Roblox - Sound vs Audio API",
-- the same as ChargeLoopAudio in "SFX Recipe - Charge-up Loop and Release".
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")
local CombatAudio = require(ReplicatedStorage.Client.CombatAudio)

export type BeamHandle = { stop: () -> () }

local FADE_OUT = 0.12

local function spatialLayer(asset: string, parent: Instance, volume: number): (AudioPlayer, { Instance })
	local player = Instance.new("AudioPlayer")
	player.Asset = asset
	player.Looping = true
	player.Volume = 0
	local emitter = Instance.new("AudioEmitter")
	emitter.AudioInteractionGroup = "Combat"
	emitter:SetDistanceAttenuation({ [0] = 1, [15] = 1, [80] = 0.4, [250] = 0 })
	emitter.Parent = parent
	local wire = Instance.new("Wire")
	wire.SourceInstance = player
	wire.TargetInstance = emitter
	wire.Parent = player
	player.Parent = parent
	player:Play()
	TweenService:Create(player, TweenInfo.new(0.05), { Volume = volume }):Play()
	return player, { player, emitter }
end

local function flatLayer(asset: string, volume: number): (AudioPlayer, { Instance })
	local bus = CombatAudio.bus("Combat")
	local player = Instance.new("AudioPlayer")
	player.Asset = asset
	player.Looping = true
	player.Volume = 0
	local wire = Instance.new("Wire")
	wire.SourceInstance = player
	wire.TargetInstance = bus
	wire.Parent = player
	player.Parent = bus
	player:Play()
	TweenService:Create(player, TweenInfo.new(0.05), { Volume = volume }):Play()
	return player, { player }
end

local BeamLoopAudio = {}

-- ids: { roar, crackle, impact }. root: nil for your own beam (2D roar and crackle).
-- getEnd: returns the current visual end point (BeamFx's raycast result), or nil when gone.
function BeamLoopAudio.start(
	ids: { roar: string, crackle: string, impact: string },
	root: BasePart?,
	getEnd: () -> Vector3?
): BeamHandle
	local players: { AudioPlayer } = {}
	local owned: { Instance } = {}
	local function add(p: AudioPlayer, insts: { Instance })
		table.insert(players, p)
		for _, inst in insts do
			table.insert(owned, inst)
		end
	end

	if root then
		add(spatialLayer(ids.roar, root, 0.8))
		add(spatialLayer(ids.crackle, root, 0.6))
	else
		add(flatLayer(ids.roar, 0.8))
		add(flatLayer(ids.crackle, 0.6))
	end

	-- Impact: our own attachment on Terrain, moved every frame. We don't parent to the Forge
	-- clone's End attachment, because ForgeFx destroys the clone and would cut the sound dead.
	local anchor = Instance.new("Attachment")
	anchor.Parent = Workspace.Terrain
	table.insert(owned, anchor)
	add(spatialLayer(ids.impact, anchor, 0.7))

	local conn = RunService.RenderStepped:Connect(function()
		local p = getEnd()
		if p then
			anchor.WorldPosition = p
		end
	end)

	local stopped = false
	return {
		stop = function()
			if stopped then
				return
			end
			stopped = true
			conn:Disconnect()
			for _, p in players do
				TweenService:Create(p, TweenInfo.new(FADE_OUT), { Volume = 0 }):Play()
			end
			task.delay(FADE_OUT + 0.05, function()
				for _, inst in owned do
					inst:Destroy()
				end
			end)
		end,
	}
end

return BeamLoopAudio
```
Notes: `Ended` does not fire for looping players, so the handle owns cleanup. To wire it in, have `BeamFx.play` expose the end position it already computes (`endAttachment.WorldPosition`) through `getEnd`, and call `handle.stop()` from the same stop path as the visual, plus the death, stun and timeout checks. Pool the players if you hear a start click ([[Combat Audio in Roblox - Sound vs Audio API]]).

## Common mistakes
- One baked loop with roar, crackle and impact mixed together, so nothing can be dropped in a crowd and the impact sits at the caster instead of the wall.
- A pitch or volume ramp copied from the charge loop. A beam is at full power from the first frame of the hold.
- The impact emitter parented to the Forge clone, which cuts the sound the moment `ForgeFx` destroys it.
- The sub repeated inside the loop. That is fatigue and a phone-speaker rattle for 1 to 3 seconds.
- No end sound on an interrupt, so the opponent can't hear that the beam is gone.
- Loop seams lined up between roar and crackle, so the click is twice as loud. Use different loop lengths.

## Checklist
- [ ] Start, roar loop, crackle loop, impact loop and end as separate files.
- [ ] Loops seamless (checked for a minute); roar −20 LUFS, crackle and impact −22 LUFS.
- [ ] No jitter on loops; start and end 2 takes each.
- [ ] Impact loop follows the client's visual end point; the server's damage raycast is separate.
- [ ] Stop on `BeamEnd`, death, stun and timeout; 80 to 120 ms fade; end file at 0.7× on interrupts.
- [ ] Synced against `Beam_Attack` by frame-stepping a recording (start f0, loops f3, end at the fade).
- [ ] Opponent hears the loop at priority 4 within 150 to 250 studs.

## Sources
- Vault: [[Forge Recipe - Beam Attack]] (timing beats, hold H, `BeamStart`/`BeamEnd`), [[SFX Recipe - Charge-up Loop and Release]] (loop handle pattern), [[Hit Sound Layering Recipes]], [[Beam Attacks and Explosions]], [[Editing and Mastering Combat SFX]] (LUFS for loops), [[Combat Audio in Roblox - Sound vs Audio API]] (`Ended` and looping, pooling), [[Combat Mix and Priority]].
- Roblox docs, AudioEmitter (`SetDistanceAttenuation`): https://create.roblox.com/docs/reference/engine/classes/AudioEmitter
- Roblox docs, audio objects (Audio API overview): https://create.roblox.com/docs/audio/objects
- LihFolk Vault V2: "Sound Design Pitfalls - Reused Ids Onsets and Layered Loops" (layer loops so you can drop one layer).

Related: [[SFX Recipe Book]] · [[SFX Recipe - Charge-up Loop and Release]] · [[Forge Recipe Book]] · [[Game Feel MOC]]
