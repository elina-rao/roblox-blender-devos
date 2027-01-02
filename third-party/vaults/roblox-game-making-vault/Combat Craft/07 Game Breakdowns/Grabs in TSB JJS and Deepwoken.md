---
tags: [breakdown, grab, throw, tsb, jjs, deepwoken, battlegrounds, design]
source_confidence: medium-low (TSB and JJS from guides, the TSB Skill Builder tutorials and community wikis; Deepwoken from the fan wiki; move lists change often; no frame data measured in this pass)
updated: 2026-11-05
---
# Grabs in TSB JJS and Deepwoken

> [!tldr]
> - **Battlegrounds (TSB, JJS): grabs are abilities**, not a universal throw. They lock the victim into a short cinematic: grab hitbox in the startup, a **hit branch** with paired attacker and victim clips, an explicit **release**, then a launch. Guides describe some as **armored** and the grabber as usually invulnerable, with no escape mid-grab. The counterplay is **before** the grab (dodge, spacing) and **after** it (ragdoll cancel / evasive).
> - Grabs are the battlegrounds answer to **block**: a JJS guide warns that blocking leaves you open to grab moves. Same strike/throw logic as fighting games ([[Grab Escapes Techs and Edge Cases]]).
> - **Deepwoken's grab is the death gate**: knock → carry (V) or grip/execute (B). There's little emphasis on combat grabs in mid-fight; the grab system's job is ending fights and rescuing allies ([[Carry Grip and Execute]]).
> - Your game should take both: battlegrounds-style **ability grabs** with clear counterplay for mid-fight, and a Deepwoken-style **knock/carry/grip** layer for the kill.

## The Strongest Battlegrounds

What the official **Skill Builder V2** (player-facing move editor, shown in tutorials) reveals about how TSB models a grab:

| Skill Builder element | What it is | Engineering equivalent |
|---|---|---|
| Grab hitbox (Hitboxes › Grab), placed on the attacker's startup timeline, with size and a "hold" duration | The window in which the grab can connect | Server box query during startup ([[Grab System Architecture]]) |
| **Hit branch** ("grab hit") | A separate timeline that runs only when the grab connects | Separate paired clip on hit; whiff keeps the startup clip |
| Victim animation with **"victim target"** enabled | A clip played on the grabbed character inside the hit branch | Victim's paired clip, started in sync |
| **Grab release** (Hitboxes › Grab release) | Marks when the victim is let go | `release()` at a data time |

Guides (third-party, Nov 2026) add:
- A grab holds the opponent until the skill ends; escape is impossible during an active grab; the grabber usually has i-frames.
- Hero Hunter has armored grab moves listed as uncounterable (one guide names Hunter's Grasp, which tosses the opponent away).
- The **Ragdoll Cancel** (evasive) is the universal answer after a launch; a guide advises using launchers only once the opponent has spent it. Community "true" routes (for example a downslam after the third M1) prevent the cancel.

Design reading: TSB keeps grabs **short, cinematic and uncontested**, and puts the skill in landing them (range, timing, M1 confirms) and in the evasive economy around them.

## Jujutsu Shenanigans

From guides and the community moves wiki (not verified against the official wiki):
- Blocking is weak to grabs; guides tell players to mix block with dashes to avoid being grabbed out of block.
- Some character moves are unblockable and "interruptible" (for example two of Honored One's moves in one guide's table), meaning they lose to a hit during startup but beat block.
- Grab moves often carry a **secondary effect**: one guide describes a melee grab that stops the target using cursed techniques for a while (Confiscation); a wiki entry describes a neck grab that stalls the target's injury drain while a slash winds up (Chokehold).
- JJS also has a skill builder with its own block set (guide: "every new skill builder block"); not studied in this pass.

Design reading: JJS uses grabs as **status delivery** as well as damage. A grab that applies a debuff (silence, slow) is cheaper to balance than a big damage grab, because its value depends on the follow-up.

## Deepwoken

| Grab-like verb | Role | Notes |
|---|---|---|
| Carry (V) | Move a knocked body: rescue or kidnapping | Carry builds exist to save teammates (wiki terminology) |
| Grip / Execute (B) | The kill; B again cancels | Interruptible in practice by allies (community behaviour; not documented) |
| AoE execute bells | Grip everything knocked in a radius | Resented enough to have player slang ("reaper him") |
| Handcuffs | A knocked handcuffed player returns to prison | Grab as law enforcement |

Mid-fight Deepwoken pressure comes from feints, crits that guard-break and posture ([[Deepwoken Parry Feint and Posture Numbers]]), not from grabs. A grab move in a Deepwoken-style game should therefore be **rare, telegraphed and parry/dodge-checked**, so it doesn't replace the feint game.

## Comparison

| | TSB | JJS | Deepwoken |
|---|---|---|---|
| Grab type | Ability grabs, cinematic | Ability grabs, cinematic, status effects | Knock → carry / grip |
| Beats block | Yes | Yes (guides) | Grip isn't a combat grab |
| Mid-grab escape | None (guides) | Unclear | Allies interrupt the grip |
| Counterplay | Dodge before, ragdoll cancel after | Dash before | Protect and carry the knocked ally |
| Paired animation | Yes (Skill Builder "victim target") | Yes | Yes (carry, grip) |
| Lesson for us | Data model: startup hitbox → hit branch → release | Grabs as status delivery | The kill as a contestable choice |

## What to take, what to leave
- **Take:** the Skill Builder data model (grab window, hit branch, victim clip, release marker). It maps one-to-one onto our session design.
- **Take:** grabs beat block, lose to dodge and to hits during startup.
- **Take:** knock → carry/grip as the kill layer, with ally interrupts.
- **Leave:** uncounterable armored grabs with no escape in a game with long fights; in Deepwoken-like pacing they become the only move worth using.
- **Leave:** AoE execute without a counter; give it a long cast or a parry window.

## Common mistakes
- Copying battlegrounds grabs (short cooldown, armor, no escape) into a parry-centric game.
- Grabs with no visual tell: the victim can't learn the counter.
- Treating a grab's cinematic length as free: every second of lock-in is a second the victim isn't playing. Keep normal grabs under about 2 s.

## Checklist
- [ ] Each grab move tagged: normal/command, armored or not, techable or not, max lock-in time.
- [ ] A counter listed for every grab (dodge, spacing, hit the startup, evasive, ally interrupt).
- [ ] Knock/carry/grip layer specified separately from combat grabs.
- [ ] Footage measured for startup and lock-in times before tuning ([[How to Break Down a Combat Game]]).

## Sources
- [YouTube: How To MAKE GRAB MOVE in Skill Builder V2 (TSB)](https://www.youtube.com/watch?v=eA32xEuaH4Q)
- [Games.gg: The Strongest Battlegrounds combat guide](https://games.gg/ur/roblox/guides/the-strongest-battlegrounds-combat-guide/) (grab locks, i-frames, ragdoll cancel)
- [Sportskeeda: TSB Hero Hunter guide](https://sportskeeda.com/roblox-news/the-strongest-battlegrounds-hero-hunter-guide) (armored grabs)
- [Bloxodes: TSB techniques](https://bloxodes.com/wiki/the-strongest-battlegrounds/techniques) (true downslam vs ragdoll cancel; community)
- [Switchblade Gaming: Jujutsu Shenanigans guide](https://www.switchbladegaming.com/roblox/jujutsu-shenanigans-guide/) (blocking is weak to grabs)
- [Techwiser: All characters in Jujutsu Shenanigans](https://techwiser.com/all-characters-in-jujutsu-shenanigans/) (unblockable, interruptible moves)
- [Destructoid: JJS guide](https://vip-develop.destructoid.com/?p=976163) (Confiscation); [Bloxodes: JJS moves](https://bloxodes.com/wiki/jujutsu-shenanigans/moves) (Chokehold)
- [Deepwoken wiki: Terminology (game)](https://deepwoken.fandom.com/wiki/Terminology_(game))
- [YouTube: How to make a Grab Ability from The Strongest Battlegrounds (tutorial)](https://www.youtube.com/watch?v=jnZWGkMuDxg)

Related: [[The Strongest Battlegrounds Combat Breakdown]] · [[Jujutsu Shenanigans Combat Breakdown]] · [[Deepwoken Combat Breakdown]] · [[Grab System Architecture]] · [[Game Breakdowns MOC]]
