---
tags: [breakdown, movement, deepwoken, tsb, jjs, dash, slide, wall-jump, climb, momentum, anti-run]
source_confidence: medium for Deepwoken and JJS (community wikis read through the MediaWiki API on 5 Nov 2026); low for TSB (thin community wiki, no footage this pass); no values measured by us
updated: 2026-11-05
---
# Movement in Deepwoken TSB and JJS

> [!tldr]
> - **Deepwoken** has the deepest movement set of the three: sprint with **momentum** (about 1.15x over 3 s), **roll** (0.3 s i-frames) and **roll cancel**, **air dash** that counts as a roll, **slide** and **slide-jump** (about 37°), **2 wall-jumps**, **wall-climb** with one air jump after, **ledge hold**. Chasers answer with the **chase attack** and the **air counter**. Talents add double jumps, longer slides and momentum theft.
> - **JJS** keeps movement simple and automatic: double-tap run, **auto-parkour** (vault, climb, slide over debris), **forward dash** (about 25 studs into a jab, 6 s) vs **side/back dash** (about 17.5 studs, steerable, 2 s), **wall hops scaled by HP** (3/2/1), a **landing roll**, and an explicit **anti-run** dash for chasers. Run speed drops to 90% at critical HP.
> - **TSB** movement is mostly the dash family: forward dash, shorter side dash (camera turned 90° + Q), back dash (S + Q). Community tech: **side-dash M1 / hook dash**, **counter dash** (dash through their dash), **loop dash** after an uppercut, **twisted** (Hero Hunter: 4 M1s, step back, front dash ASAP), **wall combo** (M1s into a tree, front dash). The wiki tells players **not to run**.
> - What to copy: Deepwoken's chain caps and air counter, JJS's anti-run and HP-scaled escape, TSB's steerable dash that turns movement into combo routes.

## 1. Deepwoken

| Verb | Rule | Label |
|---|---|---|
| Sprint | Double-tap W or Alt to toggle | Wiki (Movement) |
| Momentum | Over 3 s of running you gain speed, to about 1.15x (the "?" is the wiki's). Thin white trails while it builds; they stop 1 s after full momentum | Wiki |
| Roll | Dodge key; default direction backwards; brief i-frames to most attacks (0.3 s) | Wiki; [[Deepwoken Dodge Roll and Tempo]] |
| Air dash | Roll in the air; any direction (camera-aimed); dodges attacks; touching the ground turns it into a full roll | Wiki (Movement, Combat Mechanics) |
| Air dash into ground | Negates fall damage below about 15% of max HP, otherwise reduces it by about 37% (wiki says it still needs testing) | Wiki (unverified) |
| Crouch | Raises Stealth, enables Assassinations from behind | Wiki |
| Slide | Crouch while running | Wiki |
| Slide-jump | Jump during a slide: about 37° upward, keeps momentum; landing gives a mini-slide where you can change direction (the editor notes it is inconsistent) | Wiki |
| Wall-jump | Jump or air dash while moving toward a wall without facing it; you go away from the wall side; hold W to go diagonally forward; **max 2**, then climbing still works | Wiki |
| Wall-climb | Wall-jump while facing the wall: up and slightly back; then **one air jump** straight up before landing; no wall-jumps while the air jump is available; 2 climbs in water | Wiki |
| Ledge hold | Jump just under an edge to hang; jump (straight up) or move away to let go | Wiki |
| Movement tech | Slide → jump → air dash at the ground at about 37° → roll → repeat | Wiki |
| Momentum tech | A move that roots you, used just before a mini-slide, still carries you forward | Wiki |
| Running attack | M1 while running: more range, slightly longer windup, more endlag, then stops you; feintable only with a mantra | Wiki (Combat Mechanics) |
| Chase attack | A running attack while chasing speeds you up to catch the target | Wiki |
| Air counter | Feint key in the air while the opponent climbs, wall-jumps, uses Wind Step or a vertical mobility mantra: closes the gap, no damage by default (Cut to the Chase adds 10 true damage) | Wiki |
| Duck and Jump telegraphs | Some boss attacks show a glyph meaning "crouch or slide under" or "jump over" | Wiki (PvE only) |

**Movement talents and counters (Wiki, Talents and Status Effects):**

| Name | Effect |
|---|---|
| Kick Off | Short falls do no damage; first wall-jump higher; speed boost after wall-jumping over a wall; about 15% more climb distance (3 s cooldown) |
| Wind Step | Air double jump (leaves a tornado others can use); costs Ether in combat; gale leap when jumping on slopes or cliff edges (1 s cooldown) |
| Arc Module: Leap | Double jump plus hold-to-rise in the Arc Suit; 10 s cooldown, 15 s in combat |
| Rush of Ancients | Dash at max sprint momentum: longer dash, brief invisibility; 8 s cooldown in combat |
| Lithe Step | Roll-cancel while sprinting: brief invisibility and a speed surge, no i-frames; 3 s cooldown |
| Acceleration Points | Back hits with mobility mantras or M1s steal and grant momentum |
| Going Nowhere | When an enemy dodges you, their momentum stops and they can't sprint for 1 s |
| Grounded (status) | Can't jump |
| Dazed (status) | Lower dodge frames, can't sprint |
| Broken Leg (status) | Can't sprint for 30 s |

**Reading:** Deepwoken treats movement as both a fight tool and an escape tool, because it is an open-world permadeath game. Escapes are strong but capped (2 wall-jumps, one climb air jump), and there are explicit counters: the air counter for vertical escapes, Going Nowhere for dodges, Grounded and Dazed as debuffs. Talents that add mobility often cost more in combat.

## 2. Jujutsu Shenanigans

| Verb | Rule | Label |
|---|---|---|
| Run | Double-tap W on PC, or Auto Run in settings on any platform | Wiki (MovementTabs) |
| HP and speed | Walk and run speed scale with health, down to 90% at critical HP | Wiki |
| Auto-parkour | When sprinting into an obstacle: **vault** low objects, **climb** walls and ledges, **slide** under raised gaps. Automatic; keeps momentum | Wiki |
| Forward / still dash | Slides forward winding up a jab, about 25 studs before the punch; 4 blockable damage; extra endlag on block; ragdolls if it hits before half its distance; **6 s** | Wiki |
| Side / back dash | Quick step and slide about 17.5 studs; steerable by turning; usable during ability or M1 startup at the cost of a slightly delayed windup; **2 s** | Wiki |
| Wall hop | Near a wall, moving sideways and forwards, press jump: run along the wall, then jump off; chainable; **3 hops at 100–66% HP, 2 at 66–33%, 1 below 33%** | Wiki |
| Landing roll | Falling from above jump height, press jump just before landing: roll forward a distance that scales with fall height, keeping momentum | Wiki |
| Anti-run | If a target faces away from the chaser to escape, and the chaser's front dash is on cooldown, the chaser gets a "front" side dash usable repeatedly while the cursor stays on the target. Not available if the target turns back or the chaser faces away | Wiki (MechanicsTabs) |
| Ragdoll cancel / evasive | Side dash while ragdolled: get up with about 1 s of i-frames; meter from damage taken and dealt | Wiki |
| Anti-team burst | Hit by 2+ enemies within 1.75 s: side dash for a burst that heals 10 and refills the evasive | Wiki |
| Directional influence | Holding a direction while knocked back shifts travel about 5 studs | Wiki |
| Block | 170° front arc; slower movement; no attacking or dashing | Wiki |

**Community techs (Wiki, Tips & Techs):** wrap-around (forward dash past the block, 180° camera flick, hit the back); side-dashing M1 around the block; turning the forward dash away mid-travel so a blocked dash doesn't land into its punish; M1 range extender (turn the camera about 20° while swinging); uppercut surfing (jump on the target's head during the uppercut for height). The neutral advice: forward dashes are strong but easy to read.

**Reading:** JJS makes traversal cheap and automatic (auto-parkour, auto-run) and puts the skill in the dashes. Escapes shrink as HP drops (fewer hops, slower run), and the anti-run rule gives the chaser a free repeated dash. Together these make running from a losing fight a poor choice.

## 3. The Strongest Battlegrounds

Wiki coverage is thin, so this section is low confidence. Controls come from the existing breakdown ([[The Strongest Battlegrounds Combat Breakdown]]).

| Verb or tech | Rule | Label |
|---|---|---|
| Forward dash | Q | Tutorial captions (via vault) |
| Side dash | Camera turned 90° + Q; shorter | Tutorial captions |
| Back dash | Hold S + Q | Tutorial captions |
| Run | Double-tap W | Store description (via vault) |
| Evasive | Q while ragdolled | Store description |
| Hook dash | Side dash right next to the opponent and attack immediately | Community wiki ("Fun Facts and Tips") |
| Counter dash | Dash into the opponent's dash to end up behind them | Community (via vault) |
| Loop dash | Uppercut, then a 360° dash (curve out and back) to end under the target | Community wiki (Loop Dash); [[Air Combos in TSB JJS and Deepwoken]] |
| Twisted (Hero Hunter) | Four M1s, step back a little, front dash as soon as possible | Community wiki |
| Wall combo | Four M1s into a tree or trash can, then front dash | Community wiki |
| "Do not run" | Running lets others farm kills for ultimates and come after you; block or counter instead | Community wiki |

No reliable TSB dash distances or cooldowns were found in written sources this pass. Frame-step footage when video access returns ([[Frame-Stepping Method for Combat Footage]]).

**Reading:** TSB has almost no traversal verbs. Movement depth is entirely in the dash: steering, camera turns and timing turn one button into several combo routes. That keeps the floor low and the ceiling high, but makes the dash feel and its knockback distances the core balance values.

## 4. Side by side

| Topic | Deepwoken | JJS | TSB |
|---|---|---|---|
| Dodge | Roll 0.3 s, roll cancel | Side/back dash (2 s) | Side/back dash |
| Gap close | Running attack, chase attack, mobility mantras | Forward dash with jab (6 s) | Forward dash |
| Traversal | Slide, slide-jump, wall-jump (2), climb, ledge | Auto vault/climb/slide, wall hops (3/2/1), landing roll | Jump, dash |
| Momentum | Sprint ramp, slide carry, talents | Kept through parkour and landing roll | Not documented |
| Anti-escape | Air counter, Going Nowhere, Grounded, Dazed | Anti-run dash, HP-scaled hops and speed | Social (third parties farm you) |
| Escape tool when comboed | Roll, Vent (Tempo) | Ragdoll cancel meter, anti-team burst | Evasive |

## 5. Take and leave

**Take:**
- Chain caps reset on landing (Deepwoken 2 wall-jumps; JJS hops).
- HP-scaled escape tools (JJS): losing players get less mobile, which ends fights.
- A pursuit-only tool: JJS anti-run or Deepwoken air counter.
- A steerable side dash that can be used during startup (JJS) or curved into routes (TSB loop dash).
- Visible momentum (Deepwoken's white trails) so opponents can read speed.
- Separate cooldowns for forward dash (long) and side dash (short).

**Leave or change:**
- Movement tech that relies on inconsistent behaviour (the wiki itself calls the mini-slide inconsistent). If you add slide-jumps, make them consistent and buffered.
- Hidden momentum bugs as features ("momentum tech") unless you decide on purpose that rooted moves keep velocity.
- Fully automatic parkour in a Deepwoken-style game: it removes a skill expression that players there value. It suits battlegrounds.
- Long wall-runs: none of the three relies on them, and arenas aren't built for them.

## Common mistakes
- Copying wiki numbers without measuring them. All of these come from community wikis; several are marked "needs testing" by their own editors.
- Copying one game's escape tools without its anti-escape tools.
- Treating TSB tech names (loop, twisted) as systems. They are uses of one steerable dash.

## Checklist
- [ ] Our verb list mapped to these references, with gates ([[Combat Movement Tech]]).
- [ ] One pursuit tool and one HP- or chain-based escape cap chosen.
- [ ] Forward and side dash cooldowns separated.
- [ ] TSB dash distances frame-stepped when video access is back.

## Sources
- Deepwoken Wiki (Fandom, MediaWiki API, 5 Nov 2026): [Movement](https://deepwoken.fandom.com/wiki/Movement) · [Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (running attack, chase attack, air counter, telegraph table) · [Talents](https://deepwoken.fandom.com/wiki/Talents) · [Status Effects](https://deepwoken.fandom.com/wiki/Status_Effects)
- Jujutsu Shenanigans Wiki (MediaWiki API, 5 Nov 2026): [Controls & Mechanics](https://jujutsu-shenanigans.fandom.com/wiki/Controls_%26_Mechanics) and its templates `MovementTabs`, `CombatTabs`, `MechanicsTabs` · [Tips & Techs](https://jujutsu-shenanigans.fandom.com/wiki/Tips_%26_Techs)
- TSB community wiki (strongest-battlegrounds-roblox.fandom.com, MediaWiki API): [Loop Dash](https://strongest-battlegrounds-roblox.fandom.com/wiki/Loop_Dash) · [Twisted Tech Hero Hunter](https://strongest-battlegrounds-roblox.fandom.com/wiki/Twisted_Tech_Hero_Hunter) · [Wall Combo](https://strongest-battlegrounds-roblox.fandom.com/wiki/Wall_Combo) · [Fun Facts and Tips](https://strongest-battlegrounds-roblox.fandom.com/wiki/Fun_Facts_and_Tips_about_Strongest_Battlegrounds). The other TSB wiki (the-strongest-battlegrounds.fandom.com) has an empty Tech page.
- Vault: [[The Strongest Battlegrounds Combat Breakdown]] (controls) · [[Jujutsu Shenanigans Combat Breakdown]] · [[Deepwoken Combat Breakdown]]

Related: [[Combat Movement Tech]] · [[Grabs in TSB JJS and Deepwoken]] · [[Game Breakdowns MOC]]
