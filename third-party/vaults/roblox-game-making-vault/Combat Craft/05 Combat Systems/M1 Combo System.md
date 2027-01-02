---
tags: [combat, m1, combo, melee, battlegrounds, luau]
source_confidence: medium
updated: 2026-11-05
---
# M1 Combo System

> [!tldr]
> - An M1 chain is 4–5 light hits. Each step has its own animation, hit time, hitbox and stun. The **last hit is a finisher**: knockback, launch or guard pressure, with longer endlag.
> - Track `comboStep` and `lastM1Time` **on the server**. The step resets after a **reset window** (about 1.0–1.5 s without a press) or when the chain finishes (a finisher cooldown of about 0.8–1.2 s).
> - Pace with a **minimum gap per step** enforced on the server as a bank, not a hard refusal, so lag bursts aren't eaten. Buffer one early press on the client for 0.1–0.2 s.
> - Hitstun per hit must be **longer than the gap to the next hit** or the combo isn't real, **after ×0.93 decay per landed hit already in the combo, starter included**: size every chain to survive one starter hit. It must still be short enough that whiffing gives the victim a turn.
> - Variants: running attack (M1 while sprinting), uppercut/launcher (modifier + M1, starts air combos), aerial M1 (slam), a down-slam finisher, and a feint (M2 during startup).

Revised 2026-11-05: minGap per step changed (fists 0.30 / 0.34 into the finisher, swords 0.32 / 0.40), blockstun added with a trap-or-gap rule for blocked strings, and hitstun raised (0.65 / 0.68 s on the hit before the finisher) so the longer finisher link still combos; the old 0.14 s and 0.20 s blocked gaps sat in the jitter band found by [[Frame Advantage and Pressure in Roblox Combat]].
Revised 2026-11-05: added a dagger / greatsword / scythe table (blockstun 0.15 / 0.35 / 0.24, links clearly a trap or a gap), because these classes had no blockstun data and their links could not be checked against the jitter band from [[Frame Advantage and Pressure in Roblox Combat]].
Revised 2026-11-05: sword M1 damage 5–8 → **2.5 / 2.5 / 3, finisher 4.5** (10.8 % scaled), from the per-class string budget in [[Combat Balancing Numbers]] (conflict 13 in [[Weapon Movesets - Full Data]]).
Revised 2026-11-05: **hitstun re-tuned for decay counted from the starter**: every landed hit counts and every chain stays a true combo after one starter hit ([[Stun Hitstun and Knockback]]). Per-link hitstun now rises down the string (fists 0.45 / 0.48 / 0.71, sword 0.50 / 0.50 / 0.74, dagger 0.41 / 0.42 / 0.45 / 0.69, greatsword 0.82 / 0.88 / 1.07, scythe 0.66 / 0.71 / 0.95, spear 0.61 / 0.65 / 0.86); startup, gaps and blockstun are unchanged. Fist damage 2.5 / 2.5 / 3, finisher 4 ([[Combat Balancing Numbers]]). Fixes inconsistency 2 in [[Kit Showcase]].
Revised 2026-11-05: added a spear row (blockstun 0.20 s, minGap 0.45 / 0.50 s, both blocked gaps clear gaps) and confirmed the 0.18 s fastest M1 against the weapon frame columns, which now start at 11 f ([[Combat Balancing Numbers]]).

## Anatomy of one M1 step

| Field | Typical (fists) | Typical (sword) | Meaning |
|---|---|---|---|
| `anim` | M1_1..M1_4 | | Action priority, not looped |
| `hitTime` | 0.18–0.22 s | 0.20–0.25 s | From the `Hit` marker ([[Combat Animation Timing]]) |
| `minGap` | 0.30 s (links 1–3), 0.34 s into the finisher | 0.32 s (links 1–3), 0.40 s into the finisher | Earliest next step; trap links cancel recovery |
| `hitstun` | **0.45 / 0.48 / 0.71 s** (links 1 / 2 / 3, the last before the finisher) | **0.50 / 0.50 / 0.74 s** | Must exceed `minGap - hitTime + nextHitTime` + margin after ×0.93 per hit already in the combo, **with one starter hit counted** (link *n* uses ×0.93^n; [[Stun Hitstun and Knockback]]) |
| `blockstun` | 0.20 s | 0.22 s | Sets the gap on block (below) |
| `damage` | **2.5 / 2.5 / 3, finisher 4** (12 raw, 10.4 % scaled) | **2.5 / 2.5 / 3, finisher 4.5** (12.5 raw, 10.8 % scaled) | Before scaling; full string 8–12 % HP, greatsword 11–14 % (per-class table in [[Combat Balancing Numbers]]) |
| `postureDmg` | 8–12 | 10–15 | Against block |
| `knockback` | small push (2–4 studs) | | Keeps spacing stable |
| `finisher` | step 4 or 5 | | Bigger knockback, ragdoll or launch, longer endlag |

The LihFolk reference project measured these for a sword chain: hits at 0.20 / 0.20 / 0.217 / 0.367 s (the last is a lunge finisher), later reworked to swing lengths of 0.42 / 0.42 / 0.47 / 0.62 s with hits at 0.20 / 0.20 / 0.23 / 0.30, and a minimum gap of 0.42 s between links.

### The "true combo" rule
For hit *n* to combo into hit *n+1*, the victim's hitstun after hit *n* must last until hit *n+1*'s hitbox lands:

`hitstun[n] ≥ (minGap[n] − hitTime[n]) + hitTime[n+1] + latencyMargin`

Use a latency margin of about 0.08–0.12 s. The victim's stun is applied on the server and the next hit is decided on the server too, but the attacker sees it late. If you skip this margin, combos drop at high ping and the victim can block out of them.

`hitstun[n]` here is the **decayed** value: `base × 0.93^(hits already in the combo)`. Size chains for one starter hit before M1 1 (link *n* then uses ×0.93^n), because the starter → M1 route is the common one and decay counts it. Example, fists: link 2 needs 0.40 s, and 0.48 × 0.93² = 0.415 passes where the old 0.45 (0.389) dropped. The framework validator checks every chain this way ([[Starter Combat Framework]]).

### The blocked-string rule: trap or gap
On block the defender is free for `gap = minGap[n] + hitTime[n+1] − (hitTime[n] + blockstun[n])`. Against the fastest defender option (a 0.18 s fist M1), make every step **clearly a trap** (`gap ≤ 0.12 s`) or **clearly a gap** (`gap ≥ 0.24 s`). Inside ±0.06 s of 0.18 the result is decided by network jitter and trades feel random ([[Frame Advantage and Pressure in Roblox Combat]]).

| Step | Fists gap on block | Sword gap on block | Verdict |
|---|---|---|---|
| 1→2, 2→3 | 0.30 − 0.20 = **0.10** | 0.32 − 0.22 = **0.10** | Trap by 0.08: mashing loses, parry or block is the answer |
| 3→finisher (hit at 0.30) | 0.34 + 0.30 − 0.18 − 0.20 = **0.26** | 0.40 + 0.30 − 0.22 − 0.22 = **0.26** | Gap by 0.08: the defender gets a real turn before the finisher |

**Other weapon classes** (same rule; full rows in [[Combat Balancing Numbers]]):

| Class (chain) | hitTime links / finisher | minGap links / into finisher | Blockstun | Gap on block | Verdict | Hitstun per link (true combo after one starter) |
|---|---|---|---|---|---|---|
| Dagger (5 hits) | 0.18 / 0.20 | 0.25 / 0.38 | 0.15 | 0.10 links, 0.25 into the finisher | Trap by 0.08, then gap by 0.07 | 0.41 / 0.42 / 0.45 / 0.69 |
| Greatsword (4 hits) | 0.30 / 0.40 | 0.65 / 0.65 | 0.35 | 0.30 links, 0.40 into the finisher | Gap on every link | 0.82 / 0.88 / 1.07 |
| Scythe (4 hits) | 0.23 / 0.33 | 0.50 / 0.55 | 0.24 | 0.26 links, 0.41 into the finisher | Gap on every link | 0.66 / 0.71 / 0.95 |
| Spear (4 hits) | 0.20 / 0.28 | 0.45 / 0.50 | 0.20 | 0.25 links, 0.38 into the finisher | Gap on every link (by 0.07, then 0.20) | 0.61 / 0.65 / 0.86 |

The 0.18 s fastest defender M1 is the dagger and fists hit time. It matches the 11 f hit frame (0.183 s) at the bottom of the startup columns in [[Weapon Classes Overview]], so no class hits faster than the threshold these verdicts use.

The old mid values (fists minGap 0.34, sword 0.42 on every link) left blocked gaps of 0.14 and 0.20 s, both in the jitter band. The reference project's 0.42 s link gap is fine as a measured animation length, but on block it needs either a cancel at 0.32 s or a deliberate gap of 0.46 s or more.

## Server combo tracker (untested)

```lua
--!strict
-- ServerScriptService/Combat/M1Tracker.luau  (UNTESTED sketch)
local Workspace = game:GetService("Workspace")

export type M1Def = { hitTime: number, minGap: number, hitstun: number, damage: number, finisher: boolean }

local RESET_AFTER = 1.2   -- s without an M1 -> back to step 1
local FINISH_CD = 1.0     -- s cooldown after the last step
local BANK_MAX = 0.25     -- s of "early" allowance carried over (absorbs bunched packets)

type Track = { step: number, last: number, nextAllowed: number, lockUntil: number }
local tracks: { [Model]: Track } = {}

local M1Tracker = {}

function M1Tracker.tryStep(character: Model, chain: { M1Def }): (number?, M1Def?)
	local now = Workspace:GetServerTimeNow()
	local tr = tracks[character]
	if not tr then
		tr = { step = 0, last = -math.huge, nextAllowed = 0, lockUntil = 0 }
		tracks[character] = tr
	end
	if now < tr.lockUntil then return nil, nil end
	if now - tr.last > RESET_AFTER then tr.step = 0 end
	-- bank pacing: allow arriving up to BANK_MAX early, then push the schedule instead of refusing
	if now < tr.nextAllowed - BANK_MAX then return nil, nil end
	local startAt = math.max(now, tr.nextAllowed)
	tr.step = tr.step % #chain + 1
	local def = chain[tr.step]
	tr.last = now
	tr.nextAllowed = startAt + def.minGap
	if def.finisher then
		tr.lockUntil = startAt + def.minGap + FINISH_CD
		tr.step = 0
	end
	return tr.step, def
end

function M1Tracker.reset(character: Model)
	tracks[character] = nil -- on stun, death, feint-to-reset, etc.
end

return M1Tracker
```

The server owns the step number. The client also tracks a step for animation choice and sends `seq` so mismatches can be logged. When they disagree, the server's step wins. It replies with the step it used, and the client corrects on the next press.

## Combo variants

| Variant | Input (common) | Behaviour |
|---|---|---|
| Running attack | M1 while sprinting | Lunge with longer startup, breaks the sprint; Deepwoken has one per weapon |
| Uppercut / launcher | Modifier + M1 (Deepwoken: Ctrl+M1) or final M1 while holding Space | Launches the victim; leads into [[Combo Scaling Resets and Air Combos]] |
| Down-slam | Final M1 in the air | Spikes the target; knockdown with get-up invulnerability |
| Heavy / critical | R / M2 hold | Long startup, guard-breaking or high posture damage, often feintable ([[Block Parry and Posture]]) |
| Feint | M2 during startup | Cancels the swing before the hit frame ([[Input Buffering Cancels and Feints]]) |
| Combo extender | Skill during M1 recovery | A hit-confirm cancel: only on hit, never on whiff |

## Hit-confirm vs blind chains
- **Blind chain:** the whole M1 string plays whether it hits or not. Simple, and whiffs are punishable. This is the Deepwoken style, where each swing is a commitment.
- **Hit-confirm:** only on hit can step *n* cancel into a skill or a special finisher. This is the battlegrounds style, where it adds skill expression.
- Both: on whiff, add extra endlag (+0.1–0.2 s) so missing is punished.

## Common mistakes
- Combo step stored only on the client. Exploiters send step 4 (the finisher) every time.
- Hard cooldown checks that eat honest inputs after a lag spike. Use the bank.
- Hitstun shorter than the next hit's arrival, so "combos" are blockable mid-string at real ping.
- Blocked gaps within 0.06 s of the fastest defender startup, so mash-versus-string is a coin flip decided by jitter.
- Hitstun so long that a whiffed M1 still leaves the victim stuck. This is the infinite-stun complaint.
- Fading the next swing over the still-playing previous one, so two swings blur. Stop the old track fast (about 0.06 s) and start the new one from the link pose.
- One shared debounce for M1 and everything else.

## Checklist
- [ ] Chain data per weapon class: hitTime, minGap, hitstun, damage, posture, knockback, finisher.
- [ ] True-combo inequality checked in a test for every chain, including the latency margin.
- [ ] Every blocked step classified Trap (gap ≤ fastest startup − 0.06) or Gap (≥ fastest startup + 0.06), never in between.
- [ ] Server step tracker with reset window and finisher lock.
- [ ] Client one-press buffer; client step corrected by server.
- [ ] Whiff endlag > hit endlag.
- [ ] Finisher creates spacing (knockback or ragdoll) so the loop can't restart at once.

## Sources
- LihFolk V2: Combat Combo Systems, Hitboxes and Hit Detection, Melee Combat System End to End
- [YouTube: Ludius - How To Make an M1 System](https://www.youtube.com/watch?v=8sdPq9mDLfE) (client-side combo counter; good for animation, not for authority)
- [YouTube: ArTheDev - The Combat System Tutorial Everyone's Been Waiting For](https://www.youtube.com/watch?v=Pi8rQ9gGTKE) (combo reset 1.5 s, server hitboxes)
- [DevForum: Simple M1 Combat System](https://devforum.roblox.com/t/simple-m1-combat-system/2560101)
- [Critical Points: Understanding Framedata](https://critpoints.net/2016/11/29/understanding-framedata-combos-traps-and-turns/)
- [Deepwoken Wiki: Controls](https://deepwoken.fandom.com/wiki/Controls)

Related: [[Combat State Machine]] · [[Stun Hitstun and Knockback]] · [[Hit-Stop and Impact Frames]] · [[Combat Systems MOC]]
