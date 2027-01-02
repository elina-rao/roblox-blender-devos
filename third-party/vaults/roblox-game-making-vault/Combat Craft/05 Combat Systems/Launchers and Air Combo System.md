---
tags: [combat, air-combo, launcher, uppercut, juggle, gravity-scaling, linearvelocity, vectorforce, network-ownership, humanoid]
source_confidence: medium (Roblox API from docs and the LihFolk mover note; juggle structure from SF6/Tekken/Smash references and a Roblox anime-fighter tutorial; numbers computed or rule of thumb; code untested)
updated: 2026-11-05
---
# Launchers and Air Combo System

> [!tldr]
> - **State flow:** Grounded → `Launched` (launcher hit) → `AirStun` (each air hit pops the victim back up) → one of: `Spiked` (slam: bounce, then knockdown), `Dropped` (juggle limit or time cap: the victim falls and lands with a short recovery) or `Escaped` (evasive / ragdoll cancel). Track it **per victim on the server**, as with combo scaling.
> - **Roblox gravity is harsh:** `Workspace.Gravity` defaults to **196.2 studs/s²**. A 50 studs/s launch at full gravity peaks at **6.4 studs** and is back down in **0.51 s**, too short for a follow-up at 100-200 ms ping. Juggles need **gravity scaling**: the victim falls at 0.25-0.5× gravity, rising toward 1× with every air hit. [Computed]
> - **Juggle decay, three knobs:** pop velocity per air hit decays (×0.8 per hit), gravity scale rises (+0.1 per hit), and a **juggle limit** (points or hit count) plus a **max air time** (2-2.5 s) end it. With the defaults below a juggle runs out naturally after about 5-6 air hits. [Computed]
> - **Keep both players airborne together by giving them the same vertical curve.** The server sends the same `(vy0, gravityScale, t0)` to the victim's client and the attacker's client; each drives **its own** root with a `LinearVelocity` in **Line mode on the Y axis**. Horizontal movement stays free, so dashes (Plane mode) still work in the air. Don't take network ownership of player characters for the juggle.
> - **Launch from `Freefall`.** A Humanoid in `Running` holds the body on the ground and eats the first frames of upward velocity. The owning client calls `ChangeState(Freefall)` before the launch velocity starts. [LihFolk, Docs rule: `ChangeState` only works on the owner]

Canonical name: the `AirState` remote is an `AirState` record in `CombatEvents`; see [[Combat Network Protocol]].

Labels: **[Docs]** · **[Computed]** (kinematics from the numbers shown) · **[Measured]** · **[Rule of thumb]** · **[Unverified]**.

## 1. State flow

```
Grounded --launcher hit--> Launched --(t0, vy0, gScale)--> AirStun
AirStun --air hit (under juggle limit)--> AirStun (pop, gScale up)
AirStun --air hit over limit / air time cap--> Dropped --land--> LandRecover (0.2-0.35 s) --> Grounded
AirStun --spike / slam hit--> Spiked --land--> GroundBounce (once) --> Knockdown --> Get-up (i-frames)
AirStun --evasive / ragdoll cancel (cooldown)--> Escaped
Any --stun immunity / combo cap--> Dropped
```

Rules worth copying:
1. **Only a falling victim can land.** Check landing only when the predicted vertical velocity is negative. Without this the victim "lands" on the way up from a low launch and the juggle ends instantly (the anime-fighter tutorial calls this out as the common bug). [Measured in tutorial]
2. **Spike resolves before launch logic.** If an air hit is both "air" and "spike", the spike wins. Order the reaction code so the juggle ends first.
3. **The combo record is per victim**, keyed the same way as [[Combo Scaling Resets and Air Combos]]. Two attackers juggling one victim share its juggle points.

## 2. Juggle limits: three proven models

| Model | How it works | Use when |
|---|---|---|
| **Hit count + time cap** (simplest) | Max 4-6 air hits, max 2-2.5 s airborne | Small move sets, battlegrounds M1 air strings |
| **Juggle points** (SF6 style) | The launcher sets a starting count; each move has a **limit** (can hit only if count ≤ limit) and an **increase**. Supers get a very high limit so they always finish a combo; some moves add 0 | Many characters/skills; you want "this skill can end any combo but can't start a loop" |
| **Physics decay** (Smash/GG style) | No hard cap: each hit gives less float and gravity rises, so the victim falls out naturally; untechable time shrinks with combo length | Feels organic, but needs a hard safety cap on Roblox anyway |

Use **points plus a time cap plus physics decay** together. The points make design intent explicit, the decay makes the end feel natural, the time cap is the safety net against ping weirdness.

Reference numbers from fighting games (paraphrased from the sources):
- SF6: four numbers per move (count, start, increase, limit); count starts at 0 and anything juggles at 0; a few moves reset it, which is how special loops exist. [Video]
- Tekken 8: combo = launcher, filler, one tornado spin (screw) per combo, filler, ender. Damage scaling per hit roughly 100 → 70 → 50 → ... → 30%. At the wall a soft limit of about **three hits** before the body slides down faster, and the wall-hit count is remembered even if you change walls. A grounded hit at the end gets a fixed 50% scaling, so saving a big hit for the floor pays. [Video]
- Smash: knockback grows with the target's damage and the move's growth, shrinks with weight; launch speed = knockback × 0.03 per frame, decaying 0.051 per frame; hitstun ≈ 0.4 × knockback. Useful idea: **hitstun proportional to launch strength**. [SmashWiki]
- Guilty Gear (Accent Core era, unverified for Strive): untechable time shrinks with combo length, roughly 100% at 0 s down to 60% by 14 s.

## 3. Numbers for a Roblox juggle

Defaults (all **[Rule of thumb]**, the arithmetic **[Computed]** with g = 196.2):

| Knob | Value | Effect |
|---|---|---|
| Launch vy | 36-42 studs/s | At 0.35× gravity: 38 studs/s peaks at **10.5 studs** after **0.55 s**, about 1.1 s round trip |
| Base gravity scale | 0.30-0.40 | The anime-fighter tutorial uses 0.1 for its dummy (very floaty); battlegrounds feel tighter |
| Gravity step per air hit | +0.10 | Cap at 1.0 |
| Pop per air hit | 16 studs/s × 0.8^n, floor 4 | Hit 1 still gains height, hit 3+ only slows the fall |
| Air-hit interval | ~0.3 s | Typical air M1 cadence |
| Juggle limit | 6 points (air M1 = 1, air skill = 2) | Plus max air time 2.5 s |
| Hover grace on hit | 0.08-0.12 s zero-g for **both** | Stops the attacker sinking below the victim between hits (tutorial's "air freeze grace") |
| Land recovery after a drop | 0.2-0.35 s | Short, so a drop really is a drop |
| Spike vy | -90 to -120 | From 10 studs: lands in about 0.1 s at full gravity |

Height change between hits (0.3 s apart, starting near the 10.5-stud apex): **+1.7, -0.1, -1.8, -3.3, -4.7 studs**. The victim reaches the ground after about 5-6 air hits without any hard cap. [Computed]

Tie air hitstun to these numbers: every air hit must keep the victim in `AirStun` at least until the next hit can land **plus about 0.1 s of latency margin** (rule 6 in [[Combat Systems MOC]]). In practice air stun lasts "until landing or juggle drop", and the juggle limit, not the stun timer, ends the combo.

## 4. Keeping both airborne on Roblox

| Option | How | Verdict |
|---|---|---|
| **Same vertical curve on both owners** (recommended) | Server sends `(vy0, gScale, t0)` to both clients. Each owner sets its own `LinearVelocity` (Line mode, `LineDirection = Y`) to `vy0 − g·gScale·(now − t0)` every physics step | Both rise and fall in step; each player keeps local control of their own body; late messages fast-forward using server time |
| `VectorForce` anti-gravity | Force = `AssemblyMass × Workspace.Gravity × (1 − gScale)` upward, `RelativeTo = World`, `ApplyAtCenterOfMass = true`; launch with one velocity set | Natural physics, but the curve depends on the start velocity each client actually applied; fine for floaty moves, worse for precise juggles |
| `AlignPosition` to a target point | Attacker or victim pulled toward a point beside the other (DevForum suggestion; `RigidityEnabled` for a hard hold) | Good for scripted "hold in the air" skills and NPCs; for players the target comes from a remote, so it lags by ping |
| Setting `Workspace.Gravity` locally | A client changing `Workspace.Gravity` affects its own simulation | Hack: also changes that client's jumps and every part it simulates; avoid **[Unverified as a per-player feature]** |
| Anchoring the victim's root | DevForum threads suggest it | Blocks all forces, looks choppy, and the server anchoring a player root fights ownership. Avoid |
| Taking network ownership (`SetNetworkOwner(nil)`) | Server simulates both | The owner's controls feel laggy; only for short grabs/cutscenes ([[Grab System Architecture]]) |
| Deprecated `BodyVelocity` / `BodyPosition` | Older tutorials and threads | Use constraint movers instead |

Why Line mode: it constrains only the Y component. The Humanoid (air control) or a dash `LinearVelocity` in Plane mode can still move the body horizontally, so the TSB-style "uppercut, dash under them, hit" works with the float running. **[Docs: VelocityConstraintMode Line/Plane/Vector]**

**Humanoid states.**
- Both players: the owner calls `ChangeState(Enum.HumanoidStateType.Freefall)` on launch, before the float starts.
- Victim: keep the Humanoid in `Freefall` (it stays upright) with the stun's WalkSpeed override so air control does nothing, `AutoRotate = false`, and the root turned to face the attacker. Disable `Jumping` with `SetStateEnabled` during air stun and re-enable it on every exit path. Use `Physics` only for ragdoll slams ([[Ragdoll on R6]]).
- `ChangeState` and `SetStateEnabled` only matter on the machine that owns the character. The server writes attributes; the owner reacts.

**NPCs:** the server owns them, so run the same curve with a server-side `LinearVelocity` on the NPC root.

## 5. Hitting things in the air

- **Bigger, longer air hitboxes.** The victim's body on the attacker's screen trails behind by ping, usually **below** the attacker. A JJS Skill Builder creator found air moves tested on dummies failed on real players until the hitbox was much larger (about 10 wide × 20 tall, angled down 20 degrees) and the victim got a slightly lower velocity than the attacker. [Video] The anime-fighter tutorial also gives air moves longer active windows and puts kick hitboxes below the player.
- **Server validation still applies:** rewind the victim position ([[Server Validation and Lag Compensation]]), but loosen vertical tolerance for airborne victims, not horizontal.
- **Air blocking:** battleground games mostly have none. Deepwoken gives the uppercut i-frames against aerial attacks instead ([[Air Combos in TSB JJS and Deepwoken]]).

## 6. Strict Luau sketch (UNTESTED)

### Server: juggle record, reactions, landing

```lua
--!strict
-- ServerScriptService/Combat/AirCombo.luau  (UNTESTED sketch)
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local AirRemote = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("AirState") :: RemoteEvent

local CFG = {
	BaseGravityScale = 0.35,
	GravityStep = 0.10,
	PopBase = 16,
	PopDecay = 0.8,
	PopFloor = 4,
	MaxAirTime = 2.5,
	HoverGrace = 0.1,
	SpikeVelocity = -100,
	BounceVelocity = 24,
	AttackerLift = 1.1,   -- attacker rises slightly faster so the victim ends level/in front
	LandRecover = 0.3,
	KnockdownTime = 1.0,
	FeetRay = 3.6,        -- R6 root centre is about 3 studs above the floor
}

export type AirMove = {
	kind: "launch" | "air" | "spike",
	launchVy: number?,
	cost: number,      -- juggle points added
	limit: number,     -- may hit only while points <= limit
	bounce: boolean?,  -- spike: one ground bounce on landing
}

export type AirPayload = {
	vy0: number, gScale: number, t0: number, hover: number, victim: boolean, ended: boolean,
}

type Juggle = {
	attacker: Model, points: number, airHits: number, started: number,
	t0: number, vy0: number, gScale: number,
	spiked: boolean, bounce: boolean, bounced: boolean,
}

local GRAVITY = Workspace.Gravity
local juggles: { [Model]: Juggle } = {}
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude

local AirCombo = {}

local function send(character: Model, payload: AirPayload)
	local player = Players:GetPlayerFromCharacter(character)
	if player then
		AirRemote:FireClient(player, payload)
	end
	-- NPC path: apply the same curve with a server-side LinearVelocity (not shown)
end

local function push(j: Juggle, victim: Model, vy0: number, gScale: number, hover: number, moveAttacker: boolean)
	local now = Workspace:GetServerTimeNow()
	j.t0, j.vy0, j.gScale = now, vy0, gScale
	send(victim, { vy0 = vy0, gScale = gScale, t0 = now, hover = hover, victim = true, ended = false })
	if moveAttacker then
		send(j.attacker, { vy0 = vy0 * CFG.AttackerLift, gScale = gScale, t0 = now, hover = hover, victim = false, ended = false })
	end
end

local function finish(victim: Model, j: Juggle, knockdown: boolean)
	juggles[victim] = nil
	local now = Workspace:GetServerTimeNow()
	if knockdown then
		victim:SetAttribute("KnockdownUntil", now + CFG.KnockdownTime)
	else
		victim:SetAttribute("StunUntil", math.max(victim:GetAttribute("StunUntil") :: number? or 0, now + CFG.LandRecover))
	end
	send(victim, { vy0 = 0, gScale = 1, t0 = now, hover = 0, victim = true, ended = true })
	send(j.attacker, { vy0 = 0, gScale = 1, t0 = now, hover = 0, victim = false, ended = true })
end

-- Call from applyHit after block/parry/i-frame resolution. Returns false if the hit should not juggle.
function AirCombo.onHit(attacker: Model, victim: Model, move: AirMove): boolean
	local now = Workspace:GetServerTimeNow()
	local j = juggles[victim]
	if move.kind == "spike" then
		if not j then return false end
		j.spiked, j.bounce = true, move.bounce == true
		push(j, victim, CFG.SpikeVelocity, 1, 0, false)
		return true
	end
	if move.kind == "launch" and not j then
		j = {
			attacker = attacker, points = move.cost, airHits = 0, started = now,
			t0 = now, vy0 = 0, gScale = CFG.BaseGravityScale,
			spiked = false, bounce = false, bounced = false,
		}
		juggles[victim] = j
		push(j, victim, move.launchVy or 38, CFG.BaseGravityScale, 0, true)
		return true
	end
	if not j then return false end -- grounded hit: normal reaction path
	if j.spiked or j.points > move.limit or now - j.started > CFG.MaxAirTime then
		return false -- over the limit: no pop, the victim keeps falling (combo drops)
	end
	j.attacker = attacker
	j.points += move.cost
	j.airHits += 1
	local pop = math.max(CFG.PopFloor, CFG.PopBase * CFG.PopDecay ^ (j.airHits - 1))
	local gScale = math.min(1, CFG.BaseGravityScale + CFG.GravityStep * j.airHits)
	push(j, victim, pop, gScale, CFG.HoverGrace, true)
	return true
end

function AirCombo.escape(victim: Model) -- evasive / ragdoll cancel
	local j = juggles[victim]
	if j then finish(victim, j, false) end
end

RunService.Heartbeat:Connect(function()
	local now = Workspace:GetServerTimeNow()
	for victim, j in juggles do
		local root = victim:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not root or not victim.Parent then
			juggles[victim] = nil
			continue
		end
		if now - j.started > CFG.MaxAirTime + 1.5 then
			finish(victim, j, j.spiked) -- safety net
			continue
		end
		local vy = j.vy0 - GRAVITY * j.gScale * (now - j.t0)
		if vy >= 0 then continue end -- only a falling body can land
		rayParams.FilterDescendantsInstances = { victim, j.attacker }
		local hit = Workspace:Raycast(root.Position, Vector3.new(0, -CFG.FeetRay, 0), rayParams)
		if not hit then continue end
		if j.spiked and j.bounce and not j.bounced then
			j.bounced = true
			victim:SetAttribute("OTGUntil", now + 0.5) -- see Ground Slams Bounces and OTG
			push(j, victim, CFG.BounceVelocity, 1, 0, false)
		else
			finish(victim, j, j.spiked)
		end
	end
end)

return AirCombo
```

### Owning client: drive the vertical curve

```lua
--!strict
-- StarterCharacterScripts/AirFloat.client.luau  (UNTESTED sketch)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local character = script.Parent :: Model
local humanoid = character:WaitForChild("Humanoid") :: Humanoid
local root = character:WaitForChild("HumanoidRootPart") :: BasePart
local AirRemote = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("AirState") :: RemoteEvent

local MAX_SPEED = 160
local MAX_LIFETIME = 3.5

local attachment = Instance.new("Attachment")
attachment.Name = "AirFloatAttachment"
attachment.Parent = root

local float = Instance.new("LinearVelocity")
float.Name = "AirFloat"
float.Attachment0 = attachment
float.RelativeTo = Enum.ActuatorRelativeTo.World
float.VelocityConstraintMode = Enum.VelocityConstraintMode.Line
float.LineDirection = Vector3.yAxis
float.ForceLimitMode = Enum.ForceLimitMode.Magnitude
float.MaxForce = 1e6 -- tune: enough to hold a character against gravity, not infinite
float.Enabled = false
float.Parent = root

local gravity = Workspace.Gravity
local current: { vy0: number, gScale: number, t0: number, hover: number, victim: boolean }? = nil
local startedLocal = 0

local function isNumber(x: unknown, lo: number, hi: number): boolean
	return typeof(x) == "number" and x == x and x >= lo and x <= hi
end

local function stop()
	if current and current.victim then
		humanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, true)
	end
	current = nil
	float.Enabled = false
end

AirRemote.OnClientEvent:Connect(function(p: unknown)
	if typeof(p) ~= "table" then return end
	local t = p :: { [string]: unknown }
	if t.ended == true then
		stop()
		return
	end
	if not (isNumber(t.vy0, -MAX_SPEED, MAX_SPEED) and isNumber(t.gScale, 0, 1)
		and isNumber(t.hover, 0, 0.5) and typeof(t.t0) == "number" and typeof(t.victim) == "boolean") then
		return
	end
	local c = { vy0 = t.vy0 :: number, gScale = t.gScale :: number, t0 = t.t0 :: number, hover = t.hover :: number, victim = t.victim :: boolean }
	current = c
	startedLocal = os.clock()
	if c.victim then
		humanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, false)
	end
	humanoid:ChangeState(Enum.HumanoidStateType.Freefall) -- leave Running so the launch is not eaten
	float.Enabled = true
end)

RunService.PreSimulation:Connect(function()
	local c = current
	if not c then return end
	if os.clock() - startedLocal > MAX_LIFETIME or humanoid.Health <= 0 then
		stop()
		return
	end
	local t = Workspace:GetServerTimeNow() - c.t0 -- late messages fast-forward along the curve
	local vy = if t < c.hover then 0 else c.vy0 - gravity * c.gScale * (t - c.hover)
	float.LineVelocity = math.clamp(vy, -MAX_SPEED, MAX_SPEED)
	-- The attacker stops floating once grounded; the victim waits for the server's "ended".
	if not c.victim and vy < 0 and humanoid.FloorMaterial ~= Enum.Material.Air then
		stop()
	end
end)

humanoid.Died:Connect(stop)
```

Notes on the sketch:
- `RunService.PreSimulation` is the current replacement for `Stepped`. Updating the line velocity there means the solver sees the new value in the same step. **[Docs]**
- The attacker can dash horizontally during the float with a Plane-mode `LinearVelocity`; the two movers constrain different axes.
- Ragdoll, grab, death and stun-immunity paths must call `stop()` (or the server sends `ended`). A float left enabled turns into a flying character.
- The victim could ignore the float on an exploited client. Check, as for knockback, that its root height roughly follows the curve, and log it ([[Anti-Exploit for Combat]]).

## Common mistakes
- Juggles at full `Workspace.Gravity` with no scaling: half a second of air, so follow-ups only work at very low ping.
- Server writing `AssemblyLinearVelocity` on a player's root for the launch: it twitches or does nothing ([[Stun Hitstun and Knockback]]).
- Landing checks based on height alone: the victim lands on the way up.
- No juggle cap because "decay will end it": at certain pings and with attack-speed buffs it won't.
- Attacker float decided by the attacker's client from its own view of the victim: easy to exploit and laggy. The server issues both curves.
- Air hitboxes the same size as ground hitboxes: they whiff on real players because the victim lags below.
- Forgetting to re-enable `Jumping` or disable the float on stun, ragdoll, death or escape.
- Taking network ownership of both players for the whole combo: the attacker's controls go laggy.

## Checklist
- [ ] Per-victim juggle record with points, air-hit count, start time, current curve.
- [ ] Gravity scaling, pop decay, juggle limit and max air time all set in data.
- [ ] Same curve sent to both owners with a server timestamp; hover grace on hit.
- [ ] Owners use Line-mode `LinearVelocity`; dashes stay usable in the air.
- [ ] `Freefall` on launch; `Jumping` disabled for the victim and restored on every exit.
- [ ] Landing only when falling; spike before launch logic; drop gives a short land recovery.
- [ ] Air hitboxes larger and longer; vertical rewind tolerance loosened.
- [ ] Escape (evasive / ragdoll cancel) ends the juggle on the server.
- [ ] Two-client test at 100 ms and 250 ms ping before tuning numbers.

## Sources
- [Roblox docs: LinearVelocity](https://create.roblox.com/docs/reference/engine/classes/LinearVelocity) (VelocityConstraintMode, LineDirection, LineVelocity, ForceLimitMode) · [VectorForce](https://create.roblox.com/docs/reference/engine/classes/VectorForce) · [AlignPosition](https://create.roblox.com/docs/reference/engine/classes/AlignPosition) · [Workspace.Gravity](https://create.roblox.com/docs/reference/engine/classes/Workspace#Gravity) · [Humanoid ChangeState / SetStateEnabled](https://create.roblox.com/docs/reference/engine/classes/Humanoid) · [RunService.PreSimulation](https://create.roblox.com/docs/reference/engine/classes/RunService#PreSimulation)
- [YouTube: MrWonderHow, Anime Fighter EP6 - Juggles and Air Combos](https://www.youtube.com/watch?v=LjfSuv1UVeA) (launch to jump height, ~10% gravity float, pop with decay, hit and time caps, air freeze grace, falling-only landing, spike before launcher)
- [YouTube: How To Make Air Combos (JJS Skill Builder)](https://www.youtube.com/watch?v=52Ido0H4tJw) (about 0.6 s of air time after the uppercut, bigger air hitboxes for real players, attacker given more lift than the victim)
- [YouTube: How juggle combos work in Street Fighter 6](https://www.youtube.com/watch?v=B_gzk7zUiGs) · [YouTube: Tekken 8 combo system explained](https://www.youtube.com/watch?v=fT49KdOjfbI) · [YouTube: The hidden math behind Smash knockback](https://www.youtube.com/watch?v=CxvdO_kkXmY)
- [SmashWiki: Knockback](https://www.ssbwiki.com/Knockback) · [SmashWiki: Hitstun](https://www.ssbwiki.com/Hitstun)
- [Dustloop forums: detailed system mechanics (untech scaling table)](https://www.forums.dustloop.com/topic/8233-detailed-system-mechanics/) · [Dustloop GGAC teching](https://www.dustloop.com/guides/ggac/data/teching.html)
- DevForum: [Air combos - how to keep them in air?](https://devforum.roblox.com/t/air-combos-how-to-keep-them-in-air/2451601) · [Makes players stay on air](https://devforum.roblox.com/t/makes-players-stay-on-air-air-combat-system/3661677/1) · [LinearVelocity while AlignPosition is active](https://devforum.roblox.com/t/2491862)
- LihFolk Vault V2: Mover Constraints and Physics Controllers (Line/Plane modes, "launch from Freefall", ChangeState on the owner); Combat Systems Architecture (server decides, owner applies)

Related: [[Combo Scaling Resets and Air Combos]] · [[Ground Slams Bounces and OTG]] · [[Air Combo Camera and Feel]] · [[Uppercut Slam and Aerial Animations on R6]] · [[Slam and Launch VFX]] · [[Combat Systems MOC]]
