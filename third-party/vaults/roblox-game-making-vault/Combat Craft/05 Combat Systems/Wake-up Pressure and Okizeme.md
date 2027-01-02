---
tags: [combat, okizeme, oki, wake-up, meaty, knockdown, get-up, i-frames, latency, deepwoken, tsb, jjs, design]
source_confidence: medium-low (fighting-game terms paraphrased from Infil's glossary; JJS wake-up rules from its wiki via MediaWiki API; Deepwoken knockdown and Vent from its wiki; TSB wake-up claims are community or guide-level, unverified; timing arithmetic computed from the vault's rule-of-thumb get-up values)
updated: 2026-11-05
---
# Wake-up Pressure and Okizeme

> [!tldr]
> - **Okizeme (oki)** is offence on a rising opponent. The defender's options are limited, so the attacker can meaty, mix up, or bait a desperate reversal by just blocking [Glossary]. It's fair only when rise timings are **fixed** and the riser has a **menu** (normal rise, roll, delayed rise; [[Knockdown Get-up and Wake-up Options]]).
> - **On Roblox, wake-up is pure commitment for the defender.** The riser sees the attacker's meaty startup 0.15–0.25 s late, so every wake-up choice is a read made during the down time. **Buffer wake-up choices through the whole knockdown** and apply them on the rise frame.
> - **The attacker times the meaty from their own knockdown hit**, a fixed offset in server time, so only jitter varies. A meaty needs **≥ 0.10 s of active time** to cover jitter reliably. Our M1 (0.05–0.06 s active) is a poor meaty; give each kit one long-active ground move (0.12–0.20 s).
> - **Meaty grab beats wake-up block and wake-up parry; meaty strike beats mash; waiting beats reversals; delay beats early parries; rolls beat everything but cost a guess in 3D.** Limit rolls to 3–4 fixed directions and distances so they can be covered with a wide arc.
> - **Stop oki loops**: get-up i-frames with a visible end cue, grab immunity on rise, one OTG per combo, and an **escape refund**. JJS refills 20% of the victim's evasive bar when they're hit by an uppercut or neutral M1 on wake-up, and grants about 0.5 s of melee-stun immunity after rising [Wiki].

Revised 2026-11-05: riser's delay restated from the server's clock as `d + I` (same 0.15–0.25 s), matching the receive-time model now in [[Ping and Parry Fairness]] (raised by [[Frame Advantage and Pressure in Roblox Combat]]).

Wake-up options and get-up animation: [[Knockdown Get-up and Wake-up Options]]. Theory: [[Offense Theory for 3D Melee]]. Frame maths: [[Frame Advantage and Pressure in Roblox Combat]]. Labels: **[Glossary]** Infil · **[Wiki]** · **[Guide]** · **[Community]** unverified · **[Computed]** · **[Rule of thumb]**.

## 1. Vocabulary

| Term | Meaning (paraphrased) | Our translation |
|---|---|---|
| **Okizeme / oki** | Attacking a rising opponent with meaties, cross-ups, or by baiting their reversal [Glossary] | The attacker's plan for the moment get-up i-frames end |
| **Meaty** | An attack whose active frames are already out when the opponent can first act, so they must block or use an invincible move; also hitting late in the active window for more advantage [Glossary] | A hit landing on the first server tick after `IFrameUntil` |
| **Safe jump** | A jump attack timed so that if the riser uses an invincible reversal, you land in time to block; an option select [Glossary] | A **safe meaty**: a short-recovery meaty whose attacker is back in time to parry or block the riser's answer |
| **Frame kill** | Whiffing something on purpose to time the next attack [Glossary] | Dash or step to burn time so the meaty lands at the i-frame end |
| **Reversal** | An attack on the first possible frame after knockdown or stun, usually invincible [Glossary] | Wake-up **parry**, roll, evasive / ragdoll cancel, Vent. No invincible rise attack (rule in [[Knockdown Get-up and Wake-up Options]]) |
| **Bait / respect** | Do nothing and block to make their reversal whiff; or back off because you expect it [Glossary] | Hold block or wait at the edge while a counter stance or evasive whiffs |
| **Throw loop** | Throw, then reach them on wake-up for another strike/throw guess [Glossary] | Grab → knockdown → meaty grab. Must be broken by post-grab immunity (1–3 s) |

## 2. Timing on the server [Computed]

Get-up values from [[Knockdown Get-up and Wake-up Options]]: down 0.8–1.2 s, rise 0.35–0.5 s, i-frames for the whole rise plus 0.15–0.3 s.

Example, normal rise from a hard knockdown at server time `K`:

| Event | Server time |
|---|---|
| Knockdown lands | K |
| Rise starts | K + 1.0 |
| Rise ends | K + 1.4 |
| `IFrameUntil` (rise + 0.2) | **K + 1.6** |
| Sword M1 (0.22 s startup) must be **pressed** for a meaty | K + 1.6 − 0.22 − a/2 on the attacker's synced clock |

Sources of timing error for the attacker:

| Source | Size | Controllable? |
|---|---|---|
| Attacker one-way `a/2` | 0.025–0.125 s | Constant per player, learned like any timing |
| Network jitter on the attacker's input | ±0.02–0.05 s typical | No |
| Rise length variation | 0 if rises are keyed and fixed; up to 0.5 s with physics ragdoll get-ups | **Yes: keep rise times fixed** |
| Human timing scatter | ±0.03–0.05 s | Practice |

So a meaty active window needs about **2 × (jitter + human scatter) ≈ 0.10–0.20 s**. Moves that qualify: sweeps, stomps, lingering slashes, delayed-impact skills (JJS Divergent Fist's lagging hit, [[Move Roles and Counterplay]]), ground AoEs. Our M1 (0.05–0.06 s) lands meaty only by luck.

**Don't help the attacker with grace.** Defensive windows get latency grace ([[Ping and Parry Fairness]]); offensive timing doesn't. A meaty that lands 0.01 s inside the i-frames is dodged.

**The defender can't react on wake-up.** The riser sees the attacker's startup `d/2 + I` after the server starts it, and their answer needs another `d/2` (`d + I`, 0.15–0.25 s), while the meaty startup is 0.2–0.5 s. So:
- Buffer the wake-up option (roll direction, delayed rise, block) **any time during the knockdown**; the server applies it at the rise frame. This extends the 0.1 s end-of-rise buffer in [[Knockdown Get-up and Wake-up Options]].
- Keep **parry unbuffered** ([[Input Buffering Cancels and Feints]]). Wake-up parry stays a timing read: press too early and the window expires inside the i-frames.

## 3. The oki matrix

| Attacker ↓ / Riser → | Rise + hold block | Rise + parry | Roll (3–4 directions) | Delayed rise | Reversal (evasive, counter skill, Vent) | Rise + mash |
|---|---|---|---|---|---|---|
| **Meaty strike** (long active) | Blocked; attacker keeps pressure (+posture) | **Riser** (parried) | Riser (unless the arc covers the roll) | Whiffs: **riser** punishes the recovery | **Riser** | **Attacker** (counter-hit) |
| **Meaty grab** (after grab immunity) | **Attacker** | **Attacker** (normal grabs ignore parry) | Riser | Whiffs: riser punishes (long whiff recovery) | Riser (i-frames) | Riser (strike beats grab startup) |
| **Delayed meaty** (slightly after rise) | Blocked | **Attacker** if the parry was early | Riser | **Attacker** (catches the late rise) | Riser | Riser (mash comes out first) |
| **Bait** (wait, hold block) | Reset to neutral (riser escapes pressure) | Riser's parry whiffs: **attacker** gets 1.0 s | Reset; attacker chases | Reset | **Attacker** punishes the whiffed reversal | Attacker blocks, then punishes |
| **Shimmy** (step out of range) | Reset | Attacker (parry whiffs) | Reset | Reset | Attacker | **Attacker** whiff-punishes the mash |
| **Cover roll** (position or wide arc) | Reset | Reset | **Attacker** | Reset | Riser | Riser |

Each attacker row loses to at least two riser columns, and each riser column loses to at least one row. That's the target. If any column has no losing row, the oki game is dead; if any row has no losing column, oki is a guaranteed loop.

## 4. 3D-specific rules

1. **Rolls in any direction make oki unwinnable.** Fighting games give two or three rise options; a free 360° roll can't be covered. Give the wake-up roll **3–4 fixed directions** (back, left, right, maybe forward) and a **fixed distance** (4–6 studs, [[Knockdown Get-up and Wake-up Options]]), so a wide horizontal arc covers two of them (the Soulcalibur "step containment" idea in [[Hitboxes vs Hurtboxes and Reach]]).
2. **Cross-ups are front/back.** Our block only works from the front (Deepwoken front-only, JJS 170° [Wiki]), so standing **behind** a rising body is a real left/right mix-up. Decide whether the riser auto-faces the nearest enemy on rise (removes it) or keeps their facing (allows it). Recommended: keep facing but let block turn the character within 0.1 s, so cross-ups need precise positioning.
3. **Camera.** The riser's camera must show the attacker during the rise. A cross-up that's invisible because the camera faces a wall isn't a mix-up ([[Movement in Deepwoken TSB and JJS]]).
4. **Lying pose tells the facing.** Face-up vs face-down determines the get-up direction; make the two get-up clips differ enough that the attacker can read which way the riser will face.

## 5. Stopping oki loops

| Lever | Value (rule of thumb) | Precedent |
|---|---|---|
| Get-up i-frames with a visible end cue | Rise + 0.15–0.3 s, white pulse ends on the last frame | [[Knockdown Get-up and Wake-up Options]] |
| Melee-stun immunity after rise | 0.3–0.5 s | JJS: about 0.5 s after a ragdoll ends [Wiki]; TSB players describe about 0.5 s (Community) |
| Grab immunity on rise | Same as i-frames, +0.1 s | [[Grab Escapes Techs and Edge Cases]] |
| Post-grab immunity | 1–3 s | Stops throw loops |
| One OTG / re-slam per knockdown | Hard rule | TSB guide: a downslam can't re-slam the same ragdoll [Guide]; [[Ground Slams Bounces and OTG]] |
| **Escape refund on wake-up hits** | +15–20% of the escape meter per wake-up hit | JJS: a downslam in ragdoll or an uppercut/neutral M1 on wake-up fills 20% of the evasive bar [Wiki] |
| Repeat-knockdown relief | 2nd knockdown within 8 s: quick rise allowed, or +0.2 s i-frames | Rule of thumb |
| Burst | Vent (Deepwoken, 40 Tempo, clears Knockdown) or evasive / ragdoll cancel (JJS about 1 s of i-frames; TSB guide says 30 s cooldown) | [Wiki], [Guide] |
| Directional influence while ragdolled | ±5 studs of drift toward or away | JJS on an uppercut M1 [Wiki] |

## 6. How it looks in the reference games

| | Deepwoken | TSB | JJS |
|---|---|---|---|
| Knockdown types | **Knocked** at 0 HP (no wake-up; carry or grip, [[Carry Grip and Execute]]); a **Knockdown** status from some moves that the wiki says is almost the same as a guard break, with source-dependent length [Wiki] | Ragdoll enders (shove, downslam), wall combos [Guide] | Regular ragdoll (timer starts on landing) vs **true** ragdoll (unevadable, timer starts on hit) [Wiki] |
| Riser's tools | Vent clears Knockdown; parry and roll after rising [Wiki] | Ragdoll cancel / evasive on a cooldown; back tumble with i-frames (guide) | Ragdoll cancel with about 1 s of i-frames; directional influence; 0.5 s melee-stun immunity [Wiki] |
| Attacker's oki | Hits on a guard-broken or knocked-down target; assassination ragdoll on NPCs (the wiki advises swinging as much as possible before they rise) [Wiki] | Dash timed to the exact rise frame (Community); re-starting the combo on wake-up | Wake-up uppercut or neutral M1, taxed by the 20% evasive refund [Wiki] |
| Lesson | A death gate removes oki from the kill moment; keep oki for mid-fight knockdowns | Fixed rise times let the community find frame-exact tech, so fixed timings create skill | **Tax oki instead of banning it**: the refund makes repeated wake-up pressure feed the victim's escape |

## 7. Server sketch: wake-up buffer (strict Luau, UNTESTED)

```lua
--!strict
-- ServerScriptService/Combat/WakeUp.luau  (UNTESTED sketch)
-- The riser can send a wake-up choice at any time while knocked down; it applies at the rise frame.
local Workspace = game:GetService("Workspace")

export type Choice = "Normal" | "RollBack" | "RollLeft" | "RollRight" | "Delay" | "Block"
local VALID: { [string]: true } = { Normal = true, RollBack = true, RollLeft = true, RollRight = true, Delay = true, Block = true }

local pending: { [Model]: Choice } = {}

local WakeUp = {}

function WakeUp.request(char: Model, choice: unknown)
	if typeof(choice) ~= "string" or not VALID[choice] then return end
	local downUntil = char:GetAttribute("DownUntil") :: number?
	if not downUntil or Workspace:GetServerTimeNow() >= downUntil then return end -- only while down
	pending[char] = choice :: Choice -- latest wins, like the one-slot input buffer
end

-- Called by the knockdown flow at the rise frame; returns the choice and clears it.
function WakeUp.consume(char: Model): Choice
	local c = pending[char] or "Normal"
	pending[char] = nil
	return c
end

function WakeUp.clear(char: Model)
	pending[char] = nil
end

return WakeUp
```

Rate-limit the remote like the other combat remotes ([[Anti-Exploit for Combat]]). `Delay` is honoured once per knockdown. Parry is deliberately absent: it stays a timed press.

## Common mistakes

- Physics get-ups with variable timing, so meaties are luck and reversals are guesses with no information.
- Free 360° wake-up rolls that no attacker position can cover.
- Meaty timing helped with latency grace, so i-frames "don't work".
- Wake-up inputs only accepted after the rise starts, so high-ping risers can never choose in time.
- Grab immunity that ends before the i-frames, giving grab-on-rise loops.
- No escape tax or refund, so one knockdown leads to death by repeated oki.
- Camera facing away from the attacker during the rise.

## Checklist

- [ ] Rise timings fixed per option, on server time; i-frames end with a visible cue.
- [ ] Wake-up choice buffered through the whole knockdown (block, roll direction, delay); parry unbuffered.
- [ ] Each kit has one meaty-friendly move (≥ 0.10 s active, punishable on whiff).
- [ ] Wake-up roll limited to 3–4 directions with fixed distance.
- [ ] Oki matrix filled for the kit: every row loses to ≥ 2 columns.
- [ ] Grab immunity ≥ i-frames + 0.1 s; post-grab immunity 1–3 s; one OTG per knockdown.
- [ ] Escape refund on wake-up hits, or repeat-knockdown relief.
- [ ] Oki tested on [[Training Dummies for Combat Testing]] with a dummy that picks random wake-up options, at 0, 100 and 250 ms.

## Sources

- [Infil: The Fighting Game Glossary](https://glossary.infil.net/) (Okizeme, Meaty, Safe Jump, Frame Kill, Reversal, Bait, Respect, Throw Loop)
- [JJS wiki: Template:MechanicsTabs](https://jujutsu-shenanigans.fandom.com/wiki/Template:MechanicsTabs) (regular vs true ragdoll, 0.5 s melee-stun immunity after rising, evasive refills including 20% for wake-up hits, ragdoll cancel i-frames, directional influence) via MediaWiki API
- [Deepwoken wiki: Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (Vent clears Knockdown, assassination ragdoll) and [Terminology (game)](https://deepwoken.fandom.com/wiki/Terminology_(game)) (Knock, Knockdown) via MediaWiki API
- [games.gg TSB combat guide](https://games.gg/roblox/guides/the-strongest-battlegrounds-combat-guide/) (no re-slam on the same ragdoll, ragdoll cancel cooldown, back tumble; guide-level)
- Dustloop forums, "Okizeme for dummies" and SFV frame data key (as cited in [[Knockdown Get-up and Wake-up Options]])

Related: [[Knockdown Get-up and Wake-up Options]] · [[Ragdoll and Get-up]] · [[Ground Slams Bounces and OTG]] · [[Grab Escapes Techs and Edge Cases]] · [[Offense Theory for 3D Melee]] · [[Combat Systems MOC]]
