---
tags: [combat, deepwoken, dodge, roll, i-frames, roll-cancel, tempo, vent, momentum, movement, reference]
source_confidence: medium (pass 3: wiki numbers plus official patch notes from the wiki's Version History pages; one community frame count re-checked; base roll cooldown still only bounded)
updated: 2026-11-05
---
# Deepwoken Dodge Roll and Tempo

> [!tldr]
> - **Roll (Q)** gives **0.3 s of i-frames** against most attacks. **Against M1s and criticals the roll's i-frames equal the base parry window** (patch, 22 Mar 2024), which I infer is about 0.2 s. Safety Dance is listed as 0.35 s on the wiki, but a patch made it a flat +0.02 s in 2024 (conflict, see table). High ping adds up to +0.05 s. Observation adds about **0.1 s** when you cancel the roll immediately.
> - **Base roll cooldown is not published.** Patch-note bounds put it **between 0.5 s and 2.4 s**, most likely about **1.3–2 s** (low confidence, table below). I could not get a clean HUD read from 720p footage.
> - **Roll cancel** (feint key during the roll) keeps the i-frames up to the cancel, removes roll endlag and gives an extra roll. **The roll right after a roll-cancel has an extra 0.5 s of cooldown**; the Tap Dancer talent removes it. A frame-counted test found a gap of about 10 frames (≈0.17 s at 60 fps) with no i-frames and no actions between back-to-back rolls, the usual cause of "rollcatches".
> - Deepwoken has **no stamina bar**. Its closest things are **Tempo**: base 120, gained by hitting or being hit, decays 1% per 0.6 s, fuels in-combat Ether regen, and **Vent (G) at 40+**. There is also **sprint momentum**: about 1.15x speed after 3 s of running, shown by thin white trails.
> - Air dash (Q in the air) counts as a roll and dodges attacks. Landing during an air dash turns it into a ground roll.
> - Roll-parry (rolling and parrying almost together) is a speed-boost tech, and guides disagree on the input order.

## 0. Numbers table (pass 3)

Labels as in [[Deepwoken Parry Feint and Posture Numbers]]: Patch, Wiki, Measured, Measured (pass 3), Guide, Derived.

| Value | Number | Source | Confidence |
|---|---|---|---|
| Roll i-frames vs most damage | 0.3 s | Wiki Talents; Patch 22 Mar 2024 (2.74c) reverted non-M1 sources to 0.3 s | High |
| Roll i-frames vs M1s and criticals | Equal to the base parry window, so about 0.2 s if my inference holds | Patch 22 Mar 2024 + Derived | Low |
| Ping compensation on dodge | Up to +0.05 s of dodge frames | Patch 22 Mar 2024 | Medium |
| Safety Dance | Wiki: +0.05 s (0.3 → 0.35 s). Patch 2.74c (Mar 2024): flat +0.02 s. No later patch found that sets +0.05 | Wiki vs Patch | **Disputed** |
| Hunter's Reflexes | +0.05 s window (a 0.03 s nerf was reverted in 2.74a) | Wiki; Patch | Medium |
| Extra cooldown on the roll after a roll-cancel | +0.5 s, removed by Tap Dancer | Patch 24 Nov 2023; Wiki Talents | High |
| Total wait before re-rolling after a roll-cancel (no Tap Dancer) | 1.8 s → 2.5 s (8 Mar 2024) | Patch | Medium (dated) |
| **Base roll cooldown** | Not stated. Bounds: above 0.5 s (Dancing Steps of War "reduces" it to 0.5 s) and below 2.4 s (Volt Reflex "increases" it to 2.4 s). If the 1.8 s post-cancel wait in early 2024 was base + 0.5 s, the base was about 1.3 s then | Derived from Wiki Talents (Geta, Authority Voltspark Mask) and Patch | **Low** |
| Dead gap between macro-chained rolls | 10 frames at 60 fps = 0.167 s (the creator wrote 0.06 s). Re-checked: the creator's own slowed frame counter steps 1 to 10 between the end of one roll's i-frames and the start of the next roll | Measured (CometSH-MING, Mar 2025); arithmetic corrected | Low-medium |
| Roll during stun | Not allowed (a bug that let you was fixed 9 Sep 2026) | Patch | High |
| Dazed | Rolling allowed with reduced dodge frames (since Mar 2024) | Patch; Wiki | Medium |
| Roll-cancel animation | Ends much faster since Oct 2024; no cancel animation unless you cancel with a feint | Patch 4 Oct 2024 | Medium |

## 1. Roll and i-frames

| Rule | Value | Label |
|---|---|---|
| Base i-frames | 0.3 s | Wiki (Talents: Safety Dance info) |
| Safety Dance | +0.05 s, so 0.35 s per the wiki. Patch 2.74c (Mar 2024) says a flat +0.02 s; only full rolls, not cancels | Wiki vs Patch (disputed) |
| Observation | Cancelling the roll quickly gives dodge frames equal to a full roll, about +0.1 s | Wiki |
| Roll cancel | Feint key during the roll's movement. Keeps i-frames until the feint, removes endlag, gives a further roll that can also be cancelled. Many experienced players use it instead of plain rolls | Wiki (Combat Mechanics) |
| Roll after a roll-cancel | Extra 0.5 s of cooldown. Tap Dancer (60 Agility) removes it | Wiki (Talents) |
| Gap between rolls | 10 frames at 60 fps with no i-frames, where only blocking works. The creator wrote "0.06 s", but 10/60 = **0.167 s**. Dodge input buffering is inconsistent ("50/50") | Measured (CometSH-MING, best-case ping, macro instant re-roll) |
| Perfect dodge ("pdodge") | Rolling during the attack's active frames | Wiki (Terminology) |
| Dazed | Dodge frames reduced, speed greatly reduced. True Daze: no rolling. Comes from being flourished or ragdolled into a wall | Wiki |
| Going Nowhere (attacker talent) | When the enemy dodges you, their momentum stops and they can't sprint for 1 s | Wiki |
| Dodge speed boosts | Swift Rebound gives 30% speed after a dodge, and Evasive Expert raises it to 50% | Wiki |
| Gale Dash, Lightning Dash, Phantom Step | Attunement dashes travel further with longer i-frames, but end early if you attack | Wiki |
| Air dash | Q in the air, aimed with the camera. Counts as a roll for dodging. Touching the ground during it starts a roll of normal length | Wiki (Combat Mechanics, Movement) |
| Rolling through mantras | Rolling a mantra's startup can leave you a free M1 if you're fast | Wiki |

**Roll-parry.** Frznmt's feinting guide says to answer feint pressure with "roll, then parry". prince kofa's roll-parry guide says to press **F first, then Q very shortly after**, with timing that depends on ping, like Apex super-gliding. Combined with on-parry and on-dodge speed talents, it makes the player very fast. The risk is getting stuck mid-roll if the opponent feints.

## 2. Tempo (the closest thing to a momentum meter)

| Rule | Value | Label |
|---|---|---|
| Base Tempo | 120 (raised by Erudition) | Wiki (Combat Mechanics) |
| Gain | Hitting or being hit | Wiki |
| Decay | 1% per 0.6 s; Tempo is "stored" out of combat | Wiki |
| Starting fill | About 75% at fight start | Guide (wtfnickhax, Verse 2 era) |
| Ether link | Ether regenerates in combat while you have Tempo. With no Tempo it's 0.5% of the bar per second | Wiki |
| Vent | G at 40+ Tempo (a notch on the bar). Pushes nearby enemies away, deals 5 damage, cancels attacks, clears Knockdown | Wiki |
| Vent failure | If it misses, or is parried or blocked, you're stunned in place. It can also be rolled | Wiki |
| Tempo Fatigue | Each Vent makes the next one cost twice as much Tempo; the surcharge decays over time, scaled by combat tags, and shows as a marker on the bar | Patch 21 Mar 2026 |
| Auto-parry vs Vent | Auto-parry doesn't catch Vents | Patch 8 Feb 2025 |
| No Vent | While block-broken or assassinated. Collapsed Lung: no Vent for 8 s after you're block-broken | Wiki |
| Talents that use Tempo | Dark Waltz steals half on guard break; Fast Blade-line effects grant 20% under 20% HP | Wiki |

Tempo replaced the older "Reservoir" Ether reserve in Verse 2 (wtfnickhax). Its purpose: aggression refuels your mantra resource, and getting comboed refuels your escape button. That's the design idea worth copying: **a comeback meter that fills from being hit and is spent on a punishable burst escape.**

## 3. Sprint momentum and movement tech

| Rule | Value | Label |
|---|---|---|
| Sprint | Double-tap W or toggle with Alt | Wiki (Movement) |
| Momentum | Over 3 s of running you reach roughly 1.15x speed (the "?" is the wiki's). Thin white trails appear while it builds and stop 1 s after it's full | Wiki (Movement, rev. May 2026) |
| Slide | Ctrl while sprinting. Jumping out of it is a slide jump at about 37°, then a mini-slide on landing | Wiki |
| Movement loop | Slide, jump, air dash toward the ground at about 37° into a roll, repeat | Wiki |
| Running attack | M1 while sprinting. Lunges with more range and slightly longer windup and endlag, then stops you in place. Only feintable with a mantra. From behind, you charge in with a gust of wind | Wiki |
| Chase attack | A running attack used while chasing speeds you up to catch the target | Wiki |
| Air counter | The feint key in the air while the opponent climbs, wall-jumps or uses a vertical mobility mantra closes the gap. No damage by default | Wiki |
| Health and speed | Lower HP makes you slower | Wiki |

## 4. Implementation notes for an R6 game

```lua
--!strict
-- ReplicatedStorage/Combat/DodgeTuning.luau  (UNTESTED; Deepwoken-like starting values)
return {
	rollIFrames = 0.30,          -- Wiki
	rollCancelKeepsIFrames = true,
	rollCooldown = 1.3,          -- design value; DW base roll CD unpublished, bounded 0.5-2.4 s (pass 3)
	rollIFramesVsM1 = 0.20,      -- DW ties this to the parry window (Patch Mar 2024); our choice
	postCancelExtraCooldown = 0.5, -- Wiki (what Tap Dancer removes)
	reRollDeadGap = 0.15,        -- deliberate vulnerability between chained rolls (cf. ~0.17 s measured)
	tempo = { max = 120, decayPctPerSec = 1 / 0.6, ventCost = 40, gainOnHit = 6, gainOnHurt = 8 }, -- gains are design values
	sprintMomentum = { rampTime = 3.0, mult = 1.15 },
}
```

- Grant i-frames on the **server** from receive time, as in [[Dodge Dash and I-frames]]. Movement stays on the owning client.
- Show momentum with a cosmetic trail ([[Dash and Movement Trails]]) so opponents can read when a sprinter is at full speed.
- Make Vent a **parryable, blockable, rollable** burst. Deepwoken's failed-Vent stun is what stops it being a free escape.

## Common mistakes
- Using one i-frame length for everything. Deepwoken gives the roll shorter i-frames against M1s and crits (tied to the parry window) than against mantras and monsters (0.3 s), so that rolling doesn't beat parrying against basic attacks.
- Making a roll cancel strictly better with no cost. Deepwoken adds +0.5 s to the next roll, and that's why Tap Dancer is a talent.
- Unbuffered or inconsistently buffered dodge inputs. Players blame the netcode for rollcatches that are really an input-buffer gap. Pick buffer rules on purpose and show roll readiness in the HUD.
- A burst escape (Vent) with no fail state.
- A stamina bar *and* posture *and* mana. Deepwoken gets by with posture, Ether and Tempo, and doesn't charge stamina for rolls.

## Checklist
- [ ] I-frame length, roll cooldown and post-cancel penalty in data.
- [ ] Roll-cancel keeps i-frames until the cancel.
- [ ] Re-roll gap measured and deliberate.
- [ ] Comeback meter (Tempo-like): fill rules, decay, spend threshold and fail state.
- [ ] Sprint momentum ramp with a visible trail.
- [ ] Air dash counts as a dodge.

## Sources
- **Official patch notes** mirrored on the wiki's Version History pages (MediaWiki API, 5 Nov 2026): [2026](https://deepwoken.fandom.com/wiki/Version_History/2026) (9 Sep, 15 May 2026) · [2024](https://deepwoken.fandom.com/wiki/Version_History/2024) (1, 8 and 22 Mar 2024 incl. 2.74a-c, 4 Oct 2024) · [2023](https://deepwoken.fandom.com/wiki/Version_History/2023) (24 Nov 2023)
- Wiki item and talent pages: [Geta](https://deepwoken.fandom.com/wiki/Geta) (Dancing Steps of War) · [Authority Voltspark Mask](https://deepwoken.fandom.com/wiki/Authority_Voltspark_Mask) (Volt Reflex)
- Frame-step method: [[Frame-Stepping Method for Combat Footage]]
- Deepwoken Wiki (Fandom, MediaWiki API, 5 Nov 2026): [Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) · [Talents](https://deepwoken.fandom.com/wiki/Talents) (Safety Dance, Observation, Tap Dancer, Swift Rebound, Evasive Expert, Going Nowhere) · [Movement](https://deepwoken.fandom.com/wiki/Movement) · [Status Effects](https://deepwoken.fandom.com/wiki/Status_Effects)
- YouTube, CometSH-MING: [The real reason why you got rollcaught](https://www.youtube.com/watch?v=vvR4aMMdNnY) (frame count at 60 fps)
- YouTube, prince kofa: [Roll Parrying Guide and Explanation](https://www.youtube.com/watch?v=NnLB0XZPXAk)
- YouTube, wtfnickhax: [Beginners Combat Guide](https://www.youtube.com/watch?v=J8wrS-1WUFw) (Tempo replacing Reservoir, starting fill)
- YouTube, Frznmt: [Feinting Masterclass](https://www.youtube.com/watch?v=vsyeUJs7nTU)

Related: [[Deepwoken Mechanics Reference]] · [[Deepwoken Parry Feint and Posture Numbers]] · [[Dodge Dash and I-frames]] · [[Cooldowns Stamina and Resources]] · [[Combat Systems MOC]]
