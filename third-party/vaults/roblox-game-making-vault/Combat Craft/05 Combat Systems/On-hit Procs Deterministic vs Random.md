---
tags: [combat, enchants, procs, rng, determinism, prd, status-effects, pvp, fairness, luau, lune, server-authority]
source_confidence: medium (Deepwoken enchant triggers from the wiki via the MediaWiki API, read 2026-11-05; Elden Ring buildup from Fextralife; the PRD formula and the 25% constant from the Dota 2 wiki; every distribution number on this page was computed in Lune by the module below; the trigger recommendations are ours and rule of thumb)
updated: 2026-11-05
---
# On-hit Procs: Deterministic vs Random

> [!tldr]
> - A **proc** is an extra effect that fires from a hit: burn, chill, a bonus strike, lifesteal on a counter. There are four ways to decide when it fires: **counter** (every Nth hit), **buildup meter** (Elden Ring status bars), **true chance** (roll every hit) and **pseudo-random distribution (PRD)** (the chance grows after each miss, as in Dota 2). Add an **internal cooldown (ICD)** to any of them.
> - In a parry game, randomness that the defender can't see or play around is noise. In a 12-hit exchange at 25% (measured in Lune, 20,000 runs), true chance gives **0 procs 3.1%** of the time and **5 or more procs 15.7%** of the time (sd 1.50). PRD cuts that to 0% and 2.9% (sd 0.90). A counter on every 4th hit always gives exactly 3.
> - **Deepwoken already chose counters for weapons.** Most of its weapon enchants fire after a fixed number of hits by weight class (Light 5 / Medium 4 / Heavy 3, or 3 / 2 / 1), plus a cooldown. Its true-chance procs sit mostly on **equipment** ("when you are hit, 20-50% chance").
> - Our rule: **ranked uses counters or buildup only. Open world can use PRD with an ICD. True chance is only for small, non-lethal flavour.** Never put true chance on crowd control or on a big damage spike.
> - Make procs **deterministic for the server and unpredictable for the client**: every roll is a hash of (server-secret seed, attacker, victim, enchant, hit index). The same match replays to the same procs, so bug reports and replays line up. The seed never leaves the server, so exploiters can't predict procs. `ProcEngine.luau` below ran in Lune: **23 assertions pass**, and its PRD constant for 25% (**0.0847**) matches the Dota 2 wiki table.

## 1. The four trigger families

| Family | How it decides | Defender can play around it? | Where it's used |
|---|---|---|---|
| **Counter** | Fires on hit N since the last proc. N can depend on weight class | Yes, if the count is visible | Deepwoken Blazing (3/2/1 basic hits, 10 s cooldown), Chilling, Detonation, Bluster, Grim, Windswept, Curse of Ysley's Ember **[Wiki]** |
| **Buildup meter** | Each hit adds a set amount to a hidden or visible bar. The effect fires when the bar passes the target's resistance, then the bar resets | Yes: break contact and the bar decays | Elden Ring bleed, frost, poison. Resistance comes from Robustness (Endurance and armour) **[Wiki]** |
| **True chance** | Independent roll each hit: fire if `r < p` | No. Only the long-run rate is known | Deepwoken equipment enchants (Bounce 20%, Displacement 30%, Allure 50% on being hit), Curse of Yun'Shul **[Wiki]** |
| **PRD** | The chance on the Nth attempt since the last proc is `min(1, N × C)`. C is chosen so the long-run rate equals the listed chance | Partly: streaks are short, so it's close to a soft counter | Dota 2 bash, crit and evasion procs **[Wiki]** |

An **ICD** (internal cooldown) sits on top of any of these: after a proc, nothing can fire again for X seconds. Deepwoken uses one on almost every weapon enchant (Storm, Umbral Knight and Windswept 5 s; Blazing 10 s; Tears of the Edenkite 20 s) **[Wiki]**.

### Elden Ring's lesson about buildup

Buildup is deterministic, but it can still break PvP if it **stacks from many sources with no cooldown**. Fextralife's Hemorrhage page notes that Elden Ring has more bleed sources than earlier games, that several can be stacked, and that nothing stops a proc from being applied again right away. Bleed built a reputation as overpowered in PvP and drew several patches, including a Rivers of Blood nerf in 1.06 **[Wiki]**. Determinism does not replace a cap: you still need an ICD and one source per effect group ([[Weapon Enchants and Modifiers]] section 3).

## 2. What randomness costs in a duel [Measured]

The module's test harness, 20,000 seeds each, one attacker landing 12 qualifying hits on one victim, nominal rate 25% (counter: every 4th hit):

| Trigger | Mean procs | Std dev | P(0 procs) | P(5+ procs) |
|---|---|---|---|---|
| True chance 25% | 3.00 | 1.50 | 3.1% | 15.7% |
| PRD 25% | 2.72 | 0.90 | 0.0% | 2.9% |
| Counter (every 4th) | 3.00 | 0.00 | 0% | 0% |

Over 40 hits (4,000 seeds): true chance had **9.7%** of runs with no proc in the first 8 hits and a worst dry streak of **30 hits**. PRD had **1.5%** and a worst dry streak of **11**, because at 25% the PRD chance reaches 100% on the 12th attempt.

PRD constants computed by the module (C, then the attempt by which a proc is certain):

| Listed chance | C | Proc guaranteed by attempt |
|---|---|---|
| 10% | 0.0147 | 68 |
| 20% | 0.0557 | 18 |
| 25% | 0.0847 | 12 |
| 30% | 0.1189 | 9 |
| 50% | 0.3021 | 4 |

Two things to take from this:
- **PRD starts cold.** A fresh PRD state gave only 2.72 procs in 12 hits instead of 3.00, because the first attempts sit at C (8.5%), not 25%. If fights are short, keep the PRD counter per attacker-victim pair for the whole life (not per combo), or start `sinceProc` part-way.
- **At low chances PRD barely bounds anything** (68 attempts at 10%). If a proc is rare and strong, use a counter instead.

Why this matters more than the mean: [[Progression vs Skill in PvP]] models a duel as a race of openings. A 5-proc run is a free extra opening that neither player earned. Variance on the outcome side of a hit adds noise to the result without adding a decision, which is the same reason [[Clashes Trades and Attack Priority]] avoids random tie-breaks.

## 3. Which trigger where [Rule of thumb]

| Effect | Ranked / normalised | Open-world PvP | PvE |
|---|---|---|---|
| Hard CC (freeze, stun, root) | Counter with ICD, or off | Counter with ICD | Any |
| Damage-over-time (burn, bleed) | Counter or buildup | Counter, buildup or PRD with ICD | Any |
| Bonus strike (Umbral-style follow-up) | Counter with ICD | PRD with ICD | Any |
| Sustain (lifesteal, temp HP) | Flat per hit, no proc, capped (or off) | Flat per hit, capped | Any |
| Defensive "when hit" procs | Off | PRD only, small effect | Any |
| Flavour (sparkles, sound, a 2% speed tick) | True chance is fine | Fine | Fine |

Notes:
- **Defensive procs are the worst kind for PvP.** A random knockback or stun clear when you're hit (Deepwoken Bounce, Displacement) takes a combo away from the attacker by luck. The attacker couldn't have played differently.
- **Only "landed" hits count.** The trigger runs after the parry and block steps of `applyHit` decided the hit connected ([[Combat Architecture Overview]]). Blocked hits never build a counter unless the enchant says so (Deepwoken Stone triggers on guard break).
- **Hits during the ICD don't build** toward the next proc in our module. That keeps the proc spacing honest: a 3-hit counter with a 3 s ICD can't fire on hit 1 after the cooldown.
- **Procs never trigger procs.** A proc's sub-hit is flagged `isProc`, and the enchant hooks skip it. Otherwise two enchants can loop.
- **Show the count.** If a counter fires on the 4th hit, the attacker's weapon or the victim's status icon shows 1-2-3 pips, so both players know when it's coming ([[Enchant VFX Without Losing Readability]]).

## 4. Seeding: replayable but not predictable

| Approach | Replayable? | Client-predictable? | Problem |
|---|---|---|---|
| `math.random()` | No | No | Shared global state; can't reproduce a bug |
| One `Random.new(seed)` stream per server | Only if every draw happens in the same order | No | Draw order depends on network timing, so replays drift |
| Seed sent to clients for prediction | Yes | **Yes** | Exploiters see which hits will proc and only swing on those |
| **Hash of (secret seed, attacker, victim, enchant, hit index)** | **Yes** | **No** | None for our needs |

The hash approach is **order-independent**: hit 7 on a given victim rolls the same value whatever else happened on the server in between. Log the match seed with the match id in the combat log, and a replay or bug report ([[In-game Bug Reports with Combat Logs]], [[Replay Systems on Roblox]]) can recompute every proc. Don't use this for **item rolls**: rolled items store their values, not seeds, and roll with fresh server entropy (LihFolk, Procedural Loot and Item Generation).

## 5. ProcEngine module [Measured]

Pure Luau: no Roblox services, so it runs in Lune. On Roblox it lives server-side (for example `ServerScriptService/Combat/ProcEngine.luau`) because the seed is secret. `bit32` and `//` are standard Luau.

```lua
--!strict
-- ProcEngine: pure Luau on-hit proc decisions. No Roblox services, so it runs in Lune.
-- Every decision is a function of (serverSeed, attackerId, victimId, enchantId, hitIndex, now),
-- so a replay with the same inputs gives the same procs, and the client never sees serverSeed.

local ProcEngine = {}

local TWO32 = 4294967296

-- (a * b) mod 2^32 without losing bits in doubles: split b into 16-bit halves.
local function mul32(a: number, b: number): number
	local lo = b % 65536
	local hi = (b - lo) // 65536
	return (a * lo + ((a * hi) % 65536) * 65536) % TWO32
end

-- 32-bit avalanche (MurmurHash3 finaliser constants).
local function mix(h: number): number
	h = bit32.bxor(h, bit32.rshift(h, 16))
	h = mul32(h, 0x85EBCA6B)
	h = bit32.bxor(h, bit32.rshift(h, 13))
	h = mul32(h, 0xC2B2AE35)
	return bit32.bxor(h, bit32.rshift(h, 16))
end

local function u32(n: number): number
	return math.floor(n) % TWO32
end

function ProcEngine.hashString(s: string): number
	local h = 2166136261 -- FNV-1a
	for i = 1, #s do
		h = mul32(bit32.bxor(h, string.byte(s, i)), 16777619)
	end
	return h
end

-- Uniform [0, 1) from the full key. Order-independent: hit 7 rolls the same whatever happened before.
function ProcEngine.roll01(seed: number, attackerId: number, victimId: number, enchantKey: number, hitIndex: number): number
	local h = mix(u32(seed))
	h = mix(bit32.bxor(h, u32(attackerId)))
	h = mix(bit32.bxor(mul32(h, 31), u32(victimId)))
	h = mix(bit32.bxor(mul32(h, 37), u32(enchantKey)))
	h = mix(bit32.bxor(mul32(h, 41), u32(hitIndex)))
	return h / TWO32
end

-- Pseudo-random distribution: chance on the nth attempt since the last proc is min(1, n * C).
-- Returns the long-run proc rate for a given C.
local function prdRate(c: number): number
	local expected, pNone = 0, 1
	local n = 1
	while pNone > 0 do
		local p = math.min(1, n * c)
		expected += n * pNone * p
		pNone *= (1 - p)
		n += 1
	end
	return 1 / expected
end

-- Find C so the long-run rate equals the nominal chance (bisection; rate rises with C).
function ProcEngine.prdConstant(nominal: number): number
	assert(nominal > 0 and nominal < 1, "nominal chance must be in (0, 1)")
	local lo, hi = 0, nominal
	for _ = 1, 60 do
		local mid = (lo + hi) / 2
		if prdRate(mid) < nominal then lo = mid else hi = mid end
	end
	return (lo + hi) / 2
end
ProcEngine.prdRate = prdRate

export type Trigger = "Counter" | "Chance" | "Prd"
export type ProcDef = {
	id: string,
	trigger: Trigger,
	hitsNeeded: { [string]: number }?, -- Counter: per weight class, e.g. {Light = 5, Medium = 4, Heavy = 3}
	chance: number?, -- Chance / Prd: nominal long-run rate per qualifying hit
	icd: number, -- internal cooldown in seconds, per attacker-victim pair
}

export type PairState = {
	hitIndex: number, -- qualifying hits this pair has landed (drives the hash and the counter)
	sinceProc: number, -- qualifying hits since the last proc (counter and PRD)
	readyAt: number, -- server time when the ICD ends
}

function ProcEngine.newPairState(): PairState
	return { hitIndex = 0, sinceProc = 0, readyAt = -math.huge }
end

local prdCache: { [number]: number } = {}

export type Ctx = { seed: number, attackerId: number, victimId: number, weightClass: string, now: number }

-- Call once per qualifying hit (after parry/block resolution decided it landed). Returns true on proc.
function ProcEngine.onHit(def: ProcDef, state: PairState, ctx: Ctx): boolean
	state.hitIndex += 1
	if ctx.now < state.readyAt then
		return false -- hits during the ICD do not build toward the next proc
	end
	state.sinceProc += 1
	local fire = false
	if def.trigger == "Counter" then
		local need = (def.hitsNeeded :: { [string]: number })[ctx.weightClass]
		assert(need, "no hitsNeeded for weight class " .. ctx.weightClass)
		fire = state.sinceProc >= need
	else
		local nominal = def.chance :: number
		local p = nominal
		if def.trigger == "Prd" then
			local c = prdCache[nominal]
			if not c then
				c = ProcEngine.prdConstant(nominal)
				prdCache[nominal] = c
			end
			p = math.min(1, state.sinceProc * c)
		end
		local r = ProcEngine.roll01(ctx.seed, ctx.attackerId, ctx.victimId, ProcEngine.hashString(def.id), state.hitIndex)
		fire = r < p
	end
	if fire then
		state.sinceProc = 0
		state.readyAt = ctx.now + def.icd
	end
	return fire
end

return ProcEngine
```

**What the Lune test checked** (`lune run test.luau`, 23 passed, 0 failed): PRD constants reproduce their nominal rate to 1e-6 for 10/20/25/30/50%; the same seed gives an identical 200-hit sequence and a different seed differs; long-run rates for Chance and PRD are within 0.01 of 25%; PRD has fewer 8-hit droughts than Chance and never exceeds its guaranteed streak; the counter fires on exactly hit 3/6/9/12 for Heavy and 5/10 for Light; a 3 s ICD ignores hits 3-8 and fires on hit 9 as designed; counters are independent per victim; plus the `EnchantRules` checks in [[Weapon Enchants and Modifiers]].

### Using it on the server (untested sketch)

```lua
-- Inside EnchantHooks (see Weapon Enchants and Modifiers), once per landed hit:
local Workspace = game:GetService("Workspace")
local MATCH_SEED = Random.new():NextInteger(0, 2^31 - 1) -- per server or per match; log it, never replicate it

local fired = ProcEngine.onHit(def, pairState, {
	seed = MATCH_SEED,
	attackerId = attackerId, -- Player.UserId, or a negative id for NPCs
	victimId = victimId,
	weightClass = weapon.weightClass, -- "Light" | "Medium" | "Heavy"
	now = Workspace:GetServerTimeNow(),
})
```

Keep one `PairState` per (attacker, victim, enchant). Clear a victim's states when they die or leave, so counters don't carry into the next life (or keep them deliberately, and say so in the tooltip).

## Common mistakes

- True-chance crowd control. A 20% freeze in a duel decides some fights by luck alone, and the loser can't learn anything from it.
- Rolling on the client, or sending the seed to clients "for prediction". Exploiters then swing only when the next hit procs.
- One shared `Random` stream for every proc on the server. The draw order depends on network timing, so nothing replays and test results change from run to run.
- Counting blocked, parried or i-framed hits toward a proc counter. It rewards spamming into guard.
- Proc sub-hits that run the enchant hooks again. Two on-hit enchants can then loop forever, or at least double-dip.
- No ICD on stacking procs. Elden Ring bleed shows what happens when several sources stack and nothing stops reapplication.
- PRD on a rare, strong proc. At 10% the guarantee is 68 attempts away, so it behaves almost like true chance.
- Resetting PRD state every combo. Short fights then proc below the listed rate.
- A hidden counter. If the defender can't see "two more hits until freeze", a deterministic proc still feels random.

## Checklist

- [ ] Every proc has a trigger family chosen from the table in section 3 for each mode.
- [ ] Ranked uses counters or buildup only; no true chance on CC or big damage.
- [ ] Every stacking proc has an ICD; hits during the ICD don't count.
- [ ] Triggers run only on hits `applyHit` marked as landed (or explicitly on block or guard break).
- [ ] Proc sub-hits carry `isProc = true` and never trigger enchant hooks.
- [ ] Rolls use the hash of (secret seed, attacker, victim, enchant, hit index); the seed is logged with the match id and never replicated.
- [ ] Pair states are cleared (or deliberately kept) on death and leave.
- [ ] Counter progress is visible to both players.
- [ ] The Lune test runs in CI next to [[Automated Combat Tests]].

## Sources

- Deepwoken Wiki, *Enchantments* (MediaWiki API wikitext, read 2026-11-05): hit counts by weight class, cooldowns, equipment proc chances, Curse of Yun'Shul.
- Elden Ring Wiki (Fextralife), *Hemorrhage* and *Affinities* (read 2026-11-05): buildup and resistance, stacking sources, the 1.06 Rivers of Blood nerf.
- Dota 2 Wiki, *Random Distribution* (MediaWiki API, read 2026-11-05): `P(N) = C × N`, the 25% constant ≈ 0.0847.
- LihFolk Vault V2: Seeds Determinism and Reproducible Worlds (hash-combine, purpose-named streams), RNG Drops and Luck Systems (server rolls, capped luck), Procedural Loot and Item Generation (store values, not seeds).
- Lune run of `ProcEngine.luau`, `EnchantRules.luau`, `test.luau` and `fight.luau`, 2026-11-05.

Related: [[Weapon Enchants and Modifiers]] · [[Status Effects]] · [[Elemental Reactions as Data]] · [[Crowd Control Diminishing Returns]] · [[Enchants in Deepwoken Elden Ring and Destiny]] · [[Combat Systems MOC]]
