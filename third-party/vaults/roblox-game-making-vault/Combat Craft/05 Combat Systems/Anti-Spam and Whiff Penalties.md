---
tags: [combat, parry, anti-spam, whiff, cooldown, stamina, design, comparison]
source_confidence: medium (penalty values from the comparison note's sources, labelled there; the break-even arithmetic is computed; the Luau sketch is untested)
updated: 2026-11-05
---
# Anti-Spam and Whiff Penalties

> [!tldr]
> - There are five ways to stop parry spam, and games combine them: **recovery** (you're stuck in the parry animation), **lockout or cooldown** (you can't parry again), **shrinking window** (each press gets worse), **resource cost** (stamina, gauge), and **vulnerability** (a missed parry eats extra damage or a stun).
> - Real numbers: Smash 11 f (183 ms) recovery · SF3 23 f (383 ms) lockout · Elden Ring buckler 12 f @30 (400 ms) recovery · SF6 33 f (550 ms) recovery + 0.5 bar · Mordhau ~950 ms window + recovery · **Deepwoken 1.2 s cooldown** · Combat Warriors ~1.5 s self-stun + ~3 s recharge · Blade Ball 2 s · Rogue Lineage 3 s lockout.
> - **The bigger the window, the bigger the whiff penalty.** Roblox games with 0.5 s windows (Blade Ball, Combat Warriors) charge 1.5–3 s per miss. Games with 0.1–0.2 s windows charge 0.2–0.75 s.
> - **Refund on success** turns a harsh penalty into a skill test: Deepwoken resets its cooldown, Sekiro clears its shrink, SF6 returns the gauge, Combat Warriors recharges in ~1 s.
> - **Sekiro's shrinking window is the most forgiving anti-spam:** one honest miss costs nothing; mashing drops the window from 12 f to 4 f and then 0 f; 30 f (0.5 s) of rest clears it.
> - **Break-even rule:** spamming is bad when `window ÷ (window + whiff cost)` is below how often a blind press would be right. Keep that ratio around **0.25–0.35** unless there's a refund.

## 1. Penalty table

| Game | Window | Whiff penalty type | Whiff cost | Refund on success | Ratio window ÷ (window + cost) | Conf. |
|---|---|---|---|---|---|---|
| Smash Ultimate parry | 83 ms (5 f) | Recovery | 11 f shield drop (183 ms); one parry per release | — | 0.31 | H |
| GG Strive Instant Block | 33 ms | None (it's a block) | 0 | — | n/a | M |
| Garou Just Defend | ~117 ms | None (it's a block) | 0 | — | n/a | M |
| SF3 ground parry | 167 ms (10 f) | Lockout; holding shrinks it to 6 f | 23 f (383 ms) | Parrier gets 16 f free | 0.30 | M |
| Elden Ring buckler | 200 ms (6 f @30) | Recovery + startup | 3 f startup + 12 f recovery = 500 ms | — | 0.29 | M |
| Golden Parry (after 1.12) | 100 ms | Recovery | 4–5 f + 16 f ≈ 700 ms | — | 0.13 (it's a "big read" tool) | M |
| SF6 Drive Parry (S2) | 200 ms (12 f) | Recovery + gauge | 33 f (550 ms) + 0.5 bar, punishable | Gauge returned | 0.27 | M |
| Sekiro deflect | ~200 ms | **Shrinking window** | 12 f → 4 f → 0 f with repeated presses | Cleared on success, or 30 f idle | 1.0 for one honest press; → 0 when mashed | M |
| For Honor parry | ~200 ms | Recovery + exposure | Parry animation ~800 ms; early parry always opens you up | Guaranteed punish | ~0.2 | M |
| Mordhau parry | ~333 ms | Recovery + stamina | Recovery ~617 ms (950 total), +25 ms twice "to reduce double parries"; low stamina = disarm | Riposte | 0.35 | M–H |
| Absolver parry | 5 f | Lockout (mostly can't parry again) + stamina 15 | Unpublished frames | Stamina +30 | — | H/L |
| Deepwoken parry | ~0.2 s (inferred) | Cooldown | 1.2 s | **Cooldown reset + 0.45 s auto-parry** | 0.14 (ok because of the reset) | M |
| Arcane Odyssey parry | 0.25 s | **Shrinking window** | Unpublished | Energy back | — | L–M |
| Combat Warriors parry | ~0.5 s | Self-stun + recharge | ~1.5 s stun, ~3 s recharge | Recharge ~1 s | 0.14 (vs recharge) | M |
| Blade Ball parry | 0.5 s | Cooldown | 2 s | Implicit (ball leaves you) | 0.2 | M |
| Rogue Lineage perfect block | "exact moment" | Lockout from **raise**, not release | 3 s | — | — | M |
| Chivalry 2 block | held | Stamina drain while held | Drain + ⅓ base damage per blocked hit | Riposte | n/a | M |

Ratios are derived. "Cost" is the time you can't parry again after a miss.

## 2. The five levers compared

| Lever | Strength | Weakness | Best for |
|---|---|---|---|
| Recovery (stuck in animation) | Readable, punishable by the opponent | Hurts honest misses as much as spam | Duel games with clear turns (Souls, SF6) |
| Lockout / cooldown | Simple, server-cheap, ping-neutral | Feels bad without a refund; invisible unless shown in the HUD | Roblox PvP (Deepwoken, Blade Ball) |
| Shrinking window | Forgives one miss, kills mashing | Invisible unless taught; needs a decay timer | Games with many fast strings (Sekiro) |
| Resource cost | Ties defense to the economy (stamina, gauge) | Double-dips if stamina also gates attacks | Games with a meter already (SF6, Mordhau, Absolver) |
| Vulnerability (self-stun, extra damage) | Strong deterrent | Brutal at high ping, where misses are often not the player's fault | Large-window casual games (Combat Warriors) |

## 3. Break-even arithmetic

Assume an attacker swings about once every `T` seconds on average and a blind press catches a hit with probability about `W ÷ T` (window over the interval). A spammer can press once per `W + C` (C = whiff cost). They are covered a fraction `W ÷ (W + C)` of the time. [Computed]

- Deepwoken without the reset: 0.2 ÷ 1.4 = 14% coverage. Spam loses badly.
- A 0.5 s window with a 0.5 s cooldown: 50% coverage. Spam wins against anyone who strings attacks. **That's why Blade Ball and Combat Warriors charge 2–3 s.**
- A 0.25 s window (0.2 + 0.05 grace) with a 1.0 s cooldown: 20%. Spam is weak; reading pays.

With a success refund, an honest parrier pays the cost only on misses, so the cost can be higher than in a game without one.

## 4. Sketch: cooldown + shrink + refund (UNTESTED)

```lua
--!strict
-- ServerScriptService/Combat/ParrySpam.luau  (UNTESTED sketch; plug into Guard.pressParry)
local Workspace = game:GetService("Workspace")

local BASE_WINDOW = 0.20
local MIN_WINDOW = 0.07      -- Sekiro-like floor (4 f ~ 0.067 s); 0 would allow full lockout
local SHRINK_PER_PRESS = 0.05
local SHRINK_DECAY = 0.5     -- s of no presses that clears the shrink (Sekiro: 30 f)
local WHIFF_COOLDOWN = 1.0

type S = { lastPress: number, shrink: number, readyAt: number }
local state: { [Model]: S } = {}

local M = {}

function M.press(char: Model): number? -- returns the window to use, or nil if on cooldown
	local now = Workspace:GetServerTimeNow()
	local s = state[char] or { lastPress = -math.huge, shrink = 0, readyAt = 0 }
	state[char] = s
	if now < s.readyAt then return nil end
	if now - s.lastPress > SHRINK_DECAY then s.shrink = 0 end
	local window = math.max(MIN_WINDOW, BASE_WINDOW - s.shrink)
	s.shrink += SHRINK_PER_PRESS
	s.lastPress = now
	s.readyAt = now + WHIFF_COOLDOWN
	return window
end

function M.onSuccess(char: Model)
	local s = state[char]
	if s then s.shrink = 0; s.readyAt = Workspace:GetServerTimeNow() end -- full refund
end

return M
```

Pick **either** a long cooldown **or** a shrinking window as the main lever; stacking both at full strength punishes honest play twice. A shrinking window with a short (0.4–0.6 s) cooldown is a good middle ground.

## Common mistakes
- A big window copied from a Roblox hit with the whiff penalty left out.
- Cooldown with no HUD cue. Deepwoken shows feint and parry cooldown icons; players need to know why the parry didn't come out.
- Lockout counted from release instead of press (or, like Rogue Lineage, from raising the block). Pick on purpose and document it; counting from the raise is what makes baiting work.
- Vulnerability penalties (self-stun) at high ping, where many misses come from latency, not greed.
- No refund on success, so multi-hit strings can't be parried.
- Penalising whiffed parries but not whiffed feints; the attacker then spams instead.

## Checklist
- [ ] One main anti-spam lever chosen; others light.
- [ ] `window ÷ (window + cost)` written down; 0.25–0.35 without a refund, lower with one.
- [ ] Success refunds the cooldown/shrink.
- [ ] Cooldown visible in the HUD and in the animation.
- [ ] Whiff cost measured at 150–250 ms ping: misses caused by latency shouldn't be punished like greed.
- [ ] Telemetry: parry presses per minute, success rate, and presses within 0.3 s of a previous press.

## Sources
- See the source list in [[Parry Systems Across Games - Numbers]] (Sekiro Fextralife, Elden Ring wiki.gg, EventHubs SF6, SuperCombo SF3, SmashWiki, Mordhau patch notes 14/16/22, Absolver patch notes, Deepwoken patch notes, Blade Ball / Combat Warriors / Arcane Odyssey / Rogue Lineage Fandom wikis).

Related: [[Parry Systems Across Games - Numbers]] · [[Feint and Mix-up Design Across Games]] · [[Choosing Parry and Feint Values for Roblox]] · [[Cooldowns Stamina and Resources]] · [[Block Parry and Posture]] · [[Combat Systems MOC]]
