---
tags: [combat, vfx, sfx, replication, networking, unreliable-remote]
source_confidence: high
updated: 2026-11-05
---
# Replicating VFX and Sounds

> [!tldr]
> - **Never create combat VFX on the server.** The server sends a small **hint** ("effect id, position, direction, seed, start time"), and every client spawns and cleans up the effect locally.
> - The **attacker's own client** plays its swing VFX and sound immediately, at input. The server's broadcast skips the attacker (or the attacker ignores echoes for its own swings).
> - Use **UnreliableRemoteEvent** for cosmetic hints (sparks, blood, swing trails). Keep payloads tiny: the docs say payloads over 1,000 bytes are dropped (Studio's Output says by how much), lost events are not resent, and order is not guaranteed. Use **RemoteEvent** for anything gameplay-relevant (confirmed hit, death, guard break).
> - **Filter by distance** on the server (the vault reference used 320 studs) and by streaming/visibility on the client.
> - Hit confirms drive the victim's flinch, hit-stop and numbers. Predicted hit flashes on the attacker are suppressed when the server echo arrives for the same target ([[Hit-Stop and Impact Frames]]).

Canonical name: `FxU` is `CombatFx` (unreliable, batched) and `FxR` is `CombatEvents` (reliable, batched); see [[Combat Network Protocol]].

This note is the combat-specific summary. The general pattern is in [[Client-side VFX Replication Pattern]].

## Message types

| Event | Channel | Recipients | Payload |
|---|---|---|---|
| Swing / cast started (others' view) | Unreliable | Nearby players except the caster | `fxId, casterRef, t0` |
| Hit spark / blood | Unreliable | Nearby | `fxId, pos (Vector3), normal or dir` |
| Confirmed hit (damage number, flinch) | Reliable | Attacker, victim, nearby | `victim, amount, kind ("hit"/"block"/"parry"/"break")` |
| Parry / guard break flash | Reliable | Nearby | Must not be lost: it explains the outcome |
| Ultimate cutscene / camera | Reliable | Involved and nearby | `ultId, caster, targets, t0` |
| Projectile spawn | Reliable (spawn) | Nearby | `projId, origin, dir, speed, t0`; clients simulate locally |

Animation replication is free: tracks played through the character's `Animator` on the owning client replicate to others. Don't re-send "play animation X" for the owner's own moves.

## Server broadcaster (untested)

```lua
--!strict
-- ServerScriptService/Combat/FxReplicator.luau  (UNTESTED sketch)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local FxUnreliable = ReplicatedStorage.Remotes.FxU :: UnreliableRemoteEvent
local FxReliable = ReplicatedStorage.Remotes.FxR :: RemoteEvent

local RADIUS = 320

local Fx = {}

local function nearby(pos: Vector3, except: Player?): { Player }
	local out = {}
	for _, p in Players:GetPlayers() do
		if p ~= except then
			local c = p.Character
			local r = c and c:FindFirstChild("HumanoidRootPart") :: BasePart?
			if r and (r.Position - pos).Magnitude <= RADIUS then
				table.insert(out, p)
			end
		end
	end
	return out
end

-- Cosmetic: may be dropped.
function Fx.broadcast(caster: Model, fxId: string, pos: Vector3, dir: Vector3)
	local owner = Players:GetPlayerFromCharacter(caster)
	local t0 = Workspace:GetServerTimeNow()
	for _, p in nearby(pos, owner) do
		FxUnreliable:FireClient(p, fxId, caster, pos, dir, t0)
	end
end

-- Outcome: must arrive.
function Fx.outcome(victim: Model, kind: string, amount: number, pos: Vector3)
	for _, p in nearby(pos, nil) do
		FxReliable:FireClient(p, kind, victim, amount, pos)
	end
end

return Fx
```

Use a per-player loop with `FireClient` to filter. `FireAllClients` cannot filter. For crowded servers, batch several hints per frame into one message, or pack them into a `buffer`.

## Client handler essentials
- Look up `fxId` in a registry of prefab emitters and sounds under `ReplicatedStorage`. Clone, position, `Emit(n)`, and clean up with `Debris:AddItem` or a pool.
- **Late-arrival compensation:** `age = GetServerTimeNow() - t0`. If the effect is older than its lifetime, skip it. For long effects (beams), start partway through.
- Attach to a character only if it still exists and is streamed in. `casterRef` may be nil on the client under StreamingEnabled.
- Sound: parent a `Sound` to an attachment at the hit point, or use the Audio API (`AudioPlayer` → `AudioEmitter`). Randomise pitch ±5–8% so repeated hits don't sound robotic.

## Attacker-side prediction and echo suppression
1. The attacker's client plays its swing VFX and sound at input.
2. At the hit frame, if its local query sees a target, it plays a **provisional** spark and hit-stop on that target.
3. When the server confirms the same target within about 0.3 s, suppress the duplicate spark and show only the damage number.
4. If no confirm arrives, do nothing. A missing number is less jarring than a fake one. Don't show damage numbers before the confirm.

Key suppression per **target** (not per swing), or a multi-target sweep double-flashes the third enemy (vault field note).

## Common mistakes
- `Instance.new("ParticleEmitter")` on the server for every hit (replication cost, delay, leaks).
- Sending the full effect description (colors, sizes) every time instead of an id.
- Reliable remotes for every spark. Reliable channels queue up behind lost packets and add latency to important events.
- No distance filter.
- Damage numbers shown from the client's prediction.
- Effects keyed to the caster's character when it might not be streamed in.

## Checklist
- [ ] Effect registry with ids; prefabs in ReplicatedStorage.
- [ ] Unreliable for cosmetics, reliable for outcomes; payloads well under 1,000 bytes; include `t0` because order is not guaranteed.
- [ ] Distance-filtered `FireClient` loop; caster excluded.
- [ ] Late-arrival handling via `t0`.
- [ ] Attacker prediction with per-target echo suppression.

## Sources
- [Roblox docs: UnreliableRemoteEvent](https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent)
- [Roblox docs: Remote events and callbacks](https://create.roblox.com/docs/scripting/events/remote)
- [Roblox docs: Audio API](https://create.roblox.com/docs/audio)
- LihFolk V2: Combat Systems Architecture (320-stud filter), Client Hit Prediction for Melee Feedback
- [DevForum: Combat System with Rollback](https://devforum.roblox.com/t/combat-system-with-rollback/3685525) (ConfirmedHit with VFX id)
- [DevForum: AnimationTrack replication issues](https://devforum.roblox.com/t/animationtrack-replication-issues/2028118)
- creator-docs UnreliableRemoteEvent.yaml (1000-byte payload limit, ~500 req/s per client shared per remote type), checked 2026-11-05: https://github.com/Roblox/creator-docs/blob/main/content/en-us/reference/engine/classes/UnreliableRemoteEvent.yaml
- Fact-check 2026-11-05: [[API Facts Checked]]

Related: [[Client-side VFX Replication Pattern]] · [[Hit-Stop and Impact Frames]] · [[Combat Systems MOC]]
