---
tags: [vfx, deepwoken, mantra, elements, flamecharm, frostdraw, thundercall, galebreathe, shadowcast, ironsing, bloodrend, telegraph, status-effects]
source_confidence: medium (colour codes, status visuals and mantra descriptions from the wiki; look and feel observed in one older showcase video)
updated: 2026-11-05
---
# Deepwoken Mantra VFX Language

> [!tldr]
> - Each of Deepwoken's seven attunements has an **official colour code**, used on the telegraph glyphs. **Flamecharm light orange, Frostdraw light blue, Thundercall yellow, Galebreathe green, Shadowcast purple, Ironsing light grey, Bloodrend red**, and **white** for attunement-less or weapon moves (wiki, Telegraphed Attacks).
> - Each attunement also has a **status-effect look** that stays on the victim: burning flames, blue mist (Chill), yellow sparks (Shock and Electrified), green particles (Winded), black stacking particles (Shadowcast drain), metal rods stuck in the body (Ironsing), blood poison and pools (Bloodrend). The VFX keeps telling you who hit whom after the move ends.
> - The world is muted and foggy, so mantras can be bright and saturated. Weapon M1s stay semi-transparent white. **Contrast is budgeted:** big colour means a mantra.
> - **Telegraph glyphs** (a coloured symbol, sometimes a matching outline, plus a sharp sound) mark the attacks that need a specific answer: guard break, homing, high posture, dodge, block, parry, duck, jump, avoid. The glyph's colour shows the element; its shape shows the required answer.
> - Copy the system, not the assets: one hue per element, one persistent status visual per element, glyph shape = answer and glyph colour = source.

Labels: **Wiki** · **Observed** (frames from one showcase video of an older version, 512 px; verify in the current game) · **Rule of thumb**.

## 1. Per-attunement language

| Attunement | Code colour (Wiki) | Gameplay identity (Wiki) | Shapes and motion (Wiki descriptions + Observed) | Status visual on victim (Wiki) |
|---|---|---|---|---|
| **Flamecharm** | Light orange | Damage over time and AoE around or in front of the caster; casts often root or slow the caster | Puffy, opaque fire blobs in a dense sphere (Flame Repulsion), tall bright yellow-white eruption pillars (Fire Eruption), fireballs, burning daggers, flame-coated blade slams, halberd fire warriors | **Burning**: fire engulfs the body, lasts 10 s, can be rolled out early |
| **Frostdraw** | Light blue | Area denial and debuffs; slightly slower | Ice that **forms**: spikes from the ground, waves of ice formations, conjured sabers, clubs, saws and shurikens, birds of ice; an overexposed white-blue beam (Ice Beam) | **Chilled**: blue mist on the body. Frozen and encased states; red ice crystals that explode at 6 stacks or on guard break (a talent) |
| **Thundercall** | Yellow | Speed, stuns, movement; unpredictable | Snapping bolts from the sky onto a ground ring of points (Lightning Strike), orbs, lightning clones, a charged left hand, javelins, a ring of blades; a thunderclap kick | **Shocked**: yellow sparks, 1 s stun that breaks hyperarmor. **Electrified**: also yellow sparks (the wiki flags them as easy to confuse) |
| **Galebreathe** | Green | Movement, projectiles, large AoE; lowers attack speed | Green, often **blocky square particles with white sparkle** (Observed, Rising Wind), vortices, wind rings, gusts from the hands, kicks that throw wind | **Winded**: green particles, slower attacks. **Suffocate**: crosses spinning around the neck, no casting |
| **Shadowcast** | Purple (glyph); VFX is mostly black | Drains Ether to the caster; lower damage; obscures vision | Black ribbons and tendrils that chase targets (Clutching Shadow, Rising Shadow), portals that shoot chains, void orbs, meteors, a giant black sword; the targeted foe gets a **red glow** (Clutching Shadow) | **Black particles that stack per hit**; vision obscured more as stacks grow |
| **Ironsing** | Light grey | Metal rods attach to enemies; enough rods allow an **Iron Pull** (X) | Rods and spikes erupting from the ground, rods raining down, a floating rifle line, caltrops, a metal decoy clone, an iron-spark coat and a conjured greatsword | **Metal rods stuck in the target** (the count is the resource) |
| **Bloodrend** | Red | Long-fight ramp: Blood Poison, Blood Drain, anti-sustain; strong at mid to long range | Blood orbs that leave **blood pools** on the ground, crucifix projectiles, stakes rising from pools, a blood scythe, a blood beam, a blood cyclone; the caster flashes 5 times while charging (Veinbreaker) | Blood poison build-up; pools that strengthen later casts |
| Attunement-less / weapon | White | Weapon crits, Silentheart and similar | White glyphs on greatsword and club criticals | n/a |

Galebreathe's attack-speed debuff and Bloodrend's ramp both have a **visible persistent marker**. Every status that changes how the victim plays gets its own particle signature. The wiki calls out Shock vs Electrified (same yellow sparks) as confusing, which shows the rule: two statuses must never share a look.

## 2. Telegraph glyphs (answer-coded)

| Glyph type (Wiki) | Required answer | Parry / Block / Dodge |
|---|---|---|
| Guardbreak (circle) | Don't block; parry or dodge | yes / no / yes |
| Homing (crosshair; the animation length matches the time to impact) | Any | yes / yes / yes |
| High posture | Block or dodge, not parry | no / yes / yes |
| Dodge | Dodge only (guard breaks if blocked) | no / no / yes |
| Block | Block only | no / yes / no |
| Parry | Parry only | yes / no / no |
| Duck | Crouch or slide under | crouch |
| Jump | Jump over | jump |
| Avoid | Move out of the area | no / no / no |

- **Colour = source element; shape = answer.** Only the Guardbreak and Homing glyphs change colour by element. The others have fixed colours.
- A **"Simple Telegraphs"** setting drops the glyph and keeps the coloured outline, an accessibility and clutter option.
- Every glyph comes with a **sharp, distinct sound**, so the read survives when the glyph is off-screen.
- Examples: level-5 Fire Blade (orange), Ice Smash (light blue), Thunder Kick (yellow), Eclipse Kick (purple) and Iron Slam (grey) are instant guard breaks. Ice Daggers, Shadow Seekers and Fleeting Sparks carry homing glyphs.

## 3. Layering rules worth copying

1. **M1s stay neutral.** Weapon swings are translucent white arcs ([[Deepwoken Combat Breakdown]]), so element colour always means a mantra or a talent proc.
2. **Big VFX, small hitbox, honest timing.** The wiki notes that a hit on a caster removes the mantra's hitbox while the VFX continues. The VFX isn't the hitbox, so build VFX that read as cancelled when they are (dim, desaturate or cut the impact layer).
3. **Element procs on weapon moves** (Flaming Flourish burns, Chilling Flourish leaves ice, flourishes that spawn eruptions or blood pools) reuse the attunement's status visual on M1-tier moves, at smaller scale.
4. **Ground decals are a resource display.** Blood pools, caltrops, ice patches and searing snare marks are both VFX and gameplay state. Give them clear edges and a timed fade.
5. **The red highlight is reserved.** Red character highlight = hyperarmor (true or normal). Yellow stars = Daze. A white flash = movestack. Keep these state colours separate from the element palette, or Bloodrend red will collide with hyperarmor red (a real risk here).

## 4. Extending this vault's Element Themes

[[Element Themes]] has fire, lightning, wind, water, ice and dark. For a Deepwoken-like roster, add:

| Element | Core / body / dark (RGB starting points) | Motion signature | Blending | Label |
|---|---|---|---|---|
| Metal (Ironsing-like) | (255,255,255) sparks / **gunmetal (95,100,115)** (was (170,175,185), 0.04 from block steel) / (45,48,55) | Instant protrusion (spikes and rods appear at full size in 1–2 frames), sparks on contact, no fade-in | Non-additive metal meshes, additive sparks | Rule of thumb |
| Blood (Bloodrend-like) | no rim, no bright core / **matte (130,0,20)** (was (170,10,25), the Bleed status colour) / (45,0,5) | Viscous arcs, gravity-pulled drops, pools that spread then sit | Non-additive only (the pink rims failed the audit) | Rule of thumb |
| Wind (Galebreathe-like) | (255,255,255) / (120,230,120) leaf green / none | Square or blocky particles with sparkle, spirals | Additive, low brightness | Observed + Rule of thumb |

Keep blood and hyperarmor apart: make hyperarmor a **pulsing rim highlight** and blood a **matte, non-additive** body.

Revised 2026-11-05: metal and blood values in this table replaced by the colour-vision-audited tokens from [[Forge Elemental Variants]] §2 (old grey 0.04 from block steel; old blood = Bleed and 0.14 from the hyperarmor rim).

## Common mistakes
- Colour as the only element identifier. Deepwoken pairs colour with motion and a persistent status look.
- Two statuses sharing one look (Deepwoken's own Shock and Electrified problem).
- A telegraph colour that means two things (element *and* answer). Keep shape for answer and colour for source.
- Element-coloured M1s that make every hit look like a mantra.
- Leaving full VFX on an interrupted cast.

## Checklist
- [ ] One hue per element, documented and applied to glyphs.
- [ ] One persistent victim status visual per element, all mutually distinct.
- [ ] Telegraph glyph set: shape = answer, colour = source, with a matching sound and a simple-mode option.
- [ ] State colours (hyperarmor, daze, movestack) reserved and kept off the element palette.
- [ ] Interrupt behaviour for cast VFX.

## Sources
- Deepwoken Wiki (Fandom, MediaWiki API, 5 Nov 2026): [Combat Mechanics, Telegraphed Attacks and Status Effects](https://deepwoken.fandom.com/wiki/Combat_Mechanics) · [Status Effects](https://deepwoken.fandom.com/wiki/Status_Effects) · attunement pages [Flamecharm](https://deepwoken.fandom.com/wiki/Flamecharm), [Frostdraw](https://deepwoken.fandom.com/wiki/Frostdraw), [Thundercall](https://deepwoken.fandom.com/wiki/Thundercall), [Galebreathe](https://deepwoken.fandom.com/wiki/Galebreathe), [Shadowcast](https://deepwoken.fandom.com/wiki/Shadowcast), [Ironsing](https://deepwoken.fandom.com/wiki/Ironsing), [Bloodrend](https://deepwoken.fandom.com/wiki/Bloodrend) · [Talents](https://deepwoken.fandom.com/wiki/Talents)
- YouTube, Surgee: [All Mantras Showcase](https://www.youtube.com/watch?v=L3usd3GH_l0) (30 frames reviewed; older version)
- YouTube, zHenry: [Every Bloodrend mantra showcase](https://www.youtube.com/watch?v=bNY0b3X_vgE) (found in search, not watched)

Related: [[Element Themes]] · [[Deepwoken Mantra Casting Animation]] · [[Deepwoken Combat Audio and UI Cues]] · [[Auras and Charge-ups]] · [[Color and Value for Readable VFX]] · [[Anime PvP VFX MOC]]
