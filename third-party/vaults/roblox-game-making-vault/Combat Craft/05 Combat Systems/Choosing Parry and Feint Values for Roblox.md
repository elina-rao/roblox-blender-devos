---
tags: [combat, parry, feint, ping, latency, tuning, roblox, design, frame-data]
source_confidence: medium (comparison numbers sourced in the linked notes; latency arithmetic computed with the formula from Ping and Parry Fairness; human timing and jitter figures are rule of thumb; starting values are our design choice, untested in a live server)
updated: 2026-11-05
---
# Choosing Parry and Feint Values for Roblox

> [!tldr]
> - **Starting values:** base parry window **0.20 s** + ping grace **0.05–0.10 s** (effective 0.25–0.30 s) · whiff cooldown **1.0 s**, refunded on success · auto-parry after success **0.35 s** · attacker parry stun **0.40 s** · no perfect tier at launch (or a cosmetic-plus-posture one on the first **0.08 s**) · feint lockout **0.25 s before the server hit** · feint endlag **0.15 s**, cooldown **1.5 s**.
> - **Why 0.20 s:** it's where Sekiro, Elden Ring's buckler, SF6 and For Honor all landed, and it's the smallest window that still covers human rhythm scatter plus Roblox network jitter. The fighting-game "perfect" windows (33–117 ms) don't survive Roblox latency.
> - **Ping maths:** with symmetric ping, the defender's reaction budget is about `startup − 0.10 s` at 50 ms, `startup − 0.21 s` at 150 ms and `startup − 0.31 s` at 250 ms (server times hits from receive time, so only the capped attacker lead counts). For a 0.25 s human reaction, **moves meant to be parried on sight need ~0.46 s startup** to work at 150 ms, and ~0.56 s at 250 ms.
> - **So:** M1s (0.18–0.3 s) are parried on rhythm and reads, crits and skills (0.5–0.7 s) on reaction. That's how Deepwoken feels, and it's the only honest option at 50–250 ms ping.
> - **Big windows need big penalties.** If playtests push you to 0.3 s+ base (like Arcane Odyssey 0.25 s or Blade Ball 0.5 s), raise the whiff cost so `window ÷ (window + cost)` stays ≈ 0.25–0.35 ([[Anti-Spam and Whiff Penalties]]).

Revised 2026-11-05: reaction-budget table recomputed without the double-counted attacker one-way (on-sight floor 0.46 s at 150 ms and 0.56 s at 250 ms, was ~0.54 / 0.69); the 0.55 s starting value stays and now covers ~250 ms. Feint maths restated as `d + I` (same numbers). Model fixed in [[Ping and Parry Fairness]] after [[Frame Advantage and Pressure in Roblox Combat]] flagged it.

Revised 2026-11-05: M1 startup 0.22 → **0.18 s** (the fist and dagger hit time, framework `FASTEST_DEFENDER_M1`, [[Combat Balancing Numbers]]) in the values table, the TL;DR M1 range (was 0.2–0.3 s), the attacker-parry-stun reasoning (0.40 ≥ 0.18 + ~0.1 margin still holds) and §4; defender reward −15% → **−10 posture**, the framework's `PARRY_POSTURE_REFUND` used by `Guard.luau` and [[Weapon Movesets - Full Data]]. Found by an earlier check.

Builds on [[Ping and Parry Fairness]] (formula, grace rule, sketch), [[Network Feel and Latency Budgets]] (the latency chain) and [[Parry Systems Across Games - Numbers]] (the reference values). Labels: **[Sourced]** see the comparison note · **[Computed]** · **[Rule of thumb]** · **[Choice]** our design decision.

## 1. Recommended values

| Knob | Start | Tuning range | Reasoning |
|---|---|---|---|
| Base parry window | **0.20 s** | 0.16–0.30 | Action-game consensus ~0.2 s [Sourced]; covers rhythm scatter + jitter (§3) [Computed] |
| Ping grace | `clamp(0.05 + 0.5·avgRTT, 0.05, 0.10)` | cap 0.08–0.12 | Defender's ping counts twice; Deepwoken grants up to +0.1 s [Sourced] |
| Whiff cooldown | **1.0 s** | 0.8–1.4 | Coverage 0.25 ÷ 1.25 = 20% [Computed]; Deepwoken uses 1.2 s [Sourced] |
| Refund on success | full reset | — | Lets multi-hit strings be parried; Deepwoken, Sekiro, SF6 [Sourced] |
| Shrink on repeat presses (optional) | −0.05 s per press, floor 0.07 s, clears after 0.5 s idle | — | Sekiro-style; use with a shorter cooldown (0.5 s) instead of 1.0 s [Choice] |
| Auto-parry after success | **0.35 s** | 0.25–0.45 | Covers the next hit of a string at ping; Deepwoken 0.45 s (2026) [Sourced] |
| Attacker parry stun | **0.40 s** | 0.30–0.60 | ≥ defender's fastest M1 startup (0.18) + reach + ~0.1 s latency margin, so the parrier always swings first; Deepwoken ~0.4 s, Absolver 14 f [Sourced/Computed] |
| Defender reward | −10 posture (10% of the 100 max, framework `PARRY_POSTURE_REFUND`), small speed buff | — | Deepwoken-like (parrying restores posture); avoid damage rewards (SF6 needed +50% scaling) [Sourced] |
| Perfect tier | off, or first **0.08 s** of the window | 0.06–0.10 | 33 ms windows are coin flips at ±30 ms jitter [Computed]; if on, reward = extra posture damage + distinct spark, not a free combo [Choice] |
| Block | held, front-only, posture | — | [[Block Parry and Posture]] |
| Guard-break / grab startup | **0.50 s**, glyph | 0.45–0.65 | Must be reactable by rolling at 150 ms (§2) [Computed] |
| Reaction-parry moves (crits, skills) | **≥0.55 s** startup | 0.46–0.75 | §2 table: 0.55 covers trained reactions up to ~250 ms; 0.46 is the floor at 150 ms [Computed] |
| M1 startup | 0.18 s (fists and daggers, hit f11; other classes up to 0.25) | 0.18–0.30 | Rhythm/read parries only [Computed]; framework `FASTEST_DEFENDER_M1` |
| Feint input window | from startup until **hit − 0.25 s** | hit − 0.20 to − 0.30 | 0.15 s decision margin + ~0.1 s capped latency (§4) [Computed] |
| Feint-able moves | startup ≥ 0.35 s | — | Shorter moves leave no window after the lockout [Computed] |
| Feint endlag | **0.15 s** | 0.10–0.25 | Deepwoken ~0.15 s; Mordhau feint lockout tuned in 25 ms steps [Sourced] |
| Feint cooldown | **1.5 s** | 1.0–2.0 | Deepwoken >1 s (likely 2 s); one feint per attack (Chivalry 2) [Sourced] |
| Morph window | ends 0.10 s before the feint window | — | Mordhau: morph window < feint window [Sourced] |
| Riposte/auto-parry survives attacker feint | yes | — | Chivalry 2 (2.0.1) [Sourced] |

## 2. Reaction budget by ping [Computed]

Formula from [[Ping and Parry Fairness]]: `R_max = startup − L + grace − d − I` (the server starts the move and times the hit from receive time on its own clock, so the attacker's one-way only enters through `L`), with interpolation buffer `I = 0.10 s` (assumed; Roblox doesn't publish it), latency lead `L = min(0.5·a, 0.06)`, grace as in §1.

| Both players' RTT | L | Grace | R_max | Startup needed for R = 0.25 s (trained reaction) | Startup needed for R = 0.20 s (very good) |
|---|---|---|---|---|---|
| 50 ms | 0.025 | 0.075 | startup − 0.10 | **0.35 s** | 0.30 s |
| 100 ms | 0.05 | 0.10 | startup − 0.15 | **0.40 s** | 0.35 s |
| 150 ms | 0.06 | 0.10 | startup − 0.21 | **0.46 s** | 0.41 s |
| 200 ms | 0.06 | 0.10 | startup − 0.26 | **0.51 s** | 0.46 s |
| 250 ms | 0.06 | 0.10 | startup − 0.31 | **0.56 s** | 0.51 s |

Reading it: a 0.46 s crit is reactable up to ~150 ms ping, a 0.55 s crit up to ~250 ms, and a 0.70 s ultimate has room to spare. Above that, players parry on reads. Asymmetric cases: the defender's own RTT counts in full (`d`), the attacker's only through the capped lead `L` (≤ 0.06 s), so **a high-ping defender suffers far more than a high-ping attacker**. (An earlier version subtracted `a/2` as well and asked for 0.535 s at 150 ms; that counted the attacker's one-way twice.)

## 3. Why the window shouldn't go below ~0.16 s [Rule of thumb + Computed]

A rhythm parry (pressing in time with a visible swing) has a spread of roughly ±40–60 ms for a practised player. Roblox adds network jitter on two legs (the attacker's inputs to the server, the server to the defender), commonly 10–40 ms each. The window has to cover both spreads:

`W ≥ 2·human scatter + 2·jitter ≈ 0.08–0.12 + 0.04–0.08 ≈ 0.12–0.20 s`

At 0.20 s base + grace, a consistent player succeeds most of the time; at 0.12 s jitter decides outcomes. This is also why fighting games can use 2–10 f windows: their delay is fixed and small.

## 4. Feint lockout maths [Computed]

The defender sees a cancel `d/2 + I` after the server processes it, and a press they then stop or make needs another `d/2` to reach the server: `d + I` in all, ~0.15 s at 50 ms, ~0.25 s at 150 ms, ~0.35 s at 250 ms. A defender needs about 0.15 s to stop a committed press. So a feint is a fair mind game only if the server processes it at least `0.15 + d + I` before the server hit.

- Lockout at **hit − 0.25 s** is fully fair for players around 50–100 ms and slightly late at 150 ms.
- Going to **hit − 0.30 s** is fair to ~150 ms but makes M1 feints nearly impossible (M1 startup 0.18 s).
- Players at 250 ms will be caught by some feints whatever you do; the ping grace on the parry partly compensates.

Mordhau's "last 50 ms of windup" works because it runs on dedicated servers at low ping. Don't copy it.

## 5. Data module (UNTESTED)

```lua
--!strict
-- ReplicatedStorage/Combat/ParryTuning.luau  (UNTESTED; starting values, see Choosing Parry and Feint Values for Roblox)
return {
	parryWindow = 0.20,
	parryGraceBase = 0.05, parryGracePerRtt = 0.5, parryGraceMax = 0.10,
	parryWhiffCooldown = 1.0,
	parryRefundOnSuccess = true,
	parryShrink = { enabled = false, perPress = 0.05, floor = 0.07, decay = 0.5 },
	autoParryAfterSuccess = 0.35,
	attackerParryStun = 0.40,
	defenderPostureRefund = 0.15, -- fraction of max posture
	perfectWindow = 0.0, -- 0 = no perfect tier; try 0.08 later
	reactMinStartup = 0.55, -- crits and skills meant to be parried on sight (0.46 is the 150 ms floor)
	guardBreakStartup = 0.50,
	feintLockoutBeforeHit = 0.25,
	feintMinStartup = 0.35,
	feintEndlag = 0.15,
	feintCooldown = 1.5,
	morphLockoutBeforeHit = 0.35,
}
```

## 6. Tuning procedure

1. Two clients with network simulation at 50/150/250 ms (Studio's incoming replication lag setting). Log `(attacker RTT, defender RTT, press time − hit time, result)`.
2. Parry success on M1 strings: target ~40–60% for practised players at 100 ms. If lower, widen grace before the base window.
3. Crit parry success by reaction: should drop past 150 ms (§2). If it stays high at 250 ms, the window is too large or grace too generous.
4. Spam test: a bot pressing every `cooldown` seconds against a normal string. Coverage should stay below ~25%.
5. Feint success by defender RTT: a steep climb with ping means the lockout is too late.
6. Change one knob at a time; numbers in data, not scripts ([[Combat Balancing Numbers]]).

## Common mistakes
- Picking the window from a frame-data site and forgetting grace and jitter.
- Making M1s "reactable" by giving them 0.5 s windows; the game then becomes parry spam.
- Fixing high-ping complaints by widening the base window for everyone instead of the ping grace.
- Feint lockouts tuned at 0 ms in Studio.
- A perfect tier that gives a free combo; SF6 had to add damage scaling and a direction rule.
- Uncapped grace, so inflating ping (VPN) buys a bigger window.

## Checklist
- [ ] Values in one data module; each row cites a source or says [Choice].
- [ ] Reaction moves ≥ 0.55 s startup; guard-break ≥ 0.50 s with a glyph.
- [ ] Ping grace smoothed, capped at 0.10 s.
- [ ] Spam coverage ≤ 25% computed and tested.
- [ ] Feint lockout ≥ hit − 0.25 s; only moves with ≥ 0.35 s startup can feint.
- [ ] Attacker parry stun > defender's fastest return swing + 0.1 s.
- [ ] Success rate logged by RTT bucket; flat or slightly falling with ping.

## Sources
- Reference numbers: [[Parry Systems Across Games - Numbers]] (Sekiro, Elden Ring, SF6, For Honor, Mordhau, Chivalry 2, Smash, Roblox games, with links)
- Deepwoken values: [[Deepwoken Parry Feint and Posture Numbers]] (patch notes via the wiki's Version History)
- Formula and grace rule: [[Ping and Parry Fairness]]; latency chain: [[Network Feel and Latency Budgets]]
- [Roblox docs: Player:GetNetworkPing](https://create.roblox.com/docs/reference/engine/classes/Player#GetNetworkPing)
- DevForum discussions on parry and latency: [Responsive combat](https://devforum.roblox.com/t/responsive-combat/2840397) · [Client-client parry indicators](https://devforum.roblox.com/t/client-client-communication-parry-indicators/3533878) · [Reaction games at high ping](https://devforum.roblox.com/t/with-such-high-ping-is-it-worth-making-a-game-that-needs-reaction/272220) · [Server hitbox delay](https://devforum.roblox.com/t/ways-to-fix-server-hitbox-delay/3820669)
- [Infil: netcode explainer](https://words.infil.net/w02-netcode-p4.html) (why fighting games can use tiny windows)

Related: [[Anti-Spam and Whiff Penalties]] · [[Feint and Mix-up Design Across Games]] · [[Block Parry and Posture]] · [[Input Buffering Cancels and Feints]] · [[Server Validation and Lag Compensation]] · [[Combat Systems MOC]]
