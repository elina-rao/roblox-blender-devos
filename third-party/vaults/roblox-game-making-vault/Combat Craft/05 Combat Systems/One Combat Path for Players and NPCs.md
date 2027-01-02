---
tags: [combat, architecture, npc, mobs, bosses, abstraction, network-ownership, damage-pipeline, luau]
source_confidence: medium (architecture pattern built from the vault's own pipeline plus Roblox ownership and animation rules; no public source shows this exact interface; code untested)
updated: 2026-11-05
---
# One Combat Path for Players and NPCs

> [!tldr]
> - **One `applyHit`, one state machine, one `MoveData`, for players and NPCs alike.** The only thing that differs is *who owns the body*. Hide that behind a small **`Body` interface** (knockback, air curve, ragdoll, control lock, reaction clip) with two implementations: `PlayerBody`, which sends messages to the owning client with a server fallback, and `NpcBody`, which acts on the server directly and interrupts the brain.
> - Combat code never calls `Players:GetPlayerFromCharacter` to branch. It calls `Bodies.get(model)` and talks to the interface. A new victim type (pet, summon, destructible, boss with an `AnimationController` rig) is then one more implementation, and the combat rules stay untouched.
> - **NPC attackers go through the same action entry point** as players: a brain "presses" a move by calling the same server function the remote handler calls, minus the remote-only checks (rate limit, type checks). Cooldowns, stamina, posture, parry windows and the action token all apply to NPCs too.
> - **Some differences belong in the pipeline, not in the body.** Rewind still applies when a player hits an NPC, because the attacker saw the NPC in the past. When an NPC hits a player, the hit is decided on the server at the hit time and judged on the defender-favoured windows. NPC-only knobs (knockback resist, poise, boss super-armor) are attributes or data that both kinds of fighter *can* have.
> - Test both paths with the same move list: every move runs against a dummy NPC **and** a second client in CI-style playtests ([[Training Dummies for Combat Testing]]).

Canonical name: `Knockback`, `AirState` and `Reaction` remotes are records in `CombatEvents`; see [[Combat Network Protocol]].

Revised 2026-11-05: retired "super armor" wording replaced with the five armor kinds, as found by [[Armor Types and Hyperarmor]].

## 1. What is shared and what is not

| Layer | Shared? | Notes |
|---|---|---|
| `MoveData` (frame data, damage, stun, knockback, juggle cost) | Shared | NPC moves live in the same table, or in a sibling table with the same type |
| `CombatState` (states, flags, deadlines, action token) | Shared | Keyed by the character `Model`, so it doesn't care whether there is a player ([[Combat State Machine]]) |
| `applyHit` order (i-frames → parry → block/posture → modifiers → stun/knockback) | Shared | One function ([[Combat Architecture Overview]]) |
| Combo scaling, juggle points, OTG counts | Shared | Per victim `Model` ([[Combo Scaling Resets and Air Combos]], [[Ground Slams Bounces and OTG]]) |
| Status effects, cooldowns, resources | Shared | Attributes on the model |
| **Moving the body** | Differs | Body interface |
| **Humanoid state changes** | Differs | Body interface (owner-only rule) |
| **Reaction animation** | Differs | Body interface (player client vs server or state attribute) |
| **Stopping movement** | Differs | Client input lock vs brain interrupt |
| Hit validation inputs | Differs by **attacker** | Player attackers: remote, rate limit, rewind. NPC attackers: brain call, no rate limit, server-side query |
| Anti-exploit compliance checks | Players only | NPCs can't ignore knockback ([[Detecting Clients That Ignore Knockback]]) |

## 2. The Body interface

| Method | `PlayerBody` | `NpcBody` |
|---|---|---|
| `knockback(from, vel, dur)` | `FireClient` to the victim (who applies a `LinearVelocity`), plus a server fallback on the root | Server `LinearVelocity` Plane + Line, with `PlatformStand` ([[NPC Knockback Juggles and Ragdoll]]) |
| `airCurve(curve?)` | Sends `(vy0, gScale, t0)` to the owner ([[Launchers and Air Combo System]]) | Server Line-mode `LinearVelocity` with the same curve |
| `ragdoll(on)` | Server toggles joints; the owning client switches to `Physics`/`GettingUp` ([[Ragdoll on R6]]) | Server toggles joints and switches the state; re-asserts ownership |
| `lockControl(untilT)` | Writes `StunUntil`/`StunSpeed`; the client's input lock reads it | Writes the same attributes; the brain's global interrupt reads them and halts paths and movers |
| `reaction(key)` | The owning client plays it (it replicates through the Animator) | Server plays it, or writes a `Hurt` attribute with a timestamp for client playback |
| `isServerSimulated()` | false | true |

Everything a client needs (stun, combo counter, juggle state) is still mirrored as **attributes on the model** for both kinds. That way UI, VFX and the dummy readouts work on either without special cases.

## 3. Sketch (UNTESTED)

```lua
--!strict
-- ServerScriptService/Combat/Bodies.luau  (UNTESTED sketch)
-- Hides "who owns this body" from the combat pipeline.
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local NpcBody = require(script.Parent.NpcBody)
local R6Ragdoll = require(script.Parent.R6Ragdoll)

local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local KnockbackRemote = Remotes:WaitForChild("Knockback") :: RemoteEvent
local AirRemote = Remotes:WaitForChild("AirState") :: RemoteEvent
local ReactionRemote = Remotes:WaitForChild("Reaction") :: RemoteEvent

export type Curve = NpcBody.Curve

export type Body = {
	model: Model,
	player: Player?,
	knockback: (from: Vector3, vel: Vector3, duration: number) -> (),
	airCurve: (curve: Curve?, faceToward: Vector3?) -> (),
	ragdoll: (on: boolean) -> (),
	lockControl: (untilT: number, walkSpeed: number) -> (),
	reaction: (key: string) -> (),
	isServerSimulated: () -> boolean,
}

local cache: { [Model]: Body } = {}

local function writeStun(model: Model, untilT: number, walkSpeed: number)
	local prev = model:GetAttribute("StunUntil") :: number? or 0
	model:SetAttribute("StunUntil", math.max(prev, untilT))
	model:SetAttribute("StunSpeed", walkSpeed)
end

local function playerBody(model: Model, player: Player): Body
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	return {
		model = model,
		player = player,
		knockback = function(_from, vel, duration)
			KnockbackRemote:FireClient(player, vel, duration)
			if root then root.AssemblyLinearVelocity = vel end -- fallback; the owner usually overwrites it
		end,
		airCurve = function(curve, _face)
			local t = Workspace:GetServerTimeNow()
			if curve then
				AirRemote:FireClient(player, { vy0 = curve.vy0, gScale = curve.gScale, t0 = curve.t0,
					hover = curve.hover, victim = true, ended = false })
			else
				AirRemote:FireClient(player, { vy0 = 0, gScale = 1, t0 = t, hover = 0, victim = true, ended = true })
			end
		end,
		ragdoll = function(on)
			R6Ragdoll.set(model, on) -- sets the "Ragdolled" attribute; the owning client switches state
		end,
		lockControl = function(untilT, walkSpeed)
			writeStun(model, untilT, walkSpeed)
		end,
		reaction = function(key)
			ReactionRemote:FireClient(player, key) -- the owner plays it; the Animator replicates it
		end,
		isServerSimulated = function() return false end,
	}
end

local function npcBody(model: Model): Body
	return {
		model = model,
		player = nil,
		knockback = function(from, vel, duration)
			NpcBody.knockback(model, from, vel, duration)
		end,
		airCurve = function(curve, face)
			NpcBody.setCurve(model, curve, face)
		end,
		ragdoll = function(on)
			NpcBody.setRagdoll(model, on)
		end,
		lockControl = function(untilT, walkSpeed)
			writeStun(model, untilT, walkSpeed) -- the brain's global interrupt reads StunUntil
		end,
		reaction = function(key)
			-- State-attribute protocol: every client plays it locally and joins late from HurtT.
			model:SetAttribute("Hurt", key)
			model:SetAttribute("HurtT", Workspace:GetServerTimeNow())
		end,
		isServerSimulated = function() return true end,
	}
end

local Bodies = {}

function Bodies.get(model: Model): Body?
	local cached = cache[model]
	if cached then return cached end
	if not model:FindFirstChild("HumanoidRootPart") then return nil end
	local player = Players:GetPlayerFromCharacter(model)
	local body = if player then playerBody(model, player) else npcBody(model)
	cache[model] = body
	model.Destroying:Connect(function() cache[model] = nil end)
	return body
end

return Bodies
```

In `applyHit`, the reaction step becomes body calls only:

```lua
-- inside DamagePipeline.applyHit, after i-frames / parry / block / modifiers (UNTESTED)
local body = Bodies.get(victim)
if not body then return end
local now = Workspace:GetServerTimeNow()
body.lockControl(now + stunTime, move.stunSpeed or 4)
body.reaction(move.reaction or "HitFront")
if move.knockback then
	local resist = victim:GetAttribute("KnockbackResist") :: number? or 0 -- bosses: 0.5-1.0
	body.knockback(attackerRoot.Position, kbVector * (1 - math.clamp(resist, 0, 1)), move.knockback.duration)
end
```

`AirCombo.send()` from [[Launchers and Air Combo System]] becomes `Bodies.get(victim).airCurve(...)` for victims. Attacker floats still go to the attacker's client, since only players launch with their target.

## 4. NPC attackers through the same entry point

Split the remote handler in two:
1. `onActionRemote(player, moveId, seq)`: rate limit, type and NaN checks, `character = player.Character`. Then call
2. `CombatService.tryStartMove(character, moveId, opts)`: state check, cooldown and stamina, `startMove`, action token, delayed hit query, `applyHit`.

The NPC brain calls `tryStartMove(npcModel, moveId, { aim = target.Position })` directly. It gets the same rules:
- `CombatState:canDo` refuses moves while the NPC is stunned. The brain should check first, but the rule is enforced here anyway.
- The action token cancels the NPC's pending hit if a player stuns it during startup, which is how players interrupt bosses.
- Parry, block and posture on the **player** defender are judged at the server hit time with the same windows and grace ([[Ping and Parry Fairness]]). NPC startups need long, readable telegraphs (0.4-0.8 s for regular attacks; bosses at least 0.5 s for warnings and combo links [LihFolk]), because the player sees them late by their own latency.
- Hit detection for NPC attacks is a server query at the hit time against the **player's server position**, which lags the player's own view. Make dodges slightly generous against NPCs: use the dodge's server i-frames, not the client's position, as the main test ([[Dodge Dash and I-frames]]).

## 5. Pipeline differences that stay in the pipeline

| Case | Rule |
|---|---|
| Player hits NPC | Rewind the NPC like any victim: the attacker saw it interpolated in the past ([[Server Validation and Lag Compensation]]). Smaller tolerance than for a player victim, because server-owned NPC motion is smooth and known |
| NPC hits player | Server-detected at hit time, no rewind of the attacker; defender-favoured windows |
| NPC hits NPC (summons, infighting) | Server-only, no validation. Cheapest path; cap it so mobs don't farm each other |
| Armor (five kinds), poise, knockback resist | Flags and attributes both kinds can have (`ArmorKind`/`ArmorUntil`, `Poise`, `KnockbackResist`; [[Armor Types and Hyperarmor]]) |
| Combo caps and immunity | Same for both; a boss may get *extra* immunity (a stagger meter) through data, not branches |
| Loot, XP, kill credit | Outside combat: listen to a `Died` signal from the pipeline with the damage log |

## Common mistakes
- Two damage functions, `damagePlayer` and `damageNpc`, that slowly diverge on parry and i-frame rules.
- `if Players:GetPlayerFromCharacter(victim) then ... else ... end` scattered through every move.
- NPC attacks that skip the state machine (`humanoid:TakeDamage` straight from the AI). They can't be parried, interrupted or scaled.
- Treating NPC victims as "no validation needed" when the *attacker* is a player: the claim still needs reach and rewind checks.
- Firing remotes at NPC "owners" (there is no client), or applying player knockback on the server only.
- Boss-only special cases written as branches inside `applyHit` instead of data flags.
- Testing only against dummies: the player-victim path (client-applied knockback, ownership, ping) is never exercised.

## Checklist
- [ ] `Bodies.get` is the only place that knows whether a victim is a player.
- [ ] `applyHit` calls only body methods for movement, state, reaction and control lock.
- [ ] NPC brains call `tryStartMove`; NPCs have cooldowns, tokens and posture like players.
- [ ] NPC victims rewound for player attackers; NPC attacks judged with defender-favoured windows.
- [ ] Resist, armor and poise as data on any fighter.
- [ ] Every move tested against an NPC dummy and against a second client.

## Sources
- Builds on [[Combat Architecture Overview]], [[Combat State Machine]], [[Stun Hitstun and Knockback]], [[Launchers and Air Combo System]], [[NPC Knockback Juggles and Ragdoll]]
- [Roblox docs: Network ownership](https://create.roblox.com/docs/physics/network-ownership) · [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid) (`ChangeState` only on the owner) · [Animator](https://create.roblox.com/docs/reference/engine/classes/Animator) (who must play a track for it to replicate)
- [DevForum: How are NPCs in games with combat normally handled](https://devforum.roblox.com/t/how-are-npcs-in-games-with-combat-normally-handled/3059277) (server validates, clients render)
- [DevForum: Knockback difference between characters and NPCs](https://devforum.roblox.com/t/knockback-difference-between-characters-and-npcs/3168040) (the two paths behaving differently)
- LihFolk Vault V2: Combat Systems Architecture; NPC AI and Behaviour (telegraph tokens, server owns truth); Behaviour Trees Utility AI and State Machines for NPCs (global interrupts); Enemy and NPC Animation (telegraph lengths, state attributes)

Related: [[Training Dummies for Combat Testing]] · [[Ability Framework]] · [[Anti-Exploit for Combat]] · [[Combat Systems MOC]]
