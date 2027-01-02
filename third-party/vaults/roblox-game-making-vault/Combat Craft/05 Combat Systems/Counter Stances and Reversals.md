---
tags: [combat, counter, reversal, riposte, invincibility, counterplay, server-authority, design, luau]
source_confidence: medium (TSB, JJS and Deepwoken values from their Fandom wikis read through the MediaWiki API on 2026-11-05; fighting-game values from Dustloop, Wavu and SuperCombo pages read the same day; Roblox numbers are rule of thumb; the Luau sketch is untested)
updated: 2026-11-05
---
# Counter Stances and Reversals

> [!tldr]
> - A **counter** is a committed defensive move that negates a hit and retaliates on its own, without block, parry or dodge (the Deepwoken wiki's own definition). It differs from a parry by being **longer, rarer and louder**: a 0.35–1.1 s window on a 14–20 s cooldown instead of a ~0.2 s window on a ~1 s cooldown.
> - Five shapes: **counter stance** (TSB Prey's Peril, JJS Manji Kick), **parry-riposte** (parry, then a guaranteed punish), **invincible reversal** (SF Shoryuken, SF6 Drive Reversal), **armored counter** (Tekken power crush, Deepwoken Punishment: absorb, then return damage), **reflect or aura** (Deepwoken Prediction and Payback, Equalizer's blue aura).
> - Every counter needs a **non-timing hard counter**. Grabs always beat it. Multi-hits, delayed hits, projectiles (unless it reflects) and tagged "counter-break" moves (Tekken 8 Reversal Break; TSB's list of moves that go through Death Counter) can too. Without one, the counter becomes the answer to everything.
> - **Risk and reward:** a vulnerable startup (Punishment 0.2 s), whiff endlag (Punishment 0.7 s), a full cooldown on a miss and a **refund on success** (JJS Supernova and Eye Catching: no cooldown if landed; Mahoraga's Adaptation: 5 s on a miss, 2 s on a counter).
> - **Server:** the counter is a pair of server-time deadlines (`opensAt`, `closesAt`), checked in `applyHit` **after i-frames and before parry and block**. It is consumed atomically on the first qualifying hit, with a small defender-favoured grace after it closes. Cinematic counters lock both players with a capped, symmetric protection window ([[Multiplayer Cinematics and Fairness]]).

Labels: **[Wiki]** Fandom wikis via MediaWiki API, 2026-11-05 · **[FG]** fighting-game wikis (Dustloop, Wavu, SuperCombo) · **[DevForum]** · **[Rule of thumb]** · **[Computed]**.

## 1. What a counter is (and isn't)

| Verb | Window | Cost of a miss | Reward | Answer that beats it |
|---|---|---|---|---|
| Block | Held | None (posture) | Nothing; chip saved | Guard-break, grab |
| Parry | ~0.15–0.3 s | ~1 s cooldown or recovery | Turn back, posture, small stun ([[Block Parry and Posture]]) | Feint, delay |
| Dodge | ~0.3 s i-frames | Recovery, charge | Position | Tracking or late hitbox |
| **Counter** | **0.35–1.1 s** | **Endlag + 14–20 s cooldown** | **Damage + turn steal + often a cinematic** | **Grab, multi-hit, delay, "don't attack"** |

A parry tests timing; a counter tests **prediction**. You choose to stop attacking for half a second and bet that the opponent presses into you. That makes counters a **read tool for defenders and a bait tool for attackers**. JJS's tips page describes feinted air moves as a way to bait counters out [Wiki].

In a Deepwoken-style game the parry already does most of the counter's job. So the counter must be a **kit skill with a different shape**, not a second parry: longer window, damage on success, a clear tell, a long cooldown, and a list of moves that beat it.

## 2. Five shapes of counter

| Shape | How it works | Examples | Typical numbers | Strength | Weakness |
|---|---|---|---|---|---|
| **Counter stance** | Enter a pose; if hit by a qualifying attack, negate it and play an auto counter-attack | TSB Prey's Peril (17 s), Split Second Counter (17 s); JJS Manji Kick (0.6 s window, 20 s), Door Guard (0.6 s, 16 s), Supernova (0.6 s), Eye Catching (0.75 s) [Wiki] | 0.35–1.1 s window, 14–20 s cooldown | Big reward, readable | Grabs, multi-hits, delays, projectiles; whiff endlag |
| **Parry-riposte** | A normal parry opens a short window for a guaranteed punish | Souls riposte, Mordhau riposte, For Honor parry punish, SF6 Perfect Parry ([[Parry Systems Across Games - Numbers]]) | Parry ~0.2 s, then a guaranteed attack | Uses the existing parry | Punish must be sized to *one* hit |
| **Invincible reversal** | An attack with i-frames from its first frame through startup; wins against anything that overlaps it | SF6 LP Shoryuken: 5 f startup, airborne-invulnerable frames 1–14, −23 on block; OD Shoryuken: frames 1–8 fully invulnerable, −40 on block; SF6 Drive Reversal: frames 1–22 invulnerable, −6 on block [FG] | Startup ~0.1–0.35 s, huge block disadvantage | Breaks pressure on wake-up | Baited by blocking ("safe jump", "meaty" in the Dustloop glossary) [FG] |
| **Armored counter** | Absorb the hit (taking some or all damage), then hit back with bonus damage | Tekken power crush (armor from about frame 7, beats highs and mids, loses to lows and throws) [FG]; Deepwoken Punishment: counters for 0.55 s, follow-up scales with the absorbed hit [Wiki] | Armor from 0.1–0.2 s | Doesn't need i-frames | Lows/grabs; damage still taken |
| **Reflect / aura** | While active, damage or projectiles bounce back, or the next hit stuns the attacker | Deepwoken Prediction (deflects), Payback (reflects for ~1.25–2.5 s by variant; absorbs 80% while charging), Equalizer (landed whip gives a blue aura that stuns the next attacker ~2 s) [Wiki] | 1–2.5 s | Covers multiple attackers | Usually long cooldown or resource cost |

## 3. What beats a counter

The counterplay contract in [[Move Roles and Counterplay]] says a counter must not beat everything. The reference games publish their exceptions:

| Beats counters | Evidence | Our rule |
|---|---|---|
| **Grabs** | Tekken: throws can't be parried, and in Tekken 8 a throw against a parry becomes unbreakable [FG]. Throws beat Tekken power crushes too [FG] | Grabs always ignore counter stances; a grab during a counter stance can't be teched |
| **Multi-hits / successive hits** | Deepwoken Prediction needs the Successive Prediction talent to handle multi-hits [Wiki]; Smash allows one parry per shield release ([[Parry Systems Across Games - Numbers]]) | The counter consumes the first hit; later hits from the same move resolve normally unless the counterer is already in i-frames |
| **Delays and feints** | JJS tips: feinted mobility moves bait counters [Wiki] | Counters with 0.4–0.75 s windows lose to a 0.6–0.9 s delayed hit |
| **Attack type outside the counter's list** | JJS publishes a counter × attack-type table: most counters take melee only; Manji Kick also takes bullets; Mahoraga's Parry takes melee, bullet, swarm and explosion; none take domains [Wiki] | Each counter lists the damage types it counters, reflects, or merely evades |
| **Counter-break moves** | Tekken 8 "Reversal Break" ignores parries and power crush armor, giving a counter hit [FG]. TSB lists moves that bypass Death Counter: The Final Hunt, Speedblitz Dropkick, Atomic Slash, Death Blow, the last slam of Brutal Beatdown [Wiki] | A `counterBreak` flag in move data ([[Move Data Schema]]), with a distinct tell |
| **Turning away / position** | TSB Prey's Peril fails if the user turns away from the attacker [Wiki] | Frontal-only counters use the same facing check as block |
| **Not attacking** | Death Blow without a hit: after the stance it slams anyway (25–55%) [Wiki]. Most counters just whiff | Whiff endlag long enough to punish with a dash-in |

> [!note] Counter vs counter
> TSB lets one counter catch another's counter-attack: Prey's Peril's juggle can be countered by Prey's Peril, Split Second Counter, Death Counter or Death Blow [Wiki]. It's fun once, but it creates chains. **Default: counter-attacks are not counterable** (`isCounterAttack` in the sketch); allow at most one chain if you want the clip moment.

## 4. Risk and reward

Values in seconds. Window share = window ÷ (startup + window + whiff endlag) [Computed].

| Counter | Startup | Window | Whiff endlag | Miss cooldown | Success cooldown | Reward |
|---|---|---|---|---|---|---|
| Deepwoken Punishment [Wiki] | 0.2 (hit here = cancelled) | 0.55 | 0.7 | short | short | Recast for an AoE swing with a 0.35 s windup, +40–100% of absorbed damage; still parryable |
| Deepwoken Unbidden Counter (weapon crit) [Wiki] | — | — | — | 8 | 6 | Stun attacker, slight hyperarmor, i-frames, +15% Ether, +30% posture; costs 25% Ether |
| Deepwoken Prediction + Twelve Steps Ahead [Wiki] | — | — | — | doubles (max 30) | halves (min 2) | Deflect |
| JJS Supernova [Wiki] | — | 0.6 | — | 15 | 0 | 14 damage + 4 orbs |
| JJS Eye Catching [Wiki] | — | 0.75 | — | 14 | 0 | Dodge + knockdown, counters bullets too |
| JJS Adaptation (Mahoraga) [Wiki] | — | 0.4 | — | 5 | 2 | Heal 15, damage reduction vs that type |
| JJS Brothers (awakening) [Wiki] | — | 1.1 | endlag either way | 45 | 45 | 80 damage Black Flash, full i-frames |
| TSB Prey's Peril [Wiki] | instant | unpublished | — | 17 | 17 | 21% juggle, armor; reflects projectiles |
| TSB Death Counter (ult) [Wiki] | — | **10 s** | — | one use | one use | Guaranteed kill |

Patterns:
1. **Long window ↔ huge cost.** Death Counter's 10 s window is single-use in an awakening and has a long list of moves that bypass it. Brothers' 1.1 s window sits on a 45 s cooldown.
2. **Refund on success** is everywhere (JJS zero-cooldown counters, Unbidden 8→6 s, Adaptation 5→2 s, Twelve Steps Ahead halving). It is the same lesson as parry: guessing costs, reading pays ([[Anti-Spam and Whiff Penalties]]).
3. **The startup is part of the risk.** Punishment can be hit out of its 0.2 s windup. That gives attackers a reaction answer (hit the pose before it's live), not just a read.
4. **Damage is modest unless it's an ult.** JJS counters deal 5–14 against 85–100 HP. Their value is the turn steal ([[Power Budget and Kit Balancing]]).

### Starting values for your game [Rule of thumb]

| Knob | Value | Why |
|---|---|---|
| Startup (pose, not yet live) | 0.10–0.15 s | Lets the stance replicate before it's live, so attackers at 100–150 ms can see it; gives a hit-the-startup answer |
| Window | 0.45–0.6 s | JJS cluster 0.4–0.75; longer than any parry so it reads as a different verb |
| Grace after close | 0.05–0.08 s | Same defender-favoured grace as parry ([[Ping and Parry Fairness]]) |
| Whiff endlag | 0.6–0.8 s | Punishment uses 0.7; must exceed our fastest dash-in plus M1 startup |
| Miss cooldown | 15–18 s | TSB/JJS band; creates a "counter is down" window ([[Cooldown and Status Display]]) |
| Success cooldown | 6–8 s, or half | Refund without making it spammable in a long duel |
| Counter-attack damage | 8–14% HP, no ragdoll | The turn steal is the prize. Blade Master's counter doesn't ragdoll, so the user can combo from it; pick one or the other |
| Window share | ≈0.4 [Computed: 0.5 ÷ (0.12 + 0.5 + 0.7)] | Higher than parry's 0.25–0.35 because the cooldown, not the endlag, is the main anti-spam |

## 5. Telegraph and bait

- **The stance must read as "don't attack".** One silhouette, one colour and one sound per counter family ([[Animating Counter Moves on R6]]). TSB's Death Counter is the deliberate exception: its only external tell is HP regeneration [Wiki]. That's acceptable only for a single-use ultimate with a bypass list.
- **Show the remaining window.** Payback's green circle shrinks until it ends; Punishment's torso circle turns red when it catches [Wiki]. A shrinking ring tells the attacker exactly how long to wait.
- **Show readiness.** JJS Aspiring Mangaka's staff turns red as awakening fills, so careful opponents know Foresight is available [Wiki]. Show counter cooldowns of enemies in your HUD if you want reads, hide them if you want guesses (pick one; [[Cooldown and Status Display]]).
- **Baiting tools the attacker should have:** a feint ([[Input Buffering Cancels and Feints]]), a delayed second hit (JJS Divergent Fist, [[Kit Structures in TSB JJS and Deepwoken]]), a grab, and a projectile that the counter can't reflect. Each kit needs at least one ([[Move Roles and Counterplay]]).

## 6. Server implementation

### Resolution order inside `applyHit`

```
1. victim IFrameUntil > t                         -> "Dodged"
2. Counter.resolve(victim, hit)                   -> "Countered" | "Reflected" | "Evaded" | "Failed" | "NotCountering"
3. Guard.resolve (parry -> block, with facing)    -> see [[Block Parry and Posture]]
4. raw hit: damage, hitstun, knockback; if victim was in counter startup -> Counter.cancel(victim)
```

Counter sits before parry because a character in a counter stance is committed and can't parry. It sits after i-frames because a dodging character can't be "countering".

### When the window and a hit coincide

| Case | Resolution |
|---|---|
| Hit resolves inside `[opensAt, closesAt]` | Counter triggers once. The record is removed **before** consequences run, so a second hit in the same step can't trigger it again |
| Hit resolves within `GRACE` after `closesAt` | Still counters (defender-favoured, like parry grace) |
| Hit resolves during startup (`t < opensAt`) | Normal hit; the counter is cancelled and its miss cooldown stays (Punishment works this way [Wiki]) |
| Counter press reaches the server after the hit already applied | The hit stands. Never undo applied damage; latency is covered by the grace and by the window opening from server receive time ([[Server Validation and Lag Compensation]]) |
| Two attackers hit in the same frame | The first processed triggers. The counterer gets `IFrameUntil` for the counter-attack, so the second whiffs (JJS: counters gain i-frames [Wiki]) |
| Hit is a grab or tagged `counterBreak` | Counter fails, the record clears, and the hit lands (optionally as a counter-hit with bonus damage, as in Tekken 8 [FG]) |
| Damage type not in the counter's list | `"Failed"`: hit lands normally |
| Damage type marked `Evade` (JJS ◯) | Hit is negated, no counter-attack, the stance ends |
| Projectile with `Reflect` response | Hand the projectile back to the projectile service with the counterer as owner ([[Projectiles in Melee PvP]]) |
| Hit from behind on a frontal-only counter | `"Failed"` (TSB Prey's Peril rule [Wiki]) |
| The incoming hit is itself a counter-attack | `"Failed"` by default (no counter chains) |
| Counterer dies, leaves or is grabbed during the stance | `Counter.clear(char)` from the same cleanup that ends grab sessions ([[Grab Escapes Techs and Edge Cases]]) |

### Cinematic counters

A cinematic counter (Death Counter, Death Blow, Brothers) locks both players. Use the rules in [[Multiplayer Cinematics and Fairness]]: write `CinematicUntil` on both, cap it (film length + ~0.25 s, hard cap ~3 s), give both i-frames against third parties for the same capped time, disable the victim's burst (JJS counters disable ragdoll cancel [Wiki]; see [[Combo Breakers and Bursts]]), schedule damage at the climax on server time, and end early on death or leave.

### Strict Luau sketch (UNTESTED)

```lua
--!strict
-- ServerScriptService/Combat/Counter.luau  (UNTESTED sketch)
-- Deadlines use Workspace:GetServerTimeNow(), like IFrameUntil in [[Dodge Dash and I-frames]].
local Workspace = game:GetService("Workspace")

export type DamageType = "Melee" | "Projectile" | "Grab" | "Explosion"
export type Response = "Counter" | "Reflect" | "Evade" | "None"
export type Resolution = "Countered" | "Reflected" | "Evaded" | "Failed" | "NotCountering"

export type CounterDef = {
	id: string,
	startup: number, -- pose is up, counter not live yet
	window: number,
	whiffEndlag: number,
	cooldownMiss: number,
	cooldownHit: number, -- refund on success
	frontalOnly: boolean,
	halfAngleDeg: number,
	triggerLock: number, -- counterer's i-frames and action lock on success
	responses: { [DamageType]: Response },
}

export type IncomingHit = {
	attacker: Model,
	damageType: DamageType,
	counterBreak: boolean, -- grabs and "reversal break" moves
	isCounterAttack: boolean, -- no counter chains
}

type Active = { def: CounterDef, opensAt: number, closesAt: number }

local GRACE = 0.06
local MAX_LOCK = 3.0

local active: { [Model]: Active } = {}
local readyAt: { [Model]: number } = {}

local Counter = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function rootOf(char: Model): BasePart?
	local r = char:FindFirstChild("HumanoidRootPart")
	if r and r:IsA("BasePart") then
		return r
	end
	return nil
end

local function isFrontal(victim: Model, attacker: Model, halfAngleDeg: number): boolean
	local vr, ar = rootOf(victim), rootOf(attacker)
	if not vr or not ar then
		return false
	end
	local to = (ar.Position - vr.Position) * Vector3.new(1, 0, 1)
	if to.Magnitude < 0.5 then
		return true
	end
	local look = vr.CFrame.LookVector * Vector3.new(1, 0, 1)
	return look.Unit:Dot(to.Unit) >= math.cos(math.rad(halfAngleDeg))
end

local function setLock(char: Model, untilT: number)
	local prev = (char:GetAttribute("ActionLockUntil") :: number?) or 0
	char:SetAttribute("ActionLockUntil", math.max(prev, untilT))
end

-- Called by the ability runner after its own rate limit and state checks.
function Counter.start(char: Model, def: CounterDef): boolean
	local t = now()
	if t < (readyAt[char] or 0) then
		return false
	end
	local cur = active[char]
	if cur and t <= cur.closesAt + GRACE then
		return false
	end
	local opensAt = t + def.startup
	local closesAt = opensAt + def.window
	active[char] = { def = def, opensAt = opensAt, closesAt = closesAt }
	-- Assume a whiff: miss cooldown and whiff endlag are set now as deadlines.
	-- Success overwrites both, so no timer has to "end" the counter.
	readyAt[char] = t + def.cooldownMiss
	setLock(char, closesAt + def.whiffEndlag)
	char:SetAttribute("CounterId", def.id)
	char:SetAttribute("CounterOpensAt", opensAt)
	char:SetAttribute("CounterUntil", closesAt) -- clients draw the stance and the shrinking ring
	return true
end

function Counter.cancel(char: Model)
	active[char] = nil
	char:SetAttribute("CounterUntil", 0)
end

function Counter.clear(char: Model)
	active[char] = nil
	readyAt[char] = nil
end

function Counter.resolve(victim: Model, hit: IncomingHit): Resolution
	local a = active[victim]
	if not a then
		return "NotCountering"
	end
	local t = now()
	if t > a.closesAt + GRACE then
		active[victim] = nil -- expired whiff; its endlag deadline is already set
		return "NotCountering"
	end
	if t < a.opensAt then
		return "NotCountering" -- startup: caller applies the hit and cancels
	end
	local def = a.def
	local response: Response = def.responses[hit.damageType] or "None"
	local frontalOk = (not def.frontalOnly) or isFrontal(victim, hit.attacker, def.halfAngleDeg)
	if hit.counterBreak or hit.isCounterAttack or response == "None" or not frontalOk then
		Counter.cancel(victim)
		return "Failed"
	end
	-- Consume first, then apply consequences: one hit, one trigger.
	active[victim] = nil
	victim:SetAttribute("CounterUntil", 0)
	readyAt[victim] = t + def.cooldownHit
	local lockEnd = t + math.min(def.triggerLock, MAX_LOCK)
	victim:SetAttribute("IFrameUntil", math.max((victim:GetAttribute("IFrameUntil") :: number?) or 0, lockEnd))
	victim:SetAttribute("ActionLockUntil", lockEnd) -- replaces the whiff endlag
	if response == "Counter" then
		return "Countered"
	elseif response == "Reflect" then
		return "Reflected"
	end
	return "Evaded"
end

-- Cinematic counters: symmetric, capped protection for both. The caller
-- interrupts the attacker's current action through the combat state machine.
function Counter.lockPair(counterer: Model, attacker: Model, length: number): number
	local t = now()
	local untilT = t + math.min(length + 0.25, MAX_LOCK)
	for _, c in { counterer, attacker } do
		c:SetAttribute("CinematicUntil", untilT)
		c:SetAttribute("IFrameUntil", math.max((c:GetAttribute("IFrameUntil") :: number?) or 0, untilT))
	end
	attacker:SetAttribute("NoBurstUntil", untilT)
	return untilT
end

return Counter
```

Notes on the sketch:
- `IFrameUntil` on the attacker during a cinematic protects them from third parties. The counter-attack's own damage must bypass that check, so the cinematic damage call passes a flag that skips step 1 of `applyHit` for the counterer's scheduled hits only.
- The miss cooldown and whiff endlag are written at start and overwritten on success. That follows the deadline rule in [[Combat State Machine]]: nothing breaks if a script errors mid-counter.
- `readyAt` lives on the server only. The client gets the cooldown through an attribute for the HUD.
- The DevForum answers to "how do I make a TSB counter" boil down to "set a Counter attribute and have the attacker's hit script check it" [DevForum]. That's the right core idea; the sketch adds deadlines, the atomic consume, type and facing rules and grace.

## Common mistakes

- A counter implemented on `Humanoid.HealthChanged`. It fires **after** the damage is applied, so the counterer always eats the hit first (a DevForum attempt did this [DevForum]).
- A boolean `Countering = true` flipped back by `task.wait(0.6)`. If the script errors or the character respawns, the flag sticks. Use deadlines.
- No atomic consume: two hits in one step trigger two counter-attacks.
- Counters that cover melee, projectiles, grabs and explosions. JJS's table shows almost every counter is melee-only or melee + bullet.
- Counter-attacks that can be countered again, creating loops of cinematic.
- A hidden counter (no tell) on a normal cooldown. Death Counter gets away with it only as a single-use ult with a published bypass list.
- No whiff endlag, so the counter is free to throw out on every read.
- Huge counter damage plus ragdoll plus combo follow-up: pick one.
- Opening the window from a client timestamp. Open it from server receive time, then add grace.
- Cinematic counters with no cap on protection, giving a spammable invincibility exploit.

## Checklist

- [ ] Each counter is one of the five shapes and has a written tell, window, startup, endlag, miss and success cooldown.
- [ ] `responses` per damage type (counter, reflect, evade, none), mirroring JJS's table.
- [ ] Grabs and `counterBreak` moves beat every counter; each kit has at least one bait tool.
- [ ] `applyHit` order: i-frames → counter → parry → block → hit.
- [ ] Atomic consume and grace; startup hits cancel the counter.
- [ ] Counter-attacks flagged `isCounterAttack`; no chains by default.
- [ ] Cinematic counters capped and symmetric; burst disabled during them; cleanup on death and leave.
- [ ] Tested at 50, 150 and 250 ms with the Counter mode of [[Training Dummies for Combat Testing]].

## Sources

- TSB Wiki (MediaWiki API, 2026-11-05): [The Strongest Hero](https://the-strongest-battlegrounds.fandom.com/wiki/The_Strongest_Hero) · [Hero Hunter](https://the-strongest-battlegrounds.fandom.com/wiki/Hero_Hunter) · [Blade Master](https://the-strongest-battlegrounds.fandom.com/wiki/Blade_Master) · [Brutal Demon](https://the-strongest-battlegrounds.fandom.com/wiki/Brutal_Demon) · [Destructive Cyborg](https://the-strongest-battlegrounds.fandom.com/wiki/Destructive_Cyborg)
- JJS Wiki (MediaWiki API, 2026-11-05): [Controls & Mechanics (Counters and Damage Types tabs)](https://jujutsu-shenanigans.fandom.com/wiki/Controls_%26_Mechanics) · [Tips & Techs](https://jujutsu-shenanigans.fandom.com/wiki/Tips_%26_Techs) · [Blood Manipulator](https://jujutsu-shenanigans.fandom.com/wiki/Blood_Manipulator) · [Restless Gambler](https://jujutsu-shenanigans.fandom.com/wiki/Restless_Gambler) · [Mahoraga](https://jujutsu-shenanigans.fandom.com/wiki/Mahoraga) · [Aspiring Mangaka](https://jujutsu-shenanigans.fandom.com/wiki/Aspiring_Mangaka) · [Switcher](https://jujutsu-shenanigans.fandom.com/wiki/Switcher)
- Deepwoken Wiki (MediaWiki API, 2026-11-05): [Terminology](https://deepwoken.fandom.com/wiki/Terminology_(game)) · [Attunement-less Mantras (Prediction, Punishment)](https://deepwoken.fandom.com/wiki/Attunement-less_Mantras) · [Payback](https://deepwoken.fandom.com/wiki/Payback) · [Curse of the Unbidden](https://deepwoken.fandom.com/wiki/Curse_of_the_Unbidden) · [Oath: Contractor (Equalizer)](https://deepwoken.fandom.com/wiki/Oath:_Contractor) · [Oath: Visionshaper (Illusory Counter)](https://deepwoken.fandom.com/wiki/Oath:_Visionshaper)
- [Wavu Wiki: Parry](https://wavu.wiki/t/Parry) · [Wavu Wiki: Attack (Power Crush, Reversal Break)](https://wavu.wiki/t/Attack)
- [SuperCombo: SF6 Gauges (Drive Reversal)](https://wiki.supercombo.gg/w/Street_Fighter_6/Gauges) · SF6 Ryu frame data via the wiki's Cargo table (Shoryuken variants, Drive Parry, Drive Reversal)
- [Dustloop Glossary](https://www.dustloop.com/w/Glossary) (reversal, true reversal, meaty, safe jump)
- DevForum: [How can I make a counter ability like The Strongest Battlegrounds?](https://devforum.roblox.com/t/2526287) (2023) · [How to make a counter move in pvp game?](https://devforum.roblox.com/t/1655549) (2022)
- LihFolk Vault V2: Genre Playbook - Battlegrounds and Arena Fighters (counter as a kit slot)

Related: [[Combo Breakers and Bursts]] · [[Animating Counter Moves on R6]] · [[Counters in TSB JJS and Deepwoken]] · [[Block Parry and Posture]] · [[Grab Escapes Techs and Edge Cases]] · [[Combat Systems MOC]]
