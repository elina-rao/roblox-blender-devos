---
tags: [combat, projectiles, ranged, networking, server-authority, fastcast, raycast, spherecast, latency, luau, roblox-api, deepwoken]
source_confidence: medium (Roblox API members checked against the docs 2026-11-05; FastCast API from its docs site; Deepwoken numbers from the community wiki, patch-dependent; DevForum threads are opinion; the Luau below is untested)
updated: 2026-11-05
---
# Projectiles in Melee PvP

> [!tldr]
> - In a melee-first game a projectile is a **gated tool**, not a second main weapon. Deepwoken fires real projectiles mostly from **criticals on 3 to 7 s cooldowns**, with **damage falloff over distance** (documented, community wiki). Copy the gating, not just the gun.
> - Simulate projectiles as **maths plus casts**, never as unanchored parts with `Touched`. Use closed-form motion `p(t) = p0 + v0·t + ½·a·t²` and cast from last position to new position each step (`Raycast` for thin shots, `Spherecast` for fat ones).
> - Hit model for travel-time projectiles: **the server simulates and decides; every client draws its own copy** from `(origin, velocity, gravity, start time)`. Fast-forward the server copy by the shooter's one-way latency, **capped at about 0.15 s**, so the shot starts where the shooter saw it leave.
> - **Hitscan** (pistol blast, point-blank shotgun) is just a melee-style hit claim: a server raycast with target rewind from [[Server Validation and Lag Compensation]].
> - Casts miss what they **start inside**. At spawn, run an overlap query at the muzzle and a ray from the head to the muzzle (point-blank and wall-clip cases).
> - **Parrying a projectile negates it; the shooter takes the 0.40 s parry stun only within 10 studs; a parry never reflects** (reflecting is a counter's job). Decided 2026-11-05, section 7.
> - **FastCast** is the best-known Roblox projectile library, but its author no longer maintains it. A community fork (FastCast2) exists. Its core loop is the same as the sketch below. Read it; you don't need it for a handful of crit projectiles.

Revised 2026-11-05: **projectile parry rule decided** (section 7): a parry negates the shot, the shooter is stunned 0.40 s only within 10 studs, and only reflect counters send shots back ([[Kit Showcase]] #14). Consistent with [[Block Parry and Posture]], [[Choosing Parry and Feint Values for Roblox]] and [[Counter Stances and Reversals]].

Canonical name: `FireProjectile` is `Intent` verb Attack (server derives the origin); `ProjectileEnded` and hittable spawns are `CombatEvents` records; `ProjectileVisual` is a `CombatFx` record for cosmetic projectiles only; see [[Combat Network Protocol]].

Labels: **Docs** (Roblox Creator Docs, checked 2026-11-05) · **Documented** (game wiki) · **Measured** · **Rule of thumb** · **Unverified**.

## 1. Where projectiles fit in a melee-first game

| Pattern | Example | What gates it | Lesson |
|---|---|---|---|
| Melee weapon with a ranged **critical** | Deepwoken rifle crit: projectile at 1.35x, 3 s cooldown; bow crit: drawn shot at 1.25x, 7 s; greatcannon crit: shockwave then aimable explosive ball, 7 s; all with damage falloff (Documented) | Cooldown + falloff | The ranged threat appears every few seconds, never as a stream |
| Off-hand gun on **M2** | Deepwoken off-hand pistol: 5 s cooldown, base damage −20 %, no real bullet unless a talent allows it (Documented) | Cooldown + talent gate + windup too long to combo | A side tool that interrupts, doesn't win trades |
| Gun as the main weapon | Deepwoken single pistol: 4 or 6 rounds, **0.5 s per round** to reload, reload slows the player greatly (Documented) | Ammo + vulnerable reload | Reload is the punish window, like endlag on a heavy |
| Ability projectiles | Blox Fruits gun skills ignore reload but have cooldowns (Documented) | Cooldown | Same as any skill in [[Ability Framework]] |
| Ranged class in a melee game | Mordhau bows: drop the bow when hit in melee; longbow aim drifts if held (Documented, Mordhau wiki) | Melee punishes the archer hard | Range must lose up close |

Rule of thumb: for your game, treat each ranged attack as a **move in the move data**, with startup, cooldown, posture damage and a hit model, exactly like an M1 or critical. Then it inherits all the existing rules (state machine, stun, feint, parry). The design side is in [[Ranged Weapons in Melee Games]].

## 2. Travel time vs hitscan

| | Hitscan (instant ray) | Travel time (simulated projectile) |
|---|---|---|
| Defender's answer | None after the shot; must react to the **windup** | Dodge, side-step or jump the shot in flight |
| Latency | Like melee: needs target rewind | Server-simulated shots are fair to the victim; the shooter must lead |
| Fits a parry game? | Only at short range, with a readable windup | Yes: the shot is a visible, reactable object |
| Cost | One cast | A cast per step per projectile (cheap at our counts) |
| Use for | Pistol blast within about 10 studs, shotgun cone | Crit shots, arrows, cannonballs, thrown weapons |

Deepwoken's wiki notes that gun hitboxes are thin "like a pencil", so players **jump over shots** (Documented, community wiki). A thin projectile is a skill check for both sides; a fat one (radius 1 to 1.5 studs) is forgiving for the shooter. Pick per weapon and say it in the visual: thin tracer for thin hitbox, big glowing ball for big radius.

## 3. Network models

| Model | Shooter feels | Victim feels | Exploit surface | Use |
|---|---|---|---|---|
| **Server simulates, clients draw** (recommended for travel-time shots) | Small delay unless fast-forwarded; must lead moving targets | Fair: hit where the server sees you | Small: client only sends origin and direction | Crit shots, cannonballs, arrows |
| Client simulates and claims the hit, server checks plausibility | Hits land where aimed | Sometimes hit after reaching cover | Larger; needs strong checks | Fast bullets in shooter games, not ours |
| Client first, then server (client owns a short first segment, server takes over) | Instant | Mostly fair | Medium | Proposed on DevForum for large non-hitscan games; more complex (Unverified) |
| Hitscan with target rewind | Hits land where aimed | Bounded unfairness (rewind cap) | Small if capped | Short pistol blasts |

What the DevForum threads found (opinion, several years old):
- Running the hit test on the server and only a **cosmetic copy on clients** is the common setup. The persistent problem: the server ray hits while a client's copy visibly misses, or the reverse, because each machine sees the target at a different time.
- **Fast-forward by elapsed time:** the server advances a new shot along its arc by the time since the client fired, and **casts the skipped segment first** so the shot can't pass through a wall during the skip. Implausibly old shots are rejected.
- **Recompute for the victim:** one author fixed "it hit me but looked like a miss" by letting the targeted client recompute origin and direction instead of receiving the server's values.
- **Blend, don't snap:** draw other players' projectiles moving toward the authoritative path rather than teleporting them.
- Extrapolating the shooter's position by ping worked at about 40 ms and overshot badly at 200 ms or more.

### Leading targets under latency
- With server-simulated shots, the shooter aims at a target they see roughly `victim ping/2 + interpolation + shooter ping/2` in the past, then the shot flies. At 150 ms total and walk speed 16, that is about 2.4 studs of extra lead on top of travel time (Derived).
- Ways to help without trusting the client: a slightly **bigger projectile radius** than the visual (0.3 to 0.5 studs), mild **aim assist** toward the lead point for slow shots, and the capped fast-forward. Don't rewind targets for travel-time shots: the victim could see it coming, so server truth is fair.
- For AI and turrets, the lead and ballistic-angle formulas are in LihFolk "Projectiles and Ballistics" (sections 2 and 3).

## 4. FastCast in one paragraph (Docs: FastCast API site)

FastCast simulates bullets as raycast segments instead of physics parts. You create a caster, configure a `FastCastBehavior` (`RaycastParams`, `Acceleration`, `MaxDistance`, `CanPierceFunction`, `HighFidelityBehavior` and `HighFidelitySegmentSize`, plus cosmetic bullet options `CosmeticBulletTemplate`, `CosmeticBulletProvider` for PartCache, `CosmeticBulletContainer`, `AutoIgnoreContainer`), and fire with origin, direction and velocity. Events: `LengthChanged` (move your visual), `RayHit`, `RayPierced` (only with a pierce function) and `CastTerminating` (clean up the visual here, not in `RayHit`). The docs warn to connect events **once**, not per shot. The original author stopped maintaining it; the GitHub docs are outdated (a DevForum reply), and FastCast2 is an unofficial continuation. **Decision for us:** a melee game fires a few projectiles per minute per player, so a 100-line module you own (below) is simpler than a dependency. Revisit if you add rapid-fire weapons.

## 5. Server validation for a fire request

Check in this order (cheapest first). All of it is the server's job; the client sends only an intent ([[Anti-Exploit for Combat]]).

1. **Types and NaN:** `typeof(x) == "Vector3"`, each component equal to itself, direction magnitude in `[0.99, 1.01]` (NaN fails both comparisons).
2. **Weapon and state:** the spec comes from the server's record of the equipped weapon (an attribute the server set), never from the remote. The [[Combat State Machine]] allows firing (not stunned, not mid-swing, not reloading).
3. **Cooldown, ammo, rate:** server timestamps only ([[Cooldowns Stamina and Resources]]).
4. **Origin:** within about 4 studs of the server's head position, plus `speed × one-way ping` for a moving shooter.
5. **Direction:** for mouse-aimed shots, any direction is legal; for "fire forward" moves, within ±30° of the server facing.
6. **Spawn checks:** a ray from the head to the muzzle (shot fired through a wall hits the wall); an overlap at the muzzle (point-blank target).

## 6. Server projectile service (strict Luau, untested)

```lua
--!strict
-- ServerScriptService/Combat/ProjectileService.luau   (UNTESTED sketch)
-- Server simulates and decides; clients draw their own copies from the broadcast.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local FireRemote = Remotes:WaitForChild("FireProjectile") :: RemoteEvent
local VisualRemote = Remotes:WaitForChild("ProjectileVisual") :: UnreliableRemoteEvent -- cosmetic spawn
local EndRemote = Remotes:WaitForChild("ProjectileEnded") :: RemoteEvent -- reliable: where it stopped

export type Spec = {
	speed: number, gravity: number, radius: number, -- radius 0 = raycast
	maxRange: number, maxTime: number,
	damage: number, falloffStart: number, falloffEnd: number, minMult: number,
	cooldown: number,
}

-- Starting values (rule of thumb). Keys are set by the server on equip as the "RangedSpec" attribute.
local SPECS: { [string]: Spec } = {
	RifleCrit = { speed = 200, gravity = 0, radius = 0.5, maxRange = 140, maxTime = 1.2,
		damage = 22, falloffStart = 25, falloffEnd = 90, minMult = 0.5, cooldown = 3 },
	CannonBall = { speed = 85, gravity = 25, radius = 1.4, maxRange = 150, maxTime = 3,
		damage = 25, falloffStart = 15, falloffEnd = 80, minMult = 0.4, cooldown = 7 },
}

type Shot = {
	id: number, shooter: Player, shooterChar: Model, spec: Spec,
	origin: Vector3, velocity: Vector3, accel: Vector3,
	t0: number, last: Vector3, travelled: number, params: RaycastParams,
}

local MAX_LEAD = 0.15     -- s: cap on fast-forward for the shooter's latency
local ORIGIN_SLACK = 4    -- studs from the server head position
local active: { Shot } = {}
local nextFireAt: { [Player]: number } = {}
local nextId = 0

local ProjectileService = {}

-- Wire this to your one applyHit (block, parry, i-frames are resolved there).
ProjectileService.onHit = function(_shooter: Player, _target: Model, _damage: number, _at: Vector3) end

local function finiteVec(v: Vector3): boolean
	return v.X == v.X and v.Y == v.Y and v.Z == v.Z
		and math.abs(v.X) < 1e5 and math.abs(v.Y) < 1e5 and math.abs(v.Z) < 1e5
end

local function characterOf(inst: Instance): Model?
	local m = inst:FindFirstAncestorOfClass("Model")
	while m and not m:FindFirstChildOfClass("Humanoid") do
		m = m:FindFirstAncestorOfClass("Model")
	end
	return m
end

local function falloff(spec: Spec, dist: number): number
	if dist <= spec.falloffStart then return 1 end
	local a = math.clamp((dist - spec.falloffStart) / math.max(spec.falloffEnd - spec.falloffStart, 1e-3), 0, 1)
	return 1 + (spec.minMult - 1) * a
end

local function positionAt(s: Shot, t: number): Vector3
	return s.origin + s.velocity * t + s.accel * (0.5 * t * t)
end

local function hitTarget(s: Shot, target: Model, at: Vector3)
	local hum = target:FindFirstChildOfClass("Humanoid")
	if target ~= s.shooterChar and hum and hum.Health > 0 then
		ProjectileService.onHit(s.shooter, target, s.spec.damage * falloff(s.spec, s.travelled), at)
	end
end

-- Advances one shot to time `now`. Returns true when the shot is finished.
local function step(s: Shot, now: number): boolean
	local t = math.min(now - s.t0, s.spec.maxTime)
	local pos = positionAt(s, t)
	local seg = pos - s.last
	if seg.Magnitude > 1e-4 then
		local result = if s.spec.radius > 0
			then Workspace:Spherecast(s.last, s.spec.radius, seg, s.params)
			else Workspace:Raycast(s.last, seg, s.params)
		if result then
			s.travelled += (result.Position - s.last).Magnitude
			local target = characterOf(result.Instance)
			if target then hitTarget(s, target, result.Position) end
			EndRemote:FireAllClients(s.id, result.Position)
			return true
		end
		s.travelled += seg.Magnitude
		s.last = pos
	end
	if t >= s.spec.maxTime or s.travelled >= s.spec.maxRange then
		EndRemote:FireAllClients(s.id, pos)
		return true
	end
	return false
end

FireRemote.OnServerEvent:Connect(function(player: Player, origin: unknown, dir: unknown)
	if typeof(origin) ~= "Vector3" or typeof(dir) ~= "Vector3" then return end
	if not finiteVec(origin) or not finiteVec(dir) then return end
	local mag = dir.Magnitude
	if mag < 0.99 or mag > 1.01 then return end

	local char = player.Character
	local head = char and char:FindFirstChild("Head")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (char and head and head:IsA("BasePart") and hum and hum.Health > 0) then return end
	-- TODO: ask the combat state machine whether this character may fire now.

	local specName = char:GetAttribute("RangedSpec")
	local spec = if typeof(specName) == "string" then SPECS[specName] else nil
	if not spec then return end

	local now = Workspace:GetServerTimeNow()
	if now < (nextFireAt[player] or 0) then return end
	local lead = math.clamp(player:GetNetworkPing() / 2, 0, MAX_LEAD) -- GetNetworkPing is round trip
	if (origin - head.Position).Magnitude > ORIGIN_SLACK + head.AssemblyLinearVelocity.Magnitude * lead then
		return
	end
	nextFireAt[player] = now + spec.cooldown

	local params = RaycastParams.new()
	params.ExcludeInstances = { char } -- the equipped weapon lives inside the character, so it is excluded too

	-- Spawn check 1: a wall between the head and the muzzle stops the shot at the wall.
	local wall = Workspace:Raycast(head.Position, origin - head.Position, params)
	if wall then return end -- or spawn an impact effect at wall.Position

	nextId += 1
	local s: Shot = {
		id = nextId, shooter = player, shooterChar = char, spec = spec,
		origin = origin, velocity = dir * spec.speed, accel = Vector3.new(0, -spec.gravity, 0),
		t0 = now - lead, last = origin, travelled = 0, params = params,
	}

	-- Spawn check 2: casts miss targets they start inside, so overlap at the muzzle first.
	local op = OverlapParams.new()
	op.ExcludeInstances = { char }
	for _, part in Workspace:GetPartBoundsInRadius(origin, math.max(spec.radius, 0.5), op) do
		local target = characterOf(part)
		if target then
			hitTarget(s, target, origin)
			EndRemote:FireAllClients(s.id, origin) -- ends the shooter's predicted copy too
			return
		end
	end

	-- Cosmetic broadcast to everyone except the shooter (who already drew a predicted copy).
	for _, other in Players:GetPlayers() do
		if other ~= player then
			VisualRemote:FireClient(other, s.id, origin, s.velocity, spec.gravity, s.t0)
		end
	end

	-- Catch up the lead in one step, casting the skipped segment (no wall skipping).
	if not step(s, now) then
		table.insert(active, s)
	end
end)

RunService.Heartbeat:Connect(function()
	local now = Workspace:GetServerTimeNow()
	for i = #active, 1, -1 do
		local s = active[i]
		if not s.shooterChar.Parent or step(s, now) then
			table.remove(active, i)
		end
	end
end)

Players.PlayerRemoving:Connect(function(p: Player)
	nextFireAt[p] = nil
end)

return ProjectileService
```

Notes on the sketch:
- The client draws its copy with the same `positionAt` from `(origin, velocity, gravity, t0)`. Use `Workspace:GetServerTimeNow() - t0` as elapsed time, so a late packet starts the visual **mid-flight**, not at the muzzle. Remove it on `ProjectileEnded`, or at max time if that message never arrives.
- The payload is 3 numbers and 2 vectors, well under the **1,000-byte limit** for `UnreliableRemoteEvent` payloads (Docs, via LihFolk).
- **Projectile parry:** resolve it in `onHit` → `applyHit` like any hit. A parry **negates** the shot, with the shooter stunned only within 10 studs (section 7); reflecting (spawn a new shot owned by the defender) is reserved for reflect counters. Elden Ring's Storm Wall skill deflects projectiles with a 10 f (333 ms) window ([[Parry Systems Across Games - Numbers]]).
- Many shots at once (shotgun pellets): send one seed and derive pellet directions on every machine, as LihFolk recommends.

## 7. Parrying a projectile (decided 2026-11-05)

| Case | Result |
|---|---|
| Parry inside the window against a projectile hit (`Projectile` tag; travel-time shot or hitscan) | The shot is **negated**: no damage, no posture, no hitstun. The defender gets the normal parry reward (whiff cooldown refunded, auto-parry window, posture restore) |
| Shooter within **10 studs** of the parrier when the server resolves the parry (root to root, server positions) | Shooter takes the game-wide **0.40 s** parried-attacker stun, as on a melee parry |
| Shooter beyond 10 studs | **No stun** and no posture to the shooter |
| Volley (several shards) | Each shard is parried separately, like the hits of a multi-hit melee move; the refunded cooldown lets the defender parry the next one |
| Reflect | **A parry never reflects.** Sending a shot back is a counter shape (reflect or aura) with its own window and a `Reflect` response ([[Counter Stances and Reversals]]), priced +2 in [[Power Budget and Kit Balancing]]. The reflected shot becomes a new shot owned by the reflector and can't be reflected again |

Why: the 0.40 s stun exists so the parrier's fastest swing lands first ([[Choosing Parry and Feint Values for Roblox]]: stun ≥ M1 startup + reach + latency margin). Past about 10 studs no M1 or lunge reaches the shooter inside 0.40 s, so a stun would only lock out a player who may not even see the parry happen. 10 studs is the hitscan band in section 2 (point-blank blasts), where the parrier can still punish. Free reflects on every parry would turn every projectile into a liability and make the reflect counters in [[Counter Stances and Reversals]] pointless.

Server: in `applyHit`, after a parry on a hit with `kind = "Projectile"`, apply the attacker stun only when `(attackerRoot.Position - victimRoot.Position).Magnitude <= PROJECTILE_PARRY_STUN_RANGE` (10). Melee hits keep the stun at any distance.

## Common mistakes
- Unanchored projectile parts with `Touched`. They tunnel through thin walls at speed, replicate as physics, and fire on the network owner.
- Trusting the client's spec, damage or cooldown. The server picks the spec from the equipped weapon.
- No spawn checks, so point-blank shots pass through the target and shots fired with the muzzle inside a wall appear on the other side.
- Fast-forwarding without casting the skipped segment, so high-ping shooters skip through walls.
- Uncapped fast-forward. A 400 ms player's shots then appear 400 ms down range.
- Rewinding targets for slow projectiles. The victim could see it coming, so the server's present is the fair truth.
- Deleting the cosmetic bullet on `RayHit` in FastCast instead of `CastTerminating` (the docs say `RayHit` is not guaranteed).
- Connecting caster events per shot instead of once.
- Ranged damage with no falloff and no cooldown in a melee game, so the best strategy is to back off and shoot.
- GPO's wiki lists a bug where bullets visibly hit on the client and don't register on moving targets: the classic sign of client visuals and server hits disagreeing. Test with two clients and lag.

## Checklist
- [ ] Every ranged attack is a move in move data (startup, cooldown, posture, hit model, radius, speed, gravity, falloff).
- [ ] Server simulates travel-time shots; clients draw from `(origin, velocity, gravity, t0)`.
- [ ] Fire request: types, NaN, unit direction, server-side spec, state, cooldown, origin slack.
- [ ] Spawn: head-to-muzzle ray and muzzle overlap.
- [ ] Fast-forward capped at 0.15 s and the skipped segment is cast.
- [ ] Hitscan shots use the target rewind and reach checks from [[Server Validation and Lag Compensation]].
- [ ] Hits go through the single `applyHit` (parry, block, i-frames).
- [ ] Projectile parry negates; shooter stun only within 10 studs; no reflect except from reflect counters (section 7).
- [ ] Two-client test at 50, 150 and 250 ms: count "looked like a hit, wasn't" and the reverse.

## Related
[[Combat Systems MOC]] · [[Ranged Weapons in Melee Games]] · [[Hitbox Design]] · [[Server Validation and Lag Compensation]] · [[Network Feel and Latency Budgets]] · [[Client Prediction of Combat Feedback]] · [[Replicating VFX and Sounds]] · [[Anti-Exploit for Combat]] · [[Ability Framework]] · [[Beam Attacks and Explosions]]

## Sources
- Roblox docs: [RaycastParams](https://create.roblox.com/docs/reference/engine/datatypes/RaycastParams) (ExcludeInstances, IncludeInstances, FilterDescendantsInstances, checked 2026-11-05), [WorldRoot](https://create.roblox.com/docs/reference/engine/classes/WorldRoot) (Raycast, Spherecast, GetPartBoundsInRadius), [Player:GetNetworkPing](https://create.roblox.com/docs/reference/engine/classes/Player#GetNetworkPing), [UnreliableRemoteEvent](https://create.roblox.com/docs/reference/engine/classes/UnreliableRemoteEvent)
- FastCast API docs: [Caster](https://etithespir.it/FastCastAPIDocs/fastcast-objects/caster/), [FastCastBehavior](https://etithespir.it/FastCastAPIDocs/fastcast-objects/fcbehavior/); maintenance status from the [FastCast2 README](https://weenachuangkud.github.io/FastCast2) and the [FastCast DevForum thread](https://devforum.roblox.com/t/making-a-combat-game-with-ranged-weapons-fastcast-may-be-the-module-for-you/133474)
- DevForum: [Projectile replication delay compensation with FastCast](https://devforum.roblox.com/t/projectile-replication-delay-compensation-with-fastcast/486679), [Projectile compensation (FastCast)](https://devforum.roblox.com/t/projectile-compensation-fastcast/2850132), [How to make good bullet projectiles?](https://devforum.roblox.com/t/2700568)
- Deepwoken Wiki (MediaWiki API, 2026-11-05): [Guns](https://deepwoken.fandom.com/wiki/Guns), [Pistols](https://deepwoken.fandom.com/wiki/Pistols), [Greatcannons](https://deepwoken.fandom.com/wiki/Greatcannons), Template:DefaultCrit (rifle, bow, pistol, greatcannon crits)
- Grand Piece Online Wiki: [Guns](https://grand-piece-online.fandom.com/wiki/Guns) (bugs section); Blox Fruits Wiki: [Guns](https://blox-fruits.fandom.com/wiki/Guns)
- LihFolk Vault V2: "Projectiles and Ballistics" (closed-form motion, swept casts, spawn overlap, validation table, seeds for pellets)
