---
tags: [combat, races, passives, statpolicy, applyhit, damage-pipeline, ranked, normalisation, data, luau, lune, server]
source_confidence: medium (pure modules RaceData, RaceStats, RaceHooks and the duel model ran in Lune 0.10.5 with 39 checks; the StatPolicy module is the one from Normalised PvP Modes; Roblox-side wiring is strict Luau, untested; design rules are ours)
updated: 2026-11-05
---
# Race Data and Passives - Server Implementation

> [!tldr]
> - Races are **pure data** (`RaceData`): a head feature key, stat modifiers, hit modifiers (incoming and outgoing), downsides, out-of-combat utility and a declared trait budget. No race has code of its own.
> - Passives enter the fight in **exactly two places**. **Stat building**: `RaceStats.build` applies race stat modifiers to progression stats, **then** runs `StatPolicy.apply`, so template and fixed modes erase race numbers by construction. **`applyHit`**: one call to `RaceHooks.damageMult` after i-frames, parry and block, inside a **clamped race bucket (×0.80 to ×1.10)**.
> - Each mode carries a **race rule**: `full` (open world), `behaviourOnly` (numbers and hooks off, cosmetics and allowed behaviour kept) or `off`. Normalised ranked uses a template policy plus `behaviourOnly`.
> - Race comes from the **server profile**, never from the client, and is mirrored as a `Race` attribute for UI and VFX. Race changes are blocked while combat-tagged.
> - All pure modules ran in Lune 0.10.5 (39 checks). The duel model built on them puts our six example races between **0.500 and 0.519** win rate against a no-race baseline ([[Races and Passive Traits in PvP]]).

Labels: **[Measured]** Lune · **[Ours]** · **[Untested]** Roblox-side code.

## 1. Where race touches the pipeline

```
Profile (Race = "Vesk") ──► RaceStats.withRace(progression, race, rule)
                                 │
                                 ▼
                         StatPolicy.apply(..., policy)     ◄── mode: full / compress / template / fixed
                                 │
                                 ▼
                         match Stats (in memory only)  ──► HP, posture, speeds on the fighter
applyHit(attacker, victim, move):
  i-frames → parry → block/posture → armour → damage:
      dmg = move.damage × comboScale × attacker.damageMult
          × RaceHooks.damageMult(victim, ctx, dmg)      ◄── one clamped bucket
          × victim mitigation
  → status: duration = RaceHooks.statusDuration(victimRace, status, base, rule)
  → stun / knockback
```

Order rules:
1. **Race before policy.** Policies are the last word on numbers ([[Normalised PvP Modes]]). If race came after the policy, a template mode would still have race gaps.
2. **Race hooks after defence checks.** A parried or i-framed hit never reaches race code, so no race can change parry or dodge outcomes.
3. **One bucket, clamped.** Every race effect on a hit multiplies inside `RaceHooks.damageMult`, then the product is clamped to ×0.80 to ×1.10. A future combination (an opener into a back hit on a shelled race) can't stack past the clamp ([[Stat Soft Caps and Diminishing Returns]]).
4. **No branching on race names in combat code.** `applyHit` asks the hook module; the hook module reads data. Same principle as [[One Combat Path for Players and NPCs]]: NPCs can have races too.

## 2. The data [Measured]

```lua
--!strict
-- ReplicatedStorage/Races/RaceData.luau: pure data. Server reads it for rules; clients read it for UI text.
export type StatMod = { add: number?, mul: number? }
export type Race = {
	id: string,
	feature: string, -- head-slot game item key (CanQuery = false, GameItem = true)
	weight: number, -- creation roll weight, only used if creation is random
	stats: { [string]: StatMod }, -- applied in stat building, before StatPolicy
	incoming: {
		backHitMult: number?,
		statusDurationMult: { [string]: number }?,
		shell: { dr: number, hp: number }?, -- breakable natural armour, refilled out of combat
	},
	outgoing: { openerMult: number? },
	selfBuffDurationMult: number?, -- a downside lever
	outOfCombat: { climbMult: number?, fallDamageMult: number?, glider: boolean? },
	budget: number, -- trait points claimed; tests recompute it
}

local R: { [string]: Race } = {
	Korr = {
		id = "Korr", feature = "RamHorns", weight = 20, budget = 5,
		stats = { posture = { mul = 1.10 }, postureRegen = { mul = 0.95 } },
		incoming = {}, outgoing = {}, outOfCombat = {},
	},
	Sylph = {
		id = "Sylph", feature = "LongEars", weight = 20, budget = 5,
		stats = { dashCooldown = { mul = 0.95 } },
		incoming = {}, outgoing = {}, outOfCombat = { climbMult = 1.25 },
	},
	Ashen = {
		id = "Ashen", feature = "EmberCrest", weight = 20, budget = 5,
		stats = {}, selfBuffDurationMult = 0.90,
		incoming = { statusDurationMult = { Burn = 0.80, Chill = 0.80, Poison = 0.80 } },
		outgoing = {}, outOfCombat = {},
	},
	Mire = {
		id = "Mire", feature = "HeadFins", weight = 15, budget = 5,
		stats = { hp = { mul = 1.02 } },
		incoming = { backHitMult = 0.80 }, outgoing = {}, outOfCombat = {},
	},
	Vesk = {
		id = "Vesk", feature = "BoneMask", weight = 15, budget = 5,
		stats = { walkSpeed = { mul = 0.98 } },
		incoming = { shell = { dr = 0.06, hp = 150 } }, outgoing = {}, outOfCombat = {},
	},
	Talon = {
		id = "Talon", feature = "HeadFeathers", weight = 10, budget = 5,
		stats = {},
		incoming = {}, outgoing = { openerMult = 1.08 },
		outOfCombat = { fallDamageMult = 0.5, glider = true },
	},
}
return table.freeze(R)
```

Keep tuning numbers in data so they can move with live configs ([[Live Tuning and Balance Configs]]). Validate the table at startup like move data: every `feature` key exists in the asset registry, every stat name is a known stat, every multiplier is inside its allowed range ([[Validating Move Data at Startup]]).

## 3. Stat building with StatPolicy [Measured]

```lua
--!strict
-- ServerScriptService/Combat/RaceStats.luau: progression + race layer, then StatPolicy. Pure.
local StatPolicy = require(script.Parent.StatPolicy) -- from Normalised PvP Modes
local RaceData = require(game:GetService("ReplicatedStorage").Races.RaceData)
type Stats = StatPolicy.Stats
export type RaceRule = "full" | "behaviourOnly" | "off"

local RaceStats = {}

function RaceStats.withRace(progression: Stats, raceId: string, rule: RaceRule): Stats
	local out = table.clone(progression) :: any
	local race = RaceData[raceId]
	if race == nil or rule ~= "full" then
		return out -- race numbers exist only under "full"
	end
	for stat, mod in race.stats do
		local v = out[stat]
		if v ~= nil then
			out[stat] = (v + (mod.add or 0)) * (mod.mul or 1)
		end
	end
	return out
end

-- Race first, then policy: template and fixed erase race numbers by construction.
function RaceStats.build(progression: Stats, raceId: string, archetype: string, policy: StatPolicy.Policy, rule: RaceRule): Stats
	return StatPolicy.apply(RaceStats.withRace(progression, raceId, rule), archetype, policy)
end

return table.freeze(RaceStats)
```

(In Lune the requires are `require("./StatPolicy")` and `require("./RaceData")`; the logic is identical.)

### Mode table: policy plus race rule [Ours]

| Mode | `StatPolicy` | Race rule | Effect |
|---|---|---|---|
| Open world | `full` | `full` | Everything counts |
| Casual arena | `compress`, keep 0.25 | `full` | Race stat changes compressed with the rest; hit hooks stay (small and clamped) |
| Ranked 1v1 / 2v2 | `template` | `behaviourOnly` | Race numbers gone, hooks return ×1, features stay |
| Tournament / custom servers | `fixed` or `template` | host's choice, default `behaviourOnly` | [[Custom Servers and Tournament Mode]] |
| Battle royale / events | `fixed` | `off` | Everyone identical, GPO BR style |

The mode id and rule come from the match server's own setup (reserved-server data), never from a client ([[Cross-Server Matchmaking on Roblox]]). Log the race rule with each match result so race telemetry can split by mode ([[Build Meta Management and Telemetry]]).

## 4. Hit hooks for applyHit [Measured]

```lua
--!strict
-- ServerScriptService/Combat/RaceHooks.luau: the only place applyHit asks about races.
-- Pure except for the per-victim shell table.
local RaceData = require(game:GetService("ReplicatedStorage").Races.RaceData)

export type HitCtx = {
	attackerRace: string?,
	victimRace: string?,
	isBackHit: boolean,
	isOpener: boolean, -- inside the attacker's first combo on this victim since the combat tag started
	physical: boolean,
	rule: "full" | "behaviourOnly" | "off",
}

local MIN_MULT, MAX_MULT = 0.80, 1.10 -- the whole race bucket is clamped
local RaceHooks = {}
local shells: { [any]: number } = {}

-- Call on spawn and when the combat tag expires (out of combat).
function RaceHooks.resetShell(victim: any, raceId: string?)
	local race = if raceId then RaceData[raceId] else nil
	local shell = if race then race.incoming.shell else nil
	shells[victim] = if shell then shell.hp else nil
end

function RaceHooks.clear(victim: any)
	shells[victim] = nil
end

function RaceHooks.shellLeft(victim: any): number?
	return shells[victim]
end

-- Race damage multiplier for one hit; consumes shell HP. Call once per landed hit, after block/parry.
function RaceHooks.damageMult(victim: any, ctx: HitCtx, rawDamage: number): number
	if ctx.rule ~= "full" then
		return 1
	end
	local m = 1
	local atk = if ctx.attackerRace then RaceData[ctx.attackerRace] else nil
	local vic = if ctx.victimRace then RaceData[ctx.victimRace] else nil
	if atk and ctx.isOpener and atk.outgoing.openerMult then
		m *= atk.outgoing.openerMult
	end
	if vic then
		if ctx.isBackHit and vic.incoming.backHitMult then
			m *= vic.incoming.backHitMult
		end
		local shell = vic.incoming.shell
		local left = shells[victim]
		if shell and ctx.physical and left and left > 0 then
			m *= 1 - shell.dr
			shells[victim] = math.max(0, left - rawDamage * m)
		end
	end
	return math.clamp(m, MIN_MULT, MAX_MULT)
end

function RaceHooks.statusDuration(victimRace: string?, status: string, base: number, rule: string): number
	local vic = if victimRace then RaceData[victimRace] else nil
	if rule ~= "full" or vic == nil then
		return base
	end
	local t = vic.incoming.statusDurationMult
	return base * ((t and t[status]) or 1)
end

return table.freeze(RaceHooks)
```

### Wiring inside applyHit (server, untested)

```lua
-- inside DamagePipeline.applyHit, after i-frames / parry / block / armour resolve to "Hit" (UNTESTED)
local Workspace = game:GetService("Workspace")
local RaceHooks = require(script.Parent.RaceHooks)
local MatchRules = require(script.Parent.MatchRules) -- MatchRules.raceRule(): "full" | "behaviourOnly" | "off"

local victimRoot = victim:FindFirstChild("HumanoidRootPart") :: BasePart?
local attackerRoot = attacker:FindFirstChild("HumanoidRootPart") :: BasePart?
if not (victimRoot and attackerRoot) then return "None" end

-- Back hit: attacker is behind the victim's facing (server positions, after rewind).
local toAttacker = (attackerRoot.Position - victimRoot.Position) * Vector3.new(1, 0, 1)
local isBack = toAttacker.Magnitude > 1e-3
	and victimRoot.CFrame.LookVector:Dot(toAttacker.Unit) < -0.5 -- outside a 240° front arc

local raw = move.damage * comboScale * (attacker:GetAttribute("DamageMult") :: number? or 1)
local ctx: RaceHooks.HitCtx = {
	attackerRace = attacker:GetAttribute("Race") :: string?,
	victimRace = victim:GetAttribute("Race") :: string?,
	isBackHit = isBack,
	isOpener = Combos.isFirstCombo(attacker, victim), -- your combo tracker: first combo since tag start
	physical = move.damageType ~= "Ether",
	rule = MatchRules.raceRule(),
}
local damage = raw * RaceHooks.damageMult(victim, ctx, raw)
-- ... then mitigation, HP, posture, then statuses:
for _, st in move.statuses or {} do
	local dur = RaceHooks.statusDuration(ctx.victimRace, st.kind, st.duration, ctx.rule)
	Status.apply(victim, st.kind, dur, Workspace:GetServerTimeNow())
end
```

Notes:
- `Race` is a **server-set attribute** on the character, copied from the profile at spawn. Clients may read it (UI, race-feature VFX) but a client-set attribute never replicates, so spoofing does nothing on the server ([[Anti-Exploit for Combat]]).
- Back-hit tests use **server** positions after rewind, the same ones hit validation uses ([[Server Validation and Lag Compensation]]).
- Reset the shell on spawn and when the combat tag expires; the shell break fires a neutral cue (crack sound, grey chips) through the effect library, not a status colour ([[Status Effect VFX Language]]).
- Out-of-combat utility (climb, glider, fall damage) reads `CombatTag.isTagged` and switches off while tagged ([[Combat Tagging and Combat Logging]]).
- Ally-only effects (a Canor-style damage reduction between allies) belong in the friendly-fire step, not in the race bucket ([[Friendly Fire and AoE Rules]]).

## 5. Spawning a fighter with a race (server, untested)

```lua
-- ServerScriptService/Combat/FighterSetup.luau (UNTESTED)
local function setupFighter(player: Player, character: Model)
	local profile = PlayerData.GetLoaded(player)
	if profile == nil then return end
	local raceId = profile.Data.Race
	if RaceData[raceId] == nil then raceId = "Korr" end -- unknown or retired race: safe default, log it
	character:SetAttribute("Race", raceId)

	local policy, rule = MatchRules.policy(), MatchRules.raceRule()
	local stats = RaceStats.build(Progression.statsFor(profile), raceId, Progression.archetype(profile), policy, rule)
	Fighter.applyStats(character, stats) -- HP, posture, speeds; in memory only, never saved
	RaceHooks.resetShell(character, if rule == "full" then raceId else nil)
	RaceFeatures.attach(character, RaceData[raceId].feature) -- welded head item, CanQuery = false, tagged GameItem
end
```

`RaceFeatures.attach` uses the same game-item rules as other cosmetics: welded, massless, `CanCollide`, `CanTouch` and `CanQuery` false, inside the head envelope ([[Avatar Filtering for Fair Combat]], [[Character Customisation for Combat Games]]). Clear `RaceHooks` state on death and despawn.

## 6. Tests [Measured]

39 checks passed in Lune 0.10.5. The important ones:

```lua
local prog = { hp = 300, damageMult = 1.2, posture = 20, postureRegen = 1, walkSpeed = 16, dashCooldown = 2 }
assert(RaceStats.withRace(prog, "Korr", "full").posture == 22)            -- +10%
assert(prog.posture == 20)                                                 -- input untouched
assert(RaceStats.withRace(prog, "Korr", "behaviourOnly").posture == 20)    -- numbers off
assert(RaceStats.build(prog, "Korr", "heavy", templatePolicy, "full").posture == 20) -- template erases race
-- compress keeps 25% of race HP too: 224 + (306 - 224) * 0.25
assert(RaceHooks.damageMult({}, ctx(nil, "Mire", true, false), 20) == 0.8) -- back hit
assert(math.abs(RaceHooks.damageMult({}, ctx("Talon", "Mire", true, true), 20) - 0.864) < 1e-9) -- stacked, inside clamp
-- Vesk shell: 150 HP, 6% DR, loses post-DR damage, clamps at 0, no DR when broken, refills on reset
assert(RaceHooks.statusDuration("Ashen", "Burn", 5, "full") == 4)
assert(RaceHooks.damageMult({}, ctx("Talon", "Mire", true, true, "behaviourOnly"), 20) == 1)
```

The duel Monte Carlo (`duel.luau`, 100k duels per cell, results in [[Races and Passive Traits in PvP]]) runs on the same `RaceHooks` and `RaceStats`, so a data change re-runs the balance check. Put both in CI with the other pure modules ([[Automated Combat Tests]]).

In Studio, add: race attribute present on every spawned character; ranked server returns ×1 from every hook (log a warning if a hook ever returns ≠ 1 under `behaviourOnly`); race change refused while tagged; race features have `CanQuery = false`.

## Common mistakes

- Applying race stats after `StatPolicy`, so ranked templates still carry race gaps.
- Race checks scattered through moves (`if race == "Vesk" then ...`) instead of one hook module reading data.
- Race multipliers that stack outside a clamped bucket, or race code that runs before parry and i-frames.
- Trusting a client-sent race, or reading race from anything other than the server profile.
- Saving match stats (with race and policy applied) back to the profile.
- Forgetting to reset per-fight race state (shells, opener flags) on tag expiry, death and despawn.
- Race features with `CanQuery = true`, which turn horns into hurtboxes.
- Out-of-combat utility that keeps working under a combat tag (gliding out of a fight).

## Checklist

- [ ] `RaceData` validated at startup: features exist, stat names known, multipliers in range.
- [ ] `RaceStats.build` is the only path from profile to match stats; race first, then policy.
- [ ] `applyHit` calls `RaceHooks.damageMult` once per landed hit, after defence checks; bucket clamped.
- [ ] Every mode declares a policy and a race rule; ranked uses `template` + `behaviourOnly`.
- [ ] `Race` attribute set by the server at spawn; race changes blocked while tagged.
- [ ] Per-fight race state reset on tag expiry, death and despawn.
- [ ] Lune tests and the duel model run in CI on every data change.

## Sources

- `StatPolicy.luau`: [[Normalised PvP Modes]] (ran in Lune 0.10.5)
- `applyHit` order and body interface: [[Combat Architecture Overview]], [[One Combat Path for Players and NPCs]]
- Race numbers and design rules: [[Races and Passive Traits in PvP]]; reference games: [[Races in Deepwoken Type Soul Blox Fruits and GPO]]
- Modules and tests: ours, Lune 0.10.5 (RaceData, RaceStats, RaceHooks, RerollOdds; 39 checks) plus `duel.luau`; Roblox wiring untested

Related: [[Races and Passive Traits in PvP]] · [[Rerolls Gacha and Policy for Race Systems]] · [[Normalised PvP Modes]] · [[Combat State Machine]] · [[Stat Soft Caps and Diminishing Returns]] · [[Status Effects]] · [[Combat Systems MOC]]
