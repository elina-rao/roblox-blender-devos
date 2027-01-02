---
tags: [combat, state-machine, architecture, server-authority, luau]
source_confidence: medium
updated: 2026-11-05
---
# Combat State Machine

> [!tldr]
> - Give each character **one primary state** (Idle, Startup, Active, Recovery, Blocking, Parrying, Dashing, Hitstun, Blockstun, GuardBroken, Knocked, Ragdoll, Dead). Layer **flags** on top: i-frames, armor (one of five kinds: Reduction, Hits, Threshold, Hyper, TrueHyper; [[Armor Types and Hyperarmor]]), airborne, sprinting.
> - Transitions come from a **table**, not from scattered `if stunned then return end` checks.
> - Store timed states as **server-time deadlines** (`StunUntil = GetServerTimeNow() + 0.4`), not as booleans flipped back by `task.delay`. A deadline expires by itself even if a script errors. Overlapping stuns merge with `max`.
> - Mirror the state to clients as **attributes** on the character, read-only for them. The client predicts its own state locally and accepts corrections from the server.
> - A monotonically increasing **action token** cancels pending hits and recoveries when a stun or feint interrupts.

Revised 2026-11-05: armor flag changed from `ArmorUntil`/`ArmorHP` with "super armor" and "hyper armor" to the five-kind armor record, and `interrupt()` now clears `ArmorUntil`, as found by [[Armor Types and Hyperarmor]].

## Why a central machine

Most broken combat code has the same bug: a stunned player can still attack, or a blocking player can still dash, because each script checks its own subset of booleans. ArTheDev's videos make the same point: a state manager plus an animation handler prevents most of these conflicts. The machine answers one question, "can this character start action X right now?", and it is the only place that writes state.

## States and phases

An attack is split into phases taken from frame data ([[Combat Balancing Numbers]]):

| State | Can be interrupted by a hit? | Can cancel into | Notes |
|---|---|---|---|
| Idle / Moving | yes | anything | |
| Startup (windup) | yes (counter-hit bonus) | feint, dash (if allowed), block | Feint window lives here ([[Input Buffering Cancels and Feints]]) |
| Active | yes, unless its armor absorbs the hit (any kind except Reduction) | nothing, except hit-confirm cancels on hit | Hitbox live |
| Recovery (endlag) | yes (punish window) | next combo link (inside the link window), dash cancel (costly) | |
| Blocking | blockstun on hit | parry (re-press), release | Facing check |
| Parrying | parry window, then forced block or vulnerable | — | [[Block Parry and Posture]] |
| Dashing | i-frames for N s | attack cancel late in the dash | [[Dodge Dash and I-frames]] |
| Hitstun / Blockstun | refreshed by hits | burst/evasive (if the game has one) | [[Stun Hitstun and Knockback]] |
| GuardBroken | yes, takes bonus damage | nothing | ~1 s |
| Knocked / Ragdoll | per design (OTG rules) | get-up with invulnerability | [[Ragdoll on R6]] |

### Flags (orthogonal)
- `IFrameUntil`: ignore hits completely.
- `ArmorKind` / `ArmorFrom` / `ArmorUntil` / `ArmorHits` / `ArmorLeft`: the armor record from [[Armor Types and Hyperarmor]], set at cast start from move data. **Reduction** lowers damage but still stuns; **Hits** and **Threshold** absorb stun until a hit count or cumulative damage runs out; **Hyper** absorbs everything except `ArmorBreak` moves; **TrueHyper** can't be broken (ultimates only). Throws, parry and dodge beat every kind. `interrupt()` and any cancel set `ArmorUntil = 0`.
- `Airborne`: changes which moves are legal and how knockback applies ([[Combo Scaling Resets and Air Combos]]).
- `ComboImmuneUntil`: anti-infinite immunity after a combo ends or after a knockdown.

## Transition table (data)

```lua
--!strict
-- ReplicatedStorage/Combat/StateRules.luau  (UNTESTED sketch)
export type State = "Idle" | "Startup" | "Active" | "Recovery" | "Blocking" | "Parrying"
	| "Dashing" | "Hitstun" | "Blockstun" | "GuardBroken" | "Knocked" | "Dead"
export type ActionKind = "M1" | "Heavy" | "Skill" | "Block" | "Parry" | "Dash" | "Feint" | "Jump"

-- [current state] -> set of allowed actions
local ALLOWED: { [State]: { [ActionKind]: boolean } } = {
	Idle      = { M1 = true, Heavy = true, Skill = true, Block = true, Parry = true, Dash = true, Jump = true },
	Startup   = { Feint = true },
	Active    = {},
	Recovery  = { M1 = true, Dash = true }, -- the link window is checked separately
	Blocking  = { Parry = true, Dash = true },
	Parrying  = {},
	Dashing   = { M1 = true, Skill = true }, -- late-dash attack cancel, gated by time
	Hitstun   = {},
	Blockstun = {},
	GuardBroken = {},
	Knocked   = {},
	Dead      = {},
}

return ALLOWED
```

## Server state object (untested)

```lua
--!strict
-- ServerScriptService/Combat/CombatState.luau  (UNTESTED sketch)
local Workspace = game:GetService("Workspace")
local StateRules = require(game:GetService("ReplicatedStorage").Combat.StateRules)

type State = StateRules.State
type ActionKind = StateRules.ActionKind

export type CombatState = {
	character: Model,
	state: State,
	stateUntil: number, -- server time when the timed state ends (0 = untimed)
	actionToken: number,
	canDo: (self: CombatState, kind: ActionKind) -> boolean,
	set: (self: CombatState, s: State, duration: number?) -> (),
	interrupt: (self: CombatState, s: State, duration: number) -> (),
	tick: (self: CombatState) -> (),
}

local CombatState = {}
CombatState.__index = CombatState

local registry: { [Model]: CombatState } = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

function CombatState.new(character: Model): CombatState
	local self = setmetatable({
		character = character,
		state = "Idle" :: State,
		stateUntil = 0,
		actionToken = 0,
	}, CombatState) :: any
	registry[character] = self
	character.Destroying:Connect(function() registry[character] = nil end)
	character:SetAttribute("CombatState", "Idle")
	return self
end

function CombatState.get(character: Model): CombatState?
	return registry[character]
end

function CombatState:tick()
	-- lazy expiry: called before every read
	if self.stateUntil > 0 and now() >= self.stateUntil then
		self.state = "Idle"
		self.stateUntil = 0
		self.character:SetAttribute("CombatState", "Idle")
	end
end

function CombatState:canDo(kind: ActionKind): boolean
	self:tick()
	if (self.character:GetAttribute("StunUntil") :: number? or 0) > now() then
		return false
	end
	local allowed = StateRules[self.state]
	return allowed ~= nil and allowed[kind] == true
end

function CombatState:set(s: State, duration: number?)
	self.state = s
	self.stateUntil = if duration then now() + duration else 0
	self.character:SetAttribute("CombatState", s)
	self.character:SetAttribute("CombatStateUntil", self.stateUntil)
end

-- Hit reactions: invalidate any pending hit or recovery and merge timed stuns with max().
function CombatState:interrupt(s: State, duration: number)
	self.actionToken += 1
	self.character:SetAttribute("ArmorUntil", 0) -- an interrupt ends any armor window (Armor Types and Hyperarmor)
	local untilT = now() + duration
	local prev = self.character:GetAttribute("StunUntil") :: number? or 0
	self.character:SetAttribute("StunUntil", math.max(prev, untilT))
	self:set(s, duration)
end

return CombatState
```

The client reads `CombatState`, `CombatStateUntil` and `StunUntil` with `GetAttributeChangedSignal` for its UI and its local "can I?" checks. Clients compare against `workspace:GetServerTimeNow()` as well, so both sides share one clock.

## Client prediction of its own state

The attacking client sets its local state at once (plays Startup), so input feels instant. If the server rejects the action (on cooldown, stunned in a hit the client hasn't seen yet), the server attribute stays or becomes Hitstun. The client then stops the track and snaps to the server state. Keep this rare by having the client run the same `canDo` checks against replicated attributes first.

## Common mistakes
- Booleans (`isStunned`) reset by `task.delay`. A second stun gets cut short by the first stun's timer. Use `max` deadlines.
- Letting clients write combat attributes. Attributes set by a client on its own character do **not** replicate to the server, but local scripts may still read their own fake value. The server must always read its own copy.
- Checking state only at input time, not again at hit time. The attacker gets stunned during startup and the hit lands anyway.
- Separate state machines for M1 and abilities.
- Forgetting `Dead`: a dead character keeps parrying.

## Checklist
- [ ] One primary state plus flags; transitions defined in a table.
- [ ] Timed states use server-time deadlines and expire lazily.
- [ ] `interrupt()` increments the action token; delayed callbacks compare tokens.
- [ ] Client mirrors attributes and runs identical `canDo` checks.
- [ ] Death, respawn and character removal clean up the registry.

## Sources
- LihFolk V2: Server-Authoritative Freeze and Stun Timestamps, Combat Systems Architecture
- [Roblox docs: Workspace:GetServerTimeNow](https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow)
- [Roblox docs: Instance attributes](https://create.roblox.com/docs/reference/engine/classes/Instance#SetAttribute)
- [YouTube: ArTheDev - Don't Build Your Combat System Until You Watch This](https://www.youtube.com/watch?v=Aoc9HkGHu_8)
- [YouTube: ArTheDev - The Combat System Tutorial Everyone's Been Waiting For](https://www.youtube.com/watch?v=Pi8rQ9gGTKE)
- [Game Programming Patterns: State](https://gameprogrammingpatterns.com/state.html)

Related: [[Combat Architecture Overview]] · [[Combat Animation Timing]] · [[Combat Systems MOC]]
