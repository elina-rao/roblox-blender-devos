--!strict
-- Types.luau  ->  ReplicatedStorage/Shared/Combat/Types.luau
-- Every shared combat type in one place. Pure: no Roblox datatypes, so it runs under Lune.
-- Times are server seconds (workspace:GetServerTimeNow() in the game, plain numbers in tests).
-- Source notes: Move Data Schema (schema 1), Combat State Machine, Clashes Trades and Attack Priority,
-- Armor Types and Hyperarmor. Starter Combat Framework explains how they fit together.

---------------------------------------------------------------------------------------------
-- Move data (schema 1 from Move Data Schema; `tier` is the one field taken early from the
-- Move Data Schema v2 Proposal, optional with default 1, because Priority needs it)
---------------------------------------------------------------------------------------------
export type Vec3 = { x: number, y: number, z: number }
export type Window = { from: number, to: number } -- absolute seconds from cast start at anim.speed

export type Tag =
	"Melee" | "Projectile" | "Parryable" | "Feintable" | "Unblockable"
	| "GuardBreak" | "HyperArmor" | "HitsAirborne" | "Grab"

export type BoxShape = { kind: "Box", size: Vec3, offset: Vec3 }
export type SphereShape = { kind: "Sphere", radius: number, offset: Vec3 }
export type HitShape = BoxShape | SphereShape

export type HitEvent = {
	marker: string, -- KeyframeMarker name; `at` must equal marker time / anim.speed
	at: number,
	shape: HitShape,
	damage: number, -- % of max HP before combo scaling
	posture: number, -- posture damage when blocked
	hitstun: number,
	blockstun: number,
	knockback: { strength: number, up: number },
	hooks: { vfx: string, sfx: string }, -- hook ids, resolved by the client FX registry
}

export type CancelRule = { into: { string }, window: Window, onlyOnHit: boolean }

export type MoveDef = {
	id: string,
	name: string,
	schema: number,
	anim: { id: string, speed: number },
	startup: number, -- == hits[1].at
	recovery: { hit: number, block: number, whiff: number }, -- seconds after the LAST hit, per outcome
	cooldown: number,
	cost: { stamina: number },
	maxRange: number,
	tags: { Tag },
	hits: { HitEvent },
	cancels: { CancelRule },
	windows: { feint: Window?, armor: Window?, iframes: Window? },
	tier: number?, -- 1 Light, 2 Heavy, 3 Critical, 4 Ultimate (v2 proposal field; nil = 1)
}

-- An M1 chain is data too. minGap[n] = earliest start of step n+1 after the start of step n.
export type ChainDef = {
	id: string,
	steps: { string }, -- move ids, last one is the finisher
	minGap: { number }, -- #steps - 1 entries
	resetAfter: number, -- seconds without a press -> back to step 1
	finisherCooldown: number,
}

export type MoveSet = { moves: { [string]: MoveDef }, chains: { [string]: ChainDef } }

---------------------------------------------------------------------------------------------
-- State machine (Combat State Machine)
---------------------------------------------------------------------------------------------
export type State =
	"Idle" | "Startup" | "Active" | "Recovery" | "Blocking" | "Parrying"
	| "Dashing" | "Hitstun" | "Blockstun" | "GuardBroken" | "Knocked" | "Dead"

export type ActionKind = "M1" | "Heavy" | "Skill" | "Block" | "Parry" | "Dash" | "Feint" | "Jump"

export type Outcome3 = "hit" | "block" | "whiff" -- which recovery row the attacker ends up using

---------------------------------------------------------------------------------------------
-- Contact rules (Priority, adapted from Clashes Trades and Attack Priority)
---------------------------------------------------------------------------------------------
export type HitKind = "Strike" | "Throw" | "Projectile"
export type Tier = number
export type ArmorKind = "None" | "Reduction" | "Hits" | "Threshold" | "Hyper" | "TrueHyper"
export type Phase = "Idle" | "Startup" | "Active" | "Recovery" | "Stunned"

export type Armor = {
	kind: ArmorKind,
	untilT: number, -- armor is off when now >= untilT
	hitsLeft: number, -- "Hits"
	damageLeft: number, -- "Threshold"
	dr: number, -- damage multiplier while armored (1 = full damage)
}

export type Victim = {
	dead: boolean,
	invuln: { strike: number, throw: number, projectile: number },
	parryUntil: number,
	blocking: boolean,
	posture: number,
	maxPosture: number,
	armor: Armor,
	phase: Phase,
}

export type Hit = {
	now: number,
	kind: HitKind,
	tier: Tier,
	front: boolean,
	damage: number,
	postureDmg: number,
	tags: { [string]: boolean }, -- Unblockable, Unparryable, GuardBreak, ArmorBreak
}

export type Outcome =
	"Ignored" | "Invulnerable" | "Parried" | "GuardBreak" | "Blocked"
	| "Armored" | "ArmorBroken" | "Thrown" | "Hit" | "CounterHit" | "PunishCounter"

export type Contact = { outcome: Outcome, damage: number, stun: boolean, posture: number, armor: Armor }

export type Swing = { at: number, tier: Tier, absorbs: boolean }
export type Verdict = "Proceed" | "Cancel" | "Clash"

export type Event = {
	id: string, -- stable: attacker .. ":" .. seq .. ":" .. hitIndex .. ":" .. victim
	attacker: string,
	victim: string,
	at: number,
	tier: Tier,
	victimAbsorbs: boolean,
}

---------------------------------------------------------------------------------------------
-- Timeline (one cast scheduled on the server clock)
---------------------------------------------------------------------------------------------
export type CastPlan = {
	moveId: string,
	token: number, -- filled by StateCore.startMove
	castAt: number,
	speed: number,
	lead: number, -- capped attacker latency lead actually applied
	startupEnd: number, -- == hitTimes[1]
	activeEnd: number, -- last hit time (at least one frame after the first)
	hitTimes: { number }, -- absolute server times
	recoveryEnd: { hit: number, block: number, whiff: number },
	feintCloseAt: number?, -- nil = not feintable
	armorFrom: number,
	armor: Armor,
	iframes: Window?, -- absolute server times
}

---------------------------------------------------------------------------------------------
-- Fighter: everything the server knows about one combatant (player or NPC)
---------------------------------------------------------------------------------------------
export type GuardState = {
	parryFrom: number, -- server receive time of the last parry press
	parryUntil: number,
	parryReadyAt: number,
	posture: number,
	maxPosture: number,
	lastPostureHit: number,
}

-- def is captured once at cast time: a live data swap mid-swing cannot change a scheduled hit
export type ActiveMove = { def: MoveDef, plan: CastPlan, outcome: Outcome3, nextHit: number, seq: number }

export type Fighter = {
	id: string, -- "u<UserId>" or "npc<n>"; used in event ids and logs
	state: State,
	stateUntil: number, -- 0 = untimed (Idle, Blocking, Dead only)
	stunUntil: number, -- merged with max
	iframeUntil: number,
	actionToken: number,
	voided: { [number]: number }, -- token -> server time it was cancelled by interrupt/feint/death
	dead: boolean,
	blockHeld: boolean,
	blockFrom: number, -- when the current block started (a hit before it is not blocked)
	lockUntil: number, -- no new actions until (feint endlag)
	armorFrom: number,
	armor: Armor,
	move: ActiveMove?,
	guard: GuardState,
	combo: { hits: number, untilT: number }, -- victim-owned combo counter
}

---------------------------------------------------------------------------------------------
-- Resolve (the pure half of applyHit)
---------------------------------------------------------------------------------------------
export type MomentKind = "CounterHit" | "WhiffPunish" | "Parry" | "GuardBreak"

export type Stun = { state: State, duration: number }

export type Resolution = {
	outcome: Outcome,
	damage: number, -- % of max HP, after combo scaling, counter bonus and armor dr
	posture: number, -- victim posture after the hit
	armor: Armor, -- victim armor after the hit
	victimStun: Stun?,
	attackerStun: Stun?,
	knockback: { strength: number, up: number }?,
	attackerOutcome: Outcome3?, -- recovery row for the attacker (nil = leave as is)
	moment: MomentKind?,
	hooks: { vfx: string, sfx: string },
	comboHits: number, -- victim combo length after this hit
}

return {}
