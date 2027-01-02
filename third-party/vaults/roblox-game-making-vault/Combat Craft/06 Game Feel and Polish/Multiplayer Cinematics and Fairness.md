---
tags: [game-feel, cinematics, ultimates, multiplayer, networking, invulnerability, server-authority, latency, roblox, pvp]
source_confidence: medium (networking pattern from DevForum threads, Roblox docs and the reference project via LihFolk; protection rules are design rules of thumb; server sketch untested)
updated: 2026-11-05
---
# Multiplayer Cinematics and Fairness

> [!tldr]
> - A cinematic on one client **never pauses the world**. The server keeps ticking and third parties keep attacking, so the server must decide who is protected, for how long, and what happens on interrupt.
> - Roles: **attacker** and **victim** get the scripted camera (Scriptable); **onlookers** keep their own camera and get an additive package (FOV, shake by distance, grade, maybe letterbox under the HUD). Never take an onlooker's camera.
> - Server flow: confirm the hit → write `CinematicUntil` (server time, capped) on both → freeze an anchor CFrame → `FireAllClients(ultId, attacker, victim, anchor, startTime)` → schedule damage at the climax on server time → clear on end, death or leave.
> - Clients start late by their latency, so they **skip ahead** using `workspace:GetServerTimeNow() - startTime` for camera and animation tracks. The caster aligns impact VFX to their own climax frame; others use server time **[Ref]**.
> - Protection is **symmetric and short**: neither the attacker nor the victim can be hit by third parties during the film, the victim cannot act, the cap is the film length plus 0.25 s with a **hard cap of 3.25 s** (films are ≤ 3.0 s). Anything longer becomes an exploit (spam ults to stay invincible).

Canonical name: `UltCinematic` is a `Cinematic` record in `CombatEvents`, range-culled instead of `FireAllClients`; see [[Combat Network Protocol]].

Revised 2026-11-05: (1) the server sketch no longer keeps its own `UltDef` table with `damage = 35`; timing and damage come from the move's MoveDef (the proposed `cinematic` record in [[Move Data Schema v2 Proposal]], Top 50 #7), and the damage obeys the ≤ 30% cap after the low-HP bonus ([[Ultimate and Awakening Meters]]). (2) One film-protection cap: film ≤ 3.0 s + 0.25 s margin = **3.25 s** hard cap (was "about 4.5 s"). (3) Awakening protection is the single 0.8 s intro i-frame window from [[Ultimate and Awakening Meters]] (was "capped (2-3 s)"). Found by [[Ultimate Showcase]].

Labels: **[Docs]** · **[Ref]** reference project via LihFolk · **[DevForum]** · **[Rule of thumb]** · **[Untested]**.

## 1. Who sees what

| Viewer | Camera | Screen | Audio | Input |
|---|---|---|---|---|
| Attacker | Scripted shots ([[Cinematic Camera for Ultimates]]) | Letterbox over HUD, grade, impact frames | Full ult track | Locked (no other actions) |
| Victim | Same shots from the same anchor, or a victim-specific set showing **their own character reacting** | Letterbox, grade, impact frames (maybe stronger shake) | Full | Locked; no evasive |
| Onlooker within about 60 studs | Own camera; FOV punch at climax, shake by distance, optional small bias toward the anchor that yields to mouse input **[Ref]** | Grade at reduced strength, letterbox under HUD or none | 3D sound at the anchor | Full control |
| Far onlooker | Own camera | Nothing | Distant boom | Full |

The reference project's rule: additive for everyone, Scriptable only for the caster (and here the victim) **[Ref]**. The DevForum consensus for battlegrounds-style cutscenes is the same: the server fires an event, each client runs its own version of the cutscene **[DevForum]**.

Should the victim see the cinematic at all? Options:
1. **Shared cinematic** (TSB style): both see it. Most spectacle; the victim loses up to 3 s of control (our film cap) but also sees why they lost the health.
2. **Victim keeps own camera**: victim is locked in a hold animation but sees from their normal view. Less clip-worthy, less disorienting.
3. **Victim sees a skip-friendly version**: shorter shot list, no slow-mo.

For a Deepwoken-style duel game, pick 1 for rare top-tier ults and 2 for frequent ones.

## 2. Server authority

The server owns: whether the ult connected, the anchor, protection windows, damage timing, victim placement and cleanup. The client owns: camera, VFX, sound and animation playback.

```lua
--!strict
-- Server sketch (ModuleScript). UNTESTED. Uses the same server-time clock as IFrameUntil
-- in [[Dodge Dash and I-frames]] (workspace:GetServerTimeNow()).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local UltEvent = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("UltCinematic") :: RemoteEvent

-- Timing and damage live in the ult's MoveDef (Top 50 #7), never in a second table here:
-- the proposed `cinematic` record and the film's scripted hit in [[Move Data Schema v2 Proposal]].
-- Example (Bedrock Hundred film): cinematic = { length = 2.90, climax = 1.40, landing = {x=0,y=0,z=-22} },
-- scripted hit damage = 24 (+3 from the opener = 27% base; 29.7% with the +10% low-HP bonus, under the 30% cap).
local MoveDefs = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("MoveDefs")) :: any -- frozen, validated at boot

type FilmSpec = { length: number, climax: number, damage: number, landing: Vector3 }
local function filmSpec(ultId: string): FilmSpec?
	local move = MoveDefs[ultId]
	local cin = move and move.cinematic
	local hit = move and move.hits and move.hits[1] -- the film's scripted partner hit (HitEvent.scripted)
	if not cin or not hit then
		return nil
	end
	local l = cin.landing
	return { length = cin.length, climax = cin.climax, damage = hit.damage, landing = Vector3.new(l.x, l.y, l.z) }
end

local PROTECT_MARGIN = 0.25
local MAX_PROTECT = 3.25 -- hard cap whatever the data says: film <= 3.0 s + 0.25 s margin

local Ult = {}

local function flatAnchor(root: BasePart): CFrame
	local look = root.CFrame.LookVector * Vector3.new(1, 0, 1)
	if look.Magnitude < 1e-3 then
		look = Vector3.new(0, 0, -1)
	end
	return CFrame.lookAt(root.Position, root.Position + look.Unit)
end

local function setProtected(model: Model, untilT: number, partner: Model)
	model:SetAttribute("CinematicUntil", untilT)
	model:SetAttribute("CinematicPartner", partner.Name)
end

local function clearProtected(model: Model)
	model:SetAttribute("CinematicUntil", nil)
	model:SetAttribute("CinematicPartner", nil)
end

-- Called by combat AFTER the server validated the ult's opening hit.
function Ult.start(attacker: Model, victim: Model, ultId: string, applyHit: (Model, Model, number) -> ())
	local def = filmSpec(ultId)
	local aRoot = attacker.PrimaryPart
	local vHum = victim:FindFirstChildOfClass("Humanoid")
	if not def or not aRoot or not vHum or vHum.Health <= 0 then
		return
	end
	local now = workspace:GetServerTimeNow()
	local untilT = now + math.min(def.length + PROTECT_MARGIN, MAX_PROTECT)
	local anchor = flatAnchor(aRoot)
	setProtected(attacker, untilT, victim)
	setProtected(victim, untilT, attacker)

	UltEvent:FireAllClients(ultId, attacker, victim, anchor, now) -- clients pick their role

	local ended = false
	local function finish()
		if ended then return end
		ended = true
		clearProtected(attacker)
		clearProtected(victim)
	end
	local aHum = attacker:FindFirstChildOfClass("Humanoid")
	if aHum then aHum.Died:Once(finish) end -- attacker dies (e.g. bleed) -> both released
	vHum.Died:Once(finish)
	attacker.Destroying:Once(finish) -- character removed (player left, respawned)
	victim.Destroying:Once(finish)

	task.delay(def.climax, function()
		if ended or not victim.Parent or not attacker.Parent then return end
		applyHit(attacker, victim, def.damage) -- partner hits pass the protection check
	end)
	task.delay(def.length, finish)
end

-- Put this first in applyHit: third parties cannot touch a fighter in a cinematic.
function Ult.blocksHit(attacker: Model, target: Model): boolean
	local untilT = target:GetAttribute("CinematicUntil")
	if typeof(untilT) ~= "number" or workspace:GetServerTimeNow() > untilT then
		return false
	end
	return target:GetAttribute("CinematicPartner") ~= attacker.Name
end

return Ult
```

Points:
- Use the player's `UserId` instead of `Name` for the partner in production (names of NPCs and players can collide).
- Victim placement: anchor the victim's root to `anchor * CFrame.new(slot)` on the server for the film (or weld to an animation rig), then release with knockback at the end. The reference project pulls victims to the anchor before any damage, so they never die away from the explosion **[Ref]**.
- Damage at the climax on server time, after the victim is in place.
- The victim's hold state goes into the [[Combat State Machine]] as a `Cinematic` state that blocks every action, including evasive.
- `CinematicUntil` is also a sanity cap for the client: a client that still runs a cinematic past it should stop (bug or desync).

## 3. Protection rules

| Rule | Why |
|---|---|
| Attacker and victim immune to **third parties** for the film | Without it, the attacker is a free target for 3 s and the cinematic is a trap |
| Partners can hit each other only through the ult's scripted hits | Stops the victim mashing out damage |
| Cap = film length + 0.25 s, hard max **3.25 s** (films are ≤ 3.0 s, [[Ultimate Move Staging]]) | Prevents chaining ults into permanent invincibility; one number the validator and the server both check |
| Cooldown or meter on the ult that cannot refill during the film | Same |
| Cinematic ends at once if either fighter dies or leaves | No one stuck locked |
| No cinematic start while the victim is already in another cinematic | Prevents stealing a victim mid-film; whiff instead |
| Awakening protection only for the caster: the **0.8 s** intro i-frames, nothing longer ([[Ultimate and Awakening Meters]]) | The intro is the vulnerable moment; protection past it would make activation an escape |

The LihFolk note warns that every second of taken control needs protection: server-enforced invulnerability with a cap, a safe zone, or no cutscene in hostile areas **[Ref]**.

## 4. Latency and sync

| Problem | Fix |
|---|---|
| Clients receive the event 50-250 ms late | Pass server start time; each client starts at `startAt = GetServerTimeNow() - startTime` (camera) and sets `AnimationTrack.TimePosition` to the same offset after `Play` |
| Attacker's climax frame and server damage differ | Caster plays impact VFX on its local climax frame; onlookers use server time **[Ref]**; the health bar updating a few frames late is fine |
| Animation tracks drift from the camera over 3 s | Re-sync once at the climax: if `|track.TimePosition - expected| > 0.05`, set it |
| Sounds out of sync | Play cinematic audio on each client at the same offset (`Sound.TimePosition`) using server time **[DevForum]** |
| Late joiner or streamed-out client | Skip the cinematic if `startAt >= length`; stream around the anchor if needed |
| Attacker client lies about the ult connecting | Server validates the opening hit like any other ([[Server Validation and Lag Compensation]]) |
| Exploiter skips the cinematic to act early | Server state blocks actions until `CinematicUntil`; the camera is cosmetic |
| Exploiter fires the cinematic event to lock others | Clients only accept `UltCinematic` from the server (it is a server-to-client event); never let a client trigger another client's cinematic |

`workspace:GetServerTimeNow()` is the shared clock recommended on the DevForum for aligning music and timing **[DevForum, Docs]**.

## 5. Slow motion in multiplayer

- Only the attacker and victim (and optionally nearby onlookers) see slow-mo; it is local presentation. The server runs real time.
- Camera-time slow-mo ([[Cinematic Camera for Ultimates]] §6) is safest: it slows nothing that affects anyone's input.
- Slowing animation tracks and particles on the two fighters is fine *because they are locked*. Do not slow anything on unlocked players.
- Knockback starts on the server when the slow-mo window ends, so physics never has to be slowed. See [[Slow Motion and Time Effects]].

## 6. Interrupt and failure paths

| Event | Server | Clients |
|---|---|---|
| Attacker dies or leaves | Clear both protections, release victim (small pushback) | `CinematicCamera.stop(true)`, stop tracks, letterbox out |
| Victim dies to the ult | Normal death; the sketch clears both protections, so the attacker is hittable again (keep the attacker's until the film ends if your aftermath is long) | Attacker plays the aftermath; victim client restores on `Died` |
| Victim leaves | Clear attacker protection; attacker plays the rest of the film or a short ending | Attacker: `stop(false)` blend out |
| Client error or frozen frames | Server state expires on its own | Watchdog restores the camera |
| Second ult during the film | Rejected (attacker is locked) | — |

## Common mistakes

- Scriptable camera for everyone near the ult (onlookers lose control) **[Ref]**.
- Protection without a cap, or a cap stored client-side.
- Damage before the victim is placed.
- Using `tick()` or each client's `os.clock()` to compare times across machines; use `GetServerTimeNow()`.
- No release on attacker death: victim frozen for the full film.
- Third parties able to hit a fighter who cannot move or see.
- The cinematic trigger fired by the attacker's client directly to other clients.

## Checklist

- [ ] Roles defined: attacker, victim, near onlooker, far onlooker.
- [ ] Server writes capped `CinematicUntil` and partner on both fighters.
- [ ] `applyHit` checks cinematic protection before anything else.
- [ ] Victim placed before damage; damage at the climax on server time.
- [ ] Clients start late by latency (camera, tracks, sounds).
- [ ] Every interrupt path releases both fighters and restores both cameras.
- [ ] No cinematic chaining; ult meter cannot refill during the film.
- [ ] Tested with two clients and simulated 200 ms latency.

## Related

[[Ultimate Move Staging]] · [[Cinematic Camera for Ultimates]] · [[Slow Motion and Time Effects]] · [[Dodge Dash and I-frames]] · [[Combat State Machine]] · [[Server Validation and Lag Compensation]] · [[Client-side VFX Replication Pattern]] · [[Anti-Exploit for Combat]] · [[Game Feel MOC]]

## Sources

- DevForum, "How can I make advanced cut-scenes like battleground games?" (damage on server, VFX to all clients except the user, music timing with GetServerTimeNow): https://devforum.roblox.com/t/how-can-i-make-advanced-cut-scenes-like-battleground-games-61125/3686403
- DevForum, "Cutscene Fights, need help" (only the attacker's camera changed): https://devforum.roblox.com/t/cutscene-fights-need-help/1066118 · "Cutscene ServerSided": https://devforum.roblox.com/t/cutscene-serversided/2166287 · "Camera Animations for Cutscenes and Gameplay": https://devforum.roblox.com/t/camera-animations-for-cutscenes-and-gameplay/1181691
- Roblox docs, Workspace:GetServerTimeNow: https://create.roblox.com/docs/reference/engine/classes/Workspace · RemoteEvent: https://create.roblox.com/docs/reference/engine/classes/RemoteEvent
- LihFolk Vault V2: "Cinematic Ultimates" (anchor contract, pull before damage, local climax, additive for onlookers), "Cameras and Cutscenes" (nuances: cutscenes in multiplayer are personal, invulnerability with a cap)
