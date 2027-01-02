---
tags: [combat, frame-advantage, pressure, block-string, frame-trap, tick-throw, meaty, latency, frame-data, design, luau]
source_confidence: medium (formulas from fighting-game glossaries; all timings are the vault's rule-of-thumb starting values; latency floors computed with the vault's existing conservative formula; JJS and Deepwoken behaviour from their wikis; Luau untested)
updated: 2026-11-05
---
# Frame Advantage and Pressure in Roblox Combat

> [!tldr]
> - Advantage after contact: `adv = stun − (activeRemaining + recovery)`. Gap between two blocked hits of a chain: `gap = minGap + hitTime(next) − (hitTime + blockstun)`. Do the maths on the **server clock**.
> - **The old default M1 strings sat in the "jitter band"** (fixed 2026-11-05 in [[M1 Combo System]]: trap links 0.10 s, gap before the finisher 0.26 s). Fists left a 0.14 s gap and swords 0.20 s, against a fastest defender M1 of 0.18 s. That's within ±0.05 s of the mash threshold, so whether mashing beats the string is decided by network jitter. Make each string **clearly a trap (gap ≤ fastest startup − 0.06 s)** or **clearly a gap (≥ fastest startup + 0.06 s)**.
> - **The old heavy row was not reliably punishable** (fixed 2026-11-05 in [[Combat Balancing Numbers]]: blockstun 0.25, recovery 0.55). Startup 0.45–0.60, active 0.10, recovery 0.45, blockstun 0.35 gave −0.20 s when it connects on its first active frame, but **−0.10 s when it connects meaty** (last active frame). Both fail against a 0.18 s M1 plus margin. Fix: recovery 0.55 or blockstun 0.25, so the worst case is ≤ −0.25 s.
> - **Latency punishes reactions, not commitments.** A buffered or mashed defender input fires on the exact server frame stun ends (the server banks it). A reaction pays its full round trip on top. So frame traps get stronger at high ping against reactive defenders, and "punish on reaction" needs about **0.65 s of recovery** at 100 ms.
> - **Tick throws work out of the box** with `GrabImmuneUntil = StunUntil + 0.10–0.15 s`: blocked sword M1 → 0.20 s grab connects 0.24 s after blockstun ends. In that window a mashed 0.18 s M1 beats the grab, a roll beats it, and a tech is possible if the attach is signalled by a direct remote (window ≥ RTT + 0.25 s).

Revised 2026-11-05: the fixes this note recommended are now applied ([[Combat Balancing Numbers]] heavy row and CI check, [[M1 Combo System]] string gaps), and the a/2 open question is resolved as double-counting ([[Ping and Parry Fairness]]): latency floors recomputed (on sight 0.46 s at 150 ms, reaction whiff punish 0.63 s at 100 ms).

Theory and payoff matrices: [[Offense Theory for 3D Melee]]. Values come from [[Combat Balancing Numbers]], [[M1 Combo System]], [[Choosing Parry and Feint Values for Roblox]] and [[Grab Escapes Techs and Edge Cases]]. Labels: **[Computed]** · **[Rule of thumb]** · **[Glossary]** Infil · **[Wiki]**.

## 1. The three formulas

| Quantity | Formula | Meaning |
|---|---|---|
| Advantage | `adv = stun − (active − tIntoActive) − recovery` | + means the attacker acts first. `tIntoActive` = how far into the active window the hit landed (0 = first active frame) |
| Gap in a chain | `gap = minGap + hitTime(next) − (hitTime + blockstun)` | Time the defender is free between two blocked hits. ≤ 0 = true block string |
| Punishable | `−adv ≥ defenderFastestStartup + margin` | margin about 0.05 s for jitter (buffered punish) or about 0.5 s more for a reaction punish (section 4) |

A **meaty** (hitting late in the active window) adds `tIntoActive` to the advantage. That is the second meaning of meaty in the glossary [Glossary], and it's why long-active moves are dangerous on block.

## 2. Worked numbers with our starting values

### Single moves on block [Computed from [[Combat Balancing Numbers]]]

| Move | Startup / active / recovery | Blockstun | adv (first active frame) | adv (meaty, last active frame) | Punishable by a 0.18 s M1 + 0.05? |
|---|---|---|---|---|---|
| M1 fists | 0.18 / 0.05 / 0.15 | 0.20 | **0.00** | +0.05 | No (by design) |
| M1 sword | 0.22 / 0.06 / 0.20 | 0.22 | **−0.04** | +0.02 | No (by design) |
| M1 finisher | 0.30 / 0.08 / 0.45 | 0.30 | −0.23 | −0.15 | Barely (only if not meaty); pushback usually saves it |
| Heavy / crit (old row) | 0.45–0.60 / 0.10 / 0.45 | 0.35 | **−0.20** | **−0.10** | **No: fails the vault's own CI rule when meaty** |
| Heavy, fixed (recovery 0.55) | 0.50 / 0.10 / 0.55 | 0.35 | −0.30 | −0.20 | Yes non-meaty; meaty still borderline |
| Heavy, fixed (blockstun 0.25, recovery 0.55): **now the default** | 0.50 / 0.10 / 0.55 | 0.25 | −0.40 | −0.30 | **Yes in both cases** |
| Running attack | 0.30 / 0.10 / 0.50 | 0.30 | −0.30 | −0.20 | Yes non-meaty |

> [!warning] Fix in the CI test
> The punishability check in [[Combat Balancing Numbers]] used `blockstun − (active + recovery)`, which is the first-active-frame case only (changed 2026-11-05). Test the **meaty** case: `blockstun − recovery ≤ −(FastestM1Startup + 0.05)`.

### Blocked M1 strings [Computed from [[M1 Combo System]]]

| Chain | hitTime | minGap | Blockstun | Gap on block | vs defender fist M1 (0.18) | vs defender sword M1 (0.22) | vs parry (0 startup) |
|---|---|---|---|---|---|---|---|
| Fists (old mid values) | 0.18 | 0.34 | 0.20 | **0.14** | Trap by 0.04: **jitter band** | Trap by 0.08 | Parry wins on rhythm |
| Sword (old mid values) | 0.22 | 0.42 | 0.22 | **0.20** | Interrupted by 0.02: **jitter band** | Trap by 0.02: **jitter band** | Parry wins on rhythm |
| Sword, trap version | 0.22 | 0.32 (cancel) | 0.22 | 0.10 | Clear trap (0.08) | Clear trap | Parry still wins |
| Sword, gap version | 0.22 | 0.50 | 0.22 | 0.28 | Clear gap: defender's turn | Clear gap | — |

What this means:
- **Pick per chain step, on purpose.** Steps 1→2 as a clear trap (keeps pressure), step 3→4 as a clear gap (the defender gets a real turn before the finisher), or the reverse. A jitter-band step plays as random trades.
- **Parry beats every honest string**, because it has no startup. That's correct for a Deepwoken-style game; strings are about posture and making the parry a guess. Deepwoken adds **shaky block**: parrying right after being *hit* (not blocked) puts you in a blockless hitstun, so you can't parry out of a true combo [Wiki].
- **JJS goes the other way:** a blocked M1 has double endlag, so M1 pressure on block is weak by design and offence against blockers comes from unblockable downslams, side angles past the 170° block, grabs and guard-breaking skills [Wiki].

## 3. Tick throws and guard-break pressure

Timeline after a **blocked sword M1** (t = 0 at swing start):

| t (s) | Event |
|---|---|
| 0.22 | M1 contacts the block; blockstun 0.22 starts |
| 0.44 | Defender's blockstun ends; `GrabImmuneUntil = 0.44 + 0.10–0.15` = 0.54–0.59 |
| 0.48 | Attacker's recovery ends (−0.04 s) |
| 0.68 | A 0.20 s grab pressed at 0.48 becomes active: **after immunity, so it connects** if the defender is still blocking |
| 0.62 | A defender fist M1 mashed at 0.44 hits first: **strike beats grab** |
| 0.44–0.74 | A defender roll (0.3 s i-frames) pressed at 0.44 covers the grab |

- **Earliest legal tick throw** = blockstun end + immunity. If the attacker can cancel M1 recovery straight into the grab, it lands inside immunity and whiffs or bounces. That is the point of immunity: it forces a 0.10–0.15 s **gap** that mashing can exploit ([[Grab Escapes Techs and Edge Cases]]).
- **The grab is never reactable** at these startups (needs ~0.46 s at 150 ms, section 4). The defence is a layer-1 read (mash, roll) or the **tech after attach**.
- **Tech window floor:** the victim needs `d + R` after the server attach if the attach reaches them by a **direct reliable remote** (no character-replication buffer). At 150 ms that's 0.40 s, inside the vault's 0.3–0.45 s range. Sent through character replication instead, it's about 0.50 s, which is too long [Computed].
- **Guard-break crit as the "throw" for block:** 0.45–0.60 s startup. Reactable (parry or roll) at ≤ 150 ms ping (floor 0.46 s), a read at 250 ms for anything under 0.56 s. Deepwoken telegraphs crits with a glyph ([[Deepwoken Parry Feint and Posture Numbers]]). For Honor makes guard breaks bounce off most attack frames: only part of the startup and the recovery are vulnerable, and a bounced guard break leaves the user stuck for about 1 s [Wiki]. That stops "guard break through a string" and is worth copying: **grabs can't connect on a target in its own active frames**.

## 4. Latency floors [Computed]

Symmetric ping (`a = d`), interpolation buffer `I = 0.10 s`, human reaction `R = 0.25 s`, ping grace `clamp(0.05 + d/2, 0.05, 0.10)`, attacker lead `L = min(a/2, 0.06)`.

| Ping | Parry or roll **on sight** (min startup) | **Whiff punish on reaction** (min recovery, punish startup 0.18) | Grab tech, attach by remote | Grab tech, attach by replication |
|---|---|---|---|---|
| 50 ms | 0.35 s | 0.58 s | 0.30 s | 0.40 s |
| 100 ms | 0.40 s | 0.63 s | 0.35 s | 0.45 s |
| 150 ms | 0.46 s | 0.68 s | 0.40 s | 0.50 s |
| 250 ms | 0.56 s | 0.78 s | 0.50 s | 0.60 s |

Formulas: on-sight = `R + d + I + L − grace` ([[Ping and Parry Fairness]]); whiff punish = `d + I + R + S`; tech = `d + R (+ I)`.

> [!note] Resolved 2026-11-05: the a/2 was double-counted
> This note asked whether the `a/2` in [[Ping and Parry Fairness]] was real. In this vault the server starts the move when the request arrives and times the hit from that moment on its own clock ([[Server Validation and Lag Compensation]]), and the defender sees the windup relative to that same moment, so the attacker's one-way is spent before the server clock starts and only the capped lead `L` remains. The formulas above now drop it (the old conservative column was 0.03–0.12 s higher: 0.38 / 0.45 / 0.54 / 0.68 s on sight, 0.60 / 0.68 / 0.75 / 0.91 s whiff punish). A two-client test ([[Reproducing Combat Desyncs]]) should still confirm `I`.

### Commitment vs reaction

| Defender action | Arrives at the server | Effect of ping |
|---|---|---|
| Buffered or mashed during stun (one-slot client buffer + server bank) | Before stun ends; fires on the first legal server frame | **None** beyond jitter |
| Pressed when stun ends *on screen* | `d` after the server's stun end (sees it `d/2` late, input takes `d/2`) | Loses `d` seconds; a 150 ms player turns a 0.18 s M1 into effectively 0.33 s |
| Reaction to the attacker's next move | `d + I + R` after it starts on the server | Section 4 floors |

So **on Roblox the defender's "turn" after a minus move is only usable with a pre-committed (buffered) input**, unless the minus is huge. Teach buffering (the 0.10–0.20 s M1 buffer in [[Input Buffering Cancels and Feints]]) and keep parry unbuffered, so a parry stays a timing read rather than a mash.

## 5. Pressure design rules

1. **Strings are posture, not damage.** Blocked M1s add posture (10–15 per hit); the guard break at max is the payoff ([[Block Parry and Posture]]). Each string step is either a trap or a gap, stated in the move sheet.
2. **The attacker must be able to stop.** After a string the attacker should be about even (−0.05 to 0), so the next exchange is a fresh RPS round, not an automatic loss for either side.
3. **One plus situation per string.** The 4th-hit shove (TSB, Deepwoken flourish) creates space. An uppercut on block in Deepwoken has reduced endlag, enough to hit before the defender retaliates [Wiki]. That's a designed plus point. Keep one, telegraphed.
4. **Grab immunity forces a gap; feint cooldown limits fake gaps.** Together they cap how long one player can keep the turn.
5. **Counter-hit rewards frame traps.** Add hitstun or posture when a hit lands on a target in startup (counter hit) or recovery (punish counter: SF6 gives +20% damage and +4 frames of hitstun [Glossary]). Show it with a distinct spark.
6. **Measure, don't assume.** Use the frame-advantage readout on [[Training Dummies for Combat Testing]] (Mash and Block modes) at 0, 100 and 250 ms.

## 6. Gap classifier (strict Luau, UNTESTED)

```lua
--!strict
-- ReplicatedStorage/Combat/FrameMath.luau  (UNTESTED sketch; pure, runs under Lune)
export type Step = { hitTime: number, minGap: number, active: number, recovery: number, blockstun: number }

local JITTER = 0.06       -- s; inside this band the outcome is decided by the network
local PUNISH_MARGIN = 0.05

local FrameMath = {}

function FrameMath.advantage(s: Step, tIntoActive: number): number
	return s.blockstun - (s.active - tIntoActive) - s.recovery
end

-- Classify the gap between step a and step b of a chain against the fastest defender option.
function FrameMath.classifyGap(a: Step, b: Step, fastestStartup: number): ("Trap" | "Gap" | "JitterBand", number)
	local gap = a.minGap + b.hitTime - (a.hitTime + a.blockstun)
	local diff = fastestStartup - gap -- > 0 means the trap wins
	if diff >= JITTER then return "Trap", gap end
	if diff <= -JITTER then return "Gap", gap end
	return "JitterBand", gap
end

-- Worst case for the attacker is the meaty case (contact on the last active frame).
function FrameMath.isPunishable(s: Step, fastestStartup: number): boolean
	local worst = FrameMath.advantage(s, s.active)
	return -worst >= fastestStartup + PUNISH_MARGIN
end

return FrameMath
```

Call `classifyGap` for every chain step in [[Validating Move Data at Startup]] and fail on `JitterBand` unless the step is tagged `allowJitter = true`.

## Common mistakes

- Checking punishability only on the first active frame; meaty heavies end up safe.
- Chain steps in the jitter band, so trades feel random and players blame lag.
- Grabs that can connect during blockstun or right on its last frame (no immunity), giving unescapable tick-throw loops.
- Sending the grab attach to the victim through character replication only, so the tech window is too short.
- Designing "punish on reaction" moves with M1-sized recovery (0.15–0.2 s); at real ping only pre-emptive punishes work.
- Reading the defender's turn from their screen instead of server deadlines.

## Checklist

- [ ] Every chain step classified Trap or Gap (not JitterBand) against the fastest defender option.
- [ ] Heavies punishable in the meaty case: `blockstun − recovery ≤ −(fastest M1 + 0.05)`.
- [ ] `GrabImmuneUntil = StunUntil + 0.10–0.15`; grabs bounce off targets in their own active frames.
- [ ] Grab attach sent to the victim by reliable remote; tech window ≥ RTT + 0.25 s at the target ping.
- [ ] Counter-hit and punish-counter bonuses with distinct VFX.
- [ ] Frame-advantage readouts tested at 0, 100 and 250 ms with Mash and Block dummies.

## Sources

- [Infil: The Fighting Game Glossary](https://glossary.infil.net/) (Frame Advantage, Plus, Gap, Frame Trap, Block String, Meaty, Tick Throw, Counter Hit, Punish Counter)
- [Dustloop: Using Frame Data](https://dustloop.com/w/Using_Frame_Data) and [Critical Points: Understanding Framedata](https://critpoints.net/2016/11/29/understanding-framedata-combos-traps-and-turns/) (as cited in [[Combat Balancing Numbers]])
- [Deepwoken wiki: Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (block acts first, shaky block, uppercut on block) via MediaWiki API
- [JJS wiki: Template:CombatTabs](https://jujutsu-shenanigans.fandom.com/wiki/Template:CombatTabs) (M1 startup 0.16–0.23 s, 0.75 s stun, blocked M1 double endlag, downslam unblockable) via MediaWiki API
- [For Honor wiki: Guard Break](https://forhonor.fandom.com/wiki/Guard_Break) (400/300 ms GB, 800 ms follow-up stun, 300 ms counter window, GB invulnerability during most attack frames, ~1 s bounce recovery) via MediaWiki API
- Vault formulas: [[Ping and Parry Fairness]], [[Network Feel and Latency Budgets]]

Related: [[Offense Theory for 3D Melee]] · [[Stun Hitstun and Knockback]] · [[Combat Balancing Numbers]] · [[M1 Combo System]] · [[Grab Escapes Techs and Edge Cases]] · [[Combat Systems MOC]]
