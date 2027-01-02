---
tags: [breakdown, synthesis, game-feel, pvp, design-principles]
source_confidence: medium
updated: 2026-11-04
---
# What Top Combat Games Share

> [!tldr]
> - The Roblox combat games people keep playing share ten traits: instant M1s, a defensive answer to everything, distinct enders, an escape rule, readable telegraphs, layered contact feedback, value-contrast VFX, a climax mechanic, a skill-gated "perfect" moment, and clip-worthy aftermath.
> - None of them relies on numbers alone. Feel and readability carry them; stats are secondary (TSB has none).
> - The talks agree with the games: Sakurai, Vlambeer and "Juice it or lose it" all describe stacking many small, cheap effects on contact.

## The ten traits

1. **M1s respond instantly.** The swing starts on the click, client side. Every reference game feels immediate at the input level; the vault's JJS teardown warns that server-only hit detection makes melee feel late. See [[Combat Animation Timing]], [[Hitbox Design]].

2. **A defensive answer exists for everything.** Block, parry, roll, evasive, flashstep. Deepwoken builds its entire depth on it; TSB's combos start with "make sure they have no evasive". Games where defence is weak (burst RPG PvP) feel like coin flips.

3. **Enders are distinct.** The last hit of a chain does something different: shove, launch, slam, guard break. TSB changes the ender with input; the ender gets bigger feedback. See [[Knockback Feel]].

4. **Combos are bounded.** Evasive cooldowns, ragdoll escapes, posture limits. GPO's daze controversy shows the cost of automatic extenders.

5. **Telegraphs are readable.** Wind-ups, recoveries, and cues that survive VFX. Deepwoken's deaths feel fair because swings are readable; Type Soul's black-core slashes read on any background.

6. **Contact is a stack.** Pause, flash, spark, sound, shake (on heavies), knockback. Light hits small, heavies big. See [[Hit-Stop and Impact Frames]], [[Camera Shake]], [[Combat Sound Design]], [[Screen Effects]].

7. **VFX use value contrast and short lifetimes.** Flat or muted maps (JJS pastel city, TSB grey park, Deepwoken fog) plus dark cores and bright rims. See [[Anime Impact VFX Anatomy]], [[VFX Forge MOC]].

8. **Fights have a climax.** Meter ultimates (TSB), awakenings (JJS), Bankai-style transformations (Type Soul), big mantras (Deepwoken). Escalation gives every fight an arc and a comeback path.

9. **There is a skill-gated "perfect" moment.** Parries with a signature sound (Deepwoken), timing-based special hits with their own flash (JJS). The biggest feedback in the game rewards timing, not cooldowns.

10. **Aftermath is visible and clippable.** Craters, debris, ragdolls, kill sounds, emotes. Fights produce short, legible clips, which is how these games spread.

## What the talks add

| Talk | Matching trait |
|---|---|
| Sakurai, hit-stop videos | 6, 9: scale stops by power, shake the victim more, stop hard for big moments |
| Vlambeer, "The art of screenshake" | 6, 10: tiny sleeps on hits, knockback, permanence (debris that stays), more bass, camera kick |
| "Juice it or lose it" | 6: every interaction responds; sound is the most cost-effective layer |
| Eiserloh, cameras | 6: trauma-based shake that stacks |

## What they do not share (design choices, not rules)

- Damage numbers: loud in Blox Fruits and GPO, nearly absent in Deepwoken.
- Camera distance: close for duels (Deepwoken), far for brawls and teleports (TSB, Type Soul).
- Stats: equal in battlegrounds, build-driven in RPGs.
- Stakes: none (battlegrounds), bounty (Blox Fruits), permadeath (Deepwoken).

## For a Deepwoken-style R6 anime PvP game

- Take traits 1, 2, 4, 5 from Deepwoken's grammar; take 3, 6, 7, 9, 10 from JJS and TSB presentation; pick a climax mechanic (8) that fits your progression.
- Run [[Polish Checklist]] per move, and compare against references with [[How to Break Down a Combat Game]].

## Related

[[Reference Game Comparison]] · [[Game Feel Principles for Combat]] · [[Polish Checklist]] · [[Game Breakdowns MOC]] · [[Game Feel MOC]] · [[Styl Animator MOC]]

## Sources

- Game notes in this folder and their sources.
- Masahiro Sakurai, "Eight Hit Stop Techniques": https://www.youtube.com/watch?v=tycbMSjDDLg
- Jan Willem Nijman, "The art of screenshake": https://www.youtube.com/watch?v=AJdEqssNZ-U
- Martin Jonasson and Petri Purho, "Juice it or lose it": https://www.youtube.com/watch?v=Fy0aCDmgnxg
- Squirrel Eiserloh, "Juicing Your Cameras With Math": https://www.youtube.com/watch?v=tu-Qe66AvtY
- LihFolk Vault V2: "What Craft Looks Like on Roblox - Lessons from Top Studios", teardowns of Deepwoken, JJS and TSB
