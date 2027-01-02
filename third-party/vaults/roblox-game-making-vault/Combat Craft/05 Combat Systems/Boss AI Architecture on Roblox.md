---
tags: [combat, bosses, npc, ai, state-machine, behaviour-tree, server-authority, network-ownership, latency, animation, hitbox, luau, performance]
source_confidence: medium (Roblox API members from the docs and this vault's checked notes; architecture from the LihFolk NPC AI notes and DevForum threads 2024-2025 that often disagree; the latency-shifted hit check is our design and untested; all code UNTESTED, not run or type-checked in Studio)
updated: 2026-11-05
---
# Boss AI Architecture on Roblox

> [!tldr]
> - **Four layers:** perception, decision and action run on the **server**; presentation (animation, glyphs, markers, sounds, VFX) runs on **every client**. The server sends one message per cast, *"boss X starts move M at server time t0, speed s, aimed at player P"*, and clients play it. That is the LihFolk pattern, and the one most DevForum answers converge on.
> - **Decision layer = a hierarchical state machine with global interrupts** (Dead, Staggered, PhaseShift), checked above every state, plus a **pattern bag** for move choice and a **follow-up queue** for trigger strings (Duke's Strong Left → golem attacks). A behaviour tree is only worth it for long scripted multi-step behaviour. Never `task.wait` inside a state; store timestamps.
> - **Moves run through the same `CombatService.tryStartMove` as players** ([[One Combat Path for Players and NPCs]]). Hit times come from **data timers** ([[Move Data Schema]]), not server animation markers, which are unreliable on the server ([[Server-side Animation Markers and Clip Timing]]). Boss-only fields (telegraph start, aim lock, punish window, answer glyph, danger) live in a sibling `BossMoves` table, validated at load.
> - **Who the boss "sees":** server positions only, never client reports. The server sees each player about half a round trip behind their own view, so: lock aim at the commit point, don't lead melee aim, and judge hits **defender-side**. Our proposal is to run each target's hit check `min(ping/2, 0.125)` s after the data hit time, so the server has the movement the player made up to that moment [Ours, untested].
> - **Body:** server-owned (`SetNetworkOwner(nil)` after `CanSetNetworkOwnership()`), turned by an `AlignOrientation` whose target stops updating at the aim lock. Giant bosses can use an anchored root moved by CFrame with an `AnimationController` rig. Clients play the clips from `t0`, skipping ahead by the elapsed time with `AnimationTrack.TimePosition`, so pose and server hit line up in server time.
> - **Performance:** one boss is cheap. The costs are adds, projectiles, server-side VFX (don't), per-frame hit queries (query only at hit times) and huge part counts. In one DevForum thread, a 2,000-moving-part model delayed server animation and hitboxes.

Revised 2026-11-05: retired "super armor" wording replaced with the five armor kinds, as found by [[Armor Types and Hyperarmor]].

Labels: **[Docs]** Roblox creator docs · **[LihFolk]** LihFolk vault (one production game) · **[DevForum]** forum threads, anecdotal · **[Ours]** our design · **[Rule of thumb]** · **[Unverified]**.

Design side: [[Boss Combat Design]], [[Boss Telegraphs and Fairness]], [[Multiplayer Boss Scaling and Aggro]].

## 1. What runs where

| Layer | Runs on | Job | Notes |
|---|---|---|---|
| Perception | Server | Who is in the arena, alive, visible, how far; who hurt me | Arena volume check plus a line-of-sight raycast for ranged picks. Never client data |
| Decision | Server | State, target, next move | HFSM + pattern bag + threat ([[Multiplayer Boss Scaling and Aggro]]) |
| Action | Server | Turn, move, start moves, run hit timing, apply hits | `tryStartMove` → data timers → `applyHit` |
| Presentation | Clients | Clips, glyphs, ground markers, sounds, VFX, HP and posture bars | Driven by the cast message plus attributes (`BossState`, `BossPhase`, `Posture`, `StunUntil`) |

DevForum threads agree that **hit logic belongs on the server** so exploiters can't move it. They disagree about animation. One side says to play boss animations on the server so hitboxes line up. The other points out that server-played animations replicate keyframes to clients anyway, so client playback costs nothing extra and looks better [DevForum 2024, 2025]. The LihFolk production setup sends a compact state message and lets each client animate and draw everything [LihFolk]. **We do the same:** the server never needs the animated limbs, because hit shapes are data relative to the root.

## 2. Decision layer

### 2.1 Pick the cheapest technique that expresses the fight

| Technique | Use for the boss | Avoid when |
|---|---|---|
| FSM | Mobs: idle, chase, attack, return | More than ~6 states that all need the same interrupts |
| **HFSM** (our default) | Global interrupts once at the top; casting, punish and reposition below | n/a |
| Pattern bag (inside the Choose state) | Move choice per phase | n/a |
| Follow-up queue | Trigger strings ("after Strong Left, 3 golem moves") | Long scripted cutscene-like sequences |
| Behaviour tree | Multi-step scripted behaviour with fallbacks (approach → wind-up → strike → retreat, with branches) | You only need modes; a BT then adds authoring and debug cost [LihFolk] |
| Utility scoring | Target choice, "reposition or attack" | Strict sequences |
| Scripted sequence | Intros, phase transitions | Anything interactive |

One DevForum poster runs a **queue-based** state machine (push/pop states) so the AI can plan a few steps ahead, and keeps the logic separate from the data so one data model drives several difficulty scripts [DevForum]. Our follow-up queue is the small version of that idea.

### 2.2 States

```
            ┌─────── global interrupts (checked first every tick) ───────┐
            │ Dead  ←  Health <= 0                                       │
            │ Staggered ← StunUntil > now (posture break, interrupts)    │
            │ PhaseShift ← pendingPhase and not mid-cast                 │
            └────────────────────────────────────────────────────────────┘
Intro → Choose → Cast → Punish → Choose …
          ↘ Reposition ↗          ↘ (anti-greed move if a player is still close)
```

- **Choose** picks a target (threat), then a move (follow-up queue first, then the bag, filtered by range). With no valid move, it goes to **Reposition**.
- **Cast** turns toward the target until the **aim lock**, then holds that facing. `CombatService` runs the hits on data timers.
- **Punish** is the boss's opening. Its length is **not** scaled by phase speed (faster phases may give *longer* openings, like the Ferryman [Wiki via [[Boss Combat Design]]]).
- **Staggered** cancels the cast: bumping the action token cancels pending hits ([[Combat State Machine]]), and the brain's own token cancels the aim getter.
- **PhaseShift** sets `Untouchable`, swaps the pool, knocks players back, and only then hands back to Choose. Hazards begin after it [LihFolk].

## 3. Moves: one clock, data timers

- **One clock:** `Workspace:GetServerTimeNow()` for everything shared (cast start, `StunUntil`, punish end) [Docs].
- **Hit times come from `MoveDef.hits[i].at`**, divided by the playback speed ([[Hit Timing - Markers vs Timers]]). Server markers fire late on first play and sometimes stop on long-running servers ([[Server-side Animation Markers and Clip Timing]]). A boss server runs for hours, so this matters more for bosses than for anyone.
- **Boss-only data** sits in a sibling table keyed by move id, so the main `MoveDef` shape stays shared:

| Field | Meaning | Validated against |
|---|---|---|
| `tele` | When the glyph and marker appear (s from cast start) | `(firstHit − tele) / speed ≥ 0.5` for every phase speed |
| `lock` | When aim and facing freeze | `firstHit − lock ≥ 0.45` |
| `firstHit` | Copy of `MoveDef.startup` | Must equal it |
| `endAt` | When the move's own recovery ends | > last hit |
| `punish` | Open time after `endAt` (not speed-scaled) | 0.6 to 1.5 s band, or tagged "no opening" |
| `minRange`, `maxRange` | Range filter for the bag | n/a |
| `answer`, `danger` | Glyph to show, 1 to 3 stars | `answer` matches the `MoveDef` tags (e.g. `Dodge` implies `Unblockable` and not `Parryable`) |
| `aimMode` | `"Facing"` (hit at root CFrame) or `"Ground"` (hit at the locked position) | n/a |
| `followUps`, `followCount` | Trigger strings | Every follow-up exists in the phase |

## 4. Who the boss sees: targeting with latency

| Fact | Consequence |
|---|---|
| Player characters are client-simulated; the server gets their position about half a round trip late (plus buffering) | The boss aims at where the player *was* in their own timeline |
| Clients see the boss about half a round trip late (plus interpolation) | Their reaction starts late ([[Boss Telegraphs and Fairness]] section 2.2) |
| `Player:GetNetworkPing()` is round-trip seconds and client-influenced [Docs] | Use it only on the server, clamped (0 to 0.3 s), for grace windows ([[Network Feel and Latency Budgets]]) |

Rules:
1. **Aim from server positions; lock at `lock`.** After the lock the boss stops turning, and `Ground` moves keep the locked point.
2. **Don't lead melee aim.** Projectiles may lead a little (cap it), because travel time is visible and dodgeable.
3. **Defender-side hit timing** [Ours, untested]. The player sees the blow land at `t0 + firstHit` (their client skips ahead to server time). Their position *at that moment of their timeline* reaches the server about `ping/2` later. So evaluate each target's hit `min(ping/2, 0.125)` s after the data hit time, against that target only. For an AoE, schedule one deferred check per target. The cost is that damage on high-ping players registers up to 125 ms later, which they can't see anyway.
4. **I-frames and parry windows** for boss hits start at server receive time, with ping-scaled grace ([[Ping and Parry Fairness]]).
5. **Hit shapes slightly smaller than the visual marker** (about 0.5 to 1 stud of grace [Rule of thumb]).
6. **Perception filters:** alive, not knocked, inside the arena volume, and for ranged picks a line-of-sight raycast from the boss's head. A boss that targets a player outside the sealed arena is an exploit lever.

## 5. Animation and hitbox sync

| Piece | Who | How |
|---|---|---|
| Clip playback | Every client | On the cast message: `track:Play(0.05, 1, speed)`, then `track.TimePosition = (GetServerTimeNow() − t0) × speed`. That skips the part of the wind-up that latency already ate, so the release lands at the server's hit time |
| Glyph, marker, sound | Every client | Scheduled at `t0 + tele / speed`; the marker uses `MoveDef.hits[i].shape`, the same shape the server queries |
| Hit query | Server | At the data hit time (+ defender shift): `Workspace:GetPartBoundsInBox(root.CFrame × offset, size, params)` against player hurtboxes ([[Hitbox Design]]) |
| Facing | Server | The `AlignOrientation` target is updated each frame until the lock, then frozen |
| Root travel (lunges, teleports) | Server | Move the root on the server (`AlignPosition` or, for teleports, `PivotTo`). Clips keep travel on a child joint, because the Animator doesn't apply the root's keyframe pose [LihFolk] |

- **Streaming:** if `StreamingEnabled` is on, the boss model must exist on clients when the cast arrives. Set the boss model's `ModelStreamingMode` to `Persistent` [Docs], or the clients will drop the message.
- **Track loading:** a freshly loaded track can report `Length` 0 until its asset loads. Preload boss clips at arena entry with `ContentProvider:PreloadAsync` [Docs], then set `TimePosition` after `Play` [Unverified: timing of the first set on a just-loaded track].
- **Hit reactions on the boss** are cosmetic and client-side; the server only sets `StunUntil` and `Posture`.
- **Visual-only parts** (orbiting pieces, cloth, lanterns) are spun client-side in code, not keyed into clips [LihFolk].

## 6. Body and network ownership

- **Humanoid boss (R6-sized to ~3× scale):** server-owned. Run `root:SetNetworkOwner(nil)` after checking `CanSetNetworkOwnership()`, and again after anything that rebuilds the assembly ([[NPC Knockback Juggles and Ragdoll]]). Bosses resist knockback through `KnockbackResist` and lower mover forces.
- **Giant boss (Primadon-scale):** an anchored root moved by server CFrame (`PivotTo`) and an `AnimationController` + `Animator` rig (no Humanoid). Anchored assemblies are always server-owned and never collide-push players into the void [Docs: ownership]. Ground-fit with a downward raycast.
- **Never lend a boss to a client.** Lending ownership to the fighter is only for training dummies ([[Training Dummies for Combat Testing]]).
- **Armor (one of the five kinds in [[Armor Types and Hyperarmor]]), poise and phase invulnerability are attributes** (`ArmorKind`/`ArmorUntil`, `Untouchable`, `Poise`) that `applyHit` reads. They aren't branches in the brain ([[One Combat Path for Players and NPCs]] section 5).

## 7. Performance

| Lever | Rule | Source |
|---|---|---|
| Think rate | Choose and Reposition at about 10 Hz; Cast ticks every Heartbeat (it's one boss, and the lock time needs precision) | [LihFolk] 5-10 Hz for mobs |
| Hit queries | One spatial query per hit event, never per frame | [[Hitbox Design]] |
| Animation | Client playback; no server Animator work for the boss | [DevForum], [LihFolk] |
| VFX | Never created on the server ([[Replicating VFX and Sounds]]) | Vault rule 10 |
| Projectiles | Server-simulated data with client visuals ([[Projectiles in Melee PvP]]) | n/a |
| Adds | Pool them; they use the mob brain at 5-10 Hz with attack tokens | [LihFolk] |
| Part count | Keep moving parts low. A 2,000-moving-part model overloaded the physics step and delayed the server-side animation and hitbox against what clients saw | [DevForum 2025] |
| Messages | One reliable cast message per move; attributes for state. Cosmetic per-frame data (e.g. a laser sweep angle) on an `UnreliableRemoteEvent` (payload ≤ 1,000 bytes) | [[API Facts Checked]] |

## 8. Sketch (UNTESTED)

Assumptions: `CombatService.tryStartMove(model, moveId, opts): boolean` from [[One Combat Path for Players and NPCs]], extended so that `opts.speed` scales the data timers and `opts.getAim()` is read at hit time for `Ground` moves. `Threat` is the module in [[Multiplayer Boss Scaling and Aggro]]. The phase health floor is applied by `applyHit` through `BossBrain.clampDamage`.

```lua
--!strict
-- ReplicatedStorage/Combat/MoveData/BossMoveTypes.luau  (UNTESTED sketch)
-- Boss-only fields that sit beside MoveDef (same move id). Pure data, Lune-friendly.
export type Answer = "Any" | "ParryDodge" | "BlockDodge" | "Dodge" | "Jump" | "Crouch" | "NoAttack" | "Avoid"

export type BossMoveExtra = {
	tele: number,        -- glyph/marker time, s from cast start at base speed
	lock: number,        -- aim/facing freeze time
	firstHit: number,    -- must equal MoveDef.startup
	endAt: number,       -- end of the move's own recovery
	punish: number,      -- opening after endAt; NOT scaled by phase speed
	minRange: number,
	maxRange: number,
	answer: Answer,
	danger: number,      -- 1..3
	aimMode: "Facing" | "Ground",
	followUps: { string }?,
	followCount: number?,
}

export type Phase = { name: string, at: number, pool: { string }, speed: number, antiGreed: string? }

local M = {}

-- Fails hard on telegraph rules for every phase speed (call at load and in CI).
function M.validate(phases: { Phase }, moves: { [string]: BossMoveExtra }): { string }
	local errors: { string } = {}
	for _, phase in phases do
		for _, id in phase.pool do
			local m = moves[id]
			if not m then
				table.insert(errors, `{phase.name}: unknown move {id}`)
				continue
			end
			if (m.firstHit - m.tele) / phase.speed < 0.5 then
				table.insert(errors, `{phase.name}/{id}: telegraph under 0.5 s at speed {phase.speed}`)
			end
			if (m.firstHit - m.lock) / phase.speed < 0.45 then
				table.insert(errors, `{phase.name}/{id}: aim locks under 0.45 s before the hit`)
			end
			for _, f in m.followUps or {} do
				if not moves[f] then
					table.insert(errors, `{id}: follow-up {f} missing`)
				end
			end
		end
	end
	return errors
end

return M
```

```lua
--!strict
-- ServerScriptService/Combat/Boss/PatternBag.luau  (UNTESTED sketch)
-- Each move once per cycle, no immediate repeats, invalid draws stay in the bag.
local rng = Random.new()

export type Bag = { pool: { string }, items: { string }, last: string? }

local PatternBag = {}

function PatternBag.new(pool: { string }): Bag
	return { pool = table.clone(pool), items = {}, last = nil }
end

local function refill(b: Bag)
	b.items = table.clone(b.pool)
	rng:Shuffle(b.items)
	if #b.items > 1 and b.items[1] == b.last then
		b.items[1], b.items[2] = b.items[2], b.items[1]
	end
end

local function take(b: Bag, valid: (string) -> boolean): string?
	for i, id in b.items do
		if (id ~= b.last or #b.pool == 1) and valid(id) then
			table.remove(b.items, i)
			b.last = id
			return id
		end
	end
	return nil
end

function PatternBag.draw(b: Bag, valid: (string) -> boolean): string?
	if #b.items == 0 then
		refill(b)
	end
	local id = take(b, valid)
	if not id and #b.items < #b.pool then
		refill(b) -- leftovers were all out of range: start a fresh cycle once
		id = take(b, valid)
	end
	return id
end

function PatternBag.setPool(b: Bag, pool: { string })
	b.pool = table.clone(pool)
	b.items = {}
end

return PatternBag
```

```lua
--!strict
-- ServerScriptService/Combat/Boss/BossBrain.luau  (UNTESTED sketch: not run or type-checked)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CombatService = require(script.Parent.Parent.CombatService)
local Threat = require(script.Parent.Threat)
local PatternBag = require(script.Parent.PatternBag)
local BossMoveTypes = require(ReplicatedStorage.Combat.MoveData.BossMoveTypes)
local BossMoves = require(ReplicatedStorage.Combat.MoveData.BossMoves) :: { [string]: BossMoveTypes.BossMoveExtra }

local BossCast = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("BossCast") :: RemoteEvent

type State = "Intro" | "Choose" | "Reposition" | "Cast" | "Punish" | "Staggered" | "PhaseShift" | "Dead"

export type Boss = {
	model: Model,
	humanoid: Humanoid,
	root: BasePart,
	facer: AlignOrientation,       -- OneAttachment mode; we only write its CFrame
	phases: { BossMoveTypes.Phase },
	phaseIndex: number,
	pendingPhase: number?,
	bag: PatternBag.Bag,
	queue: { string },             -- follow-ups from trigger moves
	threat: Threat.Table,
	arena: { cframe: CFrame, size: Vector3 },
	state: State,
	enteredAt: number,
	stateDur: number,
	moveId: string?,
	castT0: number,
	target: Player?,
	aim: Vector3?,
	locked: boolean,
	token: number,                 -- brain token: cancels the aim getter on interrupt
	nextThink: number,
}

local THINK = 0.1
local TRANSITION = 2.5
local ANTI_GREED_RANGE = 8

local bosses: { [Boss]: true } = {}
local BossBrain = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function setState(b: Boss, s: State, dur: number?)
	b.state, b.enteredAt, b.stateDur = s, now(), dur or 0
	b.model:SetAttribute("BossState", s)
end

local function insideArena(b: Boss, pos: Vector3): boolean
	local p = b.arena.cframe:PointToObjectSpace(pos)
	local h = b.arena.size / 2
	return math.abs(p.X) <= h.X and math.abs(p.Y) <= h.Y and math.abs(p.Z) <= h.Z
end

local function rootOf(b: Boss, p: Player?): BasePart?
	local char = if p then p.Character else nil
	local hum = if char then char:FindFirstChildOfClass("Humanoid") else nil
	if not char or not hum or hum.Health <= 0 or char:GetAttribute("Knocked") then
		return nil
	end
	local r = char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if r and insideArena(b, r.Position) then
		return r
	end
	return nil
end

local function face(b: Boss, pos: Vector3)
	local flat = (pos - b.root.Position) * Vector3.new(1, 0, 1)
	if flat.Magnitude > 0.1 then
		b.facer.CFrame = CFrame.lookAt(Vector3.zero, flat.Unit)
	end
end

local function startCast(b: Boss, id: string)
	local phase = b.phases[b.phaseIndex]
	b.token += 1
	local token = b.token
	b.moveId, b.castT0, b.locked, b.aim = id, now(), false, nil
	local ok = CombatService.tryStartMove(b.model, id, {
		speed = phase.speed,
		getAim = function(): Vector3?
			return if b.token == token then b.aim else nil -- nil = cancelled
		end,
	})
	if not ok then
		setState(b, "Choose")
		return
	end
	setState(b, "Cast")
	local targetId = if b.target then b.target.UserId else 0
	BossCast:FireAllClients(b.model, id, b.castT0, phase.speed, targetId)
end

local function choose(b: Boss)
	local target = Threat.pick(b.threat, function(p: Player): Vector3?
		local r = rootOf(b, p)
		return if r then r.Position else nil
	end, b.root.Position)
	local tr = rootOf(b, target)
	if not tr then
		setState(b, "Reposition", 0.5)
		return
	end
	b.target = target
	local dist = (tr.Position - b.root.Position).Magnitude
	local function inRange(id: string): boolean
		local m = BossMoves[id]
		return m ~= nil and dist >= m.minRange and dist <= m.maxRange
	end
	local id: string? = nil
	if #b.queue > 0 then
		id = table.remove(b.queue, 1) -- trigger strings ignore range on purpose
	else
		id = PatternBag.draw(b.bag, inRange)
	end
	if id then
		startCast(b, id)
	else
		setState(b, "Reposition", 0.6) -- the move layer walks toward or away from the target
	end
end

local function queueFollowUps(b: Boss, m: BossMoveTypes.BossMoveExtra)
	local pool = m.followUps
	if not pool or #pool == 0 then
		return
	end
	local shuffled = table.clone(pool)
	Random.new():Shuffle(shuffled)
	for i = 1, math.min(m.followCount or #shuffled, #shuffled) do
		table.insert(b.queue, shuffled[i])
	end
end

local function tickCast(b: Boss, t: number)
	local id = b.moveId :: string
	local m = BossMoves[id]
	local speed = b.phases[b.phaseIndex].speed
	local elapsed = (t - b.castT0) * speed -- in move-data seconds
	if not b.locked then
		local tr = rootOf(b, b.target)
		if tr then
			face(b, tr.Position)
			b.aim = tr.Position
		end
		if elapsed >= m.lock then
			b.locked = true -- facer target and aim are frozen from here on
		end
	end
	if elapsed >= m.endAt then
		queueFollowUps(b, m)
		if m.punish > 0 then
			setState(b, "Punish", m.punish) -- not speed-scaled
		else
			setState(b, "Choose")
		end
	end
end

local function anyPlayerClose(b: Boss): boolean
	for _, p in Players:GetPlayers() do
		local r = rootOf(b, p)
		if r and (r.Position - b.root.Position).Magnitude <= ANTI_GREED_RANGE then
			return true
		end
	end
	return false
end

local function beginPhase(b: Boss, index: number)
	b.pendingPhase = nil
	b.phaseIndex = index
	b.queue = {}
	PatternBag.setPool(b.bag, b.phases[index].pool)
	b.model:SetAttribute("Untouchable", true)
	b.model:SetAttribute("BossPhase", index)
	-- Fire the transition move here (knock-back roar) through tryStartMove if your data has one.
	setState(b, "PhaseShift", TRANSITION)
end

local function tick(b: Boss, t: number)
	-- Global interrupts first.
	if b.humanoid.Health <= 0 then
		if b.state ~= "Dead" then
			b.token += 1
			setState(b, "Dead")
			bosses[b] = nil
		end
		return
	end
	local stunUntil = b.model:GetAttribute("StunUntil")
	if typeof(stunUntil) == "number" and stunUntil > t and b.state ~= "PhaseShift" then
		if b.state ~= "Staggered" then
			b.token += 1 -- CombatService's own action token cancels the pending hits
			b.queue = {}
			setState(b, "Staggered")
		end
		return
	end
	if b.pendingPhase and b.state ~= "Cast" and b.state ~= "PhaseShift" then
		beginPhase(b, b.pendingPhase)
		return
	end

	local inState = t - b.enteredAt
	if b.state == "Cast" then
		tickCast(b, t)
	elseif t < b.nextThink then
		return
	else
		b.nextThink = t + THINK
		if b.state == "Staggered" then
			setState(b, "Choose")
		elseif b.state == "PhaseShift" and inState >= b.stateDur then
			b.model:SetAttribute("Untouchable", false)
			setState(b, "Choose")
		elseif b.state == "Punish" and inState >= b.stateDur then
			local greed = b.phases[b.phaseIndex].antiGreed
			if greed and anyPlayerClose(b) then
				startCast(b, greed) -- e.g. a Displacement-style teleport and attack
			else
				setState(b, "Choose")
			end
		elseif (b.state == "Reposition" or b.state == "Intro") and inState >= b.stateDur then
			setState(b, "Choose")
		elseif b.state == "Choose" then
			choose(b)
		end
	end
end

-- Called by applyHit BEFORE subtracting HP: floors damage at the next phase threshold.
function BossBrain.clampDamage(b: Boss, amount: number): number
	if b.model:GetAttribute("Untouchable") then
		return 0
	end
	local nextPhase = b.phases[b.phaseIndex + 1]
	if not nextPhase or b.pendingPhase then
		return if b.pendingPhase then 0 else amount
	end
	local floorHp = nextPhase.at * b.humanoid.MaxHealth
	local allowed = math.max(b.humanoid.Health - floorHp, 0)
	if amount >= allowed then
		b.pendingPhase = b.phaseIndex + 1
		return allowed
	end
	return amount
end

function BossBrain.onDamaged(b: Boss, attacker: Player?, amount: number)
	if attacker then
		Threat.addDamage(b.threat, attacker, amount)
	end
end

function BossBrain.start(b: Boss, introSeconds: number)
	setState(b, "Intro", introSeconds)
	bosses[b] = true
end

RunService.Heartbeat:Connect(function()
	local t = now()
	for b in bosses do
		tick(b, t)
	end
end)

return BossBrain
```

Client side, the essential part:

```lua
--!strict
-- StarterPlayerScripts/BossPresenter.client.luau  (UNTESTED sketch)
local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BossCast = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("BossCast") :: RemoteEvent
local ClipIds = require(ReplicatedStorage.Combat.MoveData.BossClipIds) :: { [string]: string }

local tracks: { [Model]: { [string]: AnimationTrack } } = {}

local function trackFor(model: Model, moveId: string): AnimationTrack?
	local animator = model:FindFirstChildWhichIsA("Animator", true)
	if not animator then
		return nil
	end
	local perModel = tracks[model] or {}
	tracks[model] = perModel
	local tr = perModel[moveId]
	if not tr then
		local anim = Instance.new("Animation")
		anim.AnimationId = ClipIds[moveId]
		tr = (animator :: Animator):LoadAnimation(anim)
		perModel[moveId] = tr
	end
	return tr
end

BossCast.OnClientEvent:Connect(function(model: Model, moveId: string, t0: number, speed: number, targetId: number)
	local tr = trackFor(model, moveId)
	if not tr then
		return
	end
	tr.Priority = Enum.AnimationPriority.Action
	tr:Play(0.05, 1, speed)
	local behind = math.max(Workspace:GetServerTimeNow() - t0, 0) * speed
	if behind > 0 and tr.Length > 0 then
		tr.TimePosition = math.min(behind, tr.Length) -- skip what latency already ate
	end
	-- Schedule glyph, ground marker and sound at t0 + tele / speed (BossMoves is shared data),
	-- big for the targeted player (targetId), small for everyone else; edge arrow if off-screen.
end)
```

## Common mistakes

- **Server animation markers as the hit clock.** They fire late on the first play and can stop on long-running servers. Use data timers.
- **`task.wait` inside states.** A yielded brain can't be interrupted by a stagger and outlives the boss.
- **Tracking until the hit,** or aiming at a client-reported position.
- **Leading melee aim** by the player's velocity, on top of the latency they already have.
- **No global interrupt layer.** Every state re-implements "if stunned"; one forgets, and the boss attacks out of a posture break.
- **Phase change mid-cast** with the cast's hits still landing under the new rules, or burst damage skipping a phase because there's no floor.
- **Boss model streamed out** on some clients, so the cast message lands on nothing.
- **Creating VFX or playing clips on the server** "to keep them in sync".
- **Lending network ownership to a fighter** for smoother knockback.
- **Per-frame hit queries** for the whole active window when one query per hit event does the job.

## Checklist

- [ ] Server: perception, decision, action. Clients: all presentation, from one cast message plus attributes.
- [ ] HFSM with Dead / Staggered / PhaseShift checked above all states; no yields in states.
- [ ] Pattern bag per phase; follow-up queue for trigger strings; anti-greed move optional per phase.
- [ ] `BossMoves` validated at load: telegraph floor, lock, follow-ups, answer vs tags.
- [ ] Moves go through `tryStartMove`; data timers; action token cancels on stagger.
- [ ] Aim from server positions, frozen at `lock`; no melee lead; defender-side hit timing and i-frame grace.
- [ ] Boss model `ModelStreamingMode = Persistent`; clips preloaded; skip-ahead playback.
- [ ] Server-owned body (or anchored giant); ownership re-asserted after assembly changes.
- [ ] Health floors per phase; `Untouchable` during transitions.
- [ ] Profiled with adds and projectiles live; part count checked.

## Sources

- Roblox docs: [Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow), [WorldRoot:GetPartBoundsInBox](https://create.roblox.com/docs/reference/engine/classes/WorldRoot#GetPartBoundsInBox), [BasePart:SetNetworkOwner](https://create.roblox.com/docs/reference/engine/classes/BasePart#SetNetworkOwner), [Player:GetNetworkPing](https://create.roblox.com/docs/reference/engine/classes/Player#GetNetworkPing), [AnimationTrack](https://create.roblox.com/docs/reference/engine/classes/AnimationTrack) (Play, TimePosition, Length), [Model.ModelStreamingMode](https://create.roblox.com/docs/reference/engine/classes/Model#ModelStreamingMode), [ContentProvider:PreloadAsync](https://create.roblox.com/docs/reference/engine/classes/ContentProvider#PreloadAsync), [Random:Shuffle](https://create.roblox.com/docs/reference/engine/datatypes/Random), [AlignOrientation](https://create.roblox.com/docs/reference/engine/classes/AlignOrientation).
- DevForum: ["PVE Boss: Client or Serversided?"](https://devforum.roblox.com/t/pve-boss-client-or-serversided/3613888) (2025, hitboxes on the server); ["Should NPC animations with hitboxes and animation-events be server sided or localized"](https://devforum.roblox.com/t/should-npc-animations-with-hitboxes-and-animation-events-be-server-sided-or-localized/3044494) (Jun-Jul 2024, client playback costs nothing extra); ["NPC/Mob Animation delayed for client compared to server"](https://devforum.roblox.com/t/npcmob-animation-delayed-for-client-compared-to-server/3509907) (Feb 2025, cause was 2,000+ moving parts); ["Help with making my enemy AI system performant and synced"](https://devforum.roblox.com/t/help-with-making-my-enemy-ai-system-performant-and-synced/3121750) (Aug 2024, perfect sync impossible, timestamp corrections); a queue-based boss state machine described in a project-structure thread.
- LihFolk Vault V2: NPC AI and Behaviour (four layers, scheduling, tempo), Behaviour Trees Utility AI and State Machines for NPCs (HFSM, no yields, clean exits), Boss Fight Design Patterns (pattern bag, phase floor), Boss Animation and Phases (root motion on a child joint, client-spun pieces).
- Vault: [[One Combat Path for Players and NPCs]], [[NPC Knockback Juggles and Ragdoll]], [[Move Data Schema]], [[Hit Timing - Markers vs Timers]], [[Server-side Animation Markers and Clip Timing]], [[Network Feel and Latency Budgets]].
