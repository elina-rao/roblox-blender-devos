---
tags: [audio, roblox, luau, audio-api, audioplayer, audioemitter, soundgroup, rolloff, pooling, networking, combat]
source_confidence: medium (API members and upload/privacy rules from the Roblox docs and the LihFolk API reference; voice-count limits are DevForum anecdotes; the Luau player is untested)
updated: 2026-11-05
---
# Combat Audio in Roblox - Sound vs Audio API

> [!tldr]
> - Roblox has two audio systems. Classic **`Sound` / `SoundGroup` / `SoundEffect`** are now **discouraged** by the docs in favour of the **Audio API**: `AudioPlayer` → `Wire` → `AudioEmitter` (3D) or `AudioFader`/`AudioDeviceOutput` (2D), heard through an `AudioListener`. Pick one system per project. For a new combat game: the Audio API.
> - **Uploads:** mp3/ogg/wav/flac, under 20 MB and 7 minutes, 48 kHz max, 2,000 per 30 days (ID-verified) or 100 (unverified). Audio is **private** to the uploader until you grant an experience permission. Upload to the **group that owns the game**. A game without permission plays **nothing** and logs an error in Output.
> - **Play combat sounds on clients.** Attacker plays its whoosh and predicted contact locally; the server sends outcomes (reliable) and onlooker impacts (unreliable); each client plays them. Server-played sounds are late and replicate to everyone.
> - **Pool and cap.** Keep a pool of loaded `AudioPlayer`s per file, a global cap of about **24 live one-shots** with priority stealing, per-bank minimum gaps, no-repeat picks, and pitch/volume jitter.
> - Set **3D roll-off per category** (melee hits about 6 to 10 studs full volume, silent at 80 to 120). Defaults (`Sound` 10 to 10,000 studs, emitter 4 to 10,000) make every fight in the server audible everywhere.

Canonical name: `ImpactFx` is an `Impact` record in `CombatFx` (preset implies the SFX bank) and `CombatOutcome` is an `Outcome` record in `CombatEvents`; see [[Combat Network Protocol]].

Labels: **[Docs]** · **[LihFolk]** Roblox-docs-labelled V2 notes · **[DevForum]** · **[Rule of thumb]** · **[Unverified]**.

## 1. Sound vs Audio API

| Need | Classic `Sound` | Audio API |
|---|---|---|
| One-shot at a point | `Sound` parented to a part or attachment | `AudioPlayer` → `Wire` → `AudioEmitter` on a part/attachment, plus a listener |
| 2D (UI, own-character, kill confirm) | `Sound` in `SoundService` or a non-part parent | `AudioPlayer` → `Wire` → `AudioFader` → `AudioDeviceOutput` |
| Buses | `SoundGroup` (`Sound.SoundGroup = group`); SoundGroups can nest | `AudioFader` chain; effects wired in series |
| Effects | `PitchShiftSoundEffect`, `EqualizerSoundEffect`, `ReverbSoundEffect`, `CompressorSoundEffect` under a Sound or SoundGroup | `AudioPitchShifter`, `AudioEqualizer`, `AudioReverb`, `AudioCompressor` (has a `Sidechain` pin), `AudioLimiter`, `AudioFilter` |
| Distance falloff | `RollOffMode` (`Inverse` default, `Linear`, `LinearSquare`, `InverseTapered`), `RollOffMinDistance` 10, `RollOffMaxDistance` 10000 **[LihFolk]** | `DistanceAttenuationMode` presets with `DistanceAttenuationBounds` (4 to 10000), or a custom curve via `SetDistanceAttenuation({[dist]=vol})`, up to 400 points **[LihFolk]** |
| Volume default | `Volume` 0.5 (0 to 10) | `AudioPlayer.Volume` 1 (0 to 10; default from the engine dump, the docs page gives the range only). Re-level when porting |
| Pitch | `PlaybackSpeed` (also changes length) | `AudioPlayer.PlaybackSpeed` 0 to 20; `AudioPitchShifter` for pitch only |
| Sidechain ducking | `CompressorSoundEffect.SideChain` | Wire the combat bus into a compressor's `"Sidechain"` pin |
| Sample-accurate timing | No | `AudioPlayer:Play(atTime)` on `SoundService:GetMixerTime()` |
| Listener | Camera by default; `SoundService:SetListener` | `SoundService.DefaultListenerLocation`: `Default` (camera, voice-chat games only), `Character`, `Camera`, `None` **[Docs]** |
| Docs status | Discouraged **[Docs: audio objects page]** | Recommended |

**Gotchas with the Audio API**
- **3D needs a listener.** With `DefaultListenerLocation = Default` and no voice chat, no listener is created and 3D sounds are silent. For custom buses set `None` and build listeners yourself **[LihFolk]**.
- An emitter is only heard by listeners in the **same `AudioInteractionGroup`** (empty matches empty).
- Check `Wire.Connected` when nothing plays: wrong pin name, missing instance or a cycle.
- `Ended` doesn't fire for looping players or when stopped early; watch `IsPlaying`.
- **[DevForum]** some developers hear a click when an `AudioPlayer` is created and played in the same frame. Pooling pre-created players avoids it.

## 2. Upload rules, privacy and permissions **[Docs]**

- Formats `.mp3`, `.ogg`, `.wav`, `.flac`; one track per file; under 20 MB and 7 minutes; 48 kHz or lower; mono, stereo, 3.0 or 5.1.
- Import via Asset Manager, Creator Dashboard or Open Cloud. 2,000 audio per 30 days if ID-verified, 100 if not.
- Uploads are moderated and **classified as sound effects or songs**. Sound effects can be distributed on the Creator Store; keep combat SFX private ([[Free Combat SFX Sources and Licences]] explains why).
- **Private by default:** only the uploader can use new audio. Grant use per experience on the asset's **Permissions** page (Experiences tab, by universe ID). Grants can't be revoked.
- **Group games:** upload under the group, or grant the experience. A personal upload used in a group game is the classic "works in Studio, silent live" bug **[LihFolk]**.
- **No permission → no sound** at runtime, plus a clickable error in Output that lets a creator who has permission grant it.
- The general Asset Privacy setting covers images, decals and meshes, **not audio**.
- A takedown removes the asset silently. Keep a manifest and a fallback per bank.

## 3. Who plays what (client vs server)

| Sound | Plays on | Trigger | Remote |
|---|---|---|---|
| Whoosh | Attacker's client | Animation marker at input | none |
| Predicted neutral contact | Attacker's client | Own client hit test | none |
| Outcome (blocked, parried, crit, guard break) | Attacker and defender | Server result | **RemoteEvent** (reliable) |
| Impact heard by onlookers | Other nearby clients | Server broadcast | **UnreliableRemoteEvent**, tiny payload |
| Hurt | Victim's client, 2D | Server damage event | Reliable |
| Kill confirm | Killer's client, 2D | Server confirmation | Reliable |

Full network pattern: [[Replicating VFX and Sounds]] and [[Client-side VFX Replication Pattern]]. Never predict hurt, kills or crits (LihFolk: a false "you got hit" is worse than a late one). `Sound:Play()` and `AudioPlayer:Play()` called on the server replicate to every client, which is late and doubles up with client prediction.

## 4. 3D roll-off for combat **[Rule of thumb, LihFolk table]**

| Category | Full volume inside (studs) | Silent beyond | Classic mode |
|---|---|---|---|
| Footsteps | 4 to 6 | 40 to 60 | `InverseTapered` |
| M1 whooshes and hits | 6 to 10 | 80 to 120 | `InverseTapered` |
| Parry, block, guard break | 8 to 12 | 120 to 150 | `InverseTapered` |
| Abilities | 10 to 15 | 150 to 250 | `InverseTapered` |
| Ultimates, slams | 20 to 40 | 300 to 600 | `InverseTapered` |

`Inverse` and `Linear` with a low max distance cut off abruptly at the max; `InverseTapered` fades to zero smoothly **[LihFolk, citing docs]**. The default listener is the camera, 10 to 20 studs behind the character, so your **own** whoosh and hits sound far away: play your own character's sounds **2D** (or with a large near distance) and others' sounds 3D ([[Combat Mix and Priority]]).

## 5. Voice limits and performance

- No official cap on simultaneous sounds is documented. **[DevForum]** reports vary: an older thread saw volume drop past about 50 sounds; a 2025 benchmark saw sync issues above roughly 400 instances; a Roblox engineer in the Audio API thread talked about a cap of 400 and noted that **inaudible** sounds (zero volume or very far) still count. Treat these as anecdotes.
- Practical budget: about **24 live combat one-shots** per client with priority stealing (LihFolk reference project), per-key gaps of ~30 ms, and distance gating so sounds beyond their max distance never start.
- Don't `Instance.new` a player, emitter and wire per hit in a 20-player fight; pool them. Changing `Asset` on a pooled player forces a reload, so pool **per file**.
- Preload at spawn so the first hit after joining isn't silent. Freshly uploaded assets can fail to load for 20 to 60 s **[LihFolk, measured]**; don't judge a new sound broken in the first minute.
- `AcousticSimulationEnabled` (occlusion, reverb) is off globally by default; in a busy arena it costs CPU and muddies fights. Leave it off for combat.

## 6. Client combat audio player (strict Luau, UNTESTED)

Assumes `SoundService.DefaultListenerLocation = None` set in Studio, combat sounds uploaded by the owning group, and banks shaped like [[Weapon Class Sound Sets]]. Spatial banks must use the `Combat` or `Defensive` bus, because only those have listeners.

```lua
--!strict
-- ReplicatedStorage/Client/CombatAudio.luau (ModuleScript, required from a LocalScript)
-- UNTESTED sketch: Audio API player with per-file pools, a global voice cap with priority
-- stealing, per-bank minimum gaps, no-repeat picks, pitch/volume jitter and distance gating.
local Workspace = game:GetService("Workspace")
local SoundService = game:GetService("SoundService")
local ContentProvider = game:GetService("ContentProvider")

export type BusName = "Combat" | "Defensive" | "UI"

export type Bank = {
	ids: { string }, -- "rbxassetid://..." owned by the game's group
	volume: number, -- linear, after levelling (AudioPlayer default is 1)
	volumeJitterDb: number, -- 1.5 means +/-1.5 dB
	pitchMin: number, -- PlaybackSpeed range; set both to 1 for parry/guard break/UI
	pitchMax: number,
	priority: number, -- 1 footstep ... 5 parry, hurt, kill
	minGap: number, -- seconds between two starts of this bank
	bus: BusName,
	spatial: boolean,
	near: number?, -- studs at full volume
	far: number?, -- studs where it reaches silence
	startOffset: number?, -- seconds to skip so the peak lands on the contact frame
}

type Voice = {
	player: AudioPlayer,
	holder: Attachment?,
	priority: number,
	startedAt: number,
}

local MAX_LIVE = 24
local PER_FILE = 3

local rng = Random.new()
local banks: { [string]: Bank } = {}
local pools: { [string]: { Voice } } = {}
local live: { Voice } = {}
local lastStart: { [string]: number } = {}
local lastIndex: { [string]: number } = {}

local root = Instance.new("Folder")
root.Name = "CombatAudio"
root.Parent = SoundService

local function wire(source: Instance, target: Instance, targetPin: string?): Wire
	local w = Instance.new("Wire")
	w.SourceInstance = source
	w.TargetInstance = target
	if targetPin then
		w.TargetName = targetPin
	end
	w.Parent = target
	return w
end

-- Bus graph: category faders -> master -> limiter -> device output.
local output = Instance.new("AudioDeviceOutput")
output.Parent = root
local limiter = Instance.new("AudioLimiter")
limiter.MaxLevel = -1
limiter.Parent = root
wire(limiter, output)
local master = Instance.new("AudioFader")
master.Name = "Master"
master.Parent = root
wire(master, limiter)

local buses = {} :: { [BusName]: AudioFader }
for _, name in ({ "Combat", "Defensive", "UI" } :: { BusName }) do
	local fader = Instance.new("AudioFader")
	fader.Name = name
	fader.Parent = root
	wire(fader, master)
	buses[name] = fader
end

-- One camera listener per 3D bus, separated by AudioInteractionGroup.
local listeners: { AudioListener } = {}
for _, group in ({ "Combat", "Defensive" } :: { BusName }) do
	local listener = Instance.new("AudioListener")
	listener.Name = group .. "Listener"
	listener.AudioInteractionGroup = group
	listener.Parent = Workspace.CurrentCamera
	wire(listener, buses[group])
	table.insert(listeners, listener)
end
Workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function()
	for _, listener in listeners do
		listener.Parent = Workspace.CurrentCamera
	end
end)

local function falloff(near: number, far: number): { [number]: number }
	-- Flat to `near`, a shoulder, silent at `far`.
	return { [0] = 1, [near] = 1, [near + (far - near) * 0.4] = 0.4, [far] = 0 }
end

local function newVoice(id: string, bank: Bank): Voice
	local player = Instance.new("AudioPlayer")
	player.Asset = id
	player.Parent = root
	local voice: Voice = { player = player, holder = nil, priority = 0, startedAt = 0 }
	if bank.spatial then
		local holder = Instance.new("Attachment")
		holder.Parent = Workspace.Terrain -- free-floating, repositioned per play
		local emitter = Instance.new("AudioEmitter")
		emitter.AudioInteractionGroup = bank.bus
		emitter:SetDistanceAttenuation(falloff(bank.near or 8, bank.far or 120))
		emitter.Parent = holder
		wire(player, emitter)
		voice.holder = holder
	else
		wire(player, buses[bank.bus])
	end
	return voice
end

local function removeLive(voice: Voice)
	local i = table.find(live, voice)
	if i then
		table.remove(live, i)
	end
end

local function prune()
	for i = #live, 1, -1 do
		if not live[i].player.IsPlaying then
			table.remove(live, i)
		end
	end
end

-- Stop the lowest-priority (then oldest) live voice below `priority`.
local function stealFor(priority: number): boolean
	local victim: Voice? = nil
	for _, v in live do
		if v.priority < priority then
			if victim == nil or v.priority < victim.priority
				or (v.priority == victim.priority and v.startedAt < victim.startedAt) then
				victim = v
			end
		end
	end
	if victim then
		victim.player:Stop()
		removeLive(victim)
		return true
	end
	return false
end

-- A loaded player for this exact file; chokes the oldest copy when all are busy.
local function acquire(key: string, id: string, bank: Bank): Voice
	local pool = pools[key]
	if pool == nil then
		pool = {}
		pools[key] = pool
	end
	for _, v in pool do
		if not v.player.IsPlaying then
			return v
		end
	end
	if #pool < PER_FILE then
		local v = newVoice(id, bank)
		table.insert(pool, v)
		return v
	end
	local oldest = pool[1]
	for _, v in pool do
		if v.startedAt < oldest.startedAt then
			oldest = v
		end
	end
	oldest.player:Stop()
	removeLive(oldest)
	return oldest
end

local function pickIndex(name: string, count: number): number
	if count <= 1 then
		return 1
	end
	local i = rng:NextInteger(1, count)
	if i == lastIndex[name] then
		i = i % count + 1 -- never the same take twice in a row
	end
	return i
end

local CombatAudio = {}

function CombatAudio.register(name: string, bank: Bank)
	assert(#bank.ids > 0, `CombatAudio: bank {name} has no ids`)
	assert(not bank.spatial or bank.bus ~= "UI", `CombatAudio: spatial bank {name} needs a 3D bus`)
	banks[name] = bank
end

-- Warm one player per file. The docs don't list AudioPlayer for PreloadAsync and a 2026 DevForum
-- report says it silently does nothing. What works: AutoLoad = true (default) loads on Asset assignment,
-- keep the pooled players parented, and poll IsReady. PreloadAsync stays as a harmless extra.
function CombatAudio.preload()
	local toLoad: { Instance } = {}
	for name, bank in banks do
		for index, id in bank.ids do
			table.insert(toLoad, acquire(`{name}#{index}`, id, bank).player)
		end
	end
	ContentProvider:PreloadAsync(toLoad)
end

-- pitchScale multiplies the random pitch (combo escalation: 1.059 per step).
function CombatAudio.play(name: string, position: Vector3?, pitchScale: number?): boolean
	local bank = banks[name]
	if bank == nil then
		return false
	end
	if bank.spatial then
		local camera = Workspace.CurrentCamera
		if position == nil or camera == nil then
			return false
		end
		if (camera.CFrame.Position - position).Magnitude > (bank.far or 120) then
			return false -- beyond hearing range: don't spend a voice
		end
	end
	local now = os.clock()
	if now - (lastStart[name] or -math.huge) < bank.minGap then
		return false
	end
	prune()
	if #live >= MAX_LIVE and not stealFor(bank.priority) then
		return false
	end

	local index = pickIndex(name, #bank.ids)
	local voice = acquire(`{name}#{index}`, bank.ids[index], bank)
	if voice.holder and position then
		voice.holder.WorldPosition = position
	end

	local player = voice.player
	local jitterDb = rng:NextNumber(-bank.volumeJitterDb, bank.volumeJitterDb)
	player.Volume = math.clamp(bank.volume * 10 ^ (jitterDb / 20), 0, 10)
	player.PlaybackSpeed = math.clamp(rng:NextNumber(bank.pitchMin, bank.pitchMax) * (pitchScale or 1), 0.1, 20)
	player.TimePosition = bank.startOffset or 0

	voice.priority = bank.priority
	voice.startedAt = now
	lastStart[name] = now
	lastIndex[name] = index
	table.insert(live, voice)
	player:Play()
	return true
end

function CombatAudio.setBusVolume(bus: BusName, volume: number)
	buses[bus].Volume = math.clamp(volume, 0, 10)
end

function CombatAudio.bus(bus: BusName): AudioFader
	return buses[bus]
end

function CombatAudio.master(): AudioFader
	return master
end

return CombatAudio
```

### Wiring it to server events (UNTESTED)

```lua
--!strict
-- StarterPlayerScripts/CombatAudioClient.client.luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CombatAudio = require(ReplicatedStorage.Client.CombatAudio)
local Banks = require(ReplicatedStorage.Shared.CombatSoundBanks) :: { [string]: CombatAudio.Bank }
local ImpactFx = ReplicatedStorage.Remotes.ImpactFx :: UnreliableRemoteEvent -- onlooker impacts
local Outcome = ReplicatedStorage.Remotes.CombatOutcome :: RemoteEvent -- parry, block, guard break

for name, bank in Banks do
	CombatAudio.register(name, bank)
end
task.spawn(CombatAudio.preload)

-- Payloads from the server are still checked: wrong types are ignored, unknown banks return false.
ImpactFx.OnClientEvent:Connect(function(bankName: unknown, position: unknown)
	if typeof(bankName) == "string" and typeof(position) == "Vector3" then
		CombatAudio.play(bankName, position)
	end
end)

Outcome.OnClientEvent:Connect(function(bankName: unknown, position: unknown)
	if typeof(bankName) == "string" and typeof(position) == "Vector3" then
		CombatAudio.play(bankName, position)
	end
end)
```

Notes on the sketch:
- The server should send a small numeric id instead of a bank string in production (bandwidth); a lookup table maps ids to bank names.
- Own-character sounds (whoosh, predicted contact) call `CombatAudio.play` from the animation marker handler with a **2D** bank, so camera distance doesn't attenuate them.
- `AudioListener` on the camera: if your game moves to a character listener, change the parent and accept that panning follows the character.
- Settings sliders call `setBusVolume`. Sidechain ducking can be added with an `AudioCompressor` fed from `CombatAudio.bus("Defensive")` ([[Combat Mix and Priority]]).

## Common mistakes
- Mixing classic `SoundGroup` buses and Audio API faders, so the settings sliders only control half the game.
- 3D Audio API sounds silent because no listener exists (Default location without voice chat).
- Emitter and listener in different `AudioInteractionGroup`s.
- Personal uploads in a group game, or ids copied from other games: silent live.
- Server-side `Play()` for hits: late and sent to everyone.
- New instances per hit in big fights; no voice cap; same file stacked 10 times in one frame.
- Default roll-off (10,000 studs): every duel in the server mixes into yours.
- Porting tuned `Sound` volumes to `AudioPlayer` without halving them (default 0.5 vs 1).

## Checklist
- [ ] One audio system chosen (Audio API for new work).
- [ ] Listener strategy set (`DefaultListenerLocation`), interaction groups match.
- [ ] All combat audio uploaded to the owning group, private, experience granted.
- [ ] Whoosh and predicted contact local; outcomes via reliable remote; onlooker impacts unreliable.
- [ ] Roll-off set per category; own-character sounds 2D.
- [ ] Pool per file, global cap ~24, priority stealing, per-bank gaps, distance gate.
- [ ] Preload at spawn; manifest and fallbacks for removed assets.
- [ ] Code tested in a live server with 10+ players before trusting it.

## Sources
- Roblox docs, audio objects (Audio API overview, listener locations, Sound discouraged): https://create.roblox.com/docs/audio/objects
- Roblox docs, audio assets (import rules, limits, privacy, classification): https://create.roblox.com/docs/audio/assets
- Roblox docs, asset privacy (permissions, group grants, unpermitted audio is inaudible): https://create.roblox.com/docs/projects/assets/privacy
- Roblox docs, Sound class: https://create.roblox.com/docs/reference/engine/classes/Sound
- DevForum: "Total sound instance limit" https://devforum.roblox.com/t/total-sound-instance-limit/3736250 · "Limit to Amount of Sounds?" https://devforum.roblox.com/t/limit-to-amount-of-sounds/776706 · "New Audio API [Beta]" thread https://devforum.roblox.com/t/new-audio-api-beta-elevate-sound-and-voice-in-your-experiences/2848873 · "Roblox's New Audio API: A Somewhat Deep Dive" https://devforum.roblox.com/t/robloxs-new-audio-api-a-somewhat-deep-dive/3156011
- LihFolk Vault V2: "The Audio API - Players Emitters Wires and Effects", "Spatial Audio and Mixing", "Combat Sound Design and Feedback", "Music Licensing and Audio Upload Rules for 2026"
- YouTube "Roblox Tutorial - How to use the brand new audio API" (FminS9nvqJg): queued, refused with a bot check on 2026-11-05, not watched
- creator-docs AudioPlayer.yaml (Volume 0-10, AutoLoad, IsReady) and ContentProvider.yaml (PreloadAsync lists no AudioPlayer support), checked 2026-11-05: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/AudioPlayer.yaml
- DevForum, "Can't Preload Audio Players using PreloadAsync" (Aug 19 2026, unresolved): https://devforum.roblox.com/t/can%E2%80%99t-preload-audio-players-using-preloadasync/4819196
- Engine API dump 0.746 (AudioPlayer.Volume default 1, AutoLoad default true): https://github.com/MaximumADHD/Roblox-Client-Tracker/blob/roblox/Mini-API-Dump.json
- Fact-check 2026-11-05: [[API Facts Checked]]

Related: [[Combat Sound Design]] · [[Replicating VFX and Sounds]] · [[Combat Mix and Priority]] · [[Weapon Class Sound Sets]] · [[Game Feel MOC]]
