---
tags: [combat, movement, dash, slide, wall-run, climb, air-dash, momentum, chase, escape, stamina, design]
source_confidence: medium (verb lists and numbers from the Deepwoken and JJS wikis read through the MediaWiki API on 5 Nov 2026; TSB from a thin community wiki; starting values are design choices, labelled)
updated: 2026-11-05
---
# Combat Movement Tech

> [!tldr]
> - Pick a **small set of movement verbs** and give each one a combat job: **dash** (gap close or dodge), **side dash** (reposition, block bypass), **slide** (keep momentum, go under high attacks), **slide-jump** (turn ground speed into air distance), **air dash** (air dodge and recovery), **wall-jump / climb** (escape and height), **sprint momentum** (chase speed), **roll cancel** (trade i-frames for mobility).
> - Every verb needs a **gate**: a cooldown, a charge, a resource (stamina, Tempo, Ether), a **chain cap** (wall jumps until you land) or a **state rule** (not while stunned, blocking or attacking). JJS gates wall jumps by HP (3, 2 or 1); Deepwoken caps wall jumps at 2 and adds the +0.5 s post-cancel roll penalty.
> - **Chase must beat escape over time, and escape must beat chase in bursts.** JJS does this explicitly: its anti-run rule gives a chaser a repeatable dash while the target runs facing away. Deepwoken gives chasers a running chase attack and an air counter against climbing and wall-jumping targets.
> - **Movement into attack** is the core battlegrounds skill: side-dash M1 (hook dash), forward dash into a wall combo, loop dash after an uppercut. Design which attacks a dash can cancel into, and whether the attack keeps the dash's speed.
> - Implementation rule: **the client moves, the server gates and audits** ([[Dodge Dash and I-frames]], [[Slide Wall-run and Climb on Roblox]]). Each verb gets a server-side displacement budget, so the movement monitor knows what is allowed.

## 1. The verb set

Choose verbs for the fight you want. Every extra verb is another thing to animate, validate, balance and teach.

| Verb | Combat job | Typical gate | Reference |
|---|---|---|---|
| Forward dash | Gap close; often ends in an attack | 2–6 s cooldown; no i-frames | JJS: about 25 studs then a jab, 6 s cooldown (Wiki) |
| Side / back dash | Dodge, reposition, block bypass | 1.5–2 s cooldown or 2 charges; short i-frames | JJS: about 17.5 studs, steerable, 2 s cooldown (Wiki) |
| Roll (Deepwoken) | The main dodge; 0.3 s i-frames | Cooldown (unpublished) | [[Deepwoken Dodge Roll and Tempo]] |
| Roll / dash cancel | Cut the endlag and reposition | Removes i-frames from the cancel on; next roll +0.5 s | Deepwoken (Wiki) |
| Sprint | Chase or leave | Stamina drain (if any); breaks on hit | Both games: double-tap W |
| Sprint momentum | Rewards uninterrupted running | Ramps over time; killed by a dodge or hit | Deepwoken: about 1.15x over 3 s (Wiki) |
| Slide | Keep speed through a turn; go under high attacks | Only from sprint; short; ends on low speed | Deepwoken: crouch while running (Wiki) |
| Slide-jump | Long low jump that keeps momentum | Once per slide | Deepwoken: about 37° launch, then a mini-slide (Wiki) |
| Air dash | Air dodge, air recovery, aim with the camera | Counts as the dodge (shares its cooldown) | Deepwoken: Q in the air counts as a roll (Wiki) |
| Double jump | Height, dodging ground attacks | Talent or kit only; costs a resource in combat | Deepwoken Wind Step costs Ether in combat (Wiki) |
| Wall-jump / wall hop | Escape, height, map routes | Chain cap until grounded | Deepwoken 2; JJS 3/2/1 by HP (Wikis) |
| Wall-climb / ledge hold | Height; break line of sight | One climb per contact; one air jump after | Deepwoken (Wiki) |
| Vault / auto-parkour | Keep speed over clutter | Automatic while sprinting | JJS vault, climb, slide over debris (Wiki) |
| Landing roll | Keep momentum after a fall | Timed press before landing | JJS jump just before landing; Deepwoken air dash into the ground reduces fall damage (Wikis) |
| Crouch / duck | Go under high attacks | Must be tagged on the attack | Deepwoken "Duck" telegraph on some boss attacks (Wiki) |

**Starting set for a Deepwoken-style R6 PvP game (design choice):** sprint with momentum, roll with roll cancel, air dash (shares the roll), slide, slide-jump, wall-jump (cap 2), climb and ledge hold. Leave out wall-run as a sustained state at first. Neither reference game has a long Titanfall-style wall-run: JJS has a short run along the wall before the hop, and Deepwoken has jumps and climbs. Add one later only if the maps are built for it.

## 2. Gating: what stops movement spam

| Gate | Use it for | Notes |
|---|---|---|
| **Cooldown** | Dashes, rolls | Simple and readable. Show it in the HUD ([[Cooldown and Status Display]]) |
| **Charges** | Side dashes (2 charges, refill one at a time) | Allows a double dodge without allowing a triple |
| **Stamina** | Sprint, dash, climb ([[Cooldowns Stamina and Resources]]) | Deepwoken has no stamina bar; one meter too many is worse than none |
| **Chain cap until grounded** | Wall-jumps, air dashes, double jumps | Reset only on a server-confirmed landing |
| **HP-scaled cap** | Wall-jumps (JJS 3/2/1) | A losing player is easier to catch: a built-in finishing rule |
| **HP-scaled speed** | Walk and run speed | JJS runs at down to 90% speed at critical HP; Deepwoken says lower HP means slower (Wikis) |
| **Combat surcharge** | Mobility talents and kit moves | Deepwoken talents often have a longer cooldown or an Ether cost in combat (Arc Module: 10 s, 15 s in combat; Rush of Ancients: 8 s in combat) |
| **State rules** | Everything | No dash while stunned, ragdolled (except the evasive), blocking or grabbed ([[Combat State Machine]]) |
| **Debuffs** | Counterplay | Deepwoken: Dazed (lower dodge frames, no sprint), Grounded (no jump), Going Nowhere (dodge kills momentum, no sprint for 1 s), Broken Leg (no sprint) |

Rules of thumb:
- **Gate escapes harder than approaches**, or every losing player runs. Forward dash can be cheap; the back dash and the wall-jump chain should not be.
- **A movement cancel removes defence.** A roll cancel that keeps i-frames forever is permanent invulnerability ([[Dodge Dash and I-frames]]).
- **Resets must be confirmed on the server.** Wall-jump counts reset on landing as the server sees it (a server raycast down), not when the client says so.

## 3. Movement into attack

| Pattern | What happens | Design hooks |
|---|---|---|
| Dash → M1 | The dash's endlag can be cancelled into M1 | Cancel window in move data ([[Input Buffering Cancels and Feints]]); keep the attack's startup |
| Side-dash M1 (hook dash) | Dash beside the target and attack the side or back | Block arc (JJS 170°) makes this work; side hits ignore front block |
| Forward-dash attack | The dash itself ends in a hit | JJS: the jab ragdolls only if the dash had travelled less than half its distance |
| Running attack | Lunge with more range, then a stop | Deepwoken: longer windup and endlag, feintable only with a mantra; chase variant speeds up |
| Loop dash | After an uppercut, dash in a full circle to end under the target | TSB community tech; needs a dash that can be steered |
| Wall combo | Hit into a wall, then forward dash | TSB: four M1s into a tree, then front dash |
| Slide → attack | Momentum tech: a move that roots you still travels during the mini-slide | Deepwoken "momentum tech" (Wiki); decide if this is a feature or a bug |
| Dash during startup | Side dash inside an ability's startup delays the windup slightly | JJS (Wiki) |

**Decide momentum carry per move.** Either attacks keep the movement velocity (fast, slippery, hard to read) or they stop it (readable, Deepwoken's running attack stops you in place). Write a `carriesMomentum` flag into [[Move Data Schema]] rather than leaving it to whatever velocity is left over.

## 4. Movement as defence

| Option | Beats | Loses to |
|---|---|---|
| Roll / side dash with i-frames | Committed attacks, slow ultimates | Delayed hits and feints (rollcatch); read dashes |
| Back dash | Short-range strings | Long lunges, projectiles, chase attacks |
| Jump / double jump | Ground sweeps, low attacks (Deepwoken "Jump" telegraph) | Anti-air, uppercuts, air counters |
| Slide / duck | High attacks tagged as duckable (Deepwoken "Duck" telegraph) | Low attacks, grabs |
| Wall-jump / climb | Ground pressure; breaks line of sight | Air counter (Deepwoken), projectiles |
| Sprint away | Slow characters, no-dash opponents | Chase dash (JJS anti-run), running attacks, third parties |
| Burst evasive | Being comboed | Baited early; long cooldown or meter |

To make height-based defence work, give each attack a height tag (`High`, `Mid`, `Low`) and give movement states a server-side posture (`Low` during slide or duck, `Air` when airborne). The server checks the pair in `applyHit`. Without the tag, a slide is only a visual. Deepwoken uses duck and jump tags on boss attacks only, shown with a glyph; in PvP it relies on rolls and parries ([[Boss Telegraphs and Fairness]]).

## 5. Chase vs escape balance

The failure mode in battlegrounds games is running: a losing player sprints away, heals, and comes back. TSB's wiki advice is literally "don't run", because others will farm ultimates and come after you. Tools that keep chasing viable:

1. **Pursuit tools that only work in pursuit.** JJS anti-run: if a target faces away and the chaser's forward dash is on cooldown, the chaser gets a repeatable "front" side dash while the camera stays on the target. Deepwoken: chase attack (speed boost into the running attack) and air counter (closes the gap to a climbing or wall-jumping target, no damage).
2. **Escape caps.** Wall-jump caps, HP-scaled wall-jump counts, slower speed at low HP.
3. **Hit kills momentum.** Taking a hit resets sprint momentum; Deepwoken's Going Nowhere also kills it on a dodge.
4. **No out-of-combat regen while tagged.** Combat tag disables health regen or makes it slow ([[Status Effects]]).
5. **Escapes are legitimate, too.** Deepwoken is a permadeath game where running from a fight you can't win is expected ("crucial" in the Movement page's words). There, escape tools stay strong and the chaser's tools are mantras and talents.

Pick the game's stance: in an arena fight, chase wins; in an open-world permadeath game, a good escape should be possible but cost resources.

## 6. Starting values (design, untested)

```lua
--!strict
-- ReplicatedStorage/Combat/MovementTuning.luau  (UNTESTED; starting values, tune in play)
return {
	walkSpeed = 16, sprintSpeed = 24,          -- Roblox default WalkSpeed is 16
	momentum = { rampTime = 3.0, mult = 1.15 }, -- Deepwoken-like (Wiki)
	hpSpeedFloor = 0.9,                         -- JJS: 90% at critical HP (Wiki)
	sideDash = { distance = 15, time = 0.22, cooldown = 2.0, iframes = 0.25 },
	forwardDash = { distance = 22, time = 0.30, cooldown = 4.0, iframes = 0 },
	slide = { minEntrySpeed = 20, boost = 1.3, time = 0.8, endSpeed = 14 },
	slideJump = { angleDeg = 37, maxVertical = 45 }, -- 37 deg from the Deepwoken wiki
	airDash = { distance = 12, time = 0.2, sharesRollCooldown = true },
	wallJump = { maxChain = 2, kickOut = 30, kickUp = 45 },
	climb = { height = 9, perContact = 1, airJumpsAfter = 1 },
	wallRun = { enabled = false, maxTime = 1.0 },
	budgetMargin = 1.3,                          -- server displacement allowance
}
```

## Common mistakes
- Adding every verb because one game has it. Each verb needs an animation set, server budget, counterplay and a tutorial step.
- No chain cap on wall-jumps or air dashes, so players climb anything and never land.
- Movement cancels that keep i-frames, or dash spam with no cost.
- Slides and ducks with no attack-height tags on the server, so they look like a dodge and aren't one.
- Escapes stronger than pursuit in an arena game; chasers give up and the server fills with runners.
- Resetting jump or dash counts from a client claim of "I landed".
- Movement that ignores HP and debuffs, so a dying player is as mobile as a healthy one.

## Checklist
- [ ] Verb list written, each with a combat job, gate and counter.
- [ ] Cooldowns, charges and chain caps in data; resets confirmed on the server.
- [ ] Cancel rules from movement into attacks (and back) in move data, with `carriesMomentum`.
- [ ] Attack height tags and server posture states if slides or jumps should dodge.
- [ ] At least one pursuit tool and one escape cap.
- [ ] Each verb has a server displacement budget ([[Slide Wall-run and Climb on Roblox]]).
- [ ] Animation and readability pass ([[Animating Movement Tech on R6]], [[Dash and Movement Trails]]).

## Sources
- Deepwoken Wiki (Fandom, MediaWiki API, 5 Nov 2026): [Movement](https://deepwoken.fandom.com/wiki/Movement) (sprint momentum, roll, air dash, slide-jump 37°, wall-jump cap 2, climb, ledge hold, movement and momentum tech) · [Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (running and chase attack, air counter, Duck and Jump telegraphs) · [Talents](https://deepwoken.fandom.com/wiki/Talents) (Kick Off, Wind Step, Arc Module: Leap, Rush of Ancients, Lithe Step, Going Nowhere) · [Status Effects](https://deepwoken.fandom.com/wiki/Status_Effects) (Dazed, Broken Leg)
- Jujutsu Shenanigans Wiki (MediaWiki API, 5 Nov 2026): [Controls & Mechanics](https://jujutsu-shenanigans.fandom.com/wiki/Controls_%26_Mechanics) (templates MovementTabs, CombatTabs, MechanicsTabs: dash distances and cooldowns, wall jumps by HP, auto parkour, anti-run, block arc) · [Tips & Techs](https://jujutsu-shenanigans.fandom.com/wiki/Tips_%26_Techs)
- TSB community wiki (MediaWiki API): [Loop Dash](https://strongest-battlegrounds-roblox.fandom.com/wiki/Loop_Dash) · [Wall Combo](https://strongest-battlegrounds-roblox.fandom.com/wiki/Wall_Combo) · [Fun Facts and Tips](https://strongest-battlegrounds-roblox.fandom.com/wiki/Fun_Facts_and_Tips_about_Strongest_Battlegrounds) (hook dash, "do not run")
- LihFolk Vault V2: Parkour Moves - Vault, Ledge Grab, Mantle and Wall-Run (chain caps, move budgets)

Related: [[Movement in Deepwoken TSB and JJS]] · [[Movement Feel - Leniency Camera and Momentum]] · [[Deepwoken Dodge Roll and Tempo]] · [[Combat Systems MOC]]
