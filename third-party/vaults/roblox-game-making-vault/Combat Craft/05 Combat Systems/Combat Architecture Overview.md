---
tags: [combat, architecture, server-authority, roblox, luau, pvp]
source_confidence: high
updated: 2026-11-04
---
# Combat Architecture Overview

> [!tldr]
> - The client sends **intents** ("I pressed M1", "I started blocking"). The server owns **results**: damage, posture, stun and death.
> - The attacker's client plays animation, swing sound, trail and a provisional hit flash right away. Damage, numbers and status come only from the server.
> - Keep one **combat state machine** per character on the server, mirrored to clients as attributes. Every action asks it "can I?" before doing anything.
> - Keep one **damage pipeline** with one `applyHit` entry point. It checks i-frames, then parry, then block/posture, then the damage modifiers. Every move goes through it.
> - Every number lives in data: hit times, windows, cooldowns, posture, knockback. Code reads the data and never hard-codes it.

Canonical name: the `Action` remote is `Intent` (verb Attack); see [[Combat Network Protocol]].

## The pipeline

```
INPUT (client)  ->  buffer  ->  local state check  ->  play anim/trail/sound now
      |                                                    |
      +--> Remote "Action" {move, seq, aim}                 +--> provisional hit flash (optional, see Hitbox Design)
                 |
SERVER: rate limit -> type checks -> StateMachine:canStart(move)
     -> set state Attacking(startup)  -> wait hitTime (marker data, minus a latency allowance)
     -> hitbox query (server, or validate the client's claim) -> for each target: applyHit()
            applyHit: i-frames? -> parry window? -> blocking (posture)? -> damage modifiers -> stun/knockback
     -> recovery -> Idle
     -> broadcast: confirmed hit (reliable), VFX hints (unreliable, distance-filtered)
```

## Modules (one owner each)

| Module | Side | Owns |
|---|---|---|
| `InputController` | client | Key/mouse/touch to action names, input buffer ([[Input Buffering Cancels and Feints]]) |
| `CombatClient` | client | Local animation, prediction, camera shake, hit-stop ([[Hit-Stop and Impact Frames]]) |
| `MoveData` | shared | Frame data per move: startup, active, recovery, hit time, hitbox shape, damage, posture, stun |
| `CombatState` | server, mirrored | The state machine ([[Combat State Machine]]) |
| `HitboxService` | server (+client mirror) | Spatial queries ([[Hitbox Design]]) |
| `HitValidator` | server | Reach, rewind, rate checks ([[Server Validation and Lag Compensation]]) |
| `DamagePipeline` | server | `applyHit`, posture, parry, block, crit ([[Block Parry and Posture]]) |
| `StatusService` | server | Stun, bleed, burn, slow, `...Until` timestamps ([[Status Effects]], [[Stun Hitstun and Knockback]]) |
| `ResourceService` | server | Stamina, mana/ether, cooldowns ([[Cooldowns Stamina and Resources]]) |
| `AbilityRegistry` | shared | Skills and mantras as data plus hooks ([[Ability Framework]]) |
| `FxReplicator` | server to clients | VFX/SFX hints ([[Replicating VFX and Sounds]], [[Client-side VFX Replication Pattern]]) |

Split by responsibility early. The LihFolk reference project grew one combat script to the 200,000-character script limit and then had to delete a line for every line it added.

## Authority split

| Thing | Who decides | Who renders |
|---|---|---|
| Animation start (own character) | Client (instant) | Client. It replicates through the Animator because the client owns its character. |
| Hit / no hit | Server, either detecting itself or validating the client's claim | Attacker gets a provisional flash; everyone gets the confirm |
| Damage, posture, stun | Server only | Client UI reads attributes |
| Knockback on a player | Server decides | Victim's client applies it (it owns the physics), and the server also applies it as a fallback |
| Cooldowns | Server (truth) and client (UI and early rejection) | Client |
| VFX | Server says "kind X at P" | Each client spawns it locally |

## Choosing a hit-decision model

Pick one model per move type. Don't pick one per game.

| Move type | Recommended model | Why |
|---|---|---|
| M1 / heavy (melee, short reach) | Client-detected, server-validated with rewind, or server-detected at marker time with rewind | Melee feels late with no prediction |
| Lunges, velocity-based skills | Client-detected, server-validated | The attacker moves fast and the server's view of them lags |
| Big AoE, ultimates, projectiles | Server-detected | Big shapes tolerate latency, and server results are harder to forge |
| Grabs / command grabs | Server-detected, with the victim state checked on the server | Grabs must never succeed on someone who is parrying or i-framing |

Community consensus on the DevForum is a hybrid model. People disagree about what top battlegrounds games actually use (TSB, Heroes), and nobody has evidence, so treat any "game X does Y" claim as unverified.

## Reference skeleton (untested)

```lua
--!strict
-- ServerScriptService/Combat/CombatService.luau  (UNTESTED sketch)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")

local MoveData = require(ReplicatedStorage.Combat.MoveData)
local CombatState = require(script.Parent.CombatState)
local RateLimiter = require(script.Parent.RateLimiter)
local Hitbox = require(script.Parent.HitboxService)
local Damage = require(script.Parent.DamagePipeline)

local ActionRemote = ReplicatedStorage.Remotes.Action :: RemoteEvent

local limiter = RateLimiter.new(12, 1) -- 12 actions per second burst, refills 12/s

ActionRemote.OnServerEvent:Connect(function(player: Player, moveId: unknown, seq: unknown)
	if not limiter:take(player) then return end
	if typeof(moveId) ~= "string" or typeof(seq) ~= "number" or seq ~= seq then return end
	local move = MoveData[moveId]
	if not move then return end
	local character = player.Character
	if not character then return end
	local state = CombatState.get(character)
	if not state or not state:canStart(move) then return end

	state:startMove(move) -- sets Attacking, the cooldown, and the stamina cost
	local token = state.actionToken
	task.delay(Hitbox.serverDelay(player, move.hitTime), function()
		if state.actionToken ~= token then return end -- feinted, stunned or cancelled meanwhile
		for _, victim in Hitbox.query(character, move) do
			Damage.applyHit(character, victim, move)
		end
	end)
end)

Players.PlayerRemoving:Connect(function(p) limiter:forget(p) end)
```

The `actionToken` pattern does most of the work here. Every new action, stun or feint increments it. A delayed hit only resolves if the token it captured is still current. So a stun or feint during startup cancels the hit with no extra bookkeeping.

## Common mistakes
- Damage numbers or the target list trusted from a `RemoteFunction` or `RemoteEvent`. Ludius's beginner tutorial passes damage from client to server through a RemoteFunction, which is the classic example.
- `Touched` on the weapon as the hit source. It misses fast swings, fires many times, and can be faked by the client.
- Three damage paths (M1, skills, environment) that disagree on block and i-frame rules.
- `task.wait` chains that keep running after the attacker was stunned. They have no token and no cancel.
- Cooldowns only on the client ("NEVER SET COOL DOWN ON THE CLIENT", from a DevForum thread).
- One 5,000-line `CombatHandler` script.

## Checklist
- [ ] Remotes carry only intents (move id, sequence, aim direction), never damage or targets as authority.
- [ ] Each remote: rate limit first, then type/NaN checks, then the state check.
- [ ] One `applyHit` with a fixed order: i-frames, parry, block/posture, modifiers, stun/knockback.
- [ ] All moves defined in `MoveData` with frame data (see [[Combat Balancing Numbers]]).
- [ ] An action token cancels delayed hits.
- [ ] Two-client test at 100 ms and 250 ms simulated latency for every move.

## Sources
- LihFolk V2: Combat Systems Architecture, Hitboxes and Hit Detection, Genre Playbook - Battlegrounds and Arena Fighters (LihFolk vault)
- [Roblox docs: Remote events and callbacks](https://create.roblox.com/docs/scripting/events/remote)
- [Roblox docs: Security tactics and cheat mitigation](https://create.roblox.com/docs/scripting/security/security-tactics)
- [DevForum: What system do big battlegrounds games use for hitboxes](https://devforum.roblox.com/t/what-system-do-big-battlegrounds-games-use-for-hitboxes/3972418)
- [DevForum: Combat System with Rollback](https://devforum.roblox.com/t/combat-system-with-rollback/3685525)
- [YouTube: ArTheDev - Don't Build Your Combat System Until You Watch This](https://www.youtube.com/watch?v=Aoc9HkGHu_8)
- [YouTube: Ludius - How To Script Hitboxes Properly](https://www.youtube.com/watch?v=gmz904QpfxU) (anti-pattern: client-sent damage)

Related: [[Combat Systems MOC]] · [[Combat Animation Timing]] · [[Anti-Exploit for Combat]]
