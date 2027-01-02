---
tags: [game-feel, ui, hud, audio, deepwoken, parry, posture, telegraph, cooldown, readability]
source_confidence: medium (HUD and cue rules from the wiki; sound descriptions are the wiki's words plus guide comments, not audio analysis)
updated: 2026-11-05
---
# Deepwoken Combat Audio and UI Cues

> [!tldr]
> - Deepwoken shows combat state with **few, dense signals**: a posture bar that **glows red during shaky block**, a row of **defensive cooldown icons** (roll, parry, block, feint/cancel, resonance, plus the critical cooldown on the weapon slot), a **named cooldown list** with timers, segmented bars (each bar has 5 segments of 20%), and a Tempo bar with a **notch at the Vent threshold** (40).
> - **Audio carries the defensive read.** Parry frames play a quiet "whoosh" with a distinct stance. A parry lands with a large yellow spark and a sharp clash. Telegraphed attacks play a **sharp, distinct sound** with their glyph. Mantra casts have a **cue sound you can time a perfect cast to**. Players listen for these, and so do auto-parry cheats.
> - **Body language replaces UI** for most states: shaky block (arms shake, head covered), red highlight (hyperarmor), yellow stars (daze), white flash (movestack), white trails (sprint momentum at full speed), red glow on a grab target.
> - Few floating numbers. Damage is read from the bar segments and the health bar's **state skins** (normal, stained after one death, rusted in voidzones, a void threshold in the Depths).

## 1. HUD elements and what they tell you

| Element | Shows | Cue details | Label |
|---|---|---|---|
| Posture bar | Guard pressure; fuller is worse | **Red glow while in shaky block frames** (block not full yet) | Wiki |
| Health bar | HP, with 5 segments of 20% | 4 skins tell your death stakes (lose a life, sent to the Depths, Fragments of Self) | Wiki |
| Ether bar | Mantra resource | Regen depends on Tempo in combat | Wiki |
| Tempo bar | Comeback and aggression meter | Small notch marks the 40-Tempo Vent threshold | Wiki |
| Armor durability | Armour active until the bar empties | Two bars (white and green) when natural armour exists | Wiki |
| Cooldown icons | Roll, parry, block available, cancels and feints, resonance; critical CD on the weapon slot | Reddened or greyed while on cooldown | Wiki (current). An older Verse 2 video showed roll, parry, feint, potion |
| Cooldown indicators | Named list (talents like Kick Off, criticals, feints, resonances, item specials) with seconds remaining | Text list at the screen edge; mantras excluded | Wiki |
| Combat tag ("in danger") | Leaving now is punished | Top-centre warning | Observed (pass 1 footage) |
| Survival bars | Blood, water, stomach | Bottom left; blur and slowdown when empty | Wiki |
| Ritual cast staff | Key sequence (Z, X, C, V); a randomised 5th key highlighted in purple | Prompt replaces UI for support casts | Wiki |

**Design read.** Every defensive verb (roll, parry, block, feint) gets its own readiness light, because Deepwoken's mind game is about *whose defensive option is on cooldown*. Mantra cooldowns live on the hotbar, and everything else goes in a text list. Your own HUD answers "can I parry right now?" in a glance.

## 2. Sound cues

| Event | Cue | Purpose | Label |
|---|---|---|---|
| Parry frames open | Quiet "whoosh" plus a distinct stance right after F | Confirms the parry input; tells you you're not blocking yet | Wiki |
| Successful parry | Sharp clash; large yellow spark at the contact point | The most recognisable sound in the game; both players read the turn swap from it | Wiki (spark) + pass-1 breakdown |
| Telegraphed attack | Sharp, distinct sound with the coloured glyph | Says "special answer needed" even off-screen | Wiki |
| Mantra cast | A sound cue during the cast; clicking on it casts faster | Rhythm skill for casters; also tells the defender a mantra is coming | Wiki (Magic Basics) |
| Loud mantra startups | Big SFX on casts like Gale Lunge and Fire Blade | **Feint bait**: the louder the startup, the better the bluff | Wiki (Mantras) |
| Thunder Kick | Thunderclap | Element identity in sound | Wiki |
| Running attack from behind | Wind gust as you charge in | Back-attack tell | Wiki |
| Ritual casting | Per-key prompts | Support-cast feedback | Wiki |

The community calls Deepwoken "a glorified rhythm game" (wtfnickhax). Timing reads come as much from audio as from animation. SpidersDW found that higher FPS (60 to 240) mostly helped against **light-weapon M1s and guard breaks**, the cues with the least lead time.

## 3. Body-language state cues (no UI)

| State | Visual | Label |
|---|---|---|
| Shaky block | Arms shaking, character covers their head; posture bar red | Wiki |
| Hyperarmor / true hyperarmor | Red character highlight; both look the same | Wiki |
| Dazed | Yellow stars | Wiki |
| Movestack | Character flashes white before the queued move | Wiki |
| Sprint momentum | Thin white trails while momentum builds; they stop 1 s after it's full | Wiki |
| Grab lock-on (Clutching Shadow) | Red glow on the targeted foe | Wiki |
| Charge tiers (Veinbreaker) | Caster flashes 5 times | Wiki |
| Low posture on NPCs | The NPC backs off | Guide |
| Statuses | Element particles (burn, chill mist, sparks, green particles, crosses, hearts, red sparks for taunt) | Wiki |

## 4. The auto-parry problem (why cues are attack surface)

Exploit clients ship **auto-parry configs**: per-move timings keyed to the attack's animation or sound, editable by the user. cjtrin reports this dominates top ranked play, that one config reacted even to feints, and that new bosses were "parry-timed" within days. Any game whose defence hinges on readable cues has to assume the cues are machine-readable. Mitigations to design in:
- Server-side reaction statistics: flag players whose parry-to-hit offsets are consistently below about 120 ms with low variance ([[Anti-Exploit for Combat]]).
- Feints and variable windups (delays, mantra cancels) that punish a fixed reaction offset. Deepwoken's feints already do this, but the cjtrin footage shows a config reacting to feints anyway.
- Don't send move identity earlier than the animation reveals it. Replicate the windup start, not a "will hit at T" timestamp.

## 5. Implementation sketch (Roblox)

- Drive HUD from attributes the server sets: `Posture`, `ParryReadyAt`, `RollReadyAt`, `FeintReadyAt`, `ShakyUntil`, `Tempo` ([[Block Parry and Posture]]). The client computes countdowns from `workspace:GetServerTimeNow()`.
- Posture bar: red `UIStroke` or `UIGradient` pulse while `ShakyUntil > now` ([[Screen Effects]]).
- Cooldown icons: greyed `ImageTransparency` plus a radial or vertical wipe; flash once when ready.
- Sounds: play the parry "whoosh" locally on input (instant), and the clash on the server-confirmed result for both players ([[Replicating VFX and Sounds]], [[Combat Sound Design]]).
- Telegraph glyph: a BillboardGui over the attacker, coloured by element, shape by answer, with a sound. Add a simple-mode setting.

## Common mistakes
- One generic "skill on cooldown" icon. Deepwoken separates roll, parry, block and feint because those are the decisions.
- A parry success sound played only for the parrier. Both players need the turn-swap cue.
- A posture bar with no "shaky" state, so players can't tell why the block failed.
- Damage numbers everywhere drowning out the few signals that matter.
- Assuming audio cues are only for humans (see the auto-parry section).

## Checklist
- [ ] Separate readiness indicators for each defensive verb.
- [ ] Posture bar with a shaky-block highlight.
- [ ] Distinct sounds for parry-open, parry-success, block, guard break and telegraphs.
- [ ] Perfect-cast cue on abilities (optional skill layer).
- [ ] Body-language states for hyperarmor, daze, chained moves and full-speed sprint.
- [ ] Server-side reaction-time telemetry for parries.

## Sources
- Deepwoken Wiki (Fandom, MediaWiki API, 5 Nov 2026): [Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (GUI, Parry, Block, Telegraphed Attacks, Magic Basics) · [Status Effects](https://deepwoken.fandom.com/wiki/Status_Effects) · [Movement](https://deepwoken.fandom.com/wiki/Movement) · [Mantras](https://deepwoken.fandom.com/wiki/Mantras) · [Terminology](https://deepwoken.fandom.com/wiki/Terminology_(game))
- YouTube, cjtrin: [Deepwoken Has an AutoParry Problem](https://www.youtube.com/watch?v=-WT49yojLew)
- YouTube, wtfnickhax: [Beginners Combat Guide](https://www.youtube.com/watch?v=J8wrS-1WUFw)
- YouTube, SpidersDW: [240 vs 60 FPS](https://www.youtube.com/watch?v=7KouRKzjTj0)

Related: [[Deepwoken Combat Breakdown]] · [[Deepwoken Parry Feint and Posture Numbers]] · [[Deepwoken Mantra VFX Language]] · [[Combat Sound Design]] · [[Game Feel MOC]]
