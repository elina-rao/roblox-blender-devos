---
tags: [audio, sfx, recipe, charge, loop, release, telegraph, skill, combat, roblox, luau]
source_confidence: medium-low (loop layering from the LihFolk field note and the vault's mix rules; timing from the Forge charge recipe; search terms, processing values, bank numbers and the Luau sketch are rule of thumb and untested)
updated: 2026-11-05
---
# SFX Recipe - Charge-up Loop and Release

> [!tldr]
> - Three files: a short **charge start** (one-shot), a **seamless loop** built from two separate layers (low **bed** + high **whine**) that plays while the button is held, and a **release** one-shot. Plus a quiet **ready ping** at full charge.
> - The loop is a **telegraph**: the opponent must hear it rise. Raise intensity by adding the whine layer at level 2 and a deterministic pitch ramp, never by randomising it.
> - Keep the loop layers as **separate players** so the whine can be ducked or dropped without killing the bed (LihFolk field note). Loudness-normalise loops (about −20 LUFS), peak-normalise the one-shots (−1 dBFS).
> - The loop needs an emitter that **follows the character**, which the pooled one-shot player doesn't do; a small untested loop handle is below.
> - Pairs with [[Forge Recipe - Charge-up Aura]]: start + bed at f0 (`Charge_Loop`), whine at level 2 (f36), ping at full (f60), release on r0 with the 2-frame flash (`Charge_Release`).

Labels and shared defaults: [[SFX Recipe Book]].

## Spec card
| | Start + loop | Ready ping | Release |
|---|---|---|---|
| Role | Telegraph: "they are charging" | "Full charge" for the charger | The payoff |
| Priority tier | 2 own (4) · 3 opponent (**4**, it is their warning) · 4 others (2) | 2 own (4), charger only | 2 own (4) · 3 opponent (4) · 4 others (2) |
| Moment tier | — | — | T0 (ultimate charges follow T4 rules) |
| Length | start 200 to 400 ms; loop 1.5 to 3 s seamless | 150 to 300 ms | 0.5 to 1 s |
| Files | `mv_charge_start_01`, `mv_charge_bed_loop_01`, `mv_charge_whine_loop_01` | `mv_charge_ready_01` | `mv_charge_release_01…03` |

## Layers
| Layer | What it is | Band | Length | Level |
|---|---|---|---|---|
| Start (one-shot) | Inhale-like swell: reversed whoosh into a soft thump | 100 Hz to 5 kHz | 200 to 400 ms | −1 dBFS peak |
| Bed (loop) | Low energy hum: filtered wind roar, a pitched-down engine or a synth drone with slow movement | 60 to 800 Hz | 1.5 to 3 s loop | −20 LUFS |
| Whine (loop, level 2) | High rising tone or shimmer, tonal | 2 to 6 kHz | same loop length | −22 LUFS, added at f36 |
| Ready ping | Single bright tonal ping. A **different pitch** from the parry ring and from UI blips | 2 to 5 kHz | 150 to 300 ms | −3 dBFS peak |
| Release transient | Air crack or burst snap | 2 to 8 kHz | 15 to 30 ms | 0 dB |
| Release body | Big whoomp / energy burst | 100 Hz to 3 kHz | 150 to 300 ms | −2 dB |
| Release tail | Air rush outward fading, with the element sweetener if any | 200 Hz to 8 kHz | 300 to 600 ms | −8 dB |
| Sub | Only on a charged **heavy** release that hits: the shared slam sub | 30 to 80 Hz | 150 to 300 ms | runtime |

**Free source search terms**
| Layer | Freesound (CC0 filter) | Sonniss GDC bundles | Kenney (CC0) |
|---|---|---|---|
| Start | `reverse whoosh`, `power up short`, `inhale swell` | `RISER SHORT`, `REVERSE WHOOSH` **[Unverified naming]** | none |
| Bed | `wind roar loop`, `energy hum loop`, `drone low loop`, `engine idle low` | `DRONE`, `HUM LOOP`, `WIND LOOP`, `ENERGY LOOP` | Sci-fi Sounds (hums) **[Unverified]** |
| Whine | `power up whine`, `rising tone`, `shimmer loop`, `turbine whine` | `WHINE`, `RISER`, `SHIMMER` | Sci-fi Sounds |
| Ready ping | `ping bright`, `chime single`, `glass tap tonal` | `CHIME`, `PING` | Interface Sounds (tonal confirmations) **[Unverified]** |
| Release | `energy blast`, `air burst big`, `whoomp`, `explosion air short` | `MAGIC BLAST`, `AIR BURST`, `ENERGY RELEASE` | none |

## Processing chain
| Step | Value | Audacity **[Unverified]** | Reaper **[Unverified]** |
|---|---|---|---|
| Loop cut | Choose a 1.5 to 3 s section with no obvious events; cut both ends at zero crossings | Z (zero crossings) | Snap to zero crossing option |
| Seamless loop | Crossfade the end into the start (copy the head, 50 to 150 ms equal-power crossfade at the tail, then trim) | Crossfade Clips, or manual fade overlap | Item crossfade + glue, or render with loop-friendly tail |
| Bed EQ | Low-pass 1 kHz; high-pass 50 Hz; cut 250 Hz −3 dB | Filters | ReaEQ |
| Whine EQ | High-pass 1.5 kHz; −3 dB at 4 kHz (fatigue) | Filters | ReaEQ |
| Compression | Bed 3:1 slow (30 ms attack) to keep it even | Compressor | ReaComp |
| Saturation | Light on the bed for phones | Soft Clipping | JS: Saturation 15 % |
| Reverb | Dry for 3D | — | — |
| Loop loudness | −20 LUFS integrated, peak under −3 dBFS | Loudness Normalization | Normalize to LUFS (newer versions) |
| One-shots | Start, ping and release: 1 ms fade in (release), 30 to 50 ms swell (start), peak −1 dBFS (ping −3) | Fade In, Normalize | Item fades, Normalize peak |
| Export | Mono 48 kHz; check the loop seam by looping it for a minute | Export | Render |

## Variations
- Loop: 1 take per layer, **no jitter**. Intensity comes from the level-2 whine and a deterministic ramp: `PlaybackSpeed` 1.0 → 1.06 (about +1 st) over the first second, holding at full.
- Ready ping: 1 take, fixed pitch.
- Release: 3 takes, 0.97 to 1.03, ±1 dB.

## Sync (60 fps)
| Frame | VFX ([[Forge Recipe - Charge-up Aura]]) | Sound |
|---|---|---|
| f0 (hold starts) | specks converge, ring implodes every 15 f | start one-shot + bed loop start together (bed fades in over 100 ms) |
| f0 to f36 | core breathes | bed, pitch ramp rising |
| f36 | level 2: speck rate up | whine loop fades in over 150 ms |
| f60 | ready glint ping | ready ping (charger only) |
| release r0 to r2 | flash | release transient on the first sample |
| r0 to r18 | ring opens, burst, shake | release body and tail |
| r0 to r6 | loop streams stop | bed and whine fade out over 80 to 120 ms (never hard-cut, never left running) |
Cancelled charge (stunned, let go early): same 80 to 120 ms fade, no release sound.

## Roblox playback
- **State event** from the reliable `VfxState` remote (`charge_start`, `charge_level`, `charge_stop`, [[Forge Recipe Book]]); a lost "stop" must not leave a loop running, so also stop on death, stun and a max-charge timeout.
- **Charger:** 2D bed and whine on the Combat bus. **Others:** spatial loop following the charger's HumanoidRootPart, roll-off abilities 10 to 15 / 150 to 250, opponent priority 4.
- Release: one-shot banks through `CombatAudio` (2D own, `@3d` / `@far` others).

```lua
--!strict
-- ChargeLoopAudio (UNTESTED sketch). One following, looping emitter per layer per character.
-- Assumes the CombatAudio bus graph from "Combat Audio in Roblox - Sound vs Audio API".
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local CombatAudio = require(ReplicatedStorage.Client.CombatAudio)

export type LoopHandle = { setWhine: (on: boolean) -> (), stop: () -> () }

local function layer(asset: string, root: BasePart?, volume: number): (AudioPlayer, () -> ())
	local player = Instance.new("AudioPlayer")
	player.Asset = asset
	player.Looping = true
	player.Volume = 0
	local cleanup: { Instance } = { player }
	local wire = Instance.new("Wire")
	wire.SourceInstance = player
	if root then -- someone else's charge: 3D, follows their root part
		local emitter = Instance.new("AudioEmitter")
		emitter.AudioInteractionGroup = "Combat"
		emitter:SetDistanceAttenuation({ [0] = 1, [12] = 1, [60] = 0.4, [200] = 0 })
		emitter.Parent = root
		wire.TargetInstance = emitter
		table.insert(cleanup, emitter)
	else -- own charge: 2D
		wire.TargetInstance = CombatAudio.bus("Combat")
	end
	wire.Parent = player
	player.Parent = root or CombatAudio.bus("Combat")
	player:Play()
	TweenService:Create(player, TweenInfo.new(0.1), { Volume = volume }):Play()
	return player, function()
		for _, inst in cleanup do
			inst:Destroy()
		end
	end
end

local ChargeLoopAudio = {}

function ChargeLoopAudio.start(bedId: string, whineId: string, root: BasePart?): LoopHandle
	local bed, destroyBed = layer(bedId, root, 0.8)
	local whine, destroyWhine = layer(whineId, root, 0)
	TweenService:Create(bed, TweenInfo.new(1), { PlaybackSpeed = 1.06 }):Play()
	local stopped = false
	return {
		setWhine = function(on: boolean)
			TweenService:Create(whine, TweenInfo.new(0.15), { Volume = if on then 0.6 else 0 }):Play()
		end,
		stop = function()
			if stopped then
				return
			end
			stopped = true
			for _, p in { bed, whine } do
				TweenService:Create(p, TweenInfo.new(0.1), { Volume = 0 }):Play()
			end
			task.delay(0.15, function()
				destroyBed()
				destroyWhine()
			end)
		end,
	}
end

return ChargeLoopAudio
```
Notes: `Ended` does not fire for looping players, so the handle owns cleanup. Players are created at charge start here; pool them if you hear a start click (a DevForum report, [[Combat Audio in Roblox - Sound vs Audio API]]). Count each live loop layer against the ~24-voice budget.

## Common mistakes
- One baked loop with bed and whine mixed, so the whine can't be ducked.
- A loop seam click every 2 seconds.
- Pitch jitter on the loop or the ready ping (they are learned cues).
- A loop left running after a missed stop packet, death or stun.
- Ready ping that sounds like the parry ring or a UI cooldown blip.
- Charge loudness set by peak; long sounds are levelled by loudness.

## Checklist
- [ ] Start, bed loop, whine loop, ready ping, release as separate files.
- [ ] Seamless loop checked for a minute; −20 LUFS.
- [ ] Whine at level 2; deterministic ramp; no jitter.
- [ ] Stop on release, cancel, death, stun and timeout; 80 to 120 ms fade.
- [ ] Opponent hears the loop at priority 4 within 150 to 250 studs.

## Sources
- Vault: [[Hit Sound Layering Recipes]] (element cast/charge layers), [[Auras and Charge-ups]], [[Forge Recipe - Charge-up Aura]], [[Editing and Mastering Combat SFX]] (LUFS for loops), [[Combat Audio in Roblox - Sound vs Audio API]] (`Ended` and looping, pooling), [[Combat Mix and Priority]].
- Roblox docs, AudioEmitter (`SetDistanceAttenuation`): https://create.roblox.com/docs/reference/engine/classes/AudioEmitter
- Roblox docs, audio objects (Audio API overview): https://create.roblox.com/docs/audio/objects
- LihFolk Vault V2: "Sound Design Pitfalls - Reused Ids Onsets and Layered Loops" (layer loops so you can drop one layer), lihfolk-sfx skill (no jitter on a charge riser).

Related: [[SFX Recipe Book]] · [[SFX Recipe - Lightning Crack]] · [[Game Feel MOC]]
