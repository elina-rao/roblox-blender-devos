---
tags: [combat, crowd-control, diminishing-returns, stun, hitstun, team-fights, anti-stunlock, luau]
source_confidence: medium (WoW DR rules from Warcraft Wiki, read 2026-11-05; League tenacity from the legacy League Fandom wiki, which may lag the current official wiki; DBFZ combo-counter behaviour from Dustloop; shared-budget design and all numbers are ours; Luau sketch is UNTESTED)
updated: 2026-11-05
---
# Crowd Control Diminishing Returns

> [!tldr]
> - **One player's combo is already limited** by combo scaling, hitstun decay and a combo cap ([[Combo Scaling Resets and Air Combos]]). **Two attackers break those limits** unless the limits belong to the **victim**, not to each attacker. That is the main rule of this note.
> - **WoW diminishing returns** (Warcraft Wiki): CC is grouped into categories (stun, root, incapacitate, disorient, silence, knockback, disarm and more). Inside one category the 2nd application lasts 50%, the 3rd lasts 25%, then the target is **immune for 18 s**. The 18 s clock starts when the last effect **ends**. Knockbacks go immune after the first one and reset after 10 s. PvP CC is also capped at 6 s.
> - **League tenacity** (wiki): a stat that cuts CC duration by a percentage, with a **0.3 s floor**, fixed at the moment of application. Airborne, suppression and a few others ignore it. It's a per-player defensive stat, not a DR system.
> - **Fighting games** protect the victim through a **combo counter that every hit feeds**, assists included (DBFZ: hitstun decay keys off the combo counter). Our version: **a shared control budget per victim**. Every stun from every attacker spends seconds of *real* control time from one bucket. When it's empty the victim gets short control immunity. On top of that, each extra attacker in the last 2 s shortens new stuns, so true combos from two people leak and can be escaped.
> - Sketch below: `ControlBudget` (strict Luau, **UNTESTED**). It counts control *time* (overlapping stuns aren't double-counted), applies WoW-style category DR, scales by attacker count, and grants immunity at the cap.

Labels: **[Wiki]** community wiki · **[Ours]** our design · **[Computed]** arithmetic here · **[Unverified]**.

## 1. Why group stun-lock happens

Most Roblox combat code stores stun as a deadline and merges with `max` ([[Stun Hitstun and Knockback]]). That's correct for one attacker. With two:

| What goes wrong | Example | Root cause |
|---|---|---|
| The combo cap never triggers | A and B alternate strings; each attacker's combo is short | Combo record keyed by **attacker** instead of victim |
| Hitstun decay resets | B's first hit has full hitstun because "B's combo" just started | Decay counter per attacker |
| Immunity is skipped | A's freeze ends, B's freeze starts in the same frame | Immunity only after a specific move, not after total control |
| Overlapping stuns over-count or under-count | Two 0.45 s flinches 0.1 s apart | Budget sums durations instead of time actually controlled |
| Two players can each keep a true combo going | Each one's hitstun covers the other's recovery | No penalty for extra attackers |

The fix has three layers. Use all three: (1) **combo record per victim** (already in [[Combo Scaling Resets and Air Combos]]), (2) **shared control budget** per victim, (3) **category DR** for hard CC.

## 2. How other games do it

| Game | Mechanism | Numbers | What to borrow | Source |
|---|---|---|---|---|
| World of Warcraft (Retail) | DR categories; same category = shared DR | 100% → 50% → 25% → immune; reset 18 s after the last effect **ends**; knockbacks immune after one, reset 10 s; taunts immune after the 5th; PvP CC max 6 s; PvE DR is per creature and shared by the whole raid | Categories; reset from effect end; the 3-step ladder; a hard per-effect cap | [[#Sources|Warcraft Wiki]] |
| WoW Classic | Same categories | Reset varies between 15 and 20 s | A fuzzy reset stops players timing CC to the exact second | Warcraft Wiki |
| League of Legends | **Tenacity** stat | % reduction, floor 0.3 s; snapshot at application; sources in groups A/B/C: multiplicative inside a group, additive across groups, capped at 100%; Brittle gives −30% | A **floor** so CC always does something; snapshot at application so values don't change mid-stun | League wiki (legacy Fandom) |
| League of Legends | No DR on champion CC | Teams chain CC freely; Cleanse, tenacity and QSS-style items are the counter | In a team game, "no DR + counter tools" is an option, but only with strong counter tools | League wiki |
| DBFZ (tag fighter) | Combo counter + hitstun decay; assists feed the same counter | Decay is driven by the counter: a known oddity is that moves skipping "1" on the counter avoid decay and become infinite starters | Key decay to **one victim counter** that every source feeds, and don't let any source bypass it | Dustloop: DBFZ/Oddities, DBFZ/Mechanics |
| TSB | Ragdoll + 0.5 s stun immunity after getting up; Burst (anti-team) | Ragdoll 2 s or ragdoll-cancel; 0.5 s stun immunity after recovering; forward dash bypasses it | Short immunity after a full knockdown; a per-character escape built to break teams | TSB wiki: Basic Combat |
| For Honor | Revenge (see [[Team Fights and Outnumbered Combat]]) | Meter only when outnumbered; activation knocks attackers down and parries | Counter-pressure for the victim rather than shorter stuns | For Honor wiki: Revenge |
| Deepwoken (bosses) | Bosses are immune to move-disabling statuses (Resilience) | — | Bosses get different rules ([[Multiplayer Boss Scaling and Aggro]]) | Deepwoken wiki |

**What WoW teaches for us.** The 18 s reset is tuned for 6 s CCs in long fights. Our fights are 20 to 60 s with stuns under 2 s, so scale everything down: reset about 8 s, cap per hard CC about 2 s. **[Ours]**

**What tenacity teaches.** A % reduction alone never stops a lock; four attackers just apply more. It's a build stat for flavour (a "tenacious" talent), not the anti-lock system. Keep the 0.3 s floor idea: a granted stun shorter than ~0.05 s should be **zero**, not a one-frame flicker. **[Ours]**

## 3. Our model [Ours]

### 3.1 Categories

| Category | Includes | DR? | Notes |
|---|---|---|---|
| `Hitstun` | M1 flinch, skill hitstun, blockstun is **not** included | No category DR; decays in `ComboTracker` | Still spends the shared budget |
| `Stun` | Hard stuns, guard-break stagger, freeze | Yes | Parried-attacker stagger is **exempt**: it's a punishment for the attacker's mistake, not group CC |
| `Root` | Traps, binds | Yes | Can still act |
| `Silence` | Skill lock | Yes | Doesn't spend budget (the victim can still M1, block, parry, dodge) |
| `Launch` | Launchers, juggles | Yes, 2 steps (100%, 50%, then immune) | Request with the expected air time ([[Launchers and Air Combo System]]) |
| `Grab` | Command grabs, carries | Yes | Grab immunity after release is separate ([[Grab Escapes Techs and Edge Cases]]) |

### 3.2 Shared control budget

- The victim has a **bucket of 5.0 s of control** (equal to the 1v1 combo time cap, so 1v1 is unchanged). **[Ours]**
- Every stun adds only the **new** control time it creates: if A's stun runs to t = 1.0 and B's stun at t = 0.6 would run to t = 1.1, only 0.1 s is spent. **[Ours]**
- The bucket drains at 0.75 s per second, but **only while the victim is free**. Drain during stun would let a group lock for far longer than the cap. **[Computed]**: with drain during stun, a 5 s bucket at 0.75 s/s drain fills only after 20 s of continuous stun.
- When the bucket fills: **control immunity for 1.25 s**, starting when the last granted stun ends. The victim still takes damage. Immunity never blocks the victim's own block, parry or dodge.

### 3.3 Attacker-count scaling

- Count distinct attackers who controlled the victim in the last 2 s.
- New stun durations × `max(0.6, 1 − 0.2 × (n − 1))`: 1 attacker 100%, 2 → 80%, 3 → 60%, then floor. **[Ours]**
- **Effect on links [Computed]:** a 0.45 s M1 hitstun at 80% is 0.36 s. If the next hit needs 0.18 s startup + 0.10 s latency margin + 0.10 s recovery, the link needs 0.38 s, so it **drops**. Two attackers have to space their hits, and the victim gets gaps to parry or dodge.
- Scale stun and launch height, not damage. Damage in group fights is handled by combo scaling and by the victim's tools ([[Team Fights and Outnumbered Combat]]).

### 3.4 Worked example [Computed]

A and B combo C. Both M1 strings have 0.45 s hitstun, decayed ×0.93 per hit by the shared victim combo.

| t (s) | Event | n | Requested | DR | Granted | New control | Bucket |
|---|---|---|---|---|---|---|---|
| 0.00 | A M1 (hit 1) | 1 | 0.45 | — | 0.45 | 0.45 | 0.45 |
| 0.30 | B M1 (hit 2, decay 0.93) | 2 | 0.42 | — | 0.33 | 0.18 (to 0.63) | 0.63 |
| 0.50 | A skill hard stun 1.2 s (hit 3) | 2 | 1.20 | 100% | 0.96 | 0.83 (to 1.46) | 1.46 |
| 1.40 | B hard stun 1.0 s (hit 4) | 2 | 1.00 | 50% | 0.40 | 0.34 (to 1.80) | 1.80 |
| 1.70 | A launcher, air time 1.6 s | 2 | 1.60 | 100% | 1.28 | 1.18 (to 2.98) | 2.98 |
| 2.9 | B hard stun 1.0 s | 2 | 1.00 | 25% | 0.20 | 0.12 | 3.10 |
| 3.0+ | More hits | | | | | | fills about t ≈ 4.9; immunity to ≈ 6.2 |

Without the budget the same pair could keep C stunned indefinitely by alternating 1 s stuns.

## 4. Sketch (strict Luau, UNTESTED: not run, not type-checked)

```lua
--!strict
-- ServerScriptService/Combat/ControlBudget.luau  (UNTESTED sketch)
-- Shared crowd-control budget per VICTIM: category DR + attacker-count scaling + time-based bucket.
-- Call request() BEFORE Reactions.stun / launch / grab, and apply only the granted duration.
local Workspace = game:GetService("Workspace")

export type Category = "Hitstun" | "Stun" | "Root" | "Silence" | "Launch" | "Grab"
export type Reason = "ok" | "scaled" | "drImmune" | "budgetImmune" | "tooShort" | "invalid"

type CatState = { count: number, resetAt: number }
type VictimState = {
	fill: number,                 -- seconds of control spent
	lastUpdate: number,
	controlledUntil: number,      -- end of the latest granted control
	immuneUntil: number,
	cats: { [Category]: CatState },
	attackers: { [Model]: number }, -- attacker -> last time they controlled this victim
}

local CAP = 5.0                -- keep equal to ComboTracker MAX_DURATION
local DRAIN = 0.75             -- bucket seconds refunded per second of FREE time
local IMMUNE = 1.25
local DR_RESET = 8.0           -- seconds after the category's last effect ENDS
local DR_STEPS: { [Category]: { number } } = {
	Stun = { 1, 0.5, 0.25 },
	Root = { 1, 0.5, 0.25 },
	Silence = { 1, 0.5, 0.25 },
	Launch = { 1, 0.5 },
	Grab = { 1, 0.5 },
}
local SPENDS_BUDGET: { [Category]: boolean } = {
	Hitstun = true, Stun = true, Root = true, Silence = false, Launch = true, Grab = true,
}
local ATTACKER_WINDOW = 2.0
local PER_EXTRA_ATTACKER = 0.2
local ATTACKER_FLOOR = 0.6
local MIN_GRANT = 0.05

local states: { [Model]: VictimState } = {}

local ControlBudget = {}

local function getState(victim: Model, now: number): VictimState
	local s = states[victim]
	if not s then
		s = { fill = 0, lastUpdate = now, controlledUntil = 0, immuneUntil = 0, cats = {}, attackers = {} }
		states[victim] = s
	end
	return s
end

-- Refund only the time the victim spent free since the last update.
local function drain(s: VictimState, now: number)
	local freeFrom = math.max(s.lastUpdate, s.controlledUntil)
	if now > freeFrom then
		s.fill = math.max(0, s.fill - DRAIN * (now - freeFrom))
	end
	s.lastUpdate = now
end

local function attackerMult(s: VictimState, attacker: Model?, victim: Model, now: number): number
	if attacker and attacker ~= victim then
		s.attackers[attacker] = now
	end
	local n = 0
	for a, t in s.attackers do
		if now - t <= ATTACKER_WINDOW and a.Parent ~= nil then
			n += 1
		else
			s.attackers[a] = nil
		end
	end
	return math.max(ATTACKER_FLOOR, 1 - PER_EXTRA_ATTACKER * math.max(0, n - 1))
end

function ControlBudget.request(victim: Model, attacker: Model?, category: Category, duration: number): (number, Reason)
	if duration ~= duration or duration <= 0 or duration > 10 then
		return 0, "invalid"
	end
	local now = Workspace:GetServerTimeNow()
	local s = getState(victim, now)
	drain(s, now)
	if now < s.immuneUntil then
		return 0, "budgetImmune"
	end

	-- 1. Category DR (look up, commit later only if something is granted)
	local drMult = 1
	local steps = DR_STEPS[category]
	local cat: CatState? = nil
	if steps then
		cat = s.cats[category]
		if not cat or now >= cat.resetAt then
			cat = { count = 0, resetAt = 0 }
			s.cats[category] = cat
		end
		local step = steps[(cat :: CatState).count + 1]
		if step == nil then
			return 0, "drImmune"
		end
		drMult = step
	end

	-- 2. Attacker-count scaling
	local mult = drMult * attackerMult(s, attacker, victim, now)
	local wantEnd = now + duration * mult

	-- 3. Budget: spend only control time beyond what is already running
	local base = math.max(now, s.controlledUntil)
	local spend = math.max(0, wantEnd - base)
	if SPENDS_BUDGET[category] then
		local room = math.max(0, CAP - s.fill)
		if spend > room then
			wantEnd = base + room
			spend = room
		end
	else
		spend = 0
	end
	local granted = wantEnd - now
	if granted < MIN_GRANT then
		return 0, "tooShort"
	end

	-- 4. Commit
	if cat then
		cat.count += 1
		cat.resetAt = math.max(cat.resetAt, wantEnd + DR_RESET) -- WoW rule: reset clock from effect end
	end
	s.fill += spend
	s.controlledUntil = math.max(s.controlledUntil, wantEnd)
	if SPENDS_BUDGET[category] and s.fill >= CAP - 1e-6 then
		s.immuneUntil = s.controlledUntil + IMMUNE
		s.fill = 0
		victim:SetAttribute("ControlImmuneUntil", s.immuneUntil) -- HUD shows an "unstoppable" ring
	end
	victim:SetAttribute("ControlFill", s.fill / CAP)          -- 0..1, for the victim's HUD
	return granted, if mult < 1 or granted < duration then "scaled" else "ok"
end

function ControlBudget.isImmune(victim: Model): boolean
	local s = states[victim]
	return s ~= nil and Workspace:GetServerTimeNow() < s.immuneUntil
end

-- Call on death, respawn and character removal.
function ControlBudget.clear(victim: Model)
	states[victim] = nil
end

return ControlBudget
```

Wiring inside `applyHit` ([[One Combat Path for Players and NPCs]]), after block/parry/i-frame resolution:
1. `ComboTracker.onHit(victim)` → damage and hitstun multipliers (victim-keyed).
2. `ControlBudget.request(victim, attacker, "Hitstun", hit.hitstun * stunMult)` → granted.
3. `Reactions.stun(victim, granted)` only if `granted > 0`. If zero, play a flinch VFX with no lock, so the hit still *reads*.
4. Knockback strength can stay full; launches use `request(..., "Launch", expectedAirTime)` and shorten the float if scaled.

Test it on the [[Training Dummies for Combat Testing]] juggle dummy with two attackers (or one player plus a scripted NPC brawler) and read `ControlFill` live.

## Common mistakes
- Keying combo scaling, decay or immunity by attacker. Two attackers then reset each other's limits.
- Summing stun durations into the budget. Overlapping flinches double-count and the victim goes immune mid-1v1 combo.
- Draining the budget while the victim is stunned. The cap stops working.
- Starting the DR reset from the moment of application. A long stun then resets its own DR before it ends; WoW starts the clock when the effect ends.
- Immunity that also blocks the victim's defensive actions, or that blocks damage (the victim becomes a free invincible window instead of an escape window).
- One shared category for everything. Silences and roots then eat the stun budget and a support player's root makes your carry's stun worthless.
- DR on the parried-attacker stagger. Parrying is the defender's reward and shouldn't decay.
- No HUD feedback. Players read "immune" as a bug unless the victim and attackers see it ([[Cooldown and Status Display]]).
- Applying the same rules to bosses. Bosses need a flinch budget and armour ([[Multiplayer Boss Scaling and Aggro]]).

## Checklist
- [ ] `ComboTracker` and `ControlBudget` keyed by victim; cleared on death and respawn.
- [ ] Budget counts new control time, drains only while free, cap = 1v1 combo cap.
- [ ] Category DR (100/50/25/immune), reset from effect end, ~8 s.
- [ ] Attacker-count multiplier on stun and launch durations, not damage.
- [ ] Granted stuns under 0.05 s become zero; flinch VFX still plays.
- [ ] Immunity visible on the HUD; never blocks block, parry or dodge.
- [ ] Two-attacker tests at 100 ms and 200 ms ping: the victim always gets a gap of at least 0.25 s within 5 s.
- [ ] Bosses use their own flinch budget.

## Sources
- [Warcraft Wiki: Diminishing returns](https://warcraft.wiki.gg/wiki/Diminishing_returns) (read through `api.php?action=parse`, 2026-11-05: 50%/75% reduction, immune after the 3rd, 18 s from effect end, knockback 10 s, taunts 5th, PvP max 6 s, PvE DR per creature, Classic 15–20 s)
- [League of Legends Wiki (legacy Fandom): Tenacity](https://leagueoflegends.fandom.com/wiki/Tenacity) (0.3 s floor, snapshot at application, A/B/C stacking, 100% cap, Brittle −30%; the current official wiki at wiki.leagueoflegends.com blocked automated reads on 2026-11-05, so values may be dated)
- [League of Legends Wiki (legacy Fandom): Crowd control](https://leagueoflegends.fandom.com/wiki/Crowd_control) (CC types)
- [Dustloop: DBFZ/Oddities](https://www.dustloop.com/w/DBFZ/Oddities) (hitstun decay keyed to the combo counter) and [DBFZ/Mechanics](https://www.dustloop.com/w/DBFZ/Mechanics) (assists, assist cooldown starts after hitstun ends)
- [TSB Wiki: Basic Combat](https://the-strongest-battlegrounds-rblx.fandom.com/wiki/Basic_Combat) (ragdoll 2 s, 0.5 s stun immunity after getting up, Burst anti-team)
- [DevForum: Using stacks to apply WalkSpeed/Stun in combat games](https://devforum.roblox.com/t/using-stacks-to-apply-walkspeedstun-in-combat-games/4909990) (two attackers stunning one target breaks single-flag stun; recompute from a base value)
- LihFolk Vault V2: Server-Authoritative Freeze and Stun Timestamps; Status Effects Buffs and Stacking Rules

Related: [[Team Fights and Outnumbered Combat]] · [[Friendly Fire and AoE Rules]] · [[Combat Tagging and Combat Logging]] · [[Stun Hitstun and Knockback]] · [[Status Effects]] · [[Combat Systems MOC]]
