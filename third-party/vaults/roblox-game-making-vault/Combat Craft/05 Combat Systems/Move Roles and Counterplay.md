---
tags: [combat, abilities, kit-design, counterplay, frame-data, roles, cooldowns, combos, design]
source_confidence: medium (role examples from TSB/JJS/Deepwoken wikis read 2026-11-05; frame targets are rule of thumb built on the vault's balancing notes; Riot counterplay principle from its dev post)
updated: 2026-11-05
---
# Move Roles and Counterplay

> [!tldr]
> - Give every move **one primary role**: starter, extender, ender, mobility, defensive/counter, zoning or setup. A second role is allowed only if it is weaker than a dedicated move's.
> - Every move gets a **counterplay contract** with three parts: a **readable startup** (animation + VFX + SFX tell), a **punishable recovery** (on block or on whiff), and a **named answer** (parry, block, dodge, jump, or "don't press"). If you can't fill all three, the move needs a hard condition instead.
> - **Cooldowns create vulnerability windows.** After a kit spends its starter and its counter, the opponent should know it and press. Show cooldowns and keep the defensive move long enough that baiting it out is a real strategy.
> - **Combos: fun but capped.** One launch, one bounce, one ender per combo; damage scaling (×0.92 per hit, floor 40% in [[Combo Scaling Resets and Air Combos]]); target **25–35% HP per opening** from a full route.
> - Tag every move with JJS-style properties (blockable / unblockable / 360-blockable, interruptible, bypasses ragdoll, melee / projectile, armor) so counterplay is data, not folklore.

Revised 2026-11-05: guard breaks need ≥ 0.46 s startup at 150 ms (was 0.45 s), per [[Top 50 Rules]] #30 ([[Kit Showcase]] #7).

Revised 2026-11-05: punish contract now states the vault margin (≤ −0.23 s on the last active frame) from [[Combat Balancing Numbers]].

Labels: **[Wiki]** Fandom wikis · **[Riot]** official dev post · **[Rule of thumb]**.

## 1. The seven roles

| Role | Job | Must have | Must not have | Startup (s) | On block | Cooldown band (s) | Example |
|---|---|---|---|---|---|---|---|
| **Starter** | Open a combo from neutral | Hitstun long enough to link into M1s (+0.1 s latency margin) | Safety on block | 0.25–0.40 | −0.25 to −0.45 | 10–15 | TSB Garou Flowing Water: lunge, then locked multi-hit [Wiki] |
| **Extender** | Lengthen a combo already in progress | Fast startup (≤0.2 s), works on stunned/airborne targets | Strong neutral use (easy to see coming, short range) | 0.12–0.20 | −0.3 to −0.5 | 12–18 | TSB Saitama Consecutive Punches (hits ragdolled players) [Wiki] |
| **Ender** | Cash out: big damage, knockdown, spacing or wall/air setups | A clear end state (ragdoll, knockdown, launch away) | A free follow-up into another full combo | 0.35–0.55 in neutral; faster when comboed into | very − or guard break | 15–20 | TSB Saitama Normal Punch (30%, ragdoll) [Wiki] |
| **Mobility** | Close or open distance; choose when to fight | Clear direction, a cost (cooldown, stamina, a weak endpoint) | Both engage and escape with no cooldown (Riot mobility rule) | 0.05–0.15 | n/a | 6–14 or charges | JJS air Crushing Blow feint used as a hop [Wiki] |
| **Defensive / counter** | Steal the turn back | A visible stance, a window ≤0.6 s, whiff recovery | Universal coverage (beats grabs, projectiles and unblockables alike) | 0.05–0.10 | n/a | 15–20 | JJS Vessel Manji Kick: 0.6 s window, 20 s CD [Wiki]; TSB Garou Prey's Peril [Wiki] |
| **Zoning** | Control space at range | Travel time or a delay (dodgeable), falloff past 30 studs | Hitscan at full damage | 0.3–0.6 | − | 8–15 | Deepwoken ranged mantras: falloff from 30 studs, full ranged resist at 60 [Wiki] |
| **Setup / trap** | Change the next exchange (trap, buff, debuff, terrain) | A visible object or status; a cost to place | Damage and control in the same cast | 0.3–0.8 | n/a | 15–25 | Deepwoken Frostdraw barriers; status mantras like wind slow [Wiki] |

Notes:
- **Starter vs extender** is the most important split. If the extender is also a good starter, players open with it and the kit collapses to one button.
- **Counters are the cheapest damage per cooldown second** in both TSB and JJS kits (computed in [[Power Budget and Kit Balancing]]); their value is the turn steal, not the damage.
- **Hybrids**: allowed, but the second role is weaker. Example: Sable's Gale Step is a starter that also closes 14 studs, so Sable gets no separate dash skill ([[Move Sheet Template]]).

## 2. The counterplay contract

Riot: the stronger the effect, the more counterplay it needs [Riot]. For each move, fill this:

| Field | Question | Good answer | Bad answer |
|---|---|---|---|
| **Tell** | What tells the defender it's coming, and when? | Distinct windup pose + glyph/colour + windup SFX, all starting at t = 0 | "Fast animation, no VFX until it hits" |
| **Startup** | Is it reactable at 150 ms ping? | ≥0.30 s for a move that wins outright; ≥0.46 s for guard-breaks ([[Choosing Parry and Feint Values for Roblox]]) | 0.15 s unblockable |
| **Answer** | Which defensive verb beats it? | One or two named verbs: parry / block / dodge / jump / crouch / walk away / interrupt | "Nothing" or "everything" |
| **Punish** | What happens if the defender guesses right? | Negative on block by at least the fastest M1 startup + 0.05 s (≤ −0.23 s on the last active frame); whiff recovery ≥0.4 s | Safe on block and on whiff |
| **Condition** (if no punish) | When can't it be used? | Only after a hit confirm, only airborne, only near a wall | Always available |

### Answer matrix (decide on purpose)

Mark which defensive verb beats each move type in your game. Each row needs at least one ✔ and at least one ✘ [Rule of thumb, built on [[Feint and Mix-up Design Across Games]]].

| Move type | Block | Parry | Dodge / roll | Jump | Counter skill | Interrupt (hit in startup) |
|---|---|---|---|---|---|---|
| M1 / fast strike | ✔ | ✔ | ✔ | ✘ | ✔ | — |
| Heavy / crit | ✔ (chip, posture) | ✔ | ✔ | ✘ | ✔ | ✔ |
| Guard-break / unblockable | ✘ | ✔ or ✘ (pick one) | ✔ | depends on hitbox | ✔ | ✔ |
| Grab / command grab | ✘ | ✘ | ✔ | ✔ | ✘ | ✔ |
| Low sweep | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |
| Projectile | ✔ | ✔ (reflect?) | ✔ | sometimes | depends (JJS counters split melee vs bullet) | ✘ |
| Multi-hit barrage | ✔ | per hit | ✔ | ✘ | ✔ | ✔ |
| Counter stance | n/a: **don't attack**; grab beats it | | | | | |

The JJS wiki tags make this explicit per move: blockable, 360-blockable, semi-blockable, unblockable, interruptible, bypasses ragdoll, melee vs bullet, bullet armor, no evasive [Wiki]. Copy that vocabulary into the move sheet.

### Telegraph by answer

Deepwoken tells the defender **which verb to use** through the glyph shape and colour ([[Deepwoken Mantra VFX Language]], [[Deepwoken Mechanics Reference]]). Do the same: one VFX/SFX family per answer, e.g. red flash = unblockable (dodge or parry), purple ring = grab (dodge or jump), ground ring = sweep (jump). See [[Color and Value for Readable VFX]].

## 3. Cooldown economy and windows of vulnerability

- **Long cooldowns make windows.** If the counter has a 15–20 s cooldown, the opponent who baits it gets 15–20 s of free pressure. That's the point: it rewards reads. Show it in the HUD ([[Cooldown and Status Display]]).
- **Stagger the kit.** Starter 10–15 s, extender 12–18 s, ender 15–20 s, counter 15–20 s, so a kit has its full route about every 15–20 s and partial routes in between. TSB skills cluster at 10–20 s and JJS at 14–20 s [Wiki].
- **The kit should run dry.** After a full route the attacker has only M1s, dash and maybe one skill. If a kit can loop its route faster than the combo-drop time, it's an infinite with extra steps (see "Loops" in [[Combo Scaling Resets and Air Combos]]).
- **Feinting a skill should cost something.** JJS Vessel's free cancel has its own 2 s cooldown; Deepwoken mantra cancels keep the mantra off cooldown but still spend Ether [Wiki]. Free feints with no cost are a latency exploit ([[Feint and Mix-up Design Across Games]]).
- **Whiff vs block vs hit cooldown.** Pick one rule and write it down: full cooldown on cast (simple); or refund part on whiff of a starter (anti-frustration); or refund on hit (aggression). See [[Cooldowns Stamina and Resources]].
- **Global cooldown 0.2–0.4 s** between skills stops frame-perfect stacking ([[Cooldowns Stamina and Resources]]).

## 4. Combo routes that are fun but capped

Design 2–3 **named routes** per kit, not one. Each route trades something.

| Route type | Shape | Trade |
|---|---|---|
| Bread-and-butter | Starter → M1 ×3 → ender | Easy, mid damage, uses 2 skills |
| Max damage | Starter → M1 ×3 → extender (launch) → air M1 ×2 → ender | Uses 3 skills; leaves the kit dry |
| Positional | Starter → M1 ×3 → wall-splat ender | Less damage, sets up a wake-up mix-up |
| Resource-saving | M1 ×3 → ender | Low damage, keeps starter for neutral |

Caps (all in [[Combo Scaling Resets and Air Combos]] and [[Launchers and Air Combo System]]):
- One launch, one ground bounce, one wall bounce per combo.
- Damage scaling per hit with a floor; hitstun decay; a combo time or hit cap.
- An escape tool on a long cooldown (TSB evasive / ragdoll cancel, JJS ragdoll escape), so a combo can be broken at a cost ([[Reference Game Comparison]]).
- Get-up i-frames after knockdown ([[Ground Slams Bounces and OTG]]).
- Target: a full max-damage route deals **25–35% HP after scaling** (3–4 openings to kill) [Rule of thumb]. The TSB community clips "true combos" much higher; our Deepwoken-style pacing wants more neutral.

## 5. Mix-up coverage per kit

Each kit needs at least: one move that beats **block** (guard break or grab), one that beats **parry** (feintable move, delay, multi-hit, or grab), and one that beats **dodge** (a late-active or tracking hitbox, or a delayed second hit like JJS Divergent Fist's lagging impact [Wiki]). Without all three, a defender holds one button. Grabs: [[Grab System Architecture]], [[Grabs in TSB JJS and Deepwoken]].

## Common mistakes

- An extender that also works as a starter, so the kit is one button.
- A counter that beats everything (melee, projectiles, grabs, unblockables).
- Unblockable + fast + safe on whiff. Pick at most one.
- No tell on the strongest move "because it should feel instant".
- Cooldowns shorter than the time to finish a route, so routes loop.
- Combo routes that only work at 0 ms ping (hitstun gap under the 0.1 s latency margin; see [[Combat Balancing Numbers]]).
- Free skill feints with no cost.
- VFX that hide the attacker's windup pose.

## Checklist

- [ ] Each move has one primary role; hybrids are weaker in their second role.
- [ ] Tell, startup, answer, punish (or condition) filled for every move.
- [ ] Answer matrix decided; each row has a ✔ and a ✘.
- [ ] Kit beats block, parry and dodge with at least one move each.
- [ ] Cooldowns staggered; full route every 15–20 s; kit runs dry after a route.
- [ ] Named routes written with damage after scaling (25–35% target).
- [ ] Routes tested at 150 ms with [[Training Dummies for Combat Testing]].

## Sources

- Wikis via MediaWiki API (2026-11-05): [TSB Hero Hunter](https://the-strongest-battlegrounds.fandom.com/wiki/Hero_Hunter) · [TSB The Strongest Hero](https://the-strongest-battlegrounds.fandom.com/wiki/The_Strongest_Hero) · [JJS Vessel](https://jujutsu-shenanigans.fandom.com/wiki/Vessel) · [JJS Characters](https://jujutsu-shenanigans.fandom.com/wiki/Characters) · [Deepwoken Mantras](https://deepwoken.fandom.com/wiki/Mantras)
- Riot (Scruffy): [Quick Gameplay Thoughts: May 14](https://www.leagueoflegends.com/en-us/news/dev/quick-gameplay-thoughts-may-14/) · [May 28](https://www.leagueoflegends.com/en-us/news/dev/quick-gameplay-thoughts-may-28/)
- [Dustloop: Using Frame Data](https://dustloop.com/w/Using_Frame_Data)
- LihFolk Vault V2: Genre Playbook - Battlegrounds and Arena Fighters (combo escape rules)

Related: [[Ability Kit Design Principles]] · [[Power Budget and Kit Balancing]] · [[Move Sheet Template]] · [[Hitboxes vs Hurtboxes and Reach]] · [[Stun Hitstun and Knockback]] · [[Combat Systems MOC]]
