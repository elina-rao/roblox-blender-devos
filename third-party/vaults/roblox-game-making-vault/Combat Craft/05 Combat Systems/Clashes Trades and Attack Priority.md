---
tags: [combat, clash, trade, priority, counter-hit, punish-counter, simultaneous-hits, determinism, server-authority, luau, lune, testing]
source_confidence: medium (Smash clank and priority rules from SmashWiki; trade, clash, counter-hit and punish-counter definitions from Infil's glossary; Guilty Gear clash behaviour from the same glossary; the tier ladder, windows, multipliers and resolver are ours; Priority.luau ran under Lune 0.10.5 on 2026-11-05, not in Studio)
updated: 2026-11-05
---
# Clashes Trades and Attack Priority

> [!tldr]
> - When two attacks connect inside one **clash window** (start at **0.05 s**), the result comes from a fixed ladder: **armor** first (an armored side's hit goes through, the other's is absorbed), then **tier** (Light 1 < Heavy 2 < Critical 3 < Ultimate 4: higher tier wins and the loser's hit is cancelled), then **same tier**: Lights **trade** (both hit), Heavy and above **clash** (both cancelled, both rebound). Outside the window, the earlier hit interrupts the later one unless armor takes it.
> - **Counter-hits** reward hitting someone during their startup or active time (×1.1 damage, small extra hitstun). **Punish counters** reward hitting their recovery (×1.2). SF6 makes the punish counter a system rule: +20% damage and +4 frames of advantage.
> - **Resolve simultaneous hits in a batch, in a sorted order**, never in the order remotes or `task.delay` callbacks happen to fire. Sort key: scheduled hit time, then tier (high first), then a stable event id. Two servers given the same events in any order must give the same verdicts.
> - **Floating point bites at the window edge:** `1.05 - 1` is `0.05000000000000004` in doubles, so a strict `<= 0.05` flips the result. Compare with an epsilon, or keep times in integer milliseconds. The test caught exactly this.
> - The pure module below ran under Lune: 25 contact rows, 7 exchange cases, and 200 shuffled batches gave identical verdicts. It extends the `Resolve.exchange` rule in [[Automated Combat Tests]] (M1s trade, heavies clash, higher priority wins) with armor and batching.

Labels: **[Wiki]** community wiki or glossary · **[Ran]** executed under Lune here · **[Ours]** our design · **[Rule of thumb]**.

## 1. Words

| Term | Meaning (Infil glossary, paraphrased) **[Wiki]** | Our rule |
|---|---|---|
| Trade | Both attacks hit hurtboxes on the same frame; both players get hit | Lights of equal tier inside the window |
| Clash | Attack hitboxes overlap each other but neither hits a hurtbox; Guilty Gear gives it a special effect and lets you cancel | Heavy+ of equal tier inside the window: no damage, both rebound |
| Priority | Some games program certain attacks to beat others when they meet | Tier ladder; armor overrides it |
| Counter-hit | Hitting someone during an attack's startup; more damage and more hitstun | ×1.1 damage, +0.05–0.1 s hitstun, an accent cue |
| Punish counter (SF6) | Hitting someone in an attack's recovery: +20% damage, +4 frames of advantage, drains Drive | ×1.2 damage, the louder cue |

## 2. How other games decide [Wiki]

- **Smash:** when two ground hitboxes meet they **clank** if their damage differs by 9% or less; above that, the stronger move wins and keeps going. Clanked fighters freeze ("rebound") for a time based on the stronger hit. Aerials don't clank with ground attacks or other aerials: both persist and can trade. "Transcendent" hitboxes never clank at all, so they trade. Grounded moves vs projectiles use the same 9% rule.
- **Fighting games in general:** a trade is the default on the same frame; specific systems (Guilty Gear's clash, Samurai Shodown's sword clash) turn equal hits into a neutral reset with a flash.
- **For Honor:** an uninterruptible attack keeps going when hit, which is how Shugoki and Hitokiri deliberately trade damage for damage ([[Armor in Souls For Honor SF6 and Roblox Games]]).
- **Deepwoken:** M1 trades are a known situation, and the parry-trade cycle gives turn priority to whoever parried ([[Deepwoken Mechanics Reference]]).

What we take: Smash's "a big enough difference wins outright, close hits cancel" becomes **tier** instead of a damage gap (a 9% rule would make balance changes silently change clash results). Its aerial exception becomes a **tag**: projectiles and moves tagged `Transcendent` never clash, they only trade or win on armor.

## 3. The ladder [Ours]

| Inside the window (Δt at most 0.05 s) | Result |
|---|---|
| Either side's armor absorbs the other's hit | Both hits proceed; `contact` makes the armored side's one `Armored` |
| Tiers differ | Higher tier proceeds, lower is cancelled (its attacker is interrupted) |
| Same tier, Light | Trade: both proceed |
| Same tier, Heavy / Critical / Ultimate | Clash: both cancelled, both rebound (no damage, short shared freeze, then neutral) |

| Outside the window | Result |
|---|---|
| Earlier hit lands | Its victim is interrupted, so the victim's later hit is cancelled, **unless the victim's armor absorbs the earlier hit** |

Why these choices:
- **Armor above tier**, because armor is the promise "this can't be interrupted". If a Critical could cancel an armored Heavy by tier, the rim would lie.
- **Lights trade** because cancelling both M1s produces a "nothing happened" stalemate that feels like lag. Trades also make mashing M1 into an opponent's M1 cost HP on both sides.
- **Heavies clash** because a trade of two big hits is a damage race, not a decision. A clash is a readable reset with a strong cue: sparks between the weapons, a ringing sound, both pushed back.
- **Window 0.05 s** (3 frames at 60 fps) is the start value. Hit times are scheduled on the server from receive time and data ([[Hit Timing - Markers vs Timers]]), so the window absorbs jitter between two players' schedules, not their whole ping. If playtests show "random" winners, widen to 0.066–0.1 s; never go above the shortest M1 gap, or M1 strings start clashing with themselves.

### Clash rebound [Rule of thumb]
- Both attackers get `StunUntil = now + rebound` with `rebound = 0.25–0.35 s` for heavies, same value for both, so neither gets a free turn (Smash Ultimate uses the stronger hit's damage for both, so both usually act on the same frame **[Wiki]**).
- No damage, no posture. Optional: +5 posture to both, so repeated clashing still moves the fight.
- A T1 accent: spark between the two hit points, a metallic ring, a 0.06 s shared hit-stop ([[Special Moment Feedback Tiers]], [[Hit-Stop and Impact Frames]]).

## 4. Counter-hit states

The victim's **phase** at hit time decides the bonus. The server already knows it from the state machine ([[Combat State Machine]]):

| Victim phase | Outcome | Damage | Extra | Cue |
|---|---|---|---|---|
| Idle / moving / blocking | Hit | ×1 | — | Normal hit stack |
| Startup or Active | CounterHit | ×1.1 | +0.05–0.1 s hitstun, which can turn a gap into a true combo | Small "COUNTER" text for the attacker only, yellow-white spark |
| Recovery | PunishCounter | ×1.2 | +0.1 s hitstun; optional posture damage | Louder callout ([[Special Moment Feedback Tiers]]) |
| Armored | Armored | × `dr` | No stun | Thud and rim flash ([[Armor Types and Hyperarmor]]) |

Counter-hit bonuses apply **after** combo scaling, and only to the first hit of a combo, or a counter-hit starter becomes a damage multiplier on every hit ([[Combo Scaling Resets and Air Combos]]).

## 5. Deterministic server resolution

**The bug this prevents:** two players swing at each other. Each swing's hit is a `task.delay` callback. Whichever callback runs first interrupts the other through the action token, so "who wins" depends on scheduler order and remote arrival, which is effectively random at equal timing ([[Input Buffering Cancels and Feints]]).

**The fix:**
1. When a hit's scheduled time arrives, don't apply it. **Queue** an event: stable `id` (`attackerUserId:actionSeq:hitIndex`), attacker, victim, scheduled `at`, tier, and a **preview** of whether the victim's current armor would absorb it (`Priority.absorb`, no state change).
2. Once per frame (`RunService.Heartbeat` on the server), take every queued event whose `at <= now`, plus any due within the next clash window if you can afford the delay. Call `Priority.resolveStep(events)`.
3. For each event with verdict `Proceed`, check the action token is still current and call `applyHit` → `Priority.contact`. `Cancel` drops the hit. `Clash` applies the rebound to both attackers.
4. Sorting uses `at`, then tier (high first), then `id`. Arrival order never matters; the test shuffles the same nine events 200 times and checks the verdicts never change **[Ran]**.

Known limits: the absorb preview is taken before the batch, so two simultaneous hits on 1-hit armor both preview "absorbs"; `contact` then correctly breaks the armor on the second, but the armored player's own simultaneous hit was already allowed through. That is the right bias (armor promised it). Three-way mutual exchanges resolve pairwise in sorted order.

## 6. The resolver (pure Luau) [Ours, Ran under Lune 0.10.5; not run in Studio, not type-checked]

```lua
--!strict
-- ReplicatedStorage/Combat/Rules/Priority.luau
-- Pure armor, invulnerability, counter-hit and exchange rules. No engine calls: runs under Lune.
-- Times are server seconds (workspace:GetServerTimeNow() in the game, a number in tests).

export type HitKind = "Strike" | "Throw" | "Projectile"
export type Tier = number -- 1 Light, 2 Heavy, 3 Critical, 4 Ultimate
export type ArmorKind = "None" | "Reduction" | "Hits" | "Threshold" | "Hyper" | "TrueHyper"
export type Phase = "Idle" | "Startup" | "Active" | "Recovery" | "Stunned"

export type Armor = {
	kind: ArmorKind,
	untilT: number,     -- deadline; armor is off when now >= untilT
	hitsLeft: number,   -- "Hits": absorbs this many more hits
	damageLeft: number, -- "Threshold": cumulative damage it can still absorb
	dr: number,         -- damage multiplier while armored (1 = full damage, 0.7 = 30% reduction)
}

export type Victim = {
	dead: boolean,
	invuln: { strike: number, throw: number, projectile: number }, -- deadlines per hit kind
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

export type Outcome = "Ignored" | "Invulnerable" | "Parried" | "GuardBreak" | "Blocked"
	| "Armored" | "ArmorBroken" | "Thrown" | "Hit" | "CounterHit" | "PunishCounter"

export type Contact = {
	outcome: Outcome,
	damage: number,
	stun: boolean,   -- does the victim get interrupted (hitstun / blockstun / guard-break stun)?
	posture: number, -- new posture
	armor: Armor,    -- new armor state (a fresh table when it changed)
}

local Priority = {}

Priority.NO_ARMOR = table.freeze({ kind = "None", untilT = 0, hitsLeft = 0, damageLeft = 0, dr = 1 }) :: Armor
Priority.COUNTER_MULT = 1.1  -- hit during the victim's startup or active time
Priority.PUNISH_MULT = 1.2   -- hit during the victim's recovery
Priority.CLASH_WINDOW = 0.05 -- seconds: hits closer than this count as simultaneous
local EPS = 1e-6 -- 1.05 - 1 is 0.05000000000000004 in doubles; without this the window edge flips

local function invulnTo(v: Victim, h: Hit): boolean
	local deadline = if h.kind == "Strike" then v.invuln.strike
		elseif h.kind == "Throw" then v.invuln.throw
		else v.invuln.projectile
	return deadline > h.now
end

local function armorActive(a: Armor, now: number): boolean
	return a.kind ~= "None" and now < a.untilT
end

-- Can the armor take this hit without the victim being interrupted?
-- Returns (absorbs, newArmor). newArmor is NO_ARMOR when the hit breaks it.
function Priority.absorb(a: Armor, h: Hit): (boolean, Armor)
	if not armorActive(a, h.now) or a.kind == "Reduction" then
		return false, a
	end
	if h.kind == "Throw" then
		return false, a -- throws ignore armor (Smash, most fighters); throw-invulnerability is separate
	end
	if a.kind == "TrueHyper" then
		return true, a -- nothing breaks it; keep these rare and short
	end
	if h.tags.ArmorBreak then
		return false, Priority.NO_ARMOR
	end
	if a.kind == "Hyper" then
		return true, a
	elseif a.kind == "Hits" then
		if a.hitsLeft >= 1 then
			return true, table.freeze({ kind = a.kind, untilT = a.untilT, hitsLeft = a.hitsLeft - 1, damageLeft = a.damageLeft, dr = a.dr })
		end
		return false, Priority.NO_ARMOR
	elseif a.kind == "Threshold" then
		if h.damage <= a.damageLeft then -- cumulative: several small hits break it too
			return true, table.freeze({ kind = a.kind, untilT = a.untilT, hitsLeft = a.hitsLeft, damageLeft = a.damageLeft - h.damage, dr = a.dr })
		end
		return false, Priority.NO_ARMOR
	end
	return false, a
end

local function result(outcome: Outcome, damage: number, stun: boolean, posture: number, armor: Armor): Contact
	return { outcome = outcome, damage = damage, stun = stun, posture = posture, armor = armor }
end

-- One hit against one victim. Order: dead, invulnerability (per kind), throw, parry, block, armor, hit.
function Priority.contact(v: Victim, h: Hit): Contact
	local p, a = v.posture, v.armor
	if v.dead then return result("Ignored", 0, false, p, a) end
	if invulnTo(v, h) then return result("Invulnerable", 0, false, p, a) end

	if h.kind == "Throw" then
		-- grabs beat block and armor, and ignore parry (normal grabs); the grab system takes over
		return result("Thrown", h.damage, true, p, Priority.NO_ARMOR)
	end

	if v.parryUntil > h.now and h.front and not h.tags.Unparryable then
		return result("Parried", 0, false, p, a)
	end

	if v.blocking and h.front and not h.tags.Unblockable then
		if h.tags.GuardBreak or p + h.postureDmg >= v.maxPosture then
			return result("GuardBreak", 0, true, 0, a)
		end
		return result("Blocked", 0, true, p + h.postureDmg, a) -- stun here = blockstun
	end

	local reduced = if armorActive(a, h.now) then h.damage * a.dr else h.damage
	local absorbs, newArmor = Priority.absorb(a, h)
	if absorbs then
		return result("Armored", reduced, false, p, newArmor)
	end
	if armorActive(a, h.now) and a.kind ~= "Reduction" then
		-- armor was up but this hit broke through: full damage, normal stun, armor gone
		return result("ArmorBroken", h.damage, true, p, newArmor)
	end

	if v.phase == "Startup" or v.phase == "Active" then
		return result("CounterHit", reduced * Priority.COUNTER_MULT, true, p, a)
	elseif v.phase == "Recovery" then
		return result("PunishCounter", reduced * Priority.PUNISH_MULT, true, p, a)
	end
	return result("Hit", reduced, true, p, a)
end

-- Two characters hitting each other.
export type Swing = { at: number, tier: Tier, absorbs: boolean } -- absorbs: my armor takes the other's hit
export type Verdict = "Proceed" | "Cancel" | "Clash"

-- Returns the verdict for A's hit and for B's hit.
function Priority.exchange(a: Swing, b: Swing): (Verdict, Verdict)
	if math.abs(a.at - b.at) <= Priority.CLASH_WINDOW + EPS then
		if a.absorbs or b.absorbs then
			return "Proceed", "Proceed" -- both connect; contact() turns the armored side's into "Armored"
		end
		if a.tier == b.tier then
			if a.tier >= 2 then return "Clash", "Clash" end -- heavies and above clash
			return "Proceed", "Proceed"                       -- lights trade
		end
		if a.tier > b.tier then return "Proceed", "Cancel" end
		return "Cancel", "Proceed"
	end
	-- not simultaneous: the earlier hit interrupts the later one unless armor takes it
	if a.at < b.at then
		return "Proceed", if b.absorbs then "Proceed" else "Cancel"
	end
	return if a.absorbs then "Proceed" else "Cancel", "Proceed"
end

-- All hits queued in one server step, resolved in an order that never depends on arrival order.
export type Event = {
	id: string,          -- unique and stable, e.g. attackerUserId .. ":" .. actionSeq .. ":" .. hitIndex
	attacker: string,
	victim: string,
	at: number,          -- scheduled server hit time
	tier: Tier,
	victimAbsorbs: boolean, -- Priority.absorb(victimArmor, hit) previewed by the caller
}

local function before(x: Event, y: Event): boolean
	if x.at ~= y.at then return x.at < y.at end
	if x.tier ~= y.tier then return x.tier > y.tier end
	return x.id < y.id
end

function Priority.resolveStep(events: { Event }): { [string]: Verdict }
	local list = table.clone(events)
	table.sort(list, before)
	local verdict: { [string]: Verdict } = {}
	local stunnedAt: { [string]: number } = {} -- attacker -> time they were interrupted
	local reboundAt: { [string]: number } = {} -- attacker -> time of a clash rebound

	local function interrupted(who: string, t: number): boolean
		local s, r = stunnedAt[who], reboundAt[who]
		if r ~= nil and r <= t then return true end -- a rebound cancels every later hit
		return s ~= nil and s < t - Priority.CLASH_WINDOW - EPS -- simultaneous hits still land (trade)
	end
	local function stun(who: string, t: number)
		local s = stunnedAt[who]
		stunnedAt[who] = if s then math.min(s, t) else t
	end

	for i, e in list do
		if verdict[e.id] then continue end
		if interrupted(e.attacker, e.at) then
			verdict[e.id] = "Cancel"
			continue
		end
		-- look for the mirror hit (victim hitting back) inside the window, first in sorted order
		local mirror: Event? = nil
		for j = i + 1, #list do
			local f = list[j]
			if f.at - e.at > Priority.CLASH_WINDOW + EPS then break end
			if not verdict[f.id] and f.attacker == e.victim and f.victim == e.attacker
				and not interrupted(f.attacker, f.at) then
				mirror = f
				break
			end
		end
		if mirror then
			local va, vb = Priority.exchange(
				{ at = e.at, tier = e.tier, absorbs = mirror.victimAbsorbs },
				{ at = mirror.at, tier = mirror.tier, absorbs = e.victimAbsorbs }
			)
			verdict[e.id], verdict[mirror.id] = va, vb
			if va == "Clash" then -- both rebound: neither may land another hit this step
				reboundAt[e.attacker] = e.at
				reboundAt[mirror.attacker] = mirror.at
			end
			if va == "Proceed" and not e.victimAbsorbs then stun(e.victim, e.at) end
			if vb == "Proceed" and not mirror.victimAbsorbs then stun(mirror.victim, mirror.at) end
		else
			verdict[e.id] = "Proceed"
			if not e.victimAbsorbs then stun(e.victim, e.at) end
		end
	end
	return verdict
end

return Priority
```

How the game uses it:
- `applyHit` builds `Victim` from the server's own state (attributes it wrote, never client values) and `Hit` from the frozen move record, then writes back `posture` and `armor` from the result ([[Block Parry and Posture]], [[Armor Types and Hyperarmor]]).
- The invulnerability deadlines come from move windows and dodges ([[Invincibility Types]]).
- `Priority` replaces the earlier `Resolve` sketch in [[Automated Combat Tests]]; it keeps that note's order (dodge, parry, block, armor, hit) and its trade rule.

### Test file (excerpt of what ran)

```lua
-- tests/priority.spec.luau (excerpt)  run: lune run priority.spec.luau
{ "strike-invuln still thrown", victim({ invuln = { strike = 11, throw = 0, projectile = 0 } }), hit({ kind = "Throw" }), "Thrown" },
{ "parry before armor", victim({ parryUntil = 11, armor = armor("Hyper") }), hit(), "Parried" },
{ "ArmorBreak tag breaks hyper", victim({ armor = armor("Hyper"), phase = "Active" }), hit({ tags = { ArmorBreak = true } }), "ArmorBroken", 10 },
{ "threshold breaks on a big hit", victim({ armor = armor("Threshold", { damageLeft = 15 }) }), hit({ damage = 16 }), "ArmorBroken", 16 },
{ "punish counter in recovery", victim({ phase = "Recovery" }), hit(), "PunishCounter", 12 },
-- exchange
check("armor beats higher tier", ex({ at = 1, tier = 2, absorbs = true }, { at = 1, tier = 3, absorbs = false }), "Proceed/Proceed")
check("window edge inclusive", ex({ at = 1, tier = 1, absorbs = false }, { at = 1.05, tier = 2, absorbs = false }), "Cancel/Proceed")
-- batch: A/B trade, C/D clash, C's second hit cancelled by the rebound, E stuns F 0.1 s early so F's
-- critical is cancelled, H's armor absorbs G; the list is shuffled 200 times with a seeded LCG.
```

Run result: `passed: 25 contact rows, 2 stateful armor checks, 7 exchange cases, 200 shuffled batch trials`. The first run **failed** two cases: the window edge (floating point, fixed with `EPS`) and a clash that didn't cancel the clashing player's next hit (fixed with `reboundAt`) **[Ran]**.

## Common mistakes
- Letting `task.delay` order decide trades. Same inputs, different winners.
- Comparing float times at a boundary without an epsilon.
- A damage-gap rule (Smash's 9%) in a game that retunes damage weekly: a balance patch silently changes which moves clash.
- Tier beating armor, so the red rim lies.
- Clashes that give one side a faster recovery. Equal rebound or someone gets a free turn.
- Counter-hit multipliers applied to every hit of the combo that followed.
- Making projectiles clash with melee by default. Make it a per-move decision ([[Projectiles in Melee PvP]]).
- Resolving with client-reported state ("I was armored").

## Checklist
- [ ] Every move has `tier` (1–4) in data; `Transcendent` tag for moves that never clash.
- [ ] Hits are queued and resolved once per Heartbeat by `Priority.resolveStep`, sorted by `at`, tier, id.
- [ ] Event ids are stable (`userId:seq:hitIndex`); no arrival-order dependence.
- [ ] Clash rebound equal on both sides; clash and counter-hit cues wired to the moment bus ([[Combat Moment Event Bus]]).
- [ ] Counter and punish multipliers apply to the starter only.
- [ ] The spec runs in CI with boundary rows for every window ([[Automated Combat Tests]]); QA cells "trade" and "clash" in [[Combat QA Test Matrix]] use this ladder as the expected result.

## Sources
- SmashWiki, Priority (9% clank rule, rebound, aerials, transcendent priority, projectiles): https://www.ssbwiki.com/Priority
- SmashWiki, Armor (armor vs clank context, grabs): https://www.ssbwiki.com/Armor
- Infil, The Fighting Game Glossary (Trade, Clash, Counter Hit, Punish Counter; read from the site's glossary data file): https://glossary.infil.net/
- Deepwoken Wiki, Combat Mechanics (MediaWiki API, read 2026-11-05): https://deepwoken.fandom.com/wiki/Combat_Mechanics
- Ubisoft, For Honor terminology guide (uninterruptible attacks used to trade): https://www.ubisoft.com/en-us/game/for-honor/news-updates/6XEM2qUiwcokp753uCzgkz/for-honor-terminology-guide
- Roblox docs, RunService (Heartbeat): https://create.roblox.com/docs/reference/engine/classes/RunService
- Roblox docs, Workspace:GetServerTimeNow: https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow
- LihFolk Vault V2: Combat Systems Architecture (one `hurt` entry point and its check order); Server-Authoritative Freeze and Stun Timestamps
- Run log: Lune 0.10.5, 2026-11-05, `Priority.luau` + `priority.spec.luau`

Related: [[Armor Types and Hyperarmor]] · [[Invincibility Types]] · [[Automated Combat Tests]] · [[Input Buffering Cancels and Feints]] · [[Stun Hitstun and Knockback]] · [[Move Roles and Counterplay]] · [[Combat Systems MOC]]
