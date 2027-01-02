---
tags: [combat-animation, deepwoken, mantra, casting, abilities, r6, windup, feint, reference]
source_confidence: medium (windups and action descriptions from the wiki; pose readings come from one showcase video, so they're observations)
updated: 2026-11-05
---
# Deepwoken Mantra Casting Animation

> [!tldr]
> - Deepwoken mantras (Ether-cost abilities) use a small set of **body archetypes**: weapon-coat slam, lunge-grab, palm or hand push, gesture-then-conjure, finger snap, stomp, leap-and-slam, kick, charge-and-release, summoned ring, conjured weapon and dash-slash. The element changes the **VFX**, not the body mechanics.
> - Mantra **windups are mostly 0.45–0.7 s**, ranging from 0.35 s to 1.6 s, and **cooldowns are 8–20 s** (wiki, about 90 mantras across 7 attunements). That's well above human reaction time (about 0.19–0.27 s, per SpidersDW). A mantra is meant to be read and answered, and the threat comes from **feinting** it.
> - Every windup works as both a threat and a bluff. Mantra feints (M2 during windup) spend the Ether but not the cooldown, and **loud, obvious startups bait best** (wiki: Gale Lunge, Fire Blade). So startups must be **readable and identical whether they're about to hit or about to be cancelled**.
> - A **sound cue during the cast** marks the perfect-cast moment: clicking on it casts faster. Some talents also reward a well-timed M1 before the cast.
> - The animation keeps playing when the caster is hit, but **the hitbox is removed**. Animate the cast so the interrupt still reads.

## 1. Casting archetypes (paraphrased from wiki action descriptions)

| Archetype | Body read | Deepwoken examples | R6 posing notes |
|---|---|---|---|
| **Weapon-coat slam** | Raise the weapon, it ignites or ices over, then an overhead slam into the ground | Fire Blade, Ice Smash (club conjured), Iron Slam (spiked rod) | Long coil hold at the top. Most guard-break variants (level 5) live here. See [[Heavy and Critical Attacks]] |
| **Lunge-grab** | Forward lunge with one hand out; on hit, lift and slam | Flame Grab, Jolt Grab (left hand charged), Clutching Shadow (lifts the target, then slams) | Hand leads the silhouette. Branch on hit or whiff |
| **Palm or hand push** | Planted stance, one or both palms thrust forward | Fire Palm (cone), Air Force (both hands), Fire Gun (repeated clicks) | Short windup, strong torso lean into the push |
| **Gesture, then conjure** | A quick hand gesture spawns objects that then launch | Fleeting Sparks (3 orbs), Wind Forge (4 projectiles), Ice Daggers, Crimson Rain, Scarlet Cyclone | The gesture is the tell. Objects appear on a marker and fire on a second marker |
| **Finger snap** | Small, quick motion with a big result | Lightning Clones, Shadow Seekers | The tiny motion hides the threat, so the VFX or sound must carry the read |
| **Swipe** | Sweep of the right hand | Shadow Chains (portals), Shadow Eruption (sphere) | Wide arc. Good for feints |
| **Stomp** | Lift one leg and stamp; the effect travels along the ground | Ice Eruption (right leg, 3 waves), Metal Eruption (spikes forward) | Weight shift onto the support leg. Ground VFX travels from the foot |
| **Leap-and-slam** | Jump, hang, dive down into an AoE | Lightning Impact, Heavenly Wind, Metal Kick (axe kick), Vicious Descent | Airborne hang = readable "dodge me" window |
| **Kick** | Martial kick carrying the element | Thunder Kick (left side-kick, thunderclap sound), Tornado Kick, Eclipse Kick (slow axe kick, ragdolls) | Chamber pose, then snap. The slow axe kick is a guard-break or dodge threat |
| **Charge, then release** | Crouch or brace while energy builds, then burst | Flame Repulsion, Veinbreaker (body flashes 5 times, block-breaks at full charge), Updraft (ready, then spin) | Loop the charge pose. Flash per charge tier ([[Auras and Charge-ups]]) |
| **Summoned ring** | Caster is still; constructs appear around them or a point | Burning Servants (6 halberd warriors), Frozen Servants, Storm Blades, Warden's Blades (4 ice swords orbit, then fire) | The caster pose is less important than the spawn order |
| **Conjured weapon** | Form a temporary weapon, then swing it | Ice Blade (2 sabers), Shade Bringer (big black sword), Bloodedge (blood scythe), Metal Armament (greatsword follows your M1s) | Hand-to-weapon materialise on a marker. The weapon arc reuses M1 timing |
| **Dash-slash** | Burst forward with one or several slashes | Lightning Blade, Dark Blade (3 cuts), Razor Blitz, Twister Kicks, Gale Lunge | Root motion via velocity ([[Root Motion vs Velocity in Roblox]]) |
| **Lean-and-lock** | Root in place, lean forward and emit | Shadow Roar (cloud), Scarlet Cannon (in the air, continuous beam) | Committed pose = punish window |
| **Grab-throw** | Grab, spin, toss | Champion's Whirlthrow (360° spin), Iron Hug (squeeze, then send away) | Paired animation. Needs welded or aligned victim playback |

Attunement tendencies (wiki attunement descriptions): **Flamecharm** casts tend to **root or slow the caster** and hit around or in front of them. **Galebreathe** and **Thundercall** move the caster (dashes, leaps). **Frostdraw** is a bit slower and deliberate. **Bloodrend** lacks close-range, low-windup casts. **Shadowcast** and **Ironsing** use summons and attachments (tendrils, rods).

## 2. Timing data

| Measure | Value | Label |
|---|---|---|
| Typical mantra windup | 0.45–0.7 s | Wiki (attunement pages, per mantra) |
| Fastest listed | 0.35 s (a Thundercall mantra); 0.375 s initial (a Flamecharm channel) | Wiki |
| Slowest listed | 1.6 s (a Galebreathe base variant); 1.2 s (an Ironsing mantra); 1.1 s Flame of Denial with 0.9 s endlag | Wiki |
| Endlag, where listed | 0.2–0.3 s typical; some mantras have none, others over 1 s | Wiki + Guide (SpidersDW) |
| Cooldowns | 8–20 s typical; a few at 30 s or 120 s | Wiki |
| Multi-hit spacing | 0.04–1.0 s between hits | Wiki |
| Upgrades that change timing | Vacuum Punch talent: +0.1 s windup. Windup Battery: after 3 Thundercall hits in a row, −10% windup on the next mantra. Some modifiers change windup | Wiki |
| Weapon M1 reference | Uppercut "windup speed 0.9" for every weapon; swing speed 0.6 (heavy) to about 0.98 (fast dagger) | Wiki + Guide |

Takeaway for an anime R6 game: put ordinary abilities at **0.45–0.7 s startup** so they can be answered by reaction. Keep sub-0.4 s startups for low-damage or follow-up moves. Use 1 s and longer only with hyperarmor, a telegraph glyph, or as a combo ender. Cross-check [[Combat Animation Timing]].

## 3. Animation rules that come from the mechanics

1. **The feint window is the windup.** A mantra can be cancelled any time before release, so the first 60–80% of the windup has to look identical on the real cast and the bluff. Don't put the "point of no return" pose early.
2. **Cancelling an M1 into a mantra** is allowed during the weapon pull-back. Make the M1 pull-back blend cleanly into every mantra startup (0.08–0.12 s fades; see [[Animation Priorities Blending and Layering in Roblox]]).
3. **Interrupted casts keep animating but deal no damage.** On our side, stop the hitbox and fade the VFX intensity on interrupt, so the victim sees a "dud" rather than a phantom hit.
4. **Perfect-cast cue.** Put a sound marker (a rising chime or breath) about 0.1–0.15 s before release, and accept a click within a window around it to shorten the cast. That gives casters a skill rhythm, the way Deepwoken does.
5. **Movestack flash.** When a queued move fires right after the previous animation, Deepwoken flashes the character white. A short Highlight pulse does the same job in R6 and tells the opponent a chained move is coming.
6. **Charge tiers are visible.** Veinbreaker's five flashes are a clean model: one flash per charge step, and the final step unlocks block-break.

## 4. R6 build sketch

- Rig: R6, poses in Styl ([[Styl Workflow - Ability with VFX]]). Markers: `CastStart`, `FeintLock` (the latest point a feint is allowed), `Spawn`, `Release`, `Hit`, `End` ([[Markers for Hitboxes and VFX]]).
- Server: the windup timer runs from data, not markers ([[Hit Timing - Markers vs Timers]]). A feint request is valid only before `FeintLock` time. Ether is spent on cast, and the cooldown starts only on `Release`.
- Client: plays the animation and cast VFX at once for the caster, and replicates through hints ([[Client-side VFX Replication Pattern]]).

## Common mistakes
- A bluff startup that looks different from the real one, so feints become pointless.
- Sub-0.3 s high-damage mantras: unreactable, and they win parry trades outright.
- Committing the hitbox on an early marker, so feints can't happen.
- Leaving the full cast VFX playing after an interrupt, so victims think they were hit.
- Each element getting a new skeleton instead of reusing archetypes.

## Checklist
- [ ] Archetype chosen per ability; element applied only through VFX and sound.
- [ ] Windup in the 0.45–0.7 s band unless deliberately fast or slow.
- [ ] `FeintLock` marker and server-side feint deadline.
- [ ] Perfect-cast sound marker and window.
- [ ] Interrupt behaviour: hitbox off, VFX dimmed.
- [ ] Charge tiers flash.

## Sources
- Deepwoken Wiki (Fandom, MediaWiki API, 5 Nov 2026): [Flamecharm](https://deepwoken.fandom.com/wiki/Flamecharm) · [Frostdraw](https://deepwoken.fandom.com/wiki/Frostdraw) · [Thundercall](https://deepwoken.fandom.com/wiki/Thundercall) · [Galebreathe](https://deepwoken.fandom.com/wiki/Galebreathe) · [Shadowcast](https://deepwoken.fandom.com/wiki/Shadowcast) · [Ironsing](https://deepwoken.fandom.com/wiki/Ironsing) · [Bloodrend](https://deepwoken.fandom.com/wiki/Bloodrend) · [Mantras](https://deepwoken.fandom.com/wiki/Mantras) · [Combat Mechanics](https://deepwoken.fandom.com/wiki/Combat_Mechanics) (Magic Basics, Mantra Feinting) · [Terminology](https://deepwoken.fandom.com/wiki/Terminology_(game)) (Movestack)
- YouTube, Surgee: [All Mantras Showcase](https://www.youtube.com/watch?v=L3usd3GH_l0) (frames sampled; older game version)
- YouTube, Akashi: [Why Your Mantra Feints Are Useless](https://www.youtube.com/watch?v=HyN6MC3Ylxk) (vary which mantra you feint; heavies need quick mantras)
- YouTube, SpidersDW: [Top 5 PvP Mechanics](https://www.youtube.com/watch?v=ijaYMFGxQVY) · [240 vs 60 FPS](https://www.youtube.com/watch?v=7KouRKzjTj0)

Related: [[Deepwoken Mantra VFX Language]] · [[Deepwoken Parry Feint and Posture Numbers]] · [[Anticipation Contact Follow-through]] · [[Posing and Silhouette on R6]] · [[Combat Animation MOC]]
