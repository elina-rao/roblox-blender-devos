---
tags: [level-design, arena, pvp, map, melee, spacing, cover, verticality, spawns, readability, performance, roblox]
source_confidence: medium-low (sizes are derived from this vault's movement numbers and a Monte Carlo we ran, labelled Computed; cover and balance rules from The Level Design Book and the LihFolk level-design notes; reference-game facts from Fandom wikis read through api.php on 2026-11-05; nothing here has been playtested)
updated: 2026-11-05
---
# PvP Arena Design for Melee

> [!tldr]
> - **Size the arena from your movement numbers, not by eye.** Our tuning ([[Combat Movement Tech]]): sprint 24 studs/s, side dash 15, forward dash 22, enders and throws 20–30 studs. A 1v1 arena about **96 studs across** puts a wall within reach of a 20–30 stud ender from **about a quarter to a third** of random positions **[Computed]**. That is enough for wall combos to matter without every exchange ending at a wall.
> - **Melee wants open floors with a few strong features, not clutter.** Every prop is a camera hazard, a dash snag and a hitbox query cost. Use **full-height cover** (8+ studs) where projectiles need breaking up, keep the 4–6 stud "chest-high" band out of fight zones, and space features at least one forward dash apart.
> - **Walls are a reward, so make them deliberate.** Mark which surfaces count for splats (`SplatWall`), which can be climbed, and which are boundaries players may not climb (`NoParkour`). Details in [[Walls Ledges and Hazards in Combat]].
> - **No position should beat its mirror.** Use mirror symmetry for teams and rotational symmetry for free-for-all. No single ledge should see the whole arena, and no spawn exit should be visible from another spawn.
> - **The floor is a VFX canvas.** Keep it mid-value, low-saturation and low-frequency, so telegraphs, craters and dash trails read on it. Run the greyscale test from [[Lighting for Combat Readability]].
> - The **starter spec** (section 9) gives a 96-stud ranked duel ring, a 128 × 96 team arena and a 400 × 400 open server, each with walls, spawns, height and part budgets.

Revised 2026-11-05: melee reach changed from 6–12 to 4.5–11.5 studs, the reach tiers in [[Hitboxes vs Hurtboxes and Reach]].

Labels: **[Computed]** (our arithmetic or simulation) · **[LDB]** (The Level Design Book) · **[LihFolk]** (read-only LihFolk Vault V2) · **[Wiki]** (game wikis) · **[Docs]** (Roblox creator docs) · **[Rule of thumb]**.

## 1. Start from the numbers

Collect these before the blockout. Everything else in this note is derived from them.

| Number | Our value | Source |
|---|---|---|
| Walk / sprint | 16 / 24 studs/s | [[Combat Movement Tech]] (16 is the Roblox default `WalkSpeed`) |
| Side dash / forward dash | 15 / 22 studs | MovementTuning starting values |
| Melee reach (M1 to heavy) | 4.5–11.5 studs (reach tiers) | [[Hitboxes vs Hurtboxes and Reach]] |
| Standard ender knockback | 20–30 studs | [[Knockback Feel]], [[Throw Feel and Wall Impacts]] |
| Ultimate / wall-carry throw | 35–60 studs | [[Throw Feel and Wall Impacts]] |
| Jump height | about 7 studs | Roblox default **[Docs]** |
| Launcher height | 15–30 studs | [[Launchers and Air Combo System]] |
| Climb height / wall-jump chain | 9 studs / 2 jumps | MovementTuning |
| R6 body | about 5 studs tall, 2 × 2 × 1 root | [[Slide Wall-run and Climb on Roblox]] |

Derived sizes **[Computed / Rule of thumb]**:

| Measure | Formula | Our number |
|---|---|---|
| Neutral spacing band | reach to reach + forward dash | 8–30 studs. This is where footsies happen ([[Spacing Footsies and Whiff Punishing]]) |
| Duel spawn separation | 2.5–3 s of sprint | 60–72 studs. Long enough to read the opponent, short enough not to stall |
| Duel arena radius | 1.6–2 × standard ender | 45–55 studs |
| Gap between features | at least one forward dash | 22+ studs in fight lanes, so dashes and enders resolve in open space |
| Clear height over the fight floor | jump + launcher + camera margin | 35+ studs (LihFolk says at least 30 for enclosed arenas) |
| Main passage width | more than a side dash plus a body, more than one AoE | 16+ studs. Below that, one sweep hits a whole team |

## 2. How often a wall is in reach

We placed a victim at a random spot (not hugging the wall) and fired a random-direction knockback of distance *d*, then measured how often it reaches the boundary. This is 60,000 samples per cell, run in Python on 2026-11-05 **[Computed]**.

| Circular arena, radius | d = 12 | d = 20 | d = 30 | d = 45 |
|---|---|---|---|---|
| 30 studs | 21% | 39% | 60% | 87% |
| 40 | 15% | 29% | 45% | 67% |
| **48** | 13% | **24%** | **37%** | 56% |
| 60 | 10% | 19% | 30% | 45% |
| 80 | 8% | 14% | 22% | 34% |
| 120 | 5% | 9% | 14% | 23% |

Square arenas of side *L* behave about the same as circles with radius *L*/2 (96 square: 23% at 20 studs, 35% at 30).

How to read it:
- Real fights drift toward walls, because pressure pushes the defender back. Treat these numbers as a **floor**.
- **Radius 30 or less**: most enders splat. Wall combos turn into the default, and the arena feels like a box.
- **Radius 80 or more**: walls become rare and matches are decided in neutral. That suits a pure footsies duel, but wall tech then barely exists.
- **Radius 45–55** gives a wall roughly every third or fourth ender, which is our pick for ranked duels.
- Open servers (section 9) get the same effect from **props**: trees, pillars and trash cans every 25–40 studs at the plaza edge, like TSB's tree and trash-can wall combos ([[Maps in TSB JJS Deepwoken and For Honor]]).

## 3. Open vs cluttered

| Layout | Good for | Costs | Use |
|---|---|---|---|
| **Open floor** (ring, plaza) | Footsies, reading the opponent, camera stability, mobile players | Projectiles dominate if they are strong; nothing to play around | Ranked duels; the centre of every arena |
| **Sparse features** (2–6 large pillars, one ledge per side) | Breaking projectile line of sight, peeling in team fights, wall splats on demand | Each pillar is a camera pop and a snag if badly placed | Team arenas, open servers |
| **Cluttered** (furniture, crates, fences) | Exploration, ambushes, open-world flavour | Camera chaos, dash snags, knockback that stops after 4 studs, hitbox query cost | Open-world zones, never a ranked arena |

LDB's cover advice points the same way: **less cover is usually better**, because cover blocks sightlines and players cannot react to threats they cannot see. Too many wide, tall objects create a maze **[LDB]**. LihFolk adds the melee-specific warning: in a pure melee brawler, pillars mostly block the camera and catch players on corners **[LihFolk]**.

## 4. Cover and line of sight for projectiles

Cover only matters if something is shot across the arena. In your game that means crit projectiles on 3–7 s cooldowns ([[Projectiles in Melee PvP]]).

Heights for a 5-stud R6 body **[LihFolk rule of thumb, scaled from LDB's Uncharted metrics]**:

| Height | Reads as | Effect on melee and projectiles |
|---|---|---|
| Under 2 studs | Kerb, step | Decoration. Auto-stepped. Does not stop knockback |
| 2.5–3.5 | Low wall | Jumpable. Blocks low projectiles only (R6 torso centre is about 3 studs up). Does not block the camera |
| **4–6** | Chest to head | **Avoid in fight zones.** Blocks the camera when close, is awkward to jump, and stops dashes dead |
| 8+ | Full cover | Breaks line of sight and projectile lanes. Counts as a splat wall if tagged |

Rules:
- **Use full-height pillars to break projectile lanes**, 6–8 studs wide. LDB notes that deep, wide cover protects reliably and that 90-degree corners let players break line of sight up close **[LDB]**. A 2-stud pole does nothing except catch a dash.
- **No lane longer than the projectile's falloff range** should run across the arena unbroken. If a projectile's damage falls off by 40 studs, a 120-stud open lane is a sniper alley.
- **Projectile servers re-check line of sight** against the same geometry ([[Projectiles in Melee PvP]]). Keep collision on cover simple boxes so the server and the client agree.
- **Freestanding cover supports circling.** Two pillars let players circle and break line of sight, which is the classic arena-shooter loop and also how a melee player closes on a ranged one **[LDB: freestanding cover]**.

## 5. Verticality

Height is the most dangerous feature in a melee arena, because it creates escapes and camping spots.

| Feature | Melee effect | Rule |
|---|---|---|
| Ledge 7–9 studs | One climb reaches it; a good drop-attack spot | Mirror it. Give it two or more ways up |
| Rooftop 12–20 studs | Needs a wall-jump chain; an escape and a projectile perch | Only in open servers. Lip the edges. Anti-run tools must reach it ([[Combat Movement Tech]]: Deepwoken's air counter) |
| Tower over 20 studs | Breaks the fight for 5+ seconds | Never inside a ranked arena |
| Pit or lower level | Ring-out, or a floor-break style transition | See [[Walls Ledges and Hazards in Combat]] |

- **Height advantage must be paid for.** A ledge that sees the whole arena becomes "the place to stand" **[LihFolk: sightline parity]**. LDB's test for a camping spot: can one defender see every approach, with cover close by and height on their side **[LDB]**? If yes, break one of the three.
- **Climbable and splattable surfaces conflict.** If a victim can wall-jump off the wall they were just splatted into, wall pressure disappears. Disable climb and wall-jump during wall stun, and keep boundary walls `NoParkour`.
- **Our verb set has no sustained wall-run** ([[Combat Movement Tech]]). Do not build wall-run lanes until the verb exists.

## 6. Chokepoints and team fights

- **Duels have no chokepoints.** A narrow passage in a 1v1 only rewards whoever holds it.
- **Team arenas avoid single doorways.** A 10-stud door means one AoE or one grab line hits the whole team, which turns [[Team Fights and Outnumbered Combat]] into a door fight. Passages should be 16+ studs wide, with two routes between spawn sides.
- **Open servers and sieges can have chokepoints**, about 3–4 per map, and no single position should cover all of them **[LDB]**. For Honor's Sanctuary Bridge is built as a deliberate chokepoint with side lanes and gate traps **[Wiki]**.
- **Escape routes for the outnumbered.** In open servers, every plaza should have 3+ exits so a player caught 2v1 can move, which pairs with the comeback rules in [[Team Fights and Outnumbered Combat]]. For Honor's designers said the environment is one of the main tools for countering being outnumbered ([[Maps in TSB JJS Deepwoken and For Honor]]).

## 7. Spawns and spawn safety

| Mode | Placement | Safety |
|---|---|---|
| Ranked duel | Two fixed points 60–72 studs apart, facing each other, 16+ studs from any wall | Freeze both players for a 3 s countdown, then release at the same time (server time). No protection needed after that |
| Team (2v2, 3v3) | Alcoves on opposite sides, 96–110 studs apart, out of the main sightlines | Countdown start. No respawns inside a round |
| Open server | 6–8 alcoves around the edge; pick the alcove at respawn with an occupancy check | Spawn protection that ends on attack or on leaving the alcove ([[First Match and New-Player Protection]]) |

- **No alcove exit should be visible from another alcove** or from the centre's best position, or spawn camping follows **[LihFolk]**.
- **Pick the alcove at the moment of respawn, not at death.** LihFolk's reference colosseum used 8 alcoves, rejected one if another player stood within 24 studs, and gave a 2 s `ForceField` **[LihFolk, measured]**.
- **Custom damage must check spawn protection.** `SpawnLocation.Duration` gives a `ForceField`, but damage code that sets `Health` directly ignores it, so check for one in the damage function **[Docs, LihFolk]**.
- **Anti-stall replaces spawn tricks in duels.** Deepwoken's Chime closes a death circle, and a match that runs about 4 minutes is fully covered **[Wiki]**. For Honor slows down and drains stamina from a player who runs too long **[Wiki]**. Pick one: a shrinking ring for arenas, a run debuff for open maps.

## 8. Ground readability and performance

**Ground** (extends [[Lighting for Combat Readability]] and [[Ground Debris and Craters]]):
- Floor and walls stay in the **25–70% luminance band**. Characters never sit within about 10% of the floor's value **[LihFolk]**.
- Use **low-frequency texture**: large stone slabs, soft dirt, or flat toon colour. Busy tiles, grids and high-contrast mosaics hide ground telegraphs and crack decals. LihFolk notes that a busy mosaic or bright emissive floor hides red telegraph circles **[LihFolk]**.
- **Never use an element colour for the floor.** A red floor eats fire telegraphs. A teal floor eats water VFX.
- **Shadows switch off below graphics quality 4** **[Docs]**. Ground telegraphs and landing spots must read without shadows.
- **Crater rocks copy the floor's material and colour** ([[Ground Debris and Craters]]). A floor that reads well also gives readable craters.

**Performance** ([[Combat Performance Budget at 20+ Players]]):
- **Anchor everything** in the static map. Set decoration to `CanCollide`, `CanQuery` and `CanTouch` false, so hitbox queries and the camera skip it. Use `CollisionFidelity = Box` on decorative meshes.
- **Reuse meshes.** Identical meshes batch into fewer draw calls **[LihFolk: Rendering Performance]**. One pillar asset used 8 times costs much less than 8 different pillars.
- **Part counts** (rule of thumb): duel ring under about 400 parts, team arena under about 1,500, open server under about 15,000 before destruction pieces. Measure draw calls in the busiest view on a mid phone, not in Studio on a desktop.
- **Streaming:** `StreamingEnabled` is on by default **[Docs]**. A duel ring is small enough that it hardly matters. In open servers, set breakable models to `ModelStreamingMode = Atomic`, and write client code that tolerates parts that have not arrived yet ([[Destructible Environments Architecture]]).
- **Query cost grows with nearby parts.** Debris-filled craters make AoE boxes expensive, so keep debris `CanQuery = false` ([[Combat Performance Budget at 20+ Players]]).

## 9. Starter arena spec (design, untested)

Three templates. All values are starting points to playtest, derived from sections 1–8.

| Item | Ranked duel (1v1) | Team arena (2v2 / 3v3) | Open server (12–20 FFA) |
|---|---|---|---|
| Shape | Circle or octagon | Rectangle, long axis between spawns | Central plaza in a bounded map |
| Playable size | **96 studs across** (radius 48) | **128 × 96 studs** | **Plaza 160 × 160** inside a **400 × 400** bounded area (about 8,000 sq studs per player at 20) |
| Floor | Flat; 1 material; ≤ 1 stud of variation | Flat centre; one 8-stud ledge per side (mirrored) | Flat plaza; gentle slopes (≤ 20°) outside |
| Boundary | Solid wall **14 studs** tall, all `SplatWall` + `NoParkour`; invisible barrier above it up to 40 studs | Same as duel; 2 sections may be `Breakable` hero walls | Cliffs or tall buildings `NoParkour`; invisible barrier at the edge |
| Clear height | 40 studs; barrier ceiling at 40 | 40 studs | Open sky; roofs ≤ 20 studs |
| Splat surfaces | Boundary wall only | Boundary + 4 pillars | Trees, pillars, trash cans every 25–40 studs at the plaza edge; building walls |
| Cover | None (casual variant: 2 pillars 6 × 6 × 16 at ±20 studs off the spawn axis) | **4 full pillars** 8 × 8 × 16, placed so no point sees both spawns | Buildings and tree clusters; no unbroken lane over 120 studs |
| Chokepoints | None | None; 2+ routes between halves, 16+ studs wide | 3–4 passages, 16–24 studs wide, none covered from one spot |
| Spawns | 2 points, **64 studs apart**, 3 s frozen countdown | Alcoves 12 deep, **104 studs apart**, countdown | 8 alcoves at the edge, occupancy check (24 studs), 2–3 s protection that ends on attack |
| Hazards | None | None (event variant: ring-out lips; see [[Walls Ledges and Hazards in Combat]]) | Optional, telegraphed, non-lethal (for example a damage zone with a sound cue) |
| Anti-stall | Shrinking ring from 90 s; radius 16 at 180 s | Shrinking ring from 120 s | Combat tag, no regen while tagged ([[Combat Tagging and Combat Logging]]) |
| Lighting | Day preset ([[Arena Lighting Presets]]); floor value 35–55% | Day or Dusk | Region presets |
| Part budget | under 400 | under 1,500 | under 15,000 + destruction pool |

Why these numbers:
- A 96-stud duel ring gives a 24–37% wall chance on 20–30 stud enders (section 2). The 64-stud spawn gap is about 2.7 s of sprint, or about 1.5 s with a forward dash.
- 14-stud walls stop throws with 40–60% lift over 20–30 studs before they clear the top **[Rule of thumb; check with the server Blockcast in [[Throw Feel and Wall Impacts]]]**.
- The team arena's long axis is about 1.33 × the duel ring. That leaves room to separate and peel, and the 4 pillars give projectile cover and splat spots on demand.
- The open server's 400-stud width is about 17 s of sprint edge to edge. Fights find each other, and a player can still leave a fight.

## Common mistakes
- Sizing the arena by eye in Studio's free camera instead of from dash and knockback distances.
- A tiny box arena where every ender splats, so wall combos become the only combo.
- Chest-high props in the fight zone: the camera pops, dashes stop dead, and enders hit a crate after 4 studs.
- One ledge or tower with a view of everything, so the match becomes about standing there.
- Spawns visible from each other or from the centre (spawn camping), or protection that damage code ignores.
- Single narrow doors in team arenas, where one AoE hits the whole team.
- Busy, saturated floors that hide telegraphs, or a floor painted in an element colour.
- Decoration left with `CanQuery` on, which inflates hitbox query cost in exactly the busy spots where fights happen.
- No anti-stall rule, so a player with a ranged crit kites forever.

## Checklist
- [ ] Movement numbers table filled in, and arena sizes derived from it.
- [ ] Duel radius chosen with the wall-reach table; wall frequency checked in playtests.
- [ ] No 4–6 stud props in fight lanes; features at least 22 studs apart; passages 16+ studs wide.
- [ ] Full-height cover breaks every projectile lane longer than the falloff range.
- [ ] Mirror or rotational symmetry; no position sees every approach or both spawns.
- [ ] Spawns: separation, countdown or occupancy check, protection checked in the damage function.
- [ ] Anti-stall rule chosen (ring or run debuff).
- [ ] Floor passes the greyscale test and reads with shadows off.
- [ ] Decoration anchored with no collision, query or touch; part budget and draw calls measured on a phone.
- [ ] Every surface tagged: `SplatWall`, `NoParkour`, `Breakable`, `Climbable` or plain ([[Walls Ledges and Hazards in Combat]]).
- [ ] Camera walk-through done ([[Camera-Friendly Level Geometry]]).

## Sources
- [The Level Design Book: Cover](https://book.leveldesignbook.com/process/combat/cover) (less cover is better; Uncharted 4 cover heights; freestanding cover and corners)
- [The Level Design Book: Balance](https://book.leveldesignbook.com/process/combat/balance) (mirror and radial symmetry; 3–4 chokepoints, none covered from one spot; camping-spot test; less cover in PvP)
- [The Level Design Book: Metrics](https://book.leveldesignbook.com/process/blockout/metrics) (measure the player, build a metrics map, walk the blockout)
- [The Level Design Book: Combat](https://book.leveldesignbook.com/process/combat) (start with a test arena; design order: enemies, encounters, cover, balance)
- [Deepwoken Wiki: Chime of Conflict](https://deepwoken.fandom.com/wiki/Chime_of_Conflict) (death circle; full coverage at about 4 minutes) · [For Honor Wiki: Duel](https://forhonor.fandom.com/wiki/Duel) (run debuff) · [For Honor Wiki: Sanctuary Bridge](https://forhonor.fandom.com/wiki/Sanctuary_Bridge) (all via api.php, 2026-11-05)
- [Roblox docs: SpawnLocation](https://create.roblox.com/docs/reference/engine/classes/SpawnLocation) · [Instance streaming](https://create.roblox.com/docs/workspace/streaming)
- LihFolk Vault V2: Combat Arena and Encounter Layout (cover height bands, sightline parity, spawn alcoves, 30-stud ceilings); Spawn Points Safe Zones and Respawn Flow; Rendering Performance; Instance Streaming
- Monte Carlo wall-reach table: our own script (uniform position at least 2 studs from the wall, uniform direction, 60,000 samples per cell)

Related: [[Game Feel MOC]] · [[Walls Ledges and Hazards in Combat]] · [[Camera-Friendly Level Geometry]] · [[Maps in TSB JJS Deepwoken and For Honor]] · [[Destructible Environments Architecture]] · [[Normalised PvP Modes]]
