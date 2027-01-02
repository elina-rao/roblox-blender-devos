---
tags: [combat, grab, throw, network-ownership, humanoid, server-authority, luau]
source_confidence: medium (Roblox API names checked against the docs; ownership behaviour on player characters is partly disputed on the DevForum, see Open questions; code reviewed, not run)
updated: 2026-11-05
---
# Grab System Architecture

> [!tldr]
> - A grab is **two state machines locked together**: attacker `Grabbing`, victim `Grabbed`, joined by one **session** object on the server. Everything (damage, release, launch, cleanup) goes through that session, and its `release()` runs **exactly once** on every exit path.
> - Phases: **startup (client-predicted, can whiff) → server confirm → attach → paired clip → release → launch → post-grab immunity**. The server alone decides whether the grab connected. Grabs are short-range, so detect them **on the server** (defender-favoured) with about 1 stud of extra range.
> - Three ways to hold the victim: **weld to the attacker** (one assembly, the attacker owns it), **anchor or pin both on the server** (stationary cinematic grabs) or **per-frame CFrame on every client** (no physics link, visual only). Pick per move. A `WeldConstraint` root-to-root at the **authored offset** is the default for short grabs.
> - On attach: victim parts `Massless = true`, victim in a non-colliding collision group, `RootPriority` higher on the attacker's root, `PlatformStand = true` and `AutoRotate = false` on the victim (on the victim's client too, because `ChangeState` and `SetStateEnabled` only work on the owner), tools unequipped.
> - On release: destroy the weld, restore every property, **put the victim's root where its body is** (not where the root was), hand ownership back with `SetNetworkOwner(victimPlayer)`, then let the **victim's client** apply the launch, as with knockback.

Canonical name: `GrabRequest` is `Intent` verb Grab; `Knockback` is a record in `CombatEvents`; see [[Combat Network Protocol]].

## Phase flow

| Phase | Who runs it | What happens | Interruptible? |
|---|---|---|---|
| Input | Attacker client | Plays the grab **startup** clip at once (prediction), sends `GrabRequest(moveId)` with no target | — |
| Startup | Server | `canDo("Skill")` check, sets `Startup`, increments the action token, waits `move.startup` | Yes: a hit on the attacker cancels it (counter-hit) |
| Confirm | Server | Box query in front of the attacker's **server** root. Picks the closest valid victim. Checks state, immunity, clash and placement | — |
| Whiff | Both | No victim: attacker plays whiff recovery (long and punishable, see [[Grab Escapes Techs and Edge Cases]]) | Yes |
| Attach | Server | Session created, victim neutralised and welded at `move.victimOffset`, both paired tracks started | Per design (third-party hits) |
| Hold / beatdown | Server timers | Damage at `move.hitTimes` (data timers, not markers: [[Hit Timing - Markers vs Timers]]) | Tech window early in the hold; escapes for long holds |
| Release | Server | `release(session, reason)` restores everything | — |
| Launch | Victim client | Applies `LinearVelocity` from the vector the server sent ([[Stun Hitstun and Knockback]]) | — |
| Aftermath | Server | `GrabImmuneUntil` (1–3 s), knockdown or ragdoll ([[Ragdoll on R6]]), wall or ground impact ([[Throw Feel and Wall Impacts]]) | — |

Add `Grabbing` and `Grabbed` to the primary states of the [[Combat State Machine]]. Both allow no actions, except the victim's tech or escape input, which goes through its own remote.

## Holding the victim: options

| Method | How | Good for | Costs |
|---|---|---|---|
| **Weld to attacker** (default) | `WeldConstraint` from attacker root to victim root at the authored offset; attacker gets higher `RootPriority`; attacker client owns the merged assembly | Throws and suplexes under about 3 s, carries | Two characters become one assembly with one owner. Victim properties must be neutralised first, or flings and jitter follow. An exploiting attacker can drag the victim anywhere (sanitise at release) |
| **Motor6D instead of weld** | Same, but a `Motor6D` with `C0 = victimOffset` | When code needs to change the offset mid-grab (lift, spin) by tweening `C0` | Same ownership rules. `Motor6D.Transform` doesn't replicate, so drive `C0` from the server, or run the same procedural code on every client |
| **Anchor both (server pin)** | Server anchors both roots and sets their CFrames. Anchored parts are always server-owned | Stationary cinematic command grabs, executions | Nobody can move during the move. On release: unanchor, then hand ownership back. Unanchoring returns the assembly to automatic ownership |
| **AlignPosition + AlignOrientation** | Victim stays a separate assembly, pulled to an attachment on the attacker | Soft drags, telekinesis, "held in the air in front" | Lags behind fast attackers. The victim's client still owns the victim, so its constraints run there |
| **Per-frame CFrame on every client** | Server broadcasts `(attacker, victim, offset)`. Every client sets the victim's root to `attackerRoot.CFrame * offset` each `PreRender`/`RenderStepped` | Smoothest look, no physics link, no ownership change (one tutorial, NoobDev, recommends it over welds) | Only the **victim's** client write reaches the server (it owns the root). Everyone else's write is local. An exploiting victim can skip it, so the server must not depend on the victim's position |

> [!note] Why welds slow the attacker
> One tutorial shows the classic bug: weld a full-mass victim to yourself and you walk slower, because your Humanoid now pushes two bodies. `Massless = true` on every victim part fixes it. Set it **after** the weld exists too (a DevForum reply recommends that order), and save the old value for release.

## Network ownership during the grab

- A player's client simulates its own character ([[Server Validation and Lag Compensation]]). Welding two characters creates **one assembly, one owner**. Decide the owner yourself.
- Weld path: give the attacker's root the higher `RootPriority`, weld, then call `attackerRoot:SetNetworkOwner(attackerPlayer)` (it applies to the whole assembly; check `CanSetNetworkOwnership()` first). The victim's client becomes a viewer of its own body.
- Anchor path: no call needed while anchored. On release, unanchor, then `SetNetworkOwner(player)` on each root.
- Release: after the weld is destroyed the victim is its own assembly again. Call `victimRoot:SetNetworkOwner(victimPlayer)` (or `nil` for NPCs). If the victim left, there's nothing to do. If the attacker left, the victim still needs full restoration.
- Debug with `settings().Physics.AreOwnersShown = true` in the Studio command bar (from a DevForum thread). It outlines parts by owner.

> [!warning] Open question: does a character's ownership stick?
> Several DevForum posters report that setting ownership on a **player's character** from the server reverts "within a frame or two", because the character system hands character parts back to their player. The LihFolk grab note and the vehicle pattern rely on `SetNetworkOwner` sticking for a welded assembly. **Test it in a 2-player local server with owners shown before you build on it.** If it doesn't stick in your setup, use the anchor path for stationary grabs and the per-frame CFrame path for moving ones.

## Humanoid states during the grab

| Property / call | Where | Why |
|---|---|---|
| `victimHum.PlatformStand = true` | Server, and again on the victim client | The Humanoid stops trying to stand, walk and balance. That stops it fighting the weld |
| `victimHum.AutoRotate = false` | Server and victim client | Stops the victim turning toward its move input |
| `attackerHum.AutoRotate = false` | Attacker client (owner) for stationary grabs | The attacker can't spin the pair mid-throw. Leave it on for carries |
| `ChangeState(Physics)` / `SetStateEnabled` | **Owning client only** | `ChangeState` only works on the owner, and `SetStateEnabled` doesn't replicate (LihFolk: Humanoid States and Animation). Drive both from a `GrabbedBy` attribute the victim client listens to |
| Victim controls | Victim client | Disable movement input while `GrabbedBy` is set (your input layer reads the attribute). Don't zero WalkSpeed from the server with timed restores: deadlines only ([[Stun Hitstun and Knockback]]) |
| `attackerHum:UnequipTools()`, `victimHum:UnequipTools()` | Server | A DevForum report: equipping a tool during a two-character weld teleports both back to the weld point |
| Seats | Server | Refuse grabs on seated humanoids (`Humanoid.Sit`); never let either seat while grabbed |

## Playing the paired clips

Replication rules (LihFolk: Replication and Ownership, from the Animator docs):
- Tracks started on a player's **own client** replicate to everyone. Tracks started on the **server** replicate to everyone, for any rig.
- Tracks started by one client on **another player's** character are seen **only by that client**.

So the attacker's client **cannot** play the victim's clip for everyone. Options:

| Option | How | Sync | Use |
|---|---|---|---|
| **Server plays both** (recommended start) | On confirm, the server loads both clips on each `Animator` and calls `Play()` in the same frame | Third parties see both start together. The attacker sees its own paired clip one round trip after input, hidden behind the predicted startup clip | Default |
| Each owner plays its own | Server tells the victim's client to play the victim clip; attacker client plays its own | Up to two latencies apart for third parties | Avoid for tight contact |
| Every client plays both locally | Server broadcasts `(moveId, startServerTime)`. Each client plays both clips with `TimePosition = now - start` | Perfect locally | Clashes with owner replication: the owner's own track also replicates, so others get it twice. Only for NPC victims or custom (non-Humanoid) rigs |

Use `Animator:LoadAnimation`, not the deprecated `Humanoid:LoadAnimation` (DevForum takedown thread). Before playing the victim clip, stop the victim's hit-reaction and locomotion tracks. Use priority `Action4` for both paired clips ([[Animation Priorities Blending and Layering in Roblox]]). Authoring and offsets: [[Paired Grab Animations]].

## Server sketch (untested)

```lua
--!strict
-- ServerScriptService/Combat/GrabService.luau  (UNTESTED sketch: reviewed, never run)
-- Assumes CombatState from [[Combat State Machine]] and a "Grabbed" collision group
-- registered at startup with Workspace:RegisterCollisionGroup / CollisionGroupSetCollidable.
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CombatState = require(script.Parent.CombatState)

local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local GrabRequest = Remotes:WaitForChild("GrabRequest") :: RemoteEvent
local KnockbackRemote = Remotes:WaitForChild("Knockback") :: RemoteEvent

export type GrabMove = {
	startup: number,          -- s before the server checks for a victim
	range: number,            -- studs, box depth in front of the attacker
	victimOffset: CFrame,     -- victim root relative to attacker root at frame 0 (from authoring)
	victimEndOffset: CFrame,  -- where the victim's BODY is at release, relative to the attacker root
	duration: number,         -- s, paired clip length (release time)
	hitTimes: { number },     -- s after attach
	damage: number,           -- per hit
	launch: Vector3,          -- in attacker space: X right, Y up, Z forward
	attackerAnim: Animation,
	victimAnim: Animation,
}

type Saved = { massless: boolean, group: string }
type Session = {
	attacker: Model,
	victim: Model,
	move: GrabMove,
	weld: WeldConstraint,
	saved: { [BasePart]: Saved },
	tracks: { AnimationTrack },
	conns: { RBXScriptConnection },
	released: boolean,
}

local MAX_HOLD = 4 -- s, hard cap whatever the move says
local GRAB_IMMUNITY = 1.5
local sessions: { [Model]: Session } = {}
local lastRequest: { [Player]: number } = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function rootOf(model: Model): BasePart?
	local hum = model:FindFirstChildOfClass("Humanoid")
	return if hum then hum.RootPart else nil
end

local function alive(model: Model): boolean
	local hum = model:FindFirstChildOfClass("Humanoid")
	return hum ~= nil and hum.Health > 0
end

local function setOwner(root: BasePart, player: Player?)
	local ok = root:CanSetNetworkOwnership()
	if ok then
		root:SetNetworkOwner(player)
	end
end

local function playOn(model: Model, anim: Animation): AnimationTrack?
	local hum = model:FindFirstChildOfClass("Humanoid")
	local animator = hum and hum:FindFirstChildOfClass("Animator")
	if not animator then return nil end
	for _, t in animator:GetPlayingAnimationTracks() do
		t:Stop(0.05)
	end
	local track = animator:LoadAnimation(anim)
	track.Priority = Enum.AnimationPriority.Action4
	track.Looped = false
	track:Play(0.05)
	return track
end

-- Pull a desired CFrame back toward a safe origin if geometry is in the way.
local function safeCFrame(origin: Vector3, desired: CFrame, ignore: { Instance }): CFrame
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	local delta = desired.Position - origin
	if delta.Magnitude < 1e-3 then return desired end
	local hit = Workspace:Spherecast(origin, 1.5, delta, params)
	if hit then
		local pos = hit.Position - delta.Unit * 1.5
		return desired.Rotation + pos
	end
	return desired
end

local function release(s: Session, reason: string, launch: boolean)
	if s.released then return end
	s.released = true
	for _, c in s.conns do c:Disconnect() end
	sessions[s.attacker] = nil
	sessions[s.victim] = nil
	s.weld:Destroy()
	for _, t in s.tracks do t:Stop(0.1) end

	local aRoot, vRoot = rootOf(s.attacker), rootOf(s.victim)
	local vHum = s.victim:FindFirstChildOfClass("Humanoid")
	local aHum = s.attacker:FindFirstChildOfClass("Humanoid")
	for part, saved in s.saved do
		if part.Parent then
			part.Massless = saved.massless
			part.CollisionGroup = saved.group
		end
	end
	if vHum then
		vHum.PlatformStand = false
		vHum.AutoRotate = true
	end
	if aHum then aHum.AutoRotate = true end

	if vRoot and vRoot.Parent then
		vRoot.RootPriority = 0
		-- Reconcile: put the root where the body ended, upright, out of walls.
		if aRoot and aRoot.Parent then
			local target = aRoot.CFrame * s.move.victimEndOffset
			local look = target.LookVector * Vector3.new(1, 0, 1)
			local upright = if look.Magnitude > 1e-3
				then CFrame.lookAt(target.Position, target.Position + look)
				else CFrame.new(target.Position)
			vRoot.CFrame = safeCFrame(aRoot.Position, upright, { s.attacker, s.victim })
		end
		setOwner(vRoot, Players:GetPlayerFromCharacter(s.victim))
	end
	if aRoot and aRoot.Parent then
		aRoot.RootPriority = 0
		setOwner(aRoot, Players:GetPlayerFromCharacter(s.attacker))
	end

	s.victim:SetAttribute("GrabbedBy", nil)
	s.attacker:SetAttribute("Grabbing", nil)
	s.victim:SetAttribute("GrabImmuneUntil", now() + GRAB_IMMUNITY)
	local aState, vState = CombatState.get(s.attacker), CombatState.get(s.victim)
	if aState then aState:set("Idle") end
	if vState then vState:set("Idle") end
	s.victim:SetAttribute("StunUntil", now()) -- end the hold stun; the throw's knockdown sets its own

	if launch and aRoot and vRoot and alive(s.victim) then
		local l = s.move.launch
		local vel = aRoot.CFrame.RightVector * l.X + Vector3.yAxis * l.Y + aRoot.CFrame.LookVector * l.Z
		local victimPlayer = Players:GetPlayerFromCharacter(s.victim)
		if victimPlayer then
			KnockbackRemote:FireClient(victimPlayer, vel, 0.35) -- victim client owns its root again
		else
			vRoot.AssemblyLinearVelocity = vel -- NPC: the server owns it
		end
	end
	-- Log `reason` for telemetry (escape rate, interrupt rate, timeouts).
end

local function attach(attacker: Model, victim: Model, move: GrabMove)
	local aRoot, vRoot = rootOf(attacker), rootOf(victim)
	local vHum = victim:FindFirstChildOfClass("Humanoid")
	local aHum = attacker:FindFirstChildOfClass("Humanoid")
	if not (aRoot and vRoot and vHum and aHum) then return end

	aHum:UnequipTools()
	vHum:UnequipTools()
	victim:SetAttribute("GrabbedBy", attacker.Name) -- victim client: PlatformStand, Physics state, input off
	attacker:SetAttribute("Grabbing", victim.Name)
	local vState = CombatState.get(victim)
	if vState then vState:interrupt("Grabbed", MAX_HOLD) end -- cancels the victim's pending hits ("Grabbed" added to StateRules)
	vHum.PlatformStand = true
	vHum.AutoRotate = false

	local saved: { [BasePart]: Saved } = {}
	aRoot.RootPriority = 10
	vRoot.RootPriority = 0
	vRoot.CFrame = aRoot.CFrame * move.victimOffset
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = aRoot
	weld.Part1 = vRoot
	weld.Parent = aRoot
	for _, d in victim:GetDescendants() do
		if d:IsA("BasePart") then
			saved[d] = { massless = d.Massless, group = d.CollisionGroup }
			d.Massless = true -- after the weld exists
			d.CollisionGroup = "Grabbed"
		end
	end
	setOwner(aRoot, Players:GetPlayerFromCharacter(attacker))

	local s: Session = {
		attacker = attacker, victim = victim, move = move, weld = weld,
		saved = saved, tracks = {}, conns = {}, released = false,
	}
	sessions[attacker] = s
	sessions[victim] = s
	for _, pair in { { attacker, move.attackerAnim }, { victim, move.victimAnim } } do
		local track = playOn(pair[1] :: Model, pair[2] :: Animation)
		if track then table.insert(s.tracks, track) end
	end

	-- Every exit path ends in release().
	for _, m in { attacker, victim } do
		local hum = m:FindFirstChildOfClass("Humanoid")
		if hum then
			table.insert(s.conns, hum.Died:Connect(function() release(s, "died", false) end))
		end
		table.insert(s.conns, m.AncestryChanged:Connect(function(_, parent)
			if parent == nil then release(s, "removed", false) end
		end))
	end
	-- An interrupt on the attacker (stun from a third party) bumps its action token.
	local aState = CombatState.get(attacker)
	local token = if aState then aState.actionToken else 0
	for _, t in move.hitTimes do
		task.delay(t, function()
			if s.released or (aState and aState.actionToken ~= token) then
				release(s, "interrupted", false)
				return
			end
			vHum:TakeDamage(move.damage) -- route through your applyHit pipeline in real code
		end)
	end
	task.delay(math.min(move.duration, MAX_HOLD), function()
		release(s, "finished", true)
	end)
end

local function findVictim(attacker: Model, move: GrabMove): Model?
	local aRoot = rootOf(attacker)
	if not aRoot then return nil end
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { attacker }
	local boxCF = aRoot.CFrame * CFrame.new(0, 0, -(move.range / 2 + 1))
	local best: Model?, bestDist = nil, math.huge
	for _, part in Workspace:GetPartBoundsInBox(boxCF, Vector3.new(5, 6, move.range + 1), params) do
		local model = part:FindFirstAncestorOfClass("Model")
		local root = model and rootOf(model)
		if model and root and alive(model) and not sessions[model] then
			local immune = (model:GetAttribute("GrabImmuneUntil") :: number?) or 0
			local iframe = (model:GetAttribute("IFrameUntil") :: number?) or 0
			local d = (root.Position - aRoot.Position).Magnitude
			if now() >= immune and now() >= iframe and d < bestDist then
				best, bestDist = model, d
			end
		end
	end
	return best
end

local GrabMoves: { [string]: GrabMove } = require(ReplicatedStorage.Combat.GrabMoves) :: any

GrabRequest.OnServerEvent:Connect(function(player: Player, moveId: unknown)
	if typeof(moveId) ~= "string" then return end
	local move = GrabMoves[moveId]
	local character = player.Character
	if not move or not character or not alive(character) or sessions[character] then return end
	local t = now()
	if t - (lastRequest[player] or 0) < 0.25 then return end -- rate limit; real code: token bucket
	lastRequest[player] = t
	local state = CombatState.get(character)
	if not state or not state:canDo("Skill") then return end
	state:set("Startup", move.startup + 0.1)
	local token = state.actionToken
	task.delay(move.startup, function()
		if state.actionToken ~= token or not alive(character) then return end -- interrupted in startup
		local victim = findVictim(character, move)
		if not victim then
			state:set("Recovery", 0.6) -- whiff: long, punishable recovery
			return
		end
		-- Clash and tech checks go here: [[Grab Escapes Techs and Edge Cases]].
		state:set("Grabbing", nil) -- "Grabbing" added to StateRules with no allowed actions
		attach(character, victim, move)
	end)
end)

Players.PlayerRemoving:Connect(function(p) lastRequest[p] = nil end)
```

What the sketch leaves out on purpose: tech and clash resolution, placement checks before attaching, escape mashing and carries. Each has its own note. Damage should go through your single `applyHit` ([[Combat Architecture Overview]]), so block, armour and scaling rules apply.

## Common mistakes
- Welding without deciding ownership. The victim's client keeps simulating and either jitters or drags the attacker.
- Full-mass victim welded to the attacker: the attacker walks at half speed.
- `ChangeState(Physics)` from the server on a player. It doesn't stick; the owner must do it.
- Playing the victim's clip from the attacker's client. Only the attacker sees it.
- `task.wait` chains in one thread for damage and release with no token or released flag. A death mid-grab leaves the victim welded, massless and non-colliding forever.
- Restoring the root at its old position after a clip that moved the body. The victim snaps back several studs.
- Trusting the client's target argument. The request carries a move id only; the server picks the victim.
- Applying the throw velocity on the server to a player's root just after release. Ownership is changing hands, so the push gets eaten. Send it to the victim's client.

## Checklist
- [ ] `Grabbing` / `Grabbed` states in the state machine; action token checked on every delayed callback.
- [ ] Server-side victim detection, closest valid target, immunity and i-frame checks.
- [ ] One session per grab; `release()` guarded by a flag and reached from finish, death, removal, interrupt, escape and timeout.
- [ ] Victim massless, in a non-colliding group, `PlatformStand`, `AutoRotate` off, tools unequipped; restored on release.
- [ ] Ownership decided on attach and restored on release; tested with owners shown in a 2-player server.
- [ ] Paired clips started from the server in the same frame, `Animator:LoadAnimation`, priority `Action4`.
- [ ] Victim root reconciled to its body and pulled out of walls at release.
- [ ] Launch sent to the victim's client after release; NPCs launched on the server.
- [ ] Hard cap on hold time; post-grab immunity.

## Sources
- LihFolk Vault V2: Grabs, Carries and Throws - Moving Players Safely; Network Ownership; Replication and Ownership; Mounts and Rideable Creatures
- [Roblox docs: Network ownership](https://create.roblox.com/docs/physics/network-ownership)
- [Roblox docs: BasePart (SetNetworkOwner, CanSetNetworkOwnership, RootPriority, Massless)](https://create.roblox.com/docs/reference/engine/classes/BasePart)
- [Roblox docs: WorldRoot (collision groups, Spherecast, GetPartBoundsInBox)](https://create.roblox.com/docs/reference/engine/classes/WorldRoot)
- [Roblox docs: Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- [DevForum: Grabbing system (assemblies merge; set massless and ownership after the weld)](https://devforum.roblox.com/t/grabbing-system/1862994)
- [DevForum: Wresting character network ownership from the player (ownership reverts)](https://devforum.roblox.com/t/wresting-character-network-ownership-from-the-player/1561616)
- [DevForum: Network ownership resetting when welding (AreOwnersShown, client-side visual weld)](https://devforum.roblox.com/t/network-ownership-resetting-when-welding/3061870)
- [DevForum: Smooth weld between 2 characters (vehicle-style controller, tool equip bug)](https://devforum.roblox.com/t/smooth-weld-between-2-characters/2692221)
- [DevForum: Best method to move players and their animation victim](https://devforum.roblox.com/t/best-method-to-move-players-and-their-animation-victim/3055082)
- [DevForum: How to animate 2 characters and play it in-game like a takedown](https://devforum.roblox.com/t/how-to-animate-2-characters-and-play-it-in-game-like-a-takedown-animation/1625809)
- [YouTube: NoobDev - The Better Way to Make Grab Moves](https://www.youtube.com/watch?v=IRpz2tPVrzU) (weld slows the attacker; per-frame client CFrame)
- [YouTube: How to make a grab skill with a cutscene](https://www.youtube.com/watch?v=YeCvlQcNhsI) (anchor both roots, Moon camera)

Related: [[Grab Escapes Techs and Edge Cases]] · [[Carry Grip and Execute]] · [[Paired Grab Animations]] · [[Throw Feel and Wall Impacts]] · [[Grabs in TSB JJS and Deepwoken]] · [[Anti-Exploit for Combat]] · [[Combat Systems MOC]]
